import json
from pathlib import Path

import numpy as np
import pytest

from mtmodel.corpus import LeakageError, check_canonical_abc, check_path, chunk_abc, iter_records, split_abc_header, stable_split
from mtmodel.prepare import prepare
from mtmodel.tokenizer import MODE_TOKENS, MusicTokenizer, save_tokenizer, train_tokenizer

TOY = Path(__file__).parents[1] / "fixtures" / "toy_corpus.jsonl"


def write_jsonl(path, recs):
    path.write_text("".join(json.dumps(r) + "\n" for r in recs))
    return path


@pytest.fixture(scope="module")
def tok():
    texts = [r.get("abc") or r["text"] for r in iter_records([TOY], "main1909")]
    return MusicTokenizer(train_tokenizer(texts, 400))


def test_toy_corpus_passes_guards():
    recs = list(iter_records([TOY], "main1909"))
    assert sum("abc" in r for r in recs) >= 8 and sum("text" in r for r in recs) >= 3


def test_refuses_reference_file(tmp_path):
    p = write_jsonl(tmp_path / "reference_post1911.jsonl", [{"id": "x", "abc": "X:1\n", "year": 1920}])
    with pytest.raises(LeakageError):
        check_path(p)
    with pytest.raises(LeakageError):
        list(iter_records([p], "main1909"))
    for name in ("Reference_Post1911.jsonl", "reference-post1911.jsonl"):
        q = write_jsonl(tmp_path / name, [])
        with pytest.raises(LeakageError):
            check_path(q)
    link = tmp_path / "train.jsonl"
    link.symlink_to(p)
    with pytest.raises(LeakageError):
        check_path(link)


@pytest.mark.parametrize("rec", [
    {"id": "late", "abc": "X:1\n", "year": 1912, "experiments": ["main1909"]},
    {"id": "unmarked", "abc": "X:1\n", "year": 1880, "experiments": ["calib1890"]},
    {"id": "undated", "abc": "X:1\n", "year": None, "experiments": ["main1909"]},
    {"id": "late-text", "text": "words", "year": 1911, "experiments": ["main1909"]},
    {"id": "undated-text", "text": "words", "experiments": ["main1909"]},
    {"id": "text-no-experiments", "text": "words", "year": 1880},
    {"id": "late-arrangement", "abc": "X:1\n", "year": 1930, "first_pub_year": 1900, "experiments": ["main1909"]},
    {"id": "string-year", "abc": "X:1\n", "year": "1850", "experiments": ["main1909"]},
    {"id": "zero-year", "abc": "X:1\n", "year": 0, "experiments": ["main1909"]},
    {"id": "float-year", "abc": "X:1\n", "year": 1850.0, "experiments": ["main1909"]},
    {"id": "text-other-arm", "text": "words", "year": 1880, "experiments": ["calib1890"]},
])
def test_guards_reject(tmp_path, rec):
    p = write_jsonl(tmp_path / "train.jsonl", [rec])
    with pytest.raises(LeakageError):
        list(iter_records([p], "main1909"))


def test_composed_before_published_after_is_allowed(tmp_path):
    p = write_jsonl(tmp_path / "t.jsonl", [{"id": "a", "abc": "X:1\n", "year": 1905, "first_pub_year": 1915,
                                            "experiments": ["main1909"]}])
    assert len(list(iter_records([p], "main1909"))) == 1


def test_nan_year_rejected(tmp_path):
    p = tmp_path / "t.jsonl"
    p.write_text('{"id": "n", "abc": "X:1\\n", "year": NaN, "experiments": ["main1909"]}\n')
    with pytest.raises(LeakageError):
        list(iter_records([p], "main1909"))


def test_calib_cutoff(tmp_path):
    p = write_jsonl(tmp_path / "t.jsonl", [{"id": "a", "abc": "X:1\n", "year": 1899,
                                            "experiments": ["main1909", "calib1890"]}])
    assert len(list(iter_records([p], "main1909"))) == 1
    with pytest.raises(LeakageError):
        list(iter_records([p], "calib1890"))


def test_roundtrip_and_byte_fallback(tok):
    for s in ["X:1\nM:6/8\nK:Bb\n[V:1] B,2 d f>ed | [V:2] z6 |\n", "Ünïcødé ♭♯ 音楽 — never seen\ttab  two"]:
        assert tok.decode(tok.encode(s)) == s


