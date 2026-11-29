"""Publication figures from the separately frozen N8 tables only."""
import sys,json,csv,hashlib
from pathlib import Path
P=Path(sys.argv[1]);out=Path(sys.argv[2]);sys.path.insert(0,str(P))
from bootstrap import activate
activate()
from figures import Figure
from figure_canvas import Canvas
font=Canvas(1800,1).font_path
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
rows=read(out/"ENDPOINTS.json");rob=list(csv.DictReader((out/"ROBUSTNESS.csv").open(encoding="utf-8")));colors={"driving":"#1766a6","cycling":"#15846a","walking":"#8c4b9d"}
fig=Figure(2500,1320,"");fig.font=font;fig.text(80,80,"N8: spatial support and conditional endpoint stability",54)
left,top,w,h=220,260,880,700
rr=[r for r in rows if r["premium_eur"]>1e-9];xs=[r["delta_coverage_pp"] for r in rr];ys=[r["delta_unknown_m"]/1000 for r in rr];xl=min(min(xs),0)-.8;xh=max(max(xs),0)+.8;yl=min(min(ys),0)-.08;yh=max(max(ys),0)+.08
xy=lambda x,y:(left+w*(x-xl)/(xh-xl),top+h-h*(y-yl)/(yh-yl))
fig.text(left,185,"(a) Minimum index minus minimum cost",36);fig.text(left,230,"Change in unassociated/ambiguous length (km)",30)
fig.line([(left,top),(left,top+h),(left+w,top+h)],"#333333",3);fig.line([xy(0,yl),xy(0,yh)],"#bbbbbb",2);fig.line([xy(xl,0),xy(xh,0)],"#bbbbbb",2)
for i in range(5):
 x=xl+(xh-xl)*i/4;y=yl+(yh-yl)*i/4;fig.text(left+w*i/4-32,top+h+55,f"{x:.1f}",31);fig.text(left-125,top+h-h*i/4+10,f"{y:.2f}",31)
for r in rr:fig.circle(*xy(r["delta_coverage_pp"],r["delta_unknown_m"]/1000),8,colors[r["mode"]])
fig.text(left+25,1050,"Change in valid linear coverage (percentage points)",31);fig.text(left,1100,"70 positive-premium cases; endpoint ties retain the same signs",28)
left,top,w,h=1410,260,920,700;fig.text(left,185,"(b) Minimum-index endpoint family",36);fig.text(left,230,"Nondominated in saved bootstrap draws (%)",30);fig.line([(left,top),(left,top+h),(left+w,top+h)],"#333333",3)
models=["observed","poisson","negative_binomial","gamma_poisson","kde"];names=["Obs.","Poisson","NB","GP","KDE"]
for i in range(5):
 y=25*i;fig.text(left-90,top+h-h*(y+5)/110+10,str(y),31)
for k,model in enumerate(models):
 group=[r for r in rob if r["field"][10:-(len(r["mode"])+1)]==model]
 for j,r in enumerate(group):
  x=left+(k+.5)*w/5+(j-(len(group)-1)/2)*5.5;y=top+h-h*(100*int(r["low_family_efficient"])/int(r["estimable"])+5)/110;fig.circle(x,y,7,colors[r["mode"]])
 fig.text(left+(k+.5)*w/5-45,top+h+55,names[k],29)
fig.text(left,1050,"84 cases; 200 estimable draws each; no reoptimization",30);fig.text(left,1100,"Horizontal offsets separate points within each model category",27)
for i,(m,col) in enumerate(colors.items()):fig.circle(150+420*i,1185,9,col);fig.text(180+420*i,1195,m.capitalize(),32)
fig.text(75,1265,"Partial-support and fixed-portfolio diagnostics; neither panel estimates accident probability or independent treatment effects.",29)
fig.save(out,"F_N8_SUPPORT_STABILITY");fig.image.save(out/"F_N8_SUPPORT_STABILITY.png",dpi=(300,300))
fig=Figure(3000,2450,"");fig.font=font;fig.text(90,70,"N8 observed 2024-2025: all three areas and modes",55)
areas={"B10":"Sant Antoni","B04":"Ribera","B08":"Antiga Esquerra"}
for i,b in enumerate(areas):
 for j,m in enumerate(colors):
  case=next(r for r in rows if r["neighborhood"]==b and r["mode"]==m and r["field"]=="2024-2025-observed-"+m);source=P/"outputs/arc/definitive/20261128T125420Z/N8"/b/m/case["field"];front=read(source/"front.json");allr=[r for r in read(source/"evaluated.json") if r["feasible"]];ids={r["id"] for r in front};vv=[]
  for r in sorted(front,key=lambda r:r["objectives"]):
   if not any(all(abs(a-b)<=1e-9 for a,b in zip(v,r["objectives"])) for v in vv):vv.append(r["objectives"])
  lo=[min(r["objectives"][d] for r in allr) for d in [0,1]];hi=[max(r["objectives"][d] for r in allr) for d in [0,1]];constant=hi[1]-lo[1]<1e-12
  for d in [0,1]:delta=max(hi[d]-lo[d],abs(hi[d])*.04,.001);lo[d]-=.12*delta;hi[d]+=.12*delta
  if not constant:lo[1]=max(0,lo[1])
  x,y,w,h=180+j*1000,240+i*720,740,450;xy=lambda v:(x+w*(v[0]-lo[0])/(hi[0]-lo[0]),y+h-h*(v[1]-lo[1])/(hi[1]-lo[1]))
  fig.text(x,y-85,areas[b]+" / "+m,39);fig.text(x,y-35,"Partial index (event-equivalents/year)",28);fig.line([(x,y),(x,y+h),(x+w,y+h)],"#333333",3)
  for k in range(4):
   fig.text(x+w*k/3-27,y+h+45,f"{lo[0]+(hi[0]-lo[0])*k/3:.4g}",30)
   if not constant:fig.text(x-150,y+h-h*k/3+10,f"{lo[1]+(hi[1]-lo[1])*k/3:.3g}",29)
  if constant:fig.text(x-70,xy([lo[0],0])[1]+10,"0",29)
  for r in allr:
   if r["id"] not in ids:fig.circle(*xy(r["objectives"]),3,"#bbbbbb")
  fig.line([xy(v) for v in vv],"#c62828",2)
  for v in vv:fig.circle(*xy(v),7,"#c62828")
  fig.text(x+100,y+h+105,"Modeled operating cost (EUR)",34)
fig.text(75,2410,"Grey: retained dominated solutions. Red: distinct nondominated vectors; lines are visual guides, not interpolated routes.",34);fig.save(out,"F_N8_OBSERVED_ALL");fig.image.save(out/"F_N8_OBSERVED_ALL.png",dpi=(300,300))
print("Rendered two frozen-data figure pairs")
