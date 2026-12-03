"""A small LilyPond reader for the showcase's Mutopia sources (``.ly`` -> MusicXML through music21).

LilyPond's own MIDI has the score's exact timing but not its spelling (an A-flat comes back as G-sharp, an F-flat as
E) and no anacrusis (every barline lands a pickup's length early). This reader keeps both. It reads a file into a
music tree, then times it, the way LilyPond does, for the subset that plain engravings use (piano rags and marches,
a madrigal with continuo), and stops on anything else rather than guessing:

- ``\\include`` files (from the same folder) and music variables, which may refer to each other;
- staves found in the first ``\\score`` block (``\\context Staff = "up" \\top``, ``\\new Staff = "rh" { ... }``, a
  ``\\new Staff`` variable); dynamics, figured-bass and lyric lines are not drawn as staves;
- sequential ``{ }`` and simultaneous ``<< >>`` music, and two or more voices ``<< { } \\\\ { } >>`` or
  ``<< \\context Voice = "a" { } \\context Voice = "b" { } >>`` (named Voice contexts side by side are separate voices);
- notes, rests (``r``, ``R1*4``, pitched ``c4\\rest``), spacers (``s``, ``\\skip``), chords, dots, ``\\breve``,
  ``\\longa``, ``*n/m`` multipliers, ``\\tuplet``, grace notes (``\\grace``, ``\\acciaccatura``, ``\\appoggiatura``),
  ties; ``\\relative`` and absolute octaves; Dutch, German (h = B, b = B-flat) and English note names;
- ``\\key``, ``\\time``, ``\\partial``, ``\\set Score.measureLength`` (all score-wide, as in LilyPond), ``\\clef``,
  ``\\change Staff`` (drawn as a clef change on the voice's own staff), ``\\repeat volta``/``unfold`` with or without
  ``\\alternative`` (written out, as LilyPond's MIDI plays it), staff names from ``instrumentName``;
- lyrics placed with ``\\lyricsto``: one syllable per note that starts a sound, skipping tied notes and notes under
  ``\\melisma``; the syllable count must equal the note count, or the reader stops;
- bar checks ``|`` are verified against the meter, so a misread duration fails loudly;
- a bar that holds only spacers in every staff (a layout device such as Mutopia's ``\\break s1 \\noBreak``) is taken out;
- a tuplet note keeps its written value and its tuplet (a 128th under ``\\times 8/9`` is a 128th, 9:8).

Dynamics, articulations, slurs, markups, overrides, tempo marks and stem directions are read past and not drawn.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

STEPS = "cdefgab"
_DUTCH = {"": 0, "is": 1, "isis": 2, "es": -1, "eses": -2}
_ENGLISH = {"": 0, "s": 1, "sharp": 1, "ss": 2, "x": 2, "sharpsharp": 2, "f": -1, "flat": -1, "ff": -2, "flatflat": -2}
LANGS = {"nederlands": "nederlands", "deutsch": "deutsch", "english": "english"}
_TOKEN = re.compile(r"""
    (?P<ws>\s+)
  | (?P<bcomment>%\{.*?%\})
  | (?P<comment>%[^\n]*)
  | (?P<string>"(?:[^"\\]|\\.)*")
  | (?P<scheme>\#'?\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)|\#"(?:[^"\\]|\\.)*"|\#'?[^\s{}<>|]+)
  | (?P<command>\\[A-Za-z]+(?:-[A-Za-z]+)*|\\[<>!()\[\]\\])
  | (?P<word>[A-Za-z]+)(?P<oct>[',]*)(?P<force>[!?]?)(?P<dur>\d+)?(?P<dots>\.*)
  | (?P<number>\d+(?:/\d+)?)
  | (?P<punct><<|>>|[{}<>|~()\[\]=\-^_.!?*+:])
  | (?P<other>.)
""", re.X | re.S)

ZERO_ARG = {"stemUp", "stemDown", "stemNeutral", "break", "p", "pp", "ppp", "pppp", "mp", "mf", "f", "ff", "fff",
            "ffff", "sf", "sfz", "sff", "sfp", "sp", "spp", "rf", "rfz", "fp", "fz", "<", ">", "!", "(", ")", "[", "]", "noBeam",
            "arpeggio", "fermata", "staccato", "staccatissimo", "accent", "tenuto", "portato", "marcato", "trill",
            "turn", "mordent", "prall", "upbow", "downbow", "sustainOn", "sustainOff", "sostenutoOn", "sostenutoOff",
            "unaCorda", "treCorde", "slurUp", "slurDown", "slurNeutral", "slurDashed", "slurSolid", "tieUp",
            "tieDown", "tieNeutral", "tieDashed", "tieSolid", "numericTimeSignature", "defaultTimeSignature", "compressFullBarRests", "expandFullBarRests", "phrasingSlurUp", "phrasingSlurDown",
            "phrasingSlurNeutral", "oneVoice", "voiceOne", "voiceTwo", "voiceThree", "voiceFour", "cresc", "dim",
            "decresc", "crescTextCresc", "dimTextDim", "pageBreak", "noBreak", "noPageBreak", "startTrillSpan",
            "stopTrillSpan", "dynamicUp", "dynamicDown", "dynamicNeutral", "autoBeamOff", "autoBeamOn", "major",
            "minor", "unfoldRepeats", "shortfermata", "longfermata", "segno", "coda", "flageolet", "open",
            "stopped", "thumb", "mark", "default", "laissezVibrer", "glissando", "startTextSpan", "stopTextSpan",
            "hideNotes", "unHideNotes", "cueDuring", "tupletUp", "tupletDown", "tupletNeutral", "espressivo", "breathe"}
DYN_MARKS = {"p", "pp", "ppp", "pppp", "mp", "mf", "f", "ff", "fff", "ffff", "sf", "sfz", "sff", "sfp", "fp", "fz", "rf", "rfz"}
# drawn on the note they follow (Reading music, 2026-11-29: the Fifth's fermatas and dynamics on the page); every other
# articulation or dynamic word above is still read past
KEPT_MARKS = DYN_MARKS | {"fermata", "arpeggio"}
ONE_ARG = {"accidentalStyle", "tag", "barNumberCheck", "mergeDifferentlyDottedOn", "tupletSpan"}  # tupletSpan: a layout duration (Für Elise, Mutopia 931)
OTTAVA_TYPES = {1: "8va", 2: "15ma", -1: "8vb", -2: "15mb"}  # \ottava #n -> music21's Ottava type
CLEFS = {"treble": "TrebleClef", "violin": "TrebleClef", "G": "TrebleClef", "G2": "TrebleClef",
         "bass": "BassClef", "F": "BassClef", "alto": "AltoClef", "C": "AltoClef", "tenor": "TenorClef",
         "G_8": "Treble8vbClef", "treble_8": "Treble8vbClef", "soprano": "SopranoClef", "mezzosoprano": "MezzoSopranoClef"}
SKIP_CONTEXTS = {"Dynamics", "FiguredBass", "Lyrics", "ChordNames", "FretBoards", "RhythmicStaff"}


class LilyError(ValueError):
    pass


@dataclass
class Tok:
    kind: str
    text: str
    oct: str = ""
    dur: str | None = None
    dots: str = ""
    pos: int = 0


def tokenize(src: str) -> list[Tok]:
    out, i = [], 0
    while i < len(src):
        m = _TOKEN.match(src, i)
        k = "word" if m.group("word") is not None else m.lastgroup
        if k not in ("ws", "comment", "bcomment"):
            if k == "word":
                out.append(Tok("word", m.group("word"), m.group("oct") or "", m.group("dur"), m.group("dots") or "", i))
            else:
                out.append(Tok(k, m.group(k), pos=i))
        i = m.end()
    return out


def expand_includes(src: str, base: Path | None, depth: int = 0) -> str:
    """Inline ``\\include "x.ly"`` from ``base`` (note-name language files are kept as markers)."""
    if depth > 8:
        raise LilyError("\\include nested too deep")

    def rep(m):
        name = m.group(1)
        stem = Path(name).stem
        if stem in LANGS:
            return f'\\language "{stem}"'
        if base is None:
            raise LilyError(f"\\include {name!r}: no folder to read it from")
        p = (base / name).resolve()
        if base.resolve() not in p.parents or not p.exists():
            raise LilyError(f"\\include {name!r}: not found beside the score")
        return expand_includes(p.read_text(encoding="utf-8", errors="replace"), base, depth + 1)

    return re.sub(r'\\include\s+"([^"]+)"', rep, src)


def language(src: str) -> str:
    m = re.findall(r'\\language\s+"(\w+)"', src)
    lang = m[0] if m else "nederlands"
    if lang not in LANGS:
        raise LilyError(f"note-name language {lang!r} not supported")
    return lang


def note_name(w: str, lang: str = "nederlands") -> tuple[int, int] | None:
    """(step 0..6, alteration) for a note name in the given LilyPond language, or None."""
    if not w:
        return None
    if lang == "deutsch":
        if w == "b":
            return 6, -1
        if w.startswith("h"):
            w = "b" + w[1:]
        elif w[0] == "b":
            return None
    if w[0] not in STEPS:
        return None
    s, suf = STEPS.index(w[0]), w[1:]
    if lang == "english":
        return (s, _ENGLISH[suf]) if suf in _ENGLISH else None
    if w[0] in "ae" and suf in ("s", "ses"):  # as, es, ases, eses
        suf = "e" + suf
    return (s, _DUTCH[suf]) if suf in _DUTCH else None


# ---- the music tree

@dataclass
class Ev:
    dur: Fraction
    pitches: list[tuple[int, int, int]]  # (step, alter, octave in music21 numbering); empty = rest
    tie: bool = False
    spacer: bool = False
    written: Fraction | None = None  # the note value as written, before any \\tuplet / \\times scaling
    scale: Fraction = Fraction(1)  # that scaling (8/9 for \\times 8/9: nine notes in the time of eight)
    tied: tuple = ()  # pitches tied on their own inside a chord (<bes'~ c''>, the Fifth's winds)
    marks: tuple = ()  # KEPT_MARKS written after it (\\fermata, \\ff), drawn on it


@dataclass
class Mark:
    kind: str  # clef | key | time | barlen | partial | bar | barline | staff | melisma | name | voice | cadenza | size
    #  | rep_start | rep_end | end_on | end_off | bar_force (repeats="signs": repeat signs and endings as printed)
    value: object


@dataclass
class Seq:
    items: list


@dataclass
class Sim:
    items: list


@dataclass
class Voices:
    parts: list  # [Seq]


@dataclass
class Rep:
    times: int
    body: list
    alts: list[list] = field(default_factory=list)
    unfold: bool = False  # \\repeat unfold: written-out music, never a repeat sign


@dataclass
class Tup:
    scale: Fraction
    body: list


@dataclass
class Grace:
    kind: str  # grace | acciaccatura | appoggiatura
    body: list


@dataclass
class VoiceCtx:
    name: str
    body: list


@dataclass
class StaffNew:
    name: str
    body: object


class _Reader:
    """Parses tokens into the tree. ``vars_`` maps a variable name to its token index; each is parsed once."""

    def __init__(self, toks: list[Tok], lang: str, vars_: dict[str, int], cache: dict):
        self.t, self.i = toks, 0
        self.ref: tuple[int, int] | None = None  # (step, octave) under \relative, else None
        self.dur = Fraction(1)
        self.lang = lang
        self.vars_, self.cache = vars_, cache

    # -- tokens
    def peek(self, k: int = 0) -> Tok | None:
        return self.t[self.i + k] if self.i + k < len(self.t) else None

    def take(self) -> Tok:
        if self.i >= len(self.t):
            raise LilyError("unexpected end of music")
        self.i += 1
        return self.t[self.i - 1]

    def _is(self, text: str, k: int = 0) -> bool:
        t = self.peek(k)
        return t is not None and t.text == text

    # -- values
    def _dur(self, dur: str | None, dots: str, pos: int) -> Fraction:
        if dur is None and self.peek() is not None and self.peek().text in ("\\breve", "\\longa"):
            dur = {"\\breve": "1/2", "\\longa": "1/4"}[self.take().text]
            while self._is("."):
                dots += self.take().text
        if dur is None:
            if dots:
                raise LilyError(f"dots without a duration at {pos}")
            d = self.dur
        else:
            d = Fraction(4) / Fraction(dur) * (2 - Fraction(1, 2 ** len(dots)))
            self.dur = d
        while self._is("*") and self.peek(1) is not None and self.peek(1).kind == "number":
            self.take()
            d = d * Fraction(self.take().text)  # a multiplier does not change the running default
        return d

    def _pitch(self, tok: Tok, ref: tuple[int, int] | None) -> tuple[int, int, int]:
        nn = note_name(tok.text, self.lang)
        if nn is None:
            raise LilyError(f"not a note: {tok.text!r} at {tok.pos}")
        step, alter = nn
        marks = tok.oct.count("'") - tok.oct.count(",")
        if ref is None:
            octave = 3 + marks  # absolute: c is the octave below middle C (music21 octave 3)
        else:
            rs, ro = ref
            base = ro * 7 + rs
            best = min((o * 7 + step for o in (ro - 1, ro, ro + 1)), key=lambda n: abs(n - base))  # within a fourth
            octave = best // 7 + marks
        return step, alter, octave

    def markup_text(self) -> str:
        words: list[str] = []
        t = self.take()
        while t.kind in ("command", "scheme"):
            t = self.take()
        if t.text != "{":
            return t.text.strip('"')
        depth = 1
        while depth:
            t = self.take()
            if t.kind == "punct" and t.text in "{}":
                depth += 1 if t.text == "{" else -1
            elif t.kind in ("word", "string"):
                words.append(t.text.strip('"') + t.oct)
        return " ".join(words)

    def skip_braced(self) -> None:
        depth = 1
        while depth:
            u = self.take()
            if u.kind == "punct" and u.text in ("{", "}"):
                depth += 1 if u.text == "{" else -1

    def skip_arg(self) -> None:
        """Skip one argument: a braced block or a single token."""
        u = self.take()
        if u.text == "{":
            self.skip_braced()

    # -- music
    def block(self) -> list:
        """After ``{``: items up to the matching ``}``."""
        items: list = []
        while not self._is("}"):
            if self.peek() is None:
                raise LilyError("unclosed { }")
            self.item(items)
        self.take()
        return items

    def simultaneous(self) -> object:
        """After ``<<``: parallel elements, or voices split by ``\\\\``."""
        parts: list[list] = [[]]
        while not self._is(">>"):  # under \relative, each part continues from the last pitch before it
            if self.peek() is None:
                raise LilyError("unclosed << >>")
            if self._is("\\\\"):
                self.take()
                parts.append([])
                continue
            self.item(parts[-1])
        self.take()
        if len(parts) > 1:
            return Voices([Seq(p) for p in parts])
        return Sim(parts[0])

    def item(self, items: list) -> None:
        t = self.take()
        if t.kind == "other" and t.text == "\\" and self.peek() is not None and self.peek().text == "~":  # \~ (old syntax, the Fifth's cellos): a tie
            t = self.take()
        if t.kind == "word" and t.dur is None and not t.dots and self.peek() is not None \
                and self.peek().kind == "number" and "/" not in self.peek().text:  # "bf 8.": a spaced duration
            n = self.take()
            dots = ""
            while self._is("."):
                dots += self.take().text
            t = Tok("word", t.text, t.oct, n.text, dots, t.pos)
        if t.kind == "word":
            if t.text in ("r", "s", "R"):
                items.append(Ev(self._dur(t.dur, t.dots, t.pos), [], spacer=t.text == "s"))
                return
            if t.text == "q":
                raise LilyError(f"chord repetition q is not supported (at {t.pos})")
            p = self._pitch(t, self.ref)
            if self.ref is not None:
                self.ref = (p[0], p[2])
            items.append(Ev(self._dur(t.dur, t.dots, t.pos), [p]))
            return
        if t.kind == "punct":
            if t.text == "<":
                ps, ref, first, tied = [], self.ref, None, []
                while True:
                    u = self.take()
                    if u.kind == "punct" and u.text == ">":
                        break
                    if u.kind == "punct" and u.text == "~":  # a tie on the pitch before it only
                        if ps:
                            tied.append(ps[-1])
                        continue
                    if u.kind == "punct" and u.text in "-^_":
                        self.after_prefix()
                        continue
                    if u.kind == "command":
                        continue
                    if u.kind != "word" or u.dur is not None:
                        raise LilyError(f"unexpected {u.text!r} in a chord at {u.pos}")
                    p = self._pitch(u, ref)
                    ps.append(p)
                    if ref is not None:
                        ref = (p[0], p[2])
                    first = first or p
                dur, dots = None, ""
                if self.peek() is not None and self.peek().kind == "number" and "/" not in self.peek().text:
                    dur = self.take().text
                    while self._is("."):
                        dots += self.take().text
                d = self._dur(dur, dots, t.pos)
                if self.ref is not None and first is not None:
                    self.ref = (first[0], first[2])
                items.append(Ev(d, ps, tied=tuple(tied)))
                return
            if t.text == "~":
                for it in reversed(items):
                    if isinstance(it, Ev):
                        it.tie = True
                        break
                return
            if t.text == "|":
                items.append(Mark("bar", t.pos))
                return
            if t.text in "-^_":
                self.after_prefix(items)
                return
            if t.text in "()[]":
                return
            if t.text == ":":  # a stem tremolo (c2:8, the Fifth's strings): drawn and played as the note it marks
                if self.peek() is not None and self.peek().kind == "number":
                    self.take()
                return
            if t.text == "{":
                items.append(Seq(self.block()))
                return
            if t.text == "<<":
                items.append(self.simultaneous())
                return
            raise LilyError(f"unexpected {t.text!r} at {t.pos}")
        if t.kind == "command":
            self.command(t, items)
            return
        if t.kind == "scheme":  # \applyMusic #f, #(set-...) at top level
            return
        raise LilyError(f"unexpected {t.text!r} at {t.pos}")

    def after_prefix(self, items: list | None = None) -> None:
        u = self.take()
        if u.kind == "command" and u.text == "\\markup":
            self.markup_text()
        elif u.kind == "command" and items is not None and u.text[1:] in KEPT_MARKS:
            self.keep_mark(u.text[1:], items)

    @staticmethod
    def keep_mark(name: str, items: list) -> None:
        for it in reversed(items):
            if isinstance(it, Ev):
                if name not in it.marks:
                    it.marks = it.marks + (name,)
                return

    MODIFIERS = ZERO_ARG | ONE_ARG | {"override", "set", "unset", "once", "revert", "temporary"}

    def one_music(self) -> list:
        """The next music expression, as a list of items (modifiers such as \\stemUp before it are read past)."""
        out: list = []
        while not out:
            if self.peek() is None or self._is("}") or self._is(">>"):
                return out
            first = self.peek()
            self.item(out)
            if not out and not (first.kind == "command" and first.text[1:] in self.MODIFIERS):
                return out  # an expression that yields no music (a lyric line, a figured bass)
        return out

    def command(self, t: Tok, items: list) -> None:
        c = t.text[1:]
        if c in self.vars_ and c not in ZERO_ARG:
            items.append(self.variable(c))
            return
        if c in KEPT_MARKS:
            self.keep_mark(c, items)
            return
        if c in ZERO_ARG:
            return
        if c == "transposition":  # \transposition bes: what the staff's written c' sounds as (a B-flat clarinet)
            items.append(Mark("transposition", self._pitch(self.take(), None)))
            return
        if c == "ottava":  # \ottava #1: an 8va bracket over the notes, drawn an octave lower (course ch 7, Mountain King)
            a = self.take().text
            m = re.fullmatch(r"#?\(?\s*([+-]?\d+)\s*\)?", a.strip())
            if not m:
                raise LilyError(f"\\ottava {a!r}: expected a number (#1, #0, #-1)")
            items.append(Mark("ottava", int(m.group(1))))
            return
        if c in ONE_ARG:
            self.take()
            return
        if c == "rest":  # c4\rest: a rest drawn at that pitch
            for it in reversed(items):
                if isinstance(it, Ev):
                    it.pitches = []
                    break
            return
        if c == "skip":
            n = self.take()
            items.append(Ev(self._dur(n.dur if n.kind == "word" else n.text, n.dots, n.pos), [], spacer=True))
            return
        if c in ("melisma", "melismaEnd"):
            items.append(Mark("melisma", c == "melisma"))
            return
        if c in ("tiny", "teeny", "small", "normalsize", "large", "huge"):  # note size: smaller than normal is cue size
            items.append(Mark("size", c in ("tiny", "teeny", "small")))
            return
        if c in ("cadenzaOn", "cadenzaOff"):  # timing stops: the bar holding a cadenza is as long as its music
            items.append(Mark("cadenza", c == "cadenzaOn"))
            return
        if c == "markup":
            self.markup_text()
            return
        if c in ("lyricmode", "figuremode", "chordmode", "lyricsto", "addlyrics", "drummode"):
            while self.peek() is not None and not self._is("{"):
                self.take()
            self.take()
            self.skip_braced()
            return
        if c == "relative":
            if self.peek() is not None and self.peek().kind == "word" and note_name(self.peek().text, self.lang):
                p = self.take()
                ref = (note_name(p.text, self.lang)[0], 3 + p.oct.count("'") - p.oct.count(","))
            else:
                ref = (0, 4)  # \relative { } with no pitch starts from middle C
            old, self.ref = self.ref, ref
            body = self.one_music()
            self.ref = old
            items.extend(body)
            return
        if c == "absolute":
            old, self.ref = self.ref, None
            items.extend(self.one_music())
            self.ref = old
            return
        if c in ("context", "new"):
            kind = self.take().text
            name = None
            if self._is("="):
                self.take()
                name = self.take().text.strip('"')
            if self._is("\\with"):
                self.take()
                self.take()
                self.skip_braced()
            body = self.one_music()
            if kind in SKIP_CONTEXTS:
                return
            if kind == "Staff":
                items.append(StaffNew(name or f"staff{t.pos}", Seq(body)))
                return
            if kind == "Voice" and name:
                items.append(Mark("voice", name))
                items.append(VoiceCtx(name, body))  # ties join notes of the same named voice
                return
            items.extend(body)  # PianoStaff, StaffGroup, ChoirStaff, Voice, Score: containers
            return
        if c in ("grace", "acciaccatura", "appoggiatura", "slashedGrace", "afterGrace"):
            if c == "afterGrace":
                raise LilyError(f"\\afterGrace is not supported (at {t.pos})")
            items.append(Grace(c, self.one_music()))
            return
        if c == "tuplet":
            n, d = (int(x) for x in self.take().text.split("/"))
            if self.peek() is not None and self.peek().kind == "number":
                self.take()  # an optional tuplet span
            items.append(Tup(Fraction(d, n), self.one_music()))
            return
        if c == "times":
            n, d = (int(x) for x in self.take().text.split("/"))
            items.append(Tup(Fraction(n, d), self.one_music()))
            return
        if c == "key":
            p = self.take()
            mode = self.take().text[1:]
            nn = note_name(p.text, self.lang)
            if nn is None or mode not in ("major", "minor"):
                raise LilyError(f"\\key {p.text} {mode}?")
            items.append(Mark("key", (nn, mode)))
            return
        if c == "time":
            a, b = self.take().text.split("/")
            items.append(Mark("time", (int(a), int(b))))
            return
        if c == "partial":
            n = self.take()
            dots = n.dots
            while n.kind == "number" and self._is("."):
                dots += self.take().text
            items.append(Mark("partial", self._dur(n.dur if n.kind == "word" else n.text, dots, n.pos)))
            return
        if c == "clef":
            items.append(Mark("clef", self.take().text.strip('"')))
            return
        if c == "change":
            self.take()  # Staff
            self.take()  # =
            items.append(Mark("staff", self.take().text.strip('"')))
            return
        if c == "tempo":  # \tempo 4 = 100, \tempo "Allegro" 4 = 100, \tempo "Allegro", \tempo \markup {...}
            if self._is("\\markup"):
                self.take()
                self.markup_text()
            elif self.peek().kind == "string":
                self.take()
            if self.peek() is not None and self.peek().kind == "number" and (self._is("=", 1) or self._is(".", 1)):
                n = self.take()
                dots = ""
                while self._is("."):
                    dots += self.take().text
                self.take()  # =
                v = self.take()
                if v.kind == "number" and "/" not in v.text:
                    # the beat (in quarters) and beats per minute; a range (4 = 60-72) keeps its first number
                    beat = Fraction(4) / Fraction(n.text) * (2 - Fraction(1, 2 ** len(dots)))  # not the running default
                    items.append(Mark("tempo", (beat, int(v.text))))
                    if self._is("-") and self.peek(1) is not None and self.peek(1).kind == "number":
                        self.take()
                        self.take()
            return
        if c in ("override", "set", "unset", "once", "revert", "temporary"):
            if c in ("once", "temporary"):
                return
            target = ""
            while True:  # Grob.prop = #value  /  Context.prop = value
                u = self.take()
                if c in ("unset", "revert") and (u.kind == "scheme" or (u.kind == "word" and not u.dots and not self._is("."))):
                    return
                if u.kind == "punct" and u.text == "=":
                    break
                target += u.text
            if self._is("\\markup"):
                self.take()
                value = self.markup_text()
            else:
                value = self.take().text
            if target.endswith("instrumentName"):
                items.append(Mark("name", value.strip('"')))
            elif target.endswith("measureLength"):
                m = re.match(r"#\(ly:make-moment\s+(\d+)\s*/?\s*(\d+)\)", value)
                if not m:
                    raise LilyError(f"measureLength {value!r}?")
                items.append(Mark("barlen", Fraction(4 * int(m.group(1)), int(m.group(2)))))
            return
        if c == "bar":  # a drawn bar line: only a cadenza's end reads it (it closes the cadenza's own bar)
            items.append(Mark("barline", self.take().text))
            return
        if c == "applyMusic":
            self.take()  # #function
            items.extend(self.one_music())
            return
        if c == "repeat":
            kind = self.take().text.strip('"')  # \repeat volta 2 or \repeat "volta" 2
            n = int(self.take().text)
            if kind not in ("volta", "unfold", "percent"):  # percent (bar-repeat signs, the Fifth's horns): written out
                raise LilyError(f"\\repeat {kind} not supported")
            body = self.one_music()
            alts = []
            if self._is("\\alternative"):
                self.take()
                if self.take().text != "{":
                    raise LilyError("\\alternative without { }")
                while not self._is("}"):
                    alts.append(self.one_music())
                self.take()
            items.append(Rep(n, body, alts, unfold=kind in ("unfold", "percent")))
            return
        raise LilyError(f"\\{c} is not supported by studio.lily (at {t.pos})")

    SETTERS = ("\\override", "\\once", "\\set", "\\unset", "\\revert", "\\temporary")

    def variable(self, name: str) -> object:
        if name not in self.cache:
            self.cache[name] = None  # a variable that refers to itself
            r = _Reader(self.t, self.lang, self.vars_, self.cache)
            r.i = self.vars_[name]
            first = r.peek()
            if first is not None and first.kind == "command" and first.text in self.SETTERS:
                # a variable that holds only settings (Mutopia's Chopin Op. 9/2: `ddd = \once \override
                # DynamicLineSpanner #'staff-padding = #0`): no music; its settings are read and the reader stops where
                # they end (it ran on into the next line's `ddd = ...` and stopped at "not a note: 'ddd'")
                out: list = []
                while r.peek() is not None and r.peek().kind == "command" and r.peek().text in self.SETTERS:
                    r.item(out)
                self.cache[name] = Seq(out)
            else:
                self.cache[name] = Seq(r.one_music())
        if self.cache[name] is None:
            raise LilyError(f"\\{name} refers to itself")
        return self.cache[name]


def _variables(toks: list[Tok]) -> dict[str, int]:
    """name -> token index of its value, for top-level ``name = value`` assignments."""
    out, depth = {}, 0
    for i, a in enumerate(toks):
        if a.kind == "punct" and a.text in ("{", "<<"):
            depth += 1
        elif a.kind == "punct" and a.text in ("}", ">>"):
            depth -= 1
        elif depth == 0 and a.kind == "word" and i + 1 < len(toks) and toks[i + 1].text == "=" and not a.oct:
            if i and toks[i - 1].kind == "command":
                continue
            out[a.text] = i + 2
    return out


def _first_score(toks: list[Tok]) -> int:
    for i, a in enumerate(toks):
        if a.text == "\\score" and i + 1 < len(toks) and toks[i + 1].text == "{":
            return i + 2
    raise LilyError("no \\score block")


def _score_block(src: str) -> str:
    m = re.search(r"\\score\s*\{", src)
    if not m:
        raise LilyError("no \\score block")
    depth, i = 1, m.end()
    while depth and i < len(src):
        depth += {"{": 1, "}": -1}.get(src[i], 0)
        i += 1
    return src[m.end():i - 1]


def _lyrics(src: str) -> dict[str, list[tuple[str, str]]]:
    """{voice name: [(syllable, syllabic)]} from the first \\score's ``\\lyricsto "voice" \\verse`` lines."""
    out = {}
    for voice, var in re.findall(r'\\lyricsto\s+"([^"]+)"\s+\\(\w+)', _score_block(src)):
        m = re.search(rf"(?m)^\s*{re.escape(var)}\s*=\s*\\lyricmode\s*\{{(.*?)\}}", src, re.S)
        if not m:
            raise LilyError(f"lyrics \\{var} not found")
        syl, hyph = [], []
        for w in m.group(1).split():
            if w == "--":
                if hyph:
                    hyph[-1] = True
                continue
            if w == "__":
                continue
            syl.append("" if w == "_" else w.replace("_", "\u203f").replace("~", "\u203f"))
            hyph.append(False)
        res, prev = [], False
        for s, h in zip(syl, hyph):
            res.append((s, ("middle" if h else "end") if prev else ("begin" if h else "single")))
            prev = h
        out[voice] = res
    return out


def score_tree(src: str) -> tuple[list[StaffNew], str]:
    """The first \\score's staves (in order) and the note-name language."""
    lang = language(src)
    toks = tokenize(src)
    vars_ = _variables(toks)
    r = _Reader(toks, lang, vars_, {})
    r.i = _first_score(toks)
    body: list = []
    while not r._is("}"):
        if r._is("\\layout") or r._is("\\midi") or r._is("\\header"):
            r.take()
            r.take()
            r.skip_braced()
            continue
        r.item(body)
    staves: list[StaffNew] = []

    def find(node):
        if isinstance(node, StaffNew):
            staves.append(node)
        elif isinstance(node, (Seq, Sim)):
            for x in node.items:
                find(x)
        elif isinstance(node, list):
            for x in node:
                find(x)
        elif isinstance(node, Voices):
            for x in node.parts:
                find(x)
        elif isinstance(node, VoiceCtx):
            find(node.body)

    find(body)
    if not staves:
        raise LilyError("no staves found in the first \\score")
    return staves, lang


# ---- timing

@dataclass
class Timed:
    t: Fraction
    voice: int
    item: object  # Ev or Mark
    order: int
    grace: str | None = None
    ctx: str = "main"


def flatten(node, sink: list, t: Fraction = Fraction(0), voice: int = 1, scale: Fraction = Fraction(1),
            grace: str | None = None, ctx: str = "main", repeats: str = "written") -> Fraction:
    """Lay the tree out in time: appends Timed items to ``sink`` and returns the end time. ``voice`` is the layer a
    note is drawn in; ``ctx`` the LilyPond Voice context it belongs to (ties join notes of one context: the parts
    of a two-voice passage are the contexts "1", "2", ... unless they name their own)."""
    def go(x, t, voice=voice, scale=scale, grace=grace, ctx=ctx):
        return flatten(x, sink, t, voice, scale, grace, ctx, repeats)

    if isinstance(node, list):
        for x in node:
            t = go(x, t)
        return t
    if isinstance(node, Seq):
        return go(node.items, t)
    if isinstance(node, VoiceCtx):
        return go(node.body, t, ctx=node.name)
    if isinstance(node, Sim):
        # << \context Voice = "rh" { } \context Voice = "rl" { } >>: named Voice contexts side by side are separate
        # voices in LilyPond, \\ or not; each name gets its own layer, in the order the names first appear
        def has_notes(x):  # a named Voice of spacers and marks only (the Fifth's "text" voice of rehearsal marks) is no layer
            tmp: list = []
            flatten(x, tmp, t, 1, scale, grace, ctx, repeats)
            return any(isinstance(y.item, Ev) for y in tmp)
        names = list(dict.fromkeys(x.name for x in node.items if isinstance(x, VoiceCtx) and has_notes(x)))
        if len(names) > 1:
            return max([go(x, t, voice=names.index(x.name) + 1 if voice == 1 else voice) if isinstance(x, VoiceCtx) and x.name in names
                        else go(x, t) for x in node.items] or [t])
        return max([go(x, t) for x in node.items] or [t])
    if isinstance(node, Voices):
        return max([go(p, t, voice=k + 1 if voice == 1 else (voice if k == 0 else voice * 10 + k), ctx=str(k + 1)) for k, p in enumerate(node.parts)]
                   or [t])  # inside a voice already numbered (a named Voice), each further part a layer of its own
    if isinstance(node, Rep):
        if repeats == "signs" and not node.unfold:  # as printed: the body once, then each ending in its own bar
            sink.append(Timed(t, voice, Mark("rep_start", None), len(sink)))
            t = go(node.body, t)
            if not node.alts:
                sink.append(Timed(t, voice, Mark("rep_end", None), len(sink)))
            for j, alt in enumerate(node.alts):
                sink.append(Timed(t, voice, Mark("bar_force", None), len(sink)))
                sink.append(Timed(t, voice, Mark("end_on", j + 1), len(sink)))
                t = go(alt, t)
                sink.append(Timed(t, voice, Mark("end_off", j + 1), len(sink)))
                if j < len(node.alts) - 1:
                    sink.append(Timed(t, voice, Mark("rep_end", None), len(sink)))
                    sink.append(Timed(t, voice, Mark("bar_force", None), len(sink)))
            return t
        if repeats == "once" and not node.unfold:  # a performance without the repeat: the body, then its last ending
            t = go(node.body, t)
            return go(node.alts[-1], t) if node.alts else t
        for k in range(node.times):
            t = go(node.body, t)
            if node.alts:
                j = 0 if k < node.times - len(node.alts) + 1 else k - (node.times - len(node.alts))
                t = go(node.alts[j], t)
        return t
    if isinstance(node, Tup):
        return go(node.body, t, scale=scale * node.scale)
    if isinstance(node, Grace):
        tmp: list = []
        flatten(node.body, tmp, t, voice, scale, node.kind, ctx, repeats)
        for x in tmp:  # grace notes take no time of their own: all stand at the main note's moment, in order
            sink.append(Timed(t, x.voice, x.item, len(sink), node.kind, x.ctx))
        return t
    if isinstance(node, StaffNew):
        raise LilyError("a staff inside a staff")
    if isinstance(node, Ev):
        d = node.dur * scale
        if not node.spacer:
            sink.append(Timed(t, voice, Ev(d, node.pitches, node.tie, written=node.dur, scale=scale, tied=node.tied, marks=node.marks), len(sink), grace, ctx))
        return t + d
    if isinstance(node, Mark):
        sink.append(Timed(t, voice, node, len(sink), grace, ctx))
        return t
    raise LilyError(f"cannot time {type(node).__name__}")


def _timing(staves: list[tuple[str, list[Timed]]]) -> tuple[dict, dict, Fraction, list, set]:
    """\\time, Score.measureLength, \\partial and \\cadenzaOn/Off belong to the whole score (LilyPond's Timing is a
    Score property), wherever they are written: ({offset: (n, d)}, {offset: bar length}, pickup, [(cadenza start,
    end)], {offsets of drawn \\bar lines}), all staves merged."""
    times, barlens, pickups, cad, lines = {}, {}, set(), {}, set()
    forced = set()
    for name, ev in staves:
        for x in ev:
            if not isinstance(x.item, Mark) or x.grace:
                continue
            k, v = x.item.kind, x.item.value
            if k == "time":
                if times.get(x.t, v) != v:
                    raise LilyError(f"staff {name}: \\time at {float(x.t)} disagrees with another staff")
                times[x.t] = v
                barlens[x.t] = Fraction(4 * v[0], v[1])
            elif k == "barlen":
                barlens[x.t] = v
            elif k == "partial":
                pickups.add(v)
            elif k == "cadenza":
                cad.setdefault(name, []).append((x.t, v))
            elif k == "barline":
                lines.add(x.t)
            elif k == "bar_force":
                forced.add(x.t)
    if len(pickups) > 1:
        raise LilyError("staves disagree on the pickup")
    spans = set()
    for name, marks in cad.items():
        on = None
        for t, v in sorted(marks, key=lambda m: m[0]):
            if v and on is None:
                on = t
            elif not v and on is not None:
                if t > on:
                    spans.add((on, t))
                on = None
        if on is not None:
            raise LilyError(f"staff {name}: \\cadenzaOn at {float(on)} quarters without \\cadenzaOff")
    lines = frozenset(lines) | {("force", f) for f in forced}  # an ending starts a bar of its own (repeats="signs")
    return times, barlens, (pickups.pop() if pickups else Fraction(0)), sorted(spans), lines


def _bar_starts(barlens: dict, pickup: Fraction, total: Fraction, cadenzas: list = (), lines=frozenset()) -> list[Fraction]:
    """Bar start offsets. A cadenza (\\cadenzaOn ... \\cadenzaOff) stops the bar's clock, as in LilyPond: the bar it
    starts in is longer by the cadenza's length, and no bar line falls inside it. A cadenza that begins a bar and ends
    at a drawn \\bar is a bar of its own, as printed (Chopin's Op. 9/2, bar 32); the clock then starts a full bar."""
    bl = barlens.get(Fraction(0), Fraction(4))

    def stretch(a, length):
        return length + sum(e - c for c, e in cadenzas if a <= c < a + length)

    forced = sorted(f for kind, f in (x for x in lines if isinstance(x, tuple)) if kind == "force")

    def cut(a, b):  # a forced bar start (an ending) between a bar's start and its end ends that bar there
        return next((f for f in forced if a < f < b), b)

    starts = [Fraction(0)]
    s = pickup if pickup else stretch(Fraction(0), bl)
    s = cut(Fraction(0), s)
    while s < total:
        starts.append(s)
        own = next((e for c, e in cadenzas if c == s and e in lines), None)
        s = own if own is not None else cut(s, s + stretch(s, barlens.get(s, bl)))
        bl = barlens.get(starts[-1], bl)
    return starts


def _tuplet_duration(ev: Ev):
    """A tuplet note's music21 duration from its written value and its tuplet, not from its length alone: music21
    cannot name 1/36 of a quarter (a 128th under \\times 8/9, the Pathetique's bar 4) and wrote a "2048th" that
    MusicXML refuses. Nine 128ths in the time of eight: type 128th, tuplet 9:8."""
    from music21 import duration  # noqa: PLC0415

    d = duration.Duration(quarterLength=ev.written)
    if d.type in ("complex", "inexpressible", "zero"):
        return duration.Duration(quarterLength=ev.dur)
    d.appendTuplet(duration.Tuplet(numberNotesActual=ev.scale.denominator, numberNotesNormal=ev.scale.numerator,
                                   durationActual=d.type, durationNormal=d.type))
    if Fraction(d.quarterLength).limit_denominator(100000) != ev.dur:
        raise LilyError(f"a tuplet note of {ev.written} scaled {ev.scale} does not come to {ev.dur}")
    return d


def drop_spacer_bars(staves: list[tuple[str, list[Timed], Fraction]]) -> list[tuple[str, list[Timed], Fraction]]:
    """Bars that hold only spacers (``s1``) in every staff are layout devices, not music: Mutopia's Pathetique puts
    ``\\break s1 \\noBreak`` before its exposition repeat ("KLUDGE ... forces '|:' bar line to appear"), a bar the
    1894 print does not have, and every later bar would be numbered one too high. Such a bar is taken out and the music
    after it moves up by its length; a mark inside it (a \\time, a clef) moves to where the bar was. A bar with a rest
    (``r1``, ``R1``) in any staff is music and stays."""
    times, barlens, pickup, cadenzas, lines = _timing([(n, s) for n, s, _ in staves])
    total = max((e for *_, e in staves), default=Fraction(0))
    starts = _bar_starts(barlens, pickup, total, cadenzas, lines)
    # what a note or rest covers (a rest over several bars, R1*4, covers all of them), not only where it starts
    spans = sorted((x.t, x.t + x.item.dur) for _, sink, _ in staves for x in sink if isinstance(x.item, Ev) and not x.grace)
    empty = []
    for i, s in enumerate(starts):
        nx = starts[i + 1] if i + 1 < len(starts) else total
        if nx > s and not any(a < nx and b > s for a, b in spans):
            empty.append((s, nx))
    if not empty:
        return staves

    def moved(t: Fraction) -> Fraction:
        cut = Fraction(0)
        for s, nx in empty:
            if t >= nx:
                cut += nx - s
            elif t >= s:
                return s - cut
        return t - cut
    out = []
    for name, sink, end in staves:
        out.append((name, [Timed(moved(x.t), x.voice, x.item, x.order, x.grace, x.ctx) for x in sink], moved(end)))
    return out


def to_score(src: str, base: Path | None = None, *, tempo: bool = False, repeats: str = "written"):
    """A music21 Score (one PartStaff per LilyPond staff; a brace for a two-staff piano).

    ``repeats``: "written" (default) writes each \\repeat volta out as LilyPond's MIDI plays it, every ending in turn;
    "once" plays each body once with its last ending, as a performance without the repeat (bars then follow a print
    that numbers its endings alike: the Pathetique's 310). ``tempo``: each readable ``\\tempo 8 = 66`` becomes a tempo
    mark (hidden on the page, as the source shows its tempo words), so timing, audio and notes.json follow the score;
    a ``\\tempo`` with words only keeps the tempo before it. Off by default: renders made before keep their timing."""
    from music21 import bar, chord, clef, duration, dynamics, expressions, instrument, interval, key, layout, meter, note, pitch, spanner, stream, tempo as m21tempo, tie  # noqa: PLC0415
    from music21.note import Lyric  # noqa: PLC0415

    src = expand_includes(src, base)
    numeric = bool(re.search(r"\\numericTimeSignature(?![A-Za-z])", re.sub(r"%[^\n]*", "", src)))  # digits for 4/4 only when asked
    tree, _lang = score_tree(src)
    lyrics = _lyrics(src)
    staves = []
    for st in tree:
        sink: list[Timed] = []
        end = flatten(st.body, sink, repeats=repeats)
        sink.sort(key=lambda x: (x.t, x.order))
        staves.append((st.name, sink, end))
    staves = drop_spacer_bars(staves)
    tempos: dict[Fraction, tuple[Fraction, int]] = {}
    if tempo:  # \tempo belongs to the whole score (LilyPond's Score context): one map, all staves agreeing
        for name, sink, _ in staves:
            for x in sink:
                if isinstance(x.item, Mark) and x.item.kind == "tempo":
                    if tempos.get(x.t, x.item.value) != x.item.value:
                        raise LilyError(f"staves disagree on the tempo at {float(x.t)} quarters: {tempos[x.t]} and {x.item.value}")
                    tempos[x.t] = x.item.value
    times, barlens, pickup, cadenzas, lines = _timing([(n, s) for n, s, _ in staves])
    total = max(e for _, _, e in staves)
    starts = _bar_starts(barlens, pickup, total, cadenzas, lines)
    start_set = set(starts) | {total}
    clef_marks = {name: [(x.t, x.item.value) for x in sink if isinstance(x.item, Mark) and x.item.kind == "clef"]
                  for name, sink, _ in staves}

    # \ottava (a Staff property in LilyPond): per staff, the shift in force from each mark on; the notes keep their sounding
    # pitch and an Ottava spanner over each run tells the engraving to draw them an octave (or two) off, under a bracket
    ott_marks = {name: [(x.t, x.order, x.item.value) for x in sink if isinstance(x.item, Mark) and x.item.kind == "ottava"]
                 for name, sink, _ in staves}

    def clef_at(staff: str, t: Fraction) -> str:
        """The clef a staff shows at time t (its own clef marks; treble when it names none)."""
        cs = clef_marks[staff]
        return next((c for tt, c in reversed(cs) if tt <= t), cs[0][1] if cs else "treble")
    pad = barlens.get(Fraction(0), Fraction(4)) - pickup if pickup else Fraction(0)

    def m21_pitch(p):
        step, alter, octave = p
        q = pitch.Pitch(STEPS[step].upper())
        q.octave = octave
        if alter:
            q.accidental = pitch.Accidental(alter)
        return q

    def bar_of(off):
        lo, hi = 0, len(starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if starts[mid] <= off:
                lo = mid
            else:
                hi = mid - 1
        return lo

    def bar_len(k):
        return (starts[k + 1] if k + 1 < len(starts) else total) - starts[k]

    score = stream.Score()
    for idx, (name, sink, _end) in enumerate(staves):
        ps = stream.PartStaff()
        ps.id = f"P{idx + 1}"
        nb = len(starts)
        content = [dict() for _ in range(nb)]  # bar -> voice -> [(rel, obj, order)]
        extras = [[] for _ in range(nb)]  # bar -> [(rel, obj)] clefs, keys, times
        for off, v in sorted(times.items()):
            ts = meter.TimeSignature(f"{v[0]}/{v[1]}")
            if not numeric and tuple(v) in ((4, 4), (2, 2)):  # LilyPond's default prints C and alla breve, as the old prints do
                ts.symbol = "common" if tuple(v) == (4, 4) else "cut"
            extras[bar_of(off)].append((off - starts[bar_of(off)], ts))
        if idx == 0:  # tempo marks on the first staff only (the engraver keeps the first part's)
            for off, (beat, bpm) in sorted(tempos.items()):
                mm_ = m21tempo.MetronomeMark(number=bpm, referent=duration.Duration(quarterLength=beat))
                mm_.style.hideObjectOnPrint = True
                extras[bar_of(off)].append((off - starts[bar_of(off)], mm_))
        on, busy, voices_named, label, cue = {}, {}, [], None, {}

        def add_clef(k, rel, value):
            if value not in CLEFS:
                raise LilyError(f"clef {value!r} not supported")
            c = getattr(clef, CLEFS[value])()
            if not any(isinstance(o, clef.Clef) and r == rel and type(o) is type(c) for r, o in extras[k]):
                extras[k].append((rel, c))
        prev_tied: dict[str, dict[int, bool]] = {}
        bearers = []
        ott_runs: dict[int, list] = {}  # index of the governing \ottava mark -> [(t, order, object)]
        om = ott_marks[name]

        def ott_at(t_, order):  # (index, shift) of the last \ottava at or before this event, by time then source order
            j = -1
            for i_, (tt, oo, _v) in enumerate(om):
                if (tt, oo) <= (t_, order):
                    j = i_
            return (j, om[j][2]) if j >= 0 else (-1, 0)
        for x in sink:
            it, vo = x.item, x.voice
            k = bar_of(x.t)
            rel = x.t - starts[k]
            if isinstance(it, Mark):
                cur = on.get(vo, name)
                if it.kind == "bar":
                    if x.t not in start_set:
                        raise LilyError(f"staff {name}: bar check failed at {float(x.t)} quarters (source offset {it.value})")
                elif it.kind == "key":
                    (step, alter), mode = it.value
                    tonic = STEPS[step].upper() + {0: "", 1: "#", 2: "##", -1: "-", -2: "--"}[alter]
                    if not any(isinstance(o, key.KeySignature) and r == rel for r, o in extras[k]):
                        extras[k].append((rel, key.KeySignature(key.Key(tonic, mode).sharps)))
                elif it.kind == "clef" and cur == name:
                    add_clef(k, rel, it.value)
                elif it.kind == "staff" and it.value != cur:
                    if it.value not in clef_marks:
                        raise LilyError(f"\\change Staff = {it.value!r}: no such staff")
                    on[vo] = it.value
                    add_clef(k, rel, clef_at(it.value, x.t))
                elif it.kind == "melisma":
                    busy[vo] = it.value
                elif it.kind == "size":
                    cue[vo] = it.value
                elif it.kind == "voice":
                    voices_named.append(it.value)
                elif it.kind == "name":
                    label = it.value
                continue
            ev: Ev = it
            if not x.grace and rel + ev.dur > bar_len(k):
                if ev.pitches:
                    raise LilyError(f"staff {name}: a note crosses a barline at {float(x.t)} quarters")
            pieces = []  # a rest over several bars (R1*10) is one rest per bar
            if not ev.pitches and not x.grace:
                t0, d = x.t, ev.dur
                while d > 0:
                    kk = bar_of(t0)
                    seg = min(d, starts[kk] + bar_len(kk) - t0)
                    rr = note.Rest(quarterLength=seg)
                    if "fermata" in ev.marks and not pieces:
                        rr.expressions.append(expressions.Fermata())
                    pieces.append((kk, t0 - starts[kk], rr))
                    t0, d = t0 + seg, d - seg
                prev_tied[x.ctx] = {}
            else:
                pt = prev_tied.setdefault(x.ctx, {})
                ns, tied_now, sounds = [], {}, False
                for p in ev.pitches:
                    q = m21_pitch(p)
                    n_ = note.Note(q, quarterLength=ev.dur if not x.grace else 1)
                    was = pt.get(q.midi, False) and not x.grace
                    tie_on = ev.tie or p in ev.tied
                    if was:
                        n_.tie = tie.Tie("continue" if tie_on else "stop")
                    elif tie_on and not x.grace:
                        n_.tie = tie.Tie("start")
                    sounds = sounds or not was
                    tied_now[q.midi] = tie_on
                    ns.append(n_)
                if cue.get(vo):  # \\tiny, \\small: cue-size notes (a cadenza's small notes)
                    for n_ in ns:
                        n_.style.noteSize = "cue"
                obj = ns[0] if len(ns) == 1 else chord.Chord(ns, quarterLength=ns[0].quarterLength)
                if cue.get(vo) and len(ns) > 1:
                    obj.style.noteSize = "cue"
                if not x.grace and ev.scale != 1 and ev.written:
                    obj.duration = _tuplet_duration(ev)
                if x.grace:
                    obj.duration.quarterLength = ev.dur
                    obj = obj.getGrace(appoggiatura=x.grace == "appoggiatura")
                else:
                    prev_tied[x.ctx] = {m: t for m, t in tied_now.items() if t}
                    if sounds and vo == 1 and not busy.get(vo):
                        bearers.append(obj)
                if "fermata" in ev.marks and not x.grace:
                    obj.expressions.append(expressions.Fermata())
                if "arpeggio" in ev.marks and len(ns) > 1 and not x.grace:  # a rolled chord (BWV 846's last)
                    obj.expressions.append(expressions.ArpeggioMark())
                j, shift = ott_at(x.t, x.order)
                if shift and on.get(vo, name) == name:
                    ott_runs.setdefault(j, []).append((x.t, x.order, obj))
                pieces.append((k, rel, obj))
            for kk, r_, o in pieces:
                content[kk].setdefault(vo, []).append((r_, o, x.order))
            for dm in ev.marks:  # a dynamic under its note (one per staff and moment)
                if dm in DYN_MARKS and pieces and not any(isinstance(o, dynamics.Dynamic) and r == pieces[0][1] for r, o in extras[pieces[0][0]]):
                    extras[pieces[0][0]].append((pieces[0][1], dynamics.Dynamic(dm)))
        measures = []
        for k in range(nb):
            mm = stream.Measure(number=k if pickup else k + 1)
            for r_, o in extras[k]:
                mm.insert(float(r_), o)
            vs = sorted(content[k])
            blen = bar_len(k)
            multi = len(vs) > 1 or (vs and vs[0] != 1)
            for vo in vs or [1]:
                objs = sorted(content[k].get(vo, []), key=lambda e: (e[0], e[2]))
                holder = stream.Voice(id=str(vo)) if multi else mm
                cur = Fraction(0)
                stem = ("up" if vo % 2 else "down") if multi and vo < 10 else ("up" if (vo % 10) % 2 == 0 else "down") if multi else None
                for r_, o, _ in objs:
                    if stem and not o.isRest:  # two voices on a staff: the first stems up, the second down, as LilyPond's << \\ >>
                        o.stemDirection = stem  # (the MusicXML said nothing, and Verovio crossed BWV 846's left hand: reading lane 2026-11-29)
                    if r_ > cur:  # a gap (a spacer, or a voice that starts late): an invisible rest
                        h = note.Rest(quarterLength=r_ - cur)
                        h.style.hideObjectOnPrint = True
                        holder.insert(float(cur), h)
                    if r_ < cur and not o.duration.isGrace:
                        raise LilyError(f"staff {name}: two notes overlap in voice {vo}, bar {k + 1}")
                    holder.insert(float(r_), o)
                    cur = max(cur, r_ + Fraction(o.quarterLength).limit_denominator(10000))
                if cur < blen and (objs or not multi):
                    h = note.Rest(quarterLength=blen - cur)
                    h.style.hideObjectOnPrint = True
                    holder.insert(float(cur), h)
                if multi:
                    mm.insert(0, holder)
            if k == 0 and pickup:
                mm.paddingLeft = float(pad)
            elif k > 0 and repeats == "signs":  # a first ending shorter than the meter (Für Elise's a'4 in 3/8): short as printed
                nominal = next((v for o, v in sorted(barlens.items(), reverse=True) if o <= starts[k]), Fraction(4))
                if blen < nominal:
                    mm.paddingRight = float(nominal - blen)
            measures.append(mm)
        syl = None
        for v in voices_named:
            if v in lyrics:
                syl = list(lyrics[v])
        if syl is not None:
            if len(syl) != len(bearers):
                raise LilyError(f"staff {name}: {len(syl)} syllables for {len(bearers)} notes")
            for n_, (text, syllabic) in zip(bearers, syl):
                if text:
                    n_.lyrics = [Lyric(text, syllabic=syllabic)]
        _show_accidentals(measures, key)
        if label:
            ps.partName = label
        trn = next((x.item.value for x in sink if isinstance(x.item, Mark) and x.item.kind == "transposition"), None)
        if trn is not None and trn != (0, 0, 4):  # a transposing staff: notes at written pitch, the part says how it sounds
            ins = instrument.Instrument()
            ins.partName = label
            ins.transposition = interval.Interval(pitch.Pitch("C4"), m21_pitch(trn))
            ps.insert(0, ins)
            ps.atSoundingPitch = False
        for mm in measures:
            ps.append(mm)
        measures[-1].rightBarline = bar.Barline("final")
        if repeats == "signs":  # the repeat signs and endings as printed (Verovio plays the repeats for timing and sound)
            idx_of = {st: k for k, st in enumerate(starts)}
            reps = [x for x in staves[0][1] if isinstance(x.item, Mark) and x.item.kind in ("rep_start", "rep_end", "end_on", "end_off")]
            opened = {}
            for x in reps:
                kd = x.item.kind
                if kd == "rep_start" and x.t > 0 and x.t in idx_of:
                    measures[idx_of[x.t]].leftBarline = bar.Repeat(direction="start")
                elif kd == "rep_end":
                    k_end = idx_of.get(x.t, len(starts)) - 1
                    if k_end >= 0:
                        measures[k_end].rightBarline = bar.Repeat(direction="end")
                elif kd == "end_on":
                    opened[x.item.value] = x.t
                elif kd == "end_off" and x.item.value in opened:
                    a = opened.pop(x.item.value)
                    ms_ = [measures[k] for k, st in enumerate(starts) if a <= st < x.t]
                    if ms_:
                        rb = spanner.RepeatBracket(ms_, number=x.item.value)
                        ps.insert(0, rb)
        for j, run in sorted(ott_runs.items()):
            kind = OTTAVA_TYPES.get(om[j][2])
            if kind is None:
                raise LilyError(f"staff {name}: \\ottava #{om[j][2]} not supported")
            objs = [o for _t, _o, o in sorted(run, key=lambda e: (e[0], e[1]))]
            ps.insert(0, spanner.Ottava(*objs, type=kind, transposing=False))
        score.insert(0, ps)
    if len(score.parts) == 2:  # a piano's two staves
        score.insert(0, layout.StaffGroup(list(score.parts), symbol="brace", barTogether=True))
    return score


def _show_accidentals(measures, key_mod) -> None:
    """Accidentals as a print shows them (LilyPond's default style): a sign only where the note's alteration differs
    from the last one of the same letter and octave earlier in the bar, or else from the key signature; none on a tied
    continuation. The reader had set an accidental on every altered note, and the export drew each one (Für Elise's
    second D-sharp in a bar: reading lane 2026-11-29). Sound and spelling are unchanged."""
    from music21 import key as m21key  # noqa: PLC0415
    ks_alter: dict[str, float] = {}
    for mm in measures:
        events = []
        for el in mm.recurse():
            if isinstance(el, m21key.KeySignature):
                events.append((float(el.getOffsetInHierarchy(mm)), 0, el))
            elif getattr(el, "isNote", False) or getattr(el, "isChord", False):
                events.append((float(el.getOffsetInHierarchy(mm)), 1, el))
        events.sort(key=lambda e: (e[0], e[1]))
        state: dict[tuple[str, int], float] = {}
        for _off, kind, el in events:
            if kind == 0:
                ks_alter = {p.step: p.alter for p in el.alteredPitches}
                continue
            tied_on = el.tie is not None and el.tie.type in ("stop", "continue")
            for p in (el.pitches if el.isChord else [el.pitch]):
                alt = p.accidental.alter if p.accidental is not None else 0.0
                want = state.get((p.step, p.octave), ks_alter.get(p.step, 0.0))
                if tied_on:
                    if p.accidental is not None:
                        p.accidental.displayStatus = False
                    continue
                if alt == want:
                    if p.accidental is not None:
                        p.accidental.displayStatus = False
                else:
                    if p.accidental is None:
                        from music21 import pitch as m21pitch  # noqa: PLC0415
                        p.accidental = m21pitch.Accidental("natural")
                    p.accidental.displayStatus = True
                state[(p.step, p.octave)] = alt


def _join_secondary_beams(xml: str) -> str:
    """Inside one beam group, a run of notes that all carry a second (third...) beam is one continuous beam, as LilyPond
    and the prints draw four sixteenths: music21's export broke it after every eighth (K. 525, bars 20-21: the
    reading lane 2026-11-29). Only begin/continue/end runs are joined; hooks stay."""
    import xml.etree.ElementTree as ET  # noqa: PLC0415
    if "<beam" not in xml:
        return xml
    head = xml[:xml.index("<score-partwise")] if "<score-partwise" in xml else ""
    root = ET.fromstring(xml[len(head):])
    for part in root.iter("part"):
        for meas in part.iter("measure"):
            groups, cur = [], []
            for n in meas.iter("note"):
                b1 = next((b for b in n.findall("beam") if b.get("number") == "1"), None)
                if b1 is None:
                    continue
                cur.append(n)
                if b1.text == "end":
                    groups.append(cur)
                    cur = []
            for grp in groups:
                for lvl in ("2", "3", "4"):
                    run = []
                    for n in grp + [None]:
                        b = None if n is None else next((x for x in n.findall("beam") if x.get("number") == lvl and x.text in ("begin", "continue", "end")), None)
                        if b is not None:
                            run.append(b)
                            continue
                        if len(run) >= 2:
                            for i, x in enumerate(run):
                                x.text = "begin" if i == 0 else "end" if i == len(run) - 1 else "continue"
                        run = []
    return head + ET.tostring(root, encoding="unicode")


def ly_to_musicxml(path: Path, *, tempo: bool = False, repeats: str = "written") -> str:
    from .load import _music21_to_musicxml  # noqa: PLC0415

    if repeats not in ("written", "once", "signs"):
        raise ValueError(f"repeats must be 'written', 'once' or 'signs', not {repeats!r}")
    path = Path(path)
    xml = _music21_to_musicxml(to_score(path.read_text(encoding="utf-8", errors="replace"), base=path.parent,
                                        tempo=tempo, repeats=repeats), keep_bars=True)
    xml = _join_secondary_beams(xml)
    if tempo:  # the tempo plays but is not printed (music21 writes a visible metronome mark): keep its <sound> only
        xml = _METRONOME_DIRECTION.sub(r"\1", xml)
    return xml


_METRONOME_DIRECTION = re.compile(r"<direction[^>]*>(?:(?!</direction>).)*?<metronome(?:(?!</direction>).)*?"
                                  r"(<sound tempo=\"[^\"]+\"\s*/>)(?:(?!</direction>).)*?</direction>", re.S)
