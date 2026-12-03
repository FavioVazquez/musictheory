"""Controlled tag vocabulary for score records (eval/PREREGISTRATION.md arms B/B0, director 2026-11-21).

Ingredient categories: spiritual, march, rag, cakewalk, hornpipe, reel, minstrel_song, parlour_song, habanera, danza.
Control categories:    chorale, minuet, waltz, lied, mazurka, nocturne.
Tags are metadata only (never in the ABC). ``rag`` and ``cakewalk`` exclude a record from calib1890; so does a
"coon song" title (tagged minstrel_song + ``coon_song``), because such songs were often ragtime-styled.

Evidence used, per record: title fields (English, German, French, Italian, Polish forms), Humdrum genre/movement
records (!!!AGN, !!!OMD), ABC rhythm field R: (stripped from the ABC itself), the source collection (Bach chorales,
OpenScore Lieder, Joplin) and, for Stephen Foster, a fixed list of his minstrel ("Ethiopian") songs; his other songs
are tagged parlour_song.
"""

from __future__ import annotations

import re

VOCAB = ["spiritual", "march", "rag", "cakewalk", "hornpipe", "reel", "minstrel_song", "parlour_song", "habanera",
         "danza", "chorale", "minuet", "waltz", "lied", "mazurka", "nocturne"]

_PATTERNS = {
    "spiritual": r"\bspirituals?\b|\bjubilee songs?\b|\bslave songs?\b|\bplantation hymns?\b",
    "march": r"\bmarch(?:es)?\b|\bmarsch\b|\bmarche\b|\bmarcia\b|\bmarsz\b|\bmarcha\b|\bquickstep\b|\bpas redoubl[ée]\b",
    "rag": r"\brags?\b|\brag-?time\b|\bragtime\b",
    "cakewalk": r"\bcake[- ]?walks?\b",
    "hornpipe": r"\bhornpipes?\b",
    "reel": r"\breels?\b",
    "habanera": r"\bhabaneras?\b|\bhavanaise\b",
    # v2 (director 2026-11-24, eval tag check finding 4): "danza" counts only as the genre name (the 19th-century
    # Caribbean/Spanish danza): a title "Danza", "Danza No. 3", "Danzas cubanas", "Danza puertorriqueña", not the
    # common noun or verb in a phrase ("Danza Alta", "Danza delle ore", "danza, danza fanciulla", "la tua danza")
    "danza": r"\bdanzas?\b(?=\s*(?:$|[\d(),.;:|\-\u2013]|n[o\u00b0\u00ba]\b|cuban|puerto|portorr|criolla|mexican|venezol|espa\u00f1ol|habaner|tropical))"
             r"|\bdanz[oó]n\b|\bcontradanza\b",
    # v2 (director 2026-11-24, eval tag check finding 3): "choral" as an English adjective (choral songs/works/score/
    # altos/music ...) means choir music, not a chorale; German "Choral" (a chorale) still counts; French "messe
    # chorale" is a choral mass. A Humdrum !!!AGN shared by every file of a collection is not per-work evidence
    # (mtdata.kern_v2: collection-level AGN, e.g. "Choral" on Mendelssohn part-songs).
    "chorale": r"(?<!messe )\bchoral(?:e|es|s)?\b(?!\s+(?:songs?|works?|scores?|study|altos?|sopranos?|tenors?|basses|music|symphon\w*|fantas\w*|societ\w*|parts?|arrangements?|editions?|singing|pieces?|anthems?|odes?|union|evensong)\b)"
               r"|\bchorał\b|\bchoral(?:buch|-?bog|vorspiel|bearbeitung|gesang)|\bkirchenlied",
    "minuet": r"\bminuets?\b|\bmenuett[eo]?s?\b|\bminuetto\b|\bmenuet\b|\btempo di minuetto\b",
    "waltz": r"\bwaltz(?:es)?\b|\bwalzer\b|\bvalses?\b|\bvals\b|\bwalc\b|\bwalce\b",
    "mazurka": r"\bmazurk[ai]s?\b|\bmazurek\b|\bmazurki\b|\bmazur\b",
    "nocturne": r"\bnocturnes?\b|\bnotturno\b|\bnokturn\b|\bnachtstück",
}
_RX = {k: re.compile(v, re.I) for k, v in _PATTERNS.items()}
_COON = re.compile(r"\bcoon\b", re.I)
# v2 protocol (eval/v2/PREREGISTRATION.md section 2; FRAME.md): a flag for H4 reporting, never a selection input and
# not a tag category (so it never drives the test top-up); build_scores keeps it only on records dated <= 1909
_BLUES = re.compile(r"(?i)\bblues\b")
_FOSTER_MINSTREL = re.compile(
    r"susanna|camptown|old folks at home|swanee|kentucky home|massa|old black joe|nelly bly|nelly was a lady|"
    r"uncle ned|ring de banjo|de glendy burk|oh! boys|louisiana belle|old dog tray|dolcy jones|angelina baker|"
    r"my brudder gum|gwine|darkey|darky|de |ole ", re.I)

# Humdrum !!!AGN genre values (often German in Essen) that map to the vocabulary
_AGN = {"chorale": "chorale", "kirchenlied": "chorale", "walzer": "waltz", "marsch": "march",
        "menuett": "minuet", "minuet": "minuet", "mazurka": "mazurka", "nocturne": "nocturne", "lied": None}


def tag(texts: list[str | None], *, source: str = "", rhythm: str | None = None, art_song: bool = False,
        composer: str | None = None) -> list[str]:
    blob = " | ".join(t for t in texts if t)
    out = {k for k, rx in _RX.items() if rx.search(blob)}
    # "rag" only as a genre word: guard against "Rag" in unrelated titles is impossible from text alone, so a title
    # hit is accepted (conservative for calib1890: more exclusion, never less)
    if rhythm:
        r = rhythm.lower()
        for k in ("hornpipe", "reel", "march", "waltz", "minuet", "mazurka"):
            if k in r:
                out.add(k)
    if _COON.search(blob):
        out |= {"minstrel_song", "coon_song"}
    if _BLUES.search(blob):
        out.add("proto_blues")
    src = source.lower()
    if "chorale" in src or "chorales" in src or "praetorius" in src or "flexible_harmonic_chorale" in src:
        out.add("chorale")
    if "joplin" in src and not out & {"march", "waltz"}:
        out.add("rag")  # Joplin's piano pieces not titled march/waltz are rags (conservative for calib1890)
    if art_song:
        out.add("lied")
    if composer and re.search(r"(?i)\bfoster\b", composer) and "foster" in src:
        out.add("minstrel_song" if _FOSTER_MINSTREL.search(blob) else "parlour_song")
    return sorted(out)


def excludes_calib1890(tags: list[str]) -> bool:
    return bool({"rag", "cakewalk", "coon_song"} & set(tags))


_PROTO_BLUES = re.compile(r"(?i)\bblues\b")


def proto_blues(title: str | None, year: int | None) -> bool:
    """PREREGISTRATION v2 section 2: `proto_blues` = the title matches (?i)\\bblues\\b, for an admitted record dated on
    or before 1909. A flag only (never a filter or a detector); added 2026-11-24 before the v2 build freeze."""
    return bool(title and year is not None and year <= 1909 and _PROTO_BLUES.search(title))
