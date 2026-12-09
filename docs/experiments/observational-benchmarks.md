# Observational benchmarks other than Tübingen and Sachs

**Only Causal Chambers is directly usable for Track B.** Track B scores i.i.d. continuous two-column pairs. CausalRivers is time series, DREAM4 multifactorial perturbs every gene, and cis-eQTL pairs have a genotype as the cause, so none of those three fits the pair format without a new method. Fourteen Causal Chambers pairs are prepared in [`data/causal-chambers-lt-v1`](../../data/causal-chambers-lt-v1/README.md).

Sachs was not in the project before this branch. It appeared only in a plan, and there was no Sachs data on `main` or on the consolidation branch. Fourteen observational CD3/CD28 pairs are now in [`data/sachs-cd3cd28-v1`](../../data/sachs-cd3cd28-v1/README.md). This note covers the other sources.

A reference direction is included only when the arrow has a reason outside the statistical method being tested. Contested social or economic arrows are not included.

## Causal Chambers (used)

Gamella, Peters, and Bühlmann, Nature Machine Intelligence (2025); [arXiv:2404.11341](https://arxiv.org/abs/2404.11341). Light-tunnel and wind-tunnel measurements from controlled physical devices. An edge means an intervention on the source changed later measurements of the target. Data: [causalchamber.org](https://causalchamber.org) and [github.com/juangamella/causal-chamber](https://github.com/juangamella/causal-chamber).

In the light tunnel's `uniform_reference` experiment, every actuator is sampled independently before each measurement, so actuator-to-sensor pairs are i.i.d. with a known cause. A missing edge is not proof that no effect exists. The prepared pairs use only arrows that the ground-truth matrix lists in one direction, plus three pairs with no edge in either direction.

## Not usable as two-column pairs

**CausalRivers.** River-discharge series, 2019–2023, at 15-minute resolution: 666 stations in eastern Germany and 494 in Bavaria, plus a separate Elbe flood window. The arrow is upstream to downstream, taken from geography and checked by hand. Paper: [arXiv:2503.17452](https://arxiv.org/abs/2503.17452). Kit: [causalrivers.github.io](https://causalrivers.github.io/). The effect is lagged, rows are serially dependent, and rainfall is a common cause, so a pair method that assumes i.i.d. rows is the wrong tool.

**DREAM4 in silico, multifactorial subchallenge.** Five published 100-gene networks with directed, unsigned gold edges from GeneNetWeaver. The data are steady states after small random changes to every gene's basal activation. These are simulated networks, and every gene is perturbed, so the sample is not passive.

**cis-eQTL pairs, for example GTEx.** A germline variant is fixed before gene expression is measured, so the arrow is variant to expression. The cause is a discrete genotype, and linkage disequilibrium and population structure remain caveats. This tests the direction of a genetic cause, not an additive-noise pair.

## Do not treat these as new ground truth

Expert Bayesian networks such as ALARM, CHILD, and ASIA have arrows because a simulator or a knowledge base drew them. They are not independent evidence about a real system. Curated transcription-factor databases such as RegulonDB are incomplete and condition-dependent.

None of these sources is added to the frozen pilot, development, or validation roster.
