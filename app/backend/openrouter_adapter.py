"""Explicit model calls through OpenRouter; never automatic model substitution."""
from pathlib import Path
from decimal import Decimal, ROUND_CEILING
import json, os, urllib.request, urllib.error

PROFILES=json.loads(Path(__file__).with_name('openrouter_profiles.json').read_text(encoding='utf-8'))['models']

def api_key():
    value=os.environ.get('OPENROUTER_API_KEY','').strip()
    if not value:
        try:value=json.loads((Path.home()/'.zeroprompt/openrouter_credentials.json').read_text(encoding='utf-8-sig')).get('api_key','')
        except (OSError,ValueError,TypeError):return None
    return value.strip() if isinstance(value,str) and value.strip() and not value.startswith('PASTE_') else None

def provider(path,key,body=None):
    from connected_runtime import ProviderError
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    req=urllib.request.Request('https://openrouter.ai/api/v1'+path,
        data=None if body is None else json.dumps(body).encode('utf-8'),
        headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=120) as response:return json.load(response)
    except urllib.error.HTTPError as error:
        raise ProviderError('OpenRouter returned HTTP '+str(error.code)+'. Check key, credits and model availability.') from None
    except (OSError,ValueError):
        raise ProviderError('OpenRouter connection failed or timed out. No retry was made.') from None

def available(key):
    # Authentication is checked separately: the model catalog itself is public.
    provider('/key',key)
    payload=provider('/models',key)
    return {r['id'] for r in payload.get('data',[]) if isinstance(r,dict) and isinstance(r.get('id'),str)}

def generate(model,key,messages,system,output):
    body=dict(model=model['model'],messages=[dict(role='system',content=system),*messages],
        max_tokens=output,stream=False,provider=dict(allow_fallbacks=False,require_parameters=True,
        max_price=dict(prompt=model['input_rate']/1000,completion=model['output_rate']/1000,request=0)),
        plugins=[])
    if model.get('disable_reasoning',False):body['reasoning']={'enabled':False}
    raw=provider('/chat/completions',key,body)
    usage=raw.get('usage') or {}
    choice=(raw.get('choices') or [{}])[0]
    content=(choice.get('message') or {}).get('content')
    result=dict(id=raw.get('id'),model=raw.get('model'),
        status='completed' if choice.get('finish_reason') in ('stop','content_filter') else 'incomplete',
        usage=dict(input_tokens=usage.get('prompt_tokens'),output_tokens=usage.get('completion_tokens')),
        output=[dict(type='message',content=[dict(type='output_text',text=content)])] if isinstance(content,str) else [])
    try:
        cost=Decimal(str(usage['cost']))
        if cost.is_finite() and cost>=0:result['billed_nano_usd']=int((cost*10**9).to_integral_value(rounding=ROUND_CEILING))
    except (KeyError,ValueError,ArithmeticError):pass
    return result
