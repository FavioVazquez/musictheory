"""Make model-written ABC displayable without changing any note it wrote.

A sample is evidence, so the renderer never guesses a pitch or a rhythm. It only:

* fills in header fields ABC 2.1 gives a default for (``L:`` from the meter, section 3.1.7) and reads a missing
  ``K:`` as ``K:C`` (no key signature), which is what ABC tools do;
* lines voices up: in interleaved ABC each line is one bar for every voice, so a voice that is missing from a
  line (or that appears late) gets an invisible rest bar there; otherwise its later bars would slide under the
  wrong bars of the other voices;
* hides voices that never sound (only rests) so 30 empty staves do not bury the music;
* blanks a bar that no ABC reader can parse (an unclosed chord, a token that is not a note, a duration MusicXML
  cannot write): that one voice's bar becomes an invisible rest, and the page says which bar and why.

Every change is returned as a plain sentence for the page. The original text is always shown next to the score.
"""

from __future__ import annotations

import contextlib
import io
import re
from fractions import Fraction

from .load import _V_INLINE

_FIELD = re.compile(r"^[A-Za-z]:")
_SKIP = re.compile(r'"[^"]*"|![^!]*!|\+[^+]*\+|\{[^}]*\}|\[[A-Za-z]:[^\]]*\]')
_TUPLET = re.compile(r"\((\d)(?::(\d)?)?(?::(\d)?)?")
_PITCH = re.compile(r"(?:\^\^|\^|__|_|=)?[A-Ga-g][,']*")
_REST = re.compile(r"[zx][,']*")
_BAR = re.compile(r"\|\]|\|\||\[\||:\|\]?|\|:|::|\|")
_LEN = re.compile(r"(\d*)(/*)(\d*)")


def _length(s: str, i: int) -> tuple[Fraction, int]:
    m = _LEN.match(s, i)
    num, slashes, den = m.group(1), m.group(2), m.group(3)
    v = Fraction(int(num) if num else 1)
    if slashes:
        v /= int(den) if den else 2 ** len(slashes)
    return v, m.end()


def duration(seg: str) -> Fraction:
    """Length of an ABC fragment in units of L (approximate is fine: only used to size invisible rests)."""
    total, i, factor, left, prev = Fraction(0), 0, Fraction(1), 0, None
    broken = Fraction(1)
    while i < len(seg):
        m = _SKIP.match(seg, i)
        if m:
            i = m.end(); continue
        m = _TUPLET.match(seg, i)
        if m:
            p = int(m.group(1))
            q = int(m.group(2)) if m.group(2) else (3 if p in (2, 4, 8) else 2)
            factor, left = Fraction(q, p), int(m.group(3)) if m.group(3) else p
            i = m.end(); continue
        c = seg[i]
        if c in "<>":
            n = 1
            while i + n < len(seg) and seg[i + n] == c:
                n += 1
            short = Fraction(1, 2 ** n)
            if prev is not None:
                d = prev * ((2 - short) if c == ">" else short) - prev
                total += d
                broken = short if c == ">" else 2 - short
            i += n; continue
        if c == "[":  # chord: its length is the first note's length times the length after "]"
            j = seg.find("]", i)
            if j < 0:
                return total
            inner = _PITCH.match(seg, i + 1)
            base = _length(seg, inner.end())[0] if inner else Fraction(1)
            mult, k = _length(seg, j + 1)
            d = base * mult * factor * broken
            total, prev, broken, i = total + d, d, Fraction(1), k
        else:
            m = _PITCH.match(seg, i) or _REST.match(seg, i)
            if not m:
                i += 1; continue
            mult, k = _length(seg, m.end())
            d = mult * factor * broken
            total, prev, broken, i = total + d, d, Fraction(1), k
        if left:
            left -= 1
            if not left:
                factor = Fraction(1)
    return total


def _fmt_len(d: Fraction) -> str:
    if d.denominator == 1:
        return str(d.numerator)
    return f"{d.numerator}/{d.denominator}"


PAD = '"@studio-pad"'  # music21 drops this annotation; pad_bars finds the padded bars by it


