"""v3 stage 0.5 choice (docs/v3/PREREGISTRATION.md 3.2 "Gate" and "Choice"; F1.md M7). Reads only BPB, coherence
flags (C's frozen populations R and N, no pitch floor), piece lengths and voice counts: never a style marker, a target
set or an instrument result. Its inputs are written by the eval lane's adapter (eval/src/mtcoh/stage05.py); every
input must carry the adapter's provenance block, and the reference must be the build and tokenizer amendment A1 pins.

Inputs (JSON; fields fixed 2026-12-03, before any run):
- reference: {"c_val_coherent": {"R": share, "N": share},
              "c_train": [{"id": record id, "tokens": n, "notes": n > 0, "voices": n >= 0}, ...],
              "provenance": {"adapter": "mtcoh.stage05", "adapter_sha256": hex, "build_manifest_sha256": hex,
                             "splits": {"<manifest key of c_val>": hex, "<manifest key of c_train>": hex},
                             "tokens_sha256": hex (the tokens.json used), "tokenizer_sha256": hex}}
  c_train tokens = len(tokenizer.encode(record text)): the whole record, header line in, no mode token, no <eos>
  (`python -m mtmodel.stage05 tokens` writes tokens.json = {"tokenizer_sha256", "train_sha256", "counts": {id: n}}).
- each run:  {"name", "context", "starts": "work"|"note", "headers": bool, "note_q": 0.5 (note runs; 0.75 in the
              redesign round; null for work runs), "bpb" (mtmodel.valbpb),
              "samples": [{"seed": n, "tokens": n, "cap_hit": bool, "voices": n >= 0, "coherent": {"R": bool, "N": bool}},
                          ...]  exactly 500, seeds train_seed x 1e6 + 0..499,
              "provenance": {"adapter": "mtcoh.stage05", "adapter_sha256": hex, "run_dir": name,
                             "index_sha256": hex (samples/index.jsonl), "val_bpb_sha256": hex (the run's val_bpb.json),
                             "checkpoint_sha256": hex, "build_manifest_sha256": hex, "tokenizer_sha256": hex}}
  sample tokens = the whole piece in c_train's format (director 2026-12-03): the prompt's text plus the new text, no
  mode token, no <eos>; the sampler's n_piece_tokens = len(encode(prompt_text + new_text)), else the adapter's formula.
  cap_hit = the sample reached the context without <eos> (the generated-token count, kept separate).

Grid (refused otherwise): contexts exactly {2048, 8192}, plus 16384 only if the stage 0.5 log committed on main
(model/reports/v3-stage05-log.md, its "STAGE05_16K:" line; prereg 3.2 needs rules (i) and (ii)) says so and
--with-16k agrees; all 4 cells (work/note x no headers/headers) per context, one run per cell, unique names, run
dirs and checkpoints; every note run at note_q 0.5 (0.75 in the redesign round, which needs the first round's pick
file committed on main with pick null); run and reference provenance agree on build and tokenizer. Every run is
re-derived from its own training run (--runs-root): context, starts, note_q and headers from runs/<run_dir>/
config.json and its data meta.json, checkpoint_sha256 from ckpt/best.pt, seeds from the train seed (verify_run).

Gate (all must hold; thresholds fixed by the prereg, not tuned; every comparison rounds both sides to 12 decimals):
1. coherent share >= c_val's share - 3 points, under each of R and N; cap hits are excluded from the share;
2. KS distance <= 0.15 between the samples' piece lengths and c_train's note-weighted lengths, both censored at the
   cap (the run's context; a cap hit counts as length = cap);
3. cap-hit share <= c_train's note-weighted share of works longer than the cap + 5 points;
4. total-variation distance <= 0.15 between the samples' voice counts {0, 1, 2, 3, 4, 5+} and c_train's
   note-weighted ones (0 = an empty or unparseable sample: its own bin, counted as voices_0, never dropped).
Choice: drop runs that fail; order by context ascending, then work/no headers, work/headers, note/no headers,
note/headers; along that order a later run replaces the pick only if its BPB is lower by >= 1% relative. No run
passing means no pick (the one mechanical redesign round, q = 0.75 for the note-weighted runs, is re-run through
this same script on the full set, with --redesign).

    python -m mtmodel.stage05 choose --reference ref.json --tokens tokens.json --train <build>/c1750/train.jsonl
        --runs run1.json ... --runs-root runs
        --samples-root GATE [--with-16k] [--redesign FIRST_PICK] --out pick.json
Not re-derived here: the coherence flags and voice counts (the eval adapter's; its sha256 is in every provenance
block) and c_val's coherent shares. The pick commit's procedure covers them: a second session re-runs the adapter
on the same inputs and must get byte-identical run and reference JSON (the sha256s pick.json lists).
    python -m mtmodel.stage05 tokens --train <build>/c1750/train.jsonl --tokenizer model/tokenizers/v3/c1750v3/tokenizer.json --out tokens.json
The pick file holds the gate table, the BPB table, the pick, the sha256 of every input and the A1 pins checked, for
the pick commit (3.2 step 5), which comes before any ckpt10/ckpt30 sampling.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from bisect import bisect_right
from pathlib import Path

COHERENT_MARGIN = 0.03
KS_MAX = 0.15
CAP_MARGIN = 0.05
TV_MAX = 0.15
ONE_PERCENT = 0.01
ORDER = {("work", False): 0, ("work", True): 1, ("note", False): 2, ("note", True): 3}
GRID_CONTEXTS = (2048, 8192)
SIXTEEN_K = 16384
NOTE_Q, REDESIGN_Q = 0.5, 0.75
REF_PROVENANCE = ("adapter", "adapter_sha256", "build_manifest_sha256", "splits", "tokens_sha256", "tokenizer_sha256")
RUN_PROVENANCE = ("adapter", "adapter_sha256", "run_dir", "index_sha256", "val_bpb_sha256", "checkpoint_sha256",
                  "build_manifest_sha256", "tokenizer_sha256")
VOICE_BINS = ("0", "1", "2", "3", "4", "5+")  # "0": an empty or unparseable sample (director 2026-12-03)
DECIMALS = 12  # every threshold comparison rounds both sides first, so 0.15000000000000002 is 0.15 (director)
GATE_SAMPLES = 500  # per run (3.2 "Sampling for the gate"), seeds train_seed x 1e6 + 0..499 (as C)
GATE_LAYOUT = (128, True)  # (mt-sample --batch, --refill) of every gate pool: bf16 samples depend on the layout
LOG_PATH = "model/reports/v3-stage05-log.md"  # the stage 0.5 log; its "STAGE05_16K: run|not run" line decides 16k


def voice_bin(v: int) -> str:
    """{0, 1, 2, 3, 4, 5+}. 0 (an empty, unparseable or over-cap piece) is its own bin, counted, never dropped; c_train
    rarely or never has it, so a 0-voice sample can only raise the distance unless c_train has 0s too (the eval
    adapter reports c_train's count)."""
    if not isinstance(v, int) or isinstance(v, bool) or v < 0:
        raise ValueError(f"voice count {v!r} is not an int >= 0")
    return "5+" if v >= 5 else str(v)


def at_most(x: float, limit: float) -> bool:
    return round(x, DECIMALS) <= round(limit, DECIMALS)


def at_least(x: float, limit: float) -> bool:
    return round(x, DECIMALS) >= round(limit, DECIMALS)


def ks_weighted(sample: list[float], ref: list[float], ref_w: list[float]) -> float:
    """Two-sample KS distance sup |F_sample - F_ref|, F_ref weighted by ref_w (ties handled at each value)."""
    if not sample or not ref:
        raise ValueError("KS needs both samples")
    s = sorted(sample)
    pairs = sorted(zip(ref, ref_w))
    xs = [x for x, _ in pairs]
    cum, tot = [], 0.0
    for _, w in pairs:
        tot += w
        cum.append(tot)
    if tot <= 0:
        raise ValueError("reference weights sum to 0")
    d = 0.0
    for v in sorted(set(s) | set(xs)):
        fs = bisect_right(s, v) / len(s)
        k = bisect_right(xs, v)
        fr = (cum[k - 1] / tot) if k else 0.0
        d = max(d, abs(fs - fr))
    return d


def tv(p: dict[str, float], q: dict[str, float]) -> float:
    return 0.5 * sum(abs(p.get(b, 0.0) - q.get(b, 0.0)) for b in VOICE_BINS)


def reference_at(ref: dict, cap: int) -> dict:
    works = ref["c_train"]
    w = [float(x["notes"]) for x in works]
    if not works or min(w) <= 0:
        raise ValueError("every c_train work needs notes > 0")
    tot = sum(w)
    voices = {b: 0.0 for b in VOICE_BINS}
    for x, wi in zip(works, w):
        voices[voice_bin(x["voices"])] += wi / tot
    return {"lengths": [min(int(x["tokens"]), cap) for x in works], "weights": w,
            "cap_share": sum(wi for x, wi in zip(works, w) if int(x["tokens"]) > cap) / tot, "voices": voices}


def gate(run: dict, ref: dict) -> dict:
    cap = int(run["context"])
    r = reference_at(ref, cap)
    smp = run["samples"]
    if not smp:
        raise ValueError(f"run {run['name']!r} has no samples")
    hits = [s for s in smp if s["cap_hit"]]
    ended = [s for s in smp if not s["cap_hit"]]
    out = {"name": run["name"], "context": cap, "starts": run["starts"], "headers": bool(run["headers"]),
           "samples": len(smp), "cap_hits": len(hits)}
    ok = True
    for pop in ("R", "N"):
        share = sum(bool(s["coherent"][pop]) for s in ended) / len(ended) if ended else 0.0
        need = ref["c_val_coherent"][pop] - COHERENT_MARGIN
        out[f"coherent_{pop}"], out[f"coherent_{pop}_need"] = share, need
        ok &= at_least(share, need)
    lengths = [cap if s["cap_hit"] else min(int(s["tokens"]), cap) for s in smp]
    out["ks"] = ks_weighted(lengths, r["lengths"], r["weights"])
    ok &= at_most(out["ks"], KS_MAX)
    out["cap_share"], out["cap_share_max"] = len(hits) / len(smp), r["cap_share"] + CAP_MARGIN
    ok &= at_most(out["cap_share"], out["cap_share_max"])
    sv = {b: 0.0 for b in VOICE_BINS}
    for s in smp:
        sv[voice_bin(s["voices"])] += 1 / len(smp)
    out["tv_voices"] = tv(sv, r["voices"])
    out["voices_0"] = sum(1 for s in smp if s["voices"] == 0)
    ok &= at_most(out["tv_voices"], TV_MAX)
    out["pass"] = bool(ok)
    return out


def _hex(v) -> bool:
    return isinstance(v, str) and len(v) == 64 and all(c in "0123456789abcdef" for c in v)


def check_provenance(what: str, block, keys: tuple[str, ...]) -> dict:
    """The adapter's provenance block: every key present; every *_sha256 a sha256; splits a {key: sha256} map."""
    if not isinstance(block, dict):
        raise ValueError(f"{what}: no provenance block (inputs come from the eval lane's mtcoh.stage05 adapter)")
    missing = [k for k in keys if k not in block]
    if missing:
        raise ValueError(f"{what}: provenance lacks {missing}")
    if block["adapter"] != "mtcoh.stage05":
        raise ValueError(f"{what}: written by {block['adapter']!r}, not mtcoh.stage05")
    bad = [k for k in keys if k.endswith("sha256") and not _hex(block[k])]
    if "splits" in keys and (not isinstance(block["splits"], dict) or len(block["splits"]) < 2
                             or not all(_hex(v) for v in block["splits"].values())):
        bad.append("splits")
    if bad:
        raise ValueError(f"{what}: provenance fields not sha256 hashes: {bad}")
    return block


def check_grid(runs: list[dict], ref: dict, with_16k: bool, redesign: bool) -> None:
    rp = check_provenance("reference", ref.get("provenance"), REF_PROVENANCE)
    names = [r["name"] for r in runs]
    if len(set(names)) != len(names):
        raise ValueError(f"duplicate run names: {sorted(n for n in set(names) if names.count(n) > 1)}")
    contexts = (*GRID_CONTEXTS, SIXTEEN_K) if with_16k else GRID_CONTEXTS
    want = {(c, s, h) for c in contexts for s, h in ORDER}
    keys = [(int(r["context"]), r["starts"], bool(r["headers"])) for r in runs]
    if len(set(keys)) != len(keys):
        raise ValueError("two runs share context, starts and headers; the grid has one run per cell")
    if set(keys) != want:
        raise ValueError(f"not the stage 0.5 grid: missing {sorted(want - set(keys))}, extra {sorted(set(keys) - want)}"
                         + ("" if with_16k else " (16384 runs need --with-16k and the stage 0.5 log)"))
    q = REDESIGN_Q if redesign else NOTE_Q
    for key in ("run_dir", "checkpoint_sha256"):
        vals = [Path(str((r.get("provenance") or {}).get(key))).name for r in runs]
        if len(set(vals)) != len(vals):
            raise ValueError(f"two runs share a {key}: one run can fill only one cell")
    for r in runs:
        if len(r["samples"]) != GATE_SAMPLES:
            raise ValueError(f"run {r['name']!r}: {len(r['samples'])} samples, the gate reads exactly {GATE_SAMPLES}")
        pv = check_provenance(f"run {r['name']!r}", r.get("provenance"), RUN_PROVENANCE)
        for k in ("build_manifest_sha256", "tokenizer_sha256"):
            if pv[k] != rp[k]:
                raise ValueError(f"run {r['name']!r}: {k} differs from the reference's")
        if r["starts"] == "note" and r.get("note_q") != q:
            raise ValueError(f"run {r['name']!r}: note_q {r.get('note_q')!r}, the {'redesign round' if redesign else 'grid'}"
                             f" uses {q}")
        if r["starts"] == "work" and r.get("note_q") not in (None, 0, 0.0):
            raise ValueError(f"run {r['name']!r}: a work-weighted run has no note_q")


def _close(a: float, b: float) -> bool:
    return round(float(a), DECIMALS) == round(float(b), DECIMALS)


def verify_run(r: dict, runs_root: Path, samples_root: Path, ref: dict) -> dict:
    """Re-derive a run from its own files; a run JSON is never trusted (audits of ec9dbf2 and cb42a90).
    - runs_root/<run_dir>/config.json: context (block_size), starts, note_q, train seed; its data meta.json must hash
      to config.json's data_meta_sha256 and gives headers (v3h stripped = none), the tokenizer (must be the
      reference's, i.e. A1's) and the inputs (every one from the reference's, i.e. the pinned, build);
    - ckpt/best.pt must hash to checkpoint_sha256;
    - val_bpb.json must hash to val_bpb_sha256, score that checkpoint on the reference's c_val (val_sha256), and its
      bpb is the run's bpb;
    - samples_root/<run_dir>/samples/index.jsonl must hash to index_sha256 and hold exactly 500 rows, seeds
      train_seed x 1e6 + 0..499, all from that checkpoint, all in GATE_LAYOUT; each sample's tokens and cap_hit must
      equal its row's n_piece_tokens and not stopped_at_eos.
    Coherence flags and voice counts are the eval adapter's (its sha256 is in the provenance); they are not
    recomputed here."""
    pv, rp = r["provenance"], ref["provenance"]
    name = Path(pv["run_dir"]).name
    d = Path(runs_root) / name
    cfg_p = d / "config.json"
    if not cfg_p.is_file():
        raise ValueError(f"run {r['name']!r}: no {cfg_p}")
    full = json.loads(cfg_p.read_text())
    cfg = full["config"]
    meta_p = Path(cfg["data"]) / "meta.json"
    if not meta_p.is_file() or _sha(str(meta_p)) != full.get("data_meta_sha256"):
        raise ValueError(f"run {r['name']!r}: {meta_p} is not the data meta.json the run trained on (data_meta_sha256)")
    meta = json.loads(meta_p.read_text())
    if meta.get("tokenizer", {}).get("sha256") != rp["tokenizer_sha256"]:
        raise ValueError(f"run {r['name']!r}: trained with another tokenizer than the reference's")
    ins = [i for s in ("train", "val") for i in (meta.get("inputs") or {}).get(s, [])]
    if not ins or any(i.get("manifest_sha256") != rp["build_manifest_sha256"] for i in ins):
        raise ValueError(f"run {r['name']!r}: trained on data not from the reference's (pinned) build")
    want = {"context": int(cfg["block_size"]), "starts": cfg.get("starts", "work"),
            "headers": not bool((meta.get("v3h") or {}).get("stripped"))}
    got = {"context": int(r["context"]), "starts": r["starts"], "headers": bool(r["headers"])}
    if got != want:
        raise ValueError(f"run {r['name']!r} is labelled {got}, but its training run is {want}")
    if r["starts"] == "note" and float(cfg.get("note_q", -1)) != float(r["note_q"]):
        raise ValueError(f"run {r['name']!r}: note_q {r['note_q']} but its training run used {cfg.get('note_q')}")
    ck = d / "ckpt" / "best.pt"
    if not ck.is_file() or _sha(str(ck)) != pv["checkpoint_sha256"]:
        raise ValueError(f"run {r['name']!r}: checkpoint_sha256 is not {ck}'s")
    vb_p = d / "val_bpb.json"
    if not vb_p.is_file() or _sha(str(vb_p)) != pv["val_bpb_sha256"]:
        raise ValueError(f"run {r['name']!r}: {vb_p} does not hash to val_bpb_sha256")
    vb = json.loads(vb_p.read_text())
    val_key = [k for k in rp["splits"] if k.endswith("val.jsonl")]
    if vb.get("checkpoint_sha256") != pv["checkpoint_sha256"] or len(val_key) != 1 \
            or vb.get("val_sha256") != rp["splits"][val_key[0]] or not _close(vb["bpb"], r["bpb"]):
        raise ValueError(f"run {r['name']!r}: val_bpb.json does not score this checkpoint on the reference's c_val, "
                         "or its bpb is not the run's")
    idx_p = Path(samples_root) / name / "samples" / "index.jsonl"
    if not idx_p.is_file() or _sha(str(idx_p)) != pv["index_sha256"]:
        raise ValueError(f"run {r['name']!r}: {idx_p} does not hash to index_sha256")
    rows = [json.loads(x) for x in idx_p.read_text().splitlines() if x.strip()]
    base = int(cfg["seed"]) * 1_000_000
    by_seed = {int(x["seed"]): x for x in rows}
    if len(rows) != GATE_SAMPLES or sorted(by_seed) != list(range(base, base + GATE_SAMPLES)):
        raise ValueError(f"run {r['name']!r}: the pool is not {GATE_SAMPLES} samples with seeds {base}..")
    if {(x.get("batch"), x.get("refill")) for x in rows} != {GATE_LAYOUT} or \
            {x.get("checkpoint_sha256") for x in rows} != {pv["checkpoint_sha256"]}:
        raise ValueError(f"run {r['name']!r}: every gate sample must come from its checkpoint in layout {GATE_LAYOUT}")
    if sorted(int(s.get("seed", -1)) for s in r["samples"]) != sorted(by_seed):
        raise ValueError(f"run {r['name']!r}: sample seeds are not {base}..{base + GATE_SAMPLES - 1}")
    for s in r["samples"]:
        row = by_seed[int(s["seed"])]
        if int(s["tokens"]) != int(row["n_piece_tokens"]) or bool(s["cap_hit"]) != (not row["stopped_at_eos"]):
            raise ValueError(f"run {r['name']!r}: sample seed {s['seed']} disagrees with its index row")
    return {"config_sha256": _sha(str(cfg_p)), "data_meta_sha256": full["data_meta_sha256"],
            "best_pt_sha256": pv["checkpoint_sha256"], "train_seed": int(cfg["seed"])}


def cell_key(r: dict) -> str:
    return f"{int(r['context'])}/{r['starts']}/{'headers' if r['headers'] else 'no-headers'}"


def choose(runs: list[dict], ref: dict, with_16k: bool = False, redesign: bool = False,
           runs_root: Path | None = None, samples_root: Path | None = None, first_round: dict | None = None) -> dict:
    """The pick. The CLI always gives runs_root and samples_root, so every run is re-derived (verify_run). In the
    redesign round the work-weighted runs must be the first round's, unchanged (prereg 3.2 step 4)."""
    check_grid(runs, ref, with_16k, redesign)
    verified = ({r["name"]: verify_run(r, runs_root, samples_root, ref) for r in runs}
                if runs_root is not None else None)
    if redesign:
        if first_round is None:
            raise ValueError("the redesign round needs the first round's pick file")
        old = first_round.get("cells") or {}
        for r in runs:
            if r["starts"] == "work" and old.get(cell_key(r)) != r["provenance"]["checkpoint_sha256"]:
                raise ValueError(f"run {r['name']!r}: the redesign keeps the first round's work-weighted runs; "
                                 f"{cell_key(r)} is not the same checkpoint")
    gates = {r["name"]: gate(r, ref) for r in runs}
    ordered = sorted(runs, key=lambda r: (int(r["context"]), ORDER[(r["starts"], bool(r["headers"]))]))
    pick, steps = None, []
    for r in ordered:
        if not gates[r["name"]]["pass"]:
            steps.append({"name": r["name"], "action": "out (gate)"})
            continue
        if pick is None or at_most(r["bpb"], pick["bpb"] * (1 - ONE_PERCENT)):
            steps.append({"name": r["name"], "action": "pick" if pick is None else f"replaces {pick['name']}"})
            pick = r
        else:
            steps.append({"name": r["name"], "action": f"kept {pick['name']} (BPB not lower by >= 1%)"})
    return {"order": [r["name"] for r in ordered], "steps": steps, "pick": None if pick is None else pick["name"],
            "pick_run_dir": None if pick is None else pick["provenance"]["run_dir"],
            "pick_checkpoint_sha256": None if pick is None else pick["provenance"]["checkpoint_sha256"],
            "gate": [gates[r["name"]] for r in ordered], "bpb": {r["name"]: r["bpb"] for r in ordered},
            "verified": verified,
            "cells": {cell_key(r): r["provenance"]["checkpoint_sha256"] for r in ordered},
            "grid": {"contexts": sorted({int(r["context"]) for r in runs}), "redesign": redesign,
                     "note_q": REDESIGN_Q if redesign else NOTE_Q},
            "thresholds": {"coherent_margin": COHERENT_MARGIN, "ks_max": KS_MAX, "cap_margin": CAP_MARGIN,
                           "tv_max": TV_MAX, "one_percent": ONE_PERCENT, "compare_decimals": DECIMALS}}


def check_reference_files(ref: dict, tokens_path: str, repo: Path, train_path: str) -> dict:
    """Re-check the reference against its sources (audit of a971321): tokens.json must hash to tokens_sha256, name
    A1's tokenizer and the reference's c_train split, and give exactly the reference's c_train counts; the split
    sha256s must be the entries of the pinned build's manifest as committed on main (data_builds[*].manifest)."""
    from .protocol import effective
    rp = ref["provenance"]
    if _sha(tokens_path) != rp["tokens_sha256"]:
        raise SystemExit(f"{tokens_path} does not hash to the reference's tokens_sha256")
    tf = json.loads(Path(tokens_path).read_text())
    train_key = [k for k in rp["splits"] if k.endswith("train.jsonl")]
    if tf.get("tokenizer_sha256") != rp["tokenizer_sha256"] or len(train_key) != 1 \
            or tf.get("train_sha256") != rp["splits"][train_key[0]]:
        raise SystemExit(f"{tokens_path}: not counted with the reference's tokenizer on its c_train split")
    # by record id, never as a sorted list: moving counts or notes between works changes the note-weighted lengths
    # (audit of 250672d)
    if _sha(train_path) != rp["splits"][train_key[0]]:
        raise SystemExit(f"{train_path} is not the reference's c_train split")
    notes = {}
    for line in open(train_path, encoding="utf-8"):
        if line.strip():
            rec = json.loads(line)
            notes[str(rec["id"])] = rec.get("notes")
    ids = [str(w.get("id")) for w in ref["c_train"]]
    if sorted(ids) != sorted(notes) or len(set(ids)) != len(ids) or set(tf["counts"]) != set(notes):
        raise SystemExit("the reference's c_train ids are not exactly the c_train split's (each work needs its id)")
    for w in ref["c_train"]:
        i = str(w["id"])
        if int(w["tokens"]) != int(tf["counts"][i]) or w["notes"] != notes[i]:
            raise SystemExit(f"reference c_train work {i!r}: tokens or notes differ from tokens.json / the split")
    eff = effective(repo) or {}
    entry = next((d for d in eff.get("data_builds") or [] if d.get("manifest_sha256") == rp["build_manifest_sha256"]), None)
    man_text = _git_show(repo, entry["manifest"]) if entry and entry.get("manifest") else None
    if man_text is None or hashlib.sha256(man_text.encode()).hexdigest() != rp["build_manifest_sha256"]:
        raise SystemExit("the pinned build's manifest is not on main with the pinned sha256")
    files = json.loads(man_text)["files"]
    bad = [k for k, v in rp["splits"].items() if (files.get(k) or {}).get("sha256") != v]
    if bad:
        raise SystemExit(f"reference splits {bad} are not the pinned manifest's entries")
    return {"tokens_sha256": rp["tokens_sha256"], "manifest_checked_on_main": entry["manifest"]}


def a1_pins(repo: Path) -> tuple[list[str], str | None]:
    """(data build manifest pins, stage 1 tokenizer sha256) of the effective docs/v3 protocol on main."""
    from .protocol import build_pins, effective, stage1_tokenizer
    eff = effective(repo)
    if eff is None:
        raise SystemExit(f"{repo}: main has no docs/v3/prereg.json")
    return build_pins(eff), stage1_tokenizer(eff)


def _git_show(repo: Path, rel: str) -> str | None:
    import subprocess
    r = subprocess.run(["git", "-C", str(repo), "show", f"refs/heads/main:{rel}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def sixteen_k_decision(repo: Path) -> bool:
    """True if the stage 0.5 log as committed on main says the 16,384 level is run ("STAGE05_16K: run"), False for
    "STAGE05_16K: not run"; SystemExit if main's log has no such line (the decision comes before any grid run)."""
    log = _git_show(repo, LOG_PATH)
    lines = [ln.strip() for ln in (log or "").splitlines() if ln.strip().startswith("STAGE05_16K:")]
    if len(lines) != 1 or lines[0] not in ("STAGE05_16K: run", "STAGE05_16K: not run"):
        raise SystemExit(f"main:{LOG_PATH} must hold exactly one 'STAGE05_16K: run' or 'STAGE05_16K: not run' line")
    return lines[0] == "STAGE05_16K: run"


def committed_on_main(repo: Path, path: str) -> str:
    """The file's path relative to repo if it is committed on main with exactly these bytes, else SystemExit."""
    p = Path(path).resolve()
    try:
        rel = p.relative_to(Path(repo).resolve()).as_posix()
    except ValueError:
        raise SystemExit(f"{path} is not inside {repo}") from None
    if _git_show(repo, rel) != p.read_text():
        raise SystemExit(f"{path} is not committed on main as it is")
    return rel


def _sha(p: str) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def token_counts(train: str, tokenizer: str, experiment: str = "c1750") -> dict[str, int]:
    """{record id: len(tokenizer.encode(record text))}: the whole record, header line in, no mode token, no <eos>;
    read through the corpus guards."""
    from .corpus import iter_records
    from .tokenizer import MusicTokenizer
    tok = MusicTokenizer.load(tokenizer)
    return {str(r["id"]): len(tok.encode(r["abc"])) for r in iter_records([train], experiment) if r.get("abc")}


def tokens_file(train: str, tokenizer: str, experiment: str = "c1750") -> dict:
    """tokens.json: the counts with the tokenizer and train file they come from (audit of ec9dbf2, finding 5)."""
    return {"tokenizer_sha256": _sha(tokenizer), "train_sha256": _sha(train), "counts": token_counts(train, tokenizer, experiment)}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("choose")
    c.add_argument("--reference", required=True)
    c.add_argument("--runs", nargs="+", required=True)
    c.add_argument("--runs-root", required=True, help="the training runs' directory (runs/): every run is re-derived "
                   "from runs/<run_dir>/config.json, its data meta.json, ckpt/best.pt and val_bpb.json")
    c.add_argument("--samples-root", required=True, help="the gate sample runs' directory: <run_dir>/samples/index.jsonl")
    c.add_argument("--tokens", required=True, help="the tokens.json the reference was built from (mtmodel.stage05 tokens)")
    c.add_argument("--train", required=True, help="the build's c_train split (its sha256 must be the reference's)")
    c.add_argument("--with-16k", action="store_true", help="the 16,384 level is in the grid; must agree with main's "
                   f"{LOG_PATH} (STAGE05_16K)")
    c.add_argument("--redesign", metavar="FIRST_PICK", help="the one redesign round (note runs at q = 0.75): the first "
                   "round's pick file, committed on main, with pick null")
    c.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]), help="repository whose main holds docs/v3")
    c.add_argument("--out", required=True)
    k = sub.add_parser("tokens")
    k.add_argument("--train", required=True)
    k.add_argument("--tokenizer", required=True)
    k.add_argument("--experiment", default="c1750")
    k.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "tokens":
        tf = tokens_file(a.train, a.tokenizer, a.experiment)
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(tf, indent=0, sort_keys=True) + "\n")
        print(f"{len(tf['counts'])} token counts -> {a.out} (tokenizer sha256 {tf['tokenizer_sha256']})")
        return
    repo = Path(a.repo)
    if sixteen_k_decision(repo) != a.with_16k:
        raise SystemExit(f"--with-16k {'given' if a.with_16k else 'absent'}, but main's {LOG_PATH} says the 16k level "
                         f"is {'run' if not a.with_16k else 'not run'}")
    first = None
    if a.redesign:
        rel = committed_on_main(repo, a.redesign)
        first = json.loads(Path(a.redesign).read_text())
        if first.get("pick") is not None or (first.get("grid") or {}).get("redesign"):
            raise SystemExit(f"--redesign needs the first round's committed pick with no pick; {rel} picks {first.get('pick')!r}")
    ref = json.loads(Path(a.reference).read_text())
    runs = [json.loads(Path(p).read_text()) for p in a.runs]
    pins, tok_pin = a1_pins(Path(a.repo))
    rp = check_provenance("reference", ref.get("provenance"), REF_PROVENANCE)
    if rp["build_manifest_sha256"] not in pins:
        raise SystemExit(f"reference build {rp['build_manifest_sha256'][:12]} is not a build docs/v3 pins {[x[:12] for x in pins]}")
    if not tok_pin or rp["tokenizer_sha256"] != tok_pin:
        raise SystemExit(f"reference tokenizer {rp['tokenizer_sha256'][:12]} is not docs/v3's stage 1 tokenizer {tok_pin!r}")
    ref_check = check_reference_files(ref, a.tokens, repo, a.train)
    res = choose(runs, ref, a.with_16k, bool(a.redesign), Path(a.runs_root), Path(a.samples_root), first)
    res["reference_checked"] = ref_check
    res["inputs"] = {"reference": {"file": Path(a.reference).name, "sha256": _sha(a.reference)},
                     "runs": [{"file": Path(p).name, "sha256": _sha(p)} for p in a.runs],
                     "stage05_log": {"path": LOG_PATH, "sixteen_k": a.with_16k},
                     "first_round_pick": {"file": Path(a.redesign).name, "sha256": _sha(a.redesign)} if a.redesign else None}
    res["a1_pins"] = {"build_manifest_sha256": rp["build_manifest_sha256"], "tokenizer_sha256": tok_pin}
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, indent=1) + "\n")
    tmp.replace(out)
    print(json.dumps({"pick": res["pick"], "steps": res["steps"]}, indent=1))


if __name__ == "__main__":
    main()
