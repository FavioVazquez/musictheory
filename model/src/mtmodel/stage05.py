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


def gate(run: dict, ref: dict, voice_key: str = "voices") -> dict:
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
    if any(voice_key not in s for s in smp):
        raise ValueError(f"run {run['name']!r}: a sample lacks {voice_key!r}")
    sv = {b: 0.0 for b in VOICE_BINS}
    for s in smp:
        sv[voice_bin(s[voice_key])] += 1 / len(smp)
    out["tv_voices"] = tv(sv, r["voices"])
    out["voices_0"] = sum(1 for s in smp if s[voice_key] == 0)
    if voice_key != "voices":   # only A7 rows say so: round 1 / redesign rows stay byte-equal (audit W5)
        out["voice_count"] = voice_key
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


def verify_run(r: dict, runs_root: Path, samples_root: Path, ref: dict, seed_base: int | None = None) -> dict:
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
    base = int(cfg["seed"]) * 1_000_000 if seed_base is None else int(seed_base)   # A7: the twin's gate_seed_base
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


def _choice(runs: list[dict], gates: dict, bpb: dict) -> tuple[list[dict], dict | None, list[dict]]:
    """3.2 Choice: drop gate failures; along the fixed order a later run replaces the pick only if its BPB is lower by
    >= 1% relative (12-decimal comparisons)."""
    ordered = sorted(runs, key=lambda r: (int(r["context"]), ORDER[(r["starts"], bool(r["headers"]))]))
    pick, steps = None, []
    for r in ordered:
        if not gates[r["name"]]["pass"]:
            steps.append({"name": r["name"], "action": "out (gate)"})
            continue
        if pick is None or at_most(bpb[r["name"]], bpb[pick["name"]] * (1 - ONE_PERCENT)):
            steps.append({"name": r["name"], "action": "pick" if pick is None else f"replaces {pick['name']}"})
            pick = r
        else:
            steps.append({"name": r["name"], "action": f"kept {pick['name']} (BPB not lower by >= 1%)"})
    return ordered, pick, steps


def a7_pick_rules(twin: dict | None) -> dict:
    """Amendment A7's pick block from the effective twin (stage0_5.a7.pick); refused while A7 is not on main."""
    a7 = (((twin or {}).get("stage0_5") or {}).get("a7") or {}).get("pick")
    if not isinstance(a7, dict):
        raise ValueError("Amendment A7 (stage0_5.a7.pick) is not in the effective twin on main: no A7 choice")
    missing = [k for k in ("gate_seed_base", "gate_seed_count", "checkpoints", "choose_mode") if k not in a7]
    if "choose_mode" in a7 and "input_sha256" not in (a7["choose_mode"] or {}):
        missing.append("choose_mode.input_sha256")
    if missing:
        raise ValueError(f"the effective twin's stage0_5.a7.pick lacks {missing} (audit X1)")
    if type(a7["gate_seed_base"]) is not int or a7["gate_seed_count"] != GATE_SAMPLES:
        raise ValueError(f"A7 gate seeds must be an int base and {GATE_SAMPLES} samples")
    return a7


A7_BEGIN_PATH = "model/results/v3-stage05-a7-begin.json"
A7_POOL_DIR = "gate-a7"   # the fresh pools' dir under the stage 0.5 root (director's ruling 2026-12-03: in the record)
ADAPTER_PATH = "eval/src/mtcoh/stage05.py"   # the stage 0.5 adapter; with A7's counter (declared_voice_count)
A7_BEGIN_KEYS = ("a7_commit", "gate_seed_base", "gate_seed_count", "layout", "runs", "adapter_sha256",
                 "adapter_eval_commit", "pool_dir", "reference_sha256", "reference_adapter_sha256", "untouched")


def _commit_file_sha(repo: Path, commit: str, rel: str) -> str | None:
    import subprocess
    r = subprocess.run(["git", "-C", str(repo), "show", f"{commit}:{rel}"], capture_output=True)
    return hashlib.sha256(r.stdout).hexdigest() if r.returncode == 0 else None


