"""Archived-results-only publication export. No optimizer, spatial engine or certifier imports."""
from pathlib import Path
import csv,json,hashlib,sqlite3,statistics,gzip
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/publication-20261208'; WEB=ROOT/'research-explorer/reporting/publication'
TOL=1e-9
SOURCES={}
def read(p,expected=None):
 p=Path(p);raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest()
 if expected:assert h==expected,str(p)
 SOURCES[p.relative_to(ROOT).as_posix()]=h
 return json.loads(raw.decode('utf-8-sig'))
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
def table(name,rows):
 if not rows:return
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def nd(points):
 from bisect import bisect_left,bisect_right
 values=sorted({p['physical']:p for p in points}.values(),key=lambda p:(p['objectives'][0],p['objectives'][1],p['physical']))
 costs=[p['objectives'][0] for p in values];mins=[];best=float('inf')
 for p in values:best=min(best,p['objectives'][1]);mins.append(best)
 out=[]
 for p in values:
  c,h=p['objectives'];i=bisect_left(costs,c-TOL)-1;j=bisect_right(costs,c+TOL)-1
  if i>=0 and mins[i]<=h+TOL:continue
  if j>=0 and mins[j]<h-TOL:continue
  out.append(p)
 return out
def hv(points,ref):
 best=1.;v=0.;rc,rh=ref
 for c,h in sorted({tuple(p['objectives']) for p in points}):
  x,y=c/rc,h/rh
  if x>1 or y>=best:continue
  v+=(1-x)*(best-y);best=y
 return v
