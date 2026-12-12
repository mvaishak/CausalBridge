# CausalBridge final report

**[v5/report.pdf](v5/report.pdf) is the submitted final report.**

Its results come from the experimental snapshot
[53b51580509fff33d906cf6acfcaaecfc881a7c7](https://github.com/mvaishak/CausalBridge/tree/53b51580509fff33d906cf6acfcaaecfc881a7c7).
No new observations were generated for the report.

## Build

v5 contains main.tex, its included fragments, references.bib and the supplied
pvldb.sty. Figures use embedded TikZ/PGFPlots and need no external images. From a
temporary copy of `v5/`:

    tectonic -X compile main.tex

`v5/SHA256SUMS.json` identifies the files. `publication-verification.json` records
the v5 layout check (four body pages including acknowledgments, one references
page, numbers unchanged from v4, no new model calls).

## Earlier drafts

Drafts v1–v4, with the v2 verification records and scripts, were removed after
submission. They remain in git history at commit
[20911a7](https://github.com/mvaishak/CausalBridge/tree/20911a7/final-report).
The older `report/CausalBridge-final.*` project deliverables remain at their
original paths.
