from pathlib import Path
import json,hashlib
D=Path(__file__).parent;R=D.parents[1]
m=json.loads((D/'MANIFEST.json').read_text(encoding='utf-8'))
for name,entry in m['files'].items():
 p=R/name
 if not p.exists():raise SystemExit('MISSING: '+name)
 if hashlib.file_digest(p.open('rb'),'sha256').hexdigest()!=entry['sha256']:raise SystemExit('HASH MISMATCH: '+name)
print(str(len(m['files']))+' delivery files verified')
