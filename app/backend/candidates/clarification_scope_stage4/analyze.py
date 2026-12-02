"""Standalone raw-request inspection; never invokes the working router."""
import argparse
import json
from extractor import extract
from policy import decide


def analyze(text):
    result = extract(text)
    result['decision'] = decide(result['frame'])
    result['decision']['basis'] = 'automatic_rule_extraction'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--text', required=True)
    args = parser.parse_args()
    print(json.dumps(analyze(args.text), indent=2))
