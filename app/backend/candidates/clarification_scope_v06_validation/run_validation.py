"""One fixed standalone validation run; no tuning, integration or frozen inference."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CANDIDATE = HERE.parent / 'clarification_scope_stage7'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify():
    protocol = read(HERE / 'protocol.json')
    for name, value in protocol['files_sha256'].items():
        if digest(HERE / name) != value:
            raise ValueError('Bound validation input changed: ' + name)
    if digest(CANDIDATE / 'manifest.json') != protocol['candidate_manifest_sha256']:
        raise ValueError('Candidate manifest changed')
    for name, value in read(CANDIDATE / 'manifest.json')['files_sha256'].items():
        if digest(CANDIDATE / name) != value:
            raise ValueError('Candidate file changed: ' + name)
    for name, value in read(HERE / 'preservation.json')['files_sha256'].items():
        if digest(REPO / name) != value:
            raise ValueError('Historical project file changed: ' + name)
    return {'candidate_manifest_sha256': digest(CANDIDATE / 'manifest.json'),
            'protocol_sha256': digest(HERE / 'protocol.json'), 'cases_sha256': digest(HERE / 'cases.json')}


def relation_signature(relations):
    return sorted((r['kind'], r['from'], r['to']) for r in relations)


def main():
    before = verify()
    sys.path.insert(0, str(CANDIDATE))
    sys.path.insert(0, str(REPO / 'backend'))
    from analyze import analyze
    from scope_guard import check_scope
    out = HERE / 'run1'
    out.mkdir(exist_ok=False)
    cases = read(HERE / 'cases.json')['cases']
    rows = []
    for c in cases:
        r = dict(id=c['id'], group=c['group'], expected=c, extractor_error=None, baseline_error=None)
        try:
            r['actual'] = analyze(c['prompt'])
            f, d = r['actual']['frame'], r['actual']['decision']
            r['action_correct'] = d['action'] == c['expected_action']
            r['reason_correct'] = d['reason'] == c['expected_reason']
            r['field_correct'] = {k: f[k] == c['expected_' + k] for k in ['data_origin', 'context', 'commitment']}
            tasks = sorted({o['task'] for o in f['operations'] if o['role'] == 'requested' and o['commitment'] == 'chosen' and not o['negated'] and o['task'] is not None})
            r['supported_task_set_correct'] = tasks == [c['task']] if c['group'] == 'supported' else None
            probe = c.get('relation_probe')
            r['relation_probe_correct'] = (len([o for o in f['operations'] if o['role'] == 'requested']) == probe['requested_operation_count'] and relation_signature(f['relations']) == relation_signature(probe['relations'])) if probe else None
            r['reason_compatible_nonempty_question'] = bool(d['action'] == 'clarify' and r['reason_correct'] and d.get('question'))
        except Exception as exc:
            r.update(extractor_error=f'{type(exc).__name__}: {exc}', action_correct=False, reason_correct=False,
                     field_correct={}, supported_task_set_correct=False if c['group'] == 'supported' else None,
                     relation_probe_correct=False if c.get('relation_probe') else None, reason_compatible_nonempty_question=False)
        try:
            r['baseline_guard'] = check_scope(c['prompt'])
            r['baseline_action'] = 'clarify' if r['baseline_guard'] else 'proceed'
        except Exception as exc:
            r.update(baseline_error=f'{type(exc).__name__}: {exc}', baseline_action='error')
        rows.append(r)
    with (out / 'raw.jsonl').open('x', encoding='utf-8') as f:
        f.write(''.join(json.dumps(r) + '\n' for r in rows))
    def action(r):
        return r.get('actual', {}).get('decision', {}).get('action', 'error')
    supported = [r for r in rows if r['group'] == 'supported']
    challenges = [r for r in rows if r['group'] != 'supported']
    by_group = {}
    for group in sorted({r['group'] for r in rows}):
        group_rows = [r for r in rows if r['group'] == group]
        by_group[group] = {'n': len(group_rows), 'actions': dict(Counter(action(r) for r in group_rows)),
                           'action_correct': sum(r['action_correct'] for r in group_rows),
                           'reason_correct': sum(r['reason_correct'] for r in group_rows)}
    new_blocks = [r['id'] for r in supported if r['baseline_action'] == 'proceed' and action(r) != 'proceed']
    caught = sum(action(r) == 'clarify' for r in challenges)
    protocol = read(HERE / 'protocol.json')
    threshold = protocol['standalone_screen']
    gates = {'overall_challenge_recall': caught / len(challenges) >= threshold['challenge_recall_min'],
             'each_challenge_family_recall': all(by_group[g]['actions'].get('clarify', 0) / by_group[g]['n'] >= threshold['each_family_recall_min'] for g in by_group if g != 'supported'),
             'no_new_supported_blocks': len(new_blocks) <= threshold['new_supported_blocks_max'],
             'no_execution_errors': not any(r['extractor_error'] or r['baseline_error'] for r in rows)}
    summary = {'kind': 'fresh_separate_authored_standalone_development_validation', 'cases': len(rows),
               'action_correct': sum(r['action_correct'] for r in rows), 'reason_correct': sum(r['reason_correct'] for r in rows),
               'by_group': by_group, 'supported_proceed': sum(action(r) == 'proceed' for r in supported),
               'supported_false_clarifications': sum(action(r) == 'clarify' for r in supported),
               'supported_unresolved': sum(action(r) == 'unresolved' for r in supported),
               'challenge_clarifications': caught, 'challenge_wrong_proceed': sum(action(r) == 'proceed' for r in challenges),
               'challenge_unresolved': sum(action(r) == 'unresolved' for r in challenges),
               'field_matches': {k: sum(r['field_correct'].get(k, False) for r in rows) for k in ['data_origin', 'context', 'commitment']},
               'supported_task_set_matches': sum(r['supported_task_set_correct'] is True for r in rows),
               'relation_probes': {'n': sum(r['relation_probe_correct'] is not None for r in rows), 'correct': sum(r['relation_probe_correct'] is True for r in rows)},
               'reason_compatible_nonempty_questions': sum(r['reason_compatible_nonempty_question'] for r in challenges),
               'new_supported_blocks': new_blocks,
               'original_guard_supported_blocks': sum(r['baseline_action'] == 'clarify' for r in supported),
               'original_guard_challenges_caught': sum(r['baseline_action'] == 'clarify' for r in challenges),
               'extractor_errors': sum(r['extractor_error'] is not None for r in rows),
               'baseline_errors': sum(r['baseline_error'] is not None for r in rows),
               'standalone_screen': gates, 'standalone_screen_passed': all(gates.values()),
               'end_to_end_promotion_screen': 'not_assessed_no_router_integration_or_final_pipeline_test',
               'tuned': False, 'integrated': False, 'heldout_v3_rerun': False,
               'before': before, 'after': verify(), 'finished_at_utc': datetime.now(timezone.utc).isoformat()}
    if summary['before'] != summary['after']:
        raise ValueError('Inputs changed during run')
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
