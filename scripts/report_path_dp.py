"""Read sealed development outputs into comparisons; no search or model replay."""
import csv,html,json,statistics
from collections import defaultdict
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save,sha
from experiments.path_dp_study import OUT,archive_add
from statistical_campaign import hypervolume
from evolution import igd_plus
from extension_projection import distinct_vectors
from framework import nondominated

def figure(file,items,title):
    values=[r['objectives'] for _,rows in items for r in rows]
    if not values:return
    lo=[min(v[k] for v in values) for k in [0,1]];hi=[max(v[k] for v in values) for k in [0,1]]
    for k in [0,1]:d=max(hi[k]-lo[k],abs(hi[k])*.05,.01);lo[k]-=.12*d;hi[k]+=.12*d
    def xy(v):return (110+700*(v[0]-lo[0])/(hi[0]-lo[0]),450-330*(v[1]-lo[1])/(hi[1]-lo[1]))
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="590"><rect width="920" height="590" fill="white"/><g font-family="Arial,sans-serif" font-size="14" fill="#20372a">',f'<text x="45" y="35">{html.escape(title)}</text>']
    colors=['#386856','#bb563b','#4168a0','#222222']
    for i in range(5):
        x=110+700*i/4;y=450-330*i/4
        s+=[f'<path d="M{x} 120V450M110 {y}H810" stroke="#dce4de" fill="none"/>',f'<text x="{x}" y="480" text-anchor="middle">{lo[0]+(hi[0]-lo[0])*i/4:.4g}</text>',f'<text x="95" y="{y+4}" text-anchor="end">{lo[1]+(hi[1]-lo[1])*i/4:.4g}</text>']
    for i,(name,rows) in enumerate(items):
        color=colors[i%len(colors)];s.append(f'<text x="{50+(i%3)*275}" y="{72+(i//3)*22}" fill="{color}">{html.escape(name)} ({len(distinct_vectors(rows))}vectors)</text>')
        for r in rows:
            x,y=xy(r['objectives']);s.append(f'<circle cx="{x}" cy="{y}" r="{5+i}" fill="{"none" if name=="exact" else color}" fill-opacity=".65" stroke="{color}"/>')
    s+=['<text x="410" y="525">Modeled operating cost (EUR)</text>','<text transform="translate(24,350) rotate(-90)">Partial historical involvement</text>','<text x="45" y="565">Saved finite-domain vectors; no interpolation. Nodal and unknown contributions remain separate.</text></g></svg>']
    file.write_text('\n'.join(s),encoding='utf-8')

