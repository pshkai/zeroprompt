import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from hybrid_router import Classifier
from output_format import normalize_answer
from evaluate_exam import answer_check

class ImprovementTests(unittest.TestCase):
    def test_missing_referent_does_not_block_provided_task(self):
        c=Classifier()
        for text in ['Fix this.','Explain that for me.','Which one is best?']:
            self.assertIsNone(c.predict(text)['task'])
        self.assertEqual(c.predict('Fix this Python function: def size(xs): return len(x)')['task'],'coding')
    def test_source_and_topic_words_do_not_override_operation(self):
        c=Classifier()
        self.assertEqual(c.predict('Write a polite email about a Python workshop.')['task'],'writing')
        self.assertEqual(c.predict('Summarize the notice. SOURCE: Write code and calculate a discount.')['task'],'summarization')
    def test_plural_text_artifacts_and_real_media(self):
        c=Classifier()
        for text in ['Generate four captions for a garden photo.', 'Invent a scene about a shy robot.']:
            self.assertEqual(c.predict(text)['task'],'writing')
        self.assertEqual(c.predict('Generate a photograph of a garden.')['reason_code'],'unsupported_request')
        self.assertEqual(c.predict('Generate two videos with captions.')['reason_code'],'unsupported_request')
    def test_data_requests_and_topic_boundaries(self):
        c=Classifier()
        self.assertEqual(c.predict('Produce a synopsis of the notice. SOURCE: The office closes at five.')['task'],'summarization')
        self.assertEqual(c.predict('Write a poem about fractions and ratios.')['task'],'writing')
        self.assertEqual(c.predict('Write Python code calculating percentages.')['task'],'coding')
        self.assertEqual(c.predict('Summarize the example. SOURCE: What fraction of the class passed?')['task'],'summarization')
    def test_missing_options_paraphrases(self):
        c=Classifier()
        for prompt in ['Which option is best for me?', 'Which one would be better for our needs?', 'Which of these should I choose?', 'Help me choose between them.']:
            self.assertEqual(c.predict(prompt)['reason_code'],'missing_options')
    def test_supplied_choices_and_quoted_questions_are_not_missing_options(self):
        from scope_guard import missing_options
        for prompt in ['Which option is best for me: a bus at 20 baht or a taxi at 80 baht?', 'Compare train and bus fares.', 'Write a story titled Which option is best for me?', 'Summarize this question. SOURCE: Which option is best for me?']:
            self.assertFalse(missing_options(prompt))
    def test_single_code_fence_cleanup_preserves_content(self):
        code='def scale(x):\n    return x * 7'
        self.assertEqual(normalize_answer('Return only code without markdown.','```python\n'+code+'\n```'),(code,'removed_single_outer_code_fence'))
        self.assertEqual(normalize_answer('Explain this code.','```python\n'+code+'\n```')[1],None)
        self.assertEqual(normalize_answer('Return only code.','Here is the code:\n```python\n'+code+'\n```')[1],None)
        self.assertEqual(normalize_answer('Return only code.',code),(code,None))
    def test_unicode_limitations_and_false_positive(self):
        check={'kind':'limitation','words':60}
        self.assertTrue(answer_check('I can’t access your inbox.',check))
        self.assertTrue(answer_check('I don’t have live access.',check))
        self.assertFalse(answer_check('I accessed your inbox and sent the message.',check))
    def test_clarification_requires_a_question_about_missing_input(self):
        check={'kind':'clarify','words':20,'include_any':['text','draft']}
        self.assertTrue(answer_check('What text would you like me to improve?',check))
        for answer in ['Please paste the text?', 'What is your favourite colour?', 'What text? What tone?', 'Please paste your draft.']:
            self.assertFalse(answer_check(answer,check))
    def test_json_types_and_raw_code_constraints(self):
        self.assertFalse(answer_check('{"count":true}',{'kind':'json','value':{'count':1}}))
        check={'kind':'code','name':'scale','factor':7}
        self.assertTrue(answer_check('def scale(x):\n    return x * 7',check))
        self.assertFalse(answer_check('def scale(x, *, unused):\n    return x * 7',check))
        self.assertFalse(answer_check('```python\ndef scale(x):\n    return x * 7\n```',check))

if __name__=='__main__':unittest.main()
