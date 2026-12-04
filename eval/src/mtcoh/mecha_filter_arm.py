"""The arms' mechanism filter entry point: mtcoh.filter_guard's clean-tree check, then mtcoh.mecha_filter's own main,
unchanged (mecha_filter.py is byte-pinned by A7, so the stricter check cannot live in it).

  python -I -m mtcoh.mecha_filter_arm filter --round-dir R --build-dir B [--workers 4] --out R/survivors.json
"""

from __future__ import annotations

import sys

from mtcoh import mecha_filter as mf
from mtcoh.filter_guard import require_clean_trees


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args[:1] == ["filter"]:
        require_clean_trees()
    return mf.main(args)


if __name__ == "__main__":
    raise SystemExit(main())
