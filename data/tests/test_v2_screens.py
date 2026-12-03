import os
import zipfile

from mtdata import scores_v2
from mtdata.kern_v2 import _OTL_ANY
from mtdata.sources_pdmx_v2 import credit_screen


def _mxl(tmp_path, body: str) -> str:
    p = os.path.join(tmp_path, "s.mxl")
    xml = f'<?xml version="1.0"?><score-partwise>{body}<part-list/></score-partwise>'
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("score.xml", xml)
    return p


def test_credit_screen_arranger_creator(tmp_path):
    p = _mxl(tmp_path, '<identification><creator type="composer">Haydn</creator>'
                       '<creator type="arranger">Ian F Bennett 2019</creator></identification>')
    assert "creator arranger" in credit_screen(p, [])


def test_credit_screen_other_wordings(tmp_path):
    assert "creator lyricist" in credit_screen(
        _mxl(tmp_path, '<identification><creator type="lyricist">Arranjo de G. Lanzi</creator></identification>'), [])
    assert "credit text" in credit_screen(_mxl(tmp_path, "<credit><credit-words>Simplified</credit-words></credit>"), [])
    assert "copyright" in credit_screen(
        _mxl(tmp_path, "<identification><rights>© Copyright 1986 by X</rights></identification>"), [])


def test_credit_screen_catalogue_title_and_clean(tmp_path):
    clean = _mxl(tmp_path, '<identification><creator type="composer">Mozart</creator>'
                           "<rights>Public Domain</rights></identification>")
    assert credit_screen(clean, ["Piano Sonata K.331"]) is None
    assert "catalogue title" in credit_screen(clean, ["Lacrimosa (arr. by Thalberg)"])
    # an encoder's year without a copyright word is not a credit
    enc = _mxl(tmp_path, "<identification><rights>Original by CCARH 2003</rights></identification>")
    assert credit_screen(enc, []) is None


def test_found_dates(monkeypatch):
    monkeypatch.setattr(scores_v2, "load_found_dates", lambda: {
        "a": {"availability_year": "1913", "evidence": "x"}, "b": {"availability_year": "1893", "evidence": "y"},
        "c": {"availability_year": "1880", "evidence": "z"}})
    rows = [{"id": "a", "year": 1890, "first_pub_year": None, "year_source": "Mutopia date field"},
            {"id": "b", "year": 1890, "first_pub_year": None, "year_source": "Mutopia date field"},
            {"id": "c", "year": 1890, "first_pub_year": None, "year_source": "Mutopia date field"}]
    assert scores_v2.apply_found_dates(rows) == 2
    assert rows[2]["year"] == 1890 and "_found_later" not in rows[2]  # exclusion-only: never earlier
    for r in rows:
        r["set"], r["experiments"] = "train", ["main1909", "calib1890"]
    scores_v2.finish_found_dates(rows)
    assert rows[0]["set"] == "excluded" and rows[0]["experiments"] == []
    assert rows[1]["experiments"] == ["main1909"] and rows[1]["year"] == 1893
    assert rows[2]["experiments"] == ["main1909", "calib1890"]


def test_otl_fallback_regex():
    t = "!!!COM: Lassus\n!!!OTL-incipit@@DE: Foo\n!!!OTL@@LA: Beatus vir\n"
    assert _OTL_ANY.search(t).group(1) == "Beatus vir"
    assert _OTL_ANY.search("!!!OTL-incipit@@DE: Foo\n") is None


def test_found_dates_per_work(monkeypatch):
    monkeypatch.setattr(scores_v2, "load_found_dates", lambda: {
        "x": {"availability_year": "1955", "evidence": "Centone", "work_composer": "paganini", "work_title": "centone"}})
    rows = [{"id": "y", "year": 1840, "first_pub_year": None, "year_source": "d", "composer": "",
             "title": "Paganini - Centone di Sonate for Flute & Piano"},
            {"id": "z", "year": 1840, "first_pub_year": None, "year_source": "d", "composer": "Paganini",
             "title": "Caprice 24"}]
    assert scores_v2.apply_found_dates(rows) == 1
    assert rows[0]["year"] == 1955 and rows[1]["year"] == 1840


def test_credit_screen_run2_wordings(tmp_path):
    assert credit_screen(_mxl(tmp_path, "<credit><credit-words>BC realised by the editor</credit-words></credit>"), [])
    assert credit_screen(_mxl(tmp_path, "<credit><credit-words>Orchestrated for flute and harp</credit-words></credit>"), [])
    assert "copyright" in credit_screen(
        _mxl(tmp_path, "<credit><credit-words>© Copyright 1997 Stuart McIntosh</credit-words></credit>"), [])


