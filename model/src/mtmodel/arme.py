"""Arm E, the generations loop (v2 plan section 5, eval v2 protocol eae1290): data for generation k+1, the hash
commit point, sampling seeds, and a resumable orchestrator.

    python -m mtmodel.arme plan     --config configs/arme-<v>.json   # every task and its state; runs nothing
    python -m mtmodel.arme run      --config configs/arme-<v>.json [--only main1909:20]   # sandbox off (GPU, scopes)
    python -m mtmodel.arme verify   --config configs/arme-<v>.json   # re-hash every commit point
    python -m mtmodel.arme baseline --config configs/arme-<v>.json   # slot 9, only once every outcome pool is frozen
    python -m mtmodel.arme extra    --config ... --experiment main1909 --seed 20 --pool <eval's unseen pool dir> \
        --lineage-selected <dir> ... --seed-key <key> --out <dir>    # eval's n-gram / held-out pools: NLL + selection
    python -m mtmodel.arme extra    --config ... --jobs <eval's jsonl>   # one job per line: {"experiment", "seed",
        "pool", "lineage_selected": [dirs], "seed_key", "out"}; jobs whose out has selection.json are passed over

A lineage is (experiment, train seed, condition E|E0); "name" (the config's) is the run name in every seed key, and
the config file must be committed before anything runs. Generation 0 is one model per (experiment, seed), shared by
E and E0: trained here on the original corpus at the 30M best budget ("train_config" + "budget_mult"), or an existing
run ("gen0_runs", the scale check's main runs). Generations k = 0 .. G-1 (G = "generations", 4; scale check 3):
  pool    10,000 samples, arm A decoding (header X:1, temperature 1.0, no truncation) from generation k's best.pt,
          "unseen": true on every row (never analysed, rendered or shown); seeds pool_seed() slot k (E) / k+4 (E0),
          slot 0 shared;
  nll     the pool's NLL per token under the lineage's *generation-0* model (plus, once per seed, its val NLL);
  select  scripts/e_select.py in the eval lane's python on a snapshot of the whole <eval_src_commit>:eval tree;
          keeps 2,000; every generation after 0 checks the val-NLL file against generation 0's commit point;
  commit  sha256 of the pool, the NLL files and the selection, written to model/armE/commits/<name>/...json and
          committed to git on this branch before anything trains on the selection;
  train   generation k+1 from scratch on the original corpus plus the selections of generations k-1 and k (sliding
          window of 2), as stream "sel" at 30% of the abc stream (abc 0.21 / sel 0.09 / music_prose 0.2 / general
          0.5), same augmentation, the generation-0 tokenizer; mt-train refuses the data unless every selection in it
          re-hashes to a commit file that is tracked and clean in git (check_arm_e).
Generation G is the outcome: its model, then a fresh unselected 2,000 (slot G for E, G+4 for E0), not unseen; never
selected from. The generation-0 baseline (slot 9, 2,000 per generation-0 model) is drawn by `baseline` only after
eval froze every outcome pool. Pool and selection dirs have unique names (eval's freeze manifests are per dir name).
Every stage is skipped when its output is complete (resume after any interruption, per lineage-generation).
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import sys
import re
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from .corpus import LeakageError, check_canonical_abc, file_sha256, strip_unseen_mark

POOL_N, KEEP, WINDOW, DOSE, GENERATIONS, OUTCOME_N, BASELINE_N = 10_000, 2_000, 2, 0.3, 4, 2_000, 2_000
BASELINE_SLOT = 9
ARME_SEED_BASE = 100_000_000
EXP_SEED_OFFSET = {"main1909": 0, "calib1890": 50_000_000}
CONDITIONS = ("E", "E0")
BASE_MIX = "abc=0.3,music_prose=0.2,general=0.5"


# ---------------------------------------------------------------------------------------------------------- seeds
def slot_seed(exp: str, train_seed: int, slot: int, n: int = POOL_N) -> int:
    """100,000,000 + 50,000,000 (calib1890) + 1,000,000 x train_seed + 10,000 x slot (eval v2 protocol section 12):
    disjoint across lineages and slots, and from phase one and the v2 main runs (all below 50,000,000), for train
    seeds < 50. Slots 10-14 are eval's n-gram lineage pools (eval generates them)."""
    if not 0 <= slot <= 9 or not 0 <= train_seed < 50 or n > 10_000:
        raise ValueError((exp, train_seed, slot, n))
    return ARME_SEED_BASE + EXP_SEED_OFFSET[exp] + 1_000_000 * train_seed + 10_000 * slot


def pool_seed(exp: str, train_seed: int, cond: str, gen: int, pool_n: int = POOL_N) -> int:
    """First sampling seed of generation `gen`'s pool, or of the outcome sample when gen = G (mt-sample uses seed + i):
    slot 0 = generation 0 (shared by E and E0), slot gen for E, gen + 4 for E0 (gen 1-4). The generation-0 baseline is
    slot 9 (slot_seed)."""
    if cond not in CONDITIONS or not 0 <= gen <= 4:
        raise ValueError((exp, train_seed, cond, gen, pool_n))
    return slot_seed(exp, train_seed, 0 if gen == 0 else gen if cond == "E" else gen + 4, pool_n)


def arm_e_mix(base_mix: str = BASE_MIX, dose: float = DOSE) -> str:
    """Split the abc weight: (1 - dose) original scores, dose selections ('sel')."""
    w = {k.strip(): float(v) for k, v in (p.split("=") for p in base_mix.split(",") if p.strip())}
    abc = w.pop("abc")
    out = {"abc": abc * (1 - dose), "sel": abc * dose, **w}
    return ",".join(f"{k}={round(v, 6):g}" for k, v in out.items())


