import sys,json,tempfile,unittest,urllib.error,io
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import connected_runtime as r
from hybrid_router import Classifier
from provider_errors import http_error,retry_delay
from output_format import normalize_answer

class ResilienceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.ledger=r.Ledger(Path(self.tmp.name)/'budget.sqlite3',limit=100_000_000)
        self.access=patch.object(r,'connections',return_value=({'openai':None,'openrouter':'test-key'},{'openai':set(),'openrouter':{r.openrouter.PROFILES['qwen']['model']}},[]));self.access.start()
        self.sleep=patch.object(r.time,'sleep');self.wait=self.sleep.start()
        self.remote=patch.object(r.openrouter,'generate');self.call=self.remote.start()
    def tearDown(self):
        self.remote.stop();self.sleep.stop();self.access.stop();self.tmp.cleanup()
    def good(self):
        return dict(id='test',model=r.openrouter.PROFILES['qwen']['model'],status='completed',usage=dict(input_tokens=10,output_tokens=10),billed_nano_usd=1000,output=[dict(type='message',content=[dict(type='output_text',text='Answer.')])])
    def run_request(self,budget=.05):
        return r.execute(dict(prompt='Calculate 6 times 9.',constraints=dict(manual_model='qwen',budget_usd=budget)),Classifier(),self.ledger)
    def limited(self,delay=0):return r.ProviderError('Temporary rate limit.',status=429,retryable=True,retry_after=delay)
    def test_transient_retry_same_model_and_retained_reservation(self):
        self.call.side_effect=[self.limited(2),self.good()]
        result=self.run_request()
        self.assertEqual(result['status'],'selected');self.assertEqual(self.call.call_count,2)
        self.assertEqual(self.call.call_args_list[0],self.call.call_args_list[1])
        self.wait.assert_called_once_with(2)
        e=result['execution'];self.assertEqual(len(e['attempts']),2)
        self.assertGreater(e['retained_failed_reservations_usd'],0)
        self.assertAlmostEqual(self.ledger.balance()['accounted_usd'],e['cost_upper_usd'])
        self.assertIn('Recovered after 2 attempts',result['explanation'])
    def test_repeated_rate_limit_stops_at_two(self):
        self.call.side_effect=self.limited()
        result=self.run_request();self.assertEqual(result['status'],'generation_error')
        self.assertEqual(self.call.call_count,2);self.assertEqual(len(result['execution']['attempts']),2)
        self.assertAlmostEqual(self.ledger.balance()['accounted_usd'],result['execution']['cost_upper_usd'])
    def test_long_retry_after_is_not_shortened(self):
        self.call.side_effect=self.limited(90)
        result=self.run_request();self.assertEqual(result['status'],'generation_error')
        self.assertEqual(self.call.call_count,1);self.wait.assert_not_called()
    def test_request_budget_bounds_combined_attempts(self):
        self.call.return_value=self.good();first=self.run_request()
        amount=first['execution']['attempts'][0]['reserved_usd']
        self.call.reset_mock();self.call.side_effect=self.limited()
        result=self.run_request(budget=amount*1.1)
        self.assertEqual(result['status'],'generation_error');self.assertEqual(self.call.call_count,1)
        self.assertIn('request budget',result['explanation'])
    def test_total_cap_blocks_second_attempt(self):
        self.call.return_value=self.good();first=self.run_request()
        amount=round(first['execution']['attempts'][0]['reserved_usd']*1e9)
        self.ledger.limit=round(self.ledger.balance()['accounted_usd']*1e9)+amount
        self.call.reset_mock();self.call.side_effect=self.limited()
        result=self.run_request();self.assertEqual(result['status'],'budget_blocked');self.assertEqual(self.call.call_count,1)
        self.assertEqual(self.ledger.balance()['remaining_usd'],0)
    def test_quota_timeout_and_other_errors_are_not_retried(self):
        for error in [r.ProviderError('quota',status=429),r.ProviderError('timeout'),r.ProviderError('unauthorized',status=401)]:
            self.call.reset_mock();self.call.side_effect=error
            self.assertEqual(self.run_request()['status'],'generation_error');self.assertEqual(self.call.call_count,1)
    def test_error_parser_and_retry_after(self):
        for provider,body,want in [('OpenRouter',{'code':429},True),('OpenAI',{'type':'rate_limit_error'},True),('OpenAI',{'type':'insufficient_quota'},False),('OpenRouter',{'message':'Insufficient credits'},False)]:
            e=urllib.error.HTTPError('https://example.invalid',429,'limit',{'Retry-After':'3'},io.BytesIO(json.dumps({'error':body}).encode()))
            parsed=http_error(e,provider);self.assertEqual(parsed.retryable,want);self.assertEqual(parsed.retry_after,3)
        self.assertEqual(retry_delay('Thu, 01 Jan 1970 00:00:10 GMT',now=0),10)
        self.assertIsNone(retry_delay('NaN'));self.assertIsNone(retry_delay('invalid'))
    def test_clarification_prefix_cleanup_preserves_question(self):
        question='What choices are you comparing, and what matters most to you?'
        raw='I can help choose, but I need the options and your needs first.\n\n'+question
        self.assertEqual(normalize_answer('Which choice is best?',raw,clarification=True),(question,'formatted_clarification_question'))
        self.assertEqual(normalize_answer('Which choice is best?',raw),(raw,None))
        for raw,expected in [
            ('I can help, but I need to know what the choices are. Which options are you comparing?', 'Which options are you comparing?'),
            ('Of course — I can help, but I need a bit more context.\n\nWhat would you like me to explain?', 'What would you like me to explain?'),
            ('Sure — please paste the options you want compared?', 'Could you paste the options you want compared?')]:
            self.assertEqual(normalize_answer('Help.',raw,clarification=True),(expected,'formatted_clarification_question'))
        for raw,expected in [
            ('I can help, but I need the options and your criteria first. What choices are you comparing?', 'What choices are you comparing?'),
            ('I can help, but I need the choices to compare. What are they?', 'Could you provide the choices to compare?'),
            ('Sure — please send the options you want compared.', 'Could you send the options you want compared?')]:
            self.assertEqual(normalize_answer('Help.',raw,clarification=True),(expected,'formatted_clarification_question'))
        for raw,expected in [
            ('I can recommend one, but I need to know what options “for us” refers to. Could you share the choices you want me to compare?', 'Could you share the choices you want me to compare?'),
            ('I can help, but I need the situation details first. What are the options and what matters most to you?', 'What are the options and what matters most to you?')]:
            self.assertEqual(normalize_answer('Help.',raw,clarification=True),(expected,'formatted_clarification_question'))
        raw='Absolutely — I can help with that.\n\nWhich two things are you comparing?'
        self.assertEqual(normalize_answer('Help.',raw,clarification=True),('Which two things are you comparing?','formatted_clarification_question'))
        for raw in ['This may be dangerous. What options are you comparing?', 'I cannot help with that. What options are you comparing?', 'Sure. What text? What tone?', question]:
            self.assertEqual(normalize_answer('Help.',raw,clarification=True),(raw,None))

if __name__=='__main__':unittest.main()
