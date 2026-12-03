# Data v2 sampling frame (registered before any scan is read)

Data lane, 2026-11-23. Implements section 3 of `handoff/plans/v2-plan.md` (director rev 3, approved by the owner
2026-11-23). This file, the scripts it names and the catalogue snapshot checksums are committed **before any scan is
downloaded or read**. The draw itself runs after this commit, from the committed seed, and its output list is committed
before any scan is downloaded. v1.4.2 is never touched; everything is built into `build/v2`.

## 0. Rules that apply to every part

- **Genre-blind.** No work, file, item or catalogue is chosen, ranked or filtered by genre, style, title words,
  composer name or later importance. No PDMX `rating`, views or favourites are used anywhere. Tango and every other
  genre are neither sought nor excluded. Tags are assigned after admission by `mtdata.tags` and never feed selection.
- **What may select.** Only date evidence, licence, notation format (staff notation in common-practice clefs), file
  validity, and the v1.4.2 admission gates (arrangement screen, editorial stripping, chord-symbol and modern-token
  screens, faithfulness gates, near-duplicate dedup).
- **Dating** as v1.4.2 (`mtdata.dates`): availability year = max(composition, first publication); ranges count by
  their latest year; undated is excluded, never guessed; 1910-1911 is buffer (excluded everywhere); 1912-1935 only as
  eval-only references.
- **Targeted work from 2026-11-22 does not admit anything.** `reports/v2/pdmx_dating.md` and `pdmx_screen.md` came from a
  composer/genre search (auditor blocker B1). Those works enter v2 only if the uniform rules below admit them on their
  own. Their per-work fact-checks may only *exclude* (a found later date or an arrangement), never admit.
- **Proto-blues** (e.g. "One o' Them Things" 1904, "I Got the Blues" 1908): neither sought nor excluded. If found by
  the frame and dated, admitted and flagged `proto_blues` (flag set by title match after admission, for H4 reporting).
- **calib1890** receives every admitted work with year <= 1890, except ragtime, cakewalk and coon song (v1.4.2 rule).

## 1. Part (a): encoded sources, in full

### (a1) PDMX v9 (Zenodo 15571083, `raw/zenodo/pdmx_v9`, md5 verified)

- **Pool:** every row with `subset:deduplicated` and `subset:no_license_conflict` (77,354 files). No other filter.
- **Uniform dating rule (v1.4.2 rule 4, composer death as an upper bound on composition):** the `composer_name` field is
  normalised (Unicode NFKD, accents dropped, lower case, punctuation to spaces, "Last, First" reordered, parenthesised
  text and years removed). It is matched exactly against the labels and aliases (14 European languages) of every Wikidata
  human with occupation composer, songwriter, musician, pianist, organist, conductor or violinist
  (`scripts/v2/fetch_wikidata_people.sh`, snapshot `raw/wikidata/2026-11-23/`). A file is dated only if **every**
  matched person has a death year <= 1909 and all matches are the same person. Any namesake who died later or has no
  death date leaves the file undated (excluded). Empty `composer_name` = undated (`artist_name` is not used: it is
  usually the uploader). Year = death year, `year_source = composer_death_upper_bound`.
- **Fact-checker sample (genre-blind):** from pool files whose composer resolves uniquely to a person born <= 1895 who
  died after 1909, a sample of 200 is drawn by the hash order of section 4 (salt `pdmx-fc`). The fact-checker dates each
  work's first publication from primary sources; it is admitted if <= 1909 with a cited source, else excluded. No other
  per-work dating is done on PDMX.
- **v1.4.2 exclusions kept:** Fanny Hensel death-bound works (mostly posthumous); `sources_pdmx.screen()` (any
  `<harmony>` chord symbol; any arrangement, transcription, adaptation or version credit); faithfulness gates.
- **Automatic arrangement screen (replaces the 2026-11-22 hand screen, which cannot scale):** rejected if `is_original`
  is true (the uploader claims the work as their own), or a part name names an instrument that did not exist before the
  composer's death (drum set/kit, electric or bass guitar, synthesizer, electric piano, theremin; saxophone if the
  composer died before 1846; sousaphone before 1893; celesta before 1886), or the score has more parts than 32.
- **Dedup:** cross-source near-duplicate dedup as v1.4.2 (>= 50% shared 24-note windows). A v1.4.2 copy always wins, so
  v1.4.2 works keep their records and split assignments.

