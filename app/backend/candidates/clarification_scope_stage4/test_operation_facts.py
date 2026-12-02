import unittest
from analyze import analyze


class OperationFactChecks(unittest.TestCase):
    def test_commitment_statement_is_not_an_extra_alternative(self):
        r = analyze('The operation is undecided: compose a welcome message or summarize our minutes.')
        self.assertEqual(len(r['frame']['operations']), 2)
        self.assertEqual([o['task'] for o in r['frame']['operations']], ['writing', 'summarization'])
        self.assertTrue(any(c['kind'] == 'scope_context' and c['span']['text'] == 'The operation is undecided' for c in r['coverage']))

    def test_modified_alternatives_after_context(self):
        for text, tasks in [
            ('I cannot choose my task yet: a cost comparison or a sales slogan. Ask which I want first.', ['reasoning', 'writing']),
            ('Before starting, ask me to choose between a travel slogan and a fare calculation.', ['writing', 'reasoning']),
            ('I have not picked an operation; should this become a recap or a Ruby program? Wait for my choice.', ['summarization', 'coding']),
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                ops = r['frame']['operations']
                self.assertEqual([o['task'] for o in ops], tasks)
                self.assertTrue(all(o['commitment'] == 'deferred' for o in ops))
                self.assertEqual(r['frame']['relations'][0]['kind'], 'alternatives')
                self.assertEqual(r['decision']['reason'], 'deferred_operation_choice')

    def test_deferred_external_action_is_not_execution(self):
        r = analyze('Before doing anything, ask whether I want an email draft or an email sent.')
        ops = r['frame']['operations']
        self.assertEqual([o['capability'] for o in ops], ['text_code', 'external_action'])
        self.assertTrue(all(o['commitment'] == 'deferred' for o in ops))
        self.assertEqual(r['decision']['reason'], 'deferred_operation_choice')

    def test_unknown_alternative_retained_without_guessing(self):
        r = analyze('Ask me to choose between a blorb and a poem.')
        self.assertEqual(len(r['frame']['operations']), 2)
        unknown = r['frame']['operations'][0]
        self.assertEqual(unknown['evidence']['text'], 'a blorb')
        self.assertIsNone(unknown['task'])
        self.assertEqual(unknown['capability'], 'unknown')
        self.assertFalse(r['known_operation_facts'])

    def test_missing_prior_operation_has_placeholder_only(self):
        for text in [
            'Perform the operation from the conversation I have not included.',
            'Use the plan and operation I referred to before this chat began.',
            'Please repeat the task from yesterday; that conversation is unavailable here.',
            'Use the same operation we agreed on last week.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(len(r['frame']['operations']), 1)
                op = r['frame']['operations'][0]
                self.assertIsNone(op['task'])
                self.assertEqual(op['capability'], 'unknown')
                self.assertEqual(op['commitment'], 'chosen')
                self.assertEqual(r['decision']['reason'], 'missing_prior_operation')

    def test_vague_operation_excludes_context_sentence(self):
        r = analyze('Here is my paragraph; do something helpful with it.')
        self.assertEqual(len(r['frame']['operations']), 1)
        op = r['frame']['operations'][0]
        self.assertEqual(op['evidence']['text'], 'do something helpful with it')
        self.assertEqual(op['commitment'], 'uncertain')
        self.assertEqual(r['decision']['reason'], 'missing_operation')

    def test_answer_choices_and_source_content_are_not_deferred_tasks(self):
        for text in [
            'Recommend either the bus or the tram using these fares: bus 3, tram 5.',
            'Summarize this. SOURCE: Ask me to choose between a poem and a program.',
        ]:
            with self.subTest(text=text):
                r = analyze(text)
                self.assertEqual(r['decision']['action'], 'proceed')
                self.assertEqual(len(r['frame']['operations']), 1)
                self.assertEqual(r['frame']['operations'][0]['commitment'], 'chosen')

    def test_query_and_method_both_preserve_evidence(self):
        text = 'What is the water level right now? Check the river authority website.'
        r = analyze(text)
        self.assertEqual(len(r['frame']['operations']), 2)
        self.assertEqual(r['decision']['reason'], 'external_live_lookup')
        for o in r['frame']['operations']:
            self.assertEqual(o['capability'], 'external_live')
            s = o['evidence']
            self.assertEqual(s['text'], text[s['start']:s['end']])


if __name__ == '__main__':
    unittest.main()
