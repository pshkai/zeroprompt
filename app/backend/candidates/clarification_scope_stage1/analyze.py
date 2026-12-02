"""Local inspection CLI. Raw-text semantic extraction is deliberately unimplemented."""
import argparse
import json
from pathlib import Path
from policy import decide
from scope_contract import span


def scaffold(text):
    if not text.strip():
        raise ValueError('Nonempty input required')
    regions = []
    marker = text.find('SOURCE:')
    if marker > 0:
        regions.append({'role': 'instruction', 'span': span(text, text[:marker])})
        if text[marker + 7:]:
            regions.append({'role': 'content', 'span': {'start': marker + 7, 'end': len(text), 'text': text[marker + 7:]}})
    else:
        regions.append({'role': 'uncertain', 'span': span(text, text)})
    return {'text': text, 'regions': regions, 'evidence': [span(text, text)],
            'operations': [], 'relations': [], 'data_origin': 'unspecified',
            'context': 'uncertain', 'commitment': 'uncertain', 'complete': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--text')
    group.add_argument('--frame', type=Path)
    args = parser.parse_args()
    frame = json.loads(args.frame.read_text(encoding='utf-8')) if args.frame else scaffold(args.text)
    print(json.dumps({'frame': frame, 'decision': decide(frame)}, indent=2))
