"""Document-level filters for pre-1910 text (REPORT.md section 3-4, notes/text-data.md section 3).

Order per document: date rule (per source, latest year counts) -> boilerplate line stripping -> modern-reprint
markers (reject) -> canary terms (reject) -> post-cutoff years (reject) -> quality (reject) -> kind + tags.
Every rejection returns a short reason so the build logs counts per reason.
"""

from __future__ import annotations

import re

from . import dates

# Always reject the whole document (post-1909 musical or general concepts). Case-insensitive, word-bounded.
# Pre-1910 words that are *allowed* (REPORT.md canary note): rag, ragtime, cakewalk, coon song, blues (melancholy),
# saxophone, Victrola (1906), phonograph, gramophone, Debussy, whole-tone, Schoenberg (alone).
CANARY_MUSIC = [
    r"jazz\w*", r"jass", r"jasz", r"be-?bop", r"boogie-?woogie", r"dixieland", r"tin pan alley",
    r"twelve-?tone", r"dodecaphon\w*", r"serialism", r"atonal\w*", r"musique concr[eè]te", r"electronic music",
    r"stravinsk[yi]\w*", r"gershwin", r"duke ellington", r"pierrot lunaire", r"sacre du printemps", r"rite of spring",
    r"groupe des six", r"hindemith", r"bart[oó]k", r"webern", r"wozzeck", r"prokofie?v", r"shostakovich",
    r"disc jockey", r"crooners?", r"okeh", r"original dixieland", r"rock (?:and|'n'|n') roll", r"rhythm and blues",
    r"swing band", r"big band", r"blue notes?", r"twelve-?bar blues", r"12-bar blues", r"ii-v-i", r"bebop",
    r"ragtime is dead", r"stride piano", r"scat sing\w*", r"blues singer", r"blues song", r"blues band",
]
CANARY_GENERAL = [
    # later-printing publisher ads and WWI/1910s-20s vocabulary found by the 2026-11-21 audit
    r"khaki boys", r"radio boys", r"boy allies", r"aeroplane boys", r"airplane boys", r"motor boys", r"moving picture boys",
    r"motion picture (?:actress|actor|star|boys|girls)", r"film stars?", r"mary pickford", r"charlie chaplin", r"u-boats?",
    r"boche", r"liberty bonds?", r"doughboys?", r"kaiser bill", r"hindenburg line", r"zeppelin raids?",
    r"airplanes?", r"world war", r"great war of 1914", r"bolshevi\w+", r"television", r"league of nations", r"hitler", r"nazis?",
    r"soviet union", r"u\.s\.s\.r", r"radio broadcast\w*", r"talkies", r"transistor", r"quantum mechanics",
    r"theory of relativity", r"photons?", r"atomic bomb", r"penicillin", r"internet", r"armistice day",
]
_CANARY = re.compile(r"\b(?:" + "|".join(CANARY_MUSIC + CANARY_GENERAL) + r")\b")  # applied to lowercased text

# 1890s US popular music: kept for main1909, dropped from calib1890 (and taggable for ablations).
_US_POP = re.compile(r"\b(?:rag-?time|cake[- ]?walks?|coon[- ]songs?|scott joplin|ben harney|two-step)\b")
# Context flags (not rejections): pre-1910 but forward-looking; tagged for the Dvorak-style ablation.
_FORWARD = re.compile(r"\b(?:negro melodies|plantation songs?|jubilee singers|slave songs?|spirituals?)\b")

