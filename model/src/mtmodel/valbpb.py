"""v3 stage 0.5 validation BPB (docs/v3/PREREGISTRATION.md 3.2 "Validation loss"; F1.md M5).

abc val BPB on untransposed c_val, document by document, the same documents for every model:
- the `%v3h` line (line 2, corpus.is_v3h_at) is masked: its tokens are never scored and its bytes are not counted.
  A header run scores each document as built (the header conditions what follows); a no-header run (data prepared
  with mt-prepare --strip-v3h) scores it without the line. Which one a checkpoint is comes from its own data
  meta.json ("v3h"), never from a hand flag (audit of db46266). Both score the same body tokens, since the
  tokenizer's pre-tokens never cross whitespace (tokenizer.PRETOKENIZE_PATTERN), and divide by the same body bytes;
- every other token is scored, as in v2's streams: each token after the <abc> mode token, <eos> included;
- a document longer than the model's context is scored with a sliding window of that context, stride = context / 2:
  the first window scores all its tokens, each later one only the tokens no earlier window scored, so every token
  counts once, with up to context / 2 tokens of left context.

BPB = sum of scored token NLLs (nats) / ln 2 / body UTF-8 bytes (the document without the masked line and without
the special tokens).

    python -m mtmodel.valbpb --checkpoint runs/<run>/ckpt/best.pt --val <build>/c1750/val.jsonl --experiment c1750 \\
        --out runs/<run>/val_bpb.json
"""

from __future__ import annotations

from . import gpu  # noqa: F401  (allocator and compile-cache env before torch loads)

import argparse
import json
import math
import time
from contextlib import nullcontext
from pathlib import Path

import torch
import torch.nn.functional as F

from .corpus import file_sha256, is_v3h_at, iter_records
from .model import GPT
from .tokenizer import MusicTokenizer


def masked_doc(tok: MusicTokenizer, abc: str, header: bool) -> tuple[list[int], list[bool], int]:
    """(token ids incl. <abc> and <eos>, scored-target mask per id, body bytes) for one score. header=False drops the
    %v3h line from the text first; header=True keeps it in the input and masks its tokens (and its newline)."""
    lines = abc.split("\n")
    span = None
    if is_v3h_at(lines, 1):
        start = len(lines[0]) + 1
        span = (start, start + len(lines[1]) + 1)  # the line and its newline
        if not header:
            abc = abc[: span[0]] + abc[span[1]:]
            span = None
    enc = tok.tok.encode(abc, add_special_tokens=False)
    ids = [tok.mode_ids["abc"], *enc.ids, tok.eos_id]
    scored = [False]  # the <abc> token is input only
    for a, b in enc.offsets:
        scored.append(span is None or b <= span[0] or a >= span[1])
    scored.append(True)  # <eos>
    body = abc if span is None else abc[: span[0]] + abc[span[1]:]
    return ids, scored, len(body.encode("utf-8"))


@torch.no_grad()
def doc_nll(model: GPT, ids: list[int], scored: list[bool], ctx: int, device: str) -> tuple[float, int]:
    """(sum of NLLs in nats over scored targets, number scored) for one document; sliding windows past ctx."""
    autocast = torch.autocast("cuda", dtype=torch.bfloat16) if device.startswith("cuda") else nullcontext()
    x_all = torch.tensor(ids, dtype=torch.long, device=device)
    want = torch.tensor(scored, dtype=torch.bool, device=device)
    n, stride = len(ids), max(1, ctx // 2)
    total, count, done, s = 0.0, 0, 1, 0  # targets 1 .. done-1 are scored; s = the window's first input position
    while True:
        e = min(n, s + ctx + 1)  # inputs ids[s : e-1] (at most ctx), targets ids[s+1 : e]
        with autocast:
            logits, _ = model(x_all[None, s : e - 1], all_logits=True)
        nll = F.cross_entropy(logits[0].float(), x_all[s + 1 : e], reduction="none")
        keep = want[s + 1 : e].clone()
        keep[: max(0, done - (s + 1))] = False  # scored by an earlier window
        total += float(nll[keep].double().sum())
        count += int(keep.sum())
        done = e
        if e == n:
            break
        s += stride
    return total, count


def val_bpb(model: GPT, tok: MusicTokenizer, docs: list[str], header: bool, device: str,
            ctx: int | None = None) -> dict:
    ctx = ctx or model.cfg.block_size
    model.eval()
    nats = nbytes = scored = tokens = 0
    for abc in docs:
        ids, mask, b = masked_doc(tok, abc, header)
        s, c = doc_nll(model, ids, mask, ctx, device)
        nats += s
        scored += c
        nbytes += b
        tokens += len(ids)
    return {"bpb": nats / math.log(2) / nbytes, "nats": nats, "bytes": nbytes, "scored_tokens": scored,
            "tokens": tokens, "docs": len(docs), "ctx": ctx, "stride": max(1, ctx // 2), "header": header}


def headers_stripped(data_dir: str | None) -> bool:
    """True if the checkpoint's data was prepared with --strip-v3h (meta.json "v3h"); SystemExit without a meta."""
    meta = Path(data_dir or "") / "meta.json"
    if not data_dir or not meta.is_file():
        raise SystemExit(f"cannot read the checkpoint's data meta.json ({data_dir!r}) to tell a header run from a "
                         "no-header run")
    return bool((json.loads(meta.read_text()).get("v3h") or {}).get("stripped"))


def main(argv: list[str] | None = None) -> None:
    from .sample import load_for_inference

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--val", required=True, help="untransposed val split (e.g. <build>/c1750/val.jsonl)")
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--tokenizer", help="defaults to the path recorded in the checkpoint")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--mem-budget-gib", type=float, default=20.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.device.startswith("cuda"):
        gpu.setup_cuda(a.mem_budget_gib)
    model, tok, prov = load_for_inference(Path(a.checkpoint), a.device, a.tokenizer)
    header = not headers_stripped(prov.get("data"))
    docs = [r["abc"] for r in iter_records([a.val], a.experiment) if r.get("abc")]
    t0 = time.time()
    res = val_bpb(model, tok, docs, header, a.device)
    res.update({"checkpoint": prov.get("checkpoint"), "checkpoint_sha256": prov.get("checkpoint_sha256"),
                "val": a.val, "val_sha256": file_sha256(a.val), "experiment": a.experiment,
                "seconds": time.time() - t0})
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(a.out).with_suffix(".tmp")
    tmp.write_text(json.dumps(res, indent=1) + "\n")
    tmp.replace(a.out)
    print(json.dumps({k: res[k] for k in ("bpb", "docs", "scored_tokens", "bytes", "ctx")}))


if __name__ == "__main__":
    main()
