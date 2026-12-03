"""studio CLI.

  studio render  <score> [--meta JSON|file] [--out page.html]    one piece -> one offline HTML page
  studio gallery <records.jsonl> [--site JSON|file] [--out ...]   many pieces -> gallery page (+ piece and compare views)
  studio compare <left> <right> [--meta-left ..] [--meta-right ..] two pieces side by side
  studio samples <run>                                             a run's samples, unfiltered
  studio pools   <experiment> --runs <model runs dir>             pre-registered pools: a tab per arm, first 10 per seed

Scores: ABC (incl. the project's interleaved ABC), **kern, MusicXML/.mxl, MEI, MIDI.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

from . import i18n, page
from .i18n import t
from .load import load_path, load_text
from . import pools as P
from .synth import ROOT, find_soundfont

OUT = ROOT / "out"


def _json_arg(v: str | None) -> dict:
    if not v:
        return {}
    p = Path(v)
    if p.suffix == ".json" and p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    if v.lstrip().startswith("{"):
        return json.loads(v)
    raise SystemExit(f"--meta/--site: {v!r} is neither a .json file nor a JSON object")


# the banners in English (the page takes them in its own language: _site)
PREVIEW_BANNER = t("page.banner.preview")
PENDING_BANNER = t("page.banner.pending")


VERDICT_BANNER = t("page.banner.verdict")


def _lang(a) -> str:
    return getattr(a, "lang", None) or "en"


def _pending(a, default: bool = False) -> bool:
    """The pending banner stays until eval's report exists (--eval-report names the file to look for) or the page
    links to the verdict (--verdict-link)."""
    if getattr(a, "verdict_link", None):
        return False
    rep = getattr(a, "eval_report", None)
    if rep and Path(rep).exists():
        return False
    return bool(getattr(a, "pending", False) or default)


def _site(a, pending: bool = False, **defaults) -> dict:
    """--site JSON plus --title/--subtitle/--banner/--preview, over the command's defaults. Keys: title (also the
    page heading unless heading_html is given), subtitle (alias of lede), lede, kicker, heading_html,
    footer_html, banner."""
    lang = _lang(a)
    user = _json_arg(getattr(a, "site", None))
    if "subtitle" in user:
        user.setdefault("lede", user.pop("subtitle"))
    if getattr(a, "title", None):
        user["title"] = a.title
        user.pop("heading_html", None)
    if getattr(a, "subtitle", None):
        user["lede"] = a.subtitle
    if getattr(a, "preview", False):
        user.setdefault("banner", t("page.banner.preview", lang))
    if _pending(a, pending) and "banner" not in user:
        user["banner"], user["banner_label"] = t("page.banner.pending", lang), t("page.banner.pending_label", lang)
    if getattr(a, "verdict_link", None) and "banner" not in user:
        user["banner"], user["banner_label"] = t("page.banner.verdict", lang), t("page.banner.verdict_label", lang)
        user["banner_link"] = {"href": a.verdict_link, "label": t("page.banner.verdict_link", lang)}
    if getattr(a, "banner", None):
        user["banner"] = a.banner
    if "title" in user and "heading_html" not in user:
        user["heading_html"] = page._esc(user["title"])
    for k, v in defaults.items():
        user.setdefault(k, v)
    return user


def _default_out(kind: str, name: str, single: bool) -> Path:
    return OUT / kind / f"{name}.html" if single else OUT / kind / name / "index.html"


def _render_opts(a) -> dict:
    r = {}
    if getattr(a, "instrument", None):  # one GM instrument for every staff, or one per staff, comma-separated, top down
        r["instruments"] = [x.strip() for x in a.instrument.split(",")] if "," in a.instrument else a.instrument
    if getattr(a, "tempo_bpm", None):
        r["tempo_bpm"] = a.tempo_bpm
    if getattr(a, "measures", None):
        r["measures"] = a.measures
    if getattr(a, "reverb", None):
        r["reverb"] = a.reverb
    return r


def _src(path: str, a=None):
    if path == "-":
        return load_text(sys.stdin.read())
    P.guard_path(Path(path))  # a sample of a run with "unseen" rows is refused
    ly = {"tempo": bool(getattr(a, "ly_tempo", False)), "repeats": getattr(a, "ly_repeats", None) or "written"}
    return load_path(Path(path), ly=ly)


def cmd_render(a) -> int:
    meta = _json_arg(a.meta)
    render = {**meta.pop("render", {}), **_render_opts(a)}
    src = _src(a.score, a)
    pid = a.id or meta.get("id") or (Path(a.score).stem if a.score != "-" else None)
    p = page.build_piece(src, meta, pid=pid, render=render, audio_fmt=a.audio, soundfont=a.soundfont, lang=_lang(a))
    out = Path(a.out) if a.out else _default_out("pieces", page._slug(p.id), a.single_file)
    page.write_page([p], out, mode="piece", single_file=a.single_file, lang=_lang(a), shared_audio=getattr(a, "shared_audio", None))
    if a.assets:
        d = out.with_suffix("")
        d.mkdir(parents=True, exist_ok=True)
        (d / "score.svg").write_text(p.svg, encoding="utf-8")
        (d / "notes.json").write_text(json.dumps({"notes": p.notes, "measures": p.measures}), encoding="utf-8")
        for i, au in enumerate(p.audio):
            (d / f"audio-{i}{page.SUFFIX[a.audio]}").write_bytes(au["data"])
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")
    return 0


def _records(path: Path) -> list[dict]:
    recs = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("//"):
            continue
        try:
            recs.append(json.loads(line))
        except json.JSONDecodeError as e:
            raise SystemExit(f"{path}:{i}: bad JSON: {e}")
    return recs


def cmd_gallery(a) -> int:
    t0 = time.time()
    jl = Path(a.records)
    recs = _records(jl)
    P.refuse_unseen(recs, jl)
    is_text = [("text" in r and not any(k in r for k in ("abc", "path", "music21", "sample_id"))) for r in recs]
    if any(is_text):
        print(f"skipping {sum(is_text)} text records (prose, not scores)")
        recs = [r for r, t in zip(recs, is_text) if not t]
    if a.sample and a.sample < len(recs):
        import random

        keep = sorted(random.Random(a.seed).sample(range(len(recs)), a.sample))
        recs = [recs[i] for i in keep]
    if a.limit:
        recs = recs[: a.limit]
    site = _site(a, pending=bool(getattr(a, "samples", None)))
    if getattr(a, "samples", None):
        extra, gen_ids = _pick_samples(Path(a.samples), a.samples_n, a.samples_seed, first=a.samples_first)
        recs = recs + extra
        site.setdefault("story", {})["generated"] = gen_ids
    if getattr(a, "after_link", None):
        th = site.setdefault("story", {}).setdefault("threshold", {})
        th["link"] = {"href": a.after_link, "label": a.after_label or th.get("link_label") or t("page.gallery.after_link", _lang(a))}
    pieces, failed = build_records(recs, jl.parent, a)
    for w in page.check_site(site, pieces):
        print(f"warning: {w}", file=sys.stderr)
    out = Path(a.out) if a.out else _default_out("galleries", jl.stem, a.single_file)
    page.write_page(pieces, out, site=site, mode="gallery", single_file=a.single_file, lang=_lang(a), shared_audio=getattr(a, "shared_audio", None))
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB, {len(pieces)} pieces, {len(failed)} failed, {time.time() - t0:.0f}s)")
    return 1 if failed and a.strict else 0


def _build_one(job: tuple) -> tuple[str, object, str]:
    """One record -> ("ok", Piece, line) | ("text", Piece, reason) | ("fail", None, reason). Runs in a worker when
    --jobs > 1; a piece that takes longer than --piece-timeout seconds is kept as text with that reason."""
    rec, base, a = job
    t0 = time.time()
    rid = rec.get("id") or rec.get("sample_id") or "?"
    rbase = Path(rec.pop("_base")) if "_base" in rec else base
    lang = _lang(a)
    meta = page.meta_from_record(rec, lang)
    limit = int(getattr(a, "piece_timeout", 0) or 0)
    if limit:
        import signal

        def _alarm(*_):
            raise TimeoutError(f"rendering took over {limit} s")
        signal.signal(signal.SIGALRM, _alarm)
        # re-fires every 5 s: music21 catches broad exceptions in places, so one alarm can be swallowed
        signal.setitimer(signal.ITIMER_REAL, limit, 5)
    try:
        src = page.source_from_record(rec, rbase)
        render = {**rec.get("render", {}), **_render_opts(a)}
        if rec.get("sample_id") and rec.get("prompt_bars") and not rec.get("prompt_check"):  # the card thumbnail starts where the model does
            render.setdefault("incipit_from", int(rec["prompt_bars"]) + 1)
        p = page.build_piece(src, meta, pid=meta.get("id"), render=render, audio_fmt=a.audio, soundfont=a.soundfont,
                             log=lambda *x, **k: None, lang=lang)
        return "ok", p, f"ok   {rid}: {p.meta.get('title')} ({p.duration / 1000:.0f}s; built in {time.time() - t0:.0f}s)"
    except Exception as e:  # noqa: BLE001 - one bad record must not sink a gallery
        why = f"{type(e).__name__}: {e}"
        print(f"     {rid}: gave up after {time.time() - t0:.0f}s", file=sys.stderr)
        if "sample_id" in rec:
            text = None
            try:
                text = (rbase / f"{rec['sample_id']}.abc").read_text(encoding="utf-8", errors="replace")
            except OSError:
                pass
            return "text", page.text_piece(meta, text, why, lang), why
        return "fail", None, why
    finally:
        if limit:
            import signal
            signal.setitimer(signal.ITIMER_REAL, 0)


def build_records(recs: list[dict], base: Path, a, sources_base: dict | None = None) -> tuple[list, list]:
    """Render records in order (in parallel with --jobs N; the page order stays the input order). A generated sample
    that cannot be engraved is kept as a text card (unfiltered); other failures are reported and skipped."""
    pieces, failed = [], []
    jobs = [(rec, base, a) for rec in recs]
    n = max(1, int(getattr(a, "jobs", 1) or 1))
    if n > 1 and len(jobs) > 1:
        import multiprocessing as mp
        from concurrent.futures import ProcessPoolExecutor

        with ProcessPoolExecutor(max_workers=min(n, len(jobs)), mp_context=mp.get_context("fork")) as ex:
            results = list(ex.map(_build_one, jobs))
    else:
        results = [_build_one(j) for j in jobs]
    for rec, (kind, p, msg) in zip(recs, results):
        rid = rec.get("id") or rec.get("sample_id") or "?"
        if kind == "ok":
            pieces.append(p)
            print(msg)
        else:
            failed.append((rid, msg))
            if kind == "text":
                pieces.append(p)
                print(f"TEXT {rid}: kept as text ({msg})", file=sys.stderr)
            else:
                print(f"FAIL {rid}: {msg}", file=sys.stderr)
    if not pieces:
        raise SystemExit("no piece rendered")
    return pieces, failed


def _index_path(p: Path) -> Path:
    if p.is_dir():
        for cand in (p / "samples" / "index.jsonl", p / "index.jsonl"):
            if cand.exists():
                return cand
        raise SystemExit(f"{p}: no samples/index.jsonl")
    return p


def _pick_samples(index: Path, n: int | None, seed: int, first: int | None = None) -> tuple[list[dict], list[str]]:
    """Samples in index order (the sampler's own order), the first ``first`` by sample_id (the pre-registered
    unselected examples), or a seeded random n. Never chosen by content."""
    index = _index_path(index)
    rows = _records(index)
    P.refuse_unseen(rows, index.parent)
    if first:
        from .pools import first_n

        rows = first_n(rows, first, "sample_id")
    elif n and n < len(rows):
        import random

        keep = sorted(random.Random(seed).sample(range(len(rows)), n))
        rows = [rows[i] for i in keep]
    for r in rows:
        r["_base"] = str(index.parent)
    return rows, [r["sample_id"] for r in rows]


def cmd_samples(a) -> int:
    """Gallery of a run's samples: unfiltered, in index order (or a seeded random subset), each next to the
    corpus piece its prompt came from when --corpus is given."""
    index = _index_path(Path(a.run))
    run_name = index.parent.parent.name if index.parent.name == "samples" else index.parent.name
    rows, ids = _pick_samples(index, a.sample, a.seed, first=getattr(a, "first", None))
    if a.arm:
        rows = [r for r in rows if str(r.get("arm")) in a.arm]
    sources: dict[str, dict] = {}
    for c in a.corpus or []:
        for r in _records(Path(c)):
            if "id" in r and "abc" in r:
                sources[r["id"]] = r
    wanted = []
    for r in rows:
        sid = r.get("prompt_source_id")
        if sid and sid in sources and sid not in wanted:
            wanted.append(sid)
    src_recs = []
    for sid in wanted:
        rec = dict(sources[sid])
        rec.setdefault("kind", "corpus")
        rec["_base"] = str(index.parent)
        src_recs.append(rec)
    lang = _lang(a)
    site = _site(a, title=t("page.samples.title", lang, run=run_name), kicker=t("page.samples.kicker", lang, run=run_name),
                 heading_html=t("page.samples.heading_html", lang, run=page._esc(run_name)))
    # the lede's "how": a parenthesis for a seeded random subset and one for the first n by sample_id, or none
    how = ((t("page.samples.lede_how_random", lang, n=a.sample) if a.sample else "")
           + (t("page.samples.lede_how_first", lang, n=a.first) if getattr(a, "first", None) else ""))
    site.setdefault("lede", t("page.samples.lede", lang, how=how))
    site.setdefault("default_sort", "index")
    site.setdefault("cutoff_label", t("page.cutoff.1909", lang))
    pieces, failed = build_records(rows + src_recs, index.parent, a)
    out = Path(a.out) if a.out else _default_out("samples", page._slug(run_name), a.single_file)
    page.write_page(pieces, out, site=site, mode="gallery", single_file=a.single_file, lang=_lang(a), shared_audio=getattr(a, "shared_audio", None))
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB, {len(rows)} samples, {len(src_recs)} sources, "
          f"{len(failed)} not engraved)")
    return 0


def cmd_pools(a) -> int:
    """One page per experiment: a tab per arm; per training seed the first N samples by sample_id (unselected,
    prereg section 13 / Amendment 2). Refuses pools that eval has not frozen unless --unfrozen-ok (fixtures)."""
    from . import pools as P

    t0 = time.time()
    lang = _lang(a)
    runs = Path(a.runs)
    arms = a.arm or [k for k in P.ARM_KEYS if (k != "control" or a.experiment == "main1909") and
                     (k != "Csel" or a.sel_runs)]
    if "Csel" in arms and not a.sel_runs:
        raise SystemExit("arm Csel needs --sel-runs (eval's runs dir with sel-<version>-<exp>-C-s<seed>)")
    frozen_dir = Path(a.frozen_dir) if a.frozen_dir else P.default_frozen_dir()
    pdir = runs / f"gen-{a.version}-prompts"
    prompt_files = [Path(x) for x in a.prompts] if a.prompts else sorted(pdir.glob(f"*_{a.experiment}.jsonl"))
    prompts = P.read_prompts(prompt_files)
    tabs, recs, notes = [], [], []
    for arm in arms:
        spec = next((x for x in P.arms(lang) if x["key"] == arm), None)
        if spec is None:
            raise SystemExit(f"unknown arm {arm!r}; arms: {', '.join(P.ARM_KEYS)}")
        tab = dict(spec, seeds=[])
        for seed in a.seeds:
            d = P.pool_dir(Path(a.sel_runs) if arm == "Csel" else runs, a.version, a.experiment, arm, seed)
            ent = {"seed": seed, "run": d.name}
            tab["seeds"].append(ent)
            if not (P.samples_dir(d) / "index.jsonl").exists():
                ent["missing"] = True
                notes.append(f"{arm} s{seed}: no {d.name}/samples/index.jsonl (shown as not generated)")
                continue
            rows = P.read_index(d)
            shown = P.first_n(rows, a.first, a.order)
            ok, msg = P.freeze_status(d, shown, frozen_dir, lang)
            if not ok and not a.unfrozen_ok:
                raise SystemExit(f"{d.name}: {msg}. Real pools go on a page only after eval's freeze is committed "
                                 f"(--frozen-dir, default eval/frozen of the main checkout); --unfrozen-ok is for "
                                 f"fixtures and previews.")
            pid = (lambda sid: f"Csel~{sid}") if arm == "Csel" else str  # a selected sample is also in the C pool
            ent.update(n_pool=len(rows), frozen=ok, freeze=msg, ids=[pid(str(r["sample_id"])) for r in shown],
                       temperatures=sorted({r["temperature"] for r in shown if r.get("temperature") is not None}),
                       checkpoint=next((t("page.meta.checkpoint_step", lang, step=r["checkpoint_step"],
                                          name=page.checkpoint_name(r["checkpoint_name"], lang) if r.get("checkpoint_name") else t("page.pools.checkpoint", lang))
                                        for r in shown if r.get("checkpoint_step") is not None), None))
            for i, r in enumerate(shown, 1):
                rec = dict(r, _base=str(P.samples_dir(d)), pool=arm, pool_seed=seed, pool_rank=i, id=pid(str(r["sample_id"])))
                if spec.get("label"):
                    rec["pool_label"] = spec["label"]
                if r.get("prompt_bars"):
                    why = P.check_prompt(r, d, prompts, lang) if prompts else t("page.pools.prompt_check.no_file", lang)
                    if why:
                        rec["prompt_check"] = why
                        notes.append(f"{r['sample_id']}: prompt bars not confirmed ({why})")
                recs.append(rec)
        tabs.append(tab)
    if not recs:
        raise SystemExit("no pool has an index.jsonl: " + "; ".join(notes))
    exp = a.experiment
    rule = t("page.pools.rule.sample_id" if a.order == "sample_id" else "page.pools.rule.index", lang, n=a.first)
    site = _site(a, pending=True, title=t("page.pools.title", lang, experiment=exp),
                 kicker=t("page.pools.kicker", lang, experiment=exp, version=a.version),
                 heading_html=t("page.pools.heading_html", lang, experiment=page._esc(exp)))
    site.setdefault("lede", t("page.pools.lede", lang, rule=rule))
    site.setdefault("nav_home", t("page.pools.nav_home", lang))
    site.update({"mode": "pools", "default_sort": "index", "cutoff_label": site.get("cutoff_label") or
                 (t("page.cutoff.1909", lang) if exp == "main1909" else t("page.cutoff.1890", lang) if exp == "calib1890" else ""),
                 "pools": {"experiment": exp, "version": a.version, "first": a.first, "order": a.order, "rule": rule,
                           "tabs": tabs}})
    if a.showcase_link:
        site["pools"]["showcase"] = a.showcase_link
    src_recs = []
    if a.corpus:  # the prompts' source pieces, to compare (as in `studio samples`)
        sources = {r["id"]: r for c in a.corpus for r in _records(Path(c)) if "id" in r and "abc" in r}
        for sid in dict.fromkeys(r.get("prompt_source_id") for r in recs):
            if sid and sid in sources:
                src_recs.append(dict(sources[sid], kind=sources[sid].get("kind", "corpus")))
    pieces, failed = build_records(recs + src_recs, runs, a)
    for n in notes:
        print(f"note: {n}", file=sys.stderr)
    out = Path(a.out) if a.out else _default_out("pools", page._slug(f"{a.version}-{exp}"), a.single_file)
    frozen = sum(1 for t in tabs for e in t["seeds"] if e.get("frozen"))
    if a.one_page or a.single_file or len(tabs) == 1:
        page.write_page(pieces, out, site=site, mode="pools", single_file=a.single_file, lang=_lang(a), shared_audio=getattr(a, "shared_audio", None))
        print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB, {len(recs)} samples from {len(arms)} arms, "
              f"{len(src_recs)} sources, {len(failed)} not engraved, {frozen} frozen pools, {time.time() - t0:.0f}s)")
        return 0
    # one page per arm: the first arm at `out`, every other arm at <out dir>/<arm>/index.html; each page keeps the
    # whole tab bar, linking to its siblings with relative paths
    where = {t_["key"]: (out if k == 0 else out.parent / page._slug(t_["key"]) / "index.html") for k, t_ in enumerate(tabs)}
    sizes = []
    for t_ in tabs:
        here = where[t_["key"]]
        arm_ids = {x for e in t_["seeds"] for x in e.get("ids") or []}
        srcs = {str(r.get("prompt_source_id")) for r in recs if r["id"] in arm_ids and r.get("prompt_source_id")}
        arm_pieces = [p_ for p_ in pieces if p_.id in arm_ids or p_.id in srcs]
        s2 = json.loads(json.dumps(site))
        s2["pools"]["page_arm"] = t_["key"]
        for tt in s2["pools"]["tabs"]:
            tt["href"] = os.path.relpath(where[tt["key"]], here.parent)
        page.write_page(arm_pieces, here, site=s2, mode="pools", lang=_lang(a), shared_audio=getattr(a, "shared_audio", None))
        sizes.append(f"{t_['key']} {here.stat().st_size / 1e6:.1f} MB")
    print(f"wrote {len(tabs)} arm pages under {out.parent} ({', '.join(sizes)}; {len(recs)} samples, "
          f"{len(failed)} not engraved, {frozen} frozen pools, {time.time() - t0:.0f}s)")
    return 0


def cmd_progress(a) -> int:
    from . import progress

    out = Path(a.out) if a.out else OUT / "progress" / "index.html"
    site = _site(a, title=t("page.progress.title", _lang(a)))
    data = progress.collect([Path(r) for r in a.runs])
    site["mode"] = "progress"
    site["progress"] = data
    if a.refresh_s:
        site["refresh_s"] = a.refresh_s
    page.write_page([], out, site=site, mode="progress", single_file=a.single_file, lang=_lang(a), shared_audio=getattr(a, "shared_audio", None))
    print(f"wrote {out} ({out.stat().st_size / 1e6:.2f} MB, {len(data['runs'])} runs)")
    return 0


def cmd_results(a) -> int:
    """Results page (figures F1-F5 and the examples) from an eval lane results directory."""
    from . import results

    rdir = Path(a.results)
    data = results.collect(rdir, Path(a.prereg) if a.prereg else None)
    recs = results.example_records(data, rdir)
    pieces = []
    if recs and not a.no_audio:
        pieces, _failed = build_records(recs, rdir, a) if recs else ([], [])
    site = _site(a)
    site.update({"mode": "results", "results": data, "nav_home": t("page.results.nav_home", _lang(a)), "default_sort": "index"})
    site.setdefault("title", t("page.results.title", _lang(a), experiment=data.get("experiment") or rdir.name))
    out = Path(a.out) if a.out else _default_out("results", page._slug(rdir.name), a.single_file)
    page.write_page(pieces, out, site=site, mode="results", single_file=a.single_file, lang=_lang(a), shared_audio=getattr(a, "shared_audio", None))
    missing = sum(1 for e in data["examples"] if not e.get("found"))
    print(f"wrote {out} ({out.stat().st_size / 1e6:.2f} MB, {len(pieces)} example pieces, {missing} example rows "
          f"without a file)")
    return 0


def _repo_root() -> Path | None:
    """The main checkout (its shared .git's parent), where docs/ and eval/frozen/ are current; where there is no git
    (a copy or an archive of the repository), the tree this code sits in, when it holds docs/INTENT.md (design's gate on
    1badd15, SM1: a story built from an archive showed no charter, no prompt categories and no freeze manifests)."""
    from . import pools as P

    fd = P.default_frozen_dir()
    if fd:
        return fd.parent.parent
    here = Path(__file__).resolve().parents[3]
    return here if (here / "docs" / "INTENT.md").is_file() else None


def cmd_story(a) -> int:
    """The results story: question, cutoff, corpus, training, the frozen generations, the verdict per hypothesis,
    a listening room of the report's pre-registered examples, and the honesty panel. Missing reports stay pending."""
    from . import progress, story

    t0 = time.time()
    lang = _lang(a)
    root = _repo_root()
    def dflt(v, *rel):
        if v:
            return Path(v)
        return root.joinpath(*rel) if root else None
    prereg_p = dflt(a.prereg, "docs", "prereg.json")
    prereg = json.loads(prereg_p.read_text()) if prereg_p and prereg_p.exists() else {}
    reports, given = {}, {}
    for spec in a.report or []:
        if "=" not in spec:
            raise SystemExit(f"--report wants EXPERIMENT=DIR, not {spec!r}")
        k, d = spec.split("=", 1)
        given[k] = d
        if (Path(d) / "report.json").exists():
            reports[k] = story.report(Path(d), prereg, lang, key=k)
        else:
            print(f"note: {k}: no report.json in {d} yet: shown as pending", file=sys.stderr)
    phase1 = {}
    for spec in getattr(a, "phase1_report", None) or []:
        k, _, d = spec.partition("=")
        if not d or not (Path(d) / "report.json").exists():
            raise SystemExit(f"--phase1-report wants EXPERIMENT=DIR with a report.json, not {spec!r}")
        phase1[k] = story.phase_one(Path(d), prereg, lang, key=k)
    extra = {}
    for c in a.corpus or []:  # pieces an example row may name (closest training piece, eval-only reference)
        for r in _records(Path(c)):
            if r.get("id"):
                extra[str(r["id"])] = dict(r, kind=r.get("kind", "corpus"), _base=str(Path(c).parent))
    recs, rooms = story.example_records(reports, extra, lang)
    todo = [r for r in recs if not r.get("missing")]
    pieces, failed = (build_records(todo, Path("/"), a) if todo and not a.no_audio else ([], []))
    runs = [Path(x) for x in (a.runs or [])]
    prog = None
    if runs:
        try:
            prog = progress.collect(runs)
        except SystemExit as e:
            print(f"note: training curves skipped: {e}", file=sys.stderr)
    data = {
        "experiments": [{"key": k, "label": story.exp_labels(lang).get(k, k), "report": reports.get(k),
                         "given": k in given, "rooms": rooms.get(k, {})}
                        for k in story.EXPERIMENTS + [k for k in given if k not in story.EXPERIMENTS]],
        "intent": story.intent(dflt(a.intent, "docs", "INTENT.md"), lang),
        "prereg": {"hypotheses": (pt := story.prereg_texts(prereg, lang) or {}).get("hypotheses", []), "arms": pt.get("arms", {}),
                   "categories": list(((prereg.get("prompts") or {}).get("categories") or {}).keys()),
                   "prompt_bars": (prereg.get("prompts") or {}).get("bars"), "alpha": prereg.get("alpha"),
                   "calibration_B": prereg.get("calibration_B"), "version": prereg.get("version")},
        "frozen": story.frozen(dflt(a.frozen_dir, "eval", "frozen"), [Path(d) for d in given.values()]),
        "corpus": story.corpus(Path(a.corpus_manifest) if a.corpus_manifest else None),
        "decades": story.decades(reports),
        "training": prog,
        "facts": story.training_facts(reports, dflt(a.training_facts, "eval", "training_facts.json"), lang),
        "missing_examples": [r["id"] for r in recs if r.get("missing")],
        "groups": story.groups(lang),
        "links": {"showcase": a.showcase_link, "pools": a.pools_link, "results": a.results_link},
        "phase1": phase1 or None,
    }
    pending = any(k not in reports for k in story.EXPERIMENTS)
    if phase1:
        site = _site(a, pending=pending, title=t("page.story.title_v2", lang), kicker=t("page.story.kicker_v2", lang),
                     nav_home=t("page.story.nav_home", lang))
    else:
        site = _site(a, pending=pending, title=t("page.story.title", lang), kicker=t("page.story.kicker", lang),
                     nav_home=t("page.story.nav_home", lang))
    # the page's own status, in its data (the release refuses pages whose results are not final; director 2026-11-24):
    # pending while any experiment's report is missing, and always for the v2 page (phase one beside v2)
    why = [f"{k}: no evaluation report given" for k in story.EXPERIMENTS if k not in reports]
    for k, rep in reports.items():  # the report's own status line, e.g. "**NOT a pre-registered analysis.** ..."
        first = ((rep or {}).get("status_lines") or [""])[0]
        if first.lstrip("*").upper().startswith("NOT"):
            why.append(f"{k}: the report says it is not final ({first.replace('*', '')[:80]})")
    if phase1:
        why.append("v2: a second, separately pre-registered experiment; its results are not final")
    data = page.repo_paths(data)  # report rows and notes name run dirs: no absolute path reaches the page
    if getattr(a, "stages", None) and not phase1:  # where the experiment stands (site/stages.json), as its last chapter
        from . import stages  # noqa: PLC0415
        site["stages"] = stages.page_data(stages.load(Path(a.stages), lang=lang), {"story": "#verdict"}, heading="h3", lang=lang)
    site.update({"mode": "story", "story_data": data, "default_sort": "index",
                 "results_status": "pending" if why else "final", "results_pending": why})
    out = Path(a.out) if a.out else (OUT / "story.html" if a.single_file else OUT / "story" / "index.html")
    page.write_page(pieces, out, site=site, mode="story", single_file=a.single_file, lang=_lang(a), shared_audio=getattr(a, "shared_audio", None))
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB, reports: {', '.join(reports) or 'none'}, "
          f"{len(pieces)} pieces, {len(failed)} kept as text, {len(data['missing_examples'])} example files missing, "
          f"{time.time() - t0:.0f}s)")
    return 0


