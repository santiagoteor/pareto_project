"""Additional figures from final evidence and exported real geometry only."""
import base64,gzip,json,math,re,statistics
from pathlib import Path
from src.reporting.final_analysis import DEFAULT,ROOT,read,save

def extra(evidence=DEFAULT/'evidence.json',out=DEFAULT/'analysis/FIGURAS_ARTICULO'):
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 data=read(evidence);out=Path(out);out.mkdir(exist_ok=True,parents=True);records=[]
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False,'savefig.bbox':'tight'})
 def finish(fig,name,caption):
  for ext in ('svg','pdf','png'):fig.savefig(out/(name+'.'+ext),dpi=300)
  plt.close(fig);records.append(dict(name=name,caption=caption))
 fig,ax=plt.subplots(figsize=(13,4.5));cases=[d['case'] for d in data['domains']]
 for i,case in enumerate(cases):
  vals=[c['wall_seconds'] for c in data['cells'] if c['case']==case];ax.scatter([i]*len(vals),vals,s=17,color='#0072B2');ax.plot([i-.2,i+.2],[statistics.median(vals)]*2,color='#222222',lw=1)
 ax.set_xticks(range(len(cases)),[c.replace('driving','D').replace('cycling','C').replace('walking','W') for c in cases],rotation=55,ha='right',fontsize=8);ax.set_yscale('log');ax.set_ylabel('Archived case/seed wall time (s, log scale)');ax.grid(axis='y',alpha=.15)
 finish(fig,'computational-performance','Five seeds per scenario; bars indicate medians. Archived wall_seconds excludes some loading/preparation and is not campaign elapsed time. Cache state and machine load differ; no algorithm-superiority claim.')
 fig,ax=plt.subplots(figsize=(10,3.8));ax.axis('off');boxes=[('Open municipal data','2024–2025 crash participation; OSM'),('Historical support','Corridors + physical intersections'),('SPF–EB rates','Modal annual coefficients; strict unknowns'),('Acquired paths','Physical time/cost; approximate preference'),('Planning A / B / C','Fixed plans versus integrated planning'),('Scientific comparison','Discrete budgets; exact N8; seed variability')]
 for i,(title,detail) in enumerate(boxes):
  x=.03+(i%3)*.33;y=.73-(i//3)*.48;ax.text(x,y,title+'\n'+detail,transform=ax.transAxes,fontsize=9,va='top',bbox=dict(boxstyle='round,pad=.6',facecolor='#f1f6f2',edgecolor='#40775e'))
  if i%3<2:ax.annotate('',xy=(x+.30,y-.07),xytext=(x+.27,y-.07),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',color='#40775e'))
 finish(fig,'methodology-overview','Approved application pipeline; supporting spatial/statistical stages do not redefine the study as a new crash-prediction or metaheuristic method.')
 fig,ax=plt.subplots(figsize=(9,3.6));ax.axis('off');ax.text(.03,.85,'27 scenarios × 5 optimization seeds = 135 paired comparisons',fontsize=15,weight='bold',transform=ax.transAxes)
 for i,(title,desc) in enumerate([('Instances','N8 / N20 / N50\n60 / 150 / 375 parcels'),('Urban settings','Sant Antoni / Ribera / Antiga Esquerra'),('Delivery modes','Driving / cycling / walking'),('Strategies','A economic / B fixed-plan paths / C integrated')]):
  ax.text(.03+(i%2)*.5,.57-(i//2)*.35,title+'\n'+desc,transform=ax.transAxes,fontsize=11,va='top')
 finish(fig,'experimental-design','Same within-case inputs and constraints; five seeds are algorithmic replications. N8 has nine acquired-domain exact references; N20/N50 have 18 preliminary references.')
 for n in (8,20,50):
  key=f'N{n}-B10-walking-101';file=ROOT/'research-explorer/final'/(key+'.js')
  if not file.exists():continue
  code=file.read_text(encoding='utf-8');packed=re.search(r"atob\('([^']+)'\)",code).group(1);payload=json.loads(gzip.decompress(base64.b64decode(packed)));fs={f['key'].split('/')[-1]:f for f in payload['fronts']};a=fs['A']['points'][0];eligible=[p for p in fs['C']['points'] if p['objectives'][0]<=a['objectives'][0]*1.05+1e-9];c=min(eligible,key=lambda p:(p['objectives'][1],p['objectives'][0],p['id']),default=None)
  fig,ax=plt.subplots(figsize=(6,6));lat=math.cos(math.radians(41.385))
  for label,p,color in [('A',a,'#777777'),('C under +5% cost',c,'#0072B2')]:
   if p is None:continue
   first=True
   for tour in p['tours']:
    for pid in tour['paths']:
     coords=payload['paths'][pid]['coordinates'];ax.plot([q[0]*lat*111195 for q in coords],[q[1]*111195 for q in coords],color=color,lw=1,alpha=.7,label=label if first else None);first=False
  inst=payload['instances'][f'N{n}-B10-walking'];depot=inst['depot']['location'];ax.scatter([depot[0]*lat*111195],[depot[1]*111195],marker='D',color='#D55E00',s=30,label='Microhub');ax.set_aspect('equal');ax.set_title(key);ax.set_xlabel('Display easting (m, local approximation)');ax.set_ylabel('Display northing (m, local approximation)');ax.ticklabel_format(style='plain',useOffset=False);ax.legend(frameon=False,fontsize=9);ax.margins(.08)
  finish(fig,key+'-map','Predeclared examples: all sizes, Sant Antoni/walking/seed101; A and minimum archived C H at +5% cost. Actual archived OSRM geometry; no substitute straight paths or street basemap. Display projection only, not a new spatial evaluation.')
 captions=read(out/'CAPTIONS.json') if (out/'CAPTIONS.json').exists() else[];names={r['name'] for r in records};captions=[r for r in captions if r['name'] not in names]+records;save(out/'CAPTIONS.json',captions)
 return records
if __name__=='__main__':extra()
