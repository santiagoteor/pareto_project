"""Bounded real archived replay/serialization benchmark; no search or acquisition."""
import copy,json,time,sys,os
from pathlib import Path
from itertools import islice
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,peak_rss
from src.arc_routing.result_stream import iter_rows
from src.arc_routing.certified_store import CertifiedStore,certifier_identity
from src.arc_routing.certification import certify
from src.arc_routing.pareto_archive import ParetoArchive
from experiments.official_routing import load_prepared

import argparse
args=argparse.ArgumentParser();args.add_argument('--output',type=Path,default=PROJECT/'docs/others/final-integration-20261204');args=args.parse_args()
out=args.output;out.mkdir(parents=True,exist_ok=True);results=[]
for case in ('B','C'):
 cfg=read(PROJECT/f'configs/official-routing-{case}.json');prepared=load_prepared(cfg)
 cat,inst,rule,costfn,index,part,bundle=prepared
 files=sorted((PROJECT/f'outputs/arc/br-method-closure-20261204-r2/{case}/101/h1_common').glob('*.json'))
 files=[f for f in files if not f.name.endswith('.timing.json')][:3]
 batches=[list(islice(iter_rows(f),40)) for f in files]
 # Same real physical rows replayed in same order. No calls to optimization.
 baseline=[];oldbytes=0;t=time.perf_counter()
 for rows in batches:
  rows=copy.deepcopy(rows);certify(rows,cat,inst,rule,bundle,costfn,index,part);baseline.append(rows)
  oldbytes+=len(json.dumps(rows,ensure_ascii=False,allow_nan=False).encode())
 oldseconds=time.perf_counter()-t
 database=out/f'benchmark-{case}.sqlite'
 if database.exists():raise ValueError('Never overwrite previous benchmark: '+str(database))
 domain={'prepared':cfg['prepared'],'certifier':certifier_identity(),'fixture':'bounded real archives, not new optimization'}
 t=time.perf_counter();references=[];validator=lambda rows:certify(rows,cat,inst,rule,bundle,costfn,index,part)
 with CertifiedStore(database,domain) as store:
  for rows in batches:references.append(store.certify(rows,validator))
  newbytes=sum(len(json.dumps(refs,allow_nan=False).encode()) for refs in references)
  stats=dict(store.stats);unique=store.integrity()
 newseconds=time.perf_counter()-t
 # Reopen simulates interrupted controller recovery; full rows remain exact.
 with CertifiedStore(database,domain) as store:
  rebuilt=[list(store.rows(refs)) for refs in references]
  assert rebuilt==baseline
  for rows in batches:store.certify(rows,lambda _: (_ for _ in ()).throw(AssertionError('Completed physical replay repeated')))
 a=ParetoArchive(r for batch in baseline for r in batch).values();b=ParetoArchive(r for batch in rebuilt for r in batch).values()
 assert a==b
 eps=[]
 for target,alpha in cfg['fixed_epsilon_jobs']:
  best=lambda rows:min((r['objectives'][0] for batch in rows for r in batch if r['objectives'][1]<=target+1e-8),default=None)
  assert best(baseline)==best(rebuilt);eps.append({'epsilon':target,'best_cost':best(baseline)})
 result={'case':case,'source_files':[str(f.relative_to(PROJECT)) for f in files],'limit_per_file':40,'occurrences':sum(map(len,batches)),
 'unique_certified':unique,'old_seconds_replay_and_encoding':oldseconds,'new_seconds_replay_storage_and_reference_encoding':newseconds,
 'legacy_json_bytes':oldbytes,'new_reference_json_bytes':newbytes,'database_bytes':database.stat().st_size,
 'new_total_bytes':newbytes+database.stat().st_size,'certificate_stats':stats,'exact_full_row_equivalence':True,
 'front_equivalence':True,'epsilon_equivalence':eps,'reopen_no_replay':True,'peak_rss_bytes':peak_rss(),
 'scope':'Bounded first 40 witnesses from three archived jobs; timing includes disk SQLite vs legacy JSON encoding only; not full C savings'}
 results.append(result);save(out/f'BENCHMARK-{case}.json',result);print(json.dumps(result),flush=True)
save(out/'BENCHMARK.json',results)
