"""v3 corpus guards before amendment A1 (docs/v3/F1.md section 4; director 2026-12-03): M14 the c1750 port, M1 the
%v3h header line, M16 the eval_only content-hash refusal. M15 (the availability rule) is tested in
test_corpus_tokenizer.py. Toy records only; nothing here reads a real data build."""

import hashlib
import importlib
import json
from pathlib import Path

import pytest

from mtmodel import modern_canary
from mtmodel.corpus import (ABC_HEADER_FIELDS, CUTOFFS, OWN_SUBSET, STRICT_SOURCE, V3H_GRAMMAR, V3H_LINE, LeakageError,
                            check_canonical_abc, check_experiment_source, chunk_abc, content_hash, held_out_files, held_out_hashes,
                            held_out_record,
                            iter_records, split_abc_header, v3h_line)
from mtmodel.transpose import SHIFTS, transpose_abc

MODEL = Path(__file__).resolve().parents[1]
CASES = json.loads((MODEL / "fixtures" / "content_hash_cases.json").read_text())
HALVES = MODEL.parent / "eval" / "src" / "mteval" / "halves.py"

HEAD = "%v3h voices=2 bars=b3 metre=3/4"
HEADED = f"X:1\n{HEAD}\nM:3/4\nL:1/8\nK:G\nGAB cde|d2B2 G2|ABc dBG|\n"


def write_jsonl(path: Path, recs: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in recs))
    return path


def rec(rid: str, abc: str, year: int = 1700, exps=("c1750", "calib1890", "main1909")) -> dict:
    return {"id": rid, "abc": abc, "year": year, "experiments": list(exps)}


# ---------------------------------------------------------------------------------------------- M14: c1750 port
def test_c1750_cutoff_subset_and_strict_source_as_the_vendored_copy():
    assert CUTOFFS["c1750"] == 1750 and "c1750" in OWN_SUBSET and STRICT_SOURCE == ("c1750",)


def test_c1750_dates_use_the_latest_known_date(tmp_path):
    good = write_jsonl(tmp_path / "data/build/v9/c1750/train.jsonl",
                       [rec("a", "X:1\nK:C\nCDE|", 1750), {**rec("b", "X:1\nK:C\nCDE|", 1740), "first_pub_year": 1750}])
    assert len(list(iter_records([good], "c1750"))) == 2
    for i, extra in enumerate(({"year": 1751}, {"year": 1740, "first_pub_year": 1760}, {"year": None, "first_pub_year": 1751})):
        bad = write_jsonl(tmp_path / f"data/build/v9/c1750/train{i}.jsonl", [{**rec("c", "X:1\nK:C\nCDE|"), **extra}])
        with pytest.raises(LeakageError, match="after the c1750 cutoff 1750"):
            list(iter_records([bad], "c1750"))


def test_c1750_reads_only_its_own_subset_inside_a_data_build(tmp_path):
    shared = write_jsonl(tmp_path / "data/build/v9/train.jsonl", [rec("a", "X:1\nK:C\nCDE|")])
    with pytest.raises(LeakageError, match="data/build/<version>/c1750/"):
        list(iter_records([shared], "c1750"))
    loose = write_jsonl(tmp_path / "elsewhere/c1750/train.jsonl", [rec("a", "X:1\nK:C\nCDE|")])
    with pytest.raises(LeakageError, match="a copy elsewhere would skip the freeze gate"):
        check_experiment_source(loose, "c1750")
    check_experiment_source(loose, "main1909")      # the other experiments keep their old rule outside data/build
    check_experiment_source(loose, "calib1890")


def test_c1750_is_an_experiment_of_the_clis(tmp_path, capsys):
    f = write_jsonl(tmp_path / "data/build/v9/c1750/train.jsonl", [rec("a", "X:1\nK:C\nCDE|")])
    with pytest.raises(SystemExit) as e:
        modern_canary.main([str(f), "--workers", "1", "--experiment", "c1750"])
    assert e.value.code == 0
    for mod in ("tokenizer", "prepare"):
        src = (MODEL / "src" / "mtmodel" / f"{mod}.py").read_text()
        assert '"--experiment", choices=["main1909", "calib1890", "c1750"]' in src, mod
    assert "main1909|calib1890|c1750)" in (MODEL / "scripts" / "build_data.sh").read_text()


# ------------------------------------------------------------------------------------------- M1: the %v3h header
@pytest.mark.parametrize("line", ["%v3h voices=1 bars=b1 metre=4/4", "%v3h voices=5+ bars=b5 metre=none",
                                  "%v3h voices=4 bars=b2 metre=12/8", "%v3h voices=3 bars=b4 metre=2/2"])
