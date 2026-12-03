"""For the course films (2026-11-29): a score re-engraved with the stem fix, with the sync the films light notes by,
[id, on_s, off_s, midi, staff] on the course's own clock. A recording track carries the course's sync.json onto the new
ids (tools/remap_sync.py); a render track takes the new render's own notes, after checking that every note's time,
pitch and staff equal the course's current render (so its audio stays the clock). The stem check must be 0/0.

    uv run python -I tools/reading/films_sync.py NEW_DIR COURSE_WORK_DIR [--render]
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from remap_sync import remap  # noqa: E402

from studio.engrave import stem_problems  # noqa: E402


def main(new: Path, old: Path, render: bool) -> dict:
    nn = json.loads((new / "index/notes.json").read_text(encoding="utf-8"))
    on = json.loads((old / "index/notes.json").read_text(encoding="utf-8"))
    key = lambda r: (r[1], r[2], r[3], r[4])  # noqa: E731
    same = Counter(map(key, nn["notes"])) == Counter(map(key, on["notes"]))
    bars = [m[1:] for m in nn["measures"]] == [m[1:] for m in on["measures"]]
    if render:
        assert same and bars, ("the new render's timing differs from the course's", same, bars)
        sync = {"notes": [[r[0], round(r[1] / 1000, 3), round(r[2] / 1000, 3), r[3], r[4]] for r in nn["notes"]],
                "measures": [[m[0], m[1], round(m[2] / 1000, 3)] for m in nn["measures"]], "clock": "the course's render (its notes.json, ms / 1000)"}
    else:
        sync = remap(on, json.loads((old / "sync.json").read_text(encoding="utf-8")), nn)
        sync["clock"] = "the course's recording sync (its sync.json), carried onto the new ids"
    sp = stem_problems((new / "index/score.svg").read_text(encoding="utf-8"))
    assert sp["layer1_down"] == 0 and sp["layer2_up"] == 0, sp
    sync["stems"] = {k: v for k, v in sp.items() if k != "where"}
    sync["render_timing_equals_course"] = same and bars
    (new / "sync.json").write_text(json.dumps(sync), encoding="utf-8")
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()  # noqa: E731
    return {"dir": str(new), "notes": len(sync["notes"]), "bars": len(sync["measures"]), "timing_same": same and bars,
            "stems": sync["stems"], "score.svg": sha(new / "index/score.svg"), "sync.json": sha(new / "sync.json")}


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1]), Path(sys.argv[2]), "--render" in sys.argv)))
