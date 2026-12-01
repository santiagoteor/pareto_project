"""Freeze a reproducible weighted inventory for Mario; originals remain read-only."""
import argparse,csv,json,hashlib
from pathlib import Path
from fractions import Fraction
from bootstrap import activate,DATA
activate()
from src.spatial.assignment_cascade import weighted_inventory,GROUPS

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def table(p,rows):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--events',type=Path,default=DATA/'outputs/harmonized-history/events_enriched.json');ap.add_argument('--units',type=Path,default=DATA/'outputs/harmonized-history/support/units.geojson');ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    if a.out.exists() and any(a.out.iterdir()):raise FileExistsError('Use a new output directory; frozen inventories are never overwritten')
    source={str(p):sha(p) for p in (a.events,a.units)};events=read(a.events);raw=read(a.units)
    properties=[f['properties'] for f in raw['features']] if isinstance(raw,dict) else raw
    units={u['id']:u for u in properties}
    if len(units)!=len(properties):raise ValueError('Duplicate U2 identity')
    allocations,counts,summary=weighted_inventory(events,units);a.out.mkdir(parents=True,exist_ok=True)
    minimal=[{k:e[k] for k in ['event_id','year','expediente','participation','spatial_assignment']} for e in events]
    write(a.out/'source_events.json',minimal);write(a.out/'source_units.json',properties)
    event_rows=[];weight_rows=[]
    for e,r in zip(events,allocations):
        loc=e['spatial_assignment'];event_rows.append(dict(event_id=r['event_id'],year=r['year'],expediente=e['expediente'],original_state=loc['state'],original_unit=loc['unit'],original_candidates=json.dumps(loc['candidates']),level_conflict=loc['level_conflict'],rule=r['rule'],assigned_mass=int(bool(r['weights'])),**e['participation']))
        for uid,w in r['weights'].items():weight_rows.append(dict(event_id=r['event_id'],year=r['year'],unit=uid,type=units[uid]['type'],numerator=w.numerator,denominator=w.denominator,weight=float(w),rule=r['rule']))
    table(a.out/'EVENT_INVENTORY.csv',event_rows);table(a.out/'EVENT_WEIGHTS.csv',weight_rows)
    years=sorted({int(e['year']) for e in events});rows=[]
    for uid,u in sorted(units.items()):
      for year in years:
       for group in GROUPS:
        w=counts[uid,year,group];rows.append(dict(unit=uid,type=u['type'],year=year,group=group,weighted_events=float(w),numerator=w.numerator,denominator=w.denominator,reference_km=u.get('reference_km'),denominator_valid=u.get('denominator_valid',False)))
    table(a.out/'WEIGHTED_COUNTS.csv',rows)
    table(a.out/'UNITS.csv',[dict(unit=u['id'],type=u['type'],reference_km=u.get('reference_km'),denominator_valid=u.get('denominator_valid',False),signature=json.dumps(u['signature']),nodes=json.dumps(u['nodes'])) for u in properties])
    summary.update(years=years,units=len(units),recovered_events=sum(n for rule,n in summary['rules'].items() if rule.startswith('cascade_')),original_confirmed=summary['rules'].get('original_confirmed',0),
      policy='Preserve confirmed; exclude original outside/unassignable; exclude remaining level conflicts; single candidate; prefer intersection candidates; uniform within selected type. Multiple intersection candidates split equally; no geometric deduplication.',
      caveats=['Original evidence/classifications unchanged; allocation does not establish physical certainty','Unassignable events may also have level flags: exclusions are disjoint by original-state precedence','Zero means zero weighted assigned records in this inventory, never proven absence of crashes','Fractional counts require a suitable statistical treatment owned by Mario/Claude','Only the supplied2024-2025reference inventory is included; no new2023association or spatial audit'])
    write(a.out/'SUMMARY.json',summary)
    assert all(sha(p)==digest for p,digest in source.items()),'Source changed during preparation'
    write(a.out/'MANIFEST.json',dict(schema='vehicles-weighted-inventory-1',original_sources=source,files={p.name:sha(p) for p in a.out.iterdir() if p.is_file()},code={str(Path(__file__)):sha(__file__),str(Path(__file__).parents[1]/'src/spatial/assignment_cascade.py'):sha(Path(__file__).parents[1]/'src/spatial/assignment_cascade.py')},reproduction='python -B -m experiments.prepare_weighted_inventory --events resources/weighted-inventory-v1/source_events.json --units resources/weighted-inventory-v1/source_units.json --out NEW_DIRECTORY'))
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
