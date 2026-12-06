'use strict';
const DATA=JSON.parse(document.getElementById('research-data').textContent);
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=(n,d=2)=>n==null?'No disponible':Number(n).toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d});
const AREAS={B04:'Ribera',B08:'Antiga Esquerra',B10:'Sant Antoni'};
const FULL_AREAS={B04:'Sant Pere, Santa Caterina i la Ribera',B08:'l’Antiga Esquerra de l’Eixample',B10:'Sant Antoni'};
const palette=()=>{const s=getComputedStyle(document.body);return Object.fromEntries(['green','coral','ink','subtle','line','surface','green-wash','paper','muted'].map(x=>[x,s.getPropertyValue('--'+x).trim()]));};
const date=new Date(window.COMBINED_ARCHIVE?.generated||DATA.generated).toLocaleString('es-ES',{dateStyle:'medium',timeStyle:'short',timeZone:'Europe/Paris'});
$('#snapshot-date').textContent='Resultados actualizados: '+date+' CET';
if($('#pilot-status')){const cases=Object.values(window.COMBINED_ARCHIVE?.current_cases||{});$('#pilot-status').textContent='Piloto N8: '+cases.filter(c=>c.size===8&&c.complete).length+'/9 configuraciones completadas';}

let area='B08',selectedPoint=null,currentFront=null,mapView={x:0,y:0,k:1},animation=null;
const svgText=(x,y,t,extra='')=>`<text x="${x}" y="${y}" ${extra}>${esc(t)}</text>`;
function download(name,data,type='text/plain'){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}

