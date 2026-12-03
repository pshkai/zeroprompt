"""HTTP checks for the single connected routing path; no provider calls."""
import json,sys,threading,unittest,urllib.request,urllib.error
from pathlib import Path
from http.server import ThreadingHTTPServer
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server

class ServerTests(unittest.TestCase):
    def setUp(self):
        self.http=ThreadingHTTPServer(('127.0.0.1',0),server.make_handler())
        self.worker=threading.Thread(target=self.http.serve_forever,daemon=True);self.worker.start()
        self.url='http://127.0.0.1:'+str(self.http.server_port)
    def tearDown(self):self.http.shutdown();self.http.server_close();self.worker.join()
    def post(self,path,body=b'{"prompt":"Write a note."}',origin=None):
        headers={'Content-Type':'application/json'}
        if origin:headers['Origin']=origin
        req=urllib.request.Request(self.url+path,data=body,headers=headers)
        try:
            with urllib.request.urlopen(req) as response:return response.status,json.load(response)
        except urllib.error.HTTPError as error:
            with error:return error.code,json.load(error)
    def test_both_route_paths_use_one_runtime(self):
        with patch.object(server,'execute',return_value={'status':'selected','answer':'mock transport check'}) as execute:
            for path in ['/route','/ui/route']:
                status,result=self.post(path);self.assertEqual(status,200);self.assertEqual(result['answer'],'mock transport check')
            self.assertEqual(execute.call_count,2)
    def test_invalid_json_and_cross_origin_never_execute(self):
        with patch.object(server,'execute') as execute:
            self.assertEqual(self.post('/route',b'{"prompt":"a","prompt":"b"}')[0],400)
            self.assertEqual(self.post('/ui/route',origin='https://example.com')[0],403)
            self.assertEqual(self.post('/constraints')[0],404)
            execute.assert_not_called()
    def test_health_and_interface(self):
        with urllib.request.urlopen(self.url+'/health') as response:
            health=json.load(response);self.assertEqual(health['version'],'exam-1.3')
        with urllib.request.urlopen(self.url+'/') as response:
            self.assertIn(b'pshkai.business@gmail.com',response.read())

if __name__=='__main__':unittest.main()
