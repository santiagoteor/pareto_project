"""Publication figures from archived results only; no optimization or model evaluation."""
from pathlib import Path
import sys,json,csv,hashlib,shutil,os
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));from src.reporting import figure_canvas as fc
DATA=Path(os.environ.get('PUBLICATION_EVIDENCE_ROOT',str(ROOT/'docs/scientific-final')))
OUT=Path(os.environ.get('PUBLICATION_FIGURE_OUT',str(ROOT/'docs/editorial-review-20261208')));fc.ROOT=OUT
COL={'A':'#56646d','B':'#009e73','C':'#0072b2','WS':'#0072b2','epsilon':'#d55e00','exact':'#56646d'}
def data():
 from src.reporting.final_analysis import read
 return read(DATA/'evidence.json')
def groups(ps):
 d={}
 for p in ps:d.setdefault(tuple(format(v,'.14g') for v in p['objectives']),[]).append(p)
 return list(d.values())
def strict_points(points):
 buckets={}
 for p in points:buckets.setdefault(p['objectives'][0],[]).append(p)
 keep=set();best=float('inf')
 for cost,rows in sorted(buckets.items()):
  h=min(p['objectives'][1]for p in rows)
  if h<best:keep.add((cost,h))
  best=min(best,h)
 return [p for p in points if tuple(p['objectives'])in keep]

def frame(c,x,y,w,h,points,show_y=True):
 xx=[p['objectives'][0] for p in points];yy=[p['objectives'][1] for p in points];lo,hi=min(xx),max(xx);bot,top=min(yy),max(yy);dx=(hi-lo or 1)*.12;dy=(top-bot or 1)*.12;lo-=dx;hi+=dx;bot-=dy;top+=dy
 X=lambda v:x+(v-lo)/(hi-lo)*w;Y=lambda v:y+h-(v-bot)/(top-bot)*h
 for i in range(4):
  v=bot+(top-bot)*i/3;c.line(x,Y(v),x+w,Y(v),'#e1e6e9')
  if show_y:c.text(x-8,Y(v)+5,f'{v:.2f}',16,anchor='end')
 for i in range(3):
  v=lo+(hi-lo)*i/2;c.text(X(v),y+h+25,f'{v:.2f}',16,anchor=('start' if i==0 else 'end' if i==2 else 'middle'))
 c.line(x,y,x,y+h,'#89969e');c.line(x,y+h,x+w,y+h,'#89969e');return X,Y


def guide_points(points):
 from publication_results import nd
 result=[]
 for p in sorted(nd(points),key=lambda p:p['objectives']):
  if result and all(abs(a-b)<=1e-9 for a,b in zip(p['objectives'],result[-1]['objectives'])):continue
  result.append(p)
 return result

def draw_guides(c,points,X,Y,color,dash=0):
 import math
 ps=guide_points(points)
 for a,b in zip(ps,ps[1:]):
  x,y=X(a['objectives'][0]),Y(a['objectives'][1]);xx,yy=X(b['objectives'][0]),Y(b['objectives'][1])
  if not dash:c.line(x,y,xx,yy,color,.8);continue
  length=math.hypot(xx-x,yy-y)
  for n in range(0,int(length)+1,dash*2):
   t=n/max(length,1e-12);u=min(1,(n+dash)/max(length,1e-12));c.line(x+(xx-x)*t,y+(yy-y)*t,x+(xx-x)*u,y+(yy-y)*u,color,.8)
 return max(0,len(ps)-1)

