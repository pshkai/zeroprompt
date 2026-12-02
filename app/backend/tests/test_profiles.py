import copy
from decimal import Decimal
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import profile_registry as profiles
from hybrid_router import analyze


class ProfileChecks(unittest.TestCase):
    def setUp(self):
        self.registry = profiles.read_registry(profiles.ROOT / "data/demo_registry.json")

    def test_release_snapshot_checksum_and_policy_values(self):
        registry, manifest = profiles.verify_release()
        self.assertEqual(manifest["profile_version"], "illustrative-profiles-v1")
        self.assertTrue(profiles.validate_registry(registry)["valid"])
        expected = [
            ({"writing": 75, "summarization": 78}, 3),
            ({"writing": 95, "summarization": 90, "reasoning": 80, "coding": 80}, 5),
            ({"reasoning": 95, "coding": 94}, 8),
        ]
        for model, (fit, latency) in zip(registry["models"], expected):
            self.assertEqual(model["task_fit"], fit)
            self.assertEqual(model["modeled_latency_seconds"], latency)
            self.assertIsNone(model["origin"])
            self.assertEqual(model["provenance"]["kind"], "illustrative")
        self.assertIsInstance(registry["models"][0]["input_usd_per_million"], Decimal)
        self.assertEqual(registry["models"][0]["input_usd_per_million"], Decimal("0.2"))

    def test_missing_and_unsupported_task_fit_excluded_without_default(self):
        for change in ("missing", "extra", "boolean", "too_high"):
            r = copy.deepcopy(self.registry)
            fit = r["models"][0]["task_fit"]
            if change == "missing":
                del fit["writing"]
            elif change == "extra":
                fit["coding"] = 0
            elif change == "boolean":
                fit["writing"] = True
            else:
                fit["writing"] = 101
            report = profiles.validate_registry(r)
            self.assertFalse(report["profiles"][0]["valid"])
            self.assertNotIn("fixture-text", report["usable_model_ids"])
            self.assertEqual(len(report["usable_model_ids"]), 2)

    def test_invalid_numeric_profiles_excluded(self):
        for field, value in [
            ("input_usd_per_million", -1), ("output_usd_per_million", "0.8"),
            ("input_usd_per_million", True), ("output_usd_per_million", Decimal("NaN")),
            ("modeled_latency_seconds", 0), ("modeled_latency_seconds", float("inf")),
            ("context_tokens", 0), ("context_tokens", 4.5), ("context_tokens", True),
        ]:
            with self.subTest(field=field, value=value):
                r = copy.deepcopy(self.registry)
                r["models"][0][field] = value
                self.assertFalse(profiles.validate_registry(r)["profiles"][0]["valid"])

    def test_duplicate_ids_invalidate_all_occurrences(self):
        self.registry["models"][1]["id"] = "fixture-text"
        result = profiles.validate_registry(self.registry)
        self.assertEqual(result["usable_model_ids"], ["fixture-technical"])
        self.assertFalse(result["profiles"][0]["valid"])
        self.assertFalse(result["profiles"][1]["valid"])

    def test_version_provenance_and_date_validation(self):
        r = copy.deepcopy(self.registry)
        r["models"][0]["profile_version"] = "illustrative-profiles-v2"
        self.assertFalse(profiles.validate_registry(r)["profiles"][0]["valid"])
        r = copy.deepcopy(self.registry)
        r["models"][0]["provenance"]["kind"] = "measured"
        self.assertFalse(profiles.validate_registry(r)["profiles"][0]["valid"])
        r = copy.deepcopy(self.registry)
        r["provenance"]["date"] = "2026-02-30"
        result = profiles.validate_registry(r)
        self.assertTrue(result["registry_errors"])
        self.assertEqual(result["usable_model_ids"], [])

    def test_malformed_registry_reports_errors(self):
        for value in [None, [], {}, {"models": []}, {"models": [None]}]:
            self.assertFalse(profiles.validate_registry(value)["valid"])
        r = copy.deepcopy(self.registry)
        r["models"][0]["tasks"] = [{"task": "writing"}]
        self.assertFalse(profiles.validate_registry(r)["valid"])

    def test_strict_json_and_changed_release_detected(self):
        original_root = profiles.ROOT
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            snapshots = data / "profiles"
            snapshots.mkdir(parents=True)
            for relative in ["data/demo_registry.json", "data/profiles/illustrative-profiles-v1.json", "data/profiles/manifest.json"]:
                (root / relative).write_bytes((original_root / relative).read_bytes())
            with patch.object(profiles, "ROOT", root):
                profiles.verify_release()
                active = data / "demo_registry.json"
                active.write_bytes(active.read_bytes() + b" ")
                with self.assertRaisesRegex(ValueError, "differs"):
                    profiles.verify_release()
                snapshot = snapshots / "illustrative-profiles-v1.json"
                snapshot.write_bytes(active.read_bytes())
                with self.assertRaisesRegex(ValueError, "checksum"):
                    profiles.verify_release()
            for content in ['{"rate": NaN}', '{"rate": Infinity}', '{"id":"a","id":"b"}']:
                path = root / "bad.json"
                path.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    profiles.read_registry(path)

    def test_existing_backend_remains_filter_only(self):
        result = analyze({"prompt": "Write an email"})
        self.assertEqual(result["status"], "eligible_candidates")
        self.assertIsNone(result["constraints"]["selected_model"])


if __name__ == "__main__":
    unittest.main()
