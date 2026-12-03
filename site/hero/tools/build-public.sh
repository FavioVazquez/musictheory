#!/usr/bin/env bash
# The hero's public build, from a commit (release lane, 2026-11-26: the export takes only a git_clean build with a
# recorded commit). `git archive <sha>` of site/hero goes into an empty folder, the git-ignored public inputs (the line's
# data, audio, fonts, materials) are copied in, then `vite build` and the CSS inlining (npm run build). The build writes
# dist/build-manifest.json: git <sha>, git_clean true, built_at, node, the public inputs' sha256, and every shipped
# file's sha256 (files {path: sha256} and n_files, the studio's and course's shape: release copies the tree by it).
# No dot path ships (release's export guard, 2026-11-29): the public inputs are copied without them (a harness
# .claude/.cc-writes folder had sat in public/data since 11-27 and reached every dist as data/.claude), and a dot path
# left in dist stops the build.
#   bash tools/build-public.sh <sha> [out dir]      (default: .work/public-<sha12>; the folder must not exist yet)
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
export PATH="$HOME/.local/share/fnm/node-versions/v22.22.2/installation/bin:$PATH"
[ $# -ge 1 ] || { echo "usage: build-public.sh <sha> [out dir]" >&2; exit 2; }
sha="$(git -C "$here" rev-parse --verify --quiet "$1^{commit}")" || { echo "build-public.sh: no commit $1" >&2; exit 1; }
out="${2:-$here/.work/public-${sha:0:12}}"
[ -e "$out" ] && { echo "build-public.sh: $out exists; remove it first (the archive goes into an empty folder)" >&2; exit 1; }
mkdir -p "$out"
(cd "$here" && git archive "$sha" .) | tar -x -C "$out"
printf '%s\n' "$sha" > "$out/.archive-sha"   # read by vite.config.js: this folder is that commit's archive
ln -sfn "$here/node_modules" "$out/node_modules"
for d in data audio fonts materials; do tar -C "$here/public" --exclude='.*' -cf - "$d" | tar -x -C "$out/public"; done
# both pages are written from src/page.html and the tables (tools/i18n-html.mjs): a page out of date stops the build
[ ! -f "$out/tools/i18n-html.mjs" ] || (cd "$out" && node tools/i18n-html.mjs --check) || { echo "build-public.sh: index.html or es/index.html is out of date at $sha" >&2; exit 1; }
rc=0; log="$(cd "$out" && npx vite build --logLevel warn 2>&1)" || rc=$?
grep -v "didn't resolve at build time" <<< "$log" | grep -v '^$' || true   # the fonts are resolved at runtime, as designed
[ "$rc" -eq 0 ] || { echo "build-public.sh: vite build failed (rc $rc)" >&2; exit "$rc"; }
(cd "$out" && node tools/inline-css.mjs > /dev/null)
# no absolute path of this box, and no file over 10 MB, in what ships (release contract; a3e04e5's sky-model.json held one)
bad="$(grep -rlE '/home/[a-z]|/Users/[A-Za-z]|file://' "$out/dist" --include='*.html' --include='*.js' --include='*.json' --include='*.css' --include='*.txt' 2>/dev/null || true)"
[ -z "$bad" ] || { echo "build-public.sh: an absolute path or file:// in: $bad" >&2; exit 1; }
big="$(find "$out/dist" -type f -size +10M)"
[ -z "$big" ] || { echo "build-public.sh: over 10 MB: $big" >&2; exit 1; }
m="$out/dist/build-manifest.json"
[ -s "$m" ] || { echo "build-public.sh: no $m" >&2; exit 1; }
python3 -I -c "import json,sys; m=json.load(open(sys.argv[1])); assert m['git']==sys.argv[2] and m['git_clean'] is True, m" "$m" "$sha"
dots="$(find "$out/dist" -mindepth 1 -name '.*')"
[ -z "$dots" ] || { echo "build-public.sh: a dot path in dist (release's export refuses it): $dots" >&2; exit 1; }
# every file but the manifest itself, with its sha256, added last (after the CSS inlining rewrote the pages)
python3 -I - "$m" <<'PY'
import hashlib, json, sys
from pathlib import Path
m = Path(sys.argv[1]); root = m.parent; doc = json.loads(m.read_text())
files = {f.relative_to(root).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
         for f in sorted(root.rglob("*"), key=lambda q: q.relative_to(root).as_posix().encode()) if f.is_file() and f != m}
doc.update(n_files=len(files), files=files)
m.write_text(json.dumps(doc, indent=1) + "\n")
PY
echo "built $out/dist"; python3 -I -c "import json,sys; m=json.load(open(sys.argv[1])); m['files']=str(len(m['files']))+' files'; print(json.dumps(m, indent=1))" "$m"
