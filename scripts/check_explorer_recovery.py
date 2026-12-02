"""Focused offline Explorer recovery check; reads archives and never runs experiments."""
import base64,json,os,re,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'research-explorer'))
from browser_check import connect

def main():
    out=ROOT/'outputs/development/explorer-recovery';out.mkdir(parents=True,exist_ok=True)
    profile=out/('profile-'+str(os.getpid()))
    chrome=os.environ.get('CHROME_EXECUTABLE','C:/Program Files/Google/Chrome/Application/chrome.exe')
    proc=subprocess.Popen([chrome,'--headless=new','--disable-gpu','--no-first-run','--disable-background-networking','--user-data-dir='+str(profile),'--remote-debugging-port=0','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    c=None
    try:
        c=connect(profile);c.call('Page.navigate',url=(ROOT/'research-explorer/index.html').as_uri())
        for _ in range(250):
            if c.evaluate('!!document.querySelector("route-explorer")?.point && typeof renderPlot==="function"'):break
            time.sleep(.08)
        assert c.evaluate('typeof ScientificParetoPlot==="function"'),'Shared renderer absent'
        assert c.evaluate("[...document.querySelectorAll('#nav a')].find(a=>a.hash==='#pareto').textContent==='Frentes de Pareto'")
        change="document.getElementById('plot-source').value='dp';document.getElementById('plot-size').value='8';document.getElementById('plot-area').value='B08';document.getElementById('plot-mode').value='cycling';document.getElementById('plot-model').value='observed';document.getElementById('plot-period').value='2024-2025';renderPlot()"
        c.evaluate(change)
        assert c.evaluate('currentFront?.kind==="method_comparison"')
        assert c.evaluate('currentPlotSeries.some(s=>s.id==="exact")'),'Comparable exact reference missing'
        axes=[];views={}
        for view in ['weighted','epsilon','both','union']:
            c.evaluate("document.getElementById('plot-method-view').value='"+view+"';renderPlot()")
            axes.append(c.evaluate('mainChart.base'))
            views[view]=c.evaluate('({groups:mainChart.groups.length,witnesses:mainChart.groups.reduce((n,g)=>n+g.members.length,0)})')
        assert all(a==axes[0] for a in axes),'Axis ranges changed between views'
        assert c.evaluate('mainChart.groups.some(g=>g.members.length>1)'),'Coincident witnesses lost'
        base=c.evaluate('mainChart.bounds');c.evaluate('mainChart.toolbar.querySelector("[data-p=in]").click()');assert c.evaluate('mainChart.bounds')!=base
        c.evaluate('mainChart.toolbar.querySelector("[data-p=reset]").click()');assert c.evaluate('mainChart.bounds')==base
        assert c.evaluate('mainChart.svgBlob().size>1000')
        png=c.call('Runtime.evaluate',expression='mainChart.pngBlob().then(b=>({size:b.size,type:b.type}))',awaitPromise=True,returnByValue=True)
        assert png['result']['value']['size']>1000 and png['result']['value']['type']=='image/png'
        assert c.evaluate('!!document.querySelector("#method-witness select")')
        c.evaluate("document.querySelector('#method-witness select').value='1';document.querySelector('#method-witness select').dispatchEvent(new Event('change'));document.getElementById('open-selected-route').click()")
        assert c.evaluate("!!document.querySelector('route-explorer').point?.tours?.length")
        for _ in range(2):
            c.evaluate("window.viewer=document.querySelector('route-explorer');viewer.q('[data-control=tour]').value='0';viewer.q('[data-control=tour]').dispatchEvent(new Event('change'));viewer.q('[data-action=restart]').click();viewer.q('[data-action=play]').click()")
            time.sleep(.2);assert c.evaluate('viewer.playing&&viewer.progress>0&&viewer.legs.length>0');c.evaluate('viewer.pause()')
        c.evaluate("document.getElementById('plot-source').value='combined';renderPlot()")
        assert c.evaluate('COMBINED_ARCHIVE.fronts.length===0&&currentFront==null&&document.getElementById("point-panel").textContent.includes("combinados")'),str(c.evaluate('({source:document.getElementById("plot-source").value,front:currentFront?.kind,panel:document.getElementById("point-panel").textContent})'))
        c.evaluate(change)
        sizes=[]
        for w,h in [(1366,768),(1920,1080)]:
            c.call('Emulation.setDeviceMetricsOverride',width=w,height=h,deviceScaleFactor=1,mobile=False)
            assert not c.evaluate('document.documentElement.scrollWidth>innerWidth+1');sizes.append([w,h])
        c.evaluate("document.getElementById('pareto').scrollIntoView({block:'start',behavior:'instant'})")
        (out/'pareto.png').write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='png')['data']))
        before=subprocess.check_output(['git','show','origin/main:research-explorer/route-explorer.js'],cwd=ROOT).decode('utf-8')
        after=(ROOT/'research-explorer/route-explorer.js').read_text(encoding='utf-8')
        core=lambda s:[l for l in s.splitlines() if re.match(r'^(prepare|playerState|cursor|play|pause)\(',l)]
        assert core(before)==core(after),'Manual player core changed'
        result=dict(passed=True,views=views,fixed_axes=True,exact_reference=True,coincident_witnesses=True,svg_png=True,zoom_reset=True,individual_tour=True,repeated_playback=True,manual_player_core_unchanged=True,combined_archive_separate=True,sizes=sizes,experiments_run=0)
        (out/'BROWSER.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
    finally:
        if c:c.close()
        proc.terminate();proc.wait(timeout=15)
if __name__=='__main__':main()
