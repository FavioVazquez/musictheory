"""v3 M11 skeleton (mtmodel.btune): the 2.6 window splits, predictive drift from NLL rows, the coherence condition,
the F2 checks and the automatic pick. Made-up records and numbers only; no GPU."""

import json
from pathlib import Path

import pytest

from mtmodel import btune as bt

F2 = {"d_grid": [0.1, 0.3, 0.5], "h_grid": [0.25, 1.0], "rounds": 5, "pd_mean": "tokens", "uncounted": "disqualify",
      "tie_h": "lower", "g0_val": {"salt": "20261203|v3|bval|", "mod": 10, "fallback_mod": 5, "min_records": 20},
      "exclude_linked_next": False, "header_source": "g0_train"}
TS = ["1550-1599", "1600-1649", "1650-1699"]


REAL_CHECK_REPO = bt.check_repo


@pytest.fixture(autouse=True)
def _scratch_repos_allowed(monkeypatch):
    """The CLI tests run against scratch repos; check_repo itself is tested on its own (audit T2)."""
    monkeypatch.setattr(bt, "check_repo", lambda repo: Path(repo))


def recs(counts: dict[int, int]) -> list[dict]:
    out = []
    for year, n in counts.items():
        out += [{"id": f"r{year}-{i}", bt.YEAR_KEY: year, "expc_v142_split": "train", "experiments": ["c1750"],
                 "year_source": "composer_death_upper_bound" if i % 4 == 0 else "first_pub"} for i in range(n)]
    return out


def test_splits_follow_the_windows_and_exclude_1750():
    r = recs({1500: 10, 1560: 200, 1620: 210, 1660: 220, 1720: 230, 1750: 400})
    sp = bt.splits(r)
    assert [(s["t"], s["next"]) for s in sp] == [("1550-1599", "1600-1649"), ("1600-1649", "1650-1699"),
                                                 ("1650-1699", "1700-1749")]
    assert [(s["g0_n"], s["next_n"]) for s in sp] == [(210, 210), (420, 220), (640, 230)]
    assert all(not any(x.startswith("r1750") for x in s["g0_ids"] + s["next_ids"]) for s in sp)
    assert sp[0]["death_year_only"] == {"t": 50, "next": 53}
    with pytest.raises(ValueError, match="under 200"):
        bt.splits(recs({1560: 200, 1620: 199, 1660: 220, 1720: 230}))
    with pytest.raises(ValueError, match="no expc_availability_year"):
        bt.splits([*r, {"id": "x"}])


def test_predictive_drift_by_tokens_or_pieces_on_exactly_the_next_pieces():
    ids = ["a", "b"]
    g0 = [{"id": "a", "nll": 2.0, "nll_sum": 20.0, "n_tokens": 10}, {"id": "b", "nll": 4.0, "nll_sum": 120.0, "n_tokens": 30}]
    gr = [{"id": "a", "nll": 1.0, "nll_sum": 10.0, "n_tokens": 10}, {"id": "b", "nll": 3.0, "nll_sum": 90.0, "n_tokens": 30}]
    assert bt.predictive_drift(g0, gr, ids, "tokens") == pytest.approx(140 / 40 - 100 / 40)
    assert bt.predictive_drift(g0, gr, ids, "pieces") == pytest.approx(3.0 - 2.0)
    with pytest.raises(ValueError, match="exactly"):
        bt.predictive_drift(g0[:1], gr, ids, "tokens")
    with pytest.raises(ValueError, match="exactly"):
        bt.predictive_drift([*g0, g0[0]], gr, ids, "tokens")


def test_counted_needs_the_share_within_3_points_of_the_reference():
    c = {"pool_manifest_sha256": "a" * 64, "reference_share": 0.80}
    assert bt.counted({**c, "share": 0.77}) and bt.counted({**c, "share": 0.9})
    assert not bt.counted({**c, "share": 0.7699})
    with pytest.raises(ValueError, match="share"):
        bt.counted({"reference_share": 0.8, "pool_manifest_sha256": "a"})
    with pytest.raises(ValueError, match="reference_share"):   # c_val is not the reference (F2 draft (e))
        bt.counted({"c_val_share": 0.8, "share": 0.8, "pool_manifest_sha256": "a"})


