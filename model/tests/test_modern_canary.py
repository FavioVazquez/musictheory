import json

import pytest

from mtmodel.corpus import LeakageError, iter_records
from mtmodel.modern_canary import is_marked_clean, modern_hits, scan_file

BAD = [
    "write to me by email at the office", "send an e-mail", "contact jdoe@example.org today", "see http colon",
    "visit www.example.org", "the file book.zip", "read notes.html", "on the internet", "available online", "our website",
    "Digitized by Google", "OCR errors remain", "from the microfilm", "Project Gutenberg EBook", "Transcriber's Note",
    "an ebook edition", "ISBN 0-123", "Copyright 1923 by Schirmer", "copyright, 2004", "<DW64> here",
    "ALL RECORDINGS MUST BE RETURNED", "New York, NY 10023", "OCT 3- 198$", "Scanned images of the pages",
    "a computer program", "Jackson, MS 39201", "{One page missing from the scanned edition}", "[This page missing.]",
    "call (716) 872-4503", "Ossining, N.Y. 10562", "Transcriber\u2019s Notes", "this book was scanned by Google", "Copyright, MCMX., by OLIVER DITSON COMPANY", "MCMXXII",
    "  MCMXIV.", "Renewed MCMXXX", "Copyright MMIV",
]
GOOD = [
    "Copyright 1908 by Boosey & Co.", "he scanned the horizon anxiously", "the computer of the Nautical Almanac",
    "Johann Gutenberg of Mentz set up his press", "the early transcribers of the MSS. erred", "he mailed the letter",
    "the line of march", "in 1912 there will be", "the transcriber of his music",
    "the line is scanned as a trochee", "London, WwW", "Gutenberg, the inventor of printing, at Mentz",
    "the computers of the Nautical Almanac office", "a zip of the whip", "(Add. MS. 22601)", "Harl. MS. 7578",
    "Copyright, MCMV., by OLIVER DITSON COMPANY", "MCMIX", "MDCCCXCVIII", "Sec. MCMXXXIX of the code", "MCM", "MM", "(MM ", "=MM=", "MM!", "deadline online-ish" if False else "a fine line",
]


@pytest.mark.parametrize("text", BAD)
def test_canary_flags_modern(text):
    assert modern_hits(text), text


@pytest.mark.parametrize("text", GOOD)
def test_canary_passes_period(text):
    assert modern_hits(text) == [], (text, modern_hits(text))


def test_bl_bookplate_is_modern():
    from mtmodel.modern_canary import modern_hits
    assert modern_hits("Conserved under the Adopt a Book Appeal In Memory of William Bradley (1902-84)")
    assert not modern_hits("they resolved to adopt a bold course")
    # loc:09007213 (1905 statute) is period text
    assert not modern_hits("the librarian may adopt a book for that branch or subject; Provided, further, That nothing")


def test_never_rule_beats_whitelist():
    assert modern_hits("Johann Gutenberg, Project Gutenberg edition")


def rec(i, text):
    return {"id": f"r{i}", "year": 1900, "experiments": ["main1909"], "kind": "general", "text": text}


def test_iter_records_reports_first_20_and_marks_clean(tmp_path):
    f = tmp_path / "text_train.jsonl"
    f.write_text("".join(json.dumps(rec(i, f"line {i}\nsee www.example.com\n")) + "\n" for i in range(30)))
    with pytest.raises(LeakageError) as e:
        list(iter_records([f], "main1909"))
    msg = str(e.value)
    assert "20+ hits" in msg and msg.count(" | ") == 2 * 20 and "r0 |" in msg and "r25" not in msg
    g = tmp_path / "clean.jsonl"
    g.write_text("".join(json.dumps(rec(i, "a period sentence")) + "\n" for i in range(5)))
    assert len(list(iter_records([g], "main1909"))) == 5 and is_marked_clean(g, 1909)
    g.write_text(g.read_text() + json.dumps(rec(9, "by email")) + "\n")  # changed file: marker no longer applies
    assert not is_marked_clean(g, 1909)
    with pytest.raises(LeakageError, match="1 hits"):
        list(iter_records([g], "main1909"))