### (a2) Mutopia Project (`raw/github/MutopiaProject__MutopiaProject`, already fetched)

Every piece in the repository, converted by the existing LilyPond path (`mtdata.sources_lily`). Dated by its Mutopia
`date` (composition) field, or by the composer's death year (Mutopia composer list) as the upper bound. Mutopia
`source` fields naming a later edition don't move the date, since the date rule is about the work. Mutopia
headers credit arrangers (`arranger` field, "arr." in the title): those are rejected as in (a1). Licence: Public
Domain, CC0, CC BY and CC BY-SA admitted (`license_class` recorded).

### (a3) Humdrum/kern

Every repository already on disk under `raw/github/` is re-run through the v1.4.2 rules, so v2 has the same scores
as v1.4.2 plus anything a v2-only rule now admits; no rule is loosened. KernScores stays excluded (1950s jazz trumpet
transcriptions inside). New kern repositories enter only as whole repositories: every public repository of the GitHub
accounts already used (craigsapp, humdrum-tools, musedata, pl-wnifc, WolfgangDrescher, benory) that holds `**kern`
files, as listed on 2026-11-23, fetched with `scripts/fetch-github.sh` (provenance logged). A repository is skipped
only for a stated date, licence or format reason.

## 2. Part (b): 1,000 scanned items for OMR

### Catalogues (named in advance)

1. **Library of Congress, general sheet-music collections** (loc.gov JSON API; metadata snapshot
   `raw/loc_catalog/2026-11-23/`, `scripts/v2/fetch_loc_catalog.sh`): *Music for the Nation: American Sheet Music,
   ca. 1820-1860*; *... ca. 1870-1885*; *... After 1885*; *Early American Sheet Music*; *Historic Sheet Music
   Collection, 1800-1922*; *Sheet Music of the Musical Theater*. Topical collections (Lincolniana, Civil War, World War I,
   baseball, suffrage, Yiddish) are not used because they were assembled by topic; *Songs of America* is an aggregate of
   the others and is not used.
2. **IMSLP, through its Internet Archive mirror** (`collection:imslp`, 27,526 items; snapshot
   `raw/ia_imslp_catalog/2026-11-23/`). Each mirrored item is one IMSLP edition and carries IMSLP's own metadata for it
   (`<id>_imslp-files.json`: Publisher Information, Copyright, section headers, files with description, page count and
   scan type). IMSLP's own scan downloads sit behind a human-verification CAPTCHA, which we do not bypass, so neither
   IMSLP pages nor its API are used. Gallica (BnF) was tried and refused automated access (Cloudflare HTTP 403), so
   it is not used either.

### Eligibility (metadata only; no scan is opened)

- **LoC item:** `original_format` notated music, a first copy (resource order 1) with page images and a PDF, a year parsed from `date` (else the
  latest year in `dates`). An item with no year is not eligible. That year is the deposited edition's copyright or
  imprint year, i.e. the scanned edition's own imprint.
- **IMSLP item:** a notated-music item (IA `subject` without *Writings*, *Books*, *Libretti*) whose IA file list
  includes the IMSLP sidecar (read from a US replica in `workable_servers`, because the EU data nodes don't answer
  from this host). Copyright must be Public Domain, and the edition must not be filed under *Parts*.
  - **Imprint year** comes from the edition's *Publisher Information*. Wiki markers and URLs are removed first, then
    plate, opus and catalogue numbers.
  - Short ranges are expanded (1906-08 becomes 1906-1908).
  - A year marked *ca.*, *circa*, *after* or *um* counts as that year + 10, a conservative reading of an estimate.
  - The latest year wins.
  - Not eligible: no year at all (undated editions); manuscripts and autographs (not a publication); reprints,
    reissues, re-editions and facsimiles (*reprint*, *reissue*, *réimpression*, *réédition*, *Nachdruck*,
    *Neuauflage*, *ristampa*, *facsimile*), whose own printing is later and usually undated.
  - The file OMR'd is the first file in IMSLP order that is a *Normal Scan* (not *Typeset*) and not a part, cover,
    title page, text or libretto.
  - A network failure is retried in up to three rounds, 60 s apart, before any quota in that batch is assigned. An
    item that stays unreachable is not eligible and is counted.
  - Code: `frame_lib.imprint_year`, `imslp_walk.decide`. These parsing rules were tuned on a separate development
    order (salt `dev`, first 120 items, `reports/v2/frame/imslp_walk.dev.csv.gz`), never on the registered order.
