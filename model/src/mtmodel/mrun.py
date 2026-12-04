"""v3 mechanism (a): the round runner of one lineage (docs/v3/PREREGISTRATION.md 12.2-12.3; the stage 1 plan,
piece 3). A lineage is an arm and seed (M-a, M-B, L0 at s = 0-2) or a B window and setting (t, a). It starts from
G_0 (s1run's checked G_0^s or G_0^t: C_0 = G_0, H_0 = a copy of G_0) and runs R rounds; each step writes its output
once and a rerun resumes at the first missing one. Every heavy step goes through s1run.run_scoped (room, GPU, scope).

  val      C_0's NLL per token on the lineage's val (arms: untransposed c_val; B: window t's g0_val), %v3h lines
           stripped (the score body, 12.2 "NLL")                                         -> val_c0_nll.jsonl
  per round k:
  pool     pool_n samples from G_k, seeds pool_seed(base, f, a, k, i), refill, batch 128, --unseen, X:1  -> r<k>/pool
  c0 / h   NLL per token of the pool under C_0 and H_k (L0: no H)                     -> r<k>/{c0,h}_nll.jsonl
  filter   inputs.json (mecha.filter_inputs); the filter checkout checked (mecha.check_filter_checkout, at the begin
           record's commit of main); the filter run from it (mecha.filter_command); the round record takes the
           entry from the argv that ran, the argv, the interpreter and the entry file's sha256 at execution (H1);
           mecha.check_survivors                                          -> r<k>/{inputs,survivors,round_record}.json
  rank     mecha.rank (H_k NLL; L0: l0_shuffle_key)                                     -> r<k>/kept.json
  commit   every sha256 of the round, kept re-derived from the checked survivors (K6), committed to git under
           model/mecha/commits/v3-stage1/<lineage>/r<k>.json before anything trains          (12.2 step 6)
  data     mround.build_round_data on the lineage's corpus data, G_k checked              -> r<k>/data
  G        mt-train --init-weights G_k: g_finetune_tokens / 262,144 steps, warmup 10%, decay 20%, peak LR 0.1 x the
           recipe's, mix abc = 1 - d / sel = d, train_rng seed 1000 f + k                   -> r<k+1>/G
  H        mtmodel.hft at rate h (not L0); H_0's sha256 is G_0's from the checked G_0 record  -> r<k+1>/H
  final:   outcome 2,000 from G_R at j = 99 (arms: outcomes/<arm>-s<s>; B: the lineage's final pool, D-S1)

    python -m mtmodel.mrun run --arm M-a --seed 0 --build B [--dry-run]     # sandbox off (scopes, GPU, git)
    python -m mtmodel.mrun run --window 1 --setting 3 --build B --split S --stamp ST --btune-config C
    python -m mtmodel.mrun run --arm M-B --seed 0 --build B --b-pick model/btune/picks/<name>.json
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from . import mecha
from .s1run import (GPU_STEP, Settings, _git, _sha, arm_corpus, b_corpus, check_begin, check_g0, draw_once, g0_run,
                    data_dirs, outcome_argv, run_scoped, say)

FILTER_STEP = (4, 16)          # cores, GB of a filter run (4 workers)
COMMITS = "model/mecha/commits/v3-stage1"
LR_FACTOR = 0.1                # step 4: peak LR = 0.1 x the recipe's
WARMUP_FRAC, DECAY_FRAC = 0.1, 0.2


@dataclass
class Lineage:
    cfg: dict
    lid: str
    s: int | None
    t: int | None
    a: int
    f: int
    g0: Path
    g0_record: dict
    corpus: dict
    corpus_data: Path
    val_jsonl: Path
    dir: Path

    @property
    def is_l0(self) -> bool:
        return self.cfg["ranker"] == "shuffle"


def make_lineage(st: Settings, twin: dict, arm: str | None = None, s: int | None = None, t: int | None = None,
                 setting: int | None = None, b_pick: Path | None = None, split: Path | None = None,
                 stamp: Path | None = None, btune_config: Path | None = None) -> Lineage:
    """The lineage's validated mecha config (mecha.validate, mecha.check_inputs) and its checked G_0."""
    a2 = twin["mechanism_a"]
    f2 = {k: a2[k] for k in mecha.F2_KEYS}
    build = Path(st.build)
    base = {"experiment": "c1750", "prereg_dir": "docs/v3", "out_root": str(st.out / "mecha"), "build": str(build)}
    if t is None:
        g0 = g0_run(st, f"s{s}") / "ckpt" / "best.pt"
        corpus = arm_corpus(build, twin)
        cfg = {**base, "name": f"{arm}-s{s}", "mode": "arm", "arm": arm, "ranker": "shuffle" if arm == "L0" else "h_nll",
               "gen0_checkpoint": str(g0), "c0_checkpoint": str(g0), "f2": f2,
               "train_jsonl": str(build / "c1750" / "train.jsonl"), "val_jsonl": str(build / "c1750" / "val.jsonl")}
        if arm == "M-B":
            from .btune import committed_on_main_file
            pk = json.loads(committed_on_main_file(Path(b_pick), st.repo, "the B pick record").read_text())["pick"]
            cfg["f2"] = {**f2, "dose": pk["d"], "h_rate": pk["h"]}
            cfg["b_pick"] = str(b_pick)
        seed, data = s, data_dirs(st)["arm"]
    else:
        b = twin["design_b"]
        grid = [(d, h) for d in sorted(b["d_grid"]) for h in sorted(b["h_grid"])]
        if not (type(setting) is int and 0 <= setting < len(grid)):
            raise SystemExit(f"--setting must be an int in 0..{len(grid) - 1} (audit R2)")
        d, h = grid[setting]
        g0 = g0_run(st, f"b-t{t}") / "ckpt" / "best.pt"
        corpus = b_corpus(Path(split), t, twin)
        cfg = {**base, "name": f"B-t{t}-a{setting}", "mode": "B", "ranker": "h_nll", "window": t,
               "gen0_checkpoint": str(g0), "c0_checkpoint": str(g0),
               "f2": {**f2, "dose": d, "h_rate": h, "rounds": b["rounds"]},
               "train_jsonl": str(Path(split) / f"t{t}" / "g0_train.jsonl"),
               "val_jsonl": str(Path(split) / f"t{t}" / "g0_val.jsonl"),
               "btune_split": str(split), "btune_stamp": str(stamp), "btune_config": str(btune_config)}
        seed, data = 5 + t, data_dirs(st)[f"b{t}"]
    mecha.validate(cfg, twin)
    mecha.check_inputs(cfg, twin, st.repo)
    rec = check_g0(g0.parent.parent, seed, corpus)
    lid = mecha.lineage_id(cfg, s, twin)
    return Lineage(cfg=cfg, lid=lid, s=s, t=t, a=mecha.slot_a(cfg, twin), f=mecha.seed_f(cfg, s), g0=g0,
                   g0_record=rec, corpus=corpus, corpus_data=data, val_jsonl=Path(cfg["val_jsonl"]),
                   dir=st.out / "mecha" / lid)


