# External breeding traits and same-plot stage discordance in prairie forbs (2026-12-11)

## Results, not a new independent programme

Extends merged IWE #141 (Soley & Wilsey, 2026, Ecology, DOI [10.1002/ecy.70369](https://doi.org/10.1002/ecy.70369)). The goal is to determine whether known mating systems explain downstream germinant losses, not to claim that the same data replicate the earlier result.

## External data gate

- Ferrer et al., Annals of Botany, DOI [10.1093/aob/mcae056](https://doi.org/10.1093/aob/mcae056), 5686 taxa. The publisher lists `mcae056_suppl_supplementary_data.xlsx`. Official PMC Cloud probe failed (HTTP 404; versions 1–3). No source classifications inferred or filled.
- Rodger et al., Science Advances, DOI [10.1126/sciadv.abd3524](https://doi.org/10.1126/sciadv.abd3524), [Figshare v1](https://doi.org/10.6084/m9.figshare.14607882.v1). Original S3_pc_publish.csv 688699 bytes, MD5 2e16349bb80d7337fed63096424d6392. Verified against the official file manifest and decoded cp1252 after UTF-8 failed. S4 metadata confirms PC describes the contribution of pollinators to seed or fruit production; it is not an SI index or a germination trait. Across all rows, exact binomial matching (case/space/underscore normalization) yields **zero matches to the eight Soley species**. No fuzzy, synonym or congener mapping is used; zero exact matches does not establish absence under other taxonomic names. Tree files S5/S6 are Newick, not trait tables, and excluded from the final scan. No trait regression is warranted. Source inventory run [48581931894](https://github.com/zuizui0223/iwe/actions/runs/48581931894).

## Same-year within-plot contrast

The original study Methods document that Rudbeckia hirta, Heliopsis helianthoides, Helianthus pauciflorus and Ratibida pinnata were all sampled in 2021. Compare every pair of these four species; only use plots with both species and both access arms. The initial panel, then the strict sensitivity removing any source G>S rows from both species' paired cells, are retained. No year inferred from plot IDs. In each comparison the ratio-of-ratios is D = (excluded/control germinant counts)/(excluded/control reported seed counts), with count sums over shared plots; compare D across species using log(D_a/D_b). Resample the same whole-plot IDs jointly in both species 20,000 times; keep zero counts in difference-of-ratios estimates and report unestimable log draws explicitly. These intervals are descriptive and not design-exact causal tests.

| Species pair | Shared plots | D first species | D second species | Log ratio of D | Leave-one-plot log range |
|---|---:|---:|---:|---:|---|
| Rudbeckia / Heliopsis | 9 | 0.19506 | 1.10969 | -1.73851 | [-2.26493,-1.43229] |
| Ratibida / Heliopsis | 10 | 0.55898 | 1.15336 | -0.72431 | [-1.28775,-0.44425] |
| Rudbeckia / H. pauciflorus | 6 | 0.18495 | 0.35556 | -0.65359 | [-2.25978,-0.10226] |
| Ratibida / H. pauciflorus | 5 | 0.68449 | 0.98707 | -0.36607 | [-1.30886,0.07993] |
| Rudbeckia / Ratibida | 5 | 0.12080 | 0.72354 | -1.79002 | [-3.36626,0.05723] |

The above five initial JS comparisons are numerically audited; the sixth (Heliopsis/H. pauciflorus) and all clean sensitivities are output by Python. The shared-9-plot Rudbeckia/Heliopsis comparison has no G>S anomalies in either species. Reported seed RR 1.17472 versus .77698; observed germinant RR .22915 versus .86220. Joint plot bootstrap of log(D_R/D_H) is [-3.28566,-.85838], with 20,000/20,000 estimable draws. Both species have externally reported low self-fertility or SI, yet very different count responses under the same broad plot context. The original Palmer et al. 2009 controlled-cross paper ([DOI](https://doi.org/10.21273/HORTSCI.44.1.44)) concerns horticultural Rudbeckia cultivars: three yielded no viable selfed seedlings, one yielded 1.2 seedlings/head; low self-fertility does not locate the failing stage or rule out apomixis. [Echinacea Project](https://echinaceaproject.org/background/other-species-of-interest/heliopsis-helianthoides/) reports Heliopsis SI in independent 2010/2011 experiments; this is a group report, not a published population-level trait estimate. Thus this is a counterexample to assuming a single response for low-self-fertility labels, not a direct test of SI in the Iowa populations. Plot co-occurrence does not equal identical floral microenvironment or pollinator exposure.

Ratibida/Heliopsis restricted to seven clean common plots: D .52945 versus 1.06214; log contrast -.69620. Several other contrasts are sensitive to dropping anomalous cells or have undefined logs from zero counts. The two strongest species were identified in the preceding outcome-aware exploration and are not independent confirmatory comparisons. Include all six same-year pair comparisons in the machine-readable output. No model based on a post-hoc binary trait label, no general class coefficient.

## Trait records and interpretation

Species-level external records are explicitly typed in the script. Ratibida is unresolved, Symphyotrichum laeve has mixed classification in Pladias, Verbena stricta is reported self-compatible with limited autonomous self-pollination (Cruden et al. 1990), and S. novae-angliae is cited as an obligate outcrosser by Soley & Wilsey (possible apomixis or other explanations remain). None are local genotype/crossing measurements. The external evidence cannot identify selfing rates, inbreeding depression, seed viability, seed predation, dormancy or quantitative pollinator dependence in the experimental populations. Soley assayed emergence for six weeks after a 30-day cold stratification, so nonemergence is not death. No trait-driven regression is computed, no strict H1 effect is added and no meta-analysis is claimed.

Reproduce with `python scripts/probe_soley_breeding_traits.py --out outputs/soley_breeding_traits.json` and `python scripts/analyze_soley_breeding_traits.py --inventory outputs/soley_breeding_traits.json --out outputs/soley_trait_analysis.json`. Both output source receipts and explicit holds. Next empirical test needs controlled self/cross progeny stage data (e.g. a published stage-specific inbreeding-depression database), a distinct independent programme, rather than more imputing of these eight species.
