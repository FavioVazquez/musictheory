#!/usr/bin/env bash
# fetch_hf.sh ORG/REPO REVISION DEST_DIR [PATH_PREFIX_REGEX]
# Downloads every file of a Hugging Face dataset at a pinned revision through the HF mirror
# (sandboxed route), resumable (curl -C -), with retries, then writes DEST_DIR/SHA256SUMS and FILES.json.
# Re-running skips files already listed in SHA256SUMS.
set -euo pipefail
[ "$#" -ge 3 ] || { echo "usage: $0 ORG/REPO REVISION DEST_DIR [PATH_REGEX]" >&2; exit 2; }
repo="$1"; rev="$2"; dest="$3"; rx="${4:-.}"
M="https://huggingface.co"
mkdir -p "$dest"
curl -sS --retry 5 --max-time 120 "$M/api/datasets/$repo" -o "$dest/API.json"
head_sha=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1])).get("sha",""))' "$dest/API.json")
[ "$head_sha" = "$rev" ] || echo "WARNING: $repo head is $head_sha, pinned $rev (files fetched at the pinned revision)" >&2
mapfile -t files < <(python3 -I -c 'import json,sys,re; j=json.load(open(sys.argv[1])); [print(s["rfilename"]) for s in j["siblings"] if re.search(sys.argv[2], s["rfilename"])]' "$dest/API.json" "$rx")
echo "$repo@$rev: ${#files[@]} files" >&2
touch "$dest/SHA256SUMS"
for f in "${files[@]}"; do
  out="$dest/$f"
  if grep -qF "  $f" "$dest/SHA256SUMS"; then continue; fi
  mkdir -p "$(dirname "$out")"
  ok=0
  for attempt in 1 2 3 4 5 6 7 8; do
    # -f: an HTTP error (the mirror answers upstream timeouts with a 404 JSON body) must not become the file
    if curl -f -sS -L -C - --retry 3 --retry-delay 10 --connect-timeout 60 --max-time 3600 \
         -o "$out.part" "$M/datasets/$repo/resolve/$rev/$f"; then
      case "$f" in
        *.parquet) if [ "$(head -c 4 "$out.part")" = "PAR1" ] && [ "$(tail -c 4 "$out.part")" = "PAR1" ]; then ok=1; break; fi
                   echo "not a parquet file (bad magic), refetching: $f" >&2; rm -f "$out.part" ;;
        *) ok=1; break ;;
      esac
    else
      rm -f "$out.part"
    fi
    echo "retry $attempt: $f" >&2; sleep $((attempt * 15))
  done
  [ "$ok" = 1 ] || { echo "FAILED: $f" >&2; continue; }
  mv "$out.part" "$out"
  (cd "$dest" && sha256sum "$f" >> SHA256SUMS)
  echo "ok $(du -h "$out" | cut -f1) $f" >&2
done
echo "done $repo: $(wc -l < "$dest/SHA256SUMS") of ${#files[@]} files checksummed" >&2
