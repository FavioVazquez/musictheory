"""The world of 1909: an atlas of the main1909 training corpus (data build v1.4.2).

Every train piece is a point. Its place on the map comes from knowledge-free descriptors only: eval's arm C
descriptors (mtselect.select.descriptors: pitch-class, melodic-interval and onset-position histograms plus attack
density), imported read-only from the eval lane's source tree, with the same distance arm C uses (L1 over the three
histograms + 0.5 x |z-scored density difference|), projected to two dimensions by a seeded UMAP. Nothing about the
period, the composer, a genre or any feature score enters the layout.

Inputs, read-only and nothing else:
- the build's train.jsonl (pieces, metadata, tags) and works.parquet (titles, voices; joined by id);
- eval's source tree (two modules: mtselect.select for the descriptors, mteval.piece to read ABC).
Never read: eval's output tables (eval/out, build feature tables), detector output, classifier scores, model output.
`check_inputs` refuses such paths and `load_descriptor_code` refuses to run if a detector, theory, classifier, stats
or report module was imported along the way.

Picks for the ingredients strip: per tag, the first k pieces in sha256("<seed>:<tag>:<id>") order. No feature, no
score, no listening decides a pick.
"""

from __future__ import annotations

import base64
import html as _html
import gzip
import hashlib
import json
import multiprocessing as mp
import re
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

from . import theme as TH
from .i18n import catalog, html_lang, js_prelude, localize, t

SEED = 20261124
DEFAULT_TRAIN = Path("<repo>/data/build/v1.4.2/train.jsonl")
DEFAULT_EVAL_SRC = Path("<repo>/eval/src")
EXPERIMENT = "main1909"
DENS_WEIGHT = 0.5  # mtselect.select.DENS_WEIGHT (checked at load)
UMAP_PARAMS = {"n_neighbors": 15, "min_dist": 0.12, "metric": "manhattan", "random_state": SEED, "n_epochs": 400}
FORBIDDEN_MODULES = ("features", "theory", "classifier", "report", "stats", "detectors", "jazz")
FORBIDDEN_PATH = re.compile(r"/eval/(out|results)(/|$)|/build_[^/]*$|detector|classifier", re.I)

# Region of the source collection (where its music comes from, coarse). A static table, written by hand from the
# source names and documentation; shown on the page. Essen is split by its country folder.
REGION_BY_SOURCE = {
    "pl-wnifc/humdrum-polish-scores": "Poland", "pl-wnifc/humdrum-chopin-first-editions": "Poland",
    "craigsapp/chopin-mazurkas": "Poland", "craigsapp/chopin-preludes": "Poland",
    "music21-corpus/oneills1850": "Ireland", "music21-corpus/airdsAirs": "Scotland",
    "music21-corpus/ryansMammoth": "United States", "brinkmann/slave-songs-1867": "United States",
    "craigsapp/joplin": "United States", "humdrum-tools/foster-songs": "United States",
    "benory/1520s-project-scores": "Franco-Flemish & Italian", "TassoInMusicProject/tasso-scores": "Italy",
    "SEILSdataset/SEILSdataset": "Italy", "musedata/humdrum-corelli": "Italy", "musedata/vivaldi": "Italy",
    "craigsapp/scarlatti-keyboard-sonatas": "Italy",
    "DDMAL/Flexible_harmonic_chorale_annotations": "German lands", "craigsapp/erk-liederschatz": "German lands",
    "WolfgangDrescher/lassus-geistliche-psalmen": "German lands",
    "WolfgangDrescher/ulenberg-psalmen-davids": "German lands", "humdrum-tools/inventions": "German lands",
    "humdrum-tools/bach-wtc": "German lands", "craigsapp/art-of-the-fugue": "German lands",
    "musedata/humdrum-bach-brandenburg": "German lands", "craigsapp/bach-musical-offering": "German lands",
    "musedata/humdrum-bach-chorales-185": "German lands", "craigsapp/bach-370-chorales": "German lands",
    "musedata/humdrum-haydn-quartets": "Austria", "musedata/humdrum-haydn-symphonies": "Austria",
    "craigsapp/haydn-piano-sonatas": "Austria", "craigsapp/mozart-piano-sonatas": "Austria",
    "musedata/humdrum-mozart-quartets": "Austria", "craigsapp/Musikalisches-Wuerfelspiel": "Austria",
    "craigsapp/beethoven-piano-sonatas": "Austria", "craigsapp/beethoven-string-quartets": "Austria",
    "craigsapp/hummel-preludes": "Austria", "humdrum-tools/schubert-songs": "Austria",
    "OpenScore/Lieder": "Europe, mixed", "OpenScore/StringQuartets": "Europe, mixed",
    "fosfrancesco/asap-dataset": "Europe, mixed", "pdmx-v9 (zenodo 15571083)": "Mixed",
}
ESSEN_REGION = {
    "deutschl": "German lands", "oesterrh": "Austria", "tirol": "Austria", "schweiz": "Switzerland",
    "nederlan": "Low Countries", "luxembrg": "Low Countries", "elsass": "France", "france": "France",
    "italia": "Italy", "polska": "Poland", "czech": "Central & Eastern Europe", "magyar": "Central & Eastern Europe",
    "jugoslav": "Central & Eastern Europe", "romania": "Central & Eastern Europe",
    "rossiya": "Central & Eastern Europe", "ukraina": "Central & Eastern Europe", "sverige": "Scandinavia",
    "danmark": "Scandinavia", "england": "Britain", "misc": "Europe, mixed",
}

# The ingredients the charter names (docs/INTENT.md), each with the corpus tags that carry it.
INGREDIENTS = [
    {"key": "spirituals", "title": "Spirituals", "tags": ["spiritual"]},
    {"key": "marches", "title": "Marches and brass bands", "tags": ["march"]},
    {"key": "rag", "title": "Ragtime and the cakewalk", "tags": ["rag", "cakewalk"]},
    {"key": "minstrel", "title": "Minstrel and parlour song", "tags": ["minstrel_song", "parlour_song", "us_popular_19c"]},
    {"key": "habanera", "title": "Habanera and danza", "tags": ["habanera", "danza"]},
    {"key": "hymns", "title": "Hymns and chorales", "tags": ["chorale"]},
]
PICKS_PER_INGREDIENT = 4
# Licence classes for anything public (director 2026-11-24; the release lane's export enforces it): the build's per-piece
# license_class (set from data/sources.yaml and the file's own licence notes) folded into three. Only "open" pieces may
# be engraved or sounded in a public build; the others show metadata and a link to the original source.
LICENCE_CLASSES = ["open", "restricted", "unclear"]
LICENCE_FOLD = {"open": "open", "research_only": "restricted", "nc": "restricted"}


# The release export's cross-check (release/scrub.yaml site.restricted_text): licence text that reads restricted
# makes a piece restricted whatever its class says (e.g. an encoding "used by permission").
RESTRICTED_TEXT = re.compile(r"permission|all rights reserved|research[- ]only|\bNC\b|-NC\b|non-?commercial|\bND\b|-ND\b|no.?deriv")


# Share-alike: a render (engraving or audio) of a CC BY-SA encoding is itself BY-SA, and every page, drawer and card
# that shows or plays one says so, with the credit, read from the licence text (release 93a2f02, director 2026-11-24).
SA_RE = re.compile(r"\bCC[ -]BY-SA[ -](\d(?:\.\d)?)(\+)?|Attribution-ShareAlike (\d\.\d)", re.I)


def share_alike(text: str | None, lang: str = "en") -> dict | None:
    """{"label": "CC BY-SA 2.0 or later", "credit": "...", "url": ...} for a BY-SA licence text, else None. The credit
    is the holder the text names: "typeset by X for Y", or the parenthesis after the licence ("© 2007 Marcus
    Brinkmann; ABC derivative" -> "© 2007 Marcus Brinkmann"); None when the text names nobody."""
    s = str(text or "")
    m = SA_RE.search(s)
    if not m:
        return None
    v, plus = (m.group(1) or m.group(3)), bool(m.group(2))
    v = v if "." in v else v + ".0"
    credit = None
    ts = re.search(r"typeset by ([^():;]+?) for the ([^(:;]+?)\s*(?:\(|:|;|$)", s)
    if ts:  # the studio's words around the names (atlas.cite.typeset_by), in lang; the names as the text gives them
        credit = t("atlas.cite.typeset_by", lang, who=ts.group(1).strip(), project=ts.group(2).strip())
    else:
        par = re.search(r"\(([^()]+)\)", s[m.end():]) or re.search(r"\(([^()]+)\)", s)
        if par:
            credit = par.group(1).split(";")[0].strip()
    return {"label": sa_label(f"CC BY-SA {v}", plus, lang), "credit": credit,
            "url": f"https://creativecommons.org/licenses/by-sa/{v}/"}


