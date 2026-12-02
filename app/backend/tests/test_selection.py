import copy
from decimal import Decimal as D
import json
from pathlib import Path
import sys
import threading
import unittest
import urllib.request
import urllib.error
from unittest.mock import patch
from http.server import ThreadingHTTPServer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from profile_registry import verify_release, parse_json
from selector import select_model, route_request, rank_key, winner_rule
from server import make_handler


class SelectionChecks(unittest.TestCase):
    def setUp(self):
        self.registry, _ = verify_release()
        self.prompt = "x" * 400  # Exactly 200 estimated input tokens for policy arithmetic.

    def select(self, task="writing", priority="quality", **constraints):
        return select_model(task, self.prompt, self.registry, constraints, priority)

    def test_policy_worked_examples_and_scores(self):
        expected = {
            ("writing", "quality"): ("fixture-general", ["77.000000", "90.835294"]),
            ("writing", "balanced"): ("fixture-text", ["83.750000", "74.902941"]),
            ("writing", "economy"): ("fixture-text", ["93.000000", "47.623529"]),
            ("reasoning", "quality"): ("fixture-technical", ["81.600000", "91.900000"]),
            ("reasoning", "balanced"): ("fixture-general", ["87.000000", "80.750000"]),
            ("reasoning", "economy"): ("fixture-general", ["94.400000", "63.475000"]),
        }
        for (task, mode), (winner, scores) in expected.items():
            with self.subTest(task=task, mode=mode):
                r = self.select(task, mode)
                self.assertEqual(r["selected_model"], winner)
                ids = ["fixture-text", "fixture-general"] if task == "writing" else ["fixture-general", "fixture-technical"]
                rows = {c["id"]: c for c in r["candidates"]}
                for identifier, score in zip(ids, scores):
                    self.assertEqual(D(rows[identifier]["score"]).quantize(D(".000001")), D(score))
                    summed = sum(map(D, rows[identifier]["weighted_contributions"].values()))
                    self.assertEqual(summed, D(rows[identifier]["raw_score"]))
                    self.assertEqual(summed.quantize(D(".000000001")), D(rows[identifier]["score"]))

    def test_budget_boundary_sole_candidate_and_no_match(self):
        exact = self.select(budget_usd=D(".00044"))
        self.assertEqual(exact["selected_model"], "fixture-text")
        self.assertEqual(exact["winning_rule"], "only_eligible_candidate")
        self.assertEqual(self.select(budget_usd=D(".000439999999999"))["status"], "no_match")
        self.assertEqual(self.select(budget_usd=0)["status"], "no_match")
        self.assertEqual(self.select(allowed_models=[])["status"], "no_match")

    def test_manual_choices_and_no_hidden_fallback(self):
        r = self.select(manual_model="fixture-text")
        self.assertEqual(r["selected_model"], "fixture-text")
        self.assertEqual(r["winning_rule"], "user_manual_choice")
        self.assertEqual(r["ranking"], [])
        self.assertTrue(all("score" not in c for c in r["candidates"]))
        for task, constraints in [
            ("writing", dict(manual_model="fixture-general", budget_usd=D(".001"))),
            ("coding", dict(manual_model="fixture-text")),
            ("writing", dict(manual_model="fixture-text", allowed_models=[])),
        ]:
            r = self.select(task, **constraints)
            self.assertEqual(r["status"], "manual_selection_blocked")
            self.assertIsNone(r["selected_model"])

    def test_zero_cost_candidates_follow_policy_without_division_error(self):
        model = self.registry["models"][0]
        model["input_usd_per_million"] = 0
        model["output_usd_per_million"] = 0
        r = self.select(priority="economy")
        rows = {c["id"]: c for c in r["candidates"]}
        self.assertEqual(rows["fixture-text"]["affordability"], "100")
        self.assertEqual(rows["fixture-general"]["affordability"], "0")
        self.assertEqual(self.select(budget_usd=0)["selected_model"], "fixture-text")
        self.registry["models"][1]["input_usd_per_million"] = 0
        self.registry["models"][1]["output_usd_per_million"] = 0
        r = self.select()
        self.assertTrue(all(c["affordability"] == "100" for c in r["candidates"] if c["eligible"]))

    def test_origin_and_provider_constraints_intersect(self):
        self.assertEqual(self.select(origin_preference="us")["status"], "no_match")
        self.registry["models"][0]["origin"] = "us"
        self.registry["models"][1]["origin"] = "china"
        self.assertEqual(self.select(origin_preference="us")["selected_model"], "fixture-text")
        r = self.select(origin_preference="china", allowed_providers=["fixture-a"])
        self.assertEqual(r["status"], "no_match")
        self.assertEqual(self.select(allowed_providers=[])["status"], "no_match")

    def test_all_exclusion_reasons_and_context(self):
        self.registry["models"][0]["context_tokens"] = 100
        r = self.select(allowed_models=[], allowed_providers=[], origin_preference="us", budget_usd=0)
        reasons = next(c for c in r["candidates"] if c["id"] == "fixture-text")["reasons"]
        self.assertEqual(set(reasons), {"model_not_allowed", "provider_not_allowed", "origin_not_allowed", "context_limit", "estimated_budget_exceeded"})

    def test_invalid_profile_excluded_and_all_invalid_configuration_error(self):
        del self.registry["models"][1]["task_fit"]["writing"]
        r = self.select()
        self.assertEqual(r["selected_model"], "fixture-text")
        bad = next(c for c in r["candidates"] if c["id"] == "fixture-general")
        self.assertEqual(bad["reasons"], ["invalid_profile"])
        self.assertTrue(bad["validation_errors"])
        for model in self.registry["models"]:
            model["modeled_latency_seconds"] = 0
        self.assertEqual(self.select()["status"], "configuration_error")
        self.registry["policy_version"] = "unknown"
        self.assertEqual(self.select()["status"], "configuration_error")

    def test_each_tie_break_level_matches_policy(self):
        base = dict(id="a", score=D(50), estimated_cost_usd=D(1), task_fit=80, modeled_latency_seconds=D(2))
        cases = [
            ("highest_weighted_score", dict(score=D(49))),
            ("lower_estimated_cost", dict(estimated_cost_usd=D(2))),
            ("higher_task_fit", dict(task_fit=79)),
            ("lower_modeled_latency", dict(modeled_latency_seconds=D(3))),
            ("stable_model_id", dict(id="b")),
        ]
        for reason, changes in cases:
            loser = dict(base, **changes)
            ranked = sorted([loser, base], key=rank_key)
            self.assertEqual(ranked[0], base)
            rule, tie = winner_rule(ranked)
            self.assertEqual(rule, reason)
            self.assertEqual(tie, None if reason == "highest_weighted_score" else reason)

    def test_full_tie_is_stable_and_registry_order_independent(self):
        a = copy.deepcopy(self.registry["models"][0])
        b = copy.deepcopy(a)
        a["id"], b["id"] = "a", "b"
        self.registry["models"] = [b, a]
        first = self.select()
        self.assertEqual(first["selected_model"], "a")
        self.assertEqual(first["tie_break_rule"], "stable_model_id")
        self.registry["models"].reverse()
        self.assertEqual(self.select(), first)

    def test_bad_options_rejected(self):
        for constraints in [dict(budget_usd=D("NaN")), dict(budget_usd=-1),
                            dict(budget_usd=True), dict(budget_usd=".05"), dict(output_tokens=True),
                            dict(allowed_models=["missing"]), dict(manual_model="missing"),
                            dict(origin_preference="unknown"), dict(budjet_usd=1)]:
            with self.assertRaises(ValueError):
                self.select(**constraints)
        with self.assertRaises(ValueError):
            self.select(priority="fastest")

    def test_full_pipeline_scope_override_and_release_failure(self):
        r = route_request(dict(prompt="Write a polite email"))
        self.assertEqual(r["status"], "selected")
        self.assertTrue(r["selection"]["release_verified"])
        self.assertTrue(r["selection"]["release_sha256"])
        self.assertEqual(r["selection"]["profile_version"], "illustrative-profiles-v1")
        for text in ["Generate an image", "Write a poem and calculate a total"]:
            r = route_request(dict(prompt=text, task_override="writing"))
            self.assertEqual(r["status"], "needs_clarification")
            self.assertIsNone(r["selection"])
        r = route_request(dict(prompt="Help me with this.", task_override="coding"))
        self.assertEqual(r["effective_task"], "coding")
        self.assertEqual(r["status"], "selected")
        with patch("selector.verify_release", side_effect=ValueError("checksum mismatch")):
            r = route_request(dict(prompt="Write an email"))
            self.assertEqual(r["status"], "configuration_error")
            self.assertIsNone(r["selected_model"])

    def test_input_immutability_and_unsupported_profile_injection(self):
        before = copy.deepcopy(self.registry)
        self.select()
        self.assertEqual(self.registry, before)
        with self.assertRaises(ValueError):
            route_request(dict(prompt="Write a note", profiles=[]))


