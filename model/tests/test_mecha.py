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
      "h_finetune_tokens": 500, "h0": "c0", "seeds": [0, 1], "pool_seed_base": 30_000_000, "pool_batch": 128}
B = {"d_grid": [0.1, 0.3, 0.5], "h_grid": [0.25, 1.0], "rounds": 2}
TWIN = {"mechanism_a": dict(F2), "design_b": dict(B)}


def cfg(tmp_path, **over):
    c = {"name": "m-a", "experiment": "c1750", "prereg_dir": "docs/v3", "mode": "arm", "ranker": "h_nll",
         "gen0_checkpoint": "g.pt", "c0_checkpoint": "c.pt", "train_jsonl": "t.jsonl", "val_jsonl": "v.jsonl",
         "out_root": str(tmp_path), "f2": dict(F2), "filter_sha256": "0" * 64}
    c.update(over)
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


def test_survivors_file_must_name_this_rounds_inputs_and_partition_the_pool(tmp_path):
    inputs = {"pool_manifest_sha256": "a" * 64, "c0_nll_sha256": "b" * 64}
    pool = ["p0", "p1", "p2", "p3"]
    f = tmp_path / "survivors.json"
    good = {"filter": "mtcoh.mecha_filter", "filter_sha256": "c" * 64, "eval_commit": "d" * 40, "inputs": inputs,
            "val_p90": 2.1, "thresholds": {"val_p90": 2.1}, "selection_record_sha256": "e" * 64,
            "survivors": ["p0", "p2"], "rejected": {"floor": 1, "c0_nll": 1},
            "rejected_ids": {"floor": ["p1"], "c0_nll": ["p3"]}, "n_pool": 4}
    f.write_text(json.dumps(good))
    assert mecha.check_survivors(f, inputs, pool)["survivors"] == ["p0", "p2"]
    for bad, msg in (({"inputs": {**inputs, "c0_nll_sha256": "e" * 64}}, "other inputs"),
                     ({"survivors": ["p2", "p0"]}, "pool order"), ({"survivors": ["zz"]}, "pool ids"),
                     ({"rejected_ids": {"floor": ["p1"]}}, "partition"),
                     ({"rejected": {"floor": 2, "c0_nll": 1}}, "counts"),
                     ({"rejected_ids": {"style": ["p1"], "c0_nll": ["p3"]}}, "reasons"), ({"n_pool": 5}, "n_pool")):
        f.write_text(json.dumps({**good, **bad}))
        with pytest.raises(ValueError, match=msg):
            mecha.check_survivors(f, inputs, pool)
    f.write_text(json.dumps(good))
    with pytest.raises(ValueError, match="other inputs"):   # the index-only hash is not enough (eval lane, item 1)
        mecha.check_survivors(f, {"pool_index_sha256": "a" * 64, "c0_nll_sha256": "b" * 64}, pool)
    for k in ("filter_sha256", "thresholds", "selection_record_sha256", "rejected_ids"):
        f.write_text(json.dumps({kk: v for kk, v in good.items() if kk != k}))
        with pytest.raises(ValueError, match=k):
            mecha.check_survivors(f, inputs, pool)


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


def test_the_filter_must_be_on_main_with_the_expected_sha256(tmp_path):
    import hashlib
    import subprocess as sp
    repo = tmp_path / "repo"
    f = repo / mecha.FILTER_PATH
    f.parent.mkdir(parents=True)
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    with pytest.raises(ValueError, match="not on main"):
        mecha.filter_on_main(repo, "0" * 64)
    f.write_text("print('filter')\n")
    sp.run([*g, "add", mecha.FILTER_PATH], check=True)
    sp.run([*g, "commit", "-q", "-m", "f"], check=True)
    sha = hashlib.sha256(f.read_bytes()).hexdigest()
    rec = mecha.filter_on_main(repo, sha)
    assert rec["filter_sha256"] == sha and len(rec["main_commit"]) == 40
    with pytest.raises(ValueError, match="the config expects"):
        mecha.filter_on_main(repo, "1" * 64)


def test_a_tag_named_main_cannot_stand_in_for_the_branch(tmp_path):   # audit L2
    import hashlib
    import subprocess as sp
    repo = tmp_path / "repo"
    f = repo / mecha.FILTER_PATH
    f.parent.mkdir(parents=True)
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    f.write_text("print('main')\n")
    sp.run([*g, "add", mecha.FILTER_PATH], check=True)
    sp.run([*g, "commit", "-q", "-m", "main"], check=True)
    good = hashlib.sha256(f.read_bytes()).hexdigest()
    sp.run([*g, "checkout", "-q", "--detach"], check=True)
    f.write_text("print('edited')\n")
    sp.run([*g, "commit", "-q", "-am", "edited"], check=True)
    sp.run([*g, "tag", "main"], check=True)
    edited = hashlib.sha256(f.read_bytes()).hexdigest()
    assert sp.run(["git", "-C", str(repo), "rev-parse", "-q", "main"], capture_output=True, text=True).stdout.strip() \
        == sp.run(["git", "-C", str(repo), "rev-parse", "refs/tags/main"], capture_output=True, text=True).stdout.strip()
    assert mecha.filter_on_main(repo, good)["filter_sha256"] == good
    with pytest.raises(ValueError, match="the config expects"):
        mecha.filter_on_main(repo, edited)