def main():
 OUT.mkdir(parents=True,exist_ok=True);WEB.mkdir(parents=True,exist_ok=True)
 evidence=read(ROOT/'docs/scientific-final/evidence.json');closure=read(ROOT/'docs/scientific-final/source/CONSOLIDATED_COMPLETION.json')
 assert len(evidence['cells'])==135 and len(evidence['domains'])==27 and closure['complete']
 domains={d['case']:d for d in evidence['domains']};allpoints={};dbcache={};initials=[];jobs=[];epsrows=[];frontrows=[];traces=[];index=[];preservation={}
 for cell in evidence['cells']:
  case,seed=cell['case'],cell['seed'];folder=ROOT/Path(cell['source']).parent;done=read(folder/'COMPLETE.json',cell['source_sha256']);identity=done['cache_domain'];init=read(folder/'initialization.json',done['artifact_sha256']['initialization.json']);eps=domains[case]['epsilon'];ref=eps['HV_reference'];pool=init['solutions']
  dbpath=Path(done['cache']);key=str(dbpath)
  if key not in dbcache:
   st=dbpath.stat();preservation[key]=[st.st_size,st.st_mtime_ns]
   con=sqlite3.connect(dbpath.resolve().as_uri()+'?mode=ro',uri=True)
   assert json.loads(con.execute('select payload from metadata where id=1').fetchone()[0])==identity
   points=[]
   for physical,sid,obj,cert,oseed,stage in con.execute("select s.physical,s.source_id,json_extract(s.row_json,'$.objectives'),s.certificate,o.seed,o.stage from solutions s left join origins o on o.physical=s.physical"):
    ce=json.loads(cert);assert ce['validated_solutions']==1
    bc=ce.get('batch_certificate',ce)
    assert all(bc.get(k,False) for k in ['complete_deliveries','capacity_duration_continuity','physical_paths_preserved'])
    points.append(dict(physical=physical,id=sid,objectives=json.loads(obj),origin_seed=oseed,origin_stage=stage,availability='First certification origin retained; exact discovery time not recorded',certificate_source=key))
   con.close();dbcache[key]=(identity,points)
  assert dbcache[key][0]==identity
  allpoints.setdefault(case,{}) .update({p['physical']:p for p in dbcache[key][1]})
  initials.append(dict(case=case,seed=seed,shared_pool_count=len(pool),charged_plans=init['charged_initialization_plans'],source=(folder/'initialization.json').relative_to(ROOT).as_posix(),provenance=init['provenance'],individual_initial_not_inferred=True))
  selection=dict(case=case,seed=seed,initial=pool,fronts=cell['fronts'],jobs=[],epsilon=eps,reference=domains[case]['reference'].get('solutions',[]),source=cell['source'])
  for path in sorted((folder/'jobs').glob('*.json')):
   rel='jobs/'+path.name;expected=next(v for k,v in done['artifact_sha256'].items() if k.replace('\\','/')==rel);job=read(path,expected)
   method='economic_reference' if job['tag'].startswith('A-') else 'epsilon_constraint' if job['epsilon'] is not None else 'weighted_sum';admissible=[p for p in job['solutions'] if job['epsilon'] is None or p['objectives'][1]<=job['epsilon']+1e-8]
   initial=job.get('initial_incumbent');jr=dict(case=case,seed=seed,job=job['tag'],method=method,epsilon=job['epsilon'],alpha=job['alpha'],initial_C=initial['objectives'][0] if initial else None,initial_H=initial['objectives'][1] if initial else None,initial_physical=initial.get('physical') if initial else None,initial_admissible=initial.get('epsilon_admissible') if initial else None,shared_initial_pool=len(pool),retained_certified=len(job['solutions']),admissible_retained=len(admissible),ND_physical=len(nd(admissible)),HV=hv(admissible,ref),reference_C=ref[0],reference_H=ref[1],source=path.relative_to(ROOT).as_posix(),initialization_charge=job['charged_initialization_plans'],new_budget_units=job['new_budget_units'],search_seconds=job['timing']['search_seconds_including_DP'])
   jobs.append(jr);selection['jobs'].append(dict(tag=job['tag'],method=method,epsilon=job['epsilon'],initial=initial,retained=job['solutions'],front=nd(admissible),HV=jr['HV'],source=jr['source']))
  for k,target in enumerate(eps['epsilon']):
   expected=eps['H_min']+[.25,.5,.75][k]*(eps['H_C']-eps['H_min']);assert abs(expected-target)<1e-10
   epfile=folder/'epsilon'/f'{k}.json';ep=read(epfile,done['artifact_sha256']['epsilon\\'+str(k)+'.json'])
   epsrows.append(dict(case=case,seed=seed,q=[.25,.5,.75][k],H_min_ref=eps['H_min'],H_C_ref=eps['H_C'],epsilon=target,reference_seed=eps.get('reference_seed'),reference_sha256=eps['reference_sha256'],attained=ep['best'] is not None,best_C=ep['best']['objectives'][0] if ep['best'] else None,source=epfile.relative_to(ROOT).as_posix(),epsilon_source=(folder.parents[1]/'domains'/case/'EPSILON.json').relative_to(ROOT).as_posix(),reference_C=ref[0],reference_H=ref[1]))
  for strategy,points in cell['fronts'].items():
   frontrows.append(dict(case=case,seed=seed,strategy=strategy,physical=len(points),HV=hv(points,ref),source=cell['source']))
  filename=f'{case}-{seed}.js';save(OUT/'selections'/f'{case}-{seed}.json',selection)
  (WEB/filename).write_text('window.PUBLICATION_SELECTIONS=window.PUBLICATION_SELECTIONS||{};window.PUBLICATION_SELECTIONS['+json.dumps(f'{case}-{seed}')+']='+json.dumps(selection,separators=(',',':'))+';',encoding='utf-8')
  index.append(dict(key=f'{case}-{seed}',chunk='reporting/publication/'+filename))
  if len(index)%15==0:print('publication selections',len(index),flush=True)
 for case,points in allpoints.items():
  values=list(points.values());front=nd(values);eps=domains[case]['epsilon'];ref=eps['HV_reference']
  payload=dict(case=case,certified=values,front=front,HV=hv(front,ref),reference=ref,scope='Compatible certification store: external to any selected run; not attributed to independent discoveries')
  save(OUT/'domains'/f'{case}.json',payload)
  (WEB/f'{case}-domain.js').write_text('window.PUBLICATION_DOMAINS=window.PUBLICATION_DOMAINS||{};window.PUBLICATION_DOMAINS['+json.dumps(case)+']='+json.dumps(payload,separators=(',',':'))+';',encoding='utf-8')
  for row in epsrows:
   if row['case']==case:
    witnesses=[p for p in values if p['objectives'][1]<=row['epsilon']+1e-8];row['external_admissible_physical']=len(witnesses);row['external_best_C']=min((p['objectives'][0] for p in witnesses),default=None)
 for p,st in preservation.items():assert [Path(p).stat().st_size,Path(p).stat().st_mtime_ns]==st
 table('EPSILON_ORIGINAL.csv',epsrows);table('INITIAL_POOLS.csv',initials);table('RUN_BASES_AND_METRICS.csv',jobs);table('INDIVIDUAL_FRONTS.csv',frontrows)
 budget=list(csv.DictReader((ROOT/'docs/scientific-final/analysis/RESULTADOS_PRESUPUESTOS.csv').open(encoding='utf-8-sig')));b5=[r for r in budget if float(r['premium_budget'])==.05];B={(r['case'],r['seed']):r for r in b5 if r['strategy']=='B'};C={(r['case'],r['seed']):r for r in b5 if r['strategy']=='C'}
 medB=statistics.median(float(r['relative_H_reduction'])*100 for r in B.values());medC=statistics.median(float(r['relative_H_reduction'])*100 for r in C.values());paired=statistics.median((float(C[k]['relative_H_reduction'])-float(B[k]['relative_H_reduction']))*100 for k in B)
 traces=[dict(claim='B median H reduction at +5% cost',source='docs/scientific-final/analysis/RESULTADOS_PRESUPUESTOS.csv',field='relative_H_reduction',operation='median of 135 B rows at premium_budget=.05 times 100',value=medB),dict(claim='C median H reduction at +5% cost',source='docs/scientific-final/analysis/RESULTADOS_PRESUPUESTOS.csv',field='relative_H_reduction',operation='median of 135 C rows at premium_budget=.05 times 100',value=medC),dict(claim='Paired additional C reduction at +5%',source='docs/scientific-final/analysis/RESULTADOS_PRESUPUESTOS.csv',field='case,seed,relative_H_reduction',operation='median of 135 within-pair differences C minus B times 100',value=paired)]
 table('CLAIM_TRACEABILITY.csv',traces)
 summary=dict(domains=len(domains),cells=len(index),jobs=len(jobs),epsilon_jobs=len(epsrows),epsilon_attained=sum(r['attained'] for r in epsrows),B_median_at5_pct=medB,C_median_at5_pct=medC,paired_additional_pp=paired,immutable_database_files=len(preservation),limitations=['Certification stores preserve first origins, not complete discovery timestamps. Absence of a point in a retained job archive does not prove it was never evaluated.','Dominated certified layers are restricted to traceable first-origin records; complete DP journals can include uncertified rows and are not silently promoted.','Empirical domain front is external context and is never inserted into historical run metrics.','Complementary E3 pilot remains separate under its original output; not mixed with the main campaign.'])
 assert len(epsrows)==405 and summary['epsilon_attained']==376
 save(OUT/'SUMMARY.json',summary);save(OUT/'SOURCE_MANIFEST.json',SOURCES);save(OUT/'DATABASE_PRESERVATION.json',preservation)
 (WEB/'index.js').write_text('window.PUBLICATION_INDEX='+json.dumps(index,separators=(',',':'))+';',encoding='utf-8')
 print(json.dumps(summary))
if __name__=='__main__':main()
