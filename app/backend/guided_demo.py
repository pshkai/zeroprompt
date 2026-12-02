"""Exact approved prompt lookup plus genuine learned routing; no model inference."""
import json
from pathlib import Path
from selector import route_request

DATA=Path(__file__).resolve().parent/'data/guided_examples.json'

def examples():
    return json.loads(DATA.read_text(encoding='utf-8'))['examples']

def public_examples():
    return dict(mode='guided_prepared_demo',examples=[{k:r[k] for k in ('id','task','prompt')} for r in examples()])

def respond(request,classifier):
    if not isinstance(request,dict) or set(request)-{'prompt','priority','constraints','messages'}:
        raise ValueError('Unknown request fields.')
    prompt=request.get('prompt')
    if not isinstance(prompt,str):raise ValueError('Choose a supplied example prompt.')
    example=next((r for r in examples() if r['prompt']==prompt.strip()),None)
    if example is None:
        return dict(status='needs_clarification',selected_model=None,selection=None,
            explanation='Choose one of the supplied topic examples. This guided demonstration only answers its predefined prompts.')
    routing={k:v for k,v in request.items() if k!='messages'}
    routing['prompt']=example['prompt']
    result=route_request(routing,classifier,catalog=True)
    if result['status']!='selected':return result
    if result['effective_task']!=example['task']:
        return dict(result,status='needs_clarification',explanation='The learned route did not match this example. No prepared answer was returned.')
    return dict(result,answer=example['answer'],delivery=dict(mode='prepared_example',
        example_id=example['id'],provider_called=False,generated=False),
        explanation=result['explanation']+' The answer is the prepared response for this exact example; no selected provider or local language model was called.')
