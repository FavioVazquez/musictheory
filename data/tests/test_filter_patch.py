from mtdata.filter_patch import check_record, edition_check, years_after


def test_years_after_per_experiment():
    assert [y for y, _, _ in years_after('CHARLES HOLME, EDITOR\n\n MCMXIV\n "THE STUDIO" LTD.', 1909)] == [1914]
    assert [y for y, _, _ in years_after("In 1907 he designed", 1890)] == [1907]
    assert years_after("In 1907 he designed", 1909) == []
    assert [y for y, _, _ in years_after("accession SEP 15 1908 stamp", 1890)] == [1908]
    assert [y for y, _, _ in years_after("October 1,1956.", 1909)] == [1956]
    assert [y for y, _, _ in years_after("LONDON: MACMILLAN AND CO.\n1895.\n", 1890)] == [1895]
    for ok in ["a force of 1895 men", "MM. Dupont et Cie", "the year 1885 was", "John Smith, M.D., MDCCCLXXX"]:
        assert years_after(ok, 1890) == [], ok


def test_edition_markers():
    assert edition_check("EVERYMAN'S LIBRARY\nEDITED BY ERNEST RHYS", 1909)
    assert edition_check("A NEW EDITION\nLondon, 1885.", 1890) is None
    assert edition_check("A NEW EDITION\nLondon, 1885.", 1880)
    assert edition_check("A NEW EDITION\nby John Smith, MD", 1890)


def test_check_record_experiments():
    body = "x " * 2000
    r = {"id": "blbooks:1", "text": body + "\nIn 1895 the society met.\n" + body, "kind": "general",
         "experiments": ["main1909", "calib1890"]}
    out, why = check_record(r, [], [])
    assert why is None and out["experiments"] == ["main1909"]
    r = {"id": "loc:1", "text": body + "\nPublished in 1912 by the firm.\n" + body, "kind": "general",
         "experiments": ["main1909"]}
    assert check_record(r, [], [])[0] is None
    assert check_record({"id": "pg19:1", "text": "a", "kind": "general", "experiments": ["main1909"]}, [], [])[0] is None
    r = {"id": "hmd:1", "text": "New Edition of Lyell\n" + body, "kind": "general", "experiments": ["main1909"]}
    dl = []
    assert check_record(r, [], dl)[0] is not None and dl and dl[0]["applied"] is False


def test_year_check_sees_lines_removed_by_earlier_gate(monkeypatch):
    import mtdata.filter_patch as fp
    body = "x " * 2000
    monkeypatch.setattr(fp, "_GATE_YEARS", {"hmd:9": [[1895, "earlier_gate_removed_line", "Dated Feb. 1, 1895."]]})
    out, why = check_record({"id": "hmd:9", "text": body, "kind": "general", "experiments": ["main1909", "calib1890"]},
                            [], [])
    assert why is None and out["experiments"] == ["main1909"]
    assert years_after("sureties of 2001. each", 1909) == []
    # director: ambiguous money/year inside calib1890's forbidden range counts as a year
    assert [y for y, _, _ in years_after("to the value of 1891. and", 1890)] == [1891]
    # above 1909 only explicit currency is money
    assert years_after("damages of 1921l. were", 1909) == [] and years_after("of 1915 10s. 6d.", 1909) == []
    assert [y for y, _, _ in years_after("in 1921. He", 1909)] == [1921]
    assert [y for y, _, _ in years_after("until the year 1921, and", 1909)] == [1921]


def test_worded_years_and_loc_stamp():
    from mtdata.filter_patch import loc_roman_ocr
    assert [y for y, k, _ in years_after("London, June Nineteen hundred and thirteen.", 1909)] == [1913]
    assert [y for y, k, _ in years_after("Dated this fifth day of May, nineteen hundred and ten", 1909)] == [1910]
    assert [y for y, k, _ in years_after("dated March eighteen hundred and ninety-five", 1890)] == [1895]
    assert years_after("by the year nineteen hundred the city will", 1890) == []      # forward reference
    assert years_after("nineteen hundred and ten men marched", 1890) == []           # worded quantity
    assert years_after("June eighteen hundred and sixty", 1890) == []
    t = "THE SONG\n\nMCML\n\nAPR 22 1901\n\nText of the book."
    log = []
    out = loc_roman_ocr(t, "loc:x", log)
    assert "MCML" not in out and "APR 22 1901" in out and log[0]["stamp_year"] == 1901
    assert loc_roman_ocr("THE SONG\nMCML\nno stamp", "loc:y", []) == "THE SONG\nMCML\nno stamp"


