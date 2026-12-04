"""v3 mechanism (a), the habituating critic loop (docs/v3/PREREGISTRATION.md 12.2; F1.md M10). Skeleton: config
validation, the round plan, ranking, and the checks on the eval lane's filter output. Running the steps waits for
F2 (the values below) and the agreed filter interface.

Per seed, per round k = 0 .. R-1:
  pool    sample pool_n pieces from G_k with A0 decoding (mtmodel.v3prompts headers drawn by A0's rule, S9;
          mt-sample --refill --batch <pool_batch> --unseen, one invocation)            -> r<k>/pool/
  nll     NLL per token of the pool under C_0 (the round-0 corpus model) and under H_k; C_0 on val_jsonl once per
          seed (arm mode: c_val; B mode: the window's held-back c_train slice, never c_val)
  filter  the eval lane's detector-free filter (6.3 floor, copy check, C_0 NLL <= its val p90, voice bound), from
          main: arm mode `python -I -m mtcoh.mecha_filter_arm filter`, B mode `python -I -m mtcoh.mecha_filter_b filter
          --btune-split --window --btune-stamp` (val = window t's g0_val, copy index = c_train with A <= end of t,
          voice bound recomputed on g0_train; no voice-bound option). filter_on_main checks the five files the twin
          pins (mechanism_a.filter_sha256: mecha_filter.py, selection.py, mecha_filter_b.py, mecha_filter_arm.py,
          filter_guard.py) on main; main's commit, the five sha256s and the entry that ran (filter_entry, its
          sha256 read at run time; check_filter_entry) go into the round record (filter_command, filter_inputs,
          check_survivors) -> r<k>/survivors.json
  rank    keep the keep_n survivors with the highest H_k NLL per token (M-a, M-B), or a seeded shuffle (L0)
          -> r<k>/kept.json
  commit  sha256 of pool, NLLs, survivors.json and kept.json, committed to git before anything trains on them
  train   G_{k+1} = fine-tune G_k on the corpus + kept at dose d; H_{k+1} = fine-tune H_k on kept at rate h
Every value marked F2 is required (no default) and must equal the effective twin's mechanism_a.<key> (paths fixed in
code; prereg_dir exactly docs/v3); in B mode dose, h_rate and rounds must be a setting of design_b's grid instead:
the loop never runs on a value the protocol does not fix. In B mode the corpus and val files must be the btune
split's window files (check_inputs), so nothing in B tuning reads c_val. Inputs are only the stage's training split, model NLLs, mtcoh and the copy check (12.1); no target set, style
marker or instrument output is read.

    python -m mtmodel.mecha plan --config configs/mecha-<name>.json [--repo REPO]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

from .btune import same

F2_KEYS = ("pool_n", "keep_n", "dose", "h_rate", "rounds", "g_finetune_tokens", "h_step_tokens", "h0", "seeds",
           "pool_seed_base", "pool_batch", "arm_index", "l0_run")
OUTCOME_J = 99   # slot j of the outcome sample (protocol-lane draft eb28597, 12.2)
# the report baselines (3.3 / section 9; director's decision D-S1, main 1ef0d53): ckpt10 / ckpt30 of each G_0^s,
# 2,000 per checkpoint and seed at f = s, j = 99, a = the twin's arm_index["ckpt10"] / ["ckpt30"] (4 / 5). They are
# slots of the seed scheme, never loop arms: only LOOP_ARMS run 12.2's rounds (A0 has no loop either).
REPORT_KINDS = ("ckpt10", "ckpt30")
LOOP_ARMS = ("M-a", "M-B", "L0")
OUTCOME_N = 2_000   # per arm and seed (section 4, 5; power_stage1); also the report baselines' and B's final pool
RANKERS = ("h_nll", "shuffle")  # M-a / M-B rank by H_k surprise; L0 keeps a seeded shuffle
CONFIG_KEYS = ("name", "experiment", "prereg_dir", "mode", "ranker", "gen0_checkpoint", "c0_checkpoint", "train_jsonl",
               "val_jsonl", "out_root", "f2")
MODES = ("arm", "B")   # a C' arm (M-a, M-B's final run, L0), or one B-tuning run (12.3) on a btune split window
TWIN_NS = "mechanism_a"   # F2 values live at <twin>.mechanism_a.<key>; fixed here, never chosen by a config (audit H2)
B_NS = "design_b"         # in B mode dose / h_rate / rounds come from the B grid instead (12.3)
MAIN_REF = "refs/heads/main"
H0_CHOICES = {"c0": "c0_checkpoint", "gen0": "gen0_checkpoint"}   # H_0 is one of the checked starting models (S2)
# the eval lane's filter, called from main: its files are pinned by the twin's mechanism_a.filter_sha256, never by a
# config (F2 leakage audit M4, 2026-12-04). Arm mode runs mtcoh.mecha_filter_arm (filter_guard's clean-tree check,
# then mecha_filter's own main, unchanged; eval main 33f5a80), whose record names mtcoh.mecha_filter; B mode runs
# mecha_filter_b (which calls the guard and imports mecha_filter's per-piece rules); both import selection.
FILTER_FILES = {"arm": "eval/src/mtcoh/mecha_filter.py", "B": "eval/src/mtcoh/mecha_filter_b.py"}   # the record's
SELECTION_FILE = "eval/src/mtcoh/selection.py"
ARM_ENTRY_FILE = "eval/src/mtcoh/mecha_filter_arm.py"
GUARD_FILE = "eval/src/mtcoh/filter_guard.py"
FILTER_PINS = (FILTER_FILES["arm"], SELECTION_FILE, FILTER_FILES["B"], ARM_ENTRY_FILE, GUARD_FILE)
FILTER_MODULES = {"arm": "mtcoh.mecha_filter_arm", "B": "mtcoh.mecha_filter_b"}   # the module each mode runs
RECORD_FILTER = {"arm": "mtcoh.mecha_filter", "B": "mtcoh.mecha_filter_b"}       # the "filter" its record names
# the file of the module each mode runs: its sha256, read at run time, goes into the round record (filter_entry),
# because the arm record looks the same whether the guarded entry or plain mecha_filter ran (audit G1; director
# 2026-12-04: the model lane's round record, not eval's pinned file)
ENTRY_FILES = {"arm": ARM_ENTRY_FILE, "B": FILTER_FILES["B"]}
# frozen data files the filters read, bound to main's blobs at the same commit (audit F1)
FILTER_DATA = {"selection_record_sha256": "eval/v3/stage1/floors_selection.json",
               "selection_numbers_sha256": "eval/v3/stage1/selection_numbers.json"}
# the trees a filter run imports or reads: its checkout must be clean there (audit F1)
FILTER_TREES = ("eval/src", "eval/v3/stage1", "experiment_c/src", "experiment_c/prereg.json")
# the modules a filter run imports; each must resolve inside the filter checkout (audit F1a)
FILTER_IMPORTS = ("mtcoh.mecha_filter", "mtcoh.mecha_filter_b", "mtcoh.mecha_filter_arm", "mtcoh.filter_guard",
                  "mtcoh.selection", "mtcoh.coherence", "mteval.piece",
                  "mteval.copying", "mteval.io", "mteval.freezing", "mtselect.select", "expc.coherence", "expc.pools")
# each package must load from its TRACKED source dir (clean under FILTER_TREES), never from a venv's site-packages,
# which also sits inside the checkout (audit F1b)
FILTER_PACKAGES = {"mtcoh": "eval/src/mtcoh", "mteval": "eval/src/mteval", "mtselect": "eval/src/mtselect",
                   "expc": "experiment_c/src/expc"}
# import every listed module, then report the file of every loaded module of those packages (inits and transitive
# submodules included); a module without a file reports None
_ORIGINS = ("import importlib, json, sys\n"
            "mf = importlib.import_module('mtcoh.mecha_filter')\n"   # puts its experiment_c/src on sys.path
            "pk = set(json.loads(sys.argv[1]))\n"
            "for m in sys.argv[2:]: importlib.import_module(m)\n"
            "print(json.dumps({'repo': str(mf._REPO), 'origins': {n: getattr(m, '__file__', None) "
            "for n, m in sorted(sys.modules.items()) if n.split('.')[0] in pk}}))\n")
HEADER_SOURCE_B = "g0_train"   # design_b.header_source: B's %v3h headers come from window t's g0_train (audit L1)


def _get(d: dict, dotted: str):
    for part in dotted.split("."):
        if not isinstance(d, dict) or part not in d:
            raise KeyError(dotted)
        d = d[part]
    return d


def validate(cfg: dict, twin: dict | None) -> dict:
    """The config with every F2 value present and equal to the effective twin's (main's prereg.json + amendments.json)
    at the fixed path mechanism_a.<key>; in B mode dose and h_rate must be in the B grid (design_b.d_grid / h_grid)
    and rounds equal design_b.rounds. mecha is v3-only: prereg_dir must be exactly "docs/v3" (audit H1)."""
    missing = [k for k in CONFIG_KEYS if k not in cfg]
    if missing:
        raise ValueError(f"mecha config lacks {missing}")
    if "filter_sha256" in cfg:
        raise ValueError("filter_sha256 is not a mecha config key: the filter is pinned by the twin's "
                         "mechanism_a.filter_sha256 (audit M4)")
    if cfg["prereg_dir"] != "docs/v3":
        raise ValueError(f"mecha runs only under prereg_dir 'docs/v3' (got {cfg['prereg_dir']!r})")
    if "twin_paths" in cfg:
        raise ValueError("twin_paths is not a mecha config key: the F2 paths are fixed in code (mechanism_a.<key>)")
    if cfg["mode"] not in MODES:
        raise ValueError(f"mode must be one of {MODES}, not {cfg['mode']!r}")
    if cfg["ranker"] not in RANKERS:
        raise ValueError(f"ranker must be one of {RANKERS}, not {cfg['ranker']!r}")
    f2 = cfg["f2"]
    lacking = [k for k in F2_KEYS if k not in f2]
    if lacking:
        raise ValueError(f"F2 values missing (no defaults; they come from the F2 twin): {lacking}")
    if twin is None:
        raise ValueError("no effective v3 twin on main to check the F2 values against")
    a, b = twin.get(TWIN_NS), twin.get(B_NS)
    from_b = {"dose", "h_rate", "rounds"} if cfg["mode"] == "B" else set()
    if cfg["mode"] == "arm" and cfg.get("arm") == "M-B":
        from_b = {"dose", "h_rate"}   # B's pick, from the committed B pick record (check_inputs; audit U6)
    for k in F2_KEYS:
        if k in from_b:
            continue
        if not isinstance(a, dict) or k not in a:
            raise ValueError(f"F2 value {k}: the twin has no {TWIN_NS}.{k} (F2 not frozen yet?)")
        if not same(a[k], f2[k]):
            raise ValueError(f"F2 value {k} = {f2[k]!r}, but the committed twin's {TWIN_NS}.{k} is {a[k]!r}")
    if from_b:
        if not isinstance(b, dict) or any(k not in b for k in ("d_grid", "h_grid", "rounds")):
            raise ValueError(f"B mode: the twin has no {B_NS}.d_grid / h_grid / rounds (F2 not frozen yet?)")
        if not (any(same(x, f2["dose"]) for x in b["d_grid"]) and any(same(x, f2["h_rate"]) for x in b["h_grid"])
                and ("rounds" not in from_b or same(f2["rounds"], b["rounds"]))):
            raise ValueError(f"B mode: (dose {f2['dose']}, h_rate {f2['h_rate']}, rounds {f2['rounds']}) is not a "
                             f"setting of the twin's {B_NS} grid")
    if cfg["mode"] == "arm":
        if cfg.get("arm") not in (f2["arm_index"] or {}):
            raise ValueError(f"arm mode needs 'arm', one of the twin's arm_index keys {sorted(f2['arm_index'])}")
        if cfg["arm"] == "A0":
            raise ValueError("A0 has no loop: its outcome sample is drawn by the A0 runner (pool_seed with a = 0, j = 99)")
        if cfg["arm"] not in LOOP_ARMS:
            raise ValueError(f"arm {cfg['arm']!r} runs no loop: only {LOOP_ARMS} do (report baselines are slots, D-S1)")
        if (cfg["arm"] == "L0") != (cfg["ranker"] == "shuffle"):
            raise ValueError("L0 ranks by a seeded shuffle and only L0 does")
    elif "arm" in cfg:
        raise ValueError("B mode takes no 'arm': its slot index is the setting's place in the design_b grid")
    if cfg["mode"] == "B":
        from .btune import TRANSITIONS
        if not (isinstance(cfg.get("window"), int) and not isinstance(cfg.get("window"), bool)
                and 0 <= cfg["window"] < len(TRANSITIONS)):
            raise ValueError(f"B mode needs window = an int in 0..{len(TRANSITIONS) - 1} (audit U3)")
        if not (isinstance(b, dict) and "header_source" in b and same(b["header_source"], HEADER_SOURCE_B)):
            raise ValueError(f"B mode: the twin's {B_NS}.header_source must be {HEADER_SOURCE_B!r} (B's headers come "
                             f"from window t's g0_train only; audit L1), not {(b or {}).get('header_source')!r}")
    elif "window" in cfg:
        raise ValueError("arm mode takes no window")
    if f2["l0_run"] != L0_RUN:   # F2 draft 89e1cbf: an F2 twin value, "v3-c1750" exactly (audit Z2)
        raise ValueError(f"l0_run must be {L0_RUN!r}, not {f2['l0_run']!r}")
    idx = f2["arm_index"]
    if not (isinstance(idx, dict) and idx.get("A0") == 0 and all(type(v) is int for v in idx.values())
            and len(set(idx.values())) == len(idx) and all(0 <= v < 10 for v in idx.values())):
        raise ValueError("arm_index must map arms to distinct ints in 0..9 with A0 = 0 (audit U4)")
    if set(idx) - {"A0", *LOOP_ARMS, *REPORT_KINDS}:
        raise ValueError(f"arm_index names unknown slots {sorted(set(idx) - {'A0', *LOOP_ARMS, *REPORT_KINDS})}")
    if not (isinstance(f2["seeds"], list) and all(type(s) is int and 0 <= s < 5 for s in f2["seeds"])
            and len(set(f2["seeds"])) == len(f2["seeds"])):
        raise ValueError("seeds must be distinct ints in 0..4, so arm f stays below B's 5 + t (audit U4)")
    if f2["h0"] not in H0_CHOICES:
        raise ValueError(f"h0 must name a checked starting checkpoint, one of {sorted(H0_CHOICES)}, not {f2['h0']!r}")
    if not (type(f2["rounds"]) is int and 1 <= f2["rounds"] < OUTCOME_J and f2["seeds"]):
        raise ValueError(f"rounds must be an int in 1..{OUTCOME_J - 1} (j = 99 is the outcome sample) and seeds "
                         "a non-empty list (audit U4)")
    if not (0 < f2["keep_n"] <= f2["pool_n"]):
        raise ValueError("keep_n must be in (0, pool_n]")
    return cfg


def check_inputs(cfg: dict, twin: dict, repo: Path) -> dict:
    """The corpus and val files and the starting checkpoints a run uses (audits M2, R1-R3). cfg["build"] is the pinned
    c1750v3 build.
    B mode: cfg["btune_split"] is re-derived by btune.verify_split under cfg["btune_config"] (so a fabricated
    splits.json is refused); train_jsonl / val_jsonl must be window cfg["window"]'s g0_train / g0_val, and both
    gen0_checkpoint and c0_checkpoint must have been trained on exactly those (their data meta), so C_0's val p90
    and G_0's checkpoint come from the held-back c_train slice, never c_val (2.6), and G_0 never saw the t+1 pieces.
    Arm mode: train_jsonl / val_jsonl must be the pinned build's c1750/train.jsonl and c1750/val.jsonl (by the
    manifest's sha256), and both checkpoints trained on exactly those. Returns the sha256s for the round record."""
    from . import btune
    if "build" not in cfg:
        raise ValueError("mecha config needs 'build' (the pinned c1750v3 build)")
    build = Path(cfg["build"])
    btune.check_pin(_sha(build / "manifest.json"), twin)
    tr, va = _sha(Path(cfg["train_jsonl"])), _sha(Path(cfg["val_jsonl"]))
    if cfg["mode"] == "B":
        for k in ("btune_split", "btune_config", "btune_stamp", "window"):
            if k not in cfg:
                raise ValueError(f"B mode needs {k!r}")
        btune.check_stamp(Path(cfg["btune_split"]), Path(cfg["btune_stamp"]), Path(repo))   # grouping checked (S1)
        s = btune.verify_split(Path(cfg["btune_split"]), Path(cfg["btune_config"]), twin, build)
        w = s["transitions"][int(cfg["window"])]
        want_tr, want_va = w["g0_train_sha256"], w["g0_val_sha256"]
        where = f"window {cfg['window']}'s g0_train / g0_val of {cfg['btune_split']}"
    else:
        if any(k in cfg for k in ("btune_split", "btune_config", "btune_stamp", "window")):
            raise ValueError("arm mode takes no btune_split / btune_config / btune_stamp / window")
        if cfg.get("arm") == "M-B":   # B's pick, from the committed pick record (audit U6)
            if "b_pick" not in cfg:
                raise ValueError("arm M-B needs 'b_pick', the committed btune pick record")
            pk = json.loads(btune.committed_on_main_file(Path(cfg["b_pick"]), Path(repo), "the B pick record")
                            .read_text()).get("pick") or {}
            if not (same(pk.get("d"), cfg["f2"]["dose"]) and same(pk.get("h"), cfg["f2"]["h_rate"])):
                raise ValueError(f"arm M-B: (dose, h_rate) must be the B pick's ({pk.get('d')}, {pk.get('h')})")
        elif "b_pick" in cfg:
            raise ValueError("only arm M-B takes b_pick")
        want_tr = btune.manifest_file_sha(build, "c1750/train.jsonl")
        want_va = btune.manifest_file_sha(build, "c1750/val.jsonl")
        where = f"the pinned build's c1750/train.jsonl / val.jsonl"
    if tr != want_tr or va != want_va:
        raise ValueError(f"{cfg['mode']} mode: train_jsonl / val_jsonl are not {where}")
    cks = {}
    for k in ("gen0_checkpoint", "c0_checkpoint"):
        ci = btune.checkpoint_inputs(Path(cfg[k]))
        if ci["train"] != [want_tr] or ci["val"] != [want_va]:
            raise ValueError(f"{k} was not trained on {where}")
        cks[k] = ci["checkpoint_sha256"]
    return {"train_sha256": tr, "val_sha256": va, **{f"{k}_sha256": v for k, v in cks.items()},
            "h0_checkpoint_sha256": cks[H0_CHOICES[cfg["f2"]["h0"]]]}