def workflow():
 c=fc.Canvas(1100,660)
 def box(x,y,w,h,fill='#f8faf9'):
  c.rect(x,y,w,h,fill)
  for a,b,aa,bb in [(x,y,x+w,y),(x+w,y,x+w,y+h),(x+w,y+h,x,y+h),(x,y+h,x,y)]:c.line(a,b,aa,bb,'#9aa8ad',1.2)
 def arrow(x,y,xx,yy):
  import math
  c.line(x,y,xx,yy,'#586b73',1.4);ang=math.atan2(yy-y,xx-x)
  for d in [-.45,.45]:c.line(xx,yy,xx-9*math.cos(ang+d),yy-9*math.sin(ang+d),'#586b73',1.4)
 c.text(150,33,'Barcelona data',26,anchor='middle');c.text(455,33,'Construct C and H',26,anchor='middle');c.text(840,33,'Planning strategies',26,anchor='middle')
 box(30,60,240,420);box(320,60,270,420)
 for y,text,size in [(125,'Crash records',24),(157,'2024–2025',22),(245,'Street network',24),(277,'Physical paths and modes',19),(373,'Delivery instances',24),(405,'Customers and parcels',20)]:c.text(150,y,text,size,anchor='middle')
 for y,text,size in [(125,'Operating cost C',24),(160,'Distance and time costs',20),(245,'Historical involvement H',22),(280,'Travel × corridor rates',20),(312,'Visits × intersection rates',20),(397,'Shared constraints',23),(431,'Capacity · duration · access',19)]:c.text(455,y,text,size,anchor='middle')
 for y,title,lines,color in [(60,'A · Economic reference',['Grouping, order and paths','Cost-oriented planning'],COL['A']),(218,'B · Fixed-plan routing',['Grouping and order from A','Biobjective path selection'],COL['B']),(376,'C · Integrated planning',['Grouping, order and paths','Biobjective optimization'],COL['C'])]:
  box(660,y,360,104);c.text(840,y+32,title,24,anchor='middle',color=color)
  for j,line in enumerate(lines):c.text(840,y+62+j*26,line,21,anchor='middle')
 arrow(270,270,320,270);c.line(590,270,620,270,'#586b73',1.4);c.line(620,112,620,428,'#586b73',1.4)
 for y in [112,270,428]:arrow(620,y,660,y)
 arrow(840,164,840,218);c.text(825,196,'Groups and order',17,anchor='end')
 for y in [112,270,428]:c.line(1020,y,1060,y,'#586b73',1.4)
 c.line(1060,112,1060,575,'#586b73',1.4);arrow(1060,575,1020,575)
 box(320,530,700,110);c.text(670,565,'Compare results',26,anchor='middle');c.text(670,597,'Cost–H alternatives · cost allowances · exact reference',22,anchor='middle');c.text(670,625,'Neighborhoods · modes · instance sizes',20,anchor='middle')
 c.save('methodology-overview',dict(kind='Scientific workflow',dependency='B preserves A grouping and order; C optimizes grouping, order and physical paths',new_scientific_results=False))