def test_the_exact_grammar_passes_at_line_2(line):
    abc = f"X:1\n{line}\nM:4/4\nL:1/8\nK:C\nCDEF|"
    check_canonical_abc(abc, "t")
    assert split_abc_header(abc)[0][:2] == ["X:1", line]


@pytest.mark.parametrize("abc,why", [
    (f"X:1\n{HEAD}\n{HEAD}\nK:G\nGAB|", "a second header line"),
    (f"X:1\nM:3/4\n{HEAD}\nK:G\nGAB|", "header after another field"),
    (f"X:1\nK:G\nGAB|\n{HEAD}\nGAB|", "header in the body"),
    (f"{HEAD}\nX:1\nK:G\nGAB|", "header before X:"),
    (f"X:1\n{HEAD} key=G\nK:G\nGAB|", "extra key"),
    ("X:1\n%v3h voices=2 bars=b3 metre=3/4 genre=rag\nK:G\nGAB|", "a tag"),
    ("X:1\n%v3h voices=6 bars=b3 metre=3/4\nK:G\nGAB|", "voices out of range"),
    ("X:1\n%v3h voices=2 bars=b6 metre=3/4\nK:G\nGAB|", "bars out of range"),
    ("X:1\n%v3h voices=2 bars=b3 metre=C\nK:G\nGAB|", "metre not normalised"),
    ("X:1\n%v3h voices=2 bars=b3\nK:G\nGAB|", "missing key"),
    ("X:1\n%v3h  voices=2 bars=b3 metre=3/4\nK:G\nGAB|", "extra space"),
    ("X:1\n%v3h voices=2 bars=b3 metre=3/4 \nK:G\nGAB|", "trailing space"),
    ("X:1\n%%MIDI program 1\nK:G\nGAB|", "a %% line"),
    ("X:1\n%unseen v2-prereg-0.6 run\nK:G\nGAB|", "%unseen"),
    ("%unseen v2-prereg-0.6 run\nX:1\nK:G\nGAB|", "%unseen first"),
    ("X:1\n% composed by someone\nK:G\nGAB|", "a plain comment"),
    ("X:1\nT:Maple Leaf\nK:G\nGAB|", "a title"),
])
def test_refused_header_lines(abc, why):
    with pytest.raises(LeakageError):
        check_canonical_abc(abc, why)


def test_percent_is_never_a_header_field_and_the_writer_helper_matches_the_guard():
    assert not any(f.startswith("%") for f in ABC_HEADER_FIELDS)
    assert V3H_LINE.pattern == V3H_GRAMMAR
    assert v3h_line("5+", "b1", "none") == "%v3h voices=5+ bars=b1 metre=none"
    for bad in (("6", "b1", "none"), ("2", "b0", "none"), ("2", "b1", "C"), ("2", "b1", "3/4 rag")):
        with pytest.raises(ValueError):
            v3h_line(*bad)


def test_chunks_repeat_the_header_line():
    abc = f"X:1\n{HEAD}\nM:3/4\nL:1/8\nK:G\n" + "".join(f"GAB cde|\n" for _ in range(40))
    chunks = chunk_abc(abc, len, 120)
    assert len(chunks) > 3
    for c in chunks:
        assert c.split("\n")[:5] == ["X:1", HEAD, "M:3/4", "L:1/8", "K:G"]
        check_canonical_abc(c, "chunk")


def test_header_line_is_byte_identical_in_every_transposition():
    for s in SHIFTS:
        t = transpose_abc(HEADED, s)
        assert t.split("\n")[1] == HEAD, s
        check_canonical_abc(t, f"shift {s}")
    with pytest.raises(Exception):   # anywhere else it is still a comment, which transposition refuses
        transpose_abc(f"X:1\nK:G\nGAB|\n{HEAD}\n", 2)


def test_headed_records_load(tmp_path):
    f = write_jsonl(tmp_path / "data/build/v9/c1750/train.jsonl", [rec("a", HEADED)])
    (r,) = list(iter_records([f], "c1750"))
    assert r["abc"] == HEADED


# ------------------------------------------------------------------------------- M16: eval_only content hashes
def test_content_hash_matches_the_frozen_eval_function_on_shared_fixtures():
    for c in CASES["cases"]:
        assert content_hash(c["abc"]) == c["content_hash"], c["name"]
    # the fixture file was written by eval's content_hash at the frozen halves.py (v3 FREEZE-F1)
    assert CASES["halves_sha256"] == "002e4d438237e4d28ae24a2440e9500581cffe32dba57843ff8cd0f5d0b9a0e4"


