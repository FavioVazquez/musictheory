"""Where the experiment stands: phase one, v2 and Experiment C, one block shared by the Experiment landing, the
showcase's story landing and the results story (owner 2026-11-26 via the director: build in public; everything but
the final write-up, the paper and the final results).

The text is site/stages.json, one voice for all three pages (status lines from the writeup lane). This module renders
it to one HTML block (each page styles it with its own tokens) and refuses text that would publish what is not final:
the release's held-results strings and links to v2 or Experiment C model output (all three stages are final, director
2026-12-02). Facts come from main only; every number in the file carries its source.
"""

from __future__ import annotations

import datetime as dt
import functools
import hashlib
import json
import re
import subprocess
from html import escape
from pathlib import Path

from . import i18n
from .i18n import t

SITE = Path(__file__).resolve().parents[2] / "site" / "stages.json"
REPO = "https://github.com/FavioVazquez/musictheory"
STATES = ("complete", "running", "queued")
# the release's held_results strings (release/scrub.yaml site.held_results): a page carrying one fails the export
HELD = ("Generated music; analysis pending", "v2, a second, separately pre-registered experiment")
# no v2 or Experiment C samples, scores or outputs anywhere (director 2026-11-26): nothing may point at model output
# or at a v2 / Experiment C results file
NO_LINK = re.compile(r"(?:^|/)(?:runs|pools?|samples?|model-samples|gen-|report-v2|report-expc|eval/results/(?!s6_gate_v2/))",
                     re.I)
# design W4 (2026-11-26): v2's dated "now" line is free text; a line that names the chosen size or budget, a rung that
# runs only if an earlier one won (500M), a pass or fail, or a share would publish a v2 result the block says it
# does not report. The writeup lane's line names what runs and what comes next, never an outcome.
NOW_RESULT = re.compile(r"\b(?:chos(?:e|en)|picked|selected|won|wins|winner|beat|beats|passed|failed|pass|fail|"
                        r"not needed|is needed|needed)\b|\b500\s?M\b|\d+(?:\.\d+)?\s?%|\bshare of\b", re.I)
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
# the words come from the writeup lane's STATUS.md on main (director 2026-11-26, after design W6/W7: the block lagged
# it twice). stages.json records the sha256 of the STATUS.md it was written from (_status); when main's file differs,
# check fails until the block is re-read and the hash updated.
STATUS_PATH, STATUS_REF = "writeup/public/STATUS.md", "main"


@functools.lru_cache(maxsize=8)
def status_sha256(ref: str = STATUS_REF, root: Path | None = None) -> str | None:
    """sha256 of STATUS.md on main (git show, so a branch behind main still compares with main). Where main has no
    such file (a clone of the public repository without a `main` ref, a copy without git), the STATUS.md in the tree
    itself (director 2026-11-26: the public repository ships it byte for byte); None where neither exists."""
    root = Path(root) if root else SITE.parents[2]
    try:
        r = subprocess.run(["git", "-C", str(root), "show", f"{ref}:{STATUS_PATH}"], capture_output=True, timeout=30)
        if r.returncode == 0:
            return hashlib.sha256(r.stdout).hexdigest()
    except (OSError, subprocess.SubprocessError):
        pass
    f = root / STATUS_PATH
    return hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else None