def test_special_tokens_are_single_ids_and_not_matched_in_text(tok):
    assert len(set(tok.mode_ids.values())) == len(MODE_TOKENS)
    ids = tok.encode("<abc> <text> <eos>")
    assert not (set(ids) & tok.special_ids)
    doc = tok.encode_doc("abc", "X:1\n")
    assert doc[0] == tok.mode_ids["abc"] and doc[-1] == tok.eos_id
    assert tok.decode(doc) == "X:1\n"


def test_tokenizer_learns_merges(tok):
    s = "[V:1] G A B c |\n"
    assert len(tok.encode(s)) < len(s.encode()) / 2


def test_chunk_abc_repeats_header():
    abc = "X:1\nM:4/4\nL:1/4\nK:C\nV:1\n" + "".join(f"[V:1] C D E F{i} |\n" for i in range(40))
    header, bars = split_abc_header(abc)
    assert header[-1] == "V:1" and len(bars) == 40
    chunks = chunk_abc(abc, len, 120)
    assert len(chunks) > 1
    for c in chunks:
        assert c.startswith("X:1\nM:4/4\nL:1/4\nK:C\nV:1\n[V:1]") and len(c) <= 120
    assert sum(c.count("[V:1] C D") for c in chunks) == 40


def test_stable_split_is_deterministic():
    a = [stable_split(f"id{i}", 0.1) for i in range(1000)]
    assert a == [stable_split(f"id{i}", 0.1) for i in range(1000)]
    assert 50 < a.count("val") < 150


def test_prepare_writes_streams(tmp_path, tok):
    tok_path = tmp_path / "tok.json"
    save_tokenizer(tok.tok, tok_path, "main1909")
    meta = prepare([str(TOY)], [], "main1909", str(tok_path), 64, str(tmp_path / "data"), val_frac=0.3)
    abc = meta["streams"]["abc"]
    tr = np.fromfile(tmp_path / "data" / abc["train"]["files"][0], dtype=np.uint16)
    assert abc["train"]["files"] == ["train_abc.bin"] and abc["train"]["tokens"][0] == tr.size > 0
    assert abc["val"]["tokens"][0] > 0 and "music_prose" in meta["streams"]
    assert abc["train"]["chunks"][0] > abc["train"]["records"]  # long tunes were split at bar lines
    assert tr[0] == tok.mode_ids["abc"] and (tr == tok.eos_id).sum() == abc["train"]["chunks"][0]
    loaded = json.loads((tmp_path / "data" / "meta.json").read_text())
    assert loaded["tokenizer"]["vocab_size"] == tok.vocab_size and loaded["tokenizer"]["eos_id"] == tok.eos_id


def test_prepare_augment_epochs(tmp_path, tok):
    tok_path = tmp_path / "tok.json"
    save_tokenizer(tok.tok, tok_path, "main1909")
    meta = prepare([str(TOY)], [], "main1909", str(tok_path), 512, str(tmp_path / "d"), val_frac=0.3,
                   augment_epochs=4)
    abc = meta["streams"]["abc"]
    assert abc["train"]["files"] == [f"train_abc_e{k}.bin" for k in range(4)]
    assert abc["val"]["files"] == ["val_abc.bin"] and meta["augment"]["transpose_failed"] == 0
    assert sum(abc["train"]["shifts"].values()) == 4 * abc["train"]["records"]
    arrays = [np.fromfile(tmp_path / "d" / f, dtype=np.uint16) for f in abc["train"]["files"]]
    assert len({a.tobytes() for a in arrays}) == 4  # each epoch has its own keys
    assert all((a == tok.eos_id).sum() == abc["train"]["records"] for a in arrays)
    text = meta["streams"]["music_prose"]["train"]
    assert text["files"] == ["train_music_prose.bin"]


def test_prepare_does_not_match_special_tokens_in_batch_encoding(tmp_path, tok):
    tok_path = tmp_path / "tok.json"
    save_tokenizer(tok.tok, tok_path, "main1909")
    src = write_jsonl(tmp_path / "t.jsonl", [{"id": "a", "text": "a <abc> b <eos> c", "year": 1880,
                                              "kind": "music_prose", "experiments": ["main1909"]}] * 3)
    meta = prepare([str(src)], [str(src)], "main1909", str(tok_path), 64, str(tmp_path / "d"))
    arr = np.fromfile(tmp_path / "d" / meta["streams"]["music_prose"]["train"]["files"][0], dtype=np.uint16)
    assert (arr == tok.mode_ids["abc"]).sum() == 0 and (arr == tok.eos_id).sum() == 3


