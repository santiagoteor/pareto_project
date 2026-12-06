/* Local files only; no server or fetch API. Wait for native decompression. */
Promise.all([window.routeArchiveReady,window.methodArchiveReady||Promise.resolve(),window.combinedArchiveReady||Promise.resolve()]).then(async()=>{
  const A=window.VEHICLES_ARCHIVE,M=window.METHOD_ARCHIVE;
  const C=window.COMBINED_ARCHIVE;
  window.VEHICLES_VIEW_ARCHIVE={...A,fronts:[...A.fronts,...(M?.route_fronts||[]),...(C?.fronts||[])],paths:{...A.paths,...(M?.paths||{}),...(C?.paths||{})},instances:{...A.instances,...(C?.instances||{})}};
  const development=document.documentElement.dataset.explorer==='development',prefix=development?'../':'';
  const files=development?['pareto-plot.js','exact-reference.js','route-explorer.js','development-view.js']:['pareto-plot.js','exact-reference.js','route-explorer.js','archivo-content.js','archivo-app.js'];
  for(const file of files)await new Promise((resolve,reject)=>{const s=document.createElement('script');s.src=prefix+file;s.onload=resolve;s.onerror=()=>reject(Error('No se pudo cargar '+file));document.body.append(s)});
}).catch(e=>{const p=document.createElement('p');p.setAttribute('role','alert');p.textContent='No se pudo abrir el catálogo local: '+e.message;document.body.prepend(p)});
