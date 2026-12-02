"""Isolated structured scope contract. No router imports or learned parameters."""
TASKS = {'writing', 'summarization', 'reasoning', 'coding'}
CAPABILITIES = {'text_code', 'external_action', 'external_live', 'media', 'unknown'}


def span(text, fragment):
    start = text.index(fragment)
    return {'start': start, 'end': start + len(fragment), 'text': fragment}


def validate_frame(frame):
    text = frame['text']
    if not isinstance(text, str) or not text.strip():
        raise ValueError('Nonempty original text required')
    if frame['data_origin'] not in {'supplied', 'external_live', 'mixed', 'unspecified'}:
        raise ValueError('Invalid data origin')
    if frame['context'] not in {'resolvable', 'missing_operation', 'missing_prior_operation', 'missing_parameter', 'uncertain'}:
        raise ValueError('Invalid context')
    if frame['commitment'] not in {'chosen', 'deferred', 'absent', 'uncertain'}:
        raise ValueError('Invalid commitment')
    if not isinstance(frame['complete'], bool):
        raise ValueError('Explicit completeness required')
    def check_span(s):
        a, b = s['start'], s['end']
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= len(text) or text[a:b] != s['text']:
            raise ValueError('Invalid evidence span')
    for s in frame['evidence']:
        check_span(s)
    if not frame['evidence']:
        raise ValueError('Frame evidence required')
    for region in frame['regions']:
        check_span(region['span'])
        if region['role'] not in {'instruction', 'content', 'uncertain'}:
            raise ValueError('Invalid region role')
    ids = set()
    for op in frame['operations']:
        if op['id'] in ids:
            raise ValueError('Duplicate operation ID')
        ids.add(op['id'])
        check_span(op['evidence'])
        if op['role'] not in {'requested', 'content', 'hypothetical', 'uncertain'} or op['commitment'] not in {'chosen', 'deferred', 'hypothetical', 'uncertain'}:
            raise ValueError('Invalid operation role or commitment')
        if type(op['negated']) is not bool or op['capability'] not in CAPABILITIES:
            raise ValueError('Invalid operation capability or negation')
        if op['task'] is not None and op['task'] not in TASKS:
            raise ValueError('Invalid task family')
    for relation in frame['relations']:
        if relation['kind'] not in {'same_artifact_support', 'independent', 'alternatives', 'reference'}:
            raise ValueError('Invalid relation')
        if relation['from'] not in ids or relation['to'] not in ids or relation['from'] == relation['to']:
            raise ValueError('Invalid relation endpoints')
    return frame