def sa_label(licence: str, later: bool, lang: str = "en") -> str:
    """"CC BY-SA 2.0", or "CC BY-SA 2.0 or later" in the page's language (the licence's name itself is not translated;
    the credit, the holder's own words, never is)."""
    return t("atlas.sa.or_later", lang, licence=licence) if later else licence


# GPL-licensed encodings (director 2026-11-27, on release's GPL check of the public build): no notation, audio, MIDI,
# ABC/kern text, excerpt or engraved image derived from one ships. The point stays (its computed features and place,
# title, composer or collection, date and date evidence, a link to the source), closed and labelled. LGPL is not GPL.
GPL_TEXT = re.compile(r"(?<![A-Za-z])GPL\b|GNU General Public Licen[cs]e", re.I)
GPL_WHY = t("atlas.why.gpl")  # "score not shown (GPL source)"


def is_gpl(text: str | None) -> bool:
    return bool(GPL_TEXT.search(str(text or "")))


# Pieces whose source encoding has a part at the wrong pitch (director 2026-11-27, on the *ITr scan): the point stays,
# closed like a GPL one (no score, text, sound or excerpt), with its own reason; no note is moved. The list pins each
# raw kern by sha256 (source_pitch_errors.json, with the measurement per part).
SOURCE_ERRORS_FILE = Path(__file__).parent / "source_pitch_errors.json"
_SE = json.loads(SOURCE_ERRORS_FILE.read_text(encoding="utf-8"))
SOURCE_ERROR_WHY = _SE["why"]
SOURCE_ERRORS: dict[str, dict] = {r["id"]: r for r in _SE["rows"]}


def is_source_error(ident: str | None) -> bool:
    return ident in SOURCE_ERRORS


def licence_class(row: dict) -> str:
    c = LICENCE_FOLD.get(row.get("license_class") or "", "unclear")
    if c == "open" and (RESTRICTED_TEXT.search(row.get("license") or "") or is_gpl(row.get("license")) or is_source_error(row.get("id"))):
        return "restricted"
    return c


# Why a piece's score and sound are withheld in a public build, from its own class and licence text (shown in the
# drawer next to the licence text, verbatim). "open licence" pieces are not withheld. Each reason has a code, which the
# page tests (the points' lic_why_codes, beside lic_whys); its words are the catalogue's atlas.why.<code>, in English
# here (SOURCE_ERROR_WHY's from source_pitch_errors.json) and in the page's language on the page (page_words).
LICENCE_WHY = {"research_only": "research_only", "nc": "nc"}  # raw license_class -> reason code
WHY_TEXT = {c: (SOURCE_ERROR_WHY if c == "source_error" else t(f"atlas.why.{c}"))
            for c in ("gpl", "source_error", "restricted_text", "open", "research_only", "nc", "unconfirmed")}
WHY_CODE = {v: k for k, v in WHY_TEXT.items()}


def licence_why_code(row: dict) -> str:
    raw = row.get("license_class") or ""
    if is_gpl(row.get("license")):
        return "gpl"
    if is_source_error(row.get("id")):
        return "source_error"
    if raw == "open":
        return "restricted_text" if RESTRICTED_TEXT.search(row.get("license") or "") else "open"
    return LICENCE_WHY.get(raw, "unconfirmed")


def licence_why(row: dict, lang: str = "en") -> str:
    code = licence_why_code(row)
    return WHY_TEXT[code] if lang == "en" else t(f"atlas.why.{code}", lang)


def source_url(source: str) -> str | None:
    """Where a source collection lives (for "see the original"); None when the build gives no stable address."""
    if source.startswith("music21-corpus/"):
        return f"https://github.com/cuthbertLab/music21/tree/master/music21/corpus/{source.split('/', 1)[1]}"
    m = re.match(r"pdmx-v9 \(zenodo (\d+)\)", source)
    if m:
        return f"https://zenodo.org/records/{m.group(1)}"
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", source) and not source.startswith("brinkmann/"):
        return f"https://github.com/{source}"
    return None


# Plain citations for the source collections (the drawer's credit line): the collection's own name where it has one,
# then who keeps it and where. Others are written from the repository's owner and name. The texts are the catalogue's
# atlas.cite.<slug> (studio-written, so translated; the names, people and dates inside them stay as they are).
SOURCE_CITE = [
    "ccarh/essen-folksong-collection", "pl-wnifc/humdrum-polish-scores", "pl-wnifc/humdrum-chopin-first-editions",
    "music21-corpus/oneills1850", "music21-corpus/airdsAirs", "music21-corpus/ryansMammoth", "benory/1520s-project-scores",
    "OpenScore/Lieder", "OpenScore/StringQuartets", "TassoInMusicProject/tasso-scores",
    "DDMAL/Flexible_harmonic_chorale_annotations", "fosfrancesco/asap-dataset", "brinkmann/slave-songs-1867",
    "SEILSdataset/SEILSdataset", "pdmx-v9 (zenodo 15571083)",
]


def cite_key(src: str) -> str:
    return "atlas.cite." + _slug(src)


def source_cite(src: str, lang: str = "en") -> str:
    if src in SOURCE_CITE:
        return t(cite_key(src), lang)
    owner, _, repo = src.partition("/")
    if not repo:
        return src
    name = re.sub(r"^humdrum[- ]", "", repo).replace("-", " ").replace("_", " ").strip()
    name = name[:1].upper() + name[1:]
    return t("atlas.cite.music21", lang, name=name) if owner.startswith("music21") else t("atlas.cite.github", lang, name=name, owner=owner)


# Corpus bookkeeping tags: shown in a separate group, never as a repertoire.
PROCESS_TAGS = {"first_pub_unknown", "post_cutoff_edition", "title_genre_tag_rejected", "edition_unknown"}


def region(row: dict) -> str:
    src = row.get("source") or ""
    if src.startswith("ccarh/essen"):
        part = (row.get("id") or "").split(":", 1)[-1].split("/")
        return ESSEN_REGION.get(part[1] if len(part) > 1 else "", "Europe, mixed")
    return REGION_BY_SOURCE.get(src, "Mixed")


def pick_order(seed: int, tag: str, ident: str) -> str:
    return hashlib.sha256(f"{seed}:{tag}:{ident}".encode()).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check_inputs(*paths: Path) -> None:
    for p in paths:
        s = str(Path(p).resolve())
        if FORBIDDEN_PATH.search(s):
            raise SystemExit(f"atlas: refusing input {s}: eval output, feature tables, detector or classifier "
                             "output never reach the atlas")


# ---------- descriptors (eval's mtselect, read-only) ----------

_S = None
_parse = None


def load_descriptor_code(eval_src: Path) -> dict:
    """Import mtselect.select.descriptors and mteval.piece.parse_abc from eval's tree; refuse if any forbidden
    module came in with them. Returns provenance (commit, file sha-256s)."""
    global _S, _parse
    eval_src = Path(eval_src).resolve()
    if str(eval_src) not in sys.path:
        sys.path.insert(0, str(eval_src))
    import mtselect.select as S  # noqa: PLC0415
    from mteval.piece import parse_abc  # noqa: PLC0415
    bad = sorted(m for m in sys.modules if m.split(".")[0] in ("mteval", "mtcoh", "mtjudge", "mtselect")
                 and any(f in m.split(".")[-1] for f in FORBIDDEN_MODULES))
    if bad:
        raise SystemExit(f"atlas: descriptor import pulled in {bad}; refusing")
    if getattr(S, "DENS_WEIGHT", DENS_WEIGHT) != DENS_WEIGHT:
        raise SystemExit(f"atlas: mtselect DENS_WEIGHT changed to {S.DENS_WEIGHT}; update the atlas")
    _S, _parse = S, parse_abc
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=eval_src, capture_output=True, text=True,
                                check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "mtselect/select.py", "mteval/piece.py"],
                               cwd=eval_src, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit, dirty = None, "git unavailable"
    files = {k: sha256_file(Path(m.__file__)) for k, m in (("mtselect/select.py", S),
                                                             ("mteval/piece.py", sys.modules["mteval.piece"]))}
    return {"eval_src": str(eval_src), "commit": commit, "clean": not dirty, "files_sha256": files,
            "descriptor": t("atlas.about.descriptor_value"), "distance": t("atlas.about.distance_value")}


