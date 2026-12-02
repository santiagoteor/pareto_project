"""Focused actual-browser plotting tests. All routing/statistical data read-only."""
import base64,json,os,subprocess,sys,time
from pathlib import Path
from bootstrap import CODE
from src.runtime.host_paths import chrome_executable
sys.path.insert(0,str(CODE/'research-explorer'))
from browser_check import connect

def main():
    out=CODE/'outputs/development/explorer-method-plots-20261201';out.mkdir(parents=True,exist_ok=True)
    profile=out/('chrome-'+str(os.getpid()));c=None
    process=subprocess.Popen([chrome_executable(),'--headless=new','--disable-background-networking','--disable-extensions','--disable-sync','--no-first-run','--disable-gpu','--user-data-dir='+str(profile),'--remote-debugging-port=0','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    def wait(expression):
        for _ in range(500):
            try:
                if c.evaluate(expression):return
            except RuntimeError:pass
            time.sleep(.1)
        raise AssertionError('Page did not initialize: '+str(c.evaluate("document.querySelector('[role=alert]')?.textContent")))
    try:
        c=connect(profile);c.call('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
        c.call('Page.navigate',url=(CODE/'research-explorer/index.html').as_uri()+'?qa=1')
        wait("!!document.querySelector('#qa-results')")
        initial=json.loads(c.evaluate("document.querySelector('#qa-results').textContent"));assert initial['passed'],initial
        assert c.evaluate("document.getElementById('plot-method-view').disabled && document.getElementById('plot-caption').textContent.includes('No se conserva atribución')")
        # Pure reporting fixture, not a scientific experiment.
        math=c.evaluate('''(()=>{const p=(id,x,y)=>({id,objectives:[x,y]}),points=[p('a',1,5),p('b',5,1),p('c',3,3),p('d',4,4),p('tie',1,5)],r=ParetoMath.methods({points,groups:{weighted_sum:['a','b','d','tie'],epsilon_constraint:['a','c']}});if(r.counts.weighted!==3||r.counts.epsilon!==2||r.counts.shared!==1||r.counts.union!==3)throw Error('Incorrect independent/union fronts');return r.counts;})()''')
        c.evaluate("document.getElementById('plot-source').value='dp';document.getElementById('plot-source').dispatchEvent(new Event('change'));document.getElementById('plot-config').value='development|8|B08|cycling|40|42|dp';document.getElementById('plot-config').dispatchEvent(new Event('change'));window.chart=document.getElementById('real-plot').paretoPlot;true")
        assert c.evaluate("!document.getElementById('plot-method-view').disabled")
        views=c.evaluate('''(()=>{const result={},base=JSON.stringify(chart.bounds);for(const view of ['epsilon','weighted','both','union']){const e=document.getElementById('plot-method-view');e.value=view;e.dispatchEvent(new Event('change'));if(JSON.stringify(chart.bounds)!==base)throw Error('Axes changed between views');const gs=[...document.querySelectorAll('#real-plot [data-pareto-point]')];if(gs.length!==chart.groups.length||gs.some(g=>g.querySelectorAll('circle,rect,path').length!==1))throw Error('Coincident vectors duplicated');result[view]={markers:gs.length,witnesses:chart.groups.reduce((n,g)=>n+g.members.length,0)};}return result;})()''')
        c.evaluate("document.getElementById('plot-method-view').value='both';document.getElementById('plot-method-view').dispatchEvent(new Event('change'));window.baseBounds=[...chart.bounds];chart.toolbar.querySelector('[data-p=in]').click()")
        assert c.evaluate('chart.bounds[1]-chart.bounds[0]<(baseBounds[1]-baseBounds[0])')
        c.evaluate("chart.toolbar.querySelector('[data-p=reset]').click()")
        assert c.evaluate('JSON.stringify(chart.bounds)===JSON.stringify(baseBounds)')
        c.evaluate("chart.toolbar.querySelector('[data-p=guides]').click()")
        assert c.evaluate("chart.guides && document.querySelectorAll('#real-plot g[clip-path]>path').length>0")
        linked=c.evaluate('''(()=>{const group=[...chart.groups].sort((a,b)=>b.members.length-a.members.length)[0];chart.config.onSelect(group);const select=document.querySelector('#method-witness select');let n=0;for(let i=0;i<select.options.length;i++){const current=document.querySelector('#method-witness select');current.value=i;current.dispatchEvent(new Event('change'));const id=document.getElementById('open-selected-route').dataset.solution;document.getElementById('open-selected-route').click();if(document.querySelector('route-explorer').point.id!==id)throw Error('Lost coincident witness geometry');n++;}return n;})()''')
        c.evaluate("window.viewer=document.querySelector('route-explorer');viewer.q('[data-control=tour]').value='0';viewer.q('[data-control=tour]').dispatchEvent(new Event('change'));viewer.visible.delete(viewer.point.id);viewer.draw();viewer.q('[data-action=play]').click()")
        time.sleep(.2);assert c.evaluate('viewer.playing&&viewer.progress>0&&viewer.visible.has(viewer.point.id)')
        c.evaluate('viewer.pause()')
        svg=c.evaluate("new XMLSerializer().serializeToString(new DOMParser().parseFromString('','text/xml'))") if False else None
        result=c.call('Runtime.evaluate',expression="(async()=>({svg:await chart.svgBlob().text(),png:await new Promise(async resolve=>{const r=new FileReader();r.onload=()=>resolve(r.result.split(',')[1]);r.readAsDataURL(await chart.pngBlob())})}))()",awaitPromise=True,returnByValue=True)
        if 'exceptionDetails' in result:raise AssertionError(result['exceptionDetails'])
        export=result['result']['value'];assert '<svg' in export['svg'] and 'font-family=' in export['svg'];(out/'pareto-methods.svg').write_text(export['svg'],encoding='utf-8');png=base64.b64decode(export['png']);assert png[:8]==b'\x89PNG\r\n\x1a\n';(out/'pareto-methods.png').write_bytes(png)
        assert int.from_bytes(png[16:20],'big')==3000 and int.from_bytes(png[20:24],'big')==1680
        c.evaluate("document.getElementById('real-plot').scrollIntoView({block:'center',behavior:'instant'})")
        for dark in [False,True]:
            c.evaluate('document.body.classList.toggle("dark",'+str(dark).lower()+')')
            assert not c.evaluate('document.documentElement.scrollWidth>innerWidth+1')
            (out/('dark.png' if dark else 'light.png')).write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='png')['data']))
        exact_check=c.evaluate("""(()=>{const e=chart.config.series.find(s=>s.id==='exact');if(!e||!e.points.length)throw Error('Missing comparable exact overlay');const g=chart.groups.find(g=>g.members.some(m=>m.series.id==='exact'));chart.config.onSelect(g);const selector=document.querySelector('#method-witness select');selector.value=g.members.findIndex(m=>m.series.id==='exact');selector.dispatchEvent(new Event('change'));document.getElementById('open-selected-route').click();if(!document.querySelector('route-explorer').legs.length)throw Error('Exact witness lost geometry');if(!document.getElementById('plot-caption').textContent.includes('recuperados'))throw Error('Missing exact recovery counts');return {references:Object.keys(EXACT_REFERENCE.references).length,matched_cases:Object.keys(EXACT_REFERENCE.matches).length,route:true};})()""")
        c.call('Page.navigate',url=(CODE/'research-explorer/development/index.html').as_uri());wait('window.developmentReady===true')
        assert c.evaluate("document.getElementById('plot').paretoPlot.groups.length>0")
        c.evaluate("document.getElementById('comparison-kind').value='methods';document.getElementById('comparison-kind').dispatchEvent(new Event('change'));document.getElementById('method-view').value='both';document.getElementById('method-view').dispatchEvent(new Event('change'))")
        assert c.evaluate("document.getElementById('plot').paretoPlot.groups.length>0")
        c.evaluate("document.querySelector('#plot [data-pareto-point]').dispatchEvent(new MouseEvent('click'));document.querySelector('#detail button').click()")
        assert c.evaluate("document.getElementById('development-routes').legs.length>0")
        receipt=dict(passed=True,exact_reference=exact_check,math_fixture=math,views=views,fixed_axes=True,one_marker_per_vector=True,coincident_witness_routes=linked,zoom_reset=True,svg_export=True,png_pixels=[3000,1680],themes=['light','dark'],archived_method_cases=c.evaluate('Object.keys(METHOD_ARCHIVE.fronts).length'),new_experiments=0)
        (out/'RESULT.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(json.dumps(receipt))
    finally:
        if c:c.close()
        process.terminate();process.wait(timeout=15)
if __name__=='__main__':main()
