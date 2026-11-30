# MDPI Vehicles submission sources
Select main.tex as the root document. Native pdfLaTeX/BibTeX remains the normal Overleaf route; no account connection or Overleaf build has been performed here.

A local Tectonic0.17.0 XeTeX/BibTeX proof is also supported. xetex_compat.tex maps only the two official logo assets to vector PDFs derived by Ghostscript10.08.0. Definitions/mdpi.cls and the official EPS originals are unchanged; conversion provenance is in build_assets/. The compatibility file is inactive in pdfLaTeX.

The project is self-contained: no Python, OSRM, computational repository or absolute file paths are required for typesetting. references.bib is GENERATED from the authoritative paper/references.bib with stable citation keys. Build environments/caches and historical drafts are excluded from the ZIP. Author/declaration placeholders require researcher completion. Local compiler/PDF inspection status is recorded in the writing repository's EDITORIAL_BUILD_STATUS.json and PDF_REVIEW.json.
