"""Read sealed portfolios: application trade-offs and maps, no new evaluation."""
import json,csv,collections
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from figures import Figure
from figure_canvas import Canvas
from pyproj import Transformer
from src.arc_routing.common import read,save,sha
P=PROJECT;BASE=P/'outputs/arc/definitive/20261128T125420Z';OLD=P/'outputs/arc/submission-evidence-20261129/comparisons';OUT=P/'outputs/arc/alignment-20261130/article';OUT.mkdir(parents=True,exist_ok=True)
font=Canvas(1000,1).font_path;project=Transformer.from_crs(4326,25831,always_xy=True).transform
areas={'B04':'Ribera','B08':'Antiga Esquerra','B10':'Sant Antoni'}
rows=[];selected={};evidence={}
for barrio,mode in [('B04','cycling'),('B08','cycling'),('B10','cycling'),('B10','driving'),('B04','walking'),('B08','walking'),('B10','walking')]:
 folder=BASE/f'N8/{barrio}/{mode}';field='2024-2025-observed-'+mode;front=read(OLD/f'N8-{barrio}-{mode}-2024-2025/FRONTS.json')[field];pool={}
 for d in folder.iterdir():
  if (d/'COMPLETE.json').exists():
   for r in read(d/'evaluated.json'):
    if r['feasible']:pool.setdefault(r['id'],r)
 a=min(front,key=lambda r:(*r['objectives'],r['id']));b=min(front,key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']));mid=min(front,key=lambda r:(abs(r['objectives'][0]-(a['objectives'][0]+b['objectives'][0])/2),r['id']))
 for label,x in [('minimum_cost',a),('intermediate',mid),('minimum_index',b)]:
  raw=pool[x['id']];assert abs(raw['objectives'][0]-x['objectives'][0])<1e-9;r=dict(raw,objectives=x['objectives']);selected[barrio,mode,label]=r
  partition=lambda z:sorted(sorted(t['order']) for t in z['tours'])
  orders=lambda z:sorted(t['order'] for t in z['tours'])
  cat=read(folder/'catalogue.json');pathmap=lambda z:{(cat['paths'][pid]['origin'],cat['paths'][pid]['destination']):pid for pid in z['path_ids']};old=pathmap(pool[a['id']]);new=pathmap(raw)
  rows.append(dict(neighborhood=barrio,mode=mode,size=8,field=field,selection=label,id=r['id'],cost_eur=x['objectives'][0],historical_partial=x['objectives'][1],premium_eur=x['objectives'][0]-a['objectives'][0],premium_percent=100*(x['objectives'][0]/a['objectives'][0]-1),historical_reduction_percent=100*(1-x['objectives'][1]/a['objectives'][1]) if a['objectives'][1]>0 else None,distance_m=r['distance_m'],duration_min=r['duration_min'],coverage=r['coverage'],unknown_m=r['unknown_m'],tours=len(r['tours']),allocation_changed=partition(raw)!=partition(pool[a['id']]),sequences_changed=orders(raw)!=orders(pool[a['id']]),common_ODs_changed_path=sum(old[k]!=new[k] for k in old.keys()&new.keys()),ODs_added_or_removed=len(old.keys()^new.keys()),plan=json.dumps(r['plan']),path_ids=json.dumps(r['path_ids'])))
 evidence[barrio+'-'+mode]=dict(source= str(OLD/f'N8-{barrio}-{mode}-2024-2025/FRONTS.json'),sha256=sha(OLD/f'N8-{barrio}-{mode}-2024-2025/FRONTS.json'),selection='All three neighborhoods cycling/walking plus Sant Antoni driving; observed2024-2025, common retained portfolio; endpoints and cost-midpoint nearest available compromise, stable ID ties; no new search')
with (OUT/'REPRESENTATIVE_TRADEOFFS.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
save(OUT/'SOURCES.json',evidence)
# Existing administrative outlines; no downloaded map or new road extraction.
from shapely import wkt
from shapely.geometry import mapping
geo=P/'research/harmonized-instances/sources/boundaries.csv'
features=[dict(properties=dict(neighborhood=r['nom_barri']),geometry=mapping(wkt.loads(r['geometria_wgs84']))) for r in csv.DictReader(geo.open(encoding='utf-8-sig'))]
evidence['official_boundary_source']=dict(file=str(geo),sha256=sha(geo));save(OUT/'SOURCES.json',evidence)
names={'B04':'Sant Pere, Santa Caterina i la Ribera','B08':"l?Antiga Esquerra de l?Eixample",'B10':'Sant Antoni'}
def normalized(s):return s.lower().replace('?',"'")
def rings(feature):
 c=feature['geometry']['coordinates'];return [p[0] for p in c] if feature['geometry']['type']=='MultiPolygon' else [c[0]]
def transform_fit(coords,x,y,w,h):
 pts=[project(*c[:2]) for c in coords];lo=[min(c[i] for c in pts) for i in [0,1]];hi=[max(c[i] for c in pts) for i in [0,1]];scale=min(w/max(hi[0]-lo[0],1),h/max(hi[1]-lo[1],1))*.88;cx=(lo[0]+hi[0])/2;cy=(lo[1]+hi[1])/2
 return lambda c:(x+w/2+(project(*c[:2])[0]-cx)*scale,y+h/2-(project(*c[:2])[1]-cy)*scale)
fig=Figure(2400,1100,'');fig.font=font;fig.text(65,65,'Barcelona delivery scenarios: fixed N8 postal locations',43)
for i,(b,name) in enumerate(areas.items()):
 feat=next(f for f in features if normalized(f['properties']['neighborhood'])==normalized(names[b]));rr=rings(feat);inst=read(BASE/f'N8/{b}/instance.json');clients=[[c['Longitude'],c['Latitude']] for c in inst['clients']];depot=[inst['depot']['lon'],inst['depot']['lat']];xy=transform_fit([c for r in rr for c in r]+clients+[depot],80+i*790,190,700,710)
 fig.text(85+i*790,135,name,35)
 for r in rr:fig.polygon([xy(c) for c in r],'#f1f3f5','#87949c')
 placed=[]
 for j,c in enumerate(clients,1):
  x,y=xy(c);fig.circle(x,y,8,'#222222')
  for dx,dy in [(12,-12),(12,28),(-35,-12),(-35,28),(25,-40)]:
   box=(x+dx,y+dy-23,x+dx+28,y+dy+3)
   if all(box[2]<q[0] or box[0]>q[2] or box[3]<q[1] or box[1]>q[3] for q in placed):break
  placed.append(box);fig.text(x+dx,y+dy,str(j),23)
 x,y=xy(depot);fig.circle(x,y,14,'#b22222');fig.text(85+i*790,950,'Vanapedal' if b=='B04' else 'Ecopol - Mercat del Ninot',29)
fig.text(65,1030,'Grey: neighborhood boundary. Black: customers; red: documented origin. Panels use separate metric scales.',27);fig.text(65,1070,'Postal locations are not certified door-access points. Demand and profiles follow the frozen instance records.',27);fig.save(OUT,'F_STUDY_AREAS')
# Selected existing physical paths, not straight lines between customer points.
fig=Figure(2100,1300,'');fig.font=font;fig.text(65,65,'Antiga Esquerra cycling: two nondominated distribution alternatives',40);cat=read(BASE/'N8/B08/cycling/catalogue.json');maps=[]
for label in ['minimum_cost','minimum_index']:
 r=selected['B08','cycling',label];lines=[read(cat['paths'][pid]['body_file'])['routes'][0]['geometry']['coordinates'] for pid in r['path_ids']];maps.append((label,r,lines))
coords=[c for _,_,ls in maps for l in ls for c in l]
for i,(label,r,lines) in enumerate(maps):
 xy=transform_fit(coords,80+i*1030,190,900,850);color=['#1766a6','#bd2525'][i]
 fig.text(80+i*1030,140,'Minimum cost' if i==0 else 'Minimum historical index',35)
 for line in lines:fig.line([xy(c) for c in line],color,3)
 fig.text(80+i*1030,1110,f"EUR {r['objectives'][0]:.3f}; H={r['objectives'][1]:.4g}",31);fig.text(80+i*1030,1160,f"Valid support {100*r['coverage']:.1f}%; unknown {r['unknown_m']/1000:.3f} km",28)
fig.text(65,1250,'Saved complete path geometries; same projection and scale. Historical index is partial; nodal component stays separate.',27);fig.save(OUT,'F_PHYSICAL_ALTERNATIVES')
# Reproducible methods diagram without artificial infographic content.
fig=Figure(2300,1000,'');fig.font=font;fig.text(65,65,'From municipal records to nondominated delivery alternatives',43)
boxes=[(70,170,620,240,['Barcelona open data','Addresses and recorded crashes','Identity, participation and assignment']),(840,170,620,240,['Shared directed physical paths','OSRM accessibility and durations','Cost + historical coefficients']),(1610,170,620,240,['Biobjective delivery search','Native GLIMS BR-CWS/ILS','Visit order + tours + path selection']),(840,650,620,220,['Pareto distribution alternatives','Economic premiums and plan changes','Operators and urban planning'])]
for x,y,w,h,lines in boxes:
 fig.rect(x,y,w,h,'#edf2f6')
 for j,t in enumerate(lines):fig.text(x+22,y+65+j*58,t,30 if j==0 else 25)
fig.line([(710,285),(820,285)],'#4e6070',5);fig.text(755,277,'>',32);fig.line([(1480,285),(1590,285)],'#4e6070',5);fig.text(1515,277,'>',32);fig.line([(1920,435),(1920,560),(1150,560),(1150,630)],'#4e6070',5);fig.text(70,510,'Supporting checks:',31);fig.text(70,560,'feasibility, support, model admission,',26);fig.text(70,605,'common portfolios and robustness',26);fig.text(65,950,'Cost is modeled operation; the historical descriptor is not an accident probability or complete-route safety measure.',28);fig.save(OUT,'F_METHOD')
print(OUT)
for r in rows:print(r['neighborhood'],r['mode'],r['selection'],round(r['cost_eur'],3),round(r['historical_partial'],4),round(r['premium_percent'],2),r['allocation_changed'],r['common_ODs_changed_path'])

fig=Figure(2400,1700,'');fig.font=font;fig.text(60,60,'N8 delivery trade-offs on common retained portfolios: observed2024-2025',44)
for i,(b,m) in enumerate([('B04','cycling'),('B08','cycling'),('B10','cycling'),('B10','driving')]):
 field='2024-2025-observed-'+m;front=read(OLD/f'N8-{b}-{m}-2024-2025/FRONTS.json')[field];grey=[r for r in read(BASE/f'N8/{b}/{m}/{field}/evaluated.json') if r['feasible']];vectors=sorted({tuple(r['objectives']) for r in front});points=[r['objectives'] for r in grey]+list(vectors);lo=[min(v[k] for v in points) for k in [0,1]];hi=[max(v[k] for v in points) for k in [0,1]]
 for k in [0,1]:d=max(hi[k]-lo[k],abs(hi[k])*.04,.001);lo[k]-=.12*d;hi[k]+=.12*d
 x=190+(i%2)*1200;y=230+(i//2)*700;w=900;h=430;xy=lambda v:(x+w*(v[0]-lo[0])/(hi[0]-lo[0]),y+h-h*(v[1]-lo[1])/(hi[1]-lo[1]))
 fig.text(x,y-75,areas[b]+' / '+m,37);fig.text(x,y-30,'Historical indicator (event-equivalents/year)',25);fig.line([(x,y),(x,y+h),(x+w,y+h)],'#222',3)
 for j in range(4):fig.text(x+w*j/3-30,y+h+45,f'{lo[0]+(hi[0]-lo[0])*j/3:.4g}',27);fig.text(x-140,y+h-h*j/3+8,f'{lo[1]+(hi[1]-lo[1])*j/3:.3g}',27)
 for r in grey:fig.circle(*xy(r['objectives']),3,'#bbbbbb')
 fig.line([xy(v) for v in vectors],'#c62828',2)
 for v in vectors:fig.circle(*xy(v),7,'#c62828')
 fig.text(x+180,y+h+100,'Modeled operating cost (EUR)',30)
fig.text(60,1620,'Grey: original field retained feasible portfolio. Red: distinct nondominated vectors on the common retained union.',26);fig.text(60,1665,'Thin lines are discrete visual guides. Panel scales differ; a zero partial descriptor is not zero crash risk.',26);fig.save(OUT,'F_REPRESENTATIVE_PARETO')

import statistics
performance=[];saved=read(BASE/'summary.json')
for n in [8,20]:
 for mode in ['driving','cycling','walking']:
  rr=[r for r in saved if r['size']==n and r['mode']==mode and r['nondominated_solutions']>0]
  performance.append(dict(size=n,mode=mode,usable_field_cases=len(rr),optimization_seconds_min=min(r['optimization_seconds'] for r in rr),optimization_seconds_median=statistics.median(r['optimization_seconds'] for r in rr),optimization_seconds_max=max(r['optimization_seconds'] for r in rr),validation_report_seconds_median=statistics.median(r['other_validation_archive_report_seconds'] for r in rr),scope='Original usable sealed cases; wall times, not hardware-controlled benchmark; N50 unfinished'))
with (OUT/'PERFORMANCE.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(performance[0]));w.writeheader();w.writerows(performance)
