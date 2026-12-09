# Lu 2026: diel-access response and stage-specific reproductive conversion

Date: 2026-12-09. Status: **exploratory source-reported coefficient audit; no strict H1 promotion**.

## Reason for this extension

The Cardamine independent 2012–2014 female capture/recapture source remains blocked. The 2024 plant Dryad archive contains six plant transect spreadsheets but no independent female-event table; the 2019 Ecology DOI 10.1002/ecy.2612 still lists three supplements, not a retrieved event series. Do not repeat the closed 2024 DOCX route. No author contact or inferred flight dates.

Instead use already recovered Lu 2026 S4b, explicitly extending the open-vs-night sensitivity in IWE draft PR #132 / ALAN's 2026-11-24 audit to all three within-study access comparisons. Source: [ALAN original-transcription S4b](https://github.com/zuizui0223/alan/blob/main/database/alan_experiments/lu_jpe_sources/table_S4b.csv), Git blob `c8dd4ebd618e0fa679a4686acfe4cb6a280c2f47`, publisher supplement SHA256 `c9cc7ea119c6a99bcfee2b6956c76988c73cf776f20944f5570d00101c3e3abe`. DOI 10.1093/jpe/rtag160. The copied CSV is a source-table transcription, not original plant-level observations or a second study.

## Results

For each species × endpoint, let L(a) be the reported Lit minus Unlit coefficient under access a. The estimand is L(a) minus L(b) on the reported model scale. The following are all 12 comparisons, not selected significant outcomes.

| Species | Endpoint | Access difference | Estimate | Maximum possible SE | 1.96 worst-case envelope | 2.7764 worst-case envelope |
|---|---|---|---:|---:|---|---|
| P. kansuensis | pollen | day−night | +12.95 | 8.21 | [−3.14,29.04] | [−9.84,35.74] |
| P. kansuensis | pollen | open−night | −4.43 | 9.35 | [−22.76,13.90] | [−30.39,21.53] |
| P. kansuensis | pollen | open−day | −17.38 | 8.60 | [−34.24,−0.52] | [−41.26,6.50] |
| P. kansuensis | seed set | day−night | +0.2018 | 0.0830 | [0.0391,0.3645] | [−0.0286,0.4322] |
| P. kansuensis | seed set | open−night | +0.0887 | 0.0748 | [−0.0579,0.2353] | [−0.1190,0.2964] |
| P. kansuensis | seed set | open−day | −0.1131 | 0.0720 | [−0.2542,0.0280] | [−0.3130,0.0868] |
| E. regelii | pollen | day−night | +4.721 | 7.38 | [−9.74,19.19] | [−15.77,25.21] |
| E. regelii | pollen | open−night | +0.680 | 7.19 | [−13.41,14.77] | [−19.28,20.64] |
| E. regelii | pollen | open−day | −4.041 | 7.43 | [−18.60,10.52] | [−24.67,16.59] |
| E. regelii | seed set | day−night | −0.0102 | 0.0673 | [−0.1421,0.1217] | [−0.1971,0.1767] |
| E. regelii | seed set | open−night | +0.0054 | 0.0648 | [−0.1216,0.1324] | [−0.1745,0.1853] |
| E. regelii | seed set | open−day | +0.0156 | 0.0641 | [−0.1100,0.1412] | [−0.1624,0.1936] |

For each pair with marginal reported SEs s and t, SD of the difference lies between |s−t| and s+t for correlations −1 to +1. The envelopes are algebraic sensitivity illustrations with these marginal SEs, not valid joint or design-based confidence intervals. Multipliers 1.96 and 2.7764 are illustrations of normal and hypothetical five-block t(4) reference behavior, not adopted degrees of freedom or a confirmed allocation-level variance. No multiplicity-adjusted or confirmatory test is made. Pairwise extreme covariances need not be jointly attainable.

The new day-only versus night-only seed comparison in P. kansuensis is +0.2018, with a worst-case multiplier |delta|/(s+t)=2.431. Its sign excludes zero in the 1.96 illustration but not the 2.7764 illustration. At the latter multiplier, an assumed correlation greater than −0.533 would suffice algebraically; the true shared-block correlation is unknown. Across all 12 comparisons, none excludes zero for every pairwise correlation at multiplier 2.7764. The original S4a light-by-access omnibus results for this species are pollen F=4.83, p=.0099 and seed set F=6.11, p=.0031; neither identifies which pair differs or the physical allocation-level uncertainty. E. regelii omnibus p=.6270 and .9414 do not prove zero effects or a species difference.

## Ecological interpretation and next test

The open-minus-night lighting response has opposite point signs for pollen (−4.43) and seed set (+0.0887) in P. kansuensis. This is a useful **candidate stage discordance**, not a demonstrated reversal of a biological effect, mediation coefficient or evidence for daytime compensation. Different response scales cannot be combined; both pairwise envelopes include zero even at 1.96. Night-only and day-only access can differ in seed response, but the same sign is not universally established in the two species.

A simple account in which all effects of access restriction propagate proportionally from pollen receipt to seed set is therefore a candidate to test rather than an assumption. The decisive next measurement is same-unit pollen delivery, seed/ovule maturation and lighting block identity with a joint covariance matrix. Distinguish an actual day-visitor compensation pathway from pollen saturation or host resource limitation. Retain original S4a omnibus and this pairwise diagnostic separately; no new independent programme, no generalized selfing moderator, no strict seasonal H1 effect and no alteration of historical IWE registries.

## Reproduce

`python scripts/analyze_lu2026_diel_stage_comparator.py` reads the hash-pinned source table and emits all pairwise diagnostic quantities. Tests verify the source blob, complete cells, orientation, day-night calculation and stage discordance, and reject modified input. This extends, rather than replaces, the ALAN open-night-only covariance analysis. 
