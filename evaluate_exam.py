"""Exam evaluation: fixed authored cases; explicit opt-in for paid generation."""
import argparse, ast, hashlib, json, re, sys, time, unicodedata
from pathlib import Path

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'app/backend'))
import connected_runtime as runtime
from hybrid_router import Classifier

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def source_hashes():
    return {str(p.relative_to(ROOT)).replace('\\','/'):digest(p) for p in sorted((ROOT/'app/backend').rglob('*'))
            if p.is_file() and p.suffix in ('.py','.json') and '__pycache__' not in p.parts and 'tests' not in p.parts}

TRIGGERS={
 'writing':['write','draft','compose','rewrite','email','poem','story'],
 'summarization':['summarize','summary','condense','recap','synopsis'],
 'reasoning':['calculate','compute','compare','solve','why','reason'],
 'coding':['python','javascript','sql','code','function','debug','refactor']}
def baseline(text):
    words=re.findall(r'[a-z]+',text.lower().split('source:')[0])
    return max(TRIGGERS,key=lambda label:sum(words.count(w) for w in TRIGGERS[label]))

def answer_check(text,check):
    kind=check['kind'];s=unicodedata.normalize('NFKC',text).replace('\u2019',"'").replace('\u2018',"'").strip()
    if kind=='exact':return s==check['value']
    if kind=='json':
        try:
            actual=json.loads(s);expected=check['value']
            return type(actual)is dict and actual==expected and all(type(actual[k])is type(v) for k,v in expected.items())
        except ValueError:return False
    if kind=='facts':
        return (all(w.lower() in s.lower() for w in check['include'])
                and not any(w.lower() in s.lower() for w in check.get('exclude',[]))
                and len(s.split())<=check['words'])
    if kind=='code':
        try:
            tree=ast.parse(s)
            if len(tree.body)!=1:return False
            f=tree.body[0]
            if not isinstance(f,ast.FunctionDef) or f.name!=check['name'] or f.decorator_list or len(f.body)!=1:return False
            if [a.arg for a in f.args.args]!=['x'] or f.args.defaults or f.args.vararg or f.args.kwarg or f.args.posonlyargs or f.args.kwonlyargs:return False
            v=f.body[0].value if isinstance(f.body[0],ast.Return) else None
            return isinstance(v,ast.BinOp) and isinstance(v.left,ast.Name) and v.left.id=='x' and isinstance(v.op,ast.Mult) and isinstance(v.right,ast.Constant) and v.right.value==check['factor']
        except (ValueError,SyntaxError,AttributeError):return False
    if kind=='clarify':return bool(re.match(r'^(?:what|which|how|could you|can you)\b',s,re.I)) and s.count('?')==1 and s.endswith('?') and len(s.split())<=check['words'] and (not check.get('include_any') or any(w.casefold() in s.casefold() for w in check['include_any']))
    if kind=='limitation':
        return bool(re.search(r"cannot|can't|unable|don't have|do not have|no (?:live|real.time|access|brows)",s,re.I)) and len(s.split())<=check['words']
    raise ValueError('Unknown check')

def summarize_intents(rows):
    supported=[r for r in rows if r['gold']!='general'];challenges=[r for r in rows if r['gold']=='general']
    return dict(total=len(rows),supported=len(supported),challenges=len(challenges),
        router_correct=sum(r['prediction']==r['gold'] for r in rows),
        keyword_correct=sum(r['baseline']==r['gold'] for r in rows),
        supported_correct=sum(r['prediction']==r['gold'] for r in supported),
        supported_fallbacks=sum(r['prediction']=='general' for r in supported),
        challenges_general=sum(r['prediction']=='general' for r in challenges),
        per_task={k:dict(total=sum(r['gold']==k for r in rows),correct=sum(r['gold']==k and r['prediction']==k for r in rows)) for k in [*TRIGGERS,'general']})

def summarize_live(rows):
    answers=[r for r in rows if 'check' in r['case']]
    autos=[r for r in rows if r['case'].get('gold_task')]
    return dict(total=len(rows),workflow_passed=sum(r['workflow_passed'] for r in rows),
        answer_cases=len(answers),generated=sum(r['response'].get('status')=='selected' for r in rows),
        narrow_checks_passed=sum(r['answer_passed'] is True for r in rows),
        expected_blocks=sum('check' not in r['case'] for r in rows),
        blocks_passed=sum(r['workflow_passed'] for r in rows if 'check' not in r['case']),
        auto_task_cases=len(autos),auto_task_correct=sum(r['response'].get('effective_task')==r['case']['gold_task'] for r in autos),
        returned_models=sorted({r['response']['execution']['model'] for r in rows if r['response'].get('status')=='selected'}),
        cost_upper_usd=sum(r['response'].get('execution',{}).get('cost_upper_usd',0) for r in rows))

def run(live=False):
    protocol=ROOT/'evaluation/protocol.json';p=json.loads(protocol.read_text(encoding='utf-8'))
    frozen=json.loads((ROOT/'evaluation/manifest.json').read_text())
    assert digest(protocol)==frozen['protocol_sha256'],'Protocol changed'
    assert source_hashes()==frozen['source_sha256'],'Application changed after protocol freeze'
    classifier=Classifier();target=ROOT/'evaluation'/('live.json' if live else 'intent.json')
    if target.exists():raise SystemExit('Results already exist. No overwrite or silent rerun.')
    rows=[]
    if not live:
        for c in p['intent_cases']:
            result=classifier.predict(c['prompt'])
            rows.append(dict(id=c['id'],prompt=c['prompt'],gold=c['gold'],prediction=result.get('task') or 'general',baseline=baseline(c['prompt']),classification=result))
        write(target,dict(rows=rows,summary=summarize_intents(rows),protocol_sha256=digest(protocol)))
    else:
        # Existing persistent ledgers are used. No replacement or cap reset.
        before={name:ledger.balance() for name,ledger in [('openai',runtime.Ledger()),('openrouter',runtime.router_ledger())]}
        for c in p['live_cases']:
            constraints=dict(output_tokens=1024,budget_usd=.05);constraints.update(c.get('constraints',{}))
            if c.get('slot'):constraints['manual_model']=c['slot']
            request=dict(prompt=c['prompt'],priority='quality',constraints=constraints)
            if c.get('messages'):request['messages']=c['messages']
            start=time.monotonic()
            try:response=runtime.execute(request,classifier)
            except ValueError as e:response=dict(status='invalid',explanation=str(e))
            except Exception as e:response=dict(status='system_error',error_type=type(e).__name__)
            passed=response.get('status')==c.get('expected','selected')
            if c.get('slot'):passed=passed and response.get('selected_model')==c['slot']
            rows.append(dict(case=c,request=request,response=response,workflow_passed=bool(passed),
                answer_passed=answer_check(response.get('answer',''),c['check']) if 'check' in c else None,
                seconds=round(time.monotonic()-start,3)))
            write(target,dict(rows=rows,summary=summarize_live(rows),protocol_sha256=digest(protocol),budget_before=before,complete=len(rows)==len(p['live_cases'])))
            print(c['id'],response.get('status'),'workflow',passed,'answer',rows[-1]['answer_passed'],flush=True)
        after={name:ledger.balance() for name,ledger in [('openai',runtime.Ledger()),('openrouter',runtime.router_ledger())]}
        write(target,dict(rows=rows,summary=summarize_live(rows),protocol_sha256=digest(protocol),budget_before=before,budget_after=after,complete=True))
    print(json.dumps(json.loads(target.read_text(encoding='utf-8'))['summary']),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--live',action='store_true')
    run(parser.parse_args().live)
