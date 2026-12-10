# Banksia offspring stages: original observations and source-scope audit

## Sources

- Wawrzyczek et al. 2025, Oecologia, DOI [10.1007/s00442-025-05736-x](https://doi.org/10.1007/s00442-025-05736-x), [PMC12144075](https://pmc.ncbi.nlm.nih.gov/articles/PMC12144075/), Methods selective exclusion/common garden, Table 1 and Fig. 3; official [author repository](https://github.com/stanwawrzyczek/Banksia_genetic_component/tree/0081ac7fc957211c563865e595ab2c3500e2250e), exact CSV/XLSX Git blobs checked. Raw CSV has 427 sowings from 23 maternal plants. Two treatment totals differ from the paper: Mammals only 86 vs 93; Insects only 92 vs 85; 7-week emerged 273 vs paper 276. Do not correct or swap labels by inference. The full workbook was accessed as original binary and its Data used in analyses sheet header inspected; the replay reads recorded alive_15 and normalizes only explicit CATO numeric-ID formatting. Source descriptions distinguish shadehouse from field survival, with heatwave, lost labels and browsing among missing outcomes. No individual-level join exists from the indexed emergence CSV to the named seedlings. Group membership and count compatibility are necessary but not sufficient for seed identity. Bounds treat all unknown statuses, including not emerged at 7 weeks, as unknown rather than dead, and are conditional on source group identity.
- Ashton et al. 2025, Annals of Botany, DOI [10.1093/aob/mcaf168](https://doi.org/10.1093/aob/mcaf168), [Table 3](https://academic.oup.com/view-large/533842377). Separate species and study, published rounded composite only. Not a second raw-data refit. Source methods report small numbers of maternal plants; avoid treating cones or seeds as independent treatment allocations. There is no bird-only treatment.

## Actual independent CSV replay

At 7 weeks, open 64/104, mammals only 49/86, birds & insects 48/76, insects only 57/92, supplementary pollen 55/69. Equal-mother rates: .6250/.5417/.6180/.6198/.7478. Same-mother mammals-only minus open: 8 mothers, mean difference -0.0677083 (5 negative, 2 positive, 1 tie); leave-one-mother range [-0.1488095,-0.0178571]. Pollen supplement minus open: 5 mothers +0.113636; birds & insects minus insects only: 2 mothers -0.018939. Paired comparison avoids cross-mother mixing but is not necessarily randomized within plant or evidence of statistically resolved effects. Whole-plant fences prevent some cross-treatment pairing. The source discrepancy blocks confirmatory claims. Later-stage outcomes are separately evaluated with known-status denominators and conditional group-level all-sown bounds by the source replay.

## Menziesii accounting

Table 3 reports fruit per cone 4.6/7.6/1.1; viable seeds per fruit 1.2/.8/.6; viable seeds per cone 5.5/6.1/.7; conditional field survival 30.2%/27.5%/7.9%; source composite surviving seedlings per cone 1.65/1.67/.06 (open/insects/honey possums). Insect access can produce a larger point estimate of fruit number despite lower viability and lower conditional survival; the rounded composite is nearly unchanged. Honey-possum-only access is low at multiple stages; the rounded final composite is 0.06/1.65=0.03636 of open. These values are the paper's composite estimate, not directly tracked natural recruitment or a proof of compensation/equivalence. The HP printed per-flower conversion of .00001 is arithmetically inconsistent with .06 per ~1000 flowers (.00006); report both as source discrepancy, not silently change the paper. No pooled effect between species; source programmes have separate site/design but potentially shared research context.

## Reproducibility

Run python scripts/analyze_banksia_offspring_stages.py --out outputs/banksia_offspring.json. Pinned exact CSV and XLSX source bytes; offline tests and CI workflow. The new result concerns germination/field survival after selective pollinator access, not a seasonal overlap contrast, strict H1 or inferred seed-quality mediation.


## Completed original-data replay and exact duplicate-label sensitivity

Source workflow [48503456615](https://github.com/zuizui0223/iwe/actions/runs/48503456615) succeeded with three offline tests; receipt [16380907943](https://github.com/zuizui0223/iwe/actions/runs/48503456615/artifacts/16380907943). The strict-label workbook view has 265 experimental seedling rows and 220 known field statuses. Seven rows have the exact label "Mammals only only", of which all seven have known field status and five survived. In a separate sensitivity view only, normalizing this duplicate word to "Mammals only" yields 272 experimental rows and 227 known field statuses, consistent with the published field-status count. No additional mother-treatment group or group exceeding the corresponding raw sown count appears after normalization. This does NOT reconcile the raw CSV 273 versus published 276 seven-week emergence count, the 86 versus 93 mammal and 92 versus 85 insect treatment sowing totals, or establish a seed-level identity crosswalk.

| Treatment | Raw sown | 7-week emerged | Known alive / known field status (normalized sensitivity) | Alive fraction among known statuses | Conditional all-sown alive bounds |
|---|---:|---:|---:|---:|---:|
| Open | 104 | 64 | 36/52 | .69231 | [.34615,.84615] |
| Mammals only | 86 | 49 | 32/47 | .68085 | [.37209,.82558] |
| Birds & insects | 76 | 48 | 41/48 | .85417 | [.53947,.90789] |
| Insects only | 92 | 57 | 34/45 | .75556 | [.36957,.88043] |
| Pollen suppl. | 69 | 55 | 25/35 | .71429 | [.36232,.85507] |

The field-status fraction is not the unconditional probability of surviving from sowing. The bounds assume exact mother-treatment membership and treat all unknown states as unknown; these are not confidence intervals. The open and birds+insects maternal cohorts are distinct, and birds+insects versus insects shares only two maternal plants. Among eight mothers shared by mammals and open, the mean conditional all-sown difference bounds are [-.48125,.49583] after normalization. All three paired comparison bounds span zero. Thus the apparently higher observed field survival for birds+insects cannot establish a resolved unconditional recruitment advantage. The source study already reported the field-survival differences as weak; the new analysis clarifies the denominator and missing-outcome problem, not an independent confirmation or a stronger significance claim.

For B. menziesii, the source rounded composite IP/OP is 1.0121 despite viable seeds per follicle 0.6667 and conditional survival 0.9106 times open. HP/OP is 0.03636; the product of the independently rounded viable-seed-per-cone and survival ratios gives 0.03329. No formal uncertainty or equality test is derived from these rounded components. The derived composite and missingness bounds are distinct estimands across species, not pooled.
