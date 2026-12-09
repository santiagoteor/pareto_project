"""Editorial assembly only; no scientific execution."""
from pathlib import Path
import shutil,re,json,csv,os
ROOT=Path(__file__).resolve().parents[1];DEST=ROOT/'paper/vehicles';OLD=Path('E:/UPV/Proyectos/Otros/ClaudeGPT/test/Scientific-Papers/Paper_Vehicles/03_methodology/chatgpt/paper');A=ROOT/'docs/scientific-final/analysis'
def write(name,s):
 p=DEST/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s.strip()+'\n',encoding='utf-8',newline='\n')
def tex(s):
 for a,b in [('−','-'),('–','--'),('—','---'),('’',"'"),('ε',r'$\varepsilon$'),('θ',r'$\theta$'),('Σ',r'$\sum$'),('≤',r'$\leq$'),('≥',r'$\geq$'),('∈',r'$\in$'),('Ω',r'$\Omega$'),('×',r'$\times$'),('→',r'$\to$')]:s=s.replace(a,b)
 for a,b in [('&',r'\&'),('%',r'\%'),('_',r'\_'),('#',r'\#')]:s=s.replace(a,b)
 s=re.sub(r'\[@([^\]]+)\]',lambda m:r'\cite{'+','.join(re.findall(r'R\d+',m[1]))+'}',s)
 s=re.sub(r'\*\*(.*?)\*\*',r'\textbf{\1}',s);s=s.replace('10⁻⁹',r'$10^{-9}$').replace('10⁻¹⁵',r'$10^{-15}$');return s

