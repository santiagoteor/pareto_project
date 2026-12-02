"""Separate version-pinned Lua datasets. Original OSRM mounts and containers are read-only references."""
import subprocess,time,shutil,math
import requests
from .common import *
HOST_BINDINGS={}
NAMES={'driving':'car','cycling':'bicycle','walking':'foot'}
def docker(args,log=None):
 r=subprocess.run(['docker',*args],capture_output=True,text=True)
 if log:
  log.parent.mkdir(parents=True,exist_ok=True)
  with log.open('a',encoding='utf-8') as f:f.write(r.stdout+r.stderr)
 if r.returncode:raise RuntimeError('Docker failed: '+' '.join(args)+'\n'+r.stderr[-2000:])
 return r.stdout.strip()
def dataset(mode,pref,alpha,rates,transfer,settings,rule,*,rate_bundle=None,predictor=None,allow_synthetic=False,historical_objective='corridor'):
 if historical_objective not in ('corridor','combined'):raise ValueError('Unknown acquisition objective')
 if historical_objective=='combined' and rate_bundle is None:raise ValueError('Combined acquisition requires explicit delivered corridor/intersection rates')
 bundle_weights=None
 if rate_bundle is not None:
  from .rate_interface import GROUP
  if rate_bundle.payload['group']!=GROUP[mode]:raise ValueError('RateBundle modal group does not match OSRM profile')
  if rate_bundle.payload['status']=='synthetic_test' and not allow_synthetic:
   raise ValueError('Synthetic RateBundle cannot build a scientific OSRM dataset')
  from .rate_integration import acquisition_weights,combined_acquisition_weights
  weight_fn=combined_acquisition_weights if historical_objective=="combined" else acquisition_weights
  if historical_objective=='combined' and settings.get('unknown_guard_seconds_per_km',0)<=0:raise ValueError('Explicit positive acquisition guard required')
  bundle_weights=weight_fn(rate_bundle,transfer,predictor=predictor,**({'allow_guarded_missing':True} if historical_objective=='combined' else {}))
 elif predictor is not None:raise ValueError('SPF callback requires an explicit RateBundle')
 image=docker(['inspect','osrm-barcelona-'+mode,'--format','{{.Image}}'])
 base=docker(['exec','osrm-barcelona-'+mode,'cat','/opt/'+NAMES[mode]+'.lua'])
 from src.runtime.host_paths import glims_root
 pbf=glims_root(settings)/'data/osrm/barcelona.osm.pbf'
 binding={'generator_sha256':sha(Path(__file__)),'image':image,'profile_sha':key(base),'pbf_sha':sha(pbf),'mode':mode,'alpha':alpha,'rates':key(rates),'transfer':transfer['identity'],'rule':rule.__dict__,'unknown_guard_seconds_per_km':settings['unknown_guard_seconds_per_km']}
 if bundle_weights is not None:binding['rate_bundle_weights']=key(bundle_weights)
 if historical_objective=='combined':binding['acquisition_objective']='approximate_combined_density';binding['final_objective']='boundary_aware_circulation_visits'
 identity=key(binding)[:18]
 # Reuse the separately validated car adapter's compiled input, not its solutions.
 if mode=='driving':
  for receipt in (PROJECT/'outputs/arc/N8').glob('*/COMPLETE.json'):
   mf=receipt.parent/'driving_datasets.json'
   if not mf.exists() or not read(receipt).get('passed'):continue
   old=read(mf).get(pref,{})
   compatible=lambda b:{k:v for k,v in b.items() if k!='generator_sha256'}
   if old and compatible(old['binding'])==compatible(binding):
    candidate=Path(old['folder'])
    if sha(candidate/'profile.lua')==old['profile_sha256'] and sha(candidate/'weights.lua')==old['weights_sha256']:
     identity=old['identity'];break
 folder=PROJECT/'cache/arc/datasets'/identity;folder.mkdir(parents=True,exist_ok=True)
 saved=folder/'READY.json';container='pareto-arc-'+identity
 if not saved.exists():
  # Full directed coordinate keys only; coincident strata are never homogenized.
  bad=set(transfer['ambiguous_coordinate_keys']);values={}
  positives=[x for x in rates.values() if x>0];scale=float(sorted(positives)[len(positives)//2]) if positives else 1.
  for row in transfer['edges'].values():
   if row['coordinate_key'] in bad or len(set(row['physical_sources']))!=1:continue
   known=sum(w for u,w in row['fractions'].items() if u in rates)
   h=sum(w*rates[u] for u,w in row['fractions'].items() if u in rates)
   # Guard is routing impedance only, never an estimated historical coefficient.
   values[row['coordinate_key']]=(h/scale, max(0.,1-known))
  if bundle_weights is not None:values=bundle_weights['values']
  entries='\n'.join('['+json.dumps(k)+']={'+f'{v[0]:.12g},{v[1]:.12g}'+'},' for k,v in values.items())
  (folder/'weights.lua').write_text('return {\n'+entries+'\n}\n',encoding='utf-8')
  distance_seconds=rule.cost_per_km/1000/(rule.labor_per_hour/3600)
  way_hook="base.process_way=function(p,...) original(oldway,p,...) end"
  duration_turn=""
  if mode in ('cycling','walking'):
   way_hook="""base.process_way=function(p,way,result,...)
 original(oldway,p,way,result,...)
 if p._original_weight_name=='duration' then
  result.forward_rate=result.forward_speed/3.6
  result.backward_rate=result.backward_speed/3.6
  if result.duration>0 then result.weight=result.duration end
 end
end"""
   duration_turn=" if p._original_weight_name=='duration' then t.weight=t.duration end\n"
  lua=f"""local base=dofile('/opt/{NAMES[mode]}.lua')
local W=dofile('/data/weights.lua')
local alpha={alpha}
local oldsetup=base.setup
base.setup=function()
 local p=oldsetup()
 p._original_weight_name=p.properties.weight_name
 p.properties.weight_name='arc_preference'
 p.properties.weight_precision=1
 p.properties.force_split_edges=true
 return p
end
-- Stock access/rate/turn logic must still see its original weight-name switch.
local function original(fn,p,...)
 local current=p.properties.weight_name
 p.properties.weight_name=p._original_weight_name
 if fn then fn(p,...) end
 p.properties.weight_name=current
end
local oldway=base.process_way
local oldnode=base.process_node
{way_hook}
base.process_node=function(p,...) original(oldnode,p,...) end
local oldsegment=base.process_segment
base.process_segment=function(p,s)
 original(oldsegment,p,s)
 local duration=s.duration
 local k=string.format('%.7f,%.7f,%.7f,%.7f',s.source.lon,s.source.lat,s.target.lon,s.target.lat)
 local r=W[k]
 local historical=r and r[1] or 0
 local unsupported=r and r[2] or 1
 local economic=s.weight+s.distance*{distance_seconds}
 s.weight=(1-alpha)*economic+alpha*s.distance/1000*(60*historical+{settings['unknown_guard_seconds_per_km']}*unsupported)
 -- A positive floor prevents zero-weight cycles without changing duration.
 s.weight=math.max(0.1,s.weight)
 assert(s.duration==duration,'Routing weight changed a travel duration')
end
-- Scale turn preference weights consistently, but retain access-entry deterrents.
local oldturn=base.process_turn
base.process_turn=function(p,t)
 original(oldturn,p,t)
{duration_turn} if not t.source_restricted and t.target_restricted then return end
 t.weight=math.max(0,(1-alpha)*t.weight)
end
return base
"""
  (folder/'profile.lua').write_text(lua,encoding='utf-8')
  localpbf=folder/'network.osm.pbf'
  if not localpbf.exists():shutil.copy2(pbf,localpbf)
  log=folder/'preprocessing.log'
  for cmd in [['osrm-extract','-t',str(settings['osrm_threads']),'-p','/data/profile.lua','/data/network.osm.pbf'],['osrm-partition','-t',str(settings['osrm_threads']),'/data/network.osrm'],['osrm-customize','-t',str(settings['osrm_threads']),'/data/network.osrm']]:
   docker(['run','--rm','-v',str(folder)+':/data',image,*cmd],log)
  save(saved,{'binding':binding,'profile_sha256':sha(folder/'profile.lua'),'weights_sha256':sha(folder/'weights.lua'),'image':image,'version':'5.26.0','preference':pref,'weight_not_duration':True})
 running=docker(['ps','--filter','name=^/'+container+'$','--format','{{.Names}}'])
 if not running:
  # Bind only loopback, dynamic host port. Never stop/restart original services.
  prior=docker(['ps','-a','--filter','name=^/'+container+'$','--format','{{.Names}}'])
  if prior:docker(['start',container])
  else:docker(['run','-d','--name',container,'-p','127.0.0.1::5000','-v',str(folder)+':/data:ro',image,'osrm-routed','-t',str(settings['osrm_threads']),'--algorithm','mld','/data/network.osrm'])
 address=docker(['port',container,'5000/tcp']).splitlines()[0]
 host='http://'+address
 HOST_BINDINGS[host]=identity
 for attempt in range(60):
  try:
   requests.get(host+'/nearest/v1/'+mode+'/2.154321,41.387860',timeout=2).raise_for_status();break
  except requests.RequestException:time.sleep(1)
 else:raise RuntimeError('Weighted OSRM service did not become ready')
 return host,{'container':container,'folder':str(folder),'identity':identity,**read(saved)}
def request(cache,host,service,mode,coords,params):
 signature={'host_dataset':HOST_BINDINGS.get(host,host),'service':service,'mode':mode,'coords':coords,'params':params}
 path=cache/(key(signature)+'.json')
 if path.exists():return read(path),True
 url=host+'/'+service+'/v1/'+mode+'/'+';'.join(f'{x:.7f},{y:.7f}' for x,y in coords)
 r=requests.get(url,params=params,timeout=90);r.raise_for_status();body=r.json()
 if body.get('code')!='Ok':raise ValueError(body)
 save(path,body);return body,False
def route(cache,host,mode,coords):
 return request(cache,host,'route',mode,coords,{'overview':'full','geometries':'geojson','annotations':'nodes,distance,duration,weight','steps':'true','continue_straight':'false'})
