"""Carry a verified sync onto a fresh engraving of the same score (2026-11-29: the stem fix re-engraves every two-voice
LilyPond score, and Verovio's note ids change, while the sound and timing do not).

Each note of the old render's notes.json is matched to the new one with the same staff and pitch at the same render
time (within 100 ms: a rolled chord moves by tens of ms), and each bar to the new bar at the same position. Then every
row of the old sync.json keeps its times and takes the new id: a sync in a recording's own form (Stars and Stripes:
3,525 rows for 2,540 written notes, some played twice, some not at all) is carried row for row. Every other key of the
sync is kept. Fails if any note or bar is left unmatched, or if a sync row names an id the old render does not have.

    uv run python -I tools/remap_sync.py OLD/notes.json OLD/sync.json NEW/notes.json NEW/sync.json
"""
import json
import sys


def id_maps(old_notes: dict, new_notes: dict) -> tuple[dict, dict]:
    by_key: dict = {}
    for r in sorted(old_notes["notes"], key=lambda r: (r[4], r[3], r[1])):
        by_key.setdefault((r[4], r[3]), []).append(r)
    nmap = {}
    for r in sorted(new_notes["notes"], key=lambda r: (r[4], r[3], r[1])):
        cands = by_key.get((r[4], r[3]), [])
        k = next((i for i, o in enumerate(cands) if abs(o[1] - r[1]) <= 100), None)
        if k is None:
            raise SystemExit(f"no old note for {r}")
        o = cands.pop(k)
        if o[0] in nmap and nmap[o[0]] != r[0]:
            raise SystemExit(f"old id {o[0]} matched twice")
        nmap[o[0]] = r[0]
    left = sum(len(v) for v in by_key.values())
    if left:
        raise SystemExit(f"{left} old notes not matched")
    om, nm = old_notes["measures"], new_notes["measures"]
    if [m[1] for m in om] != [m[1] for m in nm]:
        raise SystemExit("the bars differ")
    mmap = {}
    for o, n in zip(om, nm):
        if mmap.get(o[0], n[0]) != n[0]:
            raise SystemExit(f"bar id {o[0]} maps to two new bars")
        mmap[o[0]] = n[0]
    return nmap, mmap


def remap(old_notes: dict, old_sync: dict, new_notes: dict) -> dict:
    nmap, mmap = id_maps(old_notes, new_notes)
    res = dict(old_sync)
    try:
        res["notes"] = [[nmap[r[0]], *r[1:]] for r in old_sync["notes"]]
        res["measures"] = [[mmap[m[0]], *m[1:]] for m in old_sync["measures"]]
    except KeyError as e:
        raise SystemExit(f"the sync names {e}, which the old render does not have")
    res["remapped"] = "ids matched by staff, pitch and render time to the earlier engraving (tools/remap_sync.py); times unchanged"
    return res


if __name__ == "__main__":
    a, b, c, d = sys.argv[1:5]
    res = remap(json.load(open(a)), json.load(open(b)), json.load(open(c)))
    json.dump(res, open(d, "w"))
    print(f"{d}: {len(res['notes'])} notes, {len(res['measures'])} bars")
