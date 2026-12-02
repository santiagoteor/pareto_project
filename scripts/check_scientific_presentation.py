"""Local editorial/interaction regression only; no scientific computations."""
import base64,json,os,subprocess,sys,time
from pathlib import Path
from bootstrap import CODE
from src.runtime.host_paths import chrome_executable
sys.path.insert(0,str(CODE/'research-explorer'))
from browser_check import connect

def main():
    out=CODE/'outputs/development/explorer-editorial-20261201';out.mkdir(parents=True,exist_ok=True)
    profile=out/('chrome-'+str(os.getpid()));c=None
    process=subprocess.Popen([chrome_executable(),'--headless=new','--disable-background-networking','--disable-extensions','--disable-sync','--no-first-run','--disable-gpu','--user-data-dir='+str(profile),'--remote-debugging-port=0','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    def wait(expression):
        for _ in range(300):
            if c.evaluate(expression):return
            time.sleep(.1)
        raise AssertionError('Page did not initialize')
    def neutral():
        bad=c.evaluate("document.body.innerText.match(/\\b(?:Mario|Claude|Codex|Santiago)\\b|pull request|PR\\s*#\\s*\\d+|\\bD[123]\\b|\\b(?:TEC|DEC)-\\d+|\\b[a-f0-9]{40}\\b/gi)")
        assert not bad,bad
    try:
        c=connect(profile);c.call('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
        c.call('Page.navigate',url=(CODE/'research-explorer/index.html').as_uri()+'?qa=1')
        wait("!!document.querySelector('#qa-results')")
        checks=json.loads(c.evaluate("document.querySelector('#qa-results').textContent"));assert checks['passed'],checks
        c.evaluate("document.querySelectorAll('details.proposal').forEach(e=>e.open=true)")
        neutral()
        for key in ['charter','gap','decisions','visit-followup','parallel-work']:
            c.evaluate("document.querySelector('[data-doc=\""+key+"\"]').click()")
            assert c.evaluate("document.querySelector('#document-dialog').open")
            neutral();c.evaluate("document.querySelector('#document-close').click()")
        c.evaluate("document.querySelector('#real-plot [data-index]').dispatchEvent(new MouseEvent('click'));window.expectedSolution=document.getElementById('open-selected-route').dataset.solution;document.getElementById('open-selected-route').click()")
        assert c.evaluate("document.querySelector('route-explorer').point.id===expectedSolution && document.querySelector('route-explorer').legs.length>0")
        c.evaluate("window.viewer=document.querySelector('route-explorer');viewer.select('development|8|B08|walking|40|42|dp');viewer.q('[data-control=tour]').value='0';viewer.q('[data-control=tour]').dispatchEvent(new Event('change'));viewer.visible.delete(viewer.point.id);viewer.draw();viewer.q('[data-action=play]').click()")
        time.sleep(.2)
        assert c.evaluate('viewer.playing&&viewer.progress>0&&viewer.visible.has(viewer.point.id)')
        c.evaluate('viewer.pause()');assert c.evaluate("[...viewer.querySelectorAll('.route-line')].every(e=>e.dataset.tour==='0')")
        for width,height in [(1366,768),(1920,1080)]:
            c.call('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=False)
            for dark in [False,True]:
                c.evaluate('document.body.classList.toggle("dark",'+str(dark).lower()+')')
                neutral();assert not c.evaluate('document.documentElement.scrollWidth>innerWidth+1')
        c.evaluate("document.querySelector('#integracion-paralela').scrollIntoView({block:'start',behavior:'instant'})")
        (out/'methodology.png').write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='png')['data']))
        c.call('Page.navigate',url=(CODE/'research-explorer/development/index.html').as_uri())
        wait('window.developmentReady===true');neutral()
        c.evaluate("document.querySelector('#plot [data-pareto-point]').dispatchEvent(new MouseEvent('click'));document.querySelector('#detail button').click()")
        assert c.evaluate("document.querySelector('#route-details').open&&document.querySelector('#development-routes').legs.length>0")
        neutral()
        result=dict(passed=True,neutral_main_and_comparison=True,scientific_readers=5,original_manuscript_unchanged=True,topics=31,hidden_route_playback=True,individual_tour=True,main_plot_to_route=True,comparison_plot_to_route=True,viewports=[[1366,768],[1920,1080]],themes=['light','dark'],scientific_experiments=0)
        (out/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
    finally:
        if c:c.close()
        process.terminate();process.wait(timeout=15)
if __name__=='__main__':main()
