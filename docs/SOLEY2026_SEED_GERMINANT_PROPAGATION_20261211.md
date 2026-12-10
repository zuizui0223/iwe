# From seed production to observed germinants: Soley & Wilsey 2026
Date: 2026-12-11. **Exploratory original-data reanalysis of one independent experimental programme, not a new seasonal H1 effect or a cross-study meta-analysis.**

## Source and analysis grain

Soley & Wilsey (2026), *Ecology*, DOI [10.1002/ecy.70369](https://doi.org/10.1002/ecy.70369); [Dryad 10.5061/dryad.905qftv0v](https://doi.org/10.5061/dryad.905qftv0v), [author repository](https://github.com/NathanSoley/Pollinators-maintain-diversity/tree/e345e3b10eda7dfd0556d77dd71e805a128d3d62). Official README links that repository. Original data file Git blobs: 698d1a482ace61acaeec0c982267113b82b57e79 (seed/germinants) and 5e17cf08e50dcfe8e673c78ad531c0f09abe7b85 (community). Original R/SAS analysis uses count models for germinants and a separate seed-count comparison. No individual seed linkage is provided.

The published experiment assigned pollination exclusion, control and augmentation to subplots within randomized whole-plot seed-mix treatments. The seed dataset sampled species present in both exclusion and control subplots in 2021–2022; conditioning on that post-treatment availability limits inference. One head was collected per species/subplot/year; 226 rows = 113 head records per arm, 36 plots, eight species, 107 plot×species cells. Six Verbena stricta cells have two records per arm (the paper reports that species across both years; the CSV has no explicit year). Average repeated observations within each cell before treating whole plots as blocks. Use the pooled sum of cell means for count response ratios, plus original head-weighted and equal-species geometric sensitivities. Primary data audit: ten rows report more germinants than counted seeds (ten plot×species cells). Do not treat Seed_count as verified sowing denominator, clip germinants, replace counts, or fit binomial germination. Keep all direct germinant measurements; remove both arms of ten suspect cells in sensitivity. Resample intact whole plots, 20,000 deterministic draws, descriptive percentile intervals, no design-exact causal test or assumption of independent species.

## 1. Strong sample-output-weighted pattern, but species concentration

Direct ratios (excluded/control; original counts, not author GLMM estimands):

| Scope | Reported seed count | Observed germinants | Germinant RR / seed RR |
|---|---:|---:|---:|
| Plot-species cell means, all 107 cells | .79575 | .44659 | .56122 |
| Original head weighting | 0.77702 | 0.44676 | 0.57496 |
| Exclude ten denominator-inconsistent paired cells | .82957 | .43888 | .52904 |
| Equal species geometric ratios | .79141 | .79742 | 1.00760 |
| Remove Rudbeckia hirta and Ratibida pinnata (exploratory influence) | .63398 | .66453 | 1.04819 |

Primary pooled count ratio intervals from intact-plot bootstrap: seed .608–.989; germinants .317–.613; ratio-of-ratios .434–.740. This is an arithmetic contrast of two observed outcome response ratios, **not a germination probability, stage survival parameter, causal mediator or general loss in plant fitness**. Both upstream and downstream counts are from sampled heads; abundance of flowers and lifetime seed output were not measured here. The aggregate downstream response is worse, but this is strongly sensitive to weighting by seed/germinant output. Equal species weighting does not show a typical-species amplification; removing both high-leverage species reverses it. Removing either alone retains a ratio-of-ratios below one; removing Rudbeckia alone gives .87345. No selected species excluded in the primary.

| Species | Plots | Seed RR | Germinant RR |
|---|---:|---:|---:|
| Helianthus grosseserratus | 8 | .68421 | .73571 |
| Heliopsis helianthoides | 29 | .50266 | .54743 |
| Helianthus pauciflorus | 12 | 1.97403 | 2.11111 |
| Ratibida pinnata | 12 | .59868 | .27219 |
| Rudbeckia hirta | 9 | 1.17472 | .22915 |
| Symphyotrichum laeve | 10 | .59041 | .62500 |
| Symphyotrichum novae-angliae | 8 | .88901 | 7.88235 |
| Verbena stricta | 19 | .61405 | .62580 |

R. hirta: 4779 vs 5614 reported seeds; 2038 vs 467 observed germinants. All nine paired plots had fewer germinants, six had more reported seeds and fewer germinants. No source denominator anomaly in this species; germinant ratio .22915, bootstrap roughly .041–.528; ratio-of-ratios .19506, bootstrap roughly .043–.375. Seed ratio interval includes one, so this is not evidence of established equivalence or true seed production increase. R. pinnata has two denominator-inconsistent cells; after paired removal its seed RR .68428 and germinant RR .23356. The very high Symphyotrichum ratio has only 17 control germinants and 134 excluded, unstable denominators; report it, not a universal compensatory response. The original authors explicitly discuss possible anomalous or biological explanations.

## 2. Later community outcome is not a same-cohort third stage

Community file: 162 subplots in 54 whole plots. Following the paper, omit the five 100%-grass whole plots for richness analysis; 49 paired plots. Quadrat richness 7.367 vs 5.694, difference -1.673; animal-pollinated forb richness 4.327 vs 3.163, difference -1.163. Subplot richness 13.429 vs 10.755. These descriptive paired summaries reproduce the direction of the published analyses; they are not a new independent experiment.

For the 95 sampled plot×species cells with an explicit matching community column, 2023 quadrat presence is 41/95 control and 42/95 excluded; exclude HelPau from this join because the Helirig column synonym has not been established here. Point-intercept presence is not actual recruitment or tracked seedlings; sampling if species occurred in both earlier subplots creates selection. The individual-species link from germinant losses to later occurrence is not established. Do not present the richness decline as a verified causal mediation by germination. 

## Reproduce and decision

Run python scripts/analyze_soley2026_stage_propagation.py --out outputs/soley2026_stage_propagation.json. Source-hash guarded, five offline tests, independent JS point checkpoints, deterministic plot bootstrap. Report all species including counterexamples. The weighted count pattern shows why germinants should be measured separately from seed counts, and identifies a strongly discrepant candidate species; it does not support universal amplification. No inferred germination rates, strict H1 additions, or new pooled meta-analysis. Next use an independent programme with validated same-head sowing denominators and matched offspring follow-up; do not repeat this dataset as additional independent replication.
