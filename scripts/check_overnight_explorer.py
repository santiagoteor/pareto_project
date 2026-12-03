"""Focused offline QA of current pilots, archive and existing route player."""
import sys,os,time,json,subprocess,base64
from pathlib import Path
from bootstrap import PROJECT,CODE,activate
activate();sys.path.insert(0,str(CODE/'research-explorer'))
from browser_check import connect
from src.runtime.host_paths import chrome_executable
root=CODE/'research-explorer';qa=PROJECT/'outputs/overnight-20261202/website-qa';qa.mkdir(parents=True,exist_ok=True);profile=qa/('profile-'+str(os.getpid()));downloads=qa/'downloads';downloads.mkdir(exist_ok=True)
p=subprocess.Popen([chrome_executable(),'--headless=new','--disable-background-networking','--disable-extensions','--disable-sync','--no-first-run','--disable-gpu','--user-data-dir='+str(profile),'--remote-debugging-port=0','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));c=None;checks=[]
def wait(expr):
 for _ in range(300):
  try:
   if c.evaluate(expr):return
  except RuntimeError:pass
  time.sleep(.1)
 raise AssertionError('Initialization failed: '+str(c.evaluate('window.__qaErrors')))
try:
 c=connect(profile);c.call('Page.enable');c.call('Runtime.enable');c.call('Page.addScriptToEvaluateOnNewDocument',source="window.__qaErrors=[];addEventListener('error',e=>__qaErrors.push(String(e.message)));addEventListener('unhandledrejection',e=>__qaErrors.push(String(e.reason)));")
 c.call('Browser.setDownloadBehavior',behavior='allow',downloadPath=str(downloads))
 for width,height in [(1366,768),(390,844)]:
  c.call('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=width<500);c.call('Page.navigate',url=(root/'index.html').as_uri()+'?qa=1');wait("typeof currentFront!=='undefined'&&currentFront?.points.length>0&&document.querySelector('#main-route-viewer')?.point")
  assert not c.evaluate('document.documentElement.scrollWidth>innerWidth+1'),'horizontal overflow'
  assert not c.evaluate('document.querySelector("#plot-source")'),'obsolete dataset selector'
  c.evaluate("document.querySelector('#plot-area').value='B04';document.querySelector('#plot-mode').value='walking';renderPlot()")
  assert c.evaluate("currentFront.kind==='combined/exact'&&currentFront.points.length>0"),'new reference not selected'
  c.evaluate("document.querySelector('#compare-methods').checked=true;renderPlot()")
  assert c.evaluate("mainChart.config.series.some(s=>s.id==='weighted_sum')&&mainChart.config.series.some(s=>s.id==='epsilon_constraint')"),'missing method provenance'
  c.evaluate("window.viewer=document.querySelector('#main-route-viewer');viewer.q('[data-action=restart]').click();viewer.q('[data-action=play]').click()")
  time.sleep(.4);assert c.evaluate('viewer.progress>0&&viewer.playing'),'playback'
  c.evaluate("viewer.q('[data-action=pause]').click();viewer.q('[data-action=restart]').click();viewer.q('[data-action=play]').click()")
  time.sleep(.3);assert c.evaluate('viewer.progress>0'),'repeated playback';c.evaluate("viewer.pause();viewer.q('[data-control=tour]').value='0';viewer.q('[data-control=tour]').dispatchEvent(new Event('change'))")
  assert c.evaluate('viewer.legs.every(l=>l.tour===1)'),'individual tour'
  c.evaluate("document.querySelector('#budget').value=document.querySelector('#budget').max;updateBudget()")
  c.call('Runtime.evaluate',expression="document.querySelector('#download-front').click()",userGesture=True);
  for _ in range(50):
   if list(downloads.glob('*.csv')):break
   time.sleep(.1)
  assert list(downloads.glob('*.csv')),'CSV download'
  c.evaluate("document.querySelector('#plot-size').value='50';renderPlot()")
  assert c.evaluate("!currentFront&&document.querySelector('#main-route-viewer').hidden&&document.querySelector('#download-front').disabled"),'missing-state fallback'
  c.evaluate("document.querySelector('#plot-size').value='8';renderPlot();document.documentElement.style.scrollBehavior='auto';document.querySelector('#pareto').scrollIntoView({block:'start',behavior:'instant'})")
  assert not c.evaluate('(window.__qaErrors||[]).length'),c.evaluate('window.__qaErrors')
  time.sleep(.2)
  (qa/f'main-{width}.png').write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='png')['data']));checks.append(dict(width=width,height=height,passed=True,errors=c.evaluate('window.__qaErrors')))
 if c.evaluate("window.COMBINED_ARCHIVE.current_cases['20|B08|walking']?.complete"):
  c.evaluate("document.querySelector('#plot-size').value='20';document.querySelector('#plot-area').value='B08';document.querySelector('#plot-mode').value='walking';renderPlot()")
  wait("currentFront?.size===20&&document.querySelector('#main-route-viewer')?.point")
  assert c.evaluate("currentFront.kind==='combined/dp/union'&&!caseFront('combined/exact')"),'N20 must not claim exact reference'
  assert c.evaluate("window.COMBINED_ARCHIVE.instances[currentFront.instance_key].packages===150"),'N20 demand'
  assert c.evaluate("mainChart.config.series.some(s=>s.id==='weighted_sum')&&mainChart.config.series.some(s=>s.id==='epsilon_constraint')"),'N20 method provenance'
  c.evaluate("window.viewer=document.querySelector('#main-route-viewer');viewer.q('[data-action=restart]').click();viewer.q('[data-action=play]').click()")
  time.sleep(.3);assert c.evaluate('viewer.progress>0'),'N20 actual route playback';c.evaluate('viewer.pause()')
  assert not c.evaluate('(window.__qaErrors||[]).length'),c.evaluate('window.__qaErrors');checks.append(dict(N20_B08_walking=True,actual_routes=True,exact_not_claimed=True,passed=True))
 c.call('Page.navigate',url=(root/'archivo-experimental.html').as_uri()+'?qa=1');wait("document.querySelector('route-explorer')?.point")
 assert c.evaluate("!!document.querySelector('#plot-source')"),'historical archive filters'
 assert not c.evaluate('(window.__qaErrors||[]).length'),c.evaluate('window.__qaErrors');checks.append(dict(archive=True,passed=True))
 (qa/'VALIDATION.json').write_text(json.dumps(dict(passed=True,checks=checks,new_experiments=0),indent=2));print(json.dumps(checks))
except Exception as error:
 if c:
  (qa/'FAILURE.json').write_text(json.dumps(dict(error=repr(error),errors=c.evaluate('window.__qaErrors'),state=c.evaluate("({front:currentFront?.key,disabled:document.querySelector('#download-front')?.disabled,onclick:String(document.querySelector('#download-front')?.onclick)})")),indent=2),encoding='utf-8')
  (qa/'failure.png').write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='png')['data']))
 raise
finally:
 if c:c.close()
 p.terminate();p.wait(timeout=15)
