"""The v3 mechanism (a) filter in B mode (docs/v3/PREREGISTRATION.md 12.2 step 2, "B mode"; F2 leakage audit M2;
director's rulings, 2026-12-04).

A B-tuning lineage of window t (12.3) runs the same filter steps as mtcoh.mecha_filter (the arms' filter), with three
inputs replaced, so that none reads a work dated after the end of t or a c_val piece:
  val          (v)'s val: window t's B val slice, g0_val.jsonl, never c_val. val_c0_nll.jsonl must hold exactly its
               records. The build's c1750/val.jsonl is never opened.
  copy index   (iv)'s copy index: the c_train records with A <= the end of t, g0_train.jsonl + g0_val.jsonl.
  voice bound  (iii): always recomputed per t by the same rule (mtselect.select.reference_voice_bounds, v2's p1-p99
               "nearest", inclusive) on g0_train.jsonl. No run-time option. The bound is written to the round record.
Unchanged: (i) C's R and N; (ii) the selection floor's frozen thresholds (6.3's numbers from c_val, a residual
disclosed in 12.3); the first-reason order; the record's fields (check_survivors' interface).

Checks, every one refusing on a mismatch:
  - (with check_commit) the listed files are committed (mecha_filter.committed) and every tree the filter depends on
    is clean: no change, untracked or ignored file under eval/src, eval/v3/stage1, experiment_c/src or
    experiment_c/prereg.json (mtcoh.filter_guard; model lane's M4 audit);
  - the btune stamp is committed on main with these bytes (with check_commit), names this splits.json's sha256 and
    the build's manifest;
  - splits.json's row t is window t (1550-1599, 1600-1649, 1650-1699) and names the two split files' sha256;
  - the window is re-derived from the build's c_train itself: g0_train + g0_val must be exactly the c_train records
    with expc_availability_year <= the end of t, equal as records, the two parts disjoint and non-empty. So no window
    t+1 record and no c_val piece can enter, whatever the split dir holds;
  - inputs.json adds g0_train_sha256, g0_val_sha256, btune_splits_sha256, btune_stamp_sha256 and window to the arm
    mode's keys, every value recomputed from the files.

The per-piece rules are mtcoh.mecha_filter's own functions (imported, not copied), so mecha_filter.py stays
byte-identical under A7's pin and the arms' filter is unchanged by bytes. The values are computed in memory from the
ABC (no cached feature table; pandas is never imported).

  python -I -m mtcoh.mecha_filter_b filter --round-dir R --build-dir B --btune-split S --window 0 \\
      --btune-stamp model/btune/stamps/<name>.json [--workers 4] --out R/survivors.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing as mp
import subprocess
from pathlib import Path

import numpy as np

from mtcoh import mecha_filter as mf
from mtcoh.filter_guard import require_clean_trees
from mteval.piece import parse_abc

NAME = "mtcoh.mecha_filter_b"
SELECTION_PY = mf._REPO / "eval/src/mtcoh/selection.py"
# windows by availability year A (2.6), as mtmodel.btune's WINDOWS / TRANSITIONS / YEAR_KEY
B_WINDOWS = ((1550, 1599), (1600, 1649), (1650, 1699), (1700, 1749))
B_TRANSITIONS = ((0, 1), (1, 2), (2, 3))
YEAR_KEY = "expc_availability_year"
MAIN_REF = "refs/heads/main"
Refused = mf.Refused


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in open(path, encoding="utf-8") if ln.strip()]


def stamp_on_main(stamp: Path) -> None:
    """The btune stamp must be committed on main with these very bytes (as mtmodel.btune.check_stamp)."""
    try:
        rel = str(stamp.resolve().relative_to(mf._REPO.resolve()))
    except ValueError:
        raise Refused(f"{stamp}: the btune stamp is not inside the repository") from None
    r = subprocess.run(["git", "-C", str(mf._REPO), "show", f"{MAIN_REF}:{rel}"], capture_output=True)
    if r.returncode != 0 or r.stdout != stamp.read_bytes():
        raise Refused(f"{rel}: the btune stamp is not committed on main as it is")


def b_window(build_dir: Path, split_dir: Path, window: int, stamp: Path, check_commit: bool = True) -> dict:
    """Window t's g0_train / g0_val, checked against the stamp and splits.json, and re-derived from the build's
    c_train (see the module text). Returns the paths, records and sha256s."""
    if window not in range(len(B_TRANSITIONS)):
        raise Refused(f"window must be one of 0..{len(B_TRANSITIONS) - 1} (2.6)")
    if check_commit:
        stamp_on_main(stamp)
    st = json.load(open(stamp, encoding="utf-8"))
    splits_p = split_dir / "splits.json"
    if st.get("splits_sha256") != mf._sha(splits_p):
        raise Refused(f"{splits_p} is not the splits.json the btune stamp checked")
    if st.get("build_manifest_sha256") != mf._sha(build_dir / "manifest.json"):
        raise Refused("the btune stamp was made on another build")
    lo, end = B_WINDOWS[B_TRANSITIONS[window][0]]
    row = json.load(open(splits_p, encoding="utf-8"))["transitions"][window]
    if row.get("t") != f"{lo}-{end}":
        raise Refused(f"splits.json transition {window} is {row.get('t')!r}, not {lo}-{end}")
    files = {}
    for name in ("g0_train", "g0_val"):
        p = split_dir / f"t{window}" / f"{name}.jsonl"
        if not p.is_file() or mf._sha(p) != row.get(f"{name}_sha256"):
            raise Refused(f"{p} is not the {name} the stamped splits.json names")
        files[name] = (p, row[f"{name}_sha256"])
    train_p, train_sha = mf._split(build_dir, "train")
    c_train = {str(r["id"]): r for r in _jsonl(train_p)}
    want = {i for i, r in c_train.items() if isinstance(r.get(YEAR_KEY), int) and r[YEAR_KEY] <= end}
    recs = {name: _jsonl(p) for name, (p, _) in files.items()}
    ids = {name: [str(r["id"]) for r in rs] for name, rs in recs.items()}
    tr, va = set(ids["g0_train"]), set(ids["g0_val"])
    if len(tr) != len(ids["g0_train"]) or len(va) != len(ids["g0_val"]) or tr & va:
        raise Refused("g0_train / g0_val repeat a record or share one")
    if tr | va != want:
        raise Refused(f"g0_train + g0_val are not the c_train records with {YEAR_KEY} <= {end} "
                      f"({len((tr | va) - want)} extra, {len(want - (tr | va))} missing)")
    if any(r != c_train[str(r["id"])] for rs in recs.values() for r in rs):
        raise Refused("a g0_train / g0_val record differs from its c_train record")
    if not tr or not va:
        raise Refused("window t's g0_train or g0_val is empty")
    return {"window": window, "t": f"{lo}-{end}", "end": end, "files": files, "records": recs,
            "c_train_sha256": train_sha, "splits_sha256": mf._sha(splits_p), "stamp_sha256": mf._sha(stamp)}


def run_filter_b(round_dir: str, build_dir: str, split_dir: str, window: int, stamp: str, workers: int = 4,
                 check_commit: bool = True) -> dict:
    from mteval.copying import CopyIndex
    from mteval.io import iter_run
    from mtselect.select import reference_voice_bounds

    rd, b = Path(round_dir), Path(build_dir)
    inputs = json.load(open(rd / "inputs.json", encoding="utf-8"))
    head = None
    if check_commit:
        head = mf.committed([Path(__file__), Path(mf.__file__), SELECTION_PY, mf.SELECTION_RECORD])
        require_clean_trees()  # every file under the filter's trees, not only the listed ones (M4 audit)
    bw = b_window(b, Path(split_dir), int(window), Path(stamp), check_commit)
    # inputs: every sha recomputed
    have = {"pool_manifest_sha256": mf.pool_manifest_sha256(str(rd / "pool")),
            "c0_nll_sha256": mf._sha(rd / "c0_nll.jsonl"), "val_c0_nll_sha256": mf._sha(rd / "val_c0_nll.jsonl"),
            "build_manifest_sha256": mf._sha(b / "manifest.json"), "c_train_sha256": bw["c_train_sha256"],
            "g0_train_sha256": bw["files"]["g0_train"][1], "g0_val_sha256": bw["files"]["g0_val"][1],
            "btune_splits_sha256": bw["splits_sha256"], "btune_stamp_sha256": bw["stamp_sha256"],
            "window": bw["window"]}
    bad = [k for k, v in have.items() if inputs.get(k) != v]
    if bad:
        raise Refused(f"inputs.json does not match the files: {bad}")
    items = list(iter_run(str(rd / "pool")))
    if not items or any(it.meta.get("unseen") is not True for it in items):
        raise Refused("every pool row must be marked unseen (v3 section 0 item 6)")
    # thresholds: (i) and (ii) as the arms' filter, from the same frozen files
    if mf._sha(mf.C_PREREG) != mf.C_PREREG_SHA256:
        raise Refused("experiment_c/prereg.json is not the frozen one")
    pops = json.load(open(mf.C_PREREG, encoding="utf-8"))["populations"]
    sel = json.load(open(mf.SELECTION_RECORD, encoding="utf-8"))["floors"]
    pitch = {k: float(v["threshold_p5_val"]) for k, v in sel.items() if v["selection"]}
    missing = sorted(set(pitch) - set(mf.PITCH_IMPL))
    if missing:
        raise Refused(f"selected pitch floors without a detector-free implementation: {missing}")
    # (iii) recomputed on window t's g0_train
    lo, hi = (int(x) for x in reference_voice_bounds(str(bw["files"]["g0_train"][0]), None))
    # (v) val = window t's g0_val, never c_val
    val = mf._nll_rows(rd / "val_c0_nll.jsonl")
    if set(val) != {str(r["id"]) for r in bw["records"]["g0_val"]}:
        raise Refused("val_c0_nll.jsonl must hold exactly window t's g0_val records")
    p90 = float(np.percentile(np.asarray(list(val.values()), dtype=float), 90))
    nll = mf._nll_rows(rd / "c0_nll.jsonl")
    if set(nll) != {it.id for it in items}:
        raise Refused("c0_nll.jsonl must hold exactly the pool's samples")
    # (iv) the copy index over the c_train records with A <= the end of t, then mecha_filter's per-piece checks
    index_recs = sorted(bw["records"]["g0_train"] + bw["records"]["g0_val"], key=lambda r: str(r["id"]))
    index_ids = [str(r["id"]) for r in index_recs]
    mf._CTX.update(pops=pops, pitch=pitch,
                   index=CopyIndex.build((str(r["id"]), parse_abc(r["abc"])) for r in index_recs))
    with mp.get_context("fork").Pool(max(1, workers)) as pool:
        res = {sid: (f, c, v) for sid, f, c, v in pool.imap(mf._piece_checks, [(it.id, it.abc) for it in items],
                                                            chunksize=8)}
    survivors, rejected_ids = [], {r: [] for r in mf.REASONS}
    for it in items:
        f, c, v = res[it.id]
        why = ("floor" if not f else "copy" if not c else "c0_nll" if not nll[it.id] <= p90
               else "voices" if not (lo <= v <= hi) else None)
        (rejected_ids[why].append(it.id) if why else survivors.append(it.id))
    return {"filter": NAME, "filter_sha256": mf._sha(Path(__file__)), "mode": "B",
            "base_filter": mf.NAME, "base_filter_sha256": mf._sha(Path(mf.__file__)),
            "selection_sha256": mf._sha(SELECTION_PY), "eval_commit": head, "inputs": inputs,
            "thresholds": {"rhythm": {"R": pops["R"], "N": pops["N"], "rule": "both R and N"}, "pitch": pitch,
                           "voice_bound": [lo, hi],
                           "voice_bound_rule": ("v2's rule (mtselect.select.reference_voice_bounds) recomputed on "
                                                "window t's g0_train (F2 12.2 step 2, B mode; no run-time option)"),
                           "val_p90": p90, "val": "window t's g0_val (no c_val piece read)", "copy_bars": mf.COPY_BARS},
            "selection_record_sha256": mf._sha(mf.SELECTION_RECORD),
            "voice_bound_sha256": bw["files"]["g0_train"][1],  # the file the bound was computed on
            "btune": {"window": bw["window"], "t": bw["t"], "end_of_t": bw["end"],
                      "splits_sha256": bw["splits_sha256"], "stamp_sha256": bw["stamp_sha256"],
                      "g0_train_sha256": bw["files"]["g0_train"][1], "g0_val_sha256": bw["files"]["g0_val"][1],
                      "g0_train_n": len(bw["records"]["g0_train"]), "g0_val_n": len(bw["records"]["g0_val"]),
                      "copy_index": "the c_train records with A <= the end of t (g0_train + g0_val)",
                      "copy_index_n": len(index_ids),
                      "copy_index_ids_sha256": hashlib.sha256("\n".join(index_ids).encode()).hexdigest()},
            "val_p90": p90, "survivors": survivors, "rejected": {r: len(v) for r, v in rejected_ids.items()},
            "rejected_ids": rejected_ids, "n_pool": len(items)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog=NAME)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("filter")
    f.add_argument("--round-dir", required=True)
    f.add_argument("--build-dir", required=True)
    f.add_argument("--btune-split", required=True, help="the btune split dir")
    f.add_argument("--window", type=int, required=True, help="the transition index t (0, 1, 2)")
    f.add_argument("--btune-stamp", required=True, help="the split's stamp, committed on main")
    f.add_argument("--workers", type=int, default=4)
    f.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    rec = run_filter_b(a.round_dir, a.build_dir, a.btune_split, a.window, a.btune_stamp, a.workers)
    Path(a.out).write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"-> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
