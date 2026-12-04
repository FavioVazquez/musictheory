"""v3 stage 1 runner (docs/v3/PREREGISTRATION.md 3.3, 4, 5, 12.2-12.3; the model lane's stage 1 plan, director's GO
and rulings Q1-Q5 of 2026-12-04). Every GPU or heavy step:
  - refuses unless the begin record (model/results/v3-stage1-begin.json) is committed on main as it is, names this
    checkout's commit, and the checkout is clean under model/src, model/scripts and model/configs (check_begin);
  - waits (bounded) for room: release/project-room.sh at the project's caps, release/scope-room.sh at the box's, and
    the GPU budget rule (mtmodel.gpu budget) for a GPU step; then runs in its own systemd scope;
  - writes its output once; a finished step is passed over, so a rerun resumes at the first missing output.

Steps here (piece 2; the rounds are piece 3):
  data-arm     the corpus data of the A7 pick's recipe: c1750v3 c_train / c_val, context 2,048, no headers
               (--strip-v3h), 8 transposed variants (section 4).
  data-b T     window T's G_0^t data from the stamped btune split (12.3): t<T>/g0_train.jsonl / g0_val.jsonl, the
               split re-derived (btune.verify_split) and its stamp committed on main (btune.check_stamp) first.
  g0 S | g0-b T   G_0^s (seed S = 0-2) or G_0^t (seed 5 + T): the pick's recipe (configs/v3-30m-2k.json, note-weighted
               starts at q = 0.75), best checkpoint by its val, keeping frac_0.10 / frac_0.30 (report baselines, Q3).
  outcome KIND  a fresh 2,000 at j = 99 (mecha.outcome_seeds), refill layout, batch 128, --unseen (Q2), X:1 prompts,
               temperature 1.0, cap 2,048: A0 from G_0^s (a = 0), report ckpt10 / ckpt30 from G_0^s's frac
               checkpoints (a = 4 / 5, Q3); arms and B's final pool come with the rounds (piece 3).

    python -m mtmodel.s1run plan [--out runs/v3-stage1]          # every step, done or todo; runs nothing
    python -m mtmodel.s1run run STEP [ARG] --build data/build/c1750v3 [--dry-run]     # sandbox off (scopes, GPU)
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

BEGIN_PATH = "model/results/v3-stage1-begin.json"
CODE_TREES = ("model/src", "model/scripts", "model/configs", "model/tokenizers")   # tokenizers: audit P2
TOKENIZER = "model/tokenizers/v3/c1750v3/tokenizer.json"
RECIPE = "model/configs/v3-30m-2k.json"
PICK_FILE = "model/results/v3-stage05-pick-a7.json"
PICK_RE = re.compile(r"v3s05-(2k|8k)-(work|note)-(n|h)(-q75)?")
AUG = 8
OUTCOME_TEMPERATURE = 1.0
GPU_STEP = (4, 32)      # cores, GB per GPU process (as the stage 0.5 grid)
CPU_STEP = (4, 32)      # mt-prepare


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=60)


def pick_recipe(repo: Path) -> dict:
    """The A7 pick's recipe from its committed pick file (section 4): context, starts, q, headers. Stage 1 runs the
    pick's own recipe; anything but the pick 'v3s05-2k-note-n-q75' shape is refused, as section 4 fixes it."""
    from .btune import committed_on_main_file
    p = committed_on_main_file(Path(repo) / PICK_FILE, Path(repo), "the A7 pick file")
    rec = json.loads(p.read_text())
    name = (rec.get("pick") or {}).get("run") if isinstance(rec.get("pick"), dict) else rec.get("pick")
    m = PICK_RE.fullmatch(str(name))
    if not m:
        raise SystemExit(f"{PICK_FILE}: pick {name!r} is not a stage 0.5 run name")
    ctx = {"2k": 2048, "8k": 8192}[m.group(1)]
    out = {"pick": name, "pick_file_sha256": _sha(p), "block_size": ctx, "starts": m.group(2),
           "note_q": 0.75 if m.group(4) else 0.5, "headers": m.group(3) == "h"}
    if (out["block_size"], out["starts"], out["note_q"], out["headers"]) != (2048, "note", 0.75, False):
        raise SystemExit(f"stage 1 runs the A7 pick v3s05-2k-note-n-q75 (section 4), not {name}")
    return out


RECIPE_FIELDS = ("preset", "block_size", "lr", "budget_tpp", "budget_mult", "budget_ref_abc_weight", "warmup_ref_frac",
                 "mix", "decay_frac", "min_lr_frac", "select_metric", "micro_batch", "grad_accum", "dropout",
                 "weight_decay", "optimizer", "beta1", "beta2", "grad_clip", "attn_mask", "prereg_dir", "keep_fracs")


def check_recipe(repo: Path, pick_config: Path) -> dict:
    """RECIPE plus the G_0 flags equal the pick run's own config.json on every data-independent field (audit P4):
    the stage 1 G_0s retrain the pick's recipe, only the seed differs."""
    from .train import TrainConfig
    from dataclasses import asdict
    rec = pick_recipe(repo)
    ours = asdict(TrainConfig(**{k: v for k, v in json.loads((Path(repo) / RECIPE).read_text()).items()
                                 if not k.startswith("_")}, starts=rec["starts"], note_q=rec["note_q"]))
    theirs = json.loads(Path(pick_config).read_text())["config"]
    bad = {k: (ours[k], theirs.get(k)) for k in (*RECIPE_FIELDS, "starts", "note_q") if ours[k] != theirs.get(k)}
    if bad:
        raise SystemExit(f"the stage 1 G_0 recipe differs from the pick run's config: {bad}")
    return {"pick_run_config_sha256": _sha(Path(pick_config)), "fields": list(RECIPE_FIELDS) + ["starts", "note_q"]}


