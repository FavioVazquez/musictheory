#!/usr/bin/env bash
# The public build: course/out-public (English, /listen/) and course/out-public-es (Spanish, /es/listen/), the course trees release exports (director, 2026-11-24). It is built from
# the committed tree alone: the script refuses while any tracked file under course/ differs from HEAD, builds from a
# `git archive` of HEAD (never from the working files), and writes out-public/build-manifest.json with the git sha,
# git_clean true, the studio modules' sha and every shipped file's sha256 (files {path: sha256}, the studio's shape). course/out stays the working folder for drafts and checks.
#   bash course/scripts/build-public.sh            (chapters: every committed chapter.json, or $COURSE_CHAPTERS)
# Needs: course/.venv, work/ (studio modules in work/modules with work/modules/STUDIO_SHA, explorer samples, demo and
# render caches), and the SoundFont (COURSE_SF, default: the studio worktree's MuseScore_General.sf2).
#   PUB_DIR=course/work/pub-<sha> bash ...   (director and release 2026-11-29: every candidate pair goes into a NEW folder,
#   PUB_DIR/en and PUB_DIR/es, so a tree release has mounted never changes under it; refuses if either exists. The
#   default course/out-public* is replaced only with PUB_REPLACE=1, i.e. with release's OK: the 083ad74 build replaced
#   the 5964a9e pair release had mounted for an export.)
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [ -n "${PUB_DIR:-}" ]; then
  mkdir -p "$PUB_DIR"; PUB_DIR="$(cd "$PUB_DIR" && pwd)"; out="$PUB_DIR/en"; out_es="$PUB_DIR/es"
  if [ -e "$out" ] || [ -e "$out_es" ]; then echo "build-public: refusing: $out or $out_es exists (a new pair goes into a new PUB_DIR)" >&2; exit 2; fi
else
  out="$here/out-public"; out_es="$here/out-public-es"
  if { [ -e "$out" ] || [ -e "$out_es" ]; } && [ "${PUB_REPLACE:-}" != 1 ]; then
    echo "build-public: refusing: course/out-public* exists and release may have it mounted; build into PUB_DIR=<new folder>, or set PUB_REPLACE=1 once release says the swap is OK" >&2; exit 2
  fi
fi
repo="$(git -C "$here" rev-parse --show-toplevel)"
if [ -n "$(git -C "$repo" status --porcelain --untracked-files=no -- course)" ]; then
  echo "build-public: refusing: tracked files under course/ have uncommitted changes:" >&2
  git -C "$repo" status --short --untracked-files=no -- course >&2
  exit 2
fi
# Q-TODO (director 2026-11-28): no to-do mark in a tracked course file (the course is published); the working tree equals HEAD here
if ! td=$("$here/.venv/bin/python" "$here/scripts/check-todo.py" 2>&1); then
  grep -v '^ok' <<< "$td" >&2
  echo "build-public: to-do marks in tracked course files (above)" >&2
  exit 11
fi
# BUILD_REF (director 2026-11-29): build from another commit than HEAD, e.g. main's after the director merges the lanes
ref="${BUILD_REF:-HEAD}"
sha="$(git -C "$repo" rev-parse "$ref")"
# the build reads the working tree's SOURCES.csv: it must be the ref's
if ! git -C "$repo" diff --quiet "$sha" -- course/assets/SOURCES.csv; then
  echo "build-public: course/assets/SOURCES.csv differs from $ref (${sha:0:12}): refusing" >&2; exit 2