def test_validate_requires_every_f2_value_and_the_twins_values():
    cfg = {"prereg_dir": "docs/v3", "f2": dict(F2)}
    twin = {"design_b": dict(F2)}
    assert bt.validate(cfg, twin)
    with pytest.raises(ValueError, match="no defaults"):
        bt.validate({**cfg, "f2": {k: v for k, v in F2.items() if k != "tie_h"}}, twin)
    with pytest.raises(ValueError, match="committed twin's design_b.d_grid"):
        bt.validate({**cfg, "f2": {**F2, "d_grid": [0.1, 0.3]}}, twin)
    with pytest.raises(ValueError, match="F2 not frozen"):
        bt.validate(cfg, {"design_b": {}})
    with pytest.raises(ValueError, match="no effective v3 twin"):
        bt.validate(cfg, None)
    with pytest.raises(ValueError, match="pd_mean"):
        bt.validate({**cfg, "f2": {**F2, "pd_mean": "median"}}, twin)
    with pytest.raises(ValueError, match="g0_val"):
        bt.validate({**cfg, "f2": {**F2, "g0_val": {"salt": "x", "mod": 10}}}, twin)
    with pytest.raises(ValueError, match="exclude_linked_next"):
        bt.validate({**cfg, "f2": {**F2, "exclude_linked_next": "no"}}, twin)


@pytest.mark.parametrize("pd", [None, "", "./docs/v3", "docs//v3", "docs/v3/.", "DOCS/v3", "/repo/docs/v3", "docs/v2"])
def test_only_docs_v3_exactly_so_no_spelling_skips_the_twin_check(pd):   # audit H1
    cfg = {"f2": dict(F2)} if pd is None else {"prereg_dir": pd, "f2": dict(F2)}
    with pytest.raises(ValueError, match="only under prereg_dir 'docs/v3'"):
        bt.validate(cfg, {"design_b": dict(F2)})


def test_the_twin_path_is_fixed_and_a_bool_node_elsewhere_cannot_stand_in():   # audit H2
    cfg = {"prereg_dir": "docs/v3", "f2": dict(F2)}
    with pytest.raises(ValueError, match="twin_paths is not a btune config key"):
        bt.validate({**cfg, "twin_paths": {k: "j.swing_required" for k in F2}}, {"design_b": dict(F2)})
    with pytest.raises(ValueError, match="design_b.exclude_linked_next"):
        bt.validate(cfg, {"j": {"swing_required": False}, "design_b": {k: v for k, v in F2.items()
                                                                       if k != "exclude_linked_next"}})
    with pytest.raises(ValueError, match="committed twin's design_b.rounds"):   # 5.0 is not the int 5
        bt.validate({**cfg, "f2": {**F2, "rounds": 5.0}}, {"design_b": dict(F2)})


def test_header_source_is_an_f2_value_and_only_g0_train(tmp_path):   # F2 leakage audit L1 (2026-12-04)
    cfg = {"prereg_dir": "docs/v3", "f2": dict(F2)}
    assert "header_source" in bt.F2_KEYS and bt.validate(cfg, {"design_b": dict(F2)})
    with pytest.raises(ValueError, match="no defaults"):
        bt.validate({**cfg, "f2": {k: v for k, v in F2.items() if k != "header_source"}}, {"design_b": dict(F2)})
    for hs in ("c_train", "c_val", None, ["g0_train"], "G0_TRAIN"):
        with pytest.raises(ValueError, match="header_source must be one of"):
            bt.validate({**cfg, "f2": {**F2, "header_source": hs}}, {"design_b": {**F2, "header_source": hs}})
    with pytest.raises(ValueError, match="design_b.header_source"):   # the twin must hold it
        bt.validate(cfg, {"design_b": {k: v for k, v in F2.items() if k != "header_source"}})


def results(pds: dict[str, list[float]], fail: set = frozenset()) -> dict:
    out = {}
    for key, vals in pds.items():
        out[key] = {t: {"pd": v, "coherence": {"pool_manifest_sha256": "a" * 64, "reference_share": 0.8,
                                                "share": 0.5 if (key, t) in fail else 0.8}}
                    for t, v in zip(TS, vals)}
    return out


