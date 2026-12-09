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


  check('single solution selector',"document.querySelectorAll('#map-solution').length===1")
  dev.evaluate("document.querySelector('#planning-strategy').value='A';document.querySelector('#planning-strategy').dispatchEvent(new Event('change'))")
  wait("document.querySelector('#pareto').dataset.publicationView==='A'")
  check('A method explicitly inapplicable',"document.querySelector('#search-method').disabled && document.querySelector('#search-method').value==='not_applicable'")
  check('epsilon job hidden outside epsilon',"getComputedStyle(document.querySelector('#pub-job').closest('label')).display==='none'")
  dev.evaluate("(()=>{for(const [id,v]of [['size','20'],['area','B10'],['mode','walking'],['seed','101']])document.getElementById(id).value=v;document.getElementById('size').dispatchEvent(new Event('change'))})()")
  wait("document.querySelector('#pareto').dataset.publicationKey==='N20-B10-walking-101'")
  dev.evaluate("document.querySelector('#planning-strategy').value='B';document.querySelector('#planning-strategy').dispatchEvent(new Event('change'))")
  wait("document.querySelector('#pareto').dataset.publicationView==='B'")
  dev.evaluate("document.querySelector('#pub-dominated').click()")
  wait("[...document.querySelectorAll('#pareto [data-pub-point]')].some(g=>g.textContent.includes('Dominada certificada'))")
  dev.evaluate("[...document.querySelectorAll('#pareto [data-pub-point]')].find(g=>g.textContent.includes('Dominada certificada')).dispatchEvent(new MouseEvent('click',{bubbles:true}))")
  check('context point synchronized with unique selector',"document.querySelector('#map-solution').value.endsWith('|'+document.querySelector('#mapviewer').point.id)")
  check('no extra coincident selector',"!document.querySelector('#selected select')")
  check('map route remains valid',"document.querySelector('#mapviewer').legs.length>0 && !document.querySelector('#mapviewer').geometryError")
  dev.evaluate("document.querySelector('#solution-picker-label').scrollIntoView()")
  clip=dev.evaluate("(()=>{const r=document.querySelector('#solution-picker-label').getBoundingClientRect();return {x:0,y:Math.max(0,r.top+scrollY-40),width:1366,height:768,scale:1}})()");(OUT/'map-selection.png').write_bytes(base64.b64decode(dev.call('Page.captureScreenshot',format='png',captureBeyondViewport=True,clip=clip)['data']))
  dev.evaluate("document.querySelector('#seed').value='all';document.querySelector('#seed').dispatchEvent(new Event('change'))")
  wait("document.querySelector('#map-solution').disabled")
  check('aggregate seeds never select one seed implicitly',"document.querySelector('#map-solution').textContent.includes('Selecciona una semilla') && document.querySelector('#mapviewer').hidden")
  check('no browser exceptions','window.__errors.length===0')
  (OUT/'FINAL_CHECK.json').write_text(json.dumps(dict(passed=True,checks=checks),indent=2));print(json.dumps(dict(passed=True,checks=len(checks))))
 finally:
  if dev:dev.close()
  p.terminate();p.wait(timeout=15);server.shutdown()
if __name__=='__main__':main()
