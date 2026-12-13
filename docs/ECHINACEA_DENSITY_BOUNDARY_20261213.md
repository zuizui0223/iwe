# Is initial seedling density responsible for attenuation of mating opportunity?
2026-12-13. Follow-up of #151 using the same Waananen 2024 natural cohort (DOI 10.1086/730112; DRUM 10.13020/b74k-7f48), not a new independent study. Richardson et al. 2024 Ecology ([DOI 10.1002/ecy.4331](https://doi.org/10.1002/ecy.4331)) uses an overlapping natural cohort and reports positive association of survival with distance from maternal plants, but no detectable local conspecific-density association (12 cm neighborhood) or population size association. The authors' published result is not a new IWE estimate. Official companion data: [Figshare v1](https://doi.org/10.6084/m9.figshare.23808870.v1). Retrieve/checksum-inventory companion files, then hold any individual join until exact ID and outcome agreement are verified. No coordinates or row values exported.

## Fixed extension before source output
Use #151 strict 1276 circles, 891 initial seedlings; conditional survival models only 304 initially occupied circles. For every age fall–8, outcome is recorded living count divided by initial detected count. Linear probability models with site-label×cohort intercepts, log1p normal heads and log2 search area, log2 initial detected seedlings per searched square metre, and standardized log mating potential. Estimate each added predictor alone and jointly. Weights initial count (per-seedling) and equal circle; cluster bootstrap and leave-site-label-out coefficient stability. Compare primary MP1, MP2 and literal site grouping. Density is a proxy of detections, not observed close-neighbor competition. Log count and log density are algebraically interchangeable given log search area. Do not model them as separate predictors.

Test whether density is positively associated with MP within occupied circles, a necessary condition for a simple high-MP → greater density → lower survival explanation. Conditioning on emergence can induce selection and collider bias. No causal mediation or equivalence claim. Also use site-held-out binomial survival forecasts with cohort, heads, area and density or MP, then multiply by the known initial count, preserve zeros and assess how much of the earlier count-slope trajectory is recovered. All competing models use identical target circles and denominators; Brier loss for conditional survival, no target-site fitted outcomes. This is not a prediction of emergence or a causal decomposition. The primary study's measured mortality and mate potential do not include exact microsite conditions; actual density or distance must be tested in companion data if joinable. No strict H1 promotion.

## Verified initial-density results and companion source availability

