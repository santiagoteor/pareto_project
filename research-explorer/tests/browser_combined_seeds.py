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


  check('individual mode default',"document.querySelector('#seed-view').value==='individual'")
  def change(size=50,area='B10',mode='driving',seed=101):
   dev.evaluate("(()=>{for(const [id,v]of "+json.dumps([['size',str(size)],['area',area],['mode',mode],['seed',str(seed)],['solution-view','epsilon_constraint']])+")document.getElementById(id).value=v;document.getElementById('size').dispatchEvent(new Event('change'))})()")
   key=f'N{size}-{area}-{mode}-{seed}';wait("document.querySelector('#pareto').dataset.publicationKey==="+json.dumps(key)+" && document.querySelector('#pareto').dataset.publicationView==='epsilon_constraint'");return key
  key=change()
  check('zero own before combination',"document.querySelector('#pareto').dataset.ownVectorCount==='0' && +document.querySelector('#pub-metrics').dataset.ownHv===0")
  check('known witness separate',"document.querySelector('#pareto').dataset.referenceCount==='5'")
  before=dev.evaluate("document.querySelector('#pub-metrics').dataset.ownHv")
  def shot(name):
   clip=dev.evaluate("(()=>{const b=document.querySelector('#pareto').getBoundingClientRect();return {x:0,y:Math.max(0,b.top+scrollY-250),width:1366,height:1050,scale:1}})()");(OUT/name).write_bytes(base64.b64decode(dev.call('Page.captureScreenshot',format='png',captureBeyondViewport=True,clip=clip)['data']))
  shot('N50-driving-individual.png')
  t=time.monotonic();dev.evaluate("document.querySelector('#seed-view').value='combined';document.querySelector('#seed-view').dispatchEvent(new Event('change'))")
  wait("document.querySelector('#pareto').dataset.combined==='true'")
  combined_seconds=time.monotonic()-t
  check('five-seed epsilon front exact count',"document.querySelector('#pareto').dataset.ownVectorCount==='5'")
  check('five-seed inputs only',"VEHICLES_SEED_FRONTS['N50-B10-driving'].sets.epsilon_constraint.every(r=>[101,202,303,404,505].includes(r.seed)&&r.domain_id===VEHICLES_SEED_IDENTITIES['N50-B10-driving'].domain_id)")
  check('42 not imported',"!VEHICLES_SEED_FRONTS['N50-B10-driving'].sets.epsilon_constraint.some(r=>r.seed===42)")
  check('all original epsilon lines',"document.querySelectorAll('#pareto line[stroke-dasharray]').length===3")
  check('individual empty note not attributed to combined',"document.querySelector('#epsilon-empty-status').hidden")
  check('combined guide only',"document.querySelectorAll('#pareto [data-combined-guide]').length===1 && !document.querySelector('#pareto [data-front-guide]')")
  check('strict combined dominance',"(()=>{const a=VEHICLES_SEED_FRONTS['N50-B10-driving'].sets.epsilon_constraint;return a.every((r,i)=>a.every((q,j)=>i===j||!(q.cost<=r.cost&&q.H<=r.H&&(q.cost<r.cost||q.H<r.H))))})()")
  check('descriptive context distinct from historical metrics',"document.querySelector('#pub-metrics').textContent.includes('HV archivado')&&document.querySelector('#pub-metrics').textContent.includes('No se calcula un nuevo HV combinado')")
  check('three distinct counts',"document.querySelector('#pub-status').textContent.includes('Soluciones propias')&&document.querySelector('#pub-status').textContent.includes('Frente combinado')&&document.querySelector('#pub-status').textContent.includes('Referencias externas compatibles')")
  wait("!document.querySelector('#mapviewer').hidden && document.querySelector('#mapviewer').front.key.includes('/epsilon_constraint')")
  check('route loaded from origin seed',"(()=>{const v=document.querySelector('#mapviewer'),s=document.querySelector('#map-solution').value.split('|')[0];return v.front.key==='N50-B10-driving-'+s+'/epsilon_constraint'&&!v.geometryError})()")
  check('provenance details',"document.querySelector('#selection-provenance').textContent.includes('semilla')&&document.querySelector('#selection-provenance').textContent.includes('fronts')")
  shot('N50-driving-combined.png')
  for strategy,method,expected in [('A','both','A'),('B','both','B'),('C','weighted_sum','weighted_sum'),('C','both','all')]:
   dev.evaluate("document.querySelector('#planning-strategy').value="+json.dumps(strategy)+";document.querySelector('#search-method').value="+json.dumps(method)+";document.querySelector('#planning-strategy').dispatchEvent(new Event('change'))")
   wait("document.querySelector('#pareto').dataset.combined==='true'&&document.querySelector('#pareto').dataset.publicationView==="+json.dumps(expected))
   check(strategy+method+' has combined solutions',"+document.querySelector('#pareto').dataset.ownVectorCount>0")
  dev.evaluate("document.querySelector('#search-method').value='epsilon_constraint';document.querySelector('#search-method').dispatchEvent(new Event('change'))")
  wait("document.querySelector('#pareto').dataset.publicationView==='epsilon_constraint'")
  dev.evaluate("document.querySelector('#pub-witness').click()")
  wait("+document.querySelector('#pareto').dataset.referenceCount>0")
  check('external references never own',"[...document.querySelectorAll('#map-solution option')].every(o=>!o.textContent.includes('semilla 42'))")
  # Synthetic mutations affect browser fixtures only, never archive files.
  dev.evaluate("window.__savedRef=VEHICLES_SEED_IDENTITIES['N50-B10-driving'].reference_domains;var m=VEHICLES_SEED_IDENTITIES['N50-B10-driving'];m.reference_domains=Object.fromEntries(Object.entries(m.reference_domains).map(([k,v])=>[k,{...v,domain_id:'wrong'}]));document.querySelector('#pub-initial').click()")
  wait("document.querySelector('#pub-reference-legend').textContent.includes('rechazada')")
  check('mixed reference identity rejected',"document.querySelector('#pareto').dataset.referenceCount==='0'&&document.querySelector('#pub-reference-legend').textContent.includes('Identidad de dominio incompatible')")
  dev.evaluate("VEHICLES_SEED_IDENTITIES['N50-B10-driving'].reference_domains=window.__savedRef;delete window.__savedRef;document.querySelector('#pub-initial').click()")
  wait("+document.querySelector('#pareto').dataset.referenceCount>0")
  dev.evaluate("var m=VEHICLES_SEED_IDENTITIES['N50-B10-driving'];window.__savedRun=m.runs['505'].identity.rules.capacity;m.runs['505'].identity.rules.capacity+=1;document.querySelector('#seed-view').dispatchEvent(new Event('change'))")
  wait("document.querySelector('#plot-meta').textContent.includes('Identidad de dominio incompatible')")
  check('mixed seed run blocks aggregate',"document.querySelector('#map-solution').disabled&&document.querySelector('#mapviewer').hidden")
  dev.evaluate("VEHICLES_SEED_IDENTITIES['N50-B10-driving'].runs['505'].identity.rules.capacity=window.__savedRun;delete window.__savedRun;document.querySelector('#seed-view').value='individual';document.querySelector('#seed-view').dispatchEvent(new Event('change'))")
  wait("document.querySelector('#pareto').dataset.combined==='false'")
  check('original zero and own HV restored',"document.querySelector('#pareto').dataset.ownVectorCount==='0'&&document.querySelector('#pub-metrics').dataset.ownHv==="+json.dumps(before))
  change(seed=202);check('singleton preserved',"document.querySelector('#pareto').dataset.ownVectorCount==='1'")
  change(size=8);check('multiple individual points preserved',"+document.querySelector('#pareto').dataset.ownVectorCount>1")
  dev.evaluate("document.querySelector('#seed-view').value='combined';document.querySelector('#seed-view').dispatchEvent(new Event('change'))")
  wait("document.querySelector('#pareto').dataset.combined==='true'")
  wait("!document.querySelector('#mapviewer').hidden&&document.querySelector('#mapviewer').front.key.startsWith('N8-B10-driving')")
  dev.evaluate("document.querySelector('#pareto [data-layer=own]').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
  wait("document.querySelector('#selection-provenance')?.textContent.includes('N8-B10-driving')")
  wait("!document.querySelector('#mapviewer').hidden && document.querySelector('#mapviewer').dataset.routeLoading!=='true'")
  check('single geometry archive retained',"Object.keys(FINAL_ROUTES).length<=1")
  dev.evaluate("document.querySelector('#mapviewer').play()")
  time.sleep(.25);check('playback preserved',"document.querySelector('#mapviewer').progress>0");dev.evaluate("document.querySelector('#mapviewer').pause()")
  # A larger tied portfolio is loaded by vector, without five geometry archives.
  change(size=20,mode='walking')
  wait("document.querySelector('#pareto').dataset.combined==='true'")
  check('large portfolio remains vector-sized',"document.querySelectorAll('#pareto [data-layer=own]').length===+document.querySelector('#pareto').dataset.ownVectorCount")
  dev.evaluate("document.querySelector('#pareto [data-layer=own]').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
  wait("!document.querySelector('#mapviewer').hidden && document.querySelector('#mapviewer').dataset.routeLoading!=='true'")
  check('all ties accessible lazily',"document.querySelector('#map-solution').options.length>+document.querySelector('#pareto').dataset.ownVectorCount")
  dev.evaluate("const picker=document.querySelector('#map-solution');picker.selectedIndex=picker.options.length-1;picker.dispatchEvent(new Event('change'))")
  wait("!document.querySelector('#mapviewer').hidden && document.querySelector('#mapviewer').dataset.routeLoading!=='true'")
  check('alias geometry belongs to its actual seed',"(()=>{const v=document.querySelector('#mapviewer'),s=document.querySelector('#map-solution').value.split('|')[0];return v.front.key==='N20-B10-walking-'+s+'/epsilon_constraint'&&!v.geometryError})()")
  check('geometry and alias caches bounded',"Object.keys(FINAL_ROUTES).length<=1&&Object.keys(VEHICLES_SEED_DETAILS||{}).length<=1")
  change(size=50,mode='walking')
  wait("document.querySelector('#pareto').dataset.combined==='true'")
  check('large N50 aggregate contains real vectors',"+document.querySelector('#pareto').dataset.ownVectorCount>1")
  for width,height in [(1366,768),(1920,1080)]:
   dev.call('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=False);check('no overflow '+str(width),'document.documentElement.scrollWidth<=window.innerWidth+1')
  dev.call('Page.navigate',url=(SITE/'index.html').resolve().as_uri()+'#explorador')
  wait("document.querySelector('#pub-metrics')?.textContent.includes('HV normalizado')")
  dev.evaluate("document.querySelector('#seed-view').value='combined';document.querySelector('#seed-view').dispatchEvent(new Event('change'))")
  wait("document.querySelector('#pareto').dataset.combined==='true'")
  check('direct local-file aggregate works',"+document.querySelector('#pareto').dataset.ownVectorCount>0")
  check('no browser exceptions','window.__errors.length===0')
  (OUT/'VALIDATION.json').write_text(json.dumps(dict(passed=True,checks=checks,combined_N50_seconds=combined_seconds,errors=dev.evaluate('window.__errors')),indent=2),encoding='utf-8');print(json.dumps(dict(passed=True,checks=len(checks),combined_N50_seconds=combined_seconds)))
 finally:
  if dev:dev.close()
  p.terminate();p.wait(timeout=15);server.shutdown()
if __name__=='__main__':main()
