"""Freezing generations before scoring (charter rule 4).

`freeze` writes eval/frozen/<run>.json: sha256 of every sample's full index row plus its ABC, the sha256 of
index.jsonl, of every checkpoint file named in the rows, and sample counts per (arm, train_seed). `check_frozen`
accepts a run only when that manifest is tracked by git, unchanged against HEAD and matches the files on disk.
This module imports no detector code, so the arm C selection package can use it.
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import date

from .io import iter_run

EVAL_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FROZEN_DIR = os.path.join(EVAL_DIR, "frozen")  # tracked in git (runs/ is git-ignored)
CACHE_DIR = os.path.join(EVAL_DIR, "out", "runs")  # per-run caches live here, never inside runs/


def _sha_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ckpt_key(path: str) -> str:
    """A checkpoint's key in a manifest: repository-relative (runs/<run>/ckpt/best.pt), so that manifests carry no
    machine paths. An absolute path is cut at its first /runs/; anything else is kept as given. The 67 phase-one
    manifests written with absolute keys were rewritten to these keys on 2026-11-26 (eval/frozen/README.md).
    check_frozen compares keys in this form on both sides. `freeze` writes keys as the sample rows give them unless
    relative_keys=True (`eval freeze --relative-keys`): arm E verifies v2 freezes with the eval code pinned at the
    manifest-amendment commit, whose check compares raw keys, so v2 freezes keep the old form until the v2 reports are
    final (director, 2026-11-26)."""
    p = str(path)
    if os.path.isabs(p) and "/runs/" in p:
        return "runs/" + p.split("/runs/", 1)[1]
    return p


def _ckpt_keys(ck: dict) -> dict | None:
    """Normalise a manifest's checkpoint keys; None if two keys collapse onto one with different hashes."""
    out: dict = {}
    for k, v in ck.items():
        n = ckpt_key(k)
        if n in out and out[n] != v:
            return None
        out[n] = v
    return out


def run_name(run_dir: str) -> str:
    return os.path.basename(os.path.normpath(run_dir))


def manifest_path(run_dir: str, frozen_dir: str | None = None) -> str:
    return os.path.join(frozen_dir or FROZEN_DIR, f"{run_name(run_dir)}.json")


def hash_manifest(run_dir: str, relative_keys: bool = False) -> dict:
    """Per sample: sha256 of its full index row plus its ABC; plus index.jsonl itself, checkpoint files and counts."""
    samples: dict[str, str] = {}
    counts: dict[str, int] = {}
    ckpts: set[str] = set()
    for it in iter_run(run_dir, _for_manifest=True):
        row = json.dumps(it.meta, sort_keys=True)
        samples[it.id] = hashlib.sha256((row + "\n" + (it.abc or "")).encode("utf-8")).hexdigest()
        key = f"{it.meta.get('arm')}|{it.meta.get('train_seed')}"
        counts[key] = counts.get(key, 0) + 1
        if it.meta.get("checkpoint"):
            ckpts.add(str(it.meta["checkpoint"]))
    sdir = os.path.join(run_dir, "samples") if os.path.isdir(os.path.join(run_dir, "samples")) else run_dir
    idx = os.path.join(sdir, "index.jsonl")
    ck = {}
    for c in sorted(ckpts):
        # model-lane rows give checkpoint paths relative to the repository root (runs/R/ckpt/best.pt) of the worktree
        # that generated them, which may not be this one: also try every ancestor of the run dir
        anc, ups = os.path.abspath(run_dir), []
        while os.path.dirname(anc) != anc:
            anc = os.path.dirname(anc)
            ups.append(os.path.join(anc, c))
        for cand in (c, os.path.join(run_dir, c), os.path.join(os.path.dirname(EVAL_DIR), c), *ups):
            if os.path.isfile(cand):
                ck[ckpt_key(c) if relative_keys else c] = _sha_file(cand)
                break
        else:
            ck[ckpt_key(c) if relative_keys else c] = "missing"
    return {"samples": samples, "index_sha256": _sha_file(idx) if os.path.exists(idx) else None,
            "checkpoints": ck, "counts": counts}


def freeze(run_dir: str, frozen_dir: str | None = None, relative_keys: bool = False) -> str:
    """Write eval/frozen/<run>.json. It must be committed to git before `report` will score the run."""
    m = hash_manifest(run_dir, relative_keys=relative_keys)
    path = manifest_path(run_dir, frozen_dir)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    m["created"] = date.today().isoformat()
    m["run"] = run_name(run_dir)
    m["n"] = len(m["samples"])
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(m, fh, indent=0, sort_keys=True)
    return path


def _git(cwd: str, *args: str) -> tuple[int, str]:
    import subprocess

    r = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def check_frozen(run_dir: str, frozen_dir: str | None = None) -> tuple[bool, str, dict]:
    """The manifest must exist, be tracked by git, be unchanged against HEAD, and match the files on disk."""
    path = manifest_path(run_dir, frozen_dir)
    if not os.path.exists(path):
        return False, f"no manifest {path}", {}
    d = os.path.dirname(path)
    rc, _ = _git(d, "ls-files", "--error-unmatch", os.path.basename(path))
    if rc != 0:
        return False, f"{path} is not tracked by git (commit it first)", {}
    rc, _ = _git(d, "diff", "--quiet", "HEAD", "--", os.path.basename(path))
    if rc != 0:
        return False, f"{path} differs from its committed version", {}
    _, log = _git(d, "log", "--diff-filter=A", "--format=%H %cI", "--", os.path.basename(path))
    added = log.splitlines()[-1] if log else ""
    want = json.load(open(path, encoding="utf-8"))
    have = hash_manifest(run_dir)
    have["checkpoints"] = _ckpt_keys(have["checkpoints"])
    want["checkpoints"] = _ckpt_keys(want.get("checkpoints") or {})
    for k in ("samples", "index_sha256", "checkpoints"):
        if want.get(k) != have.get(k):
            n = len(set(want.get("samples", {}).items()) ^ set(have["samples"].items())) if k == "samples" else 1
            return False, f"{k} mismatch ({n} entries differ)", {}
    return True, f"{len(have['samples'])} samples match manifest committed {added}", {
        "manifest": path, "committed": added, "counts": have["counts"]}


