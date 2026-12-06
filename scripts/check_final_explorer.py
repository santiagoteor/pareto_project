"""Focused actual Chrome check of definitive archive, maps and playback."""
import base64,functools,http.server,json,os,subprocess,sys,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'research-explorer'))
from browser_check import connect
OUT=ROOT/'docs/scientific-final/browser';OUT.mkdir(exist_ok=True)
chrome=os.environ.get('CHROME_EXECUTABLE',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
profile=Path('E:/UPV/Proyectos/Vehicles/pareto-consolidation-validation')/('chrome-final-'+str(time.time_ns()));profile.mkdir()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
process=subprocess.Popen([chrome,'--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+str(profile),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
checks=[];dev=None
try:
 dev=connect(profile);url='http://127.0.0.1:'+str(server.server_port)+'/research-explorer/final.html';dev.call('Page.navigate',url=url)
 for _ in range(180):
  time.sleep(1)
  if dev.evaluate("document.querySelector('#status')?.textContent?.includes('resultados definitivos archivados')"):break
 else:raise RuntimeError('Page did not initialize: '+str(dev.evaluate("document.querySelector('#status')?.textContent")))
 def check(name,expression):
  value=dev.evaluate(expression)
  if not value:raise AssertionError((name,value))
  checks.append(dict(name=name,passed=True))
 check('complete index',"FINAL_INDEX.cases.length===135 && FINAL_INDEX.domains.length===27")
 check('real route geometry',"document.querySelector('route-explorer').legs.length>0 && !document.querySelector('route-explorer').geometryError")
 for view in ('weighted','epsilon','both','union','official'):
  check('view '+view,"(()=>{const s=document.querySelector('#view');s.value='"+view+"';s.dispatchEvent(new Event('change'));return document.querySelectorAll('[data-pareto-point]').length>0})()")
 check('same view axes',"(()=>{const svg=document.querySelector('#final-plot'),b=svg.paretoPlot.bounds.join();for(const v of ['weighted','epsilon','both','union']){const s=document.querySelector('#view');s.value=v;s.dispatchEvent(new Event('change'));if(svg.paretoPlot.bounds.join()!==b)return false}return true})()")
 check('point selects real witness',"(()=>{document.querySelector('[data-pareto-point]').dispatchEvent(new MouseEvent('click'));const v=document.querySelector('route-explorer');return v.point && v.legs.length>0 && document.querySelector('#witness').options.length>0})()")
 check('individual tour',"(()=>{const v=document.querySelector('route-explorer'),s=v.q('[data-control=tour]');s.value='0';s.dispatchEvent(new Event('change'));return v.legs.every(l=>l.tour===1)&&v.legs.length>0})()")
 dev.evaluate("(()=>{const v=document.querySelector('route-explorer');v.progress=1;v.cursor();v.play();return true})()")
 time.sleep(.3);check('repeated playback resets',"(()=>{const v=document.querySelector('route-explorer'),ok=v.playing&&v.progress>0&&v.progress<1;v.pause();return ok})()")
 check('SVG export',"document.querySelector('#final-plot').paretoPlot.svgBlob().size>1000")
 png=dev.call('Runtime.evaluate',expression="document.querySelector('#final-plot').paretoPlot.pngBlob().then(b=>b.size)",awaitPromise=True,returnByValue=True)
 if png.get('exceptionDetails') or png.get('result',{}).get('value',0)<1000:raise AssertionError('PNG export failed')
 checks.append(dict(name='PNG export',passed=True))
 for width,height in ((1366,768),(1920,1080),(390,844)):
  dev.call('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=width<500)
  check('no page overflow '+str(width),'document.documentElement.scrollWidth <= innerWidth+1')
  shot=dev.call('Page.captureScreenshot',format='png');(OUT/(str(width)+'.png')).write_bytes(base64.b64decode(shot['data']))
 # Actual archived empty-epsilon case: no stale route may remain visible.
 dev.call('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
 dev.evaluate("(()=>{for(const [id,value] of [['size','20'],['area','B04'],['mode','driving'],['seed','101'],['strategy','C'],['view','epsilon']])document.querySelector('#'+id).value=value;document.querySelector('#size').dispatchEvent(new Event('change'));return true})()")
 for _ in range(90):
  time.sleep(1)
  if dev.evaluate("document.querySelector('#status').textContent.includes('N20-B04-driving') && document.querySelector('#status').textContent.includes('No hay soluciones admisibles')"):break
 check('empty epsilon hides stale geometry',"document.querySelector('route-explorer').hidden && document.querySelector('#route-empty').textContent.length>0")
 check('budget selection synchronizes view and route',"(()=>{document.querySelector('#budget-C').click();const v=document.querySelector('route-explorer');return !v.hidden && v.legs.length>0 && document.querySelector('#strategy').value==='C'&&document.querySelector('#view').value==='official'})()")
 dev.evaluate("document.querySelector('#final-plot').scrollIntoView();true")
 shot=dev.call('Page.captureScreenshot',format='png');(OUT/'pareto-map.png').write_bytes(base64.b64decode(shot['data']))
 (OUT/'VALIDATION.json').write_text(json.dumps(dict(url_tested=url,checks=checks,physical_routes='archived geometries only',campaigns_launched=0),indent=2),encoding='utf-8');print(json.dumps(checks))
finally:
 if dev:dev.close()
 process.terminate();process.wait(timeout=20);server.shutdown();server.server_close()
