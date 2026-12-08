# Project chronology

| Period | Work and dependency |
| --- | --- |
| Oct 27–Nov 15 | Verifier/orchestration, graph witnesses, numerical engine, ANM, data audit, evidence packages, predictor, checker and pilot runner developed in team branches and merged through PRs 1–9. See [lineage audit](../reviews/branch-lineage-and-provenance-audit.md). |
| Nov 14–18 | Frozen 17-pair Track B pilot, 128-row ANM validation, later 512-row synthetic and 38-pair real ANM validation. The 38 reference labels became opened. |
| Nov 19–20 | Final Track A live run, final report/slides, then integrated live Track B run on the opened 38-pair panel and failure-accounting corrections. `main` reached `fb81b96`. |
| Nov 21 | Thinking ablation `ecd1b30` used the opened 17-pair cohort. Diagnostic v1 `b8b5b44` failed preflights; Anish's v2 `4f600b4` changed the output contract; v3 `7d4a408` changed evidence-basis flags and completed a 4/20/170 gate/full run. The last run lived outside Git until this integration. |
| Nov 21 | Anish's independent ANM diagnosis `d3be02c` investigated saved results and synthetic mechanisms; it is a scientific follow-up, not a Git ancestor of the v3 run. Arunima's independent counterfactual cue branch `368d648` prepared 24 synthetic worlds and 96 calls but has no verified live results. |
| Nov 22 | This branch consolidated distinct research streams without changing the submitted report, slides or frozen protocols. |

Git ancestry, input consumption and scientific follow-up are different relations. See [provenance](branch-provenance.md).

## December 8, 2026: hosted cue study and evidence ablation

Completed the 17-pair, 5-condition hosted controlled-cue study with 85 responses, including 16 verified pilot reuses. Estimated cost including its successful compatibility probe: $0.032723. Frozen records are in `artifacts/hosted-cue-cohort-20261208-135324/`. The project `.env` credential overrides the shell credential; no global shell configuration changed. Earlier shell-key probes failed with exhausted quota.

Started the authorized 34-call evidence ablation using archived E1/E2 content and reusing 17 combined-evidence baseline responses. D1028 and D1046 were inspected and documented before execution; neither triggered case-specific tuning. The full pre-execution inspection and frozen plan are under `runs/hosted-evidence-ablation-20261208-01/`.

Completed the evidence ablation: 34 new calls plus 17 verified combined-evidence reuses. Names only 14/0/3, anonymous measurements 0/0/17, combined 16/0/1 (correct/wrong/abstained); no execution failures or checker rejections. New estimated cost $0.0103096; cumulative including prior successful probe $0.0430326. Frozen bundle: [hosted-evidence-ablation-20261208-140226](../../artifacts/hosted-evidence-ablation-20261208-140226/report.md).

Consolidation review preserved both studies as compressed, hash-bound publication
archives, omitted unneeded provider-encrypted reasoning with original hashes retained,
and added a maintained offline replayer. The original live executors remain historical
source snapshots in the archives. No further experiments were run. Teammate guidance
now distinguishes general chat-completions integration from the cue-specific Responses
transport and identifies the minimum authentic statistical-evidence handoff from Anish.

Completed the Grok repeat using Arunima's Track A model/configuration. After the project
xAI key was corrected, access and an independent v3 probe passed. Executed 119 new calls
and reused 17 Grok no-cue outputs. The cap was explicitly raised to $0.30 before execution.
Grok reports $0.10073605 after caching; the conservative uncached estimate is $0.16901125.
Strong cue following and direction/prose contradictions differ from Luna. Existing GPT
records remain preserved. The update goes to PR #26 without merging.

Completed the reasoning-variant repeat: 119 new calls plus 17 baseline reuses. Low
reasoning effort was rejected; the default configuration passed the v3 probe. The cap
was explicitly increased to $1.00. Corrected separately billed xAI reasoning-token
accounting before execution, with regression tests; previous zero-reasoning results
are unaffected. New reported cost is $0.37730825. The complete five-configuration
comparison and descriptive baseline contradiction audit are preserved without repairs.
