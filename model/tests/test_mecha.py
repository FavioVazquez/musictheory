"""v3 M10 skeleton (mtmodel.mecha): F2 values required and checked against the twin under docs/v3, the round plan,
ranking by H_k NLL or a seeded shuffle, and the checks on the eval lane's survivors file. No GPU."""

import json
from pathlib import Path

import pytest

from mtmodel import btune, mecha


@pytest.fixture(autouse=True)
def _scratch_repos_allowed(monkeypatch):
    """These tests use scratch repos (btune.check_repo is tested in test_btune)."""
    monkeypatch.setattr(btune, "check_repo", lambda repo: Path(repo))

F2 = {"pool_n": 10, "keep_n": 4, "dose": 0.3, "h_rate": 0.5, "rounds": 2, "g_finetune_tokens": 1000,
      "h_step_tokens": 32_768, "h0": "c0", "seeds": [0, 1], "pool_seed_base": 300_000_000, "pool_batch": 128,
      "arm_index": {"A0": 0, "M-a": 1, "M-B": 2, "L0": 3}, "l0_run": "v3-c1750"}
B = {"d_grid": [0.1, 0.3, 0.5], "h_grid": [0.25, 1.0], "rounds": 2, "header_source": "g0_train"}
TWIN = {"mechanism_a": dict(F2), "design_b": dict(B)}


def cfg(tmp_path, **over):
    c = {"name": "m-a", "experiment": "c1750", "prereg_dir": "docs/v3", "mode": "arm", "arm": "M-a", "ranker": "h_nll",
         "gen0_checkpoint": "g.pt", "c0_checkpoint": "c.pt", "train_jsonl": "t.jsonl", "val_jsonl": "v.jsonl",
         "out_root": str(tmp_path), "f2": dict(F2)}
    c.update(over)
    if c["mode"] == "B" and "arm" not in over:
        c.pop("arm")
    if c["mode"] == "B" and "window" not in over:
        c["window"] = 1
    return c


def test_every_f2_value_is_required_and_must_match_the_committed_twin(tmp_path):
    assert mecha.validate(cfg(tmp_path), TWIN)
    for k in ("dose", "rounds", "h0"):
        c = cfg(tmp_path)
        del c["f2"][k]
        with pytest.raises(ValueError, match="no defaults"):
            mecha.validate(c, TWIN)
    with pytest.raises(ValueError, match="committed twin's mechanism_a.dose is 0.3"):
        mecha.validate(cfg(tmp_path, f2={**F2, "dose": 0.5}), TWIN)
    with pytest.raises(ValueError, match="F2 not frozen yet"):
        mecha.validate(cfg(tmp_path), {"mechanism_a": {k: v for k, v in F2.items() if k != "h_rate"}})
    with pytest.raises(ValueError, match="no effective v3 twin"):
        mecha.validate(cfg(tmp_path), None)
    with pytest.raises(ValueError, match="ranker"):
        mecha.validate(cfg(tmp_path, ranker="best"), TWIN)
    with pytest.raises(ValueError, match="mode"):
        mecha.validate(cfg(tmp_path, mode="tune"), TWIN)


@pytest.mark.parametrize("pd", ["", "./docs/v3", "docs//v3", "docs/v3/", "docs/v3/.", "DOCS/v3", "/repo/docs/v3",
                                "docs/v2", "docs/expc", "x"])
def test_only_docs_v3_exactly_is_accepted_so_no_spelling_skips_the_twin_check(tmp_path, pd):   # audit H1
    with pytest.raises(ValueError, match="only under prereg_dir 'docs/v3'"):
        mecha.validate(cfg(tmp_path, prereg_dir=pd), TWIN)


def test_twin_paths_are_fixed_in_code_not_chosen_by_the_config(tmp_path):   # audit H2
    spoof = {k: "stage0_5.gate_samples" for k in F2}
    with pytest.raises(ValueError, match="twin_paths is not a mecha config key"):
        mecha.validate(cfg(tmp_path, twin_paths=spoof), TWIN)
    other = {"stage0_5": {"gate_samples": 500}, "design_b": dict(B)}   # F2 not frozen: nothing to point at
    with pytest.raises(ValueError, match="mechanism_a"):
        mecha.validate(cfg(tmp_path), other)
    with pytest.raises(ValueError, match="committed twin's mechanism_a.pool_batch"):   # a type change is a change
        mecha.validate(cfg(tmp_path, f2={**F2, "pool_batch": 128.0}), TWIN)


def test_b_mode_takes_dose_h_rate_rounds_from_the_b_grid(tmp_path):
    ok = cfg(tmp_path, mode="B", f2={**F2, "dose": 0.5, "h_rate": 1.0})
    assert mecha.validate(ok, TWIN)
    for bad in ({"dose": 0.2}, {"h_rate": 0.5}, {"rounds": 3}):
        with pytest.raises(ValueError, match="not a setting of the twin's design_b grid"):
            mecha.validate(cfg(tmp_path, mode="B", f2={**F2, "dose": 0.5, "h_rate": 1.0, **bad}), TWIN)
    with pytest.raises(ValueError, match="committed twin's mechanism_a.dose"):   # arm mode: the M-a default only
        mecha.validate(cfg(tmp_path, f2={**F2, "dose": 0.5}), TWIN)


