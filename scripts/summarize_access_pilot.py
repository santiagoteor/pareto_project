"""Read-only summary of access pilot plus preserved driving references."""
import argparse,csv,json,time
from pathlib import Path
from bootstrap import PROJECT
ROOT=PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202-access-v1'
PARENT=PROJECT/'outputs/arc/combined-pilot/combined-pilot-20261202-eligible-v2'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--wait-for',type=int);a=ap.parse_args()
 if a.wait_for:
  import os
  def alive(pid):
   if os.name=='nt':
    import ctypes
    k=ctypes.windll.kernel32;k.OpenProcess.restype=ctypes.c_void_p;k.WaitForSingleObject.argtypes=[ctypes.c_void_p,ctypes.c_ulong];k.CloseHandle.argtypes=[ctypes.c_void_p]
    h=k.OpenProcess(0x100000,False,pid)
    if not h:return False
    try:return k.WaitForSingleObject(h,0)==258
    finally:k.CloseHandle(h)
   try:os.kill(pid,0);return True
   except ProcessLookupError:return False
  while alive(a.wait_for) and (not (ROOT/'DRIVER.json').exists() or read(ROOT/'DRIVER.json')['status']!='finished'):time.sleep(30)
 rows=[]
 for area in ['B10','B04','B08']:
  for mode in ['driving','cycling','walking']:
   case=(PARENT if mode=='driving' else ROOT)/f'N8/{area}/{mode}';row=dict(area=area,mode=mode,source=str(case),status='pending',seed=101,customers=8,packages=60)
   if (case/'COMPLETE.json').exists():
    r=read(case/'COMPLETE.json');x=read(case/'exact.json');front=read(case/'front.json');row.update(status='complete',exact_vectors=r['exact_vectors'],heuristic_vectors=r['vectors'],heuristic_seconds=r['optimization_seconds'],exact_seconds=x['seconds'],cost_min=min(z['objectives'][0] for z in front),cost_max=max(z['objectives'][0] for z in front),H_min=min(z['objectives'][1] for z in front),H_max=max(z['objectives'][1] for z in front),approximation_policy='none/new calculation not applied' if mode=='driving' else 'DEC071 bounded50m spatial proxy',weighted_exact_recovered=r['methods']['dp']['weighted_sum']['exact_vectors_recovered'],epsilon_exact_recovered=r['methods']['dp']['epsilon_constraint']['exact_vectors_recovered'])
    metrics=[z.get('spatial_approximation',{}) for z in front]
    for key in ['approximated_corridor_m','approximated_intersection_m','linear_approximate_H','nodal_approximation_H_upper_bound']:
     values=[m.get(key,0.) for m in metrics];row[key+'_min']=min(values);row[key+'_max']=max(values)
    row.update(physical_distance_added_m=0,physical_time_added_s=0)
   elif (case/'BLOCKED.json').exists():row.update(status='blocked',error=read(case/'BLOCKED.json')['error'])
   elif (case/'jobs').exists():row.update(status='running',completed_jobs=len(list((case/'jobs').glob('*.json'))))
   rows.append(row)
 ROOT.mkdir(exist_ok=True,parents=True);keys=list(dict.fromkeys(k for r in rows for k in r))
 for name,value in [('SUMMARY.json',rows)]:
  f=ROOT/name;t=f.with_suffix(f.suffix+'.tmp');t.write_text(json.dumps(value,indent=2),encoding='utf-8');t.replace(f)
 f=ROOT/'SUMMARY.csv';t=f.with_suffix('.csv.tmp')
 with t.open('w',encoding='utf-8-sig',newline='') as h:w=csv.DictWriter(h,fieldnames=keys);w.writeheader();w.writerows(rows)
 t.replace(f);print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
