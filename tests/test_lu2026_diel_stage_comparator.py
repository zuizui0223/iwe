import importlib.util
from pathlib import Path
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/analyze_lu2026_diel_stage_comparator.py"
SPEC = importlib.util.spec_from_file_location("lu_stage_comparator", SCRIPT)
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


def test_pinned_source_and_all_pairs():
    table = m.read_source()
    assert len(table) == 12
    assert len(m.analyze(table)["rows"]) == 12
    assert m.analyze(table)["independent_new_programmes"] == 0


def test_day_night_seed_contrast():
    r = m.pair_envelope((0.0686, .0401), (-.1332, .0429))
    assert r["delta_model_scale"] == pytest.approx(.2018)
    assert r["se_max"] == pytest.approx(.083)
    assert r["z196_worst_case_envelope"][0] == pytest.approx(.03912)
    assert r["t4_worst_case_envelope"][0] < 0
    assert r["t4_rho_threshold"] == pytest.approx(-.533160008624454)


def test_stage_direction_discordance():
    t = m.read_source()
    p = m.pair_envelope(t["P. kansuensis", "Pollen number", "Open"],
                        t["P. kansuensis", "Pollen number", "Nocturnal"])
    s = m.pair_envelope(t["P. kansuensis", "Seed set", "Open"],
                        t["P. kansuensis", "Seed set", "Nocturnal"])
    assert p["delta_model_scale"] == pytest.approx(-4.43)
    assert s["delta_model_scale"] == pytest.approx(.0887)
    assert p["z196_worst_case_envelope"][0] < 0 < p["z196_worst_case_envelope"][1]
    assert s["z196_worst_case_envelope"][0] < 0 < s["z196_worst_case_envelope"][1]


def test_source_drift_rejected(tmp_path):
    p = tmp_path / "source.csv"
    p.write_bytes(m.SOURCE.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="hash mismatch"):
        m.read_source(p)
