"""GPT trainer (nanoGPT-style, written for this project). Resumes by default.

    mt-train --config configs/ladder-100m.json --run runs/2026-11-22-ladder-100m --data runs/data/v1-main1909

- Config: --config FILE.json sets any TrainConfig field; command-line flags override it.
- Data: named streams from mt-prepare (abc, music_prose, general, ...) mixed per row by --mix
  ("abc=0.3,music_prose=0.2,general=0.5", or "natural" = proportional to size; absent streams are dropped and the rest
  renormalized, with a warning). Transposed score variants rotate by epoch (data.Mixture).
- Length: --epochs N sets max_steps so the --epochs-stream (default abc) is seen N times at its mix weight;
  otherwise --max-steps. --warmup-frac (if > 0) overrides --warmup-steps.
- Attention: --attn-mask causal (SDPA flash) or doc (FlexAttention, attention kept inside each packed document).
- Eval: val loss and bits per byte per stream; best.pt follows --select-metric (auto = abc stream if present), the
  pre-registered "lowest val loss" checkpoint for evaluation runs (pass --checkpoint best to mt-sample).
- Baseline checkpoints: ckpt/frac_0.10.pt and frac_0.30.pt at 10% and 30% of max_steps (--keep-fracs), for the
  eval lane's ckpt10/ckpt30 baselines.
- Pre-registration freeze: data built from a `data/build/` corpus trains only once docs/prereg.json and
  docs/PREREGISTRATION.md are committed (director's freeze: copied from eval/ and committed on main), either in the
  worktree holding the build (tracked, unchanged against HEAD) or, when that worktree has neither file, on main.
  The data must also be the build prereg.json pins (data_build.manifest_sha256): every input verified against that
  manifest, or an equivalence record proving each input byte-identical to the pinned manifest's file (re-checked).

- Resume: if <run>/ckpt/latest.pt exists, training continues from it (pass --fresh to refuse and stop instead).
  Architecture, data, optimizer and seed are locked to the checkpoint; schedule length, logging and time limits may
  be changed on resume (RESUME_OVERRIDABLE).
- Checkpoints: written atomically (tmp file, fsync, rename) every --ckpt-interval-min minutes (default 10), at every
  eval that improves val loss (best.pt), on SIGTERM/SIGINT, at --max-minutes, and at the end.
- Batches are a pure function of (seed, step, micro-step), so a resumed run sees the same data as an uninterrupted one.
- Optimizers: adamw (baseline) or muon (torch.optim.Muon on 2-D hidden matrices, Keller Jordan's "original" LR
  adjustment; AdamW on embeddings and norm gains).
- Schedule: linear warmup, constant, linear decay over the last --decay-frac of --max-steps (WSD).
- Token budgets (v2): --budget-tpp T (e.g. 20 tokens per parameter) sets a reference budget R = T x params x
  (budget_ref_abc_weight / the run's abc mix weight; --budget-abc-streams abc,sel sums arm E's selection stream in)
  tokens, so a score-only control (--mix abc=1) sees the same score
  tokens as the main mix at weight 0.3. max_steps = round(budget_mult x R / tokens_per_step); warmup = round(
  warmup_ref_frac x R / tokens_per_step) steps whatever the multiple. Params = all parameters (tied embedding once).
- Branched cooldowns (v2 budget choice): --branch-mults 0.5,1,2 makes a *stable* run: no decay, it stops at the
  largest multiple's cooldown start and saves ckpt/step_N.pt at every multiple's cooldown start N = int(max_steps_k x
  (1 - decay_frac)); config.json lists them under "branches". A branch run (--budget-mult k, no --branch-mults,
  --init-from <stable>/ckpt/step_N.pt) starts from that checkpoint (model, optimizer, RNG, step, tokens; best_val
  reset) and runs the 20% cooldown to max_steps_k. Its lr schedule and batches are exactly those of a straight run
  with --budget-mult k (tested bit-for-bit on CPU). The init checkpoint must match the branch's architecture, data,
  optimizer, seed and budget recipe (INIT_LOCKED), and its step must equal the branch's cooldown start.
- Run layout: config.json, sessions.jsonl, train.log, metrics.jsonl, ckpt/{latest,best,step_N}.pt.
"""

from __future__ import annotations

from . import gpu  # noqa: F401  (sets PYTORCH_ALLOC_CONF before torch initializes CUDA)

import argparse
import json
import logging
import math
import os
import signal
import sys
import time
from collections.abc import Callable
from contextlib import nullcontext
from dataclasses import asdict, dataclass, fields
from pathlib import Path

import torch

from .corpus import CUTOFFS, file_sha256
from .data import Mixture, bytes_per_token, load_meta, parse_mix, train_rng, val_rng
from .model import GPT, build_model, doc_block_mask

L40S_BF16_DENSE_TFLOPS = 362.0


@dataclass
class TrainConfig:
    run: str = ""
    data: str = ""
    preset: str = "100m"
    n_layer: int | None = None
    n_head: int | None = None
    n_embd: int | None = None
    block_size: int = 2048
    dropout: float = 0.1
    micro_batch: int = 8
    grad_accum: int = 16
    max_steps: int = 10000
    epochs: float = 0.0
    epochs_stream: str = "abc"
    mix: str = "natural"
    attn_mask: str = "causal"
    select_metric: str = "auto"
    optimizer: str = "adamw"
    lr: float = 6e-4
    weight_decay: float = 0.1
    beta1: float = 0.9
    beta2: float = 0.95
    muon_lr: float = 0.02
    muon_momentum: float = 0.95
    muon_weight_decay: float = 0.0
    grad_clip: float = 1.0
    warmup_steps: int = 200
    warmup_frac: float = 0.0
    decay_frac: float = 0.2
    min_lr_frac: float = 0.0
    eval_interval: int = 250
    eval_iters: int = 20
    log_interval: int = 10
    ckpt_interval_min: float = 10.0
    keep_every: int = 0
    keep_fracs: str = "0.1,0.3"
    max_minutes: float = 0.0
    seed: int = 1337
    device: str = "cuda"
    compile: bool = True
    mem_budget_gib: float = 20.0
    gpu_policy: bool = True  # at each interval checkpoint, exit (code 75) if the lane is over the GPU rule's total
    budget_tpp: float = 0.0  # > 0: token budget mode (module docstring); 0 = max_steps / epochs as before
    budget_mult: float = 1.0
    budget_ref_abc_weight: float = 0.3
    warmup_ref_frac: float = 0.02
    budget_abc_streams: str = "abc"  # streams whose summed mix weight is "the abc weight" (arm E: "abc,sel")
    branch_mults: str = ""  # stable run: comma-separated budget multiples to branch cooldowns from
    init_from: str = ""  # branch run: the stable run's ckpt/step_N.pt
    init_weights: str = ""  # v3 mechanism fine-tune (12.2 step 4): this checkpoint's weights, fresh optimizer and schedule
    prereg_dir: str = "docs"  # frozen protocol the freeze gate requires: "docs" (phase one) or "docs/v2"
    starts: str = "work"  # window starts: "work" (v2, uniform over tokens) or "note" (v3 2.3, note-weighted)
    note_q: float = 0.5  # note-weighted: share of windows starting at a work (prereg 2.3 q; 3.2 step 4 redesign 0.75)
    rulings: str = ""  # protocol rulings the run is read under (v2: "R1 docs/v2/RULINGS.md @ main <sha>"); recorded only