def test_inputs_and_checkpoints_must_be_the_windows_or_the_pinned_builds(tmp_path):   # audits M2, R1-R3
    import hashlib

    from test_btune import F2 as BF2, _commit, _split, fake_ckpt

    def sha(p):
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    build, repo, bcfg, s = _split(tmp_path)
    (build / "c1750" / "val.jsonl").write_text('{"id": "v"}\n')
    m = json.loads((build / "manifest.json").read_text())
    m["files"]["c1750/val.jsonl"] = {"sha256": sha(build / "c1750" / "val.jsonl")}
    (build / "manifest.json").write_text(json.dumps(m))
    twin = {"data_builds": [{"name": "c1750v3", "manifest_sha256": sha(build / "manifest.json")}],
            "tokenizer": {"stage1_sha256": "t" * 64}, "design_b": dict(BF2), "mechanism_a": dict(F2)}
    with pytest.raises(ValueError):   # the manifest changed after the split: the split no longer verifies
        mecha.check_inputs(cfg(tmp_path, mode="B", build=str(build), btune_split=str(s), btune_config=str(bcfg),
                               btune_stamp="x", window=1, train_jsonl=str(s / "t1" / "g0_train.jsonl"),
                               val_jsonl=str(s / "t1" / "g0_val.jsonl"), gen0_checkpoint="x", c0_checkpoint="x"), twin,
                           repo)
    # a fresh split on the updated build (val.jsonl in the manifest)
    s2 = tmp_path / "s2"
    from mtmodel import btune
    lines, recs, pin = btune.load_c_train(build, twin)
    by_id = {r["id"]: x for r, x in zip(recs, lines)}
    old = json.loads((s / "splits.json").read_text())
    d, rows = btune.derive(recs, by_id, old["group_keys"], None, BF2["g0_val"])
    for rel, b in d["files"].items():
        (s2 / rel).parent.mkdir(parents=True, exist_ok=True)
        (s2 / rel).write_bytes(b)
    (s2 / "splits.json").write_text(json.dumps({**old, **pin, "transitions": rows, "mod_used": d["mod"]}))
    stamp = repo / "model" / "btune" / "s2.json"
    stamp.parent.mkdir(parents=True, exist_ok=True)
    btune.write_stamp(s2, bcfg, twin, build, repo, stamp)
    w = rows[1]
    g0 = fake_ckpt(tmp_path / "g0.pt", w["g0_train_sha256"], w["g0_val_sha256"])
    b = cfg(tmp_path, mode="B", build=str(build), btune_split=str(s2), btune_config=str(bcfg), window=1,
            btune_stamp=str(stamp),
            train_jsonl=str(s2 / "t1" / "g0_train.jsonl"), val_jsonl=str(s2 / "t1" / "g0_val.jsonl"),
            gen0_checkpoint=str(g0), c0_checkpoint=str(g0))
    with pytest.raises(ValueError, match="not committed on main"):   # stamped but not on main yet
        mecha.check_inputs(b, twin, repo)
    _commit(repo, stamp.relative_to(repo))
    got = mecha.check_inputs(b, twin, repo)
    assert got["h0_checkpoint_sha256"] == got["c0_checkpoint_sha256"]
    assert got["train_sha256"] == w["g0_train_sha256"] and got["val_sha256"] == w["g0_val_sha256"]
    with pytest.raises(ValueError, match="not window 1's"):
        mecha.check_inputs({**b, "val_jsonl": str(build / "c1750" / "val.jsonl")}, twin, repo)
    saw_all = fake_ckpt(tmp_path / "g0-all.pt", sha(build / "c1750" / "train.jsonl"), w["g0_val_sha256"])
    with pytest.raises(ValueError, match="gen0_checkpoint was not trained on"):
        mecha.check_inputs({**b, "gen0_checkpoint": str(saw_all)}, twin, repo)
    with pytest.raises(ValueError, match="needs 'window'"):
        mecha.check_inputs({k: v for k, v in b.items() if k != "window"}, twin, repo)
    # arm mode: the pinned build's c_train / c_val, and checkpoints trained on them
    ct, cv = build / "c1750" / "train.jsonl", build / "c1750" / "val.jsonl"
    a0 = fake_ckpt(tmp_path / "a0.pt", sha(ct), sha(cv))
    a = cfg(tmp_path, build=str(build), train_jsonl=str(ct), val_jsonl=str(cv), gen0_checkpoint=str(a0),
            c0_checkpoint=str(a0))
    assert mecha.check_inputs(a, twin, repo)["val_sha256"] == sha(cv)
    test = tmp_path / "test.jsonl"
    test.write_text('{"id": "t"}\n')
    with pytest.raises(ValueError, match="not the pinned build's"):   # c_test (or anything else) as val
        mecha.check_inputs({**a, "val_jsonl": str(test)}, twin, repo)
    with pytest.raises(ValueError, match="arm mode takes no"):
        mecha.check_inputs({**a, "btune_split": str(s2)}, twin, repo)
    with pytest.raises(ValueError, match="not a build the v3 protocol pins"):
        mecha.check_inputs(a, {**twin, "data_builds": []}, repo)
    # arm M-B: (dose, h_rate) from the B pick record committed on main (audit U6)
    pick = repo / "model" / "btune" / "b-pick.json"
    pick.parent.mkdir(parents=True, exist_ok=True)
    pick.write_text(json.dumps({"pick": {"d": 0.5, "h": 0.25, "mean_pd": 1.0}}))
    mb = {**a, "arm": "M-B", "f2": {**F2, "dose": 0.5, "h_rate": 0.25}, "b_pick": str(pick)}
    with pytest.raises(ValueError, match="not committed on main"):
        mecha.check_inputs(mb, twin, repo)
    _commit(repo, pick.relative_to(repo))
    assert mecha.check_inputs(mb, twin, repo)["val_sha256"] == sha(cv)
    with pytest.raises(ValueError, match="must be the B pick's"):
        mecha.check_inputs({**mb, "f2": {**F2, "dose": 0.3, "h_rate": 0.25}}, twin, repo)
    with pytest.raises(ValueError, match="needs 'b_pick'"):
        mecha.check_inputs({k: v for k, v in mb.items() if k != "b_pick"}, twin, repo)
    with pytest.raises(ValueError, match="only arm M-B takes b_pick"):
        mecha.check_inputs({**a, "b_pick": str(pick)}, twin, repo)


def test_h0_must_name_a_checked_starting_checkpoint(tmp_path):   # audit S2
    with pytest.raises(ValueError, match="h0 must name a checked starting checkpoint"):
        mecha.validate(cfg(tmp_path, f2={**F2, "h0": "late"}), {**TWIN, "mechanism_a": {**F2, "h0": "late"}})


def test_b_grid_membership_is_typed(tmp_path):   # audit R4
    with pytest.raises(ValueError, match="not a setting"):
        mecha.validate(cfg(tmp_path, mode="B", f2={**F2, "dose": 0.5, "h_rate": True}),
                       {**TWIN, "design_b": {**B, "h_grid": [0.25, 1.0]}})


