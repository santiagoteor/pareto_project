"""Render saved extension data with the project's existing editorial Canvas.

No Matplotlib DLL, installation, scientific reevaluation or editorial writes.
SVG is vector, PNG400dpi; PDF files are explicitly raster review facsimiles.
"""
import csv,html,importlib.util,json,math,os,tempfile
from collections import defaultdict
from pathlib import Path
import numpy as np
from evaluator import read,sha
from regression import HERE
from extension_state import OUT,atomic

NAMES={'B10':'Sant Antoni','B04':'Ribera','B08':'Antiga Esquerra'}
MODES=('driving','cycling','walking')
RED='#c62828'


def rows(path):
    if not path.exists():return []
    with path.open(encoding='utf-8',newline='') as stream:return list(csv.DictReader(stream))


def canvas_module():
    import figure_canvas as module
    module.RASTER_DPI=400
    return module,Path(module.__file__)


def export(canvas,stem,metadata):
    folder=OUT/'FIGURES';folder.mkdir(exist_ok=True)
    vector=canvas.svg[:1]+['<metadata>'+html.escape(json.dumps(metadata,ensure_ascii=False))+'</metadata>']+canvas.svg[1:]+['</svg>']
    (folder/(stem+'.svg')).write_text('\n'.join(vector),encoding='utf-8')
    canvas.image.save(folder/(stem+'.png'),dpi=(400,400))
    canvas.image.save(folder/(stem+'.pdf'),resolution=400,quality=100)


def axes(cv,left,bottom,width,height,low,high,xlabel,ylabel,xticks=None,integer_y=False):
    cv.line(left,bottom,left+width,bottom,'#555555');cv.line(left,bottom,left,bottom-height,'#555555')
    for j in range(3):
        x=left+width*j/2;y=bottom-height*j/2
        if xticks is None:cv.text(x,bottom+34,f'{low[0]+(high[0]-low[0])*j/2:.3f}',23,'middle')
        value=low[1]+(high[1]-low[1])*j/2
        cv.text(left-13,y+7,f'{value:.0f}' if integer_y else f'{value:.3f}',23,'end')
    cv.text(left+width/2,bottom+76,xlabel,25,'middle')
    cv.text(left-106,bottom-height/2,ylabel,23,'middle',rotate=True)
    if xticks is not None:
        for value,label in xticks:cv.text(left+width*(value-low[0])/(high[0]-low[0]),bottom+34,label,24,'middle')
    def xy(x,y):return left+width*(x-low[0])/(high[0]-low[0]),bottom-height*(y-low[1])/(high[1]-low[1])
    return xy


