"""Non-promoting audit of all three Lu 2026 diel-access contrasts.

Source: ALAN's transcribed original publisher Table S4b. The estimates
are reported model-scale coefficients, NOT absolute seed or pollen
changes or independent meta-analysis effects.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/source_reconstructions/lu2026_s4b_alan_transcription_20261209.csv"
SOURCE_BLOB = "c8dd4ebd618e0fa679a4686acfe4cb6a280c2f47"
SPECIES = ("P. kansuensis", "E. regelii")
ENDPOINTS = ("Pollen number", "Seed set")
ACCESS = ("Open", "Diurnal", "Nocturnal")
PAIRS = (("Diurnal", "Nocturnal"), ("Open", "Nocturnal"), ("Open", "Diurnal"))
T4_SENSITIVITY = 2.7764451051977987


def source_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def read_source(path=SOURCE):
    raw = path.read_bytes()
    if source_blob(raw) != SOURCE_BLOB:
        raise ValueError("STOP: original ALAN S4b transcription hash mismatch")
    rows = list(csv.DictReader(raw.decode("utf-8").splitlines()))
    table = {}
    species = response = None
    for row in rows:
        species = row["Species"].strip() or species
        response = row["Response"].strip() or response
        key = (species, response, row["Pollination treatment"])
        if (species not in SPECIES or response not in ENDPOINTS
                or key[2] not in ACCESS or key in table
                or row["Contrast"] != "Unlit - Lit"
                or row["doi"] != "10.1093/jpe/rtag160"):
            raise ValueError("STOP: invalid S4b identity or contrast")
        estimate = -float(row["Estimate"])
        se = float(row["SE"])
        if not math.isfinite(estimate) or not math.isfinite(se) or se <= 0:
            raise ValueError("STOP: invalid coefficient or reported SE")
        table[key] = (estimate, se)
    expected = {(s, y, a) for s in SPECIES for y in ENDPOINTS for a in ACCESS}
    if len(rows) != 12 or set(table) != expected:
        raise ValueError("STOP: incomplete source table")
    return table


def pair_envelope(a, b):
    """Sharp pairwise marginal-SE bounds, not a joint confidence region."""
    delta = a[0] - b[0]
    s, t = a[1], b[1]
    lo, hi = abs(s - t), s + t
    row = {"delta_model_scale": delta, "se_min": lo, "se_max": hi,
           "critical_multiplier_maximum_for_all_rho_exclusion": abs(delta) / hi}
    for label, k in (("z196", 1.96), ("t4", T4_SENSITIVITY)):
        row[label + "_worst_case_envelope"] = [delta - k * hi, delta + k * hi]
        row[label + "_rho_threshold"] = (s*s + t*t - (delta/k)**2) / (2*s*t)
    return row


def analyze(table):
    rows = []
    for species in SPECIES:
        for response in ENDPOINTS:
            for a, b in PAIRS:
                r = {"species": species, "response": response, "contrast": a + " - " + b}
                r.update(pair_envelope(table[species, response, a], table[species, response, b]))
                rows.append(r)
    return {"source_git_blob": SOURCE_BLOB, "rows": rows,
            "independent_new_programmes": 0, "formal_design_based_tests": False,
            "scope": "pairwise coefficient sensitivity only; unknown joint covariance, source model scale and allocation; no H1 promotion"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=SOURCE)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    result = analyze(read_source(args.source))
    rendered = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
