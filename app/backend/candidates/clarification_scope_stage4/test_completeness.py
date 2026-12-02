import unittest
from analyze import analyze


class CompletenessChecks(unittest.TestCase):
    def test_reasoning_options_are_not_deliverable_lists(self):
        for text in [
            'Recommend either the bus or the tram using these fares: bus 3, tram 5.',
            'Choose the bus or the train based on total cost.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['decision']['action'], 'proceed')
                self.assertEqual(len(r['frame']['operations']), 1)
                self.assertEqual(r['frame']['operations'][0]['task'], 'reasoning')

    def test_both_known_outputs_extracted_in_either_order(self):
        for text in [
            'Two independent outputs: a lake poem and a Python prime checker.',
            'Two independent outputs: a Python prime checker and a lake poem.',
            'Please provide both: a mountain sonnet and a Python sorter.',
            'Two separate deliverables: a winter story; a Ruby parser.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['decision']['reason'], 'independent_cross_family_outputs')
                self.assertEqual(len(r['frame']['operations']), 2)
                self.assertTrue(r['frame']['complete'])

    def test_unknown_deliverable_never_disappears(self):
        for text in [
            'Two independent outputs: a blorb and a Python checker.',
            'Two independent outputs: a Python checker and a blorb.',
            'Please provide both: frobulate the blorb and a poem.',
            'Two unrelated outputs: a poem, frobulate the blorb.',
            'Three outputs: a poem, a blorb, and a Python function.',
            'Two independent outputs: the title of a blorb and a Python checker.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['decision']['action'], 'unresolved')
                self.assertFalse(r['frame']['complete'])
                self.assertTrue(r['unrecognized_regions'])
                self.assertTrue(any(c['kind'] == 'unrecognized' for c in r['coverage']))

    def test_count_mismatch_abstains(self):
        for text in [
            'Two independent outputs: a poem.',
            'Three outputs: a poem and a Python program.',
            'Two outputs: a poem, a story, and a Ruby parser.',
            'Please provide both: a poem and.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['decision']['action'], 'unresolved')
                self.assertFalse(r['frame']['complete'])

    def test_same_family_remains_supported(self):
        for text in [
            'Two independent outputs: a lake poem and a mountain poem.',
            'Two outputs: a poem about Python and a story about SQL.',
            'Two outputs: a Python parser and a Ruby validator.',
        ]:
            with self.subTest(text=text):
                self.assertEqual(analyze(text)['decision']['action'], 'proceed')

    def test_source_header_is_not_requested(self):
        r = analyze('Summarize this. SOURCE: Two outputs: a blorb and a Python checker.')
        self.assertEqual(r['decision']['action'], 'proceed')
        self.assertIsNone(r['declared_outputs'])
        self.assertEqual(len(r['frame']['operations']), 1)

    def test_context_prefix_retains_operation(self):
        for text in [
            'The title is undecided, but compose a welcome message for our club.',
            'From this table, report the recorded fee. SOURCE: fee = 14.',
            'Use the same friendly tone to rewrite this invitation.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['decision']['action'], 'proceed')
                self.assertTrue(any(c['kind'] == 'context' for c in r['coverage']))

    def test_metadata_words_do_not_skip_unknown_instruction(self):
        for text in [
            'Draft a note; the title frobulates a blorb.',
            'Draft a note; provide both frobulation and blorbification.',
            'Draft a note; I have not picked a filename but frobulate the blorb.',
        ]:
            with self.subTest(text=text):
                self.assertEqual(analyze(text)['decision']['action'], 'unresolved')

    def test_coverage_spans_use_original_coordinates(self):
        text = '  Two outputs: a lake poem and a Python checker.'
        r = analyze(text)
        for entry in r['coverage']:
            s = entry['span']
            self.assertEqual(text[s['start']:s['end']], s['text'])
        self.assertEqual([c['kind'] for c in r['coverage']], ['header', 'operation', 'operation'])


if __name__ == '__main__':
    unittest.main()
