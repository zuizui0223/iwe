# Seed number and mean seed mass: paired endpoint discordance (2026-12-10)

## Scope and source

Two **separate** exploratory panels, not a meta-analysis of a common treatment. Prior Oreocallis evidence motivates separate quantity and quality outcomes, but mass is not a direct measure of germination or offspring fitness. No strict seasonal H1 effect is added.

1. Abbate et al. (2025), [Ecology and Evolution 15:e72127](https://doi.org/10.1002/ece3.72127), Results 3.1, Table 1, Fig. 3, [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12451063/). Eight wildflower species in one insect-exclusion programme; published numeric estimated marginal means, number per inflorescence and mean mass per seed **conditional on seed-bearing inflorescences**. Data DOI 10.5281/zenodo.15360963 was identified, but raw records were not retrieved/refit here. Input transcription uses the printed means, not figure digitization. The article reports some inconsistent sample-count/weight-contrast prose (Eryngium ratio direction and some listed n). We retain mean ratios rather than deriving n or a sampling covariance from those statements. The mass units printed in the paper are retained in the source table; only within-species dimensionless ratios enter the analysis.
2. Kendall & Nicholson (2025), [Ecology Letters](https://doi.org/10.1111/ele.70036), original author GitHub treatment data blob 39a82d966afcdde670603add1c881ace8791ffe9, pinned at commit 1945b7c114ad87000608ce6018d0280001c04ef1. The source was read in full and processed in an independent JS replay before this Python implementation. 1652 rows, 140 study labels, 34 seed-mass rows from 8 labels. Exact keys use study, plant, cultivar, site, period, coordinates, year/month and additional treatment; require one arm per endpoint/contrast, same endpoint units. Flag explicit cross-site arm comments. This is secondary source extraction and may include the original authors' digitization. No fresh graphical digitization. No new independent experiment from the existing IWE diel corpus.

## 1. Insect exclusion: wildflowers

All 8 species have fewer seeds per inflorescence in the bag treatment by printed mean ratio. Six also have lower conditional mean seed mass; two have higher mass (Desmanthus +25.60%, Monarda +11.89%; only the former source contrast is significant). Equal-species geometric bag/open ratios are 0.457865 (number) and 0.577880 (mass), descriptive only; this one programme is not eight independent publications. Mass declines more than number on the log-ratio scale in six species, but the two large opposing quantity declines make the mean log-ratio ordering different. Do not choose whichever aggregate better supports the hypothesis.

| Species | Bag/open seed count change | Bag/open mean mass change |
|---|---:|---:|
| Bidens laevis | -75.00% | -76.48% |
| Desmanthus illinoensis | -85.23% | +25.60% |
| Echinacea purpurea | -38.37% | -45.34% |
| Eryngium yuccifolium | -23.01% | -42.93% |
| Gaillardia pulchella | -7.72% | -35.20% |
| Monarda punctata | -76.32% | +11.89% |
| Verbesina alternifolia | -16.67% | -63.47% |
| Verbesina virginica | -39.45% | -49.05% |

For Eryngium, Gaillardia and V. alternifolia, published mass p<.05 while count p>=.05. None of all eight published count ratio intervals (inverted to bag/open) fits wholly within an illustrative equivalence band [0.8,1.25]. This is a sensitivity criterion, not a preregistered equivalence test. Thus the three cases show **detection discordance, not maintained quantity or equivalence**, and the endpoint-dependent zero-seed selection can affect mass. A formal comparison of effects needs joint uncertainty and consistent sampling grain. Do not multiply the two estimated marginal means and label the result measured total seed biomass.

## 2. Day-only versus night-only: cross-publication source audit

| Source panel (night/day) | Species-study cells | Study labels | Opposite quantity/mass point signs |
|---|---:|---:|---:|
| All exact-key candidates | 9 | 7 | 8 |
| Literal mg or fixed seed-count mass units | 7 | 5 | 7 |
| Primary text supports endpoint meaning | 3 | 3 | 3 |

The literal-unit subset is a **candidate** panel, not certified 1-seed mass. Fleming's three cactus species share a publication and the 1990 programme; the 1996 primary table was not recovered, and the 2001 restatement reports saguaro night seed count 750.2 vs the extracted 720.5. Hold all three for source verification. Gimenez's mg/10 seeds and anomalous SE require primary source adjudication. Walter reports g per fruit, not individual mass, and some open arms are explicitly from site 2 versus site 1. Wonderlin's mg per plant is ambiguous for individual mass; hold. Jennersten has seed mass but no matching seed count. The main endpoint-supported panel does not use any of these held entries.

| Endpoint-supported study | Seed quantity (night/day) | Mean seed mass (night/day) |
|---|---:|---:|
| Vanderplanck 2020, Silene nutans, seeds/plant | 227.635 / 16.544 (+1275.94%) | .312 / .636 (-50.94%) |
| Young 2002, Silene alba, seeds/fruit | 285.127 / 124.321 (+129.35%) | .611 / .741 (-17.54%) |
| Jaca 2020, Echium simplex, viable seeds/fruit | 1.6420 / 1.8210 (-9.83%) | 6.1991 / 5.4597 (+13.54%) |

Endpoint support: [Vanderplanck](https://doi.org/10.1016/j.actao.2020.103557) abstract explicitly reports fewer but heavier seeds under diurnal access, without higher germination; [Young](https://doi.org/10.3732/ajb.89.3.433) Methods and Results distinguish seed number and mean seed mass in formed fruits and report negative seed-number/mass correlation r=-.56; [Jaca](https://doi.org/10.1007/s11829-020-09759-4) author manuscript Methods distinguishes viable seed count per fruit and individually weighed seeds in germination assay. The extracted numeric values are still the secondary published compilation, not independently validated original table values. In Jaca, individual seed weights and count-per-fruit use different subsamples; germination relationships vary by section and treatment. Young's caption calls the endpoint seed mass per fruit, but Results explicitly interpret heavier individual seeds and the reported scale is consistent with mean individual mass. Treat this as an endpoint-supported diagnostic rather than certified all-arm raw data. No covariance/interval or sign test is claimed: shared arms, nested plants and source digitization are not resolved. All four access comparisons are emitted separately by the replay, including discordant and concordant results, rather than selected on sign.

**Interpretation:** loss of all insect access and substitution between day and night access need not produce the same number–mass relationship. The eight-species removal programme mainly shows joint declines; the small diel endpoint-supported panel shows opposite point signs, with both night-favored and day-favored seed numbers. This is compatible with resource allocation, pollination quality, or selection on which seeds develop, but it does not identify any of them. In particular, heavier seeds did not germinate better in Vanderplanck 2020. We do not claim mass as fitness, universal trade-off, quality-only loss despite equivalent quantity, or a general moderator effect. No pooled estimator across the two panels.

## 3. Next test and reproducibility

Run `python scripts/analyze_seed_number_mass_discordance.py --out outputs/seed_number_mass.json`. It retrieves the pinned author file, checks the original blob, reproduces the eight-species transcription and cross-source coverage, and writes all source-level point contrasts with holds. Five tests cover data grain, positive means, site mismatch, ambiguity, and source pin.

Next priority: original wildflower Zenodo observation table (seed count + total mass on the same head; retain all zero-seed heads and plant/block identifiers) and source-checked germination experiments, especially direct seed-to-seedling follow-through, rather than inferring viability from mass. PolLimCrop DOI 10.1038/s41597-023-02797-6 has broad seed weight and seed number fields; its per-unit weight meaning is not certified and no result from that corpus is claimed. Strict H1 remains unchanged.