def test_scan_file_parallel_matches_serial(tmp_path):
    f = tmp_path / "t.jsonl"
    rows = [rec(i, "plain prose\n" * 50 + ("Digitized by Google\n" if i % 7 == 3 else "")) for i in range(300)]
    f.write_text("".join(json.dumps(r) + "\n" for r in rows))
    serial = scan_file(f, workers=1, batch_bytes=4096)
    par = scan_file(f, workers=2, batch_bytes=4096)
    bad_ids = {f"r{i}" for i in range(300) if i % 7 == 3}
    for hits, _, _ in (serial, par):  # both stop at the first 20 hits, all of them real
        assert len(hits) >= 20 and {h[0] for h in hits} <= bad_ids
    clean = tmp_path / "c.jsonl"
    clean.write_text("".join(json.dumps(rec(i, "plain prose\n" * 50)) + "\n" for i in range(300)))
    assert scan_file(clean, workers=1, batch_bytes=4096)[:2] == scan_file(clean, workers=2, batch_bytes=4096)[:2] == ([], 300)


# ---- per-experiment year canary ------------------------------------------------------------------------------------
from mtmodel.modern_canary import roman_value, year_hits  # noqa: E402

LATE_FOR_BOTH = [
    "In 1913 he designed a new fount", "since 1920 the society", "until 1915.", "during 1911 and 1912",
    "in the summer of 1912 the band", "at the end of 1914 there", "the census of 1911.", "June 3, 1912",
    "3rd June, 1912", "Sept. 1910", "Copyright, 1912, by Novello", "Second edition, revised, 1915",
    "Published in London 1913", "LONDON MCMXIV", "Renewed MCMXX", "imprint MCMXII",
]
LATE_FOR_CALIB_ONLY = ["MCM", "In 1907 he designed", "Copyright, 1895, by Ditson", "MDCCCXCVIII", "May 1, 1899", "since 1891",
                       # v1.4.1 audit N2 (calib1890 records the 92-record patch missed)
                       "Copyrighted b^y H. B. Philbrook, 1894 and 1885.", "[RE-PRINTED, N, Y., 1899.]",
                       "E8 LONDON WARD AND DOWNEY 12 YORK STREET C0VENT GARDEN W.C. 1892 [All rights reserved]",
                       "LONDON W. H. ALLEN & CO. 1891", "Music\nML\n1700\n. E38\n1881\nEdwards, H. Sutherland\n1828\n1906.",
                       "ML\n160\n. L27\n1892",
                       "LONDON : RICHARD BENTLEY AND SON, |Jublis|jsrs in (Dritnarj ta Ijsr iHajesIg tsjs (giwett. 1891. [AU Rights Reserved.]",
                       "IN THREE VOLUMES. VOL. II. LONDON : F. V. WHITE & CO., 31, SOUTHAMPTON STREET, STRAND, W.C. 1891.",
                       "VOL. II. LONDON RICHARD BENTLEY AND SON in fflv.tnars to gijtr tsttaj.stD th. <Q,xutn 1891"]
PERIOD_OK = [
    # C4 examples from the auditor: numbers that are not dates
    "1913 wounded", "a total of 1913 men", "of 1913 men and 40 horses", "Sec. MCMXXXIX of the code",
    "nineteen hundred and twenty hours", "shall be made in the year nineteen hundred and twelve",
    "No. MCMXV", "in 1913 cases out of 2000", "a body of 2011,000 men", "of 1921.493 tons", "In 1934.5 the",
    "amounted on 17,1911 miles", "renewed, amounting to £2007.", "from £ 1912 to", "page 1915", "the 1912 regiment numbers", "MDCCCLXXX",
    # imprint / card rules need their cue: a figure in a caps table line, a caps headline, a call number with old years
    "TOTAL RECEIPTS 1912", "THE GREAT FIRE 1912", "the London season closed with 1912 guineas raised",
    "LONDON: PRINTED BY J. SMITH, 1912 copies sold",  "ML 160 . L27 1886 Lang, Paul 1840", "printed. He said that 1912",
]


@pytest.mark.parametrize("text", LATE_FOR_BOTH)
def test_year_canary_flags_post_1909_dates(text):
    assert year_hits(text, 1909) and year_hits(text, 1890), text


@pytest.mark.parametrize("text", LATE_FOR_CALIB_ONLY)
def test_year_canary_is_per_experiment(text):
    assert year_hits(text, 1890) and not year_hits(text, 1909), text