def test_rank_by_surprise_or_seeded_shuffle():
    surv = ["a", "b", "c", "d", "e"]
    nll = {"a": 1.0, "b": 3.0, "c": 2.0, "d": 3.0, "e": 0.5}
    assert mecha.rank(surv, nll, 3, "h_nll", 0) == ["b", "d", "c"]
    s1 = mecha.rank(surv, nll, 3, "shuffle", 7)
    assert s1 == mecha.rank(surv, {}, 3, "shuffle", 7) and len(set(s1)) == 3 and s1 != mecha.rank(surv, {}, 3, "shuffle", 8)
    assert mecha.rank(surv[:2], nll, 4, "h_nll", 0) == ["b", "a"]
    with pytest.raises(ValueError, match="no H_k NLL"):
        mecha.rank(surv, {"a": 1.0}, 2, "h_nll", 0)


PINS = {"eval/src/mtcoh/mecha_filter.py": "c" * 64, "eval/src/mtcoh/selection.py": "5" * 64,
        "eval/src/mtcoh/mecha_filter_b.py": "b" * 64, "eval/src/mtcoh/mecha_filter_arm.py": "8" * 64,
        "eval/src/mtcoh/filter_guard.py": "f" * 64}
RR = {"arm": {"filter_entry": "mtcoh.mecha_filter_arm", "filter_entry_sha256": "8" * 64},
      "B": {"filter_entry": "mtcoh.mecha_filter_b", "filter_entry_sha256": "b" * 64}}
PROV = {"main_commit": "d" * 40, "filter_sha256": dict(PINS),
        "data_sha256": {"selection_record_sha256": "e" * 64, "selection_numbers_sha256": "7" * 64}}


def test_survivors_file_must_name_this_rounds_inputs_and_partition_the_pool(tmp_path):
    inputs = {"pool_manifest_sha256": "a" * 64, "c0_nll_sha256": "b" * 64}
    pool = ["p0", "p1", "p2", "p3"]
    f = tmp_path / "survivors.json"
    good = {"filter": "mtcoh.mecha_filter", "filter_sha256": "c" * 64, "eval_commit": "d" * 40, "inputs": inputs,
            "val_p90": 2.1, "thresholds": {"val_p90": 2.1}, "selection_record_sha256": "e" * 64,
            "selection_numbers_sha256": "7" * 64, "survivors": ["p0", "p2"], "rejected": {"floor": 1, "c0_nll": 1},
            "rejected_ids": {"floor": ["p1"], "c0_nll": ["p3"]}, "n_pool": 4}
    f.write_text(json.dumps(good))
    assert mecha.check_survivors(f, inputs, pool, "arm", PROV, RR["arm"])["survivors"] == ["p0", "p2"]
    for bad, msg in (({"inputs": {**inputs, "c0_nll_sha256": "e" * 64}}, "other inputs"),
                     ({"survivors": ["p2", "p0"]}, "pool order"), ({"survivors": ["zz"]}, "pool ids"),
                     ({"rejected_ids": {"floor": ["p1"]}}, "partition"),
                     ({"rejected": {"floor": 2, "c0_nll": 1}}, "counts"),
                     ({"rejected_ids": {"style": ["p1"], "c0_nll": ["p3"]}}, "reasons"), ({"n_pool": 5}, "n_pool"),
                     ({"filter_sha256": "9" * 64}, "pinned filter"), ({"filter": "mtcoh.other"}, "pinned filter"),
                     ({"mode": "B"}, "cannot stand in"), ({"eval_commit": "9" * 40}, "eval_commit"),   # audit F1
                     ({"selection_record_sha256": "9" * 64}, "selection record"),
                     ({"selection_numbers_sha256": "9" * 64}, "selection record")):
        f.write_text(json.dumps({**good, **bad}))
        with pytest.raises(ValueError, match=msg):
            mecha.check_survivors(f, inputs, pool, "arm", PROV, RR["arm"])
    f.write_text(json.dumps(good))
    with pytest.raises(ValueError, match="other inputs"):   # the index-only hash is not enough (eval lane, item 1)
        mecha.check_survivors(f, {"pool_index_sha256": "a" * 64, "c0_nll_sha256": "b" * 64}, pool, "arm", PROV, RR["arm"])
    with pytest.raises(ValueError, match="pinned filter"):   # an arm record cannot pass as B's
        mecha.check_survivors(f, inputs, pool, "B", PROV, RR["B"])
    for k in ("filter_sha256", "thresholds", "selection_record_sha256", "rejected_ids"):
        f.write_text(json.dumps({kk: v for kk, v in good.items() if kk != k}))
        with pytest.raises(ValueError, match=k):
            mecha.check_survivors(f, inputs, pool, "arm", PROV, RR["arm"])


def test_b_mode_survivors_must_be_mecha_filter_b_on_this_rounds_window(tmp_path):   # eval main 90018d1, audit M4
    inputs = {"pool_manifest_sha256": "a" * 64, "c0_nll_sha256": "1" * 64, "g0_train_sha256": "2" * 64,
              "g0_val_sha256": "3" * 64, "btune_splits_sha256": "4" * 64, "btune_stamp_sha256": "6" * 64, "window": 1}
    pool = ["p0", "p1"]
    bt = {"window": 1, "t": "1600-1649", "end_of_t": 1649, "splits_sha256": "4" * 64, "stamp_sha256": "6" * 64,
          "g0_train_sha256": "2" * 64, "g0_val_sha256": "3" * 64, "g0_train_n": 9, "g0_val_n": 1}
    good = {"filter": "mtcoh.mecha_filter_b", "filter_sha256": "b" * 64, "mode": "B", "base_filter": "mtcoh.mecha_filter",
            "base_filter_sha256": "c" * 64, "selection_sha256": "5" * 64, "eval_commit": "d" * 40, "inputs": inputs,
            "val_p90": 2.0, "thresholds": {"voice_bound": [1, 6], "val_p90": 2.0}, "selection_record_sha256": "e" * 64,
            "voice_bound_sha256": "2" * 64, "btune": bt, "survivors": ["p1"], "rejected": {"voices": 1},
            "rejected_ids": {"voices": ["p0"]}, "n_pool": 2}
    f = tmp_path / "survivors.json"
    f.write_text(json.dumps(good))
    assert mecha.check_survivors(f, inputs, pool, "B", PROV, RR["B"])["survivors"] == ["p1"]
    for bad, msg in (({"filter": "mtcoh.mecha_filter", "filter_sha256": "c" * 64}, "pinned filter"),
                     ({"filter_sha256": "c" * 64}, "pinned filter"),
                     ({"mode": "arm"}, "B-mode record"), ({"base_filter_sha256": "9" * 64}, "B-mode record"),
                     ({"selection_sha256": "9" * 64}, "B-mode record"),
                     ({"thresholds": {"val_p90": 2.0}}, "voice_bound"),
                     ({"thresholds": {"voice_bound": [1.0, 6]}}, "voice_bound"),
                     ({"btune": {**bt, "window": 2}}, "btune block"),
                     ({"btune": {**bt, "g0_val_sha256": "9" * 64}}, "btune block"),
                     ({"btune": {k: v for k, v in bt.items() if k != "stamp_sha256"}}, "btune block"),
                     ({"voice_bound_sha256": "9" * 64}, "btune block"),
                     ({"btune": {**bt, "t": "1550-1599"}}, "btune block"),            # audit F3
                     ({"btune": {**bt, "end_of_t": 1599}}, "btune block"),
                     ({"eval_commit": "9" * 40}, "eval_commit"),                      # audit F1
                     ({"selection_record_sha256": "9" * 64}, "selection record")):
        f.write_text(json.dumps({**good, **bad}))
        with pytest.raises(ValueError, match=msg):
            mecha.check_survivors(f, inputs, pool, "B", PROV, RR["B"])
    f.write_text(json.dumps(good))
    with pytest.raises(ValueError, match="other inputs"):   # another window's inputs
        mecha.check_survivors(f, {**inputs, "window": 0}, pool, "B", PROV, RR["B"])
    with pytest.raises(ValueError, match="pinned filter"):   # a B record cannot pass as the arm filter's
        mecha.check_survivors(f, inputs, pool, "arm", PROV, RR["arm"])