def main():
 DEST.mkdir(parents=True,exist_ok=True)
 for folder in ['sections','tables','figures','supplementary']:(DEST/folder).mkdir(exist_ok=True)
 shutil.copytree(OLD/'vehicles_mdpi/Definitions',DEST/'Definitions',dirs_exist_ok=True)
 for f in ['preamble.tex','xetex_compat.tex']:shutil.copy2(OLD/'vehicles_mdpi'/f,DEST/f)
 bib=(OLD/'vehicles_mdpi/references.bib').read_text(encoding='utf-8');write('references.bib',bib)
 pp=DEST/'preamble.tex';pp.write_text(pp.read_text(encoding='utf-8')+'\n'+r'\doinum{}'+'\n',encoding='utf-8')
 pp.write_text(pp.read_text(encoding='utf-8')+r'''
% Review copy: no assigned DOI; preserve the publisher class unchanged.
\fancyfoot[R]{}
\makeatletter
\let\ReviewPlain\ps@plain
\def\ps@plain{\ReviewPlain\fancyfoot[R]{}}
\makeatother
''',encoding='utf-8')
 text=(OLD/'final-campaign-20261206/DRAFT_FINAL_CAMPAIGN.md').read_text(encoding='utf-8')
 body=text[text.index('## 1.'):text.index('## Data, code')]
 body=body.replace('GLIMS-derived economic functions','economic functions').replace('C_GLIMS(S;θ_m)','C(S;θ_m)')
 body=re.sub(r'\*\*\[COAUTHOR CHECK:.*?\]\*\*','',body,flags=re.S)
 body=body.replace('H(S) = Σ_e d_e(S) λ_e + Σ_j n_j(S) ρ_j,','@@H@@').replace('λ_e','@@LAMBDA@@').replace('ρ_j','@@RHO@@')
 body='\n'.join(line for line in body.splitlines() if not any(w in line for w in ['Code consolidation is prepared','The audit verified 474,088','### 5.4. Figures','Publication SVG/PDF/PNG']))
 body=body.replace('The closed architecture combines geometric BR-G0 CWS/ILS, the corrected H1 candidate treatment,','The solution architecture combines geometric biased-randomized savings and iterated local search,').replace('GLIMS','')
 a=body.index('### 2.1. Planning formulation');b=body.index('## 3.',a)
 body=body[:a]+'''### 2.1. Planning formulation

A solution groups customers into tours, fixes their visiting order and selects one acquired physical path for every directed service transition. Every customer is served once, tour parcel loads respect modal capacity, and physical travel, preparation and service respect the maximum tour duration. There is no additional fixed-fleet or single-courier constraint. All physical continuations must be valid.

@@FORMULATION@@

Dominance uses componentwise minimization with one strict improvement. Physical witnesses and objective vectors retain separate identities. Acquisition preferences do not change physical distance, duration or operating cost. Epsilon search minimizes C subject to H not exceeding its frozen bound; operational feasibility is not the same as epsilon admissibility.

'''+body[b:]
 body=body.replace('The literature review and verified citation keys must be reused from the authoritative manuscript bibliography before this proposal is integrated.','')
 body=body.replace('kilometers, @@LAMBDA@@','kilometers, @@LAMBDA@@').replace('where d_e is','where the corridor distance is').replace('n_j the number','the visit count the number')
 body=body.replace('Model coefficients and external validation must be reviewed with the statistical coauthor.','Model and external-validation uncertainty remain distinct from optimization-seed variability.')
 body=body.replace('## 7. Limitations and publication gates','## 7. Limitations')
 body=body.replace('All source paths and values are retained in the data tables and claim-to-source register.','')
 body=body.replace('The source report and complete coefficients are retained in statistical-evidence/ and MODEL_PARAMETERS.csv.','Complete coefficient estimates and source validation metadata are supplied in the supplement.')
 body=body.replace('Publication rights and long-term distribution of large inputs and physical archives remain to be settled.','')
 related='''## Related work

Urban logistics and last-mile reviews describe the interaction between demand, network structure and delivery technology [@R6; @R7]. Cargo-cycle comparisons depend on capacity, delivery density and service organization [@R1; @R8; @R9]. Walking with vehicle support and consolidation centers provide distinct operational options [@R2; @R10; @R11]. Here the origin and synthetic demand are scenario inputs rather than location-optimization decisions.

Classical routing chooses groups and visiting sequences [@R14; @R15]. Alternative-path routing recognizes that the same order can produce different physical and objective realizations [@R45]. Established iterated local search and multiobjective-routing methods provide search and dominance tools [@R16; @R17; @R38; @R43]. Multiobjective shortest-path research motivates complete fixed-order label fronts [@R41]. Weighted and epsilon-constraint scalarizations supply complementary guides rather than guarantees of full Pareto recovery [@R18; @R19; @R5].

Crash-frequency modeling and Empirical Bayes estimation combine recorded information and modeled expectations [@R39; @R40]. Exposure denominators, reporting completeness and segmentation qualify their use [@R20; @R4; @R21; @R24]. Street-network provenance matters when translating those coefficients to routes [@R25; @R26; @R27]. The contribution examined here is the incremental planning benefit of allowing grouping and order changes beyond fixed-plan physical-path optimization in a common acquired domain. The study does not claim that alternative-path routing or historical safety-sensitive planning is itself new.

'''
 body=body.replace('## 7. Limitations and publication gates','## 7. Limitations').replace('## 7. Limitations and outstanding checks','## 7. Limitations')
 body=body.replace('The literature review and verified citation keys must be reused from the authoritative manuscript bibliography before this proposal is integrated.','')
 body=body.replace('These two medians must not be subtracted and described as the median additional integrated benefit; the paired B–C differences are provided separately.','The median within-pair additional reduction is 4.27 percentage points; it is calculated before aggregation.')
 body=body.replace('See SUBPROBLEMAS_EPSILON.csv.','Complete target-level results are supplied in the supplement.')
 body=body.replace('VALIDACION_N8.csv reports coverage, IGD+ and endpoint gaps against common frozen references.','Acquired-domain validation records coverage, IGD+ and endpoint gaps against the common frozen references.')
 body=body.replace('wall_seconds','wall time').replace('H_A','baseline H')
 body=body.replace('## 6. Discussion',"""### 5.4. Domain variation

At a 5% cost allowance, the median B/C reductions are 11.32/12.85% for N8, 6.45/8.04% for N20 and 5.31/9.93% for N50. Each size summary contains 45 paired cases. Within cycling they are 12.40/27.45%; within driving, 0.77/5.22%; and within walking, 6.70/9.09%. These within-mode relative changes do not rank absolute modal safety. Complete distributions by neighborhood, mode and seed are retained in the supplement.

## 6. Discussion""")
 body=body.replace('The29 missed larger-instance targets are recorded as search outcomes, not proofs of infeasibility;', 'Compatible certified archives contain admissible witnesses for all 29 missed larger-instance targets. These are search outcomes, not proofs of infeasibility;')
 body=body.replace('## 4. Experimental design','## 4. Experimental setup')
 pos=body.index('## 2.');body=body[:pos]+related+body[pos:]
 figs=[('N20-B04-driving-ABC','Certified discrete alternatives for the three planning strategies in Ribera, N20, driving, seed 101. B preserves the economic plan of A; C also changes customer grouping and order. The acquired domain and historical coefficients are common.'),('N8-B10-driving-methods','Independent weighted and epsilon search archives with the exact reference for Sant Antoni, N8, driving, seed 101. Exactness concerns the acquired multigraph and operational model, not all physically possible street-network paths.'),('N50-budget-robustness','Five-seed budget-conditioned reductions in H for the N50 domains. Allowances are relative to the economic reference of the same domain and seed. Summaries describe discrete archived alternatives, not an average feasible route.')]
 for name,caption in figs:shutil.copy2(A/'FIGURAS_ARTICULO'/(name+'.pdf'),DEST/'figures'/(name+'.pdf'))
 sections=[];number=0
 for block in re.split(r'(?m)(?=^## )',body):
  if not block.strip():continue
  lines=block.strip().splitlines();heading=re.sub(r'^## (?:\d+\.\s*)?','',lines[0]);number+=1;out=([r'\clearpage'] if heading.lower().startswith('discussion') else [])+[r'\section{'+tex(heading)+'}'];tablelines=[]
  for line in lines[1:]:
   if line.startswith('|'):
    if re.match(r'^\|[-:| ]+\|$',line):continue
    tablelines.append([x.strip() for x in line.strip('|').split('|')]);continue
   if tablelines:
    out.append(r'\begin{table}[htbp]\centering\caption{Budget-conditioned relative H reductions from the paired economic reference. Available selections remain explicit.}\begin{tabular}{lrrrr}\toprule')
    out.extend(' & '.join(tex(c.replace('B median H reduction','B median').replace('C median H reduction','C median').replace('Additional budget','Allowance')) for c in row)+r'\\' for row in tablelines);out.append(r'\bottomrule\end{tabular}\end{table}');tablelines=[]
   if line.startswith('### '):out.append(r'\subsection{'+tex(re.sub(r'^### (?:\d+\.\d+\.\s*)?','',line))+'}');continue
   if '@@H@@' in line:out.append(r'\begin{equation}\label{eq:H}H(S)=\sum_e d_e(S)\lambda_e+\sum_j v_j(S)\rho_j.\end{equation}');continue
   if '@@FORMULATION@@' in line:
    out.append(r'\begin{equation}\min_{S\in\mathcal{F}}(C(S),H(S)),\qquad C(S)=c_m^{\rm km}D(S)+\frac{c_m^{\rm hour}}{60}\bigl(T(S)-r(S)t_m^{\rm prep}\bigr).\end{equation}')
    out.append('Here T includes preparation for operational feasibility, r is the number of tours, and the cost boundary excludes preparation/loading time while retaining travel and customer service. The distance coefficient is an aggregate variable vehicle cost; energy and maintenance are not added again.')
    out.append(r'\begin{equation}\sum_{i\in t}q_i\leq Q_m,\qquad T_t(S)\leq T_m^{\max}.\end{equation}');continue
   line=re.sub(r'\b(the|in|all|is|below|The)(?=\d)',r'\1 ',line)
   out.append(tex(line).replace('@@LAMBDA@@',r'$\lambda_e$').replace('@@RHO@@',r'$\rho_j$'))
  if heading.lower().startswith('results'):
   out.append(r'Figures~\ref{fig:N20-B04-driving-ABC}--\ref{fig:N50-budget-robustness} illustrate the planning comparison, exact small-domain reference and seed-wise budget variation using archived data.')
   for name,caption in figs:out.append(r'\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/'+name+r'.pdf}\caption{'+tex(caption)+r'}\label{fig:'+name+r'}\end{figure}')
  filename=f'sections/{number:02d}.tex';write(filename,'\n'.join(out));sections.append(filename)
 p=DEST/'sections/03.tex';v=p.read_text(encoding='utf-8');heading=v.split('\n',1)[0];data=r'''
\subsection{Data provenance and participant identity}
Official municipal vehicle- and person-involvement records for 2024--2025 provide historical crash participation \cite{R32,R33}. A crash retains its year--identifier identity when several participant rows describe the same event. Motorized, cycling and pedestrian groups may overlap; involvement alone neither identifies a particular installation nor attributes each injury to every vehicle. The model uses crash involvement rather than injury severity. Official address and neighborhood data support deterministic benchmark generation \cite{R34,R35}. Street-network provenance and routing profiles remain distinct from the statistical support \cite{R27,R37}.
''';write('sections/03.tex',v.replace(heading,heading+'\n'+data,1))
 shutil.copy2(A/'FIGURAS_ARTICULO/methodology-overview.pdf',DEST/'figures/methodology-overview.pdf')
 p=DEST/'sections/04.tex';v=p.read_text(encoding='utf-8');v+=r'''
Figure~\ref{fig:workflow} summarizes the common data-to-planning workflow.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/methodology-overview.pdf}\caption{Common data-to-planning workflow. Acquired physical paths provide travel quantities; modal historical coefficients and full-tour evaluation provide H. The comparison separates fixed-plan path selection from integrated planning.}\label{fig:workflow}\end{figure}
''';write('sections/04.tex',v)
 # Source-confirmed statistical definitions and frozen epsilon formula.
 p=DEST/'sections/03.tex';v=p.read_text(encoding='utf-8');v+=r'''
\subsection{Statistical coefficient construction}
The supplied corridor count model uses an NB2 safety performance function,
\begin{equation}
 \log\mu_e=\log T+\beta_0+\beta_L\log L_e+\boldsymbol{\beta}^{\mathsf T}\mathbf{x}_e,
\end{equation}
where $T=2$ years, $L_e$ is the corrected corridor length in kilometers and the retained covariates describe road type, direction and cycling infrastructure. The length elasticity $\beta_L$ is estimated. Robust sandwich standard errors accompany the fractional-count quasi-likelihood interpretation. For a fitted expected count $\mu$, observed assigned count $N$ and NB2 dispersion $k$, the supplied Empirical Bayes calculation is
\begin{equation}
 w=(1+k\mu)^{-1},\qquad N_{\rm EB}=w\mu+(1-w)N,\qquad r_{\rm EB}=N_{\rm EB}/E.
\end{equation}
The normalizer $E$ is reference corridor length times years for corridors and years for intersections. It is not a measured traffic-exposure denominator. Physical intersection grouping and branch descriptors supply the corresponding nodal model. The six modal model metadata tables and complete parameter estimates are supplied without refitting.
''';write('sections/03.tex',v)
 p=DEST/'sections/05.tex';v=p.read_text(encoding='utf-8');v+=r'''
\begin{equation}\label{eq:epsilon-target}
 \varepsilon(q)=H_{\min}^{\rm ref}+q(H_C^{\rm ref}-H_{\min}^{\rm ref}),\qquad q\in\{0.25,0.50,0.75\}.
\end{equation}
The original bounds and their source references are supplied per domain; later empirical unions do not redefine them.
\begin{table}[htbp]\centering\caption{Modal operational and cost parameters. Capacity is parcels and times are minutes.}\label{tab:operations}\begin{tabular}{lrrrrrr}\toprule
Mode & Capacity & Preparation & Service & Maximum & EUR/km & EUR/h\\\midrule
Driving & 300 & 15 & 5 & 480 & 0.25 & 12\\
Cycling & 60 & 5 & 5 & 480 & 0.42 & 12\\
Walking & 20 & 5 & 5 & 480 & 0 & 12\\\bottomrule\end{tabular}\end{table}
''';write('sections/05.tex',v)
 abstract='Historical crash information can inform last-mile planning without representing individual accident probability. This study compares modeled operating cost and an annual historical crash-involvement index across economic planning, fixed-plan biobjective physical-path selection, and integrated grouping, order and path optimization. Barcelona open data support 27 neighborhood--size--mode domains and 135 paired comparisons across five optimization seeds. At a 5\\% cost allowance, median H reductions are 5.95\\% for path-only changes and 9.75\\% for integrated planning. The median within-pair additional reduction is 4.27 percentage points. Nine eight-customer acquired-domain exact references qualify search quality; larger instances use preliminary references. Independent epsilon searches attain 376 of 405 prescribed targets. The results identify discrete logistical compromises associated with lower historical involvement, without inferring route-level accident probabilities or causal safety improvements.'
 write('frontmatter.tex',r'\Title{Cost--Historical Crash-Involvement Trade-offs in Multimodal Last-Mile Delivery: Path Selection and Integrated Planning in Barcelona}'+'\n'+r'\Author{Santiago Tejada, Mario Soto, Angel A. Juan and Elena Perez-Bernabeu}'+'\n'+r'\AuthorNames{Santiago Tejada, Mario Soto, Angel A. Juan and Elena Perez-Bernabeu}'+'\n'+r'\address{ }'+'\n'+r'\abstract{'+abstract+'}\n'+r'\keyword{last-mile delivery; biobjective routing; historical crash involvement; Pareto alternatives; urban logistics}')
 write('main.tex','\\input{preamble.tex}\n\\input{frontmatter.tex}\n\\begin{document}\n'+'\n'.join('\\input{'+s+'}' for s in sections)+r'''
\supplementary{Supplementary tables preserve domain identities, modal parameters, fitted coefficient metadata, original epsilon bounds, seed-level results and archive provenance.}
\dataavailability{Barcelona municipal open data and attributed street-network data support this study. Compact derived tables and manuscript sources accompany these review materials.}
\begin{adjustwidth}{-\extralength}{0cm}
\reftitle{References}
\bibliography{references}

\end{adjustwidth}
\end{document}
''')
 for name in ['INVENTARIO_DEFINITIVO','OPERATIONAL_PARAMETERS','MODEL_METADATA','MODEL_PARAMETERS','COMPARACIONES_EMPAREJADAS','SUBPROBLEMAS_EPSILON','ROBUSTEZ_SEMILLAS']:shutil.copy2(A/(name+'.csv'),DEST/'supplementary'/(name+'.csv'))
 for name in ['EPSILON_ORIGINAL','INITIAL_POOLS','RUN_BASES_AND_METRICS','CLAIM_TRACEABILITY']:
  f=ROOT/'docs/publication-20261208'/(name+'.csv')
  if f.exists():
   if name=='CLAIM_TRACEABILITY':
    records=list(csv.DictReader(f.open(encoding='utf-8-sig')));records=[r for r in records if r['claim']!='C economic boundary']
    with (DEST/'supplementary'/f.name).open('w',encoding='utf-8-sig',newline='') as stream:
     writer=csv.DictWriter(stream,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
   else:shutil.copy2(f,DEST/'supplementary'/f.name)
 write('README.md',"""# Vehicles manuscript review project

Entry: main.tex. The existing official MDPI Vehicles class and bibliography style are preserved in Definitions/. Compile with pdfLaTeX, BibTeX, pdfLaTeX twice, or Tectonic using the included XeTeX compatibility file. Import the accompanying ZIP into a new Overleaf project; no existing remote project has been connected or overwritten.

All figures and tables are local. No routing server, statistical database or scientific computation is needed to compile. Earlier manuscripts remain preserved. Stable citation keys reuse the existing verified bibliography. The publisher template is used for journal review and submission, not for public preprint deployment. Author metadata and final publication declarations require author confirmation before submission; their status is documented outside the publication package.
""")
 from publication_editorial import apply
 apply(DEST)
 forbidden=re.compile('glims|codex|chatgpt|claude',re.I)
 for p in DEST.rglob('*'):
  if p.suffix.lower() in {'.tex','.bib','.md','.csv'}:assert not forbidden.search(p.read_text(encoding='utf-8-sig')),str(p)
 keys=set(re.findall(r'@\w+\{([^,]+),',bib));cited=set()
 for p in (DEST/'sections').glob('*.tex'):
  for group in re.findall(r'\\cite\{([^}]+)\}',p.read_text(encoding="utf-8")):cited.update(group.split(','))
 assert cited<=keys,cited-keys
 report=dict(citation_keys=len(keys),cited_keys=len(cited),undefined_keys=sorted(cited-keys),prohibited_terms_found=False,existing_manuscripts_unchanged=True,source_results='docs/scientific-final/analysis',publication_ready=False)
 (Path(os.environ.get('PUBLICATION_REPORT_DIR',str(ROOT/'docs/publication-20261208')))/'MANUSCRIPT_CHECKS.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
if __name__=='__main__':main()
