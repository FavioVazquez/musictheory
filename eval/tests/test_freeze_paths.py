"""freeze hashes model-lane checkpoints named relative to the generating worktree's root (runs/R/ckpt/best.pt)."""

import json
import subprocess

from mteval.baselines import write_run
from mteval.freezing import check_frozen, ckpt_key, freeze, hash_manifest


def test_relative_checkpoint_resolved_from_run_ancestors(tmp_path):
    wt = tmp_path / "other-worktree"
    ck = wt / "runs" / "main-s0" / "ckpt" / "best.pt"
    ck.parent.mkdir(parents=True)
    ck.write_bytes(b"weights")
    run = wt / "runs" / "gen-A-s0"
    write_run(str(run), "A", ["X:1\nK:C\nC4|]"], 1, {"train_seed": 0})
    idx = run / "samples" / "index.jsonl"
    rows = [dict(json.loads(l), checkpoint="runs/main-s0/ckpt/best.pt") for l in open(idx)]
    idx.write_text("".join(json.dumps(r) + "\n" for r in rows))
    m = hash_manifest(str(run))
    assert m["checkpoints"]["runs/main-s0/ckpt/best.pt"] != "missing"


def test_absolute_checkpoint_key_is_repo_relative(tmp_path):
    wt = tmp_path / "wt"
    ck = wt / "runs" / "main-s1" / "ckpt" / "best.pt"
    ck.parent.mkdir(parents=True)
    ck.write_bytes(b"weights")
    run = wt / "runs" / "gen-A-s1"
    write_run(str(run), "A", ["X:1\nK:C\nC4|]"], 1, {"train_seed": 1})
    idx = run / "samples" / "index.jsonl"
    rows = [dict(json.loads(l), checkpoint=str(ck)) for l in open(idx)]
    idx.write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert list(hash_manifest(str(run))["checkpoints"]) == [str(ck)]  # default: raw keys, byte-identical to before
    m = hash_manifest(str(run), relative_keys=True)
    assert list(m["checkpoints"]) == ["runs/main-s1/ckpt/best.pt"]
    assert ckpt_key("runs/x/ckpt/best.pt") == "runs/x/ckpt/best.pt"


def _git(d, *a):
    subprocess.run(["git", "-C", str(d), *a], check=True, capture_output=True)


def test_check_frozen_accepts_absolute_and_relative_keys(tmp_path):
    wt = tmp_path / "wt"
    ck = wt / "runs" / "main-s2" / "ckpt" / "best.pt"
    ck.parent.mkdir(parents=True)
    ck.write_bytes(b"weights")
    run = wt / "runs" / "gen-A-s2"
    write_run(str(run), "A", ["X:1\nK:C\nC4|]"], 1, {"train_seed": 2})
    idx = run / "samples" / "index.jsonl"
    rows = [dict(json.loads(l), checkpoint=str(ck)) for l in open(idx)]
    idx.write_text("".join(json.dumps(r) + "\n" for r in rows))
    fz = tmp_path / "frozen"
    path = freeze(str(run), str(fz), relative_keys=True)
    _git(fz, "init", "-q")
    _git(fz, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "add", "gen-A-s2.json")
    _git(fz, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "relative")
    assert check_frozen(str(run), str(fz))[0]
    d = json.load(open(path))
    d["checkpoints"] = {str(ck): v for v, in [tuple(d["checkpoints"].values())]}
    json.dump(d, open(path, "w"), indent=0, sort_keys=True)
    _git(fz, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-am", "legacy absolute")
    assert check_frozen(str(run), str(fz))[0]
    d["checkpoints"] = {str(ck): "0" * 64}
    json.dump(d, open(path, "w"), indent=0, sort_keys=True)
    _git(fz, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-am", "wrong hash")
    assert not check_frozen(str(run), str(fz))[0]