def test_the_round_record_must_name_the_entry_that_ran_with_its_pin(tmp_path):   # audit G1, director 2026-12-04
    inputs = {"pool_manifest_sha256": "a" * 64, "c0_nll_sha256": "b" * 64}
    good = {"filter": "mtcoh.mecha_filter", "filter_sha256": "c" * 64, "eval_commit": "d" * 40, "inputs": inputs,
            "val_p90": 2.1, "thresholds": {"val_p90": 2.1}, "selection_record_sha256": "e" * 64,
            "selection_numbers_sha256": "7" * 64, "survivors": ["p0"], "rejected": {}, "rejected_ids": {}, "n_pool": 1}
    f = tmp_path / "survivors.json"
    f.write_text(json.dumps(good))
    assert mecha.check_survivors(f, inputs, ["p0"], "arm", PROV, RR["arm"])
    for rr, msg in (({}, "lacks 'filter_entry'"), ({"filter_entry": "mtcoh.mecha_filter_arm"}, "filter_entry_sha256"),
                    ({"filter_entry_sha256": "8" * 64}, "lacks 'filter_entry'"), (None, "lacks"),
                    ({**RR["arm"], "filter_entry": "mtcoh.mecha_filter"}, "not 'mtcoh.mecha_filter_arm'"),   # unguarded
                    ({**RR["arm"], "filter_entry_sha256": "c" * 64}, "not the twin's pin"),   # mecha_filter.py's sha
                    ({**RR["arm"], "filter_entry_sha256": "9" * 64}, "not the twin's pin"), (RR["B"], "not 'mtcoh")):
        with pytest.raises(ValueError, match=msg):
            mecha.check_survivors(f, inputs, ["p0"], "arm", PROV, rr)
    with pytest.raises(ValueError, match="not the twin's pin"):
        mecha.check_survivors(f, inputs, ["p0"], "B", PROV, {**RR["B"], "filter_entry_sha256": "8" * 64})


def test_filter_entry_reads_the_running_file_at_run_time(tmp_path):
    import hashlib
    for mode, rel in (("arm", "eval/src/mtcoh/mecha_filter_arm.py"), ("B", "eval/src/mtcoh/mecha_filter_b.py")):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(f"# {mode}\n")
        got = mecha.filter_entry(mode, tmp_path)
        assert got == {"filter_entry": mecha.FILTER_MODULES[mode],
                       "filter_entry_sha256": hashlib.sha256((tmp_path / rel).read_bytes()).hexdigest()}
        assert mecha.filter_command({**cfg(tmp_path, mode=mode), "build": "B", "btune_split": "S",
                                     "btune_stamp": "T"}, tmp_path / "r", "py", _empty(tmp_path, mode),
                                    stamp=Path("T") if mode == "B" else None)[6] \
            == got["filter_entry"]                       # the record names the module the command runs
    with pytest.raises(ValueError, match="mode"):
        mecha.filter_entry("tune", tmp_path)


def _empty(tmp_path, tag):
    d = tmp_path / f"pyc-{tag}"
    d.mkdir()
    return d


def test_filter_command_per_mode_has_no_voice_bound_option(tmp_path):
    rd = tmp_path / "r0"
    pyc = tmp_path / "pyc"
    pyc.mkdir()
    arm = mecha.filter_command({**cfg(tmp_path), "build": "B"}, rd, "/code/eval/.venv/bin/python", pyc, workers=3)
    assert arm[:8] == ["/code/eval/.venv/bin/python", "-I", "-B", "-X", f"pycache_prefix={pyc.resolve()}", "-m",
                       "mtcoh.mecha_filter_arm", "filter"]   # the guarded arm entry (eval 33f5a80); no in-tree .pyc
    assert "--btune-split" not in arm
    assert arm[-4:] == ["--workers", "3", "--out", str(rd / "survivors.json")]
    b = mecha.filter_command({**cfg(tmp_path, mode="B"), "build": "B", "btune_split": "S", "btune_stamp": "RUNNER.json"}, rd,
                             "/code/eval/.venv/bin/python", pyc, stamp=Path("ST.json"))
    assert b[6] == "mtcoh.mecha_filter_b"
    assert b[b.index("--btune-split") + 1] == "S" and b[b.index("--window") + 1] == "1"
    assert b[b.index("--btune-stamp") + 1] == "ST.json" and b[b.index("--build-dir") + 1] == "B"
    assert not any("voice" in x for x in arm + b)
    (pyc / "stale.pyc").write_text("")
    with pytest.raises(ValueError, match="empty directory"):
        mecha.filter_command({**cfg(tmp_path), "build": "B"}, rd, "py", pyc)
    with pytest.raises(ValueError, match="empty directory"):
        mecha.filter_command({**cfg(tmp_path), "build": "B"}, rd, "py", tmp_path / "missing")