def pool_seed(base: int, f: int, a: int, j: int, i: int) -> int:
    """The sampling seed of sample i (protocol-lane draft eb28597, 12.2): base + 1e7 f + 1e4 (100 a + j) + i, with
    base = 1e8 (2 + stage) (300,000,000 for stage 1). f = the arm's seed s, or 5 + t in B; a = the arm index, or the B
    setting's grid index; j = the round k, or 99 for the outcome sample. The guards keep every term in its digits."""
    slot = 100 * a + j
    if not (0 <= i < 10_000 and 0 <= j < 100 and 0 <= slot < 1_000 and 0 <= f < 10):
        raise ValueError(f"seed terms out of range: f {f}, a {a}, j {j}, i {i}")
    return base + 10_000_000 * f + 10_000 * slot + i


GEN_CAP = 2_048                      # the generation cap in every later stage (section 4, 3.2)
SAMPLER_FILE = "model/src/mtmodel/sample.py"
SAMPLE_TEMPERATURE = 1.0


def pool_layout(f2: dict, sampler_sha256: str) -> dict:
    """What every loop pool and outcome sample stores as its layout (12.2 "Pool layout"; protocol lane's check,
    2026-12-04): refill sampler, f2's pool_batch slots, cap 2,048, temperature 1.0, X:1, --unseen, and the sampler
    code's sha256. Part of what a seed means: the same seeds under another layout are other samples (bf16)."""
    return {"sampler": "refill", "refill": True, "batch": f2["pool_batch"], "max_total_tokens": GEN_CAP,
            "temperature": SAMPLE_TEMPERATURE, "prompt": "X:1", "unseen": True, "sampler_sha256": sampler_sha256}


