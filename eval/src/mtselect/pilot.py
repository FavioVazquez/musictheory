"""Pilot coherence gate (v2 pre-registration section 3.5). Detector-free by construction.

Reads a frozen pilot run (500 arm-A samples of the v2 recipe, main1909, train_seed 9), the experiment's val split
(coherence floors, OMR records excluded) and the experiment's training split (copy index). Imports only mtcoh,
the copy check (mteval.copying), the freeze check and the run reader; never a detector, trend metric, classifier or
the report (tests enforce it). The pilot's samples are never rendered or scored by a detector.

Gate: share of all pilot samples that pass the coherence floor AND are not disqualified copies (copied span >= 4 bars)
>= 0.50. If it fails, the one pre-declared remedy (double the budget, retrain the pilot once, re-measure) is the
model lane's; this code only measures and writes the result.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os

from mtcoh.coherence import coherent_item, experiment_floors, scored
from mteval.copying import CopyIndex, longest_copy
from mteval.freezing import check_frozen
from mteval.io import iter_jsonl, iter_run
from mteval.piece import parse_abc

from .inputs import pinned_split, require_unseen

GATE = 0.5
N_PILOT = 500
DISQUALIFY_BARS = 4


def copy_index(train_jsonl: str, experiment: str, index_path: str | None = None) -> CopyIndex:
    if index_path:  # a saved index must be of exactly this experiment's train.jsonl
        idx = CopyIndex.load(index_path)
        want = {it.id for it in iter_jsonl(train_jsonl, experiment) if it.abc}
        if set(idx.ids) != want:
            raise SystemExit(f"{index_path}: indexes {len(set(idx.ids))} pieces, not the {len(want)} of {train_jsonl}")
        return idx
    if os.path.basename(train_jsonl) != "train.jsonl":
        raise SystemExit("the copy index must be built from the experiment's train.jsonl")
    return CopyIndex.build((it.id, parse_abc(it.abc)) for it in iter_jsonl(train_jsonl, experiment) if it.abc)


def gate(run_dir: str, val_jsonl: str, train_jsonl: str, experiment: str, index_path: str | None = None,
         frozen_dir: str | None = None, require_frozen: bool = True, gate_share: float = GATE,
         n_expected: int = N_PILOT) -> dict:
    require_unseen(run_dir)
    inputs = None
    if require_frozen:
        from mtcoh.frozen import numbers

        ok, msg, _ = check_frozen(run_dir, frozen_dir)
        if not ok:
            raise SystemExit(f"pilot run {run_dir} is not frozen: {msg}")
        inputs = [pinned_split(val_jsonl), pinned_split(train_jsonl)]
        fl = {"floors": numbers()["experiments"][experiment]["floors"], "source": "eval/v2/frozen_numbers.json"}
    else:
        fl = experiment_floors(val_jsonl, experiment)
    idx = copy_index(train_jsonl, experiment, index_path)
    n = n_coh = n_copy = n_both = n_err = 0
    for it in iter_run(run_dir):
        n += 1
        c = coherent_item(it.abc or "", it.meta, fl["floors"])
        try:
            bars = longest_copy(scored(it.abc or "", it.meta), idx).longest_bars
        except Exception:  # noqa: BLE001 - unparsable: counted as an error, never as coherent
            bars, n_err = 0, n_err + 1
        is_copy = bars is not None and bars >= DISQUALIFY_BARS
        n_coh += c["ok"]
        n_copy += is_copy
        n_both += c["ok"] and not is_copy
    share = n_both / n if n else 0.0
    return {"run": run_dir, "experiment": experiment, "n": n, "n_expected": n_expected, "count_ok": n == n_expected,
            "n_coherent": n_coh, "n_disqualified_copies": n_copy, "n_coherent_not_copy": n_both,
            "n_copy_errors": n_err, "share_coherent_not_copy": share, "copy_rate": n_copy / n if n else 0.0,
            "gate": gate_share, "passed": bool(n == n_expected and share >= gate_share), "floors": fl,
            "copy_index_ids_sha256": hashlib.sha256("\n".join(sorted(idx.ids)).encode()).hexdigest(),
            "inputs_pinned": inputs, "rule": "v2 section 3.5: (coherent and not a disqualified copy) / all pilot samples >= gate"}


def main(argv=None):
    p = argparse.ArgumentParser(prog="pilot-gate", description=__doc__.split("\n\n")[0])
    p.add_argument("--run", required=True, help="frozen pilot run dir (500 arm-A samples)")
    p.add_argument("--val", required=True, help="the experiment's val.jsonl (floors, OMR excluded)")
    p.add_argument("--train", required=True, help="the experiment's train.jsonl (copy index)")
    p.add_argument("--copy-index", help="a saved index of the same train.jsonl (eval index)")
    p.add_argument("--experiment", default="main1909")
    p.add_argument("--frozen-dir")
    p.add_argument("--out", required=True, help="gate result json")
    a = p.parse_args(argv)
    r = gate(a.run, a.val, a.train, a.experiment, a.copy_index, a.frozen_dir)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(r, fh, indent=1)
    print(json.dumps({k: r[k] for k in ("n", "share_coherent_not_copy", "copy_rate", "passed")}))


if __name__ == "__main__":
    main()
