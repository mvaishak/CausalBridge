# CausalBridge final report

**[v5/report.pdf](v5/report.pdf) is the current final report.**

| Version | Major changes | Status |
|---|---|---|
| [v1](v1/report.pdf) | Original supplied first draft | Historical, superseded |
| [v2](v2/report.pdf) | Scientific audit, reconciled denominators, outcome accounting, primary/exploratory distinctions and verified figures | Scientific revision, superseded |
| [v3](v3/report.pdf) | Six approved editorial corrections to abstract, citations, Table 3, supplement links and reference-label limitation | Historical, superseded |
| [v4](v4/report.pdf) | Four-page body, narrower Track A comparison and explicit Track B replay scope | Historical, superseded |
| [v5](v5/report.pdf) | Rewritten for readability: plainer introduction and background, new Figure 1 example, Track B outcome figure, prespecified result stated in the abstract, overclaims softened. Same numbers as v4 | Current final report |

## Independent builds

Each directory contains main.tex, references.bib and the supplied pvldb.sty. All included fragments and figure data are local to that version. Figures use embedded TikZ/PGFPlots and require no external images.

Run the following from a temporary copy of the selected version directory.

    tectonic -X compile main.tex --keep-logs

Tectonic may download TeX dependencies on first use. The v5 PDF was built with `tectonic -X compile main.tex`. The v4 PDF was built with `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`. Each version has its own sources. The v1–v3 PDFs are preserved byte-for-byte.

## Evidence and provenance

v2 includes verification-and-revisions.md, verification-a.md, track-a-outcomes.md, verification scripts, logs and the offline replay summary. v3 uses permanent links to those files at commit ea2c7c23c3afc80107570fa08c2de524230c569c. Its editorial.diff and editorial-summary.md document the exact six corrections. V4 retains those evidence links and adds the reference to the archived Track A checks figure.

The experimental snapshot is [53b51580509fff33d906cf6acfcaaecfc881a7c7](https://github.com/mvaishak/CausalBridge/tree/53b51580509fff33d906cf6acfcaaecfc881a7c7). Experimental archives remain in their existing locations. No new observations were generated.

The older report/CausalBridge-final.* project deliverables remain at their original paths. Duplicate local ZIP wrappers and PDF aliases contain the same v1/v2 content and receive no additional sequential labels.

SHA256SUMS.json identifies the files in each version. publication-verification.json records build and preservation checks.

## Remaining qualifications

V5 states team roles and AI use in the acknowledgments. The supplied pvldb.sty identifies itself as a reconstructed course override. The v3 report has five pages, with body text extending onto page five. V4 has four pages of body text and acknowledgments, followed by one references-only page; v5 has the same layout. Historical scientific limitations in v1/v2 are preserved.
