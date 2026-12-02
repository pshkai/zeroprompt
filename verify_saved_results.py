"""Recompute saved metrics only, without provider calls or held-out inference."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'app/backend/evaluation/harness'))
from metrics import summarize
results=ROOT/'app/backend/evaluation/results-v3-run1'
manifest=json.loads((results/'results-manifest.json').read_text(encoding='utf-8'))
for name,digest in manifest['files_sha256'].items():
    assert hashlib.sha256((results/name).read_bytes()).hexdigest()==digest,'Frozen result changed: '+name
rows=[json.loads(line) for line in (results/'raw.jsonl').read_text(encoding='utf-8').splitlines()]
saved=json.loads((results/'summary.json').read_text(encoding='utf-8'))
for name in ('keyword','learned_only','hybrid'):
    decisions=[]
    for row in rows:
        decision=row['hybrid']['response']['classification'] if name=='hybrid' else row['baselines'][name]
        prediction=decision['task'] if decision['status']=='classified' else 'clarification'
        decisions.append(dict(id=row['id'],gold=row['gold'],family=row['family'],prediction=prediction))
    assert summarize(decisions)==saved[name],name+' metrics differ'
scenarios=json.loads((results/'selector-results.json').read_text(encoding='utf-8'))
assert len(scenarios)==24 and all(r['passed'] for r in scenarios)
from evaluate_connected import check_answer
for name in ('connected-release-run1','connected-release-run2'):
    folder=ROOT/'verification'/name
    protocol=json.loads((folder/'protocol.json').read_text(encoding='utf-8'))
    rows=json.loads((folder/'raw.json').read_text(encoding='utf-8'))
    saved=json.loads((folder/'summary.json').read_text(encoding='utf-8'))
    assert len(rows)==len(protocol['cases'])==20
    for case,row in zip(protocol['cases'],rows):
        assert case['id']==row['id']
        expected=case.get('expected','selected')
        success=row['http_status']==400 if expected=='invalid' else row['response'].get('status')==expected
        if case.get('slot'):success=success and row['response'].get('selected_model')==case['slot']
        assert bool(success)==row['workflow_passed']
        if 'check' in case:assert check_answer(row['response'].get('answer',''),case['check'])==row['answer_check_passed']
    assert sum(r['workflow_passed'] for r in rows)==saved['workflow_passed']
    assert sum(r['answer_check_passed'] is True for r in rows)==saved['answer_checks_passed']
print('PASS: frozen baseline metrics, 24 selector records and both connected runs recomputed from saved decisions. No inference.')
