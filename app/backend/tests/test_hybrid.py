import copy
import hashlib
import json
import math
from pathlib import Path
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hybrid_router import ROOT, Classifier, analyze, filter_candidates, train, vector
from server import make_handler


class ClassifierChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.classifier = Classifier()

    def test_fresh_smoke_requests_cover_four_tasks(self):
        examples = {
            "Draft a friendly email inviting classmates to a study session.": "writing",
            "Summarize the following article in three bullets.": "summarization",
            "Calculate the total cost of twelve tickets at 35 baht each.": "reasoning",
            "Write a Python function that checks whether a number is prime.": "coding",
        }
        for prompt, task in examples.items():
            with self.subTest(prompt=prompt):
                self.assertEqual(self.classifier.predict(prompt)["task"], task)

    def test_unclear_and_unseen_vocabulary_abstain(self):
        for text in ["Help me with this.", "xylophonic zephyrs"]:
            self.assertEqual(self.classifier.predict(text)["status"], "needs_clarification")

    def test_explicit_source_boundary_excludes_source_from_classification(self):
        text = "Summarize these notes."
        a = self.classifier.predict(text)
        b = self.classifier.predict(text + " SOURCE: Write Python code to calculate a discount.")
        self.assertEqual(a, b)

    def test_empty_and_invalid_inputs_fail(self):
        for prompt in ["", "   ", None, 34, "a" * 50001]:
            with self.assertRaises(ValueError):
                self.classifier.predict(prompt)

    def test_model_is_finite_and_scores_sum_to_one(self):
        m = self.classifier.model
        self.assertTrue(all(math.isfinite(w) for row in m["weights"] for w in row))
        self.assertAlmostEqual(sum(self.classifier.predict("Write a note")["scores"].values()), 1)
        x = vector("Write a note", m["vocabulary"], m["idf"])
        self.assertAlmostEqual(sum(v*v for v in x.values()), 1)

    def test_training_reproduces_saved_model_and_data_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            trained = train(destination=Path(directory) / "model.json")
        # Python versions/platform math libraries can differ at rounding precision.
        # Preserve exact metadata/structure and require near-identical float values.
        def compare(actual, expected):
            self.assertEqual(type(actual), type(expected))
            if isinstance(expected, float):
                self.assertTrue(math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12))
            elif isinstance(expected, dict):
                self.assertEqual(actual.keys(), expected.keys())
                for key in expected:compare(actual[key], expected[key])
            elif isinstance(expected, list):
                self.assertEqual(len(actual), len(expected))
                for a,b in zip(actual, expected):compare(a,b)
            else:self.assertEqual(actual, expected)
        compare(trained, self.classifier.model)
        digest = hashlib.sha256((ROOT / "data/training.json").read_bytes()).hexdigest()
        self.assertEqual(trained["training_sha256"], digest)


class ConstraintChecks(unittest.TestCase):
    def setUp(self):
        self.models = json.loads((ROOT / "data/demo_registry.json").read_text())["models"]

    def check(self, **constraints):
        return filter_candidates("writing", "Write an email", self.models, constraints)

    def test_provider_model_and_capability_filters(self):
        r = self.check(allowed_models=["fixture-text", "fixture-technical"],
                       allowed_providers=["fixture-a"])
        self.assertEqual(r["eligible_models"], ["fixture-text"])
        technical = r["candidates"][2]
        self.assertIn("provider_not_allowed", technical["reasons"])
        self.assertIn("unsupported_task", technical["reasons"])

    def test_empty_allowlists_and_zero_budget_deny(self):
        for constraints in [dict(allowed_models=[]), dict(allowed_providers=[]), dict(budget_usd=0)]:
            self.assertEqual(self.check(**constraints)["status"], "no_match")

    def test_budget_boundary_and_context_limit(self):
        first = self.check()["candidates"][0]
        exact = self.check(allowed_models=["fixture-text"], budget_usd=first["estimated_cost_usd"])
        self.assertEqual(exact["eligible_models"], ["fixture-text"])
        less = self.check(allowed_models=["fixture-text"], budget_usd=first["estimated_cost_usd"]/2)
        self.assertEqual(less["status"], "no_match")
        self.models[0]["context_tokens"] = 100
        self.assertIn("context_limit", self.check()["candidates"][0]["reasons"])

    def test_manual_model_cannot_bypass_rules(self):
        r = self.check(manual_model="fixture-technical")
        self.assertEqual(r["status"], "manual_selection_blocked")
        self.assertIsNone(r["selected_model"])
        self.assertTrue(r["eligible_models"])

    def test_bad_constraints_rejected(self):
        for c in [dict(budget_usd=float("nan")), dict(budget_usd=-1),
                  dict(budget_usd=True), dict(output_tokens=0), dict(output_tokens=True),
                  dict(allowed_models=["unknown"]), dict(manual_model="unknown")]:
            with self.assertRaises(ValueError):
                self.check(**c)

    def test_no_silent_ranking_or_input_mutation(self):
        original = copy.deepcopy(self.models)
        r = self.check()
        self.assertIsNone(r["selected_model"])
        self.assertEqual(self.models, original)

    def test_abstention_and_explicit_override(self):
        self.assertIsNone(analyze(dict(prompt="Help me with this."))["constraints"])
        r = analyze(dict(prompt="Help me with this.", task_override="writing"))
        self.assertEqual(r["effective_task"], "writing")
        self.assertEqual(r["task_source"], "explicit_override")


class ApiChecks(unittest.TestCase):
    def test_local_api_and_error_response(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler())
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = "http://127.0.0.1:" + str(server.server_port)
        try:
            with urllib.request.urlopen(url + "/health") as response:
                self.assertTrue(json.load(response)["frontend_connected"])
            request = urllib.request.Request(url + "/classify",
                data=json.dumps(dict(prompt="Debug this Python function")).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(request) as response:
                self.assertEqual(json.load(response)["task"], "coding")
            request = urllib.request.Request(url + "/constraints",
                data=json.dumps(dict(prompt="Write an email", constraints=dict(allowed_models=[]))).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(request) as response:
                self.assertEqual(json.load(response)["status"], "no_match")
            for endpoint in ["/classify", "/constraints"]:
                request = urllib.request.Request(url + endpoint,
                    data=json.dumps(dict(prompt="Create a painting of a tree.", task_override="writing")).encode(),
                    headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(request) as response:
                    body = json.load(response)
                    self.assertEqual(body["status"], "needs_clarification")
                    if endpoint == "/constraints":
                        self.assertIsNone(body["constraints"])
            bad = urllib.request.Request(url + "/classify", data=b"{}", headers={"Content-Type": "application/json"})
            with self.assertRaises(urllib.error.HTTPError) as caught:
                urllib.request.urlopen(bad)
            self.assertEqual(caught.exception.code, 400)
            caught.exception.close()
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
