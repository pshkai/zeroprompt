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
from hybrid_router import ROOT, Classifier, train, vector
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


if __name__=='__main__':unittest.main()