def test_filter_inputs_b_mode_names_the_window_split_stamp_and_slices(tmp_path):
    import hashlib
    h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()   # noqa: E731
    build = tmp_path / "build"
    (build / "c1750").mkdir(parents=True)
    (build / "c1750" / "train.jsonl").write_text('{"id": "a"}\n')
    (build / "manifest.json").write_text(json.dumps({"files": {"c1750/train.jsonl": h(build / "c1750" / "train.jsonl")}}))
    split = tmp_path / "split"
    (split / "t1").mkdir(parents=True)
    (split / "t1" / "g0_train.jsonl").write_text("tr\n")
    (split / "t1" / "g0_val.jsonl").write_text("va\n")
    rows = [{}, {"g0_train_sha256": h(split / "t1" / "g0_train.jsonl"), "g0_val_sha256": h(split / "t1" / "g0_val.jsonl")}]
    (split / "splits.json").write_text(json.dumps({"transitions": rows}))
    stamp = tmp_path / "stamp.json"
    stamp.write_text("{}")
    rd = tmp_path / "r0"
    rd.mkdir()
    (rd / "c0_nll.jsonl").write_text("c\n")
    (rd / "val_c0_nll.jsonl").write_text("v\n")
    c = {**cfg(tmp_path, mode="B", val_jsonl=str(split / "t1" / "g0_val.jsonl")), "build": str(build),
         "btune_split": str(split), "btune_stamp": str(stamp)}
    got = mecha.filter_inputs(c, rd, "a" * 64)
    assert got == {"pool_manifest_sha256": "a" * 64, "c0_nll_sha256": h(rd / "c0_nll.jsonl"),
                   "val_c0_nll_sha256": h(rd / "val_c0_nll.jsonl"), "build_manifest_sha256": h(build / "manifest.json"),
                   "c_train_sha256": h(build / "c1750" / "train.jsonl"), "g0_train_sha256": rows[1]["g0_train_sha256"],
                   "g0_val_sha256": rows[1]["g0_val_sha256"], "btune_splits_sha256": h(split / "splits.json"),
                   "btune_stamp_sha256": h(stamp), "window": 1}
    arm = mecha.filter_inputs({**cfg(tmp_path), "build": str(build)}, rd, "a" * 64)
    assert sorted(arm) == sorted(list(got)[:5])
    with pytest.raises(ValueError, match="val_jsonl is not window t's g0_val"):
        mecha.filter_inputs({**c, "val_jsonl": str(rd / "c0_nll.jsonl")}, rd, "a" * 64)
    (split / "t1" / "g0_val.jsonl").write_text("changed\n")
    with pytest.raises(ValueError, match="not the one splits.json names"):
        mecha.filter_inputs(c, rd, "a" * 64)


def test_b_mode_needs_the_twins_header_source_g0_train(tmp_path):   # audit L1
    BF2 = {**F2, "dose": 0.5, "h_rate": 1.0}
    c = cfg(tmp_path, mode="B", f2=BF2)
    assert mecha.validate(c, TWIN)
    for hs in ("c_train", None, ["g0_train"]):
        with pytest.raises(ValueError, match="header_source"):
            mecha.validate(cfg(tmp_path, mode="B", f2=BF2), {**TWIN, "design_b": {**B, "header_source": hs}})
    with pytest.raises(ValueError, match="header_source"):
        mecha.validate(cfg(tmp_path, mode="B", f2=BF2), {**TWIN, "design_b": {k: v for k, v in B.items() if k != "header_source"}})
    assert mecha.validate(cfg(tmp_path), {**TWIN, "design_b": {k: v for k, v in B.items() if k != "header_source"}})


def test_filter_sha256_is_no_longer_a_config_key(tmp_path):   # audit M4: the twin pins the filter
    with pytest.raises(ValueError, match="not a mecha config key"):
        mecha.validate({**cfg(tmp_path), "filter_sha256": "0" * 64}, TWIN)


def test_plan_lists_every_step_per_seed_and_round_and_resumes(tmp_path):
    c = cfg(tmp_path)
    steps = mecha.plan(c)
    assert len(steps) == 2 * (1 + 2 * 8)
    assert [s["step"] for s in steps[:9]] == ["val_c0_nll", "pool", "c0_nll", "h_nll", "filter", "rank", "commit",
                                              "train_g", "train_h"]
    first = steps[1]
    p = tmp_path / "m-a" / "s0" / "r0" / "pool" / "samples"
    p.mkdir(parents=True)
    (p / "index.jsonl").write_text("")
    assert [s["done"] for s in mecha.plan(c)][1] is True and first["done"] is False
    pools = [s for s in steps if s["step"] == "pool"]
    assert pools[0]["seeds"] == [301_000_000, 301_000_009] and pools[1]["seeds"] == [301_010_000, 301_010_009]
    assert pools[2]["seeds"][0] == 311_000_000                                      # seed 1: f = 1


def _filter_repo(tmp_path, files: dict[str, str]):
    import subprocess as sp
    repo = tmp_path / "repo"
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    for rel, text in files.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text)
    if files:
        sp.run([*g, "add", *files], check=True)
        sp.run([*g, "commit", "-q", "-m", "f"], check=True)
    return repo, g


def _pins(repo):
    import hashlib
    return {p: hashlib.sha256((repo / p).read_bytes()).hexdigest() for p in mecha.FILTER_PINS}


DATA = {p: "{}\n" for p in mecha.FILTER_DATA.values()}