def test_canary_alignment_uses_loaded_canary():
    import pytest
    import mtdata.patch_release as pr
    if pr.CANARY is None:
        pytest.skip("work/loader/modern_canary.py not present (copied by scripts/release.sh)")
    fill = "\n".join(["The choir sang the anthem in the old church at evening."] * 6)
    t = ("Mr. Smith was the transcriber of his music.\n" + fill + "\nvisit www.archive.org for more\n" + fill +
         "\nThe line is scanned as a trochee.")
    log = []
    out = pr.canary_align(t, "x", log)
    assert "www.archive.org" not in out and "transcriber of his music" in out and "trochee" in out
    assert log and log[0]["action"] == "removed_line_canary_alignment"


def test_v2_year_rules():
    from mtdata.filter_patch import years_after
    k = lambda t, c, **kw: {(y, kind) for y, kind, _ in years_after(t, c, v2=True, **kw)}
    assert (1894, "copyright_clause") in k("Copyrighted b^y H. B. Philbrook, 1894 and 1885.", 1890)
    assert (1899, "copyright_clause") in k("[RE-PRINTED, N, Y., 1899.]", 1890)
    assert (1891, "imprint_place") in k("A STORY OF THE APENNINES\nLONDON W. H. ALLEN & CO. 1891\n", 1890)
    assert (1892, "rights_reserved") in k("12 YORK STREET C0VENT GARDEN W.C. 1892 [All rights reserved]", 1890)
    assert (1891, "rights_reserved") in k("(giwett. 1891. [AU Rights Reserved.]", 1890)
    assert (1892, "lc_call_number") in k('ML 160 . L27 1892 "^•^\'^e-lm, 1832-', 1890)
    assert (1906, "lc_call_number") in k("ML 1700 . E38 1881 1  Edwards, H. Sutherland 1828 1906.", 1890)
    assert (1896, "masthead") in k("LONDON, WEDNESDAY, Jcrxr 92, 1896.", 1890)
    assert (1894, "masthead") in k("Vromilie LONDON GAZETTE, Atod 21;1894.", 1890)
    assert (1894, "place_year_paren") in k("the British Association (Oxford, 1894) heard", 1890)
    tail = "x" * 3000 + "\n\nweary are at rest.\n\n1899 )\n\n0"
    assert (1899, "loc_tail_mark") in k(tail, 1890, src="loc")
    assert not any(kind == "loc_tail_mark" for _, kind in k(tail, 1890, src="hmd"))
    # main1909 is untouched by these 1891-1909 marks; quantities and money stay out
    assert k("LONDON W. H. ALLEN & CO. 1891\n", 1909) == set()
    # v2 fixes: worded years over a line break, Roman >= 2000 only with an imprint/copyright context
    assert years_after("dated the tenth of June, one thousand eight\n hundred and nineteen", 1909, v2=True) == []
    assert years_after("NANTWICH. L. M.\n\n■MMI \n\n138", 1909, v2=True) == []
    assert [y for y, _, _ in years_after("Copyright, MMV, by the Author", 1909, v2=True)] == [2005]
    assert [y for y, _, _ in years_after("NEW YORK, LONDON MCMXXII", 1909, v2=True)] == [1922]


def test_v2_adopt_a_book_wrapper():
    from mtdata.modern_gate import strip_wrappers
    body = "\n".join(f"An ordinary line {i} of the old book about the parish." for i in range(50))
    plate = ("Conserved under the Adopt a Book Appeal\nIn Memory of William Bradley (1902-84)\nwho loved books\n\n")
    log = []
    out = strip_wrappers(plate + body, "blbooks:x", log)
    assert "Adopt" not in out and "1902-84" not in out and out.strip().startswith("An ordinary line 0")
    assert log and log[0]["rule"] == "adopt_a_book_bookplate"


def test_v2_loc_stamps_anywhere():
    from mtdata.filter_patch import years_after
    k = lambda t: {y for y, _, _ in years_after(t, 1890, v2=True, src="loc")}
    body = "A long title page.\n\n" + "y" * 5000
    for stamp, y in (("IAN 19 1905", 1905), ("FLB 27 1899", 1899), ("SEP f? 1892", 1892), ("15 Ap 1907", 1907),
                     ("5 Je1907", 1907), ("IKAY 29 1907", 1907), ("SEP 23 1904\nD.ofD", 1904), ("3 OCT 1905 / D.ofO", 1905)):
        assert y in k("TITLE\n\n" + stamp + "\n\n" + body), stamp
    assert 1892 in {y for y, _, _ in years_after("delivered on Columbus Day, October 2 1 St, 1892, at", 1890, v2=True)}
    # not LoC: the stamp rule stays off; main1909 unaffected by 1891-1909
    assert k("x") == set() and years_after("TITLE\n\nIAN 19 1905\n", 1909, v2=True, src="loc") == []
