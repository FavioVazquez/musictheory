"""v3 mechanism (a), the habituating critic loop (docs/v3/PREREGISTRATION.md 12.2; F1.md M10). Skeleton: config
validation, the round plan, ranking, and the checks on the eval lane's filter output. Running the steps waits for
F2 (the values below) and the agreed filter interface.

Per seed, per round k = 0 .. R-1:
  pool    sample pool_n pieces from G_k with A0 decoding (mtmodel.v3prompts headers drawn by A0's rule, S9;
          mt-sample --refill --batch <pool_batch> --unseen, one invocation)            -> r<k>/pool/
  nll     NLL per token of the pool under C_0 (the round-0 corpus model) and under H_k; C_0 on val_jsonl once per
          seed (arm mode: c_val; B mode: the window's held-back c_train slice, never c_val)
  filter  the eval lane's detector-free filter (6.3 floor, copy check, C_0 NLL <= its val p90, voice bound):
          `python -I -m mtcoh.mecha_filter filter` from main, its sha256 checked against the config
          (filter_on_main; main's commit and the filter's sha256 go into the round record) -> r<k>/survivors.json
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

F2_KEYS = ("pool_n", "keep_n", "dose", "h_rate", "rounds", "g_finetune_tokens", "h_finetune_tokens", "h0", "seeds",
           "pool_seed_base", "pool_batch")
RANKERS = ("h_nll", "shuffle")  # M-a / M-B rank by H_k surprise; L0 keeps a seeded shuffle
CONFIG_KEYS = ("name", "experiment", "prereg_dir", "mode", "ranker", "gen0_checkpoint", "c0_checkpoint", "train_jsonl",
               "val_jsonl", "out_root", "f2", "filter_sha256")
MODES = ("arm", "B")   # a C' arm (M-a, M-B's final run, L0), or one B-tuning run (12.3) on a btune split window
TWIN_NS = "mechanism_a"   # F2 values live at <twin>.mechanism_a.<key>; fixed here, never chosen by a config (audit H2)
B_NS = "design_b"         # in B mode dose / h_rate / rounds come from the B grid instead (12.3)
MAIN_REF = "refs/heads/main"
H0_CHOICES = {"c0": "c0_checkpoint", "gen0": "gen0_checkpoint"}   # H_0 is one of the checked starting models (S2)
FILTER_PATH = "eval/src/mtcoh/mecha_filter.py"  # the eval lane's filter, called from main (director 2026-12-03)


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
                and same(f2["rounds"], b["rounds"])):
            raise ValueError(f"B mode: (dose {f2['dose']}, h_rate {f2['h_rate']}, rounds {f2['rounds']}) is not a "
                             f"setting of the twin's {B_NS} grid")
    if f2["h0"] not in H0_CHOICES:
        raise ValueError(f"h0 must name a checked starting checkpoint, one of {sorted(H0_CHOICES)}, not {f2['h0']!r}")
    if not (isinstance(f2["rounds"], int) and f2["rounds"] >= 1 and isinstance(f2["seeds"], list) and f2["seeds"]):
        raise ValueError("rounds must be an int >= 1 and seeds a non-empty list")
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


def rank(survivors: list[str], h_nll: dict[str, float], keep_n: int, ranker: str, shuffle_seed: int) -> list[str]:
    """The kept ids: the keep_n survivors with the highest H_k NLL per token (ties broken by sample id), or for L0 a
    seeded shuffle of the survivors (random.Random(shuffle_seed)). Fewer survivors than keep_n keeps them all."""
    if ranker == "h_nll":
        missing = [s for s in survivors if s not in h_nll]
        if missing:
            raise ValueError(f"{len(missing)} survivors have no H_k NLL (e.g. {missing[0]})")
        order = sorted(survivors, key=lambda s: (-h_nll[s], s))
    elif ranker == "shuffle":
        order = list(survivors)
        random.Random(shuffle_seed).shuffle(order)
    else:
        raise ValueError(f"unknown ranker {ranker!r}")
    return order[:keep_n]


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


FILTER_ORDER = ("floor", "copy", "c0_nll", "voices")  # 12.2 step 2; each rejected sample carries its first failed check


def check_survivors(survivors_path: Path, inputs: dict, pool_ids: list[str]) -> dict:
    """The eval lane's survivors.json (interface agreed 2026-12-03) must name exactly this round's inputs (including
    pool_manifest_sha256, mteval.freezing.hash_manifest of the pool), carry its thresholds and the sha256s of the
    selection record and voice bound it applied, and partition the pool: survivors (in pool order) plus
    rejected_ids per reason (FILTER_ORDER), with counts that match."""
    s = json.loads(Path(survivors_path).read_text())
    for k in ("filter", "filter_sha256", "eval_commit", "inputs", "val_p90", "thresholds", "selection_record_sha256",
              "survivors", "rejected", "rejected_ids", "n_pool"):
        if k not in s:
            raise ValueError(f"{survivors_path}: lacks {k!r}")
    if s["inputs"] != inputs or "pool_manifest_sha256" not in inputs:
        raise ValueError(f"{survivors_path}: filtered other inputs than this round's")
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


def filter_on_main(repo: Path, expected_sha256: str) -> dict:
    """The round record's filter provenance: main's commit and the filter file's sha256 there. Refused unless the
    filter is on main with exactly the sha256 the config expects (the loop never runs an unmerged or edited filter)."""
    import subprocess
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", MAIN_REF + "^{commit}"], capture_output=True,
                       text=True)
    main_sha = r.stdout.strip()
    if r.returncode != 0 or not main_sha:
        raise ValueError(f"{FILTER_PATH} is not on main (no {MAIN_REF})")
    r = subprocess.run(["git", "-C", str(repo), "show", f"{main_sha}:{FILTER_PATH}"], capture_output=True)
    if r.returncode != 0:
        raise ValueError(f"{FILTER_PATH} is not on main")
    got = hashlib.sha256(r.stdout).hexdigest()
    if got != expected_sha256:
        raise ValueError(f"main's {FILTER_PATH} is {got[:12]}, the config expects {expected_sha256[:12]}")
    # main is resolved once and the bytes hashed are main's at that commit; the loop must run these bytes (an
    # archive of main_sha), not a working tree (audit L2)
    return {"main_commit": main_sha, "filter": FILTER_PATH, "filter_sha256": got}


def plan(cfg: dict) -> list[dict]:
    """Every step of every seed and round, with its output path and whether it is done."""
    f2, out = cfg["f2"], Path(cfg["out_root"]) / cfg["name"]
    steps = []
    for seed in f2["seeds"]:
        sd = out / f"s{seed}"
        steps.append({"seed": seed, "round": None, "step": "val_c0_nll", "out": str(sd / "val_c0_nll.jsonl")})
        for k in range(f2["rounds"]):
            rd = sd / f"r{k}"
            for name, path in (("pool", rd / "pool" / "samples" / "index.jsonl"), ("c0_nll", rd / "c0_nll.jsonl"),
                               ("h_nll", rd / "h_nll.jsonl"), ("filter", rd / "survivors.json"),
                               ("rank", rd / "kept.json"), ("commit", rd / "commit.json"),
                               ("train_g", sd / f"r{k + 1}" / "G" / "ckpt" / "best.pt"),
                               ("train_h", sd / f"r{k + 1}" / "H" / "ckpt" / "best.pt")):
                steps.append({"seed": seed, "round": k, "step": name, "out": str(path)})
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
    print(json.dumps(filter_on_main(Path(a.repo), cfg["filter_sha256"])))
    for s in plan(cfg):
        print(f"plan s{s['seed']} r{s['round']} {s['step']}: {'done' if s['done'] else 'todo'} -> {s['out']}")


if __name__ == "__main__":
    main()