@pytest.mark.parametrize("text", PERIOD_OK)
def test_year_canary_passes_numbers_and_words(text):
    assert year_hits(text, 1890) == [] and year_hits(text, 1909) == [], (text, year_hits(text, 1890))


def test_roman_value():
    assert roman_value("MCMXIV") == 1914 and roman_value("MDCCCXCVIII") == 1898 and roman_value("MCMIIII") is None


def test_iter_records_year_canary_per_experiment(tmp_path):
    r = {"id": "x", "year": 1880, "experiments": ["main1909", "calib1890"], "kind": "general",
         "text": "In 1907 he designed a fount."}
    f = tmp_path / "text_train.jsonl"
    f.write_text(json.dumps(r) + "\n")
    assert len(list(iter_records([f], "main1909"))) == 1      # clean for main1909 (and marked so)
    with pytest.raises(LeakageError, match="year>1890"):     # but not for calib1890: markers are per experiment
        list(iter_records([f], "calib1890"))


# ---- markers are keyed on sha256, never on size or mtime (director 2026-11-24) -------------------------------------
import os  # noqa: E402

from mtmodel import modern_canary  # noqa: E402
from mtmodel.modern_canary import file_sha256  # noqa: E402


def _same_size_same_mtime_rewrite(f, old: str, new: str) -> None:
    assert len(old) == len(new)
    st = f.stat()
    f.write_text(f.read_text().replace(old, new, 1))
    os.utime(f, ns=(st.st_atime_ns, st.st_mtime_ns))
    st2 = f.stat()
    assert (st2.st_size, st2.st_mtime_ns) == (st.st_size, st.st_mtime_ns)


def test_marker_survives_no_same_size_same_mtime_rewrite(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("MTMODEL_CANARY_CACHE", str(tmp_path / "canary-cache"))  # its own: the marker read below is this file's
    f = tmp_path / "text_train.jsonl"
    f.write_text("".join(json.dumps(rec(i, "a period sentence")) + "\n" for i in range(5)))
    assert len(list(iter_records([f], "main1909"))) == 5 and is_marked_clean(f, 1909)
    marker = json.loads(next(modern_canary._cache_dir().glob("*.json")).read_text())
    assert marker["sha256"] == file_sha256(f) and marker["path"] == str(f.resolve())
    _same_size_same_mtime_rewrite(f, "a period", "by email")   # modern text, same bytes count, mtime restored
    assert not is_marked_clean(f, 1909)
    with pytest.raises(LeakageError, match="1 hits"):
        list(iter_records([f], "main1909"))
    with pytest.raises(SystemExit) as e:                        # mt-canary scans it again too
        modern_canary.main([str(f), "--workers", "1", "--experiment", "main1909"])
    assert e.value.code == 1 and "already scanned clean" not in capsys.readouterr().out


def test_mt_canary_marks_the_scanned_sha256(tmp_path, capsys):
    f = tmp_path / "text_train.jsonl"
    f.write_text("".join(json.dumps(rec(i, "a period sentence")) + "\n" for i in range(5)))
    for want in ("clean (5 records", "already scanned clean (sha256 marker)"):
        with pytest.raises(SystemExit) as e:
            modern_canary.main([str(f), "--workers", "1", "--experiment", "main1909"])
        assert e.value.code == 0 and want in capsys.readouterr().out
    assert is_marked_clean(f, 1909, file_sha256(f)) and not is_marked_clean(f, 1909, "0" * 64)
    assert not is_marked_clean(f, 1890)                         # still per cutoff
    with pytest.raises(TypeError):                              # a marker always names the scanned content
        modern_canary.mark_clean(f, 1909)


def test_iter_records_refuses_a_file_changed_while_read(tmp_path):
    f = tmp_path / "text_train.jsonl"                           # bigger than the read buffer, so the tail is read later
    f.write_text("".join(json.dumps(rec(i, "a period sentence " + "x" * 200)) + "\n" for i in range(2000)))
    list(iter_records([f], "main1909"))                          # scanned clean and marked
    it = iter_records([f], "main1909")
    next(it)
    with open(f, "r+b") as g:                                   # rewrite the last record in place
        data = g.read()
        k = data.rfind(b"a period")
        g.seek(k)
        g.write(b"by email")
    with pytest.raises(LeakageError, match="changed while it was read"):
        list(it)