- **Both:** imprint year in 1750-1909 (earlier prints use mensural or other notation that this OMR engine does not read;
  this is stated as a format limit). A modern edition of an old work fails by its own imprint year.

### Strata, allocation, seed and draw

- **Strata (imprint decade):** 1750-1829, 1830s, 1840s, 1850s, 1860s, 1870s, 1880s, 1890s, 1900s (nine strata).
- **Allocation:** equal, 111 items per stratum and 112 for the 1900s (= 1,000). Within each stratum, 56 from LoC and
  the rest from IMSLP. If one catalogue runs out of eligible items in a stratum, the other fills the gap, continuing
  in its own draw order. Equal rather than proportional allocation because LoC's digitised deposits thin out after
  1889 (~2.9k items 1890-99, ~6.2k 1900-09 against ~25k 1880-89). That is a coverage reason, not a genre one.
- **Seed:** `20261123`. **Draw order:** items are sorted by `sha256("20261123:" + catalogue + ":" + item_id)`
  (`item_id` = LoC item URL, IA identifier). Within a stratum, items are taken in that order: the first k eligible
  ones. IMSLP eligibility needs one API call per item, so the IMSLP list is walked in that order until every quota
  is filled. Nothing else (title, subject, page count, composer) influences the order. Steps:
  `frame_draw.py loc` (LoC frame and draw; IMSLP quotas = stratum total minus what LoC supplied), then
  `imslp_walk.py --salt imslp-ia --quota --quota-json reports/v2/frame/imslp_quota.json`, then `frame_draw.py merge`
  (any IMSLP shortfall goes back to LoC in LoC order). The output `reports/v2/frame/sample.csv` is committed before
  any download.
- **No replacement after the draw.** An item whose scan fails to download, has no staff system, fails OMR or fails a
  gate is excluded and counted. It is not replaced, so the sample stays random and yields are reported per stratum.

### OMR and its gates (Audiveris 5.11.0)

- **Engine:** Audiveris 5.11.0 (Hervé Bitteur, France; GNU AGPL-3.0), the official Ubuntu 22.04 package with its
  bundled Java runtime, `raw/audiveris/5.11.0/`, sha256 `ae714594f40e54b1a4951fc3f914f08ae38fe5d07b7f2283b1a904fdb6e0a318`
  (equal to the digest GitHub publishes for the release asset); source tag commit `9e1e55cd2746` logged in
  `docs/provenance.md`. OCR models: Tesseract `tessdata_fast` 4.1.0 (Google, US, Apache-2.0) eng/deu/fra/ita,
  `raw/tessdata_fast/` (sha256 in its `SHA256SUMS`), used only so that text is recognised as text and then removed.
  Run as a tool (`-batch -transcribe -export`, default
  book parameters); its code is not reused. CPU only, inside systemd scopes (<= 16 cores, <= 96 GB).
- **Pages:** each item OMR'd up to its first 60 pages. Longer items are cut at a page boundary and flagged
  `truncated`. Pages without staves (covers, adverts, text) are dropped by the engine.
- **Text:** every recognised text is removed except the work title and composer (lyrics, directions, credits,
  rights, words, rehearsal text, OCR'd plate or publisher text). Then the v1.4.2 chord-symbol screen (any `<harmony>`
  rejects the work) and the modern-token screen run on the title and composer.
- **Gates (failures excluded, never repaired):** the v1.4.2 faithfulness gates (decoder round trip; independent
  note count from the MusicXML; implausible metre). In addition, an OMR-specific note-count gate: at least 32 notes
  per movement. A bar-length gate: at least 90% of bars, first and last excluded, must have a duration equal to the
  time signature (rhythm errors such as lost dots, ties or tuplets would otherwise inflate syncopation).
- **Hand check (fidelity to the scan only):** a seeded 10% of admitted OMR works, at least 50 (hash order, salt
  `handcheck`). Each is compared with its scan by a logged checklist: clefs, key and time signatures, pitches and
  rhythms of the first 8 bars of every staff, ties, dots, tuplets, bar lengths, and the imprint on the title page. It
  reports pitch and rhythm error rates (ties, dots, tuplets, bar lengths per checked event), with bootstrap 95% CIs.
  If the title-page imprint contradicts the catalogue year on more than 5% of the sample, every OMR item's imprint is
  checked by hand before the build. The hand check never edits a work.