def test_mix_keep_prob():
    from mtmodel.tokenizer import mix_keep_prob
    k = mix_keep_prob({"abc": 100, "text": 1000}, {"abc": 0.5, "text": 0.5})
    assert k == {"abc": 1.0, "text": 0.1}
    k = mix_keep_prob({"abc": 100, "text": 1000}, {"abc": 0.25, "text": 0.75})
    assert k["abc"] == 1.0 and abs(k["text"] - 0.3) < 1e-9
    assert mix_keep_prob({"abc": 100, "text": 50}, {"abc": 0.5, "text": 0.5}) == {"abc": 0.5, "text": 1.0}


def test_tokenizer_cli_mix(tmp_path):
    from mtmodel.tokenizer import main as tok_main
    out = tmp_path / "tok.json"
    tok_main(["--input", str(TOY), "--experiment", "main1909", "--vocab-size", "300", "--mix", "abc=0.5,text=0.5",
              "--out", str(out)])
    meta = json.loads(out.with_suffix(".meta.json").read_text())
    used = meta["sample"]["chars_used"]
    assert meta["sample"]["keep_prob"]["text"] == 1.0  # text is the scarcer mode in the toy corpus
    assert used["text"] == meta["sample"]["chars_available"]["text"] and 0 < used["abc"]


@pytest.mark.parametrize("bad", [
    "X:1\nT:A title\nK:C\n[V:1]C D|\n",
    "X:1\nK:C\nw: some words\n[V:1]C D|\n",
    "X:1\nK:C\n[V:1]\"G7\" G B d|\n",
    "X:1\nK:C\n[V:1]!trill!C D|\n",
    "X:1\nK:C\n[V:1]C D| % editor note\n",
    "X:1\nK:C\n[V:1]C D [r:remark]|\n",
    "X:1\nK:C\nR:reel\n[V:1]C D|\n",
    "X:1\nK:C\n[V:1]C hello D|\n",
])
def test_non_canonical_abc_rejected(tmp_path, bad):
    with pytest.raises(LeakageError):
        check_canonical_abc(bad, "t")
    p = write_jsonl(tmp_path / "t.jsonl", [{"id": "a", "abc": bad, "year": 1880, "experiments": ["main1909"]}])
    with pytest.raises(LeakageError):
        list(iter_records([p], "main1909"))


def test_canonical_abc_accepted():
    check_canonical_abc("X:1\nM:6/8\nL:1/8\nQ:1/4=90\nK:Bb clef=bass\nV:1 clef=treble\nV:2 clef=bass\n"
                        "[V:1]|:(3B c d [Bdf]2- [Bdf]2 z2 E>F|[V:2]|:B,,8|\n[V:1][M:3/4][K:F]_e =e e2:|[V:2]x6|]\n", "t")


def test_prepare_refuses_wrong_or_unknown_tokenizer(tmp_path, tok):
    p = tmp_path / "tok.json"
    save_tokenizer(tok.tok, p, "main1909")
    with pytest.raises(LeakageError):  # a main1909 vocabulary must never build calib1890 data
        prepare([str(TOY)], [], "calib1890", str(p), 64, str(tmp_path / "d"))
    bare = tmp_path / "bare.json"
    tok.tok.save(str(bare))
    with pytest.raises(LeakageError):
        prepare([str(TOY)], [], "main1909", str(bare), 64, str(tmp_path / "d"))


def test_tokenizer_excludes_hash_val(tmp_path):
    from mtmodel.corpus import stable_split
    from mtmodel.tokenizer import sample_texts
    counts = {"records": {}, "chars_used": {}}
    kept = list(sample_texts([str(TOY)], "main1909", None, counts, exclude_val_frac=0.3))
    ids = [json.loads(x)["id"] for x in open(TOY)]
    assert len(kept) == sum(stable_split(i, 0.3) == "train" for i in ids) < len(ids)


