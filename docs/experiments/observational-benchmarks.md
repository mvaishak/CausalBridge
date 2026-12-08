# Observational benchmarks other than Tübingen and Sachs

A reference direction is included only when the arrow has a reason outside the statistical method being tested. Tübingen CauseEffectPairs and the Sachs protein-signaling data are already in the project and are not reused here. Expert-drawn graphs count when the generating graph is published. Contested social or economic arrows do not.

## Use these

**Causal Chambers.** Gamella, Peters, and Bühlmann, Nature Machine Intelligence (2025); [arXiv:2404.11341](https://arxiv.org/abs/2404.11341). Light-tunnel and wind-tunnel measurements from controlled physical devices. An edge means an intervention on the source changed later measurements of the target. Observational samples are in the public datasets, including `lt_interventions_standard_v1`. Data: [causalchamber.org](https://causalchamber.org) and [github.com/juangamella/causal-chamber](https://github.com/juangamella/causal-chamber).

Use the validated edges as positive directions. Do not treat a missing edge as proof that no effect exists. Barometric sensors share outside air pressure, so some associations are confounded. The graph is not a complete statistical model of every dependence.

**CausalRivers.** Real river-discharge series, 2019–2023, at 15-minute resolution: 666 stations in eastern Germany and 494 in Bavaria, plus a separate Elbe flood window. The arrow is upstream to downstream, taken from geography and checked by hand, not from a causal algorithm. Paper: [arXiv:2503.17452](https://arxiv.org/abs/2503.17452). Kit: [causalrivers.github.io](https://causalrivers.github.io/).

The direction is lagged in time. Rows are serially dependent, flood periods shift the distribution, and rainfall is a common cause. Do not score these with an i.i.d. pair method unless the lag and the dependence are part of the model.

**DREAM4 in silico, multifactorial subchallenge.** Five published 100-gene networks. The supplied data are steady states after small random changes to every gene's basal activation, which is the challenge's observational-style setting. Gold files name the directed edges. Description: the DREAM4 in-silico challenge writeup distributed with GeneNetWeaver.

These are simulated regulatory networks, not real cells. The multifactorial setting still perturbs all genes, so it is not a purely passive sample. Score the published directed edges, and do not invent signs: the gold standard is unsigned.

**cis-eQTL pairs, for example GTEx.** A germline variant is fixed before gene expression is measured, and expression does not rewrite that variant. The defensible arrow is variant to expression for a cis association that survives a predeclared genome-wide or permutation check.

Linkage disequilibrium, population structure, and a variant that acts through another gene can all make a naive pair look cleaner than it is. Use this for direction of a genetic cause, not as an additive-noise benchmark.

## Do not treat these as new ground truth

Expert Bayesian networks such as ALARM, CHILD, and ASIA have arrows because a simulator or a knowledge base drew them. They are useful generating graphs. They are not independent evidence about a real system.

Curated transcription-factor databases such as RegulonDB are incomplete and condition-dependent. They are a weak reference next to the four sources above.

These sources are a reading list. This branch does not download them, and it does not add them to the frozen pilot, development, or validation roster.
