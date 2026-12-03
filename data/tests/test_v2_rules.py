"""v2 protocol rules (PREREGISTRATION v2 section 2): decade-uncertain years, N-13, proto_blues."""
from mtdata.tags import proto_blues
from mtdata.v2_rules import apply, decade_end


def test_decade_end():
    assert decade_end("Leipzig: Breitkopf und Härtel, 1880s. Plate V.A. 541.") == 1889
    assert decade_end("Berlin: Sulzer, n.d.[1890s?] Plate R.S. 285.") == 1909
    assert decade_end("189-") == 1899
    assert decade_end("189?") == 1909      # an estimate on top of the decade: +10
    assert decade_end("n.d.(ca.1870s).") == 1889
    assert decade_end("Leipzig: Peters, 1882. Plate W.A.M. 387.") is None
    assert decade_end("1895-1896") is None and decade_end(None) is None


def test_apply_n13_and_decade():
    r = {"set": "train", "experiments": ["main1909"], "year": 1902, "first_pub_year": None, "year_source": "!!!ODT"}
    assert apply(r)["set"] == "excluded"
    r = {"set": "train", "experiments": ["main1909"], "year": 1902, "first_pub_year": 1903, "year_source": "!!!ODT"}
    assert apply(r)["set"] == "train"
    r = {"set": "train", "experiments": ["main1909"], "year": 1902, "first_pub_year": None,
         "year_source": "composer_death_upper_bound"}
    assert apply(r)["set"] == "train"
    r = {"set": "train", "experiments": ["main1909", "calib1890"], "year": 1890, "first_pub_year": 1890,
         "year_source": "scan imprint"}
    out = apply(r, "Berlin: n.d.[1890s?]")
    assert out["year"] == 1909 and out["_redecide"]


def test_proto_blues():
    assert proto_blues("I Got the Blues", 1908)
    assert not proto_blues("I Got the Blues", 1912)
    assert not proto_blues("Bluebells of Scotland", 1850)


def test_latest_pub_year():
    from mtdata.v2_rules import latest_pub_year
    assert latest_pub_year("[1892-94]") == 1894
    assert latest_pub_year("1885-1886") == 1886
    assert latest_pub_year("1906") == 1906 and latest_pub_year("") is None
