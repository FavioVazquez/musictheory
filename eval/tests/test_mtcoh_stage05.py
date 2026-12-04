"""mtcoh.stage05: the adapter from mtcoh outputs to the model lane's stage 0.5 choice inputs."""

import hashlib
import json
import os
import subprocess
import sys

import pytest

from mtcoh import stage05

GOOD = "X:1\n%v3h voices=1 bars=b1 metre=4/4\nM:4/4\nL:1/4\nK:C\n" + "C D E F|G A B c|c B A G|F E D C|\n" * 2
BAD = "X:1\nM:4/4\nL:1/4\nK:C\nC D E|F G A B c d|C|\n"  # bars of the wrong length


def _loaded(mod):
    code = f"import sys, {mod}; print('\\n'.join(sorted(sys.modules)))"
    return subprocess.run([sys.executable, "-c", code], check=True, capture_output=True, text=True).stdout.split()


def test_adapter_is_detector_free_and_never_loads_mtgate():
    loaded = _loaded("mtcoh.stage05")
    assert not [m for m in loaded if m.startswith(("mtgate", "mteval.features", "mteval.copying", "mteval.theory",
                                                   "mteval.report", "mteval.extract", "mtjudge", "expc.targets",
                                                   "expc.analysis"))]


VAL = "ee" * 32
TRAIN_SEED = 1337


def _train_run(tmp_path, name="v3-run-a", starts="work", note_q=0.5, block=8192, stripped=False, seed=TRAIN_SEED):
    tr = tmp_path / "runs" / name
    (tr / "ckpt").mkdir(parents=True)
    (tr / "ckpt" / "best.pt").write_bytes(b"weights:" + name.encode())
    ck = hashlib.sha256((tr / "ckpt" / "best.pt").read_bytes()).hexdigest()
    (tmp_path / "tokenizer.json").write_text("{}")
    tok = hashlib.sha256(b"{}").hexdigest()
    meta = {"tokenizer": {"sha256": tok}, "v3h": {"stripped": {"train": 3147, "val": 83}} if stripped else None}
    (tr / "config.json").write_text(json.dumps({"config": {"block_size": block, "starts": starts, "note_q": note_q,
                                                           "seed": seed}, "data_meta": meta}))
    (tr / "val_bpb.json").write_text(json.dumps({"bpb": 1.234, "checkpoint_sha256": ck, "val_sha256": VAL}))
    (tmp_path / "manifest.json").write_text(json.dumps({"files": {"c1750/val.jsonl": {"sha256": VAL}}}))
    return tr, ck


def _gen_run(tmp_path, name, ck, n=500, seed=TRAIN_SEED, rows=None):
    from mteval.baselines import write_run

    texts, metas = [], []
    for i in range(n):
        m = {"n_prompt_tokens": 3, "n_new_tokens": 80, "stopped_at_eos": True}
        if rows and i in rows:
            texts.append(rows[i][0])
            m = rows[i][1]
        else:
            texts.append(GOOD)
        metas.append(dict(m, checkpoint_sha256=ck, seed=seed * 1_000_000 + i))
    d = tmp_path / "gen" / name
    write_run(str(d), "A0", texts, 0, None, metas)
    return str(d)


def _rec(tmp_path, d, tr, **kw):
    return stage05.run_record(d, str(tr), str(tmp_path / "manifest.json"), str(tmp_path / "tokenizer.json"), **kw)


