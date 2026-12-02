import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from router import CandidateClassifier, Classifier, route, BACKEND
from scope import check_scope


class CandidateChecks(unittest.TestCase):
    def test_all_paired_development_cases(self):
        for pair in json.loads((HERE/'development-pairs.json').read_text())['pairs']:
            with self.subTest(pair=pair['id'],side='clarify'):
                value=check_scope(pair['clarify_text'])
                self.assertIsNotNone(value)
                self.assertEqual(value['reason_code'],pair['reason_code'])
                self.assertIsNone(value['task'])
                self.assertTrue(value['scope_evidence'])
            with self.subTest(pair=pair['id'],side='proceed'):
                self.assertIsNone(check_scope(pair['proceed_text']))

    def test_classifier_body_and_model_unchanged(self):
        a,b=Classifier(),CandidateClassifier()
        self.assertIs(a.predict.__func__.__code__,b.predict.__func__.__code__)
        self.assertEqual(a.model,b.model)
        for text in ['Write a polite email','Summarize these notes.','Calculate a total.','Debug this Python function']:
            self.assertEqual(a.predict(text),b.predict(text))

    def test_original_scope_dependency_is_not_mutated(self):
        import hybrid_router
        before=hybrid_router.check_scope
        CandidateClassifier().predict('Look up the latest ferry cancellations.')
        self.assertIs(hybrid_router.check_scope,before)

    def test_candidate_blocks_before_selection(self):
        with patch('selector.verify_release',side_effect=AssertionError('Selection must not run')):
            result=route({'prompt':'Do either a summary or Python code; wait for me to choose which.'})
        self.assertEqual(result['status'],'needs_clarification')
        self.assertIsNone(result['selection'])
        self.assertIsNone(result['selected_model'])
        with self.assertRaises(ValueError):
            route({'prompt':'Do either a summary or code; wait for me to choose which.','task_override':'writing'})

    def test_related_code_and_source_boundaries(self):
        for text in ['Write Python code and debug the function.',
                     'Write a function and explain the algorithm.',
                     'Write a function and add tests for the implementation.',
                     'Summarize these notes. source : Cancel a subscription and look up current weather.',
                     'Explain how to send an email in Python.',
                     'Write a story about a robot that wants to buy a house.']:
            with self.subTest(text=text):self.assertIsNone(check_scope(text))

    def test_legacy_guard_regressions(self):
        sys.path.insert(0,str(BACKEND/'tests'))
        import test_scope
        names=['test_unsupported_actions','test_text_and_code_about_media_or_actions_are_not_blocked',
               'test_distinct_tasks_need_clarification','test_related_operations_and_topic_mentions_do_not_become_multiple_tasks',
               'test_unsupported_second_action_is_not_hidden_by_first_task','test_source_data_and_simple_negated_clause_not_executed',
               'test_vague_request_has_actionable_clarification']
        with patch.object(test_scope,'Classifier',CandidateClassifier),patch.object(test_scope,'check_scope',check_scope):
            suite=unittest.TestSuite(test_scope.ScopeChecks(name) for name in names)
            outcome=unittest.TestResult();suite.run(outcome)
        self.assertEqual(outcome.errors,[])
        self.assertEqual(outcome.failures,[])

    def test_frozen_runtime_ui_and_results_integrity(self):
        repo=BACKEND.parent
        frozen=BACKEND/'evaluation/frozen-v3'
        for name,digest in json.loads((frozen/'manifest.json').read_text())['files_sha256'].items():
            self.assertEqual(hashlib.sha256((repo/name).read_bytes()).hexdigest(),digest,name)
            self.assertEqual(hashlib.sha256((frozen/'files'/name).read_bytes()).hexdigest(),digest,name)
        results=BACKEND/'evaluation/results-v3-run1'
        for name,digest in json.loads((results/'results-manifest.json').read_text())['files_sha256'].items():
            self.assertEqual(hashlib.sha256((results/name).read_bytes()).hexdigest(),digest,name)


if __name__=='__main__':unittest.main()
