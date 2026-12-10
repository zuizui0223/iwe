# Conditional genetic mate diversity and the information in ordered visits
2026-12-11. Follow-up to #145; same experimental programme, not an independent replication.

Barbot et al. 2026, [PLOS Biology](https://doi.org/10.1371/journal.pbio.3003579), [Zenodo data](https://doi.org/10.5281/zenodo.21628183). Original authors distinguished observational mate access from genetic mate success and found that abundance increased the former but not detectably the latter; they already assessed reproductive skew and pollen carry-over sensitivity. The present extension asks a different question: **conditional on an assigned outcrossed offspring, does the actual order of observed visits help identify its father beyond donor abundance and co-occurrence within observer streams?** No claim of new empirical data.

## Locked analysis before source results

Reuse exact source checks and 16 ten-plant session roster from #145. Construct directed matrices with maternal plant rows and paternal plant columns from 1,099 assigned germinated offspring; exclude 358 self assignments for the outcross panel. Keep all ten potential parents, including unvisited plants. Rarefaction without replacement gives expected number of distinct paternal identities among 2, 4, or 6 sampled assigned offspring; pairwise distinct-father probability uses the unbiased finite-sample formula. Report coverage of eligible mothers and distinguish the all-father and strictly outcrossed panels; compare both on the identical subset with >=4 outcrossed assigned offspring. Equal-mother session means, then equal-session dose summaries. Low/high comparisons include descriptive session bootstrap and shared session-prefix block means, not design-exact inference.

For the movement analysis, preserve the existing 13-session one-observer-per-bee eligibility gate (only one high-dose session). For each observer stream sum directed donor-to-recipient event pairs at lags 1 through K (K=1,3,10,30); discard self links. This is a simple count-of-contact proxy, not the original authors' specific flower-mate estimator. Calculate the expected contact matrix under uniformly permuted order of the identical observer-stream events, preserving visit counts to all plants and observer co-occurrence. For distinct donor a and recipient b in a stream of length m, the expected number at lag l is (m-l)*n_a*n_b/[m(m-1)]. The expected matrix is an analytical comparator, not actual random pollen transfer. Compare uniform, donor total visit count (+.5 smoothing), donor flower count (+.5), actual-contact mixtures, expected-contact mixtures. The latter two mix the normalized contact distribution with the positive donor-visit baseline at alpha=.25,.5,.75,.9. If a row has no potential contacts use the donor baseline. Select alpha and K separately for each model family in leave-one-session-out training (donor-only alpha=0 is an option); score held-session mean log loss among nonself assigned offspring, equal mother first, offspring-weighted sensitivity. Report a fixed K=10 alpha=.5 comparison too. This conditions on maternal identity and outcross status; it cannot estimate selfing or total fitness. The same held rows for all methods; no target-session paternity fitted. Session bootstrap of held-loss contrasts is descriptive conditional on overlapping fitted folds. No independent source transport or formal mediation. Predicted probabilities are not calibrated pollen transfer rates.

A result of positive ordered-model advantage over expected-order would support the incremental information of visitation ordering, not prove that order causes realized fertilization. A failure is informative, not proof that order never matters. No H1 promotion.


## Initial completed source replay

[Run 48668289370](https://github.com/zuizui0223/iwe/actions/runs/48668289370) succeeded with five unit tests. [Machine-readable result artifact 16465951698](https://github.com/zuizui0223/iwe/actions/runs/48668289370/artifacts/16465951698). Initial head af63b97c10fedd14b31abc91c774293b2b05e26e. On the 13 movement-eligible sessions there are 540 outcross-assigned offspring. With K=1,3,10,30, the equal-session fractions of outcross offspring whose assigned father occurs in the directed contact network are .69921/.83600/.91154/.92881; observed distinct outcross-edge coverage .58442/.74892/.87013/.90476. More permissive windows also increase potential directed edge counts (26.85/36.08/47.00/55.62 per session), so these fractions alone are not model validation.

Held-session conditional donor log loss (nats, smaller is better):

| Model | Equal mother | Offspring-weighted within session |
|---|---:|---:|
| Uniform | 2.19722 | 2.19722 |
| Donor flower count | 2.16940 | 2.17760 |
| Donor visit count | 2.11150 | 2.10479 |
| Expected random-order contact mixture, training-selected | 2.12775 | 2.10434 |
| Actual ordered contact mixture, training-selected | 1.85064 | 1.80972 |
| Expected random-order, fixed K=10, alpha=.5 | 2.10805 | 2.09185 |
| Actual ordered, fixed K=10, alpha=.5 | 1.86603 | 1.83712 |

All 13 leave-one-session-out fits select K=10, alpha=.75 for the ordered model. Versus donor visits, loss reduction .26086 nats (12/13 sessions; descriptive session bootstrap [.15314,.36808]); versus training-selected expected-order model .27711 (12/13; [.17733,.38528]). Fixed matched K=10, alpha=.5 ordered vs expected reduction .24202, 13/13 sessions. This comparison uses identical assigned progeny, and donor activity is included in both mixtures. The estimate is predictive information within the original study, not a direct measure of pollen dispersal or a causal effect on seed number.

Across all 16 sessions, expected distinct fathers among four sampled assigned outcross offspring, conditional on enough assigned offspring: 1.98541/2.32342/2.35196 (1/2/4 bees). High-minus-low +.36655, descriptive bootstrap [-.16735,.89923], opposing shared prefix block contrasts -.14106 and +.62684. Distinct-pair probability .46355/.60018/.61492, high-minus-low +.15137 [-.06866,.38712]. No resolved abundance effect on diversity; no extrapolation to mothers with too few assigned offspring.

## Additional falsification after initial result (outcome-aware)

The observed-order advantage against expected random order may come from short-range co-occurrence of donors and recipients, irrespective of direction. Compare the same lag matrices transposed (reverse temporal direction) and symmetrized (undirected local contacts), with the same training-only parameter grid, matched observations, and fixed K=10 alpha=.5. The undirected comparator preserves the total weight of each unordered plant pair exactly, unlike the random-order expectation. Also hold out all sessions sharing a printed session prefix, rather than a single session. Prefix blocks are source labels, not a certified independent external validation. No result is assigned before replay. This addresses whether forward direction adds information beyond temporally local pair association; no proof of actual pollen transfer even if it does.