# ---------------------------------------------------------------------------------------------- hashes and commits
def dir_digest(sdir: Path) -> dict:
    """{n_files, sha256}: sha256 over sorted 'name<TAB>sha256' lines of every file in a samples dir."""
    lines = [f"{p.name}\t{file_sha256(p)}" for p in sorted(Path(sdir).iterdir()) if p.is_file()]
    return {"n_files": len(lines), "sha256": hashlib.sha256("\n".join(lines).encode()).hexdigest()}


def commit_record(lineage: dict, gen: int, pool: Path, nll: Path, select: Path, val_nll: Path) -> dict:
    idx = select / "samples" / "index.jsonl"
    return {"lineage": lineage, "generation": gen,
            "val_nll": {"path": str(val_nll.resolve()), "sha256": file_sha256(val_nll)},
            "pool": {"dir": str(pool.resolve()), **dir_digest(pool / "samples"),
                     "index_sha256": file_sha256(pool / "samples" / "index.jsonl")},
            "nll": {"path": str(nll.resolve()), "sha256": file_sha256(nll)},
            "selection": {"dir": str(select.resolve()), **dir_digest(select / "samples"),
                          "index_sha256": file_sha256(idx), "n": sum(1 for x in open(idx) if x.strip()),
                          "selection_json_sha256": file_sha256(select / "selection.json")}}


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=60)