def make():
 OUT.mkdir(exist_ok=True);workflow();e=data();records=[]
 case='N20-B10-walking';cell=next(c for c in e['cells'] if c['case']==case and c['seed']==101);allp=sum([cell['fronts'][k] for k in ['A','B','C']],[])
 c=fc.Canvas(900,455);c.text(450,28,'Sant Antoni · N20 · walking · seed 101',22,anchor='middle')
 for i,k in enumerate(['A','B','C']):
  x=95+i*263;X,Y=frame(c,x,92,225,250,allp,i==0);ps=strict_points(cell['fronts'][k]) if k=='B' else cell['fronts'][k];gg=groups(ps) if k!='B' else list({v:[p for p in ps if tuple(p['objectives'])==v] for v in dict.fromkeys(tuple(p['objectives'])for p in ps)}.values());c.text(x+112,59,{'A':'A · Economic plan','B':'B · Fixed-plan paths','C':'C · Integrated planning'}[k],18,anchor='middle')
  if k=='C':
   eligible={p['physical'] for p in ps}
   for method in ['weighted_sum','epsilon_constraint']:draw_guides(c,[p for p in cell['fronts'][method] if p['physical'] in eligible],X,Y,COL[k],4 if method=='epsilon_constraint' else 0)
  else:draw_guides(c,ps,X,Y,COL[k])
  for g in gg:
   p=g[0];c.point(X(p['objectives'][0]),Y(p['objectives'][1]),COL[k],radius=3 if k!='C' else 2.2)
  c.text(x+112,388,'Operating cost C (EUR)',17,anchor='middle')
  c.text(x+112,414,f'Objective vectors: {len(gg)}',14,anchor='middle');c.text(x+112,438,f'Physical solutions: {len(ps)}',14,anchor='middle')
 c.text(22,218,'Historical involvement H (annual equivalents)',17,rotate=True,anchor='middle');c.save('planning-ABC',dict(source='docs/scientific-final/evidence.json',case=case,seed=101,selection='Middle-size instance and previously predeclared Sant Antoni walking map example; not selected by favorable outcomes',grouping='14 significant digits for coincident display only; original values preserved',physical_counts={k:len(cell['fronts'][k]) for k in ['A','B','C']}));records.append(dict(name='planning-ABC',source=cell['source'],case=case,seed=101))
 # Exact overlap: real coordinates, nested symbols with no jitter.
 case='N8-B10-driving';cell=next(c for c in e['cells'] if c['case']==case and c['seed']==101);ref=next(d['reference']['solutions'] for d in e['domains'] if d['case']==case);c=fc.Canvas(900,470)
 c.text(450,27,'Sant Antoni · N8 · driving · seed 101',22,anchor='middle');X,Y=frame(c,100,105,735,270,ref)
 for i,(name,col) in enumerate([('WS',COL['WS']),('epsilon',COL['epsilon']),('exact',COL['exact'])]):
  px=120+i*245;label={'WS':'Weighted sum','epsilon':'Epsilon constraint','exact':'Exact acquired domain'}[name];c.text(px+15,63,label,18);
  if name=='WS':c.point(px,58,col,3)
  elif name=='epsilon':c.line(px-5,58,px+5,58,col,1.5);c.line(px,53,px,63,col,1.5)
  else:
   for a,b,aa,bb in [(px-6,52,px+6,52),(px+6,52,px+6,64),(px+6,64,px-6,64),(px-6,64,px-6,52)]:c.line(a,b,aa,bb,col,1.2)
 draw_guides(c,ref,X,Y,COL['exact'],6)
 draw_guides(c,cell['fronts']['weighted_sum'],X,Y,COL['WS'])
 draw_guides(c,cell['fronts']['epsilon_constraint'],X,Y,COL['epsilon'],4)
 for p in ref:
  x,y=map(float,p['objectives']);px,py=X(x),Y(y);r=6;c.line(px-r,py-r,px+r,py-r,COL['exact'],1.2);c.line(px+r,py-r,px+r,py+r,COL['exact'],1.2);c.line(px+r,py+r,px-r,py+r,COL['exact'],1.2);c.line(px-r,py+r,px-r,py-r,COL['exact'],1.2)
 for g in groups(cell['fronts']['weighted_sum']):
  p=g[0];c.point(X(p['objectives'][0]),Y(p['objectives'][1]),COL['WS'],3)
 for g in groups(cell['fronts']['epsilon_constraint']):
  p=g[0];x,y=X(p['objectives'][0]),Y(p['objectives'][1]);c.line(x-4.5,y,x+4.5,y,COL['epsilon'],1.5);c.line(x,y-4.5,x,y+4.5,COL['epsilon'],1.5)
 c.text(450,428,'Operating cost C (EUR)',18,anchor='middle');c.text(24,240,'Historical involvement H (annual equivalents)',18,rotate=True,anchor='middle');c.text(450,459,'Coincident vectors: exact square, WS circle and epsilon cross share their true coordinates.',15,anchor='middle');c.save('search-exact',dict(source='docs/scientific-final/evidence.json',case=case,seed=101,weights_and_method_provenance='Original independently archived weighted_sum and epsilon_constraint fronts',exact_scope='Finite acquired multigraph',physical_counts={k:len(cell['fronts'][k]) for k in ['weighted_sum','epsilon_constraint']}));records.append(dict(name='search-exact',source=cell['source'],case=case,seed=101))
 # Use already validated size-level summaries; no new statistical estimates.
 with (DATA/'analysis/TABLAS_ARTICULO/BY_SIZE.csv').open(encoding='utf-8-sig') as f:rr=list(csv.DictReader(f))
 c=fc.Canvas(900,430);c.text(450,26,'Cost allowance and historical-index reduction',22,anchor='middle');c.text(450,53,'Points: medians · bars: interquartile ranges · nine domains and five seeds per size',16,anchor='middle')
 vals=[float(r['q3'])*100 for r in rr if r['metric']=='relative_H_reduction'];top=max(vals)*1.12
 for j,size in enumerate([8,20,50]):
  x=88+j*266;y=94;w=225;h=240;X=lambda v:x+v/10*w;Y=lambda v:y+h-v/top*h;c.text(x+w/2,80,f'N{size}',20,anchor='middle')
  for i in range(4):
   v=top*i/3;c.line(x,Y(v),x+w,Y(v),'#e1e6e9')
   if j==0:c.text(x-8,Y(v)+5,f'{v:.0f}',16,anchor='end')
  for v in [0,1,5,10]:c.text(X(v),y+h+24,str(v),16,anchor='middle')
  for strategy in ['B','C']:
   for q in [0,.01,.05,.10]:
    row=next(r for r in rr if int(r['size'])==size and r['strategy']==strategy and float(r['premium_budget'])==q and r['metric']=='relative_H_reduction');v,l,u=[100*float(row[k]) for k in ['median','q1','q3']];xx=X(q*100);c.line(xx,Y(l),xx,Y(u),COL[strategy],1.2);c.line(xx-3,Y(l),xx+3,Y(l),COL[strategy]);c.line(xx-3,Y(u),xx+3,Y(u),COL[strategy]);c.point(xx,Y(v),COL[strategy],radius=4 if strategy=='B' else 2.6,diamond=strategy=='C')
  pass
 c.text(450,383,'Additional cost allowance (%)',18,anchor='middle')
 c.text(20,220,'Historical-index reduction from A (%)',17,rotate=True,anchor='middle');c.point(215,413,COL['B'],4);c.text(227,418,'B · Fixed-plan paths',17);c.point(525,413,COL['C'],4,diamond=True);c.text(537,418,'C · Integrated planning',17);c.save('budget-sensitivity',dict(source='docs/scientific-final/analysis/TABLAS_ARTICULO/BY_SIZE.csv',fields=['median','q1','q3','n'],metric='relative_H_reduction',scaling='100 times original proportion',no_interpolated_solutions=True,missing='C zero-premium selections absent in six of 135 cases; summary uses available records'));records.append(dict(name='budget-sensitivity',source='docs/scientific-final/analysis/TABLAS_ARTICULO/BY_SIZE.csv'))
 (OUT/'FIGURE_SOURCES.json').write_text(json.dumps(records,indent=2),encoding='utf-8');print(json.dumps(records))
if __name__=='__main__':make()
