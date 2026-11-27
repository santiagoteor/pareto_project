"""Compact observational ledger. Never selects solutions or feeds the search."""
import hashlib,json,sqlite3,time
from pathlib import Path
from experiments.run import atomic

class EvaluationLog:
 def __init__(self,out,reference,options,hv):
  self.out=Path(out);self.out.mkdir(parents=True,exist_ok=True);self.reference=list(reference);self.options=options;self.hv=hv;self.path=self.out/'evaluation_log.json';self.state=json.loads(self.path.read_text()) if self.path.exists() else dict(evaluation_calls=0,distinct_solutions=0,repeated_evaluations=0,feasible_calls=0,completed_job_proposals=0,completed_job_screenings=0,incomplete_interrupted_attempt=False,logging_seconds=0.)
  if self.state.get('active_job'):self.state['incomplete_interrupted_attempt']=True
  if int(options.get('evaluation_interval',250))<1 or float(options.get('seconds_interval',5))<=0:raise ValueError('Logging intervals must be positive')
  self.db=sqlite3.connect(self.out/'evaluated_solutions.sqlite');self.db.execute('PRAGMA journal_mode=WAL');self.db.execute('PRAGMA cache_size=-4096');self.db.execute('CREATE TABLE IF NOT EXISTS solutions(id TEXT PRIMARY KEY,plan TEXT,c REAL,h REAL,physical TEXT,first_call INT,last_call INT,calls INT,first_provenance TEXT,last_provenance TEXT,front INT)');self.db.execute('CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,proposals INT,screenings INT)')
  self.front={r[0]:(r[1],r[2]) for r in self.db.execute('SELECT id,c,h FROM solutions WHERE front=1')};n,calls=self.db.execute('SELECT COUNT(*),COALESCE(SUM(calls),0) FROM solutions').fetchone();self.state.update(evaluation_calls=calls,distinct_solutions=n,repeated_evaluations=calls-n,feasible_calls=calls)
  self.last_time=time.monotonic();self.last_calls=calls;self.started=time.monotonic();self.prior_elapsed=self.state.get('elapsed_seconds',0.);self.job={};self.flush()
 def flush(self):
  self.db.commit();self.state['elapsed_seconds']=self.prior_elapsed+time.monotonic()-self.started;self.state.update(reference=self.reference,archived_solutions=len(self.front),scope='Distinct fully evaluated complete plans observed by the logger; no route geometry',population_complete_for_finished_logged_jobs=not self.state['incomplete_interrupted_attempt']);atomic(self.path,self.state)
 def begin(self,job,spec):self.job=dict(job=job,**spec);self.state['active_job']=job;self.flush()
 def record(self,plan,result):
  start=time.perf_counter();plan=tuple(sorted(plan));key=hashlib.sha256(repr(plan).encode()).hexdigest();obj=(float(result['cost']['total_eur']),float(result['linear_observed_index']));physical=result.get('historical',{}).get('physical_identity');physical=None if physical and physical.startswith('tour-plan:') else physical;self.state['evaluation_calls']+=1;n=self.state['evaluation_calls'];self.state['feasible_calls']+=1;provenance=json.dumps(self.job,sort_keys=True)
  cursor=self.db.execute('INSERT OR IGNORE INTO solutions VALUES (?,?,?,?,?,?,?,?,?,?,?)',(key,json.dumps(plan),*obj,physical,n,n,1,provenance,provenance,0))
  if cursor.rowcount:self.state['distinct_solutions']+=1
  else:
   old=self.db.execute('SELECT c,h FROM solutions WHERE id=?',(key,)).fetchone()
   if max(abs(a-b) for a,b in zip(old,obj))>1e-8:raise ValueError('Logged plan objective changed')
   self.state['repeated_evaluations']+=1;self.db.execute('UPDATE solutions SET last_call=?,calls=calls+1,last_provenance=? WHERE id=?',(n,provenance,key))
  from framework import dominates
  if key not in self.front and not any(dominates(v,obj) for v in self.front.values()):
   removed=[k for k,v in self.front.items() if dominates(obj,v)]
   for k in removed:del self.front[k];self.db.execute('UPDATE solutions SET front=0 WHERE id=?',(k,))
   self.front[key]=obj;self.db.execute('UPDATE solutions SET front=1 WHERE id=?',(key,))
  self.state['logging_seconds']+=time.perf_counter()-start
  now=time.monotonic()
  if n-self.last_calls>=self.options.get('evaluation_interval',250) or now-self.last_time>=self.options.get('seconds_interval',5):self.sample()
 def sample(self):
  self.flush();sample=dict(evaluation_calls=self.state['evaluation_calls'],distinct_solutions=self.state['distinct_solutions'],repeated_evaluations=self.state['repeated_evaluations'],feasible_calls=self.state['feasible_calls'],completed_job_proposals=self.state['completed_job_proposals'],archived_solutions=len(self.front),hypervolume=self.hv([dict(objectives=v) for v in self.front.values()],self.reference),reference=self.reference,elapsed_seconds=self.state['elapsed_seconds'],job=self.job)
  with (self.out/'convergence.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(sample)+'\n')
  self.last_calls=self.state['evaluation_calls'];self.last_time=time.monotonic()
 def end(self,key,result,reused=False):
  cur=self.db.execute('INSERT OR IGNORE INTO jobs VALUES (?,?,?)',(key,result['proposals'],result['score_screenings']))
  if cur.rowcount:
   self.state['completed_job_proposals']+=result['proposals'];self.state['completed_job_screenings']+=result['score_screenings']
   if reused:self.state['incomplete_interrupted_attempt']=True
  self.state['active_job']=None;self.sample()
 def close(self):self.flush();self.db.close()
