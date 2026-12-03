"""The public site: `studio site --public --out DIR` assembles the tree the release export publishes (site/ on
GitHub Pages) and writes DIR/public-build.json, the contract the export checks (release/RELEASE.md, "The public
site"; director 2026-11-24):

    {"public": true, "built": "<ISO time>", "git": "<sha>", "studio_version": "...",
     "pieces": [{"id", "licence_class": "open|nc|research_only", "engraving": bool, "audio": bool}, ...]}

What goes in:
- index.html: the home page (Listen / Explore / Experiment) in public mode;
- atlas/: the public atlas (atlas.build_public), where only open pieces carry a score, text and sound;
- showcase/: the guided listen built from the showcase's openly licensed records only, with no model samples;
- model-samples/: only with --with-model-samples, the model-output pages (story, pools, preview, progress, v2),
  copied from already built trees and refused if they hold an absolute path or a file over 10 MB.

Licence classes come from the data build's per-piece license_class (atlas pieces) or, for the showcase, which is not
in the data manifests, from each record's own licence statement: open only when it names public domain from
Mutopia, CC0, CC BY or CC BY-SA for the encoding; anything else is research_only (or "permission"), so it is withheld.
Every piece carries its licence text verbatim, and text that reads restricted (permission, all rights reserved,
NC, ND, research-only; the export's own cross-check) makes a piece restricted whatever its class says.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from . import atlas as A
from . import home as H
from . import page as PG
from . import stages
from .i18n import localize, t

ROOT = Path(__file__).resolve().parents[2]
SHOWCASE = ROOT / "showcase"
MAX_FILE = 10 * 1000 * 1000
MODEL_PAGES = ["story", "pools", "preview", "progress", "v2-fixture"]
OPEN_ENCODING = re.compile(r"Public domain \(Mutopia\)|\bCC0\b|\bCC[- ]BY(?:-SA)?\b(?!-N)", re.I)  # CC BY / BY-SA; NC, ND never
PUBLIC_HERO_FALLBACK = ["joplin-solace", "sousa", "slave-songs"]  # a rag, a march, a spiritual (charter ingredients)
ABS_PATH = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/|/tmp/claude-\d+")  # home or session-scratch paths leak


def embedded_rights(rec: dict) -> str | None:
    """The rights statement inside a music21-corpus encoding (MusicXML <rights>, Humdrum !!!YEC/!!!YEM), or None.
    music21's corpus licence (corpus/license.txt) says each encoding carries its own licence and that the corpus is
    distributed "with the permission of the encoders": an encoding that states none is only permitted, not open."""
    rel = rec.get("music21")
    if not rel:
        return None
    import zipfile  # noqa: PLC0415

    import music21  # noqa: PLC0415

    p = Path(music21.__file__).parent / "corpus" / rel
    if not p.exists():
        return None
    if p.suffix == ".mxl":
        z = zipfile.ZipFile(p)
        names = [n for n in z.namelist() if n.endswith((".xml", ".musicxml")) and not n.startswith("META-INF")]
        txt = z.read(names[0]).decode("utf-8", "ignore") if names else ""
    else:
        txt = p.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"<rights[^>]*>(.*?)</rights>", txt, re.S)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    hum = [ln.split(":", 1)[1].strip() for ln in txt.splitlines() if re.match(r"!!!(YEC|YEM)\b", ln) and ":" in ln]
    return " ".join(hum) if hum else None


def showcase_licence(rec: dict) -> str:
    """The licence text that decides a showcase record: the record's own statement, and for a music21-corpus
    encoding also the rights statement inside the file, verbatim."""
    lic = str(rec.get("license") or "")
    if rec.get("music21"):
        r = embedded_rights(rec)
        lic += f" | encoding's own rights statement: {r}" if r else " | encoding states no rights (music21 corpus: distributed with the encoders' permission)"
    return lic


def showcase_class(rec: dict) -> tuple[str, str]:
    """(licence_class, reason) of a showcase record, from its own licence statement. Text that reads restricted
    (A.RESTRICTED_TEXT, the export's cross-check) wins over an open-looking phrase: "permission" means permission."""
    lic = showcase_licence(rec) if rec.get("music21") else str(rec.get("license") or "")
    if rec.get("music21"):  # the file's own statement decides, not the record's summary of it
        r = embedded_rights(rec)
        if not r:
            return "permission", f"{lic}"
        if A.RESTRICTED_TEXT.search(r) or not OPEN_ENCODING.search(r):
            return ("permission" if re.search("permission", r, re.I) else "research_only"), lic
        return "open", lic
    if re.search("permission", lic, re.I):
        return "permission", f"record licence: {lic} (a permission covers this project's use, not redistribution)"
    if A.RESTRICTED_TEXT.search(lic):
        return "research_only", f"record licence reads restricted: {lic}"
    if OPEN_ENCODING.search(lic):
        return "open", f"record licence: {lic}"
    return "research_only", f"encoding not under an open licence in the record or the data manifests ({lic or 'none stated'})"


def _own_repo(root: Path = ROOT) -> bool:
    """True only when `root` (the studio folder) is studio/ of the git repository that tracks this code. A tree with no
    .git of its own (an archive build) would otherwise find a parent folder's repository and stamp its sha
    (director 2026-11-25: design's archive build of aeea247 recorded the wrong sha)."""
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root, capture_output=True, text=True,
                             check=True).stdout.strip()
        if not top or Path(top).resolve() != root.resolve().parent:
            return False
        subprocess.run(["git", "ls-files", "--error-unmatch", "src/studio/site.py"], cwd=root, capture_output=True,
                       text=True, check=True)
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def _git_clean(root: Path = ROOT) -> bool:
    """True when studio/ has no uncommitted change to tracked files or new files (the tree is the commit's), else
    False, and False when the tree is not inside its own repository (git "unknown"). public-build.json records it
    next to the sha (release provenance check)."""
    if not _own_repo(root):
        return False
    try:
        out = subprocess.run(["git", "status", "--porcelain", "--", "."], cwd=root, capture_output=True, text=True,
                             check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return False
    return not [ln for ln in out.splitlines() if ln.strip() and not ln.endswith(("/out-public/", "/out/"))]


def _git_sha(root: Path = ROOT) -> str:
    """The commit of studio/'s own repository, or "unknown" (never a parent folder's repository's sha)."""
    if not _own_repo(root):
        return "unknown"
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


# Inputs the public build reads that git does not carry (git-ignored or outside the repository). The build checks every
# one before it starts and stops with the list of what is missing and how to get it, so an archive build either
# reproduces the tree or fails (director 2026-11-25: an archive build without sources/ ran to the end without the
# showcase's downloaded scores). README "Building the public site" lists the same.
def required_inputs(private_atlas: Path, train: Path, eval_src: Path, samples_run: Path, *, showcase: bool = True,
                    thumbs: bool = True, story: bool = True, model_samples: str = "phase-one",
                    soundfont: str = "MuseScore_General", root: Path = ROOT) -> list[tuple[Path, str]]:
    """[(path, what it is and how to get it)] for every input the build needs that git does not carry."""
    from .atlas import VEROVIO_JS  # noqa: PLC0415

    need = [(private_atlas / ".cache" / "mei", "the private atlas's engraving cache: run `studio atlas` (private build) first"),
            (train, "the data build's training file (data lane)"),
            (eval_src, "the evaluation code the descriptors are read from (eval lane)"),
            (VEROVIO_JS, "Verovio's JS toolkit: `cd tools && npm ci` (tools/node_modules)")]
    try:
        from .synth import find_soundfont  # noqa: PLC0415
        find_soundfont(soundfont)
    except (FileNotFoundError, SystemExit, ImportError):
        need.append((root / "soundfonts" / f"{soundfont}.sf2", "the SoundFont: `bash scripts/fetch-soundfont.sh` (soundfonts/)"))
    if showcase:
        for r in _records(root / "showcase" / "showcase.jsonl"):
            if r.get("path"):
                need.append(((root / "showcase" / r["path"]).resolve(),
                             f"showcase record {r['id']}'s score: the downloaded source (sources/raw/, see showcase/SOURCES or the record's source_url)"))
        if model_samples == "phase-one":
            need.append((samples_run, "the phase-one samples run (model lane)"))
    if story:
        need += [(p, "an evaluation report (eval lane)") for p in STORY_REPORTS.values()]
        need.append((STORY_MANIFEST, "the data build's manifest (data lane)"))
    if thumbs:
        need += [(root / "tools" / "node_modules" / "playwright-core", "the screenshot library: `cd tools && npm ci`"),
                 (root / "tools" / "thumbs.mjs", "the thumbnail script (in git)"),
                 (Path(os.environ["STUDIO_CHROME"]) if os.environ.get("STUDIO_CHROME") else
                  root / ".browsers" / "chromium_headless_shell-1254" / "chrome-headless-shell-linux64" / "chrome-headless-shell",
                  "the headless Chromium for the home thumbnails (.browsers/, or STUDIO_CHROME)")]
        if not shutil.which("node"):
            need.append((root / "node", "node on PATH (the home thumbnails)"))
    return need


def check_inputs(need: list[tuple[Path, str]]) -> None:
    """Stop the build, before it writes anything, when any required input is missing."""
    missing = [(p, why) for p, why in need if not Path(p).exists()]
    if missing:
        raise SystemExit("public site: required inputs are missing (they are not in git; see README, "
                         "\"Building the public site\"):\n" + "\n".join(f"  - {p}: {why}" for p, why in missing))


def _records(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip().startswith("{")]


# The phase-one samples on the public Experiment landing (owner decision 2026-11-24, relayed by the director: they go
# public by default): arm A, training seed 0, the final report's list (a) (prereg Amendment 2), in the report's order,
# each labelled with how it was made and chosen. `--model-samples none` keeps the earlier state (no sample, the text
# says they are elsewhere).
PHASE_ONE_FIRST = 10
PHASE_ONE_RUN = re.compile(r"gen-v[\d.]+-main1909-A-s0$")
DEFAULT_SAMPLES_RUN = Path("<repo>/runs/gen-v1.4.2-main1909-A-s0")
# the labels in English, as public-build.json records them (the pages take them in their own language)
PHASE_ONE_LABEL = t("site.phase_one.label")
CARD_LABEL = t("site.phase_one.card_label")  # on every sample (release model_output.label)
PHASE_ONE_PAGE = "phase-one"  # model-samples/phase-one/index.html: the ten on one page, under the release's group
# the release's plain caveat (generated into DATA_LICENSES.md at the published repository's root)
CAVEAT_URL = "https://github.com/FavioVazquez/musictheory/blob/main/DATA_LICENSES.md#model-samples-on-the-site"
MODEL_SAMPLES = ("phase-one", "none")


# The phase-one results story (director 2026-11-24: phase one is final and goes public in Experiment). The eval lane's
# three phase-one reports, the data build's manifest and the model runs' training curves; the v2 story stays out.
WT = Path("<repo>/.claude/worktrees")
STORY_REPORTS = {k: WT / "lane-eval-da2024" / "runs" / f"report-v1.4.2-{k}" for k in ("main1909", "calib1890", "control")}
STORY_MANIFEST = WT / "busy-brattain-21ebd2" / "data" / "build" / "v1.4.2" / "manifest.json"
STORY_RUNS = [WT / "bold-archimedes-016952" / "runs" / f"main-v1.4.2-{f}-30m-s{s}"
              for f in ("main1909", "calib1890", "main1909-scores") for s in (0, 1, 2)]
PENDING_MARKERS = ("Generated music; analysis pending", "v2, a second, separately pre-registered experiment")


PUBLIC_PIECE_TIMEOUT = 1800  # s: the slowest story scores take 420-804 s on a busy box (design ST11, gate on 76155a5)


def timed_out(page_: Path) -> list[str]:
    """The pieces of a built page that ran out of engraving time and were kept as text (design ST11: a build that
    happened to be slow, uncached or on a busy box shipped five story scores as text cards, silently). A page stores
    the reason in words (page.plain_error), in its language, so the phrase is taken from there (in every language the
    catalogue holds); a page that cannot be read fails."""
    said = PG.plain_error_all("TimeoutError")
    d = json.loads(page_.read_text(encoding="utf-8").split('id="studio-index">')[1].split("</script>")[0])
    return [p["id"] for p in d.get("pieces", []) if str((p.get("render") or {}).get("error", "")) in said]


def refuse_timeouts(page_: Path, what: str) -> None:
    slow = timed_out(page_)
    if slow:
        raise SystemExit(f"public site: {what}: {len(slow)} pieces ran out of engraving time and would ship as text "
                         f"({', '.join(x.split('-')[-1] for x in slow[:8])}); build again on a quieter box or raise --piece-timeout")


def story_inputs_missing(sd: dict) -> list[str]:
    """What the results story needs from the repository and did not get (cli story reads them from the main checkout,
    or from the tree itself without git): the charter, the pre-registration's prompt categories and calibration
    targets, eval's freeze manifests and the commits that froze them (design ST2, 011cbe7)."""
    pr = sd.get("prereg") or {}
    need = [((sd.get("intent") or {}).get("question"), "docs/INTENT.md's question (the charter)"),
            (pr.get("categories"), "docs/prereg.json's prompt categories"),
            (pr.get("calibration_B"), "docs/prereg.json's calibration_B"),
            (pr.get("hypotheses"), "docs/prereg.json's hypotheses"),
            ((sd.get("frozen") or {}).get("pools"), "eval/frozen's freeze manifests"),
            ((sd.get("frozen") or {}).get("commits"), "the freeze commits (the reports' runs.<run>.committed)")]
    return [what for have, what in need if not have]


def build_story(out: Path, log=print, reports: dict[str, Path] | None = None, manifest: Path | None = STORY_MANIFEST,
                runs: list[Path] | None = None, lang: str = "en", shared_audio: str | None = None) -> dict:
    """story/index.html: the phase-one results story from the final reports, every example sample labelled, no pools
    link (pools are not public), the showcase linked. Refuses a story whose results are not final."""
    from . import cli  # noqa: PLC0415

    reports = reports or STORY_REPORTS
    missing = [f"{k}: {d}" for k, d in reports.items() if not (d / "report.json").exists()]
    if missing:
        raise SystemExit("public site: a phase-one report is missing: " + "; ".join(missing))
    page_ = out / "story" / "index.html"
    args = ["story", *[x for k, d in reports.items() for x in ("--report", f"{k}={d}")],
            "--showcase-link", "../showcase/index.html", "--stages", str(stages.SITE), "--out", str(page_),
            "--piece-timeout", str(PUBLIC_PIECE_TIMEOUT), "--lang", lang] + (["--shared-audio", shared_audio] if shared_audio else [])
    if manifest and manifest.exists():
        args += ["--corpus-manifest", str(manifest)]
    rr = [r for r in (STORY_RUNS if runs is None else runs) if r.exists()]
    if rr:
        args += ["--runs", *map(str, rr)]
    if cli.main(args):
        raise SystemExit("public site: the results story did not build")
    refuse_timeouts(page_, "the results story")
    site = json.loads(page_.read_text(encoding="utf-8").split('id="studio-index">')[1].split("</script>")[0])
    st, pieces = site["site"], site["pieces"]
    lack = story_inputs_missing(st.get("story_data") or {})
    if lack:  # design SM1 (1badd15 gate): sections 01, 02 and 05 empty, the calibration line fell back to the main one
        raise SystemExit("public site: the results story lacks " + "; ".join(lack))
    if st.get("results_status") != "final":
        raise SystemExit(f"public site: the results story is not final: {st.get('results_pending')}")
    info = {"page": "story/index.html", "results_status": "final", "reports": sorted(reports),
            "samples": len(pieces), "ids": [f"story/{p['id']}" for p in pieces], "kind": "generated"}
    log(f"results story: {', '.join(sorted(reports))}; {len(pieces)} example samples")
    return info


def phase_one_list_a(report: Path | None = None, arm: str = "A") -> list[tuple[str, str]]:
    """[(sample_id, path)] of the final report's list (a) for `arm` (prereg Amendment 2: per confirmatory arm, from its
    analysed pieces, copies excluded, coherent population, the first 10 by sample_id), in the report's order. Only the
    ids and paths are read: nothing a detector scored."""
    rp = (report or STORY_REPORTS["main1909"]) / "report.json"
    try:
        rows = ((json.loads(rp.read_text(encoding="utf-8")).get("examples") or {}).get("arms") or {}).get(arm, {}).get("first_by_id")
    except (OSError, ValueError) as e:
        raise SystemExit(f"public site: cannot read the final report's example lists ({rp}): {e}") from e
    if not rows:
        raise SystemExit(f"public site: {rp} has no list (a) (examples.arms.{arm}.first_by_id)")
    return [(str(r["sample_id"]), str(r.get("path") or "")) for r in rows]


def phase_one_records(run: Path, report: Path | None = None, lang: str = "en") -> list[dict]:
    """The pre-registration's list (a) for arm A of main1909 (Amendment 2), read from the final report in its order,
    as showcase records from the phase-one run: titled "Sample k of 10", labelled, and compared (by default) with
    the showcase's latest piece before the line (director 2026-11-25: every page shows list (a) first; the run's first
    ten by sample_id included pieces the analysis excludes). Refuses any other run, and a list that names another."""
    from . import cli  # noqa: PLC0415
    from . import pools as P  # noqa: PLC0415

    name = run.parent.parent.name if run.name == "index.jsonl" else run.parent.name if run.name == "samples" else run.name
    if not PHASE_ONE_RUN.search(name):
        raise SystemExit(f"public site: the samples run must be the phase-one arm A seed 0 run "
                         f"(gen-<version>-main1909-A-s0), not {name}")
    index = cli._index_path(run)
    rows = _records(index)
    P.refuse_unseen(rows, index.parent)
    by_id = {r["sample_id"]: r for r in rows if "sample_id" in r}
    want = phase_one_list_a(report)
    if len(want) != PHASE_ONE_FIRST:
        raise SystemExit(f"public site: the report's list (a) holds {len(want)} samples, not {PHASE_ONE_FIRST}")
    other = [sid for sid, path in want if path and name not in Path(path).parts]
    missing = [sid for sid, _ in want if sid not in by_id]
    if other or missing:
        raise SystemExit(f"public site: the report's list (a) names samples not in {name}: {(other + missing)[:3]}")
    out = []
    card = t("site.phase_one.card_label", lang)
    for k, (sid, _path) in enumerate(want, 1):
        r = dict(by_id[sid], _base=str(index.parent))
        r.update({"title": t("site.phase_one.sample_title", lang, k=k, n=PHASE_ONE_FIRST), "label": card,
                  "subtitle": t("site.phase_one.sample_subtitle", lang, label=card)})
        out.append(r)
    return out


def public_showcase_site(site: dict, keep_ids: set[str] | None = None, samples: list[str] | None = None,
                         pools_href: str | None = None, page_href: str | None = None, lang: str = "en") -> dict:
    """The showcase's site text for the public build. With `samples` (the phase-one ids it holds) the after-1909 panel
    is "What the model made": the ten, labelled, and a link to every pool when pools_href is given. Without, it says the
    model's pieces are not on this site. The journey's stops and hero pieces keep only the records the page holds."""
    def T(k, **kw):
        return t(k, lang, **kw)

    s = json.loads(json.dumps(site))
    st = s.setdefault("story", {})
    if keep_ids is not None:
        st["stops"] = [x for x in st.get("stops") or [] if (x.get("id") if isinstance(x, dict) else x) in keep_ids]
        st["hero_pieces"] = [x for x in st.get("hero_pieces") or [] if x in keep_ids]
        if not st["hero_pieces"]:  # every hero piece withheld: fixed fallbacks (charter ingredients), if open
            st["hero_pieces"] = [x for x in PUBLIC_HERO_FALLBACK if x in keep_ids]
    th = s.setdefault("story", {}).setdefault("threshold", {})
    first = (th.get("body") or [""])[0]
    th.pop("body_generated", None)
    th.pop("generated_note", None)
    th.pop("link", None)
    st.pop("generated", None)
    if samples:
        st["generated"] = list(samples)
        th["panel_label"] = T("site.showcase.panel_label_made")
        th["body_generated"] = [first, T("site.showcase.generated_body", caveat_url=CAVEAT_URL, pools=(
            T("site.showcase.generated_pools", href=pools_href) if pools_href else ""))]
        th["generated_note"] = T("site.showcase.generated_note", label=T("site.phase_one.label"))
        if page_href:
            th["link"] = {"href": page_href, "label": T("site.showcase.all_ten_link")}
        return s
    th["body"] = [first, T("site.showcase.not_public_body")]
    th["ghosts"] = [T("site.showcase.ghost.model_output"), T("site.showcase.ghost.kept_off"),
                    T("site.showcase.ghost.research_only_corpus")]
    th["panel_note"] = T("site.showcase.panel_note_open_only")
    return s


def build_phase_one(recs: list[dict], out: Path, log=print, lang: str = "en", shared_audio: str | None = None) -> Path:
    """model-samples/phase-one/index.html: the ten phase-one samples on one page, in sample_id order, each labelled
    (CARD_LABEL), with the full label and the caveat's link in the lede. Under model-samples/, so the release's
    model-output group and its "research output" check cover it."""
    from . import cli  # noqa: PLC0415

    work = out / ".work-phase-one"
    work.mkdir(parents=True, exist_ok=True)
    (work / "phase-one.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")
    site = {"title": t("site.phase_one.title", lang), "kicker": t("site.phase_one.kicker", lang),
            "heading_html": t("site.phase_one.heading_html", lang), "cutoff_label": t("site.phase_one.cutoff_label", lang),
            "default_sort": "index", "nav_home": t("site.phase_one.nav_home", lang),
            "banner": t("site.phase_one.banner", lang, label=t("site.phase_one.card_label", lang)),
            "banner_label": t("site.phase_one.banner_label", lang),
            "banner_link": {"href": CAVEAT_URL, "label": t("site.phase_one.banner_link", lang)},
            "footer_html": t("site.phase_one.footer_html", lang, href="../../showcase/index.html#made"),
            "lede": t("site.phase_one.lede", lang, label=t("site.phase_one.label", lang))}
    page_ = out / "model-samples" / PHASE_ONE_PAGE / "index.html"
    rc = cli.main(["gallery", str(work / "phase-one.jsonl"), "--site", json.dumps(site), "--out", str(page_), "--piece-timeout", str(PUBLIC_PIECE_TIMEOUT),
                   "--lang", lang] + (["--shared-audio", shared_audio] if shared_audio else []))
    shutil.rmtree(work)
    if rc:
        raise SystemExit(f"public site: the phase-one page exited {rc}")
    refuse_timeouts(page_, "the phase-one page")
    # the page says "research output" (in English; in another language, its banner label)
    if t("site.phase_one.banner_label", lang).lower() not in page_.read_text(encoding="utf-8").lower():
        raise SystemExit("public site: the phase-one page does not say 'research output'")
    log(f"model samples: {PHASE_ONE_PAGE} ({len(recs)} samples)")
    return page_


def showcase_rows() -> list[dict]:
    """The showcase's public-build piece rows (decided from each record's licence text, verbatim)."""
    rows = []
    for r in _records(SHOWCASE / "showcase.jsonl"):
        cls, _why = showcase_class(r)
        lic = showcase_licence(r)
        ok = cls == "open" and not A.RESTRICTED_TEXT.search(lic.split(" | ")[-1] if r.get("music21") else lic)
        rows.append({"id": f"showcase/{r['id']}", "licence_class": cls, "license": lic, "engraving": ok, "audio": ok})
    return rows


HERO = ROOT.parent / "site" / "hero"
OWN = HERO / "own"
HERO_LINE = HERO / "tools" / "line.json"


def own_rows(own: Path = OWN) -> list[dict]:
    """The project's own typesetting of public-domain prints (site/hero/own/<name>.krn beside its <name>.krn.license.json
    sidecar; director 2026-11-28, after release's dry run 3: the home page's line plays own/bwv269 in place of a GPL
    corpus chorale): open, with the licence and the credit the sidecar states, engraving and audio true (the line
    engraves and plays it). A sidecar without an open licence or an attribution stops the build."""
    rows = []
    for side in sorted(own.glob("*.krn.license.json")):
        krn = side.with_name(side.name[: -len(".license.json")])
        meta = json.loads(side.read_text(encoding="utf-8"))
        lic = str(meta.get("license") or "")
        if not krn.exists() or not lic or A.RESTRICTED_TEXT.search(lic) or A.is_gpl(lic) or not meta.get("attribution"):
            raise SystemExit(f"own piece {krn.name}: needs the .krn, an open licence and an attribution in {side.name}")
        rows.append({"id": f"own/{krn.name[: -len('.krn')]}", "licence_class": "open", "license": lic,
                     "engraving": True, "audio": True, "credit": meta["attribution"],
                     "source": krn.relative_to(ROOT.parent).as_posix(),
                     "sha256": hashlib.sha256(krn.read_bytes()).hexdigest(), "where": "the home page's line (site/hero)"})
    return rows


def _atlas_ids(out: Path) -> list[str] | None:
    f = out / "atlas" / "atlas-data.js"
    if not f.exists():
        return None
    s = f.read_text(encoding="utf-8")
    return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["points"]["id"]


def home_line_ids(out: Path, line: Path = HERO_LINE) -> tuple[list[str], list[str]]:
    """([public-build id of every real piece on the home page's line], [problems]) from the hero's line list
    (site/hero/tools/line.json): an atlas point by its index in this build's atlas, an own/ typesetting, a showcase
    piece; model samples are not pieces (public-build.json model_samples)."""
    cfg = json.loads(line.read_text(encoding="utf-8"))
    ids, bad, atlas = [], [], None
    for n, c in enumerate(cfg.get("pieces") or []):
        if c.get("model"):
            continue
        if c.get("own"):
            ids.append("own/" + re.sub(r"\.krn$", "", c["own"]))
        elif c.get("showcase"):
            ids.append(f"showcase/{c['showcase']}")
        elif c.get("atlas") is not None:
            atlas = _atlas_ids(out) if atlas is None else atlas
            if not atlas or not 0 <= int(c["atlas"]) < len(atlas):
                bad.append(f"home line piece {n}: atlas point {c['atlas']} is not in this build's atlas")
                continue
            ids.append(atlas[int(c["atlas"])])
        else:
            bad.append(f"home line piece {n}: names no atlas point, own typesetting, showcase piece or model sample")
    return ids, bad


def home_line_problems(out: Path, line: Path = HERO_LINE) -> list[str]:
    """Every real piece the home page's line uses is open, with engraving and audio, in public-build.json (director
    2026-11-28: release's dry run 3 failed the home page on own/bwv269, which e482571's public-build.json did not list)."""
    if not line.exists():
        return [f"home line: {line} is missing"]
    rows = {p["id"]: p for p in json.loads((out / "public-build.json").read_text(encoding="utf-8"))["pieces"]}
    ids, bad = home_line_ids(out, line)
    for pid in ids:
        r = rows.get(pid)
        if not r or r["licence_class"] != "open" or not r["engraving"] or not r["audio"]:
            bad.append(f"home line: {pid} is not open with engraving and audio in public-build.json"
                       + ("" if r else " (not listed)"))
    return bad


def _line_fits(out: Path, line: Path = HERO_LINE) -> bool:
    """The line's atlas points are indices into the whole corpus: a build whose atlas is smaller (a test fixture) cannot
    hold them, and is not the site the line is built from."""
    atlas = _atlas_ids(out)
    if not line.exists() or atlas is None:
        return False
    idx = [int(c["atlas"]) for c in json.loads(line.read_text(encoding="utf-8")).get("pieces") or []
           if c.get("atlas") is not None and not c.get("own")]
    return not idx or max(idx) < len(atlas)


def build_showcase(out: Path, allowed: set[str], log=print, samples: list[dict] | None = None,
                   pools_href: str | None = None, lang: str = "en", shared_audio: str | None = None) -> None:
    """showcase/index.html from exactly the records `allowed` names (ids "showcase/<id>", read back from
    public-build.json), plus the phase-one `samples` (records from phase_one_records) past the line."""
    from . import cli  # noqa: PLC0415

    recs = localize("c_cards", _records(SHOWCASE / "showcase.jsonl"), lang)
    keep = [dict(r, _base=str(SHOWCASE)) for r in recs if f"showcase/{r['id']}" in allowed]  # paths resolve vs showcase/
    for r in keep:  # a BY-SA encoding's renders are BY-SA: the label and credit travel with the piece to every card
        sa = A.share_alike(r.get("license"), lang)
        if sa:
            r.update({"sa_label": sa["label"], "sa_credit": sa["credit"], "sa_url": sa["url"]})
    last = max(keep, key=lambda r: (r.get("year") or 0, r["id"]))["id"] if keep else None  # the latest before the line
    gen = [dict(r, compare_with=last) if last else dict(r) for r in samples or []]
    page_href = f"../model-samples/{PHASE_ONE_PAGE}/index.html" if gen else None
    work = out / ".work"
    work.mkdir(parents=True, exist_ok=True)
    (work / "showcase-public.jsonl").write_text("".join(json.dumps(r) + "\n" for r in keep + gen), encoding="utf-8")
    site = public_showcase_site(localize("c_showcase", json.loads((SHOWCASE / "site.json").read_text(encoding="utf-8")), lang),
                                {r["id"] for r in keep}, [r["sample_id"] for r in gen], pools_href, page_href, lang)
    # where the experiment stands (site/stages.json), after the samples; the story is this page's sibling
    site["stages"] = stages.page_data(stages.load(lang=lang), {"story": "../story/index.html" if (out / "story" / "index.html").exists() else None},
                                      lang=lang)
    (work / "showcase-site.json").write_text(json.dumps(site), encoding="utf-8")
    rc = cli.main(["gallery", str(work / "showcase-public.jsonl"), "--site", str(work / "showcase-site.json"),
                   "--out", str(out / "showcase" / "index.html"), "--piece-timeout", str(PUBLIC_PIECE_TIMEOUT), "--lang", lang]
                  + (["--shared-audio", shared_audio] if shared_audio else []))
    if rc:
        raise SystemExit(f"public showcase: gallery exited {rc}")
    refuse_timeouts(out / "showcase" / "index.html", "the showcase")
    shutil.rmtree(work)
    log(f"showcase: {len(keep)} of {len(recs)} records published" + (f", plus {len(gen)} phase-one samples" if gen else ""))


def copy_model_pages(srcs: list[Path], out: Path, log=print) -> list[str]:
    """model-samples/<page>/ from the first source tree that has each page; refuses absolute paths and big files."""
    copied, problems = [], []
    for name in MODEL_PAGES:
        src = next((s / name for s in srcs if (s / name / "index.html").exists() or (s / name).is_dir()), None)
        if src is None:
            continue
        for f in src.rglob("*"):
            if not f.is_file():
                continue
            if f.stat().st_size > MAX_FILE:
                problems.append(f"{f}: {f.stat().st_size / 1e6:.1f} MB (over 10 MB; rebuild the page)")
            elif f.suffix in (".html", ".js", ".json", ".css") and ABS_PATH.search(f.read_text(errors="ignore")):
                problems.append(f"{f}: holds an absolute path (rebuild the page)")
        if problems:
            continue
        shutil.copytree(src, out / "model-samples" / name, dirs_exist_ok=True)
        copied.append(name)
    if problems:
        raise SystemExit("model samples not copied:\n  " + "\n  ".join(problems[:20]))
    log(f"model samples: {', '.join(copied) or 'none found'}")
    return copied


def check_tree(out: Path) -> list[str]:
    """What the export would refuse: files over 10 MB, absolute paths in text files."""
    bad = []
    for f in out.rglob("*"):
        if not f.is_file() or ".cache" in f.parts:
            continue
        if "vendor" in f.relative_to(out).parts[:-1]:  # third-party files, shipped byte for byte (e.g. Verovio's
            if f.stat().st_size > MAX_FILE:            # build path inside its published binary is not ours)
                bad.append(f"{f.relative_to(out)}: {f.stat().st_size / 1e6:.1f} MB")
            continue
        if f.stat().st_size > MAX_FILE:
            bad.append(f"{f.relative_to(out)}: {f.stat().st_size / 1e6:.1f} MB")
        elif f.suffix in (".html", ".js", ".json", ".css", ".txt", ".md") and ABS_PATH.search(f.read_text(errors="ignore")):
            bad.append(f"{f.relative_to(out)}: absolute path")
    return bad


PAGE_DATA_MAX = 5 * 1024 * 1024  # bytes: the page-weight budget (director 2026-11-27)
PAGE_DATA = {".html", ".js", ".json", ".svg", ".css", ".woff", ".woff2", ".ttf", ".otf"}
RECORDINGS = {".ogg", ".mp3", ".wav", ".flac", ".m4a"}


def weight_problems(out: Path) -> tuple[list[str], list[str]]:
    """The page-weight budget over a built tree (director's ruling 2026-11-27): page data (the suffixes in PAGE_DATA)
    over PAGE_DATA_MAX fails; a recording is exempt from it (fetched on play, with byte ranges, never re-encoded without
    an ear check) but fails over the export's MAX_FILE; vendor files are exempt, as the export has them. Returns
    (problems, notes): the notes name the recordings over PAGE_DATA_MAX and the vendor files over it."""
    bad, notes = [], []
    for f in sorted(out.rglob("*")):
        if not f.is_file() or ".cache" in f.parts:
            continue
        rel, n, suf = f.relative_to(out), f.stat().st_size, f.suffix.lower()
        if "vendor" in rel.parts[:-1]:
            if n > PAGE_DATA_MAX:
                notes.append(f"{rel}: {n / 1e6:.1f} MB (vendor, exempt)")
        elif suf in RECORDINGS:
            if n > MAX_FILE:
                bad.append(f"{rel}: {n / 1e6:.1f} MB (a recording over the export's {MAX_FILE / 1e6:.0f} MB)")
            elif n > PAGE_DATA_MAX:
                notes.append(f"{rel}: {n / 1e6:.1f} MB (a recording, exempt from the 5 MB page-data cap)")
        elif suf in PAGE_DATA and n > PAGE_DATA_MAX:
            bad.append(f"{rel}: {n / 1e6:.1f} MB (page data over {PAGE_DATA_MAX / 1048576:.0f} MB)")
    return bad, notes


def _page_index(page_html: Path) -> dict:
    t = page_html.read_text(encoding="utf-8")
    return json.loads(t.split('id="studio-index">')[1].split("</script>")[0])


def _page_ids(page_html: Path) -> set[str]:
    """Piece ids a studio page actually holds (its embedded index)."""
    t = page_html.read_text(encoding="utf-8")
    idx = json.loads(t.split('id="studio-index">')[1].split("</script>")[0])
    return {str(p["id"]) for p in idx.get("pieces") or []}


def gpl_problems(out: Path) -> list[str]:
    """Director 2026-11-27: nothing derived from a GPL-licensed encoding ships (notation, audio, MIDI, ABC/kern text,
    excerpt, engraved image). Every piece whose licence text is GPL must be closed in public-build.json (not open, no
    engraving, no audio), have no score, text, note list or incipit in the atlas, and no page of the tree may carry it
    as a piece or a prompt (the atlas's own index and data keep its facts and its point)."""
    pb = json.loads((out / "public-build.json").read_text(encoding="utf-8"))
    gpl = {p["id"] for p in pb["pieces"] if A.is_gpl(p.get("license") or p.get("licence"))}
    bad = [f"{p['id']}: GPL source but licence_class {p['licence_class']}, engraving {p['engraving']}, audio {p['audio']}"
           for p in pb["pieces"] if p["id"] in gpl and (p["licence_class"] == "open" or p["engraving"] or p["audio"])]
    adata = out / "atlas" / "atlas-data.js"
    if adata.exists() and gpl:
        s = adata.read_text(encoding="utf-8")
        ids = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["points"]["id"]
        gi = {i for i, x in enumerate(ids) if x in gpl}
        for kind, got in A.published(out / "atlas").items():
            hit = sorted(got & gi)
            if hit:
                bad.append(f"atlas {kind}: {len(hit)} GPL-sourced piece(s) published, e.g. {ids[hit[0]]}")
    for f in sorted(out.rglob("index.html")):
        if f.parent.name == "atlas":
            continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        hit = [g for g in gpl if json.dumps(g)[1:-1] in t]
        if hit:
            bad.append(f"{f.relative_to(out)}: carries {len(hit)} GPL-sourced piece(s), e.g. {hit[0]}")
    return bad


def source_error_problems(out: Path) -> list[str]:
    """Director 2026-11-27: a piece whose source encoding has a part at the wrong pitch (atlas.SOURCE_ERRORS) ships no
    notation or audio: closed in public-build.json (class source_error, no engraving, no audio), no score, text, note
    list or incipit in the atlas, carried by no page outside the atlas."""
    pb = json.loads((out / "public-build.json").read_text(encoding="utf-8"))
    se = set(A.SOURCE_ERRORS)
    bad = [f"{p['id']}: source pitch error but licence_class {p['licence_class']}, engraving {p['engraving']}, audio {p['audio']}"
           for p in pb["pieces"] if p["id"] in se and (p["licence_class"] != "source_error" or p["engraving"] or p["audio"])]
    adata = out / "atlas" / "atlas-data.js"
    if adata.exists():
        s = adata.read_text(encoding="utf-8")
        ids = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["points"]["id"]
        si = {i for i, x in enumerate(ids) if x in se}
        for kind, got in A.published(out / "atlas").items():
            hit = sorted(got & si)
            if hit:
                bad.append(f"atlas {kind}: {len(hit)} piece(s) with a source pitch error published, e.g. {ids[hit[0]]}")
    for f in sorted(out.rglob("index.html")):
        if f.parent.name == "atlas":
            continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        hit = [g for g in se if json.dumps(g)[1:-1] in t]
        if hit:
            bad.append(f"{f.relative_to(out)}: carries {len(hit)} piece(s) with a source pitch error, e.g. {hit[0]}")
    return bad


def verify(out: Path) -> list[str]:
    """Compare what the tree ships with public-build.json (the data the export checks): every published score, text
    or showcase piece must be one the file allows, and every allowed piece must be published."""
    pb = json.loads((out / "public-build.json").read_text(encoding="utf-8"))
    rows = {p["id"]: p for p in pb["pieces"]}
    bad = gpl_problems(out) + source_error_problems(out)
    for p in pb["pieces"]:
        if (p["engraving"] or p["audio"]) and (p["licence_class"] != "open" or A.RESTRICTED_TEXT.search(p.get("license") or "")):
            bad.append(f"{p['id']}: {p['licence_class']} but engraving/audio true")
    adata = out / "atlas" / "atlas-data.js"
    if adata.exists():
        s = adata.read_text(encoding="utf-8")
        ids = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["points"]["id"]
        pub = A.published(out / "atlas")
        want = {i for i, x in enumerate(ids) if rows.get(x, {}).get("engraving")}
        for i in pub["mei"] - want:
            bad.append(f"atlas {ids[i]}: score published, public-build.json says engraving false")
        for i in want - pub["mei"]:
            bad.append(f"atlas {ids[i]}: public-build.json says engraving true, no score published")
        for i in pub["abc"]:
            r = rows.get(ids[i], {})
            if r.get("licence_class") != "open" or A.RESTRICTED_TEXT.search(r.get("license") or ""):
                bad.append(f"atlas {ids[i]}: text published for a {r.get('licence_class')} piece")
        for kind in ("notes", "incipit"):  # note lists are the music itself: only where the score is published
            bad += [f"atlas {ids[i]}: {kind} published without a published score" for i in sorted(pub.get(kind, set()) - pub["mei"])[:20]]
        # a published BY-SA render carries its label and credit in the page's data, and the page draws them
        if (out / "atlas" / "atlas-index.js").exists():
            core = A.read_index(out / "atlas")
            for i in sorted(pub["mei"]):
                if A.share_alike(rows.get(ids[i], {}).get("license")):
                    j = (core.get("sa") or [])[i] if i < len(core.get("sa") or []) else -1
                    lab = core["sa_labels"][j] if j is not None and j >= 0 else None
                    if not lab or not lab.get("credit"):
                        bad.append(f"atlas {ids[i]}: a CC BY-SA render without its label and credit")
            if "sa_labels" not in (out / "atlas" / "index.html").read_text(encoding="utf-8"):
                bad.append("atlas: the page does not draw the share-alike labels")
        # the page's "can be heard" marks (atlas-index.js) are the published scores, no more and no less
        if (out / "atlas" / "atlas-index.js").exists():
            play = {i for i, v in enumerate(A.read_index(out / "atlas")["play"]) if v}
            bad += [f"atlas {ids[i]}: marked playable, no score published" for i in sorted(play - pub["mei"])[:20]]
            bad += [f"atlas {ids[i]}: score published, not marked playable" for i in sorted(pub["mei"] - play)[:20]]
        else:
            bad.append("atlas: no atlas-index.js (the page loads it)")
    bad += verify_loudness(out)
    # showtime pieces (sm-xray / sm-livefig frame pages, if any): every showtime file byte-identical to the vendored
    # open-source copy, showtime's LICENSE beside it, and no private name in a frame page or job file (director 2026-11-24)
    if any(out.rglob("showtime-files.json")) or any(out.rglob("xray-spec.json")) or any(out.rglob("livefig-spec.json")):
        from . import xray as _XR  # noqa: PLC0415
        bad += _XR.verify_tree(out)
    # samples ship as real files in a public tree (director 2026-11-24): a base64 sample script there is a failure
    for js in out.rglob("samples/*/*.js"):
        bad.append(f"{js.relative_to(out)}: a base64 sample script in a public build (samples must be .mp3 files)")
    stp = out / "story" / "index.html"
    if stp.exists() or pb.get("results_story"):
        bad += verify_story(out, pb.get("results_story") or {})
    ex = out / "experiment" / "index.html"
    gen_ids = {x.removeprefix("showcase/") for x in (pb.get("model_samples") or {}).get("ids") or []}
    if ex.exists():  # the landing shows exactly the published samples, each labelled
        t = ex.read_text(encoding="utf-8")
        exd = json.loads(t.split('id="ex-data">')[1].split("</script>")[0])
        if {x["id"] for x in exd.get("samples") or []} != gen_ids:
            bad.append("experiment: its samples differ from public-build.json model_samples")
        if "research output" not in t.lower():
            bad.append("experiment: the samples are not labelled research output")
        for r in exd.get("real") or []:
            if A.share_alike(r.get("license")) and not (r.get("sa_label") and r.get("sa_credit")):
                bad.append(f"experiment: {r['id']} is a CC BY-SA render without its label and credit")
    elif gen_ids and (out / "showcase" / "index.html").exists():
        bad.append("experiment: model samples are published but the landing is missing")
    sc = out / "showcase" / "index.html"
    if sc.exists():
        for p in _page_index(sc).get("pieces") or []:
            m = p.get("meta") or {}
            if A.share_alike(m.get("license")) and not (m.get("sa_label") and m.get("sa_credit")):
                bad.append(f"showcase/{p['id']}: a CC BY-SA render without its label and credit")
        if "m.sa_label" not in sc.read_text(encoding="utf-8"):  # the page's own code (app.js, inlined) draws them
            bad.append("showcase: the page does not draw the share-alike labels")
        have = {f"showcase/{x}" for x in _page_ids(sc)}
        gen = set((pb.get("model_samples") or {}).get("ids") or [])
        want = {k for k, r in rows.items() if k.startswith("showcase/") and r["engraving"]} | gen
        bad += [f"{x}: on the showcase page, public-build.json says engraving false" for x in sorted(have - want)]
        bad += [f"{x}: public-build.json says engraving true, not on the showcase page" for x in sorted(want - have)]
    bad += verify_stages(out)
    if (out / "index.html").exists():  # every home card that is a link opens a built page, and its #anchor when it has one
        bad += H.card_links(out)
        if _line_fits(out):  # the home page's line: every real piece on it open with engraving and audio
            bad += home_line_problems(out)
    return bad


def verify_stages(out: Path) -> list[str]:
    """Where the experiment stands (site/stages.json) is on the Experiment landing, the showcase and the story, the
    same text on each, and no page of the tree carries the release's held-results strings. The block must be current
    with the writeup lane's STATUS.md on main (stages.check), so a tree where main's STATUS.md cannot be read fails."""
    bad = [] if stages.status_sha256() else [f"cannot read {stages.STATUS_PATH} on {stages.STATUS_REF}: the block cannot be checked against it"]
    want = stages.load()
    names = [s["name"] for s in want["stages"]]
    for rel in ("experiment/index.html", "showcase/index.html", "story/index.html"):
        f = out / rel
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        if "stg-list" not in t or not all(json.dumps(n, ensure_ascii=False)[1:-1] in t for n in names):
            bad.append(f"{rel}: does not show where the experiment stands (site/stages.json)")
        bad += [f"{rel}: carries the held-results string {m!r}" for m in stages.HELD if m.lower() in t.lower()]
    return bad


LOUDNESS_TOL_LU, TRUE_PEAK_FAIL = 1.0, -0.5  # owner via director 2026-11-24; the peak allows the codec's overshoot
PEAK_CAP_SLACK_DB = 1.5  # a peak-limited file (plain gain capped by its true peak) measures within this of the cap


def verify_loudness(out: Path, jobs: int = 4) -> list[str]:
    """Every published track (the pages' audio/ files) measured by EBU R128: integrated loudness within
    LOUDNESS_TOL_LU of synth.TARGET_LUFS, true peak at most TRUE_PEAK_FAIL dBTP, and its gain recorded in the page's
    data. Per-key instrument samples (atlas/samples, modules) are notes, not tracks, and are not measured."""
    from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415

    from . import synth  # noqa: PLC0415

    files = sorted(f for f in out.rglob("audio/*") if f.suffix in (".ogg", ".mp3") and "samples" not in f.parts)
    recorded: dict[str, dict] = {}
    for html in out.rglob("index.html"):
        t = html.read_text(encoding="utf-8")
        if 'id="studio-index">' not in t:
            continue
        idx = json.loads(t.split('id="studio-index">')[1].split("</script>")[0])
        for n, p in enumerate(idx.get("pieces") or []):
            for k, a in enumerate(p.get("audio") or []):
                if a.get("src"):
                    recorded[str((html.parent / a["src"]).resolve())] = a.get("loudness") or {}
    bad = []
    def one(f):
        return f, synth.measure_loudness(f)
    with ThreadPoolExecutor(max(1, jobs)) as ex:
        for f, m in ex.map(one, files):
            rel = f.relative_to(out)
            rec = recorded.get(str(f.resolve()))
            # a sparse, peaky render cannot reach the target by plain gain under the true-peak cap (no limiting, by
            # rule): it is as loud as the cap allows, recorded as peak_limited, and its measured peak sits at the cap
            capped = bool(rec and rec.get("peak_limited")) and m["lufs"] < synth.TARGET_LUFS and m["true_peak"] >= synth.MAX_TRUE_PEAK - PEAK_CAP_SLACK_DB
            if abs(m["lufs"] - synth.TARGET_LUFS) > LOUDNESS_TOL_LU and not capped:
                bad.append(f"{rel}: {m['lufs']:.1f} LUFS, not {synth.TARGET_LUFS:.0f} ± {LOUDNESS_TOL_LU:.0f}")
            if m["true_peak"] > TRUE_PEAK_FAIL:
                bad.append(f"{rel}: true peak {m['true_peak']:.1f} dBTP")
            if rec is not None and "gain_db" not in rec:
                bad.append(f"{rel}: its gain is not recorded in the page's data")
    return bad


def verify_story(out: Path, info: dict) -> list[str]:
    """The public story: listed in public-build.json, final in its own data, no pending marker, every piece a labelled
    generated sample (no corpus piece is engraved there)."""
    p = out / "story" / "index.html"
    if not p.exists() or not info:
        return ["story: page and public-build.json results_story disagree"]
    t = p.read_text(encoding="utf-8")
    idx = json.loads(t.split('id="studio-index">')[1].split("</script>")[0])
    bad = [f"story: carries the pending marker {m!r}" for m in PENDING_MARKERS if m in t]
    if idx["site"].get("results_status") != "final":
        bad.append("story: results_status is not final")
    have = {f"story/{x['id']}" for x in idx["pieces"]}
    if have != set(info.get("ids") or []):
        bad.append(f"story: {len(have ^ set(info.get('ids') or []))} piece ids differ from public-build.json")
    for x in idx["pieces"]:
        m = x.get("meta") or {}
        if m.get("kind") != "generated":
            bad.append(f"story/{x['id']}: not a generated sample ({m.get('kind')})")
        elif "research output" not in str(m.get("label", "")).lower():
            bad.append(f"story/{x['id']}: not labelled research output")
    return bad


def public_thumbs(out: Path, site: dict, log=print, pb_path: Path | None = None) -> dict:
    """Home-page thumbnails shot from the PUBLIC tree itself (a thumbnail of a private page could show a restricted
    piece), plus home/thumbs/shots.json (file -> public-build piece ids it shows), the release export's screenshot rule.
    Needs node and tools/thumbs.mjs; without them the home page keeps its lettered placeholders."""
    import functools  # noqa: PLC0415
    import http.server  # noqa: PLC0415
    import threading  # noqa: PLC0415

    tools = ROOT / "tools" / "thumbs.mjs"
    thumbs = out / "home" / "thumbs"
    thumbs.mkdir(parents=True, exist_ok=True)
    for old in thumbs.glob("*"):
        old.unlink()  # only this writer's files
    if not tools.exists() or not shutil.which("node"):
        log("thumbnails: node or tools/thumbs.mjs missing; placeholders kept")
        return {}
    pb = json.loads((pb_path or out / "public-build.json").read_text(encoding="utf-8"))
    showcase_ids = sorted(p["id"] for p in pb["pieces"] if p["id"].startswith("showcase/") and p["engraving"])
    jobs, shown = [], {}
    for door in site["doors"]:
        for p in door["pages"]:
            if p.get("withheld") or not p.get("thumb") or not (out / H.href_file(p["href"])).is_file():
                continue
            jobs.append((p["thumb"], p["href"] + ("#map" if p["thumb"] == "atlas" else "")))
            # what each thumbnail can show: the atlas map shows dots only; the showcase only open pieces
            shown[f"{p['thumb']}.jpg"] = [] if p["thumb"] == "atlas" else showcase_ids if p["thumb"] == "showcase" else []
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()
    try:
        base = f"http://127.0.0.1:{httpd.server_address[1]}/"
        subprocess.run(["node", str(tools), str(thumbs), *[f"{k}={base}{u}" for k, u in jobs]], check=True,
                       capture_output=True, timeout=600)
    finally:
        httpd.shutdown()
    shots = {k: v for k, v in shown.items() if (thumbs / k).exists()}
    # the release contract: a flat map, file -> the public-build.json piece ids it shows ([] for none)
    (thumbs / "shots.json").write_text(json.dumps(shots, indent=1), encoding="utf-8")
    log(f"thumbnails: {', '.join(shots) or 'none'}")
    return shots


# ---------------------------------------------------------------- the pages in another language (owner, 2026-11-28)
# Every published page in English (the tree's root, as before) and in Spanish under es/, path for path, with an EN · ES
# picker (design's spec 53516e2). A language's tree holds its own pages and the data that carries words (piece
# payloads, the atlas's index, detail and data files); the recordings and the atlas's score files are the English
# tree's, referred to by path (checked byte for byte where a page would otherwise copy them), so the site does not
# carry them twice. public-build.json stays one file at the root: a language adds words, never a piece.
PAGES = ["index.html", "story/index.html", "showcase/index.html", f"model-samples/{PHASE_ONE_PAGE}/index.html",
         "experiment/index.html", "atlas/index.html"]
OG_LOCALE = {"en": "en_US", "es": "es_ES"}


def build_lang(out: Path, lang: str, *, data: dict, private_atlas: Path, rows: dict, gen: list[dict], story: bool,
               showcase: bool, thumbs: bool, with_model_samples: bool, log=print, samples_run: Path | None = None) -> Path:
    """out/<lang>/: the English tree's pages written again in lang, after the English ones exist."""
    from . import experiment as X  # noqa: PLC0415

    if gen and samples_run is not None:  # the samples' titles and labels in lang ("Sample k of 10", the card label)
        gen = phase_one_records(samples_run, lang=lang)

    o = out / lang
    shutil.rmtree(o, ignore_errors=True)
    o.mkdir(parents=True)
    samples = json.loads((out / "atlas" / "meta.json").read_text(encoding="utf-8")).get("samples")
    A.write_page(o / "atlas", data, samples, A.mei_errors(private_atlas), lang, shared=out / "atlas")
    if gen:
        build_phase_one(gen, o, log=log, lang=lang, shared_audio=f"../../../model-samples/{PHASE_ONE_PAGE}/")
    if story:
        build_story(o, log=log, lang=lang, shared_audio="../../story/")
    if showcase:
        build_showcase(o, {k for k, r in rows.items() if k.startswith("showcase/") and r["engraving"]}, log=log,
                       samples=gen, pools_href=None, lang=lang, shared_audio="../../showcase/")
        X.write(o, log=log, lang=lang)
    site = H.public_site(localize("c_home", json.loads(H.SITE.read_text(encoding="utf-8")), lang), with_model_samples, lang)
    if thumbs:  # shot from this language's pages
        public_thumbs(o, site, log=log, pb_path=out / "public-build.json")
    H.write(o / "index.html", [o], o / "home" / "thumbs", public=True, with_model_samples=with_model_samples, lang=lang)
    log(f"{lang}: {', '.join(p for p in PAGES if (o / p).exists())}")
    return o


def _rel(frm: str, to: str) -> str:
    """The relative href from the page at site path frm to the page at site path to."""
    return os.path.relpath(to, os.path.dirname(frm) or ".").replace(os.sep, "/")


def link_languages(out: Path, langs: tuple[str, ...] = ("es",)) -> None:
    """Each page and its twins name each other in <head> (hreflang alternates, x-default the English page) and carry
    og:locale; the picker reads its link from them, so a page without its twin has no picker target."""
    every = ("en", *langs)
    for p in PAGES:
        at = {"en": p, **{lg: f"{lg}/{p}" for lg in langs}}
        for lg in every:
            f = out / at[lg]
            if not f.exists() or not all((out / at[x]).exists() for x in every):
                continue
            html = f.read_text(encoding="utf-8")
            html = re.sub(r'\n?<link rel="alternate" hreflang="[^"]*" href="[^"]*">|\n?<meta property="og:locale[^>]*>', "", html)
            tags = [f'<link rel="alternate" hreflang="{x}" href="{_rel(at[lg], at[x])}">' for x in every]
            tags.append(f'<link rel="alternate" hreflang="x-default" href="{_rel(at[lg], at["en"])}">')
            tags.append(f'<meta property="og:locale" content="{OG_LOCALE.get(lg, lg)}">')
            tags += [f'<meta property="og:locale:alternate" content="{OG_LOCALE.get(x, x)}">' for x in every if x != lg]
            if "</head>" not in html:
                raise SystemExit(f"languages: {at[lg]} has no </head>")
            f.write_text(html.replace("</head>", "\n".join(tags) + "\n</head>", 1), encoding="utf-8")


def verify_lang(out: Path, lang: str) -> list[str]:
    """A language's tree adds words, never a piece: every page the English tree has, it has; each shows the same
    pieces as its English twin; no score file of its own (the atlas shares the English ones); each page in its
    language (html lang), naming its twin."""
    from .i18n import html_lang  # noqa: PLC0415

    o, bad = out / lang, []
    if not o.is_dir():
        return [f"{lang}: no tree"]
    for p in PAGES:
        en, xx = out / p, o / p
        if en.exists() and not xx.exists():
            bad.append(f"{lang}/{p}: missing (the English page exists)")
            continue
        if not xx.exists():
            continue
        h = xx.read_text(encoding="utf-8")
        if f'<html lang="{html_lang(lang)}"' not in h:
            bad.append(f"{lang}/{p}: not <html lang=\"{html_lang(lang)}\">")
        if f'hreflang="en" href="' not in h:
            bad.append(f"{lang}/{p}: does not name its English twin")
        if 'id="studio-index"' in h and _page_ids(xx) != _page_ids(en):
            bad.append(f"{lang}/{p}: its pieces differ from the English page's")
    for kind in ("mei", "notes", "abc", "incipit"):
        if (o / "atlas" / kind).exists():
            bad.append(f"{lang}/atlas/{kind}: a copy of the English score files")
    if (o / "public-build.json").exists():
        bad.append(f"{lang}/public-build.json: one public-build.json for the site, at its root")
    return bad


def build(out: Path, private_atlas: Path, with_model_samples: bool = False, model_from: list[Path] | None = None,
          thumbs_from: Path | None = None, log=print, train: Path = A.DEFAULT_TRAIN, eval_src: Path = A.DEFAULT_EVAL_SRC,
          showcase: bool = True, thumbs: bool = True, model_samples: str = "phase-one",
          samples_run: Path = DEFAULT_SAMPLES_RUN, story: bool = True, langs: tuple[str, ...] = ("es",)) -> dict:
    """1. decide every piece's class and flags; 2. write public-build.json; 3. read it back and publish exactly what
    it allows (atlas scores and text, showcase pieces); 4. the same pages in each of `langs` under <lang>/ (es/);
    5. verify the tree against it."""
    if model_samples not in MODEL_SAMPLES:
        raise SystemExit(f"public site: model_samples must be one of {MODEL_SAMPLES}")
    check_inputs(required_inputs(private_atlas, train, eval_src, samples_run, showcase=showcase, thumbs=thumbs,
                                 story=story, model_samples=model_samples))
    out.mkdir(parents=True, exist_ok=True)
    gen = phase_one_records(samples_run) if showcase and model_samples == "phase-one" else []
    if not (private_atlas / ".cache" / "mei").is_dir():
        raise SystemExit(f"public site: no engraving cache at {private_atlas}/.cache/mei (run `studio atlas` first)")
    works = train.parent / "works.parquet"
    data = A.build_data(train, works if works.exists() else None, eval_src, out / "atlas", 1, log=log, public=True,
                        cache=private_atlas / ".cache")
    engr = A.cache_engraved(private_atlas)
    pieces = []
    for i, ident in enumerate(data["points"]["id"]):
        cls, text = data["raw_classes"][i], data["raw_licenses"][i]
        if A.is_gpl(text):  # director 2026-11-27: a GPL encoding's point stays, closed (no score, text, sound or excerpt)
            cls = "gpl"
        elif A.is_source_error(ident):  # director 2026-11-27: a part at the wrong pitch in the source encoding, closed alike
            cls = "source_error"
        elif cls == "open" and A.RESTRICTED_TEXT.search(text):
            cls = "permission" if re.search("permission", text, re.I) else "research_only"
        has = cls == "open" and i in engr
        pieces.append({"id": ident, "licence_class": cls, "license": text, "engraving": has, "audio": has})
    if showcase:
        pieces += showcase_rows()
    pieces += own_rows()  # director 2026-11-28: the home page's line plays our own typesetting of a public-domain print
    pb = {"public": True, "built": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "git": _git_sha(),
          "git_clean": _git_clean(),  # the code that built this whole tree: the commit "git", with nothing uncommitted
          "studio_version": "studio site --public", "with_model_samples": with_model_samples,
          # model output on the showcase (the Experiment landing), outside "pieces": it has no source licence class
          "model_samples": {"state": model_samples if gen else "none",
                            "decision": "owner, 2026-11-24 (relayed by the director): phase-one samples go public",
                            "label": PHASE_ONE_LABEL, "card_label": CARD_LABEL,
                            "run": samples_run.name if gen else None,
                            "ids": [f"showcase/{r['sample_id']}" for r in gen], "kind": "generated"},
          "licence_rule": ("atlas: the data build's per-piece license_class (data/sources.yaml and the file's own "
                           "notes); showcase: the record's licence statement and, for a music21-corpus encoding, the "
                           "rights statement inside the file (none stated -> permission). Text that reads restricted "
                           "(permission, all rights reserved, NC, ND, research-only) makes a piece restricted. A GPL-licensed encoding "
                           "is class gpl: its point stays (features, place, title, composer, date, source link), with no "
                           "score, text, sound or excerpt (director 2026-11-27). A piece whose source encoding has a part at the wrong pitch "
                           "(studio/src/studio/source_pitch_errors.json) is class source_error, closed alike. Only open pieces carry an engraving or "
                           "audio; the tree is generated from this file. own/: the project's own typesetting of a public-domain print "
                           "(site/hero/own/, its sidecar's licence and credit, CC BY 4.0), open; the home page's line plays it."),
          "pieces": pieces}
    (out / "public-build.json").write_text(json.dumps(pb), encoding="utf-8")
    # 3. everything below reads the file back, so the tree cannot disagree with it
    rows = {p["id"]: p for p in json.loads((out / "public-build.json").read_text(encoding="utf-8"))["pieces"]}
    ids = data["points"]["id"]
    allow_score = {i for i, x in enumerate(ids) if rows[x]["engraving"]}
    allow_text = {i for i, x in enumerate(ids)
                  if rows[x]["licence_class"] == "open" and not A.RESTRICTED_TEXT.search(rows[x]["license"])}
    A.publish(out / "atlas", private_atlas, data, allow_score, allow_text)
    shutil.rmtree(out / "atlas" / ".cache", ignore_errors=True)  # never published
    pools_href = None
    shutil.rmtree(out / "model-samples", ignore_errors=True)  # an earlier build's model pages must not linger
    if with_model_samples:  # the other model-output pages, under model-samples/ (the release's group)
        copied = copy_model_pages(model_from or [], out, log=log)
        if "pools" in copied and (out / "model-samples" / "pools" / "v1-4-2-main1909" / "index.html").exists():
            pools_href = "../model-samples/pools/v1-4-2-main1909/index.html#/arm/A"
    if gen:
        build_phase_one(gen, out, log=log)
    shutil.rmtree(out / "story", ignore_errors=True)  # only this build's story
    if story:
        pbj = json.loads((out / "public-build.json").read_text(encoding="utf-8"))
        pbj["results_story"] = build_story(out, log=log)
        (out / "public-build.json").write_text(json.dumps(pbj), encoding="utf-8")
    if showcase:
        build_showcase(out, {k for k, r in rows.items() if k.startswith("showcase/") and r["engraving"]}, log=log,
                       samples=gen, pools_href=pools_href)
    if showcase:  # the Experiment landing (design spec 3.1, section 6), from this tree's atlas and showcase
        from . import experiment as X  # noqa: PLC0415
        X.write(out, log=log)
    thumbs_out = out / "home" / "thumbs"
    site = H.public_site(json.loads(H.SITE.read_text(encoding="utf-8")), with_model_samples)
    if thumbs:  # shot from this public tree (never copied from a private build)
        public_thumbs(out, site, log=log)
    H.write(out / "index.html", [out], thumbs_out, public=True, with_model_samples=with_model_samples)
    # every page in Spanish too (owner 2026-11-28): es/ mirrors the tree, sharing its recordings and score files
    for lang in langs:
        build_lang(out, lang, data=data, private_atlas=private_atlas, rows=rows, gen=gen, story=story, showcase=showcase,
                   thumbs=thumbs, with_model_samples=with_model_samples, log=log, samples_run=samples_run)
    link_languages(out, langs)
    # 4. verify
    mismatch = verify(out) + [m for lang in langs for m in verify_lang(out, lang)]
    if mismatch:
        raise SystemExit("public build disagrees with public-build.json:\n  " + "\n  ".join(mismatch[:20]))
    by = {}
    for p in pieces:
        by[p["licence_class"]] = by.get(p["licence_class"], 0) + 1
    return {"pieces": len(pieces), "by_class": by, "engraved": sum(p["engraving"] for p in pieces),
            "problems": check_tree(out)}
