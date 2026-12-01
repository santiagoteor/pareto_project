from src.runtime.host_paths import chrome_executable
"""Archived data + actual browser regression. No scientific experiments or routing."""
import argparse,base64,json,os,subprocess,sys,time
from pathlib import Path
from bootstrap import CODE
sys.path.insert(0,str(CODE/'research-explorer'))
from browser_check import connect

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--expect-bugs',action='store_true');ap.add_argument('--visibility-only',action='store_true');a=ap.parse_args()
    out=CODE/'outputs/development/explorer-playback-20261201'/('visibility' if a.visibility_only else 'before' if a.expect_bugs else 'after')
    out.mkdir(parents=True,exist_ok=True);profile=out/('chrome-'+str(os.getpid()));c=None
    process=subprocess.Popen([chrome_executable(),'--headless=new','--disable-background-networking','--disable-extensions','--disable-sync','--no-first-run','--disable-gpu','--user-data-dir='+str(profile),'--remote-debugging-port=0','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:
        c=connect(profile);c.call('Emulation.setDeviceMetricsOverride',width=1366,height=768,deviceScaleFactor=1,mobile=False)
        c.call('Page.navigate',url=(CODE/'research-explorer/index.html').as_uri())
        for _ in range(300):
            if c.evaluate('!!document.querySelector("route-explorer")?.point'):break
            time.sleep(.1)
        else:raise AssertionError('Viewer did not initialize')
        c.evaluate("window.viewer=document.querySelector('route-explorer')")
        if a.visibility_only:
            c.evaluate("viewer.select('development|8|B08|walking|40|42|dp');viewer.q('[data-control=tour]').value='0';viewer.q('[data-control=tour]').dispatchEvent(new Event('change'));viewer.visible.delete(viewer.point.id);viewer.draw()")
            assert c.evaluate("!viewer.q('[data-action=play]').disabled"),'Hidden route cannot be replayed'
            c.evaluate("viewer.q('[data-action=play]').click()")
            time.sleep(.2)
            assert c.evaluate('viewer.playing && viewer.progress>0 && viewer.visible.has(viewer.point.id)'),'Play does not restore hidden route'
            c.evaluate("viewer.pause();viewer.visible.delete(viewer.point.id);viewer.draw();viewer.q('[data-control=progress]').value='500';viewer.q('[data-control=progress]').dispatchEvent(new Event('input'))")
            assert c.evaluate('viewer.progress===.5 && viewer.visible.has(viewer.point.id)'),'Seek does not restore hidden route'
            c.evaluate("viewer.visible.delete(viewer.point.id);viewer.draw();viewer.q('[data-action=restart]').click()")
            assert c.evaluate('viewer.progress===0 && viewer.visible.has(viewer.point.id)'),'Restart does not restore hidden route'
            c.evaluate("viewer.q('[data-control=tour]').value='1';viewer.q('[data-control=tour]').dispatchEvent(new Event('change'))")
            assert c.evaluate("viewer.legs.every(l=>l.tour===2) && [...viewer.querySelectorAll('.route-line')].every(e=>e.dataset.tour==='1')"),'Individual tour selection regressed'
            result=dict(passed=True,researcher_manual_player_preserved=True,hidden_route_play=True,hidden_route_seek=True,hidden_route_restart=True,individual_tour=True,scientific_experiments=0)
            (out/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result));return
        initial=c.evaluate('''(()=>{const DATA=JSON.parse(document.getElementById('research-data').textContent),A=VEHICLES_ARCHIVE,missing=[],bad=[],unique=new Set();let points=0,tours=0;for(const f of A.fronts)for(const p of f.points){points++;unique.add([f.size,f.area,f.mode,p.id].join('|'));if(!p.tours?.length)missing.push([f.key,p.id]);for(const t of p.tours||[]){tours++;if(t.paths.length!==t.order.length+1)bad.push([f.key,p.id,'leg count']);for(const key of t.paths){const q=A.paths[key];if(!q?.coordinates?.length||!q.coordinates.every(c=>c.length>=2&&c.slice(0,2).every(Number.isFinite)))bad.push([f.key,p.id,key]);}}}let mainMissing=0;for(const f of DATA.fronts){const archived=A.fronts.find(g=>g.key===['legacy',f.size,f.area,f.mode,f.field].join('|'));for(const p of f.points)if(!archived?.points.some(q=>q.id===p.id&&q.tours?.length))mainMissing++;}return {fronts:A.fronts.length,point_appearances:points,unique_solutions_by_case:unique.size,tours,paths:Object.keys(A.paths).length,missing:missing.length,bad:bad.length,main_plot_missing_links:mainMissing};})()''')
        assert not initial['missing'] and not initial['bad'] and not initial['main_plot_missing_links'],initial
        empty=c.evaluate('''(()=>{try{viewer.q('[data-control=scope]').value='development/exact';viewer.q('[data-control=size]').value='20';viewer.populate();return {error:null,empty:!viewer.front}}catch(e){return {error:e.message,empty:!viewer.front}}})()''')
        c.evaluate("viewer.select('development|8|B08|walking|40|42|dp');viewer.q('[data-control=tour]').value='0';viewer.q('[data-control=tour]').dispatchEvent(new Event('change'))")
        tour=c.evaluate("({animationTours:[...new Set(viewer.legs.map(l=>l.tour))],mapPaths:viewer.querySelectorAll('.route-line').length,expected:viewer.point.tours[0].paths.length,selectedMapTours:[...new Set([...viewer.querySelectorAll('.route-line')].map(e=>e.dataset.tour))]})")
        if a.expect_bugs:
            result=dict(stage='before',archive=initial,empty_selection=empty,individual_tour=tour)
            assert empty['error'] or tour['mapPaths']!=tour['expected'],'Reported regression not reproduced'
        else:
            assert empty['error'] is None and empty['empty'],empty
            assert tour['animationTours']==[1] and tour['mapPaths']==tour['expected'] and tour['selectedMapTours']==['0'],tour
            # Inspect every archived point's prepared geometry using the real
            # viewer method, without 16,864 expensive full-map redraws.
            prepared=c.evaluate('''(()=>{let n=0,legs=0;for(const f of VEHICLES_ARCHIVE.fronts)for(const p of f.points){viewer.point=p;viewer.q('[data-control=tour]').value='all';viewer.prepare();if(viewer.geometryError||viewer.legs.length!==p.tours.reduce((n,t)=>n+t.paths.length,0))throw Error('Bad prepared solution '+p.id);legs+=viewer.legs.length;n++;}return {prepared_points:n,prepared_legs:legs};})()''')
            c.evaluate("viewer.select('development|8|B08|walking|40|42|dp')")
            # Real-time play/pause, followed by deterministic browser RAF cycles.
            c.evaluate("viewer.q('[data-action=play]').click()")
            time.sleep(.25);assert c.evaluate('viewer.playing && viewer.progress>0')
            c.evaluate("viewer.q('[data-action=pause]').click();window.fixedProgress=viewer.progress")
            time.sleep(.1);assert c.evaluate('!viewer.playing && viewer.progress===fixedProgress')
            cycles=c.evaluate('''(()=>{const raf=window.requestAnimationFrame,caf=window.cancelAnimationFrame;let queue=new Map(),seq=0,clock=0,cycles=0;window.requestAnimationFrame=cb=>{queue.set(++seq,cb);return seq};window.cancelAnimationFrame=id=>queue.delete(id);try{viewer.speed=8;for(let cycle=0;cycle<3;cycle++){viewer.q('[data-action=play]').click();for(let i=0;i<1000&&viewer.playing;i++){const tasks=[...queue.values()];queue.clear();clock+=250;for(const cb of tasks)cb(clock);}if(viewer.progress!==1||viewer.playing||viewer.q('[data-action=play]').disabled||queue.size)throw Error('Repeated playback failed '+cycle);cycles++;}return cycles;}finally{viewer.pause();window.requestAnimationFrame=raf;window.cancelAnimationFrame=caf;}})()''')
            assert cycles==3
            tour_options=c.evaluate('''(()=>{const result=[];for(let i=0;i<viewer.point.tours.length;i++){viewer.q('[data-control=tour]').value=String(i);viewer.q('[data-control=tour]').dispatchEvent(new Event('change'));const paths=[...viewer.querySelectorAll('.route-line')];if(paths.length!==viewer.point.tours[i].paths.length||paths.some(p=>p.dataset.tour!==String(i)||p.dataset.solution!==viewer.point.id)||viewer.legs.some(l=>l.tour!==i+1))throw Error('Individual tour mismatch '+i);viewer.q('[data-control=progress]').value='1000';viewer.q('[data-control=progress]').dispatchEvent(new Event('input'));const last=viewer.legs.at(-1).coordinates.at(-1),xy=viewer.xy(last),m=viewer.q('#route-cursor');if(Math.abs(+m.getAttribute('cx')-xy[0])>1e-5||Math.abs(+m.getAttribute('cy')-xy[1])>1e-5)throw Error('Wrong endpoint '+i);result.push(i+1);}return result;})()''')
            c.evaluate("viewer.q('[data-control=tour]').value='all';viewer.q('[data-control=tour]').dispatchEvent(new Event('change'))")
            assert c.evaluate("viewer.legs.length===viewer.point.tours.reduce((n,t)=>n+t.paths.length,0)")
            # Select every front and representative type (the displayed point
            # geometry itself was checked for every point above).
            navigation=c.evaluate('''(()=>{let n=0;const keys=['development|8|B08|cycling|40|42|dp','legacy|8|B04|cycling|2024-2025-observed-cycling','development|8|B08|walking|40|42|baseline'];for(const key of keys){if(!viewer.select(key))throw Error('Unavailable archived front '+key);for(const r of viewer.front.representatives){viewer.choose(r.id);if(!viewer.legs.length||viewer.geometryError)throw Error('Missing representative '+r.id);n++;}}return n;})()''')
            plot_links=c.evaluate('''(()=>{let n=0;for(const [size,area,mode] of [[8,'B04','driving'],[8,'B08','cycling'],[8,'B10','walking'],[20,'B08','driving']]){for(const [id,value] of [['plot-size',size],['plot-area',area],['plot-mode',mode],['plot-period','2024-2025'],['plot-model','observed']]){const e=document.getElementById(id);e.value=String(value);e.dispatchEvent(new Event('change'));}const points=document.querySelectorAll('#real-plot [data-index]');if(!points.length)throw Error('No plotted archived point');points[points.length-1].dispatchEvent(new MouseEvent('click',{bubbles:true}));const id=document.querySelector('#point-panel code').textContent.replace('ID: ','');document.getElementById('open-selected-route').click();if(viewer.point.id!==id||!viewer.legs.length||viewer.front.mode!==mode||viewer.front.size!==size)throw Error('Plot geometry link mismatch');n++;}return n;})()''')
            c.evaluate("viewer.q('svg').scrollIntoView({block:'center',behavior:'instant'})");time.sleep(.1)
            for dark in [False,True]:
                c.evaluate('document.body.classList.toggle("dark",'+str(dark).lower()+')')
                assert not c.evaluate('document.documentElement.scrollWidth>innerWidth+1')
                (out/('dark.png' if dark else 'light.png')).write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='png')['data']))
            result=dict(passed=True,archive=initial,prepared=prepared,empty_selection=empty,individual_tour=tour,repeated_complete_playbacks=cycles,tours_tested=tour_options,representative_navigations=navigation,actual_plot_to_geometry_clicks=plot_links,themes=['light','dark'],viewport=[1366,768],scientific_experiments=0)
        (out/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
    finally:
        if c:c.close()
        process.terminate();process.wait(timeout=15)
if __name__=='__main__':main()