def arm_corpus(build: Path, twin: dict) -> dict:
    """The arms' corpus: the pinned c1750v3 build's c1750/train.jsonl and val.jsonl, by the manifest (audit P1)."""
    from .btune import check_pin, manifest_file_sha
    from .protocol import stage1_tokenizer
    check_pin(_sha(Path(build) / "manifest.json"), twin)
    return {"train": [manifest_file_sha(Path(build), "c1750/train.jsonl")],
            "val": [manifest_file_sha(Path(build), "c1750/val.jsonl")], "tokenizer": stage1_tokenizer(twin)}


def b_corpus(split: Path, t: int, twin: dict | None = None) -> dict:
    """Window t's corpus: g0_train / g0_val as the (stamped, re-derived) split names them."""
    row = json.loads((Path(split) / "splits.json").read_text())["transitions"][t]
    for name in ("g0_train", "g0_val"):
        if _sha(Path(split) / f"t{t}" / f"{name}.jsonl") != row[f"{name}_sha256"]:
            raise SystemExit(f"{split}/t{t}/{name}.jsonl is not the one splits.json names")
    from .protocol import stage1_tokenizer
    return {"train": [row["g0_train_sha256"]], "val": [row["g0_val_sha256"]],
            "tokenizer": stage1_tokenizer(twin) if twin else None}


def check_data_corpus(data: Path, corpus: dict) -> None:
    """The data dir is built from the lineage's corpus (audit P1/P3) with the pinned stage 1 tokenizer, when the
    corpus dict names it (corpus["tokenizer"]; audit Q-a)."""
    from .mround import corpus_inputs
    meta = json.loads((Path(data) / "meta.json").read_text())
    if corpus_inputs(meta) != {"train": sorted(corpus["train"]), "val": sorted(corpus["val"])}:
        raise SystemExit(f"{data} is not built from the lineage's corpus (audit P1/P3)")
    if corpus.get("tokenizer") and meta["tokenizer"]["sha256"] != corpus["tokenizer"]:
        raise SystemExit(f"{data} is not tokenized with the pinned stage 1 tokenizer (audit Q-a)")


def check_begin(repo: Path) -> dict:
    """The begin record is on main as committed; it names this checkout's HEAD; the code trees are clean."""
    from .btune import committed_on_main_file
    repo = Path(repo)
    p = committed_on_main_file(repo / BEGIN_PATH, repo, "the stage 1 begin record")
    rec = json.loads(p.read_text())
    # item 6 of 'how 12.2 step 2 (i) is applied' (main 9fed45e): a begin record that does not cite that decision is
    # superseded (the one at fc37cae, code 6c3f8fb)
    canon = check_decision_commit(repo, str(rec.get("canon_commit")))
    code = str(rec.get("code_commit"))
    check_code_applies_canon(repo, code, canon)
    check_rebegin(repo, rec, _sha(p))
    # the runner commits round records to its branch, so HEAD moves; the code it runs must stay the named commit's
    if _git(repo, "merge-base", "--is-ancestor", code, "refs/heads/main").returncode != 0:   # audit Q-b
        raise SystemExit(f"the begin record's code_commit {code[:12]} is not on main")
    if _git(repo, "merge-base", "--is-ancestor", code, "HEAD").returncode != 0 or \
            _git(repo, "diff", "--quiet", code, "HEAD", "--", *CODE_TREES).returncode != 0:
        raise SystemExit(f"the begin record names code {code[:12]}; this checkout's code trees differ from it")
    dirty = _git(repo, "status", "--porcelain", "--untracked-files=all", "--", *CODE_TREES).stdout.strip()
    if dirty:
        raise SystemExit(f"{repo}: the code trees are not clean ({dirty.splitlines()[:3]})")
    from .protocol import effective
    twin = effective(repo)
    if hashlib.sha256(json.dumps(twin, sort_keys=True).encode()).hexdigest() != rec.get("twin_sha256"):
        raise SystemExit("main's effective v3 twin differs from the one the begin record names (audit B2): the "
                         "protocol changed since; nothing runs until the director re-begins")
    # the five pinned filter files: equal to the twin's pins at the filter checkout's commit and still at main's tip
    # (confirmed, not assumed; director 2026-12-04), and the begin record names those same values
    from .mecha import filter_on_main
    fc = rec.get("filter_checkout") or {}
    at_fc = filter_on_main(repo, twin, commit=fc.get("commit"))
    at_tip = filter_on_main(repo, twin)
    if not (at_fc["filter_sha256"] == at_tip["filter_sha256"] == fc.get("filter_sha256")):
        raise SystemExit("the pinned filter files differ between the filter checkout's commit, main's tip and the "
                         "begin record")
    return rec


def check_interpreters(st: Settings, rec: dict) -> None:
    """The model and filter interpreters are the ones the begin record names (version and base executable)."""
    if interpreter_id(st.py) != rec.get("model_interpreter"):
        raise SystemExit(f"{st.py} is not the model interpreter the begin record names")
    fc = rec.get("filter_checkout") or {}
    py = st.repo / str(fc.get("python"))
    if fc.get("interpreter") is None or interpreter_id(py) != fc["interpreter"]:
        raise SystemExit(f"{py} is not the filter interpreter the begin record names")


def check_build(rec: dict, build: Path) -> None:
    """--build is the build the begin record names (audit B2)."""
    if _sha(Path(build) / "manifest.json") != rec["build"]["manifest_sha256"]:
        raise SystemExit(f"{build} is not the build the begin record names")


@dataclass
class Settings:
    repo: Path
    out: Path
    build: Path | None = None
    py: str = sys.executable
    room_dir: Path | None = None
    project_cores: int = 20        # musictheory's cap (director 2026-12-03); eval's scopes count against it too
    project_mem_g: int = 140
    box_cores: int = 28
    wait_min: int = 240
    min_gpu_gib: int = 20
    recipe: str = RECIPE           # tests point this at a tiny config
    commit_dir: str = "model/mecha/commits/v3-stage1"   # round commits; the dry run writes its own
    device: str = "cuda"
    dry_run: bool = False
    log: list = field(default_factory=list)

    @property
    def model(self) -> Path:
        return self.repo / "model"

    def pyargs(self) -> list[str]:
        """The model interpreter with no bytecode read or written (audit L-b, as the filter's F1c rule): -B and a
        pycache prefix that must stay an empty directory, so a git-ignored __pycache__ under model/src never runs."""
        d = self.out / "tmp" / "pyc-model-empty"
        if not self.dry_run:
            d.mkdir(parents=True, exist_ok=True)
            if any(d.iterdir()):
                raise SystemExit(f"{d} must stay empty (no bytecode is read)")
        return [self.py, "-B", "-X", f"pycache_prefix={d.resolve()}"]

    @property
    def rooms(self) -> Path:
        return self.room_dir or self.repo / "release"


