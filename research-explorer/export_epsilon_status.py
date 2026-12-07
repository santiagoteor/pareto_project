"""Read archived epsilon jobs for presentation only; never run scientific evaluation."""
import argparse,base64,gzip,hashlib,json,re
from pathlib import Path
SITE=Path(__file__).resolve().parent
ROOT=SITE.parent
DEFAULT_CASES=('N50-B10-driving-101','N8-B10-driving-101','N20-B10-driving-101')
def unpack(path):
 return json.loads(gzip.decompress(base64.b64decode(re.search(r"atob\('([^']+)'\)",path.read_text(encoding='utf-8')).group(1))))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def collect(key,index):
 cell=next(x for x in index['cases'] if x['key']==key);source=ROOT/cell['source']
 if digest(source)!=cell['source_sha256']:raise ValueError('COMPLETE identity mismatch: '+key)
 done=json.loads(source.read_text(encoding='utf-8'));folder=source.parent;sources={cell['source']:digest(source)}
 def read(relative):
  path=folder/relative;expected=next((v for k,v in done['artifact_sha256'].items() if k.replace(chr(92),'/')==relative),None)
  if expected is None or digest(path)!=expected:raise ValueError('Archived artifact identity mismatch: '+str(path))
  sources[path.relative_to(ROOT).as_posix()]=expected
  return json.loads(path.read_text(encoding='utf-8'))
 jobs=[];explored=[]
 for path in sorted((folder/'epsilon').glob('*.json')):
  x=read('epsilon/'+path.name);job=read('jobs/C-epsilon-'+path.name)
  if not job['complete']:raise ValueError('Incomplete job: '+str(path))
  admissible=[p for p in x['exploration'] if p['objectives'][1]<=x['epsilon']+1e-8]
  if {p['id'] for p in admissible}!={p['id'] for p in x['admissible']}:raise ValueError('Admissibility mismatch')
  if bool(x['best'])!=bool(admissible):raise ValueError('Target status mismatch')
  explored.extend(x['exploration'])
  jobs.append(dict(job=path.stem,epsilon=x['epsilon'],complete=job['complete'],attained=x['best'] is not None,exploration_count=len(x['exploration']),admissible_count=len(admissible),minimum_explored_H=min((p['objectives'][1] for p in x['exploration']),default=None)))
 b=read('B.json')['solutions'];c=read('fronts/C.json');w=read('fronts/weighted.json');eps=read('fronts/epsilon.json');chunk=unpack(SITE/cell['chunk'])
 counts={f['key'].split('/')[-1]:len(f['points']) for f in chunk['fronts']}
 for method,rows in [('B',b),('C',c),('weighted_sum',w),('epsilon_constraint',eps)]:
  if counts[method]!=len(rows) or cell['front_counts'][method]!=len(rows):raise ValueError('Export count mismatch: '+key+' '+method)
  exported=next(f['points'] for f in chunk['fronts'] if f['key'].endswith('/'+method))
  if {(p['id'],tuple(p['objectives'])) for p in rows}!={(p['id'],tuple(p['objectives'])) for p in exported}:raise ValueError('Export identity mismatch: '+key+' '+method)
 return dict(jobs=jobs,completed_jobs=sum(x['complete'] for x in jobs),attained_targets=sum(x['attained'] for x in jobs),exploration_appearances=len(explored),distinct_exploration_solutions=len({p['id'] for p in explored}),front_counts=counts,B_definition='Fixed-plan biobjective DP, not an independent epsilon search',sources=sources)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--case',action='append');args=p.parse_args()
 index=unpack(SITE/'final/index.js');cases={key:collect(key,index) for key in args.case or DEFAULT_CASES}
 payload=dict(schema=1,scope='Archived independent epsilon jobs; presentation only; no cross-credit',cases=cases)
 (SITE/'epsilon-status.js').write_text('window.VEHICLES_EPSILON_STATUS='+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
 print(json.dumps({k:dict(jobs=v['completed_jobs'],attained=v['attained_targets'],counts=v['front_counts']) for k,v in cases.items()}))
if __name__=='__main__':main()
