"""Save a private OpenRouter key outside the project and all submission files."""
from pathlib import Path
import getpass,json,os

key=getpass.getpass('OpenRouter API key (hidden): ').strip()
if not key or any(c.isspace() for c in key):raise SystemExit('Expected a nonempty key without whitespace.')
folder=Path.home()/'.zeroprompt';folder.mkdir(mode=0o700,exist_ok=True)
target=folder/'openrouter_credentials.json'
fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
with os.fdopen(fd,'w',encoding='utf-8') as stream:json.dump({'api_key':key},stream)
print('Saved outside the project. The key was not printed. Refresh the application.')
print('Local OpenRouter cap: $1 total. Set a matching non-resetting limit on the provider key.')