def say(st: Settings, msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} {msg}"
    st.log.append(line)
    print(line, flush=True)
    if not st.dry_run:
        st.out.mkdir(parents=True, exist_ok=True)
        with open(st.out / "s1run.log", "a") as f:
            f.write(line + "\n")


def check_model_python(st: Settings) -> Path:
    """The model steps' interpreter imports mtmodel from this checkout's model/src, so the code that samples and
    trains is the begin record's (and the sampler sha256 in each pool's layout is the code that ran)."""
    r = subprocess.run([*st.pyargs(), "-c", "import mtmodel, sys; sys.stdout.write(mtmodel.__file__)"], cwd=st.model,
                       capture_output=True, text=True)
    got = Path(r.stdout.strip()).resolve() if r.returncode == 0 else None
    want = (st.model / "src" / "mtmodel").resolve()
    if got is None or got.parent != want:
        raise SystemExit(f"{st.py} imports mtmodel from {got}, not {want}")
    return got


def room_ok(st: Settings, cores: int, mem_g: int) -> bool:
    env = {**os.environ, "MT_PROJECT_CORES": str(st.project_cores), "MT_PROJECT_MEM_G": str(st.project_mem_g)}
    a = subprocess.run(["bash", str(st.rooms / "project-room.sh"), str(cores), str(mem_g)], env=env,
                       capture_output=True, text=True)
    b = subprocess.run(["bash", str(st.rooms / "scope-room.sh"), str(cores), str(st.box_cores)],
                       capture_output=True, text=True)
    return a.returncode == 0 and b.returncode == 0


def gpu_budget(st: Settings) -> int:
    r = subprocess.run([*st.pyargs(), "-m", "mtmodel.gpu", "budget"], cwd=st.model, capture_output=True, text=True)
    return int(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip().isdigit() else 0


def scope_argv(cores: int, mem_g: int, argv: list[str]) -> list[str]:
    return ["systemd-run", "--user", "--scope", "-q", "-p", f"MemoryMax={mem_g}G", "-p", f"CPUQuota={cores * 100}%",
            "nice", "-n", "10", *argv]


GPU_LOCK = "gpu.lock"   # under st.out: one GPU step at a time across the workers of one run (director, 2026-12-04)


@contextlib.contextmanager
def gpu_lock(st: Settings, name: str):
    """Hold the run's GPU lock (an exclusive flock on <out>/gpu.lock) for one GPU step. Workers sharing an out dir run
    their GPU steps one at a time (two samplers on one card ran at 73% of one alone, B round 0, 2026-12-04); CPU steps
    take no lock. The kernel drops the lock when its holder exits, killed or not, so a dead worker never blocks
    another. Each wait, start and release is logged with its time."""
    import fcntl
    st.out.mkdir(parents=True, exist_ok=True)
    fh = open(st.out / GPU_LOCK, "a")
    try:
        t0 = time.time()
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            say(st, f"{name}: GPU lock: waiting (another GPU step holds it)")
            fcntl.flock(fh, fcntl.LOCK_EX)
        t1 = time.time()
        say(st, f"{name}: GPU lock: held (waited {t1 - t0:.0f} s)")
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)
            say(st, f"{name}: GPU lock: released (held {time.time() - t1:.0f} s)")
    finally:
        fh.close()


def run_scoped(st: Settings, name: str, argv: list[str], cores: int, mem_g: int, gpu: bool = False,
               cwd: Path | None = None) -> int | None:
    """Wait for room (and GPU budget), then run argv in a scope from model/ (or cwd). Returns the GPU budget used.
    A GPU step first takes the run's GPU lock (gpu_lock), then waits for room and budget, and holds the lock until
    its process ends."""
    if st.dry_run:
        say(st, f"plan {name}: {' '.join(argv)}")
        return None
    with gpu_lock(st, name) if gpu else contextlib.nullcontext():
        return _run_scoped(st, name, argv, cores, mem_g, gpu, cwd)


def _run_scoped(st: Settings, name: str, argv: list[str], cores: int, mem_g: int, gpu: bool,
                cwd: Path | None) -> int | None:
    waited = 0
    while True:
        budget = gpu_budget(st) if gpu else None
        if (not gpu or budget >= st.min_gpu_gib) and room_ok(st, cores, mem_g):
            break
        if waited == 0:
            say(st, f"{name}: waiting for room" + (f" (GPU budget {budget} GiB)" if gpu else ""))
        if waited >= st.wait_min:
            raise SystemExit(f"{name}: no room after {st.wait_min} min")
        time.sleep(60)
        waited += 1
    full = argv + (["--mem-budget-gib", str(min(budget, 20))] if gpu else [])
    say(st, f"{name}: start ({cores} cores, {mem_g} GB" + (f", GPU {min(budget, 20)} GiB)" if gpu else ")"))
    r = subprocess.run(scope_argv(cores, mem_g, full), cwd=cwd or st.model)
    if r.returncode != 0:
        raise SystemExit(f"{name}: failed (exit {r.returncode})")
    say(st, f"{name}: done")
    return min(budget, 20) if gpu else None


# ------------------------------------------------------------------------------------------------ the steps
def data_dirs(st: Settings) -> dict:
    return {"arm": st.out / "data" / "arm", **{f"b{t}": st.out / "data" / f"b-t{t}" for t in range(3)}}


