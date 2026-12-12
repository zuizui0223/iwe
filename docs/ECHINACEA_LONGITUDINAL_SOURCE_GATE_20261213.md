# Echinacea: long-term fitness source gate and directional phenology hypothesis

Date 2026-12-13. Independent of Barbot and Rhodes; Ison 2014 and Waananen 2025 share the 2005 Echinacea parental experimental cohort, not independent replications. Source: [Waananen et al. 2025, New Phytologist](https://doi.org/10.1111/nph.70240), [official DRUM deposit](https://hdl.handle.net/11299/271643); [Ison et al. 2014](https://doi.org/10.3732/ajb.1300065). Separate natural-cohort design [Waananen et al. 2024](https://doi.org/10.1086/730112), [DRUM data](https://doi.org/10.13020/b74k-7f48), with geographic coordinates intentionally withheld. No attempt to recover restricted geographic information or contact authors.

## Published evidence and independent test specification

The 2025 study follows 436 assigned offspring (selected after germination, planting and paternity assignment) through 2022. Parental distance is distance between source populations, not the observed flight distance between parents in the common garden. Flowering start-date difference is maternal minus paternal, not independently measured pollinator activity overlap. Fitness endpoint is cumulative flowering heads, not directly counted seeds or lifetime fitness. Source reports positive source-distance × signed asynchrony interaction; the Ison 2014 paper reports higher mating likelihood for spatially close and synchronous plants. Do not multiply the two published model results: different selection stages and different distance definitions, incomplete cohort linkage. The 2024 natural-cohort study reports initial recruitment association with mating potential, absent detectable association with the eight-year survivor count. This is published context, not our new effect estimate.

Before analyzing: verify released fields and IDs, keep deaths/nonflowering as zero only per documented status rules, respect 2006–2022 endpoint and censoring. If the 2025 individual data contain both parent IDs, original fruit position, source-population distances and annual outcomes, compare signed versus absolute difference using identical offspring rows, conditioning on parental source distance and planting design. Hold out maternal families and, as sensitivity, paternal families or parent-source populations; repeated sibling observations are not independent. Avoid treating annual cumulative flowering heads as independent annual outcomes. Evaluate ever flowered and zero-inclusive cumulative heads separately; annual survival trajectory only with known risk sets. Do not extrapolate to all sown offspring or identify genetic effects from observational cross differences. Test whether time-direction × source-distance information survives within-maternal comparisons; distinguish direction from absolute overlap. If same-cohort linkage to 2014 candidate-pair data is not supported by exact identity, no cross-stage multiplication. No strict seasonal H1 admission.

## Retrieval

Direct public browser/handle lookup failed and local runtime DNS failed. Run one bounded public DSpace API probe for each of the two official records. Exact title and identifier match is required; ORIGINAL bundle and checksum verified before schema inspection. Only schemas, hashes and missingness counts are emitted, never location coordinates or raw observation values. No downloaded code executed. Archive members inspected without extraction. Access failure is explicitly recorded, not treated as no ecological effect. A successful workflow does not itself mean data acquisition or a model fit.


## Source acquisition and coding gate

Official DRUM public API succeeded. The 2025 record UUID 9c53ed6d-f07d-499a-8193-7eb2a583bed6 and 2024 record UUID c555a968-bef5-4c70-800d-309c32265420 were title/identifier verified. All eight official files were downloaded and matched the repository's MD5. [Source inventory run 49017479166](https://github.com/zuizui0223/iwe/actions/runs/49017479166) and [coding audit 49017618082](https://github.com/zuizui0223/iwe/actions/runs/49017618082). 2025 data: 3961 unique outcome rows, 438 unique paternity predictor rows, two with missing source distance, exact 436 offspring join; 33 maternal and 127 paternal IDs. The source has 7 dam and 16 sire literal source-population labels (not necessarily 16 biological populations). 2024 data: 1278 mating-bout rows and 11321 seedling-year rows, with author-adjudicated newLD codes; no analysis of the 2024 cohort in this PR yet.

Use source code's explicit 2022 correction of a single known individual (ld, fl, hdCt set to zero), with exclusion sensitivity. No 2018 monitoring fields; no invented 2018 count. Thirty-one flowering-flag versus positive countable-head discrepancies are retained, as flowering need not produce a countable head. The initial full analysis run 49017816915 passed 7 tests but the source gate rejected one recorded 0->1 annual reappearance. This is an endpoint/cumulative-head analysis, not an absorbing-state survival model: retain the record, flag it, and add sensitivity excluding it together with the source-corrected 2022 row. No inferred transition or arbitrary change in source state. Check annual head total and maximum against paper, and report head-positive separately from ever recorded flowering. All original bytes unchanged.

Analysis fixed: exact join, absolute vs signed timing terms of identical dimension (distance, timing, interaction), both-term model, common fruit-position and planting controls. Train-only standardized fixed ridge models for zero-inclusive log1p heads, head attainment (binary Brier loss), final recorded alive status (binary), and conditional positive head count. Hold out each dam, sire, or maternal source-population label separately; equal held-family weighting. Within-dam demeaned models using the same covariates and biological interaction in km × 10 days; maternal and paternal cluster bootstrap separately, not joint multiway inference. The analytic results will be recorded only after verified replay.


## Completed matched-family endpoint analysis

[Source and model replay 49017968616](https://github.com/zuizui0223/iwe/actions/runs/49017968616) and ordinary CI 49017968618 succeeded at 5205e494c4d51e587076a18ac861b4f50104067c, with three source tests and four model tests. [Complete result receipt](https://github.com/zuizui0223/iwe/actions/runs/49017968616/artifacts/16635575768). No source data rows were modified or committed.

436 exact-joined offspring, 33 dams, 127 sires, 888 countable heads, maximum 32 (matches original paper), 156 ever producing a countable head, 158 ever recorded flowering, 170 alive in 2022, and 236 both zero cumulative heads and dead at final observation (matches original paper). Two predictor rows with missing source distance excluded. One missing final-year state follows the original author's explicit correction, and one recorded 0-to-1 annual reappearance remains flagged (not overwritten). The 31 annual flowering/head-count discrepancies are retained. Excluding both the corrected and reappearing individual leaves 434 offspring and the same 888 heads and 170 final-year alive records. Do not interpret the annual states as an absorbing-state model or the cumulative heads as observed lifetime seed production.

### Held-family and held maternal source-label prediction

Same offspring and fruit-position/planting-location controls across model alternatives; fixed ridge, train-only scaling, equal held-group weighting. Signed and absolute alternatives have the same number of terms. The distance-only comparator is essential to avoid overstating the gain from timing direction. These are new endpoint diagnostics, not the original Aster refit.

| Outcome, holdout | Groups | Distance only | Absolute timing × distance | Signed timing × distance | Both timing forms |
|---|---:|---:|---:|---:|---:|
| All heads, dam | 33 | .811284 | .815861 | .810420 | .815136 |
| All heads, sire | 127 | .779401 | .784442 | .776113 | .780796 |
| All heads, dam source label | 7 | .847123 | .850466 | .841720 | .845797 |
| Ever countable head, dam | 33 | .188910 | .190925 | .189418 | .191570 |
| Ever countable head, sire | 127 | .186843 | .189849 | .185556 | .188559 |
| Ever countable head, dam source label | 7 | .202142 | .204265 | .203485 | .206063 |
| Alive 2022, dam | 33 | .202356 | .204374 | .203957 | .206160 |
| Alive 2022, sire | 127 | .218074 | .219817 | .218629 | .220492 |
| Alive 2022, dam source label | 7 | .216972 | .217709 | .219430 | .220749 |
| Positive heads, dam | 33 | .716122 | .725696 | .712923 | .721226 |
| Positive heads, sire | 81 | .696944 | .706309 | .698672 | .707068 |
| Positive heads, dam source label | 7 | .686497 | .694013 | .671550 | .676792 |

Head-count scores are log1p RMSE; binary endpoint scores are Brier loss (smaller better). Positive-head panel n=156, conditional on having produced heads; others n=436. For all heads, signed vs absolute reduces RMSE by .67%, 1.06%, 1.03% (dam, sire, dam source label), but vs distance-only the reduction is only .11%, .42%, .64%. Paired held-group squared-loss differences absolute-minus-signed .00885 [-.00479,.02378], .01300 [-.00488,.03188], .01480 [.00622,.02283]. The seven maternal source labels are not seven independent experiments, and held folds share training data. For head attainment and final alive status, signed timing does not consistently improve on distance-only. The positive-head subgroup suggests a possible later reproductive-output association but is conditioned on an outcome and cannot locate a causal life-history bottleneck.

### Within-dam timing-direction interaction

Demean predictors and responses within each mother, retaining fruit-position category and planting location; interaction unit km × 10-day maternal-minus-paternal start-date difference. Separate bootstrap over dams and sires, not a joint multiway-calibrated interval.

| Endpoint/model | Interaction | Dam resampling interval | Sire resampling interval |
|---|---:|---:|---:|
| All heads, absolute timing | .01066 | [-.10295,.14423] | [-.11255,.14088] |
| All heads, signed timing | .05779 | [.00137,.10802] | [-.00523,.11130] |
| All heads, both timing forms (signed interaction) | .06228 | [.00137,.11343] | [-.00983,.11732] |
| Ever countable head, signed | .00958 | [-.02711,.04276] | [-.02796,.04266] |
| Alive 2022, signed | .01562 | [-.01429,.04420] | [-.02291,.05229] |
| Positive heads, signed | .08093 | [-.02836,.16333] | [-.04952,.17376] |

The all-heads signed interaction is positive under every single dam omission (.04208–.06987) and sire omission (.04719–.06319), but the sire-bootstrap interval includes zero. Dam resampling produced 996/1000 estimable draws (rank-deficient draws omitted). Excluding the two flagged individuals gives signed all-heads interaction .05756, maternal interval [-.00019,.11406] (498/500 estimable draws), paternal [-.00356,.11339]. The near-zero maternal interval difference cannot be attributed solely to exclusion because sensitivity used fewer bootstrap draws. Held-dam RMSE absolute .81772 vs signed .81237 vs distance-only .81322. Do not describe the effect as established independently of both parents or statistically different between endpoints. The source's original positive Aster interaction and the within-dam positive association are compatible, not the same estimator.

The strongest defensible conclusion is that the sign of parental timing contains modest information about cumulative head output in these already-established offspring, even conditional on the same dam; evidence for additional prediction above distance is small and precision is limited when accounting for shared parents. The data do not establish that flowering asynchrony causally benefits offspring, that realized pollen dispersal is the relevant distance, or that offspring benefit offsets the reduction in mating probability. The 2014 study's published mating opportunity result is not multiplied by this dataset's conditional head outcomes. 2024 mating-bout and seedling demography source files acquired but not linked/analyzed yet. No strict H1 promotion, no independent-study effect estimate or meta-analysis.