def _abc_field(abc: str, f: str) -> str | None:
    m = re.search(rf"^{f}:\s*(.*?)\s*$", abc, re.M)
    return m.group(1) if m else None


def _one(item: tuple[int, str]) -> tuple[int, list | None, int | None, int | None, float | None]:
    i, abc = item
    try:
        p = _parse(abc)
        d = _S.descriptors(p)
        lo = hi = None
        for evs in p.voices.values():
            for e in evs:
                if e.attack and e.midis:
                    lo = min(lo, min(e.midis)) if lo is not None else min(e.midis)
                    hi = max(hi, max(e.midis)) if hi is not None else max(e.midis)
        return i, (d.tolist() if d is not None else None), lo, hi, float(p.end)
    except Exception:  # noqa: BLE001  (an unreadable piece keeps no descriptor and no place on the map)
        return i, None, None, None, None


def descriptors_all(abcs: list[str], jobs: int) -> tuple[list, list, list, list]:
    ctx = mp.get_context("fork")
    out = [None] * len(abcs)
    lo, hi, q = [None] * len(abcs), [None] * len(abcs), [None] * len(abcs)
    with ctx.Pool(jobs) as pool:
        for i, d, a, b, e in pool.imap_unordered(_one, list(enumerate(abcs)), chunksize=64):
            out[i], lo[i], hi[i], q[i] = d, a, b, e
    return out, lo, hi, q


def design_matrix(vecs: np.ndarray) -> np.ndarray:
    """[pc12 | iv25 | on16 | 0.5 * z(dens)]: under L1 (manhattan) this is exactly arm C's distance."""
    dens = vecs[:, -1]
    sd = dens.std() or 1.0
    return np.concatenate([vecs[:, :-1], (DENS_WEIGHT * (dens - dens.mean()) / sd)[:, None]], axis=1)


def layout(X: np.ndarray) -> np.ndarray:
    import umap  # noqa: PLC0415

    emb = umap.UMAP(n_components=2, **UMAP_PARAMS).fit_transform(X)
    emb = emb - emb.min(axis=0)
    emb = emb / (emb.max(axis=0).max() or 1.0)
    return emb


from .pools import UNSEEN_MARK  # noqa: E402

# ---------- the corpus table ----------

def read_corpus(train: Path, works: Path | None) -> list[dict]:
    rows = []
    with open(train, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                if r.get("unseen") is True or UNSEEN_MARK in line:  # v2 prereg section 0.6: never read unseen music
                    from .pools import refuse_marked, refuse_unseen  # noqa: PLC0415
                    refuse_unseen([r], train)
                    refuse_marked(r.get("abc") or line, f"{train} ({r.get('id')})")
                if EXPERIMENT in (r.get("experiments") or [EXPERIMENT]):
                    rows.append(r)
    rows.sort(key=lambda r: r["id"])
    if works and works.exists():
        import pyarrow.parquet as pq  # noqa: PLC0415

        t = pq.read_table(works, columns=["id", "title", "voices", "bars"]).to_pylist()
        by = {w["id"]: w for w in t}
        for r in rows:
            w = by.get(r["id"]) or {}
            r["_title"], r["_voices"], r["_bars"] = w.get("title"), w.get("voices"), w.get("bars")
    return rows


def tidy_title(t: str) -> str:
    """A title as a reader would write it: "#U00e4" escapes decoded, and a collection path ending in a file name
    ("Lang, Josephine/2 Lieder, Op.28/1 Traumbild/lc6012375.mxl") becomes "Traumbild (2 Lieder, Op.28, no. 1)"."""
    t = re.sub(r"#U([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), _html.unescape(str(t))).strip()
    if "/" in t and re.search(r"\.(mxl|xml|musicxml|krn|mei|abc)$", t, re.I):
        parts = [x.strip() for x in t.split("/")[:-1] if x.strip()]
        if len(parts) >= 2:
            name, coll = parts[-1], parts[-2] if len(parts) >= 3 else None
            m = re.match(r"(\d+)\s+(.+)", name)
            t = f"{m.group(2)} ({coll}, no. {m.group(1)})" if m and coll else name
    return t


def title_of(r: dict) -> str:
    t = r.get("_title") or _abc_field(r.get("abc") or "", "T")
    if t:
        return tidy_title(t)
    tail = (r.get("id") or "").split(":", 1)[-1].rsplit("/", 1)[-1]
    return tail.replace("_", " ")


ANONYMOUS = t("atlas.composer.anonymous")  # "Anonymous / traditional": a piece whose source names no composer
NOT_STATED = t("atlas.licence.not_stated")  # "not stated": a piece whose source states no licence


def columnar(rows: list[dict], ok: list[int], emb: np.ndarray, lo: list, hi: list, quarters: list) -> dict:
    """Points as columns (compact JSON). Categorical columns are indexes into their own lists."""
    def cat(values):
        cnt = Counter(values)
        names = [k for k, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], str(kv[0])))]
        idx = {k: i for i, k in enumerate(names)}
        return names, [idx[v] for v in values]

    sel = [rows[i] for i in ok]
    comps, comp_i = cat([_html.unescape(r.get("composer") or ANONYMOUS) for r in sel])
    srcs, src_i = cat([r.get("source") or "?" for r in sel])
    regs, reg_i = cat([region(r) for r in sel])
    ysrc, ysrc_i = cat([r.get("year_source") or "?" for r in sel])
    keys, key_i = cat([(_abc_field(r["abc"], "K") or "?").split()[0][:8] for r in sel])
    mets, met_i = cat([(_abc_field(r["abc"], "M") or "?")[:8] for r in sel])
    lics, lic_i = cat([(r.get("license") or NOT_STATED).strip() for r in sel])
    whys, why_i = cat([licence_why(r) for r in sel])
    sas = [share_alike(r.get("license")) for r in sel]
    sa_names = sorted({json.dumps(x, sort_keys=True) for x in sas if x})
    sa_ix = {k: j for j, k in enumerate(sa_names)}
    tagc = Counter(t for r in sel for t in (r.get("tags") or []))
    tags = [k for k, _ in sorted(tagc.items(), key=lambda kv: (-kv[1], kv[0]))]
    tix = {t: i for i, t in enumerate(tags)}
    return {
        "n": len(sel), "seed": SEED,
        "id": [r["id"] for r in sel], "title": [title_of(r) for r in sel],
        "x": [round(float(v), 5) for v in emb[:, 0]], "y": [round(float(v), 5) for v in emb[:, 1]],
        "year": [int(r["year"]) if r.get("year") is not None else None for r in sel],
        "first_pub": [r.get("first_pub_year") for r in sel],
        "composer": comp_i, "composers": comps, "source": src_i, "sources": srcs, "region": reg_i, "regions": regs,
        "year_source": ysrc_i, "year_sources": ysrc, "key": key_i, "keys": keys, "metre": met_i, "metres": mets,
        "tags": [[tix[t] for t in (r.get("tags") or [])] for r in sel], "tag_names": tags,
        "process_tags": sorted(PROCESS_TAGS & set(tags)),
        "voices": [r.get("_voices") for r in sel], "bars": [r.get("_bars") for r in sel],
        "notes": [r.get("notes") for r in sel],
        "lo": [lo[i] for i in ok], "hi": [hi[i] for i in ok],
        "quarters": [round(quarters[i], 1) if quarters[i] is not None else None for i in ok],
        "lic": [LICENCE_CLASSES.index(licence_class(r)) for r in sel], "lic_names": LICENCE_CLASSES,
        "license": lic_i, "licenses": lics, "source_urls": [source_url(x) for x in srcs], "source_cites": [source_cite(x) for x in srcs],
        "lic_why": why_i, "lic_whys": whys, "lic_why_codes": [WHY_CODE[w] for w in whys],
        "sa": [sa_ix[json.dumps(x, sort_keys=True)] if x else -1 for x in sas], "sa_labels": [json.loads(k) for k in sa_names],
    }


def ingredient_picks(rows: list[dict], ok: list[int], seed: int = SEED, k: int = PICKS_PER_INGREDIENT) -> list[dict]:
    """Per ingredient: every piece carrying one of its tags, the first k in sha256(seed:tag:id) order (the tag
    used is the piece's first ingredient tag, in the ingredient's order). Indexes are into the points columns."""
    pos = {rows[i]["id"]: n for n, i in enumerate(ok)}
    out = []
    for ing in INGREDIENTS:
        members = []
        for r in rows:
            tag = next((x for x in ing["tags"] if x in (r.get("tags") or [])), None)
            if tag is not None and r["id"] in pos:
                members.append((pick_order(seed, tag, r["id"]), r["id"], tag))
        members.sort()
        counts = Counter(x for r in rows if r["id"] in pos for x in (r.get("tags") or []) if x in ing["tags"])
        out.append({**ing, "n": len(members), "counts": {x: counts.get(x, 0) for x in ing["tags"]},
                    "picks": [pos[i] for _, i, _ in members[:k]],
                    "rule": t("atlas.ingredients.rule", k=k, seed=seed, tags=", ".join(ing["tags"]))})
    return out


