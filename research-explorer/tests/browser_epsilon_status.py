"""Focused actual Chrome regression for the reported epsilon empty state and two controls."""
import base64,functools,http.server,json,os,subprocess,sys,threading,time
from pathlib import Path
SITE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(SITE))
from browser_check import connect

def main():
 out=SITE/'qa/epsilon-status';out.mkdir(exist_ok=True)
 profile=Path('E:/UPV/Proyectos/Vehicles/research-explorer-history')/('chrome-epsilon-'+str(time.time_ns()));profile.mkdir()
 class Handler(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a):pass
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(SITE.parent)));threading.Thread(target=server.serve_forever,daemon=True).start()
 chrome=os.environ.get('CHROME_EXECUTABLE',r'C:\Program Files\Google\Chrome\Application\chrome.exe');proc=subprocess.Popen([chrome,'--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));dev=None
 try:
  for attempt in range(10):
   try:dev=connect(profile);break
   except PermissionError:time.sleep(.2)
  if dev is None:raise RuntimeError('Chrome port not readable')
  dev.call('Page.enable');dev.call('Runtime.enable');dev.call('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
  dev.call('Page.addScriptToEvaluateOnNewDocument',source="window.__errors=[];addEventListener('error',e=>__errors.push(e.message||'Resource error'),true);addEventListener('unhandledrejection',e=>__errors.push(String(e.reason)));")
  def wait(js):
   until=time.monotonic()+60
   while time.monotonic()<until:
    if dev.evaluate(js):return
    time.sleep(.1)
   raise AssertionError('Timeout: '+js)
  dev.call('Page.navigate',url=f'http://127.0.0.1:{server.server_port}/research-explorer/')
  wait("document.querySelector('#mapviewer')?.front?.points?.length>0")
  checks=[]
  for size,expected in [('50',0),('8',5),('20',5)]:
   dev.evaluate("(()=>{for(const [id,v]of "+json.dumps([['size',size],['area','B10'],['mode','driving'],['seed','101'],['solution-view','epsilon_constraint']])+")document.getElementById(id).value=v;for(const m of ['B','C'])document.getElementById('show'+m).checked=true;document.getElementById('size').dispatchEvent(new Event('change'));return true})()")
   wait("document.querySelector('#mapviewer')?.front?.key.startsWith('N"+size+"-B10-driving-101/') && document.querySelector('#plot-meta').textContent.includes('"+str(expected)+" puntos')")
   actual=dev.evaluate("document.querySelectorAll('#pareto [data-point]').length");assert actual==expected,(size,actual)
   if expected==0:
    text=dev.evaluate("document.querySelector('#epsilon-empty-status').textContent");assert '0/3' in text and '38 apariciones (32 soluciones distintas)' in text,text
    assert dev.evaluate("!document.querySelector('#epsilon-empty-status').hidden && !document.querySelector('#pareto').textContent.includes('Sin datos disponibles')")
    dev.evaluate("document.querySelector('#pareto').scrollIntoView({behavior:'instant',block:'center'});true");time.sleep(.2)
    (out/'N50-B10-driving-101.png').write_bytes(base64.b64decode(dev.call('Page.captureScreenshot',format='png')['data']))
   else:
    assert dev.evaluate("document.querySelector('#epsilon-empty-status').hidden")
    dev.evaluate("document.querySelector('#pareto [data-point]').dispatchEvent(new MouseEvent('click'));true")
    assert dev.evaluate("document.querySelector('#mapviewer').legs.length>0 && !document.querySelector('#mapviewer').geometryError")
   checks.append(dict(case='N'+size+'-B10-driving-101',epsilon_points=actual,positive_geometry_checked=expected>0))
  errors=dev.evaluate('window.__errors');assert not errors,errors
  result=dict(checks=checks,errors=errors,experiments_executed=0);(out/'browser.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
 finally:
  if dev:
   try:dev.call('Browser.close')
   except Exception:pass
  try:proc.wait(timeout=10)
  except subprocess.TimeoutExpired:proc.terminate()
  server.shutdown();server.server_close()
if __name__=='__main__':main()
