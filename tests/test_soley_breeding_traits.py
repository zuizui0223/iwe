import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from probe_soley_breeding_traits import scan,TARGET
def test_exact_binomial_or_separate_genus_species():
    x=scan([["Species","trait"],[TARGET[0],"SI"],["Helianthus","pauciflorus","PSC"],["Helianthus sp.","SI"],["Rudbeckia hirta var. x","SC"]])
    assert x["matched_rows"]==2
    assert [v["species"] for v in x["matches"]]==[[TARGET[0]],[TARGET[2]]]
