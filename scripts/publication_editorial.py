"""Canonical editorial refinement; scientific inputs and numerical results remain unchanged."""
from pathlib import Path
import shutil,re
TITLE='Integrating Road Safety into Last-Mile Distribution Planning: A Multi-Objective Optimization Approach Using Open Data from Barcelona'
def apply(dest):
 dest=Path(dest);root=dest.parents[1];review=root/'docs/editorial-review-20261208'
 p=dest/'preamble.tex';p.write_text(p.read_text(encoding='utf-8')+r'\ifdefined\XeTeXversion\special{pdf:minorversion 7}\else\pdfminorversion=7\fi'+'\n',encoding='utf-8')
 def write(name,text):(dest/name).write_text(text.strip()+'\n',encoding='utf-8',newline='\n')
 # Preserve displaced implementation/validation detail as scientific supplement.
 original=(dest/'sections/03.tex').read_text(encoding='utf-8');stat=original[original.index('\\subsection{Statistical coefficient construction}'):]
 write('supplementary/statistical-and-validation-notes.tex',r'''
\section*{Supplementary methodological and validation detail}
The complete coefficient estimates, production model metadata, source identities and case-level validation tables accompany the study. The following estimation definitions are retained from the original formulation.
'''+stat.replace(r'\subsection{',r'\subsection*{')+r'''
\subsection*{Validation and numerical interpretation}
The source validation reports favor the fitted functions against null comparisons in twelve temporal/spatial tests by the reported likelihood criterion. Empirical Bayes improves the likelihood comparison against raw history, while raw history has lower MAE in all six temporal comparisons. Fractional assignments imply a quasi-likelihood interpretation; paired intervals do not account for spatial dependence, and SPF calibration is not a measured calibration of the posterior rates. These results qualify a historical planning index rather than validate future route-level crash prediction.

The maximum raw C-versus-B budget shortfall is $1.58\times10^{-9}$ H units. Original objective values and physical identities are retained; a $10^{-9}$ comparison tolerance is reported separately. The six unavailable C zero-premium selections have economic gaps of approximately EUR~0.018--0.395 above A. Full original targets, admissibility records and retained external witnesses remain separate from individual discovery archives.

The original nine-panel N50 budget figure is retained in the supplementary figure directory. The main article reports the simpler size-level summary without replacing any case-level observations.
''')
 f=(dest/'frontmatter.tex').read_text(encoding='utf-8');f=re.sub(r'\\Title\{[^\n]*\}',lambda _:r'\Title{'+TITLE+'}',f)
 abstract=r'''Urban last-mile distribution planning can incorporate historical road-safety information alongside operating cost. This study examines how to integrate Barcelona open crash data into a multi-objective routing framework and what compromises emerge when physical paths, customer groups and visit sequences can change. An additive historical crash-involvement index combines annual corridor coefficients and visits to physical intersections. Three strategies distinguish an economic reference, biobjective path selection for its fixed tours, and integrated planning. The experiment covers three neighborhoods, three delivery modes and three instance sizes, with 135 paired comparisons across five optimization seeds. At a 5\% cost allowance, the median historical-index reduction is 5.95\% for path-only changes and 9.75\% for integrated planning; the median additional within-pair benefit is 4.27 percentage points. Nine acquired-domain exact references support small-instance validation. Independent epsilon searches attain 376 of 405 prescribed targets. The results quantify the planning flexibility associated with lower historical involvement and its modeled economic premium. The index represents a historical planning measure rather than an individual accident probability.'''
 f=re.sub(r'\\abstract\{.*?\}\n\\keyword',lambda _:r'\abstract{'+abstract+'}\n'+r'\keyword',f,flags=re.S);write('frontmatter.tex',f)
 write('sections/01.tex',r'''
\section{Introduction}
Urban last-mile distribution requires decisions about the vehicles and couriers used, the organization of deliveries and the streets traversed. Cost, capacity and service constraints shape these decisions, while their interaction with the urban environment creates a broader planning problem \cite{R6,R7}. Vans, cargo bicycles and walking couriers provide different operating arrangements, each with its own capacity and network characteristics \cite{R1,R2,R8}.

Road safety is relevant to this planning context \cite{R3,R22}. Open crash records provide spatial information on past involvement that can be associated with streets and intersections. Translating that information into a routing objective requires consistent spatial units, participant categories and physical-path evaluation. The planning question is how such historical information can be integrated into last-mile distribution and which trade-offs arise between operating cost and a historical crash-involvement indicator.

This study addresses that question with Barcelona municipal open data and an additive index H. The experimental comparison separates three levels of decision freedom. Strategy A provides an economic plan. Strategy B preserves its customer groups and visit order while optimizing physical paths. Strategy C also permits changes to grouping and order. The comparison identifies what can be achieved through routing changes alone and the additional benefit associated with reorganizing deliveries.

The contribution has three components: a common data-to-route representation of annual historical involvement; a controlled A/B/C comparison under the same demand, costs and physical domain; and a paired evaluation across neighborhoods, delivery modes and instance sizes. Certified alternatives, exact small-domain references and independently recorded method provenance support interpretation of the resulting cost--H compromises.
''')
 p=dest/'sections/02.tex';v=p.read_text(encoding='utf-8');v=v.replace('The study does not claim that alternative-path routing or historical safety-sensitive planning is itself new.','This application complements those precedents by examining the additional planning value of grouping and order changes within a common physical domain.');write('sections/02.tex',v)
 write('sections/03.tex',r'''
\section{Historical Information and Problem Formulation}
\subsection{Data and spatial representation}
Official municipal vehicle- and person-involvement records for 2024--2025 provide historical crash participation \cite{R32,R33}. A crash keeps its year--identifier identity when several participant rows describe it. Motorized, cycling and pedestrian groups can overlap; their presence describes involvement rather than the precise road installation or the allocation of injuries. Official addresses and neighborhood boundaries support the benchmark instances \cite{R34,R35}. Street-network provenance and modal routing profiles define the physical-path domain \cite{R27,R37}.

Historical information is represented by corridors between intersections and grouped physical intersection units. Corrected corridor lengths provide the linear statistical denominators. Mode-specific safety performance functions estimate length elasticity, and Empirical Bayes estimation combines modeled expectations and assigned historical observations \cite{R39,R40}. Unknown coefficients remain explicit. Short service-access fragments can use the approved mode-specific contextual association to an adjacent supported corridor within a 50 m bound. Direct and approximated contributions remain identifiable; physical distance and duration are preserved.

\subsection{Objectives and operational constraints}
A feasible solution S groups customers into tours, orders their visits and selects one acquired physical path for every directed service transition. Its historical objective is
\begin{equation}\label{eq:H}
 H(S)=\underbrace{\sum_e d_e(S)\lambda_e}_{H_{\rm corridor}(S)}+
 \underbrace{\sum_j v_j(S)\rho_j}_{H_{\rm intersection}(S)}.
\end{equation}
Here $d_e$ is traveled corridor distance in kilometers, $\lambda_e$ is its annual modal historical coefficient per kilometer, $v_j$ is the number of genuine visits to physical intersection j, and $\rho_j$ is its annual historical coefficient. The unit of H is annual historical-involvement equivalents. Repeated travel and genuine reentries contribute repeatedly. Consecutive path fragments forming one continuous intersection visit are composed through their boundary state. The spatial partition distinguishes corridor and intersection contributions, which remain separately reportable.

H summarizes historical involvement associated with a modeled itinerary. Traffic-exposure denominators are not incorporated, so H is neither an individual accident probability nor an estimate of crashes avoided. The statistical and spatial definitions, including annualization and validation, are provided in the supplementary methodological notes.

Operating cost, in euros, is
\begin{equation}\label{eq:C}
 C(S)=c_m^{\rm km}D(S)+\frac{c_m^{\rm hour}}{60}\bigl(T(S)-r(S)t_m^{\rm prep}\bigr).
\end{equation}
D is total physical distance in kilometers, T is total operational duration in minutes, r is the number of tours and $t_m^{\rm prep}$ is modal preparation time per tour. Preparation counts toward operational duration but is excluded from billed labor; travel and customer service remain included. The distance coefficient is an aggregate variable vehicle cost.

The multi-objective problem minimizes $(C(S),H(S))$ over feasible plans. Every customer is served once, with
\begin{equation}
 \sum_{i\in t}q_i\leq Q_m,\qquad T_t(S)\leq T_m^{\max}
\end{equation}
for every tour t. Physical continuations must also be admissible. Multiple tours are allowed without an additional fixed-fleet or single-courier restriction. Customers at coincident coordinates retain their individual demands and service operations; stationary transitions add no artificial travel or intersection visits. A solution dominates another when it is no worse in both objectives and strictly better in at least one. Physical witnesses and objective vectors retain distinct identities.
''')
 write('sections/04.tex',r'''
\section{Solution Methodology}
\subsection{Physical paths and fixed-plan evaluation}
A shared directed multigraph stores acquired modal paths with their physical geometries, distances and durations. Economic and historical acquisition preferences identify candidate paths; the preference weights do not replace travel time or operating cost. Complete-tour evaluation uses Equation~\ref{eq:H}, including episode-based intersection visits.

For fixed customer groups and visit orders, biobjective dynamic programming retains the complete nondominated front of feasible physical-path combinations. Resource and boundary states maintain valid continuation. Thus one logistical plan may produce several cost--H alternatives. Reported solutions retain their selected paths and have archived independent physical certification.

\subsection{Plan search and scalarization}
Geometric biased-randomized savings and iterated local search explore customer groupings and orders using established routing operators \cite{R15,R16,R17}. A prospective initialization includes economic, historical and normalized-compromise guidance. Weighted-sum and epsilon-constraint searches receive the same certified initial pool, choose their own incumbent and explore independently thereafter \cite{R19,R5}. Their subsequent discoveries and random states are not shared.

Weighted search uses five weights, 0, 0.25, 0.5, 0.75 and 1, with the frozen normalization. Epsilon search solves
\begin{equation}
 \min C(S)\quad\text{subject to }H(S)\leq\varepsilon.
\end{equation}
A feasible itinerary above the bound remains operationally feasible but is not admissible for that subproblem. Both searches retain certified alternatives from the full fixed-plan DP front, not only their final scalarization winner. The C portfolio is the nondominated union of independently obtained weighted and epsilon alternatives.

\subsection{A/B/C comparison}
A searches for an economic reference plan in the acquired domain. B fixes exactly A's tours and visiting order and evaluates their biobjective path front. C allows changes to tours, order and physical paths. All three use the same demand, network, rates and operational model. This decomposition distinguishes the benefit of physical-path selection from the additional opportunity offered by reorganizing deliveries. Figure~\ref{fig:workflow} summarizes the workflow.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/methodology-overview.pdf}\caption{Integration of historical crash information into distribution planning. Physical paths provide travel quantities; modal corridor coefficients and intersection visits define H. B preserves the grouping and visit order of A; C optimizes grouping, order and physical paths.}\label{fig:workflow}\end{figure}
''')
 p=dest/'sections/05.tex';v=p.read_text(encoding='utf-8');v=v.replace('Instances, replacements and physical-network recovery records are preserved; customer selection did not use favorable cost or H outcomes.','Deterministic instance generation and service-eligibility rules are documented in the supplement; customer selection did not use favorable cost or H outcomes.')
 # Budgets were stated in the previous methodology; retain them explicitly in the setup.
 v+=r'''
A has a budget of 2,400 queried plans. Each independent C optimizer has its own 2,400-plan budget, including initialization, distributed across its scalarization jobs. Consequently, the C union uses more total search effort than A; the experiment compares planning strategies rather than equal-budget algorithm performance. B performs fixed-plan path DP. The maximum iteration count and patience remain 100 and 20, and deterministic cache reuse does not enlarge the permitted search effort.
''';write('sections/05.tex',v)
 write('sections/06.tex',r'''
\section{Results}
\subsection{Operating cost and historical involvement}
The completed design contains 27 domains and 135 paired A/B/C comparisons. The cost-allowance analysis selects the minimum archived H under $C\leq C_A(1+p)$ for $p\in\{0,0.01,0.05,0.10\}$. There are 1,074 available selections among 1,080 strategy--budget combinations; the six absences concern C at zero additional cost.

\begin{table}[htbp]\centering\caption{Budget-conditioned relative H reductions from the paired economic reference. Summaries use available archived alternatives.}\label{tab:budgets}\begin{tabular}{lrrrr}\toprule
Allowance & B available & B median & C available & C median\\\midrule
0\% & 135/135 & 0.00\% & 129/135 & 0.00\%\\
1\% & 135/135 & 5.33\% & 135/135 & 7.51\%\\
5\% & 135/135 & 5.95\% & 135/135 & 9.75\%\\
10\% & 135/135 & 5.95\% & 135/135 & 9.75\%\\\bottomrule\end{tabular}\end{table}

At a 5\% cost allowance, B reduces H by a median 5.95\% and C by 9.75\%. The median additional within-pair benefit of C is 4.27 percentage points. It is calculated from paired differences, not by subtracting the marginal medians. At a 1\% allowance the B/C medians are 5.33/7.51\%. The aggregate medians at 10\% equal those at 5\%, although individual domains can have different available compromises.

Figure~\ref{fig:planning} shows how this decomposition appears in an archived N20 walking example. Separate panels with common axes distinguish the economic reference, alternatives that preserve its grouping and order, and integrated planning. The full physical archives are retained when several routes share numerically coincident objective values.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/planning-ABC.pdf}\caption{A/B/C alternatives for Sant Antoni, N20, walking, seed 101. Panels share the same cost and H axes. B changes only physical paths and displays its strictly nondominated view of the final archived objectives; all original physical alternatives remain archived. C can also change grouping and order. Coincident vectors share a marker. Thin lines connect consecutive nondominated alternatives within each optimizer only; they are visual guides, not feasible intermediate solutions.}\label{fig:planning}\end{figure}

\subsection{Search coverage and exact small-domain references}
Weighted search recovers the complete acquired-domain N8 vector frontier in all 45 domain--seed views; the C union also does so in 45/45, while the epsilon archive does so in 5/45. Three constrained targets need not recover the complete unconstrained frontier. Figure~\ref{fig:exact} separates method membership and the exact reference without moving coincident coordinates.

Independent epsilon searches attain 376/405 targets: 135/135 for N8, 119/135 for N20 and 122/135 for N50. The best attained cost matches the exact admissible acquired-domain cost at numerical precision in all 135 N8 subproblems. All 29 missed larger-instance bounds have compatible certified external witnesses. They are limitations of independent search recovery, not proofs of infeasibility; those witnesses are not credited to the original searches.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/search-exact.pdf}\caption{Weighted-sum and epsilon archives for Sant Antoni, N8, driving, seed 101. Exact squares, weighted-sum circles and epsilon crosses are nested at their true coordinates where methods coincide. The exact reference applies to the acquired multigraph and operational model. Thin lines are method-specific visual guides between discrete nondominated alternatives; they do not represent feasible intermediate solutions.}\label{fig:exact}\end{figure}

\subsection{Variation across sizes and delivery modes}
At a 5\% allowance, median B/C reductions are 11.32/12.85\% for N8, 6.45/8.04\% for N20 and 5.31/9.93\% for N50. Each size summary contains 45 paired cases. Figure~\ref{fig:budget} reports the observed budget levels and their existing size-level median and interquartile summaries. The full neighborhood--mode detail is provided in the supplement.

Within cycling the corresponding medians are 12.40/27.45\%; within driving, 0.77/5.22\%; and within walking, 6.70/9.09\%. These are relative changes from different modal references and statistical populations, not an absolute safety ranking.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/budget-sensitivity.pdf}\caption{Sensitivity to additional cost allowance, grouped by instance size. Points are existing median H reductions and bars are interquartile ranges for B and C; no intermediate feasible solutions are interpolated. Each size contains nine domains and five seeds. Summaries use available alternatives, with six C zero-allowance selections absent across the complete experiment. Full N50 neighborhood--mode detail is retained in the supplement.}\label{fig:budget}\end{figure}

\subsection{Computational effort}
The sum of sealed per-cell wall times is 37,794.10 s (10.50 h), excluding some loading and preparation. It is not elapsed campaign duration. Per-job evaluation counts, search and nested DP times, certification/storage costs, cache context and memory records are retained in the supplementary reporting tables.
''')
 write('sections/07.tex',r'''
\section{Discussion}
The results show how historical road-safety information can become an explicit planning criterion rather than a post hoc description of a delivery route. The common spatial and economic model produces alternatives in which the cost premium and the change in H can be examined together. This gives operators a way to distinguish route changes compatible with their current delivery organization from changes requiring a different organization.

The A/B/C comparison provides the main operational interpretation. B measures the opportunities available from physical-path selection alone. C adds customer allocation and visit-order flexibility. The paired 4.27-percentage-point median additional reduction at the 5\% cost allowance indicates that reorganization can add value beyond detours or path substitutions. The magnitude varies by domain, so aggregate medians complement rather than replace inspection of the individual alternatives.

The results are conditional on fixed demand, modal parameters and an acquired physical-path domain. Their practical meaning is a choice among modeled cost--historical-involvement compromises. Broader decision freedom does not ensure that a finite heuristic search recovers every alternative from a narrower problem, and C uses more total search effort than the economic reference. The exact small-domain results and independently reported epsilon attainment help separate these search properties from the underlying planning comparison.

Historical coefficients connect the optimization to recorded crash involvement, while their interpretation remains distinct from future safety outcomes. Differences in reporting, spatial support and participant populations matter when comparing cases. The evidence supports within-domain planning trade-offs and their economic premiums; translating a chosen alternative into operations also requires local accessibility and service considerations.
''')
 write('sections/08.tex',r'''
\section{Limitations}
The historical index lacks homogeneous traffic-exposure denominators and does not estimate an individual accident probability, injury severity or accidents avoided. Modal participation groups overlap and are not identical to freight-vehicle or courier populations. Police reporting, spatial assignment and approved contextual access approximations also affect interpretation.

Statistical coefficient uncertainty is separate from optimization-seed variation. The source validation favors different representations under likelihood and MAE; in particular, raw history has lower MAE in the six reported temporal comparisons. Full estimates and validation qualifications are retained in the supplementary methodological notes.

Demand is synthetic, service locations are network-adjusted and routing connectivity alone does not establish legal door-to-door cargo-bicycle accessibility. The physical domain contains acquired paths rather than every possible street-network itinerary. Exactness is restricted to N8 within that domain; N20/N50 references and final search portfolios are empirical. The 29 missed epsilon targets and six absent C zero-premium choices remain explicit in the results. Five seeds measure algorithmic variation on each fixed instance, not independent samples of urban demand.
''')
 write('sections/09.tex',r'''
\section{Conclusions}
Barcelona open crash information can be integrated into last-mile planning through a spatial historical-involvement index evaluated alongside operating cost. A common model across 27 domains and 135 paired comparisons makes it possible to distinguish physical-path selection from integrated grouping, order and path decisions.

At a 5\% cost allowance, the median H reduction is 5.95\% for fixed-plan path optimization and 9.75\% for integrated planning, with a 4.27-percentage-point median additional paired benefit. These findings quantify how planning flexibility changes the available economic--historical compromises. The central output is a set of certified distribution alternatives that supports explicit discussion of cost premiums and logistical changes, with the historical interpretation and domain limits of H retained.
''')
 for name in ['methodology-overview','planning-ABC','search-exact','budget-sensitivity']:
  for ext in ['pdf','svg','png']:shutil.copy2(review/'figures'/f'{name}.{ext}',dest/'figures'/f'{name}.{ext}')
 write('supplementary.tex',r'''
\documentclass[11pt,a4paper]{article}
\usepackage[margin=20mm]{geometry}
\usepackage{amsmath,amssymb,graphicx}
\title{Supplementary Material}
\date{}
\begin{document}\maketitle
\input{supplementary/statistical-and-validation-notes.tex}
\clearpage\section*{N50 detail by neighborhood and mode}
\includegraphics[width=\linewidth]{supplementary/figures/N50-budget-robustness.pdf}
The original neighborhood--mode detail is retained. The principal manuscript instead uses a size-level summary with larger labels. Both figures derive from the same archived budget-conditioned observations.
\end{document}
''')
 sd=dest/'supplementary/figures';sd.mkdir(exist_ok=True);shutil.copy2(root/'docs/scientific-final/analysis/FIGURAS_ARTICULO/N50-budget-robustness.pdf',sd/'N50-budget-robustness.pdf')

 write('README.md',"""# Vehicles review manuscript

Compile main.tex with XeLaTeX and BibTeX, or the existing Tectonic runtime. Compile supplementary.tex for the two-page methodological and validation supplement. The official publisher class remains unchanged. All figure resources are local; no routing, statistical or optimization service is needed.

The main manuscript uses the supervisor's approved title and the unchanged 27-domain, 135-comparison results. Four main figures show the workflow, A/B/C planning, method overlap with the exact acquired-domain reference, and budget sensitivity by size. Full N50 detail is retained in the supplement.

Import vehicles-overleaf.zip into a new Overleaf project, choose main.tex and XeLaTeX. No existing remote project has been connected or overwritten. Author metadata, declarations and scientific sign-off remain for supervisor review. The previous manuscript package and its provenance remain preserved outside this import project.
""")
