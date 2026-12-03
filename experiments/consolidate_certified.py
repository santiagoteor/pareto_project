"""Consolidate sealed jobs without search, OSRM or loading whole portfolios.

Always writes a separate output directory. Original jobs/results stay immutable.
This verifies stored certificates, not independent physical replay.
"""
import argparse
import math
import time
from pathlib import Path
from bootstrap import activate
activate()
from src.arc_routing.common import read,save,sha,peak_rss
from src.arc_routing.result_stream import job_metadata,iter_rows,consolidate_jobs,selected_rows,write_array
from portable_runtime import file_lock


def consolidate(case, output):
    start=time.perf_counter();case=Path(case);output=Path(output)
    if output.exists():raise FileExistsError('Preserve existing output; select a new directory')
    cfg=read(case/'resolved-config.json');records=[];hashes={}
    for path in sorted((case/'jobs').glob('*.json')):
        m=job_metadata(path);v=m.get('validation',{})
        if not m.get('complete') or not all(v.get(k) is True for k in ('complete_deliveries','capacity_duration_continuity','physical_paths_preserved')):
            raise ValueError('Job not certified: '+str(path))
        if any(not math.isfinite(v[k]) or v[k]>1e-8 or v[k]<0 for k in ('cost_error','historical_error')):
            raise ValueError('Stored certificate tolerance exceeded')
        m['_job_file']=str(path);records.append(m);hashes[str(path)]=sha(path)
    if not records:raise ValueError('No certified jobs')
    records.sort(key=lambda r:(r['variant'],0 if r['method']=='weighted_sum' else 1,cfg['weights'].index(r['alpha']) if r['method']=='weighted_sum' else r['epsilon'],r['alpha']))
    counts=[]
    for r in records:
        total=admissible=0
        for row in iter_rows(r['_job_file']):
            if row['feasible'] is not True or len(row['objectives'])!=2 or not all(math.isfinite(x) for x in row['objectives']):raise ValueError('Invalid physical row')
            total+=1
            if r['epsilon'] is not None and row['objectives'][1]<=r['epsilon']+1e-8:admissible+=1
        expected=r.get('front_rows',r['validation']['validated_solutions'])
        if total!=expected:raise ValueError('Row count does not match stored certificate')
        counts.append(dict(file=r['_job_file'],rows=total,epsilon_admissible=admissible,epsilon=r['epsilon']))
    output.mkdir(parents=True)
    with file_lock(output/'CONSOLIDATE.lock',native=True):
        portfolios={};groups={}
        portfolios['global']=records
        for method in ('weighted_sum','epsilon_constraint'):
            portfolios[method]=[r for r in records if r['method']==method]
        for name,rs in portfolios.items():
            a=consolidate_jobs(rs);groups[name]=dict(physical=len(a),exact_vectors=len(a.groups),dominance_calls=a.stats['dominance_calls'])
            save(output/(name+'-references.json'),a.values())
            write_array(output/(name+'.json'),selected_rows(rs,a))
        result=dict(complete=True,scope='Stored-certificate consolidation only; not a new experiment or independent physical replay',
                    source_case=str(case.resolve()),source_sha256=hashes,records=counts,fronts=groups,
                    schema='Legacy jobs retain exploration in front; new admissible-exploration-v1 jobs do not',
                    seconds=time.perf_counter()-start,peak_rss_bytes=peak_rss(),new_optimization=False)
        save(output/'CONSOLIDATED.json',result)
        return result


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--case',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args()
    print(consolidate(a.case,a.output),flush=True)
if __name__=='__main__':main()
