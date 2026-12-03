#!/usr/bin/env bash
# fetch-sources.sh: download the showcase scores that are not in music21's corpus into studio/sources/raw/
# (git-ignored), checked against pinned sha256 sums. Public hosts: run with the sandbox off.
#   Mutopia Project (public domain): Sousa, The Stars and Stripes Forever (John Church, 1897 edition), piano;
#                                    Joplin, Solace (1909), piano; Joplin, Maple Leaf Rag (Mutopia no. 23,
#                                    "Reproduction of original edition (1899)"), piano. The studio reads the
#                                    LilyPond sources (studio.lily) and checks them against Mutopia's MIDI.
#   Mutopia Project (CC BY-SA 3.0): Monteverdi, T'amo mia vita, SV 104 (Book 5, 1605), typeset by Bjoern Sothmann
#                                    from the Venice 1608 reprint (Mutopia no. 1772); read from its LilyPond source.
#   Marcus Brinkmann, Slave Songs of the United States, Digital Edition 2007 (CC BY-SA 2.0+), LilyPond sources
#   via the Wayback Machine; showcase/scores/roll-jordan-roll.abc is transcribed from its 001.ly.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
raw="$root/sources/raw"

# dir|file|url|sha256
items=(
  "mutopia-sousa-stars|TheStarsAndStripesForever.mid|https://www.mutopiaproject.org/ftp/SousaJP/TheStarsAndStripesForever/TheStarsAndStripesForever.mid|73e75e76c0708dbec4697ab61438b5c63ca3b5c1a56de59f1f5ab0478fd3b274"
  "mutopia-sousa-stars|TheStarsAndStripesForever.ly|https://www.mutopiaproject.org/ftp/SousaJP/TheStarsAndStripesForever/TheStarsAndStripesForever.ly|ad02c5baeed1622b3bdac3b8e2f71fdf0a63dc56ab58c230b90de80b6915e8e9"
  "mutopia-joplin-solace|solace.mid|https://www.mutopiaproject.org/ftp/JoplinS/solace/solace.mid|21ef2b529c4cb2bf095cdeda1deed7642f31dfb08b853d6022b0269346367f67"
  "mutopia-joplin-solace|solace-lys.zip|https://www.mutopiaproject.org/ftp/JoplinS/solace/solace-lys.zip|30eb1868bc8bc6e238f25f406f304466ac8d31b3044ec6a1604f4bc15eb4123f"
  "mutopia-joplin-maple|maple.mid|https://www.mutopiaproject.org/ftp/JoplinS/maple/maple.mid|3dd712a85fabd267f5a2cee5cb23af4683408c2f29b8814721844498f1ee4f66"
  "mutopia-joplin-maple|maple.ly|https://www.mutopiaproject.org/ftp/JoplinS/maple/maple.ly|043e9d9207b771658a9afa51e2aa2537c448ecfd602e78ae50110cf3b12209fd"
  "mutopia-monteverdi-tamo|T_Amo_Mia_Vita.ly|https://www.mutopiaproject.org/ftp/MonteverdiC/SV105/T_Amo_Mia_Vita/T_Amo_Mia_Vita.ly|74ecda829eada7a3c22ff4569c0f4b3a17fe83db2b5e27b28a5f769d0ef358c1"
  "mutopia-monteverdi-tamo|T_Amo_Mia_Vita.mid|https://www.mutopiaproject.org/ftp/MonteverdiC/SV105/T_Amo_Mia_Vita/T_Amo_Mia_Vita.mid|e2e23386cf08a6ade449d337f6b28dcb64947e77db5d188f18a28c5326cd7f16"
  "brinkmann-slave-songs|slave-songs-1.0-alpha.tar.gz|https://web.archive.org/web/20120207095417id_/http://www.marcus-brinkmann.de/slave-songs-1.0-alpha.tar.gz|621c5f2743c95529c70a1d544e6a5d2b2dd7c4dab06cb46c66a0e1a5683b6e52"
)

for it in "${items[@]}"; do
  IFS='|' read -r dir name url sum <<<"$it"
  mkdir -p "$raw/$dir"
  f="$raw/$dir/$name"
  if [ -f "$f" ] && [ "$(sha256sum "$f" | cut -d' ' -f1)" = "$sum" ]; then
    echo "ok (cached): $dir/$name"; continue
  fi
  curl -sS -L --fail --max-time 600 -o "$f.part" "$url"
  got=$(sha256sum "$f.part" | cut -d' ' -f1)
  if [ "$got" != "$sum" ]; then
    echo "checksum mismatch for $dir/$name (got $got)" >&2; rm -f "$f.part"; exit 1
  fi
  mv "$f.part" "$f"
  echo "fetched: $dir/$name"
done

# Solace's LilyPond source is a zip of include files: unpack it beside the zip (studio.lily reads lys/solace-lys/).
solace="$raw/mutopia-joplin-solace"
if [ ! -f "$solace/lys/solace-lys/joplin_solace.ly" ]; then
  mkdir -p "$solace/lys"
  python3 -I -c 'import sys, zipfile; z = zipfile.ZipFile(sys.argv[1]); bad = [n for n in z.namelist() if n.startswith("/") or ".." in n]; sys.exit("unsafe path in zip") if bad else z.extractall(sys.argv[2])' "$solace/solace-lys.zip" "$solace/lys"
  echo "unpacked: mutopia-joplin-solace/lys/"
fi
