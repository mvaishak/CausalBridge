# Cached reliability-policy composition

The cached analysis is complete: **98 cases, 96 scored and two unscored stress cases**. Anish's frozen policy selects 19 archived E3 predictions and retains E4 on the other 79 cases. Fourteen scored decisions change; five switched cases retain the same decision. No API calls, ANM fits, diagnostic runs, threshold changes or checker integration were made. New API cost: **$0**.

## Main result

Relative to E4, the policy reduces wrong releases while sacrificing useful answers. On 40 synthetic direction cases, correct answers fall from 22 to 21, wrong answers fall from 13 to 8, and abstentions rise from 5 to 11. Correct yield changes from 55% to 52.5%, wrong yield from 32.5% to 20%, coverage from 87.5% to 72.5%, and selective accuracy from 62.9% to 72.4%. The higher selective accuracy accompanies lower correct yield and coverage.

The paired synthetic transitions are five wrong-to-abstain, one wrong-to-correct, one correct-to-abstain and one correct-to-wrong. S005-d5 recovers a correct E3 answer after a wrong E4 answer. S010-d1 loses a correct answer to abstention, and S010-d3 exposes an incorrect E3 answer in place of a correct E4 answer. The net loss of one correct answer must not obscure the two individual correct answers lost.

Sachs changes from 2 correct/7 wrong/4 abstained/1 failed to **1 correct/4 wrong/8 abstained/1 failed**. Three wrong answers become abstentions, but the correct PKC/P38 answer also becomes an abstention. Correct yield falls from 14.3% to 7.1%, wrong yield from 50% to 28.6%, coverage from 64.3% to 35.7%, and selective accuracy from 22.2% to 20%. This is a withholding trade-off.

Chambers is unchanged at **2 correct/0 wrong/8 abstained/1 failed** on 11 arrow cases. Switching C07 to E3 preserves its correct answer. The six correct E3 answers that E4 had withheld remain unrecovered: their original ANM abstentions do not trigger this policy's E3 fallback.

Synthetic control violations decline from **10/30 to 8/30**. S013-d1 and S013-d2 become control abstentions, with no new failure or lost control abstention. Eight violations remain. E3 still has no control violations, with 29 abstentions and one failure. All five configurations abstain on the single scored Chambers control C14. On unscored C12/C13, E3 emits arrows and the other configurations abstain; these observations receive no correctness score.

## Five-way comparison

C/W/A/F means correct arrows, wrong arrows, abstentions and failures. Every scheduled case stays in its category denominator. Selective accuracy is correct arrows divided by released arrows. Screened ANM directly withholds flagged method directions; cached routing selects a model response and does not force it to abstain.

| Category | Configuration | C/W/A/F | Correct yield | Wrong yield | Coverage | Selective accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| Synthetic arrows (40) | ANM | 24/14/2/0 | 60.0% | 35.0% | 95.0% | 63.2% |
| Synthetic arrows (40) | Screened ANM | 19/7/14/0 | 47.5% | 17.5% | 65.0% | 73.1% |
| Synthetic arrows (40) | E3 | 6/3/31/0 | 15.0% | 7.5% | 22.5% | 66.7% |
| Synthetic arrows (40) | E4 | 22/13/5/0 | 55.0% | 32.5% | 87.5% | 62.9% |
| Synthetic arrows (40) | Cached routing | 21/8/11/0 | 52.5% | 20.0% | 72.5% | 72.4% |
| Chambers arrows (11) | ANM | 3/0/8/0 | 27.3% | 0.0% | 27.3% | 100.0% |
| Chambers arrows (11) | Screened ANM | 2/0/9/0 | 18.2% | 0.0% | 18.2% | 100.0% |
| Chambers arrows (11) | E3 | 8/0/3/0 | 72.7% | 0.0% | 72.7% | 100.0% |
| Chambers arrows (11) | E4 | 2/0/8/1 | 18.2% | 0.0% | 18.2% | 100.0% |
| Chambers arrows (11) | Cached routing | 2/0/8/1 | 18.2% | 0.0% | 18.2% | 100.0% |
| Sachs (14) | ANM | 2/7/5/0 | 14.3% | 50.0% | 64.3% | 22.2% |
| Sachs (14) | Screened ANM | 1/4/9/0 | 7.1% | 28.6% | 35.7% | 20.0% |
| Sachs (14) | E3 | 0/1/12/1 | 0.0% | 7.1% | 7.1% | 0.0% |
| Sachs (14) | E4 | 2/7/4/1 | 14.3% | 50.0% | 64.3% | 22.2% |
| Sachs (14) | Cached routing | 1/4/8/1 | 7.1% | 28.6% | 35.7% | 20.0% |

