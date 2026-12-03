"""A copy of a built light studio page with each card's thumbnail drawings (thumbs/<n>.js) put back into its index, as
a single-file page carries them: for checks that read the drawings from the index rather than the screen (design's
staves-pick.py). The page itself is not changed.   python3 -I tools/inline_thumbs.py PAGE.html OUT.html"""
import base64
import gzip
import json
import sys
from pathlib import Path


def inline(page_: Path) -> str:
    t = page_.read_text(encoding="utf-8")
    head, rest = t.split('id="studio-index">', 1)
    raw, tail = rest.split("</script>", 1)
    idx = json.loads(raw.replace("<\\/", "</"))
    for e in idx.get("pieces") or []:
        src = e.pop("thumb", None)
        if not src:
            continue
        js = (page_.parent / src).read_text(encoding="utf-8")
        th = json.loads(gzip.decompress(base64.b64decode(js.split('"')[1])))
        e["incipit"] = th["incipit"]
        if th.get("incipit_alt"):
            e["incipit_alt"] = th["incipit_alt"]
    data = json.dumps(idx, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'{head}id="studio-index">{data}</script>{tail}'


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(inline(Path(sys.argv[1])), encoding="utf-8")