# ----------------------------------------------------------------------------------------------- paths
def rdir(L: Lineage, k: int) -> Path:
    return L.dir / f"r{k}"


def g_ckpt(L: Lineage, k: int) -> Path:
    return L.g0 if k == 0 else rdir(L, k) / "G" / "ckpt" / "latest.pt"


def h_ckpt(L: Lineage, k: int) -> Path:
    return L.g0 if k == 0 else rdir(L, k) / "H" / "ckpt" / "latest.pt"


def commit_path(st: Settings, L: Lineage, k: int) -> Path:
    return st.repo / st.commit_dir / L.lid / f"r{k}.json"


def rel(st: Settings, p: Path) -> str:
    try:
        return str(Path(p).resolve().relative_to(st.repo.resolve()))
    except ValueError:
        raise SystemExit(f"{p} is not inside the repository; a round's outputs live under its runs/") from None


def _write(path: Path, obj) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")
    tmp.replace(path)


# ----------------------------------------------------------------------------------------------- steps
def score(st: Settings, name: str, ckpt: Path, inp: Path, out: Path) -> Path:
    """mt-score rows plus nll_per_token (= nll, the score body's mean NLL per token) under the key the filter reads."""
    if out.exists():
        return out
    raw = out.with_name(out.stem + ".raw.jsonl")
    if raw.exists():
        raw.unlink()
    run_scoped(st, name, [*st.pyargs(), "-m", "mtmodel.score", "--checkpoint", str(ckpt), "--input", str(inp),
                          "--out", str(raw), "--device", st.device], *GPU_STEP, gpu=True)
    if st.dry_run:
        return out
    rows = [json.loads(x) for x in open(raw) if x.strip()]
    if any(r.get("nll") is None for r in rows):
        raise SystemExit(f"{name}: a piece without an NLL")
    sha = _sha(ckpt)
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_text("".join(json.dumps({**r, "nll_per_token": r["nll"], "checkpoint_sha256": sha}) + "\n" for r in rows))
    tmp.replace(out)
    raw.unlink()
    return out


def val_step(st: Settings, L: Lineage) -> Path:
    """C_0 on the lineage's val, %v3h stripped (12.2 'NLL': the score body; the pick has no headers)."""
    from .prepare import strip_v3h_line
    out = L.dir / "val_c0_nll.jsonl"
    if out.exists():
        return out
    L.dir.mkdir(parents=True, exist_ok=True)
    stripped = L.dir / "val_stripped.jsonl"
    lines = []
    for x in open(L.val_jsonl):
        if x.strip():
            r = json.loads(x)
            r["abc"] = strip_v3h_line(r["abc"])[0]
            lines.append(json.dumps(r) + "\n")
    stripped.write_text("".join(lines))
    _write(L.dir / "val_source.json", {"val": rel(st, L.val_jsonl) if str(L.val_jsonl).startswith(str(st.repo))
                                       else L.val_jsonl.name, "val_sha256": _sha(L.val_jsonl),
                                       "stripped_sha256": _sha(stripped)})
    return score(st, f"{L.lid} val C_0", L.g0, stripped, out)


