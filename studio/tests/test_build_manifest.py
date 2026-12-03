"""tools/build_manifest.py: a public build's build-manifest.json lists every file of the tree with its sha256 and carries
the build's git sha and git_clean from public-build.json (release's provenance check reads `files`, `git_sha`, `git_clean`)."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools/build_manifest.py"


def test_every_file_is_listed_with_its_sha256(tmp_path):
    (tmp_path / "public-build.json").write_text(json.dumps({"git": "abc123", "git_clean": True, "built": "2026-11-27T00:00:00Z"}))
    (tmp_path / "story").mkdir()
    (tmp_path / "story" / "index.html").write_bytes(b"<html></html>")
    subprocess.run([sys.executable, "-I", str(TOOL), str(tmp_path)], check=True, capture_output=True)
    m = json.loads((tmp_path / "build-manifest.json").read_text())
    assert m["git_sha"] == "abc123" and m["git_clean"] is True and m["n_files"] == 2
    assert m["files"]["story/index.html"] == hashlib.sha256(b"<html></html>").hexdigest()
    assert "build-manifest.json" not in m["files"]