def test_prepare_caps_text_streams(tmp_path, tok):
    import random
    rng = random.Random(0)
    words = ["the", "scale", "tone", "voice", "march", "measure", "harmony", "minor", "major", "chord"]
    recs = [{"id": f"g{i}", "text": " ".join(rng.choice(words) for _ in range(60)), "year": 1880, "kind": "general",
             "experiments": ["main1909"]} for i in range(3000)]
    recs += [json.loads(x) for x in open(TOY) if '"abc"' in x]
    src = write_jsonl(tmp_path / "train.jsonl", recs)
    p = tmp_path / "tok.json"
    save_tokenizer(tok.tok, p, "main1909")
    full = prepare([str(src)], [str(TOY)], "main1909", str(p), 64, str(tmp_path / "full"), val_cap=0)
    total = full["streams"]["general"]["train"]["tokens"][0]
    cap = total // 3
    a = prepare([str(src)], [str(TOY)], "main1909", str(p), 64, str(tmp_path / "a"), caps={"general": cap},
                chunk_records=97)
    b = prepare([str(src)], [str(TOY)], "main1909", str(p), 64, str(tmp_path / "b"), caps={"general": cap},
                chunk_records=1000)
    g = a["streams"]["general"]["train"]
    assert 0.8 * cap <= g["tokens"][0] <= cap and 0 < g["keep_prob"] < 0.5 and g["records_dropped"] > 0
    tight = prepare([str(src)], [str(TOY)], "main1909", str(p), 64, str(tmp_path / "t"), caps={"general": 5000},
                    chunk_records=500)
    assert 4000 < tight["streams"]["general"]["train"]["tokens"][0] <= 5000  # hard stop is exact
    assert (tmp_path / "a" / "train_general.bin").read_bytes() == (tmp_path / "b" / "train_general.bin").read_bytes()
    assert a["streams"]["abc"]["train"]["tokens"] == full["streams"]["abc"]["train"]["tokens"]  # scores never capped
    assert a["streams"]["abc"]["train"]["cap"] is None


