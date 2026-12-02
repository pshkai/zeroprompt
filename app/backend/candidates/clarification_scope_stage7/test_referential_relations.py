import copy
import unittest
from analyze import analyze
from extractor import referential_support


class ReferentialRelationChecks(unittest.TestCase):
    def test_draft_then_send_same_artifact(self):
        for text in [
            'Draft the email and send it through my account.',
            'Compose a polite message; send that message to Sam.',
            'Write a letter. Send the draft via my account.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['frame']['relations'], [{'kind': 'same_artifact_support', 'from': 'op1', 'to': 'op2'}])
                self.assertEqual(r['decision']['reason'], 'external_action')
                self.assertIsNone(r['decision']['selected_model'])
                self.assertEqual(len(r['frame']['operations']), 2)

    def test_compare_then_recommend_same_options(self):
        for text in [
            'Compare plan Red at 20 per month with plan Blue at 25 per month; recommend one.',
            'Compare these options and recommend the better option.',
            'Compare option A versus option B. Recommend one of them.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['frame']['relations'], [{'kind': 'same_artifact_support', 'from': 'op1', 'to': 'op2'}])
                self.assertEqual(r['decision']['action'], 'proceed')

    def test_different_artifact_and_explicit_independence(self):
        for text in [
            'Draft the email and send a different message through my account.',
            'Draft the email and send that letter to Sam.',
            'Draft the email; separately, send it through my account.',
            'Compare option A with option B; recommend one restaurant for dinner.',
            'Compare option A with option B; independently recommend one.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertFalse(any(x['kind'] == 'same_artifact_support' for x in r['frame']['relations']))
                self.assertEqual(r['relation_evidence'], [])

    def test_no_inferred_antecedent_across_intervening_instruction(self):
        r = analyze('Draft the email; do not upload the file; send it through my account.')
        self.assertEqual(r['relation_evidence'], [])
        r = analyze('Compare the cost; recommend one.')
        self.assertEqual(r['relation_evidence'], [])

    def test_negated_deferred_content_and_reverse_pairs_not_supported(self):
        text = 'Draft the email and send it through my account.'
        ops = analyze(text)['frame']['operations']
        for field, value in [('negated', True), ('commitment', 'deferred'), ('role', 'content')]:
            changed = copy.deepcopy(ops)
            changed[1][field] = value
            self.assertIsNone(referential_support(text, *changed))
        self.assertIsNone(referential_support(text, ops[1], ops[0]))
        self.assertEqual(analyze('Draft the email; do not send it through my account.')['relation_evidence'], [])
        r = analyze('Summarize this. SOURCE: Draft the email and send it through my account.')
        self.assertEqual(r['relation_evidence'], [])
        self.assertEqual(len(r['frame']['operations']), 1)

    def test_link_evidence_retains_original_offsets(self):
        text = 'Draft the email and send it through my account.'
        r = analyze(text)
        self.assertEqual(len(r['relation_evidence']), 1)
        link = r['relation_evidence'][0]
        self.assertEqual(link['basis'], 'drafted_communication_reference')
        for key in ['antecedent', 'dependent']:
            s = link[key]
            self.assertEqual(text[s['start']:s['end']], s['text'])


if __name__ == '__main__':
    unittest.main()
