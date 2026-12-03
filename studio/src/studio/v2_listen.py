"""The Listen block's render of one v2 sample (director 2026-12-01: list (a) #1, only if v2's final verdict is the
strongest). Writes studio/site/v2-listen/{render.json, <sample_id>.mp3, <sample_id>.svg}; release holds that folder
until the v2-stage5 entry, which ships with the final report in one export.

What it renders is fixed in advance, with no choice made here:
- the piece: the final report's examples.arms.A.first_by_id[0] (list (a), unselected: the first 10 by sample_id; prereg
  Amendment 2), read from eval/results/v2/samples/<pool>/<sample_id>.abc, the file eval publishes;
- the chain: the one every phase-one sample on the site went through (s100004, list (a) #1 of phase one): page.build_piece
  with no render options, so the score's own tempo (Q:, else 120 to the quarter), the default SoundFont, the room
  reverb, the seeded velocity spread, -23 LUFS; mp3 instead of the pages' opus, because the results page links the file.
  Played with the notes and rhythm as written, at a steady tempo, with no swing or timing changes.

It refuses, and writes nothing, unless report.json's success.A.verdict is the strongest wording (report_v2.v2_verdict:
all of S1-S5 and S6-auto met). Paths in render.json are repository-relative with no leading slash.

  python -m studio.v2_listen [--report eval/results/v2/main1909/report.json] [--out studio/site/v2-listen] [--dry-run]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
REPORT = REPO_ROOT / "eval/results/v2/main1909/report.json"
SAMPLES = REPO_ROOT / "eval/results/v2/samples"
OUT = REPO_ROOT / "studio/site/v2-listen"
STRONGEST = "the model produced post-1909-like music in the sense pre-registered here"  # report_v2.v2_verdict
ARM = "A"
MAX_MP3 = 20_000_000  # release (2026-12-01): mp3 at most 20 MB, svg at most 10 MB
MAX_SVG = 10_000_000
SPEC = "s100004"  # the phase-one chain this render repeats
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.\-]*")


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _rel(p: Path) -> str:
    return p.resolve().relative_to(REPO_ROOT).as_posix()


def pick(report: Path) -> dict:
    """The verdict check and list (a) #1 of arm A: {sample_id, pool, abc, verdict, report_sha256}. Exits otherwise."""
    try:
        raw = report.read_bytes()
        rep = json.loads(raw)
    except (OSError, ValueError) as e:
        raise SystemExit(f"v2-listen: cannot read the final report {report}: {e}")
    verdict = ((rep.get("success") or {}).get(ARM) or {}).get("verdict")
    if verdict != STRONGEST:
        raise SystemExit(f"v2-listen: arm {ARM}'s verdict is {verdict!r}, not the strongest; nothing to render")
    rows = (((rep.get("examples") or {}).get("arms") or {}).get(ARM) or {}).get("first_by_id") or []
    if not rows:
        raise SystemExit(f"v2-listen: {report} has no list (a) for arm {ARM} (examples.arms.{ARM}.first_by_id)")
    r = rows[0]
    sid, pool = str(r.get("sample_id") or ""), str(r.get("pool") or "")
    if not ID.fullmatch(sid) or not ID.fullmatch(pool):
        raise SystemExit(f"v2-listen: list (a) #1 has sample_id {sid!r} and pool {pool!r}; both must be plain names")
    abc = SAMPLES / pool / f"{sid}.abc"
    if not abc.is_file():
        raise SystemExit(f"v2-listen: {_rel(abc) if abc.is_relative_to(REPO_ROOT) else abc} is not in this checkout: "
                         "eval publishes it with the final report")
    if r.get("path") and Path(r["path"]).is_file() and Path(r["path"]).read_bytes() != abc.read_bytes():
        raise SystemExit(f"v2-listen: the published {abc.name} differs from the report's path {r['path']}")
    return {"sample_id": sid, "pool": pool, "abc": abc, "verdict": verdict, "report_sha256": _sha(raw)}


