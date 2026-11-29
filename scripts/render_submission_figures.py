"""Publication exports from sealed comparisons and original saved fronts."""
import sys,csv,json,collections
from pathlib import Path
P=Path(sys.argv[1]);out=Path(sys.argv[2]);sys.path.insert(0,str(P))
from bootstrap import activate
activate()
from figures import Figure
from figure_canvas import Canvas
font=Canvas(1800,1).font_path
rows=list(csv.DictReader((out/"comparisons/COMMON.csv").open()));guards=list(csv.DictReader((out/"comparisons/COVERAGE_CONDITIONS.csv").open()));colors={"driving":"#1766a6","cycling":"#15846a","walking":"#8c4b9d"};read=lambda p:json.loads(p.read_text())
fig=Figure(2500,1800,"");fig.font=font;fig.text(75,75,"Controlling the retained portfolio and observation support",52)
for panel,n in enumerate([8,20]):
 rr=[r for r in rows if int(r["size"])==n and int(r["pool"])>0];left=180+panel*1250;top=230;w=940;h=580;maximum=max(max(int(r["original_vectors"]),int(r["shared_vectors"])) for r in rr)*1.08+1;margin=.035*maximum;xy=lambda x,y:(left+w*(x+margin)/(maximum+margin),top+h-h*(y+margin)/(maximum+margin))
 fig.text(left,155,f"N{n}: {len(rr)} nonempty field cases",39);fig.text(left,200,"Vectors on the common retained portfolio",29);fig.line([(left,top),(left,top+h),(left+w,top+h)],"#222",3);fig.line([xy(0,0),xy(maximum,maximum)],"#aaaaaa",2)
 for k in range(5):
  v=maximum*k/4;fig.text(xy(v,0)[0]-25,top+h+45,f"{v:.0f}",28);fig.text(left-90,xy(0,v)[1]+8,f"{v:.0f}",28)
 for r in rr:fig.circle(*xy(int(r["original_vectors"]),int(r["shared_vectors"])),8,colors[r["mode"]])
 fig.text(left+40,910,"Vectors in the original case-specific archive",30)
left,top,w,h=170,1100,2150,430;fig.text(left,1020,"Pooled minimum index no longer attainable after coverage conditions",39);fig.text(left,1070,"Number of field cases / usable field cases (diagnostic subsets, no new objective)",30);slot=w/6
for i,(n,m) in enumerate((n,m) for n in [8,20] for m in colors):
 gg=[r for r in guards if int(r["size"])==n and r["mode"]==m];tot=len({(r["field"],r["neighborhood"]) for r in gg})
 for j,guard in enumerate(["A","B"]):
  grouped=collections.defaultdict(list)
  for r in gg:
   if r["guard"]==guard:grouped[r["field"],r["neighborhood"]].append(float(r["H_min"])>float(r["unconditioned_H_min"])+1e-9)
  lost=sum(all(v) for v in grouped.values());x=left+i*slot+35+j*105;bar=h*lost/30;fig.rect(x,top+h-bar,75,bar,["#7895aa","#c62828"][j]);fig.text(x-8,top+h-bar-22,f"{lost}/{tot}",30)
 fig.text(left+i*slot+25,top+h+48,f"N{n}",31);fig.text(left+i*slot+25,top+h+90,m,31)
fig.text(75,1670,"Blue-grey A: coverage not lower and unknown length not greater than the cheapest anchor; red B also limits total linear omission.",29);fig.text(75,1720,"Counts hold for every saved anchor signature. These restrictions do not establish equal exposure or complete-route safety.",29)
for i,(m,c) in enumerate(colors.items()):fig.circle(150+i*630,970,8,c);fig.text(175+i*630,980,m.capitalize(),30)
fig.save(out,"F_PORTFOLIO_SUPPORT");fig.image.save(out/"F_PORTFOLIO_SUPPORT.png",dpi=(300,300))
fig=Figure(2400,1950,"");fig.font=font;fig.text(70,70,"Sant Antoni: original observed 2024-2025 portfolios",52)
for bi,n in enumerate([8,20]):
 for mi,m in enumerate(["driving","cycling"]):
  folder=P/f"outputs/arc/definitive/20261128T125420Z/N{n}/B10/{m}/2024-2025-observed-{m}";front=read(folder/"front.json");rr=[r for r in read(folder/"evaluated.json") if r["feasible"]];ids={r["id"] for r in front};vv=[]
  for r in sorted(front,key=lambda r:r["objectives"]):
   if not any(all(abs(a-b)<=1e-9 for a,b in zip(v,r["objectives"])) for v in vv):vv.append(r["objectives"])
  lo=[min(r["objectives"][d] for r in rr) for d in [0,1]];hi=[max(r["objectives"][d] for r in rr) for d in [0,1]]
  for d in [0,1]:delta=max(hi[d]-lo[d],abs(hi[d])*.04,.001);lo[d]-=.12*delta;hi[d]+=.12*delta
  lo[1]=max(0,lo[1]);x=175+mi*1200;y=270+bi*820;w=870;h=510;xy=lambda v:(x+w*(v[0]-lo[0])/(hi[0]-lo[0]),y+h-h*(v[1]-lo[1])/(hi[1]-lo[1]))
  fig.text(x,y-100,f"N{n} / {m}",46);fig.text(x,y-42,"Partial index (event-equivalents/year)",31);fig.line([(x,y),(x,y+h),(x+w,y+h)],"#222",3)
  for k in range(4):fig.text(x+w*k/3-30,y+h+50,f"{lo[0]+(hi[0]-lo[0])*k/3:.4g}",32);fig.text(x-155,y+h-h*k/3+10,f"{lo[1]+(hi[1]-lo[1])*k/3:.3g}",32)
  for r in rr:
   if r["id"] not in ids:fig.circle(*xy(r["objectives"]),3,"#bbbbbb")
  fig.line([xy(v) for v in vv],"#c62828",2)
  for v in vv:fig.circle(*xy(v),8,"#c62828")
  fig.text(x+130,y+h+110,"Modeled operating cost (EUR)",36)
fig.text(65,1880,"Grey: retained dominated solutions; red: nondominated vectors. Lines are discrete visual guides, not feasible interpolation.",29);fig.text(65,1925,"Instance size also changes demand and geometry; these are not causal size effects or complete-route safety comparisons.",29);fig.save(out,"F_SIZE_TRADEOFFS");fig.image.save(out/"F_SIZE_TRADEOFFS.png",dpi=(300,300));print("Rendered two submission figure pairs")
