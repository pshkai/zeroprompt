import copy
import unittest
from analyze import analyze
from extractor import live_question_method


class RelationChecks(unittest.TestCase):
    def test_question_method_supports_one_answer(self):
        for text in [
            'What is the water level right now? Check the river authority website.',
            'What is the river level right now? Check the river monitoring website.',
            'What is the weather right now? Check the weather service website.',
            'What is the water level right now? Please check the water authority website.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(len(r['frame']['operations']), 2)
                self.assertEqual(r['frame']['relations'], [{'kind': 'same_artifact_support', 'from': 'op1', 'to': 'op2'}])
                self.assertEqual(r['decision']['reason'], 'external_live_lookup')
                self.assertEqual(len(r['relation_evidence']), 1)
                for name in ['question', 'method']:
                    s = r['relation_evidence'][0][name]
                    self.assertEqual(text[s['start']:s['end']], s['text'])

    def test_unrelated_lookups_remain_separate(self):
        for text in [
            'What is the water level right now? Check the cinema website.',
            'What is the water level right now? Check the weather service website.',
            'What is the water level right now? Check the river authority website for ticket prices.',
            'What is the water level right now? Check another river authority website.',
            'What is the water level right now? Independently check the river authority website.',
            'What is the water level right now? Separately, check the river authority website.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['relation_evidence'], [])
                self.assertFalse(any(x['kind'] == 'same_artifact_support' for x in r['frame']['relations']))

    def test_no_support_for_two_commands_or_reversed_order(self):
        for text in [
            'Check the river website. Check the water authority website.',
            'Check the river authority website. What is the water level right now?',
        ]:
            with self.subTest(text=text):
                self.assertEqual(analyze(text)['relation_evidence'], [])

    def test_negated_and_deferred_actions_are_not_methods(self):
        text = 'What is the water level right now? Check the river authority website.'
        ops = analyze(text)['frame']['operations']
        for field, value in [('negated', True), ('commitment', 'deferred'), ('role', 'content')]:
            with self.subTest(field=field):
                changed = copy.deepcopy(ops)
                changed[1][field] = value
                self.assertIsNone(live_question_method(text, *changed))
        r = analyze('What is the water level right now? Do not check the river authority website.')
        self.assertEqual(r['relation_evidence'], [])

    def test_intervening_instruction_does_not_create_support(self):
        r = analyze('What is the water level right now? Do not send a message; check the river authority website.')
        self.assertEqual(r['relation_evidence'], [])

    def test_source_data_is_not_linked_as_requested_operations(self):
        r = analyze('Summarize this. SOURCE: What is the water level right now? Check the river authority website.')
        self.assertEqual(len(r['frame']['operations']), 1)
        self.assertEqual(r['relation_evidence'], [])
        self.assertEqual(r['decision']['action'], 'proceed')


if __name__ == '__main__':
    unittest.main()
