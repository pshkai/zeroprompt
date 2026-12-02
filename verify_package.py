"""Verify one exam release locally, without credentials or paid requests."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
manifest=ROOT/'package-manifest.json'
if manifest.exists():
    for name,expected in json.loads(manifest.read_text()).items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,'Changed package file: '+name
from verify_saved_results import verify
verify()
result=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','backend/tests','-v'],cwd=ROOT/'app',capture_output=True,text=True,encoding='utf-8',errors='replace')
if result.returncode:
    print(result.stdout+result.stderr);raise SystemExit(result.returncode)
print(result.stderr.strip().splitlines()[-3:])
print('PASS: exam release integrity, saved results and offline application tests. No API generation.')
