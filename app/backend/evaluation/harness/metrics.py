"""Metrics consume recorded decisions only; no classifier dependency."""
import math
from collections import Counter

TASKS = ('writing', 'summarization', 'reasoning', 'coding')
CHALLENGES = ('ambiguous', 'unsupported', 'multiple_tasks')
PREDICTIONS = TASKS + ('clarification', 'system_error')


def proportion(n, d):
    if not d:
        return dict(numerator=n, denominator=d, value=None, wilson95=None)
    p, z = n/d, 1.959963984540054
    center = (p+z*z/(2*d))/(1+z*z/d)
    spread = z*math.sqrt(p*(1-p)/d+z*z/(4*d*d))/(1+z*z/d)
    return dict(numerator=n, denominator=d, value=p,
                wilson95=[max(0, center-spread), min(1, center+spread)])


def correct(gold, prediction):
    return prediction == (gold if gold in TASKS else 'clarification')


def summarize(rows):
    matrix = {g: {p: 0 for p in PREDICTIONS} for g in TASKS+CHALLENGES}
    for r in rows:
        if r['gold'] not in matrix or r['prediction'] not in PREDICTIONS:
            raise ValueError('Unknown metric label')
        matrix[r['gold']][r['prediction']] += 1
    supported = [r for r in rows if r['gold'] in TASKS]
    challenges = [r for r in rows if r['gold'] in CHALLENGES]
    accepted = [r for r in supported if r['prediction'] in TASKS]
    good = sum(correct(r['gold'], r['prediction']) for r in supported)
    clar = sum(r['prediction']=='clarification' for r in challenges)
    per_task = {}
    for task in TASKS:
        tp = matrix[task][task]
        pp = sum(matrix[g][task] for g in matrix)
        gg = sum(matrix[task].values())
        precision, recall = tp/pp if pp else 0, tp/gg if gg else 0
        per_task[task] = dict(precision=proportion(tp, pp), recall=proportion(tp, gg),
                              f1=2*precision*recall/(precision+recall) if precision+recall else 0)
    return dict(confusion=matrix, per_task=per_task,
        macro_f1=sum(t['f1'] for t in per_task.values())/4,
        supported_accuracy=proportion(good, len(supported)),
        supported_coverage=proportion(len(accepted), len(supported)),
        accepted_task_accuracy=proportion(good, len(accepted)),
        clarification_recall=proportion(clar, len(challenges)),
        unnecessary_clarification=proportion(sum(r['prediction']=='clarification' for r in supported), len(supported)),
        incorrect_acceptance=proportion(sum(r['prediction'] in TASKS for r in challenges), len(challenges)),
        overall_correctness=proportion(good+clar, len(rows)),
        system_errors=sum(r['prediction']=='system_error' for r in rows),
        clarification_by_subtype={g: proportion(matrix[g]['clarification'], sum(matrix[g].values())) for g in CHALLENGES},
        family_breakdown={f: proportion(sum(correct(r['gold'],r['prediction']) for r in rows if r.get('family')==f),
                                      sum(r.get('family')==f for r in rows)) for f in sorted({r.get('family','unspecified') for r in rows})},
        conventions='Undefined proportions are null. Absent task predictions use precision 0 for F1. Intervals are descriptive for a clustered synthetic sample.')


def paired(baseline, hybrid):
    a, b = {r['id']:r for r in baseline}, {r['id']:r for r in hybrid}
    if set(a) != set(b):
        raise ValueError('Paired IDs differ')
    def count(ids):
        fixed = sum(not correct(a[i]['gold'], a[i]['prediction']) and correct(b[i]['gold'], b[i]['prediction']) for i in ids)
        worsened = sum(correct(a[i]['gold'], a[i]['prediction']) and not correct(b[i]['gold'], b[i]['prediction']) for i in ids)
        return dict(fixed=fixed, worsened=worsened, total=len(ids))
    return dict(overall=count(list(a)), by_category={g:count([i for i in a if a[i]['gold']==g]) for g in TASKS+CHALLENGES})


def latency(values):
    ordered = sorted(values)
    if not ordered:
        return dict(n=0, median_ms=None, p95_ms=None)
    n = len(ordered)
    median = ordered[n//2] if n%2 else (ordered[n//2-1]+ordered[n//2])/2
    return dict(n=n, median_ms=median, p95_ms=ordered[math.ceil(.95*n)-1])
