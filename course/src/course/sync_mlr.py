"""Score sync for the Maple Leaf Rag track (U.S. Marine Band, Victor 4911, 1906).

Form, read from the recording's own repetition structure (bar-chroma self-similarity: strains 1=4, 2=3, 5=6, steady
2-beat bars of 0.998 s): two beats of introduction, then A B B A C C D, then the final chord. The band plays a whole step
above Joplin's A-flat (B-flat, trio in E-flat), so chroma DTW against the piano score was too noisy to trust; the sync is
beat-level instead: tracked beat 2 + n carries score beat n (227 beats tracked = 2 + 7 x 16 x 2 + 1).

Score: Mutopia no. 23 (public domain, typeset from the 1899 Stark edition), rendered by the studio from maple.ly with
the repeats written out: bar 0 is the eighth-note pickup, then nine 16-bar strains A A B B A C C D D (bars 1-144).
The band plays A and D once (first pass, then the second ending, so the score shows bars 1-15 for A) and repeats B and C.
Note counts (2026-11-24): the written-out render has 2,736 note heads; 2,566 sounding notes once 170 tied
continuations are dropped (the number the studio checks against Mutopia's MIDI); the synced form has 2,154 note heads
(pickup + A B B A C C D, 7 of the 9 written-out strains).

    uv run --project course python -m course.sync_mlr
"""
import json
from pathlib import Path

from .align import beat_sync

COURSE = Path(__file__).resolve().parents[2]
PLAN = "1-15,32-32,33-48,49-64,65-80,81-96,97-112,113-127,144-144"
LABELS = ["A", "B", "B", "A", "C", "C", "D"]
STRAIN_PARTS = [2, 1, 1, 1, 1, 1, 2]   # how many plan parts make up each strain, in order

if __name__ == "__main__":
    r = beat_sync(COURSE / "work/mlr23/index/notes.json", COURSE / "assets/raw/upload.wikimedia.org/rec-mlr-usmb.ogg",
                  PLAN, downbeat_index=2, render_beat_ms=500, start_bpm=117, pickup="0",
                  out=COURSE / "work/mlr23/sync.json")
    secs, k = [], 0
    for lab, n in zip(LABELS, STRAIN_PARTS):
        secs.append([lab, r["sections"][k][0], r["sections"][k + n - 1][1]])
        k += n
    r["strains"] = secs
    r["counts"] = {"note_heads_written_out": 2736, "sounding_written_out": 2566, "note_heads_synced": len(r["notes"]),
                   "note": "2,566 = written-out notes without tied continuations (studio vs Mutopia MIDI); synced = record's form"}
    json.dump(r, open(COURSE / "work/mlr23/sync.json", "w"))
    print(json.dumps({k: v for k, v in r.items() if k in ("ibi_median", "ibi_sd", "score_beats", "tracked_beats", "strains")}))
