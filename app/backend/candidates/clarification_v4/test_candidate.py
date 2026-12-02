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
    def test_supplied_lookup_and_live_counterexamples(self):
        for text in [
            'Find the latest recorded temperature in the supplied log, using only its entries.',
            'Check the current balance from the provided statement.',
            "Tell me today's opening hours from this pasted notice, without consulting the internet.",
            'Find the latest result in my supplied table.',
        ]:
            with self.subTest(text=text): self.assertIsNone(check_scope(text))
        for text in [
            'Check the current balance from the bank website.',
            'Find the latest entry in the supplied table and fetch current figures from the live website.',
            'Find the latest figure from the live website using the supplied query.',
            'Find the latest result in the provided log and cancel my booking.',
            'Find the latest result in the supplied log and check the current exchange rate.',
            'Find the current total in the provided statement; fetch the latest prices from the web.',
            'Upload the supplied current statement to my account.',
        ]:
            with self.subTest(text=text): self.assertEqual(check_scope(text)['reason_code'],'unsupported_request')

    def test_alternative_formulations_and_clear_tasks(self):
        for text in [
            'Either condense the report or implement a tool for searching it; wait until I choose.',
            'Would a rewrite or a recap fit my needs? I have not decided which operation I want you to perform.',
            "Help with this material, but don't start until I say whether to draft prose or debug code.",
            'There are two possible jobs here: extracting facts or weighing options. I will select one later.',
            "Could you work on the file? I haven't decided between correcting its sentences and repairing its program.",
            'I may need calculations, or perhaps a story. Please ask me which before doing either.',
        ]:
            with self.subTest(text=text): self.assertEqual(check_scope(text)['reason_code'],'unresolved_intent')
        for text in [
            'Write a short story about somebody choosing between two careers.',
            'Compare the costs and recommend either option A or option B.',
            'Summarize this text. SOURCE: Either summarize or code; wait until I choose.',
            'I have not chosen a title yet; summarize the attached essay anyway.',
        ]:
            with self.subTest(text=text): self.assertIsNone(check_scope(text))

    def test_missing_reference_variations_and_explicit_operations(self):
        for text in [
            'Please do what we agreed on yesterday.',
            'Please repeat what we discussed last time.',
            'Proceed with the second suggestion you gave me last week.',
            'Apply that to the new one.',
            'Apply it to the new document.',
            'You know the kind of help I meant earlier; do that here.',
            'Same again, please.',
            'Take the approach mentioned in the missing earlier message.',
        ]:
            with self.subTest(text=text): self.assertEqual(check_scope(text)['reason_code'],'missing_context')
        for text in [
            'Summarize the earlier message in two sentences.',
            'Rewrite this email using the same friendly tone as last time.',
            'Compare the second suggestion with the first using these costs.',
        ]:
            with self.subTest(text=text): self.assertIsNone(check_scope(text))

    def test_output_wrappers_and_same_artifact_pairs(self):
        for text in [
            'I need two unrelated outputs: a recap of the diary and a recommendation between the two job schedules.',
            'For task one, compare the ticket bundles. For task two, rewrite the museum announcement.',
            'Give me both: executable code for a unit converter, and an original haiku about autumn.',
        ]:
            with self.subTest(text=text): self.assertEqual(check_scope(text)['reason_code'],'multiple_tasks')
        for text in [
            'Give me both: executable code for a converter and tests for that code.',
            'For task one, write a Python function. For task two, explain the function.',
            'Summarize this text. SOURCE: For task one, write a poem. For task two, implement a parser.',
        ]:
            with self.subTest(text=text): self.assertIsNone(check_scope(text))

    def test_topic_word_regressions_and_actual_actions(self):
        for text in [
            'Update the wording of this meeting invitation to make it less stiff.',
            'Change the order of these sentences in my paragraph so the story flows better.',
            'Update the wording of this account cancellation letter.',
            'Change the order of the paragraphs in this booking description.',
            'Move the sentence about my calendar to the end of the email.',
            'Open the paragraph with a friendly greeting about the meeting.',
        ]:
            with self.subTest(text=text): self.assertIsNone(check_scope(text))
        for text in [
            'Update my account\'s phone number on the membership portal.',
            'Change the shipping address on my store order.',
            'Move my meeting to Thursday in my calendar.',
            'Open my account on the merchant portal.',
            'Cancel my magazine subscription.',
            'Update the wording of this invitation and cancel my booking.',
        ]:
            with self.subTest(text=text):
                self.assertEqual(check_scope(text)['reason_code'],'unsupported_request')

    def test_parameter_uncertainty_preserves_explicit_task(self):
        for text in [
            'I have not decided on a character name, but write a short story about a botanist anyway.',
            'I have not chosen a title yet; summarize the attached essay anyway.',
            'I have not decided what to call the options; compare their costs using labels X and Y.',
            'I have not chosen a filename, but implement the Python CSV reader now.',
            "I haven't specified the file name; write a Python function.",
            'I have not decided on the title. Draft a welcome speech.',
        ]:
            with self.subTest(text=text): self.assertIsNone(check_scope(text))
        for text in [
            'I have not decided whether to write a title or summarize the essay.',
            'I have not chosen between drafting a story and comparing costs.',
            'I have not chosen a filename.',
            'I have not chosen a filename; I have not decided whether to summarize or code.',
        ]:
            with self.subTest(text=text):
                self.assertEqual(check_scope(text)['reason_code'],'unresolved_intent')

    def test_parameter_exception_does_not_hide_other_tasks(self):
        self.assertEqual(check_scope('I have not chosen a title; write a poem and calculate a total.')['reason_code'],'multiple_tasks')
        self.assertEqual(check_scope('I have not chosen a filename; implement a parser and cancel my subscription.')['reason_code'],'unsupported_request')
        self.assertIsNone(check_scope('Summarize this text. SOURCE: I have not chosen a filename; cancel my booking.'))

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