// Documents are escaped before rendering; no external Markdown library or remote requests.
const titles={manuscript:'Manuscrito científico · texto original en inglés',charter:'Objetivos y alcance científico',gap:'Antecedentes y contribución científica',decisions:'Criterios y alternativas metodológicas','visit-followup':'Visitas a intersecciones','parallel-work':'Evaluación del indicador histórico'};
function renderMarkdown(text){
 const lines=text.split(/\r?\n/),out=[];let paragraph=[];
 const inline=t=>esc(t).replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>');
 const flush=()=>{if(paragraph.length){out.push('<p>'+inline(paragraph.join('\n'))+'</p>');paragraph=[];}};
 const cells=line=>line.trim().replace(/^\||\|$/g,'').split('|').map(c=>c.trim());
 for(let i=0;i<lines.length;i++){
  const line=lines[i];
  if(line.startsWith('```')){flush();const code=[];while(++i<lines.length&&!lines[i].startsWith('```'))code.push(lines[i]);out.push('<pre>'+esc(code.join('\n'))+'</pre>');continue;}
  const heading=line.match(/^(#{1,6})\s+(.*)$/);
  if(heading){flush();const level=Math.min(3,heading[1].length);out.push(`<h${level}>${inline(heading[2].replace(/\s*\{#[^}]+\}\s*$/,''))}</h${level}>`);continue;}
  if(line.trim().startsWith('|')&&i+1<lines.length&&/^\s*\|?[\s:|\-]+\|\s*$/.test(lines[i+1])){
   flush();const headers=cells(line);i+=2;const rows=[];
   while(i<lines.length&&lines[i].trim().startsWith('|')){rows.push(cells(lines[i]));i++;}i--;
   out.push('<div class="table-scroll"><table><thead><tr>'+headers.map(c=>'<th scope="col">'+inline(c)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+inline(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>');continue;
  }
  if(!line.trim()){flush();continue;}paragraph.push(line);
 }
 flush();return out.join('');
}

function openDocument(key){let text=SCIENTIFIC_NOTES[key];if(key==='decisions')text='# Criterios y alternativas metodológicas\n\n'+PROPOSALS.map(p=>'## '+p.title+'\nEstado: '+p.status+'\n'+p.meaning+'\n'+p.limit).join('\n\n');if(key==='charter'){const raw=DATA.docs.charter;text=raw.slice(raw.indexOf('## Purpose'),raw.indexOf('## Revisable'));}if(key==='gap'){const raw=DATA.docs.gap;text=raw.split('Original Claude assessments')[0].replace('Stable citation keys and the sole references.bib are in the editorial paper/ directory; no second bibliography is maintained here.','');}if(!text)text=DATA.docs[key]||'Fuente científica no disponible en esta exportación.';$('#document-title').textContent=titles[key]||'Documentación científica';$('#document-body').innerHTML=renderMarkdown(text);$('#document-dialog').showModal();$('#document-body').parentElement.scrollTop=0;}

$$('.doc').forEach(b=>b.addEventListener('click',()=>openDocument(b.dataset.doc)));
$('#document-close').onclick=()=>$('#document-dialog').close();
$('#document-dialog').addEventListener('click',e=>{if(e.target===$('#document-dialog')){const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close();}});

$('#theme-toggle').onclick=()=>{document.body.classList.toggle('dark');redraw();};
$('#menu-toggle').onclick=()=>{const open=$('.sidebar').classList.toggle('open');$('#menu-toggle').setAttribute('aria-expanded',String(open));};
$$('nav a').forEach(a=>a.onclick=()=>{$('.sidebar').classList.remove('open');$('#menu-toggle').setAttribute('aria-expanded','false');});
const observer=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){$$('nav a').forEach(a=>a.classList.toggle('active',a.getAttribute('href')==='#'+e.target.id));}},{rootMargin:'-8% 0px -65% 0px'});
$$('main>section[id]').forEach(s=>observer.observe(s));
function tooltip(e,text){const t=$('#tooltip');t.textContent=text;t.style.display='block';t.style.left=Math.min(e.clientX+12,innerWidth-290)+'px';t.style.top=Math.min(e.clientY+15,innerHeight-100)+'px';}
document.addEventListener('pointermove',e=>{const t=e.target.closest('[data-tip]');if(t)tooltip(e,t.dataset.tip);else $('#tooltip').style.display='none';});
document.addEventListener('scroll',()=>$('#tooltip').style.display='none',{passive:true});

function fitSvgLabels(svg,pixels=13){
 const r=svg.getBoundingClientRect(),v=svg.viewBox.baseVal;
 if(!r.width||!r.height||!v.width||!v.height)return;
 const scale=Math.min(r.width/v.width,r.height/v.height);
 svg.querySelectorAll('text').forEach(t=>t.style.fontSize=(pixels/scale)+'px');
}
// Offline maps: actual WGS84 vertices, local equirectangular display, no basemap/CDN.
function rings(geo){return geo.type==='MultiPolygon'?geo.coordinates.flatMap(p=>p):geo.coordinates;}
function projector(coords,w,h,pad=35){const lat=41.385*Math.PI/180;const xy=c=>[c[0]*Math.cos(lat)*111195,c[1]*111195];const points=coords.map(xy),xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);const minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);const scale=Math.min((w-pad*2)/Math.max(1,maxX-minX),(h-pad*2)/Math.max(1,maxY-minY));return c=>{const p=xy(c);return [w/2+(p[0]-(minX+maxX)/2)*scale,h/2-(p[1]-(minY+maxY)/2)*scale];};}
const pathD=(coords,xy)=>coords.map((c,i)=>(i?'L':'M')+xy(c).map(v=>v.toFixed(2)).join(',')).join(' ');
const PIPELINE=[
 ['Registros','Identificación y agregación de accidentes','Vehículos y personas se agregan primero por año+expediente. Un mismo evento puede participar en grupos motorizado, ciclista y peatonal sin duplicarse dentro de cada uno.','No se hace una unión muchos-a-muchos. Las lesiones no se atribuyen a todos los vehículos.'],
 ['Espacio','Asociación espacial y evidencia física','La representación física U2 conserva corredores, cruces, linaje OSM y nivel. Las correspondencias OSRM pueden ser confirmadas, contextuales, ambiguas o ausentes.','Participación modal y proximidad geométrica no determinan la instalación real. Los contornos de áreas no se convierten en ejes.'],
 ['Historia','Estimación de coeficientes históricos','El estimador candidato SPF–EB proporciona tasas de corredores y cruces físicos para el indicador combinado.','Longitud×años no es tráfico. Unidades y validación dependen de la familia. Los eventos inciertos no se reparten automáticamente.'],
 ['Caminos OD','Adquisición de caminos y cálculo de costes','OSRM prepara alternativas físicas dirigidas con distintos pesos. Las mismas geometrías pueden reutilizarse entre representaciones.','Cambiar el peso histórico no altera artificialmente duración ni costes. No se fuerza un númeroK de caminos distintos.'],
 ['Planes','Construcción y mejora de planes de reparto','BR-CWS/ILS de GLIMS modifica tours y secuencias. El adaptador añade selección de caminos, ponderación y búsqueda con ε.','Capacidad, duración, servicio, continuidad y entregas se verifican. La DP conjunta conserva estados de continuidad; su adopción definitiva requiere el contraste focal del piloto.'],
 ['Pareto','Archivo Pareto y evaluación de resultados','Se conservan alternativas no dominadas y se examinan primas de coste, cambios de orden y soporte. Robustez y controles comunes califican la interpretación.','Frentes condicionados al catálogo adquirido y al soporte validado. No certifican óptimos globales ni reducción real de accidentes.']
];
function showStage(i){$$('#pipeline button').forEach((b,j)=>{b.classList.toggle('active',i===j);b.setAttribute('aria-pressed',String(i===j));});const s=PIPELINE[i];$('#pipeline-detail').innerHTML=`<h3>${s[1]}</h3><p>${s[2]}</p><details class="local-detail"><summary>Detalle técnico de esta etapa</summary><p>${s[3]}</p></details>`;}

