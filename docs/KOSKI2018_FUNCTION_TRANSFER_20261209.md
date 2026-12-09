# Koski 2018: cross-population functional-conversion test

Status: exploratory source replay of a previously published experiment, not an additional independent biological study or confirmatory test.

Source: Koski et al. 2018, DOI [10.1098/rspb.2018.0635](https://doi.org/10.1098/rspb.2018.0635). [Original workbook](https://zenodo.org/records/4969330), Dryad DOI 10.5061/dryad.5nj81nf, exact MD5 2d26307743e8a22384781854b8f2f33b. Source workflow run 48310112429 recovered and inspected the original file. It contains 23 survey populations, 109 hand-pollen flowers from five source populations, separate pollen deposition and removal assays, and a single-visit seed assay. There is no assumed individual-level join between destructive measurements. The population survey is from 2016; the assay weights are same-study, separately measured functional quantities, not external-programme estimates.

## Fixed comparisons (before calculating the new validation results)

The response is the authors' supplied nonnegative pollen-limitation index (PL), primarily square-root transformed as in the paper. The workbook metadata describes a control-fruit denominator; therefore we do not convert the index to a percentage loss or assume that its denominator matches other PL studies. Use exactly the same 23 populations in every model.

Use unpenalized intercept-plus-linear fits on training groups only. Primary features: log(0.1 + total visitation); bumblebee-only; female-phase visitation weighted by source fixed female fractions; female-phase deposition weighted by pollen grains/visit; female-phase seed service weighted by published Table 2 single-visit seed means (11.52, 7.24, 3.03); pollen depletion alone; total plus small-bee share (equal-complexity compositional comparator); pollen plus depletion; seed service plus depletion; three separate guild rates; geography-only and intercept controls. Assay-derived weights are normalized into Bombus-equivalent visit-rate units before log transformation. The depletion proxy uses reported male-phase pollen removal minus female-phase deposition; source row arithmetic is checked. These are potential functional rates, not actual per-population measured seed delivery or causally identified loss. Coefficients of predictors remain unconstrained.

Primary comparison: seed service plus depletion versus total and seed-only, with the equal-complexity composition model and three-guild model as falsifiers. Also inspect positive-service-only improvement. Leave one entire population out and hold out three ordered latitude bands and three longitude bands, defined without the outcomes. Sensitivities: original PL index (untransformed), log offset 1, raw single-visit seed means in place of published fitted means. All alternatives will be reported, not selected on observed performance.

A separate hand-pollen analysis leaves one of the five maternal/paternal source populations out. Compare linear dose response to a nonnegative-slope plateau model; choose breakpoints using training rows only over a fixed 50–650 grain grid in steps of 25 (minimum five training observations either side). Report equal-source-population RMSE and pooled flower RMSE, without treating flowers as independent geographic replicates. This compares predictive shapes, not a measured universal pollen threshold.

The analysis is outcome-aware because the authors previously reported the regression and saturation result. Spatial bands are three coarse, overlapping-design sensitivity checks, not independent external datasets. The function weights were estimated in the same programme; their sampling uncertainty is not propagated. The same study cannot establish a generalized transfer law or causal conversion mechanism, even if its out-of-population diagnostic improves. No strict H1 admission or ALAN effect changes.

Reproduce: `python scripts/analyze_koski2018_function_transfer.py --out outputs/koski2018_analysis.json`. Report completed source-run numerical results only after the hash and full tests pass.


## Source-run result, 2026-12-09

Source run [48311045182](https://github.com/zuizui0223/iwe/actions/runs/48311045182) passed five unit tests and computed the prespecified population analyses. The initial run had blocked the secondary hand-pollen test because six verbatim POP strings appeared rather than five. Source counts are AL2012 25, ALBG 13, IA10 32, IA10 followed by a single space 2, MO115 32, PA27 5. The only difference between the two IA10 labels is formatting whitespace. The correction strips whitespace after an exact raw-count check, keeping all 109 observations and preventing the same source population from leaking across the holdout. The secondary analysis is rerun after that correction.

### Primary cross-validation results (same 23 populations; transformed PL scale)

| Model | Population holdout RMSE | Latitude-band RMSE | Longitude-band RMSE |
|---|---:|---:|---:|
| Intercept | 0.22128 | 0.22510 | 0.22457 |
| Total visits | 0.21340 | 0.24010 | 0.21290 |
| Bombus alone | 0.16181 | 0.15691 | 0.15994 |
| Female-phase access | 0.21731 | 0.24227 | 0.21775 |
| Pollen-weighted visits | 0.22164 | 0.24158 | 0.22240 |
| Seed-weighted visits | 0.22584 | 0.23377 | 0.22443 |
| Depletion alone | 0.21231 | 0.23704 | 0.21007 |
| Total plus small-bee share | 0.17585 | 0.17684 | 0.16492 |
| Pollen service plus depletion | 0.18792 | 0.19290 | 0.19575 |
| Seed service plus depletion | 0.17107 | 0.16813 | 0.17166 |
| Three guild rates | 0.15560 | 0.14165 | 0.14083 |
| Geography | 0.22877 | 0.20902 | 0.25552 |

Seed service plus pollen-depletion proxy reduced RMSE relative to total visits by 19.84%, 29.98%, 19.37%, respectively (13/23 populations, 3/3 latitude bands, 2/3 longitude bands lower squared error). Relative to seed service alone, reductions were 24.25%, 28.08%, 23.51%. The latter is the stronger matched falsifier for positive-service-only accounting. However, pollen-weighting or seed-weighting alone did not improve population holdout prediction. The full two-proxy model was worse than Bombus alone and the three-guild model in every split. Compared to the equal-complexity total-plus-small-bee-share model, its improvement was 2.72%, 4.92%, and -4.09%. **No robust unique predictive advantage of assay-based mechanism compression over simple visitor composition.** The guild model's full-data R2=0.62965 and total model's R2=0.10351 reproduce the original published rounded values. Raw single-visit seed means in B/M/H order were 11.5161/7.2407/3.0303 (31/54/33 flowers), confirming the published rounded means.

This supports accounting for both reproductive service and an adverse interaction component relative to simple total abundance. It does not establish that estimated depletion is the causal limiting mechanism: every proxy is constructed from the same three rates, fixed same-programme assay coefficients and female/male phase shares. No causal mediation, external transport, proof of irreversible loss, or pooled effect is inferred. The PL outcome is an observational population-level supplementation contrast, not a directly measured seed count.
