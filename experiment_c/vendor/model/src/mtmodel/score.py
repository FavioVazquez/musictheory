"""Per-token NLL of pieces under a model (eval/PREREGISTRATION.md: arm C NLL floor, selection-aware null, held-out
bits per byte).

    # (a) a sample pool or (b) a baseline pool: run dirs in the generations format -> rows {sample_id, nll, ...}
    mt-score --checkpoint runs/R/ckpt/best.pt --input runs/R-armC --out eval/out/nll/R-armC.jsonl
    # (c) corpus splits: jsonl records -> rows {id, nll, ...}
    mt-score --checkpoint runs/R/ckpt/best.pt --input data/build/v1/val.jsonl --out eval/out/nll/R-val.jsonl
    mt-score --checkpoint runs/R/ckpt/best.pt --input data/build/v1/test.jsonl --out eval/out/nll/R-test.jsonl

What is scored: the piece's ABC text as the model sees a score document, `<abc>` + tokens(text) (text records, which
have `text` instead of `abc`, are scored as `<text>` documents; rows carry `mode`). `nll` is the mean
negative log-likelihood in nats per token over the text's tokens, each predicted from `<abc>` and the tokens before
it; `<eos>` is not scored, so pieces that end with or without it compare alike. Pieces longer than the model's context
are scored with a sliding window (stride = half the context; every token scored once with at least half a context
of history). Rows also carry nll_sum, n_tokens, n_bytes (UTF-8 of the text, for bits per byte) and the checkpoint
provenance (path, step, sha256, train_seed). A piece with no text gets nll null.

--strip-prompt (run dirs only) scores only the continuation after the prompt's text, using the stored prompt as
context; unconditional samples are scored whole. Reading anything under eval_only/ or named reference_post* is
refused. The text itself is not judged: this is measurement, not training.
"""

from __future__ import annotations

from . import gpu  # noqa: F401

import argparse
import json
from contextlib import nullcontext
from pathlib import Path

import torch
import torch.nn.functional as F

from .corpus import check_path
from .sample import load_for_inference, strip_unseen_mark  # expc vendor patch (2026-11-25)


