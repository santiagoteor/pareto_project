# Vehicles ? Research Explorer consolidado

Entrada oficial: **`index.html`**. Puede abrirse directamente; todos sus archivos relativos deben conservarse. No requiere backend, npm ni servicios cient?ficos. La aplicaci?n conserva el dise?o aprobado y ofrece seis ?reas: estudio, datos y metodolog?a, explorador, an?lisis, validaci?n y archivo.

## Estado de subproblemas ε

La vista exclusiva de ε distingue un frente vacío de la ausencia general de datos. El detalle de tres casos verificados se mantiene en `epsilon-status.js`; procede de `export_epsilon_status.py`, que solo lee archivos archivados y valida sus hashes. Para actualizar esa metadata y después la presentación:

```powershell
.\.venv\Scripts\python.exe -B research-explorer/export_epsilon_status.py
.\.venv\Scripts\python.exe -B research-explorer/build.py --reuse-data
```

Diagnóstico y pruebas: `qa/epsilon-status/DIAGNOSTICO.md`. No se atribuyen a ε las soluciones de B o de suma ponderada.


## Fuentes y actualizaci?n

- `application.template.html`, `application.css`, `application.js`: estructura y navegaci?n comunes.
- `explorer.js`, `explorer.css`: gr?ficos, estad?sticas y controles aprobados.
- `route-explorer.js`, `route-explorer.css`: reproductor aprobado; no reemplazar por una copia hist?rica.
- `template.html`, `content.js`, `app.js`: contenido cient?fico original, integrado mediante `embedded-page.js`.
- `archivo-experimental.html`: archivo cient?fico accesible desde la navegaci?n com?n.
- `final/`, `aggregates.*`, `geography-context.js`: datos ya exportados; esta consolidaci?n no los recalcula.
- `build.py`: genera la aplicaci?n y sus m?dulos con hashes autom?ticos de recursos. `final.html` redirige a la entrada oficial.

Desde la ra?z del repositorio, PowerShell:

```powershell
.\.venv\Scripts\python.exe -B research-explorer/build.py --reuse-data
.\.venv\Scripts\python.exe -B -m unittest discover -s research-explorer/tests -p "test_*.py"
.\.venv\Scripts\python.exe -B research-explorer/tests/browser_consolidation.py --label after
Start-Process research-explorer/index.html
# Servidor opcional para revisi?n:
.\.venv\Scripts\python.exe -m http.server 8765 --bind 127.0.0.1
# http://127.0.0.1:8765/research-explorer/
```

Para publicar, copiar la carpeta completa a un alojamiento est?tico autorizado. Esta tarea no realiza ning?n despliegue. Mantener las rutas relativas y los datos junto al HTML. Las fuentes HTML/CSS/JavaScript son editables sin framework, tambi?n por otros asistentes.

**`--reuse-data` es el comando editorial ordinario**: no ejecuta experimentos ni actualiza datos cient?ficos. No ejecutar exportadores ni `statistical_tests.py` para un cambio de presentaci?n. La documentaci?n anterior se conserva abajo como historia; sus fechas, alcance de datos y comandos no describen la entrada actual.

V?ase `CONSOLIDATION.md` para preservaci?n, mediciones, pruebas y l?mites; `qa/consolidation/` contiene resultados y capturas. `tests/approved-source.json` protege los datos y el reproductor aprobados mediante SHA256.

---

## Documentaci?n anterior conservada (hist?rica)

# Current scientific viewer — 3 December 2026

Open `index.html` locally. The main page now selects replay-certified combined-H pilot results automatically by neighborhood, mode and size, using an explicit common-instance cohort. N8 shows its exact acquired-domain reference when available, with optional weighted-sum/epsilon overlays from actual archived provenance. No exact/heuristic union is invented. Pilots, incomplete comparisons and missing configurations are labeled explicitly. Full route geometry, individual tours, repeated playback, cost budget, CSV and SVG/PNG controls reuse the existing shared player/plot.

`archivo-experimental.html` preserves earlier observed/Poisson/NB and development archives. Its four Pareto method views and old datasets remain available without dominating the main presentation. The historical data.json, SOURCE_MANIFEST and scientific source documents remain unchanged.

Reproduce the CURRENT export, without fitting, routing or optimization:

```powershell
.\.venv\Scripts\python.exe -B -m scripts.export_combined_explorer
.\.venv\Scripts\python.exe -B research-explorer/build.py --reuse-data
.\.venv\Scripts\python.exe -B -m scripts.check_overnight_explorer
```

Selection policy: configs/research-explorer-cases.json; source hashes: COMBINED_SOURCE_MANIFEST.json. The combined archive uses the same standard native gzip-decompression pattern as existing route-data.js, reducing the current artifact from5.5MBtoapproximately0.6MB. No backend/network/API is required. A cohort may be changed only after validating the common instance across its modes; old results are not silently mixed with replacement instances. No production result or N20/N50 front is synthesized.

