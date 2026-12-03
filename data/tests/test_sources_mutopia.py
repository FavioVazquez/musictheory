"""Mutopia v2 dating (FRAME (a2), A7): exclusion only, uncertain dates widened later, never capped by death."""
from mtdata.sources_mutopia import date_year, dating


def test_date_year():
    assert date_year("1720") == (1720, False)
    assert date_year("c.1889") == (1899, True)
    assert date_year("ca. 1757-62") == (1767, True)
    assert date_year("1717-23?") == (1727, True)
    assert date_year("1722 (?)") == (1732, True)
    assert date_year("?-1750") == (1750, False)          # unknown start, certain end
    assert date_year("1874-76 - rescored by Grieg 1886") == (1886, False)
    assert date_year("") == (None, False)


def test_dating_rules():
    assert dating("eligible (composition date <=1894)", "c.1885", 1909)[2].startswith("composition date only")
    assert dating("eligible (composition date <=1894)", "c.1889", 1839)[2]   # never capped by the death year
    assert dating("eligible (composition date <=1894)", "1820", 1830) == (1820, "Mutopia date field", "")
    assert dating("eligible (composer death <=1894)", "", 1750) == (1750, "composer_death_upper_bound", "")
    assert dating("arrangement", "1820", 1830)[2].startswith("not frame-eligible")
