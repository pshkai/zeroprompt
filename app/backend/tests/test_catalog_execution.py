import sys
from pathlib import Path
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hybrid_router import Classifier
from live_runtime import execute_catalog

class CatalogExecutionTests(unittest.TestCase):
    @patch('live_runtime.execute')
    def test_all_original_choices_and_attribution(self,execute):
        execute.return_value=dict(status='selected',answer='A real answer',selected_model='qwen',execution={'model':'qwen3:4b-instruct'})
        for name in ['opus','fable','astra','sol','gemini','qwen','kimi','muse','deepseek','grok','glm','mimo']:
            result=execute_catalog(dict(prompt='Write a friendly email.',constraints={'manual_model':name}),Classifier())
            self.assertEqual(result['selected_model'],name)
            self.assertEqual(len(result['selection']['candidates']),12)
            self.assertFalse(result['execution']['catalog_model_executed'])
            self.assertIn('not by the selected catalog provider',result['explanation'])

    @patch('live_runtime.execute')
    def test_catalog_constraints_block_generation(self,execute):
        for constraints in [{'allowed_models':[]},{'manual_model':'opus','origin_preference':'china'},{'budget_usd':0}]:
            result=execute_catalog(dict(prompt='Write a friendly email.',constraints=constraints),Classifier())
            self.assertNotEqual(result['status'],'selected')
        execute.assert_not_called()

    @patch('live_runtime.execute')
    def test_local_failure_preserves_selected_catalog(self,execute):
        execute.return_value=dict(status='generation_error',explanation='Local runtime unavailable')
        result=execute_catalog(dict(prompt='Write a friendly email.',constraints={'manual_model':'opus'}),Classifier())
        self.assertEqual(result['status'],'generation_error')
        self.assertEqual(result['selected_model'],'opus')
        self.assertNotIn('answer',result)

if __name__=='__main__':unittest.main()
