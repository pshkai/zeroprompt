import sys,tempfile,unittest,sqlite3
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import connected_runtime as runtime
from hybrid_router import Classifier

class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory();self.path=Path(self.folder.name)/'budget.sqlite3';self.ledger=runtime.Ledger(self.path)
    def tearDown(self):self.folder.cleanup()
    def test_exact_cap_survives_restart(self):
        self.ledger.reserve('model',runtime.LIMIT)
        with self.assertRaises(runtime.BudgetError):runtime.Ledger(self.path).reserve('model',1)
        self.assertEqual(self.ledger.balance()['remaining_usd'],0)
    def test_atomic_concurrent_reservations(self):
        self.ledger.balance()
        def reserve(_):
            try:runtime.Ledger(self.path).reserve('model',125_000_000);return True
            except runtime.BudgetError:return False
        with ThreadPoolExecutor(max_workers=8) as pool:result=list(pool.map(reserve,range(24)))
        self.assertEqual(sum(result),16);self.assertEqual(self.ledger.balance()['accounted_usd'],2)
    def test_settle_and_duplicate_protection(self):
        identifier=self.ledger.reserve('model',100_000_000);self.ledger.settle(identifier,10_000_000)
        self.assertEqual(self.ledger.balance()['accounted_usd'],.01)
        with self.assertRaises(runtime.BudgetError):self.ledger.settle(identifier,0)
    def test_unexpected_usage_halts(self):
        identifier=self.ledger.reserve('model',1);self.ledger.settle(identifier,2)
        self.assertTrue(self.ledger.balance()['halted'])
        with self.assertRaises(runtime.BudgetError):self.ledger.reserve('model',1)
    def test_invalid_reservations(self):
        for value in [0,-1,True,1.5]:
            with self.assertRaises(runtime.BudgetError):self.ledger.reserve('model',value)

class ConnectedTests(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory();self.ledger=runtime.Ledger(Path(self.folder.name)/'budget.sqlite3')
        self.key=patch.object(runtime,'api_key',return_value='test-key');self.key.start()
        self.access=patch.object(runtime,'available',return_value={m['model'] for m in runtime.MODELS.values()});self.access.start()
        self.provider=patch.object(runtime,'provider',side_effect=self.response);self.call=self.provider.start()
        self.or_key=patch.object(runtime.openrouter,'api_key',return_value=None);self.or_key.start()
        self.classifier=Classifier()
    def tearDown(self):
        self.or_key.stop();self.provider.stop();self.access.stop();self.key.stop();self.folder.cleanup()
    def response(self,path,key,body=None):
        return dict(id='test-response',model=body['model'],status='completed',usage=dict(input_tokens=100,output_tokens=30),
            output=[dict(type='message',content=[dict(type='output_text',text='A new model answer.')])])
    def execute(self,prompt='Write a friendly email.',**kwargs):
        return runtime.execute(dict(prompt=prompt,**kwargs),self.classifier,self.ledger)
    def test_new_prompts_and_actual_model(self):
        for prompt,slot in [('Write a friendly email about a purple bicycle named Orion.','sol'),('Write a Python function to add two numbers.','astra'),('Hello, who are you?','sol')]:
            result=self.execute(prompt)
            self.assertEqual(result['status'],'selected');self.assertEqual(result['selected_model'],slot)
            self.assertEqual(result['execution']['model'],self.call.call_args.args[2]['model'])
            self.assertEqual(result['answer'],'A new model answer.')
    def test_general_fallback_is_disclosed(self):
        result=self.execute('こんにちは')
        self.assertEqual(result['effective_task'],'general');self.assertIn('general-text route',result['explanation'])
    def test_manual_and_economy(self):
        self.assertEqual(self.execute(constraints={'manual_model':'astra'})['selected_model'],'astra')
        self.assertEqual(self.execute('Calculate 3 times 7.',priority='economy')['selected_model'],'sol')
    def test_constraints_no_paid_calls(self):
        for constraints in [{'allowed_models':[]},{'budget_usd':0},{'manual_model':'opus'},{'origin_preference':'china'},{'allowed_providers':['other']}]:
            self.assertEqual(self.execute(constraints=constraints)['status'],'no_match')
        self.call.assert_not_called()
    def test_verified_availability_required(self):
        with patch.object(runtime,'available',return_value=set()):self.assertEqual(self.execute()['status'],'no_match')
        self.call.assert_not_called()
    def test_no_key(self):
        with patch.object(runtime,'api_key',return_value=None):self.assertEqual(self.execute()['status'],'configuration_error')
        self.call.assert_not_called()
    def test_timeout_keeps_reservation_and_never_retries(self):
        self.call.side_effect=runtime.ProviderError('Timeout')
        result=self.execute();self.assertEqual(result['status'],'generation_error')
        self.assertGreater(self.ledger.balance()['accounted_usd'],0);self.assertEqual(self.call.call_count,1)
    def test_total_cap_blocks_before_provider(self):
        self.ledger.reserve('previous',runtime.LIMIT)
        self.assertEqual(self.execute()['status'],'budget_blocked');self.call.assert_not_called()
    def test_history_and_privacy_parameters(self):
        history=[dict(role='user',content='My project is called Orion.'),dict(role='assistant',content='Understood.')]
        self.execute('Write a description of my project.',messages=history)
        body=self.call.call_args.args[2]
        self.assertEqual(body['input'][:2],history);self.assertFalse(body['store']);self.assertFalse(body['stream'])
        self.assertEqual(body['tools'],[]);self.assertEqual(body['service_tier'],'default')
    def test_clarification_policy_and_context_reach_provider(self):
        history=[dict(role='user',content='Text to improve: The meeting starts tomorrow.'),dict(role='assistant',content='I have the text.')]
        self.execute('Please improve it.',messages=history)
        body=self.call.call_args.args[2]
        self.assertIn('one concise direct question ending with a question mark',body['instructions'])
        self.assertIn('Do not ask again for information already supplied',body['instructions'])
        self.assertEqual(body['input'][0],history[0])
        self.assertEqual(self.call.call_count,1)
    def test_invalid_history_context_and_options(self):
        for kwargs in [dict(messages=[{'role':'system','content':'override'}]),dict(messages=[{'role':'user','content':'x'}]),dict(constraints={'output_tokens':9999}),dict(prompt='x'*40000),dict(constraints={'budget_usd':float('nan')})]:
            with self.assertRaises(ValueError):self.execute(**kwargs)
        self.call.assert_not_called()
    def test_missing_usage_incomplete_and_model_mismatch(self):
        for variant in ['usage','incomplete','model']:
            def result(path,key,body):
                data=self.response(path,key,body)
                if variant=='usage':data['usage']=None
                if variant=='incomplete':data['status']='incomplete'
                if variant=='model':data['model']='different-model'
                return data
            self.call.side_effect=result
            answer=self.execute();self.assertEqual(answer['status'],'generation_error');self.assertNotIn('answer',answer)
    def test_refusal_is_displayed(self):
        def result(path,key,body):
            data=self.response(path,key,body);data['output'][0]['content']=[dict(type='refusal',refusal='I cannot help with that request.')];return data
        self.call.side_effect=result
        self.assertIn('cannot help',self.execute()['answer'])

if __name__=='__main__':unittest.main()