def pool_range(L: Lineage, k: int) -> tuple[int, int]:
    f2 = L.cfg["f2"]
    return (mecha.pool_seed(f2["pool_seed_base"], L.f, L.a, k, 0),
            mecha.pool_seed(f2["pool_seed_base"], L.f, L.a, k, f2["pool_n"] - 1))


def pool_step(st: Settings, L: Lineage, k: int) -> Path:
    f2 = L.cfg["f2"]
    n, base = f2["pool_n"], f2["pool_seed_base"]
    first = mecha.pool_seed(base, L.f, L.a, k, 0)
    last = mecha.pool_seed(base, L.f, L.a, k, n - 1)
    pool = rdir(L, k) / "pool"
    argv = outcome_argv(st, pool, g_ckpt(L, k), first, n, f"{L.lid}-r{k}", f2["pool_batch"])
    rec = {"kind": "round pool", "lineage": L.lid, "round": k, "f": L.f, "a": L.a, "j": k, "seeds": [first, last],
           "checkpoint_sha256": None if st.dry_run else _sha(g_ckpt(L, k)), "batch": f2["pool_batch"]}
    return draw_once(st, f"{L.lid} r{k} pool", pool, argv, n, rec)


def filter_step(st: Settings, L: Lineage, k: int, prov: dict, fc: dict) -> dict:
    """The eval lane's filter on round k (12.2 step 2), from the begin record's filter checkout."""
    rd = rdir(L, k)
    if (rd / "round_record.json").exists() and (rd / "survivors.json").exists():
        return json.loads((rd / "round_record.json").read_text())
    code, py = filter_paths(st, fc)
    mecha.check_pool_record(rd / "pool", L.cfg["f2"], _sha(st.repo / mecha.SAMPLER_FILE), pool_range(L, k))
    mecha.check_filter_checkout(code, py, prov)
    val = rd / "val_c0_nll.jsonl"           # the filter reads C_0's val NLLs from the round dir: the lineage's, copied
    if not val.exists():
        val.write_bytes((L.dir / "val_c0_nll.jsonl").read_bytes())
    if _sha(val) != _sha(L.dir / "val_c0_nll.jsonl"):
        raise SystemExit(f"{val} is not the lineage's val_c0_nll.jsonl")
    inputs = mecha.filter_inputs(L.cfg, rd, pool_manifest_sha(st, code, py, rd / "pool"))
    tmpd = st.out / "tmp"
    _write(rd / "inputs.json", inputs)
    pyc = Path(tempfile.mkdtemp(prefix="pyc-", dir=tmpd))
    stamp = checkout_stamp(st, L, code) if L.cfg["mode"] == "B" else None
    argv = mecha.filter_command(L.cfg, rd, py, pyc, FILTER_STEP[0], stamp)
    entry = argv[argv.index("-m") + 1]
    entry_sha = _sha(code / mecha.ENTRY_FILES[L.cfg["mode"]])          # read at execution (H1)
    run_scoped(st, f"{L.lid} r{k} filter", argv, *FILTER_STEP, cwd=code)
    shutil.rmtree(pyc, ignore_errors=True)
    rr = {"filter_entry": entry, "filter_entry_sha256": entry_sha, "filter_argv": [str(x) for x in argv],
          "filter_python": str(py), "filter_code_commit": prov["main_commit"], "provenance": prov}
    mecha.check_survivors(rd / "survivors.json", inputs, pool_ids(rd / "pool"), L.cfg["mode"], prov, rr)
    _write(rd / "round_record.json", rr)
    return rr


def checkout_stamp(st: Settings, L: Lineage, code: Path) -> Path:
    """B mode: the filter checkout's own copy of the btune stamp (mecha_filter_b reads the stamp from its own
    repository and checks it there on main). The copy must be committed at the checkout's HEAD with exactly the bytes
    of the stamp this lineage's check_inputs verified (btune.check_stamp in the runner repository)."""
    ours = Path(L.cfg["btune_stamp"])
    relp = rel(st, ours)
    copy = Path(code) / relp
    head = subprocess.run(["git", "-C", str(code), "show", f"HEAD:{relp}"], capture_output=True)
    if head.returncode != 0 or not copy.is_file():
        raise SystemExit(f"the filter checkout has no committed {relp}: it predates the stamp; move the checkout to a "
                         "commit of main that holds it (re-begin)")
    if head.stdout != ours.read_bytes() or copy.read_bytes() != ours.read_bytes():
        raise SystemExit(f"the filter checkout's {relp} is not the stamp check_stamp verified")
    return copy


def pool_manifest_sha(st: Settings, code: Path, py: Path, pool: Path) -> str:
    """The pool's frozen-manifest sha256 (mteval.freezing.hash_manifest) by the filter checkout's own code."""
    tmpd = st.out / "tmp"
    tmpd.mkdir(parents=True, exist_ok=True)
    pyc = Path(tempfile.mkdtemp(prefix="pyc-", dir=tmpd))
    r = subprocess.run([*mecha._no_cache(py, pyc), "-m", "mtcoh.mecha_filter_arm", "pool-sha", "--pool", str(pool)],
                       cwd=code, capture_output=True, text=True)
    shutil.rmtree(pyc)
    if r.returncode != 0 or len(r.stdout.strip()) != 64:
        raise SystemExit(f"{pool}: pool-sha failed: {r.stderr.strip()[-300:]}")
    return r.stdout.strip()


