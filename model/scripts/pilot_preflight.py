"""v2 pilot preflight (prereg section 3.5): every gate mt-train applies before step 0, on CPU, without a GPU or a run dir.

    model/.venv/bin/python -I model/scripts/pilot_preflight.py --data runs/data/v2-main1909-fulltext \
        --config model/configs/v2-<size>.json --budget-mult <k>

Checks, printing one line each and exiting 1 if any fails:
- the data dir is main1909 (the pilot's experiment) and not arm E data (arme.check_arm_e);
- its tokenizer is the committed frozen v2 tokenizer: sha256 equal to model/tokenizers/v2/SHA256SUMS's
  main1909/tokenizer.json line (and SHA256SUMS verifies);
- the protocol gate (train.check_prereg_frozen with the config's prereg_dir, docs/v2, read as prereg.json overlaid with
  amendments.json) and the pin gate (train.check_data_pinned) pass, and the pin met is the v2 build's
  (data_builds name "v2"), not v1.4.2's;
- the config is token-budget mode with no branches; budget_plan (the arithmetic train() uses) gives the run length.
Prints the plan and the mt-train command for the pilot (train_seed 9). Reads only meta.json, the configs, the frozen
docs and the token streams' sizes; trains nothing.

v2 main runs (prereg 3.4, director 2026-11-27): --experiment main1909|calib1890|control and --seed S run the same gates
for a main run. calib1890 needs calib1890 data and the committed calib1890 tokenizer. The control needs main1909
scores-only data (streams abc only, scores_only true), trains at --mix abc=1 and uses the tokenizer named by
--tokenizer-key (default main1909/tokenizer.json, i.e. the frozen main1909 tokenizer); its plan line also prints the
score tokens, which must equal the main mix's at the same budget.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import sys
from pathlib import Path

import torch

from mtmodel.arme import check_arm_e
from mtmodel.data import Mixture, load_meta
from mtmodel.model import build_model
from mtmodel.train import TrainConfig, budget_plan, check_data_pinned, check_prereg_frozen

PILOT_SEED = 9
EXPERIMENT = "main1909"
EXPERIMENTS = ("main1909", "calib1890", "control")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--budget-mult", type=float, required=True)
    ap.add_argument("--tokenizers", default=str(Path(__file__).resolve().parents[1] / "tokenizers" / "v2"))
    ap.add_argument("--run", default="", help="pilot run dir for the printed command (default runs/v2pilot-...)")
    ap.add_argument("--experiment", default=EXPERIMENT, choices=EXPERIMENTS)
    ap.add_argument("--seed", type=int, default=PILOT_SEED)
    ap.add_argument("--tokenizer-key", default="", help="SHA256SUMS line the data's tokenizer must match "
                    "(default <experiment>/tokenizer.json; the control: main1909/tokenizer.json)")
    a = ap.parse_args(argv)
    control = a.experiment == "control"
    data_exp = "main1909" if control else a.experiment
    tok_key = a.tokenizer_key or f"{data_exp}/tokenizer.json"
    bad: list[str] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        print(f"{'ok  ' if ok else 'FAIL'} {name}{': ' + detail if detail else ''}")
        if not ok:
            bad.append(name)

    meta = load_meta(a.data)
    want_exp = EXPERIMENT if a.experiment == EXPERIMENT and a.seed == PILOT_SEED else data_exp
    check("experiment", meta.get("experiment") == want_exp,
          f"{meta.get('experiment')!r} (" + (f"pilot: {EXPERIMENT})" if a.seed == PILOT_SEED else f"{a.experiment})"))
    if control or meta.get("scores_only"):
        streams = sorted((meta.get("streams") or {}).keys())
        check("scores-only data" if control else "not scores-only data",
              control == (streams == ["abc"] and meta.get("scores_only") is True),
              f"streams {streams}, scores_only {meta.get('scores_only')}")
    try:
        arm_e = check_arm_e(meta, a.data)
        check("not arm E data", arm_e is None, str(arm_e)[:80] if arm_e else "")
    except SystemExit as e:
        check("not arm E data", False, str(e))
    sums = Path(a.tokenizers) / "SHA256SUMS"
    lines = dict(reversed(x.split(None, 1)) for x in sums.read_text().splitlines() if x.strip())
    ver = {name: hashlib.sha256((sums.parent / name).read_bytes()).hexdigest() == sha for name, sha in lines.items()}
    check("SHA256SUMS verifies", all(ver.values()) and bool(ver), f"{sums}: {sum(ver.values())}/{len(ver)} files")
    want = lines.get(tok_key)
    got = (meta.get("tokenizer") or {}).get("sha256")
    check("frozen v2 tokenizer", bool(want) and got == want,
          f"data {str(got)[:12]}, committed {tok_key} {str(want)[:12]}")

    file_cfg = {k: v for k, v in json.loads(Path(a.config).read_text()).items() if not k.startswith("_")}
    names = {f.name for f in dataclasses.fields(TrainConfig)}
    unknown = set(file_cfg) - names
    check("config keys", not unknown, f"unknown {sorted(unknown)}" if unknown else a.config)
    cfg = TrainConfig(**{**{k: v for k, v in file_cfg.items() if k in names},
                         "data": a.data, "run": a.run or "x", "seed": a.seed, "budget_mult": a.budget_mult,
                         **({"mix": "abc=1"} if control else {})})
    check("token-budget mode, no branches", cfg.budget_tpp > 0 and not cfg.branch_mults and not cfg.init_from,
          f"budget_tpp {cfg.budget_tpp}, mult {cfg.budget_mult:g}, branch_mults {cfg.branch_mults!r}")
    check("prereg_dir docs/v2", cfg.prereg_dir.strip("/") == "docs/v2", cfg.prereg_dir)

    preregs: list = []
    try:
        repo = check_prereg_frozen(meta, preregs=preregs, prereg_dir=cfg.prereg_dir)
        check("protocol frozen", bool(repo), f"{repo}; read {[w for w, _ in preregs]}")
        pin = check_data_pinned(meta, a.data, preregs)
        v2 = [b.get("manifest_sha256") for _, p in preregs for b in (p.get("data_builds") or [])
              if (b or {}).get("name") == "v2"]
        check("data pinned to the v2 build", bool(pin) and bool(v2) and pin.get("manifest_sha256") == v2[0],
              f"route {pin and pin.get('route')}, met {str(pin and pin.get('manifest_sha256'))[:12]}, "
              f"v2 pin {str(v2[0] if v2 else None)[:12]}, inputs {pin and pin.get('inputs')}")
    except SystemExit as e:
        check("protocol and pin gates", False, str(e))

    mix = Mixture(cfg.data, meta, "train", cfg.mix, cfg.block_size)
    tps = cfg.micro_batch * cfg.block_size * cfg.grad_accum
    with torch.device("meta"):
        model = build_model(cfg.preset, n_layer=cfg.n_layer, n_head=cfg.n_head, n_embd=cfg.n_embd,
                            vocab_size=meta["tokenizer"]["vocab_size"], block_size=cfg.block_size, dropout=cfg.dropout)
    score_w = sum(mix.weights.get(n.strip(), 0.0) for n in cfg.budget_abc_streams.split(",") if n.strip())
    plan = budget_plan(cfg, model.num_params(), tps, score_w)
    abc_tok = mix.tokens("abc") if "abc" in mix.weights else 0
    abc_epochs = plan["max_steps"] * tps * score_w / abc_tok if abc_tok else float("nan")
    print(f"plan: preset {cfg.preset}, {model.num_params():,} params, {cfg.budget_mult:g}R = {plan['max_steps']:,} steps "
          f"x {tps:,} tokens = {plan['max_steps'] * tps / 1e9:.2f}B tokens, warmup {plan['warmup_steps']}, "
          f"mix {mix.weights}, abc epochs {abc_epochs:.1f}"
          + (f", score tokens {plan['max_steps'] * tps * score_w / 1e9:.4f}B" if control else ""))
    run = a.run or f"runs/v2pilot-v2-main1909-fulltext-{cfg.preset}-{cfg.budget_mult:g}x-s{a.seed}"
    print(f"command: mt-train --run {run} --config {a.config} --budget-mult {cfg.budget_mult:g} --data {a.data} "
          f"--seed {a.seed}{' --mix abc=1' if control else ''} --mem-budget-gib <need+4>")
    print("PILOT PREFLIGHT " + ("PASS" if not bad else "FAIL " + ", ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