Compared with screened ANM on synthetic directions, cached routing adds two correct answers and one wrong answer, raising coverage from 65% to 72.5%. Compared with E3, it adds 15 correct and five wrong answers. It therefore does not dominate either comparator. Sachs has the same correct/wrong counts as screened ANM, but retains an existing model binding failure. Chambers counts also conceal different identities: screened ANM withholds C07 and retains C03, whereas routing preserves C07's E3 answer and C03's E4 binding failure.

Control results are reported separately. Coverage and wrong yield on controls equal the violation rate; correct-arrow yield is zero. Selective accuracy is zero for configurations releasing control arrows and undefined at zero release.

| Configuration | Synthetic violations / 30 | Control abstentions / 30 | Failures |
| --- | --- | --- | --- |
| ANM | 11 (36.7%) | 19 | 0 |
| Screened ANM | 9 (30.0%) | 21 | 0 |
| E3 | 0 (0.0%) | 29 | 1 |
| E4 | 10 (33.3%) | 18 | 2 |
| Cached routing | 8 (26.7%) | 20 | 2 |

## The 19 routed cases

All cases below use the original E3 response identity, prompt and evidence digest. Every other case retains its original E4 response. Actual A/B directions, all 98 transitions and source record hashes are in `case-transitions.json`, `affected-cases.csv` and `routing-manifest.csv`.

| Routed case | Archived E4 | Selected archived E3 |
| --- | --- | --- |
| S004-d1 | abstain | abstain |
| S004-d4 | wrong | abstain |
| S005-d1 | wrong | abstain |
| S005-d2 | wrong | abstain |
| S005-d3 | wrong | abstain |
| S005-d4 | wrong | abstain |
| S005-d5 | wrong | correct |
| S010-d1 | correct | abstain |
| S010-d2 | correct | correct |
| S010-d3 | correct | wrong |
| S010-d4 | correct | correct |
| S010-d5 | correct | correct |
| S013-d1 | violation | abstain |
| S013-d2 | violation | abstain |
| chambers-C07 | correct | correct |
| sachs-PKA-Erk | wrong | abstain |
| sachs-PKC-P38 | correct | abstain |
| sachs-Plcg-PIP2 | wrong | abstain |
| sachs-Raf-Mek | wrong | abstain |

## Diagnostic compatibility and numerical differences

The gate verified the frozen policy/configuration hashes and all three supplied bundle manifests. All 98 archived ANM samples, configurations, input/request records and ordered training/evaluation splits match. All original method statuses and direction decisions match; all E3 evidence objects match exactly. Each saved action agrees with the selected-direction p-value and the unchanged inclusive cutoff of 0.025. Saved permutation counts and p-value/exceedance arithmetic also agree.

Residual means and standard deviations agree within the published replay tolerances (relative 1e-9, absolute 1e-12). Maximum absolute residual-moment differences are 4.01e-14 for synthetic cases, 4.68e-14 for Chambers and 5.83e-14 for Sachs. NumPy is 2.5.4 in both records; our Python version is 3.12.11 versus 3.12.13 for Anish's synthetic records and 3.12.16 for Sachs/Chambers.

