"""The score in place (design spec 2026-12-01, cc59580: "Show it on the score" shows it in place, no back-and-forth):
which systems of a guide's engraving a {{visual highlight TRACK TYPE}} shows under its question, and the crop, worked
out at build time so the excerpt's box has its final size from the first paint (a box that grew while the reader
scrolled back up would push the text).

    systems(svg_text)                       -> {"w", "h", "suffix", "systems": [{y0, y1, measures: [ids], notes: {ids}, kinds: {..}}]}
    choose(info, type, labels, at=None)     -> {"keep": [system indexes], "vb": (y0, h), "more": bool, "bars": (a, b)} or None
                                               (at: a bar label "N", or "A-B", for a sign target: show the system
                                               holding bar N, or the systems holding bars A to B)

Units are the outer SVG's (Verovio's viewBox is 880 wide): the inner "definition-scale" drawing is scaled by w / its own
width and moved by the page margin. A system's extent is read from its staff lines and the origins of what it draws
(every "M x y" and translate(x, y) inside it): a glyph's own height is not counted, so the crop adds PAD above and below.
"""
from __future__ import annotations

import re

PAD = 24            # outer units below the chosen systems (lyrics, dynamics stay inside) ...
PAD_TOP = 80        # ... and above: a word's origin is its baseline, so text over the staff (note names, tempo, a segno,
                    # dynamics) reaches 23-32 units above the highest origin (Q-INPLACE's crop guard, lessons 1, 2, 6, 7)
AT_RE = re.compile(r"^at:(\d+)(?:-(\d+))?$")      # a sign target's at:N, or at:A-B (the systems holding bars A to B)
CAP_SYSTEMS = 2     # at most two systems ...
CAP_H = 560         # ... and at most 560 units tall at natural size (one system of a four-staff score is ~350)

# the sign types the studio's highlight() knows (modules.js hlTargets), as Verovio classes in the SVG
SIGN = {"clef": r'class="clef"', "timesig": r'class="meterSig"', "keysig": r'class="keySig"',
        "accidental": r'class="accid"[^>]*data-accid', "rest": r'class="(?:rest|mRest|multiRest)"', "tie": r'class="tie"',
        "fermata": r'class="fermata"', "dynamic": r'class="dynam"', "hairpin": r'class="hairpin"', "slur": r'class="slur"',
        "artic": r'class="artic"', "pedal": r'class="pedal"', "tempo": r'class="(?:tempo|dir)"',
        "repeat": r'data-form="rpt|class="(?:ending|repeatMark)"'}
_SYS = re.compile(r'(?<!-)class="system"')
_MEAS = re.compile(r'data-id="([^"]+)" data-class="measure"')
_NOTE = re.compile(r'data-id="([^"]+)" data-class="note"')