def load(path: Path = SITE, lang: str = "en") -> dict:
    """The block's data, checked (on the English source, which STATUS.md and the release's strings are in), then in
    lang (i18n.localize; the same data in English)."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    bad = check(data)
    if bad:
        raise SystemExit("stages: " + "; ".join(bad))
    return i18n.localize("c_stages", data, lang)


def _texts(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if not k.startswith("_"):
                yield from _texts(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _texts(v)


def _hrefs(data: dict):
    for t in _texts(data):
        for m in LINK.finditer(t):
            yield m.group(2)
    for st in data.get("stages") or []:
        for f in st.get("facts") or []:
            if f.get("href"):
                yield f["href"]


def check(data: dict, status: str | None = "main") -> list[str]:
    """What would make the block unpublishable, as messages (empty when clean). status: the sha256 of the current
    STATUS.md ("main" reads it from main; None skips the comparison, as where main's STATUS.md cannot be read)."""
    bad = []
    rec = (data.get("_status") or {}).get("sha256")
    cur = status_sha256() if status == "main" else status
    if not rec:
        bad.append(f"no _status.sha256: record the sha256 of the {STATUS_PATH} the block was written from")
    elif cur and cur != rec:
        bad.append(f"STATUS changed: re-read and update ({STATUS_PATH} on {STATUS_REF} is sha256 {cur[:12]}, "
                   f"the block was written from {rec[:12]})")
    keys = [s.get("key") for s in data.get("stages") or []]
    if keys != ["phase-one", "v2", "expc"]:
        bad.append(f"stages must be phase-one, v2, expc in that order, not {keys}")
    for s in data.get("stages") or []:
        if s.get("state") not in STATES:
            bad.append(f"{s.get('key')}: state {s.get('state')!r} is not one of {STATES}")
        if not (s.get("status") or "").strip():
            bad.append(f"{s.get('key')}: no status line")
        if s.get("now"):
            try:
                dt.date.fromisoformat(s["now"].get("date") or "")
            except ValueError:
                bad.append(f"{s.get('key')}: now.date is not an ISO date")
            m = NOW_RESULT.search(s["now"].get("text") or "")
            if m:
                bad.append(f"{s.get('key')}: the now line may say what runs, never what a run decided ({m.group(0)!r})")
        # v2 and Experiment C are complete: their reports are final (director 2026-12-02, owner's STORY ruling 16:12Z)
    for t in _texts(data):
        for m in HELD:
            if m.lower() in t.lower():
                bad.append(f"carries the release's held-results string {m!r}")
    for h in _hrefs(data):
        if NO_LINK.search(h):
            bad.append(f"links to model output or a results file: {h}")
        if not (h.startswith(("https://", "page:", "#")) or re.match(r"^[\w.-]+(/[\w.@-]+)*/?(#[\w-]+)?$", h)):
            bad.append(f"link {h!r} is neither a repository path, page:<name> nor https")
    return bad


def href(h: str, pages: dict[str, str] | None = None) -> str | None:
    """A repository path -> its page on GitHub (main); page:<name> -> the page's own relative link (None when the
    page is not in this tree); anything else as given."""
    if h.startswith("page:"):
        return (pages or {}).get(h[5:])
    if h.startswith(("https://", "#")):
        return h
    kind = "tree" if h.endswith("/") else "blob"
    return f"{REPO}/{kind}/main/{h.rstrip('/')}"


def _inline(t: str, pages: dict | None) -> str:
    """Escaped text with [label](href) links (a link whose page is not in this tree stays plain text)."""
    out, at = [], 0
    for m in LINK.finditer(t):
        out.append(escape(t[at:m.start()]))
        u = href(m.group(2), pages)
        pg = f' data-page="{escape(m.group(2)[5:])}"' if m.group(2).startswith("page:") else ""
        out.append(f'<a href="{escape(u)}"{pg}>{escape(m.group(1))}</a>' if u else escape(m.group(1)))
        at = m.end()
    out.append(escape(t[at:]))
    return "".join(out)


def _day(iso: str, lang: str = "en") -> str:
    """An ISO date as the page writes it ("26 November 2026"), month name and order from the catalogue."""
    d = dt.date.fromisoformat(iso)
    months = (t("stages.month.1", lang), t("stages.month.2", lang), t("stages.month.3", lang), t("stages.month.4", lang),
              t("stages.month.5", lang), t("stages.month.6", lang), t("stages.month.7", lang), t("stages.month.8", lang),
              t("stages.month.9", lang), t("stages.month.10", lang), t("stages.month.11", lang),
              t("stages.month.12", lang))
    return t("stages.date", lang, day=d.day, month=months[d.month - 1], year=d.year)


def html(data: dict, pages: dict[str, str] | None = None, heading: str = "h3", lang: str = "en") -> str:
    """The block: one card per stage (state, name, status line, what and why, the facts with their sources)."""
    rows = []
    for s in data["stages"]:
        facts = "".join(
            f'<div class="stg-fact"><dt>{escape(f["label"])}</dt><dd>{_inline(f["text"], pages)}'
            + (f' <a class="stg-src" href="{escape(href(f["href"], pages) or "")}">{escape(f.get("source") or t("stages.fact.source", lang))}</a>'
               if f.get("href") and href(f["href"], pages) else "")
            + "</dd></div>"
            for f in s.get("facts") or [])
        paras = "".join(f'<p class="stg-p">{_inline(p, pages)}</p>' for p in s.get("body") or [])
        now = s.get("now")  # the dated one-liner of what runs now (the writeup lane's current line)
        if now:
            paras = (f'<p class="stg-now"><time datetime="{escape(now["date"])}">{escape(_day(now["date"], lang))}</time> '
                     f'{_inline(now["text"], pages)}</p>') + paras
        rows.append(
            f'<li class="stg-item stg-{escape(s["state"])}" id="stage-{escape(s["key"])}">'
            f'<div class="stg-top"><span class="stg-state"><span class="stg-dot" aria-hidden="true"></span>'
            f'{escape(s["state_label"])}</span><{heading} class="stg-name">{escape(s["name"])}</{heading}></div>'
            f'<p class="stg-status" role="status">{_inline(s["status"], pages)}</p>{paras}'
            + (f'<dl class="stg-facts">{facts}</dl>' if facts else "") + "</li>")
    note = f'<p class="stg-note">{_inline(data["note"], pages)}</p>' if data.get("note") else ""
    return f'<div class="stg"><ol class="stg-list">{"".join(rows)}</ol>{note}</div>'


def page_data(data: dict, pages: dict[str, str] | None = None, heading: str = "h3", lang: str = "en") -> dict:
    """What a page embeds: its section's kicker, title and lede (HTML, links resolved) and the block."""
    return {"kicker": data.get("kicker") or "", "title": data.get("title") or "",
            "lede_html": _inline(data.get("lede") or "", pages), "html": html(data, pages, heading, lang)}
