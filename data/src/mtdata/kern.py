"""Humdrum **kern sources: reference-record parsing, per-source date rules, editorial-layer stripping.

Each kern file becomes one registry row. The date rule (mtdata.dates) is applied per work:
  composed works (have !!!COM): !!!ODT -> !!!PDT -> composer death (!!!CDT or the composer table) as upper bound;
  folk/anonymous works: the dated source collection (per-repo table, Essen per EsAC database, or !!!YOR year).
!!!YOR on a *composed* work names the edition encoded, not the composition, so it never dates a composed work;
an edition after the cutoff is recorded as the tag ``post_cutoff_edition`` (notes are kept: only pitch, rhythm and
metre reach the ABC, and every editorial layer is dropped or stripped below).
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from . import dates

# --------------------------------------------------------------------------------------------- source table
# repo dir (data/raw/github/<owner>__<repo>) -> rules. ``include`` False = fetched but never a training source.
# ``collection_year`` dates folk/anonymous items by the source collection (with its evidence).
# ``composer`` supplies a composer for repos whose files carry none.


@dataclass
class KernSource:
    repo: str
    license: str
    license_class: str  # open | nc | research_only
    role: str = "train"  # train | reference_only | exclude
    composer: tuple[str, int, int] | None = None
    collection_year: tuple[int, str] | None = None
    tags: list[str] = field(default_factory=list)
    note: str = ""
    pdt_is_edition: bool = False  # this repo's !!!PDT is the date of a modern edition, not first publication


UNSTATED = "no licence file in repo (Humdrum/CCARH encoding; treat as research-only)"
CCARH = "CCARH MuseData licence (academic research, single-user, no commercial derivatives)"

KERN_SOURCES: dict[str, KernSource] = {s.repo: s for s in [
    KernSource("craigsapp__bach-370-chorales", "CC BY-NC-SA 4.0 (repo LICENSE.txt)", "nc"),
    KernSource("craigsapp__art-of-the-fugue", CCARH, "research_only"),
    KernSource("craigsapp__bach-musical-offering", CCARH, "research_only"),
    KernSource("craigsapp__beethoven-piano-sonatas", UNSTATED, "research_only"),
    KernSource("craigsapp__beethoven-string-quartets", CCARH, "research_only"),
    KernSource("craigsapp__chopin-mazurkas", CCARH, "research_only"),
    KernSource("craigsapp__chopin-preludes", CCARH, "research_only"),
    KernSource("craigsapp__erk-liederschatz", CCARH, "research_only",
               collection_year=(1890, "Erk, Deutscher Liederschatz (Peters, c.1859-1872); ODT per song when present"),
               note="anonymous songs dated by the collection; composed songs by ODT/CDT"),
    KernSource("craigsapp__haydn-piano-sonatas", "CC BY-NC-SA 4.0 (repo LICENSE.txt)", "nc"),
    KernSource("craigsapp__hummel-preludes", CCARH, "research_only"),
    KernSource("craigsapp__mozart-piano-sonatas", "CC BY-NC-SA 4.0 (repo LICENSE.txt)", "nc"),
    KernSource("craigsapp__scarlatti-keyboard-sonatas", "CC BY-NC-SA 4.0 (repo LICENSE.txt)", "nc",
               pdt_is_edition=True, note="!!!PDT 1906-1913 is the Longo edition; dated by composer death (1757)"),
    KernSource("craigsapp__Musikalisches-Wuerfelspiel", CCARH, "research_only"),
    KernSource("craigsapp__joplin", "CC BY-NC-SA 4.0 (repo LICENSE.txt)", "nc",
               note="<=1909 -> main1909 (tagged rag, never calib1890); 1912-1935 -> reference"),
    KernSource("humdrum-tools__bach-wtc", CCARH, "research_only"),
    KernSource("humdrum-tools__inventions", CCARH, "research_only"),
    KernSource("humdrum-tools__schubert-songs", CCARH, "research_only"),
    KernSource("humdrum-tools__foster-songs", UNSTATED, "research_only",
               composer=("Foster, Stephen Collins", 1826, 1864), tags=["us_popular_19c"],
               note="encoded from a Dover songbook; notes only"),
    KernSource("humdrum-tools__child-ballads", UNSTATED, "research_only", role="exclude",
               note="Bronson, Traditional Tunes of the Child Ballads (1959-72): post-cutoff transcriptions"),
    KernSource("humdrum-tools__liber-usualis", UNSTATED, "research_only", role="exclude",
               note="Liber Usualis, Desclee 1961 edition: Solesmes rhythmic edition after the cutoff"),
    KernSource("humdrum-tools__liber-usualis-ddmal", UNSTATED, "research_only", role="exclude",
               note="Liber Usualis, Desclee 1961 edition"),
    KernSource("humdrum-tools__gershwin-songs", UNSTATED, "research_only",
               role="reference_only", composer=("Gershwin, George", 1898, 1937), tags=["post1911_reference"],
               note="no per-song dates in the files: not admitted anywhere until dated"),
    KernSource("musedata__humdrum-bach-brandenburg", CCARH, "research_only"),
    KernSource("musedata__humdrum-bach-chorales-185", CCARH, "research_only"),
    KernSource("musedata__humdrum-corelli", CCARH, "research_only"),
    KernSource("musedata__humdrum-haydn-quartets", CCARH, "research_only"),
    KernSource("musedata__humdrum-haydn-symphonies", CCARH, "research_only"),
    KernSource("musedata__humdrum-mozart-quartets", CCARH, "research_only"),
    KernSource("musedata__vivaldi", CCARH, "research_only"),
    KernSource("hleveillegauvin__KernScores", UNSTATED, "research_only", role="exclude",
               note="contains 1950s jazz trumpet solo transcriptions (JazzTrumpet/); excluded entirely (audit 2026-11-21)"),
    KernSource("DDMAL__Flexible_harmonic_chorale_annotations", "GPL-3.0 (repo LICENSE)", "open",
               note="Praetorius chorale harmonisations; dated by CDT"),
    KernSource("TassoInMusicProject__tasso-scores", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__lassus-geistliche-psalmen", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__ulenberg-psalmen-davids", UNSTATED, "research_only"),
    KernSource("benory__1520s-project-scores", "CC BY-NC 4.0 (repo LICENSE.txt)", "nc", pdt_is_edition=True,
               collection_year=(1550, "1520s Project scope: music of ca.1510-ca.1540 by year of first source"
                                      " (README); 1550 used as a conservative bound")),
    KernSource("SEILSdataset__SEILSdataset", "CC BY-NC-SA 4.0 (repo LICENSE.txt)", "nc",
               collection_year=(1582, "SEILS: madrigals from the anthology Il Lauro Secco, Ferrara: Baldini 1582"
                                      " (README)")),
    KernSource("ccarh__essen-folksong-collection", CCARH + " / estate of H. Schaffrath", "research_only",
               note="dated per EsAC database (ESSEN_DATABASES)"),
    KernSource("pl-wnifc__humdrum-polish-scores", "CC BY 4.0 (!!!YEM)", "open"),
    KernSource("pl-wnifc__humdrum-chopin-first-editions", "CC BY 4.0 (repo LICENSE.txt)", "open",
               composer=("Chopin, Fryderyk", 1810, 1849), note="one edition per work (dedup by opus/number)"),
]}

# EsAC database (``!!!ONB: ESAC ... Database: X``) -> (latest publication year of the printed source, evidence).
# Databases not listed are excluded (undated or collected after the cutoff). Filled from the fact-check of
# 2026-11-21 (handoff/lanes/data.md "Decided").
ESSEN_DATABASES: dict[str, tuple[int, str]] = {
    "ERK1": (1894, "Erk & Boehme, Deutscher Liederhort, 1893-1894"),
    "ERK2": (1894, "Erk & Boehme, Deutscher Liederhort, 1893-1894"),
    "ERK3": (1894, "Erk & Boehme, Deutscher Liederhort, 1893-1894"),
    "BOEHME": (1895, "Boehme, Volksthuemliche Lieder der Deutschen im 18. und 19. Jahrhundert, 1895"),
    "ZUCCAL": (1840, "Kretzschmer & Zuccalmaglio, Deutsche Volkslieder mit ihren Original-Weisen, 1838-1840"),
    "ALTDEU": (1877, "Boehme, Altdeutsches Liederbuch, 1877"),
    "KINDER": (1897, "Boehme, Deutsches Kinderlied und Kinderspiel, 1897 (K0001-K2999 only)"),
}
# Excluded: ERK5 (not Erk-Boehme, source unknown), FINK (edition used unverified), DVA (20th-century field
# records), VARIANT, TEST. BALLADE (DVA edition 1935-1996) is dated per item by the year its own comment gives for
# the printing of the melody ("1539 gedruckt"); items only written down ("aufgezeichnet") are excluded under the
# availability rule; tagged post_cutoff_edition.
# availability rule (INTENT.md, 2026-11-21): folk material counts only if printed by the cutoff, so only "gedruckt"
_BALLADE_DATE = re.compile(r"(\d{4})(?:\s*/\s*\d{4})*[^\n]*?gedruckt", re.I)

# ------------------------------------------------------------------------------------------ record parsing

_REF = re.compile(r"^!!!([^:\s]+):\s?(.*)$")


def read_refs(path: str) -> tuple[dict[str, list[str]], list[str]]:
    """Reference records ({key: [values]}) and the free '!!' global comments of a kern file."""
    refs: dict[str, list[str]] = {}
    comments: list[str] = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            if ln.startswith("!!!"):
                m = _REF.match(ln.rstrip("\n"))
                if m:
                    refs.setdefault(m.group(1), []).append(m.group(2).strip())
            elif ln.startswith("!!") and not ln.startswith("!!!!"):
                comments.append(ln[2:].strip())
    return refs, comments


def first(refs: dict[str, list[str]], *keys: str) -> str | None:
    for k in keys:
        for v in refs.get(k, []):
            if v:
                return v
    return None


def editorial_signifiers(refs: dict[str, list[str]]) -> list[str]:
    """Signifiers declared by '!!!RDF**kern: X = editorial accidental ...'."""
    sigs = []
    for v in refs.get("RDF**kern", []):
        m = re.match(r"^\s*(\S+)\s*=\s*(.*)$", v)
        if m and "editorial accidental" in m.group(2).lower():
            sigs.append(m.group(1))
    return sigs


def strip_editorial_accidentals(text: str, sigs: list[str]) -> tuple[str, int]:
    """Remove accidentals that the file marks as editorial, leaving the note as written in the source."""
    if not sigs:
        return text, 0
    alt = "|".join(re.escape(s) for s in sorted(sigs, key=len, reverse=True))
    pat = re.compile(r"(\d\.*[A-Ga-g]+)(#{1,3}|-{1,3}|n)(?:X)?(?:" + alt + r")")
    out, n = [], 0
    for ln in text.split("\n"):
        if ln.startswith(("!", "*", "=")) or not ln:
            out.append(ln)
            continue
        new, k = pat.subn(r"\1", ln)
        n += k
        out.append(new)
    return "\n".join(out), n


# ------------------------------------------------------------------------------------------ dating


@dataclass
class Dated:
    year: int | None
    year_source: str
    first_pub_year: int | None
    composer: str | None
    birth: int | None
    death: int | None
    tags: list[str]
    edition: str | None
    edition_year: int | None
    reason: str = ""


def date_kern(src: KernSource, rel: str, refs: dict[str, list[str]], comments: list[str],
              composer_table: dict[str, tuple[int | None, int | None]]) -> Dated:
    tags = list(src.tags)
    com = first(refs, "COM", "COA", "COS")
    birth, death = dates.parse_cdt(first(refs, "CDT"))
    if src.composer and not com:
        com, birth, death = src.composer
    if com and death is None and com in composer_table:
        b, d = composer_table[com]
        birth = birth or b
        death = d
    odt = first(refs, "ODT")
    pdt = None if src.pdt_is_edition else first(refs, "PDT")
    yor = " ".join(refs.get("YOR", []) + refs.get("YOR1", []) + refs.get("YOR2", []) + refs.get("YOR3", [])
                   + refs.get("YOR4", []))
    edition = first(refs, "LOR", "SMS", "YOR", "YOR1") or (comments[1] if len(comments) > 1 else None)
    edition_year = dates.latest_year(" ".join(filter(None, [first(refs, "LOR"), first(refs, "SMS"), yor,
                                                            first(refs, "PDT") if src.pdt_is_edition else None]))
                                     + " " + " ".join(comments[:3]))
    if edition_year and edition_year > dates.CUTOFFS["main1909"]:
        tags.append("post_cutoff_edition")
    pub = dates.latest_year(pdt)
    anonymous = not com or re.match(r"(?i)^(anon|anonym|anonymous|unknown|traditional|trad\.|volkslied)", com or "")

    def out(year, source, reason=""):
        return Dated(year, source, pub, com, birth, death, tags, edition, edition_year, reason)

    if src.repo == "ccarh__essen-folksong-collection":
        db = None
        onb = first(refs, "ONB") or ""
        m = re.search(r"Database:\s*(\S+)", onb)
        if m:
            db = m.group(1).upper()
        if rel.split(os.sep)[0] != "europa":
            return out(None, "", f"essen non-European subset ({rel.split(os.sep)[0]}) excluded")
        sct = first(refs, "SCT") or ""
        if db == "KINDER" and sct.upper().startswith("K3"):
            return out(None, "", "essen KINDER K3xxx: source unverified")
        if db and db in ESSEN_DATABASES:
            y, ev = ESSEN_DATABASES[db]
            return out(y, f"essen_source:{db} ({ev})")
        if db in ("BALLADE", "BALLAD"):
            ys = []
            for c in comments:
                if _BALLADE_DATE.search(c) or re.search(r"(?i)gedruckt", c):
                    ys.extend(dates.years_in(c))  # every year in a comment that mentions printing; latest wins
            tags.append("post_cutoff_edition")
            if ys:
                return out(max(ys), "essen_ballade_comment (year the melody was printed)")
            return out(None, "", "essen BALLADE item not printed by a dated source (only written down, or undated)")
        return out(None, "", f"essen database {db} undated or post-cutoff")

    if not anonymous:
        if odt and dates.latest_year(odt):
            return out(dates.latest_year(odt), "!!!ODT")
        if pub:
            return out(pub, "!!!PDT")
        if death:
            return out(death, "composer_death_upper_bound")
        if src.collection_year:  # e.g. the 1520s Project: composers without dates, collection scope documented
            y, ev = src.collection_year
            return out(y, f"collection:{ev}")
        return out(None, "", "composer without dates")
    # anonymous / folk
    if odt and dates.latest_year(odt):
        return out(dates.latest_year(odt), "!!!ODT")
    if pub:
        return out(pub, "!!!PDT")
    if src.collection_year:
        y, ev = src.collection_year
        return out(y, f"collection:{ev}")
    if dates.latest_year(yor):
        return out(dates.latest_year(yor), "!!!YOR (source collection)")
    return out(None, "", "anonymous work without dated source")


def iter_kern_files(raw_github: str):
    for repo in sorted(os.listdir(raw_github)):
        if repo not in KERN_SOURCES:
            continue
        base = os.path.join(raw_github, repo)
        for dp, _dn, fn in os.walk(base, followlinks=True):
            for f in sorted(fn):
                if f.endswith((".krn", ".kern")):
                    full = os.path.join(dp, f)
                    yield KERN_SOURCES[repo], os.path.relpath(full, base), full


_KERN_NOTE = re.compile(r"^[\[\(\{&_<>]*\d+%?\d*\.*[a-gA-G]+")
_KERN_GRACE = re.compile(r"^[\[\(\{&_<>]*[a-gA-G]+[#\-n]*[^\s]*[qQ]")
_KERN_BARE = re.compile(r"^[\[\(\{&_<>]*[a-gA-G]+")


def kern_note_count(text: str) -> tuple[int, int]:
    """Independent count of sounding note tokens in a kern file -> (notes, grace notes).

    Used to catch notes that music21's parser drops silently (e.g. breves '0' and longas '00'). Heuristic per
    space-separated subtoken of every data line: duration digits then pitch letters (rests have no a-g letters;
    lyrics, dynamics and fingerings do not start with digits followed by pitch letters)."""
    notes = graces = 0
    for ln in text.split("\n"):
        if not ln or ln[0] in "!*=":
            continue
        for field in ln.split("\t"):
            if field == ".":
                continue
            subs = field.split(" ")
            first_is_note = bool(_KERN_NOTE.match(subs[0]) or _KERN_GRACE.match(subs[0]))
            for i, sub in enumerate(subs):
                # chord shorthand: only the first chord tone must carry a duration ("4D DD", "8B G D")
                if _KERN_NOTE.match(sub) or _KERN_GRACE.match(sub) or (
                        i > 0 and first_is_note and _KERN_BARE.match(sub)):
                    if "q" in sub or "Q" in sub:
                        graces += 1
                    else:
                        notes += 1
    return notes, graces