RESUME_OVERRIDABLE = {
    "max_steps", "eval_interval", "eval_iters", "log_interval", "ckpt_interval_min", "keep_every", "max_minutes",
    "gpu_policy", "device", "compile", "mem_budget_gib", "decay_frac", "min_lr_frac",
}

# A branch's init checkpoint must agree with the branch on these (everything that shapes the stable phase).
INIT_LOCKED = (
    "data", "preset", "n_layer", "n_head", "n_embd", "block_size", "dropout", "micro_batch", "grad_accum", "mix",
    "epochs_stream", "attn_mask", "optimizer", "lr", "weight_decay", "beta1", "beta2", "muon_lr", "muon_momentum",
    "muon_weight_decay", "grad_clip", "seed", "budget_tpp", "budget_ref_abc_weight", "budget_abc_streams",
    "warmup_ref_frac", "decay_frac",
    "min_lr_frac", "select_metric", "prereg_dir", "starts", "note_q",
)

log = logging.getLogger("mtmodel.train")


def warmup_of(cfg: TrainConfig) -> int:
    if cfg.budget_tpp > 0:
        return cfg.warmup_steps  # set from the reference budget (budget_plan), independent of the multiple
    return int(cfg.max_steps * cfg.warmup_frac) if cfg.warmup_frac > 0 else cfg.warmup_steps


def decay_start_of(max_steps: int, decay_frac: float) -> int:
    return int(max_steps * (1 - decay_frac))


def parse_mults(spec: str) -> list[float]:
    return sorted({float(x) for x in spec.split(",") if x.strip()})


def budget_plan(cfg: TrainConfig, n_params: int, tokens_per_step: int, abc_weight: float) -> dict:
    """Steps for token-budget mode: the reference budget, warmup, this run's max_steps and, for a stable run, every
    branch's cooldown start and end. Pure arithmetic (shared by train() and the launch scripts' tests)."""
    if cfg.budget_tpp <= 0:
        raise ValueError("budget_plan needs budget_tpp > 0")
    if not abc_weight > 0:
        raise SystemExit("token budgets are defined through the abc stream; the training mix has no abc")
    ref_tokens = cfg.budget_tpp * n_params * cfg.budget_ref_abc_weight / abc_weight
    ref_steps = ref_tokens / tokens_per_step
    warmup = max(1, round(cfg.warmup_ref_frac * ref_steps))

    def steps(k: float) -> int:
        return max(1, round(k * ref_steps))

    plan = {"ref_tokens": ref_tokens, "ref_steps": ref_steps, "warmup_steps": warmup, "tokens_per_step": tokens_per_step,
            "n_params": n_params, "abc_weight": abc_weight}
    mults = parse_mults(cfg.branch_mults)
    if mults:
        plan["branches"] = [{"mult": k, "max_steps": steps(k), "branch_step": decay_start_of(steps(k), cfg.decay_frac),
                             "tokens": steps(k) * tokens_per_step} for k in mults]
        plan["max_steps"] = max(b["branch_step"] for b in plan["branches"])
        if min(b["branch_step"] for b in plan["branches"]) <= warmup:
            raise SystemExit(f"a cooldown would start inside the warmup ({warmup} steps): {plan['branches']}")
    else:
        plan["max_steps"] = steps(cfg.budget_mult)
    return plan


def lr_mult(step: int, cfg: TrainConfig) -> float:
    warmup = warmup_of(cfg)
    if warmup > 0 and step < warmup:
        return (step + 1) / warmup
    if cfg.branch_mults:
        return 1.0  # stable run: cooldowns are separate branch runs
    decay_start = decay_start_of(cfg.max_steps, cfg.decay_frac)
    if cfg.decay_frac > 0 and step >= decay_start:
        frac = (step - decay_start) / max(1, cfg.max_steps - decay_start)
        return 1.0 - (1.0 - cfg.min_lr_frac) * frac
    return 1.0


def make_optimizers(model: GPT, cfg: TrainConfig) -> list[torch.optim.Optimizer]:
    hidden = [p for n, p in model.named_parameters() if p.ndim == 2 and n.startswith("blocks.")]
    embed = [model.wte.weight]  # tied with lm_head
    gains = [p for p in model.parameters() if p.ndim < 2]
    assert len(hidden) + len(embed) + len(gains) == len(list(model.parameters()))
    fused = cfg.device.startswith("cuda")
    betas = (cfg.beta1, cfg.beta2)
    if cfg.optimizer == "adamw":
        opt = torch.optim.AdamW(
            [{"params": hidden + embed, "weight_decay": cfg.weight_decay}, {"params": gains, "weight_decay": 0.0}],
            lr=cfg.lr, betas=betas, fused=fused,
        )
        for g in opt.param_groups:
            g["base_lr"] = cfg.lr
        return [opt]
    if cfg.optimizer == "muon":
        muon = torch.optim.Muon(hidden, lr=cfg.muon_lr, momentum=cfg.muon_momentum,
                                weight_decay=cfg.muon_weight_decay, adjust_lr_fn="original")
        adam = torch.optim.AdamW(
            [{"params": embed, "weight_decay": cfg.weight_decay}, {"params": gains, "weight_decay": 0.0}],
            lr=cfg.lr, betas=betas, fused=fused,
        )
        for g in muon.param_groups:
            g["base_lr"] = cfg.muon_lr
        for g in adam.param_groups:
            g["base_lr"] = cfg.lr
        return [muon, adam]
    raise ValueError(f"unknown optimizer {cfg.optimizer!r}")


