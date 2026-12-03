"""Turn any studio input (ABC, interleaved ABC, **kern, MusicXML/.mxl, MEI, MIDI) into data Verovio can load.

Verovio reads MusicXML, Humdrum **kern and MEI natively. Its ABC importer is single-voice only, so ABC goes
through music21 (ABC -> MusicXML). The project's canonical interleaved ABC (one bar per line,
``[V:1] ... [V:2] ...``, see docs/ARCHITECTURE.md) is first rewritten into standard voice blocks.
MIDI also goes through music21 (quantized to MusicXML). Plain LilyPond engravings go through studio.lily.
"""

from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Source:
    data: str          # text Verovio can load (MusicXML, kern, MEI)
    fmt: str           # musicxml | kern | mei
    origin: str        # abc | abc-interleaved | kern | musicxml | mei | midi
    abc: str | None    # ABC text when the input was ABC (shown on the page as "score text")
    fixes: list[str] = field(default_factory=list)  # what the tolerant reader changed (repair.py), for the page


_V_INLINE = re.compile(r"\[V:\s*([^\]\s]+)[^\]]*\]")


def is_interleaved_abc(text: str) -> bool:
    """True for the canonical format: body lines that carry inline [V:x] markers for several voices."""
    for line in text.splitlines():
        if len(set(_V_INLINE.findall(line))) >= 2:
            return True
    return False


def interleaved_to_blocks(text: str) -> str:
    """Rewrite interleaved ABC (``[V:1] bar | [V:2] bar |`` per line) into standard V: blocks.

    Header lines (``X: M: L: Q: K: V:`` before the music) are kept; each body line is split at its inline
    voice markers and the pieces are appended to that voice's block in order.
    """
    header: list[str] = []
    voice_defs: dict[str, str] = {}
    order: list[str] = []
    bodies: dict[str, list[str]] = {}
    in_body = False
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line or line.startswith("%"):
            continue
        m = re.match(r"^V:\s*(\S+)(.*)$", line)
        if m and not in_body:
            vid = m.group(1)
            voice_defs[vid] = line
            if vid not in order:
                order.append(vid)
            continue
        if re.match(r"^[A-Za-z]:", line) and not _V_INLINE.search(line):
            if line.startswith("K:"):
                in_body = True
            if in_body and not line.startswith("K:"):
                # inline field change mid-body (rare): attach to every voice
                for v in bodies:
                    bodies[v].append(line)
                continue
            header.append(line)
            continue
        in_body = True
        parts = _V_INLINE.split(line)
        # parts: [before, vid1, seg1, vid2, seg2, ...]
        for i in range(1, len(parts) - 1, 2):
            vid, seg = parts[i], parts[i + 1].strip()
            if vid not in order:
                order.append(vid)
            if seg:
                bodies.setdefault(vid, []).append(seg)
    # K: must come last in the header for music21; voice definitions go after it as block headers
    hk = [h for h in header if not h.startswith("K:")] + [h for h in header if h.startswith("K:")]
    if not any(h.startswith("X:") for h in hk):
        hk.insert(0, "X:1")
    out = list(hk)
    for vid in order:
        out.append(voice_defs.get(vid, f"V:{vid}"))
        segs = bodies.get(vid, [])
        out.append(" ".join(segs))
    return "\n".join(out) + "\n"


_INLINE_FIELD = re.compile(r"\[([KMLQ]):([^\]]*)\]")
_NOTE = re.compile(r"(\^\^|\^|__|_|=)?([A-Ga-g])([,']*)")
_SKIP = re.compile(r'"[^"]*"|![^!]*!|\+[^+]*\+')


