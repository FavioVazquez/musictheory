"""Record that a prepared data dir stands for a later data build whose files it used are byte-identical.

    python3 -I model/scripts/record_equivalence.py MANIFEST.json DATA_DIR [DATA_DIR ...]

For each DATA_DIR (runs/data/<version>-<experiment>[-scores]) every input in meta.json (stream inputs and the
tokenizer's inputs) must have the same sha256 and size as the entry with the same key in MANIFEST.json; then
DATA_DIR/manifest_<version>_equivalence.json is written (version from the manifest), else nothing is written and the
script exits 1 listing the differing keys. mt-train re-checks these records against the frozen prereg.json pin
(train.check_data_pinned), so a record is a pointer, not a proof by itself. Pure stdlib (runs with -I).
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    man_path = Path(argv[0]).resolve()
    man = json.loads(man_path.read_text())
    version, files, man_sha = man.get("version") or man_path.parent.name, man["files"], sha256(man_path)
    rc = 0
    for d in map(Path, argv[1:]):
        meta = json.loads((d / "meta.json").read_text())
        inputs = [(split, i) for split in ("train", "val") for i in meta["inputs"].get(split, [])]
        inputs += [("tokenizer", i) for i in (meta.get("tokenizer", {}).get("meta", {}).get("inputs") or [])]
        rows, bad = [], []
        for split, i in inputs:
            key = i.get("manifest_key")
            entry = files.get(key or "")
            same = entry is not None and entry.get("sha256") == i["sha256"] and entry.get("bytes", i["bytes"]) == i["bytes"]
            rows.append({"split": split, "key": key, "sha256": i["sha256"],
                         f"{version}_sha256": entry and entry.get("sha256"), "identical": same})
            bad += [] if same else [key or i.get("path")]
        if not inputs or bad:
            print(f"{d}: NOT equivalent to {version} ({man_sha[:12]}): {bad or 'no inputs'}", file=sys.stderr)
            rc = 1
            continue
        out = {"note": f"All inputs of this build are byte-identical in data build {version}, so it stands for "
                       f"{version}; meta.json keeps the manifest it was built from.",
               "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
               f"{version}_manifest": str(man_path), f"{version}_manifest_sha256": man_sha,
               f"{version}_git_head": man.get("git_head"), "inputs": rows}
        target = d.resolve() / f"manifest_{version}_equivalence.json"
        target.write_text(json.dumps(out, indent=2) + "\n")
        print(f"{d}: equivalent to {version} ({man_sha[:12]}), {len(rows)} inputs -> {target}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
