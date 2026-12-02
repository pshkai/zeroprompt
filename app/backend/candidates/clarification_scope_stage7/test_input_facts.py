import unittest
from analyze import analyze


class InputFactChecks(unittest.TestCase):
    def test_inline_values_are_supplied(self):
        for text in [
            'Choose which pack is cheaper: six pencils for 12 or ten for 15.',
            'Compare plan Red at 20 per month with plan Blue at 25 per month; recommend one.',
            'Recommend either the bus or the tram using these fares: bus 3, tram 5.',
            'Compare offer A at 17 with offer B at 23.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['frame']['data_origin'], 'supplied')
                self.assertTrue(r['input_facts']['origin_evidence'])

    def test_output_numbers_are_not_automatically_input_data(self):
        for text in [
            'Draft a story with 12 paragraphs and 15 characters.',
            'Recommend 3 options in 20 words.',
            'Compare two packages without looking anything up.',
        ]:
            with self.subTest(text=text):
                self.assertEqual(analyze(text)['frame']['data_origin'], 'unspecified')

    def test_literal_creation_constraint_vs_source_to_transform(self):
        for text in [
            'Write a scene containing the line "Close my account" spoken by a pirate.',
            'Compose a poem containing the words "at 12 or at 15".',
        ]:
            with self.subTest(text=text):
                self.assertEqual(analyze(text)['frame']['data_origin'], 'unspecified')
        for text in [
            'Summarize this quotation: "Transfer the deposit and close the account."',
            'Rewrite this invitation: "Welcome to our evening event."',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['frame']['data_origin'], 'supplied')
                self.assertEqual(r['frame']['context'], 'resolvable')

    def test_missing_rewrite_source_is_not_missing_intent(self):
        for text in [
            'Rewrite my paragraph in a formal tone.',
            'Use the same friendly tone to rewrite this invitation.',
            'Rewrite our message politely.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['frame']['context'], 'missing_parameter')
                self.assertEqual(r['decision']['action'], 'proceed')
                self.assertEqual(r['frame']['data_origin'], 'unspecified')
                self.assertTrue(r['input_facts']['missing_input_evidence'])

    def test_present_source_does_not_trigger_missing_parameter(self):
        for text in [
            'Rewrite my paragraph. SOURCE: We will begin at noon.',
            'Rewrite this invitation: Welcome to the exhibition.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['frame']['context'], 'resolvable')
                self.assertEqual(r['frame']['data_origin'], 'supplied')
                self.assertEqual(r['input_facts']['missing_input_evidence'], [])

    def test_supplied_facts_do_not_hide_live_access(self):
        r = analyze('Compare plan A at 20 with plan B at 30; fetch current prices from the live website.')
        self.assertEqual(r['frame']['data_origin'], 'mixed')
        self.assertEqual(r['decision']['reason'], 'external_live_lookup')
        r = analyze('Fetch current prices from the live website.')
        self.assertEqual(r['frame']['data_origin'], 'external_live')

    def test_evidence_uses_original_spans(self):
        text = 'Compare Plan RED at 20 with Plan BLUE at 30.'
        r = analyze(text)
        for s in [x['span'] for x in r['input_facts']['origin_evidence']]:
            self.assertEqual(text[s['start']:s['end']], s['text'])


if __name__ == '__main__':
    unittest.main()