$('#pipeline').innerHTML=PIPELINE.map((s,i)=>`<button data-stage="${i}"><span>ETAPA${i+1}</span>${s[0]}</button>`).join('');$$('#pipeline button').forEach((b,i)=>b.onclick=()=>showStage(i));showStage(0);
$('#glossary').innerHTML=GLOSSARY.map(([a,b])=>`<details><summary>${a}</summary><p>${b}</p></details>`).join('');

// Learning labs: explicitly illustrative, no scientific campaign calls.
$$('[data-lab]').forEach(b=>b.onclick=()=>{$$('[data-lab]').forEach(x=>x.setAttribute('aria-selected',String(x===b)));$$('.lab-panel').forEach(x=>x.hidden=x.id!=='lab-'+b.dataset.lab);if(b.dataset.lab!=='tradeoff'&&animation){clearInterval(animation);animation=null;$('#toy-animate').textContent='Recorrer los pesos';}renderLabs();});
function renderCounts(){const n=+$('#count-n').value,L=+$('#count-l').value,T=+$('#count-t').value,r=+$('#count-r').value,c=palette();$('#n-label').textContent=n;$('#l-label').textContent=L+' m';$('#t-label').textContent=T+' años';$('#r-label').textContent=r;const rate=n/(L/1000*T);$('#count-rate').textContent=fmt(rate,2);$('#count-explain').innerHTML=`Una pasada completa aporta <b>${fmt(n/T,2)} equivalentes de eventos/año</b>. ${r} pasada${r===1?'':'s'} aporta${r===1?'':'n'} <b>${fmt(r*n/T,2)}</b>. No son accidentes distintos que «encontrará» el repartidor.`;$('#count-drawing').innerHTML=`<path d="M25 105H430" stroke="${c.line}" stroke-width="24"/><path d="M25 105H430" stroke="${c.green}" stroke-width="2"/>`+Array.from({length:n},(_,i)=>`<circle cx="${35+(i*137%370)}" cy="${65+(i%2)*15}" r="4" fill="${c.coral}"/>`).join('')+svgText(25,145,'Corredor hipotético de '+L+' m','font-size="16"');}
function poisson(mu,n){let p=Math.exp(-mu);for(let i=1;i<=n;i++)p*=mu/i;return p;}
function nb(mu,s,n){let p=Math.pow(s/(s+mu),s);for(let i=1;i<=n;i++)p*=(s+i-1)/i*mu/(s+mu);return p;}
function renderBayes(){const mu=+$('#model-mu').value,s=+$('#model-shape').value,n=+$('#eb-n').value,c=palette();$('#mu-label').textContent=fmt(mu,0);$('#shape-label').textContent=fmt(s,1)+' · k='+fmt(1/s,3);$('#eb-label').textContent=n;const ps=Array.from({length:41},(_,i)=>poisson(mu,i)),ns=Array.from({length:41},(_,i)=>nb(mu,s,i)),max=Math.max(...ps,...ns)*1.15;let h='';for(let i=0;i<41;i++){const x=40+i*10;h+=`<rect x="${x}" y="${205-ps[i]/max*165}" width="4" height="${ps[i]/max*165}" fill="${c.green}"/><rect x="${x+4}" y="${205-ns[i]/max*165}" width="4" height="${ns[i]/max*165}" fill="${c.coral}"/>`;}for(const i of [0,10,20,30,40])h+=svgText(40+i*10,225,i,'font-size="16"');h+=svgText(40,20,'VarPoisson='+fmt(mu,1)+' · VarNB='+fmt(mu+mu*mu/s,1),'font-size="17"')+svgText(220,250,'Recuento n','font-size="16"');$('#distribution').innerHTML=h;$('#eb-explain').innerHTML=`<p><b>Ejemplo Gamma–Poisson:</b> posterior medio ${fmt((n+2)/1.6,2)} eventos/km/año, frente a ${fmt(n/.6,2)}observados y media previa2. Con N=0 el suavizado es positivo; eso no es una probabilidad.</p>`;}
const TOY=[{id:'A',c:10,h:9},{id:'B',c:11,h:6},{id:'C',c:12.5,h:5.5},{id:'D',c:14,h:2},{id:'E',c:16,h:1},{id:'F',c:15,h:5}];
const toyND=TOY.filter(p=>!TOY.some(q=>q.c<=p.c&&q.h<=p.h&&(q.c<p.c||q.h<p.h)));
function renderToy(){const a=+$('#toy-alpha').value,e=+$('#toy-epsilon').value,c=palette(),weighted=[...TOY].sort((p,q)=>((1-a)*(p.c-10)/6+a*(p.h-1)/8)-((1-a)*(q.c-10)/6+a*(q.h-1)/8))[0],feasible=TOY.filter(p=>p.h<=e+1e-9),eps=[...feasible].sort((p,q)=>p.c-q.c)[0];$('#alpha-label').textContent=fmt(a,2);$('#epsilon-label').textContent=fmt(e,1);const xy=p=>[65+(p.c-9)/8*395,260-(p.h)/10*225];let h=`<path d="M65 25V260H465" fill="none" stroke="${c.subtle}"/>`;const y=xy({c:9,h:e})[1];h+=`<path d="M65 ${y}H465" stroke="${c.coral}" stroke-dasharray="5 4"/>`+svgText(430,y-8,'ε','font-size="15"');for(const p of TOY){const [x,y]=xy(p),isND=toyND.includes(p);h+=`<circle cx="${x}" cy="${y}" r="${p===weighted?9:6}" fill="${isND?c.green:c.muted}" stroke="${p===eps?c.coral:c.surface}" stroke-width="${p===eps?4:1}"/>`+svgText(x+12,y-10,p.id,'font-size="17"');}h+=svgText(70,285,'Coste didáctico','font-size="16"')+svgText(18,30,'H','font-size="17"');$('#toy-plot').innerHTML=h;$('#toy-explain').innerHTML=`Suma ponderada: <b>${weighted.id}</b>. Menor coste que satisface ε: <b>${eps?eps.id:'ninguno'}</b>.<p class="micro">C es no dominado, pero está en una parte no convexa y no lo selecciona la ponderación lineal. F es dominado. El aro coral marca la selección ε; el tamaño mayor marca la ponderada.</p>`;}
$('#toy-animate').onclick=()=>{if(animation){clearInterval(animation);animation=null;$('#toy-animate').textContent='Recorrer los pesos';return;}$('#toy-animate').textContent='Detener animación';$('#toy-alpha').value=0;renderToy();animation=setInterval(()=>{const v=+$('#toy-alpha').value;if(v>=1){clearInterval(animation);animation=null;$('#toy-animate').textContent='Recorrer los pesos';return;}$('#toy-alpha').value=Math.min(1,v+.02);renderToy();},100);};
const SEARCH_TEXT=['Construcción: los savings favorecen unir servicios cuando reduce el criterio guía, con aleatorización sesgada. La demanda y los recursos delimitan los tours.','Secuencia: una vecindad puede reordenar clientes o reasignarlos entre tours. Un cambio de orden no garantiza un cambio factible.','Caminos: manteniendo las paradas, puede elegirse otra secuencia física OD existente. El esquema rojo muestra una alternativa, no un desvío calculado.','Certificación: se conserva el camino elegido y se comprueban continuidad, capacidad, servicio y duración. No se sustituye por la ruta OSRM por defecto.'];
let searchStep=0;
function renderSearch(){const c=palette(),pts=[[70,220],[160,80],[300,70],[410,180],[260,250]],order=searchStep===1?[0,2,1,3,4,0]:[0,1,2,3,4,0];let d=order.map((n,i)=>(i?'L':'M')+pts[n]).join(' '),h=`<path d="${d}" fill="none" stroke="${c.green}" stroke-width="3"/>`;if(searchStep===2)h+=`<path d="M160 80Q220 170 300 70" fill="none" stroke="${c.coral}" stroke-width="4"/>`;pts.forEach(([x,y],i)=>h+=`<circle cx="${x}" cy="${y}" r="${i?15:20}" fill="${i?c.surface:c.green}" stroke="${c.green}" stroke-width="2"/><text x="${x}" y="${y+4}" text-anchor="middle" font-size="17" style="fill:${i?c.ink:c.surface}">${i||'H'}</text>`);if(searchStep===3)h+=svgText(200,310,'Restricciones verificadas en el modelo','font-size="17"');$('#search-drawing').innerHTML=h;$('#search-explain').innerHTML='<p>'+SEARCH_TEXT[searchStep]+'</p>';}
$$('[data-step]').forEach(b=>b.onclick=()=>{searchStep=+b.dataset.step;$$('[data-step]').forEach(x=>x.classList.toggle('active',x===b));renderSearch();});
function renderLabs(){renderCounts();renderBayes();renderToy();renderSearch();['count-drawing','distribution','toy-plot','search-drawing'].forEach(id=>fitSvgLabels(document.getElementById(id),13));}
$$('.lab-panel input').forEach(x=>x.oninput=renderLabs);