def check_adapter_commit(repo: Path, commit: str, adapter_sha256: str) -> None:
    """The adapter is pinned BY EVAL COMMIT (director 2026-12-03: eval's counter does not go to main before the pick):
    a full sha that exists in the repository, whose eval/src/mtcoh/stage05.py hashes to adapter_sha256 and holds
    declared_voice_count. Main's own copy is never consulted, so no later edit on either side changes it (audit Y2)."""
    if not (isinstance(commit, str) and len(commit) == 40 and all(c in "0123456789abcdef" for c in commit)):
        raise ValueError("the begin record's adapter_eval_commit must be a full 40-hex sha")
    if _git(repo, "cat-file", "-e", f"{commit}^{{commit}}").returncode != 0:
        raise ValueError(f"adapter_eval_commit {commit[:12]} is not a commit in this repository")
    text = _git(repo, "show", f"{commit}:{ADAPTER_PATH}").stdout
    if _commit_file_sha(repo, commit, ADAPTER_PATH) != adapter_sha256:
        raise ValueError(f"{ADAPTER_PATH} at {commit[:12]} is not the begin record's adapter_sha256")
    if "def declared_voice_count" not in text:
        raise ValueError(f"{ADAPTER_PATH} at {commit[:12]} holds no declared_voice_count (A7's counter)")
SAMPLER_PATH = "model/src/mtmodel/sample.py"   # the sampler code the begin record pins (the redesign round's)
A7_LAYOUT = {"batch": GATE_LAYOUT[0], "refill": GATE_LAYOUT[1], "cap": "context", "temperature": 1.0, "top_k": 0,
             "top_p": 1.0, "min_p": 0.0, "unseen": True}


def _git(repo: Path, *args: str):
    import subprocess
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def check_a7_commit(repo: Path, a7_commit: str) -> str:
    """A7's commit: a full sha on refs/heads/main whose docs/v3/amendments.json holds the stage0_5.a7 block."""
    if not (isinstance(a7_commit, str) and len(a7_commit) == 40 and all(c in "0123456789abcdef" for c in a7_commit)):
        raise ValueError(f"A7's commit must be a full 40-hex sha, not {a7_commit!r}")
    if _git(repo, "merge-base", "--is-ancestor", a7_commit, "refs/heads/main").returncode != 0:
        raise ValueError(f"A7's commit {a7_commit[:12]} is not on main")
    am = _git(repo, "show", f"{a7_commit}:docs/v3/amendments.json")
    if am.returncode != 0 or "stage0_5.a7" not in am.stdout:
        raise ValueError(f"commit {a7_commit[:12]}: docs/v3/amendments.json holds no stage0_5.a7 block")
    return a7_commit


def _main_file_sha(repo: Path, rel: str) -> str | None:
    import subprocess
    r = subprocess.run(["git", "-C", str(repo), "show", f"refs/heads/main:{rel}"], capture_output=True)
    return hashlib.sha256(r.stdout).hexdigest() if r.returncode == 0 else None


def a7_reference_sha(twin: dict) -> str:
    """The reference A7 names as unchanged (stage0_5.a7.count.c_train_check.reference quotes its sha256)."""
    import re
    s = str((((twin.get("stage0_5") or {}).get("a7") or {}).get("count") or {}).get("c_train_check", {}).get("reference", ""))
    m = re.findall(r"\b[0-9a-f]{64}\b", s)
    if len(m) != 1:
        raise ValueError("A7's count block does not quote exactly one reference sha256")
    return m[0]


def a7_untouched(twin: dict) -> dict:
    """A7 item 8's byte-identity pins (implementation.untouched_byte_identity): file -> sha256."""
    u = ((((twin.get("stage0_5") or {}).get("a7") or {}).get("implementation") or {}).get("untouched_byte_identity") or {})
    pins = {k: v for k, v in u.items() if "/" in k and _hex(v)}
    if not pins:
        raise ValueError("A7's implementation block pins no untouched file")
    return pins


def check_untouched(repo: Path, pins: dict, commit: str | None = None) -> None:
    """A7 item 8's byte pins on main, or at `commit` (the adapter's eval commit, whose parser the re-derivation runs;
    audit Z-c)."""
    for rel, want in sorted(pins.items()):
        got = _main_file_sha(repo, rel) if commit is None else _commit_file_sha(repo, commit, rel)
        if got != want:
            raise ValueError(f"{'main' if commit is None else commit[:12]}'s {rel} is not the byte-identical file A7 "
                             f"pins ({want[:12]})")