def write_and_commit(rec: dict, path: Path, repo: Path) -> str:
    """Write the commit record and commit only that path (git commit -- <path>). Returns the commit sha."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    tmp.replace(path)
    rel = str(path.resolve().relative_to(repo.resolve()))
    for args in (("add", "--", rel), ("commit", "-q", "-m",
                                       f"model: arm E commit point {rel.split('commits/', 1)[-1]} (pool, NLL and "
                                       f"selection sha256 before the next generation trains)", "--", rel)):
        r = _git(repo, *args)
        if r.returncode != 0:
            raise SystemExit(f"git {args[0]} {rel} failed: {r.stderr.strip()}")
    return _git(repo, "rev-parse", "HEAD").stdout.strip()


def verify_commit(path: Path, repo: Path | None = None) -> dict:
    """The commit file must be tracked and unchanged against HEAD, and everything it lists must re-hash to it."""
    path = Path(path)
    repo = repo or Path(_git(path.parent, "rev-parse", "--show-toplevel").stdout.strip() or ".")
    rel = str(path.resolve().relative_to(repo.resolve()))
    if _git(repo, "ls-files", "--error-unmatch", "--", rel).returncode != 0:
        raise SystemExit(f"arm E commit point {path} is not committed to git; refusing")
    if _git(repo, "diff", "--quiet", "HEAD", "--", rel).returncode != 0:
        raise SystemExit(f"arm E commit point {path} differs from HEAD; refusing")
    rec = json.loads(path.read_text())
    pool, sel = Path(rec["pool"]["dir"]), Path(rec["selection"]["dir"])
    checks = {
        "pool": dir_digest(pool / "samples")["sha256"] == rec["pool"]["sha256"],
        "nll": file_sha256(rec["nll"]["path"]) == rec["nll"]["sha256"],
        "val_nll": file_sha256(rec["val_nll"]["path"]) == rec["val_nll"]["sha256"],
        "selection": dir_digest(sel / "samples")["sha256"] == rec["selection"]["sha256"],
        "selection_json": file_sha256(sel / "selection.json") == rec["selection"]["selection_json_sha256"],
    }
    bad = [k for k, ok in checks.items() if not ok]
    if bad:
        raise SystemExit(f"arm E commit point {path}: {bad} no longer match their committed sha256; refusing")
    return rec


# ------------------------------------------------------------------------------------- data for generation k + 1
def selection_pieces(sel_dir: Path) -> list[tuple[str, str]]:
    """(sample_id, abc) of a selection, in rank order; every piece must be canonical ABC (training data)."""
    sdir = Path(sel_dir) / "samples"
    out = []
    for line in (sdir / "index.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        sid = json.loads(line)["sample_id"]
        abc = strip_unseen_mark((sdir / f"{sid}.abc").read_text(encoding="utf-8"))  # the mark is not training data
        check_canonical_abc(abc, f"{sel_dir}:{sid}")
        out.append((sid, abc))
    return out


def build_gen_data(orig: Path, commits: list[Path], out: Path, repo: Path, dose: float = DOSE,
                   workers: int = 8) -> dict:
    """Data dir for generation k+1: the original streams (symlinked, unchanged) plus a 'sel' stream holding the
    committed selections, tokenized with the original's frozen tokenizer and the same augmentation (its epochs and
    seed; transposed variants sel_e0..e7). meta['arm_e'] records what went in; train.py checks it (check_arm_e)."""
    from .prepare import StreamWriter, _transpose_all, encode_docs
    from .tokenizer import MusicTokenizer
    from .transpose import epoch_shift

    orig, out = Path(orig).resolve(), Path(out)
    meta = json.loads((orig / "meta.json").read_text())
    if meta.get("arm_e"):
        raise SystemExit(f"{orig} is itself an arm E data dir; build from the original corpus data")
    if "sel" in meta["streams"]:
        raise SystemExit(f"{orig} already has a 'sel' stream")
    recs = [verify_commit(c, repo) for c in commits]
    pieces: list[tuple[str, str]] = []
    for r in recs:
        pieces.extend(selection_pieces(Path(r["selection"]["dir"])))
    if not pieces:
        raise SystemExit("no selected pieces to add")
    ids = [sid for sid, _ in pieces]
    if len(set(ids)) != len(ids):
        raise SystemExit("a sample_id appears in two selections of the window")
    tok_path = meta["tokenizer"]["path"]
    if file_sha256(tok_path) != meta["tokenizer"]["sha256"]:
        raise SystemExit(f"tokenizer {tok_path} changed since {orig} was built")
    tok = MusicTokenizer.load(tok_path)
    aug = meta.get("augment") or {}
    epochs, seed = int(aug.get("epochs") or 0), int(aug.get("seed") or 1909)
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted({f for info in meta["streams"].values() for split in ("train", "val")
                     for f in (info.get(split) or {}).get("files", [])}):
        link = out / f
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to(orig / f)
    bodies = [abc for _, abc in pieces]
    budget = meta["block_size"] - 2
    info = {"mode": "abc", "train": {"files": [], "tokens": [], "bytes": [], "chunks": [], "records": len(bodies),
                                     "shifts": None, "cap": None, "keep_prob": 1.0, "chars_available": None,
                                     "records_dropped": 0}}
    failed = 0
    for k in range(epochs) if epochs > 0 else [None]:
        moved = bodies
        if k is not None:
            res = _transpose_all(bodies, [epoch_shift(seed, i, k) for i in range(len(bodies))], workers)
            moved = [b for b, _, _ in res]
            failed += sum(not ok for _, _, ok in res)
        fname = "train_sel.bin" if k is None else f"train_sel_e{k}.bin"
        w = StreamWriter(out / fname)
        docs, nbytes, _ = encode_docs(tok, "abc", moved, budget)
        w.write(docs, nbytes, len(moved))
        w.close()
        for key, v in (("files", fname), ("tokens", w.tokens), ("bytes", w.bytes), ("chunks", w.chunks)):
            info["train"][key].append(v)
    new = dict(meta)
    new["streams"] = {**meta["streams"], "sel": info}
    new["created"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    new["arm_e"] = {
        "source_data": str(orig), "source_meta_sha256": file_sha256(orig / "meta.json"), "dose": dose,
        "mix": arm_e_mix(BASE_MIX, dose), "transpose_failed": failed, "n_pieces": len(bodies),
        "sample_ids_sha256": hashlib.sha256("\n".join(ids).encode()).hexdigest(),
        "commits": [{"path": str(Path(c).resolve()), "sha256": file_sha256(c), "generation": r["generation"],
                     "selection_sha256": r["selection"]["sha256"]} for c, r in zip(commits, recs)],
    }
    tmp = out / "meta.json.tmp"
    tmp.write_text(json.dumps(new, indent=2) + "\n")
    tmp.replace(out / "meta.json")
    return new


def check_arm_e(meta: dict, data_dir: str | Path) -> dict | None:
    """Trainer gate for arm E data (None for ordinary data): the source corpus data is unchanged, every commit point
    is committed and re-hashes, and the selections in it are exactly the ones the commit files list."""
    ae = meta.get("arm_e")
    if not ae:
        if "sel" in meta.get("streams", {}) and not meta.get("mecha"):   # a v3 round's data: mround.check_mecha_data
            raise SystemExit(f"{data_dir} has a 'sel' stream but no arm_e record; only build_gen_data may add one")
        return None
    src = Path(ae["source_data"])
    if file_sha256(src / "meta.json") != ae["source_meta_sha256"]:
        raise SystemExit(f"{data_dir}: source data {src} changed since this arm E data was built; refusing")
    ids = []
    for c in ae["commits"]:
        if file_sha256(c["path"]) != c["sha256"]:
            raise SystemExit(f"{data_dir}: commit file {c['path']} changed since this data was built; refusing")
        rec = verify_commit(Path(c["path"]))
        if rec["selection"]["sha256"] != c["selection_sha256"]:
            raise SystemExit(f"{data_dir}: selection behind {c['path']} differs; refusing")
        ids += [sid for sid, _ in selection_pieces(Path(rec["selection"]["dir"]))]
    if hashlib.sha256("\n".join(ids).encode()).hexdigest() != ae["sample_ids_sha256"]:
        raise SystemExit(f"{data_dir}: the 'sel' stream was not built from the committed selections; refusing")
    return {"commits": len(ae["commits"]), "n_pieces": ae["n_pieces"], "dose": ae["dose"]}


AMENDMENT_FIELDS = ("id", "date", "path", "value", "reason")


def protocol_overlay(prereg: dict, amendments: list[dict]) -> dict:
    """docs/v2/prereg.json overlaid with docs/v2/amendments.json (append-only {id, date, path, value, reason}; path a
    dotted key; entries add or replace in file order), the semantics of eval's mtselect/protocol.py."""
    import copy
    out, seen = copy.deepcopy(prereg), set()
    for a in amendments:
        if set(a) != set(AMENDMENT_FIELDS) or not a["path"] or a["id"] in seen:
            raise SystemExit(f"bad amendment entry {a!r:.120}: needs exactly {AMENDMENT_FIELDS} and a unique id")
        seen.add(a["id"])
        node, keys = out, a["path"].split(".")
        for k in keys[:-1]:
            if not isinstance(node.get(k), dict):
                raise SystemExit(f"amendment {a['id']}: no object at {k!r} in {a['path']}")
            node = node[k]
        node[keys[-1]] = a["value"]
    return out