fi
studio_sha="$(cat "$here/work/modules/STUDIO_SHA" 2>/dev/null || true)"
[ -n "$studio_sha" ] || { echo "build-public: work/modules/STUDIO_SHA missing (the studio commit the modules were packaged from)" >&2; exit 2; }
chapters="${COURSE_CHAPTERS:-$(git -C "$repo" ls-tree -r --name-only "$sha" -- course/content | grep -E '^course/content/[^/]+/chapter.json$' | sed -E 's|course/content/([^/]+)/chapter.json|\1|' | grep -v '^_' | paste -sd, -)}"
export COURSE_SF="${COURSE_SF:-$repo/studio/soundfonts/MuseScore_General.sf2}"   # set COURSE_SF where the SoundFont lives
[ -f "$COURSE_SF" ] || { echo "build-public: SoundFont not found: $COURSE_SF (set COURSE_SF)" >&2; exit 2; }
tmp="${TMPDIR:?}/course-public-src"
rm -rf "$tmp"; mkdir -p "$tmp"
git -C "$repo" archive "$sha" course/src course/content course/scripts course/i18n | tar -x -C "$tmp"   # i18n: the chrome strings and the translations
for l in assets work; do ln -s "$here/$l" "$tmp/course/$l"; done
rel="${RELEASE_DIR:-$repo/release}"; [ -e "$rel" ] && ln -s "$rel" "$tmp/release"
# READING=off (director 2026-11-29): the flag-off fallback pair, from the same commit as the final pair. Only the archived
# tree's content/course.json changes ("reading": false; the manifest records it under "overrides"), so no page, door or
# link of the track is built; Q-NOREAD (scripts/check-noreading.py) gates both trees on it
case "${READING:-}" in
  "") ;;
  off) python3 -I -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d["reading"]=False; open(p,"w").write(json.dumps(d, ensure_ascii=False, indent=1)+"\n")' "$tmp/course/content/course.json" ;;
  *) echo "build-public: READING is off or unset, not ${READING}" >&2; exit 2 ;;
