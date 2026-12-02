"""Policy over supplied semantic frames, NOT a natural-language detector."""
from scope_contract import validate_frame

QUESTIONS = {
    'deferred_operation_choice': 'Which operation would you like me to handle?',
    'missing_operation': 'What operation would you like performed?',
    'missing_prior_operation': 'Please restate the earlier operation here.',
    'independent_cross_family_outputs': 'Which independent output should be handled first?',
    'external_action': 'Would you like a draft or instructions instead of external execution?',
    'external_live_lookup': 'Can you supply the facts to use instead of a live lookup?',
    'unsupported_media': 'Would you like a textual brief or code instead of a media file?',
}


def decide(frame):
    validate_frame(frame)
    def result(action, reason):
        return {'action': action, 'reason': reason, 'question': QUESTIONS.get(reason),
                'evidence': frame['evidence'], 'basis': 'supplied_structured_frame',
                'selected_model': None}
    if not frame['complete'] or frame['commitment'] == 'uncertain' or frame['context'] == 'uncertain':
        return result('unresolved', 'unresolved_scope_evidence')
    # Alternative capabilities are not actual requested executions.
    if frame['commitment'] == 'deferred':
        return result('clarify', 'deferred_operation_choice')
    if any(o['role'] == 'uncertain' or (o['role'] == 'requested' and o['commitment'] in {'uncertain', 'deferred'}) for o in frame['operations']) and frame['context'] not in {'missing_operation', 'missing_prior_operation'}:
        return result('unresolved', 'unresolved_scope_evidence')
    active = [o for o in frame['operations'] if o['role'] == 'requested' and o['commitment'] == 'chosen' and not o['negated']]
    for capability, reason in [('external_action', 'external_action'), ('external_live', 'external_live_lookup'), ('media', 'unsupported_media')]:
        if any(o['capability'] == capability for o in active):
            return result('clarify', reason)
    if frame['context'] in {'missing_operation', 'missing_prior_operation'}:
        return result('clarify', frame['context'])
    if frame['commitment'] == 'absent':
        return result('clarify', 'missing_operation')
    if not active or any(o['task'] is None or o['capability'] == 'unknown' for o in active):
        return result('unresolved', 'unresolved_scope_evidence')
    ops = {o['id']: o for o in active}
    if any(r['kind'] == 'alternatives' and r['from'] in ops and r['to'] in ops for r in frame['relations']):
        return result('unresolved', 'unresolved_scope_evidence')
    # Collapse explicit supporting operations into one artifact component.
    parent = {i: i for i in ops}
    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i
    for r in frame['relations']:
        if r['kind'] == 'same_artifact_support' and r['from'] in ops and r['to'] in ops:
            parent[root(r['to'])] = root(r['from'])
    for r in frame['relations']:
        if r['kind'] == 'independent' and r['from'] in ops and r['to'] in ops:
            if root(r['from']) == root(r['to']):
                return result('unresolved', 'unresolved_scope_evidence')
            if ops[r['from']]['task'] != ops[r['to']]['task']:
                return result('clarify', 'independent_cross_family_outputs')
    components = {root(i) for i in ops}
    if len(components) > 1 and len({o['task'] for o in active}) > 1:
        return result('unresolved', 'unresolved_scope_evidence')
    return result('proceed', 'clear_supported')