def atomic_save(obj, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "wb") as f:
        torch.save(obj, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def setup_logging(run_dir: Path) -> None:
    log.setLevel(logging.INFO)
    log.handlers.clear()
    fmt = logging.Formatter("%(asctime)s %(message)s", "%Y-%m-%d %H:%M:%S")
    for h in (logging.StreamHandler(sys.stdout), logging.FileHandler(run_dir / "train.log")):
        h.setFormatter(fmt)
        log.addHandler(h)


def resolve_config(overrides: dict, latest: Path, fresh: bool) -> tuple[TrainConfig, dict | None]:
    """(config, checkpoint to continue from). A branch's first session returns its init checkpoint, marked
    ck["_init"] = True; later sessions resume from the branch's own latest.pt."""
    if float(overrides.get("budget_tpp") or 0) > 0:
        clash = sorted(k for k in ("max_steps", "warmup_steps", "warmup_frac", "epochs") if k in overrides)
        if clash:
            raise SystemExit(f"token-budget mode (--budget-tpp) sets the run length and warmup; drop {clash}")
    if not latest.exists() and overrides.get("init_from"):
        cfg = TrainConfig(**overrides)
        if cfg.branch_mults:
            raise SystemExit("--init-from starts a branch run; drop --branch-mults")
        if cfg.budget_tpp <= 0:
            raise SystemExit("--init-from needs token-budget mode (--budget-tpp)")
        ck = torch.load(cfg.init_from, map_location="cpu", weights_only=False)
        saved = ck["config"]
        bad = {k: (saved.get(k), getattr(cfg, k)) for k in INIT_LOCKED if saved.get(k) != getattr(cfg, k)}
        if bad:
            raise SystemExit(f"--init-from {cfg.init_from} differs from this branch (checkpoint value, branch): {bad}")
        if not saved.get("branch_mults"):
            raise SystemExit(f"--init-from {cfg.init_from} is not from a stable run (no branch_mults)")
        ck["_init"] = True
        return cfg, ck
    if latest.exists():
        if fresh:
            raise SystemExit(f"{latest} exists and --fresh was given; pick a new --run or drop --fresh")
        ck = torch.load(latest, map_location="cpu", weights_only=False)
        saved = ck["config"]
        bad = {k: (saved.get(k), v) for k, v in overrides.items()
               if k not in RESUME_OVERRIDABLE and k != "run" and saved.get(k) != v}
        if bad:
            raise SystemExit(f"cannot change on resume (checkpoint value, requested): {bad}")
        return TrainConfig(**{**saved, **overrides}), ck
    return TrainConfig(**overrides), None


FREEZE_FILES = ("docs/prereg.json", "docs/PREREGISTRATION.md")  # phase one (prereg_dir "docs")


def freeze_files(prereg_dir: str = "docs") -> tuple[str, str]:
    d = prereg_dir.strip("/")
    return (f"{d}/prereg.json", f"{d}/PREREGISTRATION.md")


def check_v3_data(meta: dict, meta_path: Path, preregs: list, device: str) -> dict | None:
    """docs/v3 data comes from a pinned data build (audit of ec9dbf2, note 8), or it is a stamped btune window's data
    (meta["btune"], v3 stage 1 design B; or a round's data built on it), which is re-proved here on every run, on
    any device (director's ruling 2026-12-04): prepare.check_btune_inputs on the meta's own inputs (the begin record,
    the stamp, verify_split, exact paths and sha256s, every record byte-identical to the pinned build's c_train), the
    inputs equal to the proven files' sha256s, and the tokenizer the v3 twin pins for stage 1. Returns how B data met
    the pin (None for build data). The one relaxation left: toy data with neither a build input nor a btune block is
    allowed on cpu only (tests), so no GPU run can use it."""
    bt = meta.get("btune")
    if bt:
        from .prepare import check_btune_inputs
        from .protocol import effective, stage1_tokenizer
        args = bt.get("args") or {}
        need = ("split", "stamp", "window", "build", "btune_config", "repo")
        if any(k not in args for k in need):
            raise SystemExit(f"{meta_path}: its btune block does not name {need}; rebuild it with mt-prepare")
        ins = meta.get("inputs") or {}
        train = [i["path"] for i in ins.get("train") or []]
        val = [i["path"] for i in ins.get("val") or []]
        got = check_btune_inputs(train, val, args["split"], args["stamp"], int(args["window"]), args["build"],
                                 args["btune_config"], args["repo"])
        if sorted(i["sha256"] for i in ins.get("train") or []) != [got["g0_train_sha256"]] or \
                sorted(i["sha256"] for i in ins.get("val") or []) != [got["g0_val_sha256"]]:
            raise SystemExit(f"{meta_path}: its inputs are not the proven window files")
        if meta["tokenizer"]["sha256"] != stage1_tokenizer(effective(Path(args["repo"]))):
            raise SystemExit(f"{meta_path}: not the tokenizer the v3 twin pins for stage 1")
        # the token files the trainer reads are the ones prepare wrote from the proven records (audit T-a); a round's
        # data symlinks them, and its sel stream is hashed by mround.check_mecha_data
        sums = bt.get("stream_files_sha256")
        if not sums:
            raise SystemExit(f"{meta_path}: its btune block names no stream file sha256s; rebuild it with mt-prepare")
        from .data import starts_path
        listed = {f for name, info in meta["streams"].items() if name != "sel" for split in ("train", "val")
                  for f in (info.get(split) or {}).get("files", [])}   # a round's sel stream: check_mecha_data
        named = {f for f in sums if not f.endswith(".starts.npy")}
        if listed != named:
            raise SystemExit(f"{meta_path}: its streams are not the files mt-prepare hashed ({sorted(listed ^ named)})")
        missing = [starts_path(f).name for f in listed if (Path(meta_path).parent / starts_path(f).name).exists()
                   and starts_path(f).name not in sums]
        if missing:
            raise SystemExit(f"{meta_path}: start indexes not hashed by mt-prepare: {missing}")
        bad = [f for f, h in sums.items() if file_sha256(Path(meta_path).parent / f) != h]
        if bad:
            raise SystemExit(f"{meta_path}: stream files changed since mt-prepare wrote them: {bad}")
        return {"btune": {k: got[k] for k in ("window", "t", "split_sha256", "stamp_sha256", "build_manifest_sha256",
                                              "records_proven")}}
    if not preregs and not str(device).startswith("cpu"):
        raise SystemExit(f"{meta_path}: no input from a data/build corpus, so no docs/v3 pin applies; "
                         "refusing a docs/v3 run on unpinned data")
    return None


def check_prereg_frozen(meta: dict, branch: str = "refs/heads/main", preregs: list | None = None,
                        prereg_dir: str = "docs") -> str | None:
    """Refuse to train on a real corpus build before the evaluation protocol is frozen. Returns the repo(s) checked.

    The director freezes by copying eval/PREREGISTRATION.md and eval/prereg.json to docs/ and committing on `main`.
    A data build usually lives in the data lane's worktree, whose branch does not carry that commit, so for each repo
    holding a data/build input the gate accepts either:
    - the worktree itself: both FREEZE_FILES exist, are tracked and are unchanged against HEAD; or
    - `branch` (main) of the same repository, when the worktree has neither file: both are committed there.
    A worktree with the files present but untracked or edited is refused (never silently overridden by main).
    `preregs`, when given, receives (where, parsed docs/prereg.json) for each repo checked (check_data_pinned).
    `prereg_dir` (TrainConfig.prereg_dir) picks the protocol: "docs" for phase one, "docs/v2" for v2, so a v2 run
    never trains under phase one's freeze. The prereg passed on is the effective protocol: prereg.json overlaid with
    the amendments.json next to it, read from the same place (eval's mtselect.protocol.effective; pins such as v2's
    data_builds arrive by amendment, Amendment 6). In a worktree that has amendments.json it must be tracked and
    unchanged against HEAD too."""
    FREEZE_FILES = freeze_files(prereg_dir)  # noqa: N806 (shadows the phase-one constant inside this function)
    amend = f"{prereg_dir.strip('/')}/amendments.json"
    import subprocess

    from .arme import protocol_overlay

    roots = set()
    for split in ("train", "val"):
        for inp in meta["inputs"].get(split, []):
            path = str(Path(inp["path"]).resolve())
            if "/data/build/" in path:
                roots.add(path.split("/data/build/")[0])
    checked = []
    for root in sorted(roots):
        def git(*args: str) -> subprocess.CompletedProcess:
            return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, timeout=30)

        label = branch.removeprefix("refs/heads/")   # git reads refs/heads/main (never a tag); messages say main
        present = [f for f in FREEZE_FILES if (Path(root) / f).exists()]
        if not present:
            if all(git("cat-file", "-e", f"{branch}:{f}").returncode == 0 for f in FREEZE_FILES):
                sha = git("rev-parse", "--short=12", branch).stdout.strip()
                checked.append(f"{root} ({label} {sha})")
                if preregs is not None:
                    pre, where = json.loads(git("show", f"{branch}:{FREEZE_FILES[0]}").stdout), FREEZE_FILES[0]
                    if git("cat-file", "-e", f"{branch}:{amend}").returncode == 0:
                        pre = protocol_overlay(pre, json.loads(git("show", f"{branch}:{amend}").stdout))
                        where += f" + {Path(amend).name}"
                    preregs.append((f"{label}:{where} ({sha})", pre))
                continue
            raise SystemExit(f"pre-registration not frozen: {', '.join(FREEZE_FILES)} are not committed on {label} "
                             f"(repo of {root}); no training on data/build corpora until the director freezes the "
                             f"protocol")
        for f in FREEZE_FILES:
            if not (Path(root) / f).exists() or git("ls-files", "--error-unmatch", f).returncode != 0:
                raise SystemExit(f"pre-registration not frozen: {root}/{f} is not committed; no training on "
                                 f"data/build corpora until the director freezes the protocol")
        if git("diff", "--quiet", "HEAD", "--", *FREEZE_FILES).returncode != 0:
            raise SystemExit(f"pre-registration files in {root}/docs differ from HEAD; refusing to train")
        checked.append(root)
        if preregs is not None:
            pre, where = json.loads((Path(root) / FREEZE_FILES[0]).read_text()), f"{root}/{FREEZE_FILES[0]}"
            if (Path(root) / amend).exists():
                if git("ls-files", "--error-unmatch", amend).returncode != 0 or \
                        git("diff", "--quiet", "HEAD", "--", amend).returncode != 0:
                    raise SystemExit(f"{root}/{amend} is not committed unchanged; refusing to train")
                pre = protocol_overlay(pre, json.loads((Path(root) / amend).read_text()))
                where += f" + {Path(amend).name}"
            preregs.append((where, pre))
    return ",".join(checked) or None


