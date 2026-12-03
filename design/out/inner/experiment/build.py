"""Builds the Experiment landing still (design lane mock, 2026-11-24).

Run:  python3 -I design/out/inner/experiment/build.py
Reads template.html next to this file and writes index.html. Every drawing comes from data:
  - the stars and the histogram: the corpus years and note counts (release/.../explore/atlas-data.js);
  - the rules roll: Solace (Joplin, 1909; Mutopia no. 482, public domain), the hero's line/15.json;
  - the model's roll and the player strip: the hero's line/16.json (its notes, and its Verovio engraving).
"""
import json, math, os, re, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
REPO = os.path.abspath(os.path.join(DESIGN, "..", "..", "..", ".."))  # .../favio/musictheory
ATLAS = os.path.join(REPO, "release", "out", "musictheory", "site", "explore", "atlas-data.js")
LINE = os.path.join(DESIGN, "out", "_b_c9bd54f", "site", "hero", "public", "data", "line")


def rnd(seed, i):
    """Deterministic 0..1 from a seed string and an index (so the still rebuilds identically)."""
    h = hashlib.blake2b(f"{seed}:{i}".encode(), digest_size=8).digest()
    return int.from_bytes(h, "big") / 2**64


def load_atlas():
    s = open(ATLAS, encoding="utf-8").read()
    return json.loads(s[s.index("{"): s.rindex("}") + 1])["points"]


STAR_Y = os.environ.get("STAR_Y", "notes")
Y0, Y1 = 1500, 1910  # the shared time axis of screens 1 and 2: 1500 at the left edge, the bar at 1910


def stars(p):
    """15,044 points: x = year (jittered inside its year), y = length in notes (log). Three size classes by voices."""
    paths = {0: [], 1: [], 2: []}
    lo, hi = math.log(7), math.log(22447)
    for i, (yr, n, v, my) in enumerate(zip(p["year"], p["notes"], p["voices"], p["y"])):
        x = (yr - Y0 + rnd("x", i)) / (Y1 - Y0) * 1000
        if STAR_Y == "map":
            y = 20 + my / 0.968 * 960
        else:
            y = 1000 - (math.log(n) - lo) / (hi - lo) * 960 - 20 + (rnd("y", i) - 0.5) * 8
        k = 0 if v <= 2 else (1 if v <= 5 else 2)
        paths[k].append(f"M{x:.0f} {y:.0f}h0")
    return paths


def histogram(p):
    dec = {}
    for yr in p["year"]:
        d = yr // 10 * 10
        dec[d] = dec.get(d, 0) + 1
    cen = {}
    for yr in p["year"]:
        c = yr // 100 * 100
        cen[c] = cen.get(c, 0) + 1
    mx = max(dec.values())
    bars = []
    for d in range(1500, 1910, 10):
        c = dec.get(d, 0)
        x = (d - Y0) / (Y1 - Y0) * 1000
        w = 10 / (Y1 - Y0) * 1000
        h = c / mx * 200
        bars.append(f'<rect x="{x + w * 0.22:.2f}" y="{200 - h:.2f}" width="{w * 0.56:.2f}" height="{h:.2f}"><title>{d}s: {c:,}</title></rect>')
    return "\n".join(bars), dec, cen, mx


def roll_slots(notes, t0, t1, pxs, plo, phi, band_h, inset=4, min_w=3.0, slot_h=3.0):
    """Slots for notes whose onset is in [t0, t1): x from onset (px per second), y from pitch (high at the top)."""
    out = []
    for nid, on, off, pitch, staff in notes:
        if not (t0 <= on < t1):
            continue
        x = (on - t0) / 1000 * pxs
        w = max((off - on) / 1000 * pxs - 2.0, min_w)
        y = inset + (phi - pitch) / (phi - plo) * (band_h - 2 * inset - slot_h)
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{slot_h:.1f}"/>')
    return "\n".join(out)


def torn_edge(seed, height, steps=26, amp=3.2):
    """A clip-path polygon for a roll whose right end is torn (1 to 3 px lip), seeded by the piece id."""
    pts = ["0 0"]
    for i in range(steps + 1):
        y = height * i / steps
        dx = amp * (0.35 + 0.65 * rnd(seed, i))
        pts.append(f"calc(100% - {dx:.1f}px) {100 * i / steps:.2f}%")
    pts.append("0 100%")
    return "polygon(" + ", ".join(pts) + ")"


T_NOW = 5000          # the shared now-line, in ms from the start of each piece (bar 3 of both)
SPAN = 16250          # the shared time axis: the sample's length; Solace's opening is cut to the same span


