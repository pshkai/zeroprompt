"""Single observed-development diagnostic; no router calls, fitting or tuning."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from analyze import analyze
from policy import decide

HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    for name, value in json.loads((HERE / 'run-binding.json').read_text())['files_sha256'].items():
        if digest(HERE / name) != value:
            raise ValueError('Bound input changed: ' + name)
    for name, value in json.loads((HERE / 'preservation.json').read_text())['files_sha256'].items():
        if digest(HERE.parents[2] / name) != value:
            raise ValueError('Protected file changed: ' + name)


def signature(frame):
    # Content-only operations are deliberately excluded: extraction concerns requests.
    return Counter((o['task'], o['capability'], o['commitment'], o['negated'])
                   for o in frame['operations'] if o['role'] == 'requested')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', choices=['development-check-run1'], default='development-check-run1')
    args = parser.parse_args()
    verify()
    out = HERE / args.run
    out.mkdir(exist_ok=False)
    cases = json.loads((HERE / 'annotations.json').read_text())['cases']
    rows = []
    for c in cases:
        row = {'id': c['id'], 'expected': c['expected'], 'error': None}
        try:
            actual = analyze(c['frame']['text'])  # Gold facts never enter extraction.
            oracle = decide(c['frame'])
            decision = actual['decision']
            row.update(actual=actual, oracle_policy=oracle,
                       action_correct=decision['action'] == c['expected']['action'],
                       reason_correct=decision['reason'] == c['expected']['reason'],
                       oracle_correct=(oracle['action'], oracle['reason']) == (c['expected']['action'], c['expected']['reason']),
                       operation_signature_exact=signature(actual['frame']) == signature(c['frame']),
                       relations_exact=sorted((r['kind'], r['from'], r['to']) for r in actual['frame']['relations']) == sorted((r['kind'], r['from'], r['to']) for r in c['frame']['relations']),
                       frame_fields={k: actual['frame'][k] == c['frame'][k] for k in ['data_origin', 'context', 'commitment']})
        except Exception as exc:
            row.update(error=f'{type(exc).__name__}: {exc}', action_correct=False, reason_correct=False,
                       oracle_correct=False, operation_signature_exact=False, relations_exact=False, frame_fields={})
        rows.append(row)
    (out / 'raw.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in rows), encoding='utf-8')
    summary = {'kind': 'post_revision_observed_development_regression_not_validation', 'cases': len(rows),
               'action_correct': sum(r['action_correct'] for r in rows),
               'reason_correct': sum(r['reason_correct'] for r in rows),
               'oracle_frame_policy_correct': sum(r['oracle_correct'] for r in rows),
               'operation_signature_exact': sum(r['operation_signature_exact'] for r in rows),
               'relation_graph_exact': sum(r['relations_exact'] for r in rows),
               'relation_mismatch_ids': [r['id'] for r in rows if not r['relations_exact']],
               'frame_fields_correct': {k: sum(r['frame_fields'].get(k, False) for r in rows) for k in ['data_origin', 'context', 'commitment']},
               'errors': sum(r['error'] is not None for r in rows),
               'unresolved': [r['id'] for r in rows if r.get('actual', {}).get('decision', {}).get('action') == 'unresolved'],
               'action_mismatch_ids': [r['id'] for r in rows if not r['action_correct']],
               'reason_mismatch_ids': [r['id'] for r in rows if not r['reason_correct']],
               'trained': False, 'classifier_tuned': False, 'extractor_rules_revised': True, 'integrated': False, 'heldout_run': False}
    verify()
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
