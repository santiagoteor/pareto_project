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
  check('default C archive selected',"document.querySelector('#solution-view').value==='C'")
  check('advanced metrics initially folded',"!document.querySelector('#pub-advanced').open")
  check('external layers initially off',"['pub-domain','pub-witness','pub-dominated','pub-cooperative','pub-exact'].every(id=>!document.getElementById(id).checked)")
  check('initialization initially retained',"document.querySelector('#pub-initial').checked")
  check('known front explanation',"document.querySelector('.publication-context').textContent.includes('Frente no dominado conocido') && !document.querySelector('.publication-context').textContent.includes('Testigos externos')")
  check('guides omit dominated and duplicate coordinates',"VehiclesFrontGuides.nondominated([{cost:1,H:3},{cost:2,H:2},{cost:2.5,H:3},{cost:2+1e-12,H:2+1e-12}]).length===2")
  check('guides separate seeds and methods',"VehiclesFrontGuides.series([101,202].flatMap(seed=>['weighted_sum','epsilon_constraint'].flatMap(method=>[{cost:1,H:3,seed,method},{cost:2,H:2,seed,method}]))).length===4")
  check('guides precede point markers',"(()=>{const s=document.querySelector('#pareto'),g=s.querySelector('[data-front-guide]'),p=s.querySelector('[data-pub-point]');return !!g&&!!p&&!!(g.compareDocumentPosition(p)&Node.DOCUMENT_POSITION_FOLLOWING)})()")
  dev.evaluate("(()=>{const s=document.createElement('script');s.src='pareto-plot.js';document.head.append(s)})()")
  wait("typeof ScientificParetoPlot==='function'")
  check('shared plot guides remain method-specific and nondominated',"(()=>{const e=document.createElementNS('http://www.w3.org/2000/svg','svg');e.id='guide-test';document.body.append(e);const p=new ScientificParetoPlot(e);p.set({key:'fixture',series:['weighted_sum','epsilon_constraint'].map(id=>({id,methodView:'union',label:id,points:[{objectives:[1,3]},{objectives:[2,2]},{objectives:[3,4]}]}))});const paths=[...e.querySelectorAll('[data-guide]')],ok=paths.length===2&&paths.every(q=>(q.getAttribute('d').match(/L/g)||[]).length===1)&&!e.querySelector('[data-guide=union]');p.toolbar.remove();p.tip.remove();e.remove();return ok})()")
  (OUT/'default-simplified.png').write_bytes(base64.b64decode(dev.call('Page.captureScreenshot',format='png')['data']))
  cases=[('20','B10','walking','B'),('50','B10','driving','epsilon_constraint'),('8','B10','driving','epsilon_constraint'),('20','B04','driving','weighted_sum'),('8','B10','driving','C'),('8','B04','driving','B')]
  for n,b,m,view in cases:
   key=f'N{n}-{b}-{m}-101';dev.evaluate("(()=>{for(const [id,v]of "+json.dumps([['size',n],['area',b],['mode',m],['seed','101'],['solution-view',view]])+")document.getElementById(id).value=v;document.getElementById('size').dispatchEvent(new Event('change'));return true})()")
   wait("window.PUBLICATION_SELECTIONS?.['"+key+"'] && (document.querySelector('#mapviewer')?.hidden || document.querySelector('#mapviewer')?.front?.key.startsWith('"+key+"/')) && document.querySelector('#pub-metrics')?.textContent.includes('HV normalizado') && document.querySelector('#pareto')?.dataset.publicationKey==='"+key+"' && document.querySelector('#pareto')?.dataset.publicationView==='"+('all' if view=='C' else view)+"'")
   check(key+' epsilon lines',"document.querySelectorAll('#pareto line[stroke-dasharray]').length===3")
   if n=='8' and b=='B10':check(key+' method guide present',"document.querySelectorAll('#pareto [data-front-guide]').length>0")
   if n!='50':check(key+' preserved map',"document.querySelector('#mapviewer').legs.length>0 && !document.querySelector('#mapviewer').geometryError")
   if n=='20' and b=='B10':
    check('B full archive preserved 203',"window.PUBLICATION_SELECTIONS['"+key+"'].fronts.B.length===203")
    check('B strict view contains 198',"document.querySelector('#pub-status').textContent.includes('198 alternativas')")
    check('two decimal axis labels',"[...document.querySelectorAll('#pareto text[x=\"82\"]')].every(t=>/^-?[0-9.]+,[0-9]{2}$/.test(t.textContent))")
    dev.evaluate("document.querySelector('#pareto [data-pub-point]')?.dispatchEvent(new MouseEvent('click',{bubbles:true}))")
    check('exact objectives remain available',"document.querySelector('#selected').textContent.includes('Valores exactos archivados')")
    dev.evaluate("document.querySelector('.publication-context').open=true;document.querySelector('#pub-dominated').click()")
    check('B dominated context remains selectable',"document.querySelectorAll('#pareto [data-pub-point]').length>=197")
    dev.evaluate("document.querySelector('#pub-dominated').click()")
   if n=='50':
    wait("document.querySelector('#plot-meta').textContent.includes('Sin solución admisible')")
    check('N50 empty stays zero',"window.PUBLICATION_SELECTIONS['"+key+"'].jobs.filter(j=>j.method==='epsilon_constraint').every(j=>j.front.length===0)")
    dev.evaluate("document.querySelector('.publication-context').open=true;document.querySelector('#pub-witness').click();document.querySelector('#pub-domain').click()")
    wait("document.querySelector('#pub-metrics').textContent.includes('HV del frente no dominado conocido')")
    check('external witness does not alter own HV',"document.querySelector('#pub-metrics').textContent.includes('0 físicos')")
   if n=='8':check('N8 targets attained',"window.PUBLICATION_SELECTIONS['"+key+"'].jobs.filter(j=>j.method==='epsilon_constraint').every(j=>j.front.length>0)")
   if n=='8' and b=='B10':
    dev.evaluate("document.querySelector('#pareto [data-pub-point]')?.dispatchEvent(new MouseEvent('click',{bubbles:true}))");check('own point geometry remains selectable',"document.querySelector('#selected').textContent.includes('Alternativa')")
   time.sleep(.4);dev.evaluate("document.querySelector('#pareto').scrollIntoView({block:'center'})")
   clip=dev.evaluate("(()=>{const b=document.querySelector('#pareto').getBoundingClientRect();return {x:0,y:Math.max(0,b.top+scrollY-100),width:1366,height:768,scale:1}})()");(OUT/(key+'-'+view+'.png')).write_bytes(base64.b64decode(dev.call('Page.captureScreenshot',format='png',captureBeyondViewport=True,clip=clip)['data']))
   if view=='B' and n=='8':check('singleton B remains a point with HV',"window.PUBLICATION_SELECTIONS['"+key+"'].fronts.B.length===1 && document.querySelector('#pub-metrics').textContent.includes('HV normalizado')")
  dev.evaluate("document.querySelector('#pub-zoom-in').click()")
  check('zoom preserves archived objectives',"document.querySelector('#pub-metrics').textContent.includes('HV normalizado')")
  dev.evaluate("document.querySelector('#pub-reset').click()")
  check('individual tours',"(()=>{const v=document.querySelector('#mapviewer'),s=v.q('[data-control=tour]');s.value='0';s.dispatchEvent(new Event('change'));return v.legs.length>0&&v.legs.every(l=>l.tour===1)})()")
  dev.evaluate("(()=>{const v=document.querySelector('#mapviewer');v.progress=1;v.play()})()")
  time.sleep(.3);check('repeated playback',"(()=>{const v=document.querySelector('#mapviewer');const ok=v.playing&&v.progress>0&&v.progress<1;v.pause();return ok})()")
  for width,height in [(1366,768),(1920,1080)]:
   dev.call('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=False);check('no overflow '+str(width),'document.documentElement.scrollWidth<=window.innerWidth+1')
  dev.call('Browser.setDownloadBehavior',behavior='allow',downloadPath=str(OUT.resolve()))
  dev.evaluate("document.querySelector('#pub-svg').click();document.querySelector('#pub-png').click()")
  deadline=time.monotonic()+15
  while time.monotonic()<deadline and (not list(OUT.glob('coste-H-*.svg')) or not list(OUT.glob('coste-H-*.png'))):time.sleep(.2)
  assert list(OUT.glob('coste-H-*.svg')) and list(OUT.glob('coste-H-*.png')),'figure exports'
  checks.append('SVG and high-resolution PNG downloaded')
  dev.call('Page.navigate',url=(SITE/'index.html').resolve().as_uri()+'#explorador')
  wait("document.querySelector('#pub-metrics')?.textContent.includes('HV normalizado')")
  checks.append('direct local file loading')
  check('no browser exceptions','window.__errors.length===0')
  (OUT/'VALIDATION.json').write_text(json.dumps(dict(passed=True,checks=checks,errors=dev.evaluate('window.__errors'),local_entry=str(SITE/'index.html')),indent=2),encoding='utf-8');print(json.dumps(dict(passed=True,checks=len(checks))))
 finally:
  if dev:dev.close()
  p.terminate();p.wait(timeout=15);server.shutdown()
if __name__=='__main__':main()