def bars(seg: str) -> int:
    """How many measures music21 makes of an ABC fragment: bar lines that close some written content."""
    s = _SKIP.sub(" ", seg)
    n, content, i = 0, False, 0
    while i < len(s):
        m = _BAR.match(s, i)
        if m:
            if content:
                n, content = n + 1, False
            i = m.end(); continue
        if s[i] in "ABCDEFGabcdefgzZx":
            content = True
        i += 1
    return n + (1 if content else 0)


def pad_bars(text: str, order: list[str]) -> list[set[int]]:
    """For each voice (in ``order``), the 0-based measure numbers that are padding (start with PAD)."""
    idx = {v: 0 for v in order}
    out = {v: set() for v in order}
    for line in text.splitlines():
        if _FIELD.match(line) and not line.startswith("["):
            continue
        for v, s in _split(line):
            if v not in idx:
                continue
            k = bars(s)
            if s.lstrip().startswith(PAD):
                out[v].update(range(idx[v], idx[v] + k))
            idx[v] += k
    return [out[v] for v in order]


def _rests(d: Fraction, whole: Fraction) -> str:
    """Rests adding up to ``d`` (in L units), each at most a whole note and a plain power-of-two
    length, so MusicXML can always write them."""
    q = Fraction(1, 4)  # round to a quarter of the unit (a 32nd note at L:1/8): rests need no tuplet lengths
    out, left = [], max(q, Fraction(int(d / q)) * q)
    while left > 0 and len(out) < 64:
        c = whole
        while c > left:
            c /= 2
        out.append(f"z{_fmt_len(c)}")
        left -= c
    return " ".join(out) or "x"


def _blank(seg: str, bar_len: Fraction, unit: Fraction) -> str:
    """Hidden rests standing in for an unreadable voice bar, as many bars as it had."""
    k = max(1, bars(seg))
    d = duration(seg) / k
    if not d or d > 4 * bar_len:
        d = bar_len
    return (PAD + _rests(d, 1 / unit) + "|") * k


def _meter(text: str) -> Fraction | None:
    m = re.search(r"^M:\s*(\S+)", text, re.M)
    if not m:
        return None
    v = m.group(1)
    if v == "C":
        return Fraction(1)
    if v == "C|":
        return Fraction(1)
    m2 = re.match(r"(\d+)/(\d+)", v)
    return Fraction(int(m2.group(1)), int(m2.group(2))) if m2 else None


def header_defaults(text: str) -> tuple[str, list[str]]:
    """Add L: (ABC 2.1 default) and K: (read as C) when the text has none in its header."""
    lines = text.splitlines()
    head_end = 0
    while head_end < len(lines) and (_FIELD.match(lines[head_end]) or not lines[head_end].strip()) \
            and not lines[head_end].startswith("V:") and not lines[head_end].startswith("K:"):
        head_end += 1
    head = lines[:head_end]
    has_k = any(l.startswith("K:") for l in lines if _FIELD.match(l) and not l.startswith("["))
    has_l = any(l.startswith("L:") for l in lines[:head_end + 1])
    add, notes = [], []
    if not has_l:
        met = _meter("\n".join(head))
        unit = "1/16" if met is not None and met < Fraction(3, 4) else "1/8"
        add.append(f"L:{unit}")
        notes.append(f"No L: (unit note length) line: used the ABC 2.1 default L:{unit}"
                     + ("" if met is not None else " (no meter given)") + ".")
    if not has_k:
        add.append("K:C")
        notes.append("No K: (key) line, which ABC requires: read as K:C, no key signature; every accidental"
                     " is drawn as written.")
    if not add:
        return text, []
    return "\n".join(head + add + lines[head_end:]) + "\n", notes