Maximum absolute HSIC score/margin differences are 1.79e-15 for synthetic cases, 3.08e-15 for Sachs and 2.36e-5 for Chambers. Seven Chambers cases exceed the ordinary score-replay tolerance; every such case has changed archived bandwidths and duplicate input rows, consistent with the documented quantization/zero-distance issue. None changes the method's direction decision. Numerical trace digests differ, so the E4 cards are not byte-identical.

Compatibility is established for **transferring the saved routing decisions on identical native inputs**, not for bitwise E4 identity or independent replication of p-values on this machine. We did not rerun the residual tests. The smallest saved selected-direction p-value distance from the cutoff is 0.002 for synthetic cases, 0.008 for Chambers and 0.0075 for Sachs; these distances do not prove cross-machine test stability. The analysis uses the saved p-values/actions as fixed observations and preserves our original cards and response bindings.

`compatibility.json` contains every per-case check and consumed input hash. Any request, split, configuration, direction or residual-moment incompatibility would have stopped composition. The baseline's 1,395-file artifact manifest also passed before analysis.

## Provenance, failures and verification

No original prediction, native evidence card or API response was overwritten. `routing-manifest.json` records the selected arm, source prediction/native-response paths and hashes, original response ID, run ID, prompt digest and evidence digest. The routing table is a derived selection record, not a fabricated generation.

The routed configuration retains the same four E4 binding failures: C03, S012-d3, S017-d2 and Sachs PKC/Mek. They remain failures, without abstention or correctness credit. The two standalone E3 failures remain in the E3 comparator and in the original archive; neither belongs to the 19 selected E3 cases. Thus the routed failure count of four reflects selection, not repair or dropped cases.

All three original baseline metric tables were independently reproduced from their saved outcomes. A second offline execution reproduced all analysis records exactly in a fresh directory. There are 490 derived condition/case rows, but only the original 196 model responses; these are dependent paired observations. No new LLM inference or statistical fitting occurred.

## Research interpretation and limits

The narrow control improvement supports the possibility that evidence screening can reduce unsupported releases in selected cases. The direction results show the associated utility cost: fewer wrong answers accompany fewer correct answers and lower coverage. Routing can also reverse a correct E4 answer into a wrong E3 answer, so removing suspect evidence does not guarantee a safer final prediction.

The original research question therefore remains open at the system level. This policy improves some error measures relative to raw E4, but does not establish improved reliability while preserving useful answers across the roster. Its Chambers utility failure remains unresolved. A subsequent checker should be evaluated incrementally against these frozen responses, reporting wrong releases removed and correct answers lost; claim consistency alone cannot certify causal truth. No checker condition was implemented here.

The analysis is exploratory and uses opened labels, a policy selected after historical ANM inspection, a synthetic panel revised after ANM outcomes, five draws per mechanism, and two external systems with shared measurements. Sachs labels are literature references, and control labels encode an abstention policy. These results do not independently validate ANM, generalize across causal systems or predict fresh stochastic model responses. No pooled headline accuracy or inferential claim is reported.

## Files and reproduction

- `metrics.json`: all five configurations, with category denominators and separate control violations.
- `case-results.csv`: all 490 condition/case rows.
- `case-transitions.json` and `affected-cases.csv`: full and affected-case transitions.
- `routing-manifest.csv`: source response identities and hashes.
- `compatibility.json`: decision-transfer gate, numerical differences and input hashes.
- `failure-accounting.json`: preserved failures by model configuration.

From the repository root, run the compatibility gate first and proceed only if it succeeds. Use a fresh analysis output directory:

```sh
python artifacts/cached-reliability-routing-20261209-01/compatibility_check.py \
  --output /tmp/cached-policy-compatibility-new.json
python artifacts/cached-reliability-routing-20261209-01/analysis.py \
  --compatibility /tmp/cached-policy-compatibility-new.json \
  --output /tmp/cached-routing-replay-new
```

The helpers use only the Python standard library and saved records. Anish's policy hash is `068c9f1e91ac752741860a20e756fa50e88273f589b714d118d40a4f788930d2`; the baseline freeze hash is `887601be96df66de2bc8c64a89180ca231adb219baa29fd07e67a7d7ab97d3e9`.
