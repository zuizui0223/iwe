# Hidden post-seed inbreeding loss and conditional seed-number compensation
2026-12-11. Exploratory reanalysis of published comparative case summaries; not a new original experiment or seasonal synchrony effect.

## Source and scope

Winn et al. (2011), Evolution 65:3339–3359, [DOI 10.1111/j.1558-5646.2011.01462.x](https://doi.org/10.1111/j.1558-5646.2011.01462.x), Table 2, pp. 3348–3352, [author-hosted PDF](https://moellergroup.org/wp-content/uploads/2016/09/winnetal.pdf), and publisher HTML table. Numeric cells were manually transcribed from the complete published table and checked against the PDF pages; no graph digitization. The separate Dryad workbook (10.5061/dryad.gr43t) is identified but its raw extraction rows were not acquired or re-fitted. Table 2 contains 68 cases from 58 species (59 literal taxon labels, two Lupinus nanus infraspecific labels collapsed at binomial for the species sensitivity); 56 survival-complete, including 47 angiosperm cases. Source family and group labels are retained, not updated taxonomy. The original authors pooled some population/study estimates and did not always have matching selfing and fitness data from the same population. This table is not a collection of independent, individually followed cohorts.

The original paper already establishes stage-specific inbreeding depression, including differences among mating-system groups. The new diagnostic is **threshold crossing after the earliest stage** and the conditional extra seed requirement under a specified shift in the composition of mature seeds, rather than re-reporting the original tests.

Let E = published earliest relative fitness (selfed/outcrossed), G = relative germination, V = relative survival to flowering. D=G*V is a post-seed relative-performance component; C=E*G*V is a derived relative stage proxy. E is heterogeneous: seed number per cross, fruit set, or occasionally seed weight. C is NOT necessarily the number of flowering offspring per initial flower, and D does not certify linked cohort transitions. Survival missing values remain missing. The late adult fecundity/size proxy is held out of this analysis. No individual sample sizes, sampling covariances or independent study/programme identifiers are available in Table 2. No pooled precision-based estimator, significance test, equivalence or lifetime fitness claim.

## Main descriptive result

Thresholds chosen for interpretability (not prespecified equivalence bounds):

| Earliest relative fitness at least | Angiosperm cases with G,V | D<.8 | C<.8 | C<.5 |
|---|---:|---:|---:|---:|
| .75 | 37 | 15 | 19 | 6 |
| .80 | 35 | 14 | 17 | 5 |
| .90 | 22 | 7 | 7 | 2 |
| 1.00 | 8 | 3 | 3 | 2 |

In the .8 panel, 32/35 D<1, 14/35 D<.8; median D=.844237. At germination alone, 14/43 of all angiosperm E>=.8 cases have E*G<.8 (8 of these 43 lack V). Do not compare different denominators as measured progressive mortality. At the main threshold 17/35 (48.6%) C<.8. A conditional equal-binomial sensitivity (average only eligible case rows within species) finds 15/28 species means C<.8 and 11/28 D<.8. Equal-source-family fraction C<.8=.56569 (17 families); leave-one-family-out unweighted case fraction ranges .43750–.53333. No extrapolation to all species.

A particularly clear descriptive example is Eucalyptus regnans: E=1.333, G=.535, V=.327, hence D=.174945 and C=.233202; the earliest indicator is higher in selfed progeny but the combined proxy is low. Eichhornia paniculata (source primary selfing=.948) has E=1.030, G=.950, V=.500, C=.48925. These are published case summaries, not verified raw individual effects; they illustrate why early-only accounting can miss downstream loss.

## Arithmetic and source limits

Audit printed cumulative IDs against 1 minus products of rounded stage ratios, diagnostic absolute discrepancy >.003. Flags IDs 4 (Amsinckia gloriosa), 22 (Cucurbita foetidissima), 47 (Picea glauca), 52 (Pinus resinosa), 53 (Pinus taeda), 61 (Schiedea menziesii). A. gloriosa printed fecundity .014 and published three/four-stage ID .014 are especially inconsistent; both publisher table and PDF show those values. Retain printed fields and do not repair by inference. Other discrepancies may reflect averaging, calculation conventions or source errors. Do not adjudicate without original extracts. Excluding all flagged rows gives C<.8 in 17/34 and D<.8 in 14/34 of the main panel. Survival-complete post-seed contrasts do not use the adult fecundity proxy. Independent JS numerical replay precedes Python verification.

In E>=.8 complete angiosperm cases, median D values by original primary-selfing group: outcrossing (n=6) .92077, mixed (n=20) .78241, selfing (n=9) .94665. These are selected subsets with small and unequal counts. Primary selfing was corrected for early ID by the authors, and data can come from different populations. This cannot serve as independent causal evidence that the breeding system causes downstream loss, or as a new purging result.

## Conditional seed-composition accounting

Assume s is the fraction of **mature seeds** that are selfed, with outcross post-seed performance standardized to one and selfed performance D. Under fixed D, no frequency/density dependence, equal baseline outcross performance and an additive mixture, expected relative per-mature-seed performance is (1-s)+sD. If s changes from s0 to s1, seed output required to maintain the same downstream expected output is multiplied by K=[(1-s0)+s0D]/[(1-s1)+s1D].

Illustrative (analyst-chosen, not observed) s0=.2, s1=.8. For the 35 near-early cases median K=1.10676 and 9/35 require K>1.25; if all mature seeds change from outcrossed to selfed, median K=1.18450. K may be below one where D>1; do not force costs. Primary selfing at fertilization is not the mature-seed selfing fraction, so the published s values are not inserted into this scenario. A real pollinator-loss treatment may change pollen quantity, selfing, relatedness, resource allocation and density; nothing here identifies that treatment effect. This connects the conceptual IWE reproductive-assurance hypothesis to a falsifiable condition, not a measured compensation threshold for Soley or Banksia.

Run `python scripts/analyze_winn2011_stage_thresholds.py --out outputs/winn2011_stage_thresholds.json`. Exact transcription Git blob is checked, missing V and inconsistent printed IDs remain explicit, independent checkpoints and five tests included. No new strict-H1 effect. Next priority is a joint dataset of pollinator manipulation and genetically measured offspring selfing plus validated seed-to-recruitment tracking, so that the proposed pathway can be tested directly.