Focused Chrome checks pass at1366×768and390×844: current exact/method views, maps, repeated animation, tour selection, budget, CSV, missingN50state, historical archive and no JavaScript errors/horizontal overflow. Receipt: qa/OVERNIGHT_VALIDATION.json. Internal execution/PR details stay in docs/combined-history-integration/OVERNIGHT.md rather than the scientific interface.

## Earlier documentation (historical context)

# Vehicles · Research Explorer

Offline scientific methodology and results presentation in Spanish. **Open `index.html` directly in a browser.** No server, framework, npm, CDN, account, API key or network access is required for the experience. Optional source links/DOIs require access when clicked. This folder is a local website within the research repository; no separate hosting deployment is required.

## What is real, what is illustrative

- Saved168 usableN8/N20 **common retained portfolio** fronts are exported, including the ten separately correctedN20 positions. These are not a fresh optimization or the entire feasible domain. The plot does not merge modes or compare model scales as interchangeable units.
- All nine N8 neighborhood–mode maps retain actual saved OSRM vertices, official boundaries and postal/snapped points. Twenty-one representative labels come from the article export; the two remaining driving views select saved common-front endpoint/midpoint vectors and recover their existing physical payloads. These are display selections, not new routes, evaluations or publication results. Labels may coincide.
- N50 is **checkpoint status at export**, not a live process monitor or final evidence. No unsealed result is promoted into the manuscript. A stored old failure in the queued stationary supplement is distinguished from the active parent.
- Learning sliders use clearly labeled **didactic examples**, not fitted Barcelona parameters. They perform small browser arithmetic only. They never call the scientific engine.
- The31methodological topics provide a Spanish scientific explanation of the documented alternatives and evidence; proposals remain under review. Implemented conventions are distinguished from proposals. A PDF conclusion does not authorize a methodological change.
- The full English manuscript is preserved. The scientific interface shows an excerpt of the authoritative charter, literature positioning and presentation summaries of methodological criteria. Internal handovers, collaborator reviews and detailed decision history remain in repository documentation and the preserved source archive; they are not presented as scientific results. This site is not an alternative charter or bibliography.

## Files and editing with Claude

`index.html` is the **standalone portable artifact**: CSS, application code and research data are embedded. You may give Claude this file for inspection or isolated prototyping without React/build tooling. For maintainable edits use:

| File | Purpose |
|---|---|
| `template.html` | Semantic section structure, navigation and Spanish narrative |
| `style.css` | Responsive editorial design, light/dark and reduced-motion support |
| `content.js` |31 proposal explanations and conceptual glossary |
| `app.js` | Maps, plots, teaching labs, accessible dialogs and filtering |
| `build.py` | Read-only evidence extraction and generation of standaloneHTML |
| `data.json` | Machine-readable exported evidence, geometry and reading limits |
| `SOURCE_MANIFEST.json` | Exact source hashes, export time and computational commit |
| `assets/` | Compiled manuscript and original proposalPDF for local reading |
| `validate.py`, `qa/VALIDATION.json` | Offline static/browser regression receipt |

Do not manually alter scientific numbers in `index.html` or `data.json`. Modify explanatory code only where consistent with the charter. Add new scientific evidence through the exporter after it is sealed/approved; preserve case identity and source qualifications. Do not reinterpret uncertainty as0, equate modal groups with couriers, combine nodal and linear indices, or adopt any proposal via a website edit. The31 topic statuses must follow actual approved records. RootAGENTS andRESEARCH_CHARTER apply.

## Refresh from the computational repository

The root scientific environment already provides `shapely`, used only to read the saved official boundaryWKT. No new environment/dependency is installed. From PowerShell in `E:\UPV\Proyectos\Vehicles\pareto_project`:

```powershell
.\.venv\Scripts\python.exe -B research-explorer/build.py --project . --editorial "E:/UPV/Proyectos/Otros/ClaudeGPT/test/Scientific-Papers/Paper_Vehicles/03_methodology/chatgpt/paper"
Start-Process research-explorer/index.html
# Focused website validation only; does not run research experiments:
.\.venv\Scripts\python.exe -B research-explorer/validate.py
```

Paths are CLI-configurable. On a different computer use its own interpreter and `--project`/`--editorial` paths. `--out PATH` can export a separate review directory. The builder reads archived caches/outputs and four small checkpoints; it does not queryOSRM, update caches, fit models, replay routes or write outside its output directory. It intentionally guards the168 case scope: finalN50 scientific inclusion needs an explicit documented exporter update, not automatic discovery of fresh results. The fallback source for Mario'sPDF is the already committed private review snapshot.

