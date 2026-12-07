/* Archived method provenance only; no objective evaluation or solution transfer. */
window.renderEpsilonEmptyState=({view,records,current,key,seed})=>{
 const plot=document.getElementById('pareto');let note=document.getElementById('epsilon-empty-status');
 if(!note){note=document.createElement('p');note.id='epsilon-empty-status';note.className='mini';note.setAttribute('role','status');plot.after(note)}
 note.hidden=true;note.textContent='';
 if(view!=='epsilon_constraint'||records.length||!current)return;
 const id=key+'-'+seed,e=window.VEHICLES_EPSILON_STATUS?.cases?.[id];
 const count=current.fronts.find(f=>f.key.endsWith('/epsilon_constraint'))?.points.length;
 if(count!==0)return;
 const n=x=>Number(x).toLocaleString('es-ES',{maximumFractionDigits:8});
 plot.innerHTML='<text x="60" y="100" class="axislabel">No hay soluciones ε admisibles archivadas</text>';
 note.hidden=false;
 note.textContent=e?`${id}: ${e.completed_jobs} subproblemas ε completados; ${e.attained_targets}/${e.jobs.length} objetivos alcanzados. Umbrales H: ${e.jobs.map(j=>n(j.epsilon)).join('; ')}. Las búsquedas conservaron ${e.exploration_appearances} apariciones (${e.distinct_exploration_solutions} soluciones distintas), pero ninguna satisfizo estos límites. B conserva ${e.front_counts.B} soluciones de DP con agrupación y orden fijos; no son descubrimientos de ε. C conserva ${e.front_counts.C} soluciones no dominadas de la unión de métodos. Activar B o C no las atribuye a ε. No alcanzar los umbrales no demuestra su inviabilidad.`:
 `${id}: el archivo de ε-restricción contiene cero soluciones admisibles. Los resultados B y C pertenecen a estrategias distintas; activarlos no los convierte en resultados de ε. No hay detalle de subproblemas en esta exportación.`;
};
