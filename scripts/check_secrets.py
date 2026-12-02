"""Check publishable files, nested archives and optional Git history without printing secrets."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile,is_zipfile
import argparse,json,re,subprocess

ROOT=Path(__file__).resolve().parents[1]
PATTERNS={
 'provider_key':rb'\bsk-(?:proj-|or-v1-|svcacct-)?[A-Za-z0-9_-]{32,}',
 'github_token':rb'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,})',
 'private_key':rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----',
 'aws_access_key':rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
 'google_key':rb'\bAIza[0-9A-Za-z_-]{35}\b',
}
findings=[];scanned=0;expanded=0
def forbidden(name):
 p=Path(name)
 return (p.name in ('credentials.json','openrouter_credentials.json') or p.suffix in ('.sqlite3','.sqlite','.db','.pem','.key') or (p.name.startswith('.env') and p.name not in ('.env.example','.env.sample')))
def inspect(label,data,depth=0):
 global scanned,expanded
 scanned+=1
 for name,pattern in PATTERNS.items():
  if re.search(pattern,data):findings.append({'location':label,'kind':name})
 if is_zipfile(BytesIO(data)):
  if depth>=5:raise ValueError('Nested archive depth exceeds scan limit: '+label)
  with ZipFile(BytesIO(data)) as z:
   for info in z.infolist():
    if info.is_dir():continue
    expanded+=info.file_size
    if expanded>500*1024*1024:raise ValueError('Archive expansion exceeds scan limit')
    if forbidden(info.filename):findings.append({'location':label+'!'+info.filename,'kind':'private_file'})
    inspect(label+'!'+info.filename,z.read(info),depth+1)
def git(*args,input=None):
 return subprocess.run(['git','-C',str(ROOT),*args],input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--history',action='store_true');args=parser.parse_args()
 for p in ROOT.rglob('*'):
  if not p.is_file() or any(x in ('.git','__pycache__','node_modules') for x in p.relative_to(ROOT).parts):continue
  name=p.relative_to(ROOT).as_posix()
  if forbidden(name):findings.append({'location':name,'kind':'private_file'})
  inspect(name,p.read_bytes())
 blobs=0
 if args.history:
  objects=git('rev-list','--objects','--all').splitlines()
  ids=[x.split(b' ',1)[0] for x in objects]
  metadata=git('cat-file','--batch-check',input=b'\n'.join(ids)+b'\n').splitlines()
  ids=[x.split()[0] for x in metadata if len(x.split())==3 and x.split()[1] in (b'blob',b'commit',b'tag')]
  stream=BytesIO(git('cat-file','--batch',input=b'\n'.join(ids)+b'\n'))
  for oid in ids:
   header=stream.readline().split();size=int(header[2]);data=stream.read(size);stream.read(1)
   inspect('history:'+oid.decode(),data);blobs+=header[1]==b'blob'
 print(json.dumps({'scanned_files_and_members':scanned,'historical_blobs':blobs,'findings':findings}))
 if findings:raise SystemExit(1)
if __name__=='__main__':main()