def keys():
    return [f"d{d:g}-h{h:g}" for d in F2["d_grid"] for h in F2["h_grid"]]


def test_pick_highest_mean_pd_ties_to_lower_d_then_tie_h():
    base = {k: [0.0, 0.0, 0.0] for k in keys()}
    p = bt.pick(results({**base, "d0.3-h1": [0.3, 0.3, 0.3], "d0.5-h0.25": [0.1, 0.2, 0.6]}), F2)
    assert p["pick"] == {"d": 0.3, "h": 1.0, "mean_pd": 0.3}
    p = bt.pick(results({**base, "d0.5-h0.25": [0.3, 0.3, 0.3], "d0.3-h1": [0.3, 0.3, 0.3]}), F2)
    assert (p["pick"]["d"], p["pick"]["h"]) == (0.3, 1.0)                   # tie -> the lower d
    tie = {**base, "d0.3-h0.25": [0.2, 0.2, 0.2], "d0.3-h1": [0.2, 0.2, 0.2]}
    assert bt.pick(results(tie), F2)["pick"]["h"] == 0.25
    assert bt.pick(results(tie), {**F2, "tie_h": "higher"})["pick"]["h"] == 1.0
    near = {**base, "d0.1-h0.25": [0.1, 0.2, 0.3], "d0.3-h1": [0.2, 0.2, 0.2 + 1e-15]}   # not equal in float64
    assert (sum([0.1, 0.2, 0.3]) / 3) != (sum([0.2, 0.2, 0.2 + 1e-15]) / 3)
    want = max(("d0.1-h0.25", sum([0.1, 0.2, 0.3]) / 3), ("d0.3-h1", sum([0.2, 0.2, 0.2 + 1e-15]) / 3), key=lambda x: x[1])
    got = bt.pick(results(near), F2)["pick"]
    assert f"d{got['d']:g}-h{got['h']:g}" == want[0]


def test_an_uncounted_window_disqualifies_or_zeroes_its_setting():
    base = {k: [0.0, 0.0, 0.0] for k in keys()}
    pds = {**base, "d0.1-h0.25": [0.9, 0.9, 0.9], "d0.5-h1": [0.5, 0.5, 0.5]}
    fail = {("d0.1-h0.25", "1600-1649")}
    p = bt.pick(results(pds, fail), F2)
    assert p["settings"]["d0.1-h0.25"]["out"] and p["pick"]["d"] == 0.5
    p = bt.pick(results(pds, fail), {**F2, "uncounted": "zero"})
    assert p["settings"]["d0.1-h0.25"]["mean_pd"] == pytest.approx(0.6) and p["pick"]["d"] == 0.1
    with pytest.raises(ValueError, match="no pick"):
        bt.pick(results(base, {(k, "1550-1599") for k in keys()}), F2)   # M-B is not run
    with pytest.raises(ValueError, match="exactly the transitions"):
        bt.pick({k: v for k, v in results(base).items() if k != "d0.1-h1"}, F2)


def test_val_slices_hold_back_whole_groups_and_fall_back_to_mod_5():
    r = recs({1560: 200, 1620: 200, 1660: 200, 1720: 200})
    keys = {x["id"]: f"anon:{i // 3:05d}" for i, x in enumerate(r)}           # groups of 3
    vs = bt.val_slices(r, keys, F2["g0_val"])
    sp = bt.splits(r)
    for s, w in zip(vs["transitions"], sp):
        assert sorted(s["val_ids"] + s["train_ids"]) == w["g0_ids"] and not set(s["val_ids"]) & set(s["train_ids"])
        held = {keys[x] for x in s["val_ids"]}
        assert not any(keys[x] in held for x in s["train_ids"])              # a group never straddles
        assert all(bt._key_held(keys[x], F2["g0_val"]["salt"], vs["mod"]) for x in s["val_ids"])
    assert [s["val_n"] for s in vs["transitions"]] == sorted(s["val_n"] for s in vs["transitions"])  # nested in t
    big = bt.val_slices(r, keys, {**F2["g0_val"], "min_records": 1})
    assert big["mod"] == 10
    tight = 1 + min(s["val_n"] for s in bt.val_slices(r, keys, {**F2["g0_val"], "mod": 5})["transitions"])
    mod10 = min(s["val_n"] for s in big["transitions"])
    if mod10 < tight:   # % 10 falls short, % 5 holds
        small = bt.val_slices(r, keys, {**F2["g0_val"], "min_records": tight - 1})
        assert small["mod"] == 5 and all(s["mod"] == 5 for s in small["transitions"])
    with pytest.raises(ValueError, match="B refuses to pick"):   # no fallback past % 5
        bt.val_slices(r, keys, {**F2["g0_val"], "min_records": tight})
    with pytest.raises(ValueError, match="group key"):
        bt.val_slices(r, {}, F2["g0_val"])