def prepare_argv(st: Settings, train: Path, val: Path, out: Path, extra: list[str] | None = None) -> list[str]:
    return [*st.pyargs(), "-m", "mtmodel.prepare", "--train", str(train), "--val", str(val), "--experiment", "c1750",
            "--tokenizer", str(out / "tok" / "tokenizer.json"), "--block-size", "2048", "--augment-epochs", str(AUG),
            "--scores-only", "--strip-v3h", "--workers", str(CPU_STEP[0]), "--out", str(out), *(extra or [])]


def _complete(run: Path) -> bool:
    f = run / "sessions.jsonl"
    return f.exists() and '"status": "complete"' in f.read_text().strip().splitlines()[-1]


def data_step(st: Settings, key: str, train: Path, val: Path, corpus: dict, extra: list[str] | None = None) -> Path:
    out = data_dirs(st)[key]
    if (out / "meta.json").exists():
        check_data_corpus(out, corpus)
        return out
    tok = st.repo / TOKENIZER
    from .protocol import effective, stage1_tokenizer
    if _sha(tok) != stage1_tokenizer(effective(st.repo)):          # A1's stage 1 tokenizer pin (audit P2)
        raise SystemExit(f"{TOKENIZER} is not the tokenizer the v3 twin pins for stage 1")
    if not st.dry_run:
        (out / "tok").mkdir(parents=True, exist_ok=True)
        for src, dst in ((tok, "tokenizer.json"), (tok.with_name(tok.stem + ".meta.json"), "tokenizer.meta.json")):
            (out / "tok" / dst).write_bytes(src.read_bytes())
    run_scoped(st, f"data {key}", prepare_argv(st, train, val, out, extra), *CPU_STEP)
    if not st.dry_run:
        check_data_corpus(out, corpus)
    return out


def data_arm(st: Settings) -> Path:
    from .protocol import effective
    b = Path(st.build)
    corpus = arm_corpus(b, effective(st.repo))   # the build is pinned and its files match the manifest (audit P1)
    return data_step(st, "arm", b / "c1750" / "train.jsonl", b / "c1750" / "val.jsonl", corpus)


def data_b(st: Settings, t: int, split: Path, stamp: Path, btune_config: Path) -> Path:
    """Window t's data, only from a split whose stamp is on main and which re-derives from the pinned build."""
    from . import btune
    from .protocol import effective
    btune.check_stamp(Path(split), Path(stamp), st.repo)
    btune.verify_split(Path(split), Path(btune_config), effective(st.repo), Path(st.build))
    # mt-prepare reads a window's files outside data/build/ only on its stamped path, which proves every record a
    # byte-identical copy of the pinned build's c_train (director's ruling 2026-12-04)
    extra = ["--btune-split", str(split), "--btune-stamp", str(stamp), "--btune-window", str(t),
             "--btune-config", str(btune_config), "--build", str(st.build), "--repo", str(st.repo)]
    return data_step(st, f"b{t}", Path(split) / f"t{t}" / "g0_train.jsonl", Path(split) / f"t{t}" / "g0_val.jsonl",
                     b_corpus(Path(split), t, effective(st.repo)), extra)


def g0_run(st: Settings, which: str) -> Path:
    return st.out / "g0" / which


def g0_argv(st: Settings, data: Path, run: Path, seed: int, recipe: dict) -> list[str]:
    return [*st.pyargs(), "-m", "mtmodel.train", "--config", str(st.repo / st.recipe), "--data", str(data), "--run", str(run),
            "--starts", recipe["starts"], "--note-q", str(recipe["note_q"]), "--seed", str(seed),
            "--keep-fracs", "0.1,0.3"]


def g0_step(st: Settings, which: str, data: Path, seed: int, corpus: dict) -> Path:
    run = g0_run(st, which)
    if _complete(run):
        check_g0(run, seed, corpus)
        return run
    if not st.dry_run:
        check_data_corpus(data, corpus)      # the data dir is the lineage's before any GPU time (audit P3)
    run_scoped(st, f"g0 {which}", g0_argv(st, data, run, seed, pick_recipe(st.repo)), *GPU_STEP, gpu=True)
    if not st.dry_run:
        check_g0(run, seed, corpus)
    return run


def check_g0(run: Path, seed: int, corpus: dict) -> dict:
    """A finished G_0: complete, best.pt and the 10% / 30% checkpoints present and the run's own (the same config and
    data meta as best.pt, at their fraction's step), at the expected seed, trained on exactly the lineage's corpus
    (btune.checkpoint_inputs; audit P1). Called before every pool drawn from it."""
    import torch
    from .btune import checkpoint_inputs
    if not _complete(run):
        raise SystemExit(f"{run}: not complete")
    best = torch.load(run / "ckpt" / "best.pt", map_location="cpu", weights_only=True)
    if best["config"]["seed"] != seed:
        raise SystemExit(f"{run}: seed {best['config']['seed']}, expected {seed}")
    ci = checkpoint_inputs(run / "ckpt" / "best.pt")
    if {"train": ci["train"], "val": ci["val"]} != {"train": sorted(corpus["train"]), "val": sorted(corpus["val"])}:
        raise SystemExit(f"{run}: G_0 was not trained on the lineage's corpus (audit P1)")
    if corpus.get("tokenizer") and best.get("tokenizer", {}).get("sha256") != corpus["tokenizer"]:
        raise SystemExit(f"{run}: G_0 was not trained with the pinned stage 1 tokenizer (audit Q-a)")
    mx = json.loads((run / "config.json").read_text())["max_steps"]
    out = {"best_sha256": _sha(run / "ckpt" / "best.pt"), "best_step": best["step"], "max_steps": mx}
    for frac in (0.10, 0.30):
        p = run / "ckpt" / f"frac_{frac:.2f}.pt"
        c = torch.load(p, map_location="cpu", weights_only=True)
        if c["config"] != best["config"] or c["data_meta_sha256"] != best["data_meta_sha256"] or \
                abs(c["step"] - frac * mx) > 1:
            raise SystemExit(f"{p}: not this run's {frac:.0%} checkpoint")
        out[f"frac_{frac:.2f}_sha256"] = _sha(p)
    return out