def a7_begin_record(repo: Path, runs_root: Path, twin: dict, a7_commit: str, reference: str,
                    adapter_eval_commit: str) -> dict:
    """A7 item 3's begin record, committed to main BEFORE any fresh sample: per run the name, best_pt_sha256 (the
    twin's checkpoint, which the run's ckpt/best.pt must be) and context; the twin's gate_seed_base / count; the
    layout and the sampler code's sha256 on main; A7's commit; and (director's ruling, the stricter form of A7's
    layout and code pins) the adapter's sha256 on main (it must hold declared_voice_count), the pool dir, the
    reference's sha256 (the file given must be the one A7 names) and A7's untouched byte pins, checked on main."""
    a7 = a7_pick_rules(twin)
    check_a7_commit(repo, a7_commit)
    ref_sha = a7_reference_sha(twin)
    if _sha(reference) != ref_sha:
        raise ValueError(f"{reference} is not the reference A7 names ({ref_sha[:12]})")
    adapter_sha = _commit_file_sha(repo, adapter_eval_commit, ADAPTER_PATH) or ""
    check_adapter_commit(repo, adapter_eval_commit, adapter_sha)
    ref_adapter = (json.loads(Path(reference).read_text()).get("provenance") or {}).get("adapter_sha256")
    if not _hex(ref_adapter):
        raise ValueError(f"{reference} records no adapter_sha256")
    untouched = a7_untouched(twin)
    check_untouched(repo, untouched)
    check_untouched(repo, untouched, adapter_eval_commit)
    runs = []
    for name, ck in sorted(a7["checkpoints"].items()):
        d = Path(runs_root) / name
        if _sha(str(d / "ckpt" / "best.pt")) != ck:
            raise ValueError(f"run {name!r}: ckpt/best.pt is not A7's checkpoint {ck[:12]}")
        cfg = json.loads((d / "config.json").read_text())["config"]
        runs.append({"name": name, "best_pt_sha256": ck, "context": int(cfg["block_size"])})
    sampler = _git_show(repo, SAMPLER_PATH)
    if sampler is None:
        raise ValueError(f"{SAMPLER_PATH} is not on main")
    return {"a7_commit": a7_commit, "gate_seed_base": a7["gate_seed_base"], "gate_seed_count": a7["gate_seed_count"],
            "layout": {**A7_LAYOUT, "sampler": SAMPLER_PATH,
                       "sampler_sha256": hashlib.sha256(sampler.encode()).hexdigest()}, "runs": runs,
            "adapter": ADAPTER_PATH, "adapter_sha256": adapter_sha, "adapter_eval_commit": adapter_eval_commit,
            "reference_adapter_sha256": ref_adapter,
            "pool_dir": A7_POOL_DIR, "reference_sha256": ref_sha, "untouched": untouched}