def pareto_figures(common):
    for n in (8,20,50):
        scenarios=[('2024-2025',''),('2023-2025','')]+([('2023-2025','W2023-')] if n>8 else [])
        for window,prefix in scenarios:
            cv=common.Canvas(1800,1600);sources={};plotted={}
            cv.text(900,42,f'N{n}: cost and observed partial historical index — {window}',32,'middle')
            description='Conditional older-window reoptimization' if prefix else ('Complete fixed finite domain' if n==8 else ('Fixed-portfolio sensitivity' if window=='2023-2025' else 'Baseline heuristic-observed front'))
            multiplicity='exact finite-domain' if n==8 else 'heuristic-observed'
            cv.text(900,81,description+'; ×n denotes '+multiplicity+' physical multiplicity >1.',24,'middle')
            for i,b in enumerate(NAMES):
                for j,mode in enumerate(MODES):
                    case=f'N{n}-{b}-{mode}';source=OUT/'analysis'/(prefix+case)/'portfolio.csv'
                    data=[r for r in rows(source) if r['window']==window]
                    if not data:raise RuntimeError('Missing plotted portfolio: '+str(source))
                    points=[dict(x=float(r['cost_eur']),y=float(r['historical_observed']),id=r['physical_identity'],nd=r['nondominated']=='True') for r in data]
                    nd=common.display_vectors([p for p in points if p['nd']]);sources[str(source)]=sha(source)
                    lo=[min(p[k] for p in points) for k in ('x','y')];hi=[max(p[k] for p in points) for k in ('x','y')]
                    span=[hi[k]-lo[k] or max(abs(lo[k])*.04,.1) for k in (0,1)]
                    low=[lo[k]-.16*span[k] for k in (0,1)];high=[hi[k]+.24*span[k] for k in (0,1)];low[1]=max(0.,low[1])
                    left=j*600+130;top=120+i*455;bottom=top+300
                    cv.text(j*600+300,top+24,NAMES[b]+' / '+mode,29,'middle')
                    xy=axes(cv,left,bottom,390,220,low,high,'Operating cost (EUR)','Observed partial H (events/year)')
                    for p in points:
                        if p['nd']:continue
                        x,y=xy(p['x'],p['y']);cv.point(x,y,'#d4d4d4',radius=2.5)
                        cv.svg[-1]=cv.svg[-1].replace('fill="#d4d4d4"','fill="#999999" fill-opacity="0.4"')
                    for a,bv in zip(nd,nd[1:]):
                        x,y=xy(a[0]['x'],a[0]['y']);xx,yy=xy(bv[0]['x'],bv[0]['y']);cv.line(x,y,xx,yy,RED,width=1.4)
                    for group in nd:
                        p=group[0];x,y=xy(p['x'],p['y']);cv.point(x,y,RED,radius=6)
                        if len(group)>1:cv.text(x+13,y-13,'×'+str(len(group)),23)
                    plotted[case]=dict(solutions=len(points),front_vectors=len(nd),front_physical=sum(map(len,nd)))
            cv.point(360,1495,'#d4d4d4',radius=4);cv.text(378,1503,'Dominated evaluated vectors',24)
            cv.point(1080,1495,RED,radius=6);cv.text(1098,1503,'Nondominated vectors',24)
            cv.text(900,1564,'Segments join known points only. Index is partial; observed zero is not zero risk. Nodal component excluded.',22,'middle')
            suffix=('-reoptimized' if prefix else '-fixed-portfolio') if n>8 and window=='2023-2025' else ''
            export(cv,f'fronts-N{n}-{window}{suffix}',dict(window=window,portfolio_prefix=prefix,sources_sha256=sources,panels=plotted,coordinates_unchanged=True,intermediate_solutions_implied=False))


def cross_size(common,data):
    cv=common.Canvas(1800,830)
    cv.text(900,42,'Cross-size logistical complexity and observed support',32,'middle')
    cv.text(900,82,'Separate neighborhood/mode cases; connecting sizes does not identify causal size effects.',25,'middle')
    palette=('#176b98','#b46919','#35866c','#8e5aa2','#c54b4b','#65821e','#538eaa','#a66d87','#526a83')
    fields=('front_vectors','minimum_tours_on_front','minimum_valid_fraction')
    titles=('Nondominated vectors','Minimum tours on observed front','Minimum valid-support fraction')
    for col,(field,title) in enumerate(zip(fields,titles)):
        left=col*600+130;bottom=480;values=[float(r[field]) for r in data];maximum=max(values) or 1.
        cv.text(col*600+300,153,title,27,'middle')
        high=1. if field=='minimum_valid_fraction' else 2*math.ceil(maximum/2)
        xy=axes(cv,left,bottom,390,260,[0.,0.],[2.,high],'Customers',title,[(0,'8'),(1,'20'),(2,'50')],integer_y=field!='minimum_valid_fraction')
        for index,(b,m) in enumerate((b,m) for b in NAMES for m in MODES):
            selected=sorted((r for r in data if r['neighborhood']==b and r['mode']==m),key=lambda r:int(r['customers']))
            points=[xy((8,20,50).index(int(r['customers'])),float(r[field])) for r in selected]
            for a,z in zip(points,points[1:]):cv.line(*a,*z,palette[index],width=1.5)
            for x,y in points:cv.point(x,y,palette[index],radius=5)
    for index,(b,m) in enumerate((b,m) for b in NAMES for m in MODES):
        col,row=index%3,index//3;x=80+col*590;y=650+row*48
        cv.point(x,y,palette[index],radius=5);cv.text(x+15,y+8,NAMES[b]+' / '+m,23)
    cv.text(900,810,'N8: exact finite reference. N20/N50: observed heuristic portfolios. Tour counts do not specify fleet sizes.',22,'middle')
    export(cv,'cross-size',dict(source='CROSS_SIZE_RESULTS.csv',sha256=sha(OUT/'CROSS_SIZE_RESULTS.csv'),modeled_fleet_size=None))


