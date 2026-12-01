"""Read existing pilot histories, path pools and endpoint coverage; no search."""
import csv,json,statistics
from collections import Counter,defaultdict
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save
from experiments.path_dp_study import OUT
from extension_projection import distinct_vectors
from framework import nondominated

def write_csv(name,rows):
    if not rows:return
    with (OUT/'analysis'/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    jobs=[];endpoints=[];diversity={};eps=[];exact=[]
    for file in sorted(OUT.glob('N*/COMPLETE.json')):
        result=read(file)
        if result.get('kind')=='diagnostics':continue
        if result['variant']=='exact':
            exact.append(dict(area=result['area'],mode=result['mode'],raw_receipt_vectors=result['vectors'],scientific_nondominated_vectors=len(distinct_vectors(nondominated(read(file.parent/'front.json')))),
              seconds=result['seconds'],loading_seconds=result['loading_seconds'],peak_mb=result['peak_rss_bytes']/1024**2,labels=result['stats']['labels_generated'],states=result['stats']['held_karp_states'],cost_error=result['validation']['cost_error'],H_error=result['validation']['historical_error']))
            continue
        root=file.parent;spec=read(root/'TASK.json');front=read(root/'front.json')
        key=result['size'],result['area'],result['mode'];meta=result['input_identity']
        if key not in diversity:
            distribution={int(k):v for k,v in meta['path_count_distribution'].items()};total=sum(distribution.values())
            diversity[key]=dict(size=key[0],area=key[1],mode=key[2],directed_pairs=total,paths=meta['paths'],pairs_with_alternatives=sum(v for k,v in distribution.items() if k>1),fraction_with_alternatives=sum(v for k,v in distribution.items() if k>1)/total,distribution=json.dumps(distribution))
        for f in root.glob('job-*.json'):
            job=read(f)
            if not job.get('complete'):continue
            iterations=[h['detail'] for h in job['history'] if h.get('stage')=='m3_ils_iteration']
            last=iterations[-1] if iterations else {}
            jobs.append(dict(case=root.name,variant=result['variant'],size=result['size'],iteration_limit=spec['iterations'],seed=job['seed'],job=f.stem,
                iterations=max((x['iteration'] for x in iterations),default=0),without_improvement=last.get('iterations_without_improvement'),stop=job['stop'],distinct_plans=job['stats'].get('budget_distinct_complete_plans',0),
                complete_plan_requests=job['stats'].get('complete_plan_requests',0),native_score_requests=job['stats'].get('native_score_requests'),partial_guide_requests=job['stats'].get('partial_guide_requests')))
            e=job['job']['epsilon']
            if e is not None:
                reached=any(r['objectives'][1]<=e+1e-8 for r in job['front']);archive=any(r['objectives'][1]<=e+1e-8 for r in front)
                eps.append(dict(case=root.name,job=f.stem,epsilon=e,job_attained=reached,case_archive_contains_feasible_witness=archive,miss_despite_known_feasible=(not reached and archive)))
        if front:
            a=min(front,key=lambda r:tuple(r['objectives']));b=min(front,key=lambda r:(r['objectives'][1],r['objectives'][0]))
            endpoints.append(dict(case=root.name,cost_min=a['objectives'][0],H_at_cost_min=a['objectives'][1],H_min=b['objectives'][1],cost_at_H_min=b['objectives'][0],coverage_cost_min=a['coverage'],coverage_H_min=b['coverage'],unknown_m_cost_min=a['unknown_m'],unknown_m_H_min=b['unknown_m'],interpretation='Different physical routes and support; partial H reductions do not establish complete-route safety'))
    write_csv('EXACT_REFERENCES.csv',exact);write_csv('JOB_TERMINATION.csv',jobs);write_csv('PATH_DIVERSITY.csv',list(diversity.values()));write_csv('ENDPOINT_COVERAGE.csv',endpoints);write_csv('EPSILON_ATTAINMENT.csv',eps)
    groups=defaultdict(list)
    for r in jobs:groups[r['size'],r['variant'],r['iteration_limit']].append(r)
    summary=[dict(size=k[0],variant=k[1],limit=k[2],jobs=len(v),reached_iteration_limit=sum(r['iterations']>=k[2] for r in v),hit_plan_ceiling=sum(r['stop']=='distinct complete-plan budget' for r in v),patience_stop=sum(r['without_improvement'] is not None and r['without_improvement']>=20 for r in v),median_iterations=statistics.median(r['iterations'] for r in v),maximum_iterations=max(r['iterations'] for r in v)) for k,v in groups.items()]
    save(OUT/'analysis/TERMINATION_SUMMARY.json',summary)
    visits=read(OUT/'N8-B08-cycling-diagnostics-i40-b200-s42/VISIT_BOUNDARIES.json');differences=[]
    for r in visits['cases']:
        full=Counter(r['full_excluding_origin']);legs=Counter(r['legs_excluding_origin_type'])
        for unit in sorted(set(full)|set(legs)):
            if full[unit]!=legs[unit]:differences.append(dict(area=r['area'],mode=r['mode'],id=r['id'],tour=r['tour'],unit=unit,full_tour_count=full[unit],sum_legs_count=legs[unit],pending_full=r['pending_full'],pending_legs=r['pending_legs']))
    write_csv('VISIT_DIFFERENCES.csv',differences)
    print(json.dumps(dict(jobs=len(jobs),termination=summary,visit_unit_differences=len(differences)),indent=2))
if __name__=='__main__':main()
