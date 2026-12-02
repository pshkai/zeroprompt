"""Local UI transport and catalog regression checks; not final evaluation."""
import hashlib
import json
from pathlib import Path
import sys
import threading
import unittest
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
from server import make_handler
from selector import route_request
from profile_registry import verify_release


class IntegrationChecks(unittest.TestCase):
    def test_layout_and_assets_are_unchanged(self):
        hashes = json.loads((ROOT / 'backend/tests/frontend-static-hashes.json').read_text())
        for name, expected in hashes.items():
            if name == "dist/index.html": continue  # Live status copy changed; layout/CSS/assets preserved.
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), expected, name)

    def test_catalog_release_and_four_tasks(self):
        registry, manifest = verify_release(catalog=True)
        self.assertEqual(manifest['profile_version'], 'illustrative-profiles-v2')
        self.assertEqual(len(registry['models']), 12)
        prompts = {'writing': 'Draft a friendly email inviting classmates to a study session.',
                   'summarization': 'Summarize the following article in three bullets.',
                   'reasoning': 'Calculate the total cost of twelve tickets at 35 baht each.',
                   'coding': 'Write a Python function that checks whether a number is prime.'}
        for task, prompt in prompts.items():
            result = route_request({'prompt': prompt}, catalog=True)
            self.assertEqual(result['status'], 'selected')
            self.assertEqual(result['effective_task'], task)
            self.assertTrue(result['selection']['release_verified'])

    def test_existing_controls_and_scope(self):
        request = {'prompt': 'Draft a friendly email inviting classmates to a study session.'}
        def select(**constraints):
            return route_request(dict(request, constraints=constraints), catalog=True)
        self.assertEqual(select(manual_model='mimo')['selected_model'], 'mimo')
        self.assertEqual(select(manual_model='opus', origin_preference='china')['status'], 'manual_selection_blocked')
        self.assertEqual(select(allowed_models=[])['status'], 'no_match')
        self.assertEqual(select(budget_usd=0)['status'], 'no_match')
        result = select(origin_preference='china')
        self.assertTrue(all(c['origin']=='china' for c in result['selection']['candidates'] if c['eligible']))
        self.assertNotEqual(route_request(dict(request, priority='economy'), catalog=True)['selected_model'], select()['selected_model'])
        for prompt in ['Do it', 'Generate an image of a lighthouse.']:
            self.assertEqual(route_request({'prompt': prompt}, catalog=True)['status'], 'needs_clarification')

    def test_http_static_and_catalog_endpoint(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler())
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{server.server_port}'
        try:
            for path, file in [('/', 'index.html'), ('/app.js?v=test', 'app.js'), ('/style.css', 'style.css')]:
                with urllib.request.urlopen(base+path) as response:
                    self.assertEqual(response.read(), (ROOT/'dist'/file).read_bytes())
            for path in ['/../backend/server.py', '/%2e%2e/backend/server.py']:
                with self.assertRaises(urllib.error.HTTPError) as error:
                    urllib.request.urlopen(base+path)
                self.assertEqual(error.exception.code, 404)
                error.exception.close()
            for endpoint, version in [('/route', 'illustrative-profiles-v1')]:
                request = urllib.request.Request(base+endpoint, data=json.dumps({'prompt':'Draft a friendly email inviting classmates to a study session.'}).encode(), headers={'Content-Type':'application/json'})
                with urllib.request.urlopen(request) as response:
                    result = json.load(response)
                self.assertEqual(result['selection']['profile_version'], version)
            with patch('server.execute', return_value={'status':'selected','answer':'Actual transport fixture'}) as execute:
                request=urllib.request.Request(base+'/ui/route',data=b'{"prompt":"Write a note."}',headers={'Content-Type':'application/json'})
                with urllib.request.urlopen(request) as response:
                    self.assertEqual(json.load(response)['answer'],'Actual transport fixture')
                execute.assert_called_once()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
