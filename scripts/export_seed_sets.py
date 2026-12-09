"""Presentation-only five-seed portfolios, from sealed archives; no scientific execution."""
from pathlib import Path
import json,hashlib,csv,sqlite3,gzip,base64,re,collections
ROOT=Path(__file__).resolve().parents[1];WEB=ROOT/'research-explorer/reporting';OUT=ROOT/'docs/explorer-combined-seeds-20261209';SEEDS=[101,202,303,404,505]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def key(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def packed(p):return json.loads(gzip.decompress(base64.b64decode(re.search(r'atob\("([^"]+)"',p.read_text(encoding='utf-8')).group(1))))
def strict(records):
 ordered=sorted(records,key=lambda r:(r['p']['objectives'][0],r['p']['objectives'][1]));best=float('inf');values=set()
 for r in ordered:
  c,h=r['p']['objectives']
  if h<best:values.add((c,h));best=h
 return [r for r in records if tuple(r['p']['objectives'])in values]
def emit(folder,case,data,variable):
 p=WEB/folder/(case+'.js');p.parent.mkdir(parents=True,exist_ok=True);raw=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode();z=gzip.compress(raw,mtime=0)
 s='window.SEED_SET_PENDING=window.SEED_SET_PENDING||{};window.SEED_SET_PENDING['+json.dumps(folder+'/'+case)+']=(async()=>{const b=Uint8Array.from(atob('+json.dumps(base64.b64encode(z).decode())+'),c=>c.charCodeAt(0));const d=JSON.parse(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).text());window.'+variable+'=window.'+variable+'||{};window.'+variable+'['+json.dumps(case)+']=d;})();';p.write_text(s,encoding='utf-8');return p.stat().st_size

def compact(case,meta,sets):
 meta['identity']=meta['identities'][meta['domain_id']]
 for r in meta['runs'].values():r['identity']=meta['identities'][r['domain_id']]
 meta['reference_domains']={k:dict(domain_id=v,identity=meta['identities'][v])if isinstance(v,str)else v for k,v in meta['reference_domains'].items()}
 meta['exact_identity']=meta['identities'][meta['exact_domain_id']]
 summaries={}
 for method,records in sets.items():
  groups={}
  for r in records:groups.setdefault(tuple(r['p']['objectives']),[]).append(r)
  summaries[method]=[]
  for objectives,rs in sorted(groups.items()):
   r=dict(rs[0],associated_count=len(rs),provenances=[dict(seed=seed,method=m)for seed,m in sorted({(x['seed'],x['method'])for x in rs})])
   if len(rs)>1:
    vid=key(objectives)[:24];detail=case+'/'+method+'/'+vid;r['detail_key']=detail
    emit('seed-details',detail,dict(case=case,domain_id=meta['domain_id'],records=rs),'VEHICLES_SEED_DETAILS')
   summaries[method].append(r)
 return meta,dict(case=case,domain_id=meta['domain_id'],seeds=SEEDS,sets=summaries)

def main():
 OUT.mkdir(exist_ok=True);e=read(ROOT/'docs/scientific-final/evidence.json');metrics=list(csv.DictReader((ROOT/'docs/publication-20261208/INDIVIDUAL_FRONTS.csv').open(encoding='utf-8-sig')));db={};receipts=[]
 for case in sorted({c['case']for c in e['cells']}):
  cs=sorted([c for c in e['cells']if c['case']==case],key=lambda c:c['seed']);assert [c['seed']for c in cs]==SEEDS
  identities={};runs={};sets={m:[]for m in ['A','B','weighted_sum','epsilon_constraint']};base=None
  for cell in cs:
   p=ROOT/cell['source'];assert sha(p)==cell['source_sha256'];done=read(p);identity=done['cache_domain'];did=key(identity);identities[did]=identity
   cfg=read(p.parent/'resolved-config.json');expected_epsilon=next(d['epsilon']['epsilon']for d in e['domains']if d['case']==case);assert [j[0]for j in cfg['fixed_epsilon_jobs']]==expected_epsilon,'Changed epsilon targets: '+case;assert cfg['prepared']['rules']==identity['rules'];assert {k:v['sha256']for k,v in cfg['prepared']['files'].items()}==identity['files']
   if base is None:base=did
   assert did==base,'Mixed five-seed domain: '+case
   cache=Path(done['cache']);k=str(cache)
   if k not in db:
    con=sqlite3.connect(cache.resolve().as_uri()+'?mode=ro',uri=True);meta=con.execute('SELECT domain,payload FROM metadata WHERE id=1').fetchone();db[k]=(meta[0],json.loads(meta[1]),{r[0]for r in con.execute('SELECT physical FROM solutions')});con.close()
   assert db[k][0]==did and db[k][1]==identity
   seed=cell['seed'];runs[str(seed)]=dict(domain_id=did,source=cell['source'],source_sha256=cell['source_sha256'],metrics={r['strategy']:dict(HV=float(r['HV']),physical=int(r['physical']),source=r['source'])for r in metrics if r['case']==case and int(r['seed'])==seed})
   for method in sets:
    filename={'A':'A.json','B':'B.json','weighted_sum':'fronts/weighted.json','epsilon_constraint':'fronts/epsilon.json'}[method];source=p.parent/filename;expected={k.replace('\\','/'):v for k,v in done['artifact_sha256'].items()}.get(filename);assert expected==sha(source),(case,seed,filename)
    for point in cell['fronts'][method]:
     assert point.get('feasible')and point['physical']in db[k][2]
     sets[method].append(dict(p=point,seed=seed,method=method,frontMethod=method,strategy=method if method in ['A','B']else 'C',cost=point['objectives'][0],H=point['objectives'][1],source=str(source.relative_to(ROOT)),certificate_source=k,certification='certificada: archivo sellado y almacén del mismo dominio',domain_id=did,archivedRoute=True,combined=True))
  sets['both']=sets['weighted_sum']+sets['epsilon_constraint'];projected={m:strict(rs)for m,rs in sets.items()}
  domain=packed(WEB/'publication'/(case+'-domain.js'));refids={}
  for cache in sorted({p['certificate_source']for p in domain['front']+domain['certified']}):
   if cache not in db:
    con=sqlite3.connect(Path(cache).resolve().as_uri()+'?mode=ro',uri=True);meta=con.execute('SELECT domain,payload FROM metadata WHERE id=1').fetchone();db[cache]=(meta[0],json.loads(meta[1]),set());con.close()
   did,identity,_=db[cache];assert did==base and identity==identities[base],'Incompatible reference domain: '+case;refids[cache]=did
  counts={m:dict(own_physical=len({r['p']['physical']for r in rs}),own_records=len(rs),front_physical=len({r['p']['physical']for r in projected[m]}),front_vectors=len({tuple(r['p']['objectives'])for r in projected[m]}))for m,rs in sets.items()}
  refphys={p['physical']for p in domain['front']};known={m:sorted({r['p']['physical']for r in rs}&refphys)for m,rs in sets.items()}
  exact=next(d['reference']for d in e['domains']if d['case']==case);exactidentity=exact.get('cache_domain',exact.get('domain'));eid=key(exactidentity);identities[eid]=exactidentity
  meta=dict(case=case,domain_id=base,identities=identities,runs=runs,reference_domains=refids,exact_domain_id=eid,counts=counts,reference_found=known,provenance='Sealed COMPLETE hashes, original front artifacts and full SQLite metadata verified. No objective evaluation or certification.',reference_chunk_sha256=sha(WEB/'publication'/(case+'-domain.js')))
  meta,front=compact(case,meta,projected);b1=emit('seed-identities',case,meta,'VEHICLES_SEED_IDENTITIES');b2=emit('seed-fronts',case,front,'VEHICLES_SEED_FRONTS')
  receipts.append(dict(case=case,identity=base,identity_bytes=b1,front_bytes=b2,counts=counts,exact_identity_equal=eid==base,display_vectors={k:len(v)for k,v in front['sets'].items()}));print(case,b1,b2,flush=True)
 (OUT/'EXPORT.json').write_text(json.dumps(dict(cases=len(receipts),seeds=SEEDS,projection='strict raw objectives; exact ties retain all seed/method/physical provenances',receipts=receipts),indent=2),encoding='utf-8')
if __name__=='__main__':main()
