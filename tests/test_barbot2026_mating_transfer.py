import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from probe_barbot2026_sources import table
def test_r_space_delimited_table():
    h,r=table(b'"ID" "session" "x"\n"A" "S1" 3\n')
    assert h==["ID","session","x"] and r==[{"ID":"A","session":"S1","x":"3"}]
def test_ragged_fails():
    with pytest.raises(ValueError,match="ragged"):
        table(b'"ID" "x"\n"A"\n')

import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_barbot2026_mating_transfer as m

def test_missing_paternity_not_zero_selfing():
    assert m.ratio(0,0) is None
    assert m.ratio(0,10)==0

def test_within_session_removes_between_session_association():
    rows=[]
    for s in range(5):
        for j in (0,1):
            rows.append({"session":str(s),"n":10,"self_fraction":s/5,"same_share":s/5+j*.01})
    r=m.within(rows,["same_share"],draws=100)
    assert r["coefficients"][0]==pytest.approx(0)

def test_within_session_signal():
    rows=[{"session":str(s),"n":10,"self_fraction":j/2,"same_share":j/2}
          for s in range(5) for j in (0,1)]
    r=m.within(rows,["same_share"],draws=100)
    assert r["coefficients"][0]==pytest.approx(1)

def test_mimulus_equal_weight_not_full_seed_share():
    a=m.mimic_summary()
    assert a["mean_last_minus_first"]==pytest.approx(.57)
    assert a["equal_flower_seed_weighting_examples"]["four"]==pytest.approx(.495)

def test_paired_prefix_blocks_do_not_impute_missing_high():
    r=[{"session":p+"."+str(d),"dose":d,"assigned_self_fraction":v,"equal_mother_self_fraction":v}
       for p,d,v in [("1",1,.2),("1",4,.3),("3",1,.8),("3",4,.2),("4",1,.4),("4",1,.6)]]
    a=m.block_sensitivity(r)
    assert len(a["paired_prefix_blocks"])==2
    assert a["equal_block_assigned_fraction_difference"]==pytest.approx(.25)
