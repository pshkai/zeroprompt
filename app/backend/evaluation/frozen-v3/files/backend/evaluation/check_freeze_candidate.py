"""Verify the v3 candidate package without inference, network access or writes."""
from collections import Counter
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def read(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'))


def main():
    manifest = read('freeze-candidate.v3.json')
    errors = []
    for name, digest in manifest['files_sha256'].items():
        path = (REPO / name).resolve()
        if not path.is_relative_to(REPO) or not path.is_file():
            errors.append('Missing or out-of-repository path: ' + name)
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            errors.append('Changed file: ' + name)
    requests = read('requests.v3.json')['requests']
    labels = read('labels.v3.json')['labels']
    review = read('overlap-decisions.v3.json')
    counts = Counter(row['proposed_category'] for row in labels)
    expected = dict(writing=20, summarization=20, reasoning=20, coding=20,
                    ambiguous=15, unsupported=15, multiple_tasks=10)
    if counts != expected:
        errors.append('Incorrect category counts.')
    for rows in (requests, labels, review['records']):
        if len(rows) != 120 or len({row['id'] for row in rows}) != 120:
            errors.append('Missing or duplicate IDs.')
    if not ({row['id'] for row in requests} == {row['id'] for row in labels}
            == {row['id'] for row in review['records']}):
        errors.append('Request, key and review IDs differ.')
    by_id = {row['id']: row for row in labels}
    for row in review['records']:
        key = by_id.get(row['id'], {})
        if row['category'] != key.get('proposed_category') or row['overlap_issue_status'] != 'resolved_editorially':
            errors.append('Unresolved or inconsistent review: ' + row['id'])
    for row in labels:
        task = row['proposed_category'] if row['proposed_category'] in ('writing', 'summarization', 'reasoning', 'coding') else None
        if row['expected_task'] != task or row['expected_action'] != ('route' if task else 'clarify'):
            errors.append('Inconsistent key: ' + row['id'])
    audit = read('dataset-audit.v3.json')
    if audit['exact_overlaps'] or review['open_editorial_overlap_issues']:
        errors.append('Open overlap issues.')
    if manifest['frozen'] or manifest['evaluation_run']:
        errors.append('This verifier expects an unfrozen, unrun candidate manifest.')
    team_complete = all(row.get('reviewer_1') and row.get('reviewer_2')
                        and row.get('reviewer_1_category') and row.get('reviewer_2_category')
                        and row.get('final_category') and row.get('review_status') == 'approved'
                        for row in labels)
    print(json.dumps(dict(package_integrity_passed=not errors, errors=errors,
                          requests=len(requests), category_counts=counts,
                          editorial_overlap_resolved=review['open_editorial_overlap_issues'] == 0,
                          independent_team_review_complete=bool(team_complete),
                          final_freeze_ready_under_protocol=not errors and bool(team_complete),
                          frozen=False, evaluation_run=False,
                          note='Read-only checks; no router, baseline or evaluator executed.'), indent=2))
    # Candidate preparation is valid even when genuine independent approval is pending.
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
