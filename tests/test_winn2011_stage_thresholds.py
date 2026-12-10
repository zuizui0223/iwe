import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_winn2011_stage_thresholds as m

def test_frozen_table_and_independent_checkpoints():
    result=m.analyze(m.read_source())
    m.verify(result)
    assert result["coverage"]["angiosperm_complete"]==47
    assert result["threshold_panels"]["0.8"]["angiosperms"]["missing_survival"]==8

def test_compensation_uses_mature_seed_fraction():
    assert m.required_seed_multiplier(.5,0,1)==2
    assert m.required_seed_multiplier(.5,.2,.8)==pytest.approx(.9/.6)
    assert m.required_seed_multiplier(.5,.2,.2)==1
    assert m.required_seed_multiplier(0,0,1) is None
    assert m.required_seed_multiplier(1.5,.2,.8)<1

def test_missing_survival_not_treated_as_unity():
    r=m.read_source()
    x=next(x for x in r if x["surv"] is None)
    assert x["post"] is None and x["to_flowering_proxy"] is None
    with pytest.raises(ValueError,match="complete"):
        m.summarize([x])

def test_source_mutation_rejected(tmp_path):
    p=tmp_path/"bad.csv"
    p.write_bytes(m.SOURCE.read_bytes()+b"\n")
    with pytest.raises(ValueError,match="blob mismatch"):
        m.read_source(p)

def test_printed_fecundity_discrepancy_retained():
    r=next(r for r in m.read_source() if r["id"]==4)
    assert r["fec"]==.014
    assert r["arithmetic_flag"]
    assert r["post"]==.954