def tempo_marked(text: str) -> bool:
    """A Q: field in the header or inline ([Q:...]): the tempo is the score's; without one the render plays 120."""
    return bool(re.search(r"(?m)^Q:\s*\S|\[Q:[^\]]+\]", text))


def render(report: Path = REPORT, out: Path = OUT, dry_run: bool = False, log=print) -> dict:
    from . import page  # noqa: PLC0415 (verovio and the synth load only when rendering)

    got = pick(report)
    sid, abc = got["sample_id"], got["abc"]
    text = abc.read_text(encoding="utf-8")
    log(f"v2-listen: {got['pool']}/{sid} (list (a) #1, arm {ARM}); verdict: {got['verdict']}")
    if dry_run:
        return {"sample_id": sid, "pool": got["pool"], "dry_run": True}
    # the gallery's loader for a model sample, as for the phase-one ones: read tolerantly (repair.py; every change is
    # listed in render.json's fixes), refusing a sample whose run index has unseen rows
    src = page.source_from_record({"sample_id": sid}, abc.parent)
    p = page.build_piece(src, {"id": sid, "sample_id": sid, "kind": "generated"}, pid=sid, render={}, audio_fmt="mp3",
                         soundfont=None, log=log)
    if not p.audio or not p.svg or p.render.get("unwritable") or p.render.get("error"):
        raise SystemExit(f"v2-listen: {sid} gave no score or no audio ({ {k: p.render.get(k) for k in ('error', 'unwritable')} })")
    mp3, svg = p.audio[0]["data"], p.svg.encode("utf-8")
    if len(mp3) > MAX_MP3 or len(svg) > MAX_SVG:
        raise SystemExit(f"v2-listen: mp3 {len(mp3)} B (max {MAX_MP3}), svg {len(svg)} B (max {MAX_SVG})")
    out.mkdir(parents=True, exist_ok=True)
    fa, fs = out / f"{sid}.mp3", out / f"{sid}.svg"
    fa.write_bytes(mp3)
    fs.write_bytes(svg)
    rec = {"sample_id": sid, "pool": got["pool"], "source_path": _rel(abc), "source_sha256": _sha(abc.read_bytes()),
           "audio_path": _rel(fa), "score_path": _rel(fs), "tempo_marked": tempo_marked(text),
           "quarter_bpm": p.render.get("tempo_bpm"), "engine": p.render.get("engine"),
           "soundfont": p.render.get("soundfont"), "reverb": p.render.get("reverb"), "fixes": p.render.get("fixes", []),
           "loudness": p.audio[0].get("loudness"), "duration_ms": p.duration,
           "sha256": {"audio": _sha(mp3), "score": _sha(svg)},
           "render_spec": SPEC, "played": "the notes and rhythm as written, at a steady tempo, with no swing or timing changes",
           "selection": f"list (a) #1 of arm {ARM}: the final report's examples.arms.{ARM}.first_by_id[0]",
           "report_path": _rel(report), "report_sha256": got["report_sha256"], "verdict": got["verdict"]}
    (out / "render.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    log(f"v2-listen: wrote {_rel(out)}/ ({len(mp3) / 1e6:.2f} MB mp3, {len(svg) / 1e6:.2f} MB svg, "
        f"{p.duration / 1000:.0f} s, {rec['quarter_bpm']} bpm{'' if rec['tempo_marked'] else ' (no Q:, the default)'})")
    return rec


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m studio.v2_listen", description=__doc__.split("\n\n")[0])
    ap.add_argument("--report", type=Path, default=REPORT, help="the final v2 report.json (default %(default)s)")
    ap.add_argument("--out", type=Path, default=OUT, help="the Listen folder (default %(default)s)")
    ap.add_argument("--dry-run", action="store_true", help="check the verdict and the piece, render nothing")
    a = ap.parse_args(argv)
    render(a.report.resolve(), a.out.resolve(), a.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