## Browser verification

`validate.py` uses an installedChrome in headless mode, isolated **website-only** browser profiles, no background networking and no scientific process control. Supply `--browser PATH` for another Chromium installation, e.g.Edge. It checks desktop/mobile rendering, proposals/search, map switching, learning arithmetic, correctedN20 selection, dialog, theme, export integrity, anchors and horizontal overflow. Screenshots and receipts are inqa/. Temporary browser profiles are ignored and must never be committed. No browser is downloaded.

## Attribution and limitations

Geometry derives from existingOSRM/OpenStreetMap resources: ©OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright . Boundaries/addresses/crashes: officialOpenDataBCN sources referenced by the authoritative paper/register. This is a private collaborative research view, not an assertion of new data rights. Map projection is a local display approximation, not a new spatial analysis. No new crash microdata is exposed; only published/open locations, aggregate saved metrics and saved route geometry are exported. Release permissions and human publication requirements remain governed by the project records.

Current review source links are pinned in the rootCLAUDE_REVIEW_HANDOVER.md. Private GitHub access for an author/Claude still requires their own authorized account. No external account is connected by this site. The canonical website source is `pareto_project/research-explorer/`; an editorial preparation copy is not a second source to maintain.


## Presentation-only refinement

The interface uses descriptive Spanish headings and an offline sans-serif stack
(Inter / Source Sans3 when installed, otherwise SegoeUI / Arial). Normal text is
16–17px, controls14–15px, captions12–13px; SVG labels are fitted to13screen pixels.
Both themes are checked at1366×768 and1920×1080 at100% zoom, plus390px mobile.
The document reader renders source Markdown tables with contained horizontal scrolling.
No scientific data or source documents are edited by these presentation changes.

For wording, CSS or JavaScript edits, regenerate without refreshing any evidence:

```powershell
.\.venv\Scripts\python.exe -B research-explorer/build.py --reuse-data
.\.venv\Scripts\python.exe -B research-explorer/validate.py
```

This preserves data.json, SOURCE_MANIFEST.json, source timestamps and PDFs byte for
byte. Source templates, CSS and dynamic UI wording remain authoritative for the
generated index.html. A normal evidence refresh with --editorial remains an
explicit separate operation. qa/VALIDATION.json records viewport/theme checks,
computed typography and scientific-export preservation hashes.

## Isolated development evidence — 1 December 2026
Open development/index.html for sealed path-DP pilot comparisons, acquired-domain exact N8 references and separately labeled diagnostics. This does not update or replace data.json, the manuscript or the original campaign snapshot. The old N50 campaign is stopped. Regenerate only this view after the read-only analysis scripts with: python -B scripts/export_path_dp_explorer.py. See docs/development-20261201/SESSION_REPORT.md. Browser profiles under development/qa/profile-* are ignored; no hosting or external service is used.

## Current shared viewer and regeneration
Open index.html locally in modern Chrome/Edge/Firefox/Safari with native DecompressionStream. Keep the folder together: the5.7MBroute-data.js asset uses standard gzip decoded in the browser, with no server/CDN/npm. route-explorer.js/css is the single shared player used by both pages; development-view.js provides independent comparison-series controls. Claude can edit these plain files and templates.

370archived front selections expose all available retained points. Three representatives are optional: mincost, normalized-ideal interior compromise, minindex; singleton/two-vector fronts show only what exists. Checkbox controls retain actual coordinates. Route animation follows actual stored polylines, visit order and independent tours; playback speed is visual, not modeled travel time, and service/preparation is not animated. Native fullscreen falls back to viewport expansion where unavailable. Local OSM segments are background context, not a new routing graph or evidence of legality.

For presentation/document updates only, from the project root and existing environment:
```
python -B scripts/export_route_explorer.py --reuse-routes
python -B research-explorer/build.py --reuse-data
python -B scripts/export_path_dp_explorer.py
python -B scripts/check_collaborative_explorer.py
```
Only run export_route_explorer.py without --reuse-routes when the retained scientific results change: it reads the existing archived payloads and caches, not routing/search/models, but can take minutes on the external disk. ROUTE_SOURCE_MANIFEST.json records the inputs and uncompressed checksum. Original data.json, manuscript/proposal assets and SOURCE_MANIFEST.json remain frozen historical evidence. Current reading copies of handover/decisions come from the separate route export and have their own hashes. No new experimental campaign is launched by these commands.

## Playback correction — 1 December 2026

Open `E:/UPV/Proyectos/Vehicles/pareto_project/research-explorer/index.html` directly
in Chrome/Edge. Reload with Ctrl+F5 if an older tab retains cached JavaScript.
Choose a case and any archived solution, then choose `Todos` or an individual
tour. The map and playback use the same selected physical tour. `Reproducir de
nuevo` starts from the beginning after completion; pause and seek are independent.
Other alternatives remain selected but are drawn again only when `Todos` is used.

