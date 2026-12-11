# Does the pollination network redistribute male more than female reproductive success?
2026-12-11. Same Barbot programme as IWE #145–147. [Barbot et al. 2026, PLOS Biology](https://doi.org/10.1371/journal.pbio.3003579); [original data](https://doi.org/10.5281/zenodo.21628183). The paper already reports stronger pre-pollination Bateman gradients for males and predominance of post-pollination fertilization in variance decomposition. This extension asks whether observational network information improves held-session prediction of **allocation among plants**, using matched sex-specific endpoints, not whether the original result is novel.

## Design fixed before source results

Construct original parentage matrix for each of 16 ten-plant sessions. Female is the row margin and male the column margin. Exclude selfed progeny (741 assigned outcrossed germinated offspring). Both margins have exactly the same total, so a mean total male loss greater than female loss is impossible on this accounting basis. Compare sex differences in concentration (unbiased same-parent probability for observed count samples; HHI for estimated weighted shares), dose differences and the two shared prefix-block contrasts. Retain assignment selection and the finite sampled offspring count as limitations. Additionally multiply each original maternal row (including self before excluding diagonal) by estimated seeds per assigned offspring or germination-weighted estimated seed budget per assigned offspring. These follow the published accounting idea; audit against supplied source fields. No assigned offspring means the budget cannot be allocated, not that reproduction is zero. Report every unallocated seed budget and source disagreement. These weights cannot recover true selfing at fertilization, actual unassigned offspring identities or individual survival.

The response is each sex's distribution of the same outcross reproductive budget within the session. Fit the same fixed-ridge multinomial-share softmax model separately to each role, equal session weights, log1p flower/visit/distinct visited flower predictors. Include all ten plants including observed zero assigned success. Train-only scaling and estimation; hold out one session or all sessions of a printed prefix. Add role-specific observational mate degree; in the 13 geometry-eligible sessions add directed contact volume, degree and effective number, or shuffled expectation. Matched panels, count and weighted views, 12 low/medium-only sensitivity. Compare cross-entropy gains between sexes on the same sessions. This is a prediction of relative allocation, not a regression of number of genetic mates against the number of offspring that defines it; no target paternity used as predictor. Descriptive paired session bootstrap conditional on overlapping training folds. Fixed ridge .05, no outcome-dependent hyperparameter search.

