from src.runtime.host_paths import chrome_executable
"""One focused offline milestone check; no scientific recomputation."""
import base64,json,os,subprocess,sys,time
from pathlib import Path
from bootstrap import CODE
sys.path.insert(0,str(CODE/'research-explorer'))
from browser_check import connect

def main():
    out=CODE/'outputs/development/parallel-20261201/ui';out.mkdir(parents=True,exist_ok=True)
    profile=out/('chrome-'+str(os.getpid()));c=None
    process=subprocess.Popen([chrome_executable(),'--headless=new','--disable-background-networking','--disable-extensions','--disable-sync','--no-first-run','--disable-gpu','--user-data-dir='+str(profile),'--remote-debugging-port=0','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:
        c=connect(profile);c.call('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
        c.call('Page.navigate',url=(CODE/'research-explorer/index.html').as_uri())
        for _ in range(300):
            if c.evaluate('!!document.querySelector("route-explorer")?.point && typeof VehiclesHReport==="function"'):break
            time.sleep(.1)
        else:raise AssertionError('Route viewer not ready')
        assert c.evaluate("document.querySelector('#integracion-paralela').textContent.includes('1.534')")
        assert c.evaluate("VEHICLES_ARCHIVE.documents['parallel-work'].includes('159.84')")
        assert c.evaluate("VehiclesHReport({objectives:[12,1],distance_m:1000},{objectives:[10,0]}).hRelative===null")
        c.evaluate("window.viewer=document.querySelector('route-explorer');viewer.q('[data-action=play]').click()")
        time.sleep(.2);assert c.evaluate('viewer.playing && viewer.progress>0')
        c.evaluate("viewer.q('[data-action=pause]').click();window.fixedProgress=viewer.progress")
        time.sleep(.1);assert c.evaluate('viewer.progress===fixedProgress')
        c.evaluate("viewer.q('[data-control=progress]').value='500';viewer.q('[data-control=progress]').dispatchEvent(new Event('input'))")
        assert c.evaluate("viewer.progress===.5 && viewer.q('#map-summary').textContent.includes('referencia 100')")
        c.evaluate("viewer.q('svg').scrollIntoView({block:'center'})")
        for dark in [False,True]:
            c.evaluate('document.body.classList.toggle("dark",'+str(dark).lower()+')')
            assert not c.evaluate('document.documentElement.scrollWidth>innerWidth+1')
            (out/('dark.png' if dark else 'light.png')).write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='png')['data']))
        result=dict(passed=True,viewport=[1366,768],themes=['light','dark'],new_document=True,ratios_zero_safe=True,play_pause_seek=True,no_overflow=True,scientific_experiments=0)
        (out/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
    finally:
        if c:c.close()
        process.terminate();process.wait(timeout=15)
if __name__=='__main__':main()