def check_pool_record(pool: Path, f2: dict, sampler_sha256: str, seeds: tuple[int, int] | None = None) -> dict:
    """A pool counts only with its pool_record.json: the layout equal to pool_layout (type-strict) and the index it
    recorded unchanged. Refused before the filter reads it and again at the round commit."""
    p = Path(pool) / "pool_record.json"
    if not p.exists():
        raise ValueError(f"{pool}: no pool_record.json (the layout is part of what a seed means; 12.2)")
    rec = json.loads(p.read_text())
    if not same(rec.get("layout"), pool_layout(f2, sampler_sha256)):
        raise ValueError(f"{pool}: layout {rec.get('layout')} is not the frozen one {pool_layout(f2, sampler_sha256)}")
    if rec.get("index_sha256") != _sha(Path(pool) / "samples" / "index.jsonl"):
        raise ValueError(f"{pool}: samples/index.jsonl changed since the pool record")
    lay = pool_layout(f2, sampler_sha256)   # the rows the sampler wrote carry the same layout (audit L-a)
    want = {"batch": lay["batch"], "refill": True, "temperature": lay["temperature"],
            "max_total_tokens": lay["max_total_tokens"], "top_k": 0, "top_p": 1.0, "min_p": 0.0, "unseen": True,
            "prompt_id": None}
    got_seeds = []
    for line in open(Path(pool) / "samples" / "index.jsonl"):
        if line.strip():
            row = json.loads(line)
            got_seeds.append(row.get("seed"))
            bad = {k: row.get(k, "missing") for k, v in want.items() if not same(row.get(k, "missing"), v)}
            if bad:
                raise ValueError(f"{pool}: row {row.get('sample_id')} was not sampled with the frozen layout: {bad}")
    if seeds is not None:   # the rows' own seeds are exactly the scheme's range (audit; as stage05.verify_run)
        lo, hi = seeds
        if sorted(got_seeds) != list(range(lo, hi + 1)) or rec.get("seeds") != [lo, hi]:
            raise ValueError(f"{pool}: its rows' seeds are not exactly {lo}..{hi} (12.2 seed scheme)")
    return rec


