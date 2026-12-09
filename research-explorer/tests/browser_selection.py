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

  check('separate strategy and method',"document.querySelector('#planning-strategy').value==='C' && document.querySelector('#search-method').value==='both'")
  def selected():return "document.querySelector('#map-solution').options.length>0"
  def change(strategy,method='both'):
   dev.evaluate("(()=>{document.querySelector('#planning-strategy').value="+json.dumps(strategy)+";document.querySelector('#search-method').value="+json.dumps(method)+";document.querySelector('#planning-strategy').dispatchEvent(new Event('change'))})()")
   expected=strategy if strategy!='C' else ('all' if method=='both' else method)
   wait("document.querySelector('#pareto').dataset.publicationView==="+json.dumps(expected))
  check('legacy map selectors hidden',"['.route-reps','.route-front-choice','[data-control=solution]'].every(s=>getComputedStyle(document.querySelector('#mapviewer').querySelector(s)).display==='none')")
  for strategy,method in [('A','both'),('B','both'),('C','weighted_sum'),('C','epsilon_constraint'),('C','both')]:
   change(strategy,method)
   check(strategy+method+' has own solutions',"!document.querySelector('#map-solution').disabled && !document.querySelector('#mapviewer').geometryError")
   check(strategy+method+' selector matches map',"document.querySelector('#map-solution').value.endsWith('|'+document.querySelector('#mapviewer').point.id)")
   check(strategy+method+' method provenance',"[...document.querySelector('#map-solution').options].every(o=>"+("o.textContent.includes(' · "+strategy+" · ')" if strategy!='C' else ("o.textContent.includes('weighted_sum')||o.textContent.includes('epsilon_constraint')" if method=='both' else "o.textContent.includes('"+method+"')"))+")")
   if strategy=='A':check('A singleton',"document.querySelector('#map-solution').options.length===1")
  check('remaining solutions selectable',"(()=>{const s=document.querySelector('#map-solution');s.selectedIndex=s.options.length-1;s.dispatchEvent(new Event('change'));return s.value.endsWith('|'+document.querySelector('#mapviewer').point.id)})()")
  dev.evaluate("document.querySelector('#pareto [data-pub-point]')?.dispatchEvent(new MouseEvent('click',{bubbles:true}))")
  check('plot click synchronizes selector',"document.querySelector('#map-solution').value.endsWith('|'+document.querySelector('#mapviewer').point.id)")
  for n,b,m in [('20','B10','walking'),('50','B10','driving')]:
   dev.evaluate("(()=>{for(const [id,v]of "+json.dumps([['size',n],['area',b],['mode',m],['seed','101']])+")document.getElementById(id).value=v;document.getElementById('size').dispatchEvent(new Event('change'))})()")
   key='N'+n+'-'+b+'-'+m+'-101';wait("document.querySelector('#pareto').dataset.publicationKey==="+json.dumps(key))
   for strategy,method in [('A','both'),('B','both'),('C','weighted_sum'),('C','epsilon_constraint')]:
    change(strategy,method)
    if n=='50' and method=='epsilon_constraint':
     check('empty epsilon disables own selector and map',"document.querySelector('#map-solution').disabled && document.querySelector('#mapviewer').hidden")
     dev.evaluate("document.querySelector('#pub-witness').click()")
     wait("document.querySelector('#pub-metrics').textContent.includes('HV normalizado')")
     check('external references never become own options',"document.querySelector('#map-solution').disabled")
     dev.evaluate("document.querySelector('#pub-witness').click()")
    else:check(n+strategy+method+' archived map available',"!document.querySelector('#map-solution').disabled && !document.querySelector('#mapviewer').hidden && !document.querySelector('#mapviewer').geometryError")
  change('B');v="document.querySelector('#mapviewer')"
  dev.evaluate(v+".play()");time.sleep(.4);check('playback advances',v+".progress>0");dev.evaluate(v+".pause();"+v+".progress=1;"+v+".play()");time.sleep(.3);check('repeat playback',v+".playing && "+v+".progress>0 && "+v+".progress<1");dev.evaluate(v+".pause()")
  check('individual tours retained',v+".querySelector('[data-control=tour]').options.length>1")
  for width,height in [(1366,768),(1920,1080)]:
   dev.call('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=False);check('no overflow '+str(width),'document.documentElement.scrollWidth<=window.innerWidth+1')
  (OUT/'selection.png').write_bytes(base64.b64decode(dev.call('Page.captureScreenshot',format='png')['data']))
  check('no browser exceptions','window.__errors.length===0')
  (OUT/'VALIDATION.json').write_text(json.dumps(dict(passed=True,checks=checks,errors=dev.evaluate('window.__errors')),indent=2),encoding='utf-8');print(json.dumps(dict(passed=True,checks=len(checks))))
 finally:
  if dev:dev.close()
  p.terminate();p.wait(timeout=15);server.shutdown()
if __name__=='__main__':main()
