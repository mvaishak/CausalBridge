# Research questions and protocol changes

The original project asked whether an LLM can use graph operations and numerical evidence to answer causal questions while a checker prevents unsupported releases. Track A tested graph/query interpretation and tool binding on ten synthetic graph groups. Track B tested whether richer evidence packages, an ANM directional card and a typed-claim checker improve causal-direction decisions on real pairs. The [roadmap](../knowledge/roadmap-status.md) and [final report](../../report/CausalBridge-final.md) give the original work packages.

Implementation exposed two distinct limits. Track A's model frequently planned the wrong operation despite correct structural tools. Track B's model copied wrong ANM directions and the checker verified attribution rather than causal truth. Later, opened-cohort thinking and directional-cue studies tested response behavior, while ANM follow-ups probed numerical and assumption mechanisms. These follow-ups have different prompts, budgets, outcomes and denominators. None established a validated accuracy repair. Next work needs frozen changes and a genuinely unexamined, source-separated cohort; see [limitations](limitations.md).

## Evidence contributions, December 8, 2026

How much do variable meanings and numerical measurements contribute to hosted causal judgments, and does combining them add value? The hosted controlled-cue baseline already answers 16/17 pairs correctly, so correct cues have little observed room to help.

The completed evidence ablation compared archived names-only evidence, anonymous measurements and original combined evidence without diagnostics. It used the same 17 opened pairs and hosted configuration, reused 17 combined responses and acquired 34 new responses. The output contract, abstention policy and checker stayed unchanged. Numerical fingerprints can still reveal familiar benchmark examples after metadata removal. No unseen-case or internal-mechanism claim follows.

Observed outcomes: Names only: 14 correct, 3 abstentions. Anonymous measurements: 17 abstentions. Combined evidence: 16 correct, 1 abstention. Measurements accompany an observed 2-case gain over names alone, while the anonymous arm loses directional coverage. These results motivate further study of complementary information sources without establishing the model's internal mechanism or statistical-evidence reliability. [Saved results](../../artifacts/hosted-evidence-ablation-20261208-140226/report.md).

## Minimum handoff from Anish

The next priority is to assess genuine statistical evidence against the hosted
names-and-measurements baseline. Before specifying that experiment, we need:

1. The exact method commit, dependency/runtime versions and minimal command to produce
   a saved result. Confirm whether the existing KRR/HSIC ANM is the intended evidence
   source; don't infer a method choice from the controlled-mechanisms dataset branch.
2. Authentic original A/B mapping and row selection for each intended case, input and
   sample hashes, split/sampling seeds, and which rows are shown to the LLM versus fit
   by the tool. Private reference labels must remain outside runtime evidence.
3. The saved original request, method config, native result and independent verification
   receipt/binding. Include both directional statistics, score convention, sample sizes,
   preprocessing and an explicit direction/abstention/failure status. Label a value as a
   p-value or calibrated probability only if the executed method actually provides it.
4. The method's assumptions, known violations, threshold origin and calibration limits,
   including what abstention means and whether either or both directions fail adequacy.
   Identify unavailable quantities instead of inventing diagnostics or confidence.
5. Agreement on the intended case roster and eligibility. Distinguish this opened
   historical cohort from any new validation cohort, and establish the correctness
   reference for each. Supply one complete, hash-bound example for offline integration
   review before authorizing new LLM calls or adapting the evidence contract.

The existing ANM request/config and binding infrastructure is in
`causalbridge.discovery.anm_requests` and `causalbridge.verifier.bindings`. The current
v3 attribution checker alone cannot certify an arbitrary statistical evidence card.
Review the handoff before deciding whether the existing contracts suffice; no new method,
threshold, prompt or checker implementation is proposed here.

Remote branch `codex/controlled-observational-mechanisms-20261208` at `a0cbb85` contains
17 generated mechanism cases and documentation, with no ANM fits or LLM calls reported.
It is a separate candidate dataset, not a scored substitute for the historical cohort
and not evidence that the required tool handoff is already complete.

## Cross-family replication status

The Grok repeat is complete. Luna's observed wrong-cue resistance isn't shared by the
tested Grok profile. Grok follows all plain cues; several structured directions conflict
with their explanations. Anonymous numeric evidence yields only abstentions in both
hosted profiles. The next priority remains genuine statistical evidence against the
names-and-measurements baseline after Anish's authentic method/result/provenance handoff.
No new method, prompt repair or checker change was introduced during this replication.

## Reasoning-variant follow-up

The repeat is complete. Default reasoning reduces observed wrong-cue following and
incorrect baseline directions, with no explicit reversals found in the defined baseline
audit. All 6 corrected non-reasoning errors were also direction/prose reversals, so
output binding is an alternative to improved causal discovery. Named variants and
non-independent opened cases prevent a pure reasoning-mechanism claim.

Measurements don't improve names-only correct yield for this variant. The single
anonymous numeric answer explicitly identifies the likely variable meanings, making
benchmark familiarity a concrete concern. No new control was added. Genuine statistical
evidence remains the next priority after Anish's existing method/result/provenance handoff.
