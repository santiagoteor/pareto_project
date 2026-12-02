"""Export existing exact references with input-identity checks; no optimization."""
import json,hashlib
from pathlib import Path
from bootstrap import CODE,PROJECT
from scripts.check_archive_conservation import load

def main():
 a=load('route-data.js','encoded');m=load('method-data.js','methodEncoded');sources={}
 def read(f):
  raw=f.read_bytes();sources[str(f.relative_to(PROJECT))]=hashlib.sha256(raw).hexdigest();return json.loads(raw)
 def signature(d):
  return (d['catalogue_sha256'],d['instance_sha256'],d['field'],d['field_source']['sha256'],d['field_source']['units'],d['historical_objective'])
 exact=[f for f in a['fronts'] if f['kind']=='development/exact'];refs={};matches={}
 for f in exact:
  root=(PROJECT/f['source']).parent;done=read(root/'COMPLETE.json');inp=read(root/'INPUTS.json')
  assert done['complete'] and done['validation']['complete_deliveries'] and done['validation']['capacity_duration_continuity']
  assert done['validation']['physical_paths_preserved'] and done['scope'].startswith('Exact objective-vector reference')
  assert all(k in a['paths'] for pt in f['points'] for t in pt['tours'] for k in t['paths'])
  refs[f['key']]={'key':f['key'],'vectors':len(f['points']),'scope':done['scope'],'signature':list(signature(inp)),'source':f['source']}
 for key,r in m['fronts'].items():
  if r['size']!=8 or r['variant']=='dp_single':continue
  inp=read((PROJECT/r['source']).parent/'INPUTS.json')
  for f in exact:
   ref=refs[f['key']]
   if f['area']==r['area'] and f['mode']==r['mode'] and tuple(ref['signature'])==signature(inp):matches[r['key']]=f['key']
 payload={'schema':'vehicles-exact-reference-1','references':refs,'matches':matches,'sources':sources,'scope':'Same instance, acquired catalogue and historical field; not global road-network optimality','new_experiments':0}
 (CODE/'research-explorer/exact-reference.js').write_text('window.EXACT_REFERENCE='+json.dumps(payload,separators=(',',':'))+';\n',encoding='utf-8')
 print(json.dumps({'exact_references':len(refs),'compatible_archived_method_cases':len(matches),'new_experiments':0}))
if __name__=='__main__':main()