def check_a7_begin(repo: Path, begin_path: str, runs_root: Path, twin: dict, code_dir: Path) -> dict:
    """The runner's and choose's gate: the begin record is committed on main as it is (at A7_BEGIN_PATH), names
    A7's commit and the twin's seeds, and every field matches the runs as they are now (each best.pt, the context)
    and the sampler code that would run (code_dir's sample.py). Returns {"record", "sha256"}."""
    rel = committed_on_main(repo, begin_path)
    if rel != A7_BEGIN_PATH:
        raise ValueError(f"the begin record must be {A7_BEGIN_PATH}, not {rel}")
    rec = json.loads(Path(begin_path).read_text())
    missing = [k for k in A7_BEGIN_KEYS if k not in rec]
    if missing:
        raise ValueError(f"the begin record lacks {missing}")
    a7 = a7_pick_rules(twin)
    check_a7_commit(repo, rec.get("a7_commit", ""))
    if rec["pool_dir"] != A7_POOL_DIR or rec["reference_sha256"] != a7_reference_sha(twin):
        raise ValueError("the begin record's pool_dir or reference_sha256 is not A7's")
    check_adapter_commit(repo, rec["adapter_eval_commit"], rec["adapter_sha256"])
    check_untouched(repo, rec["untouched"], rec["adapter_eval_commit"])
    if not _hex(rec["reference_adapter_sha256"]):
        raise ValueError("the begin record's reference_adapter_sha256 is not a sha256")
    if rec["untouched"] != a7_untouched(twin):
        raise ValueError("the begin record's untouched pins are not A7's")
    check_untouched(repo, rec["untouched"])
    if rec.get("gate_seed_base") != a7["gate_seed_base"] or rec.get("gate_seed_count") != a7["gate_seed_count"]:
        raise ValueError("the begin record's seeds are not the twin's")
    lay = rec.get("layout") or {}
    if any(lay.get(k) != v for k, v in A7_LAYOUT.items()):
        raise ValueError("the begin record's layout is not A7's")
    if lay.get("sampler_sha256") != _sha(str(Path(code_dir) / SAMPLER_PATH)):
        raise ValueError(f"the sampler code in {code_dir} is not the one the begin record pins")
    got = {r["name"]: r for r in rec.get("runs") or []}
    if sorted(got) != sorted(a7["checkpoints"]):
        raise ValueError("the begin record's runs are not A7's 8 checkpoints")
    for name, ck in a7["checkpoints"].items():
        d = Path(runs_root) / name
        cfg = json.loads((d / "config.json").read_text())["config"]
        if got[name].get("best_pt_sha256") != ck or _sha(str(d / "ckpt" / "best.pt")) != ck \
                or got[name].get("context") != int(cfg["block_size"]):
            raise ValueError(f"run {name!r}: not the begin record's checkpoint or context")
    return {"record": rec, "sha256": _sha(begin_path)}


def a7_disclosure(run: dict, samples_root: Path) -> dict:
    """Report-only (A7 items 3 and 6): the eval run JSON's undeclared-voice rate and undeclared-note share and, for a
    header run, the share of samples whose binned voices_a7 equals its prompt's %v3h voices= bin (seed -> index row
    -> prompt row, from samples_root/<run>/samples/index.jsonl and samples_root/<run>.prompts.jsonl)."""
    import re
    for k in ("undeclared_voice_rate", "undeclared_note_share"):
        if k not in run:
            raise ValueError(f"run {run['name']!r}: the eval run JSON lacks {k!r} (A7 item 6)")
    out = {"undeclared_voice_rate": run["undeclared_voice_rate"], "undeclared_note_share": run["undeclared_note_share"]}
    if run["headers"]:
        name = Path(run["provenance"]["run_dir"]).name
        rows = {int(x["seed"]): x for x in map(json.loads, open(Path(samples_root) / name / "samples" / "index.jsonl"))}
        prompts = {x["prompt_id"]: x["text"] for x in map(json.loads, open(Path(samples_root) / f"{name}.prompts.jsonl"))}
        eq = 0
        for s in run["samples"]:
            m = re.search(r"^%v3h voices=(1|2|3|4|5\+) ", prompts[rows[int(s["seed"])]["prompt_id"]], re.M)
            if not m:
                raise ValueError(f"run {run['name']!r}: seed {s['seed']}'s prompt has no %v3h voices= bin")
            eq += voice_bin(int(s["voices_a7"])) == m.group(1)
        out["a7_count_equals_prompt_v3h_bin"] = eq / len(run["samples"])
    return out


def check_pool_side(samples_root: Path, begin: dict, runs: list[dict]) -> None:
    """The pools were drawn after the begin check (audit X2): samples_root/a7-begin-checked.json, written by the runner
    right after a7-check-begin passed, names this begin record's sha256; each run's pool_record.json (written after its
    pool) names it too, with the layout, seeds and checkpoint (audit X3)."""
    sr = Path(samples_root)
    proof = sr / "a7-begin-checked.json"
    if not proof.is_file() or json.loads(proof.read_text()).get("begin_sha256") != begin["sha256"]:
        raise ValueError(f"{proof}: no proof that the pools were drawn after this begin record was checked")
    rec = begin["record"]
    for r in runs:
        pr = sr / Path(r["provenance"]["run_dir"]).name / "pool_record.json"
        if not pr.is_file():
            raise ValueError(f"run {r['name']!r}: no {pr}")
        x = json.loads(pr.read_text())
        want = {"begin_sha256": begin["sha256"], "checkpoint_sha256": r["provenance"]["checkpoint_sha256"],
                "gate_seed_base": rec["gate_seed_base"], "gate_seed_count": rec["gate_seed_count"],
                "sampler_sha256": rec["layout"]["sampler_sha256"], "batch": rec["layout"]["batch"],
                "refill": rec["layout"]["refill"], "cap": int(r["context"])}
        if any(x.get(k) != v for k, v in want.items()):
            raise ValueError(f"run {r['name']!r}: pool_record.json does not match the begin record")


