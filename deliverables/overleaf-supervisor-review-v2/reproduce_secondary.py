"""Portable read-only reproduction of v2 secondary tables; never imports routing code."""
from pathlib import Path
import argparse,csv,gzip,hashlib,json,sys
import numpy as np
from scipy.stats import rankdata
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def sha(path,opener=open):
 h=hashlib.sha256()
 with opener(path,'rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()

def rows(path):
 with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def signed(values):
 x=np.asarray(values,float);z=x[x!=0];r=rankdata(np.abs(z),method='average')
 wp=float(r[z>0].sum());wm=float(r[z<0].sum());counts=[1]
 for w in np.rint(2*r).astype(int):
  old=counts;counts=old+[0]*int(w)
  for i,v in enumerate(old):counts[i+int(w)]+=v
 obs=int(round(2*wp));p=min(1.,2*min(sum(counts[:obs+1]),sum(counts[obs:]))/2**len(z))
 return dict(W_plus=wp,W_minus=wm,W_min=min(wp,wm),p_two_sided_exact_conditional=p,rank_biserial=(wp-wm)/(wp+wm) if len(z) else None,nonzero=len(z),zeros=int(len(x)-len(z)),positive=int((x>0).sum()),negative=int((x<0).sum()))

def verify():
 manifest=json.loads((HERE/'REPRODUCTION_INPUTS.json').read_text(encoding='utf-8'));checks=[]
 for rel,expected in manifest['files'].items():
  p=ROOT/rel
  if not p.is_file():raise FileNotFoundError('Missing published input: '+rel)
  actual=sha(p)
  if actual!=expected:raise ValueError('Input hash mismatch: '+rel)
  checks.append(rel)
 analysis=json.loads((ROOT/'docs/scientific-final/analysis/MANIFEST.json').read_text(encoding='utf-8'))
 for rel,table in [('paper/vehicles/supplementary/data/RESULTADOS_PRESUPUESTOS.csv','RESULTADOS_PRESUPUESTOS.csv'),('paper/vehicles/supplementary/data/BY_SIZE.csv','TABLAS_ARTICULO/BY_SIZE.csv')]:
  assert sha(ROOT/rel)==analysis['outputs'][table],rel
 status=json.loads((ROOT/'docs/scientific-final/source/FINAL_STATUS.json').read_text())
 assert sha(ROOT/'docs/scientific-final/source/FINAL_RESULTS_135.csv')==status['results_csv_sha256']
 # Stream the existing lossless evidence; do not materialize or change evidence.json.
 assert sha(ROOT/'docs/scientific-final/evidence.json.gz',gzip.open)==analysis['input']['sha256']
 assert status['domains']==27 and status['ABC_comparisons']==135 and status['exact_references']==9 and status['preliminary_references']==18
 return dict(checked_input_files=len(checks),original_E1_budget_and_size_hashes=True,original_final_results_hash=True,lossless_E1_evidence_hash=True,scope='Integrity of published inputs and summaries, not a new physical certification or verification of absent external databases')

def write_csv(path,items):
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)

def reproduce(out):
 data=ROOT/'paper/vehicles/supplementary/data';original=rows(data/'RESULTADOS_PRESUPUESTOS.csv')
 assert len(original)==1080
 selected=[r for r in original if float(r['premium_budget'])==.05 and r['available'].lower()=='true'];assert len(selected)==270
 paired={};components=[]
 for r in selected:
  key=(r['case'],int(r['seed']));assert r['strategy'] not in paired.setdefault(key,{})
  paired[key][r['strategy']]=r
  h=float(r['H']);c=float(r['corridor_H']);j=float(r['intersection_H']);assert abs(c+j-h)<1e-8
  components.append({k:r[k] for k in ['case','seed','strategy','id','physical','C','H','H_A','corridor_H','intersection_H']})
 pairs=[];bycase={}
 for (case,seed),v in sorted(paired.items()):
  assert set(v)=={'B','C'};b,c=v['B'],v['C'];assert float(b['H_A'])==float(c['H_A'])
  rb=100*float(b['relative_H_reduction']);rc=100*float(c['relative_H_reduction']);d=rc-rb
  row=dict(case=case,seed=seed,B_reduction_pp=rb,C_reduction_pp=rc,C_minus_B_pp=d)
  pairs.append(row);bycase.setdefault(case,[]).append(row)
 domains=[]
 for case,items in sorted(bycase.items()):
  assert sorted(x['seed'] for x in items)==[101,202,303,404,505]
  row=dict(case=case,seeds=5)
  for col in ['B_reduction_pp','C_reduction_pp','C_minus_B_pp']:row[col]=float(np.median([x[col] for x in items]))
  domains.append(row)
 assert len(domains)==27 and len(pairs)==135
 rng=np.random.default_rng(20261209);ix=rng.integers(0,27,size=(20000,27));boot={}
 for col in ['B_reduction_pp','C_reduction_pp','C_minus_B_pp']:
  x=np.array([r[col] for r in domains]);lo,hi=np.quantile(np.median(x[ix],axis=1),[.025,.975]);boot[col]=dict(median=float(np.median(x)),percentile_95_low=float(lo),percentile_95_high=float(hi))
 result=dict(seed_level_official_median_pp=float(np.median([r['C_minus_B_pp'] for r in pairs])),wilcoxon=signed([r['C_minus_B_pp'] for r in domains]),bootstrap=dict(repetitions=20000,seed=20261209,unit='domain; five seeds kept together',estimates=boot))
 expected=json.loads((HERE/'analysis/DOMAIN_STATISTICS.json').read_text(encoding='utf-8'))
 def close(a,b,path):
  if isinstance(a,dict):
   for k,v in a.items():close(v,b[k],path+'/'+k)
  elif isinstance(a,(int,float)):
   assert abs(a-b)<=1e-10,(path,a,b)
  else:assert a==b,(path,a,b)
 close(result,expected,'statistics')
 assert abs(result['wilcoxon']['p_two_sided_exact_conditional']-2/2**23)<1e-15
 report=dict(integrity=verify(),statistics=result,selected_component_rows=len(components),max_H_sum_residual=max(abs(float(r['corridor_H'])+float(r['intersection_H'])-float(r['H'])) for r in components),agreement_tolerance_pp=1e-10,agrees_with_archived_v2=True,python=sys.version.split()[0],numpy=np.__version__)
 assert not out.exists(),'Choose a new output directory; existing results are never overwritten'
 for protected in [ROOT/'docs/scientific-final',ROOT/'outputs',ROOT/'rates',ROOT/'deliverables/overleaf-supervisor-review',HERE/'analysis',ROOT/'paper']:
  if out.resolve().is_relative_to(protected.resolve()):raise ValueError('Output directory is within preserved input material')
 out.mkdir(parents=True)
 write_csv(out/'PAIRED_5PCT_135.csv',pairs);write_csv(out/'DOMAIN_AGGREGATES_27.csv',domains);write_csv(out/'H_COMPONENTS_5PCT_270.csv',components)
 (out/'RESULTADOS_REPRODUCIDOS.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
 print(json.dumps(report,indent=2,ensure_ascii=False))

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--verify-only',action='store_true');p.add_argument('--output-dir',type=Path);args=p.parse_args()
 if args.verify_only:print(json.dumps(verify(),indent=2));return
 if args.output_dir is None:p.error('--output-dir is required; choose a NEW directory')
 reproduce(args.output_dir)
if __name__=='__main__':main()