def _meta_inputs(meta: dict) -> list[dict]:
    """Every corpus input a prepared data dir was built from: stream inputs plus the tokenizer's own inputs."""
    ins = [i for split in ("train", "val") for i in meta["inputs"].get(split, [])]
    return ins + list(((meta.get("tokenizer") or {}).get("meta") or {}).get("inputs") or [])


def check_data_pinned(meta: dict, data_dir: str | Path, preregs: list) -> dict | None:
    """Refuse data that is not the build the frozen pre-registration pins (prereg.json data_build.manifest_sha256).

    Accepted when every input (streams and tokenizer) was verified against the pinned manifest at build time, or when
    an equivalence record in the data dir (manifest_*_equivalence.json, written when a later build left these files
    byte-identical) names the pinned manifest: the manifest file must re-hash to the pinned sha256, and every input's
    sha256 (and size) recorded in meta.json must equal that manifest's entry for the same key. The record's own
    "identical" flags are not trusted; everything is re-derived. Returns how the pin was met (for config.json)."""
    if not preregs:
        return None  # no data/build inputs (toy data): check_prereg_frozen applied no gate either
    pinsets = {}
    for where, pre in preregs:
        pins = prereg_pins(pre)
        if not pins:
            raise SystemExit(f"frozen pre-registration {where} has no data_build.manifest_sha256 (nor data_builds); "
                             f"refusing to train")
        pinsets[tuple(pins)] = where
    if len(pinsets) != 1:
        raise SystemExit(f"frozen pre-registrations pin different data builds: {pinsets}; refusing to train")
    pins, where = next(iter(pinsets.items()))
    inputs = _meta_inputs(meta)
    if not inputs:
        raise SystemExit(f"{data_dir}/meta.json lists no inputs; cannot prove it is a pinned build "
                         f"{[p[:12] for p in pins]}")
    reasons: list[str] = []
    for pin in pins:
        got = _match_pin(pin, where, inputs, data_dir, reasons)
        if got:
            return got
    built = sorted({str(i.get("manifest_sha256"))[:12] for i in inputs})
    raise SystemExit(f"data {data_dir} was built from manifest(s) {built}, but the frozen pre-registration ({where}) "
                     f"pins {[p[:12] for p in pins]}, and no equivalence record proves its inputs byte-identical"
                     + (f" ({'; '.join(reasons)})" if reasons else "") + "; refusing to train")