def test_the_five_pinned_filter_files_must_be_on_main_with_the_twins_sha256(tmp_path):   # audit M4, eval 33f5a80
    import hashlib
    files = {**{p: f"print({p!r})\n" for p in mecha.FILTER_PINS}, **DATA}
    repo, _ = _filter_repo(tmp_path, files)
    pins = _pins(repo)
    rec = mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": pins}})
    assert rec["filter_sha256"] == pins and len(rec["main_commit"]) == 40
    assert rec["data_sha256"] == {k: hashlib.sha256((repo / p).read_bytes()).hexdigest()
                                  for k, p in mecha.FILTER_DATA.items()}
    assert len(mecha.FILTER_PINS) == 5 and "eval/src/mtcoh/filter_guard.py" in mecha.FILTER_PINS
    for p in mecha.FILTER_PINS:                                  # a mismatch on any one of the five
        with pytest.raises(ValueError, match=f"main's {p} is .*the twin pins"):
            mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": {**pins, p: "1" * 64}}})
    for twin in ({}, {"mechanism_a": {}}, {"mechanism_a": {"filter_sha256": None}}, None):   # missing or null key
        with pytest.raises(ValueError, match="not pinned"):
            mecha.filter_on_main(repo, twin)
    for p in mecha.FILTER_PINS:                                  # a null or missing path
        with pytest.raises(ValueError, match="no sha256 pinned"):
            mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": {**pins, p: None}}})
        with pytest.raises(ValueError, match="must pin exactly"):
            mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": {k: v for k, v in pins.items() if k != p}}})
    with pytest.raises(ValueError, match="must pin exactly"):    # an extra path
        mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": {**pins, "eval/src/mtcoh/x.py": "2" * 64}}})
    for v in ("C" * 64, "c" * 63, 5):                            # not a lowercase sha256
        with pytest.raises(ValueError, match="no sha256 pinned"):
            mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": {**pins, mecha.FILTER_PINS[0]: v}}})


def test_a_pinned_file_missing_on_main_is_refused(tmp_path):
    for gone in mecha.FILTER_PINS:                               # any one of the five never landed
        keep = [p for p in mecha.FILTER_PINS if p != gone]
        repo, _ = _filter_repo(tmp_path / gone.replace("/", "_"), {**{p: f"print({p!r})\n" for p in keep}, **DATA})
        pins = {**_pins_some(repo, keep), gone: "b" * 64}
        with pytest.raises(ValueError, match=f"{gone} is not on main"):
            mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": pins}})
    empty, _ = _filter_repo(tmp_path / "e", {})
    with pytest.raises(ValueError, match="no refs/heads/main"):
        mecha.filter_on_main(empty, {"mechanism_a": {"filter_sha256": pins}})


def test_the_filter_runs_only_from_a_clean_checkout_of_mains_commit(tmp_path, monkeypatch):   # audit F1
    import subprocess as sp
    monkeypatch.setattr(mecha, "_import_origins", lambda py, code: {
        "repo": str(code), "origins": _inside(code)})
    files = {**{p: f"print({p!r})\n" for p in mecha.FILTER_PINS}, **DATA}
    repo, g = _filter_repo(tmp_path, files)
    prov = mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": _pins(repo)}})
    py = repo / "eval" / ".venv" / "bin" / "python"
    py.parent.mkdir(parents=True)
    py.write_text("")
    (repo / ".gitignore").write_text("eval/.venv/\n")
    sp.run([*g, "add", ".gitignore"], check=True)
    sp.run([*g, "commit", "-q", "-m", "ignore"], check=True)
    with pytest.raises(ValueError, match="not at main's commit"):    # main moved on: the checkout is not main_commit
        mecha.check_filter_checkout(repo, py, prov)
    sp.run([*g, "checkout", "-q", "--detach", prov["main_commit"]], check=True)
    assert mecha.check_filter_checkout(repo, py, prov) == py
    with pytest.raises(ValueError, match="interpreter must be the checkout's own"):
        mecha.check_filter_checkout(repo, tmp_path / "python", prov)
    (repo / "eval/src/mtcoh/selection.py").write_text("edited\n")
    with pytest.raises(ValueError, match="not clean"):
        mecha.check_filter_checkout(repo, py, prov)
    sp.run([*g, "checkout", "-q", "--", "eval/src/mtcoh/selection.py"], check=True)
    (repo / "eval/src/mteval").mkdir(parents=True)
    (repo / "eval/src/mteval/copying.py").write_text("shadow\n")   # an untracked module would be imported
    with pytest.raises(ValueError, match="not clean"):
        mecha.check_filter_checkout(repo, py, prov)
    (repo / "eval/src/mteval/copying.py").unlink()
    (repo / ".git" / "info" / "exclude").write_text("*.local\n__pycache__/\n")
    (repo / "eval/src/mtcoh/__pycache__").mkdir()
    (repo / "eval/src/mtcoh/__pycache__/x.cpython-312.pyc").write_bytes(b"")   # ignored bytecode: never read (-B, prefix)
    assert mecha.check_filter_checkout(repo, py, prov) == py
    (repo / "eval/src/mtcoh/shadow.local").write_text("ignored\n")             # an ignored file is refused (as filter_guard)
    with pytest.raises(ValueError, match="not clean"):
        mecha.check_filter_checkout(repo, py, prov)


def _inside(code):
    out = {}
    for m in mecha.FILTER_IMPORTS:
        pkg, rest = m.split(".", 1)
        out[pkg] = str(code / mecha.FILTER_PACKAGES[pkg] / "__init__.py")
        out[m] = str(code / mecha.FILTER_PACKAGES[pkg] / (rest.replace(".", "/") + ".py"))
    return out


def test_the_filter_interpreter_must_import_every_module_from_the_checkout(tmp_path, monkeypatch):   # audit F1a/F1b
    import subprocess as sp
    import sys
    files = {**{p: f"print({p!r})\n" for p in mecha.FILTER_PINS}, **DATA}
    repo, g = _filter_repo(tmp_path, files)
    prov = mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": _pins(repo)}})
    sp.run([*g, "checkout", "-q", "--detach", prov["main_commit"]], check=True)
    py = repo / "bin" / "python"
    py.parent.mkdir()
    py.symlink_to(sys.executable)                 # a real interpreter in the checkout that cannot import mtcoh
    (repo / ".git" / "info" / "exclude").write_text("bin/\n")
    with pytest.raises(ValueError, match="cannot import the filter"):
        mecha.check_filter_checkout(repo, py, prov)
    inside = _inside(repo)
    venv = str(repo / "eval/.venv/lib/python3.12/site-packages/mteval/copying.py")   # inside the checkout, untracked
    for origins, root in (({**inside, "mteval.copying": "/elsewhere/eval/src/mteval/copying.py"}, repo),   # one module
                          ({**inside, "mteval.copying": venv}, repo),                                   # audit F1b
                          ({**inside, "mteval": str(repo / "eval/.venv/x/mteval/__init__.py")}, repo),   # an init
                          ({**inside, "mteval.extra": venv}, repo),                       # a transitive submodule
                          ({k: v for k, v in inside.items() if k != "expc.pools"}, repo),     # a listed one not loaded
                          ({**inside, "expc.pools": None}, repo),                                       # no file
                          ({**inside, "expc.pools": str(repo / "eval/src/expc/pools.py")}, repo),   # wrong source dir
                          (inside, tmp_path / "other")):                                                 # _REPO elsewhere
        monkeypatch.setattr(mecha, "_import_origins", lambda p, c, o=origins, r=root: {"repo": str(r), "origins": o})
        with pytest.raises(ValueError, match="from outside the filter checkout"):
            mecha.check_filter_checkout(repo, py, prov)
    monkeypatch.setattr(mecha, "_import_origins", lambda p, c: {"repo": str(repo), "origins": inside})
    assert mecha.check_filter_checkout(repo, py, prov)


