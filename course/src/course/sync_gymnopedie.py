"""Score sync for the gymnopedie track (Satie, Gymnopédie No. 1; Kevin MacLeod, piano, 2011, CC BY 3.0; until
2026-11-27 Daria Baiocchi, 2021: her sync is kept as work/colour-and-the-key/gymnopedie/sync-baiocchi.json).

Score: Mutopia no. 37 (score-gymnopedie-mutopia, public domain; typeset by Evin Robertson from a Dover reprint,
LilyPond 2.18.2), 3/4, with a volta repeat and two endings. The studio's LilyPond reader takes a prepared copy,
work/colour-and-the-key/gymnopedie-ly/gymnopedie_1.ly (2026-11-27), with no note, duration or mark changed:
- the named contexts are dropped ("top" and "bottom" were Staffs inside the score's own staves, "middle" a named
  Voice): the reader refuses a staff inside a staff;
- the treble staff holds the tune and the accompaniment as two voices, << \\top \\\\ \\middle >> (the reader merged
  them into one voice and stopped on overlapping notes);
- the bass's inline second voice in each ending, << \\context Voice = "othervoice" {...} e,2. >>, is written
  << {...} \\\\ {e,2.} >> (same notes, same order).
Rendered with the repeat written out (render-score.sh ... --tempo-bpm 72 --instrument piano, studio 705de39): 78 bars,
469 notes, 192.5 s. Checked: the tune in bars 5-9 is the course's own reading (F#5 A5 G5 F#5 C#5 B4 C#5 D5 A4 F#4), the
bass alternates G2 and D2.

Sync: chroma DTW over the whole render, no plan (the repeat is played as written), recording trimmed to the music,
0.0-185.32 s (MEASURE.md). Result for MacLeod (2026-11-27): path cost 0.0906; bar 2 2.27 s (onset 2.38), bar 5 9.33
(9.38), bar 13 28.03 (28.07), bar 32 72.48 (72.52), bar 40 91.21 (chroma 91.2), bar 44 100.49 (100.55), bar 71 163.72
(163.68), bar 78 180.01 (180.05).

    PYTHONPATH=course/src python -m course.sync_gymnopedie      (from the repository root; writes the sync.json)
"""
import subprocess
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parents[2]
D = COURSE / "work/colour-and-the-key/gymnopedie"

if __name__ == "__main__":
    sys.exit(subprocess.call([sys.executable, "-m", "course.align", "--render", str(D / "index/audio-0.ogg"),
                              "--notes", str(D / "index/notes.json"),
                              "--recording", str(COURSE / "assets/raw/upload.wikimedia.org/rec-gymnopedie-macleod.mp3"),
                              "--rec-start", "0.0", "--rec-end", "185.32", "--out", str(D / "sync.json")]))
