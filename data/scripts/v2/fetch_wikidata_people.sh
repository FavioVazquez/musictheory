#!/usr/bin/env bash
# v2 frame (a): Wikidata humans with a musical occupation (composer, songwriter, musician, pianist, organist, conductor,
# violinist): item, birth, death, labels/aliases in 14 European languages. Used to date PDMX composers by the v1.4.2
# death-year upper bound and to detect ambiguous names (any later namesake => excluded). Sandbox off. Resumable.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=raw/wikidata/2026-11-23
mkdir -p "$out"
occ="wd:Q36834 wd:Q753110 wd:Q639669 wd:Q486748 wd:Q765778 wd:Q158852 wd:Q1259917"
langs='"en","de","fr","it","es","pt","nl","pl","cs","sv","da","no","hu","ca"'
slices="-3000:1500 1500:1600 1600:1700 1700:1750 1750:1780 1780:1800 1800:1820 1820:1840 1840:1860 1860:1870 1870:1880 1880:1890 1890:1900"
for y in $(seq 1900 5 2025); do slices="$slices $y:$((y+5))"; done
slices="$slices nobirth"
for s in $slices; do
  f="$out/people.$s.csv"
  [ -s "$f" ] && continue
  if [ "$s" = nobirth ]; then
    flt='FILTER NOT EXISTS { ?p wdt:P569 ?b0 } OPTIONAL { ?p wdt:P569 ?b }'
  else
    a=${s%%:*}; z=${s##*:}
    flt="?p wdt:P569 ?b . FILTER(YEAR(?b) >= $a && YEAR(?b) < $z)"
  fi
  q="SELECT ?p ?b ?d ?l WHERE { VALUES ?o { $occ } ?p wdt:P106 ?o ; wdt:P31 wd:Q5 . $flt OPTIONAL { ?p wdt:P570 ?d } { ?p rdfs:label ?l } UNION { ?p skos:altLabel ?l } FILTER(LANG(?l) IN ($langs)) }"
  for try in 1 2 3 4 5 6 7 8; do
    code=$(curl -sS --max-time 300 -A 'musictheory-research-client/0.1 (research; generic)' -H 'Accept: text/csv' \
      -D "$f.hdr" --data-urlencode "query=$q" -o "$f.part" -w '%{http_code}' https://query.wikidata.org/sparql || echo 000)
    [ "$code" = 200 ] && break
    ra=$(grep -i '^retry-after:' "$f.hdr" 2>/dev/null | tr -dc '0-9' || true)
    w=${ra:-$((try * 60))}; [ "$w" -lt 30 ] && w=30
    echo "$s HTTP $code retry $try, waiting ${w}s" >&2; sleep "$w"
  done
  rm -f "$f.hdr"
  [ "$code" = 200 ] || { echo "FAILED slice $s" >&2; continue; }
  mv "$f.part" "$f"; echo "$s $(wc -l < "$f")"; sleep 15
done
(cd "$out" && sha256sum people.*.csv > SHA256SUMS)
echo ALL DONE
