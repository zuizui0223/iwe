# Oreocallis: conditional functional substitution, not identified compensation

Source Hazlehurst & Karubian 2016, DOI 10.1111/oik.03195; [author PDF](https://karubianlab.com/wp-content/uploads/2016/09/Hazlehurst_et_al-2016-Oikos.pdf) EV-3–EV-6, Table 1, Methods, Figs 3–5. Original data DOI 10.5061/dryad.78250. The direct local/web requests returned access or DNS failures; the official API is tested once via the reproducible source receipt. No author contact, login bypass, unofficial mirror or assumed shared plot keys.

## Source correction

The previous report's ~50% difference is the ratio of caption means .53/1.07, not a confirmed total-effort-standardized visitation rate. The source distinguishes 100 observation periods, 91 with at least one visit, and 73 positive dominant-visitor observations in Fig 3; the Results give 72 for the dominant model. The Methods describe a separate ten-plot paired visitation experiment and 16 plots, 30 trees, 60 inflorescences and 124 pod observations for maternal reproduction. Do not subtract dominant-visitor means from all-visitor means: their sampling denominators differ. Nectar plots and reproduction/visitation outcomes cannot be joined by plot integer alone.

Table 1 reports pooled percentages for six named taxa, not raw visits by plot. They sum to 90.7% and 96.0%; the missing share is not silently converted into a count. The named dominant's relative share decreases and the others' share increases, but relative increases need not be absolute increases. Fig 4 includes unidentified visits. Table 1 is sufficient for a sensitivity scenario, not an allocation-level effect estimate.

## Algebraic falsifier

Let q be the **hypothetical** ratio of total effort-standardized visits (robbed/control) and p_R,p_U the shares of the dominant visitor. Set dominant per-visit functional value to 1 and alternative value to x, constant within each broad guild across treatment. Under a linear service accounting model, the ratio is q[p_R+x(1-p_R)]/[p_U+x(1-p_U)]. When q*p_R<p_U, restoring total effective service requires q(1-p_R)>(1-p_U), and then x >= (p_U-q*p_R)/(q(1-p_R)-(1-p_U)). Otherwise no finite nonnegative x suffices if both guilds decline. This is not a measured biological threshold, model of seed production, or claim that real pollination is linear. Selfing, pollen saturation, pollen quality and heterogeneous per-species performance remain alternatives.

Use the printed six taxa normalized to their listed sum as the principal composition scenario; additionally treat omitted shares as alternatives, dominant, or extreme assignments. Illustrate q=.53/1.07 explicitly as an assumption, not as the estimated marginal rate. Vary q on a fixed grid .35,.45,.5,.6,.75,1.0. Code reports all scenario outcomes.

The original visitor-excluded flowers still produced seeds per pod (caption 13.22 vs unrobbed 12.98), while seed mass was lower (.014 vs .023 g, source p<.001). This is an alternative pathway boundary, not evidence that selfing is equivalent or that seed production per tree is maintained. The paper does not measure realized outcrossing rates or per-visit functional values.

Run python scripts/analyze_oreocallis_substitution.py --out outputs/oreocallis_source_receipt.json. Only official source DOI identity, manifest links and matching official digests allow CSV schema inspection. Access failure remains a receipt, not an inferred negative biological result. No raw files are committed; no new strict H1 rows. Source grain must be verified before any actual treatment refit.
