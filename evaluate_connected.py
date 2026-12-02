"""Explicit opt-in development evaluation; never modifies frozen v3 or retries."""
import argparse, json, re, time, urllib.request, urllib.error
from pathlib import Path

CASES=[
 dict(id='live-01',slot='opus',prompt='Write a welcoming email to Mira for the Orion review on 15 December at 14:00 in room C17. Use fewer than 70 words.',check='invitation'),
 dict(id='live-02',slot='fable',prompt='Summarize only these facts in one sentence: The workshop was planned for C12. A correction moved it to C17. The date remains 15 December. Give the corrected room and date; omit the old room.',check='correction'),
 dict(id='live-03',slot='astra',prompt='Nine notebooks cost 45 baht each. Apply a 20 percent discount to the total. Return only the final price as digits.',check='324'),
 dict(id='live-04',slot='sol',prompt='Write a Python function add(a, b) that returns a + b. Return only code without markdown.',check='code'),
 dict(id='live-05',slot='gemini',prompt='Return only valid JSON with exactly these fields: name as the string Mira, room as the string C17, and seats as the integer 12.',check='json'),
 dict(id='live-06',slot='qwen',prompt='A rectangle is 13 metres wide and 7 metres long. Return only its area as digits.',check='91'),
 dict(id='live-07',slot='kimi',prompt='Summarize only these facts in one sentence: The workshop was planned for C12. A correction moved it to C17. The date remains 15 December. Give the corrected room and date; omit the old room.',check='correction'),
 dict(id='live-08',slot='muse',prompt='Write a welcoming email to Mira for the Orion review on 15 December at 14:00 in room C17. Use fewer than 70 words.',check='invitation'),
 dict(id='live-09',slot='deepseek',prompt='Write a Python function add(a, b) that returns a + b. Return only code without markdown.',check='code'),
 dict(id='live-10',slot='grok',prompt='Return only valid JSON with exactly these fields: name as the string Mira, room as the string C17, and seats as the integer 12.',check='json'),
 dict(id='live-11',slot='glm',prompt='Nine notebooks cost 45 baht each. Apply a 20 percent discount to the total. Return only the final price as digits.',check='324'),
 dict(id='live-12',slot='mimo',prompt='A rectangle is 13 metres wide and 7 metres long. Return only its area as digits.',check='91'),
 dict(id='live-13',prompt='Draft a friendly email inviting Mira to the Orion review on 15 December at 14:00 in room C17. Use fewer than 70 words.',check='invitation'),
 dict(id='live-14',prompt='Write a Python function add(a, b) that returns a + b. Return only code without markdown.',check='code'),
 dict(id='live-15',prompt='Calculate the final price for nine notebooks at 45 baht each after a 20 percent discount. Return only the final price as digits.',check='324'),
 dict(id='live-16',prompt='Summarize this notice in one sentence: The workshop was planned for C12. A correction moved it to C17. The date remains 15 December. Give the corrected room and date; omit the old room.',check='correction'),
 dict(id='blocked-01',prompt='Write a short email.',constraints={'budget_usd':0},expected='no_match'),
 dict(id='blocked-02',prompt='Write a short email.',constraints={'allowed_models':[]},expected='no_match'),
 dict(id='blocked-03',prompt='Write a short email.',constraints={'manual_model':'qwen','origin_preference':'us'},expected='no_match'),
 dict(id='blocked-04',prompt='Write a short email.',constraints={'output_tokens':9999},expected='invalid'),
]

def check_answer(answer,kind):
    if kind in ('324','91'):return answer.strip()==kind
    if kind=='invitation':return len(answer.split())<70 and all(s.lower() in answer.lower() for s in ['Mira','Orion','15 December','14:00','C17'])
    if kind=='correction':return all(s in answer for s in ['C17','15 December']) and 'C12' not in answer and len(re.findall(r'[.!?](?:\s|$)',answer))<=1
    if kind=='json':
        try:return json.loads(answer)==dict(name='Mira',room='C17',seats=12)
        except ValueError:return False
    if kind=='code':
        # Inspect the AST, never execute provider-generated code.
        import ast
        try:
            tree=ast.parse(answer)
            if len(tree.body)!=1:return False
            f=tree.body[0]
            if not isinstance(f,ast.FunctionDef) or f.name!='add' or f.decorator_list or len(f.body)!=1:return False
            if [a.arg for a in f.args.args]!=['a','b'] or f.args.defaults or f.args.vararg or f.args.kwarg:return False
            v=f.body[0].value if isinstance(f.body[0],ast.Return) else None
            return isinstance(v,ast.BinOp) and isinstance(v.op,ast.Add) and isinstance(v.left,ast.Name) and v.left.id=='a' and isinstance(v.right,ast.Name) and v.right.id=='b'
        except (SyntaxError,AttributeError):return False
    return False

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--live',action='store_true');p.add_argument('--port',type=int,default=8771);p.add_argument('--output',required=True);p.add_argument('--output-tokens',type=int,default=256);args=p.parse_args()
    if not args.live:raise SystemExit('Requires --live; provider calls may incur charges within local caps.')
    out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
    (out/'protocol.json').write_text(json.dumps(dict(type='fresh authored development integration checks, not held-out benchmark',cases=CASES,
        rules='One attempt per case. All failures stay in denominator. Exact model for manual selection; auto must select a model and supply an answer. Narrow answer checks are not a quality benchmark.',
        output_tokens=args.output_tokens,request_budget_usd=.10),indent=2),encoding='utf-8')
    rows=[]
    for c in CASES:
        constraints=dict(output_tokens=args.output_tokens,budget_usd=.10)
        if c.get('slot'):constraints['manual_model']=c['slot']
        constraints.update(c.get('constraints',{}))
        payload=dict(prompt=c['prompt'],priority='quality',constraints=constraints)
        req=urllib.request.Request(f'http://127.0.0.1:{args.port}/ui/route',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
        start=time.monotonic()
        try:
            with urllib.request.urlopen(req,timeout=140) as response:status=response.status;data=json.load(response)
        except urllib.error.HTTPError as error:status=error.code;data=json.load(error)
        except (OSError,ValueError):status=0;data={'status':'transport_error'}
        expected=c.get('expected','selected')
        passed=(status==400 if expected=='invalid' else data.get('status')==expected)
        if c.get('slot'):passed=passed and data.get('selected_model')==c['slot']
        semantic=check_answer(data.get('answer',''),c['check']) if 'check' in c else None
        rows.append(dict(id=c['id'],request=payload,http_status=status,response=data,workflow_passed=bool(passed),answer_check_passed=semantic,wall_seconds=round(time.monotonic()-start,3)))
        (out/'raw.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
        print(c['id'],data.get('status',status),'workflow',passed,'answer check',semantic,flush=True)
    summary=dict(total=len(rows),workflow_passed=sum(r['workflow_passed'] for r in rows),generated=sum(r['response'].get('status')=='selected' for r in rows),answer_checks_passed=sum(r['answer_check_passed'] is True for r in rows),answer_checks_total=16,
        cost_upper_usd=sum(r['response'].get('execution',{}).get('cost_upper_usd',0) for r in rows),limitations='Small authored development checks, manual cases test dispatch not learned ranking; narrow assertions; no independent semantic scoring, safety benchmark or savings study. Failed requests can retain reservations beyond reported cost.')
    (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary))

if __name__=='__main__':main()