def filter_paths(st: Settings, fc: dict) -> tuple[Path, Path]:
    code, py = Path(fc["path"]), Path(fc["python"])
    return (code, py) if code.is_absolute() else (st.repo / code, st.repo / py)


def pool_ids(pool: Path) -> list[str]:
    return [json.loads(x)["sample_id"] for x in open(pool / "samples" / "index.jsonl") if x.strip()]


def _nll(path: Path) -> dict[str, float]:
    return {json.loads(x)["sample_id"]: float(json.loads(x)["nll_per_token"]) for x in open(path) if x.strip()}


CANONICAL = "canonical"
COMBINED_ORDER = (CANONICAL, *mecha.FILTER_ORDER)


def combine_canonical(pool: Path, s: dict) -> dict:
    """12.2 step 2 (i) applied by the model lane (director's ruling, 2026-12-04): eval's filter covers (ii)-(v); a
    pool sample survives only if eval's filter keeps it AND its ABC is canonical (mtmodel.corpus.check_canonical_abc,
    the %unseen mark stripped). The survivor set is that AND, whatever the order. Counts follow 12.2's order with (i)
    first: a non-canonical piece is charged to 'canonical', any other rejected piece to eval's first reason. Eval's
    raw counts are kept beside the combined ones."""
    from .corpus import LeakageError, check_canonical_abc, strip_unseen_mark
    ids = pool_ids(pool)
    bad = {}
    for sid in ids:
        try:
            text = (pool / "samples" / f"{sid}.abc").read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:   # fail closed, naming the sample (audit note on 9efc221)
            raise SystemExit(f"{pool}: sample {sid} cannot be read for the canonical check ({e})") from None
        try:
            check_canonical_abc(strip_unseen_mark(text), sid)
        except LeakageError as e:
            bad[sid] = str(e).split(": ", 1)[-1][:80]
    rej = {CANONICAL: [x for x in ids if x in bad]}
    rej.update({r: [x for x in s["rejected_ids"].get(r, []) if x not in bad] for r in mecha.FILTER_ORDER})
    surv = [x for x in s["survivors"] if x not in bad]
    if sorted(surv + [x for v in rej.values() for x in v]) != sorted(ids):
        raise SystemExit(f"{pool}: the combined filter does not partition the pool")
    return {"order": list(COMBINED_ORDER), "survivors": surv, "rejected_ids": rej,
            "rejected": {r: len(v) for r, v in rej.items()}, "n_pool": len(ids),
            "eval_rejected": s["rejected"], "eval_survivors_n": len(s["survivors"]),
            "canonical_failed": len(bad), "canonical_failed_why": bad}


def combined_survivors(L: Lineage, k: int, prov: dict, rr: dict) -> dict:
    rd = rdir(L, k)
    inputs = json.loads((rd / "inputs.json").read_text())
    s = mecha.check_survivors(rd / "survivors.json", inputs, pool_ids(rd / "pool"), L.cfg["mode"], prov, rr)
    return combine_canonical(rd / "pool", s)


def kept_ids(L: Lineage, k: int, prov: dict, rr: dict) -> list[str]:
    """rank over the combined survivors (eval's filter AND (i)): H_k NLL (M-a, M-B, B) or L0's seeded shuffle."""
    f2 = L.cfg["f2"]
    rd = rdir(L, k)
    s = combined_survivors(L, k, prov, rr)
    if L.is_l0:
        return mecha.rank(s["survivors"], {}, f2["keep_n"], "shuffle",
                          mecha.l0_shuffle_key(f2["l0_run"], L.cfg["experiment"], L.s, k))
    return mecha.rank(s["survivors"], _nll(rd / "h_nll.jsonl"), f2["keep_n"], "h_nll", 0)


def rank_step(st: Settings, L: Lineage, k: int, prov: dict, rr: dict) -> Path:
    out = rdir(L, k) / "kept.json"
    if out.exists():
        return out
    comb = combined_survivors(L, k, prov, rr)
    _write(rdir(L, k) / "combined.json", comb)
    kept = kept_ids(L, k, prov, rr)
    s = comb
    _write(out, {"lineage": L.lid, "round": k, "ranker": L.cfg["ranker"], "kept": kept,
                 "n_survivors": len(s["survivors"]), "keep_n": L.cfg["f2"]["keep_n"],
                 "shortfall": max(0, L.cfg["f2"]["keep_n"] - len(kept)),
                 "shuffle_key": mecha.l0_shuffle_key(L.cfg["f2"]["l0_run"], L.cfg["experiment"], L.s, k)
                 if L.is_l0 else None})
    return out