def test_inputs_checked_against_build_manifest(tmp_path, tok):
    import hashlib
    from mtmodel.corpus import input_record
    build = tmp_path / "v9"
    (build / "calib1890").mkdir(parents=True)
    train = build / "train.jsonl"
    train.write_bytes(TOY.read_bytes())
    sub = build / "calib1890" / "train.jsonl"
    sub.write_bytes(TOY.read_bytes())
    files = {k: {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
             for k, p in {"train.jsonl": train, "calib1890/train.jsonl": sub}.items()}
    (build / "manifest.json").write_text(json.dumps({"version": "v9", "git_head": "abc", "files": files}))
    r = input_record(sub)
    assert r["manifest_key"] == "calib1890/train.jsonl" and r["manifest_version"] == "v9"
    tp = tmp_path / "tok" / "tokenizer.json"
    save_tokenizer(tok.tok, tp, "main1909", inputs=[input_record(train)])
    meta = prepare([str(train)], [], "main1909", str(tp), 64, str(tmp_path / "out"))
    assert meta["inputs"]["train"][0]["sha256"] == files["train.jsonl"]["sha256"]
    assert meta["inputs"]["train"][0]["manifest_version"] == "v9"
    # a file changed after the build was verified is refused
    train.write_bytes(TOY.read_bytes() + b"\n")
    with pytest.raises(LeakageError, match="differ"):
        prepare([str(train)], [], "main1909", str(tp), 64, str(tmp_path / "out2"))
    # unlisted files are recorded without a manifest, unless one is required
    other = tmp_path / "loose.jsonl"
    other.write_bytes(TOY.read_bytes())
    assert "manifest" not in input_record(other)
    with pytest.raises(LeakageError):
        input_record(other, require_manifest=True)


def test_tokenizer_sample_windows_long_prose(tmp_path):
    from mtmodel.tokenizer import record_window, sample_texts
    body = " ".join(f"w{i}" for i in range(50_000))
    w = record_window("x", body, 1000)
    assert len(w) <= 1000 and w in body and record_window("x", body, 1000) == w
    assert record_window("x", "short", 1000) == "short"
    recs = [{"id": "t1", "year": 1850, "experiments": ["main1909"], "kind": "general", "text": body},
            *[json.loads(l) for l in TOY.read_text().splitlines() if '"abc"' in l]]
    f = write_jsonl(tmp_path / "train.jsonl", recs)
    got = list(sample_texts([str(f)], "main1909", None, {"records": {}, "chars_used": {}}, max_record_chars=1000))
    assert max(len(g) for g in got if g.startswith("w") or " w1" in g) <= 1000
    abc_bodies = [r["abc"] for r in recs[1:]]
    assert all(b in got for b in abc_bodies)  # scores are never windowed


def test_tokenizer_sample_keeps_long_records_by_length(tmp_path):
    """Long (windowed) and short prose sources with equal corpus shares get about equal sample shares."""
    from mtmodel.tokenizer import sample_texts
    toy_abc = [json.loads(l) for l in TOY.read_text().splitlines() if '"abc"' in l]
    recs, n = [], 0
    while n < 200_000:  # scores: 200k chars, so text keep = 0.2 of 1M text chars
        r = dict(toy_abc[len(recs) % len(toy_abc)], id=f"abc{len(recs)}")
        recs.append(r)
        n += len(r["abc"])
    word = "lorem ipsum dolor sit amet "
    long_ = [{"id": f"L{i}", "year": 1850, "experiments": ["main1909"], "kind": "general",
              "text": (word * 200)[:5000]} for i in range(100)]
    short = [{"id": f"S{i}", "year": 1850, "experiments": ["main1909"], "kind": "general",
              "text": (word * 10)[:200]} for i in range(2500)]
    f = write_jsonl(tmp_path / "train.jsonl", recs + long_ + short)
    got = list(sample_texts([str(f)], "main1909", {"abc": 0.5, "text": 0.5}, {"records": {}, "chars_used": {}},
                            max_record_chars=1000))
    long_chars = sum(len(g) for g in got if len(g) > 200 and g.startswith(("lorem", "ipsum", "dolor", "sit", "amet")))
    short_chars = sum(len(g) for g in got if len(g) == 200)
    assert 0.35 < long_chars / (long_chars + short_chars) < 0.65, (long_chars, short_chars)


def test_prepare_scores_only_skips_prose(tmp_path, tok):
    p = tmp_path / "tok.json"
    save_tokenizer(tok.tok, p, "main1909")
    meta = prepare([str(TOY)], [], "main1909", str(p), 64, str(tmp_path / "d"), val_frac=0.3, scores_only=True)
    assert set(meta["streams"]) == {"abc"}
    n_prose = sum("abc" not in json.loads(l) for l in TOY.read_text().splitlines() if l.strip())
    assert n_prose > 0 and sum(meta["skipped_text_records"].values()) == n_prose


def test_refuses_pg19_placeholder_markup(tmp_path):
    rec = {"id": "t", "year": 1900, "experiments": ["main1909"], "kind": "general", "text": "love rum and hate <DW65>s."}
    f = write_jsonl(tmp_path / "text_train.jsonl", [rec])
    with pytest.raises(LeakageError, match="(?s)modern-token canary.*DW65"):
        list(iter_records([f], "main1909"))


def test_empty_body_records_are_counted_not_yielded(tmp_path, tok):
    # v1.4: 31 hmd pages came out with "text": "" after line deletion; they hold no tokens and must not crash a build
    base = {"year": 1855, "experiments": ["main1909"], "kind": "general"}
    recs = [{**base, "id": "a", "text": "The concert was given in the Town Hall."}, {**base, "id": "e1", "text": ""},
            {**base, "id": "b", "text": "A new quadrille by Mr. Coote."}, {**base, "id": "e2", "text": ""}]
    f = write_jsonl(tmp_path / "text_train.jsonl", recs)
    empty: dict = {}
    for _ in range(2):  # repeated passes give the same count
        assert [r["id"] for r in iter_records([f], "main1909", empty)] == ["a", "b"]
    assert empty == {str(f): 2}
    p = tmp_path / "tok.json"
    save_tokenizer(tok.tok, p, "main1909")
    meta = prepare([str(TOY), str(f)], [], "main1909", str(p), 64, str(tmp_path / "d"), val_frac=0.3)
    assert meta["empty_records"] == {str(TOY): 0, str(f): 2}
    # a record with neither body key is still an error, and so is an undated empty record
    f2 = write_jsonl(tmp_path / "bad.jsonl", [{**base, "id": "x"}])
    with pytest.raises(ValueError, match="neither"):
        for r in iter_records([f2], "main1909"):
            from mtmodel.corpus import record_mode_and_body
            record_mode_and_body(r)
    f3 = write_jsonl(tmp_path / "bad2.jsonl", [{"id": "y", "experiments": ["main1909"], "text": ""}])
    with pytest.raises(LeakageError, match="no year"):
        list(iter_records([f3], "main1909"))


def test_calib1890_never_reads_shared_build_files(tmp_path):
    # v1.4.1: 92 records left calib1890/ only; the shared files still list "calib1890" on them
    rec = {"id": "loc:1", "year": 1880, "experiments": ["main1909", "calib1890"], "kind": "general",
           "text": "A concert in the Town Hall."}
    build = tmp_path / "data" / "build" / "v9"
    (build / "calib1890").mkdir(parents=True)
    shared = write_jsonl(build / "text_train.jsonl", [rec])
    own = write_jsonl(build / "calib1890" / "text_train.jsonl", [rec])
    with pytest.raises(LeakageError, match="data/build/<version>/calib1890/"):
        list(iter_records([shared], "calib1890"))  # every record lists calib1890, still refused
    assert len(list(iter_records([own], "calib1890"))) == 1
    assert len(list(iter_records([shared], "main1909"))) == 1
    link = tmp_path / "elsewhere.jsonl"  # a symlink to a shared file is refused through its target
    link.symlink_to(shared)
    with pytest.raises(LeakageError):
        list(iter_records([link], "calib1890"))
    deeper = build / "calib1890" / "x"  # nested under the subset is not the subset either
    deeper.mkdir()
    with pytest.raises(LeakageError):
        list(iter_records([write_jsonl(deeper / "text_train.jsonl", [rec])], "calib1890"))
    assert len(list(iter_records([write_jsonl(tmp_path / "toy.jsonl", [rec])], "calib1890"))) == 1  # not a data build
    from mtmodel.tokenizer import main as tok_main
    with pytest.raises(LeakageError):
        tok_main(["--input", str(shared), "--experiment", "calib1890", "--vocab-size", "300", "--out", str(tmp_path / "t.json")])


def test_build_data_sh_refuses_calib1890_without_subset(tmp_path):
    import subprocess
    build = tmp_path / "data" / "build" / "v9"
    build.mkdir(parents=True)
    (build / "manifest.json").write_text('{"files": {}}')
    (build / "train.jsonl").write_text("")
    script = Path(__file__).parents[1] / "scripts" / "build_data.sh"
    r = subprocess.run(["bash", str(script), str(build), "calib1890"], capture_output=True, text=True,
                       env={"PATH": "/usr/bin:/bin", "MT_SCOPED": "1", "HOME": str(tmp_path)})
    assert r.returncode == 1 and "no calib1890/ subset" in r.stderr, r.stderr


def test_build_data_sh_fulltext_refuses_a_changed_tokenizer(tmp_path):
    """fulltext reuses the capped build's frozen tokenizer; a tokenizer.json whose sha256 differs from that build's
    meta.json stops the script before the canary or prepare run."""
    import json
    import subprocess
    build = tmp_path / "data" / "build" / "v9"
    build.mkdir(parents=True)
    (build / "train.jsonl").write_text("")
    src = tmp_path / "runs" / "v9-main1909"
    (src / "tok").mkdir(parents=True)
    (src / "tok" / "tokenizer.json").write_text('{"changed": true}')
    (src / "tok" / "tokenizer.meta.json").write_text("{}")
    (src / "meta.json").write_text(json.dumps({"tokenizer": {"sha256": "0" * 64}}))
    script = Path(__file__).parents[1] / "scripts" / "build_data.sh"
    env = {"PATH": "/usr/bin:/bin", "MT_SCOPED": "1", "HOME": str(tmp_path), "OUT_ROOT": str(tmp_path / "runs")}
    r = subprocess.run(["bash", str(script), str(build), "main1909", "fulltext"], capture_output=True, text=True, env=env)
    assert r.returncode == 1 and "tokenizer sha256" in r.stderr, r.stderr
    assert not (tmp_path / "runs" / "v9-main1909-fulltext").exists()
    r = subprocess.run(["bash", str(script), str(build), "main1909", "bogus"], capture_output=True, text=True, env=env)
    assert r.returncode == 2
