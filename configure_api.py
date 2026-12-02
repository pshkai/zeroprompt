"""Configure a server-side key outside the project; never put keys in chat."""
from pathlib import Path
import argparse,getpass,json,os

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check',action='store_true',help='Report presence only, never the key.')
args=parser.parse_args()
folder=Path.home()/'.zeroprompt'
target=folder/'credentials.json'
if args.check:
    print('Environment key configured:',bool(os.environ.get('OPENAI_API_KEY')))
    print('Private configuration exists:',target.is_file())
else:
    key=getpass.getpass('OpenAI API key (hidden; saved outside project): ').strip()
    if not key or any(c.isspace() for c in key):raise SystemExit('Expected a nonempty key without whitespace.')
    folder.mkdir(mode=0o700,exist_ok=True)
    fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,'w') as stream:json.dump({'api_key':key},stream)
    print('Saved outside the project. The key was not printed. Refresh the application to check model access.')
    print('This application enforces its $2 local testing ledger; do not delete the ledger to reset spending.')
