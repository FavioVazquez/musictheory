"""Write <tree>/build-manifest.json for a studio public build: every file under the tree (except the manifest itself)
with its sha256, and the build's git sha, git_clean and time from its public-build.json (release reads `files`,
`git_sha`/`git` and `git_clean`; the manifest is checked, not published).  usage: python -I tools/build_manifest.py TREE (run after `studio site --public`; director 2026-11-27, for release's final export)"""
import hashlib
import json
import sys
from pathlib import Path

tree = Path(sys.argv[1]).resolve()
pb = json.loads((tree / "public-build.json").read_text(encoding="utf-8"))
files = {}
for f in sorted(tree.rglob("*")):
    if f.is_file() and not f.is_symlink() and f.name != "build-manifest.json":
        h = hashlib.sha256()
        with f.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        files[f.relative_to(tree).as_posix()] = h.hexdigest()
links = [f.relative_to(tree).as_posix() for f in tree.rglob("*") if f.is_symlink()]
if links:
    raise SystemExit(f"symlinks in the tree (a public build has none): {links[:5]}")
out = {"builder": "studio site --public", "git_sha": pb.get("git"), "git_clean": pb.get("git_clean"),
       "built": pb.get("built"), "n_files": len(files), "files": files}
(tree / "build-manifest.json").write_text(json.dumps(out, indent=1, sort_keys=False) + "\n", encoding="utf-8")
print(f"wrote {tree / 'build-manifest.json'}: {len(files)} files, git {str(pb.get('git'))[:12]} clean {pb.get('git_clean')}")
