"""Build an immutable execution snapshot; active root implementation stays untouched."""
import json,shutil,hashlib,zipfile
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def replace(s,a,b):
 if a not in s:raise RuntimeError('Expected validated source anchor missing: '+a[:90])
 return s.replace(a,b)
def main():
 root=P/'research/runtime-snapshots/zero-od-v1'
 if root.exists():raise RuntimeError('Never overwrite frozen runtime')
 root.mkdir(parents=True)
 files=[P/'bootstrap.py',*list((P/'src').rglob('*.py')),*list((P/'experiments').glob('*.py'))]
 for f in files:
  target=root/f.relative_to(P);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,target)
 shutil.copy2(P/'scripts/zero_od_support.py',root/'src/arc_routing/zero_od.py')
 f=root/'src/arc_routing/catalogue.py';s=f.read_text(encoding='utf-8')
 s=replace(s,"    r=body['routes'][0];pid=physical_id(body)","""    r=body['routes'][0];stationary=False
    if a['location']==b['location']:
     if hints[i]!=hints[j] or r['distance']!=0 or r['duration']!=0 or len(set(map(tuple,r['geometry']['coordinates'])))!=1:raise ValueError('Coincident coordinates lack same-phantom zero-route evidence')
     stationary=True
    pid=key(['stationary-service-transfer',mode,i,j,physical_id(body)]) if stationary else physical_id(body)""")
 s=replace(s,"support=read(support_file) if support_file.exists() else evaluate_path(context,body,mode,fields)","support=read(support_file) if support_file.exists() else (__import__('src.arc_routing.zero_od',fromlist=['stationary_support']).stationary_support() if stationary else evaluate_path(context,body,mode,fields))")
 s=replace(s,"'origin':i,'destination':j,'body':body", "'origin':i,'destination':j,'stationary_transfer':stationary,'stationary_evidence':{'same_weighted_hint':True,'route_body_sha256':key(body)} if stationary else None,'body':body")
 s=replace(s," for p in paths.values():\n  groups[p['destination']]['in'].setdefault(terminal(p,True),p)\n  groups[p['origin']]['out'].setdefault(terminal(p,False),p)",""" for p in paths.values():
  if p.get('stationary_transfer'):continue
  # Every cross-alias direction pair still needs the exact original-profile witness.
  for stop,snap in enumerate(snaps):
   if snap['location']==snaps[p['destination']]['location']:groups[stop]['in'].setdefault(terminal(p,True),p)
   if snap['location']==snaps[p['origin']]['location']:groups[stop]['out'].setdefault(terminal(p,False),p)""")
 f.write_text(s,encoding='utf-8')
 f=root/'src/arc_routing/search.py';s=f.read_text(encoding='utf-8');s=replace(s,"   joins=[self.cat['transitions'][key([stop,terminal(a,True),terminal(b,False)])]['valid'] for stop,a,b in zip(r,legs,legs[1:])]","   from .zero_od import valid_joins\n   joins=[valid_joins(self.cat,r,[p['id'] for p in legs])]")
 s=replace(s,"      joins=all(self.cat['transitions'].get(key([stop,self.terminals[a][0],self.terminals[b][1]]),{}).get('valid',False) for stop,a,b in zip(t['order'],t['path_ids'],t['path_ids'][1:]))","      from .zero_od import valid_joins\n      joins=valid_joins(self.cat,t['order'],t['path_ids'])")
 f.write_text(s,encoding='utf-8')
 f=root/'experiments/arc_campaign.py';s=f.read_text(encoding='utf-8');s=replace(s,'from bootstrap import activate,PROJECT','from bootstrap import activate,PROJECT,CODE');s=s.replace("PROJECT/'experiments/","CODE/'experiments/").replace("PROJECT/'src/arc_routing'","CODE/'src/arc_routing'")
 s=replace(s,'     if duplicates:',"     if duplicates and not cfg.get('validated_zero_od',False):")
 f.write_text(s,encoding='utf-8')
 config=json.loads((P/'configs/arc-definitive.json').read_text(encoding='utf-8'));config.update(sizes=[50],neighborhoods=['B04'],modes=['driving'],validated_zero_od=True,scope='Deferred standalone N50 Ribera driving supplement; original campaign and its blocked record unchanged; same science/budgets/resources.')
 (P/'configs/arc-zero-od.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
 manifest={'base_commit':'6dd107d','base_files':{str(f.relative_to(P)):sha(f) for f in files},'snapshot_sources':{str(f.relative_to(root)):sha(f) for f in root.rglob('*.py')},'active_campaign_modified':False}
 (root/'MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');print(root)
if __name__=='__main__':main()