The existing archive has370fronts and16,864solution appearances, corresponding
to7,055distinct IDs within size/area/mode. All reference geometry;80,271tour
appearances and379,307leg appearances prepare successfully using2,169saved path
records. These are website/archive counts, not new optimization results or a
claim to expose unretained search proposals. No absent geometry is fabricated.

Reproduced bugs: an unavailable case referenced variables outside their scope;
individual-tour selection filtered only the moving marker, leaving36map paths
instead of the selected tour's3. Both corrected. Browser regression verifies
empty→valid navigation, three complete repeated playback cycles, all four tours
of a real walking solution, seven representative selections, four actual
plot-to-route clicks across modes/sizes, and light/dark1366×768 without overflow.

From repository root: `python -B -m scripts.check_route_playback`.
Evidence: `docs/parallel-work/evidence/EXPLORER_PLAYBACK.json`; local screenshots
and raw receipts: `outputs/development/explorer-playback-20261201/`.
The `--expect-bugs` option was used once on the pre-fix source to preserve the
reproduction; it should fail on the repaired version and is not a routine test.
The source component, template and cached archive remain the regeneration inputs.
Scientific data, figures' objective values, rates, manuscript and Mario's branch
were not modified. No campaign or OSRM request was executed.

### Researcher-confirmed manual player correction

The manually replaced `research-explorer/route-explorer.js` is authoritative.
It restores a hidden selected solution when playing, seeking or restarting,
and disables animation for stationary routes. Its implementation was preserved,
not redesigned. Main and development pages both load this file through
`ui-boot.js`; there is no separate generated player implementation to edit.
The scoped `.gitattributes` keeps its exact source bytes during Git transport.

`build.py --reuse-data` leaves the canonical player unchanged. Exporting to a
different output folder copies the current shared runtime files from this source,
replacing stale exported players. Do not copy a player back from an old export.
Generation regressions: `python -B -m unittest tests.test_explorer_generation`.
Focused browser regression: `python -B -m scripts.check_route_playback --visibility-only`.
Evidence: `docs/parallel-work/evidence/MANUAL_PLAYER_PRESERVATION.json`.

## Scientific presentation boundary

Visible navigation, methodological topics, status descriptions and comparison
labels use neutral Spanish. Coordination, personal attribution of proposals,
PRs, branches, commits and task assignments are not scientific-interface content.
Their history remains in docs/parallel-work/, the decision records, archived
source documents and Git. Bibliographic authors and the original manuscript's
authorship are preserved. Source metadata remain available for reproducibility.

Editable presentation sources: template.html, content.js, app.js, route-explorer.js
(labels only), development-template.html and development-view.js. No duplicated
player or new scientific evaluator was added. The existing player logic is unchanged.
Use `python -B research-explorer/build.py --reuse-data` for the main page and
`python -B -m scripts.export_path_dp_explorer --reuse-data` for the comparison page.
Both reuse saved evidence. Do not refresh scientific results for editorial edits.
Focused browser check: `python -B -m scripts.check_scientific_presentation`.
The existing plot-link regression reads the solution ID from an internal DOM
attribute rather than a visible identifier; the actual archived binding is intact.

## Archived method comparison and scientific figures

The main plot's Conjunto selector preserves consolidated common portfolios and
offers preliminary DP archives with four method views. Method provenance is
explicitly unavailable for the full historical common pool. Do not assign methods
using objective values or OSRM acquisition weights. The comparison page also uses
the shared ScientificParetoPlot renderer. All coincident witnesses remain linked
to their archived physical geometry; fixed axes and standalone SVG/PNG export
are covered by the focused browser check.

See docs/explorer-method-comparison/README.md for exact generation commands,
SPF source/validation limits and reporting/ for real archive tables plus an empty
definitive template. Local entry point remains index.html; no service is needed.

## Recovered method views and combined archive

See [Explorer recovery handover](../docs/explorer-recovery/HANDOVER.md).
The shared PR11 plot and exact references coexist with PR14 combined archives.
Use `python -B scripts/check_explorer_recovery.py` for focused offline UI checks.
No old partial-index result is converted into the combined indicator.


## Vista combinada de semillas (9 diciembre 2026)

El selector «Vista» distingue una ejecución individual de la unión estrictamente no dominada de 101/202/303/404/505. Las referencias certificadas permanecen separadas. Identidades completas, métricas históricas y cargas diferidas por vector se documentan en `docs/explorer-combined-seeds-20261209/README.md`, en la raíz del proyecto. Generación: `python -B scripts/export_seed_sets.py`, seguida de `python -B research-explorer/build.py --reuse-data`. No se ejecutan simulaciones.
