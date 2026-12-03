from mtdata.modern_gate import gate, residual_hits


def test_gate_removes_and_drops():
    body = "\n".join(f"Ordinary period line number {i} about the harvest." for i in range(200))
    t = body[:3000] + "\nEmail the editor at foo@bar.org\n" + body[3000:]
    log = []
    out, drop = gate(t, "x", log)
    assert drop is None and "foo@bar.org" not in out and log[0]["action"] == "removed_line"
    assert gate("Produced by the Online Distributed Proofreading Team\n" + body, "y")[1] is not None   # edge hit
    many = body[:3000] + "\nThe 1915 war\nin 1918 again\ncopyright 1920\nISBN 12\n" + body[3000:]
    assert "4 lines" in gate(many, "z")[1]
    assert gate(body[:3000] + "\nDebussy (1862-1918) wrote\n" + body[3000:], "d")[0].count("1918") == 0


def test_gate_whitelist_period_senses():
    body = "\n".join(f"Ordinary period line number {i} about the harvest." for i in range(200))
    keep = ["He scanned the horizon anxiously.", "the computers of the Nautical Almanac office",
            "Johann Gutenberg of Mentz printed the Bible", "the early transcribers of the MS. erred",
            "on line of march", "In 1885 the band played 1,915 times"]
    for k in keep:
        t = body[:3000] + "\n" + k + "\n" + body[3000:]
        out, drop = gate(t, "k")
        assert drop is None and k in out, k
        assert residual_hits(out) == []
    for bad in ["This book was scanned by Google", "Project Gutenberg eBook of Johann Gutenberg",
                "Transcriber's Note: errors fixed", "see 1234-h.htm"]:
        t = body[:3000] + "\n" + bad + "\n" + body[3000:]
        out, _ = gate(t, "b")
        assert bad not in out, bad


def test_gate_long_line_keeps_other_sentences():
    long = ("The society met at the hall. " * 20) + "Digitized by Google. " + ("The vote was carried. " * 10)
    out, _ = gate("\n".join(["a"] * 100) + "\n" + long + "\n" + "\n".join(["b"] * 3000), "l")
    assert "Digitized" not in out and "The vote was carried." in out and "met at the hall" in out


def test_v13_director_additions():
    from mtdata.patch_release import remove_dw_sentences, cap_fractions
    t = "He was a good man. The <DW64> came by. She left.\nNext line here."
    out, n, tot = remove_dw_sentences(t)
    assert "<DW" not in out and n == 1 and tot == 4 and "He was a good man." in out and "She left." in out
    body = "\n".join(f"Ordinary period line number {i} about the harvest." for i in range(200))
    for bad in ["New York, NY 10023 ALL RECORDINGS MUST BE RETURNED", "OCT 3- 198$", "JUL?. 9 199^",
                "Elgar (1857-1934) wrote"]:
        out, _ = gate(body[:3000] + "\n" + bad + "\n" + body[3000:], "b")
        assert bad not in out, bad
    for ok in ["Beethoven (1770-1827) was born", "APR 7 1902", "the recording angel wept", "Haydn (1732-1809)"]:
        out, drop = gate(body[:3000] + "\n" + ok + "\n" + body[3000:], "k")
        assert ok in out and drop is None, ok
    from mtdata.build_text import scrub
    t = "foo the microscopes no longer serve bar"
    assert scrub(t, "blbooks")[0] == t


def test_v131_director_fixes():
    body = "\n".join(f"Ordinary period line number {i} about the harvest." for i in range(200))
    # BM manuscript numbers are period text; a US address needs "City, ST 12345"
    for ok in ["taken from Add. MS. 14905, in the British Museum.", "Egerton MS. 809; Add. MS. 15268). No. 22",
               "from Harl. MS. 14379, and engraved", "Munich MS. 11354 4, 98"]:
        out, drop = gate(body[:3000] + "\n" + ok + "\n" + body[3000:], "k")
        assert ok in out and drop is None, ok
    for bad in ["Jackson, MS 39201", "Ann Arbor, MI 48106-1346", "KBW YORK, NY 10023", "BERKELEY, CA 94720",
                "Glenshaw.PA 15116-2667", "PA 15116-2657", "{One page missing from the scanned edition}",
                "{Transcriber: the original edition reads 'teh'}", "{word illegible}"]:
        out, _ = gate(body[:3000] + "\n" + bad + "\n" + body[3000:], "b")
        assert bad not in out and residual_hits(bad), bad
    # "the scanned" must not pass as "he scanned"; "he scanned" still does
    assert residual_hits("from the scanned edition")
    assert residual_hits("He scanned the horizon.") == []
    # a whitelist phrase elsewhere on a long line does not cover another token
    long = "She scanned the crowd. " + ("The vote was carried. " * 15) + "Pages scanned at the library. " + \
        ("The vote was carried. " * 15)
    out, _ = gate("\n".join(["a"] * 100) + "\n" + long + "\n" + "\n".join(["b"] * 3000), "w")
    assert "library" not in out and "She scanned the crowd." in out and "The vote was carried." in out
    # a token split by the sentence splitter on a long line is still removed with its sentence
    long = ("The society met at the hall. " * 20) + "Copied from the record at Boston, MA. 02108 in full. " + \
        ("The vote was carried. " * 10)
    out, _ = gate("\n".join(["a"] * 100) + "\n" + long + "\n" + "\n".join(["b"] * 3000), "s")
    assert residual_hits(out) == [] and "The vote was carried." in out and "met at the hall" in out


