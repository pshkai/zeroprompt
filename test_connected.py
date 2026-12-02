"""Explicit paid development checks; every request uses the shared $2 ledger."""
from pathlib import Path
import argparse,datetime,json,urllib.request,urllib.error

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--live',action='store_true',help='Actually send test prompts to the connected provider.')
parser.add_argument('--port',type=int,default=8771)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
if not args.live:raise SystemExit('No paid calls made. Add --live only when ready to spend from the $2 cap.')
if args.output.exists():raise SystemExit('Use a new output path to preserve earlier results.')
base=f'http://127.0.0.1:{args.port}'
cases=[
 dict(id='writing',prompt='Draft a friendly email to invite Rina to the Orion project review on 15 December at 14:00 in room C17. Keep it under 60 words.',expected='sol'),
 dict(id='coding',prompt='Write a Python function clamp(n, low, high) that clamps n to the inclusive range. Reject low greater than high. Include tests.',expected='astra'),
 dict(id='reasoning',prompt='Calculate the total price of 9 notebooks costing 45 baht each, after a 20 percent discount. Show the steps.',expected='astra'),
 dict(id='summary',prompt='Summarize this in one sentence. SOURCE: The Orion review is on 15 December at 14:00 in room C17. Earlier notes said C12, but that room is incorrect. Bring the revised slides.',expected='sol'),
 dict(id='general',prompt='สวัสดี ช่วยแนะนำตัวสั้น ๆ เป็นภาษาไทยได้ไหม',expected='sol'),
 dict(id='history',prompt='What was the room I mentioned? Answer with just the room code.',messages=[dict(role='user',content='The Orion review is in room C17.'),dict(role='assistant',content='Understood: room C17.')],expected='sol'),
]
rows=[]
for case in cases:
    body={k:v for k,v in case.items() if k not in ('id','expected')}
    body['constraints']={'budget_usd':.05,'output_tokens':1024}
    req=urllib.request.Request(base+'/ui/route',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=130) as response:result=json.load(response)
    except urllib.error.HTTPError as error:result=json.loads(error.read())
    passed=result.get('status')=='selected' and result.get('selected_model')==case['expected'] and bool(result.get('answer'))
    rows.append(dict(id=case['id'],request=body,expected_model_slot=case['expected'],workflow_passed=passed,response=result))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(dict(recorded_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cases=rows),ensure_ascii=False,indent=2),encoding='utf-8')
    print(case['id'],result.get('status'),result.get('execution',{}).get('model'),result.get('execution',{}).get('cost_upper_usd'),flush=True)
    if result.get('status') in ('budget_blocked','configuration_error','generation_error'):
        print('Stopped after failure; no retry.');break
raise SystemExit(0 if len(rows)==len(cases) and all(r['workflow_passed'] for r in rows) else 1)