def _split(line: str) -> list[tuple[str, str]]:
    parts = _V_INLINE.split(line)
    return [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def _sounds(seg: str) -> bool:
    s = _SKIP.sub(" ", seg)
    s = re.sub(r"\(\d(:\d*)*", " ", s)
    return bool(_PITCH.search(s))


def _parses(abc_text: str) -> str | None:
    """None when music21 reads the text cleanly and can write it as MusicXML; else the reason."""
    from .load import abc_to_musicxml, interleaved_to_blocks, is_interleaved_abc

    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            t = interleaved_to_blocks(abc_text) if is_interleaved_abc(abc_text) or "[V:" in abc_text else abc_text
            abc_to_musicxml(t)
    except Exception as e:  # noqa: BLE001
        full = str(e)
        msg = full.split("\n")[0]
        if "closing bracket" in full:
            return "a chord bracket [ is never closed"
        if "inexpressible" in full:
            return "a note length MusicXML cannot write"
        return msg[:120]
    w = re.findall(r"Could not get pitch information from note:\s*(.*?), assuming", err.getvalue())
    if w:
        return f"{w[0]!r} is not a note"
    return None


def _excerpt(seg: str, n: int = 40) -> str:
    s = seg.strip()
    return s if len(s) <= n else s[:n - 1] + "…"


def interleaved(text: str, blank: bool = False, offset: int = 0) -> tuple[str, list[str]]:
    """Line voices up, hide silent voices and (``blank``) blank unreadable bars. Returns new interleaved text."""
    lines = text.splitlines()
    head = [l for l in lines if _FIELD.match(l) and not l.startswith("[")]
    body = [(n - offset, l) for n, l in enumerate(lines, 1) if l.strip() and not l.startswith("%") and l not in head]
    rows = [(n, _split(l)) for n, l in body if _V_INLINE.search(l)]
    if not rows:
        return text, []
    stray = [n for n, l in body if not _V_INLINE.search(l)]
    order: list[str] = []
    for _, segs in rows:
        for v, _s in segs:
            if v not in order:
                order.append(v)
    notes: list[str] = []
    if stray:
        notes.append(f"Skipped {len(stray)} line{'s' if len(stray) > 1 else ''} with no voice marker"
                     f" (line{'s' if len(stray) > 1 else ''} {', '.join(map(str, stray[:8]))}"
                     f"{'…' if len(stray) > 8 else ''}).")
    met = _meter(text) or Fraction(1)
    lm = re.search(r"^L:\s*(\d+)/(\d+)", text, re.M)
    unit = Fraction(int(lm.group(1)), int(lm.group(2))) if lm else Fraction(1, 8)
    bar_len = met / unit
    hdr_text = "\n".join(head) + "\n"

    # 1. blank bars no reader can parse (only the bad voice's bar; the rest of the line stays)
    blanked: list[str] = []
    fixed_rows = []
    for n, segs in rows:
        line = "".join(f"[V:{v}]{s}" for v, s in segs)
        if not blank or _parses(hdr_text + line + "\n") is None:
            fixed_rows.append((n, segs)); continue
        new = []
        for v, s in segs:
            why = _parses(hdr_text + f"[V:{v}]{s}\n") if _sounds(s) else None
            if why:
                new.append((v, _blank(s, bar_len, unit)))
                blanked.append(f"line {n}, voice {v} ({why}): `{_excerpt(s)}`")
            else:
                new.append((v, s))
        fixed_rows.append((n, new))
    rows = fixed_rows

    # 2. voices that never sound
    silent = [v for v in order if not any(s and _sounds(s) for _, segs in rows for vv, s in segs if vv == v)]
    if silent and len(silent) < len(order):
        notes.append(f"Hid {len(silent)} voice{'s' if len(silent) > 1 else ''} that never sound{'' if len(silent) > 1 else 's'}"
                     f" (only rests or empty bars): V:{', V:'.join(silent)}.")
    else:
        silent = []
    keep = [v for v in order if v not in silent]

    # 3. one bar per line per voice: pad missing bars with rests that are hidden after parsing (PAD marks them)
    out_rows, padded, closed = [], 0, 0
    for n, segs in rows:
        meas = {v: sum(bars(s) if s is not None else 1 for vv, s in segs if vv == v) for v in keep}
        m = max(meas.values()) if meas else 0
        per_bar = [duration(s) / bars(s) for v, s in segs if s and v in keep and bars(s)]
        d = max(per_bar) if per_bar and max(per_bar) > 0 else bar_len
        pad = PAD + _rests(d, 1 / unit) + "|"
        parts = []
        for v in keep:
            for vv, s in segs:
                if vv != v:
                    continue
                if s is None:
                    parts.append(f"[V:{v}]{pad}"); continue
                s = s.rstrip()
                if bars(s) and not re.search(r"(\||\|\]|\|:|::)$", s):
                    s += "|"; closed += 1
                parts.append(f"[V:{v}]{s}")
            for _ in range(m - meas[v]):
                parts.append(f"[V:{v}]{pad}")
                padded += 1
        out_rows.append("".join(parts))
    if padded:
        notes.append(f"Filled {padded} missing voice bar{'s' if padded > 1 else ''} with hidden rests so that every"
                     " voice keeps the same bar count on each line (a voice that skips a line, starts late, or"
                     " writes fewer bars than the others would otherwise slide under the wrong bars).")
    if closed:
        notes.append(f"Closed {closed} voice bar{'s' if closed > 1 else ''} that had no bar line at the end of its"
                     " line.")
    if blanked:
        notes.append(f"Blanked {len(blanked)} bar{'s' if len(blanked) > 1 else ''} that no ABC reader can parse;"
                     " each shows as an empty bar: " + "; ".join(blanked) + ".")
    vd: dict[str, str] = {}
    for l in head:
        if l.startswith("V:"):
            vd.setdefault(l[2:].split()[0] if l[2:].split() else "", l)
    vdefs = [vd.get(v, f"V:{v}") for v in keep]  # in voice order, only voices that are drawn
    other = [l for l in head if not l.startswith("V:")]
    return "\n".join(other + vdefs + out_rows) + "\n", notes


def _blank_first_failure(t: str, linenos: list[int]) -> tuple[str, str | None]:
    """Some bars only fail in context (music21 splits notes at measure offsets set by earlier overfull bars).
    Find the first line whose prefix fails and blank the one voice bar there that makes it pass."""
    lines = t.splitlines()
    head = [l for l in lines if not l.startswith("[V:")]
    body = [l for l in lines if l.startswith("[V:")]
    pre = lambda k, b=body: "\n".join(head + b[:k]) + "\n"  # noqa: E731
    lo, hi = 1, len(body)
    if _parses(pre(hi)) is None:
        return t, None
    while lo < hi:  # smallest k whose prefix fails
        mid = (lo + hi) // 2
        if _parses(pre(mid)) is None:
            lo = mid + 1
        else:
            hi = mid
    segs = _split(body[lo - 1])
    unit = re.search(r"^L:\s*(\d+)/(\d+)", t, re.M)
    whole = Fraction(int(unit.group(2)), int(unit.group(1))) if unit else Fraction(8)
    why = _parses(pre(lo))
    for i, (v, s) in enumerate(segs):
        if not _sounds(s):
            continue
        new = list(segs)
        new[i] = (v, _blank(s, whole / 8 * 8, 1 / whole))
        cand = body[:lo - 1] + ["".join(f"[V:{a}]{b}" for a, b in new)] + body[lo:]
        if _parses(pre(lo, cand)) is None:
            n = linenos[lo - 1] if lo - 1 < len(linenos) else lo
            return "\n".join(head + cand) + "\n", f"line {n}, voice {v} ({why} once earlier bars are counted): `{_excerpt(s)}`"
    return t, None


def repair(text: str) -> tuple[str, list[str]]:
    """Header defaults, voice alignment, silent voices; bars are blanked only when the whole text does not
    parse. Returns (abc, notes for the page)."""
    t, notes = header_defaults(text)
    if "[V:" not in t:
        return t, notes
    offset = len(t.splitlines()) - len(text.splitlines())
    t2, more = interleaved(t, offset=offset)
    if _parses(t2) is None:
        return t2, notes + more
    t2, more = interleaved(t, blank=True, offset=offset)
    linenos = [n for n, l in enumerate(text.splitlines(), 1)
               if _V_INLINE.search(l) and not (_FIELD.match(l) and not l.startswith("["))]
    late = []
    for _ in range(6):
        t2, what = _blank_first_failure(t2, linenos)
        if not what:
            break
        late.append(what)
    if late:
        more.append(f"Blanked {len(late)} more bar{'s' if len(late) > 1 else ''} that only fail{'' if len(late) > 1 else 's'} in context; each shows as an empty bar: "
                    + "; ".join(late) + ".")
    return t2, notes + more