def _sha(p) -> str:
    import hashlib
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _world(tmp_path, rows, f2=F2, extra_build_rows=()):
    """A repo whose main holds main's eval/src/mteval and a docs/v3 twin pinning a toy c1750v3 build with `rows`."""
    import shutil
    import subprocess as sp
    build = tmp_path / "build"
    (build / "c1750").mkdir(parents=True)
    train = build / "c1750" / "train.jsonl"
    train.write_text("".join(json.dumps(r) + "\n" for r in [*rows, *extra_build_rows]))
    (build / "manifest.json").write_text(json.dumps({"files": {"c1750/train.jsonl": {"sha256": _sha(train)}}}))
    repo = tmp_path / "repo"
    src = Path(__file__).resolve().parents[2] / "eval" / "src" / "mteval"
    shutil.copytree(src, repo / "eval" / "src" / "mteval", ignore=shutil.ignore_patterns("__pycache__"))
    (repo / "docs" / "v3").mkdir(parents=True)
    (repo / "docs" / "v3" / "prereg.json").write_text(json.dumps({
        "data_builds": [{"name": "c1750v3", "manifest_sha256": _sha(build / "manifest.json")}],
        "tokenizer": {"stage1_sha256": "t" * 64}, "design_b": dict(f2)}))
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    sp.run([*g, "add", "eval", "docs"], check=True)
    sp.run([*g, "commit", "-q", "-m", "main"], check=True)
    cfg = tmp_path / "cfg.json"
    cfg.write_text(json.dumps({"prereg_dir": "docs/v3", "f2": dict(f2)}))
    return build, repo, cfg


def _abc_rows(counts):
    rows = recs(counts)
    for i, x in enumerate(rows):
        x["abc"] = f"X:1\nT:t\nK:C\n{'CDEF GABc '[i % 7:]} | c{i % 997}d e{i // 997}f |]\n"
    return rows


def fake_ckpt(path: Path, train_sha: str, val_sha: str) -> Path:
    """A checkpoint carrying only data provenance: config.data -> a dir whose meta.json lists the inputs' sha256s."""
    import torch
    d = path.parent / (path.stem + "-data")
    d.mkdir(parents=True, exist_ok=True)
    (d / "meta.json").write_text(json.dumps({"inputs": {"train": [{"sha256": train_sha}], "val": [{"sha256": val_sha}]}}))
    torch.save({"config": {"data": str(d)}, "data_meta_sha256": _sha(d / "meta.json")}, path)
    return path


