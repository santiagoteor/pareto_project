"""Focused PR12 inspection from existing local U2/OSM only; no fit or new mapping."""

import argparse,csv,hashlib,html,json

from collections import defaultdict

from pathlib import Path

from bootstrap import DATA,PROJECT

from rates.junctions import junction_features,load_segments,BRANCH_HIGHWAYS,projector

from shapely.geometry import Point

from shapely.strtree import STRtree



def main():

 ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=DATA/'outputs/harmonized-history/support');ap.add_argument('--out',type=Path,default=PROJECT/'outputs/development/combined-integration/branch-inspection');args=ap.parse_args()

 args.out.mkdir(parents=True,exist_ok=True)

 read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))

 up=args.data/'units.geojson';sp=args.data/'segments.geojson'

 units=[f['properties'] for f in read(up)['features']];segments=load_segments(read(sp)['features'])

 features=junction_features(units,segments)
 # Main before PR12 names ends ramas_extremos; PR12 renames them ramas.
 if features and 'ramas_extremos' in features[0]:features=junction_features(units,segments,branch_key='ramas_extremos')
 else:features=[dict(r,ramas_extremos=r['ramas'],ramas=r['vias']) for r in features]
 fitted=[r for r in features if not r['exclusion']]

 tree=STRtree([Point(r['x'],r['y']) for r in fitted]);project=projector();ends=defaultdict(list)

 for s in segments:

  if s['tags'].get('highway') in BRANCH_HIGHWAYS:

   for n in (s['nodes'][0],s['nodes'][-1]):ends[str(n)].append(s)

 rows=[]

 for r in fitted:

  near=[fitted[int(i)] for i in tree.query(Point(r['x'],r['y']),predicate='dwithin',distance=15) if fitted[int(i)]['unit']!=r['unit']]

  branches=ends[r['node']];area=[s for s in branches if s['tags'].get('area')=='yes']

  if near or area:rows.append(dict(r,near_units=[s['unit'] for s in near],area_ways=sorted({str(s['way']) for s in area}),incident=[dict(way=str(s['way']),nodes=s['nodes'],tags=s['tags']) for s in branches]))

 byid={r['unit']:r for r in rows}
 pairs=[]
 for r in rows:
  for uid in r['near_units']:
   if r['unit']>=uid:continue
   q=byid[uid];ur=next(u for u in units if u['id']==r['unit']);uq=next(u for u in units if u['id']==uid)
   ways=lambda x:{i['way'] for i in x['incident']}
   pairs.append(dict(first=r['unit'],second=uid,distance_m=((r['x']-q['x'])**2+(r['y']-q['y'])**2)**.5,first_node=r['node'],second_node=q['node'],shared_ways=sorted(ways(r)&ways(q)),first_signature=ur['signature'],second_signature=uq['signature'],decision='pending cartographic review; proximity is not identity'))
 (args.out/'PAIRS.json').write_text(json.dumps(pairs,ensure_ascii=False,indent=2),encoding='utf-8')
 rows.sort(key=lambda r:(-bool(r['area_ways']),-len(r['near_units']),r['unit']))

 (args.out/'CASES.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')

 with (args.out/'CASES.csv').open('w',newline='',encoding='utf-8') as f:

  writer=csv.DictWriter(f,fieldnames=['unit','node','ramas','ramas_extremos','near_units','area_ways','x','y']);writer.writeheader()

  for r in rows:writer.writerow({k:json.dumps(r[k],ensure_ascii=False) if isinstance(r[k],list) else r[k] for k in writer.fieldnames})

 cards=[]

 for r in rows[:12]:

  lines=[]

  for s in segments:

   xy=[project(*c) for c in s['coords']]

   if not any(abs(x-r['x'])<=65 and abs(y-r['y'])<=65 for x,y in xy):continue

   incident=any(str(n)==r['node'] for n in [s['nodes'][0],s['nodes'][-1]])

   color='#d55e00' if s['tags'].get('area')=='yes' else '#0072b2' if incident else '#c2ccc7'

   points=' '.join(f'{200+(x-r["x"])*2.5:.2f},{200-(y-r["y"])*2.5:.2f}' for x,y in xy)

   label=html.escape(json.dumps(dict(way=s['way'],tags=s['tags'],nodes=s['nodes']),ensure_ascii=False))

   lines.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2"><title>{label}</title></polyline>')

  for q in features:

   if abs(q['x']-r['x'])<=65 and abs(q['y']-r['y'])<=65:

    x=200+(q['x']-r['x'])*2.5;y=200-(q['y']-r['y'])*2.5

    lines.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#009e73"><title>{html.escape(q["unit"])} / OSM {q["node"]}</title></circle>')

  tags=html.escape(json.dumps(r['incident'],ensure_ascii=False,indent=2))

  cards.append(f'<article><h2>{html.escape(r["unit"])}</h2><p>OSM {r["node"]} · ways {r["ramas"]} · extremos {r["ramas_extremos"]} · vecinos15m {len(r["near_units"])}</p><svg viewBox="0 0 400 400" role="img" aria-label="Contexto OSM local">{"".join(lines)}</svg><details><summary>Conexiones, instalaciones y firmas originales</summary><pre>{tags}</pre></details><p>Revisión pendiente: no se fusiona ni reclasifica esta unidad.</p></article>')

 heading='<h1>Revisión cartográfica de ramas de intersección</h1><p>Datos U2/OSM archivados; no consulta de mapas externos ni verificación de campo. Azul: extremos incidentes; naranja: area=yes; gris: contexto; verde: unidades nodales. La cercanía no demuestra identidad física ni conectividad entre niveles. Los doce casos se priorizan por presencia de área, número de vecinos y unidad, sin usar siniestralidad.</p>'

 page='<!doctype html><meta charset="utf-8"><title>Inspección de ramas</title><style>body{font:16px/1.5 Segoe UI,sans-serif;max-width:1300px;margin:32px auto;color:#18362c}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(350px,1fr));gap:20px}article{border:1px solid #ccc;padding:16px}svg{width:100%;background:#fafcfb}pre{white-space:pre-wrap;font-size:13px}</style>'+heading+'<main>'+''.join(cards)+'</main>'

 (args.out/'index.html').write_text(page,encoding='utf-8')

 receipt=dict(pr=12,inspection='prioritized evidence for manual review; no automatic physical unification',units=len(features),fitted=len(fitted),excluded=len(features)-len(fitted),fitted_with_neighbor_15m=sum(bool(r['near_units']) for r in rows),fitted_with_area_branch=sum(bool(r['area_ways']) for r in rows),flagged_union=len(rows),unique_near_pairs=len(pairs),pr_reported_nearby_units=266,nearby_discrepancy='Local 15m fitted-unit query differs from PR prose; compare exact selection and source list before approval',map_cards=min(12,len(rows)),sources={str(f.relative_to(PROJECT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [up,sp]},statistical_fits=0)

 (args.out/'MANIFEST.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(json.dumps(receipt))

if __name__=='__main__':main()