def prereg_pins(pre: dict | None) -> list[str]:
    """Data builds a frozen prereg.json pins: data_build.manifest_sha256 (phase one) and, for protocols that pin more
    than one build (v2: the v1.4.2 ladder and ablation, then the v2 build by amendment), every
    data_builds[*].manifest_sha256. Order kept, duplicates dropped."""
    pre = pre or {}
    pins = [((pre.get("data_build") or {}).get("manifest_sha256"))] + [
        (d or {}).get("manifest_sha256") for d in (pre.get("data_builds") or [])]
    return list(dict.fromkeys(p for p in pins if p))


def _match_pin(pin: str, where: str, inputs: list[dict], data_dir: str | Path, reasons: list[str]) -> dict | None:
    if all(i.get("manifest_sha256") == pin for i in inputs):
        return {"route": "pinned", "manifest_sha256": pin, "prereg": where, "inputs": len(inputs)}
    for rec_path in sorted(Path(data_dir).resolve().glob("manifest_*_equivalence.json")):
        rec = json.loads(rec_path.read_text())
        prefixes = [k[: -len("manifest_sha256")] for k, v in rec.items() if k.endswith("manifest_sha256") and v == pin]
        if not prefixes:
            continue
        man_path = rec.get(prefixes[0] + "manifest")
        if not man_path or not Path(man_path).is_file():
            reasons.append(f"{rec_path.name}: pinned manifest file {man_path!r} not found")
            continue
        if file_sha256(man_path) != pin:
            reasons.append(f"{rec_path.name}: {man_path} no longer hashes to {pin[:12]}")
            continue
        files = json.loads(Path(man_path).read_text()).get("files", {})
        bad = []
        for i in inputs:
            entry = files.get(i.get("manifest_key") or "")
            if entry is None or entry.get("sha256") != i.get("sha256") or \
                    ("bytes" in entry and "bytes" in i and entry["bytes"] != i["bytes"]):
                bad.append(i.get("manifest_key") or i.get("path"))
        if bad:
            reasons.append(f"{rec_path.name}: not byte-identical in the pinned manifest: {bad[:5]}")
            continue
        return {"route": "equivalence", "manifest_sha256": pin, "prereg": where, "record": str(rec_path),
                "pinned_manifest": str(man_path), "inputs": len(inputs)}
    return None


def forward(model, x, y, cfg: TrainConfig, eos_id: int):
    bm = doc_block_mask(x, eos_id) if cfg.attn_mask == "doc" else None
    return model(x, y, block_mask=bm)


@torch.no_grad()
def evaluate(model, val: Mixture, cfg: TrainConfig, autocast, eos_id: int) -> dict[str, float]:
    """Mean val loss per stream over the same fixed windows every time."""
    model.eval()
    out = {}
    for j, name in enumerate(sorted(val.streams)):
        losses = []
        for i in range(cfg.eval_iters):
            x, y = val.stream_batch(name, val_rng(cfg.seed, i, j), cfg.micro_batch, cfg.block_size, cfg.device)
            with autocast:
                _, loss = forward(model, x, y, cfg, eos_id)
            losses.append(loss.float())
        out[name] = torch.stack(losses).mean().item()
    model.train()
    return out


