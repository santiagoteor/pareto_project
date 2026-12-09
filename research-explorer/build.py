"""Read saved evidence into an offline companion. Never evaluate routes or models."""
from pathlib import Path
import argparse, csv, datetime, hashlib, json, shutil, subprocess, re

HERE = Path(__file__).resolve().parent

# Authoritative hand-maintained runtime. Both main and development pages load
# this same player through ui-boot.js; never reconstruct it from older exports.
SHARED_RUNTIME = ('route-explorer.js','route-explorer.css','ui-boot.js',
                  'route-data.js','combined-data.js','method-data.js','pareto-plot.js', 'exact-reference.js','pareto-plot.css','content.js','app.js',
                  'archivo-experimental.html','archivo-app.js','archivo-content.js','archivo-boot.js','COMBINED_SOURCE_MANIFEST.json','application.js','application.css','application.template.html','embedded-page.js','explorer.js','explorer.css','aggregates.js','aggregates.json','geography-context.js','budget_results.csv','paired_sign_tests.csv','epsilon-status.js','epsilon-empty-state.js','publication-view.js','front-guides.js','seed-sets.js','solution-selection.js')

def copy_shared_runtime(out):
    out=Path(out)
    if out.resolve()==HERE.resolve():return  # Preserve local manual fixes byte-for-byte.
    for name in SHARED_RUNTIME:shutil.copy2(HERE/name,out/name)
    if (HERE/'reporting').exists():shutil.copytree(HERE/'reporting',out/'reporting',dirs_exist_ok=True)
    if (HERE/'final').exists():shutil.copytree(HERE/'final',out/'final',dirs_exist_ok=True)