def normalize_abc(text: str) -> str:
    """Work around two music21 10.5.2 ABC-reader bugs before it parses the text:

    1. inline fields ``[K:F]``, ``[M:3/4]``, ``[L:1/16]``, ``[Q:...]`` in the body are ignored, so they are moved
       onto their own field lines (which music21 honours);
    2. an explicit accidental does not carry to later notes of the same pitch in the bar (ABC 2.1 rule), so the
       carried accidental is written out on every such note, including a note tied over the bar line.
    """
    out: list[str] = []
    for raw in text.splitlines():
        if re.match(r"^[A-Za-z]:", raw) or raw.startswith("%"):
            out.append(raw)
            continue
        # 1. inline fields -> own lines (keeps [V:..] markers, which interleaved_to_blocks has already consumed)
        out.extend(_INLINE_FIELD.sub(lambda m: f"\n{m.group(1)}:{m.group(2).strip()}\n", raw).split("\n"))
    # 3. music21 lets a K:/M:/L: change in one voice's block leak into the next voice's block: restate the
    #    header values at the start of every voice block
    header: dict[str, str] = {}
    body_changes = False
    seen_k = False
    for line in out:
        m = re.match(r"^([KML]):(.*)$", line)
        if m and not seen_k:
            header[m.group(1)] = m.group(2).strip()
            seen_k = seen_k or m.group(1) == "K"
        elif m:
            body_changes = True
    if body_changes:
        restated = []
        seen_k = False
        for line in out:
            restated.append(line)
            if line.startswith("K:") and not seen_k:
                seen_k = True
                continue
            if seen_k and line.startswith("V:"):
                restated += [f"{f}:{header[f]}" for f in ("M", "L", "K") if f in header]
        out = restated
    lines, res = out, []
    bar: dict[str, str] = {}
    tied: dict[str, str] = {}
    tie_once: dict[str, str] = {}
    for line in lines:
        if re.match(r"^[A-Za-z]:", line) or line.startswith("%"):
            if line[:2] in ("K:", "V:", "X:"):
                bar, tied, tie_once = {}, {}, {}
            res.append(line)
            continue
        buf, i = [], 0
        while i < len(line):
            m = _SKIP.match(line, i)
            if m:
                buf.append(m.group(0)); i = m.end(); continue
            ch = line[i]
            if ch == "|":
                # a bar line: accidentals end, except on notes tied across it
                tie_once, bar, tied = dict(tied), {}, {}
                buf.append(ch); i += 1; continue
            m = _NOTE.match(line, i)
            if m and not (i > 0 and line[i - 1].isalpha() and not line[i - 1] in "ABCDEFGabcdefg"):
                acc, letter, octv = m.group(1), m.group(2), m.group(3)
                key = letter + octv
                if acc:
                    bar[key] = acc
                elif key in bar:
                    acc = bar[key]
                elif key in tie_once:  # the continuation of a note tied over the bar line
                    acc = tie_once[key]
                tie_once.pop(key, None)
                j = m.end()
                # skip the length (digits, slashes) and look for a tie
                k = j
                while k < len(line) and (line[k].isdigit() or line[k] == "/"):
                    k += 1
                tied.pop(key, None)  # a tie from an earlier note of this pitch resolves here
                if k < len(line) and line[k] == "-" and acc:
                    tied[key] = acc
                buf.append((acc or "") + letter + octv); i = j; continue
            buf.append(ch); i += 1
        res.append("".join(buf))
    return "\n".join(x for x in res if x.strip() != "") + "\n"


def _music21_to_musicxml(obj, keep_bars: bool = False) -> str:
    """``keep_bars``: do not let the exporter's makeTies move the overflow of an overfull bar into the next bar
    (it would shift the written notes and stack them on that bar's own notes). Notes too long for one notehead
    are still drawn as tied noteheads (splitAtDurations), which changes nothing that sounds."""
    from music21.musicxml.m21ToXml import GeneralObjectExporter
    from music21.stream import makeNotation

    if not keep_bars:
        return GeneralObjectExporter(obj).parse().decode("utf-8")
    ties = makeNotation.makeTies
    makeNotation.makeTies = lambda s, *a, inPlace=False, **k: None if inPlace else s
    try:
        return GeneralObjectExporter(obj).parse().decode("utf-8")
    finally:
        makeNotation.makeTies = ties


def abc_to_musicxml(text: str, hide: list[set[int]] | None = None, problems: list[str] | None = None) -> str:
    """``hide``: per part (voice order), 0-based measure numbers whose rests are padding (repair.py) and are
    written with print-object="no"."""
    import music21
    from music21.abcFormat import translate

    # music21 "re-bars" an overfull bar into two measures (abcFormat.translate.reBar). That changes the written
    # barring and, with several voices, pushes one voice a bar ahead of the others. Keep every bar as written.
    rebar, translate.reBar = translate.reBar, (lambda part, inPlace=False: part)
    try:
        s = music21.converter.parse(normalize_abc(text), format="abc", forceSource=True)
    finally:
        translate.reBar = rebar
    # music21 numbers ABC bars from 0; that is right only for a pickup. A full first bar is bar 1.
    parts = list(getattr(s, "parts", [])) or [s]
    first = parts[0].getElementsByClass("Measure")
    if first and first[0].number == 0 and first[0].duration.quarterLength >= first[0].barDuration.quarterLength:
        for part in parts:
            for m in part.getElementsByClass("Measure"):
                m.number += 1
    if hide and any(hide):
        if len(parts) != len(hide):
            if problems is not None:
                problems.append(f"Padding rests are drawn visibly: the reader made {len(parts)} staves of"
                                f" {len(hide)} voices.")
        else:
            for part, idx in zip(parts, hide):
                ms = list(part.getElementsByClass("Measure"))
                for k in idx:
                    if k < len(ms):
                        for r in ms[k].recurse().getElementsByClass("Rest"):
                            r.style.hideObjectOnPrint = True
    xml = _music21_to_musicxml(s, keep_bars=True)
    m = re.search(r"^M:\s*(C\|?)\s*$", text, re.M)  # music21 writes C and C| as plain 4/4 and 2/2
    if m:
        xml = xml.replace("<time>", f'<time symbol="{"cut" if m.group(1) == "C|" else "common"}">')
    return xml