def outcome_seeds(base: int, f: int, a: int, n: int = OUTCOME_N) -> tuple[int, int]:
    """(first, last) seed of an outcome sample of n at slot j = 99: an arm's (f = s, a = its arm_index), A0's from
    G_0^s (a = 0), a report baseline's (f = s, a = arm_index[kind]), or a B lineage's final pool (f = 5 + t, a = the
    setting index; director's ruling Q1). Every seed passes pool_seed's guards."""
    if not 0 < n <= 10_000:
        raise ValueError("an outcome sample holds 1..10,000 pieces")
    return pool_seed(base, f, a, OUTCOME_J, 0), pool_seed(base, f, a, OUTCOME_J, n - 1)


def seed_table(f2: dict, twin: dict | None = None) -> list[dict]:
    """Every stage 1 seed range the loop draws, for the begin record: per arm and seed the rounds' pools and the
    outcome; A0's outcome; the report baselines; per B window and setting the rounds' pools and the final pool. The
    ranges must be pairwise disjoint (checked here)."""
    base, n, R = f2["pool_seed_base"], f2["pool_n"], f2["rounds"]
    rows = []
    for s in f2["seeds"]:
        rows.append({"what": "A0 outcome", "s": s, "range": outcome_seeds(base, s, f2["arm_index"]["A0"])})
        for kind in REPORT_KINDS:
            if kind not in f2["arm_index"]:
                raise ValueError(f"the twin's arm_index has no {kind!r} slot (director's decision D-S1)")
            a = f2["arm_index"][kind]
            rows.append({"what": f"report {kind}", "s": s, "range": outcome_seeds(base, s, a)})
        for arm in ("M-a", "M-B", "L0"):
            a = f2["arm_index"][arm]
            rows += [{"what": f"{arm} pool", "s": s, "k": k, "range": (pool_seed(base, s, a, k, 0),
                                                                        pool_seed(base, s, a, k, n - 1))}
                     for k in range(R)]
            rows.append({"what": f"{arm} outcome", "s": s, "range": outcome_seeds(base, s, a)})
    b = (twin or {}).get(B_NS)
    if b:
        from .btune import TRANSITIONS
        grid = [(d, h) for d in sorted(b["d_grid"]) for h in sorted(b["h_grid"])]
        for t in range(len(TRANSITIONS)):
            for a in range(len(grid)):
                rows += [{"what": "B pool", "t": t, "a": a, "k": k,
                          "range": (pool_seed(base, 5 + t, a, k, 0), pool_seed(base, 5 + t, a, k, n - 1))}
                         for k in range(b["rounds"])]
                rows.append({"what": "B final pool", "t": t, "a": a, "range": outcome_seeds(base, 5 + t, a)})
    spans = sorted(r["range"] for r in rows)
    if any(lo2 <= hi1 for (_, hi1), (lo2, _) in zip(spans, spans[1:])):
        raise ValueError("two seed ranges of the stage 1 table overlap")
    return rows


def slot_a(cfg: dict, twin: dict | None = None) -> int:
    """a: the arm's index (mechanism_a.arm_index), or in B the (dose, h_rate) setting's index in design_b's grid
    order, d ascending then h ascending."""
    f2 = cfg["f2"]
    if cfg["mode"] == "arm":
        return int(f2["arm_index"][cfg["arm"]])
    b = (twin or {}).get(B_NS) or {}
    grid = [(d, h) for d in sorted(b["d_grid"]) for h in sorted(b["h_grid"])]
    hit = [n for n, (d, h) in enumerate(grid) if same(d, f2["dose"]) and same(h, f2["h_rate"])]
    if len(hit) != 1:
        raise ValueError(f"B mode: (dose, h_rate) is not exactly one setting of the design_b grid")
    return hit[0]


