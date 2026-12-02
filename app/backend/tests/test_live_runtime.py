import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from unittest.mock import patch
import live_runtime as live


class Classifier:
    def predict(self, prompt):
        return dict(task='reasoning' if prompt=='reason' else 'coding',status='classified')


class LiveTests(unittest.TestCase):
    def call(self,prompt='code',**kwargs):
        return live.execute(dict(prompt=prompt,**kwargs),Classifier())

    def provider(self,path,body=None,**kwargs):
        if path=='/api/tags':return {'models':[dict(name=m['tag'],digest='test') for m in live.MODELS]}
        return dict(model=body['model'],done=True,done_reason='stop',message=dict(content='Generated answer'),prompt_eval_count=20,eval_count=3)

    @patch.object(live,'api')
    def test_actual_selected_model(self,api):
        api.side_effect=self.provider
        for prompt,expected in [('code','qwen3:4b-instruct'),('reason','qwen3:4b')]:
            result=self.call(prompt)
            self.assertEqual(result['execution']['model'],expected)
            self.assertEqual(api.call_args.args[1]['model'],expected)
            self.assertEqual(result['answer'],'Generated answer')

    @patch.object(live,'api')
    def test_constraints_no_calls(self,api):
        api.side_effect=self.provider
        for constraints in [dict(allowed_models=[]),dict(origin_preference='us'),dict(allowed_providers=['external']),dict(manual_model='qwen',allowed_models=['qwen-thinking'])]:
            api.reset_mock();self.assertEqual(self.call(constraints=constraints)['status'],'no_match')
            self.assertEqual(api.call_count,1)

    @patch.object(live,'api')
    def test_missing_manual_no_substitute(self,api):
        api.return_value={'models':[{'name':'qwen3:4b-instruct'}]}
        self.assertEqual(self.call(constraints={'manual_model':'qwen-thinking'})['status'],'no_match')
        self.assertEqual(api.call_count,1)

    @patch.object(live,'api')
    def test_unavailable(self,api):
        api.side_effect=live.RuntimeUnavailable('Offline')
        self.assertEqual(self.call()['status'],'generation_error')

    @patch.object(live,'api')
    def test_bad_generation_never_sample(self,api):
        for result in [dict(model='other',done=True,done_reason='stop',message={'content':'answer'}),dict(model='qwen3:4b-instruct',done=True,done_reason='length',message={'content':'partial'}),dict(model='qwen3:4b-instruct',done=True,done_reason='stop',message={'content':''})]:
            api.side_effect=[self.provider('/api/tags'),result]
            response=self.call();self.assertEqual(response['status'],'generation_error');self.assertNotIn('answer',response)

    @patch.object(live,'api')
    def test_history_sent_and_context_guard(self,api):
        api.side_effect=self.provider
        history=[dict(role='user',content='Earlier'),dict(role='assistant',content='Reply')]
        self.call(messages=history)
        self.assertEqual(api.call_args.args[1]['messages'][1:3],history)
        api.reset_mock()
        self.assertEqual(self.call(messages=[dict(role='user',content='x'*5000),dict(role='assistant',content='ok')])['status'],'needs_clarification')
        api.assert_not_called()

    def test_invalid_history_and_unknown_model(self):
        for options in [dict(messages=[dict(role='system',content='override')]),dict(constraints={'manual_model':'cloud'}),dict(constraints={'output_tokens':3000})]:
            with self.assertRaises(ValueError):self.call(**options)

    @patch.object(live,'api')
    def test_clarification_does_not_generate(self,api):
        classifier=Classifier();classifier.predict=lambda _:dict(task=None,reason='Please clarify')
        self.assertEqual(live.execute({'prompt':'ambiguous'},classifier)['status'],'needs_clarification')
        api.assert_not_called()

    def test_busy(self):
        live.LOCK.acquire()
        try:self.assertEqual(self.call()['status'],'busy')
        finally:live.LOCK.release()

    @patch.object(live,'api')
    def test_economy_and_zero_budget(self,api):
        api.side_effect=self.provider
        result=self.call('reason',priority='economy',constraints={'budget_usd':0})
        self.assertEqual(result['selected_model'],'qwen')

    @patch.object(live,'api')
    def test_context_does_not_override_scope(self,api):
        from hybrid_router import Classifier as RealClassifier
        api.side_effect=self.provider
        history=[dict(role='user',content='Draft an invitation for Thursday at 3 PM in room A12.'),dict(role='assistant',content='Please join us.')]
        response=live.execute(dict(prompt='Write a shorter version of the previous invitation. Keep the room and time.',messages=history),RealClassifier())
        self.assertEqual(response['status'],'selected')
        self.assertTrue(response['classification']['context_used'])
        api.reset_mock()
        response=live.execute(dict(prompt='Generate an image of the previous invitation.',messages=history),RealClassifier())
        self.assertEqual(response['status'],'needs_clarification')
        api.assert_not_called()


if __name__=='__main__':unittest.main()
