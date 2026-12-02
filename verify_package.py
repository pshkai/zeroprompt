"""Offline package/unit checks. No generation, model downloads or held-out inference."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
manifest=ROOT/'package-manifest.json'
if manifest.exists():
    for name,expected in json.loads(manifest.read_text()).items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=expected:
            raise SystemExit('Changed package file: '+name)
frozen=ROOT/'app/backend/evaluation/frozen-v3'
frozen_manifest=json.loads((frozen/'manifest.json').read_text(encoding='utf-8'))
# Historical snapshots remain byte-identical. The live server and interface
# intentionally differ, so do not pass this release off as the frozen system.
for name,expected in frozen_manifest['files_sha256'].items():
    if hashlib.sha256((frozen/'files'/name).read_bytes()).hexdigest()!=expected:
        raise SystemExit('Historical snapshot changed: '+name)
    if name not in ('backend/server.py','dist/app.js','dist/index.html'):
        if hashlib.sha256((ROOT/'app'/name).read_bytes()).hexdigest()!=expected:
            raise SystemExit('Preserved component changed: '+name)
checks=[['-m','unittest','discover','-s','backend/tests','-v'],
        ['-m','unittest','discover','-s','backend/evaluation/harness','-p','test_harness.py','-v']]
out=ROOT/'verification';out.mkdir(exist_ok=True)
for index,check in enumerate(checks,1):
    result=subprocess.run([sys.executable,'-B',*check],cwd=ROOT/'app',capture_output=True,text=True,encoding='utf-8',errors='replace')
    (out/f'local-check-{index}.log').write_text(result.stdout+result.stderr,encoding='utf-8')
    if result.returncode:raise SystemExit('FAIL: see verification/local-check-'+str(index)+'.log')
subprocess.run([sys.executable,'-B',str(ROOT/'verify_saved_results.py')],check=True)
print('PASS: package integrity, preserved frozen snapshots, application tests and harness tests. No held-out inference or provider generation was run.')