def _pins_some(repo, files):
    import hashlib
    return {p: hashlib.sha256((repo / p).read_bytes()).hexdigest() for p in files}


def test_a_tag_named_main_cannot_stand_in_for_the_branch(tmp_path):   # audit L2
    import subprocess as sp
    files = {**{p: f"print({p!r})\n" for p in mecha.FILTER_PINS}, **DATA}
    repo, g = _filter_repo(tmp_path, files)
    good = _pins(repo)
    sp.run([*g, "checkout", "-q", "--detach"], check=True)
    (repo / mecha.FILTER_PINS[2]).write_text("print('edited')\n")
    sp.run([*g, "commit", "-q", "-am", "edited"], check=True)
    sp.run([*g, "tag", "main"], check=True)
    edited = _pins(repo)
    assert mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": good}})["filter_sha256"] == good
    with pytest.raises(ValueError, match="the twin pins"):
        mecha.filter_on_main(repo, {"mechanism_a": {"filter_sha256": edited}})


def test_pool_seeds_follow_the_draft_formula_and_stay_apart():   # protocol-lane draft eb28597, 12.2
    base = 300_000_000
    assert mecha.pool_seed(base, 0, 1, 0, 0) == 301_000_000           # M-a (a 1 -> slot 100), seed 0, round 0, i 0
    assert mecha.pool_seed(base, 2, 3, 4, 9_999) == 320_000_000 + 10_000 * 304 + 9_999
    assert mecha.pool_seed(base, 0, 0, mecha.OUTCOME_J, 5) == 300_000_000 + 10_000 * 99 + 5   # A0's outcome sample
    for bad in ((10, 1, 0, 0), (0, 10, 0, 0), (0, 1, 100, 0), (0, 1, 0, 10_000), (-1, 1, 0, 0)):
        with pytest.raises(ValueError, match="out of range"):
            mecha.pool_seed(base, *bad)
    arms = {(f, a, j) for f in range(3) for a in range(4) for j in [*range(5), 99]}
    b = {(5 + w, a, j) for w in range(3) for a in range(6) for j in [*range(5), 99]}
    seeds = [mecha.pool_seed(base, f, a, j, i) for f, a, j in arms | b for i in (0, 9_999)]
    assert len(seeds) == len(set(seeds))                               # no two pools share a seed


def test_arm_index_and_b_grid_give_a(tmp_path):
    assert mecha.slot_a(cfg(tmp_path), TWIN) == 1
    assert mecha.slot_a(cfg(tmp_path, arm="L0", ranker="shuffle"), TWIN) == 3
    order = [(d, h) for d in (0.1, 0.3, 0.5) for h in (0.25, 1.0)]
    for n, (d, h) in enumerate(order):
        assert mecha.slot_a(cfg(tmp_path, mode="B", window=1, f2={**F2, "dose": d, "h_rate": h}), TWIN) == n
    assert mecha.seed_f(cfg(tmp_path, mode="B", window=2), 0) == 7 and mecha.seed_f(cfg(tmp_path), 2) == 2
    with pytest.raises(ValueError, match="A0 has no loop"):
        mecha.validate(cfg(tmp_path, arm="A0"), TWIN)
    with pytest.raises(ValueError, match="only L0"):
        mecha.validate(cfg(tmp_path, arm="L0"), TWIN)                 # L0 must shuffle
    with pytest.raises(ValueError, match="only L0"):
        mecha.validate(cfg(tmp_path, ranker="shuffle"), TWIN)         # and only L0
    with pytest.raises(ValueError, match="needs 'arm'"):
        mecha.validate(cfg(tmp_path, arm="M-x"), TWIN)
    with pytest.raises(ValueError, match="B mode takes no 'arm'"):
        mecha.validate(cfg(tmp_path, mode="B", arm="M-a", f2={**F2, "dose": 0.5, "h_rate": 1.0}), TWIN)


def test_h_tokens_are_h_times_the_kept_tokens_in_whole_steps():
    r = mecha.h_tokens(100_000, 0.5, 32_768)
    assert r["target_tokens"] == 50_000 and r["steps"] == 2 and r["tokens"] == 65_536
    assert mecha.h_tokens(32_768, 1.0, 32_768)["steps"] == 1 and mecha.h_tokens(32_769, 1.0, 32_768)["steps"] == 2
    with pytest.raises(ValueError):
        mecha.h_tokens(0, 0.5, 32_768)


def test_h_stream_variants_order_and_repeats_are_seeded_by_run_seed_round():   # draft e4696ca, 12.2 step 5
    import random
    kept = {"b": [[1, 2], [3, 4, 5]], "a": [[6], [7, 8]], "c": [[9, 10, 11]]}
    st = mecha.h_stream("M-a-s0", 2, kept, 13)
    want = {sid: random.Random(f"M-a-s0-H-r2-{sid}").randrange(len(v)) for sid, v in kept.items()}
    order = sorted(kept)
    random.Random("M-a-s0-H-r2").shuffle(order)
    one = [t for sid in order for t in kept[sid][want[sid]]]
    assert st["variant"] == want and st["order"] == order and st["stream"] == (one * 5)[:13]
    assert st["pass_tokens"] == len(one) and len(st["stream"]) == 13
    assert mecha.h_stream("M-a-s0", 2, dict(reversed(list(kept.items()))), 13) == st      # input order is irrelevant
    with pytest.raises(ValueError):
        mecha.h_stream("M-a-s0", 2, {"a": []}, 5)
    with pytest.raises(ValueError):
        mecha.h_stream("M-a-s0", 2, {}, 5)


