# Primary-source gate: the four apparent nectar–visitation–reproduction chains (2026-12-10)

**Status: four source-candidate labels checked; zero common-unit three-stage chains certified.** This audit extends PR #136, not a new strict-H1 result, a correction to the original published meta-analysis, or a claim of absent biological transmission. The source is pinned at author repository commit `04663ff895b300fc957c4a32f661e5f73ca95217`, blob `6e64f36d7fafd73179f42f7fc8096df13c4f7972`. Original Leal et al. (2025), DOI [10.1002/ecy.70036](https://doi.org/10.1002/ecy.70036).

## 1. Primary source adjudications

| Registered candidate | Source inspection | Decision |
|---|---|---|
| Fumero-Cabán & Meléndez-Ackerman 2013, Pitcairnia angustifolia | [Publisher abstract](https://doi.org/10.1111/j.1442-1984.2012.00388.x): separates census and artificial robbery treatments. IDs 77,78,79,80,82 form the nominal experimental chain. ID79 yi -0.2418 vs ln(50/39.26)=+0.2418. | Hold. Need full table-level treatment and endpoint mapping, original arm summaries and shared-unit links. The abstract does not identify ID79's exact endpoint. |
| Hazlehurst & Karubian 2016, Oreocallis grandiflora | [Original PDF](https://karubianlab.com/wp-content/uploads/2016/09/Hazlehurst_et_al-2016-Oikos.pdf), pp. EV-3–6, Table 2, Figs 2–5. Simulated primary robbing (incision plus nectar extraction) is coded Thieves in Leal; stored IDs 94 (seed set),95 (seed mass),96 (visit number) reverse the robbed/unrobbed means stated in the captions. | Parallel-experiment evidence; not same-plot mediation. Hold the original extracted panel. |
| Maloof 2001, Corydalis caseana | [Publisher full HTML](https://doi.org/10.2307/3558423), Methods/Results. ID258 (32 vs 21) is flight distance in cm, not visit count. IDs126 and255 repeat arm means/n but have inconsistent SDs. Natural fruit and seed outcomes followed 101 flowers on 8 plants; nectar removal on protected flowers and manipulated plot behavior are distinct experiments. | Hold the extracted cross-stage join. Do not turn movement distance into visitation or pool flower counts as independent replicates. |
| Zhangetal_2010a, Glechoma longituba | Candidate [Plant Biology article](https://doi.org/10.1111/j.1438-8677.2009.00279.x), online Dec 2010, issue Jan 2011, abstract reports sex-specific robbing and structural damage; related 2007 and 2009 papers also exist. Exact source-row identity has not been certified against full tables. | Hold DOI and treatment mapping for IDs209–218; no substitution of related papers or conflation of female plant morphs with female robber sex. |

The two full source inspections expose errors that **pass the arithmetic check**: both the extracted means and computed ln ratio agree with each other, yet the endpoint or treatment meaning is wrong. This is a targeted audit, not an estimate of prevalence of extraction error in all 267 rows.

## 2. Original experimental results retained separately

Hazlehurst captions: treatment/control means for open nectar volume 4.88/4.82 µL (+1.24%); reported visit number 0.53/1.07 (-50.47%); seed set 13.70/12.98 seeds per pod (+5.55%); mean seed mass 0.021/0.023 g (-8.70%). Dominant hummingbird visits 0.51/2.30 (-77.83%); Shannon diversity 1.26/0.91 (+38.46%). Original model p=.43 for seed set and p=.77 for seed mass. The visitation reduction was detected for the positive-visit model; occurrence of visits itself did not differ detectably. Nectar depletion in the visitor-excluded experiment is distinct from open-flower standing crop. Reproduction is conditional per pod, not total seeds per tree. There are 10 visitation plots, 14 nectar plots in the open/closed experiment and 16 reproduction plots; paper explicitly describes a separate set of visitation plots. Do not infer individual mediation or equivalence. Outcrossing and saturation are competing hypotheses, not demonstrated compensation.

Maloof Results: previously protected flowers 1.0/4.8 µL (-79.17% based on rounded mean ratio; paper reports mean pairwise removal 79.7%). Flight distance 32/21 cm (+52.38%, p=.021). Natural fruit set 0.62/0.54 (+14.81%, p=.536) and seeds per fruit 3.6/3.3 (+9.09%, p=.847). These separate designs document a resource change and behavior change without a detected reproductive decline, not a matched quantitative chain. No direct estimate of changed outcrossing.

## 3. Source-semantic sensitivity (same exploratory label-level comparator as #136)

Compare training-study mean against training-study regression of female-labelled effect on visitation-labelled effect; hold out an entire study label. All views use unweighted means within the exact source key; no sampling variances or effect-size pooling.

| View | Study labels | Baseline RMSE | Regression RMSE | Improvement |
|---|---:|---:|---:|---:|
| Stored data | 12 | .38465 | .31949 | +16.94% |
| Remove yi/vi arithmetic mismatches | 10 | .36633 | .35649 | +2.69% |
| Also hold Hazlehurst and Maloof | 8 | .40808 | .45534 | -11.58% |
| Alternative: hold Maloof, retain Hazlehurst as correctly oriented caption seed-count/visit point contrast only | 9 | .38395 | .42945 | -11.85% |
| Hold all four triple candidates after arithmetic exclusion | 7 | .44398 | .50675 | -14.14% |

The alternative Hazlehurst temporary view recodes simulated robbery, reverses IDs94 and96 using the original printed caption means and drops seed-mass ID95. It does not propagate the original sampling variance, alter the source file, or establish matched trees. Other study labels remain incompletely verified. The last sensitivity is explicitly a hold, not a finding that all four studies are invalid. Removal is based on source and matching gates, not on effect sign. Seven remaining labels are not certified independent programmes or final reproduction endpoints. The apparent prediction gain is not robust. No inference of a universal negative or zero biological effect.

## 4. Reproduction and next source gate

Run `python scripts/audit_leal_four_stage_sources.py` for pinned replay, with independent numerical checkpoint verification; no source corrections are committed. The [Hazlehurst original Dryad archive](https://doi.org/10.5061/dryad.78250) lists brix_robbingplots.csv, ov_glmm_nozero.csv, visitation_robbedplots.csv and maternal reproduction.csv. Metadata inspected; individual file-stream links returned unavailable in the web reader. Do not infer shared plot IDs from same field names. A one-pass official file retrieval receipt can establish access, but a site/time/cohort crosswalk, not merely matching integers, would be needed for same-unit causal analysis.

Current decision: zero of the four triple candidates reaches a verified common-unit chain. Maintain PR #136 and frozen H1; no new strict effect. Useful next test is source-grain reanalysis of experimentally assigned treatment contrasts across *separate* endpoints, not a forced mediation model. The related wider synthesis (The ethics of theft, [PMC11873629](https://pmc.ncbi.nlm.nih.gov/articles/PMC11873629/)) is a future discovery universe; do not count overlapping literature as independent replication.
