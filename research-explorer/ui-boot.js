/* Local files only; no server or fetch API. Wait for native decompression. */
window.routeArchiveReady.then(async()=>{
  const C=window.COMBINED_ARCHIVE;if(C)window.VEHICLES_VIEW_ARCHIVE={...VEHICLES_ARCHIVE,fronts:[...VEHICLES_ARCHIVE.fronts,...C.fronts],paths:{...VEHICLES_ARCHIVE.paths,...C.paths},instances:{...VEHICLES_ARCHIVE.instances,...C.instances}};
  const development=document.documentElement.dataset.explorer==='development',prefix=development?'../':'';
  const files=development?['route-explorer.js','development-view.js']:['route-explorer.js','content.js','app.js'];
  for(const file of files)await new Promise((resolve,reject)=>{const s=document.createElement('script');s.src=prefix+file;s.onload=resolve;s.onerror=()=>reject(Error('No se pudo cargar '+file));document.body.append(s)});
}).catch(e=>{const p=document.createElement('p');p.setAttribute('role','alert');p.textContent='No se pudo abrir el catálogo local: '+e.message;document.body.prepend(p)});
