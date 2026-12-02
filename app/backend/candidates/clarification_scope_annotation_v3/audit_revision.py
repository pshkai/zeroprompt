"""Annotation-only audit and saved-output rescore. No extractor inference."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'clarification_scope_stage4'
sys.path.insert(0, str(PREVIOUS))
from scope_contract import validate_frame


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signature(frame):
    return Counter((o['task'], o['capability'], o['commitment'], o['negated'])
                   for o in frame['operations'] if o['role'] == 'requested')


def relation_signature(frame):
    return sorted((r['kind'], r['from'], r['to']) for r in frame['relations'])


def main():
    old = read(PREVIOUS / 'annotations.json')['cases']
    revised = read(HERE / 'annotations.json')['cases']
    if len(old) != 52 or [c['id'] for c in old] != [c['id'] for c in revised]:
        raise ValueError('Unexpected corpus membership change')
    changed = [a['id'] for a, b in zip(old, revised) if a != b]
    if changed != ['scope-expand-004']:
        raise ValueError('Unexpected annotation changes')
    for a, b in zip(old, revised):
        validate_frame(b['frame'])
        if a['expected'] != b['expected'] or a['frame']['text'] != b['frame']['text']:
            raise ValueError('Scope labels or request text changed')
    target = next(c for c in revised if c['id'] == changed[0])
    if len(target['frame']['operations']) != 2 or target['frame']['relations'] != [
        {'kind': 'same_artifact_support', 'from': 'op1', 'to': 'op2'}
    ]:
        raise ValueError('Question/method convention not represented')
    raw_path = PREVIOUS / 'development-check-run2/raw.jsonl'
    raw = [json.loads(line) for line in raw_path.read_text(encoding='utf-8').splitlines()]
    if len(raw) != len(revised) or {r['id'] for r in raw} != {c['id'] for c in revised}:
        raise ValueError('Saved output membership mismatch')
    actual = {r['id']: r for r in raw}
    scores = {}
    for name, cases in [('historical_annotations', old), ('revised_annotations', revised)]:
        scores[name] = {
            'operation_signature_matches': sum(signature(actual[c['id']]['actual']['frame']) == signature(c['frame']) for c in cases),
            'action_matches': sum(actual[c['id']]['actual']['decision']['action'] == c['expected']['action'] for c in cases),
            'reason_matches': sum(actual[c['id']]['actual']['decision']['reason'] == c['expected']['reason'] for c in cases),
        }
    target_actual = actual[changed[0]]['actual']['frame']
    result = {'kind': 'annotation_only_rescore_of_saved_development_outputs', 'cases': 52,
              'changed_case_ids': changed, 'new_inference': False, 'extractor_changed': False,
              'training': False, 'tuning': False, 'integration': False, 'heldout_run': False,
              'source_outputs_sha256': digest(raw_path),
              'historical_annotations_sha256': digest(PREVIOUS / 'annotations.json'),
              'revised_annotations_sha256': digest(HERE / 'annotations.json'),
              'scores': scores,
              'target_relation_matches': relation_signature(target_actual) == relation_signature(target['frame']),
              'target_actual_relations': target_actual['relations'],
              'target_revised_relations': target['frame']['relations'],
              'interpretation': 'Any signature-score increase is caused solely by the annotation revision. Not an extractor improvement or new validation; target relation error remains.'}
    protected = read(HERE / 'preservation.json')['files_sha256']
    for name, value in protected.items():
        if digest(HERE.parents[2] / name) != value:
            raise ValueError('Pre-existing file changed: ' + name)
    result['protected_files_verified'] = len(protected)
    with (HERE / 'audit-results.json').open('x', encoding='utf-8') as f:
        f.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