def test_split_cli_writes_the_window_files_and_groups_by_main_halves(tmp_path):
    rows = _abc_rows({1560: 200, 1620: 200, 1660: 200, 1720: 200, 1750: 5})
    rows[1]["abc"] = rows[0]["abc"]                                          # an exact duplicate: one group
    build, repo, cfg = _world(tmp_path, rows)
    bt.main(["split", "--config", str(cfg), "--build", str(build), "--out", str(tmp_path / "s"), "--repo", str(repo)])
    s = json.loads((tmp_path / "s" / "splits.json").read_text())
    tr = s["transitions"]
    assert [t["g0_n"] for t in tr] == [200, 400, 600] and s["train_sha256"] == _sha(build / "c1750" / "train.jsonl")
    assert s["build_manifest_sha256"] == _sha(build / "manifest.json") and s["config_sha256"] == _sha(cfg)
    assert [t["val_n"] + t["train_n"] for t in tr] == [200, 400, 600] and s["mod_used"] in (10, 5)
    assert len(s["grouping"]["main_commit"]) == 40 and len(s["grouping"]["halves_sha256"]) == 64
    assert s["groups"] < 800
    for i, t in enumerate(tr):
        for n in ("g0_train", "g0_val", "next"):
            assert t[f"{n}_sha256"] == _sha(tmp_path / "s" / f"t{i}" / f"{n}.jsonl")
    nxt = [json.loads(x)["id"] for x in open(tmp_path / "s" / "t2" / "next.jsonl")]
    assert len(nxt) == 200 and all(x.startswith("r1720") for x in nxt)
    v0 = {json.loads(x)["id"] for x in open(tmp_path / "s" / "t0" / "g0_val.jsonl")}
    g0 = {json.loads(x)["id"] for x in open(tmp_path / "s" / "t0" / "g0_train.jsonl")}
    assert not v0 & g0 and len(v0 | g0) == 200 and ({rows[0]["id"], rows[1]["id"]} <= v0 or not {rows[0]["id"], rows[1]["id"]} & v0)
    with pytest.raises(ValueError, match="not empty"):   # written once (audit L4)
        bt.main(["split", "--config", str(cfg), "--build", str(build), "--out", str(tmp_path / "s"), "--repo", str(repo)])


@pytest.mark.parametrize("bad", [{"expc_v142_split": "val"}, {"expc_v142_split": "test"}, {"experiments": ["main1909"]},
                                 {"expc_v142_split": None}])
def test_split_refuses_records_that_are_not_c1750_train(tmp_path, bad):   # audit M1
    rows = _abc_rows({1560: 200, 1620: 200, 1660: 200, 1720: 200})
    build, repo, cfg = _world(tmp_path, rows, extra_build_rows=[{**rows[0], "id": "intruder", **bad}])
    with pytest.raises(ValueError, match="not c1750 train-split records"):
        bt.main(["split", "--config", str(cfg), "--build", str(build), "--out", str(tmp_path / "s"), "--repo", str(repo)])


def test_split_refuses_an_unpinned_build_or_an_edited_train_file(tmp_path):   # audit M1
    rows = _abc_rows({1560: 200, 1620: 200, 1660: 200, 1720: 200})
    build, repo, cfg = _world(tmp_path, rows)
    train = build / "c1750" / "train.jsonl"
    train.write_text(train.read_text() + json.dumps({**rows[0], "id": "late"}) + "\n")
    with pytest.raises(ValueError, match="does not match the build manifest"):
        bt.main(["split", "--config", str(cfg), "--build", str(build), "--out", str(tmp_path / "s"), "--repo", str(repo)])
    other = tmp_path / "other"
    (other / "c1750").mkdir(parents=True)
    (other / "manifest.json").write_text(json.dumps({"files": {}}))
    with pytest.raises(ValueError, match="not a build the v3 protocol pins"):
        bt.main(["split", "--config", str(cfg), "--build", str(other), "--out", str(tmp_path / "s2"), "--repo", str(repo)])


def _split(tmp_path, f2=F2):
    rows = _abc_rows({1560: 200, 1620: 200, 1660: 200, 1720: 200})
    build, repo, cfg = _world(tmp_path, rows, f2=f2)
    s = tmp_path / "s"
    bt.main(["split", "--config", str(cfg), "--build", str(build), "--out", str(s), "--repo", str(repo)])
    return build, repo, cfg, s


def _commit(repo, *paths, msg="c"):
    import subprocess as sp
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run([*g, "add", *map(str, paths)], check=True)
    sp.run([*g, "commit", "-q", "-m", msg], check=True)


def _stamp(repo, cfg, s, build, name="stamp.json", commit=True):
    out = repo / "model" / "btune" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    bt.main(["verify", "--config", str(cfg), "--split", str(s), "--build", str(build), "--out", str(out),
             "--repo", str(repo)])
    if commit:
        _commit(repo, out.relative_to(repo))
    return out


