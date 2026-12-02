"""Frozen-protocol baselines. No scope guard in the learned-only path."""
import re
from hybrid_router import instruction, vector, softmax

TRIGGERS = {
    'coding': set('code python javascript sql function debug refactor css regex executable'.split()),
    'summarization': set('summarize summarise summary recap digest gist extract condense compress'.split()),
    'reasoning': set('calculate compare infer assess evaluate solve arithmetic ratio tradeoffs'.split()),
    'writing': set('write draft compose rewrite reword poem caption polish'.split()),
}


def keyword(text):
    # Literal protocol SOURCE: boundary; no scope rules or thresholds.
    words = set(re.findall(r'\w+', text.split('SOURCE:', 1)[0].lower()))
    counts = {task:len(words & triggers) for task,triggers in TRIGGERS.items()}
    task = max(counts, key=counts.get) if max(counts.values()) else 'writing'
    return dict(task=task, status='classified', trigger_counts=counts)


def learned_only(text, model):
    if not isinstance(text, str) or not text.strip() or len(text)>50000:
        raise ValueError('Invalid request')
    x = vector(text, model['vocabulary'], model['idf'])
    if not x:
        return dict(task=None, status='needs_clarification', scores={}, reason_code='unknown_vocabulary')
    values = softmax([b + sum(model['weights'][k][j]*v for j,v in x.items()) for k,b in enumerate(model['bias'])])
    order = sorted(range(len(values)), key=values.__getitem__, reverse=True)
    first, second = order[:2]
    accepted = values[first]>=model['thresholds']['min_score'] and values[first]-values[second]>=model['thresholds']['min_margin']
    return dict(task=model['labels'][first] if accepted else None,
                status='classified' if accepted else 'needs_clarification',
                scores=dict(zip(model['labels'], values)), margin=values[first]-values[second],
                reason_code='learned_classification' if accepted else 'uncertain_classification')
