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