def seed_f(cfg: dict, s: int) -> int:
    """f: the arm's training seed s, or 5 + t (the window) in B mode."""
    return 5 + int(cfg["window"]) if cfg["mode"] == "B" else int(s)


def lineages(cfg: dict, twin: dict | None = None) -> list[tuple[str, int | None]]:
    """The loop's lineages: one per training seed s for an arm (dir s<s>); exactly ONE per (window, setting) in B
    (dir t<w>-a<a>; the seed list does not enter B's seeds or paths; audit U1)."""
    if cfg["mode"] == "B":
        return [(f"t{int(cfg['window'])}-a{slot_a(cfg, twin)}", None)]
    return [(f"s{s}", s) for s in cfg["f2"]["seeds"]]


def lineage_id(cfg: dict, s: int | None, twin: dict | None = None) -> str:
    """The canonical id that seeds H's stream (h_stream's `run`): the arm and seed, or B's window and setting; never
    the config's free `name` (audit U5)."""
    if cfg["mode"] == "B":
        return f"B-t{int(cfg['window'])}-a{slot_a(cfg, twin)}"
    return f"{cfg['arm']}-s{s}"


def h_tokens(kept_tokens: int, h_rate: float, step_tokens: int) -> dict:
    """H_{k+1}'s fine-tune length (12.2 step 5, draft): h_rate x the kept pieces' tokens, in whole steps of
    step_tokens, rounded up (at least 1; draft e4696ca), so that h_rate >= 1 sees every kept token at least once."""
    import math
    if kept_tokens <= 0 or h_rate <= 0 or step_tokens <= 0:
        raise ValueError("kept tokens, h_rate and the step must be > 0")
    steps = math.ceil(h_rate * kept_tokens / step_tokens)
    return {"tokens": steps * step_tokens, "steps": steps, "target_tokens": h_rate * kept_tokens}


def h_stream(lineage: str, k: int, kept: dict[str, list[list[int]]], tokens: int) -> dict:
    """H_{k+1}'s training stream (12.2 step 5, protocol-lane draft e4696ca): each kept piece in ONE variant, chosen by
    random.Random(f"{lineage}-H-r{k}-{sample_id}"); the pieces sorted by sample_id, shuffled once by
    random.Random(f"{lineage}-H-r{k}"), concatenated (F2 draft 375d8e9: lineage = lineage_id(cfg, s), which already
    holds the seed, e.g. "M-a-s0-H-r2-<sid>"); that order repeated pass after pass, cut at `tokens`
    (= h_tokens(...)["tokens"]; the overshoot continues the order). kept[sample_id] = the piece's variants (token
    ids), in the stage's fixed variant order (mt-prepare --augment-epochs 8, as the sel stream; the round record keeps
    variants_sha256 so the lists can be re-derived from the kept samples). `lineage` must be lineage_id(cfg, s)
    (audit U5). Returns the stream, the order, the variant picked per piece and the variant lists' sha256."""
    if not kept or tokens <= 0:
        raise ValueError("H's stream needs kept pieces and tokens > 0")
    pick = {}
    for sid in sorted(kept):
        variants = kept[sid]
        if not variants or any(not v for v in variants):
            raise ValueError(f"kept piece {sid}: no variant or an empty one")
        pick[sid] = random.Random(f"{lineage}-H-r{k}-{sid}").randrange(len(variants))
    order = sorted(kept)
    random.Random(f"{lineage}-H-r{k}").shuffle(order)
    one_pass = [t for sid in order for t in kept[sid][pick[sid]]]
    reps = -(-tokens // len(one_pass))
    variants_sha = hashlib.sha256(json.dumps([[sid, kept[sid]] for sid in sorted(kept)]).encode()).hexdigest()
    return {"stream": (one_pass * reps)[:tokens], "order": order, "variant": pick, "pass_tokens": len(one_pass),
            "passes": tokens / len(one_pass), "variants_sha256": variants_sha}


L0_RUN = "v3-c1750"   # the expected mechanism_a.l0_run (F2 draft 89e1cbf, 12.2): f"{l0_run}-{experiment}-s{s}-L0-r{k}"


def l0_shuffle_key(l0_run: str, experiment: str, s: int, k: int) -> str:
    """L0's seeded shuffle of round k's survivors: random.Random(this string) (rank(..., "shuffle", key)); l0_run is
    the validated config's f2["l0_run"] (the twin's mechanism_a.l0_run)."""
    return f"{l0_run}-{experiment}-s{s}-L0-r{k}"


def rank(survivors: list[str], h_nll: dict[str, float], keep_n: int, ranker: str, shuffle_seed: int | str) -> list[str]:
    """The kept ids: the keep_n survivors with the highest H_k NLL per token (ties broken by sample id), or for L0 the
    survivors sorted by sample_id and then shuffled by random.Random(shuffle_seed) (l0_shuffle_key), so the input's
    order never matters. Fewer survivors than keep_n keeps them all."""
    if ranker == "h_nll":
        missing = [s for s in survivors if s not in h_nll]
        if missing:
            raise ValueError(f"{len(missing)} survivors have no H_k NLL (e.g. {missing[0]})")
        order = sorted(survivors, key=lambda s: (-h_nll[s], s))
    elif ranker == "shuffle":   # F2 draft 34a17e6: sorted by sample_id, then shuffled (audit Z1)
        order = sorted(survivors)
        random.Random(shuffle_seed).shuffle(order)
    else:
        raise ValueError(f"unknown ranker {ranker!r}")
    return order[:keep_n]


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


HEX = frozenset("0123456789abcdef")


def filter_pins(twin: dict | None) -> dict[str, str]:
    """The twin's mechanism_a.filter_sha256: exactly the five FILTER_PINS paths, each a lowercase sha256. A missing
    or null key, a missing, extra or null path, or a value that is not a sha256 is refused (audit M4)."""
    pins = ((twin or {}).get(TWIN_NS) or {}).get("filter_sha256")
    if not isinstance(pins, dict):
        raise ValueError(f"the twin's {TWIN_NS}.filter_sha256 is {pins!r}: the filter is not pinned (F2 not frozen, "
                         "or the filter has not landed)")
    if sorted(pins) != sorted(FILTER_PINS):
        raise ValueError(f"{TWIN_NS}.filter_sha256 must pin exactly {list(FILTER_PINS)}, not {sorted(pins)}")
    bad = [p for p, v in pins.items() if not (isinstance(v, str) and len(v) == 64 and set(v) <= HEX)]
    if bad:
        raise ValueError(f"{TWIN_NS}.filter_sha256: no sha256 pinned for {bad}")
    return {p: pins[p] for p in FILTER_PINS}


def filter_on_main(repo: Path, twin: dict | None, commit: str | None = None) -> dict:
    """The round record's filter provenance: main's commit (resolved once) and the sha256 of each pinned file there.
    Refused unless every file the twin pins is on main with exactly its pinned sha256 (the loop never runs an
    unmerged or edited filter, in either mode). commit: a fixed commit of main instead of its tip (the begin record's
    filter checkout, Q5); it must be main's tip or an ancestor of it."""
    import subprocess
    pins = filter_pins(twin)
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", MAIN_REF + "^{commit}"], capture_output=True,
                       text=True)
    main_sha = r.stdout.strip()
    if r.returncode != 0 or not main_sha:
        raise ValueError(f"the filter is not on main (no {MAIN_REF})")
    if commit is not None:
        c = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", commit + "^{commit}"], capture_output=True,
                           text=True).stdout.strip()
        anc = subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", c or "0" * 40, main_sha],
                             capture_output=True)
        if not c or anc.returncode != 0:
            raise ValueError(f"{commit} is not a commit of main")
        main_sha = c
    def blob(path: str) -> str:
        r = subprocess.run(["git", "-C", str(repo), "show", f"{main_sha}:{path}"], capture_output=True)
        if r.returncode != 0:
            raise ValueError(f"{path} is not on main")
        return hashlib.sha256(r.stdout).hexdigest()

    got = {}
    for path, want in pins.items():
        got[path] = blob(path)
        if got[path] != want:
            raise ValueError(f"main's {path} is {got[path][:12]}, the twin pins {want[:12]}")
    # main is resolved once and the bytes hashed are main's at that commit; the filter must run from a clean checkout
    # of main_sha (check_filter_checkout) and its record must name main_sha as eval_commit (audits L2, F1)
    return {"main_commit": main_sha, "filter_sha256": got, "data_sha256": {k: blob(p) for k, p in FILTER_DATA.items()}}