def shard_bin(obj) -> bytes:
    """A shard as raw gzip of its JSON (fetched and decompressed by the page). Not used for public builds: the release
    scan reads random printable bytes in gzip as e-mail addresses, while it decodes gzip+base64 scripts and scans their
    text."""
    return gzip.compress(json.dumps(obj, separators=(",", ":")).encode(), 6, mtime=0)


def write_shard(d: Path, fn: str, n: int, obj, fmt: str) -> None:
    if fmt == "bin":
        (d / f"{n}.bin").write_bytes(shard_bin(obj))
    else:
        (d / f"{n}.js").write_text(shard_js(fn, n, obj), encoding="utf-8")


def shard_js(fn: str, n: int, obj) -> str:
    """A shard as a script (loads from file:// too): <fn>(n, "<base64 of gzipped JSON>")."""
    b = base64.b64encode(gzip.compress(json.dumps(obj, separators=(",", ":")).encode(), 6, mtime=0)).decode()
    return f'{fn}({n},"{b}");\n'


def write_abc_shards(rows: list[dict], ok: list[int], out: Path, per: int = 200, public: bool = False,
                     fmt: str = "js", keep=None) -> int:
    """The pieces' ABC (the text the model read), shards of `per` points: abc/<n>.js -> __atlasAbc(n, ...).
    public: only open pieces' text (a restricted encoding is not redistributed). keep(point index): an explicit
    allow rule instead (the public site passes the one read back from public-build.json)."""
    d = out / "abc"
    d.mkdir(parents=True, exist_ok=True)
    for old in list(d.glob("*.js")) + list(d.glob("*.bin")):
        old.unlink()  # only files this writer owns
    n = 0
    for s in range(0, len(ok), per):
        chunk = {str(s + j): rows[i]["abc"] for j, i in enumerate(ok[s:s + per])
                 if (keep(s + j) if keep is not None else (not public or licence_class(rows[i]) == "open"))}
        write_shard(d, "__atlasAbc", s // per, chunk, fmt)
        n += 1
    return n


def build_data(train: Path, works: Path | None, eval_src: Path, out: Path, jobs: int, log=print,
               public: bool = False, cache: Path | None = None) -> dict:
    check_inputs(train, *( [works] if works else []))
    if train.name != "train.jsonl":
        raise SystemExit("atlas: the map is of a build's train.jsonl")
    prov = load_descriptor_code(eval_src)
    t0 = time.time()
    rows = read_corpus(train, works)
    log(f"{len(rows)} {EXPERIMENT} train pieces from {train}")
    cache = cache or out / ".cache"
    cache.mkdir(parents=True, exist_ok=True)
    tsha = sha256_file(train)
    ckey = hashlib.sha256(json.dumps([tsha, prov["files_sha256"], UMAP_PARAMS], sort_keys=True).encode()).hexdigest()[:16]
    cf = cache / f"layout-{ckey}.npz"
    if cf.exists():
        z = np.load(cf, allow_pickle=True)
        ok, emb = z["ok"].tolist(), z["emb"]
        lo, hi, q = z["lo"].tolist(), z["hi"].tolist(), z["q"].tolist()
        log(f"layout from cache {cf.name}")
    else:
        desc, lo, hi, q = descriptors_all([r["abc"] for r in rows], jobs)
        ok = [i for i, d in enumerate(desc) if d is not None]
        log(f"descriptors: {len(ok)} of {len(rows)} pieces ({time.time() - t0:.0f}s)")
        X = design_matrix(np.array([desc[i] for i in ok], dtype=float))
        emb = layout(X)
        log(f"UMAP {UMAP_PARAMS} ({time.time() - t0:.0f}s)")
        np.savez(cf, ok=np.array(ok), emb=emb, lo=np.array(lo, dtype=object), hi=np.array(hi, dtype=object),
                 q=np.array(q, dtype=object))
    pts = columnar(rows, ok, emb, lo, hi, q)
    dropped = [rows[i]["id"] for i in range(len(rows)) if i not in set(ok)]
    shards = write_abc_shards(rows, ok, out, public=public, fmt="js")
    picks = ingredient_picks(rows, ok)
    meta = {"built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "experiment": EXPERIMENT,
            "train": str(train), "train_sha256": tsha, "works": str(works) if works else None,
            "works_sha256": sha256_file(works) if works and works.exists() else None,
            "descriptors": prov, "umap": {**UMAP_PARAMS, "package": "umap-learn " + _version("umap-learn")},
            "n_pieces": len(rows), "n_mapped": len(ok), "not_mapped": dropped, "abc_shard_size": 200,
            "abc_shards": shards, "seed": SEED, "public": public, "shard_format": "js",
            "licence_rule": t("atlas.meta.licence_rule.public" if public else "atlas.meta.licence_rule.private"),
            "licence_counts": dict(Counter(LICENCE_CLASSES[x] for x in pts["lic"])), "region_rule": "region of the source collection (static table in "
            "studio/src/studio/atlas.py; Essen by its country folder)", "ingredients": picks}
    return {"points": pts, "meta": meta, "abcs": [rows[i]["abc"] for i in ok],
            "raw_classes": [rows[i].get("license_class") or "unclear" for i in ok],  # for public-build.json
            "raw_licenses": [rows[i].get("license") or "" for i in ok],
            "rows_ok": [rows[i] for i in ok]}


def _version(dist: str) -> str:
    try:
        from importlib.metadata import version  # noqa: PLC0415
        return version(dist)
    except Exception:  # noqa: BLE001
        return "?"


# ---------- scores for click-to-play: MEI through the studio's own loader (ABC -> music21 -> MusicXML -> Verovio) ----

MEI_SHARD = 100
_TK = None  # one Verovio toolkit per worker: a new toolkit re-reads thousands of glyph files, and over a long run
#             that eventually failed ("font resources are not available") for half the corpus


def _toolkit(fresh: bool = False):
    global _TK
    import verovio  # noqa: PLC0415

    if _TK is None or fresh:
        _TK = verovio.toolkit()
        _TK.setOptions({"breaks": "none"})
    return _TK


def _mei_one(item: tuple[int, str], limit: int = 90) -> tuple[int, str | None, str | None]:
    import signal  # noqa: PLC0415

    from . import engrave as E  # noqa: PLC0415
    from .load import load_text  # noqa: PLC0415

    i, abc = item

    def _alarm(*_):
        raise TimeoutError("timed out")
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(limit)
    try:
        src = E.clean(load_text(abc, tolerant=True))
        tk = _toolkit()
        if not tk.loadData(src.data):
            tk = _toolkit(fresh=True)  # once more with a new toolkit
            if not tk.loadData(src.data):
                return i, None, "Verovio could not load it"
        return i, tk.getMEI(), None
    except Exception as e:  # noqa: BLE001
        return i, None, f"{type(e).__name__}: {e}"[:200]
    finally:
        signal.alarm(0)


def mei_errors(out: Path) -> dict:
    """{point index: error} from the MEI shards' key files (pieces that could not be engraved)."""
    errs = {}
    for k in (out / ".cache" / "mei").glob("*.key"):
        part = k.read_text().split("\n", 1)
        errs.update(json.loads(part[1] or "{}") if len(part) > 1 else {})
    return errs


def _mei_retry(item: tuple[int, str]) -> tuple[int, str | None, str | None]:
    return _mei_one(item, 300)


def retry_mei(abcs: list[str], out: Path, errors: dict, jobs: int = 4, log=print) -> dict:
    """Engrave the pieces that failed once more, in a fresh small pool with a longer limit (failures are mostly a
    worker's Verovio font error, which sets in after a worker has engraved ~150 pieces, or a timeout under full
    load); patch their shards and key files."""
    if not errors:
        return errors
    d = out / ".cache" / "mei"
    idx = sorted(int(i) for i in errors)
    ctx = mp.get_context("fork")
    with ctx.Pool(jobs, maxtasksperchild=400) as pool:
        res = pool.map(_mei_retry, [(i, abcs[i]) for i in idx], chunksize=1)
    fixed = {i: m for i, m, _ in res if m}
    by_shard: dict[int, list[int]] = {}
    for i in fixed:
        by_shard.setdefault(i // MEI_SHARD, []).append(i)
    for n, ids in by_shard.items():
        js, kf = d / f"{n}.js", d / f"{n}.key"
        b64 = js.read_text().split('"')[1]
        shard = json.loads(gzip.decompress(base64.b64decode(b64)))
        key, err = kf.read_text().split("\n", 1)
        err = json.loads(err or "{}")
        for i in ids:
            shard[str(i)] = fixed[i]
            err.pop(str(i), None)
        js.write_text(shard_js("__atlasMei", n, shard), encoding="utf-8")
        kf.write_text(key + "\n" + json.dumps(err))
    left = {k: v for k, v in errors.items() if int(k) not in fixed}
    log(f"MEI retry: {len(fixed)} of {len(errors)} engraved; {len(left)} still not")
    return left


def write_mei_shards(abcs: list[str], out: Path, jobs: int, log=print) -> dict:
    """The engraving cache, .cache/mei/<n>.js -> __atlasMei(n, {point index: MEI}) for points n*100 .. n*100+99. A shard
    already written is kept (the cache key is the content of its ABC). Returns {index: error} for pieces that could not
    be engraved. The page reads pack_mei's size-bounded files, never these."""
    d = out / ".cache" / "mei"
    d.mkdir(parents=True, exist_ok=True)
    todo, errors = [], {}
    for s in range(0, len(abcs), MEI_SHARD):
        key = hashlib.sha256("\0".join(abcs[s:s + MEI_SHARD]).encode()).hexdigest()[:16]
        f, k = d / f"{s // MEI_SHARD}.js", d / f"{s // MEI_SHARD}.key"
        if f.exists() and k.exists() and k.read_text().split("\n")[0] == key:
            errors.update(json.loads(k.read_text().split("\n", 1)[1] or "{}"))
            continue
        todo.append((s, key))
    log(f"MEI: {len(todo)} of {-(-len(abcs) // MEI_SHARD)} shards to engrave")
    ctx = mp.get_context("fork")
    t0 = time.time()
    keys = dict(todo)
    left = {s: min(MEI_SHARD, len(abcs) - s) for s in keys}
    got: dict[int, dict] = {s: {} for s in keys}
    bad: dict[int, dict] = {s: {} for s in keys}
    items = [(s + j, abcs[s + j]) for s in keys for j in range(left[s])]
    done = 0
    with ctx.Pool(jobs, maxtasksperchild=400) as pool:  # one toolkit per worker (see _TK)
        for i, m, e in pool.imap_unordered(_mei_one, items, chunksize=1):
            s = i - i % MEI_SHARD
            if m:
                got[s][str(i)] = m
            if e:
                bad[s][str(i)] = e
            left[s] -= 1
            if left[s] == 0:
                (d / f"{s // MEI_SHARD}.js").write_text(shard_js("__atlasMei", s // MEI_SHARD, got.pop(s)), encoding="utf-8")
                (d / f"{s // MEI_SHARD}.key").write_text(keys[s] + "\n" + json.dumps(bad[s]))
                errors.update(bad[s])
                done += 1
                if done % 10 == 0:
                    log(f"  {done}/{len(todo)} shards, {time.time() - t0:.0f}s")
    return errors


# ---------- the piano samples: the panel/judge-2 render path (panel.render_wave, fluidsynth; v2 Amendment 3) ----------

def write_samples(out: Path, sf: Path, lo: int = 21, hi: int = 108, velocity: int = 80, hold_s: float = 3.0,
                  tail_s: float = 1.5, rate: int = 22050, fmt: str = "mp3js") -> dict:  # "mp3": files (public)
    """samples/0/<midi>.js: the piano (GM program 0) at a fixed velocity through the fluidsynth path, in the
    InstrumentExplorer's sample format (instruments.write: a short MP3 per key in a script file that registers
    window.__studioSamples["0/<midi>"]), so the atlas and the explorer share one set of files and one loader, and the
    public tree carries no base64 of raw PCM (which secret scanners misread as keys). The page starts a key's sample at
    a note's onset and fades it at the note's end."""
    from . import instruments as I  # noqa: PLC0415

    d = out / "samples"
    shutil.rmtree(d, ignore_errors=True)  # only this writer's files
    meta = I.write(d, sf, {"0": set(range(lo, hi + 1))}, velocity=velocity, hold_ms=int(hold_s * 1000),
                   tail_ms=int(tail_s * 1000), fmt="mp3" if fmt == "mp3" else "js", note_gain=ATLAS_NOTE_GAIN)
    return {"lo": lo, "hi": hi, "velocity": velocity, "hold_s": hold_s, "tail_s": tail_s, "format": fmt,
            "program": "0", "renderer": meta["renderer"], "path": "studio.instruments.write (fluidsynth, v2 Amendment 3)",
            "soundfont": sf.name, "soundfont_sha256": meta["soundfont_sha256"], "calib": meta["calib"]["0"]}


ATLAS_NOTE_GAIN = 0.3  # the page's per-note gain (atlas.js startSound); the master comes from the calibration


def sampler_calibration(out: Path, private: Path, keep, pieces: int = 5, seconds: int = 20) -> dict | None:
    """The atlas page's live piano level from real music: the first `pieces` published pieces (by point index), their
    first `seconds` each, one after another, played through the published samples as the page plays them, set to the
    loudness target. None when the samples are not plain files (a private build: the reference passage stands)."""
    from . import synth  # noqa: PLC0415

    d = out / "samples" / "0"
    files = sorted(d.glob("*.mp3"))
    if not files:
        return None
    waves = {int(f.stem): synth.decode_mono(f) for f in files}
    notes, t0, got = [], 0, 0
    for f in sorted((private / ".cache" / "notes").glob("*.json"), key=lambda p: int(p.stem)):
        shard = json.loads(f.read_text())
        for k in sorted(shard, key=int):
            if not keep(int(k)) or got >= pieces:
                continue
            t, last = 0, 0
            flat = shard[k]["n"]
            for j in range(0, len(flat), 3):
                t += flat[j]
                if t > seconds * 1000:
                    break
                notes.append((t0 + t, t0 + t + flat[j + 1], flat[j + 2]))
                last = max(last, t + flat[j + 1])
            t0 += last + 1000
            got += 1
        if got >= pieces:
            break
    c = synth.calibrate(waves, notes, ATLAS_NOTE_GAIN)
    c["reference"] = f"the first {seconds} s of the first {got} published pieces (by point index)"
    return c


# ---------- the page ----------

TEXT = Path(__file__).parent / "atlas_text.json"   # the ingredients' historical text + sources (fact-checked)
VEROVIO_JS = Path(__file__).resolve().parents[2] / "tools" / "node_modules" / "verovio" / "dist" / "verovio-toolkit-wasm.js"


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def _word(key: str, lang: str, english: str) -> str:
    """A studio-written word in the page's data, in lang: English is the data as built; a value the catalogue has no
    key for (a tag a later data build adds) stays as it is in every language."""
    return english if lang == "en" or key not in catalog("en") else t(key, lang)


def _reword(value, key: str, lang: str, **kw):
    """value, written again in lang from key, when it is that key's English text with kw (else it stays as it is)."""
    return t(key, lang, **kw) if value == t(key, "en", **kw) else value


def page_words(points: dict, meta: dict, lang: str = "en") -> tuple[dict, dict]:
    """The page's data with its studio-written words in lang: the tags' names (tag_labels, beside the tag codes the page
    filters by), regions, the reasons a score is not shown, "Anonymous / traditional", "not stated", "or later" on a
    share-alike label, and in meta the licence rule, the picks' rule and the descriptor lines. Per-piece metadata from
    the sources (titles, composers, source and licence names, years) is never translated. In English, the data itself."""
    pts = dict(points)
    pts["tag_labels"] = [_word(f"atlas.tag.{n}", lang, n.replace("_", " ")) for n in pts.get("tag_names") or []]
    if lang == "en":
        return pts, meta
    import copy  # noqa: PLC0415

    pts["regions"] = [_word(f"atlas.region.{_slug(r)}", lang, r) for r in pts.get("regions") or []]
    pts["composers"] = [t("atlas.composer.anonymous", lang) if c == ANONYMOUS else c for c in pts.get("composers") or []]
    pts["licenses"] = [t("atlas.licence.not_stated", lang) if x == NOT_STATED else x for x in pts.get("licenses") or []]
    if pts.get("lic_why_codes"):
        pts["lic_whys"] = [t(f"atlas.why.{c}", lang) for c in pts["lic_why_codes"]]
    sa = []
    for x in pts.get("sa_labels") or []:
        m = re.match(r"CC BY-SA \d\.\d", x.get("label") or "")
        x = dict(x, label=_reword(x["label"], "atlas.sa.or_later", lang, licence=m.group(0))) if m else dict(x)
        ts = re.fullmatch(r"typeset by (.+) for the (.+)", x.get("credit") or "")
        if ts:
            x["credit"] = _reword(x["credit"], "atlas.cite.typeset_by", lang, who=ts.group(1), project=ts.group(2))
        sa.append(x)
    pts["sa_labels"] = sa
    if pts.get("source_cites"):  # a citation the studio wrote, in lang (one the data carries otherwise stays)
        pts["source_cites"] = [source_cite(src, lang) if c == source_cite(src) else c
                               for src, c in zip(pts.get("sources") or [], pts["source_cites"])]
    meta = copy.deepcopy(meta)
    if meta.get("licence_rule"):
        meta["licence_rule"] = _reword(meta["licence_rule"], "atlas.meta.licence_rule." + ("public" if meta.get("public") else "private"), lang)
    for ing in meta.get("ingredients") or []:
        if ing.get("rule"):
            kw = {"k": PICKS_PER_INGREDIENT, "seed": meta.get("seed", SEED)}
            codes = ing.get("tags") or []
            if lang != "en" and ing["rule"] == t("atlas.ingredients.rule", "en", tags=", ".join(codes), **kw):
                # the tags by their names in lang (the codes are the English names), as the page's filters show them
                names = [t(f"atlas.tag.{c}", lang) if f"atlas.tag.{c}" in catalog(lang) else c.replace("_", " ") for c in codes]
                ing["rule"] = t("atlas.ingredients.rule", lang, tags=", ".join(names), **kw)
    d = meta.get("descriptors") or {}
    for f in ("descriptor", "distance"):
        if d.get(f):
            d[f] = _reword(d[f], f"atlas.about.{f}_value", lang)
    return pts, meta


def write_page(out: Path, data: dict, samples: dict | None, mei_errors: dict | None, lang: str = "en",
               shared: Path | None = None, shared_rel: str = "../../atlas/") -> Path:
    """The page and its data files (atlas-index.js, detail/, atlas-data.js, meta.json) in lang (i18n: en, es).
    shared (a language's twin, owner 2026-11-28): the English atlas folder, whose language-neutral files (mei/, notes/,
    abc/, incipit/, vendor/, samples/) this page loads from shared_rel (its path from this page) instead of a copy;
    only the page, its words and its index and detail files are written here."""
    from .page import FONTS, WEB, _font_css, _js_json, repo_paths  # noqa: PLC0415

    out.mkdir(parents=True, exist_ok=True)
    (out / "assets").mkdir(exist_ok=True)
    for old in (out / "assets").glob("*"):
        old.unlink()  # only files this writer owns
    for f in (WEB / "fonts" / "atlas").iterdir():  # each font ships with its OFL licence beside it
        (out / "assets" / f.name).write_bytes(f.read_bytes())
    TH.favicon(out / "assets")  # design's favicon, this page's own copy
    if not shared:
        (out / "vendor").mkdir(exist_ok=True)
    if VEROVIO_JS.exists() and not shared:
        (out / "vendor" / "verovio-toolkit-wasm.js").write_bytes(VEROVIO_JS.read_bytes())
        for name, text in verovio_licences(_npm_version(VEROVIO_JS)).items():  # LGPL-complete beside the binary
            (out / "vendor" / name).write_text(text, encoding="utf-8")
        (out / "vendor" / "VEROVIO-NOTICE.txt").write_text(
            f"verovio-toolkit-wasm.js: Verovio {_npm_version(VEROVIO_JS)} (npm package \"verovio\"), the music engraving "
            "library of the RISM Digital Center, Switzerland.\nLicence: LGPL-3.0-only (https://www.gnu.org/licenses/lgpl-3.0.html).\n"
            "Source: https://github.com/rism-digital/verovio\nShipped unmodified, byte for byte as published.\n",
            encoding="utf-8")
    text = localize("c_atlastext", json.loads(TEXT.read_text(encoding="utf-8")), lang) if TEXT.exists() else {}
    meta = dict(data["meta"])
    meta["samples"] = samples
    meta["mei_errors"] = len(mei_errors or {})
    src = shared or out  # the score files' index: this atlas's own, or the English one it shares
    rf = src / "mei" / "ranges.json"
    meta["mei_ranges"] = json.loads(rf.read_text()) if rf.exists() else []  # [[first, last]] per published score file
    meta["verovio"] = t("atlas.meta.verovio", lang, version=_npm_version(VEROVIO_JS))  # "verovio 6.4.1 (JS toolkit, LGPL-3.0)"
    meta = repo_paths(meta)  # no absolute path reaches a page
    kf = src / "mei" / "kept.json"
    kept = set(json.loads(kf.read_text())) if kf.exists() else set()
    points = dict(data["points"], play=[1 if i in kept else 0 for i in range(data["points"]["n"])])
    points, meta = page_words(points, meta, lang)
    payload = {"points": points, "meta": meta, "text": text}
    # the whole data in one file: what the hero and design tools read (window.__ATLAS); the page itself does not load it
    (out / "atlas-data.js").write_text("window.__ATLAS=" + _js_json(payload) + ";\n", encoding="utf-8")
    write_index(out, points, meta, text)
    html = (WEB / "atlas.html").read_text(encoding="utf-8")
    html = (html.replace("{{lang}}", html_lang(lang)).replace("{{title}}", t("atlas.page.title", lang))
            .replace("{{noscript}}", t("atlas.page.noscript", lang)))
    css = (WEB / "atlas.css").read_text(encoding="utf-8")
    html = html.replace("/*FONTS*/", ATLAS_FONT_CSS).replace("/*CSS*/", css + "\n" + TH.css())
    html = html.replace("/*THEME_HEAD*/", TH.head() + "\n" + TH.favicon_links("assets/")).replace("/*THEME_BTN*/", TH.template(lang))  # the one theme switch (design's kit)
    js = ((f"window.__ATLAS_SHARED={json.dumps(shared_rel)};\n" if shared else "")
          + js_prelude(lang, ("atlas", "sound", "lang")) + "\n" + (WEB / "sound.js").read_text(encoding="utf-8") + "\n"
          + (WEB / "langbar.js").read_text(encoding="utf-8") + "\n" + TH.js() + "\n" + (WEB / "atlas.js").read_text(encoding="utf-8"))  # the page's words first, then the sound bus
    html = html.replace("/*JS*/", js.replace("</script", "<\\/script"))
    (out / "index.html").write_text(html, encoding="utf-8")
    (out / "meta.json").write_text(json.dumps({k: v for k, v in meta.items() if k != "not_mapped"} | {
        "not_mapped_n": len(meta.get("not_mapped") or [])}, indent=1), encoding="utf-8")
    return out / "index.html"


# What the page needs before it can draw the map and list (atlas-index.js) and what only a piece's drawer needs
# (detail/<k>.js, DETAIL_SHARD points each, fetched when a drawer opens). Everything else stays in atlas-data.js.
INDEX_COLUMNS = ["n", "seed", "title", "x", "y", "year", "composer", "composers", "source", "sources", "region", "regions",
                 "tags", "tag_names", "process_tags", "lic", "lic_names", "source_urls", "play", "year_sources", "keys",
                 "metres", "licenses", "lic_whys", "lic_why_codes", "sa", "sa_labels", "source_cites", "tag_labels"]
DETAIL_COLUMNS = ["id", "year_source", "key", "metre", "voices", "notes", "license", "lic_why"]
DETAIL_SHARD = 1000


def gz_b64(obj) -> str:
    return base64.b64encode(gzip.compress(json.dumps(obj, separators=(",", ":")).encode(), 9, mtime=0)).decode()


def write_index(out: Path, points: dict, meta: dict, text: dict) -> None:
    """atlas-index.js (window.__ATLAS_INDEX: meta, text and the index columns as gzip+base64 JSON) and detail/<k>.js
    (__atlasDetail(k, gzip+base64 of {column: values} for points k*DETAIL_SHARD ...))."""
    from .page import _js_json  # noqa: PLC0415

    n = points["n"]
    m = {k: v for k, v in meta.items() if k != "not_mapped"} | {"not_mapped_n": len(meta.get("not_mapped") or []),
                                                                  "detail_shard_size": DETAIL_SHARD}
    core = {k: points[k] for k in INDEX_COLUMNS}
    (out / "atlas-index.js").write_text("window.__ATLAS_INDEX=" + _js_json({"meta": m, "text": text, "core": gz_b64(core)})
                                        + ";\n", encoding="utf-8")
    d = out / "detail"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("*.js"):
        old.unlink()  # only files this writer owns
    for k, s in enumerate(range(0, n, DETAIL_SHARD)):
        part = {c: points[c][s:s + DETAIL_SHARD] for c in DETAIL_COLUMNS}
        (d / f"{k}.js").write_text(f'__atlasDetail({k},"{gz_b64(part)}");\n', encoding="utf-8")


def read_index(out: Path) -> dict:
    """The index columns a built page loads (atlas-index.js), decoded."""
    t = (out / "atlas-index.js").read_text(encoding="utf-8")
    ix = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
    return json.loads(gzip.decompress(base64.b64decode(ix["core"])))


# The Explore page's faces (design spec 3, OFL-1.1, from the design lane's Fontsource set; web/fonts/atlas/): Newsreader
# and IBM Plex Mono for the page, and one display face per era for the drawer's plate (fetched only when used).
ATLAS_FONT_CSS = "\n".join(
    f'@font-face{{font-family:"{fam}";src:url(assets/{f}) format("woff2");font-weight:{w};font-style:{st};font-display:swap}}'
    for fam, f, w, st in [
        ("Newsreader", "newsreader-latin-opsz-normal.woff2", "200 800", "normal"),
        ("Newsreader", "newsreader-latin-opsz-italic.woff2", "200 800", "italic"),
        ("IBM Plex Mono", "ibm-plex-mono-latin-400-normal.woff2", "400", "normal"),
        ("EB Garamond", "eb-garamond-latin-wght-normal.woff2", "400 800", "normal"),
        ("IM Fell English", "im-fell-english-latin-400-normal.woff2", "400", "normal"),
        ("Bodoni Moda", "bodoni-moda-latin-opsz-normal.woff2", "400 900", "normal"),
        ("Abril Fatface", "abril-fatface-latin-400-normal.woff2", "400", "normal"),
        ("Federant", "federant-latin-400-normal.woff2", "400", "normal")])


def verovio_licences(version: str) -> dict[str, str]:
    """COPYING.LESSER and COPYING of Verovio `version`, from the installed Python wheel's metadata (the npm package
    ships none). Only when the wheel is the same release as the vendored JS toolkit; else {}."""
    try:
        from importlib.metadata import distribution  # noqa: PLC0415
        d = distribution("verovio")
    except Exception:  # noqa: BLE001
        return {}
    if d.version != version:
        return {}
    out = {}
    for f in d.files or []:
        if f.name in ("COPYING.LESSER", "COPYING"):
            out[f.name] = Path(d.locate_file(f)).read_text(encoding="utf-8")
    return out


def _npm_version(js: Path) -> str:
    try:
        return json.loads((js.parent.parent / "package.json").read_text())["version"]
    except Exception:  # noqa: BLE001
        return "?"



MEI_FILE_LIMIT = 4_000_000  # bytes per published score file (the export's hard limit is 10 MB)


def pack_mei(cache: Path, out: Path, keep=lambda i: True, limit: int = MEI_FILE_LIMIT, fmt: str = "js") -> list[list[int]]:
    """Publish the engraved scores as size-bounded files: mei/<k>.js -> __atlasMei(k, {point index: MEI}), each a
    contiguous run of point indexes and at most ~`limit` bytes. `keep(i)` decides which pieces are published (the
    public build keeps only open ones). Returns [[first, last], ...] per file (the page's lookup table) and writes it
    to mei/ranges.json."""
    d = out / "mei"
    d.mkdir(parents=True, exist_ok=True)
    for old in list(d.glob("*.js")) + list(d.glob("*.bin")):
        old.unlink()  # only files this writer owns
    ranges: list[list[int]] = []
    cur: dict[str, str] = {}
    size = 0
    kept: list[int] = []

    def flush() -> None:
        nonlocal cur, size
        if cur:
            k = len(ranges)
            idx = sorted(int(x) for x in cur)
            write_shard(d, "__atlasMei", k, cur, fmt)
            ranges.append([idx[0], idx[-1]])
        cur, size = {}, 0

    for js in sorted(cache.glob("*.js"), key=lambda p: int(p.stem)):
        shard = json.loads(gzip.decompress(base64.b64decode(js.read_text().split('"')[1])))
        for key in sorted(shard, key=int):
            if not keep(int(key)):
                continue
            est = len(gzip.compress(shard[key].encode(), 6)) * 4 // 3 + 64
            if cur and size + est > limit:
                flush()
            cur[key] = shard[key]
            kept.append(int(key))
            size += est
    flush()
    (d / "ranges.json").write_text(json.dumps(ranges), encoding="utf-8")
    (d / "kept.json").write_text(json.dumps(sorted(kept)), encoding="utf-8")  # point indexes with a published score
    return ranges


# ---------- note lists: what Play and a star's hover sound need, without the 7 MB Verovio toolkit in the browser
# Each engraved piece's notes as Verovio's own timemap gives them (the same toolkit version as the page's):
# {"n": [on, dur, pitch, on, dur, pitch, ...] (on as the delta from the previous onset, ms), "b": [bar onsets, as
# deltas, ms]} (the bars feed the drawer's form fingerprint). Published only for the pieces whose score is published
# (the same licence as the sound).
NOTES_FILE_LIMIT = 400_000   # bytes of base64 per published notes file
INCIPIT_MS, INCIPIT_MAX, INCIPIT_SHARD = 8000, 48, 1000


def midi_notes(data: bytes) -> list[tuple[int, int, int]]:
    """(on_ms, dur_ms, pitch) of every note in a standard MIDI file (formats 0/1, tempo map from any track)."""
    import struct  # noqa: PLC0415

    if data[:4] != b"MThd":
        return []
    _fmt, ntrk, div = struct.unpack(">HHH", data[8:14])
    pos, tracks = 14, []
    for _ in range(ntrk):
        if data[pos:pos + 4] != b"MTrk":
            break
        ln = struct.unpack(">I", data[pos + 4:pos + 8])[0]
        tracks.append(data[pos + 8:pos + 8 + ln])
        pos += 8 + ln
    events, tempos = [], [(0, 500000)]
    for tr in tracks:
        i, tick, status = 0, 0, 0
        while i < len(tr):
            v = 0
            while True:
                c = tr[i]; i += 1; v = (v << 7) | (c & 0x7F)
                if c < 0x80:
                    break
            tick += v
            b0 = tr[i]
            if b0 >= 0x80:
                status = b0; i += 1
            if status == 0xFF:
                typ = tr[i]; i += 1
                ln = 0
                while True:
                    c = tr[i]; i += 1; ln = (ln << 7) | (c & 0x7F)
                    if c < 0x80:
                        break
                if typ == 0x51:
                    tempos.append((tick, int.from_bytes(tr[i:i + 3], "big")))
                i += ln
            elif status in (0xF0, 0xF7):
                ln = 0
                while True:
                    c = tr[i]; i += 1; ln = (ln << 7) | (c & 0x7F)
                    if c < 0x80:
                        break
                i += ln
            else:
                hi = status & 0xF0
                if hi in (0xC0, 0xD0):
                    i += 1
                else:
                    d1, d2 = tr[i], tr[i + 1]; i += 2
                    if hi == 0x90 and d2 > 0:
                        events.append((tick, 1, status & 0x0F, d1))
                    elif hi == 0x80 or (hi == 0x90 and d2 == 0):
                        events.append((tick, 0, status & 0x0F, d1))
    tempos.sort()
    def ms(t):  # ticks -> ms through the tempo map
        out, last_t, last_us = 0.0, 0, tempos[0][1]
        for tt, us in tempos[1:]:
            if tt >= t:
                break
            out += (tt - last_t) * last_us / div / 1000; last_t, last_us = tt, us
        return out + (t - last_t) * last_us / div / 1000
    events.sort(key=lambda e: (e[0], e[1]))
    open_, notes = {}, []
    for tick, on, ch, p in events:
        if on:
            open_.setdefault((ch, p), []).append(tick)
        elif open_.get((ch, p)):
            t0 = open_[(ch, p)].pop(0)
            notes.append((t0, tick, p))
    if len(tempos) == 1:
        conv = lambda t: t * tempos[0][1] / div / 1000  # noqa: E731
    else:
        conv = ms
    return sorted((int(round(conv(a))), max(30, int(round(conv(b) - conv(a)))), p) for a, b, p in notes)


def _notes_one(item: tuple[int, str]) -> tuple[int, dict | None]:
    i, mei = item
    try:
        tk = _toolkit()
        if not tk.loadData(mei):
            return i, None
        rows = midi_notes(base64.b64decode(tk.renderToMIDI()))  # one call: no per-note lookups on huge scores
        bars = sorted({int(round(e["tstamp"])) for e in tk.renderToTimemap({"includeMeasures": True, "includeRests": True})
                       if e.get("measureOn")})
        flat, prev = [], 0
        for t, d, p in rows:
            flat += [t - prev, d, p]
            prev = t
        return i, ({"n": flat, "b": [b - (bars[j - 1] if j else 0) for j, b in enumerate(bars)]} if flat else None)
    except Exception:  # noqa: BLE001 - a piece without notes just has no hover sound
        return i, None


def notes_cache(private: Path, jobs: int = 4, log=print) -> Path:
    """private/.cache/notes/<n>.json: {point index: flat notes} for each engraving-cache shard, kept while the MEI
    shard is unchanged (its sha-256 prefix is stored beside it)."""
    src, d = private / ".cache" / "mei", private / ".cache" / "notes"
    d.mkdir(parents=True, exist_ok=True)
    todo = []
    for js in sorted(src.glob("*.js"), key=lambda p: int(p.stem)):
        key = hashlib.sha256(js.read_bytes()).hexdigest()[:16]
        f = d / f"{js.stem}.json"
        if f.exists() and (d / f"{js.stem}.key").exists() and (d / f"{js.stem}.key").read_text() == key:
            continue
        todo.append((js, key))
    if todo:
        log(f"notes: {len(todo)} shards to read")
        ctx = mp.get_context("fork")
        with ctx.Pool(max(1, jobs), maxtasksperchild=400) as pool:
            for js, key in todo:
                shard = json.loads(gzip.decompress(base64.b64decode(js.read_text().split('"')[1])))
                got = {str(i): n for i, n in pool.imap_unordered(_notes_one, [(int(k), v) for k, v in shard.items()], chunksize=4) if n}
                (d / f"{js.stem}.json").write_text(json.dumps(got, separators=(",", ":")), encoding="utf-8")
                (d / f"{js.stem}.key").write_text(key)
    return d


def pack_notes(private: Path, out: Path, keep=lambda i: True, n_points: int | None = None) -> dict:
    """Publish notes/<k>.js (__atlasNotes(k, {i: flat})) in size-bounded files of contiguous point indexes, and
    incipit/<k>.js (__atlasIncipit(k, {i: the first INCIPIT_MS of flat})) per INCIPIT_SHARD points, for `keep` only."""
    d = private / ".cache" / "notes"
    allnotes: dict[int, list] = {}
    for f in d.glob("*.json"):
        allnotes.update({int(k): v for k, v in json.loads(f.read_text()).items() if keep(int(k))})
    for kind in ("notes", "incipit"):
        (out / kind).mkdir(parents=True, exist_ok=True)
        for old in (out / kind).glob("*.js"):
            old.unlink()  # only files this writer owns
    ranges, cur, size = [], {}, 0

    def flush():
        nonlocal cur, size
        if cur:
            k = len(ranges)
            (out / "notes" / f"{k}.js").write_text(shard_js("__atlasNotes", k, cur), encoding="utf-8")
            idx = sorted(int(x) for x in cur)
            ranges.append([idx[0], idx[-1]])
        cur, size = {}, 0

    for i in sorted(allnotes):
        est = len(json.dumps(allnotes[i], separators=(",", ":"))) // 3 + 16  # gzip+base64 of small ints, roughly
        if cur and size + est > NOTES_FILE_LIMIT:
            flush()
        cur[str(i)] = allnotes[i]
        size += est
    flush()
    inc: dict[int, dict] = {}
    for i, rec in allnotes.items():
        flat = rec["n"]
        t, keepn = 0, []
        for j in range(0, len(flat), 3):
            t += flat[j]
            if t > INCIPIT_MS or j // 3 >= INCIPIT_MAX:
                break
            keepn += flat[j:j + 3]
        inc.setdefault(i // INCIPIT_SHARD, {})[str(i)] = keepn
    for k, v in inc.items():
        (out / "incipit" / f"{k}.js").write_text(shard_js("__atlasIncipit", k, v), encoding="utf-8")
    (out / "notes" / "ranges.json").write_text(json.dumps(ranges), encoding="utf-8")
    return {"files": len(ranges), "ranges": ranges, "pieces": len(allnotes), "incipit_shard": INCIPIT_SHARD}


def cache_engraved(private: Path) -> set[int]:
    """Point indexes that have an engraved score in a private build's engraving cache."""
    got: set[int] = set()
    for js in (private / ".cache" / "mei").glob("*.js"):
        got |= {int(k) for k in json.loads(gzip.decompress(base64.b64decode(js.read_text().split('"')[1])))}
    return got


def published(out: Path) -> dict[str, set[int]]:
    """What a built atlas actually ships: point indexes with a score (mei/) and with text (abc/)."""
    res = {}
    for kind in ("mei", "abc", "notes", "incipit"):
        got: set[int] = set()
        for js in (out / kind).glob("*.js"):
            got |= {int(k) for k in json.loads(gzip.decompress(base64.b64decode(js.read_text().split('"')[1])))}
        res[kind] = got
    return res


def publish(out: Path, private: Path, data: dict, allow_score: set[int], allow_text: set[int],
            soundfont: str = "MuseScore_General", lang: str = "en") -> dict:
    """Write a public atlas's files from explicit allow sets (the public site reads them back from
    public-build.json): ABC text for allow_text, scores (and so sound) for allow_score, the samples, the page."""
    from .synth import find_soundfont  # noqa: PLC0415

    write_abc_shards(data["rows_ok"], list(range(len(data["rows_ok"]))), out, fmt="js",
                     keep=lambda i: i in allow_text)
    samples = write_samples(out, find_soundfont(soundfont), fmt="mp3")
    ranges = pack_mei(private / ".cache" / "mei", out, keep=lambda i: i in allow_score, fmt="js")
    notes_cache(private, jobs=4)
    data["meta"]["notes"] = pack_notes(private, out, keep=lambda i: i in allow_score)
    cal = sampler_calibration(out, private, keep=lambda i: i in allow_score)
    if cal:
        samples["calib"] = cal
    data["meta"]["public_scores"] = {"kept": len(allow_score), "dropped_not_open": len(data["rows_ok"]) - len(allow_score),
                                     "files": len(ranges)}
    write_page(out, data, samples, mei_errors(private), lang)
    return published(out)


def build_public(out: Path, private: Path, train: Path = DEFAULT_TRAIN, works: Path | None = None,
                 eval_src: Path = DEFAULT_EVAL_SRC, soundfont: str = "MuseScore_General", log=print, lang: str = "en") -> dict:
    """The public atlas at `out`, filtered from the private build at `private` (its layout cache and engraving
    cache): ABC text, scores and sound only for open pieces. Returns the build data plus per-piece flags."""
    from .synth import find_soundfont  # noqa: PLC0415

    if not (private / ".cache" / "mei").is_dir():
        raise SystemExit(f"public atlas: no engraving cache at {private}/.cache/mei (run `studio atlas` first)")
    works = works if works is not None else train.parent / "works.parquet"
    data = build_data(train, works if works.exists() else None, eval_src, out, 1, log=log, public=True,
                      cache=private / ".cache")
    samples = write_samples(out, find_soundfont(soundfont), fmt="mp3")
    pm = public_mei(private, out, data["points"]["lic"])
    data["meta"]["public_scores"] = {k: v for k, v in pm.items() if k != "ranges"}
    write_page(out, data, samples, mei_errors(private), lang)
    engraved = set()
    for js in (out / "mei").glob("*.js"):
        engraved |= {int(k) for k in json.loads(gzip.decompress(base64.b64decode(js.read_text().split('"')[1])))}
    data["engraved"] = engraved
    return data


def public_mei(private_out: Path, out: Path, lic: list[int]) -> dict:
    """The public build's scores: the private build's engraving cache, open pieces only, packed by size."""
    ranges = pack_mei(private_out / ".cache" / "mei", out, keep=lambda i: lic[i] == 0, fmt="js")
    kept = sum(1 for js in (out / "mei").glob("*.js")
               for _ in json.loads(gzip.decompress(base64.b64decode(js.read_text().split('"')[1]))))
    return {"kept": kept, "dropped_not_open": sum(1 for c in lic if c != 0), "files": len(ranges), "ranges": ranges}
