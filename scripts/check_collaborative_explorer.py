from src.runtime.host_paths import chrome_executable
"""Focused offline route playback and series-control regression; no experiments."""
import json,sys,os,time,subprocess,base64
from pathlib import Path
from bootstrap import CODE
sys.path.insert(0,str(CODE/'research-explorer'))
from browser_check import connect

def main():
    root=CODE/'research-explorer';qa=root/'qa';profile=qa/('profile-collab-'+str(os.getpid()));screens=[]
    browser=chrome_executable()
    process=subprocess.Popen([browser,'--headless=new','--disable-background-networking','--disable-extensions','--disable-sync','--no-first-run','--disable-gpu','--user-data-dir='+str(profile),'--remote-debugging-port=0','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));c=None
    def wait(expression):
        for _ in range(300):
            try:
                if c.evaluate(expression):return
            except RuntimeError:pass
            time.sleep(.1)
        raise AssertionError('Page did not initialize: '+str(c.evaluate("document.querySelector('[role=alert]')?.textContent")))
    try:
        c=connect(profile)
        for width,height,dark in [(1366,768,False),(1366,768,True),(1920,1080,False),(390,844,False)]:
            c.call('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=False)
            c.call('Page.navigate',url=(root/'index.html').as_uri()+'?qa=1')
            wait("document.getElementById('qa-results')?.textContent")
            receipt=json.loads(c.evaluate("document.getElementById('qa-results').textContent"));assert receipt['passed'],receipt
            c.evaluate('document.body.classList.toggle("dark",'+str(dark).lower()+');redraw()')
            assert not c.evaluate('document.documentElement.scrollWidth>innerWidth+1'),'Main page overflow'
            assert c.evaluate("VEHICLES_ARCHIVE.fronts.length===370 && VEHICLES_ARCHIVE.paths && document.querySelectorAll('route-explorer .route-road').length>0")
            c.evaluate("window.viewer=document.querySelector('route-explorer');viewer.q('[data-action=restart]').click();viewer.q('[data-action=play]').click()")
            time.sleep(.35);assert c.evaluate('viewer.progress>0 && viewer.playing'),'Playback did not advance'
            c.evaluate("viewer.q('[data-action=pause]').click();window.paused=viewer.progress")
            time.sleep(.15);assert c.evaluate('viewer.progress===paused && !viewer.playing'),'Pause not stable'
            c.evaluate("viewer.q('[data-control=progress]').value='500';viewer.q('[data-control=progress]').dispatchEvent(new Event('input'))")
            assert c.evaluate('viewer.progress===.5'),'Progress control'
            c.evaluate("viewer.q('[data-control=speed]').value='4';viewer.q('[data-control=speed]').dispatchEvent(new Event('change'));viewer.q('[data-action=restart]').click()")
            assert c.evaluate('viewer.speed===4 && viewer.progress===0'),'Speed / restart'
            c.evaluate("viewer.q('[data-control=tour]').value='0';viewer.q('[data-control=tour]').dispatchEvent(new Event('change'))")
            assert c.evaluate('viewer.legs.every(l=>l.tour===1)'),'Tour selection'
            assert c.evaluate('VEHICLES_ARCHIVE.fronts.every(f=>f.representatives.length<=Math.min(3,f.counts.distinct_vectors))'),'Fabricated representative'
            c.evaluate("viewer.q('[data-control=scope]').value='development/exact';viewer.q('[data-control=size]').value='20';viewer.populate()")
            assert c.evaluate("!viewer.front && viewer.q('svg').textContent.includes('No hay')"),'Missing archive not explicit'
            c.evaluate("viewer.select('development|8|B08|cycling|40|42|dp');viewer.scrollIntoView({block:'start'});")
            c.evaluate("viewer.querySelectorAll('[data-visible]').forEach(x=>{x.checked=false;x.dispatchEvent(new Event('change'))})")
            assert c.evaluate("viewer.querySelectorAll('.route-line').length===0"),'Visibility controls'
            c.evaluate("viewer.choose(viewer.front.representatives[0].id);viewer.q('svg').scrollIntoView({block:'center'})")
            name=f'collab-{width}-{height}-'+('dark' if dark else 'light')+'.png'
            (qa/name).write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='png')['data']))
            screens.append(dict(width=width,height=height,dark=dark,original_smoke=True,play_pause_restart=True,progress_speed=True,tour_selection=True,independent_visibility=True,no_overflow=True,screenshot=name))
        c.call('Runtime.evaluate',expression="document.querySelector('route-explorer [data-action=fullscreen]').onclick()",userGesture=True,awaitPromise=True)
        native_fullscreen=c.evaluate('!!document.fullscreenElement')
        fullscreen=c.evaluate("!!document.fullscreenElement || document.querySelector('route-explorer .route-shell').classList.contains('route-expanded')")
        assert fullscreen,'Neither native fullscreen nor expanded-view fallback works'
        c.call('Runtime.evaluate',expression="document.querySelector('route-explorer [data-action=fullscreen]').onclick()",userGesture=True,awaitPromise=True)
        c.evaluate("viewer.select('development|8|B08|cycling|40|42|dp');window.extra=viewer.front.points.filter(p=>!viewer.front.representatives.some(r=>r.id===p.id)).slice(0,2);extra.forEach(p=>viewer.choose(p.id))")
        assert c.evaluate("[...viewer.visible].every(id=>[...viewer.querySelectorAll('[data-visible]')].some(c=>c.dataset.visible===id))"),'Selected extra routes lack visibility controls'
        c.evaluate("window.firstExtra=extra[0].id;window.toggle=[...viewer.querySelectorAll('[data-visible]')].find(x=>x.dataset.visible===firstExtra);toggle.checked=false;toggle.dispatchEvent(new Event('change'))")
        assert c.evaluate("[...viewer.querySelectorAll('[data-visible]')].some(x=>x.dataset.visible===firstExtra&&!x.checked)"),'Hidden selected alternative lost its control'
        c.call('Page.navigate',url=(root/'development/index.html').as_uri());wait('window.developmentReady===true')
        assert c.evaluate("document.querySelectorAll('#legend input').length>=2"),'Independent series controls missing'
        assert c.evaluate("[...document.querySelectorAll('#plot [data-group]')].every(e=>[...document.querySelectorAll('#plot [data-group=\"'+e.dataset.group+'\"]')].every(x=>x.getAttribute('cx')===e.getAttribute('cx')&&x.getAttribute('cy')===e.getAttribute('cy')))")
        c.evaluate("document.querySelector('#plot [data-pareto-point]').dispatchEvent(new Event('click'));document.querySelector('#detail button').click()")
        assert c.evaluate("document.getElementById('route-details').open && document.getElementById('development-routes').point"),'Plot-to-route selection'
        for _ in range(10):
            if not c.evaluate("document.querySelector('#legend input:checked')!==null"):break
            c.evaluate("document.querySelector('#legend input:checked').click()")
        assert c.evaluate("document.querySelectorAll('#plot [data-pareto-point]').length===0"),'Series cannot be hidden independently'
        assert not c.evaluate('document.documentElement.scrollWidth>innerWidth+1'),'Development overflow'
        result=dict(passed=True,screens=screens,fullscreen_verified=fullscreen,native_fullscreen=native_fullscreen,series_visibility=True,coincident_coordinates_unchanged=True,plot_to_physical_route=True,scientific_experiments=0)
    finally:
        if c:
            try:c.call('Browser.close')
            except (OSError,ConnectionError):pass
            c.close()
        try:process.wait(timeout=10)
        except subprocess.TimeoutExpired:process.terminate();process.wait(timeout=5)
    (qa/'COLLABORATION_UI.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