- **Source flag:** every piece carries `source` (`omr:loc` or `omr:imslp-ia`), `omr: true` and `omr_engine`
  (amendment A3). Features are reported per source, and coherence floors are computed on non-OMR val only.
- **Dates and tags:** year = imprint year, `year_source = scan imprint (LoC catalogue date | IMSLP publisher info)`.
  Tags come from `mtdata.tags` on the catalogue title after admission.

## 3. Splits, references, reporting

- **Splits:** every v1.4.2 work keeps its split. New works are split by the v1.4.2 seeded rule (`build_scores.hval`).
  Test only gets a seeded, tag-only top-up to >= 20 held-out works per tag category where they exist. Val is not topped
  up. Disclosed in DATA_REPORT.
- **References:** eval-only, 1912-1935 only. Grizzly Bear (1910), Down Home Rag (1911) and Alexander's Ragtime Band
  (1911) stay in the buffer and are excluded everywhere.
- **Reported:** frame sizes and eligible counts per catalogue and stratum; yield at every gate; share of every tag
  category in v1.4.2 against v2 (and per source); OMR error rates; PDMX resolution and match counts.
- **Gate:** leakage-auditor CLEAN on build/v2 (OMR outputs and reference placement included) before the manifest is
  handed to the director.

## 4. Hash order (used everywhere a seeded order is needed)

`order(x) = sha256(f"20261123:{salt}:{id}")`, ascending hex. Salts: `loc`, `imslp-ia`, `pdmx-fc`, `handcheck`,
`topup`. Using a hash instead of a library RNG keeps the order the same on any Python or numpy version.

## 5. Snapshot checksums

Copies of each snapshot's `SHA256SUMS` are in `reports/v2/frame/snapshots/`. sha256 of those files:

```
3a9cc7e50b2a3994a225f7769ff2949b89266366b853deed9fdcb1ae9fc9355e  audiveris.SHA256SUMS
1b39531a2b51b7015e34d4ea7bd2ad565409a2a1ececa5194566d2e2d2f16ae4  ia_imslp_catalog.SHA256SUMS
f6dc06b5b1fecd4e2e4d923edbd0b8d21f9dabfdb9557e010e98aeb34075b43a  loc_catalog.SHA256SUMS
b9d8b754e75f564b98fbc2581f3f907089ca9e5bbfdb2b2bb51aa32b854c27a6  tessdata_fast.SHA256SUMS
```

- `loc_catalog`: 109 JSON pages, 105,845 records. Per-collection counts equal the API totals (15,479; 47,573; 15,233;
  2,492; 7,861; 17,207), checked 2026-11-23.
- `ia_imslp_catalog`: 3 scrape pages, 27,526 items (`collection:imslp`).
- The Wikidata snapshot (`raw/wikidata/2026-11-23/`, frame a1) is still downloading because WDQS rate-limits
  (`Retry-After: 1000`). Its `SHA256SUMS` is committed with the PDMX dating, before any PDMX file is admitted. The
  rule in section 1 is fixed by this commit.
- `raw/imslp_catalog/2026-11-23/` (a partial IMSLP work list fetched before the CAPTCHA was found) is not used.

## 6. Amendments (dated; none changes who or what is sampled)

- **A1 (2026-11-23, after the LoC draw 3154beb, before OMR on more than one item).** Tool invocation, fixed
  on a one-item pilot (`loc-2d3ad9a857bce6d8`) whose content was not used to change any rule or gate:
  - Audiveris runs Tesseract in legacy mode, which the LSTM-only `tessdata_fast` models cannot do. OCR therefore
    uses the full Tesseract `tessdata` 4.1.0 models (Google, US, Apache-2.0), eng/deu/fra/ita, in `raw/tessdata/`
    (sha256 eng `daa0c97d...c047`, deu `896b3b49...99a4`, fra `eac01c1d...1913`, ita `4f7476c6...6406`; all in its
    `SHA256SUMS`).
  - A page without staves (cover, advert) stops Audiveris at its PAGE step for the whole book, so nothing gets
    exported. The run is now two passes: `-transcribe -save`, then `-export` of the saved book, which exports every
    recognised sheet.
  - `-sheets 1-60` is passed only to items with more than 60 pages (asking for missing sheets also fails the book).
- One LoC item of 504 (`loc-4049fa07e0fb89f5`, musihas-100006935) could not be downloaded. Its PDF is generated on
  request and did not arrive within 25 s (two tries) or 900 s (curl). It is excluded, not replaced (section 2).
