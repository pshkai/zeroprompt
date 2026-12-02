"""Rehearse fixed demonstration cases through an isolated loopback HTTP server."""
import argparse
from datetime import datetime, timezone
import hashlib
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import threading
import urllib.request

from server import make_handler, STATIC_ROOT

ROOT = Path(__file__).resolve().parent


def frontend_hashes():
    return {str(p.relative_to(STATIC_ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(STATIC_ROOT.rglob('*')) if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, help='Optional local JSON evidence file; contains only fixed demo prompts.')
    args = parser.parse_args()
    suite = json.loads((ROOT / 'demo/cases.json').read_text(encoding='utf-8'))
    before = frontend_hashes()
    server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler())
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}'
    results = []
    try:
        with urllib.request.urlopen(base + '/', timeout=10) as response:
            assert response.read() == (STATIC_ROOT / 'index.html').read_bytes()
        for case in suite['cases']:
            failures = []
            result = None
            try:
                request = urllib.request.Request(base + '/ui/route',
                    data=json.dumps(case['request']).encode('utf-8'),
                    headers={'Content-Type': 'application/json'})
                with urllib.request.urlopen(request, timeout=10) as response:
                    result = json.load(response)
                actual = {key: result.get(key) for key in ('status', 'selected_model', 'effective_task')}
                actual['reason_code'] = result['classification'].get('reason_code')
                for key, expected in case['expected'].items():
                    if actual.get(key) != expected:
                        failures.append(f'{key}: expected {expected!r}, received {actual.get(key)!r}')
                selection = result.get('selection')
                if selection:
                    if selection['profile_version'] != suite['profile_version'] or not selection['release_verified']:
                        failures.append('Catalog release was not verified as expected.')
                if result['status'] == 'selected':
                    winner = next(c for c in selection['candidates'] if c['id'] == result['selected_model'])
                    if not winner['eligible'] or winner['reasons']:
                        failures.append('Winner did not pass every constraint.')
                elif result['selected_model'] is not None:
                    failures.append('A non-selected outcome returned a winner.')
                if result['status'] == 'needs_clarification' and selection is not None:
                    failures.append('Clarification did not stop before selection.')
            except Exception as error:
                failures.append(f'{type(error).__name__}: {error}')
            passed = not failures
            results.append(dict(id=case['id'], passed=passed, failures=failures,
                                request=case['request'], expected=case['expected'], response=result))
            print(f"{'PASS' if passed else 'FAIL'} {case['id']}: "
                  f"{result.get('status') if result else 'request failed'} / "
                  f"{result.get('selected_model') if result else None}")
            for failure in failures:
                print('  ' + failure)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    unchanged = before == frontend_hashes()
    passed = sum(r['passed'] for r in results)
    report = dict(purpose=suite['purpose'], recorded_at_utc=datetime.now(timezone.utc).isoformat(),
                  transport='isolated loopback HTTP /ui/route', profile_version=suite['profile_version'],
                  passed=passed, total=len(results), frontend_unchanged=unchanged,
                  frontend_sha256=before, cases=results)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'{passed}/{len(results)} demonstration cases passed. Frontend unchanged: {unchanged}.')
    print('No provider calls or charges. Rehearsed cases are not final evaluation results.')
    return 0 if passed == len(results) and unchanged else 1


if __name__ == '__main__':
    raise SystemExit(main())
