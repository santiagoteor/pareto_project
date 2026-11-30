# Research charter

Authoritative scientific direction - researcher approved 30 November 2026.

## Purpose and stable principles
The study integrates road-safety considerations into urban last-mile distribution planning using Barcelona municipal open data. Its two objectives are modeled distribution cost and a spatially informed historical crash-involvement indicator. The central outputs are nondominated distribution alternatives, their economic premiums and changes in customer allocation, visit order and physical paths across neighborhoods, vans, cargo bicycles and walking. These alternatives inform logistics operators and public authorities; they do not demonstrate deployed safety improvements.

Established BR-CWS/ILS, weighted and epsilon-constrained searches, shared directed OD paths and statistical representations support this application. Developing a superior metaheuristic, crash prediction, spatial-data auditing, uncertainty theory or OSRM software is not the research objective. Coverage, common-portfolio controls, robustness and exact references qualify the Pareto interpretation; they must not displace it.

Primary questions: How can recorded crashes inform routing? Which cost--historical-involvement compromises emerge? What premiums accompany lower indicators? How do tours, service allocations and physical paths change? How do results differ across documented scenarios and sizes, without causal neighborhood or safety rankings?

## Evidence and interpretation
The historical indicator is not an exposure-calibrated accident probability, severity estimate or complete-route safety measure. Keep confirmed zero assigned observations, missing information, unsupported segments and excluded intersection components distinct. Keep nodal and linear components separate unless a combination is explicitly justified and approved. Do not impute zero to unknown support, claim actual crash prevention, infer causal safety benefits or claim global network Pareto optimality. Cross-modal historical groups, support and model units are not interchangeable.

Report feasible nondominated solutions within their actual acquired-path/search domain. Distinguish completed execution, valid portfolios, failed cells and exact finite-domain references. Never present a certificate failure as proof that real-world delivery is impossible. Preserve configurations, scientific identities, raw data and previous evidence; amendments and affected-case reruns must be separately traceable.

## Revisable methods and proportional alignment check
Representations, association/path techniques, search implementation and parameters, design, validation and presentation may change when evidence supports a correction or improvement. A documented method is not protected from demonstrated error. For substantive changes record: (1) original question addressed; (2) contribution to constructing, validating or interpreting Pareto trade-offs; (3) scientific necessity versus optional interest; (4) whether saved evidence suffices; (5) placement in main text, supplement or future work. Routine technical actions need no separate report.

Substantive changes require a scientific rationale and assessment of consequences; fundamental scope/objective changes require explicit researcher approval. Do not silently rewrite this charter to accommodate drift. Continue routine authorized work autonomously, prioritizing evidence needed for the article over additional experiments.

## Authority and research records
This file in the computational pareto_project repository is the ONLY authoritative charter. The Scientific-Papers editorial workspace links to it rather than copying its contents. Both AGENTS.md files require consultation before substantive work. Preserve charter revisions and rationale in docs/DECISIONS.md; researcher approval is required to change the stable principles.

- Original proposal, preserved verbatim: [docs/ORIGINAL_PROPOSAL.md](docs/ORIGINAL_PROPOSAL.md). Historical risk/probability language records intention, not validated claims.
- Closest precedents and qualified contribution: [docs/LITERATURE_GAP.md](docs/LITERATURE_GAP.md).
- Methodological decisions and evidence: [docs/DECISIONS.md](docs/DECISIONS.md), [docs/ARC_HANDOVER.md](docs/ARC_HANDOVER.md).
- Editorial source: Scientific-Papers/Paper_Vehicles/03_methodology/chatgpt/paper/ARTICLE_COMPLETE.md. Article wording is subordinate to evidence, not an alternative charter.
