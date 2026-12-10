# Floral-larceny stage propagation audit (2026-12-09)

## Result and scope

The public Leal 2025 extraction is a distinct exploratory opportunity to ask whether impacts on nectar or visitation predict downstream female-labelled effects across study labels. It is not phenological synchrony data and is not promoted to strict IWE H1, a final seed-output meta-analysis, or causal mediation.

Source: https://github.com/lacaleal/Meta-analysis_larcenists/tree/04663ff895b300fc957c4a32f661e5f73ca95217 ; complete_hedges.csv Git blob 6e64f36d7fafd73179f42f7fc8096df13c4f7972. No source rows are modified or redistributed. 267 rows, 69 study labels, 60 plant labels. The repository's R script uses ROM; the label Hedges g is not reliable for these stored effects. 264/267 stored yi reproduce log(mean_larcenist/mean_control) within 1e-6; 260/267 vi reproduce the ordinary independent-arm first-order variance within 1e-5. The mismatching IDs are 79, 88, 178 (yi), and 56, 79, 81, 83, 84, 88, 178 (vi). These are arithmetic checks, not source-level corrections.

Match only exact study, source plant label, larcenist type and study design; average all rows within endpoint-cell; then average eligible cells per study. Fit a simple regression using the other study labels and compare held-out RMSE against their outcome mean. The comparison is equal-study-weighted and exploratory. No published weights, individual-level pairing, or assumption of independence of all study programmes. Endpoint-cell matching does not establish identical treatment, season, dose or cohort; the female label is not certified final intact seed reproduction. Twelve study labels match visitation and female (10 robber, 2 thief); 11 match nectar and visitation; 9 match nectar and female; only four cells include all three endpoint labels.

| Endpoint pair / sensitivity | Study labels | Correlation | Baseline RMSE | Model RMSE | RMSE improvement |
|---|---:|---:|---:|---:|---:|
| Visitation to female, stored effects | 12 | .609 | .38465 | .31949 | +16.94% |
| Reconstruct from arm means | 12 | -.048 | .38782 | .43478 | -12.11% |
| Exclude yi-mismatch rows | 10 | .413 | .36633 | .35649 | +2.69% |
| Exclude yi or vi mismatch | 10 | .413 | .36633 | .35649 | +2.69% |
| Exclude Gelvez study (verified endpoint issue) | 11 | .431 | .34932 | .33553 | +3.95% |
| Experimental only | 6 | .372 | .48882 | .53185 | -8.80% |
| Median within cell | 12 | .596 | .37808 | .32068 | +15.18% |
| Nectar to visitation, stored effects | 11 | -.166 | .88179 | 1.01346 | -14.93% |
| Nectar to female, stored effects | 9 | -.281 | .42695 | .43846 | -2.70% |

Positive improvement means 100*(1-model RMSE/baseline RMSE). The attractive +16.9% is not robust to source arithmetic, verified endpoint exclusion or experimental-only restriction. The result does not establish that biological propagation is absent. In particular, only two thief study labels support the principal cross-stage comparison, so no interaction-class slope or between-class moderator inference is attempted.

## Primary-source check: Gelvez-Zúñiga et al. 2016

DOI https://doi.org/10.1016/j.rmb.2016.09.004 ; HTML https://www.scielo.org.mx/scielo.php?pid=S1870-34532016000401352&script=sci_arttext . Original paper names Collaea cipoensis (source table Collaea_speciosa; do not silently resolve taxonomy). For sample 88, mean hummingbird visits are 3.44 (robbed, N=44) vs 17.11 (intact, N=237); this implies ln ratio -1.60419, not the stored positive value. Sample 87 uses flower abortion (0.38 vs 0.22, p=.11), an adverse outcome, not fruit or seed output. Observations span 44 plants, so flower counts cannot automatically serve as independent n. Thus remove the whole study for one conservative sensitivity rather than negate a coefficient and treat flower survival as reproductive fitness. Other mismatching rows remain unresolved. Arithmetic reconstruction alone is a diagnostic, never a validated repair.

## Reproduce and decision

Run python scripts/analyze_leal2025_stage_propagation.py (or pass the exact source bytes with --source). The script checks the Git blob and independently derived numerical checkpoints, emits all 24 sensitivity summaries, and refuses to claim promotion. Offline contract tests and source-replay workflow included. Do not change existing H1 registry or manuscript effect tables. Keep the Koski within-system functional analysis separate; do not pool its cross-population RMSE with these different endpoint comparisons.

Next scientifically valuable step: extract original matched nectar, legitimate pollinator visitation and final seed/fruit outcomes for the four three-stage cells, plus original treatment/time/replicate identifiers; reject mismatched arms rather than fill the missing pathway from unrelated endpoints. Only reconsider a multi-stage effect after these source gates pass.