esac
# out (and out_es below) are set at the top: PUB_DIR or course/out-public*
rm -rf "$out.new"; mkdir -p "$out.new"
export COURSE_OUT="$out.new" COURSE_CHAPTERS="$chapters" PYTHONPATH=src
cd "$tmp/course"
# chapters that play or draw another chapter's record (ch:SLUG/TRACK, chapter 13) build last: they read the others' data.js
own=(); borrow=()
for s in ${chapters//,/ }; do
  if grep -q 'ch:[a-z0-9-]*/' "content/$s/text.md" 2>/dev/null; then borrow+=("$s"); else own+=("$s"); fi
done
for s in "${own[@]}" "${borrow[@]}"; do
  echo "== $s"
  nice -n 10 "$here/.venv/bin/python" -m course.build "$s" | grep -E "loudness|wrote" || true
done
nice -n 10 "$here/.venv/bin/python" -m course.build --index | tail -1
if ! git -C "$repo" diff --quiet -- course/assets/SOURCES.csv; then
  echo "build-public: the build changed assets/SOURCES.csv (rows not committed): restoring it and stopping" >&2
  git -C "$repo" checkout -- course/assets/SOURCES.csv
  exit 3
fi
if ! shipped=$("$here/.venv/bin/python" scripts/check-shipped.py "$out.new"); then   # Q-SHIPPED: no media file without its row
  grep -v '^ok' <<< "$shipped" >&2
  echo "build-public: shipped media without a SOURCES.csv row (above): out-public left as it was" >&2
  exit 4
fi
# Q-HREF (director 2026-12-03): every link reads as the address it was written from (a json.dumps'd href shipped
# Fa\u00edlde, which a browser opens as Fa/u00edlde): scripts/check-hrefs.py, its unit case and the tree
if ! hr=$("$here/.venv/bin/python" scripts/check-hrefs.py "$out.new" 2>&1); then
  grep -v '^ok' <<< "$hr" | head -20 >&2; echo "build-public: Q-HREF (above): out-public left as it was" >&2; exit 17
fi
# the recording gate (TEACHING.md "Recordings"; director 2026-11-27: a gate FAIL without an owner exception is a hard fail)
if ! gate=$("$here/.venv/bin/python" scripts/check-gate.py "$out.new" ${chapters//,/ } 2>&1); then
  grep -E '^FAIL|^gate' <<< "$gate" >&2
  echo "build-public: a recording fails the gate with no owner exception (above): out-public left as it was" >&2
  exit 5
fi
# Q-PROCESS (design CH7-B; director 2026-11-27): no working note or check-only field in a shipped page or data file
if ! proc=$("$here/.venv/bin/python" scripts/check-process.py "$out.new" ${chapters//,/ } 2>&1); then
  grep -v '^ok' <<< "$proc" >&2
  echo "build-public: working notes in the built pages or data (above): out-public left as it was" >&2
  exit 6
fi
# Q-PROCESSED (director 2026-11-27): every processed recording names its method and parameters, original kept beside it
if ! pr=$("$here/.venv/bin/python" scripts/check-processed.py 2>&1); then
  grep -v '^ok' <<< "$pr" >&2
  echo "build-public: a processed recording without its method or its original (above): out-public left as it was" >&2
  exit 7
fi
# Q-PROCTAG (director 2026-11-28): every use of a processed recording shows its processing where it plays
if ! pt=$("$here/.venv/bin/python" scripts/check-proctag.py "$out.new" ${chapters//,/ } 2>&1); then
  grep -v '^ok' <<< "$pt" >&2
  echo "build-public: a processed recording plays without its tag (above): out-public left as it was" >&2
  exit 8
fi
manifest() {   # the studio's manifest shape (director 2026-11-27): files {path: sha256} plus git_sha, git_clean and built
python3 -I - "$1" "$sha" "$studio_sha" "$chapters" "$2" <<'PY'
import datetime, hashlib, json, os, sys
from pathlib import Path
root, sha, studio, chapters, site = Path(sys.argv[1]), *sys.argv[2:6]
files = {}
for f in sorted(p for p in root.rglob("*") if p.is_file() and p.name != "build-manifest.json"):
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    files[f.relative_to(root).as_posix()] = h.hexdigest()
json.dump({"builder": "course scripts/build-public.sh", "site": site, "git_sha": sha, "git_clean": True,
           "source": f"git archive {sha}", "studio_modules_sha": studio, "chapters": chapters.split(","),
           "built": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "reading": bool(json.load(open("content/course.json")).get("reading")),   # the track's flag as built
           **({"overrides": ["content/course.json: reading false (READING=off)"]} if os.environ.get("READING") == "off" else {}),
           "n_files": len(files), "files": files},
          open(root / "build-manifest.json", "w"), indent=1)
PY
}
# Q-STEMS (director 2026-11-29): no shipped score with crossed stems; studio's own engrave.stem_problems (STUDIO: a studio
# checkout with it, d3660d3 or later)
if ! st=$(bash "$here/scripts/check-stems.sh" "$out.new" "${STUDIO:-$repo/studio}" 2>&1); then
  tail -12 <<< "$st" >&2; echo "build-public: crossed stems, or no studio to check them (above; set STUDIO): out-public left as it was" >&2; exit 14
fi
manifest "$out.new" course
rm -rf "$out.old"; [ -d "$out" ] && mv "$out" "$out.old"; mv "$out.new" "$out"; rm -rf "$out.old"
echo "build-public: $out from ${sha:0:12} (studio modules ${studio_sha:0:12})"

# the Spanish tree (director 2026-11-28: an English and a Spanish version of every page; release 04602ab mounts
# course/out-public-es at /es/listen/). Same chapters and order, the content and chrome in Spanish (course/i18n/es);
# it keeps only its own pages, data and specs and points at the English tree for every shared file (scripts/es-share.py)
: "${out_es:?}"
rm -rf "$out_es.new"; mkdir -p "$out_es.new"
export COURSE_OUT="$out_es.new" COURSE_LANG=es
for s in "${own[@]}" "${borrow[@]}"; do
  echo "== es $s"
  nice -n 10 "$here/.venv/bin/python" -m course.build "$s" | grep -E "loudness|wrote" || true
done
nice -n 10 "$here/.venv/bin/python" -m course.build --index | tail -1
unset COURSE_LANG
if ! git -C "$repo" diff --quiet -- course/assets/SOURCES.csv; then
  echo "build-public: the Spanish build changed assets/SOURCES.csv: restoring it and stopping (out-public-es left as it was)" >&2
  git -C "$repo" checkout -- course/assets/SOURCES.csv
  exit 3
fi
if ! proc=$("$here/.venv/bin/python" scripts/check-process.py "$out_es.new" ${chapters//,/ } 2>&1); then
  grep -v '^ok' <<< "$proc" >&2; echo "build-public: working notes in the Spanish pages (above): out-public-es left as it was" >&2; exit 6
fi
if ! pt=$("$here/.venv/bin/python" scripts/check-proctag.py "$out_es.new" ${chapters//,/ } --lang es 2>&1); then
  grep -v '^ok' <<< "$pt" >&2; echo "build-public: a processed recording plays without its tag in Spanish (above): out-public-es left as it was" >&2; exit 8
fi
if ! sh_=$("$here/.venv/bin/python" scripts/es-share.py "$out" "$out_es.new" 2>&1); then
  grep -v '^ok' <<< "$sh_" >&2; echo "build-public: the Spanish tree cannot share the English files (above): out-public-es left as it was" >&2; exit 9
fi
if ! i18=$("$here/.venv/bin/python" scripts/check-i18n.py "$out" "$out_es.new" 2>&1); then   # Q-I18N
  grep -v '^ok' <<< "$i18" | head -40 >&2; echo "build-public: Q-I18N (above): out-public-es left as it was" >&2; exit 10
fi
if ! hr=$("$here/.venv/bin/python" scripts/check-hrefs.py "$out_es.new" 2>&1); then   # Q-HREF, the Spanish tree
  grep -v '^ok' <<< "$hr" | head -20 >&2; echo "build-public: Q-HREF (above): out-public-es left as it was" >&2; exit 17
fi
# Q-STAVES (director 2026-11-29): no Spanish score shows an English staff name ("Violin 1" on the Spanish K. 525)
if ! stv=$(python3 -I "$here/scripts/check-staves.py" "$out_es.new" "$out" 2>&1); then
  grep -v '^ok' <<< "$stv" | head -20 >&2; echo "build-public: English staff names on Spanish scores (above): out-public-es left as it was" >&2; exit 15
fi
# Spanish prose (director 2026-11-29): i18n-es's gate fails a Spanish page that shows English prose (course review M-R2:
# the reading lessons' blocks fell back to English); its tool lives in the i18n-es worktree (I18N_ES_TOOL to override)
es_tool="${I18N_ES_TOOL:-$repo/i18n/tools/check_es_pages.py}"
[ -f "$es_tool" ] || { echo "build-public: i18n-es's check_es_pages.py not found at $es_tool (set I18N_ES_TOOL)" >&2; exit 12; }
if ! esp=$(python3 -I "$es_tool" "$out_es.new" 2>&1); then
  tail -20 <<< "$esp" >&2; echo "build-public: English prose on Spanish pages (above): out-public-es left as it was" >&2; exit 12
fi
# Q-NOREAD (READING=off): nothing of the track in either tree
if [ "${READING:-}" = off ] && ! nr=$(python3 -I "$here/scripts/check-noreading.py" "$out" "$out_es.new" 2>&1); then
  grep -v '^ok' <<< "$nr" | head -20 >&2; echo "build-public: the Reading music track reached a flag-off tree (above): out-public-es left as it was" >&2; exit 16
fi
# R-HELD (director 2026-11-29): with the Reading music track on, no page, file or reference of a held lesson in either tree
if "$here/.venv/bin/python" -I -c "import json,sys; sys.exit(0 if json.load(open('content/course.json')).get('reading') else 1)"; then
  [ -f scripts/check-reading.py ] || { echo "build-public: the reading flag is on but scripts/check-reading.py is missing" >&2; exit 13; }
  for t in "$out" "$out_es.new"; do
    if ! rh=$(python3 -I scripts/check-reading.py --out "$t" 2>&1); then
      tail -20 <<< "$rh" >&2; echo "build-public: a held reading lesson reached $t (above): out-public-es left as it was" >&2; exit 13
    fi
  done
fi
manifest "$out_es.new" course-es
rm -rf "$out_es.old"; [ -d "$out_es" ] && mv "$out_es" "$out_es.old"; mv "$out_es.new" "$out_es"; rm -rf "$out_es.old"
echo "build-public: $out_es from ${sha:0:12}"
# READING-PAIR.json (studio, 2026-12-03): a pair built with the Reading music track on leaves a pointer in this worktree's
# work/ for studio/tests/test_reading_highlight.py: {"en", "es", "sha" (40 chars, = en/build-manifest.json git_sha),
# "built" (ISO UTC end time)}. Written last, after both trees passed every gate, via temp + mv; a -noreading pair writes none.
if [ -f "$out/reading/index.html" ] && "$here/.venv/bin/python" -I -c "import json,sys; sys.exit(0 if json.load(open('content/course.json')).get('reading') else 1)"; then
  python3 -I - "$here/work/READING-PAIR.json" "$out" "$out_es" "$sha" <<'PY'
import json, os, sys, time
dst, en, es, sha = sys.argv[1:5]
assert len(sha) == 40 and json.load(open(os.path.join(en, "build-manifest.json")))["git_sha"] == sha, "manifest sha differs"
tmp = f"{dst}.tmp.{os.getpid()}"
with open(tmp, "w") as f:
    json.dump({"en": en, "es": es, "sha": sha, "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, f, indent=1)
    f.write("\n")
os.replace(tmp, dst)
print("build-public: wrote", dst)
PY
fi