def check_filter_checkout(code_dir: Path, python: Path, provenance: dict) -> Path:
    """The filter runs from a checkout of filter_on_main's main_commit, clean under FILTER_TREES (no edit, no untracked
    file), with an interpreter inside that checkout (its venv), so the code imported is main's at that commit, not a
    working tree or another ref's (audit F1). Returns the interpreter."""
    import subprocess
    code_dir = Path(code_dir).resolve()
    head = subprocess.run(["git", "-C", str(code_dir), "rev-parse", "--verify", "HEAD^{commit}"], capture_output=True,
                          text=True)
    if head.returncode != 0 or head.stdout.strip() != provenance["main_commit"]:
        raise ValueError(f"{code_dir}: the filter checkout is not at main's commit {provenance['main_commit'][:12]}")
    st = subprocess.run(["git", "-C", str(code_dir), "status", "--porcelain=v1", "-z", "--untracked-files=all",
                         "--ignored", "--", *FILTER_TREES], capture_output=True)
    dirty = [e for e in st.stdout.decode("utf-8", "surrogateescape").split("\0")
             if e and not (e[:2] == "!!" and "__pycache__" in Path(e[3:]).parts)]   # as mtcoh.filter_guard
    if st.returncode != 0 or dirty:
        raise ValueError(f"{code_dir}: the filter checkout is not clean under {FILTER_TREES} (no change, untracked or "
                         f"ignored file outside __pycache__; e.g. {dirty[:2]})")
    py = Path(python).absolute()
    py = py.parent.resolve() / py.name   # the venv's own bin dir (its python may link to a base interpreter)
    try:
        py.relative_to(code_dir)
    except ValueError:
        raise ValueError(f"{python}: the filter's interpreter must be the checkout's own (under {code_dir})") from None
    got = _import_origins(py, code_dir)
    origins = got["origins"]
    outside = sorted({*(m for m in FILTER_IMPORTS if m not in origins),
                      *(m for m, o in origins.items()
                        if not _under(o, code_dir / FILTER_PACKAGES.get(m.split(".")[0], "\0")))})
    if outside or not _under(got["repo"], code_dir, exact=True):
        raise ValueError(f"{python} imports {outside or 'mecha_filter'} from outside the filter checkout {code_dir} "
                         "(a venv's place does not decide what it imports; audit F1a)")
    return py


def _under(path: str | None, root: Path, exact: bool = False) -> bool:
    if not path:
        return False
    p = Path(path).resolve()
    return p == root if exact else p.is_relative_to(root)