def test_a_split_counts_only_with_its_stamp_committed_on_main(tmp_path):   # audit S1
    import shutil
    build, repo, cfg, s = _split(tmp_path, f2={**F2, "exclude_linked_next": True})
    twin = {"data_builds": [{"name": "c1750v3", "manifest_sha256": _sha(build / "manifest.json")}],
            "tokenizer": {"stage1_sha256": "t" * 64}, "design_b": {**F2, "exclude_linked_next": True}}
    out = _stamp(repo, cfg, s, build, commit=False)
    with pytest.raises(ValueError, match="not committed on main"):
        bt.check_stamp(s, out, repo)
    _commit(repo, out.relative_to(repo))
    st = bt.check_stamp(s, out, repo)
    assert st["splits_sha256"] == _sha(s / "splits.json") and st["exclude_linked_next"] is True
    # the auditor's forgery: singleton group keys, files rewritten through derive(), exclusion emptied
    f = tmp_path / "forged"
    shutil.copytree(s, f)
    sj = json.loads((f / "splits.json").read_text())
    lines, recs, pin = bt.load_c_train(build, twin)
    by_id = {r["id"]: x for r, x in zip(recs, lines)}
    single = {k: "anon:" + k for k in sj["group_keys"]}
    single49 = {k: "anon:" + k for k in sj["group_keys_1749"]}
    d, rows = bt.derive(recs, by_id, single, single49, F2["g0_val"])
    for rel, b in d["files"].items():
        (f / rel).write_bytes(b)
    (f / "splits.json").write_text(json.dumps({**sj, "group_keys": single, "group_keys_1749": single49,
                                               "transitions": rows, "mod_used": d["mod"]}))
    assert bt.verify_split(f, cfg, twin, build)            # the cheap check alone would take it ...
    with pytest.raises(ValueError, match="not the one the stamp checked"):   # ... the stamp does not
        bt.check_stamp(f, out, repo)
    with pytest.raises(ValueError, match="not main's work grouping"):        # and it cannot be stamped
        bt.write_stamp(f, cfg, twin, build, repo, tmp_path / "x.json")
    halves = repo / bt.HALVES_PATH
    halves.write_text(halves.read_text() + "\n# changed\n")
    _commit(repo, halves.relative_to(repo))
    with pytest.raises(ValueError, match="re-stamp"):
        bt.check_stamp(s, out, repo)


def test_verify_split_re_derives_and_refuses_a_fabricated_split(tmp_path):   # audit R1
    import shutil
    build, repo, cfg, s = _split(tmp_path)
    twin = {"data_builds": [{"name": "c1750v3", "manifest_sha256": _sha(build / "manifest.json")}],
            "tokenizer": {"stage1_sha256": "t" * 64}, "design_b": dict(F2)}
    assert bt.verify_split(s, cfg, twin, build)["mod_used"] in (10, 5)
    assert bt.verify_split(s, cfg, twin, build, repo)                          # the grouping re-run from main agrees

    def forged(name, change):
        f = tmp_path / name
        shutil.copytree(s, f)
        change(f)
        return f

    def swap_next(f):   # the auditor's probe: other records as the PD pieces, with matching hashes
        sj = json.loads((f / "splits.json").read_text())
        other = "".join(x for x in open(f / "t1" / "next.jsonl"))
        (f / "t0" / "next.jsonl").write_text(other)
        sj["transitions"][0]["next_sha256"] = _sha(f / "t0" / "next.jsonl")
        (f / "splits.json").write_text(json.dumps(sj))
    with pytest.raises(ValueError, match="not what the split's inputs give"):
        bt.verify_split(forged("f1", swap_next), cfg, twin, build)

    def drop_key(f):
        sj = json.loads((f / "splits.json").read_text())
        sj["group_keys"].pop(sorted(sj["group_keys"])[0])
        (f / "splits.json").write_text(json.dumps(sj))
    with pytest.raises(ValueError, match="group keys do not cover"):
        bt.verify_split(forged("f2", drop_key), cfg, twin, build)

    def regroup(f):   # every record its own group: other held-back records, but still only c_train ones
        sj = json.loads((f / "splits.json").read_text())
        sj["group_keys"] = {k: "anon:" + k for k in sj["group_keys"]}
        (f / "splits.json").write_text(json.dumps(sj))
    with pytest.raises(ValueError):
        bt.verify_split(forged("f3", regroup), cfg, twin, build)
    cfg2 = tmp_path / "cfg2.json"
    cfg2.write_text(cfg.read_text() + " ")
    with pytest.raises(ValueError, match="another config"):
        bt.verify_split(s, cfg2, twin, build)


