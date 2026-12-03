"""The v2 protocol as code reads it: docs/v2/prereg.json overlaid with docs/v2/amendments.json (Amendment 1).

amendments.json is an append-only list of {id, date, path, value, reason}; `path` is a dotted key into prereg.json.
An amendment may add a key or replace a value; entries apply in file order. With `require_committed`, both files must
be tracked by git and unchanged against HEAD (a missing or dirty file is refused). Standard library only.
"""

from __future__ import annotations

import copy
import json
import os
import subprocess

FIELDS = ("id", "date", "path", "value", "reason")


def _committed_unchanged(path: str) -> bool:
    d = os.path.dirname(os.path.abspath(path)) or "."
    tracked = subprocess.run(["git", "-C", d, "ls-files", "--error-unmatch", path], capture_output=True).returncode == 0
    clean = subprocess.run(["git", "-C", d, "diff", "--quiet", "HEAD", "--", path], capture_output=True).returncode == 0
    return tracked and clean


def overlay(prereg: dict, amendments: list[dict]) -> dict:
    out = copy.deepcopy(prereg)
    seen = set()
    for a in amendments:
        if set(a) != set(FIELDS) or not a["path"] or a["id"] in seen:
            raise SystemExit(f"bad amendment entry {a!r:.120}: needs exactly {FIELDS} and a unique id")
        seen.add(a["id"])
        node, keys = out, a["path"].split(".")
        for k in keys[:-1]:
            if not isinstance(node.get(k), dict):
                raise SystemExit(f"amendment {a['id']}: no object at {k!r} in {a['path']}")
            node = node[k]
        node[keys[-1]] = a["value"]
    return out


def load(prereg_path: str, amendments_path: str, require_committed: bool = True) -> dict:
    for p in (prereg_path, amendments_path):
        if not os.path.exists(p):
            raise SystemExit(f"{p} is missing (the v2 protocol is prereg.json overlaid with amendments.json)")
        if require_committed and not _committed_unchanged(p):
            raise SystemExit(f"{p} is not committed unchanged")
    return overlay(json.load(open(prereg_path)), json.load(open(amendments_path)))


def effective(prereg_path: str) -> dict:
    """prereg.json as the code must read it: overlaid with the amendments.json next to it when there is one (the
    frozen prereg.json is never edited; pins such as data_builds and frozen_numbers_sha256 arrive by amendment)."""
    amendments = os.path.join(os.path.dirname(os.path.abspath(prereg_path)), "amendments.json")
    pre = json.load(open(prereg_path))
    return overlay(pre, json.load(open(amendments))) if os.path.exists(amendments) else pre