OUTCOME_KINDS = {"A0": ("best.pt", "A0"), "ckpt10": ("frac_0.10.pt", "ckpt10"), "ckpt30": ("frac_0.30.pt", "ckpt30")}


def outcome_a(kind: str, f2: dict) -> int:
    if kind not in f2["arm_index"]:
        raise SystemExit(f"the twin's arm_index has no {kind!r} slot (director's decision D-S1)")
    return f2["arm_index"][kind]


def outcome_argv(st: Settings, pool: Path, ckpt: Path, first_seed: int, n: int, arm: str, batch: int) -> list[str]:
    return [*st.pyargs(), "-m", "mtmodel.sample", "--run", str(pool), "--checkpoint", str(ckpt), "--n-total", str(n),
            "--seed", str(first_seed), "--temperature", str(OUTCOME_TEMPERATURE), "--top-k", "0", "--top-p", "1.0",
            "--min-p", "0.0", "--max-total-tokens", "2048", "--arm", arm, "--batch", str(batch), "--refill",
            "--unseen"]


def pool_status(pool: Path, n: int) -> int:
    idx = pool / "samples" / "index.jsonl"
    return sum(1 for x in open(idx) if x.strip()) if idx.exists() else 0


def draw_once(st: Settings, name: str, pool: Path, argv: list[str], n: int, record: dict) -> Path:
    """One mt-sample invocation per pool (the layout, 12.2). A complete pool is passed over; a partial one stops the
    runner (drawn once, never redrawn or extended; the director rules)."""
    have = pool_status(pool, n)
    if have == n and (pool / "pool_record.json").exists():
        return pool
    if have:
        raise SystemExit(f"{name}: a partial pool ({have} of {n}) in {pool}; pools are drawn once (report it)")
    budget = run_scoped(st, name, argv, *GPU_STEP, gpu=True)
    if st.dry_run:
        return pool
    if pool_status(pool, n) != n:
        raise SystemExit(f"{name}: {pool_status(pool, n)} samples, expected {n}")
    from .mecha import SAMPLER_FILE, pool_layout
    rec = {**record, "n": n, "layout": pool_layout({"pool_batch": record["batch"]}, _sha(st.repo / SAMPLER_FILE)),
           "mem_budget_gib": budget, "index_sha256": _sha(pool / "samples" / "index.jsonl"),
           "code_commit": _git(st.repo, "rev-parse", "HEAD").stdout.strip()}
    (pool / "pool_record.json").write_text(json.dumps(rec, indent=1) + "\n")
    from .mecha import check_pool_record
    check_pool_record(pool, {"pool_batch": record["batch"]}, _sha(st.repo / SAMPLER_FILE), tuple(record["seeds"]))
    return pool


def outcome_g0(st: Settings, kind: str, s: int, f2: dict, corpus: dict | None = None) -> Path:
    """A0's outcome (G_0^s best.pt, a = 0) or a report baseline (G_0^s frac checkpoint, a = 4 / 5), at j = 99."""
    from .mecha import OUTCOME_N, outcome_seeds
    fname, arm = OUTCOME_KINDS[kind]
    run = g0_run(st, f"s{s}")
    if not st.dry_run:
        check_g0(run, s, corpus)
    first, last = outcome_seeds(f2["pool_seed_base"], s, outcome_a(kind, f2), OUTCOME_N)
    pool = st.out / "outcomes" / f"{kind}-s{s}"
    ck = run / "ckpt" / fname
    argv = outcome_argv(st, pool, ck, first, OUTCOME_N, arm, f2["pool_batch"])
    rec = {"kind": kind, "seed": s, "f": s, "a": outcome_a(kind, f2), "j": 99, "seeds": [first, last],
           "checkpoint": f"g0/s{s}/ckpt/{fname}", "batch": f2["pool_batch"],
           "checkpoint_sha256": None if st.dry_run else _sha(ck)}
    return draw_once(st, f"outcome {kind} s{s}", pool, argv, OUTCOME_N, rec)


# ----------------------------------------------------------------------------- piece 4: filter checkout, begin
FILTER_CHECKOUT_PREFIX = "runs/v3-filter-"