def test_tag_rules_v2_eval_check():
    from mtdata.tags import tag
    assert tag(["Francisco de la Torre - Danza Alta"]) == []
    assert tag(["Francesco Durante - Danza danza fanciulla gentile"]) == []
    assert "danza" in tag(["Los tres golpes (Danzas cubanas)"])
    assert "danza" in tag(["Danza No. 3"])
    assert tag(["Choral study score"]) == [] and tag(["Choral Songs in Honour of Her Majesty"]) == []
    assert "chorale" in tag(["Church Cantata BWV 187 Choral"])  # German Choral = chorale
    assert "chorale" in tag(["Choral-Bog"]) and "chorale" in tag(["Chorale prelude"])
    assert tag(["Messe chorale n 4"]) == []


def test_credit_screen_abbreviations(tmp_path):
    for t in ["Adap.: A. Adanero", "public domain sov. J.Matikainen", "Arr. J. Smith", "orch. M. Ravel"]:
        assert credit_screen(_mxl(tmp_path, f"<credit><credit-words>{t}</credit-words></credit>"), []), t
    for t in ["Ed. Charles Weaver", "Instr.", "cresc. e rit."]:
        assert credit_screen(_mxl(tmp_path, f"<credit><credit-words>{t}</credit-words></credit>"), []) is None, t


def test_v142_encoder_note_rule():
    from mtdata.scores_v2 import is_encoder_note
    for v in ["Transcribed from IMSLP #396671. Source: https://imslp.org/x",
              "Transcribed by flutemouse from the IMSLP file(s) at https://imslp.org/x",
              "Originally transcribed by M from IMSLP #41375, then edited by V",
              "This score is a part of the OpenScore Lieder Corpus: https://musescore.com/x",
              "Transcribel by pental from IMSLP #618115."]:
        assert is_encoder_note(v), v
    for v in ["Jake Schembri", "Arr. J. Smith", "Transcriptor: A. V.\nBasso Continuo: J. Q.",
              "Transcribed and realised by X", "Version for 2 pianos by Y"]:
        assert not is_encoder_note(v), v


def test_surname_key_forms():
    from mtdata.scores_v2 import _surname
    for c in ["Scott Joplin", "Joplin, Scott", "S. Joplin", "Joplin, S."]:
        assert _surname(c) == "joplin", c
    for c in ["Johann Sebastian Bach", "Bach, Johann Sebastian", "J. S. Bach", "J.S. Bach", "Johann Sebastian Bach (1685-1750)",
              "Bach, J.S."]:
        assert _surname(c) == "bach", c
    for c in ["Ludwig van Beethoven", "Beethoven, Ludwig van", "van Beethoven, Ludwig", "L. van Beethoven"]:
        assert _surname(c) == "beethoven", c
    for c in ["Orlande de Lassus", "Lassus, Orlande de"]:
        assert _surname(c) == "lassus", c
    assert _surname("Georg Friedrich Händel") == _surname("Handel, George Frideric") == "handel"
    assert _surname("Stephen C. Foster") == _surname("Foster, Stephen Collins") == "foster"
    assert _surname("") == ""


def test_surname_keys_compounds_both_orders():
    from mtdata.scores_v2 import _surnames, _wkeys
    pairs = [("Saint-Saëns, Camille", "Camille Saint-Saëns"), ("Rimsky-Korsakov, Nikolai", "Nikolai Rimsky-Korsakov"),
             ("Mendelssohn-Bartholdy, Felix", "Felix Mendelssohn-Bartholdy"), ("Vaughan Williams, Ralph", "Ralph Vaughan Williams"),
             ("Beethoven, Ludwig van", "Ludwig van Beethoven"), ("Joplin, Scott", "Scott Joplin"), ("Lassus, Orlande de", "Orlande de Lassus")]
    for a, b in pairs:
        assert _surnames(a) & _surnames(b), (a, b)
    assert "saintsaens" in _surnames("Camille Saint-Saëns") and "saintsaens" in _surnames("Saint-Saëns, Camille")
    assert _surnames("Mendelssohn Bartholdy, Felix") & _surnames("Felix Mendelssohn")
    assert _surnames("F. Mendelssohn-Bartholdy, Op.") & _surnames("Felix Mendelssohn")
    a = _wkeys({"composer": "Joplin, Scott", "title": "The Entertainer"})
    b = _wkeys({"composer": "Scott Joplin", "title": "The Entertainer"})
    assert set(a) & set(b)