class SelectionApiChecks(unittest.TestCase):
    def test_http_route_decimal_inputs_and_configuration_error(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler())
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = "http://127.0.0.1:" + str(server.server_port) + "/route"
        def post(body):
            return urllib.request.urlopen(urllib.request.Request(url, data=body.encode(),
                headers={"Content-Type": "application/json"}))
        try:
            with post('{"prompt":"Write an email","priority":"economy","constraints":{"budget_usd":0.0005}}') as response:
                r = json.load(response)
                self.assertEqual(r["selected_model"], "fixture-text")
                self.assertEqual(r["selection"]["budget_usd"], "0.0005")
                self.assertTrue(r["selection"]["release_verified"])
            for body in ['{"prompt":"Write a note","priority":"invalid"}',
                         '{"prompt":"Write a note","constraints":{"budget_usd":NaN}}',
                         '{"prompt":"Write a note","priority":"quality","priority":"economy"}']:
                with self.assertRaises(urllib.error.HTTPError) as caught:
                    post(body)
                self.assertEqual(caught.exception.code, 400)
                caught.exception.close()
            with patch("selector.verify_release", side_effect=ValueError("checksum mismatch")):
                with self.assertRaises(urllib.error.HTTPError) as caught:
                    post('{"prompt":"Write an email"}')
                self.assertEqual(caught.exception.code, 503)
                self.assertEqual(json.load(caught.exception)["status"], "configuration_error")
                caught.exception.close()
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
