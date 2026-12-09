"""Focused browser checks of archived publication layers. No scientific computations."""
import base64,functools,http.server,json,os,subprocess,sys,threading,time
from pathlib import Path
SITE=Path(__file__).resolve().parents[1];ROOT=SITE.parent;sys.path.insert(0,str(SITE))
from browser_check import connect
OUT=Path(os.environ.get('PUBLICATION_BROWSER_OUT',str(ROOT/'docs/publication-20261208/browser')))
def main():
 OUT.mkdir(parents=True,exist_ok=True);profile=OUT/('profile-'+str(time.time_ns()));profile.mkdir()
 class Handler(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a):pass
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
 chrome=os.environ.get('CHROME_EXECUTABLE',r'C:\Program Files\Google\Chrome\Application\chrome.exe');p=subprocess.Popen([chrome,'--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));dev=None;checks=[]
 try:

  for attempt in range(10):
   try:dev=connect(profile);break
   except PermissionError:time.sleep(.2)
  if dev is None:raise RuntimeError('Chrome port not ready')
  dev.s.settimeout(120);dev.call('Page.enable');dev.call('Runtime.enable');dev.call('Page.addScriptToEvaluateOnNewDocument',source="window.__errors=[];addEventListener('error',e=>__errors.push(e.message||e.target?.src||'resource'),true);addEventListener('unhandledrejection',e=>__errors.push(String(e.reason)));")
  dev.call('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
  def wait(js,timeout=90):
   t=time.monotonic()
   while time.monotonic()-t<timeout:
    if dev.evaluate(js):return
    time.sleep(.1)
   raise AssertionError('Timeout '+js+' '+str(dev.evaluate("document.querySelector('#pub-metrics')?.textContent")))
  def check(name,js):
   assert dev.evaluate(js),name
   checks.append(name)
  url=f'http://127.0.0.1:{server.server_port}/research-explorer/index.html#explorador';dev.call('Page.navigate',url=url)
  wait("document.querySelector('#pub-metrics')?.textContent.includes('HV normalizado')")


  def change(size,mode,seed):
   t=time.monotonic()
   dev.evaluate("(()=>{for(const [id,v]of "+json.dumps([['size',str(size)],['area','B10'],['mode',mode],['seed',str(seed)],['solution-view','epsilon_constraint']])+")document.getElementById(id).value=v;document.getElementById('size').dispatchEvent(new Event('change'))})()")
   key=f'N{size}-B10-{mode}-{seed}'
   wait("document.querySelector('#pareto').dataset.publicationKey==="+json.dumps(key)+" && document.querySelector('#pareto').dataset.publicationView==='epsilon_constraint'")
   return time.monotonic()-t,key
  timings=[]
  for seed in [101,202,303,404]:
   elapsed,key=change(50,'driving',seed);timings.append(dict(case=key,seconds=elapsed))
   check(key+' default references',"document.querySelector('#pub-witness').checked && +document.querySelector('#pareto').dataset.referenceCount>0")
   check(key+' own count unchanged',"+document.querySelector('#pareto').dataset.ownVectorCount==="+('1' if seed==202 else '0'))
   check(key+' only ND references',"(()=>{const d=PUBLICATION_DOMAINS['N50-B10-driving'],s=PUBLICATION_SELECTIONS['"+key+"'],ps=VehiclesEpsilonReferences.candidates(d,s,s.fronts.epsilon_constraint);return ps.every((p,i)=>ps.every((q,j)=>i===j||!(q.objectives[0]<=p.objectives[0]&&q.objectives[1]<=p.objectives[1]&&(q.objectives[0]<p.objectives[0]||q.objectives[1]<p.objectives[1]))))})()")
   check(key+' original three epsilon lines',"document.querySelectorAll('#pareto line[stroke-dasharray]').length===3")
   check(key+' distinct reference guide',"document.querySelectorAll('#pareto [data-reference-guide]').length===1")
   check(key+' legend explicitly external',"document.querySelector('#pub-reference-legend').textContent.includes('Referencia certificada, no encontrada por esta ejecución')")
   check(key+' own route selector isolated',"document.querySelector('#map-solution').disabled" if seed!=202 else "document.querySelector('#map-solution').options.length===1 && !document.querySelector('#map-solution').disabled")
   own_hv=dev.evaluate("document.querySelector('#pub-metrics').dataset.ownHv")
   check(key+' separate domain HV',"document.querySelector('#pub-metrics').textContent.includes('HV del frente certificado del dominio (separado)')")
   if seed==101:
    check('specified witness retained with exact values',"(()=>{const d=PUBLICATION_DOMAINS['N50-B10-driving'],s=PUBLICATION_SELECTIONS['N50-B10-driving-101'],p=VehiclesEpsilonReferences.candidates(d,s,[]).find(p=>Math.abs(p.objectives[0]-63.93985)<1e-8&&Math.abs(p.objectives[1]-259.347147)<1e-6);return p&&p.origin_seed==='42'&&p.origin_stage==='A-cost'&&s.epsilon.epsilon.every(e=>p.objectives[1]<=e)&&s.epsilon.epsilon[0]===260.001701688033&&s.epsilon.epsilon[1]===260.65625605336396&&s.epsilon.epsilon[2]===261.3108104186949})()")
    check('zero own HV remains zero',"+document.querySelector('#pub-metrics').dataset.ownHv===0")
    dev.evaluate("[...document.querySelectorAll('#pareto [data-layer=reference]')].find(e=>e.textContent.includes('63.93985000000002')).dispatchEvent(new MouseEvent('click',{bubbles:true}))")
    check('reference details retain exact provenance',"document.querySelector('#selected').textContent.includes('259.34714732270197')&&document.querySelector('#selected').textContent.includes('A-cost')&&document.querySelector('#map-solution').disabled")
   dev.evaluate("document.querySelector('#pareto').scrollIntoView({block:'center'})")
   clip=dev.evaluate("(()=>{const b=document.querySelector('#pareto').getBoundingClientRect();return {x:0,y:Math.max(0,b.top+scrollY-160),width:1366,height:900,scale:1}})()")
   if seed in [101,202]:(OUT/(key+'-after.png')).write_bytes(base64.b64decode(dev.call('Page.captureScreenshot',format='png',captureBeyondViewport=True,clip=clip)['data']))
   dev.evaluate("document.querySelector('#pub-witness').click()")
   wait("document.querySelector('#pareto').dataset.referenceCount==='0'")
   check(key+' toggling never changes own HV',"document.querySelector('#pub-metrics').dataset.ownHv==="+json.dumps(own_hv))
   if seed in [101,202]:(OUT/(key+'-before.png')).write_bytes(base64.b64decode(dev.call('Page.captureScreenshot',format='png',captureBeyondViewport=True,clip=clip)['data']))
   dev.evaluate("document.querySelector('#pub-witness').click()")
   wait("+document.querySelector('#pareto').dataset.referenceCount>0")
   if seed==202:check('own singleton remains highlighted',"!!(document.querySelector('#pareto [data-layer=own] circle[r=\"4\"]')&&document.querySelector('#pareto [data-layer=reference] path[stroke]'))")
  for size,mode in [(8,'driving'),(20,'walking'),(50,'walking')]:
   elapsed,key=change(size,mode,101);timings.append(dict(case=key,seconds=elapsed))
   check(key+' multi-point no automatic reference load',"+document.querySelector('#pareto').dataset.ownVectorCount>1 && document.querySelector('#pareto').dataset.referenceCount==='0' && !document.querySelector('#pub-witness').checked")
   check(key+' physical route intact',"!document.querySelector('#mapviewer').geometryError && document.querySelector('#mapviewer').legs.length>0")
  check('negative incompatible domain',"(()=>{const d=PUBLICATION_DOMAINS['N50-B10-driving'];return VehiclesEpsilonReferences.candidates({case:'incompatible',front:[],reference:[]},{case:'test',epsilon:{HV_reference:[]},jobs:[]},[])===null})()")
  check('negative empty reference set',"VehiclesEpsilonReferences.candidates({case:'test',front:[],reference:[1,2]},{case:'test',epsilon:{HV_reference:[1,2]},jobs:[]},[]).length===0")
  check('strict projection does not round objectives',"VehiclesEpsilonReferences.front([{objectives:[1,3]},{objectives:[2,2]},{objectives:[2,2]},{objectives:[2.000000000001,2.000000000001]},{objectives:[3,4]}]).length===2")
  change(50,'driving',101)
  dev.evaluate("window.__savedReferenceDomain=PUBLICATION_DOMAINS['N50-B10-driving'];PUBLICATION_DOMAINS['N50-B10-driving']={...window.__savedReferenceDomain,front:[]};document.querySelector('#pub-initial').click()")
  wait("document.querySelector('#pareto').dataset.referenceCount==='0'")
  check('empty reference archive has informative message',"document.querySelector('#pub-reference-legend').textContent.includes('No hay referencias certificadas compatibles adicionales') && +document.querySelector('#pub-metrics').dataset.ownHv===0")
  dev.evaluate("PUBLICATION_DOMAINS['N50-B10-driving']={...window.__savedReferenceDomain,case:'incompatible'};document.querySelector('#pub-initial').click()")
  wait("document.querySelector('#pub-reference-legend').textContent.includes('identidad de dominio compatible')")
  check('incompatible references not displayed or credited',"document.querySelector('#pareto').dataset.referenceCount==='0' && !document.querySelector('#pub-metrics').textContent.includes('HV del frente certificado del dominio')")
  dev.evaluate("PUBLICATION_DOMAINS['N50-B10-driving']=window.__savedReferenceDomain;delete window.__savedReferenceDomain;document.querySelector('#pub-initial').click()")
  wait("+document.querySelector('#pareto').dataset.referenceCount>0")
  change(8,'driving',101)
  dev.evaluate("document.querySelector('#mapviewer').play()")
  time.sleep(.2);check('route playback preserved',"document.querySelector('#mapviewer').progress>0");dev.evaluate("document.querySelector('#mapviewer').pause()")
  check('no browser exceptions','window.__errors.length===0')
  dev.call('Performance.enable');metrics=dev.call('Performance.getMetrics')['metrics'];memory={m['name']:m['value']for m in metrics if m['name']in ['JSHeapUsedSize','JSHeapTotalSize']}
  (OUT/'VALIDATION.json').write_text(json.dumps(dict(passed=True,checks=checks,timings=timings,memory=memory,errors=dev.evaluate('window.__errors')),indent=2),encoding='utf-8');print(json.dumps(dict(passed=True,checks=len(checks),timings=timings,memory=memory)))
 finally:
  if dev:dev.close()
  p.terminate();p.wait(timeout=15);server.shutdown()
if __name__=='__main__':main()
