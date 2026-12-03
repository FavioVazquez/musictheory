"""Date rules, kern editorial stripping and note counting, text filters."""

from mtdata import dates
from mtdata.kern import kern_note_count, strip_editorial_accidentals
from mtdata.textfilter import check, clean


def test_dates():
    assert dates.parse_cdt("1790/07/03/-1843/03/09/") == (1790, 1843)
    assert dates.parse_cdt("1810///-1849///") == (1810, 1849)
    assert dates.latest_year("1794///-1795///") == 1795
    assert dates.experiments_for(1909) == ["main1909"]
    assert dates.experiments_for(1890) == ["main1909", "calib1890"]
    assert dates.experiments_for(1885, ragtime=True) == ["main1909"]
    assert dates.experiments_for(1910) == []
    assert dates.experiments_for(None) == []
    assert dates.is_reference(1912) and not dates.is_reference(1911) and not dates.is_reference(1936)


def test_strip_editorial_accidentals():
    txt = "**kern\t**kern\n4F#i\t4cc-i\n4F#\t4Bni\n*-\t*-"
    out, n = strip_editorial_accidentals(txt, ["i"])
    assert n == 3
    assert out.split("\n")[1] == "4F\t4cc" and out.split("\n")[2] == "4F#\t4B"


def test_kern_note_count():
    txt = "**kern\t**text\n*M4/4\t*\n4c 4e\tla\n4r\t.\n8dq\t.\n0G\tbreve\n=1\t=1\n*-\t*-"
    assert kern_note_count(txt) == (3, 1)
    # chord shorthand (duration only on the first tone) and a dynamics spine that must not count
    txt2 = "**kern\t**dynam\n4D DD\tf\n8B G D\tmf\n*-\t*-"
    assert kern_note_count(txt2) == (5, 0)


def test_text_filters():
    ok, info = check("The harmony of the chord resolves to the tonic cadence. " * 20, year=1880, title="On harmony")
    assert ok is None and info["kind"] == "music_prose" and info["experiments"] == ["main1909", "calib1890"]
    assert check("A cake-walk and rag-time two-step. " * 20, year=1899)[1]["experiments"] == ["main1909"]
    assert check("The jazz band played. " * 30, year=1880)[0] == "canary term"
    assert check("Reprinted 1965 by Dover Publications. " * 30, year=1880)[0] == "modern reprint marker"
    assert check("In 1923 and 1925 and 1931 it rained. " * 30, year=1880)[0] == "post-1909 years"
    assert check("Fine prose. " * 50, year=1911)[0] == "after cutoff"
    assert check("Fine prose. " * 50, year=None)[0] == "undated"
    t, dropped = clean("Digitized by Google\nThe tone produced by the string\nin context")
    assert dropped == 1 and "produced by the string" in t and "context" in t


def test_scrub_residue_variants():
    """Re-audit 2026-11-21: garbled LoC stamps, BL microfilm stamps and PG notes split over lines are removed;
    genuine period sentences about typographical errors stay."""
    from mtdata.build_text import scrub
    pg = ("Produced by J. S. and the Online Distributed Proofreading Team (This file was\n"
          "produced from images generously made available by The Internet Archive.)\n\nTHE MINSTREL.\n\n"
          "Many typographical errors appearing in the first edition were corrected, but the revised edition had to pass.\n\n"
          "Minor typographical errors have been corrected without note. Archaic\nspellings have been retained.\n\n"
          "The following typographical errors were corrected:\n\n  16 crumbed changed to crumbled\n\nReal text.")
    out, ch = scrub(pg, "pg19")
    assert ch == 1 and "generously" not in out and "without note" not in out and "crumbed" not in out
    assert "Many typographical errors appearing in the first edition" in out and "Real text." in out
    frag = "available by the Canadian Institute for Historical\nMicroreproductions\n\nJENNIE BAXTER\n\nText."
    assert scrub(frag, "pg19")[0] == "JENNIE BAXTER\n\nText."
    note = "Story.\n\nPunctuation has been standardised, and typographical errors have been\nsilently changed.\n\nEnd."
    assert scrub(note, "pg19")[0] == "Story.\n\nEnd."
    box = "Story.\n\n+----+\n| Typographical errors corrected in the text: |\n" + "| Page 1 a changed to b |\n" * 120 + "+----+\n\nEnd."
    assert scrub(box, "pg19")[0] == "Story.\n\nEnd."
    assert scrub("maya[TN-2] words", "pg19")[0] == "maya words"
    loc = "the end.\n111 Thomson Park Dnve\n<724) 779-21 11\nDeacidified using the Bækkeeper process. TrealmenfDate: x\nreal line"
    assert scrub(loc, "loc")[0] == "the end.\nreal line"
    bl = "foo PRESERVATION SERVICE SHELFMARK J.V 5. THIS BOOK HAS BEEN MICROFILMED (199$ ) MICROFILM NO SEE ESTC bar"
    out = scrub(bl, "blbooks")[0]
    assert "MICROFILM" not in out and "199" not in out and out.startswith("foo") and out.endswith("bar")
    uc = "x\nRenewals and recharges may be made 4 days prior to due date\nDUE AS STAMPED BELOW\nU.C.BERKELEY LIBRARIES\ny"
    assert scrub(uc, "ia_music")[0] == "x\ny"
    assert scrub("the bookkeeping process of 1880\n", "hmd")[1] == 0   # stamp patterns only for loc/ia_music


def test_scrub_v12_audit_cases():
    """Re-audit of v1.2 (2026-11-21): genuine period text survives; PG notes with modern tokens go."""
    from mtdata.build_text import scrub
    keep = [("loc", "BY THE NEWSPAPER PRESS.\nA paper presented to the Society."),
            ("ia_music", "Even before Beethoven (i 770-1827) had entirely emancipated himself"),
            ("loc", "the gamekeeper proceeded to the lodge\na musical treatise dated 1326"),
            ("pg19", "The transcribers of the MS. were careless, as the readings show.\n\nNext."),
            ("pg19", "See the copy in the Bibliothèque Nationale, fonds latin 7211.\n\nNext.")]
    for src, t in keep:
        assert scrub(t, src) == (t, 0), (src, t)
    t = "Transcribed from the 1896 David Nutt edition by David Price, email\nccx074@coventry.ac.uk\n\nTHE TALE.\n\nText."
    assert scrub(t, "pg19")[0] == "THE TALE.\n\nText."
    t = "TITLE\n\nfile which includes the original illustration.\nSee 52287-h.htm or 52287-h.zip:\n\nText."
    assert scrub(t, "pg19")[0] == "TITLE\n\nText."
    assert scrub("old news\nwrite to x@example.org\nmore", "hmd")[0] == "old news\nmore"
    t = "foo Binding Ref No 123 Chemical Treatment Fumigation bar"
    assert "Fumigation" not in scrub(t, "blbooks")[0]
    from mtdata.textfilter import _US_POP
    assert _US_POP.search("the negro cake walks of the south")
