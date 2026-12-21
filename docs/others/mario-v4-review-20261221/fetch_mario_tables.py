"""Fetch only pinned public comparison tables for local review; never publish them."""
from pathlib import Path
import hashlib,json,urllib.request
O=Path(__file__).parent;m=json.loads((O/'SOURCE_SNAPSHOT.json').read_text(encoding='utf-8'));folder=O/'remote/data';folder.mkdir(parents=True,exist_ok=True)
for name,expected in m['tables'].items():
 p=folder/name
 if not p.exists():
  u=f"https://raw.githubusercontent.com/{m['repository']}/{m['commit']}/data/{name}"
  data=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Vehicles-local-audit'}),timeout=60).read()
  if hashlib.sha256(data).hexdigest()!=expected['sha256']:raise ValueError('Remote identity mismatch: '+name)
  p.write_bytes(data)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=expected['sha256']:raise ValueError('Local identity mismatch: '+name)
print('22 pinned tables verified; external payloads remain local and untracked')