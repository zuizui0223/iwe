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


## Completed source receipt and conditional results (2026-12-10)

[Official Dryad API replay 48493855249](https://github.com/zuizui0223/iwe/actions/runs/48493855249) completed successfully, with four unit tests. The usual [IWE CI 48493855199](https://github.com/zuizui0223/iwe/actions/runs/48493855199) also succeeded at analysis head `68f7a369edfc47f9f51572e71af9e81d31f04507`. Success means the source-gate and algebra ran, **not** that original observation rows were recovered.

The metadata endpoint verified DOI 10.5061/dryad.78250, title and version 1. The official file manifest contains these four entries. Every official download request returned HTTP 401. Digest values are the repository's declared MD5, not hashes of retrieved file bytes.

| Original file | Declared bytes | Official manifest MD5 | Download |
|---|---:|---|---|
| brix_robbingplots.csv | 2559 | c20a86f1faade910d6cfb9a5ca009e68 | HTTP 401 |
| maternal reproduction.csv | 4949 | 03eff23f8d1cf7c34f7b37c3c538a5ec | HTTP 401 |
| ov_glmm_nozero.csv | 6277 | d10e7559ce8d79c4bb991853ee569f9a | HTTP 401 |
| visitation_robbedplots.csv | 3178 | 0e7a1a56c28396e416283789dae8d621 | HTTP 401 |

Verified original CSV files: **0/4**. Do not repeat anonymous downloads or treat the data as absent. A legitimate download through Dryad's supported authenticated access, or an authorized original-file upload, is needed for an empirical treatment refit. No credentials are requested or handled in this repository. Receipt artifact: [16375329736](https://github.com/zuizui0223/iwe/actions/runs/48493855249/artifacts/16375329736).

### Quantitative implication of the two-guild accounting scenario

The listed-species scenario uses p_U=0.660417 and p_R=0.230430. The alternative guild increases in absolute visits only when q>0.441264. At illustrative q=.53/1.07=.495327, its visit-count ratio would be 1.122519 and the required alternative/dominant per-visit efficacy ratio would be 13.129942. At q=0.50, 0.60 and 0.75 the corresponding requirements are 12.061538, 4.274430 and 2.052214. At q=0.35 neither group can compensate under constant nonnegative linear efficacy. These are **conditional requirements, not estimated relative pollination effectiveness**.

When omitted/unidentified shares are assigned in alternative ways, the illustrative q=.495327 yields a requirement of 8.669 to 26.568 where finite; the conservative assignment (unlisted robbed visits dominant, unlisted control visits alternative) yields no finite compensatory efficacy because both guild counts decline. This uncertainty is in addition to, not a replacement for, the unknown true effort-standardized q, treatment-specific efficacy, selfing and seed production function.

The significant original visitation model is conditional on positive observations. The caption's .53/1.07 mean ratio itself is not a verified total effort-standardized rate; do not assert that the actual marginal rate fell by 50.5%. The bagged flowers' conditional seeds per pod 13.22 versus 12.98 in the open unrobbed arm, and mean seed mass .014 versus .023 g, motivate separate reproductive-quantity and quality outcomes. The reported seed-mass decline in closed flowers (p<.001) does not identify selfing as the mediator of robbery or prove whole-tree reproductive equivalence.

**Decision:** source acquisition remains blocked; do not promote H1, do not estimate a causal mediator or claim measured compensatory replacement. The next test must use equal-effort total visitor rates, actual species-specific visit counts, physical plot allocation, and reproductive endpoints that distinguish fruit production, conditional seed counts and quality. The present scenario makes the composition-only explanation falsifiable without pretending to have measured these quantities.