def filter_checkout(st: Settings, commit: str) -> dict:
    """The filter's own checkout (director's ruling Q5): a detached worktree of main at `commit`, under runs/ (git-
    ignored), with its own venv synced from that checkout's eval/uv.lock (uv sync --frozen --no-dev). Created once;
    then mecha.check_filter_checkout must accept it against filter_on_main at the same commit."""
    from .mecha import check_filter_checkout, filter_on_main
    from .protocol import effective
    full = _git(st.repo, "rev-parse", "--verify", commit + "^{commit}").stdout.strip()
    if not full:
        raise SystemExit(f"{commit}: not a commit")
    path = st.repo / f"{FILTER_CHECKOUT_PREFIX}{full[:12]}"
    py = path / "eval" / ".venv" / "bin" / "python"
    if st.dry_run:
        say(st, f"plan filter checkout: git worktree add --detach {path} {full}; uv sync --frozen --no-dev "
                f"--project {path / 'eval'}")
        return {"path": str(path), "commit": full}
    if not path.exists():
        g = _git(st.repo, "worktree", "add", "--detach", str(path), full)
        if g.returncode != 0:
            raise SystemExit(f"git worktree add: {g.stderr.strip()}")
    if not py.exists():
        r = subprocess.run(["uv", "sync", "--frozen", "--no-dev", "--project", str(path / "eval")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"uv sync in {path / 'eval'}: {r.stderr.strip()[-400:]}")
    prov = filter_on_main(st.repo, effective(st.repo), commit=full)
    check_filter_checkout(path, py, prov)
    return {"path": str(path.relative_to(st.repo)), "commit": full, "python": str(py.relative_to(st.repo)),
            "lock_sha256": _sha(path / "eval" / "uv.lock"), "filter_sha256": prov["filter_sha256"],
            "data_sha256": prov["data_sha256"]}


def check_record_commit(repo: Path, commit: str, ids: list[str]) -> str:
    """A protocol commit the begin record cites: on main, and its docs/v3/amendments.json holds every id."""
    full = _git(repo, "rev-parse", "--verify", commit + "^{commit}").stdout.strip()
    if not full or _git(repo, "merge-base", "--is-ancestor", full, "refs/heads/main").returncode != 0:
        raise SystemExit(f"{commit} is not a commit of main")
    have = {e.get("id") for e in json.loads(_git(repo, "show", f"{full}:docs/v3/amendments.json").stdout or "[]")
            if isinstance(e, dict)}
    missing = [i for i in ids if i not in have]
    if missing:
        raise SystemExit(f"{commit}: docs/v3/amendments.json has no {missing}")
    return full


def interpreter_id(py: Path | str) -> dict:
    """The interpreter a step runs on, without a machine path (eval's check, 2026-12-04): its sys.version and the
    sha256 of its base executable (the venv's base interpreter, resolved)."""
    code = ("import json, os, sys; b = os.path.realpath(getattr(sys, '_base_executable', sys.executable)); "
            "print(json.dumps({'version': sys.version, 'base': b}))")
    try:
        r = subprocess.run([str(py), "-I", "-B", "-c", code], capture_output=True, text=True)
    except OSError as e:
        raise SystemExit(f"{py}: cannot run the interpreter ({e.strerror})") from None
    if r.returncode != 0:
        raise SystemExit(f"{py}: cannot identify the interpreter: {r.stderr.strip()[-200:]}")
    got = json.loads(r.stdout)
    return {"version": got["version"], "base_executable_sha256": _sha(Path(got["base"]))}


CANON_HEADING = "### Director's decision: how 12.2 step 2 (i) is applied"


def check_decision_commit(repo: Path, commit: str, heading: str = CANON_HEADING) -> str:
    """A director's decision the begin record cites that adds no twin key: a commit of main whose
    docs/v3/PREREGISTRATION.md holds the decision's heading (12.2 (i), main 9fed45e)."""
    full = _git(repo, "rev-parse", "--verify", str(commit) + "^{commit}").stdout.strip()
    if not full or _git(repo, "merge-base", "--is-ancestor", full, "refs/heads/main").returncode != 0:
        raise SystemExit(f"{commit} is not a commit of main")
    text = _git(repo, "show", f"{full}:docs/v3/PREREGISTRATION.md").stdout
    if not any(line.startswith(heading) for line in text.splitlines()):
        raise SystemExit(f"{commit}: docs/v3/PREREGISTRATION.md has no {heading!r}")
    return full


def check_code_applies_canon(repo: Path, code: str, canon: str) -> None:
    """The code the begin record names applies 12.2 (i) (audit note on 6d3a299): the decision's commit is an ancestor of
    code_commit, and code_commit's mrun ranks the combined survivors (combine_canonical)."""
    if _git(repo, "merge-base", "--is-ancestor", canon, code).returncode != 0:
        raise SystemExit(f"code_commit {code[:12]} does not contain the decision {canon[:12]}")
    src = _git(repo, "show", f"{code}:model/src/mtmodel/mrun.py").stdout
    if "def combine_canonical(" not in src or "def combined_survivors(" not in src:
        raise SystemExit(f"code_commit {code[:12]} does not apply 12.2 (i) (no combine_canonical in mrun)")


# a re-begin may change only the prepare / guard path and data-b (director's ruling 2026-12-04, after data-b was refused
# by mt-prepare's c1750 source guard): the code diff from the superseded record's code_commit must stay inside these
# train.py added once by the director (2026-12-04, mt-train's docs/v3 gate re-proves btune data); never wider
REBEGIN_ALLOWED = ("model/src/mtmodel/prepare.py", "model/src/mtmodel/corpus.py", "model/src/mtmodel/s1run.py",
                   "model/src/mtmodel/train.py")
# files a re-begin may also change only when it supersedes one named begin record, and then only to the named git blob
# (director, 2026-12-04: mecha.py and mrun.py for the B filter's stamp copy, when superseding 84063821, "this re-begin
# only"; blobs of 9199551, audit Rb-1: no later edit of those files rides on the allowance)
REBEGIN_ALLOWED_ONCE = {
    "84063821a5267edfc947d0e34f6c30c1ff5da43b976fa36b43d942065f2180b5": {
        "model/src/mtmodel/mecha.py": "d7a1d67cf304b1e8066bc7d0b8b32f922b9fe18e",
        "model/src/mtmodel/mrun.py": "91a4d172d5b10109e1b619459b5c47d0fc89ec92"},
}


def previous_begin(repo: Path, current_sha256: str) -> dict | None:
    """The begin record's previous version on main (the latest committed version whose bytes differ from the current
    one), from main's own history of the path, never from the record's claims (audit E1): {sha256, code_commit}."""
    commits = _git(repo, "log", "--format=%H", "refs/heads/main", "--", BEGIN_PATH).stdout.split()
    for c in commits:
        blob = subprocess.run(["git", "-C", str(repo), "show", f"{c}:{BEGIN_PATH}"], capture_output=True)
        if blob.returncode != 0:
            continue
        h = hashlib.sha256(blob.stdout).hexdigest()
        if h != current_sha256:
            return {"sha256": h, "code_commit": json.loads(blob.stdout).get("code_commit")}
    return None


def check_rebegin(repo: Path, rec: dict, current_sha256: str | None = None) -> None:
    """When the begin record on main has an earlier version there, it must supersede exactly that version (its sha256
    and code_commit from main's history, audit E1), its ran_under records must be on main as named, and its own code
    may differ from the superseded code only in REBEGIN_ALLOWED. Only the first begin record supersedes none.
    current_sha256: the record's own sha256 (None when the record is being written, not yet on main)."""
    prev = previous_begin(repo, current_sha256 or "")
    sup = rec.get("supersedes")
    if prev is None:
        if sup is not None:
            raise SystemExit("the begin record names a superseded record, but main has no earlier one")
        return
    if sup is None:
        raise SystemExit(f"main has an earlier begin record ({prev['sha256'][:12]}); this one must supersede it")
    if sup.get("begin_sha256") != prev["sha256"] or sup.get("code_commit") != prev["code_commit"]:
        raise SystemExit("the superseded record named is not the begin record's previous version on main")
    from .btune import committed_on_main_file
    for rel, h in (sup.get("ran_under") or {}).items():
        committed_on_main_file(Path(repo) / rel, Path(repo), rel)
        if _sha(Path(repo) / rel) != h:
            raise SystemExit(f"{rel} is not the record made under the superseded begin record")
    old, new = str(sup.get("code_commit")), str(rec.get("code_commit"))
    if _git(repo, "merge-base", "--is-ancestor", old, new).returncode != 0:
        raise SystemExit(f"the superseded code {old[:12]} is not an ancestor of {new[:12]}")
    changed = _git(repo, "diff", "--name-only", old, new, "--", *CODE_TREES).stdout.split()
    once = REBEGIN_ALLOWED_ONCE.get(prev["sha256"], {})
    bad = [f for f in changed if f not in REBEGIN_ALLOWED and f not in once]
    if bad:
        raise SystemExit(f"the re-begin's code differs from the superseded code outside the allowed files: {bad}")
    for f in changed:
        if f in once and f not in REBEGIN_ALLOWED and _git(repo, "rev-parse", f"{new}:{f}").stdout.strip() != once[f]:
            raise SystemExit(f"{f} at {new[:12]} is not the blob allowed once ({once[f][:12]}) for this re-begin")


READINGS = {
    "b_g_seed": "B lineages' G fine-tune batches use train_rng seed 1000 f + k with f = 5 + t: 12.2 :1092's s is the "
                "lineage's training seed, and 12.3 gives G_0^t 'Training seed 5 + t' (director, 2026-12-04). A "
                "window's six settings share batches per round, as the arms share theirs at s.",
    "sel_starts": "The sel stream's windows start uniformly; note-weighted starts apply to the abc stream only, as "
                  "2.3 (:239) says 'each window in the abc stream' (director, 2026-12-04).",
}


def supersedes_block(st: Settings, ran_under: list[str]) -> dict:
    """The begin record on main that a re-begin supersedes, and the records made under it (they stand)."""
    from .btune import committed_on_main_file
    old = committed_on_main_file(st.repo / BEGIN_PATH, st.repo, "the superseded begin record")
    rec = json.loads(old.read_text())
    files = {}
    for rel in ran_under:
        committed_on_main_file(st.repo / rel, st.repo, f"{rel} (made under the superseded begin record)")
        files[rel] = _sha(st.repo / rel)
    return {"begin_sha256": _sha(old), "code_commit": rec["code_commit"], "ran_under": files}


def write_begin(st: Settings, fc: dict, pick_config: Path, f2_commit: str, decision_commit: str, canon_commit: str,
                out: Path | None = None, supersedes: dict | None = None) -> dict:
    """model/results/v3-stage1-begin.json: what every stage 1 step checks before it runs (check_begin). Written from
    a clean checkout; the director merges it with the code it names."""
    from .mecha import seed_table
    from .protocol import effective, stage1_tokenizer
    twin = effective(st.repo)
    head = _git(st.repo, "rev-parse", "HEAD").stdout.strip()
    if _git(st.repo, "status", "--porcelain", "--untracked-files=all", "--", *CODE_TREES).stdout.strip():
        raise SystemExit("the code trees are not clean: the begin record names committed code only")
    if any(Path(str(fc.get(k, ""))).is_absolute() for k in ("path", "python")):
        raise SystemExit("the filter checkout's path and python go into the begin record repository-relative")
    rec = {
        "what": "v3 stage 1 begin record (docs/v3/PREREGISTRATION.md 3.3, 4, 5, 12.2-12.3; director's decision "
                "D-S1); every stage 1 step refuses to run unless this file is on main as committed",
        "code_commit": head, "code_trees": list(CODE_TREES),
        "f2_commit": check_record_commit(st.repo, f2_commit, ["F2-mechanism_a", "F2-design_b"]),
        "d_s1_commit": check_record_commit(st.repo, decision_commit, ["D-S1-decision", "D-S1-arm-index"]),
        "canon_commit": check_decision_commit(st.repo, canon_commit),
        **({"supersedes": supersedes} if supersedes else {}),
        "code_applies_canon": (check_code_applies_canon(st.repo, head, check_decision_commit(st.repo, canon_commit))
                               or True),
        "readings": READINGS,
        "twin_sha256": hashlib.sha256(json.dumps(twin, sort_keys=True).encode()).hexdigest(),
        "pick": pick_recipe(st.repo), "recipe": {"file": RECIPE, "sha256": _sha(st.repo / RECIPE),
                                                 **check_recipe(st.repo, pick_config)},
        "pick_run_config_sha256": _sha(pick_config),
        "build": {"manifest_sha256": _sha(Path(st.build) / "manifest.json"), **arm_corpus(Path(st.build), twin)},
        "tokenizer": {"file": TOKENIZER, "sha256": stage1_tokenizer(twin)},
        "layout": __import__("mtmodel.mecha", fromlist=["pool_layout"]).pool_layout(
            twin["mechanism_a"], _sha(st.repo / "model/src/mtmodel/sample.py")),
        "seed_table": [{**r, "range": list(r["range"])} for r in seed_table(twin["mechanism_a"], twin)],
        "filter_checkout": {**fc, "interpreter": interpreter_id(
            Path(fc["python"]) if Path(fc["python"]).is_absolute() else st.repo / fc["python"])},
        "model_interpreter": interpreter_id(st.py),
        "room": {"project_cores": st.project_cores, "project_mem_g": st.project_mem_g, "box_cores": st.box_cores,
                 "gpu_step": list(GPU_STEP)},
        "out": str(st.out.relative_to(st.repo)) if st.out.is_relative_to(st.repo) else st.out.name,
    }
    check_rebegin(st.repo, rec)   # being written: main's current record is its previous version
    path = out or st.repo / BEGIN_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rec, indent=1) + "\n")
    return rec