@pytest.mark.skipif(not HALVES.exists(), reason="eval/src/mteval/halves.py is not in this checkout")
def test_content_hash_cross_check_against_eval_live():
    import sys
    sys.path.insert(0, str(HALVES.parents[1]))
    before = set(sys.modules)
    try:
        halves = importlib.import_module("mteval.halves")   # test only: the model package never imports eval code
    finally:
        sys.path.remove(str(HALVES.parents[1]))
        for m in set(sys.modules) - before:
            if m == "mteval" or m.startswith("mteval."):
                del sys.modules[m]
    if hashlib.sha256(HALVES.read_bytes()).hexdigest() != CASES["halves_sha256"]:
        pytest.fail("eval's halves.py changed since the fixtures were written: re-check content_hash and the fixtures")
    for c in CASES["cases"]:
        assert halves.content_hash(c["abc"]) == content_hash(c["abc"]), c["name"]


def _build_with_reference(tmp_path, ref_abc: str) -> Path:
    b = tmp_path / "data" / "build" / "v9"
    write_jsonl(b / "eval_only" / "reference_post1911.jsonl",
                [{"id": "ref-1", "abc": ref_abc, "year": 1915, "experiments": ["eval"]}])
    return b


def test_a_renamed_copy_of_an_eval_only_record_is_refused(tmp_path):
    ref = "X:1\nM:4/4\nL:1/8\nK:C\nCDEF GABc|c2B2 A2G2|\n"
    b = _build_with_reference(tmp_path, ref)
    copy = "X:5\nM:4/4\nL:1/8\nQ:1/4=100\nK:C\nCDEF GABc|  \nc2B2 A2G2|\n".replace("|  \nc2", "|c2")   # new id and headers
    f = write_jsonl(b / "train.jsonl", [rec("some-other-name", copy, 1900)])
    with pytest.raises(LeakageError, match="content hash.*held-out"):
        list(iter_records([f], "main1909"))
    headed = write_jsonl(b / "c1750" / "train.jsonl", [rec("x", "X:1\n%v3h voices=1 bars=b1 metre=4/4\n" + ref[4:])])
    with pytest.raises(LeakageError, match="content hash"):         # the v3 header does not hide it either
        list(iter_records([headed], "c1750"))
    other = write_jsonl(b / "val.jsonl", [rec("y", ref.replace("A2G2", "A2G3"), 1900)])
    assert len(list(iter_records([other], "main1909"))) == 1
    assert held_out_hashes(b) == {content_hash(ref)}


def test_no_eval_only_set_outside_a_build_or_without_the_dir(tmp_path):
    ref = "X:1\nK:C\nCDEF|"
    f = write_jsonl(tmp_path / "loose" / "train.jsonl", [rec("a", ref, 1900)])
    assert len(list(iter_records([f], "main1909"))) == 1
    g = write_jsonl(tmp_path / "data/build/v8/train.jsonl", [rec("a", ref, 1900)])
    assert held_out_hashes(tmp_path / "data/build/v8") == frozenset()
    assert len(list(iter_records([g], "main1909"))) == 1


def test_tokenizer_metadata_pins_every_input_file_sha256(tmp_path):
    from mtmodel.tokenizer import main as tok_main
    b = tmp_path / "data" / "build" / "v9" / "c1750"
    f1 = write_jsonl(b / "train.jsonl", [rec(f"a{i}", f"X:1\n{HEAD}\nM:3/4\nK:G\nGAB cde|d{i % 7}B2|") for i in range(30)])
    out = tmp_path / "tok" / "tokenizer.json"
    tok_main(["--input", str(f1), "--experiment", "c1750", "--vocab-size", "300", "--out", str(out)])
    meta = json.loads(out.with_suffix(".meta.json").read_text())
    assert [i["sha256"] for i in meta["inputs"]] == [hashlib.sha256(f1.read_bytes()).hexdigest()]


@pytest.mark.parametrize("line", ["%v3h voices=2 bars=b3 metre=\u0663/\u0664", "%v3h voices=2 bars=b3 metre=\uff13/\uff14"])
def test_unicode_digits_never_pass_as_ascii_ones(line):
    """Leakage audit 2026-12-03 (1): Python's \\d matches any Unicode digit; the grammar and the canonical subset
    are ASCII only."""
    assert V3H_LINE.fullmatch(line) is None
    for abc in (f"X:1\n{line}\nK:G\nGAB|", "X:\u0661\nK:G\nGAB|", "X:1\nM:\u0663/4\nK:G\nGAB|", "X:1\nK:G\nG\u0662 AB|",
                "X:1\nV:\u00e9t\u00e9\nK:G\nGAB|"):
        with pytest.raises(LeakageError):
            check_canonical_abc(abc, "unicode")


