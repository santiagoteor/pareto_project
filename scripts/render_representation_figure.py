from bootstrap import activate,PROJECT
activate()
from figures import Figure
from figure_canvas import Canvas
from src.arc_routing.common import read
P=PROJECT;out=P/'outputs/arc/article-progress-20261129';data=read(out/'common-portfolio/PLOT_DATA.json');fig=Figure(2400,1770,'');fig.font=Canvas(1800,1).font_path;fig.text(70,70,'Ribera cycling: identical retained portfolio, alternative historical fields',50)
names={'observed':'Observed','poisson':'Poisson','negative_binomial':'Negative binomial','gamma_poisson':'Gamma-Poisson','kde':'Planar KDE'}
for k,(label,hs) in enumerate(data['fields'].items()):
 model=label[10:-8];left=150+(k%3)*800;top=250+(k//3)*700;w=540;h=430;cost=data['cost'];idx=set(data['front_indices'][label]);lo=[min(cost),min(hs)];hi=[max(cost),max(hs)];constant=max(hs)-min(hs)<1e-12
 for d in [0,1]:delta=max(hi[d]-lo[d],abs(hi[d])*.03,.001);lo[d]-=.12*delta;hi[d]+=.12*delta
 if not constant and min(hs)>0:lo[1]=max(0,lo[1])
 xy=lambda c,h:(left+w*(c-lo[0])/(hi[0]-lo[0]),top+430-430*(h-lo[1])/(hi[1]-lo[1]))
 fig.text(left,top-75,names[model],44);fig.text(left,top-25,'Index: events/km/year' if model=='kde' else 'Index: event-equivalents/year',28);fig.line([(left,top),(left,top+h),(left+w,top+h)],'#222',3)
 for t in range(3):
  fig.text(left+w*t/2-25,top+h+50,f'{lo[0]+(hi[0]-lo[0])*t/2:.3g}',32)
  if not constant:fig.text(left-115,top+h-h*t/2+10,f'{lo[1]+(hi[1]-lo[1])*t/2:.2g}',32)
 if constant:fig.text(left-80,xy(0,hs[0])[1],f'{hs[0]:.2g}',32)
 for i,(c,v) in enumerate(zip(cost,hs)):
  if i not in idx:fig.circle(*xy(c,v),3,'#bbbbbb')
 unique=[]
 for i in sorted(idx,key=lambda i:(cost[i],hs[i])):
  v=[cost[i],hs[i]]
  if not any(all(abs(a-b)<=1e-9 for a,b in zip(v,u)) for u in unique):unique.append(v)
 fig.line([xy(*v) for v in unique],'#c62828',2)
 for v in unique:fig.circle(*xy(*v),7,'#c62828')
 fig.text(left+40,top+h+105,'Operating cost (EUR)',36)
fig.text(70,1690,'Grey: retained dominated vectors. Red: nondominated vectors on the 9,370-solution union. Field-specific y scales/units.',29);fig.text(70,1730,'Lines are visual guides, not interpolated routes. No individual accident probability or global optimality is inferred.',29);fig.save(out,'F_REPRESENTATIONS');fig.image.save(out/'F_REPRESENTATIONS.png',dpi=(300,300));print(out/'F_REPRESENTATIONS.png')
