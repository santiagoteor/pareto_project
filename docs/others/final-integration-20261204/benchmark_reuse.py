import copy,json,time
from itertools import islice
from pathlib import Path
from bootstrap import PROJECT,activate
activate()
from src.arc_routing.common import read,save,peak_rss
from src.arc_routing.result_stream import iter_rows
from src.arc_routing.certified_store import CertifiedStore,certifier_identity
from src.arc_routing.certification import certify
from experiments.official_routing import load_prepared
import argparse
args=argparse.ArgumentParser();args.add_argument('--output',type=Path,default=PROJECT/'docs/others/final-integration-20261204');args=args.parse_args()
out=args.output;out.mkdir(parents=True,exist_ok=True);cfg=read(PROJECT/'configs/official-routing-C.json')
cat,inst,rule,costfn,index,part,bundle=load_prepared(cfg)
source=next(f for f in sorted((PROJECT/'outputs/arc/br-method-closure-20261204-r2/C/101/h1_common').glob('*.json')) if not f.name.endswith('.timing.json'))
rows=list(islice(iter_rows(source),40));validator=lambda rr:certify(rr,cat,inst,rule,bundle,costfn,index,part)
base=out/'bounded-reuse';base.mkdir(exist_ok=True)
if (base/'rows.sqlite').exists():raise ValueError('Do not overwrite completed benchmark')
old=[];replay_old=0;t=time.perf_counter()
for i in range(3):
 rr=copy.deepcopy(rows);start=time.perf_counter();validator(rr);replay_old+=time.perf_counter()-start;old.append(rr);save(base/f'legacy-{i}.json',{'complete':True,'front':rr})
old_seconds=time.perf_counter()-t
refs=[];t=time.perf_counter()
with CertifiedStore(base/'rows.sqlite',{'prepared':cfg['prepared'],'certifier':certifier_identity()}) as store:
 for i in range(3):
  appearances=store.certify(rows,validator);refs.append(appearances);save(base/f'normalized-{i}.json',{'complete':True,'solutions':appearances})
 stats=dict(store.stats)
new_seconds=time.perf_counter()-t
with CertifiedStore(base/'rows.sqlite',{'prepared':cfg['prepared'],'certifier':certifier_identity()}) as store:
 assert [list(store.rows(r)) for r in refs]==old
old_bytes=sum(f.stat().st_size for f in base.glob('legacy-*.json'));new_bytes=sum(f.stat().st_size for f in base.glob('normalized-*.json'))+(base/'rows.sqlite').stat().st_size
result={'scope':'Predeclared repeated-request fixture: same first 40 real C witnesses requested three times, NOT three independent discovery claims',
 'source':str(source.relative_to(PROJECT)),'occurrences':3*len(rows),'unique_physical_rows':len(rows),'legacy_seconds_replay_and_atomic_write':old_seconds,
 'normalized_seconds_replay_storage_and_atomic_write':new_seconds,'old_replay_seconds':replay_old,'new_stats':stats,'legacy_bytes':old_bytes,'normalized_bytes_including_database':new_bytes,
 'exact_row_equivalence':True,'peak_process_rss_bytes':peak_rss(),'not_full_campaign_speedup':True}
save(out/'BENCHMARK_REUSE.json',result);print(json.dumps(result),flush=True)