def chain_slots(notes, t0, t1, pxs, plo, phi, band_h, hole=3.4, step=6.2, inset=6):
    """Solace on the rules roll as a real roll cuts it: each note a chain of small square holes along its length."""
    out = []
    for nid, on, off, pitch, staff in notes:
        if not (t0 <= on < t1):
            continue
        x0 = (on - t0) / 1000 * pxs
        length = max((off - on) / 1000 * pxs - step * 0.6, hole)
        y = inset + (phi - pitch) / (phi - plo) * (band_h - 2 * inset - hole)
        n = max(1, int(length // step) + 1)
        out.extend(f'<rect x="{x0 + k * step:.1f}" y="{y:.1f}" width="{hole}" height="{hole}"/>' for k in range(n))
    return "".join(out)


def note_xs(d):
    """Onset (ms) -> notehead x in the engraving's outer viewBox units, read from the Verovio SVG itself."""
    s = d["svg"]
    iw = float(re.search(r'<svg class="definition-scale"[^>]*viewBox="0 0 (\d+)', s).group(1))
    mx = float(re.search(r'page-margin" transform="translate\((\d+)', s).group(1))
    k = d["vb"][0] / iw
    by_on = {}
    for nid, on, off, pitch, staff in d["notes"]:
        m = re.search(r'data-id="%s"[^>]*class="note[^"]*"' % nid, s)
        t = re.search(r"translate\((-?\d+(?:\.\d+)?), ", s[m.end():])
        x = (mx + float(t.group(1))) * k
        by_on[on] = min(by_on.get(on, 1e9), x)
    return sorted(by_on.items())


def x_at(pairs, t, head_w):
    """The x of time t in an engraving: linear between note onsets, centred on the notehead."""
    for (t0, x0), (t1, x1) in zip(pairs, pairs[1:]):
        if t0 <= t < t1:
            return x0 + (x1 - x0) * (t - t0) / (t1 - t0) + head_w / 2
    return pairs[-1][1] + head_w / 2


def sounding(notes, t):
    return [n for n in notes if n[1] <= t < n[2]]


def engraving(d, cls, lit=()):
    """A Verovio engraving from the hero's data, restyled by CSS. Notes sounding at the now-line get 'lit vN'."""
    s = d["svg"]
    s = re.sub(r"<style.*?</style>", "", s, flags=re.S)
    s = re.sub(r"<desc>.*?</desc>", "", s, flags=re.S)
    s = re.sub(r"\s*<title[^>]*>.*?</title>", "", s, flags=re.S)
    defs = re.search(r"<defs>.*?</defs>", s, re.S).group(0)
    inner = s[s.index('<svg class="definition-scale"'): s.rindex("</svg>")]
    inner = inner.replace(' color="black"', "").replace(' font-family="Times, serif"', "")
    for nid, staff in lit:
        inner = re.sub(r'(data-id="%s"[^>]*class=")note"' % nid, r'\1note lit v%d"' % staff, inner)
    inner = re.sub(r">\s+<", "><", inner)
    defs = re.sub(r">\s+<", "><", defs)
    w, h = d["vb"]
    return f'<svg class="eng {cls}" viewBox="0 0 {w} {h}" overflow="visible" aria-hidden="true">{defs}{inner}</svg>'


def data_roll(notes, plo, phi, h, cls_ink, model=False, inset=8, slot_h=3.2):
    """Pitch against time on the shared axis (viewBox x in units of 10 ms). Voices are ink except at the now-line."""
    out = []
    for nid, on, off, pitch, staff in notes:
        if on >= SPAN:
            continue
        x = on / 10
        w = max(min(off, SPAN) / 10 - x - 4, 6)
        y = inset + (phi - pitch) / (phi - plo) * (h - 2 * inset - slot_h)
        lit = on <= T_NOW < off
        c = ("m" if model else f"v{staff}") + (" lit" if lit else "")
        out.append(f'<rect class="{c}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{slot_h}"/>')
    return "".join(out)


def main():
    p = load_atlas()
    assert p["n"] == len(p["year"]) == 15044, p["n"]
    st = stars(p)
    hist, dec, cen, mx = histogram(p)
    lic = p["lic"]
    n_restricted = sum(1 for v in lic if p["lic_names"][v] == "restricted")
    n_open = sum(1 for v in lic if p["lic_names"][v] == "open")

    solace = json.load(open(os.path.join(LINE, "15.json"), encoding="utf-8"))
    model = json.load(open(os.path.join(LINE, "16.json"), encoding="utf-8"))
    assert solace["title"] == "Solace" and model["kind"] == "generated"

    # the rules roll: Solace, three bars a row, four rows, cut as chain perforations
    ms = [m[1] for m in solace["measures"]] + [solace["end_ms"]]
    plo = min(n[3] for n in solace["notes"]); phi = max(n[3] for n in solace["notes"])
    rows, ROW_W = [], 840.0
    for r in range(4):
        t0, t1 = ms[r * 3], ms[r * 3 + 3]
        rows.append(chain_slots(solace["notes"], t0, t1, ROW_W / ((t1 - t0) / 1000), plo - 1, phi + 1, 64))

    # the model's roll at the head of screen 4: 64 px a second, 7 px a semitone
    mlo = min(n[3] for n in model["notes"]); mhi = max(n[3] for n in model["notes"])
    m_pxs = 64.0
    roll_h = (mhi - mlo + 2) * 7 + 28
    roll_w = model["end_ms"] / 1000 * m_pxs + 40
    m_slots = roll_slots(model["notes"], 0, 10**9, m_pxs, mlo - 1, mhi + 1, roll_h, inset=14, min_w=6, slot_h=5)

    # side by side: one time axis (0 to 16.25 s), one pitch axis (both pieces' range), one now-line (5.0 s)
    lo = min(plo, mlo) - 1; hi = max(phi, mhi) + 1
    DATA_H = (hi - lo) * 3 + 16
    sol_data = data_roll(solace["notes"], lo, hi, DATA_H, "ink")
    mod_data = data_roll(model["notes"], lo, hi, DATA_H, "ink", model=True)
    HEAD_W = 290 * solace["vb"][0] / 40280.0   # a notehead's width in outer units (the glyph is about 290 inner units)
    sol_x = x_at(note_xs(solace), T_NOW, HEAD_W)
    mod_x = x_at(note_xs(model), T_NOW, HEAD_W)
    sol_lit = [(n[0], n[4]) for n in sounding(solace["notes"], T_NOW)]
    mod_lit = [(n[0], 1) for n in sounding(model["notes"], T_NOW)]
    sol_eng = engraving(solace, "eng-solace", sol_lit)
    mod_eng = engraving(model, "eng-model", mod_lit)
    lit_pitches = {n[4]: n[3] for n in sounding(solace["notes"], T_NOW)}
    def ypct(pitch):
        return (8 + (hi - pitch) / (hi - lo) * (DATA_H - 16 - 3.2) + 1.6) / DATA_H * 100
    names = "C C# D Eb E F F# G Ab A Bb B".split()
    pname = lambda m: f"{names[m % 12]}{m // 12 - 1}"

    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    cent_labels = []
    for c in range(1500, 2000, 100):
        x = (c - Y0) / (Y1 - Y0) * 100
        cent_labels.append(f'<li style="--x:{x:.3f}%"><span class="c-y">{c}s</span><span class="c-n">{cen[c]:,}</span></li>')
    ticks = "".join(f'<li style="--x:{s * 1000 / SPAN * 100:.3f}%">{s}{" s" if s == 0 else ""}</li>' for s in (0, 4, 8, 12, 16))
    rep = {
        "__STARS_S__": "".join(st[0]), "__STARS_M__": "".join(st[1]), "__STARS_L__": "".join(st[2]),
        "__HIST__": hist, "__CENTURIES__": "\n".join(cent_labels),
        "__MAXDEC__": f"{mx:,}", "__MAXDEC_X__": f"{(1890 - Y0 + 5) / (Y1 - Y0) * 100:.3f}%",
        "__N__": f"{p['n']:,}", "__N_RESTRICTED__": f"{n_restricted:,}", "__N_OPEN__": f"{n_open:,}",
        "__ROW1__": rows[0], "__ROW2__": rows[1], "__ROW3__": rows[2], "__ROW4__": rows[3],
        "__TORN1__": torn_edge(solace["id"] + "1", 1, steps=14), "__TORN2__": torn_edge(solace["id"] + "2", 1, steps=14),
        "__TORN3__": torn_edge(solace["id"] + "3", 1, steps=14), "__TORN4__": torn_edge(solace["id"] + "4", 1, steps=14),
        "__ROLL__": m_slots, "__ROLL_W__": f"{roll_w:.0f}", "__ROLL_H__": f"{roll_h:.0f}",
        "__SOL_ENG__": sol_eng, "__MOD_ENG__": mod_eng,
        "__SOL_X__": f"{sol_x:.2f}", "__MOD_X__": f"{mod_x:.2f}",
        "__SOL_W__": str(solace["vb"][0]), "__SOL_H__": str(solace["vb"][1]),
        "__MOD_W__": str(model["vb"][0]), "__MOD_H__": str(model["vb"][1]),
        "__SOL_DATA__": sol_data, "__MOD_DATA__": mod_data, "__DATA_H__": str(DATA_H),
        "__NOW_PCT__": f"{T_NOW / SPAN * 100:.3f}%", "__TICKS__": ticks,
        "__LIT1_Y__": f"{ypct(lit_pitches[1]):.2f}%", "__LIT2_Y__": f"{ypct(lit_pitches[2]):.2f}%",
        "__LIT1__": pname(lit_pitches[1]), "__LIT2__": pname(lit_pitches[2]),
        "__LO__": pname(lo + 1), "__HI__": pname(hi - 1),
        "__NOTES__": str(len(model["notes"])), "__BARS__": str(model["bars"]),
        "__SOL_BARS__": str(sum(1 for m in solace["measures"] if m[1] < SPAN)),
    }
    for k, v in rep.items():
        assert k in tpl, k
        tpl = tpl.replace(k, v)
    left = re.findall(r"__[A-Z0-9_]+__", tpl)
    assert not left, left
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(tpl)
    print("now", T_NOW, "sol_x", round(sol_x, 1), "mod_x", round(mod_x, 1), "lit", sol_lit, mod_lit,
          "range", pname(lo + 1), pname(hi - 1), "data_h", DATA_H, "bytes", len(tpl))


if __name__ == "__main__":
    main()