// Only sealed replay-certified results; cohorts and method provenance come from the exporter.
let mainChart=null;
function selectedCase(){return window.COMBINED_ARCHIVE?.current_cases?.[`${+$('#plot-size').value}|${$('#plot-area').value}|${$('#plot-mode').value}`]||null;}
function caseFront(kind){const c=selectedCase();return c?(window.COMBINED_ARCHIVE.fronts||[]).find(f=>f.instance_key===c.key&&f.kind===kind&&f.validated):null;}
function renderPlot(){
 const size=+$('#plot-size').value,a=$('#plot-area').value,mode=$('#plot-mode').value,c=selectedCase();
 const exact=caseFront('combined/exact'),weighted=caseFront('combined/dp/weighted_sum'),epsilon=caseFront('combined/dp/epsilon_constraint');
 const union=caseFront('combined/dp/union'),selector=$('#front-view');
 const available={auto:true,exact:!!exact,union:!!union,weighted:!!weighted,epsilon:!!epsilon,both:!!weighted&&!!epsilon};
 for(const o of selector.options)o.disabled=!available[o.value];
 if(!available[selector.value])selector.value='auto';
 const view=selector.value,base=exact||union||weighted||epsilon||null;
 currentFront=({exact,union,weighted,epsilon,both:union||base,auto:base})[view]||null;
 const points=currentFront?.points||[],label=view==='both'?'Comparación de métodos':currentFront===exact?'Referencia exacta · dominio adquirido':currentFront===weighted?'Suma ponderada + DP':currentFront===epsilon?'ε-restricción + DP':'Unión no dominada heurística';
 const series=[];
 const add=(f,id,label,color,shape)=>{if(f)series.push({id,label,color,shape,points:f.points,routeKey:f.key});};
 if(view==='both'){add(weighted,'weighted_sum','Suma ponderada + DP','#0072B2','circle');add(epsilon,'epsilon_constraint','ε-restricción + DP','#D55E00','square');}
 else if(currentFront===weighted)add(weighted,'weighted_sum',label,'#0072B2','circle');
 else if(currentFront===epsilon)add(epsilon,'epsilon_constraint',label,'#D55E00','square');
 else add(currentFront,currentFront===exact?'exact':'union',label,'#007A5A','diamond');
 $('#method-scope').textContent=(view==='both'?'Presupuesto, alternativas rápidas y CSV: unión no dominada. Seleccione un punto para ver su recorrido. ':'')+((view==='epsilon'||view==='both')?'ε: descubrimientos operacionalmente factibles; no todos satisfacen el límite ε de su ejecución.':'');
 $('#plot-case-label').textContent=`N${size} · ${AREAS[a]} · ${mode} · 2024–2025 · ${c?.complete?'Piloto validado':c?.exact_validated?'Referencia exacta validada; comparación heurística incompleta':c?.status==='validated_partial_budget'?'Portafolio parcial certificado; límite de cómputo':c?.status==='blocked'?'Configuración bloqueada':'Configuración pendiente'}`;
 if(!mainChart)mainChart=new ScientificParetoPlot($('#real-plot'));
 mainChart.set({key:(currentFront?.key||`pending-${size}-${a}-${mode}`)+'|'+view,series,domainPoints:[...(exact?.points||[]),...(weighted?.points||[]),...(epsilon?.points||[])],title:points.length?label:'Resultado no disponible',filename:`vehicles-N${size}-${a}-${mode}`,yLabel:'H combinado · equivalentes de eventos/año',onSelect:g=>showWitnesses(g)});
 $('#download-front').disabled=!points.length;$('#budget').disabled=!points.length;
 const exactN=exact?ParetoMath.groups([{points:exact.points}]).length:0;
 const recovered=f=>exact&&f?ParetoMath.groups([{points:exact.points.filter(p=>f.points.some(q=>ParetoMath.equal(p.objectives,q.objectives)))}]).length:null;
 $('#plot-caption').textContent=points.length?`${exact?'Referencia exacta: '+exactN+' vectores. ':''}${weighted?'Suma ponderada: '+(exact?recovered(weighted)+'/'+exactN+' vectores exactos recuperados. ':'disponible. '):'Suma ponderada aún no disponible. '}${epsilon?'ε-restricción: '+(exact?recovered(epsilon)+'/'+exactN+' recuperados. ':'disponible. '):'ε-restricción aún no disponible. '}No se interpola entre soluciones ni se atribuye optimalidad a toda la red.`:(c?.block_reason||'No hay resultados validados para esta instancia. Las campañas anteriores se conservan en el archivo experimental.');
 const archive=window.COMBINED_ARCHIVE, cases=Object.values(archive?.current_cases||{});$('#pilot-status').textContent=`Piloto · N8: ${cases.filter(c=>c.size===8&&c.complete).length}/9 · N20: ${cases.filter(c=>c.size===20&&c.complete).length}/9 · N50: ${cases.filter(c=>c.size===50&&c.complete).length}/9 · Exportación: ${archive?.generated?new Date(archive.generated).toLocaleString('es-ES'):'no disponible'}`;
 $('#result-provenance').textContent=currentFront?`Ejecución: ${c.run} · Instancia común: ${currentFront.instance_sha256.slice(0,12)} · ${window.COMBINED_ARCHIVE.instances[currentFront.instance_key]?.packages??'—'} paquetes · semilla de optimización ${(currentFront.seeds||[]).join(', ')||'no aplicable a la referencia exacta'} · ${currentFront.scientific_status==='validated_pilot'?'piloto validado':'ejecución parcial validada por componente'}. El H utiliza tasas modales SPF–EB; las aproximaciones espaciales se indican por solución.`:'Configuración sin resultado; no se sustituye por otro escenario.';
 $('#point-panel').innerHTML='<h3>Detalle de la solución seleccionada</h3><p>Seleccione un vector disponible.</p>';
 const viewer=$('#main-route-viewer');viewer.hidden=!points.length;if(!points.length){viewer.pause?.();$('#representative-solutions').innerHTML='';}
 else{$('#representative-solutions').innerHTML=currentFront.representatives.map(r=>{const p=points.find(p=>p.id===r.id);if(!p)return '';return `<button type="button" class="solution-card" aria-pressed="false" data-main-solution="${esc(r.id)}"><span class="solution-role">${({minimum_cost:'Mínimo coste',intermediate:'Compromiso',minimum_index:'Mínimo H'})[r.role]}</span><strong>${fmt(p.objectives[0],3)} €</strong><span>H = ${fmt(p.objectives[1],6)}</span><small>${({minimum_cost:'Prioridad económica',intermediate:'Equilibrio entre objetivos',minimum_index:'Prioridad al indicador histórico'})[r.role]}</small></button>`;}).join('');$$('[data-main-solution]').forEach(b=>b.onclick=()=>showPoint(currentFront.points.find(p=>p.id===b.dataset.mainSolution)));}
 const min=points.length?Math.min(...points.map(p=>p.objectives[0])):0,max=points.length?Math.max(...points.map(p=>p.objectives[0])):0;$('#budget').max=min>0?Math.ceil((max/min-1)*1000)/10:0;$('#budget').value=0;updateBudget();if(points.length)showPoint([...points].sort((a,b)=>a.objectives[0]-b.objectives[0]||a.objectives[1]-b.objectives[1])[0]);
}
function showPoint(p,front=currentFront){if(!p||!front)return;$$('[data-main-solution]').forEach(b=>b.setAttribute('aria-pressed',String(front===currentFront&&b.dataset.mainSolution===String(p.id))));const gi=mainChart?.groups?.findIndex(g=>ParetoMath.equal(g.objectives,p.objectives));$$('#real-plot [data-pareto-point]').forEach(m=>m.setAttribute('aria-pressed',String(+m.dataset.paretoPoint===gi)));if(gi>=0)mainChart.selected=gi;const a=p.spatial_approximation;$('#point-panel').innerHTML=`<h3>Detalle de la solución seleccionada</h3><div class="point-cost">${fmt(p.objectives[0],3)} €</div><div class="point-H">H = ${fmt(p.objectives[1],6)}</div><p>Corredores: ${fmt(p.historical_linear,6)}<br>Intersecciones: ${fmt(p.historical_nodal,6)}</p><p>${fmt(p.distance_m/1000,3)} km · ${fmt(p.duration_min,1)} min · ${p.tours.length} tours</p>${a?`<details><summary>Contribución espacial aproximada</summary><p>${fmt(a.approximated_corridor_m,1)} m de corredor · H lineal aproximado ${fmt(a.linear_approximate_H,6)}.<br>${fmt(a.approximated_intersection_m,1)} m de pertenencia a intersecciones aproximada. La contribución nodal de episodios mixtos se conserva separada.</p></details>`:''}<div id="coincident-witnesses"></div>`;$('#main-route-viewer').select(front.key,p.id);}
function showWitnesses(g){const members=g.members.filter((m,i,arr)=>arr.findIndex(q=>q.point.id===m.point.id&&q.series.routeKey===m.series.routeKey)===i),first=members.find(m=>m.series.id==='exact')||members[0];const front=window.COMBINED_ARCHIVE.fronts.find(f=>f.key===first.series.routeKey)||currentFront;showPoint(first.point,front);if(members.length>1){$('#coincident-witnesses').innerHTML='<p class="micro">Métodos y recorridos asociados al mismo vector:</p>'+members.map((m,i)=>`<button class="link-button" data-witness="${i}">${esc(m.series.label)} · recorrido ${i+1}</button>`).join('');$$('[data-witness]').forEach(b=>b.onclick=()=>{const m=members[+b.dataset.witness];$('#main-route-viewer').select(m.series.routeKey,m.point.id);});}}
function updateBudget(){const points=currentFront?.points||[],b=+$('#budget').value;if(!points.length){$('#budget-label').textContent='—';$('#budget-result').textContent='Disponible cuando haya un frente validado.';return;}const base=[...points].sort((a,b)=>a.objectives[0]-b.objectives[0]||a.objectives[1]-b.objectives[1])[0],c=base.objectives[0],h=base.objectives[1];const best=points.filter(p=>p.objectives[0]<=c*(1+b/100)+1e-9).sort((a,b)=>a.objectives[1]-b.objectives[1]||a.objectives[0]-b.objectives[0])[0];$('#budget-label').textContent=c>0?'+'+fmt(b,1)+' %':'No definido';$('#budget-result').textContent=`Dentro de ${fmt(c*(1+b/100),3)} €: coste ${fmt(best.objectives[0],3)} € · H ${fmt(best.objectives[1],6)}${h>0?' · variación de H '+fmt((best.objectives[1]/h-1)*100,2)+' %':''}`;showPoint(best);}
$$('.filters select').forEach(x=>x.onchange=renderPlot);$('#front-view').onchange=renderPlot;$('#budget').oninput=updateBudget;
$('#download-front').onclick=()=>{if(currentFront)download('vehicles-pareto-validado.csv','solution,cost_eur,H_combined,H_corridor,H_intersection,distance_m,duration_min\n'+currentFront.points.map(p=>[JSON.stringify(String(p.id)),...p.objectives,p.historical_linear,p.historical_nodal,p.distance_m,p.duration_min].join(',')).join('\n'),'text/csv');};

