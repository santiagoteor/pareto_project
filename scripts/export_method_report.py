"""Reporting from the existing exported method witnesses; no new H or routes."""
import base64,csv,gzip,hashlib,json,re
from pathlib import Path
from bootstrap import CODE,activate
activate()
from framework import nondominated
from scripts.export_route_explorer import distinct

def main():
    site=CODE/'research-explorer';text=(site/'method-data.js').read_text(encoding='utf-8');payload=json.loads(gzip.decompress(base64.b64decode(re.search("const methodEncoded='([^']+)'",text)[1])))
    front_map={f['key']:f for f in payload['route_fronts']};rows=[]
    eq=lambda a,b:max(abs(x-y) for x,y in zip(a['objectives'],b['objectives']))<=1e-9
    for key,r in payload['fronts'].items():
        points={p['id']:p for p in front_map[r['key']]['points']};groups={m:distinct(nondominated([points[i] for i in ids])) for m,ids in r['groups'].items()};a=groups['weighted_sum'];b=groups['epsilon_constraint'];union=distinct(nondominated(a+b))
        shared=sum(any(eq(p,q) for q in b) for p in a)
        comparable=all(any(j['method']==m for j in r['jobs']) for m in ['weighted_sum','epsilon_constraint'])
        rows.append(dict(case=key,size=r['size'],neighborhood=r['area'],mode=r['mode'],field=r['field'],variant=r['variant'],iterations=r['iterations'],seeds=';'.join(map(str,r['seeds'])),weighted_jobs=sum(j['method']=='weighted_sum' for j in r['jobs']),epsilon_jobs=sum(j['method']=='epsilon_constraint' for j in r['jobs']),weighted_vectors=len(a),epsilon_vectors=len(b),shared_vectors=shared if comparable else None,weighted_exclusive=len(a)-shared if comparable else None,epsilon_exclusive=len(b)-shared if comparable else None,method_comparison_available=comparable,combined_nondominated_vectors=len(union),scope='retained feasible job-front discoveries',units='assigned-event-equivalents/year',status='preliminary_archived_validation'))
    target=site/'reporting';target.mkdir(exist_ok=True)
    with (target/'archived_method_comparison.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    columns=['run_id','instance_hash','path_pool_hash','support_hash','field_hash','size','neighborhood','mode','period','representation','method','seed','iterations','patience','plan_budget','solution_id','cost_eur','linear_historical_index','linear_units','nodal_historical_index','nodal_units','total_distance_m','valid_linear_m','contextual_m','unknown_m','coverage','feasible','epsilon_target','epsilon_target_met','elapsed_seconds','coefficient_status','source_record','status']
    with (target/'definitive_results_template.csv').open('w',newline='',encoding='utf-8') as f:csv.writer(f).writerow(columns)
    schema=dict(schema='vehicles-reporting-1',columns=columns,required_comparison_identity=['instance_hash','path_pool_hash','field_hash','support_hash','economic_configuration','search_budget'],methods=['weighted_sum','epsilon_constraint'],missing_values='empty/null, never zero or an invented result',linear_units='count-model: assigned-event-equivalents/year; planar KDE: events/(km year)',nodal_component='separate, pending approved definition',status='structure_only_no_definitive_experiments_generated',source='existing archived method comparison; templates contain no result rows')
    (target/'schema.json').write_text(json.dumps(schema,indent=2),encoding='utf-8')
    summary=dict(archived_cases=len(rows),cases_with_both_methods=sum(r['method_comparison_available'] for r in rows),cases_without_epsilon_jobs=sum(r['epsilon_jobs']==0 for r in rows),available_sizes=sorted({r['size'] for r in rows}),method_provenance='explicit archived job epsilon parameter; no acquisition-weight inference',definitive_rows_generated=0,original_objectives_recomputed=False,method_asset_sha256=hashlib.sha256((site/'method-data.js').read_bytes()).hexdigest())
    (target/'SUMMARY.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary))
if __name__=='__main__':main()