def test_test_splits_are_held_out_too(tmp_path):
    """Leakage audit 2026-12-03 (3): a renamed copy of a test-split record (c_test, main1909 test) is refused."""
    held = "X:1\nK:C\nCDEF GABc|c2B2 A2G2|\n"
    b = tmp_path / "data" / "build" / "v9"
    write_jsonl(b / "c1750" / "test.jsonl", [rec("t1", held)])
    write_jsonl(b / "test.jsonl", [rec("t2", held.replace("G2|", "G3|"), 1900)])
    f = write_jsonl(b / "c1750" / "train.jsonl", [rec("renamed", held)])
    with pytest.raises(LeakageError, match="test split"):
        list(iter_records([f], "c1750"))
    g = write_jsonl(b / "train.jsonl", [rec("renamed2", "X:9\nM:4/4\n" + held.replace("G2|", "G3|")[4:], 1900)])
    with pytest.raises(LeakageError, match="content hash"):
        list(iter_records([g], "main1909"))
    assert len(held_out_hashes(b)) == 2


def test_a_symlink_out_of_a_build_keeps_that_builds_held_out_set(tmp_path):
    """Leakage audit 2026-12-03 (2): the build is taken from the given path and the resolved one."""
    ref = "X:1\nK:C\nCDEF GABc|c2B2 A2G2|\n"
    b = _build_with_reference(tmp_path, ref)
    outside = write_jsonl(tmp_path / "elsewhere" / "data.jsonl", [rec("copy", ref, 1900)])
    link = b / "train.jsonl"
    link.symlink_to(outside)
    with pytest.raises(LeakageError, match="content hash"):
        list(iter_records([link], "main1909"))


def test_held_out_set_is_data_driven_across_the_builds_a_build_can_see(tmp_path):
    """Director 2026-12-03: the refusal set takes every reference_post* file under any build's eval_only/ and every
    eval_only/ file of a reference-only build (v3refs), found on disk, not from a list; another training build's
    experiment-specific eval_only set (c1750's targets, which are main1909 works) is not included."""
    root = tmp_path / "data" / "build"
    ref = "X:1\nK:C\nCDEF GABc|c2B2 A2G2|\n"
    later = "X:1\nK:D\nDEFG ABcd|d2c2 B2A2|\n"
    target = "X:1\nK:G\nGABc defg|g2f2 e2d2|\n"
    train = write_jsonl(root / "v9" / "train.jsonl", [rec("a", "X:1\nK:F\nFGAB|", 1900)])
    write_jsonl(root / "v9" / "val.jsonl", [rec("b", "X:1\nK:F\nFGAc|", 1900)])
    write_jsonl(root / "c9" / "c1750" / "train.jsonl", [rec("c", "X:1\nK:F\nFGAd|")])
    write_jsonl(root / "c9" / "eval_only" / "target_1760_1800.jsonl", [rec("t", target, 1780)])
    write_jsonl(root / "v8" / "eval_only" / "reference_post1911.jsonl", [rec("r", ref, 1915)])
    assert held_out_hashes(root / "v9") == {content_hash(ref)}
    # a new reference-only build appears (the 1912-1935 enlargement): picked up from disk, whatever its file names
    write_jsonl(root / "v3refs" / "eval_only" / "jazz_family_1912_1935.jsonl", [rec("j", later, 1925)])
    assert held_out_hashes(root / "v9") == {content_hash(ref), content_hash(later)}
    for i, body in enumerate((ref, later)):
        f = write_jsonl(root / "v9" / f"text_train{i}.jsonl", [rec(f"copy{i}", "X:7\nM:4/4\n" + body[4:], 1900)])
        with pytest.raises(LeakageError, match="content hash"):
            list(iter_records([f], "main1909"))
    ok = write_jsonl(root / "v9" / "train_ok.jsonl", [rec("w", target, 1780)])   # c1750's target is a main1909 work
    assert len(list(iter_records([ok], "main1909"))) == 1
    got = {Path(r["path"]).name: (r["rule"], r["score_records"]) for r in held_out_record([train])}
    assert got == {"jazz_family_1912_1935.jsonl": ("all", 1), "reference_post1911.jsonl": ("all", 1),
                   "target_1760_1800.jsonl": ("late", 0)}       # checked; its 1780 work is no reference
    assert all(len(r["sha256"]) == 64 for r in held_out_record([train]))
    c_files = {f.name for f in held_out_files(root / "c9")}
    assert c_files == {"target_1760_1800.jsonl", "reference_post1911.jsonl", "jazz_family_1912_1935.jsonl"}


