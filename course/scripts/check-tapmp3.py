"""Q-TAPMP3 (week 1): every tap sprite MP3 a built tree ships (media/ID.tap.mp3) matches its sprite (the plate's
content/reading/basics/plates/ID.tap.ogg) within 0.25 dB on every note's attack (course.taplevel).
    .venv/bin/python -I scripts/check-tapmp3.py OUT_DIR...      exit 1 on a finding"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from course import taplevel  # noqa: E402

PLATES = Path(__file__).resolve().parent.parent / "content" / "reading" / "basics" / "plates"
bad = n = notes = 0
seen = set()
for out in map(Path, sys.argv[1:]):
    for mp3 in sorted(out.rglob("*.tap.mp3")):
        pid = mp3.name[: -len(".tap.mp3")]
        ogg, js = PLATES / f"{pid}.tap.ogg", PLATES / f"{pid}.json"
        if not ogg.exists():
            print(f"FAIL {mp3}: no sprite {ogg.name}"); bad += 1; continue
        key = (pid, mp3.read_bytes().__hash__())
        if key in seen:
            continue
        seen.add(key)
        tap = json.loads(js.read_text())["tap"]
        ds = taplevel.note_db(ogg, mp3, tap)
        n += 1; notes += len(ds)
        p = [f"{nid} {d:+.2f} dB" for nid, d in ds if abs(d) > taplevel.LIMIT_DB]
        if p:
            bad += 1
            print(f"FAIL {mp3.relative_to(out)}: {len(p)} of {len(ds)} notes off the sprite by more than {taplevel.LIMIT_DB} dB: {'; '.join(p[:6])}")
print(f"Q-TAPMP3: {n} tap MP3(s), {notes} note(s), {bad} finding(s)")
sys.exit(1 if bad or not n else 0)