def main():
    out=OUT/'analysis';out.mkdir(exist_ok=True);groups=defaultdict(list);exact={};sources={}
    for f in sorted(OUT.glob('N*/COMPLETE.json')):
        r=read(f)
        if r.get('kind')=='diagnostics':continue
        spec=read(f.parent/'TASK.json');front=read(f.parent/'front.json');sources[str(f.relative_to(PROJECT))]=sha(f)
        row=dict(result=r,spec=spec,front=front,root=f.parent)
        if r['variant']=='exact':
            row['front']=nondominated(front) # Scientific1e-9 projection; keep raw exact receipt unchanged.
            exact[r['size'],r['area'],r['mode']]=row
        else:groups[r['size'],r['area'],r['mode'],spec['iterations'],spec['plan_limit'],tuple(spec['seeds'])].append(row)
    references=defaultdict(list)
    for key,items in groups.items():
        for item in items:
            for row in item['front']:references[key[:5]]=archive_add(references[key[:5]],row)
    records=[]
    for key,items in groups.items():
        union=[]
        for item in items:
            for row in item['front']:union=archive_add(union,row)
        exact_item=exact.get(key[:3]);reference=references[key[:5]];refname='nondominated union of matched retained pilot portfolios across seeds (empirical reference)'
        if exact_item:
            assert exact_item['result']['input_identity']['catalogue_sha256']==items[0]['result']['input_identity']['catalogue_sha256']
            reference=exact_item['front'];refname='complete exact reference within acquired path domain'
        ref=[r['objectives'] for r in reference]
        ordered=sorted(items,key=lambda i:i['result']['variant']);plotitems=[(i['result']['variant'],i['front']) for i in ordered]
        if exact_item:plotitems.append(('exact',reference))
        name=f'N{key[0]}-{key[1]}-{key[2]}-i{key[3]}-b{key[4]}-s'+('_'.join(map(str,key[5])))
        figure(out/(name+'.svg'),plotitems,name+' / observed2024-2025')
        for item in items:
            r=item['result'];meta=r['input_identity'];points=[x['objectives'] for x in item['front']]
            jobs=[]
            for f in item['root'].glob('job-*.json'):
                if f.name.endswith('PARTIAL.json'):continue
                j=read(f)
                if j.get('complete'):jobs.append(j)
            eps=defaultdict(bool)
            for job in jobs:
                e=job['job']['epsilon']
                if e is not None:eps[e]=eps[e] or any(x['objectives'][1]<=e+1e-8 for x in job['front'])
            records.append(dict(size=key[0],area=key[1],mode=key[2],iterations=key[3],plan_limit_per_job=key[4],seeds='_'.join(map(str,key[5])),variant=r['variant'],
              vectors=len(distinct_vectors(item['front'])),solutions=len(item['front']),normalized_hypervolume=r['normalized_hypervolume'],
              normalized_igd_plus=igd_plus(points,ref,meta['reference']),reference=refname,
              reference_vectors=len(distinct_vectors(reference)),reference_vectors_weakly_covered=sum(any(all(a[k]<=b[k]+1e-8 for k in [0,1]) for a in points) for b in distinct_vectors(reference)),
              epsilon_targets=len(eps),epsilon_targets_attained=sum(eps.values()),
              seconds=r['optimization_seconds'],loading_seconds=r['loading_seconds'],peak_rss_mb=r['peak_rss_bytes']/1024**2,
              distinct_complete_plans=r['distinct_plans'],evaluation_requests=r['evaluation_requests'],
              generated_labels=r['dp_stats'].get('labels_generated',0),maximum_bucket_labels=r['dp_stats'].get('maximum_bucket_labels',0),
              cost_min=min((p[0] for p in points),default=None),H_min=min((p[1] for p in points),default=None),
              coverage_min=min((p['coverage'] for p in item['front']),default=None),coverage_max=max((p['coverage'] for p in item['front']),default=None),
              source=str(item['root'].relative_to(PROJECT))))
    if records:
        with (out/'COMPARISONS.csv').open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    save(out/'SOURCE_MANIFEST.json',sources)
    lines=['# Development pilot evidence','', 'Existing observed2024-2025 partial corridor index; common original acquired path pool and frozen instances. Not a definitive campaign or a complete-route safety comparison.','',
      'Distinct-vector counts use existing1e-9 tolerance and scientific dominance. Conservative raw exact labels are preserved; their reporting projection removes floating-only apparent compromises. IGD+ uses the exact acquired-domain reference when complete, otherwise the union of matched pilot portfolios (not ground truth). Reference normalization uses original prospective case bounds. Runtime includes per-job validation/observer work; preprocessing is not repeated. One-seed timings are descriptive, not a hardware-controlled superiority claim.','',
      '|Case|Variant|Vectors|HV normalized|IGD+|epsilon reached|Search+validation s|Peak MB|', '|---|---|---:|---:|---:|---|---:|---:|']
    for r in records:lines.append(f"|N{r['size']}/{r['area']}/{r['mode']}/i{r['iterations']}/s{r['seeds']}|{r['variant']}|{r['vectors']}|{r['normalized_hypervolume']:.6g}|{r['normalized_igd_plus'] if r['normalized_igd_plus'] is not None else 'NA'}|{r['epsilon_targets_attained']}/{r['epsilon_targets']}|{r['seconds']:.3f}|{r['peak_rss_mb']:.1f}|")
    lines+=['','Completed exact references: '+', '.join('/'.join(map(str,k)) for k in exact),
      '', 'Allocated search ceilings, seed and native stopping rules match within each comparison group; realized unique plans may differ. DP guide-duration screens use optimistic minimum OD travel times; native sequence screens remain heuristic. All fixed-plan combinations enter the existing feasible Pareto observer; path/label counters are distinct from complete-plan counters.']
    (out/'SUMMARY.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print(out,len(records),'search rows',len(exact),'exact cases')
if __name__=='__main__':main()