@pytest.mark.parametrize("abc", ["X:1\nV:soprano\nK:C\nCDE|", "X:1\nV:S1 clef=treble\nK:C\nCDE|", "X:1\nV:1\nK:C\n[V:alto]CDE|"])
def test_voice_ids_are_numbers_only(abc):
    """Audit note 6 (2026-12-03): V: names could carry words into the model; voice ids are digits only."""
    with pytest.raises(LeakageError):
        check_canonical_abc(abc, "voice name")


def test_numbered_voices_still_pass():
    check_canonical_abc("X:1\nV:1 clef=treble\nV:2 clef=bass\nK:C\n[V:1]CDE|\n[V:2]C,D,E,|", "voices")


def test_reference_layouts_from_the_audit_probe_are_all_held(tmp_path):
    """Leakage audit of 4bb20da (finding 1): references are caught whatever their layout in a sibling build."""
    root = tmp_path / "data" / "build"
    bodies = {k: f"X:1\nK:C\nC{k}DE FGAB|c2B2 A2G2|\n" for k in "ABCDE"}
    train = write_jsonl(root / "v9" / "train.jsonl", [rec("a", "X:1\nK:F\nFGAB|", 1900)])
    # a reference file with no eval_only/ in a reference-only build
    write_jsonl(root / "v3refs" / "reference_post1935.jsonl", [rec("r1", bodies["A"], 1930)])
    # a misnamed reference set inside another training build's eval_only/: only post-cutoff or undated records
    write_jsonl(root / "v2x" / "train.jsonl", [rec("t", "X:1\nK:G\nGABc|", 1900)])
    write_jsonl(root / "v2x" / "eval_only" / "jazz_refs_1912_1935.jsonl",
                [rec("r2", bodies["B"], 1925), {**rec("r3", bodies["C"]), "year": None, "first_pub_year": None},
                 rec("old", bodies["D"], 1780)])
    # a reference-only build that also keeps a dedup log whose name starts with "val"
    write_jsonl(root / "refs2" / "val_dedup_log.jsonl", [{"id": "log"}])
    write_jsonl(root / "refs2" / "eval_only" / "set.jsonl", [rec("r4", bodies["E"], 1920)])
    held = held_out_hashes(root / "v9")
    assert {content_hash(bodies[k]) for k in "ABCE"} <= held and content_hash(bodies["D"]) not in held
    rules = {Path(r["path"]).name: (r["rule"], r["score_records"]) for r in held_out_record([train])}
    assert rules["jazz_refs_1912_1935.jsonl"] == ("late", 2) and rules["reference_post1935.jsonl"] == ("all", 1)
    assert rules["set.jsonl"] == ("all", 1)


def test_a_misfiled_reference_in_the_build_being_read_is_refused(tmp_path):
    root = tmp_path / "data" / "build"
    f = write_jsonl(root / "v9" / "train.jsonl", [rec("a", "X:1\nK:F\nFGAB|", 1900)])
    write_jsonl(root / "v9" / "reference_post1911.jsonl", [rec("r", "X:1\nK:C\nCDEF|", 1915)])
    with pytest.raises(LeakageError, match="reference file outside eval_only"):
        list(iter_records([f], "main1909"))


def test_every_data_file_of_a_reference_only_build_is_held(tmp_path):
    """Re-audit note a (2026-12-03): a reference-only build's files are held wherever they sit and whatever their
    name, except its audit logs."""
    root = tmp_path / "data" / "build"
    train = write_jsonl(root / "v9" / "train.jsonl", [rec("a", "X:1\nK:F\nFGAB|", 1900)])
    body = "X:1\nK:C\nCDEF GABc|c2B2 A2G2|\n"
    write_jsonl(root / "v3refsB" / "refs.jsonl", [rec("r", body, 1925)])
    write_jsonl(root / "v3refsB" / "audit_logs" / "search_log.jsonl", [{"id": "log", "abc": "X:1\nK:C\nC|"}])
    assert content_hash(body) in held_out_hashes(root / "v9")
    assert content_hash("X:1\nK:C\nC|") not in held_out_hashes(root / "v9")
    assert {Path(r["path"]).name for r in held_out_record([train])} == {"refs.jsonl"}
