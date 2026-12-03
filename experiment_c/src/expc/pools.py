"""Reading Experiment C generation pools with their unseen mark (director, 2026-11-25).

Every C generation is sampled with `mt-sample --unseen`, which writes "%unseen v2-prereg-0.6 <pool>" as the first line
of each sample file so the studio refuses it until C's report is final. The mark is an operational guard, not part of
the sample: iter_pool() strips it, so selection and analysis see exactly the text an unmarked file would give. Files
without the mark (the frozen CPU baseline and null pools) come through unchanged. raw_text() returns the file as written,
so select_c's output keeps the mark.

Knowledge-free: imports only mteval.io (select_c's import set is checked by tests/test_select_c.py).
"""
import dataclasses
import os
import sys
from collections.abc import Iterator
from pathlib import Path

_EVAL_SRC = Path(__file__).resolve().parents[3] / "eval" / "src"
if str(_EVAL_SRC) not in sys.path:
    sys.path.insert(0, str(_EVAL_SRC))

from mteval.io import Item, iter_run  # noqa: E402

UNSEEN_MARK = "%unseen v2-prereg-0.6"  # equal to the vendored mtmodel.sample.UNSEEN_MARK (tests check it)


def strip_unseen_mark(text: str | None) -> str | None:
    """The sample without its first-line unseen mark; unchanged when there is none (as main's mtmodel)."""
    if text is not None and text.startswith(UNSEEN_MARK + " "):
        nl = text.find("\n")
        return "" if nl < 0 else text[nl + 1 :]
    return text


def is_marked(text: str | None) -> bool:
    return text is not None and text.startswith(UNSEEN_MARK + " ")


def iter_pool(run_dir: str) -> Iterator[Item]:
    """mteval.io.iter_run with the unseen mark stripped from each item's text (meta and path unchanged)."""
    for it in iter_run(run_dir):
        yield dataclasses.replace(it, abc=strip_unseen_mark(it.abc))


def raw_text(it: Item) -> str:
    """The sample file exactly as written (mark included), or the item's text when it has no file."""
    if it.path and os.path.exists(it.path):
        with open(it.path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    return it.abc or ""