function renderReferences(){const term=$('#reference-search').value.toLowerCase();const refs=DATA.references.filter(r=>JSON.stringify(r).toLowerCase().includes(term));$('#references').innerHTML=refs.map(r=>{let url=r.doi?'https://doi.org/'+r.doi:(r.sources||[])[0];if(!/^https?:\/\//.test(url||''))url=null;return `<article class="reference"><span class="reference-key">${esc(r.id)}</span><div><h4>${esc(r.title)}</h4><p>${esc((r.authors||[]).join('; '))} · ${esc(r.year)} · ${esc(r.venue||'Fuente primaria')}</p>${url?`<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(r.doi||'Consultar fuente original')}</a>`:''}<details><summary>Estado de lectura: ${esc(r.reading_status||'Ver registro')}</summary><p>${esc(r.consulted_content||'Consultar registro bibliográfico.')}<br>${esc(r.relevance_and_limit||'')}</p></details></div></article>`;}).join('');}
$('#reference-search').oninput=renderReferences;
$('#source-summary').textContent='Fuentes: datos municipales de Open Data BCN, red OpenStreetMap y literatura citada. Los gráficos y las geometrías proceden de resultados archivados; las fechas indican su corte. La trazabilidad técnica completa se conserva en la documentación del repositorio.';
$('#source-list').innerHTML='';
$('#download-sources').onclick=()=>download('vehicles-explorer-sources.json',JSON.stringify({generated:DATA.generated,commit:DATA.commit,sources:DATA.sources},null,2),'application/json');
function redraw(){renderLabs();renderPlot();}
redraw();renderReferences();
let resizeTimer;window.addEventListener('resize',()=>{clearTimeout(resizeTimer);resizeTimer=setTimeout(redraw,100);});

// Publication UI smoke check.
if(new URLSearchParams(location.search).get('qa')==='1'){const pre=document.createElement('pre');pre.id='qa-results';pre.hidden=true;pre.textContent=JSON.stringify({passed:!document.querySelector('#plot-source')&&!!document.querySelector('#budget')&&!!document.querySelector('#main-route-viewer')});document.body.append(pre);}
