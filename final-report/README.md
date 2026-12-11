# CausalBridge final report

**[v3/report.pdf](v3/report.pdf) is the authoritative final submission.**

| Version | Major changes | Status |
|---|---|---|
| [v1](v1/report.pdf) | Original supplied first draft | Historical, superseded |
| [v2](v2/report.pdf) | Scientific audit, reconciled denominators, outcome accounting, primary/exploratory distinctions and verified figures | Scientific revision, superseded |
| [v3](v3/report.pdf) | Six approved editorial corrections to abstract, citations, Table 3, supplement links and reference-label limitation | Verified final submission |

## Independent builds

Each directory contains main.tex, references.bib and the supplied pvldb.sty. All included fragments and figure data are local to that version. Figures use embedded TikZ/PGFPlots and require no external images.

Run the following from a temporary copy of the selected version directory.

    tectonic -X compile main.tex --keep-logs

Tectonic may download TeX dependencies on first use. Each version was independently compiled from its own sources. The original v1/v2 PDFs are preserved byte-for-byte. v3/report.pdf is the newly compiled editorial version.

## Evidence and provenance

v2 includes verification-and-revisions.md, verification-a.md, track-a-outcomes.md, verification scripts, logs and the offline replay summary. v3 uses permanent links to those files at commit ea2c7c23c3afc80107570fa08c2de524230c569c. Its editorial.diff and editorial-summary.md document the exact six corrections.

The experimental snapshot is [53b51580509fff33d906cf6acfcaaecfc881a7c7](https://github.com/mvaishak/CausalBridge/tree/53b51580509fff33d906cf6acfcaaecfc881a7c7). Experimental archives remain in their existing locations. No new observations were generated.

The older report/CausalBridge-final.* project deliverables remain at their original paths. Duplicate local ZIP wrappers and PDF aliases contain the same v1/v2 content and receive no additional sequential labels.

SHA256SUMS.json identifies the files in each version. publication-verification.json records build and preservation checks.

## Remaining qualifications

Team roles and AI-use wording retain the existing team-confirmation TODO. The supplied pvldb.sty identifies itself as a reconstructed course override. The report has five pages, with body text extending onto page five. Historical scientific limitations in v1/v2 are preserved.
