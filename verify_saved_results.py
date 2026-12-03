"""Verify saved current-release results without new inference or API calls."""
import json
from evaluate_exam import ROOT,digest,summarize_intents,summarize_live,answer_check

def verify():
    m=json.loads((ROOT/'evaluation/manifest.json').read_text())
    assert digest(ROOT/'evaluation/protocol.json')==m['protocol_sha256']
    assert digest(ROOT/'evaluate_exam.py')==m['harness_sha256']
    # Runtime/data must match the evaluated files. Documentation may be refreshed.
    for name,expected in m['source_sha256'].items():
        if name.startswith('app/backend/') and name.endswith(('.py','.json')):
            assert digest(ROOT/name)==expected,'Evaluated runtime changed: '+name
    from output_format import normalize_answer
    for name,expected in m.get('provider_run_source_sha256',{}).items():
        if name!='app/backend/output_format.py':assert digest(ROOT/name)==expected
    p=json.loads((ROOT/'evaluation/protocol.json').read_text(encoding='utf-8'))
    a=json.loads((ROOT/'evaluation/intent.json').read_text(encoding='utf-8'))
    b=json.loads((ROOT/'evaluation/live.json').read_text(encoding='utf-8'))
    assert a['protocol_sha256']==b['protocol_sha256']==m['protocol_sha256']
    assert len(a['rows'])==len(p['intent_cases'])==28
    for c,row in zip(p['intent_cases'],a['rows']):
        assert (c['id'],c['prompt'],c['gold'])==(row['id'],row['prompt'],row['gold'])
        assert row['prediction']==(row['classification'].get('task') or 'general')
    assert summarize_intents(a['rows'])==a['summary']
    assert b['complete'] and len(b['rows'])==len(p['live_cases'])==25
    for c,row in zip(p['live_cases'],b['rows']):
        assert c==row['case']
        passed=row['response'].get('status')==c.get('expected','selected')
        if c.get('slot'):passed=passed and row['response'].get('selected_model')==c['slot']
        assert bool(passed)==row['workflow_passed']
        if row['response'].get('status')=='selected' and b.get('postprocessing_replayed'):
            response=row['response'];execution=response['execution'];raw=execution['provider_answer']
            normalized,label=normalize_answer(row['request']['prompt'],raw,clarification=not row['request'].get('messages') and response['classification'].get('reason_code') in ('missing_options','missing_intent'))
            assert normalized==response['answer'] and label==execution['output_normalization']
            assert answer_check(raw,c['check'])==row['provider_answer_passed']
        if 'check' in c:assert answer_check(row['response'].get('answer',''),c['check'])==row['answer_passed']
    assert summarize_live(b['rows'])==b['summary']
    audit=json.loads((ROOT/'evaluation/overlap-audit.json').read_text())
    excluded=set(audit['exact_unit_test_overlaps'])
    remaining=[row for row in a['rows'] if row['id'] not in excluded]
    assert len(remaining)==audit['nonoverlap_cases']
    assert sum(row['gold']==row['prediction'] for row in remaining)==audit['nonoverlap_router_correct']
    assert sum(row['gold']==row['baseline'] for row in remaining)==audit['nonoverlap_keyword_correct']
    resilience=json.loads((ROOT/'evaluation/resilience.json').read_text())
    assert len(resilience['tests'])==8 and all(t['passed'] for t in resilience['tests'])
    assert digest(ROOT/'app/backend/tests/test_resilience.py')==resilience['test_sha256']
    print('PASS: runtime hashes and 28 intent / 25 live records verified. No provider calls.')

if __name__=='__main__':verify()