def plan(st: Settings, f2: dict) -> list[dict]:
    """Every piece-2 step and whether its output exists (runs nothing)."""
    from .mecha import OUTCOME_N
    rows = [{"step": "data arm", "done": (data_dirs(st)["arm"] / "meta.json").exists()}]
    rows += [{"step": f"data b{t}", "done": (data_dirs(st)[f"b{t}"] / "meta.json").exists()} for t in range(3)]
    rows += [{"step": f"g0 s{s}", "done": _complete(g0_run(st, f"s{s}"))} for s in f2["seeds"]]
    rows += [{"step": f"g0 b-t{t}", "done": _complete(g0_run(st, f"b-t{t}"))} for t in range(3)]
    for s in f2["seeds"]:
        for kind in OUTCOME_KINDS:
            p = st.out / "outcomes" / f"{kind}-s{s}"
            rows.append({"step": f"outcome {kind} s{s}",
                         "done": pool_status(p, OUTCOME_N) == OUTCOME_N and (p / "pool_record.json").exists()})
    return rows


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["plan", "run", "filter-checkout", "begin"])
    ap.add_argument("step", nargs="?", choices=["data-arm", "data-b", "g0", "g0-b", "outcome"])
    ap.add_argument("arg", nargs="?", help="seed s (g0, outcome), window t (data-b, g0-b)")
    ap.add_argument("--kind", choices=sorted(OUTCOME_KINDS), help="outcome: A0, ckpt10 or ckpt30")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", default="runs/v3-stage1")
    ap.add_argument("--build")
    ap.add_argument("--split", help="data-b: the btune split dir")
    ap.add_argument("--stamp", help="data-b: the split's stamp, committed on main")
    ap.add_argument("--btune-config", help="data-b: the btune config the split was written under")
    ap.add_argument("--pick-config", help="g0 / g0-b / begin: the pick run's config.json (sha256 in the begin record)")
    ap.add_argument("--commit", help="filter-checkout / begin: the commit of main the filter runs from")
    ap.add_argument("--f2-commit", help="begin: F2's commit on main (7e9c0f0)")
    ap.add_argument("--decision-commit", help="begin: the 'stage 1 run fills' decision's commit on main (1ef0d53)")
    ap.add_argument("--canon-commit", help="begin: the 'how 12.2 step 2 (i) is applied' decision's commit (9fed45e)")
    ap.add_argument("--supersede", action="append", default=[], metavar="RECORD",
                    help="begin: re-begin over the begin record on main; each RECORD made under it (repository path)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    from .btune import check_repo
    from .protocol import effective
    repo = check_repo(Path(a.repo))
    twin = effective(repo)
    f2 = (twin or {}).get("mechanism_a")
    if not f2:
        raise SystemExit("no mechanism_a in the effective twin on main (F2 not committed?)")
    out = Path(a.out) if Path(a.out).is_absolute() else repo / a.out
    st = Settings(repo=repo, out=out, build=Path(a.build) if a.build else None, dry_run=a.dry_run)
    if a.cmd == "plan":
        for r in plan(st, f2):
            print(f"{'done' if r['done'] else 'todo'}  {r['step']}")
        return
    if a.cmd == "filter-checkout":
        print(json.dumps(filter_checkout(st, a.commit), indent=1))
        return
    if a.cmd == "begin":
        if not (a.commit and a.pick_config and st.build and a.f2_commit and a.decision_commit and a.canon_commit):
            raise SystemExit("begin needs --commit, --pick-config, --build, --f2-commit, --decision-commit and "
                             "--canon-commit")
        check_model_python(st)
        sup = supersedes_block(st, a.supersede) if a.supersede else None
        rec = write_begin(st, filter_checkout(st, a.commit), Path(a.pick_config), a.f2_commit, a.decision_commit,
                          a.canon_commit, supersedes=sup)
        print(json.dumps({k: rec[k] for k in ("code_commit", "f2_commit", "d_s1_commit", "twin_sha256")}, indent=1))
        return
    begin = None if a.dry_run else check_begin(repo)
    if not a.dry_run:
        check_model_python(st)
        check_interpreters(st, begin)
        if st.build:
            check_build(begin, st.build)
    if a.step in ("data-arm", "data-b", "g0", "g0-b", "outcome") and not st.build:
        raise SystemExit("--build (the pinned c1750v3 build) is required")
    if a.step in ("g0", "g0-b") and not a.dry_run:
        if not a.pick_config or _sha(Path(a.pick_config)) != begin.get("pick_run_config_sha256"):
            raise SystemExit("--pick-config must be the pick run's config.json the begin record names")
        check_recipe(repo, Path(a.pick_config))
    split_args = (Path(a.split), int(a.arg)) if a.step == "g0-b" else None
    if a.step == "data-arm":
        data_arm(st)
    elif a.step == "data-b":
        data_b(st, int(a.arg), Path(a.split), Path(a.stamp), Path(a.btune_config))
    elif a.step == "g0":
        g0_step(st, f"s{int(a.arg)}", data_dirs(st)["arm"], int(a.arg), arm_corpus(st.build, twin))
    elif a.step == "g0-b":
        if not a.split or not a.stamp:
            raise SystemExit("g0-b needs --split and --stamp")
        from .btune import check_stamp
        check_stamp(Path(a.split), Path(a.stamp), repo)
        t = split_args[1]
        g0_step(st, f"b-t{t}", data_dirs(st)[f"b{t}"], 5 + t, b_corpus(Path(a.split), t, twin))
    elif a.step == "outcome":
        outcome_g0(st, a.kind, int(a.arg), f2, arm_corpus(st.build, twin))


if __name__ == "__main__":
    main()