def systems(svg: str) -> dict | None:
    ob = re.search(r'<svg[^>]*\sviewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    ib = re.search(r'class="definition-scale"[^>]*viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if not ob or not ib:
        return None
    pm = re.search(r'class="page-margin" transform="translate\(([-\d.]+),\s*([-\d.]+)\)"', svg)
    my = float(pm.group(2)) if pm else 0.0
    k = float(ob.group(1)) / float(ib.group(1))
    sid = re.search(r'<svg[^>]*\sid="([^"]+)"', svg)
    starts = [m.start() for m in _SYS.finditer(svg)]
    out = []
    for i, a in enumerate(starts):
        seg = svg[a:starts[i + 1] if i + 1 < len(starts) else len(svg)]
        ys = [float(y) for y in re.findall(r'M\s*-?[\d.]+\s+(-?[\d.]+)', seg)]
        ys += [float(y) for y in re.findall(r'translate\(\s*-?[\d.]+[ ,]+(-?[\d.]+)', seg)]
        if not ys:
            continue
        kinds = {t for t, rx in SIGN.items() if re.search(rx, seg)}
        # where each kind first draws (the next glyph origin after its group opens), for a system taller than the cap
        kind_y = {}
        for t, rx in SIGN.items():
            m = re.search(rx, seg)
            if m:
                ym = re.search(r'translate\(\s*-?[\d.]+[ ,]+(-?[\d.]+)|M\s*-?[\d.]+\s+(-?[\d.]+)', seg[m.end():])
                if ym:
                    kind_y[t] = (float(ym.group(1) or ym.group(2)) + my) * k
        if "keySig" in seg and not re.search(r'class="keyAccid"|<use', seg[seg.find('class="keySig"'):][:400]):
            kinds.discard("keysig")
        out.append({"y0": (min(ys) + my) * k, "y1": (max(ys) + my) * k, "measures": _MEAS.findall(seg),
                    "notes": set(_NOTE.findall(seg)), "kinds": kinds, "kind_y": kind_y})
    # the measures that end in a jump written as words (D.C., D.S.): an excerpt ending on one plays the jump as written
    jumps, ms = {}, list(_MEAS.finditer(svg))
    for i, m in enumerate(ms):
        seg = svg[m.start():ms[i + 1].start() if i + 1 < len(ms) else len(svg)]
        j = re.search(r">\s*(D\.\s*C\.|D\.\s*S\.)", seg)
        if j:
            jumps[m.group(1)] = re.sub(r"\s+", "", j.group(1))
    return {"w": float(ob.group(1)), "h": float(ob.group(2)), "suffix": sid.group(1) if sid else "", "systems": out, "jumps": jumps}


def _cap(info, first, last_wanted):
    """systems first.. up to last_wanted, at most CAP_SYSTEMS and CAP_H tall (the first always shows)"""
    ss = info["systems"]
    keep = [first]
    for j in range(first + 1, min(last_wanted, first + CAP_SYSTEMS - 1) + 1):
        if ss[j]["y1"] - ss[first]["y0"] + PAD + PAD_TOP > CAP_H:
            break
        keep.append(j)
    return keep


def choose(info: dict, type_: str, labels: dict[str, str], at: str | None = None) -> dict | None:
    """labels: measure id -> bar label (the track's score.measures, first time each bar plays)"""
    ss = info["systems"] if info else []
    if not ss:
        return None
    sys_of_label = {}
    for i, s in enumerate(ss):
        for mid in s["measures"]:
            if mid in labels:
                sys_of_label.setdefault(str(labels[mid]), i)
    bars = None
    m = re.match(r"^bars:(\d+)-(\d+)$", type_)
    if at is not None and not m:      # at:N (design P2-1 on cc81a3e): the system holding bar N; the light stays type_
        # at:A-B (design SHIP P2-1, week 1): every system holding bars A to B, within the cap
        a_, _, b_ = str(at).partition("-")
        sa = sys_of_label.get(a_)
        if sa is None:
            return None
        sb = max([sys_of_label[str(k)] for k in range(int(a_), int(b_) + 1) if str(k) in sys_of_label] or [sa]) if b_ else sa
        keep = _cap(info, sa, sb)
        more = sb > keep[-1] or any(type_ in s["kinds"] for i, s in enumerate(ss) if i not in keep)
    elif m:
        a, b = m.group(1), m.group(2)
        sa = sys_of_label.get(a)
        if sa is None:
            return None
        sb = max([sys_of_label[str(n)] for n in range(int(a), int(b) + 1) if str(n) in sys_of_label] or [sa])
        keep = _cap(info, sa, sb)
        more = sb > keep[-1]
        bars = (int(a), int(b))
    elif re.match(r"^staff:\d+$", type_):
        keep, more = _cap(info, 0, 0), False
    else:
        hit = [i for i, s in enumerate(ss) if type_ in s["kinds"]]
        if type_ == "keysig" and not hit:      # no key signature: highlight() lights the empty place in the first system
            hit = [0]
        if not hit:
            return None
        keep, more = _cap(info, hit[0], hit[0]), len(hit) > 1 and hit[-1] > hit[0]
    # not clamped to the page: Verovio draws a first system's words above its page's top edge (y < 0; the guide shows them
    # through overflow: visible), so the crop may start above 0 (lessons 6 and 7: 12 units cut at a clamp of 0)
    y0 = ss[keep[0]]["y0"] - PAD_TOP
    y1 = ss[keep[-1]]["y1"] + PAD
    if y1 - y0 > CAP_H:      # one system taller than the cap (an orchestra's): a window of it around the target, and "more below"
        at = ss[keep[0]].get("kind_y", {}).get(type_)
        top = y0 if at is None else min(max(y0, at - CAP_H / 3), y1 - CAP_H)
        y0, y1, more, window = top, top + CAP_H, True, True
    else:
        window = False
    shown = [labels[mid] for i in keep for mid in ss[i]["measures"] if mid in labels]
    nums = [int(x) for x in shown if str(x).isdigit()]
    return {"keep": keep, "vb": (round(y0, 1), round(y1 - y0, 1)), "more": more, "window": window,
            "bars": bars or ((min(nums), max(nums)) if nums else None),
            "measures": [mid for i in keep for mid in ss[i]["measures"]],
            "notes": set().union(*(ss[i]["notes"] for i in keep))}


def strings(bars, lang: str = "en", jump: str | None = None) -> dict:
    """the excerpt's words, by how many bars it names: one bar ("bar 16", "Play this bar"), a range ("bars 5–8",
    "Play these bars"), or none known (no bar part: never "bars , scrolls"). i18n-es 2026-12-01 (b2372e0): the keys'
    _one / _other forms through i18n.plural, and _none.
        {"play", "aria", "label", "more"}: plain text (escape it for HTML). jump ("D.C.", "D.S."): Play names it."""
    from . import i18n
    if not bars:
        return {"play": i18n.plural("tokens.ex_play", 2, lang), **{k: i18n.T(f"tokens.ex_{k}_none", lang) for k in ("aria", "label", "more")}}
    # a pickup is bar 0 in the score, but the words count from bar 1 (bar 0 is explained only in Lesson 6; director on
    # i18n-es's built check): "Bars 0–8" reads "Bars 1–8", a lone bar 0 reads "bar 1". The crop and Play keep the pickup.
    bars = (max(bars[0], 1), max(bars[1], 1))
    span = str(bars[0]) if bars[0] == bars[1] else f"{bars[0]}–{bars[1]}"
    n = 1 if bars[0] == bars[1] else 2
    out = {k: i18n.plural(f"tokens.ex_{k}", n, lang, bars=span) for k in ("play", "aria", "label", "more")}
    if jump:      # the window plays on through the D.C. / D.S. its last bar ends in: Play says so (gate walk, L8 ex-v7)
        out["play"] = i18n.plural("tokens.ex_play_jump", n, lang, bars=span, mark=jump)
    return out
