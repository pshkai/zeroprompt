"""Structural and lexical audit only: never imports or calls the router."""
from collections import Counter
from difflib import SequenceMatcher
import argparse
import ast
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent


def normalize(text):
    return ' '.join(re.findall(r'\w+', text.split('SOURCE:', 1)[0].casefold()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', choices=['v1', 'v2', 'v3'], default='v3')
    version = parser.parse_args().version
    requests = json.loads((HERE / f'requests.{version}.json').read_text(encoding='utf-8'))['requests']
    labels = json.loads((HERE / f'labels.{version}.json').read_text(encoding='utf-8'))['labels']
    expected = dict(writing=20, summarization=20, reasoning=20, coding=20,
                    ambiguous=15, unsupported=15, multiple_tasks=10)
    assert len(requests) == 120
    assert len({r['id'] for r in requests}) == len(requests)
    assert len({r['id'] for r in labels}) == len(labels) == 120
    assert {r['id'] for r in requests} == {r['id'] for r in labels}
    assert Counter(r['proposed_category'] for r in labels) == expected
    normalized = [normalize(r['prompt']) for r in requests]
    assert len(set(normalized)) == len(normalized), 'Duplicate effective instruction'
    corpus = []
    sources = ['data/training.json', 'data/development_probes.json', 'demo/cases.json']
    for name in sources:
        data = json.loads((BACKEND / name).read_text(encoding='utf-8'))
        for row in data.get('examples', data.get('cases', [])):
            text = row.get('text') or row.get('request', {}).get('prompt')
            corpus.append((name, row['id'], normalize(text)))
    # Parse Python string literals without executing test modules.
    for file in (BACKEND/'tests').glob('*.py'):
        for node in ast.walk(ast.parse(file.read_text(encoding='utf-8'))):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) >= 10:
                corpus.append((str(file.relative_to(BACKEND.parent)), str(node.lineno), normalize(node.value)))
    # JS extraction is approximate and supplemental to the recorded manual review.
    for file in [BACKEND.parent/'dist/app.js', BACKEND/'tests/frontend.test.cjs']:
        for n, match in enumerate(re.finditer(r"[\"']([^\"'\r\n]{10,})[\"']", file.read_text(encoding='utf-8')), 1):
            corpus.append((str(file.relative_to(BACKEND.parent)), str(n), normalize(match.group(1))))
    for file in (BACKEND/'examples').glob('*.json'):
        data = json.loads(file.read_text(encoding='utf-8'))
        if isinstance(data, dict) and isinstance(data.get('prompt'), str):
            corpus.append((str(file.relative_to(BACKEND)), 'prompt', normalize(data['prompt'])))
    exact, near = [], []
    for row, text in zip(requests, normalized):
        ranked = sorted(((SequenceMatcher(None, text, old).ratio(), source, ident)
                         for source, ident, old in corpus), reverse=True)
        score, source, ident = ranked[0]
        if score == 1:
            exact.append(dict(id=row['id'], source=source, source_id=ident))
        if score >= .72:
            near.append(dict(id=row['id'], similarity=round(score, 4), source=source, source_id=ident))
    internal = []
    for i, a in enumerate(normalized):
        for j in range(i):
            score = SequenceMatcher(None, a, normalized[j]).ratio()
            if score >= .72:
                internal.append(dict(ids=[requests[j]['id'], requests[i]['id']], similarity=round(score, 4)))
    report = dict(dataset_version=version, type='structural_and_lexical_audit_not_router_evaluation', counts=expected,
                  exact_overlaps=exact, lexical_review_flags=near, internal_lexical_flags=internal,
                  note='Lexical similarity cannot establish semantic independence. Team review required. Test-string extraction is approximate.',
                  team_review_complete=all(r['review_status']=='approved' and r['final_category'] for r in labels))
    (HERE/f'dataset-audit.{version}.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report, indent=2))
    return 1 if exact else 0


if __name__ == '__main__':
    raise SystemExit(main())
