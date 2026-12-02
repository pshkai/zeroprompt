"""Opt-in candidate adapter: unchanged learned predict body and selector."""
import argparse
import json
from pathlib import Path
import sys
from types import FunctionType

BACKEND=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(BACKEND))
from hybrid_router import Classifier
from selector import route_request
from profile_registry import parse_json
from scope import check_scope, VERSION


class CandidateClassifier(Classifier):
    # Rebind only this method's scope dependency in a private globals dictionary.
    # No global monkey patch, retraining, threshold override or copied math.
    predict=FunctionType(Classifier.predict.__code__,
                         {**Classifier.predict.__globals__, 'check_scope':check_scope},
                         name='predict')


def route(request):
    # Candidate clarification cannot be bypassed by the existing override feature.
    if request.get('task_override') is not None:
        raise ValueError('Candidate requests do not support task_override; clarify the prompt instead.')
    value=route_request(request,classifier=CandidateClassifier(),catalog=True)
    value['candidate_scope_version']=VERSION
    return value


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request_file',type=Path)
    args=parser.parse_args()
    print(json.dumps(route(parse_json(args.request_file.read_text(encoding='utf-8'))),indent=2))
