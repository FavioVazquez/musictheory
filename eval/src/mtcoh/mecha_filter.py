"""The v3 mechanism (a) filter (docs/v3/PREREGISTRATION.md 12.2 step 2; director's M10 ruling, 2026-12-03).

Detector-free (it imports the score reader, mtcoh, Experiment C's frozen population code, mtselect's voice-bound rule
and the copy check; never a feature detector, never mtgate). The model lane samples each round's pool and scores its
C_0 NLLs. This filter keeps the survivors. The model lane then ranks them (H_k's NLL, or a seeded shuffle for L0), and
only its kept list trains anything.

Per pool sample, in 12.2 step 2's order; a rejected sample is charged to the first rule it fails:
  floor    the stage's selection floor (6.3): C's rhythm populations R AND N (director 2026-12-03: both, in every
           round and arm, L0 included) plus every pitch floor that floors_selection.json marks "selection" (stage 1:
           top-voice stepwise >= its p5-of-val threshold; a NaN measure does not remove a piece, gate ruling (a)).
           A selected pitch floor without a detector-free implementation here is refused, not skipped.
  copy     the v2 section 7 copy rule: a copied span of >= 4 bars against the stage's training split (c_train).
  c0_nll   NLL per token under C_0 <= its 90th percentile (numpy linear) over c_val (v2 arm C/E step 4; "<=" survives).
  voices   the sounding-voice count within the frozen voice bound (selection_numbers.json: v2's rule, p1-p99
           inclusive, numpy "nearest", of c_train's voice counts; computed once, committed before any round).

Inputs of one round dir (written by the model lane): pool/ (an mt-sample pool, rows "unseen": true), c0_nll.jsonl,
val_c0_nll.jsonl, inputs.json {pool_manifest_sha256, c0_nll_sha256, val_c0_nll_sha256, c_train_sha256,
build_manifest_sha256}. Every sha is recomputed from the files and must match; the pool's is the frozen-manifest form
(mteval.freezing.hash_manifest: each row plus its ABC). The filter runs only from a committed tree (its code, the
selection record and selection_numbers.json clean against HEAD) and writes survivors.json:
  {filter, filter_sha256, eval_commit, inputs (copied), thresholds, selection_record_sha256,
   selection_numbers_sha256, val_p90, survivors (pool index order), rejected {reason: n}, rejected_ids {reason: [ids]},
   n_pool}

  python -I -m mtcoh.mecha_filter numbers --build-dir B --out eval/v3/stage1/selection_numbers.json
  python -I -m mtcoh.mecha_filter pool-sha --pool R/pool        (the pool_manifest_sha256 for inputs.json)
  python -I -m mtcoh.mecha_filter filter --round-dir R --build-dir B [--workers 4] --out R/survivors.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing as mp
import subprocess
import sys
from pathlib import Path

import numpy as np

_REPO = Path(__file__).resolve().parents[3]
if str(_REPO / "experiment_c/src") not in sys.path:
    sys.path.insert(0, str(_REPO / "experiment_c/src"))

from expc.coherence import passes, passes_r  # noqa: E402
from expc.pools import strip_unseen_mark  # noqa: E402
from mtcoh.coherence import check_length, voice_count  # noqa: E402
from mtcoh.selection import top_stepwise  # noqa: E402
from mteval.piece import parse_abc  # noqa: E402

NAME = "mtcoh.mecha_filter"
REASONS = ("floor", "copy", "c0_nll", "voices")
COPY_BARS = 4.0
SELECTION_RECORD = _REPO / "eval/v3/stage1/floors_selection.json"
SELECTION_NUMBERS = _REPO / "eval/v3/stage1/selection_numbers.json"
C_PREREG = _REPO / "experiment_c/prereg.json"
C_PREREG_SHA256 = "76b46d7938961be0c6b9d9609708f817d264768c33aee7cc7f439716061d2162"
PITCH_IMPL = {"pf_top_stepwise": top_stepwise}  # detector-free implementations of the pitch floors


class Refused(SystemExit):
    pass


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git(*args: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(_REPO), *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def committed(paths: list[Path]) -> str:
    for p in paths:
        rel = str(p.resolve().relative_to(_REPO.resolve()))
        if _git("ls-files", "--error-unmatch", rel)[0] != 0 or _git("diff", "--quiet", "HEAD", "--", rel)[0] != 0:
            raise Refused(f"{rel} is not committed: the filter runs only from a committed tree")
    return _git("rev-parse", "HEAD")[1]


def _split(build_dir: Path, name: str) -> tuple[Path, str]:
    files = json.load(open(build_dir / "manifest.json", encoding="utf-8"))["files"]
    rel = f"c1750/{name}.jsonl"
    p = build_dir / rel
    if rel not in files or _sha(p) != files[rel]["sha256"]:
        raise Refused(f"{p} does not match its build manifest")
    return p, files[rel]["sha256"]


def pool_manifest_sha256(pool_dir: str) -> str:
    """sha256 of the pool's frozen-manifest digests: {"samples": {sample_id: sha256(row + ABC)}, "index_sha256"}
    (mteval.freezing.hash_manifest's two content fields; its checkpoint paths are left out, as they depend on where
    the files are found). `python -I -m mtcoh.mecha_filter pool-sha --pool D` prints it for inputs.json."""
    from mteval.freezing import hash_manifest

    m = hash_manifest(pool_dir)
    return hashlib.sha256(json.dumps({"samples": m["samples"], "index_sha256": m["index_sha256"]},
                                     sort_keys=True).encode()).hexdigest()


def selection_numbers(build_dir: str) -> dict:
    from mtselect.select import reference_voice_bounds

    b = Path(build_dir)
    p, sha = _split(b, "train")
    lo, hi = reference_voice_bounds(str(p), None)
    return {"rule": "v2's voice bound (mtselect.select.reference_voice_bounds): p1-p99 inclusive, numpy 'nearest', of "
                    "the sounding-voice count over the training split (pieces with an attack); director 2026-12-03",
            "voice_bound": [int(lo), int(hi)], "inputs": {"c1750/train.jsonl": sha,
                                                          "build_manifest_sha256": _sha(b / "manifest.json")}}


# ------------------------------------------------------------------------------------------ the per-piece rules

_CTX: dict = {}


def _piece_checks(job):
    """(sample_id, floor_ok, copy_ok, voices) for one pool sample."""
    sid, abc = job
    pops, pitch, index = _CTX["pops"], _CTX["pitch"], _CTX["index"]
    try:
        p = parse_abc(strip_unseen_mark(abc) or "")
        check_length(p)
    except Exception:  # noqa: BLE001 - unparseable or over the length cap fails the floor
        return sid, False, False, 0
    floor = bool(p.bars) and passes_r(p, pops["R"]) and passes(p, pops["N"])
    for name, thr in pitch.items():
        v = PITCH_IMPL[name](p)
        if not math.isnan(v) and v < thr:  # NaN: the floor does not apply (gate ruling (a))
            floor = False
    from mteval.copying import longest_copy

    copy_ok = longest_copy(p, index).longest_bars < COPY_BARS
    return sid, floor, copy_ok, int(voice_count(p))


def _nll_rows(path: Path) -> dict[str, float]:
    out = {}
    for ln in open(path, encoding="utf-8"):
        if ln.strip():
            r = json.loads(ln)
            rid = r.get("sample_id", r.get("id"))  # "sample_id" or "id" (model lane 2026-12-03)
            if rid is None:
                raise Refused(f"{path}: a row without sample_id / id")
            out[str(rid)] = float(r["nll_per_token"])
    return out


def run_filter(round_dir: str, build_dir: str, workers: int = 4, check_commit: bool = True) -> dict:
    from mteval.copying import CopyIndex
    from mteval.io import iter_run

    rd, b = Path(round_dir), Path(build_dir)
    inputs = json.load(open(rd / "inputs.json", encoding="utf-8"))
    head = committed([Path(__file__), _REPO / "eval/src/mtcoh/selection.py", SELECTION_RECORD,
                      SELECTION_NUMBERS]) if check_commit else None
    # inputs: every sha recomputed
    have = {"pool_manifest_sha256": pool_manifest_sha256(str(rd / "pool")),
            "c0_nll_sha256": _sha(rd / "c0_nll.jsonl"), "val_c0_nll_sha256": _sha(rd / "val_c0_nll.jsonl"),
            "build_manifest_sha256": _sha(b / "manifest.json")}
    train_p, train_sha = _split(b, "train")
    have["c_train_sha256"] = train_sha
    bad = [k for k, v in have.items() if inputs.get(k) != v]
    if bad:
        raise Refused(f"inputs.json does not match the files: {bad}")
    items = list(iter_run(str(rd / "pool")))
    if not items or any(it.meta.get("unseen") is not True for it in items):
        raise Refused("every pool row must be marked unseen (v3 section 0 item 6)")
    # thresholds
    if _sha(C_PREREG) != C_PREREG_SHA256:
        raise Refused("experiment_c/prereg.json is not the frozen one")
    pops = json.load(open(C_PREREG, encoding="utf-8"))["populations"]
    sel = json.load(open(SELECTION_RECORD, encoding="utf-8"))["floors"]
    pitch = {k: float(v["threshold_p5_val"]) for k, v in sel.items() if v["selection"]}
    missing = sorted(set(pitch) - set(PITCH_IMPL))
    if missing:
        raise Refused(f"selected pitch floors without a detector-free implementation: {missing}")
    vb = json.load(open(SELECTION_NUMBERS, encoding="utf-8"))
    if vb["inputs"]["c1750/train.jsonl"] != train_sha:
        raise Refused("selection_numbers.json was computed on another training split")
    lo, hi = vb["voice_bound"]
    val_ids = {json.loads(ln)["id"] for ln in open(_split(b, "val")[0], encoding="utf-8") if ln.strip()}
    val = _nll_rows(rd / "val_c0_nll.jsonl")
    if set(val) != {str(i) for i in val_ids}:
        raise Refused("val_c0_nll.jsonl must hold exactly the c_val records")
    p90 = float(np.percentile(np.asarray(list(val.values()), dtype=float), 90))
    nll = _nll_rows(rd / "c0_nll.jsonl")
    if set(nll) != {it.id for it in items}:
        raise Refused("c0_nll.jsonl must hold exactly the pool's samples")
    # the copy index over c_train, then the per-piece checks
    train = [json.loads(ln) for ln in open(train_p, encoding="utf-8") if ln.strip()]
    _CTX.update(pops=pops, pitch=pitch,
                index=CopyIndex.build((str(r["id"]), parse_abc(r["abc"])) for r in sorted(train, key=lambda r: r["id"])))
    with mp.get_context("fork").Pool(max(1, workers)) as pool:
        res = {sid: (f, c, v) for sid, f, c, v in pool.imap(_piece_checks, [(it.id, it.abc) for it in items],
                                                            chunksize=8)}
    survivors, rejected_ids = [], {r: [] for r in REASONS}
    for it in items:
        f, c, v = res[it.id]
        why = ("floor" if not f else "copy" if not c else "c0_nll" if not nll[it.id] <= p90
               else "voices" if not (lo <= v <= hi) else None)
        (rejected_ids[why].append(it.id) if why else survivors.append(it.id))
    return {"filter": NAME, "filter_sha256": _sha(Path(__file__)), "eval_commit": head, "inputs": inputs,
            "thresholds": {"rhythm": {"R": pops["R"], "N": pops["N"], "rule": "both R and N"}, "pitch": pitch,
                           "voice_bound": [lo, hi], "val_p90": p90, "copy_bars": COPY_BARS},
            "selection_record_sha256": _sha(SELECTION_RECORD), "selection_numbers_sha256": _sha(SELECTION_NUMBERS),
            "voice_bound_sha256": _sha(SELECTION_NUMBERS),  # the model lane's name for the same file
            "val_p90": p90, "survivors": survivors, "rejected": {r: len(v) for r, v in rejected_ids.items()},
            "rejected_ids": rejected_ids, "n_pool": len(items)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog=NAME)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("numbers")
    n.add_argument("--build-dir", required=True)
    n.add_argument("--out", required=True)
    ps = sub.add_parser("pool-sha")
    ps.add_argument("--pool", required=True)
    f = sub.add_parser("filter")
    f.add_argument("--round-dir", required=True)
    f.add_argument("--build-dir", required=True)
    f.add_argument("--workers", type=int, default=4)
    f.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "pool-sha":
        print(pool_manifest_sha256(a.pool))
        return 0
    rec = selection_numbers(a.build_dir) if a.cmd == "numbers" else run_filter(a.round_dir, a.build_dir, a.workers)
    Path(a.out).write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"-> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
