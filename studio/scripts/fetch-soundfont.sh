#!/usr/bin/env bash
# fetch-soundfont.sh: download the studio's SoundFont(s) into studio/soundfonts/ (git-ignored).
# A SoundFont is instrument samples, not music, so it never touches the corpus.
# Pins (url, sha256, size) copied from showtime (github.com/FavioVazquez/showtime, MIT) skills/showtime/setup/manifest.json.
# raw.githubusercontent.com is a public host: run this with the sandbox off (auto mode approves it).
# Usage: bash studio/scripts/fetch-soundfont.sh [--all|--panel]
#   default: FluidR3Mono only; --all adds GeneralUser GS; --panel fetches only MuseScore_General.sf2, the listening panel's
#   SoundFont (REPORT.md section 6), from Hugging Face (MuScriptor/assets, MIT, pinned commit).
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
dest="$root/soundfonts"
mkdir -p "$dest"

# name|url|sha256|size
core=(
  "FluidR3Mono_GM.sf3|https://raw.githubusercontent.com/musescore/MuseScore/1a4bd0feb9378cd145418dbcb40246980ca1013d/share/sound/FluidR3Mono_GM.sf3|2aacd036d7058d40a371846ef2f5dc5f130d648ab3837fe2626591ba49a71254|23712790"
  "FluidR3Mono_License.md|https://raw.githubusercontent.com/musescore/MuseScore/1a4bd0feb9378cd145418dbcb40246980ca1013d/share/sound/FluidR3Mono_License.md|cf1889febeafd2b0a20c2c82359245524fc7dba29ded336cc3b51e0bcfdc8b84|3355"
)
extra=(
  "GeneralUser-GS.sf2|https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/97049183643d5fc5a9322a69c5b09efb667c6c3a/GeneralUser-GS.sf2|9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe|32319396"
  "GeneralUser-GS_LICENSE.txt|https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/97049183643d5fc5a9322a69c5b09efb667c6c3a/documentation/LICENSE.txt|7b32efefdf95ce38a043799f0659853ddc00fbaa14d8c50f0aca16b9b8b405be|2317"
)
hf="https://huggingface.co/MuScriptor/assets/resolve/61787c700a9b8dfd47fab88b90d3725a02555871"
panel=(
  "MuseScore_General.sf2|$hf/MuseScore_General.sf2|ee51d2c4b1525e70f19a45909c4fd7a2e26d91d115fa89dbf5a6bc413d8b9bf3|215614036"
  "MuseScore_General_README.md|$hf/README.md|2cd21243aacd42cfdf10f77b9c78b49dec309a2a005784a21f1b4b946d32ffd7|5034"
)
items=("${core[@]}")
if [ "${1:-}" = "--all" ]; then items+=("${extra[@]}"); fi
if [ "${1:-}" = "--panel" ]; then items=("${panel[@]}"); fi

for it in "${items[@]}"; do
  IFS='|' read -r name url sum size <<<"$it"
  f="$dest/$name"
  if [ -f "$f" ] && [ "$(sha256sum "$f" | cut -d' ' -f1)" = "$sum" ]; then
    echo "ok (cached): $name"; continue
  fi
  curl -sS -L --fail --max-time 900 -C - -o "$f.part" "$url"
  got=$(sha256sum "$f.part" | cut -d' ' -f1)
  if [ "$got" != "$sum" ] || [ "$(stat -c %s "$f.part")" != "$size" ]; then
    echo "checksum/size mismatch for $name (got $got)" >&2; rm -f "$f.part"; exit 1
  fi
  mv "$f.part" "$f"
  echo "fetched: $name ($size bytes, sha256 ok)"
done
