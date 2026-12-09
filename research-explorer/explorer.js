/* Presentation only: archived scientific objectives are never recomputed. */
(async()=>{'use strict';await Promise.all([window.finalIndexReady,window.VEHICLES_GEOGRAPHY_READY]);
const $=id=>document.getElementById(id), data=window.VEHICLES_AGG, index=window.FINAL_INDEX, archive=window.VEHICLES_VIEW_ARCHIVE, viewer=$('mapviewer'), seeds=[101,202,303,404,505], budgets=[0,.01,.05,.10], colors={A:'#56646d',B:'#1a897e',C:'#d17443',weighted_sum:'#6653bb',epsilon_constraint:'#b84d83',nd:'#1b668c'};let current=null,serial=0;const recentChunks=[];
const n=(x,d=2)=>Number(x).toLocaleString('es-ES',{maximumFractionDigits:d,minimumFractionDigits:d}), med=a=>{const s=[...a].sort((a,b)=>a-b);return s.length?s.length%2?s[(s.length-1)/2]:(s[s.length/2-1]+s[s.length/2])/2:null},quant=(a,q)=>{const s=[...a].sort((a,b)=>a-b);if(!s.length)return null;const p=(s.length-1)*q,l=Math.floor(p),h=Math.ceil(p);return s[l]+(s[h]-s[l])*(p-l)},svg=(tag,attrs={},children='')=>`<${tag} ${Object.entries(attrs).map(([k,v])=>`${k}="${String(v).replaceAll('"','&quot;')}"`).join(' ')}>${children}</${tag}>`;
const cell=()=>`N${$('size').value}-${$('area').value}-${$('mode').value}`;
const rows=(b)=>data.rows.filter(r=>r.case===cell()&&r.budget===b);
const chosen=()=>+$('budget').value;
const pts=()=>current?current.fronts.filter(f=>['A','B','C'].includes(f.key.split('/').at(-1))).flatMap(f=>f.points.map(p=>({p,method:f.key.split('/').at(-1)}))):[];
const chart=(id,records,{ykey='H',yLabel='Indicador histórico H',xkey='cost',xLabel='Coste (€)',onclick=null,domain=null}={})=>{
 const el=$(id),W=760,H=460,L=83,R=25,T=30,B=65;let xx=records.map(p=>p[xkey]),yy=records.map(p=>p[ykey]);if(domain){xx=domain.map(p=>p[xkey]);yy=domain.map(p=>p[ykey])}if(!xx.length||!yy.length){el.innerHTML='<text x="60" y="100">Sin datos disponibles</text>';return}let x0=Math.min(...xx),x1=Math.max(...xx),y0=Math.min(...yy),y1=Math.max(...yy);let px=(x1-x0||1)*.08,py=(y1-y0||1)*.1;x0-=px;x1+=px;y0-=py;y1+=py;const X=x=>L+(x-x0)/(x1-x0)*(W-L-R),Y=y=>H-B-(y-y0)/(y1-y0)*(H-T-B);let h='';for(let i=0;i<5;i++){const y=T+i*(H-T-B)/4,v=y1-(y1-y0)*i/4;h+=svg('line',{x1:L,x2:W-R,y1:y,y2:y,class:'chartgrid'})+svg('text',{x:L-10,y:y+4,'text-anchor':'end',class:'axis'},n(v,2))}for(let i=0;i<5;i++){const x=L+i*(W-L-R)/4,v=x0+(x1-x0)*i/4;h+=svg('text',{x,y:H-B+22,'text-anchor':'middle',class:'axis'},n(v,2))}h+=svg('text',{x:W/2,y:H-10,'text-anchor':'middle',class:'axislabel'},xLabel)+svg('text',{transform:`translate(20 ${H/2}) rotate(-90)`,'text-anchor':'middle',class:'axislabel'},yLabel);
// Authorized visual guides: separate seed and actual optimizer provenance.
h+=window.VehiclesFrontGuides?.svg(records,X,Y,{current,caseKey:cell()})||'';
records.forEach((r,i)=>{h+=svg('circle',{cx:X(r[xkey]),cy:Y(r[ykey]),r:5,fill:colors[r.method],opacity:r.opacity??.78,class:'plotpoint',tabindex:0,'data-point':i},svg('title',{},`${({weighted_sum:'Suma ponderada',epsilon_constraint:'ε-restricción',nd:'No dominada'})[r.method]||r.method} · semilla ${r.seed} · coste ${n(r.cost)} € · H ${n(r.H,2)}`))});el.innerHTML=h;if(onclick)el.querySelectorAll('[data-point]').forEach(e=>{e.addEventListener('click',()=>onclick(records[+e.dataset.point]));e.addEventListener('keydown',v=>{if(v.key==='Enter')onclick(records[+e.dataset.point])})});};
function summary(){const r=rows(chosen());const groups={B:r.map(x=>x.B_reduction_pct).filter(Number.isFinite),C:r.map(x=>x.C_reduction_pct).filter(Number.isFinite)};let html='';for(const m of ['B','C']){const a=groups[m];html+=`<div class="metric"><small>${m==='B'?'B · mejores caminos':'C · planificación integrada'}</small><b>${a.length?n(med(a))+' %':'No disponible'}</b><small>Mediana de reducción de H · ${a.length}/5 semillas</small><span class="mini">${a.length?'Rango '+n(Math.min(...a))+' % a '+n(Math.max(...a))+' %':''}</span></div>`}const d=r.map(x=>x.C_minus_B_pp).filter(Number.isFinite);html+=`<div class="metric"><small>Ventaja emparejada de C frente a B</small><b>${d.length?n(med(d))+' pp':'No disponible'}</b><small>Mediana de diferencias por semilla, no diferencia de medianas</small></div>`;$('five-summary').innerHTML=html;
$('budget-cards').innerHTML=['B','C'].map(m=>{const a=groups[m];return `<div class="metric"><small>${m==='B'?'B · mejores caminos':'C · planificación integrada'}</small><b>${a.length?n(med(a))+' %':'Sin resultado'}</b><small>Mediana de reducción de H · ${n(chosen()*100,0)} % de presupuesto · ${a.length}/5 semillas</small></div>`}).join('')}
function boxplots(){const r=rows(chosen()),W=760,H=380,L=82,R=24,T=35,B=60;let sets=['B','C'].map(m=>r.map(x=>x[m+'_reduction_pct']).filter(Number.isFinite)),values=sets.flat();if(!values.length)return;let lo=Math.min(0,...values),hi=Math.max(0,...values),pad=(hi-lo||1)*.13;lo-=pad;hi+=pad;const Y=v=>H-B-(v-lo)/(hi-lo)*(H-T-B);let h='';for(let i=0;i<5;i++){let y=T+i*(H-T-B)/4,v=hi-(hi-lo)*i/4;h+=svg('line',{x1:L,x2:W-R,y1:y,y2:y,class:'chartgrid'})+svg('text',{x:L-10,y:y+4,'text-anchor':'end',class:'axis'},n(v)+' %')}sets.forEach((a,i)=>{if(!a.length)return;let x=i?535:280,c=colors[i?'C':'B'],q1=quant(a,.25),q3=quant(a,.75),mid=med(a);h+=svg('line',{x1:x,x2:x,y1:Y(Math.min(...a)),y2:Y(Math.max(...a)),stroke:c,'stroke-width':2})+svg('rect',{x:x-65,y:Y(q3),width:130,height:Math.max(1,Y(q1)-Y(q3)),fill:c,opacity:.2,stroke:c,'stroke-width':2})+svg('line',{x1:x-65,x2:x+65,y1:Y(mid),y2:Y(mid),stroke:c,'stroke-width':3});a.forEach((v,j)=>{h+=svg('circle',{cx:x+(j-2)*9,cy:Y(v),r:5,fill:c,opacity:.75},svg('title',{},`Semilla ${seeds[j]} · ${n(v)} %`))});h+=svg('text',{x,y:H-24,'text-anchor':'middle',class:'axislabel'},i?'C · integrada':'B · caminos')});$('boxes').innerHTML=h}
function trend(){let h='',W=760,H=350,L=83,R=24,T=24,B=58;let vals=[];const arr={};for(const m of ['B','C']){arr[m]=budgets.map(b=>med(rows(b).map(r=>r[m+'_reduction_pct']).filter(Number.isFinite)));vals.push(...arr[m].filter(Number.isFinite));}let lo=Math.min(0,...vals)-3,hi=Math.max(0,...vals)+3;const X=i=>L+i*(W-L-R)/3,Y=v=>H-B-(v-lo)/(hi-lo)*(H-T-B);for(let i=0;i<5;i++){let y=T+i*(H-T-B)/4;h+=svg('line',{x1:L,x2:W-R,y1:y,y2:y,class:'chartgrid'})+svg('text',{x:L-10,y:y+4,'text-anchor':'end',class:'axis'},n(hi-(hi-lo)*i/4)+' %')}budgets.forEach((b,i)=>h+=svg('text',{x:X(i),y:H-B+24,'text-anchor':'middle',class:'axis'},n(b*100,0)+' %'));for(const m of ['B','C']){const a=arr[m];for(let i=1;i<a.length;i++)if(a[i]!=null&&a[i-1]!=null)h+=svg('line',{x1:X(i-1),y1:Y(a[i-1]),x2:X(i),y2:Y(a[i]),stroke:colors[m],'stroke-width':3});a.forEach((v,i)=>{if(v!=null)h+=svg('circle',{cx:X(i),cy:Y(v),r:5,fill:colors[m]},svg('title',{},m+' '+n(v)+' %'))})}h+=svg('text',{x:W/2,y:H-7,'text-anchor':'middle',class:'axislabel'},'Prima máxima sobre A');$('budget-trend').innerHTML=h}
function selectPoint(r){if(!current||!r)return;const p=r.p;const key=(r.routeCase||current.case).key+'/'+(r.frontMethod||r.method);const front=archive.fronts.find(f=>f.key===key);if(!front||!front.points.some(q=>q.id===p.id))return;viewer.hidden=false;viewer.select(key,p.id);$('mapnote').textContent=`Recorrido seleccionado: ${r.method} · semilla ${r.seed||current.case.seed} · ${n(p.objectives[0])} € · H ${n(p.objectives[1],2)}. Vista inicial enfocada en clientes.`;$('selected').innerHTML=`<strong>Alternativa ${r.method}</strong><br>Coste: <b>${n(p.objectives[0])} €</b><br>Indicador H: <b>${n(p.objectives[1],2)}</b><br>Distancia: ${n(p.distance_m/1000)} km<br>Duración: ${n(p.duration_min,1)} min<br>Corredores: ${n(p.historical_linear,5)} · cruces: ${n(p.historical_nodal,5)}<br><details><summary>Valores exactos archivados</summary>C=${p.objectives[0]} EUR<br>H=${p.objectives[1]}</details><a href="#mapa">Ver mapa y tours ↓</a>`;}

const methodDescriptions={
 abc:'Comparación operativa: A minimiza solo el coste; B mantiene agrupaciones y orden de A pero optimiza caminos; C integra agrupación, orden y caminos.',
 all:'Se muestran todos los métodos archivados para esta semilla. Los métodos de búsqueda y las estrategias operativas no son categorías equivalentes.',
 weighted_sum:'Suma ponderada (WS): se optimiza una combinación de C y H para varios pesos. No recupera necesariamente todas las soluciones no convexas.',
 epsilon_constraint:'ε-restricción: se minimiza C sujeto a H ≤ ε. Solo se representan soluciones realmente archivadas; los umbrales no alcanzados no se imputan.',
 nd:'No dominadas de la unión de soluciones archivadas en esta semilla. Es una visualización comparativa; no se incorporan retrospectivamente a ningún método.',
 B:'Estrategia B: agrupaciones y orden fijados según A; se modifican los caminos.',
 C:'Estrategia C: búsqueda biobjetivo integrada de agrupación, orden y caminos.'
};
function nondominated(records){
 const sorted=[...records].sort((a,b)=>a.cost-b.cost||a.H-b.H);
 let best=Infinity;const nd=[];
 for(const r of sorted){if(r.H<best-1e-9){nd.push(r);best=r.H;}}
 return nd;
}
function comparison(){
 const box=$('method-comparison-content');if(!current)return;
 const methods=['A','B','C','weighted_sum','epsilon_constraint'];
 const titles={A:'A · Solo coste',B:'B · Caminos',C:'C · Integrada',weighted_sum:'Suma ponderada',epsilon_constraint:'ε-restricción'};
 const rows=methods.map(m=>{
  const f=current.fronts.find(f=>f.key.endsWith('/'+m));
  if(!f)return `<tr><td>${titles[m]}</td><td colspan="3">No archivado</td></tr>`;
  const valid=f.points.filter(p=>p.objectives?.length===2);
  if(!valid.length)return `<tr><th>${titles[m]}</th><td>0</td><td>—</td><td>—</td></tr>`;
  const c=Math.min(...valid.map(p=>p.objectives[0]));
  const h=Math.min(...valid.map(p=>p.objectives[1]));
  return `<tr><th>${titles[m]}</th><td>${valid.length}</td><td>${n(c)} €</td><td>${n(h,2)}</td></tr>`;
 });
 box.innerHTML=`<p>Escenario ${current.case.key}, semilla ${current.case.seed}. Los mínimos de cada columna pueden pertenecer a soluciones diferentes; las cantidades de soluciones no miden por sí solas la calidad de un método.</p><div class="table-scroll"><table><thead><tr><th>Método o estrategia</th><th>Soluciones</th><th>Menor coste (€)</th><th>Menor H</th></tr></thead><tbody>${rows.join('')}</tbody></table></div>`;
}
function draw(){
 const key=cell(),chosenSeed=$('seed').value,view=$('solution-view').value;
 const keys=chosenSeed==='all'?seeds:[+chosenSeed];let rec=[];
 const selectedMethods=view==='abc'?['A','B','C']:view==='all'?['A','B','C','weighted_sum','epsilon_constraint']:view==='nd'?['A','B','C','weighted_sum','epsilon_constraint']:[view];
 if(chosenSeed==='all'&&!['abc','B','C'].includes(view)){
  $('seed').value='101';$('method-description').textContent=methodDescriptions[view]+' Se ha seleccionado la semilla 101: las curvas de las cinco semillas solo están resumidas para A/B/C.';
  return load();
 }
 for(const seed of keys){
  for(const m of selectedMethods){
   if(['A','B','C'].includes(m)&&!$('show'+m).checked)continue;
   if(current?.case.key===key+'-'+seed&&chosenSeed!=='all'){
    const f=current.fronts.find(f=>f.key.endsWith('/'+m));
    if(f)rec.push(...f.points.map(p=>({cost:p.objectives[0],H:p.objectives[1],method:m,frontMethod:m,seed,p,opacity:.83})));
   }else if(['A','B','C'].includes(m)){
    rec.push(...data.curves.filter(r=>r.case===key&&r.seed===seed&&r.method===m).map(r=>({...r,opacity:.45})));
   }
  }
 }
 if(view==='nd')rec=nondominated(rec).map(r=>({...r,method:'nd',frontMethod:r.frontMethod}));
 rec=window.VehiclesFrontGuides.filterB(rec,{caseKey:key});
 $('plot-meta').textContent=chosenSeed==='all'?'Cinco semillas · muestra por tramos de coste':`Semilla ${chosenSeed} · ${rec.length} puntos archivados en esta vista`;
 if(!($('method-description').textContent||'').includes('Se ha seleccionado la semilla'))$('method-description').textContent=methodDescriptions[view];
 chart('pareto',rec,{onclick:r=>{
  if(current?.case.seed===r.seed&&r.p)selectPoint(r);
  else if(r.seed){
   $('seed').value=String(r.seed);load().then(()=>{
    const f=current?.fronts.find(f=>f.key.endsWith('/'+(r.frontMethod||r.method)));
    const p=f?.points.find(p=>p.id===r.id)||f?.points.find(p=>Math.abs(p.objectives[0]-r.cost)<1e-7&&Math.abs(p.objectives[1]-r.H)<1e-8);
    if(p)selectPoint({p,method:r.method,frontMethod:r.frontMethod||r.method});
   });
  }
 }});
 window.renderEpsilonEmptyState?.({view,records:rec,current,key,seed:chosenSeed});
 window.renderPublicationView?.({current,key,seed:chosenSeed,view,records:rec,selectPoint});
 summary();boxplots();trend();comparison();
}

async function load({routeOnly=false,routeRecord=null}={}){const seq=++serial,key=cell()+'-'+(routeOnly?routeRecord.seed:($('seed').value==='all'?101:$('seed').value));let c=index.cases.find(x=>x.key===key);if(!c)return;viewer.pause();viewer.hidden=true;$('mapnote').textContent='Cargando recorridos de '+key+'…';if(!window.FINAL_ROUTES[key])await new Promise((ok,no)=>{
 const script=document.createElement('script');script.src=c.chunk+'?v='+(c.source_sha256||'archived');
 let settled=false;const finish=(error)=>{if(settled)return;settled=true;clearInterval(poll);clearTimeout(timeout);script.onload=script.onerror=null;script.remove();error?no(error):ok()};
 const poll=setInterval(()=>{if(window.FINAL_ROUTES[key])finish()},40);
 const timeout=setTimeout(()=>finish(Error('Tiempo agotado cargando '+c.chunk)),20000);
 script.onerror=()=>finish(Error('No se pudo cargar '+c.chunk));
 script.onload=()=>{if(window.FINAL_ROUTES[key])finish()};
 document.head.appendChild(script);
});if(seq!==serial){if(!recentChunks.includes(key))delete window.FINAL_ROUTES[key];return}recentChunks.splice(0,recentChunks.length,...recentChunks.filter(k=>k!==key),key);while(recentChunks.length>1)delete window.FINAL_ROUTES[recentChunks.shift()];const d=window.FINAL_ROUTES[key];if(!routeOnly)current={case:c,fronts:d.fronts};archive.fronts.splice(0,archive.fronts.length,...d.fronts);archive.paths=d.paths;archive.instances=d.instances;archive.roads=window.VEHICLES_GEOGRAPHY?.[c.case.split('-')[1]]?.roads||d.roads||[];archive.boundaries=Object.fromEntries(Object.entries(window.VEHICLES_GEOGRAPHY||{}).map(([k,v])=>[k,v.boundary]));for(const inst of Object.values(archive.instances))inst.depot.name=c.case.includes('-B04-')?'Origen logístico · Estació de França':'Origen logístico · Mercat del Ninot';const scope=viewer.q('[data-control=scope]');scope.replaceChildren(...archive.fronts.map(f=>new Option(f.field,f.kind)));const sizes=viewer.q('[data-control=size]');if(![...sizes.options].some(o=>o.value==='50'))sizes.add(new Option('50','50'));if(routeOnly){const f=d.fronts.find(f=>f.key.endsWith('/'+(routeRecord.frontMethod||routeRecord.method))),p=f?.points.find(p=>p.id===routeRecord.p.id&&p.physical===routeRecord.p.physical);if(!p)throw Error('Solución o geometría no archivada en su ejecución de origen');selectPoint({...routeRecord,p,routeCase:c});return;}draw();
 const initial=archive.fronts.find(f=>f.key.endsWith('/A'))||archive.fronts.find(f=>f.points?.length);
 if(!window.VehiclesSelection&&initial?.points?.length){
   const p=initial.points[0];
   if(viewer.select(initial.key,p.id)){
     viewer.hidden=false;
     $('mapnote').textContent='Mapa inicial: recorrido real archivado de A. Selecciona un punto del gráfico para cambiarlo.';
   }
 }else $('mapnote').textContent='No hay geometrías archivadas para este escenario.';
}
window.VehiclesSelectArchivedPoint=r=>load({routeOnly:true,routeRecord:r});
$('show-compare').onclick=()=>{$('method-comparison').hidden=false;comparison();};$('close-compare').onclick=()=>{$('method-comparison').hidden=true;};
for(const id of ['size','area','mode','seed'])$(id).onchange=()=>load().catch(e=>{$('mapnote').textContent='Error: '+e.message});for(const id of ['showA','showB','showC','budget','solution-view'])$(id).onchange=()=>{try{draw()}catch(e){console.error(e);$('mapnote').textContent='Error en gráficos: '+e.message}};await load().catch(e=>{console.error(e);$('mapnote').textContent='No se pudieron cargar los datos: '+e.message;});
})();