def test_pick_computes_pd_from_nll_files_bound_to_checkpoints(tmp_path):   # audit M3, R2, R6
    build, repo, cfg, s = _split(tmp_path)
    sj = json.loads((s / "splits.json").read_text())
    spec = {}
    for i, tr in enumerate(sj["transitions"]):
        g0 = fake_ckpt(tmp_path / f"g0-{i}.pt", tr["g0_train_sha256"], tr["g0_val_sha256"])
        ids = [json.loads(x)["id"] for x in open(s / f"t{i}" / "next.jsonl")]
        for k in keys():
            gr = fake_ckpt(tmp_path / f"gr-{k}-{i}.pt", "x" * 64, "y" * 64)
            gain = 0.5 if k == "d0.3-h1" else 0.1
            e = spec.setdefault(k, {}).setdefault(tr["t"], {"g0_checkpoint": str(g0), "gr_checkpoint": str(gr)})
            for name, nll, ck in (("g0", 2.0, g0), ("gr", 2.0 - gain, gr)):
                f = tmp_path / f"{k}-{i}-{name}.jsonl"
                f.write_text("".join(json.dumps({"id": x, "nll": nll, "nll_sum": nll * 10, "n_tokens": 10,
                                                 "checkpoint_sha256": _sha(ck)}) + "\n" for x in ids))
                e[f"{name}_nll"] = str(f)
            c = tmp_path / f"{k}-{i}-coh.json"
            c.write_text(json.dumps({"share": 0.8, "reference_share": 0.8, "pool_manifest_sha256": "p" * 64,
                                     "reference_slice_ids_sha256": tr["val_ids_sha256"]}))
            e["coherence"] = str(c)
    (tmp_path / "spec.json").write_text(json.dumps(spec))
    res = bt.gather(spec, s, F2)
    assert res["d0.3-h1"]["1550-1599"]["pd"] == pytest.approx(0.5)
    assert bt.pick(res, F2)["pick"]["d"] == 0.3
    stamp = _stamp(repo, cfg, s, build)
    bt.main(["pick", "--config", str(cfg), "--split", str(s), "--build", str(build), "--results",
             str(tmp_path / "spec.json"), "--repo", str(repo), "--stamp", str(stamp)])
    e = spec["d0.1-h1"]["1600-1649"]
    c = Path(e["coherence"])
    good = c.read_text()
    c.write_text(json.dumps({**json.loads(good), "reference_slice_ids_sha256": "c_val"}))
    with pytest.raises(ValueError, match="not this window's held-back slice"):
        bt.gather(spec, s, F2)
    c.write_text(good)
    tr1 = sj["transitions"][1]
    seen_all = fake_ckpt(tmp_path / "g0-all.pt", "all-of-c_train", tr1["g0_val_sha256"])   # G_0 saw the t+1 pieces
    with pytest.raises(ValueError, match="G_0 was not trained on this window's"):
        bt.gather({**spec, "d0.1-h1": {**spec["d0.1-h1"], "1600-1649": {**e, "g0_checkpoint": str(seen_all)}}}, s, F2)
    other = fake_ckpt(tmp_path / "gr-other.pt", "z" * 64, "z" * 64)
    with pytest.raises(ValueError, match="NLL rows not from the named checkpoint"):
        bt.gather({**spec, "d0.1-h1": {**spec["d0.1-h1"], "1600-1649": {**e, "gr_checkpoint": str(other)}}}, s, F2)
    g = Path(e["g0_nll"])
    g.write_text("".join(x for x in open(g).readlines()[1:]))
    with pytest.raises(ValueError, match="exactly the t\\+1 pieces"):
        bt.gather(spec, s, F2)