RUN_COUNTS = ("undeclared_voice_samples", "attacked_notes", "undeclared_attacked_notes")


def rederive_voices_a7(repo: Path, runs: list[dict], samples_root: Path, adapter_sha256: str,
                       adapter_eval_commit: str) -> dict:
    """Director's ruling (2026-12-03): every fresh sample's voices_a7 is re-derived with the begin record's counter
    (mtcoh.stage05.declared_voice_count(abc) -> {"voices_a7", "undeclared_voices", "attacked_notes",
    "undeclared_attacked_notes"}; eval 9b91dcf), run from a git archive of adapter_eval_commit (its adapter =
    adapter_sha256; not main) at the repo layout, and the choice is refused if any sample's voices_a7, or any run's
    undeclared_voice_samples / attacked_notes / undeclared_attacked_notes, differs from the eval run JSON. Returns
    the per-run counts."""
    import subprocess
    import sys
    import tempfile
    check_adapter_commit(repo, adapter_eval_commit, adapter_sha256)
    jobs = []
    for r in runs:
        name = Path(r["provenance"]["run_dir"]).name
        rows = {int(x["seed"]): x for x in map(json.loads, open(Path(samples_root) / name / "samples" / "index.jsonl"))}
        for s in r["samples"]:
            f = Path(samples_root) / name / "samples" / f"{rows[int(s['seed'])]['sample_id']}.abc"
            jobs.append({"run": r["name"], "seed": int(s["seed"]), "path": str(f), "want": int(s["voices_a7"])})
    with tempfile.TemporaryDirectory() as td:
        arch = subprocess.run(["git", "-C", str(repo), "archive", adapter_eval_commit, "eval/src", "experiment_c/src"],
                              capture_output=True)
        if arch.returncode != 0:
            raise ValueError("cannot archive the adapter commit's eval/src and experiment_c/src")
        subprocess.run(["tar", "-x", "-C", td], input=arch.stdout, check=True)
        if _sha(str(Path(td) / ADAPTER_PATH)) != adapter_sha256:
            raise ValueError("the archived adapter is not the begin record's: re-derivation refused")
        jf = Path(td) / "jobs.json"
        jf.write_text(json.dumps(jobs))
        code = ("import json, sys\nsys.path[:0] = [sys.argv[1] + '/eval/src', sys.argv[1] + '/experiment_c/src']\n"
                "from mtcoh.stage05 import declared_voice_count\n"
                "out = []\n"
                "for j in json.load(open(sys.argv[2])):\n"
                "    d = declared_voice_count(open(j['path'], encoding='utf-8').read())\n"
                "    out.append({k: int(d[k]) for k in ('voices_a7', 'undeclared_voices', 'attacked_notes', "
                "'undeclared_attacked_notes')})\n"
                "json.dump(out, sys.stdout)\n")
        res = subprocess.run([sys.executable, "-I", "-c", code, td, str(jf)], capture_output=True, text=True)
    if res.returncode != 0:
        raise ValueError(f"re-deriving voices_a7 failed: {res.stderr.strip()[-300:]}")
    got = json.loads(res.stdout)
    if len(got) != len(jobs):
        raise ValueError("re-derivation returned another number of samples")
    bad = [(j["run"], j["seed"], j["want"], g["voices_a7"]) for j, g in zip(jobs, got) if g["voices_a7"] != j["want"]]
    if bad:
        raise ValueError(f"voices_a7 differs from the counter for {len(bad)} samples (e.g. {bad[0]})")
    counts = {}
    for j, g in zip(jobs, got):
        c = counts.setdefault(j["run"], {k: 0 for k in RUN_COUNTS})
        c["undeclared_voice_samples"] += g["undeclared_voices"] > 0
        c["attacked_notes"] += g["attacked_notes"]
        c["undeclared_attacked_notes"] += g["undeclared_attacked_notes"]
    for r in runs:
        if any(r.get(k) != counts[r["name"]][k] for k in RUN_COUNTS):
            raise ValueError(f"run {r['name']!r}: the undeclared-voice counts differ from the counter's")
    return counts


