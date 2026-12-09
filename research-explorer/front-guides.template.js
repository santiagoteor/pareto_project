/* Visual guides only. Archived objective values and metrics are never modified. */
(()=>{'use strict';const sources=/*__MEMBERSHIP__*/;const bFronts=/*__B_FRONTS__*/;const bSets=new Map(Object.entries(bFronts).map(([k,v])=>[k,new Set(v)]));
function strict(records){const a=[...records].sort((p,q)=>p.cost-q.cost||p.H-q.H),keep=new Set();let best=Infinity;for(let i=0;i<a.length;){let j=i;while(j<a.length&&a[j].cost===a[i].cost)j++;const h=a[i].H;if(h<best)for(let k=i;k<j;k++)if(a[k].H===h)keep.add(a[k]);best=Math.min(best,h);i=j}return records.filter(p=>keep.has(p))}
function filterB(records,{caseKey=''}={}){const fallback=new Map();return records.filter(r=>{if((r.frontMethod||r.method)!=='B')return true;const known=bSets.get(caseKey+'|'+r.seed);if(known)return known.has(r.p?.id||r.id);if(!fallback.has(r.seed))fallback.set(r.seed,new Set(strict(records.filter(q=>(q.frontMethod||q.method)==='B'&&q.seed===r.seed))));return fallback.get(r.seed).has(r)})}
function nondominated(records){
 const a=records.filter(p=>Number.isFinite(p.cost)&&Number.isFinite(p.H)).sort((p,q)=>p.cost-q.cost||p.H-q.H),cs=a.map(p=>p.cost),mins=[];let best=Infinity;
 for(const p of a){best=Math.min(best,p.H);mins.push(best)}
 const bound=(x,right)=>{let l=0,h=cs.length;while(l<h){const m=(l+h)>>1;if(cs[m]<x||(right&&cs[m]===x))l=m+1;else h=m}return l-1};
 const out=[];for(const p of a){const i=bound(p.cost-1e-9,false),j=bound(p.cost+1e-9,true);if(i>=0&&mins[i]<=p.H+1e-9)continue;if(j>=0&&mins[j]<p.H-1e-9)continue;const q=out.at(-1);if(q&&Math.abs(q.cost-p.cost)<=1e-9&&Math.abs(q.H-p.H)<=1e-9)continue;out.push(p)}return out;
}
function series(records,{current=null,caseKey=''}={}){
 const groups=new Map(),membership=new Map();
 if(current)for(const m of ['weighted_sum','epsilon_constraint']){const f=current.fronts.find(f=>f.key.endsWith('/'+m));for(const p of f?.points||[]){for(const id of [p.id,p.physical].filter(Boolean)){if(!membership.has(id))membership.set(id,new Set());membership.get(id).add(m)}}}
 for(const r of records){const m=r.frontMethod||r.method;let methods=[];
  if(['A','B','weighted_sum','epsilon_constraint','exact'].includes(m))methods=[m];
  else if(m==='C'){const p=r.p||r;if(current&&Number(r.seed)===Number(current.case.seed))methods=[...(membership.get(p.physical)||membership.get(p.id)||[])];else methods=sources[caseKey+'|'+r.seed+'|'+r.id]||[];}
  for(const method of methods){const key=caseKey+'|'+r.seed+'|'+method;if(!groups.has(key))groups.set(key,{method,seed:r.seed,points:[]});groups.get(key).points.push(r)}
 }
 return [...groups.values()].map(g=>({...g,points:nondominated(g.points)})).filter(g=>g.points.length>1);
}
function svg(records,X,Y,context={}){return series(records,context).map(g=>{const color={A:'#56646d',B:'#009e73',weighted_sum:'#0072b2',epsilon_constraint:'#0072b2',exact:'#56646d'}[g.method],dash=g.method==='epsilon_constraint'?' stroke-dasharray="3 3"':g.method==='exact'?' stroke-dasharray="1 3"':'';return `<path data-front-guide="1" data-method="${g.method}" data-seed="${g.seed}" d="${g.points.map((p,i)=>(i?'L':'M')+X(p.cost).toFixed(6)+' '+Y(p.H).toFixed(6)).join(' ')}" fill="none" stroke="${color}" stroke-width="0.8" opacity="0.7"${dash}><title>Guía visual · ${g.method} · semilla ${g.seed}. Alternativas discretas; no representa soluciones intermedias factibles.</title></path>`}).join('')}
window.VehiclesFrontGuides={nondominated,series,svg,strict,filterB};})();