- **A2 (2026-11-23, during the LoC OMR run).**
  - **Tool setting.** Audiveris removes any page over 20 Mpx unread (`LoadStep.maxPixelCount`). Most LoC PDFs render
    at the default 300 DPI to about 34 Mpx, so 352 of the first 403 LoC items lost every sheet that way. The run now
    passes `-constant org.audiveris.omr.step.LoadStep.maxPixelCount=0`. The 352 items were cleared and rerun; the 51
    items not affected keep their output, because the setting does not change their processing.
  - **Bar-length gate implementation, corrected to the wording above** ("a bar has a duration equal to the time
    signature"). The first version required *every voice* to fill the bar. It now measures the bar the way MusicXML
    defines it: the furthest point of the time cursor (notes and `<forward>` advance it, `<backup>` rewinds it).
    Bars the notation marks `implicit` (pickups, split bars) are skipped, like the first and last bar. The threshold
    (90%) is unchanged.
  - **Validation used clean data only:** 200 random hand-engraved OpenScore Lieder and String Quartet files (seed 1).
    The first version rejected 22.5% of those clean scores; the corrected one rejects 2% (4 of 200; median share 1.0).
    No OMR output was used to choose the implementation.
- **A3 (2026-11-23, director rulings; rules only, written before any IMSLP scan was read).**
  - **Posthumous publication.** A composer's death year bounds composition, not first publication. Every
    death-bound date in v2 (PDMX via Wikidata, Mutopia, kern) therefore goes through v1.4.2's rules unchanged
    (`build_scores.decide`):
    - a work dated only by a death in 1895-1909 is excluded;
    - a death-bound date in 1885-1890 never enters calib1890;
    - composers whose works were mostly first published long after their death are excluded (`POSTHUMOUS`, Fanny
      Hensel).
  - **Composers alive after 1909 (replaces the fixed 200-work fact-checker sample of section 1).** Once the Wikidata
    snapshot is complete, I count the PDMX works in this class and the cost of dating each one, and report both to
    the director. Then either every one of them is dated, or a sample is taken whose size is set by coverage and
    stated with its reason. The choice is recorded as amendment A4 before any work in the class is dated. The
    hindsight rule of section 0 stands: earlier targeted fact-checks may only exclude.
  - **Fields.** Every v2 record carries `source` (OMR records: `omr:<catalogue>`) and a boolean `omr` (false for
    every non-OMR record).
  - **Reporting.** The realised decade distribution of admitted OMR works is reported next to the eligible holdings
    per decade of each catalogue (`reports/v2/frame/frame_counts.loc.json`; the IMSLP walk file).
  - **Allocation.** The eval lane's auditor (B-2) asked for proportional allocation from one pooled list. The director
    ruled that the committed equal-decade draw (20791c5) stands, because it was registered before any scan was read
    and redrawing after LoC OMR would be a worse forking path. This divergence and the coverage rationale are
    disclosed.
  - **OMR tool tuning (director's option B; gates unchanged; never repairs output).**
    - A dev set disjoint from the registered sample is drawn genre-blind from the same frame (hash order, salt
      `dev`), preferring items whose work also exists in a clean encoding we already hold, so that note and rhythm
      accuracy can be measured. The dev draw is committed before it is downloaded.
    - Only image preprocessing and Audiveris settings are tuned. Fidelity is the target; gate pass rate is only a
      secondary readout.
    - The chosen settings are recorded as a dated tool-only amendment before the registered sample is rerun, whole
      and unchanged. Yield is reported per decade and per catalogue under both the original and the tuned settings.
    - Time-box: 2026-11-24 18:00 UTC. If accuracy does not clearly improve, the original settings stand and the
      finding is reported: "OMR of period prints is not reliable enough under our gates".
- **E1 (2026-11-23, errata: wording only, no rule or draw changes; raised by the eval lane at the v2 freeze).**
  - Section 2's allocation note says LoC holds "~25k 1880-89". The committed `frame_counts.loc.json` (3154beb) gives
    1880s 42,632, 1890s 2,877, 1900s 6,216. The coverage argument stands with the right figure.
  - Section 2's IMSLP rule says undated editions are not eligible. That is right only for editions with no year at
    all. An edition marked *n.d.* with a cataloguer's year in brackets or parentheses (e.g. "n.d.(1884)",
    "n.d.[1891]") is dated by that year, as the code always did; a *ca.* year counts +10. That is 272 of the 496
    drawn IMSLP items. The 18 drawn n.d. items in the 1900s stratum have their title-page imprint hand-checked, on
    top of the 10% sample.
  - **Plate misparse.** One drawn item, `imslp-de-mlodies-sur-le-roi-dys-cramer-henri-fl-1890` ("Paris: G. Hartmann,
    n.d.(1888). Plate G. H. et Cie. 1905."), took the plate number 1905 as its year, so it sits in the 1900s stratum.
    It stays as drawn (no redraw). Its date stays 1905, which is the conservative choice: it never enters
    calib1890. It is flagged in the per-stratum yields, as is any other plate-number year found among the drawn
    items.
- **A4 (2026-11-23, director's numeric rule, committed on main at 4f61394 before the class count:
  `docs/v2/A4-RULE.md`, sha256 `e631adcbacb08fc33d4b5122234e4e57d2ce4ed90cb3265b3264550e2c9e793a`).** Quoted:
  > **Class.** Works in the encoded part of the v2 frame (PDMX in full, Mutopia, further humdrum/kern sets) that pass
  > every other admission rule but whose composer (resolved on Wikidata) died after 1909, so the death year does not
  > bound the date. Each needs a per-work dating look-up: first publication on or before 1909-12-31, by the
  > fact-checker, under the v1.4.2 dating and availability rules. Undated works are excluded and never guessed.
  > **Rule.** Let C be the class count ... C <= 5,000: date every work in the class. C > 5,000: date a seeded sample of
  > exactly 5,000. Seed 20261123, salt `a4`, stratified by the composer's birth decade in proportion to the class,
  > largest-remainder rounding, within each stratum hash order of the work id. Works outside the sample are excluded
  > and counted. ... The cost per work is reported but decides nothing. ... Composer names, genres, titles and PDMX
  > ratings never enter the sample or its order.
  - **Class bounds (2026-11-23, director, quoting v2 prereg section 2 and Amendment 1):** unique Wikidata
    resolution, born on or before 1895, died after 1909. Class C = 994 PDMX works (Mutopia counted after its gates).
    The birth bound removes 195 works born 1896-1909 (6 more were already excluded as `is_original`) and holds 1 work
    whose composer has no birth year. Director ruling 2026-11-23: an unknown birth does not meet "born on or before
    1895", so that 1 work is excluded (what cannot be dated is excluded, never guessed); eval concurs. In all,
    the birth bound removes 196 works (195 + 1); C = 994 after it. Disclosed: the first class list (f25f278) used "born <= 1909 or
    unknown". Four works outside the bound were sent for dating in batches 001-005 before the correction. Their
    verdicts are recorded as `out of class`, are never used, and the works count among the 196 removed, not in C.
  - **Evidence rule for admission (director, 2026-11-23, standing; applied in one final check over every batch).**
    An admit stands only if (a) the work is identified with certainty, not inferred from a movement or generic title,
    AND (b) a first publication on or before 1909 rests on primary or catalogue-level evidence: a dated edition, a
    plate number with a date, a publisher catalogue, legal deposit, or a library/copyright catalogue entry. Anything
    weaker is excluded and counted as "insufficient evidence". This includes encyclopedias, dealers, edition prefaces
    as the only source, and unopened search snippets.
  - **Reading confirmed (director, 2026-11-23):** a cataloguer date ("n.d.[1891]") counts as dated evidence only with a
    plate number, since the plate is the dating evidence. Cataloguer dates without a plate, and ranges crossing 1909, are
    excluded. Identification from the score file's own title text counts: it is the work's notation, not metadata.
    The build report lists the A4 admits by evidence class (dated imprint / catalogue-level / cataloguer date with
    plate), so a reader can drop the weakest class and see the effect.
  - It replaces section 1's 200-work fact-checker sample. Admission needs a cited primary-source first publication
    on or before 1909.
  - The report to the director gives the count C and the cost per work only (no composers, titles or genres).
  - The build reports how many of the 2026-11-22 targeted candidates fall in the class and how many were admitted,
    plus the tag shares with and without the class.
- **A5 (2026-11-23, tool tuning, option B: metric and adoption rule).** Committed before any tuning variant ran and
  before any fidelity number was computed.
  - **Disclosed:** the dev set (f4544eb) was already downloaded and partly run with the registered settings (S0). A
    gate readout on 9 dev items had been seen (2 of 9 movements passing); nothing else.
  - **Dev set:** N = 11 matched items in `dev_sample.csv` at f4544eb. The matcher is `scripts/v2/dev_match.py` at
    f4544eb: composer surname plus opus/catalogue number, or exact title, against our kern and OpenScore
    encodings. The 40 unmatched dev items give only the secondary gate readout.
  - **Disjointness:** checked by item id against `sample.csv`, 0 of 51 overlap. Dev items and dev outputs
    (`work/v2/omr_dev/`) never enter build v2; `sources_omr` reads only `sample.csv` and `work/v2/omr/`.
  - **Notes compared:** time-ordered notes (onset, MIDI pitch, duration), chords expanded, grace notes and tie
    continuations dropped. Each OMR movement is compared with the clean movement of its item whose pitch sequence
    is most similar.
  - **Alignment:** difflib on the MIDI pitch sequences.
  - **Note-level pitch+onset F1 = 2M / (|OMR| + |clean|).** M counts aligned pitch pairs whose onset gap to the
    previous aligned pair is the same in both. Measuring onsets relative to the previous pair is robust to pickups
    and edition offsets.
  - **Rhythm-event error rate** = the share of aligned pairs whose duration or relative onset differs.
  - **Weighting:** each item's values are weighted by note count over its movements. An item with no output scores
    F1 = 0 and rhythm error = 1.
  - **Variants, fixed now:**
    - S1: `org.audiveris.omr.image.ImageLoading.pdfResolution=400`.
    - S2: `org.audiveris.omr.sheet.time.TimeBuilder.maxEvalRank=5` and `TimeBuilder.minTimeWidth=0.8`.
    - S3: S1 + S2.
  - **Adoption rule:** a variant is adopted only if, against S0 on the same 11 items, mean F1 rises by >= 2
    points AND the rhythm error rate falls. Each needs a paired bootstrap CI over items (10,000 resamples, seed
    20261123) excluding 0. Because three variants are tested, the CIs are Bonferroni-adjusted (98.33%). If several
    pass, the one with the largest F1 gain is adopted; if none passes, S0 stands (fallback A).
  - **Then:** the adopted settings are recorded as a tool-only amendment before any tuned output exists for the
    registered sample, and the whole sample is rerun unchanged. Yields are reported per decade and per catalogue
    for S0 and for the adopted settings.
- **Build rules bound by the v2 protocol** (`eval/v2/PREREGISTRATION.md` section 2 at a797e2d, frozen on main
  4f61394; director ruling N-3). These are exclusion and reporting rules only, and change no draw.
  - **Decade-uncertain years** ("189-", "189?", "1890s", "[1890s?]") count as the decade's last year (1899). They are
    exclusion-only: such works leave calib1890. Two drawn items are known: LoC 2016787835 "It is too bad" and
    "Berlin: Sulzer n.d.[1890s?]".
  - **Composition-only years in 1895-1909** (e.g. a Mutopia `date`) with no known first publication are excluded,
    unless a first publication on or before 1909 is cited. They are listed in the build audit.
  - **`proto_blues` tag:** titles matching `(?i)\bblues\b` (in `mtdata.tags`), on every admitted record dated on or
    before 1909. Committed before the build is frozen; the ids are listed for the manifest amendment.
  - **N-3:** catalogue subject headings (LoC "Ragtime music", "Cakewalks", "Coon songs", "Two-steps" ...) may only
    EXCLUDE records from calib1890. They never admit, tag or exclude anything else. Each such exclusion is logged
    with its heading, and the count is reported.
  - **Reporting:** the share of admitted OMR bars in which some voice under-fills the bar (the A2 gate measures the
    bar by its furthest voice); per-stratum yields that flag plate-number years; and, for A2, that the first gate
    version had been run on 138 movements from 36 LoC items before it was corrected. Those were the 51 items the A2
    cap did not affect, of which 35 had output, plus one A2 test item. Their gate results were used only for the
    yield report to the director.
- **A6 (2026-11-23, tool only; changes no setting, gate, item or rule; committed before any OMR output is read
  into a record or dated).** An export fault in Audiveris 5.11.0: in the export pass, if a stored sheet cannot be
  reloaded (an empty run table, `RunTable.afterUnmarshal` NPE, logged as "No binary table available for sheet #N"),
  nothing is written for the whole book. Where an export writes no MusicXML and its log names such sheets, the
  export is rerun without them, at most 5 rounds (`scripts/v2/omr_items.py` `export_retry`). Recognition is not
  rerun: the stored book from pass 1 is exported as it is. The dropped sheet numbers go into `DONE` as
  `sheets_dropped` and onto each record. A movement may therefore lack a page; the build reports how many admitted
  movements come from books with dropped sheets.
  - **Applies equally** to the registered sample (LoC and IMSLP) and to every dev root S0-S3. Books already run get
    `omr_items.py reexport`; later runs call it inline.
  - **Disclosed:** found while diagnosing S1's lost outputs. Before A6, S0 and S1 had been scored on the dev set:
    S0 F1 0.149, rhythm error 0.7515, 27/51 items with output. S1 F1 0.1029, rhythm error 0.8137, 12/51 with output.
    This fault lost 7 of S0's 51 dev books, 28 of S1's and 23 of 503 LoC books. The A5 decision uses the
    post-A6 scores of all four settings, and both sets of scores are reported.
- **A7 (2026-11-24, tool only; changes no rule, date, licence or selection; committed before any Mutopia file is
  converted with it).** FRAME (a2) converts Mutopia "by the existing LilyPond path (`mtdata.sources_lily`)". That path
  takes only single-voice blocks: of the 1,640 frame-eligible Mutopia pieces (census `reports/v2/frame/mutopia_census.csv`,
  dated by the Mutopia `date` field or the Mutopia composer list's death year, FRAME (a2)), 56 are single-voice; of the 55 tested, 9
  pass conversion and the independent note count. A7 replaces the conversion step, for every Mutopia piece alike
  (genre-blind, no selection by composer, title, instrument or style):
  - **Tool:** GNU LilyPond 2.24.3 (official build, `lilypond` wheel from the Artifactory PyPI mirror, installed into
    the data venv (`uv add lilypond==2.24.3`, wheel sha256 `9d7ffc4d211eacf8114fa135f71b51ca78c2123d036f6643a02f67e77414a175`)
    with the owner's approval, relayed by the director 2026-11-24 ~00:40 UTC in the owner's words: "Yes, install it"). The main file (the .ly in the piece folder that no other file includes and that holds a \\score or \\book) is first
    copied out of raw/ with its folder and upgraded with
    the bundled `convert-ly` (syntax only) and then compiled with `scripts/v2/lily/mt-events.ly` included
    (`-dinclude-settings`, no page output). The listener writes LilyPond's own interpretation of every note, rest and
    tie: spelled pitch, exact duration and moment, and the bar number and measure position of LilyPond's Timing.
    `mtdata.lily_events` lays those events out as MusicXML (one part per staff, one voice per LilyPond Voice).
  - **Nothing is repaired.** A piece that does not compile, or whose events cannot be laid out exactly (a tuplet note
    across a barline, a key signature that is not a plain run of sharps or flats, overlapping notes in one voice, a
    microtonal alteration), is excluded and counted with its reason. Grace notes are dropped and counted, as the
    canonical ABC drops them. Repeats stay as written (no unfolding), as in v1.4.2.
  - **Gates (failures excluded):** (1) an independent pitch-duration check: for every MIDI pitch, the total sounding
    length in LilyPond's event log equals the total in the MusicXML as music21 reads it (exact fractions; stricter than
    a note count and unaffected by barline splits); (2) the v1.4.2 canonical ABC with its decoder round trip; (3) the
    v1.4.2 implausible-metre and tuplet-grammar (2-9) checks. Then the v2 dedup (a v1.4.2 copy always wins), the licence
    classes of FRAME (a2), and every v2 dating and protocol rule.
  - **Disclosed:** before A7, a 40-piece hash-ordered probe (salt `mutopia-test`) of eligible multi-voice pieces was
    exported with python-ly to size option A (33 exported, 6 passed the strict note gate). Nothing from that probe
    enters the build. A tooling probe of option B on the first 10 pieces of the run order (salt `mutopia-a7`) found two
    tool defects, fixed before this amendment and before the run: an anacrusis with a negative measure position was
    dropped (caught by gate 1), and a header file was taken for the main file. After the fixes 9 of the 10 passed; the
    10 pieces are part of the run and are re-run with it. The census (2026-11-24) first used Wikidata deaths, then the Mutopia composer list as (a2)
    specifies; the 20 pieces dated only by a death in 1895-1909 are excluded under the v1.4.2 rule.
  - **Reporting:** counts per stage (eligible, compiled, laid out, each gate, admitted), reasons for exclusion, the
    share of admitted pieces per composer-death decade next to the Mutopia holdings, and the overlap with v1.4.2.