def read_items(src: str) -> list[dict]:
    """[{key, id, text, prompt}] from a run dir (index.jsonl + <sample_id>.abc), a samples dir, or a corpus jsonl."""
    p = check_path(src)
    items = []
    if p.is_dir():
        sdir = p / "samples" if (p / "samples" / "index.jsonl").exists() else p
        check_path(sdir / "index.jsonl")
        for line in open(sdir / "index.jsonl", encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            f = sdir / f"{r['sample_id']}.abc"
            text = f.read_text(encoding="utf-8", errors="replace") if f.exists() else ""
            mode = "abc" if f.exists() or r.get("mode", "abc") == "abc" else "text"
            if not f.exists() and (sdir / f"{r['sample_id']}.txt").exists():
                text, mode = (sdir / f"{r['sample_id']}.txt").read_text(encoding="utf-8", errors="replace"), "text"
            text = strip_unseen_mark(text)  # expc vendor patch (2026-11-25): the unseen mark is never scored (as main)
            items.append({"key": "sample_id", "id": r["sample_id"], "text": text, "row": r, "mode": mode})
    else:
        for line in open(p, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            mode = "abc" if r.get("abc") else ("text" if r.get("text") else "abc")
            items.append({"key": "id", "id": str(r.get("id")), "text": r.get("abc") or r.get("text") or "",
                          "row": None, "mode": mode})
    return items


def windows(ids: list[int], first_scored: int, block: int) -> list[tuple[list[int], int, int]]:
    """Split a token list into (window, score_from, score_to) so each target position in [first_scored, len) is
    scored exactly once; targets are window[t+1] for t in [score_from, score_to)."""
    n = len(ids)
    if n <= block:
        return [(ids, max(0, first_scored - 1), n - 1)]
    out, stride = [], block // 2
    start, scored_to = 0, max(0, first_scored - 1)  # target index t+1 ranges over scored positions
    while scored_to < n - 1:
        end = min(start + block, n)
        w = ids[start:end]
        lo = scored_to - start
        out.append((w, lo, len(w) - 1))
        scored_to = max(scored_to, end - 1)
        if end == n:
            break
        start += stride
    return out


@torch.no_grad()
def score_items(model, tok, items: list[dict], device: str, batch_tokens: int = 32768,
                strip_prompt: bool = False) -> list[dict]:
    block = model.cfg.block_size
    autocast = torch.autocast("cuda", dtype=torch.bfloat16) if device.startswith("cuda") else nullcontext()
    acc = [{"nll_sum": 0.0, "n_tokens": 0} for _ in items]
    work = []  # (item index, window ids, score_from, score_to)
    for i, it in enumerate(items):
        if not it["text"]:
            continue
        ids = [tok.mode_ids[it.get("mode", "abc")], *tok.encode(it["text"])]
        first = 1
        if strip_prompt and it["row"] is not None and it["row"].get("prompt_id") is not None:
            # prompt text = what the sampler stored before the continuation; recover its token count
            n_prompt = it["row"].get("n_prompt_tokens")
            if n_prompt:
                first = n_prompt
        for w, lo, hi in windows(ids, first, block):
            if hi > lo:
                work.append((i, w, lo, hi))
    work.sort(key=lambda x: len(x[1]))
    b = 0
    while b < len(work):
        # grow the batch while rows x (longest window so far) fits batch_tokens; work is sorted by length, so sizing
        # by the first (shortest) window let 10k-piece pools with tiny pieces build 16k-row batches of full windows
        e, L = b + 1, len(work[b][1])
        while e < len(work) and (e - b + 1) * max(L, len(work[e][1])) <= batch_tokens:
            L = max(L, len(work[e][1]))
            e += 1
        chunk = work[b:e]
        x = torch.full((len(chunk), L), tok.pad_id, dtype=torch.long)
        mask = torch.zeros((len(chunk), L - 1), dtype=torch.bool)
        for r, (_, w, lo, hi) in enumerate(chunk):
            x[r, : len(w)] = torch.tensor(w)
            mask[r, lo:hi] = True
        x, mask = x.to(device), mask.to(device)
        with autocast:
            logits, _ = model(x[:, :-1], all_logits=True)
        nll = F.cross_entropy(logits.float().transpose(1, 2), x[:, 1:], reduction="none") * mask
        sums, counts = nll.sum(dim=1).tolist(), mask.sum(dim=1).tolist()
        for r, (i, _, _, _) in enumerate(chunk):
            acc[i]["nll_sum"] += sums[r]
            acc[i]["n_tokens"] += int(counts[r])
        b += len(chunk)
    out = []
    for it, a in zip(items, acc, strict=True):
        n = a["n_tokens"]
        out.append({it["key"]: it["id"], "nll": (a["nll_sum"] / n) if n else None, "nll_sum": a["nll_sum"],
                    "n_tokens": n, "n_bytes": len(it["text"].encode("utf-8")), "mode": it.get("mode", "abc")})
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--checkpoint", required=True, help="path to a .pt (e.g. runs/R/ckpt/best.pt)")
    ap.add_argument("--input", required=True, action="append",
                    help="run dir (index.jsonl + .abc) or corpus jsonl; repeatable, rows concatenated in order")
    ap.add_argument("--out", required=True)
    ap.add_argument("--strip-prompt", action="store_true", help="score only continuations of prompted samples")
    ap.add_argument("--batch-tokens", type=int, default=32768)
    ap.add_argument("--tokenizer")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--mem-budget-gib", type=float, default=20.0)
    a = ap.parse_args(argv)
    if a.device.startswith("cuda"):
        gpu.setup_cuda(a.mem_budget_gib)
    model, tok, prov = load_for_inference(Path(a.checkpoint), a.device, a.tokenizer)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    n = 0
    with open(tmp, "w") as f:
        for src in a.input:
            items = read_items(src)
            for row in score_items(model, tok, items, a.device, a.batch_tokens, a.strip_prompt):
                row.update({"source": src, "checkpoint": prov["checkpoint"], "checkpoint_step": prov["checkpoint_step"],
                            "checkpoint_sha256": prov["checkpoint_sha256"], "train_seed": prov["train_seed"],
                            "strip_prompt": a.strip_prompt})
                f.write(json.dumps(row) + "\n")
                n += 1
    tmp.replace(out)
    print(f"scored {n} pieces -> {out}")


if __name__ == "__main__":
    main()
