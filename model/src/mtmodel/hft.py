"""v3 mechanism (a) step 5: H_{k+1} = H_k fine-tuned on round k's kept pieces at rate h (docs/v3/PREREGISTRATION.md
12.2 step 5). Reads only H_k's checkpoint and the round's data dir (mround: the committed kept list's variants).

  stream   mecha.h_stream(lineage_id, k, variants, tokens): each kept piece in one of its variants (the sel stream's
           tokens, mround.h_variants), pieces sorted then shuffled once, the order repeated pass after pass.
  length   K = one pass's tokens (each kept piece once, in its drawn variant); steps = ceil(h * K / step_tokens)
           (mecha.h_tokens, rounded up, at least 1); the fine-tune trains on the stream's first steps * step_tokens.
  rows     each step is step_tokens / block_size consecutive rows of block_size tokens; a row predicts its own next
           tokens (inputs row[:-1], targets row[1:]), so exactly the stream's tokens are trained on, none beyond.
           Disclosed (audit, choice (d)): a row's first token is an input, never a target, so "h = 1.0 sees every
           kept token" holds for tokens as inputs; 1 target in block_size is not predicted.
  chain    H_in must be this lineage's H_k (audit K4): at k = 0 the lineage's H_0 (h0_sha256, the checked gen0
           checkpoint); at k > 0 the hft output of the same lineage at round k - 1. The data must be the same
           lineage's round k.
  optimiser  fresh AdamW (the recipe's betas, weight decay 0.1, the recipe's grad clip), constant LR 1e-4, bf16 on
           the GPU; dropout as the checkpoint's; torch seed from the lineage and round (reasoned: fixed, not tuned).

    python -m mtmodel.hft --h-in r<k>/H/ckpt/latest.pt --data r<k>/data --lineage M-a-s0 --round <k> --h-rate 0.5 \
        --step-tokens 32768 --out r<k+1>/H [--device cuda --mem-budget-gib 20]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from dataclasses import asdict
from pathlib import Path

LR = 1e-4
WEIGHT_DECAY = 0.1


def torch_seed(lineage: str, k: int) -> int:
    return int(hashlib.sha256(f"{lineage}-H-r{k}-torch".encode()).hexdigest()[:8], 16)


def plan_stream(data_dir: Path, lineage: str, k: int, h_rate: float, step_tokens: int) -> dict:
    """The H stream for this round and its record (no torch): checks the round data, draws the variants, sizes K."""
    from .data import load_meta
    from .mecha import h_stream, h_tokens
    from .mround import check_mecha_data, h_variants
    meta = load_meta(data_dir)
    md = check_mecha_data(meta, data_dir)
    if not md:
        raise SystemExit(f"{data_dir} is not a round's data dir (no mecha record)")
    if md["lineage"] != lineage or md["round"] != k:
        raise SystemExit(f"{data_dir} is round {md['round']} of {md['lineage']!r}, not round {k} of {lineage!r}")
    variants = h_variants(Path(data_dir))
    one = h_stream(lineage, k, variants, 1)
    plan = h_tokens(one["pass_tokens"], h_rate, step_tokens)
    st = h_stream(lineage, k, variants, plan["tokens"])
    rec = {"lineage": lineage, "round": k, "h_rate": h_rate, "step_tokens": step_tokens, "K": one["pass_tokens"],
           **plan, "n_pieces": len(variants), "variants_sha256": st["variants_sha256"],
           "order_sha256": hashlib.sha256("\n".join(st["order"]).encode()).hexdigest(),
           "variant_pick_sha256": hashlib.sha256(json.dumps(st["variant"], sort_keys=True).encode()).hexdigest(),
           "stream_sha256": hashlib.sha256(json.dumps(st["stream"]).encode()).hexdigest(),
           "data_meta_sha256": _sha(Path(data_dir) / "meta.json"), "tokenizer_sha256": meta["tokenizer"]["sha256"]}
    return {"stream": st["stream"], "record": rec, "eos_id": meta["tokenizer"]["eos_id"]}


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_h_in(ck: dict, h_in: Path, lineage: str, k: int, h0_sha256: str | None) -> None:
    prev = ck.get("hft")
    if k == 0:
        if prev is not None or not h0_sha256 or _sha(Path(h_in)) != h0_sha256:
            raise SystemExit(f"{h_in} is not this lineage's H_0 (sha256 {str(h0_sha256)[:12]})")
    elif not prev or prev.get("lineage") != lineage or prev.get("round") != k - 1:
        raise SystemExit(f"{h_in} is not {lineage}'s H_{k} (the hft output of round {k - 1})")


def hft(h_in: Path, data_dir: Path, lineage: str, k: int, h_rate: float, step_tokens: int, out: Path,
        device: str = "cuda", mem_budget_gib: float = 20.0, micro_rows: int = 8, h0_sha256: str | None = None) -> dict:
    import torch

    from . import gpu
    from .model import GPT, GPTConfig
    from .train import TrainConfig, atomic_save, forward, make_optimizers

    out = Path(out)
    final = out / "ckpt" / "latest.pt"
    if final.exists():
        raise SystemExit(f"{final} exists: H_{k + 1} is written once")
    ps = plan_stream(Path(data_dir), lineage, k, h_rate, step_tokens)
    ck = torch.load(h_in, map_location="cpu", weights_only=False)
    check_h_in(ck, Path(h_in), lineage, k, h0_sha256)
    if ck["tokenizer"]["sha256"] != ps["record"]["tokenizer_sha256"]:
        raise SystemExit(f"{h_in} was trained with another tokenizer than {data_dir}")
    block = int(ck["model_config"]["block_size"])
    if step_tokens % block or (step_tokens // block) % micro_rows:
        raise SystemExit(f"step_tokens {step_tokens} must be whole micro-batches of {micro_rows} rows of {block}")
    on_cuda = device.startswith("cuda")
    if on_cuda:
        gpu.setup_cuda(mem_budget_gib)
    seed = torch_seed(lineage, k)
    torch.manual_seed(seed)
    model = GPT(GPTConfig(**ck["model_config"])).to(device)
    model.load_state_dict(ck["model"])
    model.train()
    saved = ck["config"]
    cfg = TrainConfig(**{**saved, "optimizer": "adamw", "lr": LR, "weight_decay": WEIGHT_DECAY, "device": device,
                         "attn_mask": saved.get("attn_mask", "causal"), "init_weights": str(h_in)})
    opts = make_optimizers(model, cfg)
    autocast = torch.autocast("cuda", dtype=torch.bfloat16) if on_cuda else torch.autocast("cpu", enabled=False)
    stream = torch.tensor(ps["stream"], dtype=torch.long)
    rows_per_step = step_tokens // block
    steps = ps["record"]["steps"]
    losses, t0 = [], time.time()
    for j in range(steps):
        for o in opts:
            o.zero_grad(set_to_none=True)
        acc = 0.0
        for m in range(rows_per_step // micro_rows):
            lo = (j * rows_per_step + m * micro_rows) * block
            seg = stream[lo:lo + micro_rows * block].view(micro_rows, block).to(device)
            with autocast:
                _, loss = forward(model, seg[:, :-1], seg[:, 1:], cfg, ps["eos_id"])
            (loss / (rows_per_step // micro_rows)).backward()
            acc += loss.item() / (rows_per_step // micro_rows)
        if cfg.grad_clip > 0:
            torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip)
        for o in opts:
            o.step()
        losses.append(acc)
    rec = {**ps["record"], "h_in": str(Path(h_in).resolve()), "h_in_sha256": _sha(Path(h_in)), "torch_seed": seed,
           "lr": LR, "weight_decay": WEIGHT_DECAY, "betas": [cfg.beta1, cfg.beta2], "grad_clip": cfg.grad_clip,
           "rows_per_step": rows_per_step, "block_size": block, "losses": losses, "seconds": time.time() - t0}
    state = {"model": model.state_dict(), "step": steps, "tokens": steps * step_tokens, "best_val": None,
             "select_metric": None, "config": asdict(cfg), "model_config": model.cfg.to_dict(),
             "data_meta_sha256": rec["data_meta_sha256"], "tokenizer": ck["tokenizer"], "hft": rec}
    atomic_save(state, final)
    rec["h_out_sha256"] = _sha(final)
    tmp = out / "hft.json.tmp"
    tmp.write_text(json.dumps(rec, indent=1) + "\n")
    tmp.replace(out / "hft.json")
    return rec


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--h-in", required=True)
    ap.add_argument("--data", required=True, help="the round's data dir (mround.build_round_data)")
    ap.add_argument("--lineage", required=True, help="mecha.lineage_id, e.g. M-a-s0 or B-t1-a3")
    ap.add_argument("--round", type=int, required=True)
    ap.add_argument("--h-rate", type=float, required=True)
    ap.add_argument("--step-tokens", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--mem-budget-gib", type=float, default=20.0)
    ap.add_argument("--h0-sha256", help="round 0: the lineage's H_0 checkpoint sha256 (the checked gen0)")
    a = ap.parse_args(argv)
    rec = hft(Path(a.h_in), Path(a.data), a.lineage, a.round, a.h_rate, a.step_tokens, Path(a.out), a.device,
              a.mem_budget_gib, h0_sha256=a.h0_sha256)
    print(json.dumps({k: rec[k] for k in ("lineage", "round", "K", "steps", "tokens", "h_out_sha256")}))


if __name__ == "__main__":
    main()
