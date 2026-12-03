# Build report addenda: v2 corpus, build 10

`BUILD_REPORT.md` is pinned by Amendment 6 (SHA-256 `c02ca2344f49c6801ea6c507cfffc77a090bb5106947d0a0a0350a80e8ab0113`,
data commit `2bf7cc22`) and is never edited again. Disclosures found after the pin are added here, newest last, each
dated. No addendum changes the build. `build/v2/manifest.json` stays SHA-256
`9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b`. They extend section 8 (limitations) of the build
report.

Both entries below were first written into `BUILD_REPORT.md` itself (data commits `a865f2ad` and `573c6b42`,
2026-11-25). That broke its pinned bytes. On 2026-11-26 the director had the file restored and the entries moved here.

## Addendum 1 (2026-11-25 UTC): birth year after death year in 22 records

Build and manifest unchanged (9d5b5100). Source: the model lane's pilot-data audit, director 2026-11-25.

Example: "Les Pigeons Voyageurs Polka", Philippe Stutz (`pdmx:QmPMUKKEc7...`, train): birth 1900, death 1886,
year 1886.

- **Cause.** Wikidata Q95234970 gives the birth as "19th century" (precision 7, stored as 1900). The frame's
  snapshot has no precision field, so the value reads as the year 1900.
- **The record's date is right.** The death date, November 1886, is the normal-rank value with a reference. A
  deprecated 7 November 1893, from GND/BnF, is not in the snapshot. Either value is at or before 1909.
- **Birth is not part of the date rule here.** The rule never reads birth for a composer who died by 1909. Birth enters
  only the born-by-1895 gate of the A4 class (died after 1909), and A4 records are dated by a per-work first
  publication.
- **The other 21 records.** Józef Nowakowski (19 records) and Cesare de Zacharia (1) are dated by a death at or before
  1909 or by `!!!PDT`. Mathieu Gascogne's one record is excluded on other grounds.

No admission rests on a birth year.

## Addendum 2 (2026-11-25 UTC): text val holds near-copies of train documents

Build and manifest unchanged (9d5b5100). Source: the model lane's pilot-data audit, director 2026-11-25.

Other scans or editions of the same text land on both sides because the id hash splits them. Example:
`ia:02776114.1434.emory.edu` (val) and `ia:americanhistorye07hubb` (train), Hubbard 1908.

- **Method.** Measured with `scripts/v2/text_val_dups.py`. It samples word 8-grams 1 in 64 by a stable hash
  (blake2b), then takes the share of a val document's sampled 8-grams found in a single train document.
- **Coverage.** 1,549 of 4,217 val documents had enough text to measure. The 2,668 too short, mostly newspaper chunks,
  hold 6.2% of val characters.
- **Containment at least 0.5.** 144 val documents, 23.3 M of 127.9 M val characters (18.2%). By source: hmd 102, loc
  21, blbooks 19, ia 2.
- **Containment at least 0.8.** 56 documents, 9.3 M characters (7.2%).
- **Newspapers.** Of the 286 hmd pairs at 0.5 or more, 142 are chunks of one newspaper file. Reprinted articles
  therefore count here as well as duplicate scans.
- **Files.** `text_val_dups_build10.csv` (every pair at 0.2 or more), SHA-256
  `d404a233e1bf443508c97e4d9ddd238a691ec1043ea61e4879ae17b7f7185d33`; `text_val_dups_build10_summary.json`, SHA-256
  `beaccefaa1685d8b00e2de3007a8a5b1c0c938401d5e39ee4d2867caac57a070`.
- **Hash change.** The numbers moved when the sample switched to the stable hash (director 2026-11-25). The first run,
  sampled by Python's per-run string hash, gave 133 documents at 0.5 or more (17.8% of val characters) and 54 at 0.8 or
  more.
- **Effect.** Only text val loss and BPB. Checkpoints are chosen on abc val.