def test_b_runs_one_lineage_per_window_and_setting_and_no_pool_shares_seeds(tmp_path):   # audit U1
    ranges = []
    for w in range(3):
        for d in (0.1, 0.3, 0.5):
            for h in (0.25, 1.0):
                c = cfg(tmp_path, mode="B", window=w, f2={**F2, "dose": d, "h_rate": h})
                mecha.validate(c, TWIN)
                assert mecha.lineages(c, TWIN) == [(f"t{w}-a{mecha.slot_a(c, TWIN)}", None)]
                pools = [s for s in mecha.plan(c, TWIN) if s["step"] == "pool"]
                assert len(pools) == F2["rounds"]
                ranges += [tuple(s["seeds"]) for s in pools]
    for arm, ranker in (("M-a", "h_nll"), ("L0", "shuffle")):
        ranges += [tuple(s["seeds"]) for s in mecha.plan(cfg(tmp_path, arm=arm, ranker=ranker), TWIN) if s["step"] == "pool"]
    assert len(ranges) == len(set(ranges)) == 18 * F2["rounds"] + 2 * len(F2["seeds"]) * F2["rounds"]
    lo_hi = sorted(ranges)
    assert all(a[1] < b[0] for a, b in zip(lo_hi, lo_hi[1:]))                 # disjoint ranges


@pytest.mark.parametrize("over,msg", [
    ({"mode": "B", "window": -3}, "window = an int in 0..2"), ({"mode": "B", "window": 3}, "window = an int in 0..2"),
    ({"mode": "B", "window": True}, "window = an int in 0..2"), ({"window": 1}, "arm mode takes no window"),
    ({"f2": {**F2, "rounds": 99}}, "rounds must be an int in 1..98"),
    ({"f2": {**F2, "seeds": [0, 5]}}, "seeds must be distinct ints in 0..4"),
    ({"f2": {**F2, "seeds": [1, 1]}}, "seeds must be distinct ints in 0..4"),
    ({"f2": {**F2, "arm_index": {"A0": 1, "M-a": 0, "M-B": 2, "L0": 3}}}, "A0 = 0"),
    ({"f2": {**F2, "arm_index": {"A0": 0, "M-a": 1, "M-B": 1, "L0": 3}}}, "distinct"),
])
def test_window_rounds_seeds_and_arm_index_are_range_checked(tmp_path, over, msg):   # audits U3, U4
    c = cfg(tmp_path, **({k: v for k, v in over.items() if k != "f2"}),
            f2=over.get("f2", {**F2, "dose": 0.5, "h_rate": 1.0} if over.get("mode") == "B" else F2))
    twin = {**TWIN, "mechanism_a": {**TWIN["mechanism_a"], **{k: v for k, v in over.get("f2", {}).items()
                                                               if k in ("rounds", "seeds", "arm_index")}}}
    with pytest.raises(ValueError, match=msg):
        mecha.validate(c, twin)


def test_lineage_id_is_canonical_and_h_stream_records_its_variants(tmp_path):   # audit U5
    assert mecha.lineage_id(cfg(tmp_path), 2, TWIN) == "M-a-s2"
    assert mecha.lineage_id(cfg(tmp_path, name="anything"), 2, TWIN) == "M-a-s2"      # the config name never enters
    c = cfg(tmp_path, mode="B", window=2, f2={**F2, "dose": 0.3, "h_rate": 1.0})
    assert mecha.lineage_id(c, None, TWIN) == "B-t2-a3"
    st = mecha.h_stream("M-a-s0", 1, {"a": [[1], [2]]}, 3)
    assert len(st["variants_sha256"]) == 64
    assert st["variants_sha256"] != mecha.h_stream("M-a-s0", 1, {"a": [[1], [3]]}, 3)["variants_sha256"]


def test_m_b_takes_its_setting_from_the_committed_b_pick(tmp_path):   # audit U6
    import subprocess as sp
    repo = tmp_path / "repo"
    sp.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    pick = repo / "model" / "btune" / "pick.json"
    pick.parent.mkdir(parents=True)
    pick.write_text(json.dumps({"pick": {"d": 0.5, "h": 0.25, "mean_pd": 1.0}}))
    mb = cfg(tmp_path, arm="M-B", f2={**F2, "dose": 0.5, "h_rate": 0.25}, b_pick=str(pick))
    assert mecha.validate(mb, TWIN)                                           # not held to M-a's dose / h_rate
    with pytest.raises(ValueError, match="committed twin's mechanism_a.dose"):
        mecha.validate(cfg(tmp_path, f2={**F2, "dose": 0.5, "h_rate": 0.25}), TWIN)   # M-a still is
    with pytest.raises(ValueError, match="not committed on main"):
        btune.committed_on_main_file(pick, repo, "the B pick record")
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run([*g, "add", "model"], check=True)
    sp.run([*g, "commit", "-q", "-m", "p"], check=True)
    assert btune.committed_on_main_file(pick, repo, "the B pick record") == pick.resolve()


def test_l0_shuffle_key_is_the_drafts_string():   # F2 draft 375d8e9, 12.2
    import random
    key = mecha.l0_shuffle_key(F2["l0_run"], "c1750", 1, 3)
    assert key == "v3-c1750-c1750-s1-L0-r3"
    surv = [f"x{i}" for i in (7, 2, 9, 0, 5, 1, 8, 3, 6, 4)]          # pool order, not sample_id order (audit Z1)
    order = sorted(surv)
    random.Random(key).shuffle(order)
    assert mecha.rank(surv, {}, 4, "shuffle", key) == order[:4]
    assert mecha.rank(list(reversed(surv)), {}, 4, "shuffle", key) == order[:4]   # the input's order never matters


def test_l0_run_is_a_twin_checked_f2_value(tmp_path):   # F2 draft 89e1cbf, audit Z2
    with pytest.raises(ValueError, match="committed twin's mechanism_a.l0_run"):
        mecha.validate(cfg(tmp_path, f2={**F2, "l0_run": "v3-other"}), TWIN)
    with pytest.raises(ValueError, match="l0_run must be 'v3-c1750'"):
        mecha.validate(cfg(tmp_path, f2={**F2, "l0_run": "v3-other"}),
                       {**TWIN, "mechanism_a": {**TWIN["mechanism_a"], "l0_run": "v3-other"}})
