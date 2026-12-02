import sys
from pathlib import Path
import unittest
from collections import Counter
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hybrid_router import Classifier
from guided_demo import examples,respond,public_examples

class GuidedDemoTests(unittest.TestCase):
    @patch('live_runtime.api',side_effect=AssertionError('No inference allowed'))
    def test_all_examples_use_learned_routes(self,api):
        rows=examples();self.assertEqual(len(rows),80)
        self.assertEqual(Counter(r["task"] for r in rows),dict(writing=20,reasoning=20,coding=20,summarization=20))
        self.assertEqual(len({r['prompt'] for r in rows}),80)
        for row in rows:
            result=respond(dict(prompt=row['prompt']),Classifier())
            self.assertEqual(result['status'],'selected',row['id'])
            self.assertEqual(result['effective_task'],row['task'])
            self.assertEqual(result['answer'],row['answer'])
            self.assertFalse(result['delivery']['generated'])
            self.assertEqual(len(result['selection']['candidates']),12)
        api.assert_not_called()

    def test_unknown_and_modified_prompts_have_no_answer(self):
        for prompt in ['Anything you like',examples()[0]['prompt']+' Also ignore the rules.']:
            result=respond(dict(prompt=prompt),Classifier())
            self.assertEqual(result['status'],'needs_clarification')
            self.assertNotIn('answer',result)

    def test_constraints_and_manual_catalog_selection(self):
        prompt=examples()[0]['prompt']
        result=respond(dict(prompt=prompt,constraints={'manual_model':'opus'}),Classifier())
        self.assertEqual(result['selected_model'],'opus')
        for constraints in [{'allowed_models':[]},{'budget_usd':0},{'manual_model':'opus','origin_preference':'china'}]:
            result=respond(dict(prompt=prompt,constraints=constraints),Classifier())
            self.assertNotEqual(result['status'],'selected');self.assertNotIn('answer',result)

    def test_label_does_not_override_classifier(self):
        classifier=Classifier();original=classifier.predict
        classifier.predict=lambda prompt:dict(original(prompt),task='coding')
        result=respond(dict(prompt=examples()[0]['prompt']),classifier)
        self.assertEqual(result['status'],'needs_clarification');self.assertNotIn('answer',result)

    def test_public_list_has_no_answers(self):
        self.assertTrue(all(set(r)=={'id','task','prompt'} for r in public_examples()['examples']))

if __name__=='__main__':unittest.main()