def test_run_record_cell_from_config_and_provenance(tmp_path):
    tr, ck = _train_run(tmp_path, starts="note", note_q=0.5, block=2048, stripped=True)
    rows = {1: (BAD, {"n_prompt_tokens": 3, "n_new_tokens": 2045, "stopped_at_eos": False}),
            2: ("%unseen v2-prereg-0.6 x\n" + GOOD, {"n_prompt_tokens": 3, "n_new_tokens": 50, "stopped_at_eos": True}),
            3: (GOOD, {"n_prompt_tokens": 3, "n_new_tokens": 80, "stopped_at_eos": True, "n_piece_tokens": 79})}
    d = _gen_run(tmp_path, tr.name, ck, rows=rows)
    rec = _rec(tmp_path, d, tr)
    assert (rec["context"], rec["starts"], rec["note_q"], rec["headers"]) == (2048, "note", 0.5, False)
    assert rec["name"] == tr.name and rec["bpb"] == 1.234 and len(rec["samples"]) == 500
    s = rec["samples"]
    assert [x["tokens"] for x in s[:4]] == [81, 2047, 51, 79] and [x["cap_hit"] for x in s[:2]] == [False, True]
    assert s[3]["tokens_source"] == "n_piece_tokens" and s[0]["seed"] == TRAIN_SEED * 1_000_000
    assert s[0]["coherent"] == {"R": True, "N": True} and s[1]["coherent"]["R"] is False
    pv = rec["provenance"]
    assert pv["checkpoint_sha256"] == ck and pv["run_dir"] == tr.name
    assert pv["config_sha256"] == hashlib.sha256((tr / "config.json").read_bytes()).hexdigest()
    assert pv["adapter_sha256"] == hashlib.sha256(open(stage05.__file__, "rb").read()).hexdigest()
    tr2, ck2 = _train_run(tmp_path, name="v3-run-b", starts="work", block=8192)
    rec2 = _rec(tmp_path, _gen_run(tmp_path, tr2.name, ck2), tr2)
    assert (rec2["context"], rec2["starts"], rec2["note_q"], rec2["headers"]) == (8192, "work", None, True)


def test_run_record_refusals(tmp_path):
    tr, ck = _train_run(tmp_path)
    d = _gen_run(tmp_path, tr.name, ck)
    _rec(tmp_path, d, tr)
    with pytest.raises(SystemExit, match="differ in name"):
        _rec(tmp_path, _gen_run(tmp_path, "other-name", ck), tr)
    with pytest.raises(SystemExit, match="exactly 500"):
        _rec(tmp_path, _gen_run(tmp_path / "short", tr.name, ck, n=499), tr)
    with pytest.raises(SystemExit, match="exactly 500"):
        _rec(tmp_path, _gen_run(tmp_path / "seed", tr.name, ck, seed=7), tr)
    with pytest.raises(SystemExit, match="best.pt"):
        _rec(tmp_path, _gen_run(tmp_path / "ck", tr.name, "cd" * 32), tr)
    good = json.loads((tr / "val_bpb.json").read_text())
    for bad in (dict(good, checkpoint_sha256="cd" * 32), {k: v for k, v in good.items() if k != "checkpoint_sha256"},
                dict(good, val_sha256="ff" * 32), {k: v for k, v in good.items() if k != "val_sha256"}):
        (tr / "val_bpb.json").write_text(json.dumps(bad))
        with pytest.raises(SystemExit):
            _rec(tmp_path, d, tr)
    (tr / "val_bpb.json").write_text(json.dumps(good))
    (tmp_path / "tokenizer.json").write_text('{"other": 1}')
    with pytest.raises(SystemExit, match="tokenizer"):
        _rec(tmp_path, d, tr)
    tr3, ck3 = _train_run(tmp_path, name="v3-run-q", starts="note", note_q=0.6)
    with pytest.raises(SystemExit, match="note_q"):
        _rec(tmp_path, _gen_run(tmp_path, tr3.name, ck3), tr3)


