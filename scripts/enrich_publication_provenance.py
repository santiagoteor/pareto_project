"""Enrich archived provenance with previously recovered time bounds, not inferred discovery times."""
from pathlib import Path
import csv,json,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/publication-20261208'
def readcsv(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,rr):
 with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def main():
 old=ROOT/'outputs/e2-epsilon-robustness-20261207/phase1/INVENTORY_405.csv';oldhash=hashlib.sha256(old.read_bytes()).hexdigest();times={(r['case'],r['seed']):r.get('E1_cell_complete_utc','') for r in readcsv(old)}
 initial=readcsv(OUT/'INITIAL_POOLS.csv')
 for r in initial:r.update(available_before_scalarizations=True,exact_initialization_utc='',availability_basis='Frozen job files explicitly use this prospective shared pool; no exact creation timestamp inferred')
 write(OUT/'INITIAL_POOLS.csv',initial)
 jobs=readcsv(OUT/'RUN_BASES_AND_METRICS.csv')
 for r in jobs:
  x=json.loads((ROOT/r['source']).read_text(encoding='utf-8-sig'));i=x.get('initial_incumbent');r.update(initial_plan=json.dumps(i['plan'],separators=(',',':')) if i else '',retained_available_no_later_than_utc=times.get((r['case'],r['seed']),''),time_basis='Sealed case completion recovered previously; not exact discovery time',source_sha256=hashlib.sha256((ROOT/r['source']).read_bytes()).hexdigest())
 write(OUT/'RUN_BASES_AND_METRICS.csv',jobs)
 assert hashlib.sha256(old.read_bytes()).hexdigest()==oldhash
 (OUT/'AVAILABILITY_PROVENANCE.json').write_text(json.dumps(dict(source=str(old.relative_to(ROOT)),sha256=oldhash,case_bounds_available=sum(bool(v) for v in times.values()),exact_discovery_timestamps_inferred=False)),encoding='utf-8')
 print('Archived initial plans and availability bounds:',len(jobs))
if __name__=='__main__':main()