def render_html(dataset,out):
    serialized=json.dumps(dataset,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    html=(HERE/'template.html').read_text(encoding='utf-8').replace('/*__CSS__*/',(HERE/'style.css').read_text(encoding='utf-8')).replace('/*__DATA__*/',serialized).replace('/*__CONTENT__*/',(HERE/'content.js').read_text(encoding='utf-8')).replace('/*__APP__*/',(HERE/'app.js').read_text(encoding='utf-8'))
    bridge=hashlib.sha256((HERE/'embedded-page.js').read_bytes()).hexdigest()[:12]
    html=re.sub(r'src="embedded-page.js(?:\?[^"]*)?"','src="embedded-page.js?v='+bridge+'"',html)
    copy_shared_runtime(out)
    archive=out/'archivo-experimental.html'
    if archive.exists():archive.write_text(re.sub(r'src="embedded-page.js(?:\?[^"]*)?"','src="embedded-page.js?v='+bridge+'"',archive.read_text(encoding='utf-8')),encoding='utf-8')
    (out/'methodology.html').write_text(html,encoding='utf-8')
    if (HERE/'application.template.html').exists():
        names=('route-explorer.css','pareto-plot.css','explorer.css','application.css','aggregates.js','final/index.js','geography-context.js','route-explorer.js','explorer.js','epsilon-status.js','epsilon-empty-state.js','publication-view.js','front-guides.js','seed-sets.js','solution-selection.js','application.js','methodology.html','archivo-experimental.html')
        versions={n:hashlib.sha256((out/n if (out/n).exists() else HERE/n).read_bytes()).hexdigest()[:12] for n in names}
        final=(HERE/'application.template.html').read_text(encoding='utf-8').replace('/*__RESOURCES__*/',json.dumps(versions,separators=(',',':')))
        for name,value in versions.items():final=final.replace(' src="'+name+'"',' src="'+name+'?v='+value+'"').replace(' href="'+name+'"',' href="'+name+'?v='+value+'"')
        (out/'index.html').write_text(final,encoding='utf-8')
        (out/'final.html').write_text('<!doctype html><meta charset="utf-8"><script>location.replace("index.html"+location.hash)</script><a href="index.html">Research Explorer</a>',encoding='utf-8')
    else:raise FileNotFoundError('Canonical application.template.html is required; refusing to restore an older page')
    return html
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, default=HERE.parent)
    parser.add_argument('--editorial', type=Path, help='Authoritative chatgpt/paper directory; required for a fresh evidence export')
    parser.add_argument('--out', type=Path, default=HERE)
    parser.add_argument('--reuse-data', action='store_true', help='Rebuild presentation only from existing data.json; preserve all evidence and timestamps')
    args = parser.parse_args(); O=args.out.resolve()
    O.mkdir(parents=True,exist_ok=True); (O/'assets').mkdir(exist_ok=True)
    if args.reuse_data:
        dataset=json.loads((O/'data.json').read_text(encoding='utf-8'))
        html=render_html(dataset,O)
        print(json.dumps(dict(out=str(O/'index.html'),data_reused=True,evidence_refreshed=False,bytes=len(html.encode()))))
        return
    if not args.editorial:parser.error('--editorial is required unless --reuse-data is used')
    P=args.project.resolve(); E=args.editorial.resolve()
    sources={}
    def track(p):
        p=Path(p); raw=p.read_bytes()
        label=('computational/'+str(p.relative_to(P)).replace('\\','/')) if p.is_relative_to(P) else (('editorial/'+str(p.relative_to(E.parent)).replace('\\','/')) if p.is_relative_to(E.parent) else 'collaborator/'+p.name)
        sources[label]={'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
        return raw
    def read(p):return json.loads(track(p).decode('utf-8-sig'))
    def rows(p):return list(csv.DictReader(track(p).decode('utf-8-sig').splitlines()))
    try:commit=subprocess.check_output(['E:/Aplicaciones 2/Git/cmd/git.exe','-C',str(P),'rev-parse','HEAD'],stderr=subprocess.DEVNULL).decode().strip()
    except (OSError,subprocess.CalledProcessError):
        try:commit=subprocess.check_output(['git','-C',str(P),'rev-parse','HEAD']).decode().strip()
        except Exception:commit='not available'
    base=P/'outputs/arc/definitive/20261128T125420Z'
    common=P/'outputs/arc/submission-evidence-20261129/comparisons'
    newer=P/'outputs/arc/alignment-20261130'
    docs={k:track(p).decode('utf-8-sig',errors='replace') for k,p in {
        'manuscript':E/'ARTICLE_COMPLETE.md','charter':P/'RESEARCH_CHARTER.md',
        'decisions':E.parent/'METHODOLOGICAL_DECISIONS.md','gap':P/'docs/LITERATURE_GAP.md',
        'handover':P/'docs/ARC_HANDOVER.md','review':P/'review-snapshots/2026-11-30-collaborative/METHODOLOGICAL_ASSESSMENT.md',
        'collaboration':P/'CLAUDE_REVIEW_HANDOVER.md'}.items()}
    fronts={}
    for file in sorted(common.glob('*/FRONTS.json')):
        name=file.parent.name; size,area,mode,*period=name.split('-')
        for field,points in read(file).items():
            if points:fronts[f'{size}|{area}|{mode}|{field}']={'size':int(size[1:]),'area':area,'mode':mode,'field':field,'points':points,'source':str(file.relative_to(P)).replace('\\','/'),'scope':'common retained portfolio'}
    for file in sorted((newer/'corrected-common').glob('*/FRONTS.json')):
        for field,points in read(file).items():
            if points:fronts[f'N20|B08|driving|{field}']={'size':20,'area':'B08','mode':'driving','field':field,'points':points,'source':str(file.relative_to(P)).replace('\\','/'),'scope':'source-amended common retained portfolio'}
    assert len(fronts)==168, f'Expected frozen168 usable cases, got{len(fronts)}; inspect scope before changing this guard.'
    representative=rows(newer/'article/REPRESENTATIVE_TRADEOFFS.csv')
    for r in representative:
        for k in ['cost_eur','historical_partial','premium_eur','premium_percent','historical_reduction_percent','distance_m','duration_min','coverage','unknown_m']:
            r[k]=float(r[k]) if r[k] else None
        r['plan']=json.loads(r['plan']); r['path_ids']=json.loads(r['path_ids'])
    # Exact saved geometry, not new routing or straight-line reconstruction.
    maps={}
    for area,mode in sorted({(r['neighborhood'],r['mode']) for r in representative}):
        chosen=[r for r in representative if r['neighborhood']==area and r['mode']==mode]
        cat=read(base/f'N8/{area}/{mode}/catalogue.json')
        paths={pid:read(Path(cat['paths'][pid]['body_file']))['routes'][0]['geometry']['coordinates'] for pid in {pid for r in chosen for pid in r['path_ids']}}
        maps[area+'|'+mode]={'snaps':[{k:s[k] for k in ['postal','location','distance_m']} for s in cat['snaps']],
            'alternatives':[dict(r,lines=[paths[pid] for pid in r['path_ids']]) for r in chosen]}
    # Two remaining driving maps: select already saved common-front vectors,
    # recover their archived plan/path payloads, never query routing or reevaluate H.
    for area in ['B04','B08']:
        mode='driving'; field='2024-2025-observed-driving'; folder=base/f'N8/{area}/{mode}'
        front=fronts[f'N8|{area}|{mode}|{field}']['points']
        a=min(front,key=lambda r:(*r['objectives'],r['id'])); b=min(front,key=lambda r:(r['objectives'][1],r['objectives'][0],r['id']))
        mid=min(front,key=lambda r:(abs(r['objectives'][0]-(a['objectives'][0]+b['objectives'][0])/2),r['id']))
        wanted={r['id'] for r in [a,mid,b]}; found={}
        for source in sorted(folder.glob('*/evaluated.json')):
            for r in read(source):
                if r['id'] in wanted and r['feasible']:found[r['id']]=r
            if wanted<=found.keys():break
        assert wanted<=found.keys(), 'Missing retained physical payload; do not fabricate map geometry'
        cat=read(folder/'catalogue.json');alts=[]
        for selection,point in zip(['minimum_cost','intermediate','minimum_index'],[a,mid,b]):
            r=found[point['id']]
            assert abs(r['objectives'][0]-point['objectives'][0])<1e-8
            alts.append(dict(id=r['id'],selection=selection,mode=mode,neighborhood=area,plan=r['plan'],path_ids=r['path_ids'],
                cost_eur=point['objectives'][0],historical_partial=point['objectives'][1],coverage=r['coverage'],unknown_m=r['unknown_m'],
                distance_m=r['distance_m'],duration_min=r['duration_min'],
                selection_scope='Additional website view of existing common-front vectors; not new solutions or new publication representative rows',
                lines=[read(Path(cat['paths'][pid]['body_file']))['routes'][0]['geometry']['coordinates'] for pid in r['path_ids']]))
        maps[area+'|'+mode]={'snaps':[{k:s[k] for k in ['postal','location','distance_m']} for s in cat['snaps']],'alternatives':alts}
    from shapely import wkt
    from shapely.geometry import mapping
    boundaries={}
    for r in rows(P/'research/harmonized-instances/sources/boundaries.csv'):
        code='B'+r['codi_barri'].zfill(2)
        if code in ['B04','B08','B10']:boundaries[code]=mapping(wkt.loads(r['geometria_wgs84']))
    instances={}
    for area in ['B04','B08','B10']:
        inst=read(base/f'N8/{area}/instance.json')
        instances[area]={'depot':{'name':'Vanapedal â€” EstaciÃ³ de FranÃ§a' if area=='B04' else 'Ecopol â€” Mercat del Ninot','lon':inst['depot']['lon'],'lat':inst['depot']['lat']},
            'clients':[{'id':c['customer_id'],'lon':c['Longitude'],'lat':c['Latitude'],'demand':c['Demand'],'address':c['address']} for c in inst['clients']]}
    status={}
    for label,root in [('parent',base),('stationary',P/'outputs/arc/definitive/20261128T190431Z'),('correctedN20',P/'outputs/arc/continuity-20261130/N20'),('correctedN50',P/'outputs/arc/continuity-20261130/N50')]:
        f=root/'CHECKPOINT.json'
        if f.exists():
            d=read(f); counts={}
            for v in d.get('completed',[]):
                parts=v.split('/'); k=parts[0]+'/'+parts[-1]; counts[k]=counts.get(k,0)+1
            status[label]={'status':d.get('status'),'last':d.get('last'),'stages':counts,'source':str(f.relative_to(P)).replace('\\','/'),'mtime':datetime.datetime.fromtimestamp(f.stat().st_mtime,datetime.timezone.utc).isoformat()}
    config=read(P/'configs/arc-definitive.json')
    references=read(E/'bibliography/REFERENCE_REGISTER.json')['references']
    dataset=dict(generated=datetime.datetime.now(datetime.timezone.utc).isoformat(),commit=commit,
        docs=docs,fronts=list(fronts.values()),representative=representative,maps=maps,boundaries=boundaries,instances=instances,
        status=status,config=config,references=references,
        common=read(newer/'corrected-common/SUMMARY.json'),bootstrap=read(newer/'common-bootstrap/RESULTS.json'),sources=sources)
    for name,src in [('manuscript.pdf',E/'vehicles_mdpi.pdf'),('propuestas.pdf',Path('D:/Descargas/Vehicles conclusiones por tema.pdf'))]:
        if not src.exists() and name=='propuestas.pdf':src=P/'review-snapshots/2026-11-30-collaborative/collaborator-inputs/Vehicles conclusiones por tema.pdf'
        track(src); shutil.copy2(src,O/'assets'/name)
    dataset['sources']=sources
    html=render_html(dataset,O)
    (O/'data.json').write_text(json.dumps(dataset,ensure_ascii=False,indent=2),encoding='utf-8')
    (O/'SOURCE_MANIFEST.json').write_text(json.dumps(dict(generated=dataset['generated'],computational_commit=commit,files=sources,scope='Frozen168 usableN8/N20 common portfolios; liveN50 status only, no finalN50 interpretation',scientific_evaluations=0),indent=2),encoding='utf-8')
    print(json.dumps({'out':str(O/'index.html'),'front_cases':len(fronts),'maps':len(maps),'source_files':len(sources),'bytes':len(html.encode())}))
if __name__=='__main__':main()