def commit_step(st: Settings, L: Lineage, k: int, prov: dict, rr: dict) -> Path:
    """Every sha256 of the round, with kept.json re-derived from the checked survivors first (K6), committed to git
    (only that file) before anything trains on the kept pieces (12.2 step 6)."""
    from .mround import pool_digest
    path = commit_path(st, L, k)
    if path.exists():
        return path
    rd = rdir(L, k)
    kept = json.loads((rd / "kept.json").read_text())["kept"]
    mecha.check_pool_record(rd / "pool", L.cfg["f2"], _sha(st.repo / mecha.SAMPLER_FILE), pool_range(L, k))
    if kept != kept_ids(L, k, prov, rr):
        raise SystemExit(f"{L.lid} r{k}: kept.json is not rank(the checked survivors) (audit K6)")
    if json.loads((rd / "combined.json").read_text()) != combined_survivors(L, k, prov, rr):
        raise SystemExit(f"{L.lid} r{k}: combined.json is not eval's survivors AND (i) (12.2 step 2)")
    files = {n: rd / f for n, f in (("c0_nll", "c0_nll.jsonl"), ("h_nll", "h_nll.jsonl"), ("inputs", "inputs.json"),
                                    ("survivors", "survivors.json"), ("combined", "combined.json"),
                                    ("round_record", "round_record.json"))}
    rec = {"lineage": L.lid, "round": k, "mode": L.cfg["mode"], "arm": L.cfg.get("arm"), "s": L.s, "t": L.t, "a": L.a,
           "f": L.f, "pool": {"dir": rel(st, rd / "pool"), **pool_digest(rd / "pool"),
                              "pool_record_sha256": _sha(rd / "pool" / "pool_record.json")},
           "kept": {"path": rel(st, rd / "kept.json"), "sha256": _sha(rd / "kept.json"), "n": len(kept)},
           "val_c0_nll_sha256": _sha(L.dir / "val_c0_nll.jsonl"),
           **{f"{n}_sha256": _sha(p) for n, p in files.items() if p.exists()},
           "g_k_sha256": _sha(g_ckpt(L, k)), "h_k_sha256": None if L.is_l0 else _sha(h_ckpt(L, k)),
           "filter_counts": {"eval": json.loads((rd / "combined.json").read_text())["eval_rejected"],
                             "combined": json.loads((rd / "combined.json").read_text())["rejected"],
                             "order": list(COMBINED_ORDER)},
           "filter_main_commit": prov["main_commit"], "filter_entry": rr["filter_entry"],
           "filter_entry_sha256": rr["filter_entry_sha256"]}
    path.parent.mkdir(parents=True, exist_ok=True)
    _write(path, rec)
    r = rel(st, path)
    import fcntl
    common = Path(_git(st.repo, "rev-parse", "--git-common-dir").stdout.strip())
    lock = open((common if common.is_absolute() else st.repo / common) / "mt-round-commit.lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)    # lineages running in parallel from one worktree commit one at a time (R3)
    try:
        _commit_one(st, L, k, r)
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()
    return path


def _commit_one(st: Settings, L: Lineage, k: int, r: str) -> None:
    msg = (f"model: M10 DRY RUN round commit {L.lid} r{k} (scratch seeds; discard, never merge)"
           if st.commit_dir == DRY_COMMITS else
           f"model: v3 stage 1 round commit {L.lid} r{k} (pool, NLLs, survivors and kept sha256 before the next "
           f"round trains; 12.2 step 6)")
    for args in (("add", "--", r), ("-c", "gc.auto=0", "commit", "-q", "-m", msg, "--", r)):
        g = _git(st.repo, *args)
        if g.returncode != 0:
            raise SystemExit(f"git {args[0]} {r}: {g.stderr.strip()}")


def data_step(st: Settings, L: Lineage, k: int) -> Path:
    from .mround import build_round_data
    out = rdir(L, k) / "data"
    if (out / "meta.json").exists():
        return out
    build_round_data(L.corpus_data, commit_path(st, L, k), out, st.repo, L.cfg["f2"]["dose"], L.lid, L.corpus,
                     g_ckpt(L, k), workers=4)
    return out


def g_argv(st: Settings, L: Lineage, k: int) -> list[str]:
    recipe = json.loads((st.repo / st.recipe).read_text())
    tps = recipe["micro_batch"] * recipe["block_size"] * recipe["grad_accum"]
    toks = L.cfg["f2"]["g_finetune_tokens"]
    if toks % tps:
        raise SystemExit(f"g_finetune_tokens {toks} is not whole steps of {tps}")
    d = L.cfg["f2"]["dose"]
    from .s1run import pick_recipe
    pr = pick_recipe(st.repo)
    return [*st.pyargs(), "-m", "mtmodel.train", "--config", str(st.repo / st.recipe), "--data", str(rdir(L, k) / "data"),
            "--run", str(rdir(L, k + 1) / "G"), "--init-weights", str(g_ckpt(L, k)), "--budget-tpp", "0",
            "--max-steps", str(toks // tps), "--warmup-frac", str(WARMUP_FRAC), "--warmup-steps", "0",
            "--decay-frac", str(DECAY_FRAC), "--lr", repr(LR_FACTOR * recipe["lr"]), "--mix", f"abc={1 - d:g},sel={d:g}",
            "--seed", str(1000 * L.f + k), "--starts", pr["starts"], "--note-q", str(pr["note_q"]),
            "--keep-fracs", "", "--eval-interval", str(toks // tps), "--device", st.device]


def g_step(st: Settings, L: Lineage, k: int) -> Path:
    run = rdir(L, k + 1) / "G"
    from .s1run import _complete
    if not _complete(run):
        run_scoped(st, f"{L.lid} r{k} G", g_argv(st, L, k), *GPU_STEP, gpu=True)
    if not st.dry_run:
        cfgj = json.loads((run / "config.json").read_text())
        md = cfgj.get("mecha_data") or {}
        if (cfgj.get("init_weights") or {}).get("sha256") != _sha(g_ckpt(L, k)) or md.get("lineage") != L.lid \
                or md.get("round") != k:
            raise SystemExit(f"{run}: not {L.lid}'s G_k fine-tune on round {k}'s data (audit R1)")
    return run / "ckpt" / "latest.pt"


def h_step(st: Settings, L: Lineage, k: int) -> Path | None:
    if L.is_l0:   # H plays no part in L0's selection (12.2 "L0")
        return None
    out = rdir(L, k + 1) / "H"
    if not (out / "hft.json").exists():
        argv = [*st.pyargs(), "-m", "mtmodel.hft", "--h-in", str(h_ckpt(L, k)), "--data", str(rdir(L, k) / "data"),
                "--lineage", L.lid, "--round", str(k), "--h-rate", repr(L.cfg["f2"]["h_rate"]),
                "--step-tokens", str(L.cfg["f2"]["h_step_tokens"]), "--out", str(out), "--device", st.device]
        if k == 0:   # H_0 = G_0: its sha256 from the checked G_0 record, never the command line (audit K4)
            argv += ["--h0-sha256", L.g0_record["best_sha256"]]
        run_scoped(st, f"{L.lid} r{k} H", argv, *GPU_STEP, gpu=True)
    return out / "ckpt" / "latest.pt"


def outcome_step(st: Settings, L: Lineage) -> Path:
    """The outcome: 2,000 from G_R at j = 99 (arms: the arm's outcome; B: the lineage's final pool, D-S1)."""
    f2 = L.cfg["f2"]
    R = f2["rounds"]
    first, last = mecha.outcome_seeds(f2["pool_seed_base"], L.f, L.a)
    pool = st.out / "outcomes" / f"{L.cfg['arm']}-s{L.s}" if L.t is None else L.dir / "final"
    argv = outcome_argv(st, pool, g_ckpt(L, R), first, mecha.OUTCOME_N, f"{L.lid}-final", f2["pool_batch"])
    rec = {"kind": "outcome" if L.t is None else "B final pool", "lineage": L.lid, "f": L.f, "a": L.a, "j": 99,
           "seeds": [first, last], "batch": f2["pool_batch"],
           "checkpoint_sha256": None if st.dry_run else _sha(g_ckpt(L, R))}
    return draw_once(st, f"{L.lid} outcome", pool, argv, mecha.OUTCOME_N, rec)


def run_lineage(st: Settings, L: Lineage, begin: dict, twin: dict, outcome: bool = True) -> None:
    fc = begin["filter_checkout"]
    prov = mecha.filter_on_main(st.repo, twin, commit=fc["commit"])
    say(st, f"{L.lid}: start (G_0 {L.g0_record['best_sha256'][:12]}, filter at {prov['main_commit'][:12]})")
    val_step(st, L)
    for k in range(L.cfg["f2"]["rounds"]):
        rd = rdir(L, k)
        rd.mkdir(parents=True, exist_ok=True)
        pool_step(st, L, k)
        score(st, f"{L.lid} r{k} C_0", L.g0, rd / "pool", rd / "c0_nll.jsonl")
        if not L.is_l0:
            score(st, f"{L.lid} r{k} H_{k}", h_ckpt(L, k), rd / "pool", rd / "h_nll.jsonl")
        if st.dry_run:
            say(st, f"plan {L.lid} r{k}: filter, rank, commit, data, G, H")
            continue
        rr = filter_step(st, L, k, prov, fc)
        rank_step(st, L, k, prov, rr)
        commit_step(st, L, k, prov, rr)
        data_step(st, L, k)
        g_step(st, L, k)
        h_step(st, L, k)
    if not st.dry_run and outcome:
        outcome_step(st, L)
    say(st, f"{L.lid}: done")


# ------------------------------------------------------------------------------ B: predictive drift and the pick
PICK_PATH = "model/btune/picks/v3-stage1.json"


def stripped_next(st: Settings, split: Path, t: int) -> Path:
    """Window t's PD pieces (t<t>/next.jsonl, after the exclusion) with %v3h lines stripped: the score body (12.3 (a))."""
    from .prepare import strip_v3h_line
    out = st.out / "mecha" / f"b-t{t}-next-stripped.jsonl"
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for x in open(Path(split) / f"t{t}" / "next.jsonl"):
        if x.strip():
            r = json.loads(x)
            r["abc"] = strip_v3h_line(r["abc"])[0]
            rows.append(json.dumps(r) + "\n")
    out.write_text("".join(rows))
    return out


def pd_step(st: Settings, L: Lineage, split: Path) -> dict:
    """NLL rows of window t's PD pieces under G_0^t (once per window) and under this lineage's G_R."""
    R = L.cfg["f2"]["rounds"]
    nxt = stripped_next(st, split, L.t)
    g0_nll = score(st, f"B-t{L.t} G_0 next", L.g0, nxt, st.out / "mecha" / f"b-t{L.t}-g0-next-nll.jsonl")
    gr_nll = score(st, f"{L.lid} G_R next", g_ckpt(L, R), nxt, L.dir / "gr-next-nll.jsonl")
    return {"g0_checkpoint": str(L.g0), "g0_nll": str(g0_nll), "gr_checkpoint": str(g_ckpt(L, R)), "gr_nll": str(gr_nll)}


def check_coherence(st: Settings, L: Lineage, coh_path: Path, begin: dict, prov: dict) -> dict:
    """Eval's coherence record of this lineage's final pool (audit B1): the final pool is complete with its frozen
    layout, the record names that pool's frozen-manifest sha256 (computed here by the filter checkout's code) and comes
    from eval code at a commit of main."""
    final = L.dir / "final"
    mecha.check_pool_record(final, L.cfg["f2"], _sha(st.repo / mecha.SAMPLER_FILE),
                            mecha.outcome_seeds(L.cfg["f2"]["pool_seed_base"], L.f, L.a))
    code, py = filter_paths(st, begin["filter_checkout"])
    mecha.check_filter_checkout(code, py, prov)
    want = pool_manifest_sha(st, code, py, final)
    rec = json.loads(Path(coh_path).read_text())
    if rec.get("pool_manifest_sha256") != want:
        raise SystemExit(f"{coh_path}: not the coherence record of {L.lid}'s final pool (pool sha {want[:12]})")
    ec = str(rec.get("eval_commit") or "")
    if not ec or _git(st.repo, "merge-base", "--is-ancestor", ec, "refs/heads/main").returncode != 0:
        raise SystemExit(f"{coh_path}: eval_commit {ec[:12] or None} is not a commit of main")
    return {"final_pool_manifest_sha256": want, "coherence_sha256": _sha(Path(coh_path)), "eval_commit": ec}


def b_pick(st: Settings, twin: dict, split: Path, stamp: Path, btune_config: Path, coherence: dict[str, str],
           begin: dict, out: Path | None = None) -> dict:
    """The B pick (12.3) from files only (btune.gather): the stamp on main, the split re-derived, every setting's PD
    from the NLL rows of G_0^t and G_R, eval's coherence record of each lineage's final pool (coherence[lineage_id]).
    Writes the pick record M-B reads (committed, then merged by the director)."""
    from . import btune
    b = twin["design_b"]
    f2b = btune.validate(json.loads(Path(btune_config).read_text()), twin)["f2"]
    btune.check_stamp(Path(split), Path(stamp), st.repo)
    btune.verify_split(Path(split), Path(btune_config), twin, Path(st.build))
    grid = [(d, h) for d in sorted(b["d_grid"]) for h in sorted(b["h_grid"])]
    prov = mecha.filter_on_main(st.repo, twin, commit=begin["filter_checkout"]["commit"])
    spec, finals = {}, {}
    for a, (d, h) in enumerate(grid):
        key = f"d{d:g}-h{h:g}"
        spec[key] = {}
        for t in range(len(btune.TRANSITIONS)):
            L = make_lineage(st, twin, t=t, setting=a, split=split, stamp=stamp, btune_config=btune_config)
            finals[L.lid] = check_coherence(st, L, Path(coherence[L.lid]), begin, prov)
            files = pd_step(st, L, split)
            tr = json.loads((Path(split) / "splits.json").read_text())["transitions"][t]["t"]
            spec[key][tr] = {**files, "coherence": coherence[L.lid]}
    res = btune.gather(spec, Path(split), f2b)
    picked = btune.pick(res, f2b)
    rec = {"what": "v3 stage 1 design B pick (12.3), from files only (mtmodel.btune.gather / pick)",
           "pick": picked["pick"], "settings": picked["settings"],
           "split_sha256": _sha(Path(split) / "splits.json"), "stamp": {"path": rel(st, stamp), "sha256": _sha(stamp)},
           "config_sha256": _sha(btune_config),
           "inputs": {k: {t: {n: _sha(Path(p)) for n, p in v.items()} for t, v in per.items()} for k, per in spec.items()},
           "final_pools": finals,
           "code_commit": _git(st.repo, "rev-parse", "HEAD").stdout.strip()}
    path = out or st.repo / PICK_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    _write(path, rec)
    return rec


# ------------------------------------------------------------------------------------- the M10 dry run (plan step 2)
DRY_OUT, DRY_COMMITS, DRY_LID = "runs/v3-dryrun", "model/mecha/commits/dryrun", "dryrun-M-a-s0"
DRY_BASE = 900_000_000          # scratch seeds: above every stage 1 range (< 380M) and below the stage 0.5 pools (1.337e9)
STAGE1_SEEDS = (300_000_000, 380_000_000)


def dry_lineage(st: Settings, twin: dict, g0: Path, corpus_data: Path, val_jsonl: Path, pool_n: int = 256,
                keep_n: int = 51, base: int = DRY_BASE) -> Lineage:
    """One scaled-down M-a round to measure the step costs (NLL, filter, data, G and H) before any stage 1 run.
    Discarded: its seeds lie outside every protocol range, its outputs and round commits go to their own dirs (a
    separate worktree branch that is never merged), it draws no outcome, and nothing reads it. The stand-in G_0 is the
    stage 0.5 pick (the same recipe, trained on the same c_train / c_val). The F2 values are the twin's except
    pool_n, keep_n, rounds = 1 and the seed base, so mecha.validate is not run on it (it refuses them, rightly)."""
    lo = mecha.pool_seed(base, 0, 1, 0, 0)
    hi = mecha.pool_seed(base, 0, 1, 0, pool_n - 1)
    if not (hi < 1_337_000_000 and lo >= STAGE1_SEEDS[1]):
        raise SystemExit(f"dry-run seeds {lo}..{hi} overlap a protocol range")
    if st.commit_dir != DRY_COMMITS or st.out.resolve() != (st.repo / DRY_OUT).resolve():   # audit D2
        raise SystemExit(f"the dry run writes to its own out dir ({DRY_OUT}) and commit dir ({DRY_COMMITS}) only")
    branch = _git(st.repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if not branch.endswith("-dryrun"):                                                          # audit D1
        raise SystemExit(f"the dry run commits only on a branch named *-dryrun (never merged), not {branch!r}")
    a2 = twin["mechanism_a"]
    f2 = {**{k: a2[k] for k in mecha.F2_KEYS}, "pool_n": pool_n, "keep_n": keep_n, "rounds": 1, "pool_seed_base": base}
    corpus = arm_corpus(Path(st.build), twin)
    rec = {"best_sha256": _sha(g0)}
    from .btune import checkpoint_inputs
    ci = checkpoint_inputs(g0)
    if {"train": ci["train"], "val": ci["val"]} != {"train": corpus["train"], "val": corpus["val"]}:
        raise SystemExit(f"{g0} was not trained on the pinned c1750 train / val")
    cfg = {"name": DRY_LID, "experiment": "c1750", "prereg_dir": "docs/v3", "mode": "arm", "arm": "M-a",
           "ranker": "h_nll", "f2": f2, "build": str(st.build), "val_jsonl": str(val_jsonl),
           "gen0_checkpoint": str(g0), "c0_checkpoint": str(g0)}
    return Lineage(cfg=cfg, lid=DRY_LID, s=0, t=None, a=1, f=0, g0=g0, g0_record=rec, corpus=corpus,
                   corpus_data=corpus_data, val_jsonl=val_jsonl, dir=st.out / "mecha" / DRY_LID)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "b-pick", "dryrun"])
    ap.add_argument("--g0", help="dryrun: the stand-in G_0 (the stage 0.5 pick's best.pt)")
    ap.add_argument("--g0-data", help="dryrun: the data dir the stand-in G_0 was trained on")
    ap.add_argument("--coherence", help="b-pick: JSON {lineage_id: eval's coherence record of its final pool}")
    ap.add_argument("--arm", choices=list(mecha.LOOP_ARMS))
    ap.add_argument("--seed", type=int)
    ap.add_argument("--window", type=int)
    ap.add_argument("--setting", type=int)
    ap.add_argument("--b-pick")
    ap.add_argument("--split")
    ap.add_argument("--stamp")
    ap.add_argument("--btune-config")
    ap.add_argument("--build", required=True)
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", default="runs/v3-stage1", help="dryrun: must be runs/v3-dryrun")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    from .btune import check_repo
    from .protocol import effective
    repo = check_repo(Path(a.repo))
    twin = effective(repo)
    begin = check_begin(repo)
    out = Path(a.out) if Path(a.out).is_absolute() else repo / a.out
    st = Settings(repo=repo, out=out, build=Path(a.build), dry_run=a.dry_run)
    from .s1run import check_build, check_interpreters, check_model_python
    check_model_python(st)
    check_interpreters(st, begin)
    check_build(begin, st.build)
    if a.cmd == "dryrun":
        st.commit_dir = DRY_COMMITS
        L = dry_lineage(st, twin, Path(a.g0), Path(a.g0_data), Path(st.build) / "c1750" / "val.jsonl")
        run_lineage(st, L, begin, twin, outcome=False)
        return
    if a.cmd == "b-pick":
        coh = json.loads(Path(a.coherence).read_text())
        rec = b_pick(st, twin, Path(a.split), Path(a.stamp), Path(a.btune_config), coh, begin)
        print(json.dumps(rec["pick"]))
        return
    if (a.arm is None) == (a.window is None):
        raise SystemExit("give --arm (with --seed) or --window (with --setting)")
    L = make_lineage(st, twin, arm=a.arm, s=a.seed, t=a.window, setting=a.setting,
                     b_pick=Path(a.b_pick) if a.b_pick else None, split=Path(a.split) if a.split else None,
                     stamp=Path(a.stamp) if a.stamp else None,
                     btune_config=Path(a.btune_config) if a.btune_config else None)
    run_lineage(st, L, begin, twin)


if __name__ == "__main__":
    main()
