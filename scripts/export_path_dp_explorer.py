"""Export sealed development evidence into the local Research Explorer."""
import argparse,csv,json,datetime,shutil,re
from pathlib import Path
from bootstrap import activate,PROJECT,CODE
activate()
from src.arc_routing.common import read,save,sha
from experiments.path_dp_study import OUT
from framework import nondominated

def main():
    target=CODE/'research-explorer/development';target.mkdir(exist_ok=True)
    ap=argparse.ArgumentParser();ap.add_argument('--reuse-data',action='store_true');args=ap.parse_args()
    if args.reuse_data:
        original=(target/'index.html').read_text(encoding='utf-8')
        match=re.search(r'<script id="evidence" type="application/json">(.*?)</script>',original,re.S)
        if not match:raise ValueError('Existing scientific evidence payload not found')
        payload=json.loads(match[1])
        template=(CODE/'research-explorer/development-template.html').read_text(encoding='utf-8')
        html=template.replace('/*__DEVELOPMENT__*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
        (target/'index.html').write_text(html,encoding='utf-8');print('Presentation rebuilt; existing evidence retained');return

    (target/'.gitignore').write_text('qa/profile-*/\n',encoding='utf-8')
    rows=list(csv.DictReader((OUT/'analysis/COMPARISONS.csv').open(encoding='utf-8-sig')));fronts={};sources={}
    for r in rows:
        root=PROJECT/r['source'];file=root/'front.json';key='|'.join(r[k] for k in ['size','area','mode','iterations','seeds','variant'])
        fronts[key]=[dict(id=x['id'],objectives=x['objectives'],coverage=x['coverage'],unknown_m=x['unknown_m'],distance_m=x['distance_m'],tours=len(x['tours']),plan=x['plan']) for x in read(file)]
        sources[str(file.relative_to(PROJECT))]=sha(file)
    exact={}
    for f in OUT.glob('N8-*-exact-*/COMPLETE.json'):
        r=read(f);exact[r['area']+'|'+r['mode']]=[dict(objectives=x['objectives'],id=x['id']) for x in nondominated(read(f.parent/'front.json'))]
        sources[str(f.relative_to(PROJECT))]=sha(f)
    diagnostics=OUT/'N8-B08-cycling-diagnostics-i40-b200-s42'
    visits=read(diagnostics/'VISIT_BOUNDARIES.json') if (diagnostics/'VISIT_BOUNDARIES.json').exists() else None
    payload=dict(generated=datetime.datetime.now(datetime.timezone.utc).isoformat(),rows=rows,fronts=fronts,exact=exact,aggregates=read(OUT/'analysis/AGGREGATES.json'),
      visits={k:v for k,v in visits.items() if k!='cases'} if visits else None,
      visit_composition={k:v for k,v in read(PROJECT/'outputs/development/intersection-visits-v1/VALIDATION.json').items() if k!='cases'},
      iteration_sensitivity=read(OUT/'analysis/SENSITIVITY_SUMMARY.json'),
      single_path_counterexamples=read(OUT/'analysis/SINGLE_PATH_COUNTEREXAMPLES.json'),
      sources=sources,status='Desarrollo aislado; pendiente de revisión antes de adoptar una metodología definitiva')
    template=(CODE/'research-explorer/development-template.html').read_text(encoding='utf-8')
    html=template.replace('/*__DEVELOPMENT__*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    (target/'index.html').write_text(html,encoding='utf-8');save(target/'SOURCE_MANIFEST.json',sources)
    for name in ['COMPARISONS.csv','PAIRED.csv','AGGREGATES.json']:
        shutil.copy2(OUT/'analysis'/name,target/name)
    print(target/'index.html',len(rows),'sealed search portfolios')
if __name__=='__main__':main()
