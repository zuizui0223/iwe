"""Same-study, cross-population tests of assay-weighted pollination proxies.
Never interpret the derived predictors as measured causal mediators.
Original PL index is used as supplied, not converted to percent seed loss.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
from probe_koski2018_function_source import read_workbook, MD5

GUILDS = ("B", "M", "H")
RATES = ("Bumblebee Rate", "Megachile Rate", "Small Rate")
FEMALE = ("Bumblebee Female Proportion", "Megachile Female Proportion", "Small Bee Female Proportion")
MALE = ("Bumble Male Proportion", "Megachile Male Proportion", "Small Male Proportion")
POLLEN = ("Bubmlebee Grains Dep", "Megachile Grains Dep", "Small Grains Dep")
REMOVAL = ("Bubmlebee Grains Rem", "Megachile Grains Rem", "Small Grains Rem")
DEPOSITION_HOUR = ("Bumble Grains Dep Per Hour", "Mega Grains Dep Per Hour", "Small Grains Dep Per Hour")
DEPLETION_HOUR = ("Bumble Depletion", "Mega Depletion", "Sml Depletion")
# Published single-visit seed estimates in Table 2, not fit to the 2016 PL outcome.
PUBLISHED_SEED = np.array([11.52, 7.24, 3.03])
EXPECTED_SEED_N = {"B": 31, "M": 54, "H": 33}


def records(wb, name):
    rows = list(wb[name].values)
    hdr = rows[0]
    if len(set(hdr)) != len(hdr) or None in hdr:
        raise ValueError(f"ambiguous source header: {name}")
    return [dict(zip(hdr, row)) for row in rows[1:] if any(x is not None for x in row)]


def numeric(rows, keys):
    x = np.array([[r[k] for k in keys] for r in rows], dtype=float)
    if not np.all(np.isfinite(x)):
        raise ValueError("missing or nonfinite source values")
    return x


def constant_columns(x):
    if not np.allclose(x, x[:1], rtol=0, atol=1e-10):
        raise ValueError("expected source-fixed assay weights, found population-specific values")
    return x[0]


def design(rates, female, male, pollen, removal, seed, offset=.1):
    v = np.asarray(rates, float)
    if np.any(v < 0) or np.any(v.sum(axis=1) <= 0):
        raise ValueError("invalid visitation totals")
    if (not np.allclose(female + male, 1) or np.any(female <= 0)
            or np.any(pollen <= 0) or np.any(seed <= 0)):
        raise ValueError("invalid functional weights")
    service_p = female * pollen
    service_s = female * seed
    depletion = male * removal - service_p
    if np.any(depletion <= 0):
        raise ValueError("log-depletion proxy requires positive per-visit coefficients")
    # Normalize weights to the Bombus per-total-visit equivalent. All predictors
    # use the same log offset in equivalent visits/flower/hour.
    log = lambda x: np.log(offset + x)
    total = log(v.sum(axis=1))
    female_rate = log(v @ (female / female[0]))
    pol = log(v @ (service_p / service_p[0]))
    seeds = log(v @ (service_s / service_s[0]))
    cost = log(v @ (depletion / depletion[0]))
    return {
        "intercept": np.empty((len(v), 0)),
        "total": total[:, None],
        "Bombus_only": log(v[:, 0])[:, None],
        "female": female_rate[:, None],
        "pollen": pol[:, None],
        "seed": seeds[:, None],
        "depletion_only": cost[:, None],
        "total_plus_small_share": np.column_stack([total, v[:, 2] / v.sum(axis=1)]),
        "pollen_plus_depletion": np.column_stack([pol, cost]),
        "seed_plus_depletion": np.column_stack([seeds, cost]),
        "guild_rates": log(v),
    }


def fit(x, y):
    m = np.column_stack([np.ones(len(x)), x])
    beta, _, rank, _ = np.linalg.lstsq(m, y, rcond=None)
    if rank != m.shape[1]:
        raise ValueError("rank-deficient training model")
    return beta


def predict(x, beta):
    return np.column_stack([np.ones(len(x)), x]) @ beta


def evaluate(models, y, groups):
    """Fit all coefficients only to training groups. Evaluate identical held rows."""
    groups = np.asarray(groups)
    unique = np.unique(groups)
    if len(unique) < 2:
        raise ValueError("need more than one holdout group")
    out = {}
    losses = {}
    for name, x in models.items():
        pred = np.full(len(y), np.nan)
        for g in unique:
            test = groups == g
            if (~test).sum() <= x.shape[1]+1:
                raise ValueError("insufficient training rows")
            pred[test] = predict(x[test], fit(x[~test], y[~test]))
        sq = (pred-y)**2
        losses[name] = sq
        full = predict(x, fit(x, y))
        denom = float(np.sum((y-y.mean())**2))
        out[name] = {
            "rmse": float(np.sqrt(sq.mean())),
            "equal_group_rmse": float(np.sqrt(np.mean([sq[groups==g].mean() for g in unique]))),
            "mae": float(np.mean(np.abs(pred-y))),
            "full_R2": float(1-np.sum((full-y)**2)/denom),
            "negative_predictions": int((pred<0).sum()),
        }
    contrasts = {}
    for a,b in [("seed_plus_depletion","total"),("seed_plus_depletion","seed"),
                ("seed_plus_depletion","total_plus_small_share"),
                ("seed_plus_depletion","guild_rates"),("pollen","total"),("seed","total")]:
        contrasts[f"{a}_vs_{b}"] = {
            "rmse_reduction_pct": 100*(1-out[a]["rmse"]/out[b]["rmse"]),
            "groups_lower_mean_sq_error": int(sum(losses[a][groups==g].mean()<losses[b][groups==g].mean() for g in unique)),
            "n_groups": int(len(unique)),
        }
    return {"n": len(y), "group_sizes": [int((groups==g).sum()) for g in unique],
            "models": out, "contrasts": contrasts}


def bands(z):
    """Outcome-blind 3 ordered equal-count coordinate bands; ties stay deterministic."""
    g = np.empty(len(z), dtype=int)
    for k, idx in enumerate(np.array_split(np.argsort(z, kind="stable"), 3)):
        g[idx] = k
    return g


def normalize_hand_population_labels(raw):
    expected = {"AL2012":25, "ALBG":13, "IA10":32, "IA10 ":2,
                "MO115":32, "PA27":5}
    raw = np.asarray(raw, dtype=str)
    counts = {str(g): int((raw==g).sum()) for g in np.unique(raw)}
    if counts != expected:
        raise ValueError("hand-pollen source labels/counts changed")
    # Identical site code after removing formatting-only leading/trailing spaces.
    out = np.asarray([g.strip() for g in raw])
    if len(np.unique(out)) != 5:
        raise ValueError("whitespace normalization did not restore five groups")
    return out


def saturating_transfer(wb):
    rows = records(wb, "Grains To Seeds ")
    if len(rows) != 109 or any(r["POP"] is None for r in rows):
        raise ValueError("hand-pollen source grain changed")
    a = numeric(rows, ("GRAINS", "SEEDS"))
    if np.any(a < 0):
        raise ValueError("negative grain/seed count")
    x,y = a.T
    raw_pop = np.asarray([str(r["POP"]) for r in rows])
    raw_counts = {str(g): int((raw_pop==g).sum()) for g in np.unique(raw_pop)}
    # Source-run 48311045182 resolved the discrepancy to two trailing spaces
    # in the sense of two rows with a single trailing space, not a new site.
    # Explicit exact label/count check: no merging of differently named sites.
    pop = normalize_hand_population_labels(raw_pop)
    unique = np.unique(pop)
    lp = np.full(len(y), np.nan)
    pp = lp.copy()
    folds = []
    for g in unique:
        test = pop == g
        train = ~test
        lin = fit(x[train,None], y[train])
        lp[test] = predict(x[test,None], lin)
        options = []
        for knot in range(50, 651, 25):
            if min(np.sum(x[train] <= knot), np.sum(x[train] > knot)) < 5:
                continue
            t = np.minimum(x[train], knot)[:,None]
            b = fit(t, y[train])
            if b[1] < 0:
                continue
            sse = float(np.sum((y[train]-predict(t,b))**2))
            options.append((sse,knot,b))
        if not options:
            raise ValueError("no train-only saturation model")
        _, k, b = min(options, key=lambda r: (r[0], r[1]))
        pp[test] = predict(np.minimum(x[test],k)[:,None], b)
        folds.append({"n_test": int(test.sum()),"train_knot": int(k),
                      "linear_rmse": float(np.sqrt(np.mean((lp[test]-y[test])**2))),
                      "plateau_rmse": float(np.sqrt(np.mean((pp[test]-y[test])**2)))})
    l,p = (lp-y)**2,(pp-y)**2
    return {"n_flowers": len(y),"n_source_populations": len(unique),
            "raw_label_counts":raw_counts, "label_normalization":"strip whitespace only; IA10 and IA10<space> grouped",
            "linear_equal_pop_rmse": float(np.sqrt(np.mean([l[pop==g].mean() for g in unique]))),
            "plateau_equal_pop_rmse": float(np.sqrt(np.mean([p[pop==g].mean() for g in unique]))),
            "linear_pooled_rmse": float(np.sqrt(l.mean())),
            "plateau_pooled_rmse": float(np.sqrt(p.mean())),
            "folds": folds}


def run():
    wb = read_workbook()
    rows = records(wb,"PopVis Rates_ PL_Depletion")
    if len(rows) != 23 or len({r["Population"] for r in rows}) != 23:
        raise ValueError("expected 23 unique survey populations")
    v = numeric(rows,RATES)
    f,m,p,r = [constant_columns(numeric(rows,k)) for k in (FEMALE,MALE,POLLEN,REMOVAL)]
    if not np.allclose(numeric(rows,DEPOSITION_HOUR), v*f*p, rtol=1e-7, atol=1e-7):
        raise ValueError("pollen deposition proxy mismatch")
    if not np.allclose(numeric(rows,DEPLETION_HOUR), v*(m*r-f*p), rtol=1e-7, atol=1e-7):
        raise ValueError("pollen depletion proxy mismatch")
    y = numeric(rows,("Pollen Limitation 2016",)).ravel()
    if (y<0).any():
        raise ValueError("source's constrained PL index changed")
    coords = numeric(rows,("Latitude","Longitude"))
    assay = records(wb,"Seed Set Efficiency")
    means = []
    counts = {}
    for g in GUILDS:
        z = numeric([a for a in assay if a["Pollinator"]==g],("Seeds",)).ravel()
        counts[g] = len(z)
        means.append(float(z.mean()))
    if counts != EXPECTED_SEED_N or len(assay)!=sum(counts.values()):
        raise ValueError("single-visit seed assay sample mismatch")
    splits = {"leave_population":np.arange(len(y)),
              "latitude_bands":bands(coords[:,0]),
              "longitude_bands":bands(coords[:,1])}
    configs = [("primary",np.sqrt(y),PUBLISHED_SEED,.1),
               ("raw_PL",y,PUBLISHED_SEED,.1),
               ("offset_one",np.sqrt(y),PUBLISHED_SEED,1.),
               ("raw_assay_means",np.sqrt(y),np.array(means),.1)]
    results = {}
    for label,response,seed,offset in configs:
        models = design(v,f,m,p,r,seed,offset)
        # Location-only control: no fitted geographic surface or outcome-driven grouping.
        models["geography"] = coords
        results[label] = {name:evaluate(models,response,groups) for name,groups in splits.items()}
    return {"source_md5": MD5, "n_populations":len(y), "PL_label":"supplied source index, negatives constrained to zero",
            "seed_assay_counts":counts,"seed_assay_raw_means":means,
            "seed_assay_published_means":PUBLISHED_SEED.tolist(),
            "fixed_female_fraction":f.tolist(),"fixed_pollen_per_visit":p.tolist(),
            "fixed_removal_per_visit":r.tolist(), "population_transfer":results,
            "hand_pollen_transfer":saturating_transfer(wb),
            "claim_boundary":"One outcome-aware programme; same-study separate assays, no prospective independent-programme replication, no ALAN or strict H1 effects."}


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    result=run()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    for split,z in result["population_transfer"]["primary"].items():
        print("RESULT",split,json.dumps(z))
    for config, splits in result["population_transfer"].items():
        if config == "primary":
            continue
        print("SENSITIVITY",config,json.dumps({split:{
            "models":{k:v["rmse"] for k,v in z["models"].items()},
            "contrasts":z["contrasts"]} for split,z in splits.items()}))
    print("HAND",json.dumps(result["hand_pollen_transfer"]))
    print("ASSAY",json.dumps({k:result[k] for k in ("seed_assay_counts","seed_assay_raw_means","fixed_female_fraction","fixed_pollen_per_visit","fixed_removal_per_visit")}))
