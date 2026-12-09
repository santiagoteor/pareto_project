"""Local Chrome validation and measured UI performance; never evaluates science."""
import argparse,base64,functools,http.server,json,os,subprocess,sys,threading,time
from pathlib import Path
SITE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(SITE))
from browser_check import connect

def main():
 a=argparse.ArgumentParser();a.add_argument('--label',default='after');args=a.parse_args();out=SITE/'qa/consolidation';out.mkdir(parents=True,exist_ok=True)
 if args.label=='before' and (out/'before.json').exists():raise RuntimeError('Approved g baseline is immutable; restore the recorded archive to measure a new baseline')
 profile=Path('E:/UPV/Proyectos/Vehicles/research-explorer-history')/('chrome-'+str(time.time_ns()));profile.mkdir()
 class Handler(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a):pass
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(SITE.parent)))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 chrome=os.environ.get('CHROME_EXECUTABLE',r'C:\Program Files\Google\Chrome\Application\chrome.exe');proc=subprocess.Popen([chrome,'--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));dev=None;checks=[];measurements=[]
 try:
  for attempt in range(10):
   try:dev=connect(profile);break
   except PermissionError:time.sleep(.2)
  if dev is None:raise RuntimeError('Chrome startup port not readable')
  dev.call('Page.enable');dev.call('Runtime.enable');dev.call('Page.addScriptToEvaluateOnNewDocument',source="window.__siteErrors=[];addEventListener('error',e=>__siteErrors.push(e.message||('Resource error: '+(e.target?.src||e.target?.href||''))),true);addEventListener('unhandledrejection',e=>__siteErrors.push(String(e.reason)));const originalError=console.error;console.error=(...a)=>{__siteErrors.push(a.map(String).join(' '));originalError(...a)};")
  dev.call('Performance.enable');dev.call('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
  def wait(js,timeout=120):
   t=time.perf_counter()
   while time.perf_counter()-t<timeout:
    if dev.evaluate(js):return
    time.sleep(.1)
   raise AssertionError('Timeout: '+js+' status='+str(dev.evaluate("document.querySelector('#mapnote')?.textContent")))
  def check(name,js):
   if not dev.evaluate(js):raise AssertionError(name)
   checks.append(name)
  t=time.perf_counter();url=f'http://127.0.0.1:{server.server_port}/research-explorer/index.html';dev.call('Page.navigate',url=url)
  wait("document.querySelector('#mapviewer')?.front?.points?.length>0 && !document.querySelector('#mapviewer').hidden")
  check('error instrumentation active','Array.isArray(window.__siteErrors)')
  measurements.append(dict(operation='initial',milliseconds=(time.perf_counter()-t)*1000))
  cases=[('8','B04','walking','303'),('50','B08','cycling','101'),('20','B10','driving','101')]
  for n,b,m,s in cases:
   t=time.perf_counter();dev.evaluate("(()=>{for(const [id,v]of "+json.dumps([['size',n],['area',b],['mode',m],['seed',s]])+")document.getElementById(id).value=v;document.getElementById('size').dispatchEvent(new Event('change'));return true})()")
   key=f'N{n}-{b}-{m}-{s}';wait("document.querySelector('#mapviewer')?.front?.key.startsWith('"+key+"/') && !document.querySelector('#mapviewer').hidden")
   measurements.append(dict(operation='scenario',key=key,milliseconds=(time.perf_counter()-t)*1000))
   check('streets and boundary '+key,"document.querySelectorAll('#mapviewer .route-road').length>0 && document.querySelectorAll('#mapviewer .route-neighborhood-boundary').length>0")
   check('bounded routes '+key,"document.querySelector('#mapviewer').visible.size<=3")
  # Paired operations, same final scenario for before/after.
  for id,value in [('size','20'),('area','B10'),('mode','driving'),('seed','101')]:dev.evaluate(f"document.getElementById('{id}').value='{value}'")
  dev.evaluate("document.getElementById('size').dispatchEvent(new Event('change'))");wait("document.querySelector('#mapviewer')?.front?.key.startsWith('N20-B10-driving-101/')")
  t=time.perf_counter();dev.evaluate("document.getElementById('seed').value='202';document.getElementById('seed').dispatchEvent(new Event('change'))");wait("document.querySelector('#mapviewer')?.front?.key.startsWith('N20-B10-driving-202/')");measurements.append(dict(operation='seed',milliseconds=(time.perf_counter()-t)*1000))
  t=time.perf_counter();dev.evaluate("document.querySelector('#pareto [data-point]').dispatchEvent(new MouseEvent('click'))");measurements.append(dict(operation='point_selection',milliseconds=(time.perf_counter()-t)*1000))
  render=dev.evaluate("(()=>{const v=document.querySelector('#mapviewer'),t=performance.now();v.draw();return performance.now()-t})()");measurements.append(dict(operation='map_render',milliseconds=render))
  check('tour and geometry',"document.querySelector('#mapviewer').legs.length>0 && !document.querySelector('#mapviewer').geometryError")
  paired_metrics={m['name']:m['value'] for m in dev.call('Performance.getMetrics')['metrics']};paired_resources=dev.evaluate("performance.getEntriesByType('resource').map(e=>({name:e.name.split('/').pop(),transfer:e.transferSize,bytes:e.encodedBodySize}))")
  if args.label!='before':
   check('single-seed stepped reference',"document.querySelector('#pareto .pareto-boundary')!==null")
   check('representative map selection',"(()=>{const v=document.querySelector('#mapviewer'),choice=v.q('[data-control=front-choice]'),c=[...choice.options].find(o=>o.value.endsWith('/C'));if(!c)return false;choice.value=c.value;choice.dispatchEvent(new Event('change'));return v.mapPicks.length<=3 && new Set(v.mapPicks.map(p=>p.p.id)).size===v.mapPicks.length && v.visible.size<=3})()")
   check('individual tour selection',"(()=>{const v=document.querySelector('#mapviewer'),s=v.q('[data-control=tour]');s.value='0';s.dispatchEvent(new Event('change'));return v.legs.length>0&&v.legs.every(l=>l.tour===1)})()")
   dev.evaluate("(()=>{const v=document.querySelector('#mapviewer');v.progress=1;v.cursor();v.play();return true})()")
   time.sleep(.25)
   check('repeatable animation',"(()=>{const v=document.querySelector('#mapviewer'),ok=v.playing&&v.progress>0&&v.progress<1;v.pause();return ok})()")
   check('focused/full map',"(()=>{const v=document.querySelector('#mapviewer'),before=v.focusClients;v.q('#map-focus').click();const ok=v.focusClients!==before&&v.q('.route-road')&&v.q('.route-neighborhood-boundary');v.q('#map-focus').click();return !!ok})()")
   for n,b,m in [('8','B10','driving'),('20','B04','cycling'),('50','B08','walking'),('8','B08','cycling'),('20','B10','walking'),('50','B04','driving')]:
    dev.evaluate("(()=>{for(const [id,v]of "+json.dumps([['size',n],['area',b],['mode',m],['seed','101']])+")document.getElementById(id).value=v;document.getElementById('size').dispatchEvent(new Event('change'));return true})()")
    key=f'N{n}-{b}-{m}-101';wait("document.querySelector('#mapviewer')?.front?.key.startsWith('"+key+"/') && !document.querySelector('#mapviewer').hidden")
    check('geography '+key,"document.querySelectorAll('#mapviewer .route-road').length>0 && document.querySelectorAll('#mapviewer .route-neighborhood-boundary').length>0")
   for v in ['weighted_sum','epsilon_constraint','nd','abc']:
    dev.evaluate(f"document.getElementById('solution-view').value='{v}';document.getElementById('solution-view').dispatchEvent(new Event('change'))")
    check('method '+v,"document.querySelectorAll('#pareto [data-point]').length>0")
   dev.evaluate("document.getElementById('seed').value='all';document.getElementById('seed').dispatchEvent(new Event('change'))")
   wait("document.querySelector('#plot-meta').textContent.includes('Cinco semillas')")
   check('five-seed statistics',"document.querySelectorAll('#boxes circle').length>=8 && document.querySelectorAll('#budget-trend circle').length>=6")
   for p in ['datos','validacion','archivo','estudio','explorador']:
    dev.evaluate("location.hash='"+p+"'")
    wait(f"document.querySelector('[data-panel={p}]:not([hidden])')!==null")
    if p in ['datos','archivo']:wait("document.querySelector("+json.dumps('#shared-methodology iframe' if p=='datos' else '[data-panel=archivo] iframe')+")?.dataset.ready==='true'")
   check('navigation',"document.querySelectorAll('.app-navigation a[aria-current=page]').length===1")
  metrics={m['name']:m['value'] for m in dev.call('Performance.getMetrics')['metrics']};resources=dev.evaluate("performance.getEntriesByType('resource').map(e=>({name:e.name.split('/').pop(),transfer:e.transferSize,bytes:e.encodedBodySize}))")
  for w,h in [(1366,768),(1920,1080),(390,844)]:
   dev.call('Emulation.setDeviceMetricsOverride',width=w,height=h,deviceScaleFactor=1,mobile=w<500);check('width '+str(w),'document.documentElement.scrollWidth<=innerWidth+1');shot=dev.call('Page.captureScreenshot',format='png');(out/f'{args.label}-{w}.png').write_bytes(base64.b64decode(shot['data']))
  dev.call('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
  dev.evaluate("document.getElementById('mapviewer').scrollIntoView({behavior:'instant',block:'start'});true")
  time.sleep(.4)
  shot=dev.call('Page.captureScreenshot',format='png');(out/f'{args.label}-map.png').write_bytes(base64.b64decode(shot['data']))
  errors=dev.evaluate("[...(window.__siteErrors||[]),...Array.from(document.querySelectorAll('.source-workspace iframe')).flatMap(f=>JSON.parse(f.dataset.errors||'[]'))]");assert not errors,errors
  dev.call('HeapProfiler.collectGarbage');heap_after_gc={m['name']:m['value'] for m in dev.call('Performance.getMetrics')['metrics']}.get('JSHeapUsedSize')
  if args.label!='before':
   dev.call('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
   dev.call('Page.navigate',url=(SITE/'index.html').as_uri())
   wait("document.querySelector('#mapviewer')?.front?.points?.length>0 && !document.querySelector('#mapviewer').hidden")
   dev.evaluate("location.hash='datos/aprender'")
   wait("document.querySelector('#shared-methodology iframe')?.dataset.ready==='true'")
   check('file opening with integrated methodology',"JSON.parse(document.querySelector('#shared-methodology iframe').dataset.errors||'[]').length===0")
  result=dict(label=args.label,checks=checks,measurements=measurements,JSHeapUsedSize=metrics.get('JSHeapUsedSize'),DOMNodes=metrics.get('Nodes'),JSHeapAfterGC=heap_after_gc,paired_JSHeapUsedSize=paired_metrics.get('JSHeapUsedSize'),paired_DOMNodes=paired_metrics.get('Nodes'),paired_downloaded_bytes=sum(r['transfer'] for r in paired_resources),resources=resources,downloaded_bytes=sum(r['transfer'] for r in resources),errors=errors,conditions='Single local Chrome session; cold profile, warm OS filesystem; UI only, no scientific computations',url=url)
  (out/(args.label+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
 finally:
  if dev:dev.close()
  proc.terminate();proc.wait(timeout=20);server.shutdown();server.server_close()
if __name__=='__main__':main()