_ENV_REF = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def expand_env(v, where: str = "config"):
    """v with every ${NAME} in its strings (nested dicts and lists too) replaced by os.environ[NAME]; refuses unset."""
    if isinstance(v, str):
        def sub(m: re.Match) -> str:
            val = os.environ.get(m[1], "")
            if not val:
                raise SystemExit(f"{where}: ${{{m[1]}}} is not set (export {m[1]}=<path> before running the loop)")
            return val
        return _ENV_REF.sub(sub, v)
    if isinstance(v, dict):
        return {k: expand_env(x, where) for k, x in v.items()}
    if isinstance(v, list):
        return [expand_env(x, where) for x in v]
    return v


# ------------------------------------------------------------------------------------------------- orchestrator
@dataclass
class LoopConfig:
    name: str  # run name: run root, commit dir, pool dir prefix and every E0 seed key, e.g. "armE-v2"
    experiments: dict  # exp -> {"data": runs/data/<...>, "train_jsonl": ..., "val_jsonl": ...}
    seeds: list
    train_config: str
    budget_mult: float
    coherence: dict | str  # module:function per experiment ({"main1909": "mtcoh.frozen:coherent_main1909", ...})
    eval_python: str
    eval_src_commit: str  # the eval tree the selector and coherence floors come from: pin a commit sha
    conditions: list = field(default_factory=lambda: list(CONDITIONS))
    generations: int = GENERATIONS  # G: generations 0..G-1 are selected from; G is the outcome
    gen0_runs: dict = field(default_factory=dict)  # exp -> {seed: existing run dir} (scale check: the main runs)
    frozen_dir: str = ""  # eval/frozen of the checkout that holds eval's freeze commits (baseline gate)
    pool_n: int = POOL_N
    keep: int = KEEP
    outcome_n: int = OUTCOME_N
    baseline_n: int = BASELINE_N
    window: int = WINDOW
    dose: float = DOSE
    runs_root: str = "runs"
    commits_root: str = "model/armE/commits"
    device: str = "cuda"
    sample_batch: int = 256
    need_gib: dict = field(default_factory=lambda: {"train": 7, "sample": 8, "score": 8})
    scoped: bool = True  # systemd-run scopes (GPU work 32G / 400% CPU; selection 16G / 800%)
    gpu_rule: bool = True  # wait for the lane's GPU budget before each GPU task
    extra_train_args: list = field(default_factory=list)  # tests only (e.g. a tiny model on CPU)
    coherence_path: list = field(default_factory=list)  # tests only: where a stub coherence module lives
    sample_max_new_tokens: int = 0  # tests only (0 = the pre-registered 2048-token maximum)
    test_mode: bool = False  # tests only: skips the prereg pins, lets e_select run on unpinned data; never "armE-v2"
    path: str = ""  # set by load(): the config file, which must be committed before anything runs

    @classmethod
    def load(cls, path: str | Path) -> "LoopConfig":
        """Reads the committed file; ${NAME} in any string value is replaced from the environment (operational paths
        outside this checkout, e.g. ${MT_DATA_BUILD}, ${MT_EVAL_PY}: no machine path or worktree name is committed,
        director 2026-11-30). An unset or empty NAME is refused."""
        raw = {k: v for k, v in json.loads(Path(path).read_text()).items() if not k.startswith("_")}
        return cls(**expand_env(raw, str(path)), path=str(Path(path).resolve()))

    def coherence_for(self, exp: str) -> str:
        return self.coherence[exp] if isinstance(self.coherence, dict) else self.coherence


