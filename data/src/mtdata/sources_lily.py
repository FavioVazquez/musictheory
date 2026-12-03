"""LilyPond sources converted with python-ly (Frescobaldi project, NL, GPL) to MusicXML, then canonicalized.

Slave Songs of the United States (Allen, Ware & Garrison, New York 1867): Marcus Brinkmann's digital edition (2007,
CC BY-SA 2.0+), 144 LilyPond files, fetched from the Wayback Machine (sha256 621c5f27...). Each song is dated by the
1867 print. Lyrics, the MIDI score (which unfolds repeats) and commented-out variants are removed before conversion.
Faithfulness gate: an independent count of note tokens in the LilyPond music must match the converted note count.
"""

from __future__ import annotations

import os
import re
import subprocess

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SLAVE_DIR = os.path.join(DATA, "raw", "slave_songs", "x", "slave-songs-1.0-alpha")
XML_DIR = os.path.join(DATA, "work", "lily_xml")


def _remove_block(text: str, start_rx: str) -> str:
    """Remove every block that starts at start_rx (ending with '{') up to its matching '}'."""
    out, pos = [], 0
    for m in re.finditer(start_rx, text):
        if m.start() < pos:
            continue
        depth, i = 1, m.end()
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        out.append(text[pos:m.start()])
        pos = i
    out.append(text[pos:])
    return "".join(out)


def clean_ly(text: str) -> str:
    text = re.sub(r"%\{.*?%\}", "", text, flags=re.S)
    text = re.sub(r"%[^\n]*", "", text)
    for rx in (r"\\lyricsto\s*\"[^\"]*\"\s*\\new\s+Lyrics\s*\{", r"\\new\s+Lyrics\s*\{", r"\\addlyrics\s*\{",
               r"\\lyricmode\s*\{", r"\\header\s*\{"):
        text = _remove_block(text, rx)
    # drop \score blocks that produce MIDI (they unfold repeats); keep the layout score
    parts, pos = [], 0
    for m in re.finditer(r"\\score\s*\{", text):
        if m.start() < pos:
            continue
        depth, i = 1, m.end()
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        block = text[m.start():i]
        parts.append(text[pos:m.start()])
        if "\\midi" not in block:
            parts.append(block)
        pos = i
    parts.append(text[pos:])
    return "".join(parts)


_NOTE = re.compile(r"(?<![\\\w#'])([a-g](?:isis|eses|is|es)?)([',]*)(\d+\.*)?(?![a-z])")


def ly_note_count(text: str) -> int:
    """Independent count of sounding notes in cleaned absolute-mode LilyPond music (chord tones each count; tied
    continuations count, as in the MusicXML; rests r/R and spacers s are not notes)."""
    t = re.sub(r"\"[^\"]*\"", "", text)
    t = re.sub(r"\\key\s+[a-g](?:isis|eses|is|es)?\s*\\\w+", " ", t)
    t = re.sub(r"\\time\s+\d+/\d+|\\partial\s+\d+\.*|\\clef\s+\"?[\w^_-]+\"?|\\repeat\s+\w+\s+\d+", " ", t)
    t = re.sub(r"\\(?:set|override|revert)\b[^\n]*", " ", t)
    t = re.sub(r"\\(?:times|tuplet)\s+\d+/\d+", " ", t)
    t = re.sub(r"\\[A-Za-z]+", " ", t)
    t = re.sub(r"#'?\S+", " ", t)
    t = re.sub(r"\b[A-Za-z]+\s*=", " ", t)   # assignments like "melody ="
    return len(_NOTE.findall(t))


def voice_music(cleaned: str) -> str | None:
    """The music block(s) of the voice context(s): python-ly cannot convert the top-level ``melody = << >>``
    assignment these files use, so the music is re-wrapped in a bare ``{ }`` (one staff; layout commands dropped)."""
    blocks = []
    for m in re.finditer(r"\\context\s+Voice(?:\s*=\s*\"[^\"]*\")?\s*\{", cleaned):
        depth, i = 1, m.end()
        while i < len(cleaned) and depth:
            depth += {"{": 1, "}": -1}.get(cleaned[i], 0)
            i += 1
        blocks.append(cleaned[m.end():i - 1])
    if len(blocks) != 1:
        return None
    body = "\n".join(ln for ln in blocks[0].split("\n")
                     if not re.match(r"\s*\\(?:set|override|revert|autoBeamOff|autoBeamOn|stemUp|stemDown|stemNeutral)\b", ln))
    return "\\version \"2.10.5\"\n{\n" + body + "\n}\n"


def convert(ly_path: str, xml_path: str) -> str | None:
    os.makedirs(os.path.dirname(xml_path), exist_ok=True)
    with open(ly_path, encoding="utf-8", errors="replace") as fh:
        cleaned = voice_music(clean_ly(fh.read()))
    if cleaned is None:
        return "not exactly one voice block (multi-voice song): skipped"
    tmp = xml_path + ".ly"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(cleaned)
    r = subprocess.run(["ly", "musicxml", "-o", xml_path, tmp], capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not os.path.exists(xml_path):
        return f"python-ly failed: {(r.stderr or '').strip().splitlines()[-1:] }"
    return None


def slave_song_rows() -> list[dict]:
    rows = []
    if not os.path.isdir(SLAVE_DIR):
        return rows
    for f in sorted(os.listdir(SLAVE_DIR)):
        if not f.endswith(".ly"):
            continue
        ly = os.path.join(SLAVE_DIR, f)
        with open(ly, encoding="utf-8", errors="replace") as fh:
            src = fh.read()
        m = re.search(r"Score sheet for \"([^\"]+)\"", src)
        title = m.group(1) if m else f
        xml = os.path.join(XML_DIR, "slave-songs", f.replace(".ly", ".xml"))
        err = None if os.path.exists(xml) else convert(ly, xml)
        rows.append({
            "id": f"slave-songs-1867:{f[:-3]}", "source": "brinkmann/slave-songs-1867",
            "source_path": os.path.relpath(xml, DATA), "format": "musicxml", "title": title,
            "composer": None, "composer_birth": None, "composer_death": None, "year": 1867,
            "year_source": "collection:Allen, Ware & Garrison, Slave Songs of the United States, New York 1867",
            "first_pub_year": 1867, "edition": "Brinkmann digital edition 2007 (LilyPond, CC BY-SA 2.0+)",
            "edition_year": 2007, "license": "CC BY-SA 2.0+ (Marcus Brinkmann 2007 digital edition)",
            "license_class": "open", "role": "train", "tags": ["spiritual", "post_cutoff_edition"],
            "date_reason": "" if not err else err, "editorial_sigs": [],
            "_ly_notes": ly_note_count(voice_music(clean_ly(src)) or ""), "_conv_error": err,
        })
    return rows