def midi_to_musicxml(path: Path) -> str:
    import music21

    s = music21.converter.parse(str(path), format="midi", quantizePost=True)
    for part in s.parts:  # MIDI track names ("upper", "rh", "Track 1") are not staff names
        part.partName = None
        part.partAbbreviation = None
        for inst in part.recurse().getElementsByClass("Instrument"):
            inst.partName = None
            inst.partAbbreviation = None
            inst.instrumentName = None
            inst.instrumentAbbreviation = None
    return _music21_to_musicxml(s)


def load_text(text: str, hint: str = "", tolerant: bool = False) -> Source:
    """Load score text whose format is given by ``hint`` (a file suffix) or sniffed. ``tolerant`` (model samples):
    ABC is first made displayable by repair.repair, which never changes a written note and lists what it did."""
    from .pools import refuse_marked  # noqa: PLC0415

    refuse_marked(text, "a score text")  # the sampler's unseen mark (v2 prereg section 0.6)
    t = text.lstrip("\ufeff")
    h = hint.lower()
    if h in (".krn", ".kern") or t.startswith("**") or "\n**kern" in t[:4000] or t.startswith("!!!"):
        return Source(t, "kern", "kern", None)
    if h in (".mei",) or "<mei" in t[:2000]:
        return Source(t, "mei", "mei", None)
    if h in (".xml", ".musicxml") or "<score-partwise" in t[:4000] or "<score-timewise" in t[:4000]:
        return Source(t, "musicxml", "musicxml", None)
    if h == ".abc" or re.search(r"^X:\s*\d*", t, re.M) or re.search(r"^K:", t, re.M):
        if tolerant:
            from .repair import repair

            from .repair import pad_bars

            fixed, fixes = repair(t)
            if "[V:" not in fixed:
                return Source(abc_to_musicxml(fixed), "musicxml", "abc", t, fixes)
            order = [ln[2:].split()[0] for ln in fixed.splitlines() if ln.startswith("V:") and ln[2:].split()]
            xml = abc_to_musicxml(interleaved_to_blocks(fixed), pad_bars(fixed, order), fixes)
            return Source(xml, "musicxml", "abc-interleaved", t, fixes)
        if is_interleaved_abc(t):
            blocks = interleaved_to_blocks(t)
            return Source(abc_to_musicxml(blocks), "musicxml", "abc-interleaved", t)
        return Source(abc_to_musicxml(t), "musicxml", "abc", t)
    raise ValueError("could not tell the score format (expected ABC, **kern, MusicXML or MEI)")


def load_path(path: Path, tolerant: bool = False, ly: dict | None = None) -> Source:
    """A score file as a Source. ``ly`` (LilyPond only): {"tempo": bool, "repeats": "written"|"once"}, see
    studio.lily.to_score."""
    from .pools import refuse_marked  # noqa: PLC0415

    suf = path.suffix.lower()
    if suf not in (".mxl", ".mid", ".midi"):  # the sampler's unseen mark, in any text score, wherever it sits
        refuse_marked(path.read_bytes(), path)
    if suf == ".mxl":
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if not n.startswith("META-INF") and n.endswith((".xml", ".musicxml"))]
            if not names:
                raise ValueError(f"{path}: no MusicXML inside the .mxl archive")
            try:  # the container.xml names the root file; fall back to the first xml
                cont = z.read("META-INF/container.xml").decode("utf-8", "replace")
                m = re.search(r'full-path="([^"]+)"', cont)
                if m and m.group(1) in z.namelist():
                    names = [m.group(1)]
            except KeyError:
                pass
            xml = z.read(names[0]).decode("utf-8", "replace")
            refuse_marked(xml, path)
            return Source(xml, "musicxml", "musicxml", None)
    if suf in (".mid", ".midi"):
        return Source(midi_to_musicxml(path), "musicxml", "midi", None)
    if suf == ".ly":  # a plain LilyPond engraving (Mutopia): spelling, pickup and bars kept; repeats written out
        from .lily import ly_to_musicxml

        return Source(ly_to_musicxml(path, **(ly or {})), "musicxml", "lilypond", None)
    return load_text(path.read_text(encoding="utf-8", errors="replace"), suf, tolerant)