def test_v14_c2_c3():
    body = "\n".join(f"Ordinary period line number {i} about the harvest." for i in range(200))
    for bad in ["TranscriberaEuro(TM)s Note: errors fixed", "Transcriber\u02bcs Note:", "[Part of this page missing.]",
                "[This page missing.]", "WEBSTER, N.Y. 14580 G", "(716) 872-4503", "Ossining, N.Y. 10562"]:
        out, _ = gate(body[:3000] + "\n" + bad + "\n" + body[3000:], "b")
        assert bad not in out and residual_hits(bad), bad
    for ok in ["the transcribers of the MS. erred", "[See page 12.]", "N.Y. 1885"]:
        assert residual_hits(ok) == [], ok


def test_v14_music_period_senses_and_wrappers():
    body = "\n".join(f"Ordinary period line number {i} about the harvest." for i in range(200))
    keep = ["if the poem was metrical and scanned", "false scanning of the words, as Kyrie", "the line is scanned thus",
            "the word is scanned in five syllables", "When in 1437 Gutenberg gave the world his",
            "the Germans their Gutenberg and Hofhaimer", "a corps of some eighty computers",
            "as a transcriber of the music of others", "added by the transcriber, but such a supposition",
            "Street, London, WwW", "Copyright, 1902, by H. B. Stevens Company, Boston"]
    for k in keep:
        out, drop = gate(body[:3000] + "\n" + k + "\n" + body[3000:], "k")
        assert drop is None and k in out, k
    for bad in ["Pages were scanned from microfilm at the library", "computer file of the text",
                "Transcriber: spelling has been normalised", "visit www.archive.org for more",
                "Copyright, 1912, by G. Schirmer"]:
        out, _ = gate(body[:3000] + "\n" + bad + "\n" + body[3000:], "b")
        assert bad not in out, bad
    google = ("to make the world's books discoverable online.\n\nIt has survived long enough for the copyright to expire"
              "\n\nUsage guidelines\n\nKeep it legal\n\ndiscover the world's books while helping authors and publishers "
              "reach new audiences. You can search through the full text of this book on the web\nat |http : //books . "
              "qooqle . com/|\n\n")
    log = []
    out, drop = gate(google + body + "\nDigitized by VjOOQIC\n" + body, "g", log)
    assert drop is None and "discoverable" not in out and "VjOOQIC" not in out and "harvest" in out
    assert {e["rule"] for e in log if e["action"] == "removed_wrapper"} == {"google_books_preamble",
                                                                           "digitized_by_footer"}


def test_v14_library_slip_wrapper():
    body = "\n".join(f"Ordinary period line number {i} about the harvest and the choir." for i in range(300))
    slip = ("\n\nor to the\nBIdg. 400. Richmond Field Station\nUniversity of California\nRichmond, CA 94804-4698\n\n"
            "ALL BOOKS MAY BE RECALLED AFTER 7 DAYS\n2 month loans may be renewed by calling\n\n(510)642-6753\n"
            "Renewals and recharges may be made 4 days\n\nprior to due date\n\nDUE AS STAMPED BELOW\n\nJUL?. 9 199^\n\nA\n")
    log = []
    out, drop = gate(body + slip, "s", log)
    assert drop is None and "Richmond" not in out and "harvest and the choir." in out[-80:]
    assert [e for e in log if e.get("rule") == "library_slip"][0]["chars"] > 200
    # a slip that cannot be isolated (prose mixed in) is not removed: the edge rule decides
    mixed = body + "\nReturn this book when due.\n" + "\n".join(
        f"The organist then played a long voluntary in the key of D, number {i}." for i in range(8)) + \
        "\nLos Angeles, CA 90024-1388\n"
    assert gate(mixed, "m")[1] is not None


def test_v14_library_slip_precision():
    """2026-11-21: v1.4 stripped HMD finance columns and blbooks end pages as 'slips' (31 records emptied)."""
    from mtdata.modern_gate import strip_library_slips
    # cropped newspaper column: short lines, finance words (loan, due, renewal, circulation), no slip phrase
    col = "\n".join(["IA", "", "Last price", "loan of 16,0 C", "was a very", "Coupons due Ist January",
                     "Due in 1883,", "renewal of the Bank", "into circulation the", "LOANS TO FOREIGN",
                     "a loan society he", "towards eas", "understood,", "The Osiris, due two",
                     "days overdue, arrived"] * 6)
    log = []
    assert strip_library_slips(col, "hmd:x", log) == col and not log
    # book end page: long lines that mention due / loan / circulating are prose, never slip lines
    page = "\n".join(f"Line {i}: the bills were due and the loan was renewed, being the circulating currency of the "
                     "coast, as the merchants of Liverpool well knew from long experience." for i in range(60))
    assert strip_library_slips(page, "blbooks:x", []) == page
    # a real slip at the end of a short record is still removed when it is the smaller part
    body = "\n".join(f"Ordinary period line number {i} about the harvest and the choir." for i in range(40))
    slip = ("\nUniversity of California\n\n405 Hilgard Avenue, Los Angeles, CA 90024-1388\n\n"
            "Return this material to the library\n\nfrom which it was borrowed.\n\nJUL 11992\n")
    log = []
    out = strip_library_slips(body + slip, "ia:x", log)
    assert "Hilgard" not in out and "choir." in out[-30:] and log
    # never more than half the text: a record that is nearly all slip-like stays (the edge rule decides)
    assert strip_library_slips("Some music.\n" + slip, "ia:y", []) == "Some music.\n" + slip