def test_types_count_at_every_depth():   # audit R4
    cfg = {"prereg_dir": "docs/v3", "f2": {**F2, "g0_val": {**F2["g0_val"], "mod": 10.0}}}
    with pytest.raises(ValueError, match="design_b.g0_val"):
        bt.validate(cfg, {"design_b": dict(F2)})
    assert not bt.same(1.0, True) and not bt.same([0.1, 0.3], [0.3, 0.1]) and bt.same({"a": 1, "b": 2}, {"b": 2, "a": 1})


def test_exclude_linked_next_drops_t_plus_1_records_linked_to_earlier_ones():
    r = recs({1560: 200, 1620: 200, 1660: 200, 1720: 200})
    links = [("r1620-0", "r1560-5"), ("r1620-1", "r1620-2"), ("r1720-3", "r1620-9"), ("r1720-4", "r1720-5"),
             ("r1620-7", "r1620-0"),                     # chain: r1620-7 reaches window t only through r1620-0
             ("r1660-1", "r1720-6"), ("r1720-6", "r1560-6")]
    ex = bt.exclude_linked_next(r, links)
    assert [e["excluded_ids"] for e in ex] == [["r1620-0", "r1620-7"], ["r1660-1"], ["r1720-3", "r1720-6"]]
    assert [e["excluded_n"] for e in ex] == [2, 1, 2]
    assert [e["excluded_direct_n"] for e in ex] == [1, 0, 2]   # t1: r1660-1 reaches 1560 only via a 1720 record
    with pytest.raises(ValueError, match="outside"):
        bt.exclude_linked_next(r, [("r1620-0", "zz")])


def test_split_cli_applies_the_exclusion_switch(tmp_path):
    rows = _abc_rows({1560: 200, 1620: 200, 1660: 200, 1720: 200})
    t1 = next(i for i, x in enumerate(rows) if x["id"] == "r1620-0")
    rows[t1]["abc"] = rows[0]["abc"]                                        # a t+1 copy of a window-t piece
    for on in (False, True):
        build, repo, cfg = _world(tmp_path / f"w{on}", rows, f2={**F2, "exclude_linked_next": on})
        out = tmp_path / f"s{on}"
        bt.main(["split", "--config", str(cfg), "--build", str(build), "--out", str(out), "--repo", str(repo)])
        tr = json.loads((out / "splits.json").read_text())["transitions"]
        nxt = {json.loads(x)["id"] for x in open(out / "t0" / "next.jsonl")}
        assert ("r1620-0" in nxt) != on and tr[0]["next_used"] == len(nxt)
        assert tr[0]["next_excluded_linked"] == (tr[0]["next_n"] - len(nxt)) and (tr[0]["next_excluded_linked"] >= 1) == on
        assert tr[0]["next_excluded_direct"] <= tr[0]["next_excluded_linked"] and (tr[0]["next_excluded_direct"] >= 1) == on


def test_check_stamp_asks_the_project_repo_not_the_stamps_own(tmp_path):   # audit T1
    import subprocess as sp
    build, repo, cfg, s = _split(tmp_path)
    good = _stamp(repo, cfg, s, build)
    assert bt.check_stamp(s, good, repo)
    fake = tmp_path / "fakerepo"
    fake.mkdir()
    (fake / "stamp.json").write_text(good.read_text())
    g = ["git", "-C", str(fake), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run(["git", "init", "-q", "-b", "main", str(fake)], check=True)
    sp.run([*g, "add", "stamp.json"], check=True)
    sp.run([*g, "commit", "-q", "-m", "s"], check=True)
    with pytest.raises(ValueError, match="not inside the project repository"):
        bt.check_stamp(s, fake / "stamp.json", repo)


def test_repo_must_be_the_codes_own_repository(tmp_path):   # audit T2
    import subprocess as sp
    here = Path(bt.__file__).resolve().parent
    assert REAL_CHECK_REPO(here) == here
    other = tmp_path / "clone"
    sp.run(["git", "init", "-q", "-b", "main", str(other)], check=True)
    with pytest.raises(ValueError, match="not the repository this code runs from"):
        REAL_CHECK_REPO(other)
    with pytest.raises(ValueError, match="not the repository this code runs from"):
        REAL_CHECK_REPO(tmp_path / "nowhere")