class Loop:
    def __init__(self, cfg: LoopConfig, repo: Path, log=print):
        self.cfg, self.repo, self.log = cfg, Path(repo).resolve(), log
        self.root = (self.repo / cfg.runs_root / cfg.name).resolve()
        self.commits = (self.repo / cfg.commits_root / cfg.name).resolve()
        self.model_dir = Path(__file__).resolve().parents[2]
        self.py = sys.executable
        if not all(cfg.coherence_for(e) for e in cfg.experiments):
            raise SystemExit("arm E needs eval's coherence callable per experiment (config 'coherence')")
        if not cfg.budget_mult > 0:
            raise SystemExit("config 'budget_mult' (the 30M best budget from the v2 ladder) is required")
        if not 1 <= cfg.generations <= 4:
            raise SystemExit("generations must be 1-4 (pool_seed slots)")

    # paths: every pool and selection dir has a unique basename (eval/frozen/<basename>.json)
    def seed_dir(self, exp: str, s: int) -> Path:
        return self.root / exp / f"s{s}"

    def tag(self, cond: str, k: int) -> str:
        return "g0" if k == 0 else f"{cond}-outcome" if k == self.cfg.generations else f"{cond}-g{k}"

    def pool_dir(self, exp: str, s: int, cond: str, k: int) -> Path:
        return self.seed_dir(exp, s) / "pools" / f"{self.cfg.name}-{exp}-s{s}-{self.tag(cond, k)}"

    def baseline_dir(self, exp: str, s: int) -> Path:
        return self.seed_dir(exp, s) / "pools" / f"{self.cfg.name}-{exp}-s{s}-g0-baseline"

    def select_dir(self, exp: str, s: int, cond: str, k: int) -> Path:
        return self.seed_dir(exp, s) / "selections" / f"{self.cfg.name}-{exp}-s{s}-{cond}-g{k}-sel"

    def model_run(self, exp: str, s: int, cond: str, k: int) -> Path:
        if k == 0 and str(s) in self.cfg.gen0_runs.get(exp, {}):
            return (self.repo / self.cfg.gen0_runs[exp][str(s)]).resolve()
        return self.seed_dir(exp, s) / "models" / ("g0" if k == 0 else f"{cond}-g{k}")

    def data_dir(self, exp: str, s: int, cond: str, k: int) -> Path:
        return self.seed_dir(exp, s) / "data" / f"{cond}-g{k}"

    def nll_file(self, exp: str, s: int, cond: str, k: int) -> Path:
        return self.seed_dir(exp, s) / "nll" / f"{self.tag(cond, k)}.jsonl"

    def val_nll(self, exp: str, s: int) -> Path:
        return self.seed_dir(exp, s) / "nll" / "g0-val.jsonl"

    def log_file(self, exp: str, s: int, what: str) -> Path:
        return self.seed_dir(exp, s) / "logs" / f"{what}.log"

    def commit_path(self, exp: str, s: int, cond: str, k: int) -> Path:
        return self.commits / f"{exp}-s{s}-{cond}-g{k}.json"

    def gen0_ckpt(self, exp: str, s: int) -> Path:
        return self.model_run(exp, s, "E", 0) / "ckpt" / "best.pt"

    # running things
    def _scope(self, kind: str) -> list[str]:
        if not self.cfg.scoped:
            return []
        mem, cpu = ("16G", "800%") if kind == "select" else ("32G", "400%")
        return ["systemd-run", "--user", "--scope", "-q", "-p", f"MemoryMax={mem}", "-p", f"CPUQuota={cpu}",
                "nice", "-n", "10"]

    def _gpu_cap(self, need: float) -> float:
        if not (self.cfg.gpu_rule and self.cfg.device.startswith("cuda")):
            return float(need)
        from .gpu import launch_budget_gib
        waited = 0
        while (avail := launch_budget_gib()) < need:
            if waited >= 60:
                raise SystemExit(f"GPU budget {avail:.0f} GiB < {need} GiB for 60 min; stopping (ask the owner)")
            self.log(f"waiting for GPU budget ({avail:.0f} GiB, need {need})")
            time.sleep(60)
            waited += 1
        return min(need + 4, avail)

    def run_cmd(self, cmd: list[str], kind: str, log_file: Path) -> None:
        """Run one task (GPU tasks hold runs/.gpu-launch.lock ~2 min after launch, as the bash launchers do, and are
        resumed after exit 75 = the GPU rule tightened)."""
        log_file.parent.mkdir(parents=True, exist_ok=True)
        gpu = kind in ("train", "sample", "score") and self.cfg.device.startswith("cuda")
        while True:
            lock = open(self.repo / "runs" / ".gpu-launch.lock", "w") if gpu else None
            timer = None
            try:
                full = list(cmd)
                if lock:
                    fcntl.flock(lock, fcntl.LOCK_EX)
                    cap = self._gpu_cap(self.cfg.need_gib[kind])
                    full += ["--mem-budget-gib", str(int(cap))]
                self.log(f"{kind}: {' '.join(full)}")
                with open(log_file, "a") as lf:
                    p = subprocess.Popen(self._scope(kind) + full, stdout=lf, stderr=subprocess.STDOUT)
                    if lock:
                        timer = threading.Timer(120, fcntl.flock, (lock, fcntl.LOCK_UN))
                        timer.start()
                    rc = p.wait()
            finally:
                if timer:
                    timer.cancel()
                    timer.join()
                if lock:
                    lock.close()
            if rc == 75:
                self.log(f"{kind}: GPU rule tightened; resuming under the new cap")
                continue
            if rc != 0:
                raise SystemExit(f"{kind} exited {rc}; see {log_file}")
            return

    # stage states
    @staticmethod
    def _complete(run: Path) -> bool:
        f = run / "sessions.jsonl"
        return f.exists() and '"status": "complete"' in f.read_text().strip().splitlines()[-1]

    @staticmethod
    def _rows(f: Path) -> int:
        return sum(1 for x in open(f) if x.strip()) if f.exists() else 0

    def _tracked_clean(self, path: Path) -> bool:
        try:
            rel = str(Path(path).resolve().relative_to(self.repo))
        except ValueError:
            return False
        return _git(self.repo, "ls-files", "--error-unmatch", "--", rel).returncode == 0 and \
            _git(self.repo, "diff", "--quiet", "HEAD", "--", rel).returncode == 0

    def check_config_committed(self) -> None:
        if not self.cfg.path or not self._tracked_clean(Path(self.cfg.path)):
            raise SystemExit(f"arm E config {self.cfg.path or '(none)'} must be committed and unchanged before the "
                             f"loop runs (its name {self.cfg.name!r} is in every seed key)")

    def check_prereg_pins(self) -> dict | None:
        """eval v2 text section 12.2 (SF-8): outside tests, the config must match docs/v2/prereg.json arm_E at its
        eval_src_commit (the manifest-amendment commit, a full sha on main), read as docs/v2/prereg.json overlaid with
        docs/v2/amendments.json (Amendment 1): name, pool_n, keep, dose, window (amendment A1), generations (4; the scale check, with gen0_runs, 3), lineage seeds (20-29; scale
        check 0-2), and no test-only settings."""
        c = self.cfg
        if c.test_mode:
            if c.name == "armE-v2":
                raise SystemExit("test_mode is for tests only; a config named armE-v2 never runs in it")
            return None
        if not re.fullmatch(r"[0-9a-f]{40}", c.eval_src_commit or ""):
            raise SystemExit(f"eval_src_commit must be a full commit sha (the manifest amendment), not "
                             f"{c.eval_src_commit!r}")
        if _git(self.repo, "merge-base", "--is-ancestor", c.eval_src_commit, "refs/heads/main").returncode != 0:
            raise SystemExit(f"eval_src_commit {c.eval_src_commit[:12]} is not on main")
        docs = {}
        for f in ("prereg.json", "amendments.json"):  # read from the commit itself: committed, unchanged bytes
            r = _git(self.repo, "show", f"{c.eval_src_commit}:docs/v2/{f}")
            if r.returncode != 0:
                raise SystemExit(f"docs/v2/{f} is not in {c.eval_src_commit[:12]}: the v2 protocol there is "
                                 f"prereg.json overlaid with amendments.json, and both must be committed")
            docs[f] = json.loads(r.stdout)
        ae = protocol_overlay(docs["prereg.json"], docs["amendments.json"])["arm_E"]
        if "window" not in ae:
            raise SystemExit("the v2 protocol (prereg.json + amendments.json) has no arm_E.window")
        scale = bool(c.gen0_runs)
        want = {"name": ae["config_pins"]["name"], "pool_n": ae["pool_per_generation"], "keep": ae["keep"],
                "dose": ae["dose_abc_stream_share"], "window": ae["window"],
                "generations": ae["scale_check"]["generations"] if scale else ae["generations"],
                "seeds": list(range(ae["scale_check"]["lineages"])) if scale else ae["generation0"]["seeds"],
                "extra_train_args": [], "sample_max_new_tokens": 0, "coherence_path": []}
        got = {k: getattr(c, k) for k in want}
        bad = {k: (got[k], v) for k, v in want.items() if got[k] != v}
        if bad:
            raise SystemExit(f"arm E config differs from docs/v2/prereg.json arm_E at {c.eval_src_commit[:12]} "
                             f"(config, prereg): {bad}")
        return want

    def preflight(self) -> None:
        self.check_config_committed()
        self.check_prereg_pins()

    def eval_src(self) -> Path:
        """Snapshot of the whole <eval_src_commit>:eval tree (git archive; mtcoh reads eval/v2/ next to src/), named
        by the commit sha and reused when present. Returns <snapshot>/eval/src for --eval-src."""
        sha = _git(self.repo, "rev-parse", "--short=12", f"{self.cfg.eval_src_commit}^{{commit}}").stdout.strip()
        if not sha:
            raise SystemExit(f"cannot resolve {self.cfg.eval_src_commit} for the eval snapshot")
        dst = self.root / f"eval@{sha}"
        if not (dst / "eval" / "src" / "mtselect").is_dir():
            tmp = self.root / f".eval@{sha}.tmp"
            shutil.rmtree(tmp, ignore_errors=True)
            tmp.mkdir(parents=True)
            arc = subprocess.run(["git", "-C", str(self.repo), "archive", sha, "eval"], capture_output=True,
                                 check=True).stdout
            subprocess.run(["tar", "-x", "-C", str(tmp)], input=arc, check=True)
            tmp.rename(dst)
        return dst / "eval" / "src"

    def tasks(self, only: set | None = None):
        """(exp, seed, cond, gen, stage) in run order: generation-major, so lineages advance together."""
        G = self.cfg.generations
        for k in range(G + 1):
            for exp in self.cfg.experiments:
                for s in self.cfg.seeds:
                    if only and f"{exp}:{s}" not in only:
                        continue
                    conds = ["E"] if k == 0 else self.cfg.conditions  # generation 0's model/pool/NLL are shared
                    stages = ("data", "train", "outcome") if k == G else ("data", "train", "pool", "nll")
                    for stage in stages:
                        for c in conds:
                            yield exp, s, c, k, stage
                    if k < G:
                        for c in self.cfg.conditions:
                            yield exp, s, c, k, "select"
                            yield exp, s, c, k, "commit"

    def state(self, exp: str, s: int, cond: str, k: int, stage: str) -> str:
        if stage == "data":
            return "n/a" if k == 0 else ("done" if (self.data_dir(exp, s, cond, k) / "meta.json").exists() else "todo")
        if stage == "train":
            return "done" if self._complete(self.model_run(exp, s, cond, k)) else \
                ("missing" if k == 0 and str(s) in self.cfg.gen0_runs.get(exp, {}) else "todo")
        if stage in ("pool", "outcome"):
            n = self.cfg.outcome_n if stage == "outcome" else self.cfg.pool_n
            return "done" if self._rows(self.pool_dir(exp, s, cond, k) / "samples" / "index.jsonl") >= n else "todo"
        if stage == "nll":
            return "done" if self.nll_file(exp, s, cond, k).exists() else "todo"
        if stage == "select":
            return "done" if (self.select_dir(exp, s, cond, k) / "selection.json").exists() else "todo"
        if stage == "commit":
            return "done" if self._tracked_clean(self.commit_path(exp, s, cond, k)) else "todo"
        raise ValueError(stage)

    def _sample(self, exp, s, ck: Path, out: Path, arm: str, n: int, seed: int, unseen: bool) -> None:
        cmd = [self.py, "-m", "mtmodel.sample", "--run", str(out), "--checkpoint", str(ck), "--arm", arm,
               "--n-total", str(n), "--seed", str(seed), "--temperature", "1.0", "--batch",
               str(self.cfg.sample_batch), "--device", self.cfg.device] + (["--unseen"] if unseen else [])
        if self.cfg.sample_max_new_tokens:
            cmd += ["--max-new-tokens", str(self.cfg.sample_max_new_tokens)]
        self.run_cmd(cmd, "sample", self.log_file(exp, s, f"sample-{out.name}"))

    def do(self, exp: str, s: int, cond: str, k: int, stage: str) -> None:
        cfg, ex = self.cfg, self.cfg.experiments[exp]
        if stage == "data":
            window = [self.commit_path(exp, s, cond, j) for j in range(max(0, k - cfg.window), k)]
            build_gen_data(Path(ex["data"]), window, self.data_dir(exp, s, cond, k), self.repo, cfg.dose)
        elif stage == "train":
            if k == 0 and str(s) in cfg.gen0_runs.get(exp, {}):
                raise SystemExit(f"generation-0 run {self.model_run(exp, s, cond, 0)} is not complete")
            data = Path(ex["data"]) if k == 0 else self.data_dir(exp, s, cond, k)
            cmd = [self.py, "-m", "mtmodel.train", "--config", str(self.model_dir / cfg.train_config),
                   "--run", str(self.model_run(exp, s, cond, k)), "--data", str(data), "--seed", str(s),
                   "--budget-mult", str(cfg.budget_mult), *cfg.extra_train_args]
            if k > 0:
                cmd += ["--mix", arm_e_mix(BASE_MIX, cfg.dose), "--budget-abc-streams", "abc,sel"]
            self.run_cmd(cmd, "train", self.log_file(exp, s, f"train-{self.tag(cond, k)}"))
        elif stage in ("pool", "outcome"):
            outcome = stage == "outcome"
            self._sample(exp, s, self.model_run(exp, s, cond, k) / "ckpt" / "best.pt", self.pool_dir(exp, s, cond, k),
                         f"{cond}-outcome" if outcome else (f"{cond}g{k}" if k else "Eg0"),
                         cfg.outcome_n if outcome else cfg.pool_n,
                         pool_seed(exp, s, cond, k, cfg.outcome_n if outcome else cfg.pool_n), unseen=not outcome)
        elif stage == "nll":
            ck = self.gen0_ckpt(exp, s)
            if not self.val_nll(exp, s).exists():
                self._score(exp, s, ck, ex["val_jsonl"], self.val_nll(exp, s))
            self._score(exp, s, ck, str(self.pool_dir(exp, s, cond, k)), self.nll_file(exp, s, cond, k))
        elif stage == "select":
            earlier = [self.select_dir(exp, s, cond, j) for j in range(k)]
            for j in range(k):  # the novelty reference grows only by committed selections
                verify_commit(self.commit_path(exp, s, cond, j), self.repo)
            # every selection but the very first (E, generation 0) checks the val-NLL file against generation 0's
            # commit point: its own lineage's from generation 1 on, E's for E0's generation 0 (eval N-8)
            val_sha = None
            if k > 0 or cond != "E":
                val_sha = verify_commit(self.commit_path(exp, s, cond if k > 0 else "E", 0),
                                        self.repo)["val_nll"]["sha256"]
            self.select(exp, s, cond, self.pool_dir(exp, s, cond, k), self.nll_file(exp, s, cond, k), earlier,
                        f"{cfg.name}-{exp}-s{s}-{cond}-g{k}", self.select_dir(exp, s, cond, k), val_sha)
        elif stage == "commit":
            rec = commit_record({"name": cfg.name, "experiment": exp, "train_seed": s, "condition": cond,
                                 "config_sha256": file_sha256(cfg.path) if cfg.path else None}, k,
                                self.pool_dir(exp, s, cond, k), self.nll_file(exp, s, cond, k),
                                self.select_dir(exp, s, cond, k), self.val_nll(exp, s))
            sha = write_and_commit(rec, self.commit_path(exp, s, cond, k), self.repo)
            self.log(f"commit point {exp} s{s} {cond} g{k}: {sha[:12]}")
        else:
            raise ValueError(stage)

    def select(self, exp: str, s: int, cond: str, pool: Path, nll: Path, earlier: list[Path], seed_key: str,
               out: Path, val_sha: str | None) -> None:
        cfg, ex = self.cfg, self.cfg.experiments[exp]
        tmp = out.with_name(out.name + ".tmp")
        shutil.rmtree(tmp, ignore_errors=True)
        cmd = [cfg.eval_python, "-I", str(self.model_dir / "scripts" / "e_select.py"),
               "--eval-src", str(self.eval_src()), "--model-src", str(self.model_dir / "src"),
               "--pool", str(pool), "--nll", str(nll), "--val-nll", str(self.val_nll(exp, s)),
               "--train", ex["train_jsonl"], "--experiment", exp, "--condition", cond, "--keep", str(cfg.keep),
               "--coherence", cfg.coherence_for(exp), "--seed-key", seed_key, "--out", str(tmp)] \
            + (["--val-nll-sha256", val_sha] if val_sha else ["--first-use"]) \
            + (["--test-unpinned"] if cfg.test_mode else []) \
            + sum((["--lineage-selected", str(d)] for d in earlier), []) \
            + sum((["--coherence-path", d] for d in cfg.coherence_path), [])
        self.run_cmd(cmd, "select", self.log_file(exp, s, f"select-{out.name}"))
        shutil.rmtree(out, ignore_errors=True)
        tmp.rename(out)

    def _score(self, exp: str, s: int, ck: Path, inp: str, out: Path) -> None:
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".jsonl.tmp")
        tmp.unlink(missing_ok=True)
        cmd = [self.py, "-m", "mtmodel.score", "--checkpoint", str(ck), "--input", inp, "--out", str(tmp),
               "--device", self.cfg.device]
        self.run_cmd(cmd, "score", self.log_file(exp, s, f"nll-{out.stem}"))
        tmp.rename(out)

    def run(self, only: set | None = None) -> None:
        self.preflight()
        for t in self.tasks(only):
            st = self.state(*t)
            if st != "done" and st != "n/a":
                self.do(*t)
                if self.state(*t) != "done":
                    raise SystemExit(f"task {t} ran but is not done")

    def plan(self, only: set | None = None) -> list[tuple]:
        return [(*t, self.state(*t)) for t in self.tasks(only)]

    def outcome_pools(self) -> list[Path]:
        G = self.cfg.generations
        return [self.pool_dir(e, s, c, G) for e in self.cfg.experiments for s in self.cfg.seeds
                for c in self.cfg.conditions]

    def check_frozen(self, pools: list[Path]) -> None:
        """Every pool must be frozen by eval (mteval.freezing.check_frozen against cfg.frozen_dir)."""
        if not self.cfg.frozen_dir:
            raise SystemExit("config 'frozen_dir' (eval/frozen of the checkout with eval's freeze commits) is required")
        code = ("import sys; sys.path.insert(0, sys.argv[1]); from mteval.freezing import check_frozen\n"
                "bad = [(p, m) for p in sys.argv[3:] for ok, m, _ in [check_frozen(p, sys.argv[2])] if not ok]\n"
                "print(bad); sys.exit(1 if bad else 0)")
        r = subprocess.run([self.cfg.eval_python, "-I", "-c", code, str(self.eval_src()), self.cfg.frozen_dir,
                            *map(str, pools)], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"not every pool is frozen by eval: {r.stdout.strip() or r.stderr.strip()[-500:]}")

    def baseline(self, only: set | None = None) -> None:
        """Slot 9: a fresh 2,000 from each generation-0 model, only after eval froze every outcome pool."""
        self.preflight()
        self.check_frozen(self.outcome_pools())
        for exp in self.cfg.experiments:
            for s in self.cfg.seeds:
                if only and f"{exp}:{s}" not in only:
                    continue
                out = self.baseline_dir(exp, s)
                if self._rows(out / "samples" / "index.jsonl") >= self.cfg.baseline_n:
                    continue
                self._sample(exp, s, self.gen0_ckpt(exp, s), out, "Eg0-baseline", self.cfg.baseline_n,
                             slot_seed(exp, s, BASELINE_SLOT, self.cfg.baseline_n), unseen=False)

    def extra(self, exp: str, s: int, pool: Path, earlier: list[Path], seed_key: str, out: Path) -> None:
        """Eval's unseen n-gram lineage or held-out analogue pool: NLL under (exp, s)'s generation-0 model, then the
        same selector (condition E) with the given earlier selections as the lineage reference."""
        self.preflight()
        nll = self.seed_dir(exp, s) / "nll" / f"extra-{pool.name}.jsonl"
        if not self.val_nll(exp, s).exists():
            raise SystemExit(f"{self.val_nll(exp, s)} missing: generation 0 of {exp} s{s} has not been scored")
        g0 = verify_commit(self.commit_path(exp, s, "E", 0), self.repo)
        if not nll.exists():
            self._score(exp, s, self.gen0_ckpt(exp, s), str(pool), nll)
        self.select(exp, s, "E", pool, nll, earlier, seed_key, out, g0["val_nll"]["sha256"])