def check_order(repo: Path, samples_root: Path, runs: list[dict]) -> dict:
    """Audit Y3 (not a hard guarantee; file times can be set): every fresh pool's index.jsonl must be written after the
    begin record first reached main. Returns both times for the pick file."""
    t0 = _git(repo, "log", "--diff-filter=A", "--format=%ct", "refs/heads/main", "--", A7_BEGIN_PATH).stdout.split()
    if not t0:
        raise ValueError("the begin record has no commit on main")
    begin_time = int(t0[-1])
    first = min(int((Path(samples_root) / Path(r["provenance"]["run_dir"]).name / "samples" / "index.jsonl").stat().st_mtime)
                for r in runs)
    if first < begin_time:
        raise ValueError("a fresh pool was written before the begin record reached main")
    return {"begin_committed_unix": begin_time, "first_pool_index_unix": first,
            "note": "file times, not a hard guarantee (audit Y3)"}


def choose_a7(runs: list[dict], ref: dict, a7: dict, input_pick: dict, runs_root: Path, samples_root: Path,
              begin: dict, input_sha256: str, reference_sha256: str, disclose: bool = True) -> dict:
    """Amendment A7's choice (stage0_5.a7.pick): the 8 redesign-set checkpoints, unchanged, gated on FRESH pools
    (seeds gate_seed_base + 0..gate_seed_count-1, from the twin) with criterion 4 on the eval adapter's A7 voice count
    (each sample's voices_a7; criteria 1-3 as committed), then the unchanged choice on the input pick file's BPB table.
    From the input file (the committed redesign pick, by the twin's sha256): the cells, their best_pt / config /
    data_meta sha256s, the order and the BPB table."""
    check_grid(runs, ref, False, True)
    rec = begin["record"]
    if input_sha256 != a7["choose_mode"]["input_sha256"]:
        raise ValueError("the input pick is not the one A7 names (audit W6)")
    if reference_sha256 != rec["reference_sha256"]:
        raise ValueError("the reference is not the one the begin record names (audit W4)")
    if ref["provenance"]["adapter_sha256"] != rec["reference_adapter_sha256"]:   # round 1's adapter (director)
        raise ValueError("the reference's own adapter_sha256 is not the begin record's reference_adapter_sha256")
    adapters = {r["provenance"]["adapter_sha256"] for r in runs}
    if adapters != {rec["adapter_sha256"]}:   # the adapter that wrote voices_a7 is the begin record's (audit W1)
        raise ValueError(f"every fresh run's adapter_sha256 must be the begin record's {rec['adapter_sha256'][:12]}")
    sr = Path(samples_root)
    if sr.name != rec["pool_dir"]:
        raise ValueError(f"the fresh pools are {rec['pool_dir']}/, not {sr.name}/ (audit W2)")
    moved = sorted(x.name for x in sr.glob("*.partial-*")) if sr.is_dir() else []
    if moved:
        raise ValueError(f"{sr} holds a moved-aside pool ({moved[0]}): a fresh pool is drawn once (A7 item 3)")
    cells_in, ver_in, bpb_in = input_pick.get("cells") or {}, input_pick.get("verified") or {}, input_pick.get("bpb") or {}
    if sorted(r["name"] for r in runs) != sorted(bpb_in) or sorted(bpb_in) != sorted(a7["checkpoints"]):
        raise ValueError("A7 runs must be exactly the input pick's 8 cells, which are the twin's A7 checkpoints")
    verified = {}
    for r in runs:
        v = verify_run(r, runs_root, samples_root, ref, seed_base=a7["gate_seed_base"])
        ck = r["provenance"]["checkpoint_sha256"]
        if ck != a7["checkpoints"][r["name"]] or cells_in.get(cell_key(r)) != ck or \
                any(v[k] != (ver_in.get(r["name"]) or {}).get(k) for k in ("config_sha256", "data_meta_sha256", "best_pt_sha256")):
            raise ValueError(f"run {r['name']!r}: not the input pick's / A7's checkpoint, config or data meta")
        if not _close(r["bpb"], bpb_in[r["name"]]):
            raise ValueError(f"run {r['name']!r}: its bpb is not the input pick's BPB table")
        verified[r["name"]] = v
    check_pool_side(sr, begin, runs)
    gates = {r["name"]: gate(r, ref, "voices_a7") for r in runs}
    ordered, pick, steps = _choice(runs, gates, {k: float(x) for k, x in bpb_in.items()})
    return {"order": [r["name"] for r in ordered], "steps": steps, "pick": None if pick is None else pick["name"],
            "pick_run_dir": None if pick is None else pick["provenance"]["run_dir"],
            "pick_checkpoint_sha256": None if pick is None else pick["provenance"]["checkpoint_sha256"],
            "gate": [gates[r["name"]] for r in ordered], "bpb": {r["name"]: bpb_in[r["name"]] for r in ordered},
            "verified": verified, "cells": {cell_key(r): r["provenance"]["checkpoint_sha256"] for r in ordered},
            "disclosure": {r["name"]: a7_disclosure(r, samples_root) for r in ordered} if disclose else None,
            "grid": {"contexts": sorted({int(r["context"]) for r in runs}), "redesign": True, "note_q": REDESIGN_Q,
                     "a7": True, "gate_seed_base": a7["gate_seed_base"], "gate_seed_count": a7["gate_seed_count"]},
            "thresholds": {"coherent_margin": COHERENT_MARGIN, "ks_max": KS_MAX, "cap_margin": CAP_MARGIN,
                           "tv_max": TV_MAX, "one_percent": ONE_PERCENT, "compare_decimals": DECIMALS}}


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
    ordered, pick, steps = _choice(runs, gates, {r["name"]: r["bpb"] for r in runs})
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
    c.add_argument("--a7", metavar="REDESIGN_PICK", help="Amendment A7's choice: the committed redesign pick file (the "
                   "twin's stage0_5.a7.pick.choose_mode.input_sha256); fresh pools at the twin's gate_seed_base")
    c.add_argument("--a7-begin", help=f"with --a7: the begin record ({A7_BEGIN_PATH}), committed on main")
    c.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]), help="repository whose main holds docs/v3")
    b = sub.add_parser("a7-begin", help="write A7's begin record (then commit it to main before any fresh sample)")
    b.add_argument("--runs-root", required=True)
    b.add_argument("--a7-commit", required=True, help="A7's commit on main (the director gives it)")
    b.add_argument("--reference", required=True, help="the committed reference.json A7 names (its sha256 is checked)")
    b.add_argument("--adapter-eval-commit", required=True, help="eval's commit holding A7's counter (director: 9b91dcf)")
    b.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    b.add_argument("--out", required=True)
    cb = sub.add_parser("a7-check-begin", help="the FRESH runner's gate: the begin record on main matches the runs")
    cb.add_argument("--begin", required=True)
    cb.add_argument("--runs-root", required=True)
    cb.add_argument("--code-dir", required=True, help="the checkout whose sampler would run")
    cb.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    c.add_argument("--out", required=True)
    k = sub.add_parser("tokens")
    k.add_argument("--train", required=True)
    k.add_argument("--tokenizer", required=True)
    k.add_argument("--experiment", default="c1750")
    k.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if getattr(a, "repo", None) is not None:
        from .btune import check_repo
        try:
            check_repo(Path(a.repo))   # never another clone's main (audit X4)
        except ValueError as e:
            raise SystemExit(str(e)) from None
    if a.cmd in ("a7-begin", "a7-check-begin"):
        from .protocol import effective
        try:
            if a.cmd == "a7-begin":
                rec = a7_begin_record(Path(a.repo), Path(a.runs_root), effective(Path(a.repo)), a.a7_commit, a.reference,
                                      a.adapter_eval_commit)
                Path(a.out).parent.mkdir(parents=True, exist_ok=True)
                Path(a.out).write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
                print(f"A7 begin record -> {a.out} (commit it to main before any fresh sample)")
            else:
                got = check_a7_begin(Path(a.repo), a.begin, Path(a.runs_root), effective(Path(a.repo)), Path(a.code_dir))
                print(f"A7 begin record ok: {got['sha256']}")
        except ValueError as e:
            raise SystemExit(str(e)) from None
        return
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
    if a.redesign and a.a7:
        raise SystemExit("--redesign and --a7 are separate choices")
    first = None
    if a.a7:
        from .protocol import effective
        twin = effective(repo)
        if not a.a7_begin:
            raise SystemExit("--a7 needs --a7-begin, the committed begin record (A7 item 3)")
        try:
            a7 = a7_pick_rules(twin)
        except ValueError as e:
            raise SystemExit(str(e)) from None
        rel = committed_on_main(repo, a.a7)
        if _sha(a.a7) != a7["choose_mode"]["input_sha256"]:
            raise SystemExit(f"--a7 {rel} is not the input A7 names ({a7['choose_mode']['input_sha256'][:12]})")
        want_out = str(a7.get("pick_file") or "").split(":")[0].strip()
        if want_out and Path(a.out).name != Path(want_out).name:
            raise SystemExit(f"A7's pick file is {want_out}, not {a.out}")
        first = json.loads(Path(a.a7).read_text())
    elif a.redesign:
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
    if a.a7:
        try:
            begin = check_a7_begin(repo, a.a7_begin, Path(a.runs_root), twin, Path(__file__).resolve().parents[3])
        except ValueError as e:
            raise SystemExit(str(e)) from None
        res = choose_a7(runs, ref, a7, first, Path(a.runs_root), Path(a.samples_root), begin,
                        input_sha256=_sha(a.a7), reference_sha256=_sha(a.reference))
        try:
            counts = rederive_voices_a7(repo, runs, Path(a.samples_root), begin["record"]["adapter_sha256"],
                                        begin["record"]["adapter_eval_commit"])
            order = check_order(repo, Path(a.samples_root), runs)
        except ValueError as e:
            raise SystemExit(str(e)) from None
        res["a7"] = {"voices_a7_rederived": sum(len(r["samples"]) for r in runs), "undeclared_counts_rederived": counts,
                     "order": order, "reference_note": "the reference is pinned by its sha256 (A7-count), not by a "
                     "path on main (audit Y4)"}
        import subprocess
        main_sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", "refs/heads/main^{commit}"],
                                  capture_output=True, text=True).stdout.strip()
        am = _git_show(repo, "docs/v3/amendments.json")
        res["a7"] = {**res["a7"], "a7_commit": begin["record"]["a7_commit"], "begin_sha256": begin["sha256"],
                     "begin_record": A7_BEGIN_PATH, "main_commit": main_sha,
                     "amendments_sha256": hashlib.sha256((am or "").encode()).hexdigest() if am is not None else None,
                     "a7_block_sha256": hashlib.sha256(json.dumps(twin["stage0_5"]["a7"], sort_keys=True).encode()).hexdigest()}
    else:
        res = choose(runs, ref, a.with_16k, bool(a.redesign), Path(a.runs_root), Path(a.samples_root), first)
    res["reference_checked"] = ref_check
    res["inputs"] = {"reference": {"file": Path(a.reference).name, "sha256": _sha(a.reference)},
                     "runs": [{"file": Path(p).name, "sha256": _sha(p)} for p in a.runs],
                     "stage05_log": {"path": LOG_PATH, "sixteen_k": a.with_16k},
                     "first_round_pick": {"file": Path(a.redesign).name, "sha256": _sha(a.redesign)} if a.redesign else None,
                     "a7_input_pick": {"file": Path(a.a7).name, "sha256": _sha(a.a7)} if a.a7 else None}
    res["a1_pins"] = {"build_manifest_sha256": rp["build_manifest_sha256"], "tokenizer_sha256": tok_pin}
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, indent=1) + "\n")
    tmp.replace(out)
    print(json.dumps({"pick": res["pick"], "steps": res["steps"]}, indent=1))


if __name__ == "__main__":
    main()