# Lines that come from digitisation, libraries or reprints (dropped).
_BOILER_LINE = re.compile(  # applied to lowercased lines
    r"digiti[sz]ed\s+by|internet\s+archive|google|hathi\s*trust|https?:|www\.|archive\.org|\.com\b|\.org\b"
    r"|wayback|microsoft|with\s+funding\s+from|in\s+20\d\d\s+with|presented\s+to\s+the\s+library|"
    r"university\s+of\s+toronto|harvard\s+college\s+library|bequest\s+of|from\s+the\s+library\s+of|"
    r"library\s+of\s+congress|copyright\s+deposit|bought\s+with\s+the\s+income|"
    r"project\s+gutenberg|distributed\s+proofread|transcriber'?s?\s+note|\be-?texts?\b"
    r"|\be-?books?\b|this\s+file\s+was|scanned\s+by|\bocr\b|call\s+number|\bbarcode\b|^\s*class\s*_|^\s*book\s*_"
    r"|bookkeeper|preservationtechnologies|preservation\s+technologies|neutralizing\s+agent|treatment\s+date|"
    r"paper\s+preservation|due\s+on\s+the\s+last\s+date|circulation\s+desk|regional\s+library\s+facility|\bld\s*21-|"
    r"reproduction\s+of\s+a\s+library\s+book|universally\s+accessible|[?&]id=\w{6,}|renewals?\s+(?:may|only)|"
    r"date\s+due|this\s+book\s+is\s+due|interlibrary|university\s+of\s+california\s+library|^\s*produced\s+by\s+\w"
)
# Reject the whole document: a modern reprint or edition (anywhere in the text).
_REPRINT = re.compile(  # applied to lowercased text
    r"dover\s+publications|\bisbn\b|library\s+of\s+congress\s+catalog|printed\s+in\s+(?:the\s+)?u\.?\s?s\.?\s?a"
    r"|copyright,?\s*(?:©\s*)?(?:by\s+)?(?:19[1-9]\d|20\d\d)|©\s*(?:19|20)\d\d|\bfacsimile\b|nachdruck|"
    r"reprint(?:ed)?\s+(?:in\s+)?(?:19[1-9]\d|20\d\d)|b[äa]renreiter|georg\s+olms|broude\s+brothers|da\s+capo\s+press"
    r"|scholarly\s+press|ams\s+press|kessinger|forgotten\s+books|bibliolife|nabu\s+press|general\s+books\s+llc"
    r"|introduction\s+to\s+the\s+dover\s+edition|unabridged\s+(?:and\s+unaltered\s+)?republication"
)
_GUT_START = re.compile(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n", re.I)
_GUT_END = re.compile(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG", re.I)
_LATE_YEAR = re.compile(r"(?<![\d.,£$#])(19[1-9]\d|20[0-2]\d)(?![\d,])")
# a 1910-2029 number that is a quantity, not a date (strict mode ignores these)
_QUANTITY_AFTER = re.compile(
    r"\s*(?:miles?|pounds?|lbs?|feet|ft\.?|yards?|acres?|tons?|men|women|persons|people|souls|inhabitants|dollars|"
    r"francs|marks|florins|rupees|l\.|s\.|d\.|head|cattle|sheep|horses|copies|pages|volumes|members|square|cubic|bushels|"
    r"gallons|quarters|inches|metres|meters|kilo\w*|gram\w*|times|years|lines|verses|houses|guns|ships|vessels|"
    r"children|boys|girls|students|pupils|names|signatures|votes|soldiers|troops|killed|wounded|prisoners|"
    r"of\s+(?:the|whom|which|these|them)|out\s+of|per\s+cent)\b", re.I)

MUSIC_TITLE = re.compile(
    r"(?i)\b(?:music\w*|harmony|counterpoint|thorough-?\s?bass|figured bass|fugue|orchestra\w*|instrumentation|"
    r"pianoforte|piano|organ(?:ist)?s?|violins?|singing|vocal|psalmody|hymn[- ]tunes?|opera|oratorio|sonatas?|"
    r"symphon\w+|acoustics|melod\w+|ballads?|songs?|composers?|musicians?|minstrel\w*|choirs?|choral|glees?|"
    r"madrigals?|concerts?|tonic sol-?fa)\b")
MUSIC_TERMS = re.compile(
    r"\b(?:counterpoint|cadences?|tonic|sub-?dominant|modulat\w+|semitones?|crotchets?|quavers?|semi-?breves?|"
    r"minims?|symphon\w+|sonatas?|fugues?|overtures?|orchestra\w*|oratorios?|pianoforte|sopranos?|contraltos?|"
    r"chords?|harmonies|harmonic|melod\w+|violins?|violoncellos?|composers?|concertos?|octaves?|intervals?|"
    r"thorough-?bass|staccato|legato|andante|allegro|adagio|crescendo|diminuendo|arpeggio\w*|recitative|aria)\b")


def latest_year(text: str | None) -> int | None:
    return dates.latest_year(text)


_GUT_SMALLPRINT = re.compile(r"\*END\*?\s*THE SMALL PRINT[^\n]*\n", re.I)
_GUT_END_OLD = re.compile(r"end of (?:the )?project gutenberg", re.I)


def strip_gutenberg(text: str) -> str:
    """Cut Project Gutenberg headers/licences (modern *** markers and the older 'SMALL PRINT' / 'End of' forms)."""
    m = _GUT_START.search(text)
    if m:
        text = text[m.end():]
    m = _GUT_SMALLPRINT.search(text)
    if m and m.start() < len(text) // 3:
        text = text[m.end():]
    m = _GUT_END.search(text)
    if m:
        text = text[:m.start()]
    ends = [m.start() for m in _GUT_END_OLD.finditer(text) if m.start() > len(text) * 0.5]
    if ends:
        text = text[:ends[0]]
    return text


_BOILER_ANY = re.compile(_BOILER_LINE.pattern.replace("^", "(?m:^)"))


_TRANSCRIBER = re.compile(r"\[\s*transcriber'?s?\s+notes?[^\]]{0,4000}\]", re.I)


def clean(text: str) -> tuple[str, int]:
    """Drop boilerplate lines, rejoin hyphenated line breaks, collapse blank runs. Returns (text, lines dropped)."""
    out, dropped = [], 0
    text = _TRANSCRIBER.sub("", text)
    if _BOILER_ANY.search(text.lower()):
        for ln in text.split("\n"):
            if _BOILER_LINE.search(ln.lower()):
                dropped += 1
                continue
            out.append(ln.rstrip())
        t = "\n".join(out)
    else:
        t = text
    t = re.sub(r"(\w)-\n(\w)", r"\1\2", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    t = re.sub(r"[ \t]{2,}", " ", t)
    return t.strip(), dropped


def quality(text: str) -> float:
    """Share of whitespace tokens that look like words (letters, optional trailing punctuation)."""
    n = len(text.split())
    if not n:
        return 0.0
    return len(_WORDLIKE.findall(text)) / n


_WORDLIKE = re.compile(r"(?<!\S)[\"'(\[]?[A-Za-z][a-z]*(?:['-][a-z]+)?[.,;:!?\"')\]]*(?!\S)")


def music_density(text: str) -> tuple[int, float]:
    hits = len(MUSIC_TERMS.findall(text.lower()))
    words = max(1, len(text.split()))
    return hits, 1000.0 * hits / words


def late_date_years(text: str) -> list[str]:
    """1910-2029 numbers that are not followed by a quantity word."""
    return [m.group(1) for m in _LATE_YEAR.finditer(text) if not _QUANTITY_AFTER.match(text, m.end())]


def check(text: str, *, year: int | None, title: str = "", min_quality: float = 0.70, min_chars: int = 300,
          strict_years: int = 3, strict_dates: bool = False) -> tuple[str | None, dict]:
    """strict_dates=True (books): any 1910-2029 number outside a quantity context rejects the document."""
    """Run the content filters on an already date-checked document.

    Returns (reject_reason or None, info) where info has the cleaned text, kind, tags and experiments."""
    info: dict = {}
    if year is None:
        return "undated", info
    if year > dates.CUTOFFS["main1909"]:
        return "after cutoff", info
    if _REPRINT.search(text.lower()):
        return "modern reprint marker", info
    text, dropped = clean(text)
    low, tlow = text.lower(), (title or "").lower()
    info["boiler_lines"] = dropped
    if len(text) < min_chars:
        return "too short", info
    m = _CANARY.search(low) or _CANARY.search(tlow)
    if m:
        info["canary"] = m.group(0)
        return "canary term", info
    late = late_date_years(text) if strict_dates else _LATE_YEAR.findall(text)
    head = text[: max(2000, len(text) // 20)]
    if (strict_dates and late) or len(late) >= strict_years or _LATE_YEAR.search(head) or _LATE_YEAR.search(title or ""):
        info["late_years"] = late[:5]
        return "post-1909 years", info
    q = quality(text)
    info["quality"] = round(q, 3)
    if q < min_quality:
        return "low OCR quality", info
    hits, dens = music_density(text)
    tags = []
    if _US_POP.search(low) or _US_POP.search(tlow):
        tags.append("us_popular_1890s")
    if _FORWARD.search(low):
        tags.append("forward_looking")
    title_music = bool(MUSIC_TITLE.search(title or ""))
    long_doc = len(text) > 20000
    if (title_music and dens >= 2) or (dens >= 12 and hits >= (40 if long_doc else 6)):
        kind = "music_prose"
    else:
        kind = "general"
    exps = ["main1909"]
    if year <= dates.CUTOFFS["calib1890"] and "us_popular_1890s" not in tags:
        exps.append("calib1890")
    info.update(text=text, kind=kind, tags=tags, experiments=exps, music_hits=hits, music_density=round(dens, 2))
    return None, info