Additional diagnostic: propagate the earlier conditional donor probabilities (#146) into paternal margins under (i) the actual maternal outcross margin (uses outcomes, diagnostic only), (ii) an equal-mother hypothetical margin, and (iii) the held-session activity model of maternal share (outcome-free prediction). Use identical fixed lag 10 and mixture .5 for ordered, reversed, undirected and expected random order; donor-visit and uniform baselines. Report marginal log loss and comparisons. This separates information about maternal output from conditional sire identity; not a causal intervention. Prior parameter choice from same dataset, not independent confirmatory validation.

No novel independent programme or strict H1 effect. No claim of pollen transport measured or of a causal sex-specific effect of density; only one high-dose geometry session. All numeric results to be appended after replay.


## Completed original-data replay and interpretation

Initial source workflow 48709453453 failed during JSON serialization after four unit tests and the numerical analysis, due to an np.int64 audit scalar. The correction casts the audit count and converts NumPy scalars explicitly while keeping nonfinite JSON values disallowed; no estimator or source values changed. The corrected [source run 48709590355](https://github.com/zuizui0223/iwe/actions/runs/48709590355) and ordinary CI 48709590347 succeeded at head 90b6ffe391959e5618a045c81a4e0ac6b413fd7d; five unit tests passed. [Complete numerical receipt](https://github.com/zuizui0223/iwe/actions/runs/48709590355/artifacts/16485169273).

### Matched reproductive budgets and source replay

All 16 sessions have the seed-weighted view: total estimated maternal seed budget 7472, 9 seeds across four positive-budget mothers with no assigned progeny cannot be allocated. These are unallocated estimated seeds, not known outcross losses. For the germination-weighted view, hold sessions 3.FO2 and 4.FA2 because a nonzero/unknown seed budget has missing germination-weighted output. Across the other 14 sessions the total estimated budget is 6531.23745, unallocated 3 across two positive-budget mothers. Reconstructed outcross male/female weighted margins agree with all supplied SR_*_out_share and SR_*_out_share_viab entries to <1e-6 (160/160 values per role for seed, 140/140 for germination; max error <5e-13). This validates the published arithmetic, not the assumptions of extending assigned-paternity fractions to all seeds.

| View | Bees | Female concentration | Male concentration | Male minus female |
|---|---:|---:|---:|---:|
| Assigned same-parent probability | 1 | .32285 | .30368 | -.01917 |
| | 2 | .19003 | .17582 | -.01421 |
| | 4 | .11890 | .19204 | +.07314 |
| Seed-weighted HHI | 1 | .37730 | .31954 | -.05776 |
| | 2 | .28170 | .23843 | -.04326 |
| | 4 | .19228 | .22444 | +.03216 |
| Germination-weighted HHI | 1 | .36785 | .33326 | -.03459 |
| | 2 | .28790 | .24349 | -.04441 |
| | 4 | .18476 | .24563 | +.06087 |

Assigned high-minus-low difference of the male-minus-female concentration contrast +.09231, descriptive session bootstrap [.02361,.18077]; shared prefix differences +.09223 and +.02939. Seed-weighted counterpart +.08992 [.00956,.17254], shared prefix contrasts +.07683,+.02349. Germ-weighted (5/6/3 sessions) +.09546 [.04456,.14932], prefix contrasts +.07776,+.08379. The weighted and unweighted measures differ in finite-sample correction; compare direction, not a pooled effect. Same-parent probability measures concentration among the sampled assigned offspring, not lifetime variance in individual fitness. Both sexes have the same total within each session by accounting; the result is sex-specific redistribution. In this study, higher bee abundance corresponds to a larger decline in maternal than paternal concentration (not greater male loss under scarcity). No robust causal dose effect can be established from only two shared prefix blocks, and the same experiment is not a replication of the paper. The germination-weighted view has a different session roster.

### Held-session prediction of matched relative reproductive allocation

Gains are reduction in marginal cross-entropy in nats versus the activity model, on the same outcross offspring and sessions. Positive is improvement.

| View / panel / added feature | Female gain | Male gain | Male minus female gain [descriptive paired interval] |
|---|---:|---:|---:|
| Assigned all 16, author degree | .00075 | .02015 | .01940 [-.01510,.06058] |
| Assigned direct 13, volume | .03668 | .02022 | -.01646 [-.06716,.02785] |
| Assigned direct 13, full topology | .02335 | .03090 | .00755 [-.05170,.06838] |
| Seed weighted all 16, author degree | -.00327 | .03249 | .03576 [-.00800,.08803] |
| Seed weighted direct 13, author degree | -.00771 | .04825 | .05596 [.00174,.12160] |
| Seed weighted direct 13, full topology | .02034 | .05804 | .03770 [-.03885,.12358] |
| Germ-weighted direct 12, full topology | .02203 | .04970 | .02767 [-.03959,.10384] |

The selected seed-weighted direct-panel author-degree comparison has a positive descriptive interval, but the all-16, prefix-holdout, raw-assigned and germination-weighted comparisons do not resolve the sex difference. Directed volume alone has greater female than male gain in the raw and seed-weighted geometry panels. Full topology gains tend to be larger for male but the paired intervals span zero. This does NOT independently establish a stronger male network effect, nor refute the original paper's different Bateman-gradient estimand. All 18 model panels and fold results are retained; no post hoc best-model promotion.

### From conditional father identity to paternal marginal contribution

Fixed lag 10 and mixture .5, matching earlier sensitivity; mean cross entropy of paternal shares:

| Paternity view / maternal allocation used | Donor-visit baseline | Ordered contacts | Baseline minus ordered |
|---|---:|---:|---:|
| Assigned, observed maternal margin | 2.21683 | 2.17587 | +.04095 |
| Assigned, held-session predicted maternal margin | 2.26056 | 2.26323 | -.00267 |
| Seed-weighted, observed maternal margin | 2.24921 | 2.16987 | +.07934 |
| Seed-weighted, held-session predicted maternal margin | 2.27812 | 2.27269 | +.00543 |
| Germ-weighted, observed maternal margin | 2.25450 | 2.17693 | +.07757 |
| Germ-weighted, held-session predicted maternal margin | 2.29493 | 2.30097 | -.00604 |

With observed maternal seed-weighted margins (outcome-informed diagnostic), ordered contacts improve over donor visits in 11/13 sessions, gain .07934 [.01266,.15392], and over shuffled expectation in 13/13 sessions, .08169 [.05640,.10725]. The comparable prospective gain using an activity-predicted maternal allocation is .00543 [-.05951,.07881], only 7/13 sessions improve. Prefix holdout also yields just .00272 [-.06209,.07636]. The raw and germination-weighted prospective gains are near zero or negative. All observed-margin, equal-mother and predicted-margin controls are retained. The direction effect observed previously for conditional father identity (#146) therefore does not robustly propagate to prospective paternal reproductive allocation when maternal reproductive allocation is unknown. This is a bottleneck in this model and data, not proof of biological causation; the conditional paternity model is fixed from prior work on these data, and better maternal-resource models or direct pollen measurements remain untested.

**Conclusion:** support for sex-specific concentration responses and direction-dependent conditional parentage, but no robust male-specific prospective allocation advantage from topology. The strongest new evidence is the separation of conditional pollen-parent identity, maternal reproductive budget and marginal paternal contribution. No claim of stronger absolute male loss, no new strict H1 effect, no independent study replication. Prioritize independent programmes with matched movement, maternal output and paternity before more tuning of this experiment.
