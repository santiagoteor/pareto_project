from bootstrap import activate,PROJECT
activate()
from figures import Figure
from src.arc_routing.common import read
from pathlib import Path
P=PROJECT;out=P/'outputs/arc/article-progress-20261129';fig=Figure(2400,1120,'');fig.font=__import__('figure_canvas').Canvas(1800,1).font_path;fig.text(70,80,'Sant Antoni N8: cost and partial observed crash involvement, 2024-2025',52)
for mi,mode in enumerate(['driving','cycling']):
 folder=P/f'outputs/arc/definitive/20261128T125420Z/N8/B10/{mode}/2024-2025-observed-{mode}';front=read(folder/'front.json');rr=[r for r in read(folder/'evaluated.json') if r['feasible']];ids={r['id'] for r in front};v=[]
 for r in sorted(front,key=lambda x:x['objectives']):
  if not any(all(abs(a-b)<=1e-9 for a,b in zip(r['objectives'],q)) for q in v):v.append(r['objectives'])
 xs=[r['objectives'][0] for r in rr];ys=[r['objectives'][1] for r in rr];lo=[min(xs),min(ys)];hi=[max(xs),max(ys)]
 for i in [0,1]:d=max(hi[i]-lo[i],abs(hi[i])*.04,.001);lo[i]-=.12*d;hi[i]+=.12*d
 if min(ys)>0:lo[1]=max(0.,lo[1])
 left=180+mi*1200;top=260;w=880;h=560;xy=lambda r:(left+w*(r[0]-lo[0])/(hi[0]-lo[0]),top+h-h*(r[1]-lo[1])/(hi[1]-lo[1]))
 fig.text(left,190,mode.capitalize(),52);fig.text(left,235,'Partial index (event-equivalents/year)',36);fig.line([(left,top),(left,top+h),(left+w,top+h)],'#222',4)
 for i in range(4):fig.text(left+w*i/3-30,top+h+58,f'{lo[0]+(hi[0]-lo[0])*i/3:.4g}',38);fig.text(left-160,top+h-h*i/3+10,f'{lo[1]+(hi[1]-lo[1])*i/3:.3g}',38)
 for r in rr:
  if r['id'] not in ids:fig.circle(*xy(r['objectives']),4,'#bbbbbb')
 fig.line([xy(q) for q in v],'#c62828',2)
 for q in v:fig.circle(*xy(q),10,'#c62828')
 fig.text(left+80,960,'Modeled operating cost (EUR)',44)
fig.text(70,1070,'Grey: retained dominated solutions. Red: nondominated vectors; lines are visual guides only.',34);fig.save(out,'F_ARC_MAIN');fig.image.save(out/'F_ARC_MAIN.png',dpi=(300,300));print(out/'F_ARC_MAIN.png')