def train(overrides: dict, fresh: bool = False, on_step: Callable[[int], bool] | None = None) -> dict:
    """Train or resume. `on_step(step) -> True` requests a graceful stop (used by tests to simulate SIGTERM)."""
    run_dir = Path(overrides["run"])
    run_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir = run_dir / "ckpt"
    latest = ckpt_dir / "latest.pt"
    cfg, ck = resolve_config(overrides, latest, fresh)
    setup_logging(run_dir)

    meta_path = Path(cfg.data) / "meta.json"
    meta = load_meta(cfg.data)
    data_sha = file_sha256(meta_path)
    if ck is not None and ck.get("data_meta_sha256") not in (None, data_sha):
        raise SystemExit(f"data changed since checkpoint: {ck['data_meta_sha256']} != {data_sha}")
    is_init = bool(ck is not None and ck.get("_init"))
    if cfg.budget_tpp > 0 and cfg.epochs > 0:
        raise SystemExit("--budget-tpp and --epochs both set the run length; give one")
    if meta.get("experiment") not in CUTOFFS:
        raise SystemExit(f"{meta_path} has experiment {meta.get('experiment')!r}; build data with mt-prepare")
    if cfg.attn_mask not in ("causal", "doc"):
        raise SystemExit(f"--attn-mask must be causal or doc, not {cfg.attn_mask!r}")
    if cfg.prereg_dir.strip("/") == "docs/v3" and meta.get("block_size") != cfg.block_size:
        # v3 (prereg 2.2): each context level trains on its own stream, prepared (chunked at context - 2) at its size
        raise SystemExit(f"{meta_path} was prepared at block_size {meta.get('block_size')}, but this v3 run's context "
                         f"is {cfg.block_size}; prepare the data with mt-prepare --block-size {cfg.block_size}")
    preregs: list = []
    prereg_repo = check_prereg_frozen(meta, preregs=preregs, prereg_dir=cfg.prereg_dir)
    data_pin = check_data_pinned(meta, cfg.data, preregs)
    if cfg.prereg_dir.strip("/") == "docs/v3":
        v3_data = check_v3_data(meta, meta_path, preregs, cfg.device)
        if v3_data:
            data_pin = v3_data
        if cfg.starts not in ("work", "note") or (cfg.starts == "note" and cfg.note_q not in (0.5, 0.75)):
            raise SystemExit(f"docs/v3: starts {cfg.starts!r} / note_q {cfg.note_q!r}; the grid uses work or note at "
                             "q 0.5 (0.75 only in the redesign round, prereg 3.2 step 4)")
        if preregs:  # data/build inputs: the tokenizer must be the one docs/v3 pins for that build (A1: stage 1)
            from .protocol import tokenizer_for
            for inp in _meta_inputs(meta):
                pinned, want = tokenizer_for(preregs[0][1], inp.get("manifest_sha256") or "")
                if pinned and want and meta["tokenizer"]["sha256"] != want:
                    raise SystemExit(f"{meta_path}: tokenizer {meta['tokenizer']['sha256'][:12]} is not the tokenizer "
                                     f"docs/v3 pins for this build ({want[:12]}); refusing to train")
    from .arme import check_arm_e
    arm_e = check_arm_e(meta, cfg.data)  # arm E data: every selection behind it is committed and re-hashes
    from .mround import check_mecha_data
    mecha_data = check_mecha_data(meta, cfg.data)  # a v3 round's data: its kept list is committed and re-hashes
    if cfg.init_weights and (cfg.init_from or cfg.branch_mults or cfg.budget_tpp > 0):
        raise SystemExit("--init-weights (a v3 fine-tune) takes max_steps, not a token budget or a branch")
    if mecha_data:   # a round's data trains only G_k's fine-tune, at the round's own mix (audits K1, K6)
        if not cfg.init_weights or file_sha256(cfg.init_weights) != mecha_data["g_k_sha256"]:
            raise SystemExit(f"{cfg.data} is round data for G_k {mecha_data['g_k_sha256'][:12]}; --init-weights must "
                             "be that checkpoint")
        if parse_mix(cfg.mix) != parse_mix(mecha_data["mix"]):
            raise SystemExit(f"--mix {cfg.mix!r} is not the round's {mecha_data['mix']!r} (abc = 1 - d, sel = d)")
    vocab, eos_id = meta["tokenizer"]["vocab_size"], meta["tokenizer"]["eos_id"]
    train_mix = Mixture(cfg.data, meta, "train", cfg.mix, cfg.block_size, cfg.starts, cfg.note_q)
    val_mix = Mixture(cfg.data, meta, "val", "natural", cfg.block_size)
    tokens_per_step = cfg.micro_batch * cfg.block_size * cfg.grad_accum
    if ck is None and cfg.epochs > 0:
        name = cfg.epochs_stream
        if name not in train_mix.weights:
            raise SystemExit(f"--epochs-stream {name!r} not in the training mix {train_mix.weights}")
        cfg.max_steps = max(1, math.ceil(cfg.epochs * train_mix.tokens(name) / (train_mix.weights[name]
                                                                                 * tokens_per_step)))
    metric = cfg.select_metric if cfg.select_metric != "auto" else ("abc" if "abc" in val_mix.streams else "mix")
    on_cuda = cfg.device.startswith("cuda")
    if on_cuda:
        frac = gpu.setup_cuda(cfg.mem_budget_gib)
        log.info(f"memory cap: {cfg.mem_budget_gib} GiB (fraction {frac:.3f})")

    torch.manual_seed(cfg.seed)
    model = build_model(cfg.preset, n_layer=cfg.n_layer, n_head=cfg.n_head, n_embd=cfg.n_embd,
                        vocab_size=vocab, block_size=cfg.block_size, dropout=cfg.dropout).to(cfg.device)
    init_w = None
    if cfg.init_weights and ck is None:   # fresh optimizer, step 0; only the weights come from the checkpoint
        ck0 = torch.load(cfg.init_weights, map_location="cpu", weights_only=False)
        want = {k: v for k, v in model.cfg.to_dict().items() if k != "dropout"}
        got = {k: v for k, v in ck0["model_config"].items() if k != "dropout"}
        if want != got:
            raise SystemExit(f"--init-weights {cfg.init_weights}: another architecture ({got} vs {want})")
        if (ck0.get("tokenizer") or {}).get("sha256") != meta["tokenizer"]["sha256"]:
            raise SystemExit(f"--init-weights {cfg.init_weights}: trained with another tokenizer than {cfg.data}")
        model.load_state_dict(ck0["model"])
        init_w = {"path": str(Path(cfg.init_weights).resolve()), "sha256": file_sha256(cfg.init_weights),
                  "step": ck0.get("step"), "data_meta_sha256": ck0.get("data_meta_sha256")}
        del ck0
    plan = None
    if cfg.budget_tpp > 0 and (ck is None or is_init):
        score_w = sum(train_mix.weights.get(n.strip(), 0.0) for n in cfg.budget_abc_streams.split(",") if n.strip())
        plan = budget_plan(cfg, model.num_params(), tokens_per_step, score_w)
        cfg.max_steps, cfg.warmup_steps = plan["max_steps"], plan["warmup_steps"]
    if is_init:
        want = decay_start_of(cfg.max_steps, cfg.decay_frac)
        if ck["step"] != want or ck["config"]["warmup_steps"] != cfg.warmup_steps:
            raise SystemExit(f"--init-from {cfg.init_from} is at step {ck['step']} (warmup {ck['config']['warmup_steps']}); "
                             f"this branch's cooldown starts at step {want} (warmup {cfg.warmup_steps})")
    keep_steps = {b["branch_step"] for b in (plan or {}).get("branches", [])} if ck is None else \
        {b["branch_step"] for b in ck.get("branches") or []} if not is_init else set()
    # what state() records, so a resumed stable run still knows its branch points
    sorted_branches = (plan or {}).get("branches") if (ck is None or is_init) else ck.get("branches")
    opts = make_optimizers(model, cfg)
    step, tokens, best_val, elapsed_prev = 0, 0, math.inf, 0.0
    if ck is not None:
        model.load_state_dict(ck["model"])
        for o, s in zip(opts, ck["optim"], strict=True):
            o.load_state_dict(s)
        step, tokens, best_val, elapsed_prev = ck["step"], ck["tokens"], ck["best_val"], ck["elapsed_s"]
        if is_init:  # a branch keeps its own best.pt and wall clock; it inherits weights, optimizer, RNG, position
            best_val, elapsed_prev = math.inf, 0.0
        torch.set_rng_state(ck["rng_cpu"])
        if on_cuda and ck.get("rng_cuda") is not None:
            torch.cuda.set_rng_state(ck["rng_cuda"])
        del ck
    for o in opts:  # re-derive base LRs from config (load_state_dict restores saved groups)
        is_muon = isinstance(o, torch.optim.Muon)
        for g in o.param_groups:
            g["base_lr"] = cfg.muon_lr if is_muon else cfg.lr

    session = {
        "event": "branch" if is_init else "resume" if step else "start", "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "step": step,
        "overrides": overrides, "git": gpu.git_info(Path(__file__).parent), "torch": torch.__version__,
        "gpu": gpu.nvidia_smi_snapshot() if on_cuda else None,
    }
    with open(run_dir / "sessions.jsonl", "a") as f:
        f.write(json.dumps(session) + "\n")
    if not (run_dir / "config.json").exists():
        (run_dir / "config.json").write_text(json.dumps({
            "config": asdict(cfg), "model": model.cfg.to_dict(), "params": model.num_params(),
            "params_non_embedding": model.num_params(non_embedding=True), "data_meta_sha256": data_sha,
            "mix_effective": train_mix.weights, "max_steps": cfg.max_steps, "warmup_steps": warmup_of(cfg),
            "tokens_total": cfg.max_steps * tokens_per_step,
            "epochs_per_stream": {n: train_mix.epochs_at(n, cfg.max_steps * tokens_per_step)
                                  for n in train_mix.weights}, "select_metric": metric,
            "prereg_checked_in": prereg_repo, "data_pin": data_pin, "arm_e": arm_e, "mecha_data": mecha_data,
            "init_weights": init_w, "budget_plan": plan,
            "branches": (plan or {}).get("branches"),
            "init_from": {"path": str(Path(cfg.init_from).resolve()), "sha256": file_sha256(cfg.init_from),
                          "step": step} if is_init else None,
            "data_meta": meta, "git": session["git"], "torch": torch.__version__,
        }, indent=2) + "\n")

    log.info(f"{session['event']} at step {step}/{cfg.max_steps}; experiment {meta['experiment']}; "
             f"params {model.num_params() / 1e6:.1f}M; "
             f"tokens/step {tokens_per_step}; optimizer {cfg.optimizer}; mix {train_mix.weights}; "
             f"attention {cfg.attn_mask}; best by {metric}")
    val_bpt = {n: bytes_per_token(meta, n) for n in val_mix.streams}
    cmodel = torch.compile(model) if cfg.compile else model
    autocast = torch.autocast("cuda", dtype=torch.bfloat16) if on_cuda else nullcontext()

    stop = {"signal": None}

    def handler(signum, _frame):
        stop["signal"] = signal.Signals(signum).name
        log.info(f"received {stop['signal']}; will checkpoint and stop after this step")

    old_handlers = {s: signal.signal(s, handler) for s in (signal.SIGTERM, signal.SIGINT)}

    def state() -> dict:
        return {
            "model": model.state_dict(), "optim": [o.state_dict() for o in opts], "step": step, "tokens": tokens,
            "best_val": best_val, "select_metric": metric, "config": asdict(cfg), "model_config": model.cfg.to_dict(),
            "elapsed_s": elapsed_prev + (time.time() - t_session), "data_meta_sha256": data_sha,
            "tokenizer": meta["tokenizer"], "rng_cpu": torch.get_rng_state(),
            "rng_cuda": torch.cuda.get_rng_state() if on_cuda else None, "git": session["git"],
            "branches": sorted_branches,
        }

    def save(path: Path, why: str) -> None:
        t = time.time()
        atomic_save(state(), path)
        log.info(f"checkpoint {path.name} at step {step} ({why}, {time.time() - t:.1f}s)")

    def metrics(rec: dict) -> None:
        with open(run_dir / "metrics.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")

    keep_frac_steps = {float(f): max(1, round(cfg.max_steps * float(f)))
                       for f in cfg.keep_fracs.split(",") if f.strip()}
    t_session = time.time()
    t_ckpt = t_log = time.time()
    tokens_log = tokens
    if on_cuda:
        torch.cuda.reset_peak_memory_stats()
    status = "complete"
    loss_acc = torch.zeros((), device=cfg.device)
    steps_since_log = 0
    try:
        while step < cfg.max_steps:
            mult = lr_mult(step, cfg)
            for o in opts:
                for g in o.param_groups:
                    g["lr"] = g["base_lr"] * mult
            for micro in range(cfg.grad_accum):
                x, y = train_mix.batch(train_rng(cfg.seed, step, micro), cfg.micro_batch, cfg.block_size,
                                       cfg.device, tokens)
                with autocast:
                    _, loss = forward(cmodel, x, y, cfg, eos_id)
                (loss / cfg.grad_accum).backward()
                loss_acc += loss.detach()
            if cfg.grad_clip > 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip)
            for o in opts:
                o.step()
            for o in opts:
                o.zero_grad(set_to_none=True)
            step += 1
            steps_since_log += 1
            tokens += tokens_per_step

            if step % cfg.log_interval == 0 or step == cfg.max_steps:
                train_loss = loss_acc.item() / (cfg.grad_accum * steps_since_log)
                loss_acc.zero_()
                steps_since_log = 0
                now = time.time()
                tps = (tokens - tokens_log) / max(now - t_log, 1e-9)
                t_log, tokens_log = now, tokens
                mem = torch.cuda.max_memory_allocated() / gpu.GIB if on_cuda else 0.0
                mfu = tps * model.flops_per_token(cfg.block_size) / (L40S_BF16_DENSE_TFLOPS * 1e12)
                log.info(f"step {step} loss {train_loss:.4f} lr {mult:.3f}x tok/s {tps:,.0f} "
                         f"mfu {mfu:.1%} peak_mem {mem:.2f}GiB")
                metrics({"step": step, "tokens": tokens, "train_loss": train_loss, "lr_mult": mult,
                         "tok_per_s": tps, "peak_mem_gib": mem, "elapsed_s": elapsed_prev + now - t_session,
                         "epochs": {n: round(train_mix.epochs_at(n, tokens), 4) for n in train_mix.weights}})

            if step % cfg.eval_interval == 0 or step == cfg.max_steps:
                per = evaluate(cmodel, val_mix, cfg, autocast, eos_id)
                shared = {n: w for n, w in train_mix.weights.items() if n in per}
                vl = sum(per[n] * w for n, w in shared.items()) / sum(shared.values()) if shared \
                    else sum(per.values()) / len(per)
                sel = vl if metric == "mix" else per[metric]
                improved = sel < best_val
                best_val = min(best_val, sel)
                bpb = {n: per[n] / math.log(2) / val_bpt[n] for n in per if val_bpt.get(n)}
                log.info(f"eval step {step} val_loss {vl:.4f} " + " ".join(
                    f"{n} {per[n]:.4f} ({bpb.get(n, float('nan')):.4f} bpb)" for n in per)
                    + f" best[{metric}] {best_val:.4f}")
                rec = {"step": step, "tokens": tokens, "val_loss": vl, "val_loss_stream": per, "val_bpb": bpb,
                       "select_metric": metric, "best_val": best_val}
                if on_cuda:
                    snap = gpu.nvidia_smi_snapshot()
                    rec["gpu_others_mib"] = snap.get("others_used_mib")
                    rec["gpu_ours_mib"] = snap.get("ours_used_mib")
                metrics(rec)
                if improved:
                    save(ckpt_dir / "best.pt", "best val")
            if (cfg.keep_every and step % cfg.keep_every == 0) or step in keep_steps:
                save(ckpt_dir / f"step_{step:07d}.pt", "branch point" if step in keep_steps else "keep_every")
            for frac, at in keep_frac_steps.items():
                if step == at:
                    save(ckpt_dir / f"frac_{frac:.2f}.pt", f"{frac:.0%} of training")

            reason = None
            if stop["signal"]:
                reason, status = stop["signal"], "interrupted"
            elif on_step is not None and on_step(step):
                reason, status = "on_step hook", "interrupted"
            elif cfg.max_minutes and time.time() - t_session >= cfg.max_minutes * 60:
                reason, status = "max_minutes", "time_limit"
            if reason:
                save(latest, reason)
                break
            if time.time() - t_ckpt >= cfg.ckpt_interval_min * 60:
                save(latest, "interval")
                t_ckpt = time.time()
                # GPU rule (gpu-job skill): when a foreign process appears and the lane
                # holds more than now allowed, stop here (latest.pt just saved); the launcher resumes under the new cap
                over = gpu.over_budget() if (on_cuda and cfg.gpu_policy) else None
                if over:
                    log.warning(f"GPU budget: {over}; checkpointed, exiting for a relaunch under the smaller cap")
                    status = "gpu_budget"
                    break
        else:
            save(latest, "end")
    finally:
        for s, h in old_handlers.items():
            signal.signal(s, h)

    result = {"status": status, "step": step, "tokens": tokens, "best_val": best_val,
              "session_s": time.time() - t_session,
              "peak_mem_gib": torch.cuda.max_memory_allocated() / gpu.GIB if on_cuda else 0.0}
    with open(run_dir / "sessions.jsonl", "a") as f:
        f.write(json.dumps({"event": "end", "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **result,
                            "gpu": gpu.nvidia_smi_snapshot() if on_cuda else None}) + "\n")
    log.info(f"{status} at step {step}; " + ("resume with the same command" if status != "complete" else "done"))
    return result


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 argument_default=argparse.SUPPRESS)
    for f in fields(TrainConfig):
        flag = "--" + f.name.replace("_", "-")
        if f.type in ("bool", bool):
            ap.add_argument(flag, action=argparse.BooleanOptionalAction)
        elif f.name in ("n_layer", "n_head", "n_embd"):
            ap.add_argument(flag, type=int)
        else:
            ap.add_argument(flag, type=type(f.default))
    ap.add_argument("--config", help="JSON file of TrainConfig fields; command-line flags override it")
    ap.add_argument("--fresh", action="store_true", default=False,
                    help="refuse to resume: stop if <run>/ckpt/latest.pt exists")
    return ap


def main(argv: list[str] | None = None) -> None:
    args = vars(build_parser().parse_args(argv))
    fresh = args.pop("fresh")
    if "config" in args:
        file_cfg = json.loads(Path(args.pop("config")).read_text())
        file_cfg = {k: v for k, v in file_cfg.items() if not k.startswith("_")}  # "_comment" keys
        unknown = set(file_cfg) - {f.name for f in fields(TrainConfig)}
        if unknown:
            raise SystemExit(f"unknown config keys: {sorted(unknown)}")
        args = {**file_cfg, **args}
    if not args.get("run") or (not args.get("data") and not (Path(args.get("run", "")) / "ckpt/latest.pt").exists()):
        raise SystemExit("--run is required, and --data unless resuming")
    result = train(args, fresh=fresh)
    print(json.dumps(result))
    if result["status"] == "gpu_budget":
        sys.exit(75)  # EX_TEMPFAIL: ladder.sh waits for budget and resumes


if __name__ == "__main__":
    main()
