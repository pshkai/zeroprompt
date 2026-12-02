"""Local evaluation runner. Default is verification; held-out execution is explicit."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal
import json
from http.server import ThreadingHTTPServer
from pathlib import Path
import platform
import sys
import threading
import time
import urllib.error
import urllib.request
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
EVAL, BACKEND = HERE.parent, HERE.parent.parent
sys.path.insert(0, str(BACKEND))
from integrity import verify, digest
from metrics import TASKS, correct, summarize, paired, latency, proportion
from baselines import keyword, learned_only
from oracle import audit


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def decision(classification):
    if classification.get('status')=='classified' and classification.get('task') in TASKS:
        return classification['task']
    if classification.get('status')=='needs_clarification' and classification.get('task') is None:
        return 'clarification'
    raise ValueError('Malformed classifier outcome')


class LocalAPI:
    def __enter__(self):
        from server import make_handler
        started = time.perf_counter()
        self.server = ThreadingHTTPServer(('127.0.0.1',0),make_handler())
        self.thread = threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        self.initialization_ms = (time.perf_counter()-started)*1000
        self.url = f'http://127.0.0.1:{self.server.server_port}/ui/route'
        # Explicitly avoid environment proxies even for loopback requests.
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        return self

    def call(self,prompt):
        body=dict(prompt=prompt,priority='quality',constraints=dict(budget_usd=.05,output_tokens=500,origin_preference='all',manual_model=None))
        request=urllib.request.Request(self.url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
        start=time.perf_counter()
        try:
            with self.opener.open(request,timeout=10) as response:
                result=json.load(response);status=response.status
            return dict(http_status=status,response=result,error=None,elapsed_ms=(time.perf_counter()-start)*1000)
        except Exception as error:
            return dict(http_status=getattr(error,'code',None),response=None,error=f'{type(error).__name__}: {error}',elapsed_ms=(time.perf_counter()-start)*1000)

    def __exit__(self,*_):
        self.server.shutdown();self.server.server_close();self.thread.join()


def load_cases(heldout):
    if heldout:
        root=EVAL/'frozen-v3/files/backend/evaluation'
        labels={r['id']:r['final_category'] for r in json.loads((root/'labels.v3.validated.json').read_text())['labels']}
        families={r['id']:r['family'] for r in json.loads((root/'overlap-decisions.v3.json').read_text())['records']}
        return [dict(id=r['id'],prompt=r['prompt'],gold=labels[r['id']],family=families[r['id']]) for r in json.loads((root/'requests.v3.json').read_text())['requests']]
    # Fixed already exposed development fixtures; no held-out request file is read here.
    return [dict(id='dev-'+str(i),prompt=p,gold=g,family='development') for i,(p,g) in enumerate([
        ('Draft a friendly email inviting classmates to a study session.','writing'),
        ('Summarize the following article in three bullets.','summarization'),
        ('Calculate the total cost of twelve tickets at 35 baht each.','reasoning'),
        ('Write a Python function that checks whether a number is prime.','coding'),
        ('Do it','ambiguous'),('Generate an image of a lighthouse.','unsupported'),
        ('Write a poem and write a Python function.','multiple_tasks')],1)]


def selector_suite():
    from selector import select_model, rank_key, winner_rule, route_request
    from profile_registry import parse_json
    suite=parse_json((HERE/'selector-scenarios.json').read_text())
    results=[]
    for case in suite['scenarios']:
        failures=[];result=None
        try:
            if case['kind']=='comparator':
                rows=deepcopy(case['rows'])
                for row in rows:
                    for key in ('score','estimated_cost_usd','modeled_latency_seconds'): row[key]=Decimal(row[key])
                ranked=sorted(rows,key=rank_key);rule,tie=winner_rule(ranked)
                result=dict(selected_model=ranked[0]['id'],winning_rule=rule)
                if result['selected_model']!=case['expected_winner'] or rule!=case['expected_rule']: failures.append('Comparator result differs')
            elif case['kind']=='release_failure':
                with patch('selector.verify_release',side_effect=ValueError('Synthetic release failure')):
                    result=route_request({'prompt':'Write a polite email'},catalog=True)
                if result['status']!=case['expected_status'] or result['selected_model'] is not None: failures.append('Release failure did not stop selection')
            else:
                registry=deepcopy(suite['registry'])
                if case.get('mutation')=='unknown_origin_only':
                    registry['models']=registry['models'][:1];registry['models'][0]['origin']=None
                if case.get('mutation')=='invalid_a': registry['models'][0]['modeled_latency_seconds']=0
                result=select_model(suite['task'],suite['prompt'],registry,case['constraints'],case.get('priority','quality'))
                if result['status']!=case['expected_status'] or result['selected_model']!=case['expected_winner']: failures.append('Decision differs from ledger')
                eligible=sorted(r['id'] for r in result['candidates'] if r['eligible'])
                if eligible!=case['expected_eligible']: failures.append('Eligibility differs from ledger')
                if case.get('mutation')=='invalid_a':
                    if result['candidates'][0]['reasons']!=['invalid_profile']: failures.append('Invalid profile was not rejected')
                else:
                    failures+=audit(result,suite['prompt'],suite['task'],registry,case['constraints'],case.get('priority','quality'))
        except Exception as error:
            failures.append(f'{type(error).__name__}: {error}')
        results.append(dict(id=case['id'],kind=case['kind'],passed=not failures,failures=failures,response=result))
    # Convert exact decimals in comparator responses, if any, for serialization.
    return json.loads(json.dumps(results,default=str))


def run(cases,out,heldout,binding):
    from hybrid_router import Classifier
    from profile_registry import read_registry
    out.mkdir(parents=True,exist_ok=False)
    metadata=dict(kind='heldout-v3' if heldout else 'development-smoke-only',status='running',started_at_utc=datetime.now(timezone.utc).isoformat(),python=sys.version,platform=platform.platform(),machine=platform.machine(),processor=platform.processor(),binding=binding,review_method='single_disclosed_editorial_review',independent_human_review=False,cases=len(cases))
    write(out/'metadata.json',metadata)
    classifier=Classifier()
    registry=read_registry(BACKEND/'data/catalog_registry.json')
    scores={name:[] for name in ('keyword','learned_only','hybrid')}
    raw=[];policy_checks=[];end_to_end=[]
    with LocalAPI() as api, (out/'raw.jsonl').open('x',encoding='utf-8') as stream:
        metadata['server_initialization_ms']=api.initialization_ms
        for case in cases:
            item=dict(id=case['id'],prompt=case['prompt'],gold=case['gold'],family=case['family'],baselines={})
            for name,fn in [('keyword',keyword),('learned_only',lambda text:learned_only(text,classifier.model))]:
                try:
                    result=fn(case['prompt']);prediction=decision(result)
                    item['baselines'][name]=result
                except Exception as error:
                    prediction='system_error';item['baselines'][name]={'error':str(error)}
                scores[name].append(dict(id=case['id'],gold=case['gold'],family=case['family'],prediction=prediction))
            call=api.call(case['prompt']);item['hybrid']=call
            prediction='system_error';issues=[];e2e=False
            try:
                if call['error'] or call['http_status']!=200: raise ValueError(call['error'] or 'Non-200 response')
                response=call['response'];prediction=decision(response['classification'])
                if prediction=='clarification':
                    if response['status']!='needs_clarification' or response['selected_model'] is not None or response['selection'] is not None:
                        issues.append('Clarification failed to stop selection')
                else:
                    issues+=audit(response,case['prompt'],prediction,registry)
                    if response['effective_task']!=prediction or response['selected_model']!=response['selection']['selected_model']:
                        issues.append('Top-level decision mismatch')
                    if not response['selection'].get('release_verified'): issues.append('Unverified release')
                e2e=correct(case['gold'],prediction) and not issues and (prediction=='clarification' or response['status']=='selected')
            except Exception as error:
                issues.append(f'{type(error).__name__}: {error}')
                # Malformed response is an error, not an accepted classification.
                prediction='system_error'
            scores['hybrid'].append(dict(id=case['id'],gold=case['gold'],family=case['family'],prediction=prediction))
            item['policy_issues']=issues;item['end_to_end_correct']=e2e
            policy_checks.append(dict(id=case['id'],issues=issues));end_to_end.append(e2e)
            raw.append(item);stream.write(json.dumps(item,allow_nan=False)+'\n');stream.flush()
        metadata['first_cold_request_ms']=raw[0]['hybrid']['elapsed_ms']
        warmup=[api.call('Write a polite email asking for a project extension.') for _ in range(10)]
        timing=[];durations=[];consistent=0
        for repetition in range(3):
            for case,original in zip(cases,raw):
                call=api.call(case['prompt'])
                same=not call['error'] and not original['hybrid']['error'] and call['response']==original['hybrid']['response']
                consistent+=same
                if not call['error'] and call['http_status']==200: durations.append(call['elapsed_ms'])
                timing.append(dict(id=case['id'],pass_number=repetition+1,consistent=same,**call))
        write(out/'timing.json',dict(warmup=warmup,passes=timing,successful_latency=latency(durations),successful_samples=len(durations),failed_samples=len(timing)-len(durations),consistency=proportion(consistent,len(timing))))
    summary={name:summarize(rows) for name,rows in scores.items()}
    summary['paired']={name:paired(scores[name],scores['hybrid']) for name in ('keyword','learned_only')}
    summary['end_to_end_correctness']=proportion(sum(end_to_end),len(end_to_end))
    summary['policy_checks']=policy_checks
    write(out/'summary.json',summary)
    if heldout: write(out/'selector-results.json',selector_suite())
    # Recheck immutable inputs at the end as well.
    metadata['post_run_binding']=verify()
    metadata['status']='complete';metadata['finished_at_utc']=datetime.now(timezone.utc).isoformat()
    write(out/'metadata.json',metadata)
    print('Completed '+metadata['kind']+'; results: '+str(out))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['preflight','smoke','run'],nargs='?',default='preflight')
    parser.add_argument('--allow-heldout-v3',action='store_true',help='Explicitly execute the frozen set; do not use before authorization.')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.mode=='run' and not args.allow_heldout_v3:
        parser.error('Held-out execution requires --allow-heldout-v3; no requests executed.')
    binding=verify()
    if args.mode=='preflight':
        print(json.dumps(dict(status='verified',heldout_executed=False,**binding),indent=2));return
    if args.out is None: parser.error('--out must name a new results directory')
    out=args.out.resolve()
    # Evaluation outputs must not write inside frozen snapshots or harness sources.
    if out.is_relative_to((EVAL/'frozen-v3').resolve()) or out.is_relative_to(HERE.resolve()):
        parser.error('Output directory cannot be inside immutable inputs')
    run(load_cases(args.mode=='run'),out,args.mode=='run',binding)


if __name__=='__main__':
    main()
