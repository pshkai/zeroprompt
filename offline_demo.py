"""Historical routing computation with illustrative profiles; no provider calls."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent/'app/backend'))
from hybrid_router import Classifier
from selector import route_request
prompt='Draft a friendly email inviting classmates to a study session.'
result=route_request({'prompt':prompt,'priority':'quality','constraints':{'budget_usd':.05}},Classifier())
print('OFFLINE HISTORICAL ROUTING DEMO: illustrative profiles, no generated answer.')
print(json.dumps(result,indent=2))