def test_reference_checks_the_manifest_and_needs_every_token_count(tmp_path):
    b = tmp_path / "build"
    (b / "c1750").mkdir(parents=True)
    tr = [{"id": "t1", "abc": GOOD, "notes": 32}, {"id": "t2", "abc": BAD, "notes": 13}]
    va = [{"id": "v1", "abc": GOOD, "notes": 32}, {"id": "v2", "abc": BAD, "notes": 13}]
    files = {}
    for name, rows in (("train", tr), ("val", va)):
        p = b / "c1750" / f"{name}.jsonl"
        p.write_text("".join(json.dumps(r) + "\n" for r in rows))
        files[f"c1750/{name}.jsonl"] = {"sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    (b / "manifest.json").write_text(json.dumps({"files": files}))
    (tmp_path / "tok.json").write_text("{}")
    tok_sha = hashlib.sha256(b"{}").hexdigest()
    tk = {"tokenizer_sha256": tok_sha, "train_sha256": files["c1750/train.jsonl"]["sha256"],
          "counts": {"t1": 100, "t2": 40}}
    (tmp_path / "tokens.json").write_text(json.dumps(tk))
    counts = stage05.load_tokens(str(tmp_path / "tokens.json"), str(b), str(tmp_path / "tok.json"))
    for bad in (dict(tk, tokenizer_sha256="00" * 32), dict(tk, train_sha256="00" * 32), {"t1": 100}):
        (tmp_path / "bad.json").write_text(json.dumps(bad))
        with pytest.raises(SystemExit):
            stage05.load_tokens(str(tmp_path / "bad.json"), str(b), str(tmp_path / "tok.json"))
    ref = stage05.reference(str(b), counts, str(tmp_path / "tokens.json"), str(tmp_path / "tok.json"))
    assert ref["n"]["c_train_voices_0"] == 0
    pv = ref["provenance"]
    assert set(pv["splits"]) == {"c1750/val.jsonl", "c1750/train.jsonl"} and len(pv["tokens_sha256"]) == 64
    assert pv["build_manifest_sha256"] == hashlib.sha256((b / "manifest.json").read_bytes()).hexdigest()
    assert ref["c_val_coherent"]["R"] == 0.5 and ref["c_train"] == [
        {"id": "t1", "tokens": 100, "notes": 32, "voices": 1}, {"id": "t2", "tokens": 40, "notes": 13, "voices": 1}]
    with pytest.raises(SystemExit, match="token count"):
        stage05.reference(str(b), {"t1": 100})
    (b / "c1750" / "val.jsonl").write_text("")
    with pytest.raises(SystemExit, match="manifest"):
        stage05.reference(str(b), {"t1": 100, "t2": 40})


def test_outputs_feed_the_model_lanes_gate(tmp_path):
    """Schema compatibility with mtmodel.stage05 on its branch (skipped when the branch is not here)."""
    repo = stage05._REPO
    r = subprocess.run(["git", "-C", str(repo), "show", "claude/model-v3:model/src/mtmodel/stage05.py"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        pytest.skip("claude/model-v3 not in this repository")
    mod = tmp_path / "model_stage05.py"
    mod.write_text(r.stdout)
    import importlib.util

    spec = importlib.util.spec_from_file_location("model_stage05", mod)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    tr, ck = _train_run(tmp_path, name="v3-gate-run", block=2048)
    run = _rec(tmp_path, _gen_run(tmp_path, tr.name, ck), tr)
    ref = {"c_val_coherent": {"R": 0.9, "N": 0.9}, "c_train": [{"tokens": 81, "notes": 32, "voices": 1}]}
    out = m.gate(run, ref)
    assert out["pass"] is True and out["samples"] == 500, json.dumps(out)


def test_voices_counted_over_the_length_cap(monkeypatch):
    import mtcoh.coherence as coh

    monkeypatch.setattr(coh, "MAX_PIECE_QUARTERS", 4)  # GOOD is 32 quarters long: over this cap
    f = stage05.flags(GOOD, stage05.populations())
    assert f["voices"] == 1 and f["coherent"] == {"R": False, "N": False}


def test_cell_uses_the_data_meta_file_and_checks_its_hash(tmp_path):
    tr, ck = _train_run(tmp_path, name="v3-run-m")
    data = tmp_path / "data"
    data.mkdir()
    meta = {"tokenizer": {"sha256": hashlib.sha256(b"{}").hexdigest()}, "v3h": {"stripped": {"train": 1, "val": 1}}}
    (data / "meta.json").write_text(json.dumps(meta))
    cj = json.loads((tr / "config.json").read_text())
    cj["config"]["data"] = str(data)
    cj["data_meta_sha256"] = hashlib.sha256((data / "meta.json").read_bytes()).hexdigest()
    (tr / "config.json").write_text(json.dumps(cj))
    assert stage05.cell_from_config(tr)["headers"] is False  # the file's v3h wins over the embedded copy
    (data / "meta.json").write_text(json.dumps(dict(meta, v3h=None)))
    with pytest.raises(SystemExit, match="data meta"):
        stage05.cell_from_config(tr)


# ------------------------------------------------------------------------------------------------ Amendment A7 item 8

A7H = "X:1\nM:4/4\nL:1/4\n"


def test_a7_order_maps_1_first_then_first_appearance():
    """[V:3] before [V:1]: piece.py creates "1" first, so "1" -> 1 and "3" -> 2."""
    from mteval.piece import parse_abc

    t = A7H + "V:1\nV:3\nK:C\n[V:3] C D E F|\n[V:1] G A B c|\n[V:3] c B A G|\n[V:1] F E D C|\n"
    assert stage05.voice_names(t) == ["1", "3"]
    p = parse_abc(t)
    assert [e.midis[0] for e in p.voices[1]][:1] == [67] and [e.midis[0] for e in p.voices[2]][:1] == [60]
    assert stage05.declared_voice_count(t) == {"voices_a7": 2, "undeclared_voices": 0, "attacked_notes": 16,
                                               "undeclared_attacked_notes": 0}
    only3 = A7H + "V:3\nK:C\n[V:3] C D E F|\n[V:1] G A B c|\n"  # "1" undeclared, though it is id 1
    assert stage05.declared_voice_count(only3)["voices_a7"] == 1
    assert stage05.declared_voice_count(only3)["undeclared_voices"] == 1


def test_a7_literal_token():
    """Header V:1clef=bass declares '1clef=bass', not '1': the inline [V:1] voice is undeclared."""
    t = A7H + "V:1clef=bass\nK:C\n[V:1] C D E F|\n"
    assert stage05.header_declared(t) == {"1clef=bass"}
    assert stage05.declared_voice_count(t) == {"voices_a7": 0, "undeclared_voices": 1, "attacked_notes": 4,
                                               "undeclared_attacked_notes": 4}
    assert stage05.header_declared(A7H + "V:1 clef=bass\nK:C\n") == {"1"}  # first whitespace token
    assert stage05.header_declared(A7H + "V: 2\nK:C\n") == {"2"}


def test_a7_undeclared_stray_voice_and_defaults():
    from mtcoh.coherence import voice_count
    from mteval.piece import parse_abc

    stray = A7H + "V:1\nV:2\nK:C\n[V:1] C D E F|\n[V:2] E, F, G, A,|\n[V:1] G A B c|\n[V:9] c4|\n[V:2] B, C D E|\n"
    d = stage05.declared_voice_count(stray)
    assert voice_count(parse_abc(stray)) == 3 and d["voices_a7"] == 2 and d["undeclared_voices"] == 1
    assert d["undeclared_attacked_notes"] == 1 and d["attacked_notes"] == 17
    nov = A7H + "K:C\nC D E F|\n[V:2] G A B c|\n"  # no V: line: declares {1}; the inline [V:2] is undeclared
    assert stage05.header_declared(nov) == {"1"}
    assert stage05.declared_voice_count(nov)["voices_a7"] == 1
    body_v = A7H + "V:1\nK:C\n[V:1] C D E F|\nV:2\n[V:2] G A B c|\n"  # a body V: line declares nothing
    assert stage05.header_declared(body_v) == {"1"} and stage05.declared_voice_count(body_v)["voices_a7"] == 1
    v3h = "X:1\n%v3h voices=2 bars=b1 metre=4/4\nM:4/4\nL:1/4\nK:C\nC D E F|\n[V:2] G A B c|\n"  # %v3h names none
    assert stage05.header_declared(v3h) == {"1"} and stage05.declared_voice_count(v3h)["voices_a7"] == 1
    after_k = A7H + "K:C\nV:1\nV:2\n[V:1] C D E F|\n[V:2] G A B c|\n"  # V: after K:, before music: header
    assert stage05.header_declared(after_k) == {"1", "2"} and stage05.declared_voice_count(after_k)["voices_a7"] == 2
    assert stage05.declared_voice_count("%unseen\n" + after_k)["voices_a7"] == 2  # the unseen mark is stripped
    assert stage05.declared_voice_count(None) == {"voices_a7": 0, "undeclared_voices": 0, "attacked_notes": 0,
                                                  "undeclared_attacked_notes": 0}
    r = stage05.a7_run_fields([d, stage05.declared_voice_count(after_k)])
    assert r["undeclared_voice_rate"] == 0.5 and r["undeclared_note_share"] == 1 / 25
    assert r["a7_commit"] == "bdd0dabf44cbca86f4b2713796b7fe97bfb137df"
    assert stage05.a7_run_fields([])["undeclared_voice_rate"] is None


def test_a7_run_mode_only_on_the_fresh_seed_range(tmp_path):
    tr, ck = _train_run(tmp_path)
    old = _gen_run(tmp_path, tr.name, ck)  # a committed-style pool (1337e6 + i): refused under --a7
    with pytest.raises(SystemExit, match="1342000000-1342000499"):
        _rec(tmp_path, old, tr, a7=True)
    rec_old = _rec(tmp_path, old, tr)
    assert "voices_a7" not in rec_old["samples"][0] and "undeclared_voice_rate" not in rec_old
    tmp2 = tmp_path / "fresh"
    tmp2.mkdir()
    tr2, ck2 = _train_run(tmp2)
    fresh = _gen_run(tmp2, tr2.name, ck2, seed=1342)  # 1342e6 + i = A7's fresh seeds
    with pytest.raises(SystemExit, match="train_seed x 1e6"):
        _rec(tmp2, fresh, tr2)
    rec = _rec(tmp2, fresh, tr2, a7=True)
    s0 = rec["samples"][0]
    assert s0["voices_a7"] == s0["voices"] == 1 and s0["undeclared_voices"] == 0
    assert rec["undeclared_voice_rate"] == 0.0 and rec["undeclared_note_share"] == 0.0
    assert rec["attacked_notes"] == 500 * 32 and rec["undeclared_voice_samples"] == 0
    assert {k for k in s0} == {k for k in rec_old["samples"][0]} | {"voices_a7", "undeclared_voices",
                                                                     "attacked_notes", "undeclared_attacked_notes"}


def test_a7_seed_constants_equal_the_twin():
    from mteval.piece import parse_abc  # noqa: F401  (import check only)

    repo = stage05._REPO
    r = subprocess.run(["git", "-C", str(repo), "show", f"{stage05.A7_COMMIT}:docs/v3/amendments.json"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        pytest.skip("A7's commit is not in this repository")
    blob = r.stdout
    assert '"gate_seed_base": 1342000000' in blob and '"gate_seed_count": 500' in blob
    assert stage05.A7_SEED_BASE == 1342000000 and stage05.A7_SEED_COUNT == 500


def test_a7_leaves_voice_count_piece_header_writer_and_the_voice_bound_byte_identical():
    """A7 item 8: untouched, pinned at main 783fb0c."""
    repo = stage05._REPO
    want = {"eval/src/mtcoh/coherence.py": "3c0fa28cc3e517c3b5c0da95fa5d35be9641ea39b15ab7504d82a036af228ee3",
            "eval/src/mteval/piece.py": "390465d7ac83a8cb1fd894770f5ab1d0f4d7256352d7e7519fa6f309a99ff0d8",
            "data/src/mtdata/v3header.py": "cee9174700b0d277f34bed0143b1344b6f8a4c441ad6162458877d70bed4e2db",
            # 12.2's voice bound: the mechanism filter and mtselect's bound rule
            "eval/src/mtcoh/mecha_filter.py": "a0e35954d9ce758efba49e5668747c6aa033467fca6ec908beef2e1e383c4cc2",
            "eval/src/mtselect/select.py": "0c15fba43192f42bbeccbacdc8555d8302d253a8d8cb9058f6df7115c10d0c22"}
    for rel, h in want.items():
        assert hashlib.sha256((repo / rel).read_bytes()).hexdigest() == h, rel


C1750V3_TRAIN_SHA256 = "d6ff609b2aa8a81b783f33ae39bdb679aa7db40c2042fd3b378b83977999fa65"


def test_a7_c_train_every_voice_declared_and_count_equals_voice_count():
    """A7 item 2's c_train check, reproduced: on all 3,147 records the inline ids are a subset of the header's V: ids,
    every voice with an attacked note is declared, and the declared count equals voice_count."""
    from mtcoh.coherence import voice_count
    from mteval.piece import parse_abc

    b = os.environ.get("MTCOH_C1750V3_BUILD")
    if not b:
        pytest.skip("set MTCOH_C1750V3_BUILD to a copy of data/build/c1750v3")
    p = os.path.join(b, "c1750", "train.jsonl")
    assert hashlib.sha256(open(p, "rb").read()).hexdigest() == C1750V3_TRAIN_SHA256
    rows = [json.loads(ln) for ln in open(p, encoding="utf-8") if ln.strip()]
    assert len(rows) == 3147
    subset = all_declared = equal = 0
    for r in rows:
        text = r["abc"]
        decl = stage05.header_declared(text)
        inline = set(stage05.voice_names(text)[1:]) | ({"1"} if "[V:" not in text else set())
        subset += inline <= decl
        d = stage05.declared_voice_count(text)
        all_declared += d["undeclared_voices"] == 0
        equal += d["voices_a7"] == voice_count(parse_abc(text))
    assert (subset, all_declared, equal) == (3147, 3147, 3147)


def test_a7_2x2_committed_pools_use_the_pinned_counter(tmp_path, monkeypatch):
    from mtcoh import stage05_2x2 as X

    assert X.PIN_ADAPTER_SHA256 == stage05.adapter_sha256()  # the 2x2 runs the pinned adapter, unedited
    assert len(X.COMMITTED_POOLS) == 12 and len(set(X.COMMITTED_POOLS)) == 12
    r = subprocess.run(["git", "-C", str(stage05._REPO), "cat-file", "-e", X.PICK_COMMIT], capture_output=True)
    if r.returncode != 0:
        pytest.skip("the A7 pick commit is not in this repository")
    X.check_order()
    tr, ck = _train_run(tmp_path, name="v3s05-2k-work-n")
    stray = A7H + "V:1\nK:C\n[V:1] C D E F|G A B c|c B A G|F E D C|\n[V:7] C4|\n"
    d = _gen_run(tmp_path, tr.name, ck, rows={0: (stray, {"n_prompt_tokens": 3, "n_new_tokens": 80,
                                                           "stopped_at_eos": True})})
    rec = X.committed_run(d, str(tr), str(tmp_path / "manifest.json"), str(tmp_path / "tokenizer.json"))
    base = _rec(tmp_path, d, tr)
    assert [{k: s[k] for k in base["samples"][0]} for s in rec["samples"]] == base["samples"]  # committed fields as-is
    assert rec["samples"][0]["voices"] == 2 and rec["samples"][0]["voices_a7"] == 1
    assert rec["undeclared_voice_samples"] == 1 and rec["undeclared_voice_rate"] == 1 / 500
    assert rec["a7_2x2"]["report_only"] and rec["a7_2x2"]["counter_adapter_sha256"] == X.PIN_ADAPTER_SHA256
    (tmp_path / "o").mkdir()
    other, ck2 = _train_run(tmp_path / "o", name="v3s05-9k-x")
    d2 = _gen_run(tmp_path / "o", other.name, ck2)
    with pytest.raises(SystemExit, match="not one of the 12"):
        X.committed_run(d2, str(other), str(tmp_path / "o" / "manifest.json"), str(tmp_path / "o" / "tokenizer.json"))
    monkeypatch.setattr(X, "PIN_ADAPTER_SHA256", "0" * 64)
    with pytest.raises(SystemExit, match="pinned adapter"):
        X.check_order()


def test_a7_2x2_module_is_detector_free():
    loaded = _loaded("mtcoh.stage05_2x2")
    assert not [m for m in loaded if m.startswith(("mtgate", "mteval.features", "mteval.copying", "mteval.theory",
                                                   "mtjudge", "expc.targets", "expc.analysis"))]