def cmd_compare(a) -> int:
    pieces = []
    for path, m in ((a.left, a.meta_left), (a.right, a.meta_right)):
        meta = _json_arg(m)
        render = {**meta.pop("render", {}), **_render_opts(a)}
        pieces.append(page.build_piece(_src(path), meta, pid=meta.get("id") or Path(path).stem, render=render,
                                       audio_fmt=a.audio, soundfont=a.soundfont, lang=_lang(a)))
    if pieces[0].id == pieces[1].id:
        pieces[1].id += "-b"
    site = _site(a)
    out = Path(a.out) if a.out else _default_out("compare", f"{page._slug(pieces[0].id)}--{page._slug(pieces[1].id)}", a.single_file)
    page.write_page(pieces, out, site=site, mode="compare", single_file=a.single_file, lang=_lang(a), shared_audio=getattr(a, "shared_audio", None))
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")
    return 0


def cmd_panel(a) -> int:
    """The listening panel: excerpts, a seeded design, straight-timed audio and one rater bundle per rater."""
    from . import panel as PN

    t0 = time.time()
    p = dict(PN.DEFAULTS)
    for k in ("seconds", "tempo_qpm", "velocity", "per_rater", "min_ratings", "min_raters", "anchors_n", "anchor_min_s",
              "seed"):
        if getattr(a, k, None) is not None:
            p[k] = getattr(a, k)
    if a.soundfont:
        p["soundfont"] = a.soundfont
    frozen = Path(a.frozen_dir) if a.frozen_dir else P.default_frozen_dir()
    excerpts: list[dict] = []
    for spec in a.report or []:
        head, _, d = spec.partition("=")
        phase, _, exp = head.partition(":")
        if phase not in PN.CONFIRMATORY or not exp or not d:
            raise SystemExit(f"--report wants PHASE:EXP=DIR with PHASE in {sorted(PN.CONFIRMATORY)}, not {spec!r}")
        excerpts += PN.model_excerpts(phase, exp, Path(d), frozen, a.final_generation)
    for spec in a.ngram or []:
        head, _, d = spec.partition("=")
        phase, _, exp = head.partition(":")
        if phase not in PN.CONFIRMATORY or not exp or not d:
            raise SystemExit(f"--ngram wants PHASE:EXP=RUNS_DIR, not {spec!r}")
        excerpts += PN.ngram_excerpts(phase, exp, Path(d), a.ngram_order, a.ngram_n, frozen)
    for spec in a.placeholders or []:
        phase, _, exps = spec.partition(":")
        if phase not in PN.CONFIRMATORY or not exps:
            raise SystemExit(f"--placeholders wants PHASE:EXP[,EXP...], not {spec!r}")
        excerpts += PN.placeholder_excerpts(phase, exps.split(","), Path(a.fixture_run))
    if a.anchors_pre:
        excerpts += PN.anchor_excerpts(Path(a.anchors_pre), "pre1910", 0, 1909, p["anchors_n"], p["seed"], "main1909",
                                       p["anchor_min_s"], p, print)
    if a.anchors_post:
        excerpts += PN.anchor_excerpts(Path(a.anchors_post), "1912-1935", 1912, 1935, p["anchors_n"], p["seed"], None,
                                       p["anchor_min_s"], p, print)
    if not excerpts:
        raise SystemExit("nothing to render: give --report, --placeholders and/or anchors")
    keys = [e["key"] for e in excerpts]
    if len(set(keys)) != len(keys):
        raise SystemExit("the same excerpt is listed twice")
    for e, c in zip(excerpts, PN.make_codes(len(excerpts), p["seed"])):
        e["code"] = c
    out = Path(a.out) if a.out else OUT / "panel"
    out.mkdir(parents=True, exist_ok=True)
    sf = find_soundfont(p["soundfont"])
    print(f"{len(excerpts)} excerpts; rendering with {PN.renderer_version()}, {sf.name}")
    PN.render_all(excerpts, out / "audio", p, sf, max(1, a.jobs), a.piece_timeout)
    ok = [e for e in excerpts if "error" not in e]
    bad = [e for e in excerpts if "error" in e]
    des = PN.design(ok, p["per_rater"], p["min_ratings"], p["min_raters"], p["seed"])
    test_build = any(e.get("placeholder") for e in ok)
    strata: dict[str, dict] = {}
    for e in excerpts:
        s = strata.setdefault(e["stratum"], {"listed": 0, "rendered": 0})
        s["listed"] += 1
        s["rendered"] += "error" not in e
    params = {k: p[k] for k in sorted(p)}
    public = [{k: v for k, v in e.items() if k != "abc"} for e in excerpts]
    ident = json.dumps({"params": params, "excerpts": [(e["code"], e["key"]) for e in ok], "raters": des["raters"]},
                       sort_keys=True)
    build = hashlib.sha256(ident.encode()).hexdigest()[:12]
    key = {"build": build, "made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "test_build": test_build,
           "params": params, "soundfont": {"file": sf.name, "sha256": PN.sha256_file(sf)},
           "renderer": PN.renderer_version(), "synth": PN.fluidsynth_version(), "render_code": PN.render_code(),
           "rule": PN.__doc__,
           "anchor_rule": PN.ANCHOR_RULE.format(min_s=p["anchor_min_s"], qpm=p["tempo_qpm"]),
           "played_length": "excerpts[].played_s = seconds of music played (window, excluding the ring-out tail); "
                            "duration_s = audio file length; score_length_s (anchors) = the whole piece at the panel tempo", "strata": strata, "design": des,
           "excerpts": public, "excluded": [{"code": e["code"], "key": e["key"], "error": e["error"]} for e in bad]}
    (out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    (out / "assignment.json").write_text(json.dumps({"build": build, "seed": p["seed"], "rule": des["rule"],
                                                     "raters": des["raters"]}, indent=1), encoding="utf-8")
    PN.write_bundles(des["raters"], out / "audio", out, build, test_build)
    (out / "README.txt").write_text(PN.README.format(build=build, n=len(ok), r=des["n_raters"], k=p["per_rater"]),
                                    encoding="utf-8")
    rmin = PN.raters_needed(len(ok), p["per_rater"], p["min_ratings"], 1)
    print(f"minimum raters for {len(ok)} excerpts at {p['per_rater']} each and >= {p['min_ratings']} ratings: {rmin} "
          f"(protocol floor {p['min_raters']}; this build: {des['n_raters']})")
    key["design"]["min_raters_for_total"] = rmin
    (out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    rp = des["ratings_per_excerpt"]
    print(f"build {build}: {len(ok)} excerpts in the design ({len(bad)} could not be rendered), {des['n_raters']} raters "
          f"x {p['per_rater']}, ratings per excerpt {rp['min']}-{rp['max']}, pair co-occurrence max "
          f"{des['pair_cooccurrence_max']}{'; TEST BUILD (placeholders)' if test_build else ''}; {time.time() - t0:.0f}s")
    for e in bad:
        print(f"  not rendered: {e['key']}: {e['error']}")
    print(f"wrote {out}/raters/R01..R{des['n_raters']:02d} (+ .zip), key.json (analyst only), assignment.json")
    return 0


def cmd_atlas(a) -> int:
    """The world of 1909 (atlas.py): map, timeline and ingredients of the main1909 train corpus."""
    from . import atlas as A

    t0 = time.time()
    train = Path(a.train) if a.train else A.DEFAULT_TRAIN
    works = Path(a.works) if a.works else train.parent / "works.parquet"
    out = Path(a.out) if a.out else OUT / ("atlas-public" if a.public else "atlas")
    private = Path(a.private_from) if a.private_from else OUT / "atlas"
    if a.public:
        d = A.build_public(out, private, train, works if works.exists() else None,
                           Path(a.eval_src) if a.eval_src else A.DEFAULT_EVAL_SRC, a.soundfont)
        pm = d["meta"]["public_scores"]
        print(f"wrote {out}/index.html (public: {pm['kept']} open pieces engraved, {pm['dropped_not_open']} withheld; "
              f"{time.time() - t0:.0f}s)")
        return 0
    data = A.build_data(train, works if works.exists() else None, Path(a.eval_src) if a.eval_src else A.DEFAULT_EVAL_SRC,
                        out, max(1, a.jobs))
    if a.page_only:
        prev = json.loads((out / "meta.json").read_text()) if (out / "meta.json").exists() else {}
        if (out / ".cache" / "mei").is_dir():
            A.pack_mei(out / ".cache" / "mei", out)
            A.notes_cache(out, max(1, a.jobs))
            data["meta"]["notes"] = A.pack_notes(out, out)
        page_ = A.write_page(out, data, prev.get("samples"), A.mei_errors(out))
        print(f"wrote {page_} (page only, {time.time() - t0:.0f}s)")
        return 0
    samples = A.write_samples(out, find_soundfont(a.soundfont))
    if (out / ".cache" / "mei").is_dir():
        A.pack_mei(out / ".cache" / "mei", out)
    page_ = A.write_page(out, data, samples, None)
    print(f"wrote {page_} ({data['points']['n']} points, {time.time() - t0:.0f}s)")
    if not a.no_mei:
        errs = A.write_mei_shards(data["abcs"], out, max(1, a.jobs))
        errs = A.retry_mei(data["abcs"], out, errs, max(1, a.jobs))
        A.pack_mei(out / ".cache" / "mei", out)
        A.notes_cache(out, max(1, a.jobs))
        data["meta"]["notes"] = A.pack_notes(out, out)
        A.write_page(out, data, samples, errs)
        print(f"scores: {len(data['abcs']) - len(errs)} engraved, {len(errs)} not ({time.time() - t0:.0f}s)")
    return 0


def cmd_site(a) -> int:
    from . import site as S

    t0 = time.time()
    out = Path(a.out) if a.out else ROOT / "out-public"
    r = S.build(out, Path(a.private_atlas) if a.private_atlas else OUT / "atlas", a.with_model_samples,
                [Path(x) for x in a.model_from], Path(a.thumbs_from) if a.thumbs_from else OUT / "home" / "thumbs",
                model_samples=a.model_samples, story=not a.no_story,
                samples_run=Path(a.samples_run) if a.samples_run else S.DEFAULT_SAMPLES_RUN)
    print(f"wrote {out} ({r['pieces']} pieces: {r['by_class']}; {r['engraved']} engraved; {time.time() - t0:.0f}s)")
    for p in r["problems"]:
        print(f"  problem: {p}")
    return 1 if r["problems"] else 0


def cmd_instrument_samples(a) -> int:
    from . import instruments as I

    if a.spec:
        want = I.keys_from_spec(json.loads(Path(a.spec).read_text(encoding="utf-8")))
    elif a.programs:
        want = {p.strip(): set(range(21, 109)) for p in a.programs.split(",") if p.strip()}
        if a.drums:
            want[I.DRUMS] = set(I.DRUM_KEYS)
    else:
        raise SystemExit("instrument-samples: give --spec or --programs")
    t0 = time.time()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8")) if a.spec else None
    demos = I.demos_from_spec(spec) if spec else None
    meta = I.write(Path(a.out), find_soundfont(a.soundfont), want, fmt="js" if a.js else "mp3", demos=demos,
                   ensemble=I.ensemble_from_spec(spec) if spec else None)
    n = sum(len(v) for v in meta["programs"].values())
    print(f"wrote {n} samples for programs {', '.join(meta['programs'])} under {a.out} ({time.time() - t0:.0f}s)")
    return 0


def cmd_xray_frame(a) -> int:
    from . import xray as XR

    spec = XR.frame(Path(a.job), Path(a.out), a.id, era=None if a.night else a.era, night=a.night, showtime=a.showtime,
                    mechanism=a.mechanism, poster=Path(a.poster) if a.poster else None, allow_unverified=a.allow_unverified)
    print(f"wrote {Path(a.out) / a.id / 'frame.html'} (xray/1 spec: {Path(a.out) / a.id / 'xray-spec.json'}; receipt: {spec['receipt']})")
    return 0


def cmd_livefig_frame(a) -> int:
    from . import livefig as LF

    spec = LF.frame(Path(a.scene), Path(a.out), a.id, era=None if a.night else a.era, night=a.night, showtime=a.showtime)
    print(f"wrote {Path(a.out) / a.id / 'frame.html'} (livefig/1 spec: {Path(a.out) / a.id / 'livefig-spec.json'}; {spec['theme']})")
    return 0


def cmd_modules(a) -> int:
    from . import modules as MO

    if a.check:  # the course review's Band A fields in a chapter's specs (A1-A4): one line a problem, exit 1 if any
        probs = [p for d in a.check for p in MO.spec_problems(Path(d))]
        print("\n".join(probs) or f"Band A fields: clean ({len(a.check)} specs folders)")
        return 1 if probs else 0
    out = Path(a.out) if a.out else OUT / "modules"
    out.mkdir(parents=True, exist_ok=True)
    p = MO.demo(out, Path(a.demo)) if a.demo else MO.package(out)
    print(f"wrote {p}")
    return 0


def cmd_home(a) -> int:
    from . import home as H

    if a.jobs_out:
        Path(a.jobs_out).write_text(json.dumps(H.thumb_jobs()), encoding="utf-8")
        return 0
    out = Path(a.out) if a.out else OUT / "index.html"
    roots = [Path(r) for r in a.root] or [out.parent]
    p = H.write(out, roots, Path(a.thumbs) if a.thumbs else None)
    print(f"wrote {p}")
    return 0


def cmd_excerpts(a) -> int:
    """Identical renders for the automated audio judge (S6-auto, judge 2): eval's list in, one mp3 + one lossless
    WAV per excerpt out, through the panel's rendering path (REPORT.md section 6), plus key.json."""
    from . import panel as PN

    t0 = time.time()
    p = dict(PN.DEFAULTS)
    p["wav_rate"] = a.wav_rate
    p["judge2_linear"] = bool(a.linear)  # the linear mode: one gain to -20.0 LUFS, true peak capped at 0 dBTP
    for k in ("seconds", "tempo_qpm"):
        if getattr(a, k, None) is not None:
            p[k] = getattr(a, k)
    if a.soundfont:
        p["soundfont"] = a.soundfont
    frozen = Path(a.frozen_dir) if a.frozen_dir else P.default_frozen_dir()
    excerpts = PN.judge_list(Path(a.list), frozen, a.final_generation, check_freeze=not a.unfrozen_ok, inline_real=a.inline_real)
    sf = find_soundfont(p["soundfont"])
    sf_sha, synth = PN.sha256_file(sf), PN.fluidsynth_version()
    spec = {"synth": (synth, PN.JUDGE2_SYNTH), "soundfont_sha256": (sf_sha, PN.JUDGE2_SF_SHA256),
            "velocity": (int(p["velocity"]), 80), "quarter_bpm": (float(p["tempo_qpm"]), 100.0),
            "seconds": (float(p["seconds"]), 30.0), "sample_rate": (int(a.wav_rate), 16000)}
    off = {k: v for k, (v, want) in spec.items() if v != want}
    if off and not a.unfrozen_ok:  # Amendment 3 (docs/v2/amendments.json A3): the judge-2 render spec
        raise SystemExit(f"render spec differs from Amendment 3: {off}; judge renders must match it exactly")
    out = Path(a.out) if a.out else OUT / "excerpts"
    out.mkdir(parents=True, exist_ok=True)
    code = PN.render_code()
    if not code["clean"] and not a.unfrozen_ok:
        raise SystemExit(f"render code differs from commit {code.get('commit')} ({', '.join(code.get('dirty') or []) or code.get('error')}): "
                         "commit it first, so the manifest's commit names the code that rendered (eval checks it)")
    print(f"{len(excerpts)} excerpts from {a.list}; {PN.renderer_version()}, {sf.name}; WAV {a.wav_rate} Hz mono; "
          + ("linear gain to %.1f LUFS, true peak <= %.1f dBTP" % (p["loudness_lufs"], PN.LINEAR_PEAK_CAP_DBTP) if a.linear
             else "loudnorm to %.1f LUFS" % p["loudness_lufs"]))
    PN.render_all(excerpts, out / "audio", p, sf, max(1, a.jobs), a.piece_timeout)
    bad = [e for e in excerpts if "error" in e]
    for e in excerpts:
        if "error" not in e:
            if not a.linear:
                e["mp3"] = f"audio/{e['file']}.mp3"
            e["wav"] = f"audio/{e['file']}.wav"
            e["wav_sha256"] = PN.sha256_file(out / e["wav"])
    rows = [{"key": e["key"], "wav": str((out / e["wav"]).resolve()), "sha256": e["wav_sha256"], "synth": synth, "soundfont_sha256": sf_sha,
             "velocity": int(p["velocity"]),
             **({k: e[k] for k in ("lufs", "true_peak_dbtp", "gain_db", "peak_limited")} if a.linear else {})}
            for e in excerpts if "error" not in e]
    (out / "renders.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    key = {"made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "list": str(a.list),
           "freeze_checked": not a.unfrozen_ok, "inline_real": bool(a.inline_real),
           "list_sha256": PN.sha256_file(Path(a.list)), "params": {k: p[k] for k in sorted(p)},
           "soundfont": {"file": sf.name, "sha256": sf_sha}, "renderer": PN.renderer_version(), "synth": synth,
           "soundfont_sha256": sf_sha, "velocity": int(p["velocity"]), "amendment": "v2 A3 (docs/v2/amendments.json)",
           "spec_deviations": off, "render_code": code,
           "wav": {"rate_hz": a.wav_rate, "channels": 1, "format": "PCM 16-bit"}, "rule": PN.__doc__,
           "loudness": ({"mode": "linear", "target_lufs": p["loudness_lufs"], "peak_cap_dbtp": PN.LINEAR_PEAK_CAP_DBTP,
                         "rule": PN.write_linear_wav.__doc__, "meter": PN.integrated_lufs.__doc__, "true_peak_meter": PN.ebur128.__doc__,
                         "peak_limited": sum(1 for e in excerpts if e.get("peak_limited"))}
                        if a.linear else {"mode": "loudnorm", "target_lufs": p["loudness_lufs"]}),
           "played_length": "played_s = seconds of music played (window, excluding the ring-out tail); duration_s = "
                            "file length; an arm B excerpt starts at its first generated bar (score_start_ms)",
           "excerpts": [{k: v for k, v in e.items() if k not in ("abc", "code")} for e in excerpts]}
    (out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"wrote {out}/audio ({len(excerpts) - len(bad)} {'wav' if a.linear else 'mp3 + wav'}) and key.json; {len(bad)} not rendered; "
          f"{time.time() - t0:.0f}s")
    for e in bad:
        print(f"  not rendered: {e['key']}: {e['error']}")
    return 0


def cmd_panel_collect(a) -> int:
    """Merge returned answer files with the key into one CSV row per rating."""
    import csv

    key = json.loads(Path(a.key).read_text(encoding="utf-8"))
    by_code = {e["code"]: e for e in key["excerpts"]}
    assigned = {r["rater"]: r["codes"] for r in key["design"]["raters"]}
    rows, problems = [], []
    for f in a.answers:
        ans = json.loads(Path(f).read_text(encoding="utf-8"))
        if ans.get("build") != key["build"]:
            problems.append(f"{f}: build {ans.get('build')} is not this key's {key['build']}")
            continue
        r = ans.get("rater")
        if [it["code"] for it in ans.get("items", [])] != assigned.get(r):
            problems.append(f"{f}: codes do not match rater {r}'s assignment")
            continue
        for it in ans["items"]:
            e = by_code[it["code"]]
            rows.append({"rater": r, "order": it["order"], "code": it["code"], "stratum": e["stratum"],
                         "key": e["key"], "placeholder": bool(e.get("placeholder")), "year": it.get("year"),
                         "text": it.get("text", ""), "plays": it.get("plays"), "heard_s": it.get("heard_s"),
                         "ended": it.get("ended"), "audio_error": it.get("audio_error"),
                         "about": ans.get("about", ""), "complete": ans.get("complete")})
    out = Path(a.out)
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["rater"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out}: {len(rows)} ratings from {len({x['rater'] for x in rows})} raters")
    for pr in problems:
        print("  skipped:", pr)
    return 1 if problems else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="studio", description="Engraved scores, synced audio and offline HTML pages.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--out", help="output .html path (light pages: index.html owns its folder; other names get <stem>_files/)")
        sp.add_argument("--single-file", action="store_true",
                        help="embed everything (fonts, scores, audio) in one HTML file instead of a light page + files")
        sp.add_argument("--audio", choices=["opus", "mp3"], default="opus", help="embedded audio codec (default opus)")
        sp.add_argument("--soundfont", help="SoundFont path or name fragment (default: GeneralUser GS, else FluidR3Mono)")
        sp.add_argument("--instrument", help="GM instrument for every staff (e.g. piano, strings, organ, 40), or one per "
                        "staff from the top, comma-separated (e.g. clarinet,piano,piano)")
        sp.add_argument("--tempo-bpm", type=float, help="override the score's tempo (quarter notes per minute)")
        sp.add_argument("--measures", help="excerpt, e.g. 1-16")
        sp.add_argument("--reverb", choices=["dry", "room", "hall", "church"], help="room sound (default room)")
        sp.add_argument("--jobs", type=int, default=max(1, min(16, (os.cpu_count() or 2) // 2)),
                        help="pieces rendered in parallel (default: half the cores, at most 16); page order is unchanged")
        sp.add_argument("--piece-timeout", type=int, default=600,
                        help="seconds one piece may take before it is kept as a text card with that reason (0: none)")
        sp.add_argument("--lang", choices=[*i18n.LANGS, i18n.PSEUDO], default="en",
                        help="the page's language (default en; xx marks every catalogue text, for leak checks)")
        sp.add_argument("--shared-audio", help="the twin page's folder, relative to this page (e.g. ../../story/): its audio/ "
                        "is used, byte for byte, instead of a copy (a language's tree beside the English one)")

    def site_args(sp, help_site="site text: .json file or JSON object (title, subtitle, lede, kicker, "
                                    "heading_html, footer_html, banner)"):
        sp.add_argument("--site", help=help_site)
        sp.add_argument("--title", help="page title and heading (overrides --site)")
        sp.add_argument("--subtitle", help="line under the heading (same as lede)")
        sp.add_argument("--banner", help="a banner across the top of every view, e.g. for exploratory pages")
        sp.add_argument("--preview", action="store_true", help=f'banner: "{PREVIEW_BANNER}"')
        sp.add_argument("--verdict-link", help='replace the pending banner by "The evaluation reports are in." and a '
                                                 'link to the verdict (e.g. ../story/index.html#/verdict)')
        sp.add_argument("--pending", action="store_true", help=f'banner: "{PENDING_BANNER}" (default for pools and '
                                                               'for galleries with --samples)')
        sp.add_argument("--eval-report", help="eval's report file: once it exists, the pending banner is dropped")

    r = sub.add_parser("render", help="one score -> one piece page")
    r.add_argument("score", help="score file (.abc .krn .xml .musicxml .mxl .mei .mid) or - for ABC/kern on stdin")
    r.add_argument("--meta", help="metadata: a .json file or an inline JSON object (composer, year, year_source, "
                                  "source, license, experiments, tags, render{...})")
    r.add_argument("--id", help="piece id (default: file stem)")
    r.add_argument("--assets", action="store_true", help="also write score.svg, notes.json and audio next to the page")
    r.add_argument("--ly-tempo", action="store_true",
                   help="LilyPond: play each \\tempo mark (8 = 66, 2 = 144) in timing, audio and notes.json; words-only marks "
                        "keep the tempo before them (default: one even tempo, as renders made before)")
    r.add_argument("--ly-repeats", choices=["written", "once", "signs"],
                   help="LilyPond: 'written' (default) plays each volta repeat out, every ending in turn; 'once' plays "
                        "its body once with its last ending, as a performance without the repeat; 'signs' draws the "
                        "repeat signs and endings as printed (the body once) and plays the repeats")
    common(r)
    r.set_defaults(fn=cmd_render)

    g = sub.add_parser("gallery", help="JSONL of records -> gallery page")
    g.add_argument("records", help="JSONL: corpus records (abc field), {path|music21: ...} records, or a generations index")
    site_args(g)
    g.add_argument("--limit", type=int, help="only the first N records")
    g.add_argument("--sample", type=int, help="a random N records (reproducible with --seed), in file order")
    g.add_argument("--seed", type=int, default=0, help="seed for --sample (default 0)")
    g.add_argument("--samples", help="a run dir or samples/index.jsonl: add its samples and show them past the 1909 line")
    g.add_argument("--samples-n", type=int, help="a seeded random N of those samples (default: all, in index order)")
    g.add_argument("--samples-seed", type=int, default=0)
    g.add_argument("--samples-first", type=int, help="the first N samples by sample_id (the pre-registered unselected "
                                                     "examples), instead of all or a random N")
    g.add_argument("--after-link", help="a link in the showcase's 'after 1909' panel, e.g. to the pools page's arm A tab")
    g.add_argument("--after-label", help="text of that link")
    g.add_argument("--strict", action="store_true", help="exit 1 if any record failed")
    common(g)
    g.set_defaults(fn=cmd_gallery)

    sm = sub.add_parser("samples", help="a run's samples, unfiltered, each next to its prompt's source piece")
    sm.add_argument("run", help="runs/<run> or runs/<run>/samples/index.jsonl")
    sm.add_argument("--corpus", action="append", help="corpus JSONL(s) holding the prompts' source pieces (repeatable)")
    sm.add_argument("--sample", type=int, help="a seeded random N of the samples (default: all, in index order)")
    sm.add_argument("--first", type=int, help="the first N by sample_id (the pre-registered unselected list)")
    sm.add_argument("--seed", type=int, default=0)
    sm.add_argument("--arm", action="append", help="only these arms (repeatable); display only, never a quality filter")
    site_args(sm)
    common(sm)
    sm.set_defaults(fn=cmd_samples)

    po = sub.add_parser("pools", help="pre-registered pools of one experiment: a tab per arm, first N per seed")
    po.add_argument("experiment", help="e.g. main1909 or calib1890")
    po.add_argument("--runs", required=True, help="the model lane's runs/ dir (gen-<version>-<exp>-<arm>-s<seed>/)")
    po.add_argument("--version", default="v1.4.2", help="data version in the dir names (default v1.4.2)")
    po.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2], help="training seeds (default 0 1 2)")
    po.add_argument("--arm", action="append", help="only these arms, in this order (default: all, control for main1909)")
    po.add_argument("--first", type=int, default=10, help="samples per arm and seed (default 10)")
    po.add_argument("--order", choices=["sample_id", "index"], default="sample_id",
                    help="'first' by sample_id (default; eval's rule for list (a)) or in index order")
    po.add_argument("--prompts", action="append", help="prompt JSONL(s) to confirm prompt bars (default: "
                                                       "<runs>/gen-<version>-prompts/*_<exp>.jsonl)")
    po.add_argument("--corpus", action="append", help="corpus JSONL(s) with the prompts' source pieces, to compare")
    po.add_argument("--frozen-dir", help="eval's manifests (default: eval/frozen in the main checkout)")
    po.add_argument("--unfrozen-ok", action="store_true", help="render pools eval has not frozen (fixtures only)")
    po.add_argument("--sel-runs", help="eval's runs dir holding sel-<version>-<exp>-C-s<seed>: adds the Selected C tab")
    po.add_argument("--showcase-link", help="link back to the showcase page from the pools page")
    site_args(po)
    common(po)
    po.add_argument("--one-page", action="store_true",
                    help="every arm on one page (default: one page per arm, so no file passes the 10 MB limit)")
    po.set_defaults(fn=cmd_pools)

    pr = sub.add_parser("progress", help="training progress page from runs/<run>/metrics.jsonl (loss curves)")
    pr.add_argument("runs", nargs="+", help="run directories (each with metrics.jsonl and config.json)")
    pr.add_argument("--out", help="output .html (default out/progress/index.html)")
    site_args(pr)
    pr.add_argument("--refresh-s", type=int, help="reload the page every N seconds (for a page rebuilt by cron)")
    pr.add_argument("--single-file", action="store_true")
    pr.set_defaults(fn=cmd_progress)

    rs = sub.add_parser("results", help="results page (F1-F5 figures, examples) from an eval results directory")
    rs.add_argument("results", help="eval results dir (report.json, report.md, tables/*.csv)")
    rs.add_argument("--prereg", help="prereg.json for hypothesis names (default: looked up next to the results)")
    site_args(rs)
    rs.add_argument("--no-audio", action="store_true", help="skip rendering the example samples")
    common(rs)
    rs.set_defaults(fn=cmd_results)

    st = sub.add_parser("story", help="the results story: question to verdict, listening room, honesty panel")
    st.add_argument("--report", action="append", metavar="EXP=DIR",
                    help="eval report dir per experiment (main1909=..., calib1890=..., control=...); a dir without "
                         "report.json yet is shown as pending")
    st.add_argument("--prereg", help="prereg.json (default: docs/prereg.json in the main checkout)")
    st.add_argument("--intent", help="the charter (default: docs/INTENT.md in the main checkout)")
    st.add_argument("--frozen-dir", help="eval's freeze manifests (default: eval/frozen in the main checkout)")
    st.add_argument("--training-facts", help="eval/training_facts.json, used while no report exists")
    st.add_argument("--corpus-manifest", help="data build manifest.json (corpus counts)")
    st.add_argument("--runs", nargs="*", help="model run dirs for the training curves (metrics.jsonl)")
    st.add_argument("--corpus", action="append", help="JSONL of pieces an example row may name (closest training "
                                                      "piece, eval-only reference); used only when the report names one")
    st.add_argument("--showcase-link", help="link to the showcase page")
    st.add_argument("--stages", help="site/stages.json: where phase one, v2 and Experiment C stand, as the last chapter "
                                     "(phase-one story only)")
    st.add_argument("--pools-link", help="link to the pools pages; {exp} is replaced by the experiment")
    st.add_argument("--results-link", help="link to the per-report results pages; {exp} is replaced")
    st.add_argument("--no-audio", action="store_true", help="skip rendering the example pieces")
    st.add_argument("--phase1-report", action="append", metavar="EXP=DIR",
                    help="v2 page: phase one's final report per experiment, shown beside v2's (never recomputed)")
    site_args(st)
    common(st)
    st.set_defaults(fn=cmd_story)

    pn = sub.add_parser("panel", help="listening panel: excerpts, seeded design, straight-timed audio, rater pages")
    pn.add_argument("--report", action="append", metavar="PHASE:EXP=DIR",
                    help="eval report dir; its unselected example list (first_by_id) per confirmatory arm is used "
                         "(phase1: A B C; v2: A B C E E0)")
    pn.add_argument("--ngram", action="append", metavar="PHASE:EXP=RUNS_DIR",
                    help="n-gram baseline stratum: base-<version>-<exp>-ngram<order>-s* pools in RUNS_DIR, pooled over "
                         "seeds, first --ngram-n by (sample_id, run)")
    pn.add_argument("--ngram-order", type=int, default=4)
    pn.add_argument("--ngram-n", type=int, default=10)
    pn.add_argument("--placeholders", action="append", metavar="PHASE:EXP[,EXP]",
                    help="fixture stand-ins for pools that do not exist yet (marks the build as a test build)")
    pn.add_argument("--fixture-run", default=str(ROOT / "tests" / "fixtures" / "run-demo"))
    pn.add_argument("--anchors-pre", help="held-out test split JSONL (pieces dated <= 1909, main1909)")
    pn.add_argument("--anchors-post", help="eval-only reference JSONL (pieces dated 1912-1935)")
    pn.add_argument("--anchors-n", type=int, help="pieces per anchor set (default 15), first by seeded hash")
    pn.add_argument("--anchor-min-s", type=float, help="anchors only among pieces at least this long at the panel "
                                                      "tempo (default 30; 0: no length rule)")
    pn.add_argument("--final-generation", type=int, help="arm E/E0: the only generation that may be read")
    pn.add_argument("--frozen-dir", help="eval's freeze manifests (default: eval/frozen in the main checkout)")
    pn.add_argument("--seconds", type=float, help="excerpt length (default 30)")
    pn.add_argument("--tempo-qpm", type=float, help="one tempo for every excerpt (default 100 quarters/min)")
    pn.add_argument("--velocity", type=int, help="one velocity for every note (default 80)")
    pn.add_argument("--soundfont", help="SoundFont path or name fragment (default GeneralUser GS)")
    pn.add_argument("--per-rater", type=int, help="excerpts per rater (default 40)")
    pn.add_argument("--min-ratings", type=int, help="ratings per excerpt at least (default 6)")
    pn.add_argument("--min-raters", type=int, help="raters at least (default 20)")
    pn.add_argument("--seed", type=int, help="seed for codes, anchors and the design (default 20261123)")
    pn.add_argument("--jobs", type=int, default=max(1, min(16, (os.cpu_count() or 2) // 2)))
    pn.add_argument("--piece-timeout", type=int, default=300)
    pn.add_argument("--out", help="output dir (default out/panel)")
    pn.set_defaults(fn=cmd_panel)

    ex = sub.add_parser("excerpts", help="identical renders (mp3 + lossless WAV) of eval's excerpt list, for the audio judge")
    ex.add_argument("--list", required=True, help="eval's JSONL: rows {run, sample_id[, arm, experiment, group]} or "
                                                 "{corpus, id[, ...]}; eval chooses the rows")
    ex.add_argument("--wav-rate", type=int, default=16000, help="WAV sample rate (default 16000, MAEST's input rate)")
    ex.add_argument("--seconds", type=float, help="excerpt length (default 30)")
    ex.add_argument("--tempo-qpm", type=float, help="one tempo for every excerpt (default 100)")
    ex.add_argument("--soundfont", help="default MuseScore_General (REPORT.md section 6); never substituted")
    ex.add_argument("--final-generation", type=int, help="arm E/E0 rows: the only generation that may be read")
    ex.add_argument("--frozen-dir", help="eval's freeze manifests (default: eval/frozen in the main checkout)")
    ex.add_argument("--unfrozen-ok", action="store_true", help="render runs eval has not frozen (fixtures only)")
    ex.add_argument("--inline-real", action="store_true", help="the list's rows are {key, abc}: real music carried inline "
                    "(eval's render request); the caller declares them real, and key.json records it")
    ex.add_argument("--linear", action="store_true", help="judge-2 linear mode: WAV only, one plain gain to -20.0 LUFS "
                    "integrated (two passes, ebur128), the true peak capped at 0 dBTP (marked peak_limited); no loudnorm, "
                    "compressor or limiter. renders.jsonl gives each file's lufs, true_peak_dbtp, gain_db, peak_limited")
    ex.add_argument("--jobs", type=int, default=max(1, min(16, (os.cpu_count() or 2) // 2)))
    ex.add_argument("--piece-timeout", type=int, default=300)
    ex.add_argument("--out", help="output dir (default out/excerpts)")
    ex.set_defaults(fn=cmd_excerpts)

    at = sub.add_parser("atlas", help="The world of 1909: an interactive atlas of a build's main1909 train corpus")
    at.add_argument("--train", help="the build's train.jsonl (default: data build v1.4.2, read-only)")
    at.add_argument("--works", help="the build's works.parquet, for titles (default: next to --train)")
    at.add_argument("--eval-src", help="eval's src/ (mtselect descriptors, read-only; default: the eval lane's tree)")
    at.add_argument("--soundfont", default="MuseScore_General", help="piano samples' SoundFont (default the panel's)")
    at.add_argument("--no-mei", action="store_true", help="skip engraving the scores (click shows the ABC only)")
    at.add_argument("--page-only", action="store_true", help="rewrite the page from the cached layout (no samples, no MEI)")
    at.add_argument("--public", action="store_true",
                    help="public build (default out/atlas-public): scores, ABC and sound only for open-licence pieces; "
                         "the others as metadata + a link to the original source. Reuses the private build's layout "
                         "and scores (--private-from)")
    at.add_argument("--private-from", help="the private atlas build to filter (default out/atlas)")
    at.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    at.add_argument("--out", help="output dir (default out/atlas)")
    at.set_defaults(fn=cmd_atlas)

    hm = sub.add_parser("home", help="the musictheory home page: Listen, Explore, Experiment (site/home.json)")
    hm.add_argument("--out", help="output (default out/index.html; links are relative to it)")
    hm.add_argument("--root", action="append", default=[],
                    help="a site root in which to look for each page (repeatable; default the --out folder)")
    hm.add_argument("--thumbs", help="thumbnail folder (default <out folder>/home/thumbs; made by tools/thumbs.mjs)")
    hm.add_argument("--jobs-out", help="write the thumbnail job list (key, href) as JSON here and stop")
    hm.set_defaults(fn=cmd_home)

    si = sub.add_parser("site", help="the public site tree (home, public atlas, open showcase) + public-build.json")
    si.add_argument("--public", action="store_true", required=True, help="the only mode: a tree the release export may publish")
    si.add_argument("--out", help="output dir (default out-public)")
    si.add_argument("--private-atlas", help="the private atlas build to filter (default out/atlas)")
    si.add_argument("--with-model-samples", action="store_true",
                    help="also copy the other model-output pages (story, pools, preview, progress, v2) under model-samples/")
    si.add_argument("--model-from", action="append", default=[], help="built trees to copy model pages from (repeatable)")
    si.add_argument("--model-samples", choices=["phase-one", "none"], default="phase-one",
                    help="the showcase's after-1909 panel: the ten phase-one samples (default; owner 2026-11-24) or none")
    si.add_argument("--no-story", action="store_true", help="leave out the phase-one results story (story/)")
    si.add_argument("--samples-run", help="the phase-one arm A seed 0 run (default: the model lane's "
                    "runs/gen-v1.4.2-main1909-A-s0); its first ten by sample_id")
    si.add_argument("--thumbs-from", help="home page thumbnails to reuse (default out/home/thumbs)")
    si.set_defaults(fn=cmd_site)

    xf = sub.add_parser("xray-frame", help="a showtime X-ray job as an sm-xray frame page (design spec 3.5, section 12)")
    xf.add_argument("--job", required=True, help="the showtime job dir (xray.json, showtime.json, media/clip.*, xray/verify.json)")
    xf.add_argument("--out", required=True, help="output dir: writes OUT/ID/frame.html, the clip, the poster, xray-spec.json")
    xf.add_argument("--id", required=True, help="the X-ray's id (lower-case, hyphens)")
    xf.add_argument("--era", type=int, default=5, help="the era world (0-5) for the drawing's paper, ink and accent")
    xf.add_argument("--night", action="store_true", help="the night ground and star ink (Experiment)")
    xf.add_argument("--mechanism", help="a library mechanism by name when the job has no mechanism.js")
    xf.add_argument("--poster", help="a poster image (<= 150 KB)")
    xf.add_argument("--showtime", help="the vendored showtime skill dir (default: third_party/showtime@2efdb115bec3)")
    xf.add_argument("--allow-unverified", action="store_true", help="development only: no passing receipt (the page says so)")
    xf.set_defaults(fn=cmd_xray_frame)
    lf = sub.add_parser("livefig-frame", help="a showtime live figure (scene.js) as an sm-livefig frame page (design spec 3.5, section 12)")
    lf.add_argument("--scene", required=True, help="the scene file (var SCENE = {...})")
    lf.add_argument("--out", required=True, help="output dir: writes OUT/ID/frame.html and livefig-spec.json")
    lf.add_argument("--id", required=True, help="the figure's id (lower-case, hyphens)")
    lf.add_argument("--era", type=int, default=5, help="the era world (0-5) for the figure's paper, ink and accent")
    lf.add_argument("--night", action="store_true", help="the night ground and star ink (Experiment); adds the 'model' tone")
    lf.add_argument("--showtime", help="the vendored showtime skill dir (default: third_party/showtime@2efdb115bec3)")
    lf.set_defaults(fn=cmd_livefig_frame)
    mo = sub.add_parser("modules", help="package the shared listening modules (ListeningGuide) and an optional demo page")
    mo.add_argument("--out", help="output dir (default out/modules)")
    mo.add_argument("--demo", help="a course chapter dir (with specs/ and media/) to build a demo page from")
    mo.add_argument("--check", nargs="+", metavar="SPECS", help="check course specs folders for the Band A fields (score_kind, form_label, chord jobs) and exit")
    mo.set_defaults(fn=cmd_modules)

    isp = sub.add_parser("instrument-samples", help="per-key instrument samples for the InstrumentExplorer module")
    isp.add_argument("--spec", help="an instrument-explorer/1 JSON: render each instrument's range and demo pitches")
    isp.add_argument("--programs", help="comma-separated GM programs (instead of --spec), whole MIDI range 21-108")
    isp.add_argument("--drums", action="store_true", help="with --programs: also the GM percussion keys")
    isp.add_argument("--soundfont", default="MuseScore_General")
    isp.add_argument("--js", action="store_true",
                     help="script files (chunked base64) instead of .mp3, for pages opened from disk; never for a public build")
    isp.add_argument("--out", required=True, help="the samples folder (e.g. <chapter>/samples)")
    isp.set_defaults(fn=cmd_instrument_samples)

    pc = sub.add_parser("panel-collect", help="merge returned panel answer files with the key into a CSV")
    pc.add_argument("answers", nargs="+")
    pc.add_argument("--key", required=True)
    pc.add_argument("--out", required=True)
    pc.set_defaults(fn=cmd_panel_collect)

    c = sub.add_parser("compare", help="two scores side by side (e.g. a corpus piece and a generated sample)")
    c.add_argument("left")
    c.add_argument("right")
    c.add_argument("--meta-left")
    c.add_argument("--meta-right")
    site_args(c, "site text: compare_title, compare_lede, banner")
    common(c)
    c.set_defaults(fn=cmd_compare)

    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
