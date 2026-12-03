"""Parse-only scan of piece lengths (no features): per source, the longest bar and the piece length in quarter notes,
as scored (prompt bars dropped). Used to set the per-piece length cap in mteval.extract (training_facts.json,
implementation note `piece_length_cap`). Usage (4-core scope): uv run python scripts/length_scan.py OUT.jsonl SRC...
where SRC is a run dir or a corpus .jsonl."""
import json
import multiprocessing as mp
import sys

from mteval.extract import scored_piece
from mteval.io import iter_any


def one(item):
    try:
        p = scored_piece(item)
        mb = max((b.length for b in p.bars), default=0)
        return item.id, float(mb), float(p.end)
    except Exception as e:  # noqa: BLE001
        return item.id, None, f"{type(e).__name__}"


if __name__ == "__main__":
    out, srcs = sys.argv[1], sys.argv[2:]
    with open(out, "w") as fh, mp.get_context("fork").Pool(4) as pool:
        for src in srcs:
            items = list(iter_any(src))
            res = pool.map(one, items, chunksize=32)
            ok = [r for r in res if r[1] is not None]
            top = sorted(ok, key=lambda r: -r[1])[:5]
            rec = {"src": src, "n": len(res), "parse_fail": len(res) - len(ok),
                   "max_bar_q": max((r[1] for r in ok), default=None),
                   "max_piece_q": max((r[2] for r in ok), default=None),
                   "n_bar_gt_64q": sum(r[1] > 64 for r in ok), "n_bar_gt_1024q": sum(r[1] > 1024 for r in ok),
                   "n_piece_gt_4096q": sum(r[2] > 4096 for r in ok), "n_piece_gt_65536q": sum(r[2] > 65536 for r in ok),
                   "top_bars": top}
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            print(src.rsplit("/", 1)[-1], rec["n"], rec["max_bar_q"], rec["max_piece_q"], rec["n_bar_gt_1024q"],
                  rec["n_piece_gt_65536q"], flush=True)
