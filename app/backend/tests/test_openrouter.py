import sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import connected_runtime as r
from hybrid_router import Classifier

class OpenRouterTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.patches=[patch.object(r,'STATE',self.root),patch.object(r,'api_key',return_value='openai-test'),
            patch.object(r.openrouter,'api_key',return_value='router-test'),
            patch.object(r,'available',return_value={m['model'] for m in r.MODELS.values()}),
            patch.object(r.openrouter,'available',return_value={m['model'] for m in r.openrouter.PROFILES.values()})]
        for p in self.patches:p.start()
        self.remote=patch.object(r.openrouter,'provider',side_effect=self.response);self.call=self.remote.start()
        self.direct=patch.object(r,'provider',side_effect=AssertionError('Unexpected OpenAI call'));self.direct.start()
    def tearDown(self):
        self.remote.stop();self.direct.stop()
        for p in reversed(self.patches):p.stop()
        self.temp.cleanup()
    def response(self,path,key,body=None):
        return dict(id='test',model=body['model'],usage=dict(prompt_tokens=100,completion_tokens=10,cost=.0001),
            choices=[dict(finish_reason='stop',message=dict(content='Fresh answer.'))])
    def run_prompt(self,**constraints):
        return r.execute(dict(prompt='Write a short welcome email.',constraints=constraints),Classifier())
    def test_each_non_gpt_slot_uses_exact_id_and_separate_key(self):
        for slot,m in r.openrouter.PROFILES.items():
            result=self.run_prompt(manual_model=slot,budget_usd=1)
            self.assertEqual(result['status'],'selected',result)
            self.assertEqual(result['execution']['provider'],'openrouter')
            path,key,body=self.call.call_args.args
            self.assertEqual(path,'/chat/completions');self.assertEqual(key,'router-test')
            self.assertEqual(body['model'],m['model']);self.assertFalse(body['provider']['allow_fallbacks'])
            self.assertEqual(body['provider']['max_price']['request'],0)
            self.assertEqual(body['max_tokens'],500)
            self.assertEqual('reasoning' in body,m.get('disable_reasoning',False))
        self.assertEqual(r.Ledger().balance()['accounted_usd'],0)
    def test_separate_caps_and_restart(self):
        r.router_ledger().reserve('prior',1_000_000_000)
        self.assertEqual(self.run_prompt(manual_model='qwen')['status'],'budget_blocked')
        self.call.assert_not_called()
        self.assertEqual(r.router_ledger().balance()['remaining_usd'],0)
        self.assertEqual(r.Ledger().balance()['remaining_usd'],2)
    def test_concurrent_one_dollar_cap(self):
        r.router_ledger().balance()
        def reserve(_):
            try:r.router_ledger().reserve('m',100_000_000);return True
            except r.BudgetError:return False
        with ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(reserve,range(20)))
        self.assertEqual(sum(results),10)
    def test_constraints_and_no_substitution(self):
        for constraints in [dict(manual_model='qwen',origin_preference='us'),dict(manual_model='opus',allowed_providers=['openai']),dict(manual_model='qwen',budget_usd=0)]:
            self.assertEqual(self.run_prompt(**constraints)['status'],'no_match')
        self.call.assert_not_called()
    def test_missing_router_key_keeps_gpt_catalog(self):
        with patch.object(r.openrouter,'api_key',return_value=None):
            self.assertEqual(self.run_prompt(manual_model='qwen')['status'],'no_match')
            c=r.catalog();self.assertEqual(sum(m['connected'] for m in c['models']),2)
    def test_timeout_retains_reservation(self):
        self.call.side_effect=r.ProviderError('timeout')
        self.assertEqual(self.run_prompt(manual_model='qwen')['status'],'generation_error')
        self.assertGreater(r.router_ledger().balance()['accounted_usd'],0)
        self.assertEqual(self.call.call_count,1)
    def test_mismatched_model_and_truncation_withhold_answer(self):
        for variant in ('identity','length'):
            def response(path,key,body):
                result=self.response(path,key,body)
                if variant=='identity':result['model']='another/model'
                else:result['choices'][0]['finish_reason']='length'
                return result
            self.call.side_effect=response
            self.assertEqual(self.run_prompt(manual_model='qwen')['status'],'generation_error')
    def test_missing_cost_retains_reservation(self):
        def response(path,key,body):
            result=self.response(path,key,body);del result['usage']['cost'];return result
        self.call.side_effect=response
        result=self.run_prompt(manual_model='qwen')
        row=next(x for x in result['selection']['candidates'] if x['id']=='qwen')
        self.assertEqual(result['execution']['cost_upper_usd'],row['estimated_cost_usd'])
    def test_overrun_halts_further_calls(self):
        def response(path,key,body):
            result=self.response(path,key,body);result['usage']['cost']=.1;return result
        self.call.side_effect=response
        self.run_prompt(manual_model='qwen')
        self.assertTrue(r.router_ledger().balance()['halted'])
        self.assertEqual(self.run_prompt(manual_model='qwen')['status'],'budget_blocked')

if __name__=='__main__':unittest.main()
