"""Focused offline presentation/playback regression; no scientific execution."""
import sys,subprocess,os,time,json,base64,re
from pathlib import Path
from bootstrap import CODE
from src.runtime.host_paths import chrome_executable
sys.path.insert(0,str(CODE/'research-explorer'))
from browser_check import connect

def main():
 out=CODE/'outputs/development/combined-integration/approved-policy';out.mkdir(parents=True,exist_ok=True);profile=out/('chrome-'+str(os.getpid())+'-'+str(time.time_ns()));c=None
 proc=subprocess.Popen([chrome_executable(),'--headless=new','--disable-gpu','--no-first-run','--disable-background-networking','--user-data-dir='+str(profile),'--remote-debugging-port=0','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 try:
  for _ in range(20):
   try:c=connect(profile);break
   except PermissionError:time.sleep(.1)
  if c is None:raise RuntimeError('Browser readiness file remained locked')
  c.call('Page.navigate',url=(CODE/'research-explorer/index.html').as_uri())
  for _ in range(400):
   if c.evaluate('!!document.querySelector("route-explorer")?.point && typeof renderPlot==="function" && document.querySelector("#combined-progress").textContent.includes("Integración probada")'):break
   time.sleep(.05)
  assert c.evaluate('typeof renderPlot==="function"'), 'App did not load'
  assert c.evaluate('COMBINED_ARCHIVE.fronts.length===0&&VEHICLES_VIEW_ARCHIVE.fronts.length===VEHICLES_ARCHIVE.fronts.length')
  assert c.evaluate('document.querySelector("#indicador-combinado").textContent.includes("episodio")')
  c.evaluate("document.getElementById('plot-model').value='combined';document.getElementById('plot-model').dispatchEvent(new Event('change'))")
  assert c.evaluate('document.getElementById("real-plot").textContent.includes("no disponible")')
  c.evaluate("document.getElementById('plot-model').value='observed';document.getElementById('plot-model').dispatchEvent(new Event('change'))")
  for _ in range(2):
   c.evaluate("window.viewer=document.querySelector('route-explorer');viewer.q('[data-control=tour]').value='0';viewer.q('[data-control=tour]').dispatchEvent(new Event('change'));viewer.q('[data-action=restart]').click();viewer.q('[data-action=play]').click()")
   time.sleep(.2);assert c.evaluate('viewer.playing&&viewer.progress>0&&viewer.legs.length>0');c.evaluate('viewer.pause()')
  sizes=[]
  for width,height in [(1366,768),(1920,1080)]:
   c.call('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=False)
   assert not c.evaluate('document.documentElement.scrollWidth>innerWidth+1');sizes.append([width,height])
  c.evaluate("document.getElementById('indicador-combinado').scrollIntoView({block:'start',behavior:'instant'})");(out/'explorer.png').write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='png')['data']))
  before=subprocess.run(['git','show','HEAD:research-explorer/route-explorer.js'],capture_output=True,check=True).stdout.decode('utf-8');after=(CODE/'research-explorer/route-explorer.js').read_text(encoding='utf-8');core=lambda text:[line for line in text.splitlines() if re.match(r'^(prepare|playerState|cursor|play|pause)\(',line)]
  assert core(before)==core(after)
  result=dict(passed=True,sizes=sizes,combined_archived_cases=0,unavailable_combined_front_explicit=True,repeated_playback=True,tour_selection=True,manual_playback_core_unchanged=True,previous_archive_preserved=True)
  (out/'BROWSER.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
 finally:
  if c:c.close()
  proc.terminate();proc.wait(timeout=15)
if __name__=='__main__':main()