def _import_origins(python: Path, code_dir: Path) -> dict:
    """Where `python -I` (run from code_dir) loads every module of FILTER_PACKAGES from after importing
    FILTER_IMPORTS, and mecha_filter's _REPO."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as pyc:
        r = subprocess.run([*_no_cache(python, Path(pyc)), "-c", _ORIGINS, json.dumps(sorted(FILTER_PACKAGES)),
                            *FILTER_IMPORTS], cwd=str(code_dir), capture_output=True, text=True)
    if r.returncode != 0:
        raise ValueError(f"{python} cannot import the filter: {r.stderr.strip()[-300:]}")
    return json.loads(r.stdout)


def _no_cache(python: Path | str, pycache_dir: Path) -> list[str]:
    """`python -I -B -X pycache_prefix=<empty dir>`: bytecode is neither read from nor written to the checkout's
    __pycache__ (git-ignored, so the clean check cannot see a forged .pyc there; audit F1c)."""
    d = Path(pycache_dir)
    if not d.is_dir() or any(d.iterdir()):
        raise ValueError(f"{d}: the pycache prefix must be an existing empty directory")
    return [str(python), "-I", "-B", "-X", f"pycache_prefix={d.resolve()}"]


def filter_command(cfg: dict, round_dir: Path, python: Path | str, pycache_dir: Path, workers: int = 4,
                   stamp: Path | None = None) -> list[str]:
    """The filter's argv for one round, run by `python` (check_filter_checkout's interpreter, cwd its checkout). Arm
    mode: mtcoh.mecha_filter on the pinned build. B mode: mtcoh.mecha_filter_b with the window's btune split, window
    and stamp; neither mode has a voice-bound option (B recomputes it per t on g0_train). pycache_dir: a fresh empty
    directory outside the checkout, so no in-tree bytecode is read (audit F1c). stamp (B mode, required): the filter
    checkout's own committed copy of the btune stamp, since mecha_filter_b reads the stamp from its own repository
    (mrun.checkout_stamp checks it byte-equal to the stamp check_stamp verified)."""
    if cfg["mode"] == "B" and stamp is None:
        raise ValueError("B mode: the filter takes the filter checkout's own copy of the btune stamp")
    return [*_no_cache(python, pycache_dir), *_filter_args(cfg, Path(round_dir), workers, stamp)]


def _filter_args(cfg: dict, rd: Path, workers: int, stamp: Path | None = None) -> list[str]:
    argv = ["-m", FILTER_MODULES[cfg["mode"]], "filter", "--round-dir", str(rd), "--build-dir", str(cfg["build"])]
    if cfg["mode"] == "B":
        argv += ["--btune-split", str(cfg["btune_split"]), "--window", str(int(cfg["window"])),
                 "--btune-stamp", str(stamp if stamp is not None else cfg["btune_stamp"])]
    return argv + ["--workers", str(int(workers)), "--out", str(rd / "survivors.json")]


def filter_inputs(cfg: dict, round_dir: Path, pool_manifest_sha256: str) -> dict:
    """inputs.json for one round, every value computed from the files (the filter recomputes and compares each).
    Both modes: the pool's frozen-manifest sha256 (from `mtcoh.mecha_filter pool-sha`), c0_nll, val_c0_nll, the
    build manifest and its c1750/train.jsonl. B mode adds window t's g0_train / g0_val (as the stamped split names
    them), the splits.json and stamp sha256s and the window."""
    from . import btune
    rd, build = Path(round_dir), Path(cfg["build"])
    if not (isinstance(pool_manifest_sha256, str) and len(pool_manifest_sha256) == 64):
        raise ValueError("pool_manifest_sha256 must be the pool's frozen-manifest sha256")
    out = {"pool_manifest_sha256": pool_manifest_sha256, "c0_nll_sha256": _sha(rd / "c0_nll.jsonl"),
           "val_c0_nll_sha256": _sha(rd / "val_c0_nll.jsonl"), "build_manifest_sha256": _sha(build / "manifest.json"),
           "c_train_sha256": btune.manifest_file_sha(build, "c1750/train.jsonl")}
    if cfg["mode"] == "B":
        split = Path(cfg["btune_split"])
        row = json.loads((split / "splits.json").read_text())["transitions"][int(cfg["window"])]
        for name in ("g0_train", "g0_val"):
            got = _sha(split / f"t{int(cfg['window'])}" / f"{name}.jsonl")
            if got != row[f"{name}_sha256"]:
                raise ValueError(f"window {cfg['window']}'s {name}.jsonl is not the one splits.json names")
            out[f"{name}_sha256"] = got
        out.update(btune_splits_sha256=_sha(split / "splits.json"), btune_stamp_sha256=_sha(Path(cfg["btune_stamp"])),
                   window=int(cfg["window"]))
        if out["g0_val_sha256"] != _sha(Path(cfg["val_jsonl"])):
            raise ValueError("B mode: val_jsonl is not window t's g0_val")
    return out


FILTER_ORDER = ("floor", "copy", "c0_nll", "voices")  # 12.2 step 2; each rejected sample carries its first failed check
B_KEYS = ("window", "t", "end_of_t", "splits_sha256", "stamp_sha256", "g0_train_sha256", "g0_val_sha256")


def filter_entry(mode: str, code_dir: Path) -> dict:
    """The round record's filter_entry / filter_entry_sha256: the module this mode runs (filter_command) and the sha256
    of its file in the filter checkout, read at run time (after check_filter_checkout, before the filter runs)."""
    if mode not in ENTRY_FILES:
        raise ValueError(f"mode must be one of {tuple(ENTRY_FILES)}")
    return {"filter_entry": FILTER_MODULES[mode], "filter_entry_sha256": _sha(Path(code_dir) / ENTRY_FILES[mode])}


def check_filter_entry(round_record: dict, mode: str, provenance: dict) -> None:
    """A round counts only if its record names the entry this mode runs (arm: mtcoh.mecha_filter_arm, the guarded
    entry; B: mtcoh.mecha_filter_b) with exactly the sha256 the twin pins for that file (audit G1)."""
    rr = round_record if isinstance(round_record, dict) else {}
    for k in ("filter_entry", "filter_entry_sha256"):
        if k not in rr:
            raise ValueError(f"the round record lacks {k!r} (audit G1)")
    if rr["filter_entry"] != FILTER_MODULES[mode]:
        raise ValueError(f"the round ran {rr['filter_entry']!r}, not {FILTER_MODULES[mode]!r} ({mode} mode's entry)")
    if rr["filter_entry_sha256"] != provenance["filter_sha256"][ENTRY_FILES[mode]]:
        raise ValueError(f"the round's filter_entry_sha256 is not the twin's pin for {ENTRY_FILES[mode]}")


def check_survivors(survivors_path: Path, inputs: dict, pool_ids: list[str], mode: str, provenance: dict,
                    round_record: dict) -> dict:
    """The eval lane's survivors.json (interface agreed 2026-12-03; B mode 2026-12-04) must name exactly this round's
    inputs (including pool_manifest_sha256, mteval.freezing.hash_manifest of the pool), carry its thresholds and the
    sha256s of the selection record and voice bound it applied, and partition the pool: survivors (in pool order) plus
    rejected_ids per reason (FILTER_ORDER), with counts that match. It must come from this mode's filter with the
    sha256 filter_on_main found on main (provenance): arm mode mtcoh.mecha_filter; B mode mtcoh.mecha_filter_b with
    mode "B", the pinned base filter and selection sha256s, an int voice bound and a btune block naming this round's
    window, split, stamp, g0_train and g0_val (the voice bound computed on g0_train). The round record must name the
    entry that ran, with its pinned sha256 (check_filter_entry)."""
    if mode not in FILTER_FILES:
        raise ValueError(f"mode must be one of {tuple(FILTER_FILES)}")
    check_filter_entry(round_record, mode, provenance)
    s = json.loads(Path(survivors_path).read_text())
    for k in ("filter", "filter_sha256", "eval_commit", "inputs", "val_p90", "thresholds", "selection_record_sha256",
              "survivors", "rejected", "rejected_ids", "n_pool"):
        if k not in s:
            raise ValueError(f"{survivors_path}: lacks {k!r}")
    if mode not in FILTER_FILES:
        raise ValueError(f"mode must be one of {tuple(FILTER_FILES)}")
    pinned = provenance["filter_sha256"]
    if s["filter"] != RECORD_FILTER[mode] or s["filter_sha256"] != pinned[FILTER_FILES[mode]]:
        raise ValueError(f"{survivors_path}: not from main's {RECORD_FILTER[mode]} (the {mode} mode's pinned filter)")
    if s["eval_commit"] != provenance["main_commit"]:   # the code that ran is main's at the pinned commit (audit F1)
        raise ValueError(f"{survivors_path}: eval_commit is not main's commit {provenance['main_commit'][:12]}")
    data = provenance["data_sha256"]
    if s["selection_record_sha256"] != data["selection_record_sha256"] or (
            mode == "arm" and s.get("selection_numbers_sha256") != data["selection_numbers_sha256"]):
        raise ValueError(f"{survivors_path}: its selection record / numbers are not main's at that commit")
    if s["inputs"] != inputs or "pool_manifest_sha256" not in inputs:
        raise ValueError(f"{survivors_path}: filtered other inputs than this round's")
    if mode == "B":
        bt = s.get("btune") or {}
        if s.get("mode") != "B" or s.get("base_filter_sha256") != pinned[FILTER_FILES["arm"]] \
                or s.get("selection_sha256") != pinned[SELECTION_FILE]:
            raise ValueError(f"{survivors_path}: not a B-mode record of the pinned base filter and selection code")
        vb = (s.get("thresholds") or {}).get("voice_bound")
        if not (isinstance(vb, list) and len(vb) == 2 and all(type(x) is int for x in vb) and vb[0] <= vb[1]):
            raise ValueError(f"{survivors_path}: B mode needs thresholds.voice_bound = [lo, hi] (ints)")
        from .btune import TRANSITIONS, WINDOWS
        w = inputs.get("window")
        lo_hi = WINDOWS[TRANSITIONS[w][0]] if type(w) is int and 0 <= w < len(TRANSITIONS) else None
        if lo_hi is None or any(k not in bt for k in B_KEYS) or not (
                bt["window"] == w and bt["t"] == f"{lo_hi[0]}-{lo_hi[1]}" and bt["end_of_t"] == lo_hi[1]
                and bt["splits_sha256"] == inputs.get("btune_splits_sha256")
                and bt["stamp_sha256"] == inputs.get("btune_stamp_sha256")
                and bt["g0_train_sha256"] == inputs.get("g0_train_sha256")
                and bt["g0_val_sha256"] == inputs.get("g0_val_sha256")
                and s.get("voice_bound_sha256") == inputs.get("g0_train_sha256")):
            raise ValueError(f"{survivors_path}: its btune block is not this round's window, split, stamp and slices")
    elif "mode" in s or "btune" in s:
        raise ValueError(f"{survivors_path}: a B-mode record cannot stand in for the arm filter's")
    pos = {sid: i for i, sid in enumerate(pool_ids)}
    if any(x not in pos for x in s["survivors"]) or [pos[x] for x in s["survivors"]] != sorted(pos[x] for x in s["survivors"]):
        raise ValueError(f"{survivors_path}: survivors are not pool ids in pool order")
    if set(s["rejected_ids"]) - set(FILTER_ORDER) or set(s["rejected"]) - set(FILTER_ORDER):
        raise ValueError(f"{survivors_path}: rejection reasons must be among {FILTER_ORDER}")
    rejected = [x for r in FILTER_ORDER for x in s["rejected_ids"].get(r, [])]
    if sorted(rejected + s["survivors"]) != sorted(pool_ids) or len(set(rejected)) != len(rejected):
        raise ValueError(f"{survivors_path}: survivors and rejected_ids do not partition the pool")
    if any(len(s["rejected_ids"].get(r, [])) != s["rejected"].get(r, 0) for r in FILTER_ORDER):
        raise ValueError(f"{survivors_path}: rejected counts do not match rejected_ids")
    if s["n_pool"] != len(pool_ids):
        raise ValueError(f"{survivors_path}: n_pool")
    return s


def plan(cfg: dict, twin: dict | None = None) -> list[dict]:
    """Every step of every seed and round, with its output path, whether it is done, and each pool's seed range."""
    f2, out = cfg["f2"], Path(cfg["out_root"]) / cfg["name"]
    a = slot_a(cfg, twin)
    steps = []
    for label, seed in lineages(cfg, twin):
        sd = out / label
        steps.append({"seed": seed, "round": None, "step": "val_c0_nll", "out": str(sd / "val_c0_nll.jsonl")})
        for k in range(f2["rounds"]):
            rd = sd / f"r{k}"
            for name, path in (("pool", rd / "pool" / "samples" / "index.jsonl"), ("c0_nll", rd / "c0_nll.jsonl"),
                               ("h_nll", rd / "h_nll.jsonl"), ("filter", rd / "survivors.json"),
                               ("rank", rd / "kept.json"), ("commit", rd / "commit.json"),
                               ("train_g", sd / f"r{k + 1}" / "G" / "ckpt" / "best.pt"),
                               ("train_h", sd / f"r{k + 1}" / "H" / "ckpt" / "best.pt")):
                st = {"seed": seed, "round": k, "step": name, "out": str(path)}
                if name == "filter" and "build" in cfg:
                    st["argv"] = ["<filter checkout python>", "-I", "-B", "-X", "pycache_prefix=<fresh empty dir>",
                                  *_filter_args(cfg, rd, 4)]   # plan prints the command; it never runs it
                if name == "pool":
                    first = pool_seed(f2["pool_seed_base"], seed_f(cfg, seed), a, k, 0)
                    st["seeds"] = [first, pool_seed(f2["pool_seed_base"], seed_f(cfg, seed), a, k, f2["pool_n"] - 1)]
                steps.append(st)
    for s in steps:
        s["done"] = Path(s["out"]).exists()
    return steps


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--config", required=True)
    p.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    a = ap.parse_args(argv)
    cfg = json.loads(Path(a.config).read_text())
    from .protocol import effective
    from .btune import check_repo
    check_repo(Path(a.repo))
    twin = effective(Path(a.repo))
    validate(cfg, twin)
    print(json.dumps(check_inputs(cfg, twin, Path(a.repo))))
    print(json.dumps(filter_on_main(Path(a.repo), twin)))
    for s in plan(cfg, twin):
        print(f"plan s{s['seed']} r{s['round']} {s['step']}: {'done' if s['done'] else 'todo'} -> {s['out']}")


if __name__ == "__main__":
    main()
