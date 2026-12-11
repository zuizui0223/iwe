# Does mating-network contraction reach maternal fecundity?
Date 2026-12-11. Same Barbot programme as #145/146; not an independent replication.

Barbot et al. 2026, PLOS Biology DOI [10.1371/journal.pbio.3003579](https://doi.org/10.1371/journal.pbio.3003579), [original archive](https://doi.org/10.5281/zenodo.21628183). The published experiment uses separate observation-derived mate opportunities and genetic paternity. It reports different Bateman gradients between female and male function and a danger of correlating genetic mate number with the outcome that defines it. The present extension avoids that part-whole relationship. We test whether observation-only network variables contribute to **held-session maternal seed and fruit output prediction**, rather than treating an association of realized mate number with realized offspring number as mechanistic evidence.

## Fixed design before numerical output

1. All 16 sessions: remove selfed assigned progeny from the original paternity matrix (741 assigned outcrossed germinated offspring). Exact without-replacement rarefaction of 10 sampled outcross offspring per session for expected directed links, maternal plants and paternal plants. These are sampled realized-network coverage statistics at equal total genetic sampling; not equal sampling per mother or complete realized networks. Report raw link count alongside. Compare dose means, shared printed session-prefix contrasts, descriptive whole-session bootstrap. No universal density claim from two shared blocks.
2. Author's observation-only 10-visit carryover partner count fields (inbound and outbound), no genetic mate count. Author R code explicitly turns missing mate count into zero if a plant was visited; for a plant not visited no observed nonself mate exists. This convention yields zero potential partners for unvisited plants in this population-level diagnostic. Keep audit of these missing fields. Source counts for all 16 sessions are author-derived, not a claim of full independent path reconstruction of high-dose treatments.
3. Direct geometry panel (same 13 sessions as #146): count directed contact pairs over preceding 1–10 visits, then inbound contact volume, degree, and inverse-Simpson concentration (zero at no contact). Contrast expected random-order counts preserving observer-specific plant visit counts. The expected matrix is an analytical benchmark, not realized pollination. 
4. Target independently measured maternal fecundity (author estimated seed output nbGr_SR_sum before germination weighting and nb_frt fruit count). Missing seed count is retained missing except where a recorded zero fruit count certifies no seeds; no paternity conditioning. Baseline log1p bee abundance, flower count, total visits, distinct flowers visited. Add author partner counts, directed contact volume, volume plus topology, or expected-order features; all models compared on identical complete rows. Fixed ridge penalty 1 on standardized train-only predictors; log1p target; hold out sessions and whole printed prefix groups; report equal-session RMSE plus centered residual diagnostic. Report all 16-author, 13-direct and low/medium-only direct panels, both seed and fruit. Only one high-dose direct session, so do not estimate a density-by-network interaction.

This is a within-programme prediction test. Paternity-derived features never enter fecundity models; no causal mediation, actual pollen deposition, lifetime recruitment, or new strict-H1 effect. Network comparisons of offspring are not additional independent programmes. Final numerical results to be added after source verification.


## Completed source results

[Run 48706222723](https://github.com/zuizui0223/iwe/actions/runs/48706222723), initial analysis head 5028bd6fcddf0d335f3b989b9b52e74fb46d437d: five focused tests and full source replay passed; [numerical receipt](https://github.com/zuizui0223/iwe/actions/runs/48706222723/artifacts/16483867333). All 160 source seed-output values and author partner-count fields were available. One fruit count is missing; fruit models use 159 plants overall and 129 in the direct geometry panel. No zero-filling of unknown fruit counts. The source seed estimate has 23 recorded zeros (20 in direct panel). The paternity and visit-count gates match #145.

### Opportunity, realized network and fecundity

Equal-session means:

| Outcome | One bee (6 sessions) | Two bees (6) | Four bees (4) |
|---|---:|---:|---:|
| Total visits per plant | 11.2167 | 17.6333 | 38.6250 |
| Author nonself observational inbound degree | 3.1833 | 5.6333 | 7.5500 |
| Assigned outcross offspring | 37.50 | 42.33 | 65.50 |
| Observed outcross directed edges | 15.1667 | 18.5000 | 25.2500 |
| Rarefied edges, k=10 outcross offspring | 6.2324 | 7.4092 | 8.2361 |
| Rarefied maternal individuals | 4.4945 | 5.0403 | 6.0192 |
| Rarefied paternal individuals | 4.5895 | 5.1605 | 5.0481 |
| Estimated seed output/plant | 41.2667 | 41.3833 | 62.8250 |
| Fruit count/plant | 5.8500 | 5.5185 | 7.2000 |

High-minus-low observational degree +4.3667 (descriptive session bootstrap [2.1000,6.0333]; shared prefix-block differences +2.6000,+5.6000). Rarefied edge difference +2.0037 [.0841,4.4258], but opposite shared-prefix differences -.2329,+3.9776. Rarefied paternal coverage +.4586 [-.9615,2.1326], seed output +21.5583 [-9.9754,54.3250], fruit output +1.3500 [-1.7833,4.5754]. No resolved high-minus-low fecundity or paternal-coverage advantage. An extreme low-dose session 3.FA2 has one directed realized link among ten assigned outcross offspring. Omitting this session reduces the rarefied edge contrast to +.9573 and reverses the paternal-coverage contrast to -.2593; source opportunity degree remains +3.95. All low/high single-session omissions preserve positive point differences in degree and rarefied edges, but do not establish significance or block replication. These are different measures with different denominators; relative response is not a measured transmission fraction. The k=10 network rarefaction preserves each session's distribution of maternal sampling and germination/assignment selection, rather than standardizing sampled mothers.

### Fecundity prediction without part-whole paternity coupling

Log1p outcome RMSE, equal experimental session weighting, same rows in each panel. Baseline includes bee abundance, flower number, total visits and distinct flowers visited. All training scaling/fit exclude the target session or prefix. Lower is better.

| Panel and outcome | Holdout | Quantity | + author inbound degree | + directed volume | + directed volume and topology | + shuffled volume and topology |
|---|---|---:|---:|---:|---:|---:|
| All 16, seed | Session | 1.18620 | 1.18819 | — | — | — |
| All 16, seed | Prefix | 1.24144 | 1.24461 | — | — | — |
| 13 geometry, seed | Session | 1.14386 | 1.14744 | 1.13490 | 1.14067 | 1.15961 |
| 13 geometry, seed | Prefix | 1.20829 | 1.22625 | 1.19125 | 1.22997 | 1.24304 |
| 12 low/medium geometry, seed | Session | 1.17240 | 1.17714 | 1.16162 | 1.17367 | 1.18970 |
| 12 low/medium geometry, seed | Prefix | 1.23265 | 1.24684 | 1.21536 | 1.25347 | 1.26911 |
| 13 geometry, fruit | Session | .50467 | .51523 | .50911 | .51422 | .50705 |
| 13 geometry, fruit | Prefix | .52481 | .54134 | .52825 | .54215 | .54354 |

Adding directed contact volume yields only .78% / 1.41% seed RMSE reductions in the 13-session panel (11/13 and 12/13 sessions lower MSE); .92% / 1.40% in the 12 low/medium panel. Adding degree and effective partner count to volume worsens prediction relative to volume in all these panels; relative to the quantity baseline, the full topology addition is +.28% / -1.79% improvement in the 13-session panel, -.11% / -1.69% in the 12-session panel. All direct geometry fruit extensions worsen RMSE. The two author degrees together likewise worsen all-16 seed RMSE by .15% / .79% and fruit RMSE by 2.54% / 2.71%. These fixed-model diagnostics do not establish the absence or equivalence of a biological effect. One high-dose direct geometry session remains insufficient for a density-by-geometry interaction. No explicit causal test or external validation.

The result is a separation of estimands: #146 showed a large conditional donor-identity log-loss improvement using ordered contact paths (12.35% against donor activity). Here, the number/concentration of pre-pollination network opportunities gives no robust gain for predicting maternal seed/fruit output beyond visit quantity. The two tasks differ in targets, loss functions and sample eligibility; do not statistically compare percentages across them as if common units. The specific directional information used for father identity is not identical to row-level degree/volume summaries. This is compatible with the hypothesis that temporal path structure matters for the identity of pollen parents without providing much information on maternal fecundity, not a proven biological decoupling, pollen competition mechanism, or universal buffering. Male reproductive success was not modeled here. No independent replication, new H1 effect, or measured recruitment. Do not reuse this single programme as another study in synthesis.