def run_jobs(loop: Loop, jobs: Path) -> int:
    """Eval's handoff list: each line {"experiment", "seed", "pool", "lineage_selected", "seed_key", "out"}. Every
    line is checked before any runs (keys, unique outs and seed keys); finished jobs (out/selection.json) are skipped."""
    rows = [json.loads(x) for x in jobs.read_text().splitlines() if x.strip()]
    need = {"experiment", "seed", "pool", "lineage_selected", "seed_key", "out"}
    for i, r in enumerate(rows, 1):
        if set(r) != need:
            raise SystemExit(f"{jobs}:{i}: keys {sorted(r)} != {sorted(need)}")
    for key in ("out", "seed_key"):
        vals = [r[key] for r in rows]
        if len(set(vals)) != len(vals):
            raise SystemExit(f"{jobs}: duplicate {key} values")
    done = 0
    for r in rows:
        out = Path(r["out"])
        if (out / "selection.json").exists():
            continue
        loop.extra(r["experiment"], int(r["seed"]), Path(r["pool"]), [Path(d) for d in r["lineage_selected"]],
                   r["seed_key"], out)
        done += 1
    return done


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["plan", "run", "verify", "baseline", "extra"])
    ap.add_argument("--config", required=True)
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--only", action="append", help="EXPERIMENT:SEED (repeatable)")
    ap.add_argument("--experiment")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--pool")
    ap.add_argument("--lineage-selected", action="append", default=[])
    ap.add_argument("--seed-key")
    ap.add_argument("--out")
    ap.add_argument("--jobs", help="extra: jsonl of jobs (eval's handoff format)")
    a = ap.parse_args(argv)
    loop = Loop(LoopConfig.load(a.config), Path(a.repo),
                log=lambda m: print(f"{time.strftime('%F %T')} {m}", flush=True))
    only = set(a.only) if a.only else None
    if a.cmd == "plan":
        for t in loop.plan(only):
            print(" ".join(map(str, t)))
    elif a.cmd == "verify":
        for p in sorted(loop.commits.glob("*.json")):
            verify_commit(p, loop.repo)
            print(f"ok {p.name}")
    elif a.cmd == "baseline":
        loop.baseline(only)
    elif a.cmd == "extra" and a.jobs:
        run_jobs(loop, Path(a.jobs))
    elif a.cmd == "extra":
        if not all([a.experiment, a.seed is not None, a.pool, a.seed_key, a.out]):
            raise SystemExit("extra needs --experiment --seed --pool --seed-key --out (and --lineage-selected ...)")
        loop.extra(a.experiment, a.seed, Path(a.pool), [Path(d) for d in a.lineage_selected], a.seed_key,
                   Path(a.out))
    else:
        loop.run(only)


if __name__ == "__main__":
    main()