First run 49043641969 passed four tests but failed on rank deficiency in within-stratum modeling and on the Figshare file URL field. Fixed only constant-within-stratum covariate handling (unestimable coefficients explicitly null, no false zero effect) and official URL key. [Corrected source run 49043782702](https://github.com/zuizui0223/iwe/actions/runs/49043782702), five tests, [receipt 16646560953](https://github.com/zuizui0223/iwe/actions/runs/49043782702/artifacts/16646560953). Search area is absorbed by the original site-prefix × cohort fixed effects in the occupied-circle panel. Literal site grouping has 14 occupied labels vs 15 in the primary; its independently varying area is estimable in only a subset of bootstrap resamples. No guessed site merges. 304 occupied circles, 891 seedlings, 68 primary blocks. Observed initial density median 2.196/m², range 1.273–85.211/m². Initial log2 density slope on standardized MP +.15068 [site bootstrap -.07398,.34486] in occupied circles.

Primary per-initial-seedling weighted joint linear probability coefficients (proportion alive relative to initial detections): log2 initial density coefficients at fall, age 1,2,3,4,5,6,7,8 = .01459,.02319,.00951,.03043,.01629,.01672,.01469,.01574,.01906. All positive, not consistent with simple negative seedling-density survival hypothesis. Selected 95% descriptive site-label intervals: age 1 [.00126,.04337], age 3 [-.00399,.04929], age 8 [.00290,.03275]. Equal-circle age 8 .00808 [-.01377,.02614]. MP2 and literal-site sensitivity remain positive. This is not a formal multiple-age positive-effect test or causal facilitation claim. At age 3 standardized MP slope before/after density adjustment -.05698/-.06955; adding density does not explain negative association. Age 8 -.02254/-.03042 (intervals span zero). Selection into occupied circles and unmeasured microsites remain.

Held-source-site conditional survival forecast at age eight: equal-site Brier baseline .08740, plus density .08723, plus MP .08889, joint .08861. Predicted relative count slope baseline +.19798, density +.21322, MP +.12920, joint +.14320 versus observed -.14054. Density alone does not reproduce attenuation; adding MP reduces the predicted positive association but does not reproduce observed late negative point estimate. This is a conditional forecast using known spring emergence, not prediction of total recruitment. No statistically established negative population-level age-eight effect.

Official companion Figshare v1 manifest and all seven files verified. Current data.csv id 41774313, MD5 f2d7ac23dc459e0ceabbbbec4c90bb58, SHA256 cf5da5fe88e5319742484b80e2c1b9f1f8e4652765e0038cb9012ad4b464c20a, 10,950 rows, eight columns slingCd,newLD,slingYr,year,site,distMat1,max.fl,lwd. Source paper DOI 10.1002/ecy.4331 reports distance from maternal plant positively associated with long-term survival, no detected local-density effect; its local density predictor averages measurements over years lived, so it is not certified as pre-survival exposure. Do not put lwd into a causal baseline model.

Follow-up: exact shared seedling ID and cohort, require all nine age-zero-to-eight states agree between tables and a constant finite nonnegative distMat1; primary retains only fully matched circles and sensitivity all individually verified seedlings. Within-circle distance rank association, then within-site/cohort conditional MP and density slopes on common seedlings with and without distance. Maternal distance unit not certified from the CSV; use standardized ranks rather than invent a raw unit or doubling. Hold discrepancies and do not count the two overlapping publications as separate studies. Results pending source replay.


## Verified companion-distance join and mechanistic boundary

Initial exact-join model fit at 7691ae9 completed but failed writing JSON because the informative-circle count was a NumPy int64. Converted that count to a native integer; no source values or estimator changed. [Full corrected replay 49044188503](https://github.com/zuizui0223/iwe/actions/runs/49044188503) and ordinary CI 49044188516 succeeded at a5ee9d1896162614fdf0d3b7fcdef00eed9647a8, with six focused tests and [numerical artifact 16646338312](https://github.com/zuizui0223/iwe/actions/runs/49044188503/artifacts/16646338312).

The Waananen table contains 917 seedling IDs, Richardson 886. All 886 Richardson IDs are present in Waananen; 31 Waananen-only. Across 10,944 overlapping seedling-year records, five recorded states disagree. In the strict #151 panel of 304 occupied circles/891 seedlings, hold 31 absent companion IDs and one individual with disagreeing age-zero-to-eight states. Thus 859 individually verified seedlings from 292 circles are available. Primary further holds every incompletely matched circle (18 circles from strict roster), retaining 757 seedlings in 286 circles, 141 circles informative for within-circle distance variation. 85/757 recorded alive at age eight; individual-match sensitivity 96/859. No outcome or ID imputation. All 859 verified companion seedlings have lwd constant across recorded years, consistent with the source's retrospective average, and not usable as initial local density. No spatial coordinates recovered.

### Distance conditional on the same focal circle

Linear probability coefficients (recorded survival from initial spring, per 1 SD of standardized rank of distMat1, not per metre or doubling); within-circle centering, site-label bootstrap descriptive percentile intervals.

| Age | Primary distance slope | Primary 95% interval | Individually matched sensitivity |
|---|---:|---:|---:|
| Fall | -.00238 | [-.03815,.02376] | .02472 |
| 1 | -.00354 | [-.05204,.02404] | .03080 |
| 2 | .00555 | [-.05516,.05356] | .03135 |
| 3 | .01710 | [-.02992,.06415] | .03525 |
| 4 | .02153 | [-.01894,.05484] | .03227 |
| 5 | .02044 | [-.00603,.04848] | .03212 |
| 6 | .03325 | [.00217,.06047] | .04342 |
| 7 | .04230 | [.01664,.05880] | .05146 |
| 8 | .04412 | [.01627,.06344] | .05284 |

Age-eight sensitivity interval [.02561,.07224]. The age-eight primary single-site omission range [.03524,.05005] remains positive. These are pointwise descriptive intervals, not age-family multiplicity-adjusted inference or identification of a unique age of onset. Same-circle comparisons control shared circle-level conditions, not seedling-specific microsites, actual parentage, seed quality, or dispersal/competition causation. The result strengthens the source's reported maternal-distance association at a different within-circle estimand, not an independent replication.

### Does distance explain the mating-potential attenuation?

Same 757 seedlings, site-prefix × cohort intercepts, normal head count and initial detected density. Area is absorbed by the strata. Standardized log mating-potential slope before and after adding distance rank:

| Age | MP + density | MP + density + distance |
|---|---:|---:|
| 2 | -.05780 | -.05988 |
| 3 | -.06762 | -.07128 |
| 6 | -.07006 | -.07278 |
| 8 | -.04672 | -.04996 |

Age-eight adjusted MP interval [-.10878,.00367]. The 859-individual sensitivity also moves negative (age eight -.02674 to -.03142). Primary distance rank on MP, adjusting density and normal heads, +.11006 [-.10160,.18489]; individually matched +.11927 [.00614,.17567]. No stable evidence that higher mating potential puts offspring closer to the putative maternal plant, as required by a simple adverse-distance mediation account. Distance adjustment does not remove the negative conditional MP association; the density association likewise does not supply the proposed negative-density pathway. Changes in coefficients are descriptive conditional associations, not causal mediation.

The original papers overlap almost entirely and must be counted as one natural-cohort programme. The strongest conclusion is that two plausible **measured proxies** fail to explain the temporal erosion through the simple proposed mechanisms. Initial detected density does not predict more death; same-circle distance predicts better late survival but fails to account for the conditional MP relation. Actual competition, microclimate, pathogen exposure, genetic quality and other microsite processes remain unidentified. Do not claim facilitation, pathogen-mediated mortality, genetic causation, an exact transition year, or equivalence. No new strict H1 effect.

**Decision:** freeze this natural-cohort diagnostic; move to an independent seed-addition or factorial density/distance/environment manipulation with actual pre-outcome neighbor density and survival. Do not reuse the two overlapping natural-cohort papers as independent studies.