def robustness(common):
    standard=rows(OUT/'COVERAGE_STANDARD_GRID.csv')
    for window in ('2024-2025','2023-2025'):
        metrics=[defaultdict(list) for _ in range(6)]
        for n in (8,20,50):
            for b in NAMES:
                for mode in MODES:
                    folder=OUT/'analysis'/f'N{n}-{b}-{mode}'
                    summary=next(s for s in read(folder/'summary.json')['summaries'] if s['window']==window)
                    for r in rows(folder/'pairs.csv'):
                        if r['window']==window and r['top2_absolute_share']:metrics[0][n].append(float(r['top2_absolute_share']))
                    metrics[1][n].append(1-summary['bootstrap_unchanged']/summary['bootstrap_draws'])
                    for r in rows(folder/'temporal.csv'):
                        if r['window']==window:
                            overlap=int(r['overlap_with_window']);union=int(r['front_physical'])+summary['front_physical']-overlap
                            metrics[2][n].append(overlap/union if union else 1.)
                    points=[r for r in rows(folder/'portfolio.csv') if r['window']==window and r['nondominated']=='True']
                    metrics[3][n].append(min(float(r['valid_linear_m'])/float(r['annotated_m']) for r in points))
                    masks=[r for r in standard if r['case']==folder.name and r['window']==window and int(r['eligible_plans'])>0]
                    if masks:metrics[4][n].append(sum(float(r['jaccard'])<1-1e-12 for r in masks)/len(masks))
                    metrics[5][n].append(max(float(r['cost_eur']) for r in points)-min(float(r['cost_eur']) for r in points))
        titles=('Top-two absolute contribution share','Bootstrap front-change fraction','Annual/window front Jaccard overlap','Minimum valid-support fraction','Coverage scenarios: front-change fraction','Observed front cost premium (EUR)')
        cv=common.Canvas(1800,1280)
        cv.text(900,42,window+' — conditional fixed-portfolio diagnostics',32,'middle')
        cv.text(900,82,'Blue: individual diagnostics; red: medians. A stable singleton is not evidence of safety.',25,'middle')
        for index,(values,title) in enumerate(zip(metrics,titles)):
            row,col=divmod(index,3);left=col*600+130;bottom=450+row*540
            cv.text(col*600+300,145+row*540,title,26,'middle')
            high=1. if index<5 else max((v for vs in values.values() for v in vs),default=1.)*1.15 or 1.
            xy=axes(cv,left,bottom,390,240,[-.2,0.],[2.2,high],'Customers','Diagnostic value' if index<5 else 'Modeled cost premium (EUR)',[(0,'8'),(1,'20'),(2,'50')])
            for x,n in enumerate((8,20,50)):
                vals=values[n]
                for offset,value in zip(np.linspace(-.13,.13,len(vals)) if len(vals)>1 else [0.],vals):
                    px,py=xy(x+offset,value);cv.point(px,py,'#657d94',radius=4)
                if vals:
                    px,py=xy(x,float(np.median(vals)));cv.line(px-14,py,px+14,py,RED,width=3)
        cv.text(900,1170,'Diagnostics are conditional stress tests, not predictive intervals or independent route observations.',24,'middle')
        cv.text(900,1220,'Coverage restrictions remain sensitivity scenarios; none is adopted as a permanent scientific criterion.',23,'middle')
        export(cv,'robustness-'+window,dict(window=window,metrics={titles[i]:dict(values) for i,values in enumerate(metrics)},fixed_portfolio_only=True))


def figures(data):
    temporary=OUT/'figure-temp';temporary.mkdir(exist_ok=True)
    os.environ.update(TEMP=str(temporary),TMP=str(temporary));tempfile.tempdir=str(temporary)
    from isolation import install_guard
    install_guard(HERE)
    common,source=canvas_module()
    pareto_figures(common);cross_size(common,data);robustness(common)
    atomic(OUT/'FIGURE_EXPORT.json',dict(renderer='Existing paper/build.py Canvas; editorial save/write functions never called',source_sha256=sha(source),
                                       vector_format='SVG',raster_format='PNG400dpi',pdf_format='400dpi raster review facsimile; use SVG for vector publication',
                                       matplotlib_failure='Installed matplotlib._path DLL could not load; no dependency installed or modified',figure_sets=11,
                                       scientific_recalculations=0,manuscript_modified=False))
    print('Exported11 figure sets with existing editorial Canvas; SVG vector, PNG400dpi, raster PDF facsimiles.',flush=True)
