"""Independent arithmetic audit for valid illustrative profiles.

Does not import selection code or derive expectations from returned rankings.
This checks policy conformance, not real provider quality.
"""
from decimal import Decimal as D, localcontext, ROUND_HALF_EVEN

WEIGHTS = {'quality': ('.92','.04','.04'), 'balanced':('.65','.23','.12'), 'economy':('.28','.65','.07')}


def expected(prompt, task, registry, constraints=None, priority='quality'):
    c = constraints or {}
    incoming, outgoing = (len(prompt)+3)//4+100, c.get('output_tokens',500)
    budget = D(str(c.get('budget_usd','.05')))
    allowed = c.get('allowed_models',[m['id'] for m in registry['models']])
    rows = []
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 28, ROUND_HALF_EVEN
        for m in registry['models']:
            cost = (incoming*D(str(m['input_usd_per_million'])) + outgoing*D(str(m['output_usd_per_million'])))/D(1000000)
            reasons = []
            if m['id'] not in allowed: reasons.append('model_not_allowed')
            if 'allowed_providers' in c and m['provider'] not in c['allowed_providers']: reasons.append('provider_not_allowed')
            if c.get('origin_preference','all') != 'all' and m.get('origin') != c['origin_preference']: reasons.append('origin_not_allowed')
            if task not in m['tasks']: reasons.append('unsupported_task')
            if incoming+outgoing>m['context_tokens']: reasons.append('context_limit')
            if cost>budget: reasons.append('estimated_budget_exceeded')
            rows.append(dict(id=m['id'], cost=cost, fit=m['task_fit'].get(task), time=D(str(m['modeled_latency_seconds'])), reasons=reasons))
        eligible = [r for r in rows if not r['reasons']]
        manual = c.get('manual_model')
        ranking, rule, winner = [], None, None
        if manual is not None:
            winner = manual if any(r['id']==manual for r in eligible) else None
            status = 'selected' if winner else 'manual_selection_blocked'
            rule = 'user_manual_choice' if winner else None
        elif not eligible:
            status = 'no_match'
        else:
            cost_min, time_min = min(r['cost'] for r in eligible), min(r['time'] for r in eligible)
            weights = list(map(D,WEIGHTS[priority]))
            for r in eligible:
                affordability = (D(100) if r['cost']==0 else D(0)) if cost_min==0 else 100*cost_min/r['cost']
                speed = 100*time_min/r['time']
                r['score'] = (weights[0]*r['fit']+weights[1]*affordability+weights[2]*speed).quantize(D('.000000001'))
            key = lambda r:(-r['score'],r['cost'],-r['fit'],r['time'],r['id'])
            ranked = sorted(eligible,key=key)
            ranking = [r['id'] for r in ranked]
            winner,status = ranking[0],'selected'
            rule='only_eligible_candidate'
            if len(ranked)>1:
                rules=['highest_weighted_score','lower_estimated_cost','higher_task_fit','lower_modeled_latency','stable_model_id']
                rule=next(rules[i] for i,(a,b) in enumerate(zip(key(ranked[0]),key(ranked[1]))) if a!=b)
    return dict(status=status,winner=winner,ranking=ranking,rule=rule,rows=rows,input_tokens=incoming,output_tokens=outgoing)


def audit(response, prompt, task, registry, constraints=None, priority='quality'):
    want = expected(prompt,task,registry,constraints,priority)
    selection = response.get('selection', response)
    errors = []
    for field, value in [('status',want['status']),('selected_model',want['winner']),('ranking',want['ranking']),('winning_rule',want['rule']),('estimated_input_tokens',want['input_tokens']),('reserved_output_tokens',want['output_tokens'])]:
        if selection.get(field)!=value: errors.append(field+' differs from arithmetic oracle')
    actual = {r['id']:r for r in selection.get('candidates',[])}
    if len(actual)!=len(want['rows']) or len(actual)!=len(selection.get('candidates',[])):
        errors.append('Candidate inventory differs')
    for row in want['rows']:
        got = actual.get(row['id'],{})
        if got.get('reasons')!=row['reasons'] or got.get('eligible')!=(not row['reasons']):
            errors.append(row['id']+': exclusions differ')
        for field,value in [('estimated_cost_usd',row['cost']),('task_fit',row['fit']),('modeled_latency_seconds',row['time'])]:
            if got.get(field) is None or D(str(got[field]))!=value: errors.append(row['id']+': '+field+' differs')
        if 'score' in row and D(str(got.get('score','NaN')))!=row['score']:
            errors.append(row['id']+': score differs')
    if want['winner']:
        explanation=selection.get('explanation','')
        winner=next(r for r in want['rows'] if r['id']==want['winner'])
        if want['winner'] not in explanation or str(winner['cost']) not in explanation:
            errors.append('Explanation omits selected ID or exact cost')
        if want['rule']!='user_manual_choice' and want['rule'] not in explanation:
            errors.append('Explanation omits decision rule')
    return errors
