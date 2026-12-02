"""Read-only validation of the accepted v3 key; no inference or network calls."""
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
COUNTS = dict(writing=20, summarization=20, reasoning=20, coding=20,
              ambiguous=15, unsupported=15, multiple_tasks=10)


def read(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'))


def validate(requests, labels, decisions, records):
    errors = []
    expected_ids = {f'eval-{n:03}' for n in range(1, 121)}
    for name, rows in [('requests', requests), ('labels', labels), ('decisions', decisions), ('records', records)]:
        if len(rows) != 120 or {r.get('id') for r in rows} != expected_ids:
            errors.append(name + ': incomplete or duplicate IDs')
    if errors:
        return errors
    req = {r['id']: r for r in requests}
    review = {r['id']: r for r in decisions}
    notes = {r['id']: r for r in records}
    instructions = set()
    for r in requests:
        text = r.get('prompt')
        if not isinstance(text, str) or not text.strip() or len(text) > 50000:
            errors.append(r['id'] + ': invalid prompt')
            continue
        normalized = ' '.join(re.findall(r'\w+', text.split('SOURCE:', 1)[0].casefold()))
        if normalized in instructions:
            errors.append(r['id'] + ': duplicate effective instruction')
        instructions.add(normalized)
        if set(r) != {'id', 'prompt', 'language'} or r['language'] != 'en':
            errors.append(r['id'] + ': unexpected request metadata')
    if Counter(r.get('final_category') for r in labels) != COUNTS:
        errors.append('Incorrect final category counts')
    for row in labels:
        ident = row['id']
        category = row.get('final_category')
        task = category if category in ('writing', 'summarization', 'reasoning', 'coding') else None
        if category not in COUNTS or category != row.get('proposed_category'):
            errors.append(ident + ': unexpected category change')
        if row.get('expected_task') != task or row.get('expected_action') != ('route' if task else 'clarify'):
            errors.append(ident + ': inconsistent task/action')
        if row.get('review_status') != 'validated_single_editorial_review' or not row.get('rationale'):
            errors.append(ident + ': missing validation or rationale')
        if any(row.get(k) is not None for k in ('reviewer_1', 'reviewer_2', 'adjudicator', 'reviewer_1_category', 'reviewer_2_category')):
            errors.append(ident + ': unexpected human-review attribution')
        if review[ident]['category'] != category or review[ident]['overlap_issue_status'] != 'resolved_editorially':
            errors.append(ident + ': inconsistent overlap record')
        note = notes[ident]
        if note['accepted_category'] != category or note['rationale'] != row['rationale']:
            errors.append(ident + ': inconsistent label record')
        digest = hashlib.sha256(req[ident]['prompt'].encode()).hexdigest()
        if note['request_sha256'] != digest:
            errors.append(ident + ': review bound to different prompt')
    return errors


def main():
    requests = read('requests.v3.json')['requests']
    key = read('labels.v3.validated.json')
    labels = key['labels']
    decisions = read('overlap-decisions.v3.json')['records']
    records = read('label-validation.v3.json')['records']
    errors = validate(requests, labels, decisions, records)
    manifest = read('validated-candidate.v3.json')
    original = read('freeze-candidate.v3.json')['files_sha256']
    required = set(original) | {
        'backend/evaluation/' + name for name in (
            'labels.v3.validated.json', 'label-validation.v3.json',
            'PROTOCOL.validated-v3.md', 'LABELING-RULES.validated-v3.md', 'validate_v3.py')}
    if set(manifest['files_sha256']) != required:
        errors.append('Manifest coverage differs from required original and validation files')
    if any(manifest['files_sha256'].get(name) != digest for name, digest in original.items()):
        errors.append('Original candidate hashes were altered')
    for name, digest in manifest['files_sha256'].items():
        path = (REPO / name).resolve()
        if not path.is_relative_to(REPO) or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            errors.append('File integrity failure: ' + name)
    if key['validation_method'] != 'single_disclosed_editorial_review' or key['independent_human_review'] is not False:
        errors.append('Invalid review provenance')
    if manifest['frozen'] or manifest['evaluation_run']:
        errors.append('Unexpected freeze or evaluation state')
    # Deliberate in-memory corruption verifies the validator rejects broken keys.
    tests = {}
    altered = deepcopy(labels); altered[0]['expected_action'] = 'invalid'
    tests['wrong_action_rejected'] = bool(validate(requests, altered, decisions, records))
    altered = deepcopy(labels); altered[0]['id'] = altered[1]['id']
    tests['duplicate_id_rejected'] = bool(validate(requests, altered, decisions, records))
    altered = deepcopy(labels); altered[0]['final_category'] = 'invalid'
    tests['wrong_category_rejected'] = bool(validate(requests, altered, decisions, records))
    altered = deepcopy(labels); altered[0]['reviewer_1'] = 'fabricated'
    tests['human_attribution_rejected'] = bool(validate(requests, altered, decisions, records))
    altered = deepcopy(requests); altered[0]['prompt'] += ' changed'
    tests['changed_prompt_rejected'] = bool(validate(altered, labels, decisions, records))
    altered = deepcopy(requests); altered[0]['expected_task'] = 'reasoning'
    tests['label_leakage_rejected'] = bool(validate(altered, labels, decisions, records))
    if not all(tests.values()):
        errors.append('Negative validation checks failed')
    print(json.dumps(dict(validation_passed=not errors, errors=errors, requests=120,
                          category_counts=COUNTS, negative_checks=tests,
                          validation_method=key['validation_method'], independent_human_review=False,
                          ready_to_freeze=not errors, frozen=False, evaluation_run=False), indent=2))
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
