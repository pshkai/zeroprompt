"""Broader fixed development validation; never loads frozen requests for inference."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
BACKEND=HERE.parents[1]
CANDIDATE=HERE.parent/'clarification_v4'
sys.path.insert(0,str(CANDIDATE))
from router import route as candidate_route
from scope import check_scope as candidate_guard
from scope_guard import check_scope as original_guard
from selector import route_request


def read(path): return json.loads(path.read_text(encoding='utf-8'))
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    protocol=read(HERE/'protocol.json')
    if digest(HERE/'cases.json')!=protocol['cases_sha256']: raise ValueError('Validation cases changed')
    if digest(CANDIDATE/'manifest.json')!=protocol['candidate_manifest_sha256']: raise ValueError('Candidate binding changed')
    for name,value in read(CANDIDATE/'manifest.json')['files_sha256'].items():
        if digest(CANDIDATE/name)!=value: raise ValueError('Candidate changed: '+name)
    for name,value in protocol['review_files_sha256'].items():
        if digest(HERE/name)!=value: raise ValueError('Review or harness changed: '+name)
    for folder in ['clarification_v2','clarification_v3','clarification_v2_validation']:
        root=HERE.parent/folder
        for name,value in read(root/'manifest.json')['files_sha256'].items():
            if digest(root/name)!=value: raise ValueError('Historical evidence changed: '+folder+'/'+name)
    frozen=BACKEND/'evaluation/frozen-v3'
    for name,value in read(frozen/'manifest.json')['files_sha256'].items():
        if digest(BACKEND.parent/name)!=value or digest(frozen/'files'/name)!=value:
            raise ValueError('Frozen input or UI changed: '+name)
    results=BACKEND/'evaluation/results-v3-run1'
    for name,value in read(results/'results-manifest.json')['files_sha256'].items():
        if digest(results/name)!=value: raise ValueError('Frozen results changed: '+name)
    return dict(cases_sha256=digest(HERE/'cases.json'),candidate_manifest_sha256=digest(CANDIDATE/'manifest.json'),
                frozen_manifest_sha256=digest(frozen/'manifest.json'),results_manifest_sha256=digest(results/'results-manifest.json'))


def main():
    binding=verify()
    out=HERE/'run1'
    out.mkdir(exist_ok=False)
    cases=read(HERE/'cases.json')['cases']
    rows=[]
    with (out/'raw.jsonl').open('x',encoding='utf-8') as file:
        for case in cases:
            row=dict(case,results={})
            for name,guard,route in [('original',original_guard,lambda r:route_request(r,catalog=True)),('candidate',candidate_guard,candidate_route)]:
                try:
                    g=guard(case['prompt']);response=route({'prompt':case['prompt']})
                    guard_action='clarify' if g else 'proceed'
                    expected=case['expected_guard']
                    full_correct=(response['status']=='needs_clarification' and response['selected_model'] is None) if expected=='clarify' else (response['status']=='selected' and response['effective_task']==case['gold'])
                    row['results'][name]=dict(guard=g,guard_action=guard_action,guard_correct=guard_action==expected,
                                               full_correct=full_correct,response=response,error=None)
                except Exception as e:
                    row['results'][name]=dict(error=f'{type(e).__name__}: {e}',guard_action='error',guard_correct=False,full_correct=False)
            rows.append(row);file.write(json.dumps(row)+'\n');file.flush()
    summary={}
    for name in ['original','candidate']:
        supported=[r for r in rows if r['expected_guard']=='proceed'];challenges=[r for r in rows if r['expected_guard']=='clarify']
        summary[name]=dict(guard_correct=sum(r['results'][name]['guard_correct'] for r in rows),total=len(rows),
            challenge_guard_caught=sum(r['results'][name]['guard_action']=='clarify' for r in challenges),challenges=len(challenges),
            supported_guard_blocked=sum(r['results'][name]['guard_action']=='clarify' for r in supported),supported=len(supported),
            full_correct=sum(r['results'][name]['full_correct'] for r in rows),
            full_supported_correct=sum(r['results'][name]['full_correct'] for r in supported),
            full_challenge_correct=sum(r['results'][name]['full_correct'] for r in challenges),
            errors=sum(r['results'][name]['error'] is not None for r in rows),
            by_category={g:dict(n=sum(r['gold']==g for r in rows),guard_correct=sum(r['results'][name]['guard_correct'] for r in rows if r['gold']==g),full_correct=sum(r['results'][name]['full_correct'] for r in rows if r['gold']==g)) for g in sorted({r['gold'] for r in rows})})
    new_blocks=[r['id'] for r in rows if r['expected_guard']=='proceed' and r['results']['original']['guard_action']=='proceed' and r['results']['candidate']['guard_action']=='clarify']
    thresholds=read(HERE/'protocol.json')['promotion_screen']
    c,b=summary['candidate'],summary['original']
    screen=dict(recall_pass=c['challenge_guard_caught']/c['challenges']>=thresholds['challenge_guard_recall_min'],
                new_blocks_pass=len(new_blocks)<=thresholds['new_supported_guard_blocks_max'],
                full_correct_pass=c['full_correct']>=b['full_correct'],no_errors=c['errors']==b['errors']==0)
    summary['new_supported_guard_blocks']=new_blocks
    summary['screen']=screen;summary['promotion_screen_passed']=all(screen.values())
    post=verify()
    if post!=binding: raise ValueError('Protected files changed during run')
    report=dict(kind='separate_development_validation_not_final_evaluation',finished_at_utc=datetime.now(timezone.utc).isoformat(),
                pre_binding=binding,post_binding=post,router_tuned=False,integrated=False,heldout_rerun=False,summary=summary)
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__': main()
