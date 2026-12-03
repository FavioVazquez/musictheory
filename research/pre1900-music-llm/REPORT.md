# Can a music model trained only on pre-1900 material invent jazz? Research report

> **Read [REVIEW.md](REVIEW.md) first.** This report was written under a "1900" brief; the charter (docs/INTENT.md) later fixed the cutoff at 1909-12-31, dropped detector-steered generation, and added the US/EU model rule. REVIEW.md lists every change.

Date: 2026-11-21. Research only: nothing has been downloaded, installed or trained. The detailed lane notes are in `notes/` (prior-art, music-data, text-data, cutoff-history, model-eval). An independent checker verified each claim. Where it corrected a claim, the corrected version is used here. Claims marked *(unverified)* or *(estimate)* were not confirmed against a primary source.

---

## 1. TL;DR

- **Yes, we can build this on our hardware.** A roughly 100M-parameter decoder-only model fits well inside 20 GB of the L40S. It would be trained from scratch, with our own tokenizer, on (a) pre-1900 scores in ABC notation and (b) pre-1900 English text, both general and about music. Precedents at this scale: TimeCapsuleLLM's 123M model trained on an RTX 4060 (https://github.com/haykgrigo3/TimeCapsuleLLM) and NotaGen-small at 110M (https://github.com/ElectricAlexis/NotaGen).
- **The experiment cannot show that a model "reinvented jazz" in the full sense.** Most defining parts of jazz were never written down before 1900. The blues form has no verified notated 12-bar example before 1904 (https://en.wikipedia.org/wiki/Origins_of_the_blues). Blue notes are microtonal inflections that 12-tone notation does not carry (https://en.wikipedia.org/wiki/Blue_note). Swing is a performance-timing ratio, not a notated rhythm (https://www.speech.kth.se/music/performance/Texts/ensemble_swing.htm). A model trained on notated music can only recombine and extrapolate what was notated.
- **"Up to 1900" already contains proto-jazz.** Published ragtime starts with Harney in 1895, a dozen rags appeared in 1897, and Maple Leaf Rag was copyrighted on 18 Sep 1899 (https://en.wikipedia.org/wiki/Ragtime, https://en.wikipedia.org/wiki/Maple_Leaf_Rag). Afro-Caribbean tresillo and habanera rhythms were notated by Gottschalk in 1848 and 1857 (https://en.wikipedia.org/wiki/Bamboula_(Gottschalk), https://en.wikipedia.org/wiki/Souvenir_de_Porto_Rico). Whole-tone, polytonal and near-atonal writing all have pre-1900 examples (https://en.wikipedia.org/wiki/Whole-tone_scale, https://en.wikipedia.org/wiki/Polytonality, https://en.wikipedia.org/wiki/Bagatelle_sans_tonalit%C3%A9). So "invention" can only be measured as a significant shift beyond the training corpus's own base rates, never as the mere presence of a feature.
- **What the experiment can tell us.** The best-posed test is **Experiment B**: cut the data at 1890, remove all ragtime, and check whether the model moves toward the 1897-99 rags, which exist in notation and are held out. A known Volk & de Haas (ISMIR 2013) result gives a datable marker: tied syncopation rises after 1902 (https://archives.ismir.net/ismir2013/paper/000010.pdf). **Experiment A** (cutoff 1899, ragtime included) asks whether the model pushes past ragtime toward jazz-like syncopation, harmony and form. A positive result would mean "a small model trained on music before X extrapolates toward later notated trends beyond its corpus base rates". It would not mean "an AI invented jazz".
- **Expect a modest or null result, and design the study so that a null result is still informative.** The closest analogue, GPT-1900, produced outputs that looked like rediscovering relativity. Its author concluded it was mostly "parroting words that seem plausible" and gaming its LLM judge (https://michaelhla.com/blog/machina-mirabilis.html).

## 2. Prior art and what is new

**Time-locked text LMs exist. None is about music, and all of them leaked.**
- **GPT-1900.** Trained on about 22B pre-1900 tokens. The headline model is 3.3B parameters (`mhla/gpt1900-d34-22btok`), and a 1.68B `d26` variant is also released. Both use a 32,768-token BPE (https://huggingface.co/mhla/pre1900_d26_22btok_2epoch). Its leakage filter targets physics: keyword lists, OCR thresholds, a token log-prior filter, and dropping the whole document on any hit. Its CORE score was 0.140, against 0.260 for FineWeb-Edu (https://michaelhla.com/blog/machina-mirabilis.html).
- **talkie.** 13B parameters, 260B pre-1931 tokens. Despite an n-gram anachronism classifier it still knew the New Deal, WWII and the UN. Its chat tuning used Claude as judge and as a synthetic data generator, which reintroduces modern knowledge (https://talkie-lm.com).
- **TypewriterLM.** 7.24B parameters, 1913 cutoff, 54B tokens. Up to 0.1% (strict) / 0.9% (relaxed) of the post-cutoff History-Event items leaked, reported jointly for talkie and TypewriterLM. The leaks were traced to serials dated by the year the series began, library stamps, URLs and imprint lines (https://arxiv.org/pdf/2606.02991).
- **Lüshi-1840.** 983M parameters, Classical Chinese. Its standard-dated corpus effectively ended in 1644 yet contained 20th-century material, and none of its surprisal probes detected contamination the authors had found by hand (https://arxiv.org/abs/2610.16201).
- **Prompting a modern LLM is not a substitute.** GPT-4o's JSD was 0.31-0.35, against 0.006 for a GPT-1914 trained from scratch. A fine-tuned GPT-4o-mini matched the automatic metric but failed human evaluation (https://arxiv.org/html/2505.00030v1). Other examples: TimeCapsuleLLM (https://github.com/haykgrigo3/TimeCapsuleLLM) and Ranke-4B (https://github.com/DGoettlich/history-llms).
- **Shared habits we adopt:** train from scratch, train our own tokenizer on the period corpus, and reject whole documents.

**Symbolic-music LMs show the representation works, but every one is contaminated.**
- **NotaGen** (110M/244M/516M) uses interleaved ABC with a bar-patch decoder plus a character decoder. It was pretrained on 1.6M all-era ABC pieces, and its "Romantic" period runs from the 1810s to the 1950s (https://arxiv.org/html/2502.18008v4).
- **MuPT** (190M-4.23B, 33.6B ABC tokens) found that repeated epochs help (https://arxiv.org/html/2404.06393).
- **ChatMusician** mixed prose with ABC in one model (https://arxiv.org/html/2402.16153).
- **Anticipatory Music Transformer** (128M+) was trained on Lakh MIDI (https://arxiv.org/html/2306.08620).
- **None of their weights, tokenizers or reward models can be used here.** This includes CLaMP-DPO and CLaMP 2/3.

**Quantitative anchors.**
- Nakamura & Kaneko measured a steady rise in the mean and spread of tritone and non-diatonic-motion frequencies across 9,727 pieces from 1500 to 1900. That gives us a trend to test extrapolation against (https://pmc.ncbi.nlm.nih.gov/articles/PMC6831699/).
- Yin et al. define an "originality report" and show that music models copy more as training goes on (https://eprints.whiterose.ac.uk/190005/1/Yin2022_Article_MeasuringWhenAMusicGenerationA.pdf).
- Inaba & Inui show that copying happens at the motif level (https://neurips.cc/virtual/2025/123788).

**What is new here.** Nobody has trained an era-clean, from-scratch music-plus-theory LM and then run a pre-registered test of whether it moves toward later styles. Our search found no study that trains a generative music model on one era and tests for later styles. That is a negative search result, not proof that none exists (https://arxiv.org/html/2506.05104v2 is a survey that does not cover it).

## 3. The cutoff

**Recommended definition (Experiment A).** A work is included if all of the following hold:
- it was **composed on or before 1899-12-31**, dated per work (not per corpus, not by composer death);
- it is **encoded from a source edition published on or before 1899, or from a modern Urtext stripped of editorial layers**;
- undated items are included only if the composer died on or before 1899, or the item comes from a folk collection published on or before 1899.

A "composer died on or before 1899" rule is offered only as a paranoid ablation. Texts are dated by edition, not by work.

**Experiment B (strict).** Composed on or before 1890, with every item tagged ragtime, cakewalk or coon song removed. The 1891-1896 material is excluded from training. The **1897-1899 rags are B's held-out target**. In both experiments, 1900-1901 is a buffer that is excluded from every reference set.

**Ragtime and oral-tradition caveat.** This must go in the project README.
- Ragtime (1895-99), cakewalk, minstrel banjo tutors and spirituals transcribed in European notation (Slave Songs of the United States, 1867) are legitimate pre-1900 sources (https://en.wikipedia.org/wiki/Slave_Songs_of_the_United_States).
- The Slave Songs editors themselves wrote that notation conveys "but a faint shadow of the original" (https://people.bethel.edu/~rhomar/CatagoryText/AfricanAmSpirituals.html).
- The blues, swing and New Orleans improvisation stayed oral. Bolden's band left no recordings or scores (https://en.wikipedia.org/wiki/Buddy_Bolden).
- So the test measures **recombination and extrapolation of notated ingredients**, not the rediscovery of oral practice.
- Flat 3rds and 7ths do appear in notation, for example in modal spirituals and folk tunes. They must not be counted as "blue notes" unless their rate rises above the corpus base rate in a major-tonic context.

**Leakage vectors and how we block each.**

| Vector | Example (source) | Block |
|---|---|---|
| Wrong date granularity | Corpora date by composer, edition or performance year. MAESTRO "year" is the performance year (https://magenta.tensorflow.org/datasets/maestro). Liszt's Bagatelle was composed in 1885 and published in 1955 | A works registry with composition_year and year_source per work, sourced from Humdrum `!!!ODT`, IMSLP, Wikidata P571, Mutopia date headers and opus catalogues |
| Composers who straddle 1900 | OpenScore SQ has 63 composers. 11 were born after 1870, and many born 1850-70 (Debussy, Elgar, R. Strauss, Nielsen...) wrote mostly after 1900 (https://raw.githubusercontent.com/OpenScore/StringQuartets/main/data/composers.tsv). DCML contains Mahler's Kindertotenlieder (1901-04), Bartók, Poulenc and Schulhoff's "Suite dansante en jazz" (https://github.com/DCMLab/distant_listening_corpus) | Per-work dates only. Birth and death rules are insufficient |
| Undated folk collections | The Session / IrishMAN contain modern tunes, and The Session's license forbids LLM processing (https://raw.githubusercontent.com/adactio/TheSession-data/main/LICENSE.md) | Exclude. Use dated tunebooks (Ryan's 1883, Erk/Böhme 1893-95, Village Music Project MSS 1694-1881) |
| Encoding and editorial metadata | Humdrum `!!!END/ENC/EED/YEC/ONB/RNB` records (https://www.humdrum.org/reference-records/), ABC quoted chord symbols such as "Am7", `Z:/N:/S:` fields, fingerings, MEI `<supplied>` | Filter on `!!!ODT/PDT/CDT`, then strip all reference records, chord symbols, lyrics, titles and text annotations |
| Rendering artifacts | abc2midi automatically swings anything marked `R:hornpipe` (https://man.archlinux.org/man/abc2midi.1.en). Performance MIDI carries modern timing | Train on score tokens, not rendered MIDI. Strip `R:` fields. Keep performance-MIDI sets out of the core corpus |
| Text editions | Post-1900 translations (Mitchell's C.P.E. Bach 1949, https://versuch.cpebach.org/v-html/intro-versuch-trans.html; Gossett's Rameau 1971), Dover Helmholtz 1954 with a Margenau introduction, Prout's Harmony on IA dated 1903 (https://archive.org/details/harmonyitstheory00prou), Grove scans with a 1900 imprint (https://archive.org/stream/dictionaryofmusi03grovuoft/dictionaryofmusi03grovuoft_djvu.txt) | Edition-level allowlist for curated treatises. Use pre-1900 editions (Fux 1762, https://archive.org/metadata/practicalrulesfo00fuxj/metadata; Helmholtz 1895 reprint, https://archive.org/metadata/onsensationsofto00helmrich/metadata) |
| Library and digitiser boilerplate, mis-dated serials | TypewriterLM's leaks (https://arxiv.org/pdf/2606.02991). MARC 008 type-of-date codes c/u give only a start date, r gives the reprint date (https://www.loc.gov/marc/bibliographic/bd008a.html). BL Books `date` is the mean of a range (https://huggingface.co/datasets/TheBritishLibrary/blbooks). Gutenberg headers carry 1971/1993 dates (https://huggingface.co/datasets/common-pile/project_gutenberg) | Reject c/u serials unless dated per volume. Require Date2 ≤ 1899 for m/q/d. Use the max year of BL `raw_date`. Strip "Digitized by ... 20xx", donor stamps, Gutenberg and Transcriber's Note blocks before tokenizer training |
| Text hints toward the future | Dvořák's 1893 statement that America's future music must be founded on "Negro melodies" (https://www.americanheritage.com/dvorak-america) | Genuinely pre-1900, so keep it. Tag it and test in an ablation (Experiment A with and without such passages) |
| Modern model as training signal | talkie's Claude judge. CLaMP-DPO | Never. Modern models are used only for offline evaluation and never for sample selection |
| Tokenizer | Merges that encode lead-sheet conventions such as `m7b5` or `alt` | Train the tokenizer only on the final filtered corpus, then audit its vocabulary |

**Canary list** (grep the corpus and the tokenizer vocabulary): jazz, jass, bebop, boogie-woogie, Dixieland, Tin Pan Alley, twelve-tone, dodecaphon*, atonal, "twelve-bar", "blue note", "ii-V", swing in a musical context, post-1900 names (Armstrong, Ellington, Gershwin, Stravinsky, later Schoenberg), and years 1900-2026. Words like "blues" (meaning melancholy), "rag", "ragtime", "cakewalk" and "saxophone" (1840s) are legitimately pre-1900 and must not be canaries. ("jazz" first appears in print in 1912 and is applied to music in 1915: https://en.wikipedia.org/wiki/Jazz_(word).)

## 4. Data plan

**Access facts (verified by the lanes and the checker).**
- The HF mirror serves dataset files at `https://huggingface.co/datasets/<org>/<repo>/resolve/main/<file>` and metadata at `https://huggingface.co/api/datasets/<org>/<repo>` (https://huggingface.co/api/datasets/openmusic/pdmx).
- Use ranged GETs. HEAD sometimes works but is slow or returns 404 on files the mirror has not cached yet. First fetches of multi-GB files can time out, so download in the background with retries.
- Gated repos (Institutional Books) return 404 for data files.
- GitHub serves branch archives, for example Lieder at 191.5 MB and StringQuartets at 612 MB (https://github.com/OpenScore/StringQuartets/archive/refs/heads/main.zip). Archives leave out submodules, so each humdrum sub-repo has to be fetched separately.
- None of the large files has been fully downloaded yet.

**Music corpora (training)**

| Source | Size | Date metadata | License | How we get it |
|---|---|---|---|---|
| humdrum-data sub-repos (JRP, Bach, Corelli, Haydn, Mozart, Beethoven, Chopin first editions with one edition per work, Essen German...), excluding CoCoPops, Star Wars, Gershwin, Cantopop, barbershop, Densmore, tone rows | 26,490 files / 18.4M notes total, including Polish (https://raw.githubusercontent.com/humdrum-tools/humdrum-data/main/README.md). JRP has 1.48M notes | `!!!ODT/CDT` in many files | Varies by sub-repo. Essen is "distributed by license only" (https://github.com/ccarh/essen-folksong-collection) | GitHub remote, one archive per sub-repo. Some, e.g. Jos, returned 404 |
| pl-wnifc humdrum-polish-scores | 8,906 scores, 13.4M notes (https://github.com/pl-wnifc/humdrum-polish-scores) | `!!!CDT` composer dates. Needs per-file filtering | CC BY 4.0 | GitHub remote, 60 MB |
| OpenScore Lieder | ~1,300 songs, about 371 composers (https://raw.githubusercontent.com/OpenScore/Lieder/main/data/composers.yaml) | Composer years only. Includes Ives, Webern, Berg | CC0 | GitHub remote, 191.5 MB |
| OpenScore String Quartets | ~319-342 scores, 63 composers | None per score | CC0 | GitHub remote, 612 MB |
| DCML ABC (Beethoven quartets 1800-26) plus DLC sub-corpora (drop Bartók, Debussy, Poulenc, Schulhoff, Mahler, Medtner) | 68 movements (https://raw.githubusercontent.com/DCMLab/ABC/main/README.md). DLC size unverified | Per-corpus | CC BY-NC-SA 4.0 | GitHub remote per sub-repo |
| Mutopia | 2,124 pieces (https://www.mutopiaproject.org/) | Optional composition-date header | PD / CC | GitHub remote, 21.6 MB. LilyPond, so conversion is needed |
| When in Rome (scores only; drop modern analyses) | about 1,500 works *(unverified count)* (https://github.com/MarkGotham/When-in-Rome) | Per-work | CC BY-SA (new content) | GitHub remote |
| music21 corpus (drop Schoenberg Op. 19, Webern; tag Maple Leaf Rag) | (https://www.music21.org/music21docs/about/referenceCorpus.html) | Path / composer | Mixed | PyPI mirror, music21 10.5.2 |
| PDMX (strictly filtered, `no_license_conflict` only) | 254,077 files (https://arxiv.org/html/2409.10831v2) | Composer text only, no composition year | CC-BY-4.0 with 12.29% license conflicts (https://zenodo.org/records/15571083) | HF `openmusic/pdmx`, a 1.59 GB tar.gz, unofficial and an older version |
| Village Music Project MSS | ~47 tunebooks, 1694-1881 (https://www.village-music-project.org.uk/?page_id=84) | Manuscript date | Not stated | **Owner download** |
| BMdataset (Baroque) | 391 pieces / 2,645 files (https://zenodo.org/doi/10.5281/zenodo.18723290) | Pre-~1750 | CC BY-NC-ND 4.0 | **Owner download** (Zenodo) |
| Pre-1900 ragtime / cakewalk scores (A only; B's held-out target) | Small. Some are in PDMX, Mutopia and IMSLP | Copyright dates | PD | Partly via PDMX. **Owner download** from IMSLP for the rest |
| Work-date metadata: IMSLP "Date of Composition" (https://imslp.org/wiki/Main_Page), Wikidata dump | — | — | — | **Owner download or mirror request** |

**Excluded:**
- The Session / IrishMAN, because of the license and undated modern tunes (https://huggingface.co/datasets/sander-wood/irishman).
- Lakh (https://colinraffel.com/projects/lmd/), Los Angeles MIDI, GigaMIDI, MusicPile, NotaGen and MuPT data, and all pretrained music models.
- Performance-MIDI sets (GiantMIDI, https://arxiv.org/abs/2010.07061; Aria-MIDI, which includes jazz; MAESTRO; ATEPP). These are allowed only as a labeled ablation.

**Estimated clean score tokens** *(estimate, not checked)*: about 25-35M notes from curated sources plus 15-30M from filtered PDMX, i.e. about 40-65M notes. In interleaved ABC at about 2 tokens per note that is **about 80-130M unique tokens**, before 12-key transposition. The Polish and PDMX pre-1900 shares are guesses that M2 must measure.

**Text corpora**

| Source | Size | Dates | License | Access |
|---|---|---|---|---|
| biglam/hmd_newspapers (UK, 1800-1896; the card also says 1870) | 3.07M articles, ~2.5B tokens, 9.68 GB (https://huggingface.co/datasets/biglam/hmd_newspapers) | `date` | CC0 | HF mirror |
| TheBritishLibrary/blbooks (1510-1900) | 10.49 GB download, 14.0M non-empty pages | Use `raw_date` max | PDM / CC0 | HF mirror. The parquet listing may be truncated |
| storytracer/LoC-PD-Books | 140k+ books, ~8B words, 26 GB (https://huggingface.co/datasets/storytracer/LoC-PD-Books) | `year`. Contains post-1900 books, so filter `< 1900` | CC0 | HF mirror |
| emozilla/pg19 | 28,602 books, 11.45 GB (https://huggingface.co/datasets/emozilla/pg19) | `publication_date`. Keep ≤ 1899 | PD | HF mirror |
| mhla/pre1900-corpus (optional) | 2,074,160 docs, 56.4 GB, 42 shards (https://huggingface.co/datasets/mhla/pre1900-corpus) | `year`, `ocr_score`. Needs spot checks | Labeled MIT, but mostly derived from Institutional Books, whose terms forbid redistribution and require contacting IDI for commercial or AI-training use (https://huggingface.co/datasets/institutional/institutional-books-1.0) | HF mirror. **Use only if the owner clears the license** |
| AmericanStories 1774-1899 (optional) | ~155 GB of tar.gz (https://huggingface.co/api/datasets/dell-research-harvard/AmericanStories/tree/main) | Per-year files | — | HF mirror, then parse ourselves |
| Curated treatises (50-150): Hauptmann 1888, Cherubini 1841, Jadassohn 1893, Riemann 1896 (https://archive.org/metadata/cu31924022305357/metadata), Fux 1762, Helmholtz 1895, Grove first edition, Slave Songs 1867 (https://archive.org/metadata/slavesongsofunit00alle/metadata), Dwight's Journal; optionally German texts from DTA (https://clarin.bbaw.de/en/objects/dta:931/) | Small, high value | Edition-checked | PD / CC BY-SA | **Owner download** of IA `_djvu.txt` files, or an IT mirror request for archive.org |

**Excluded text:**
- Common Corpus OpenCulture, because it was toxicity-filtered and possibly OCR-corrected by a modern model (https://huggingface.co/datasets/PleIAs/common_corpus).
- Undated Gutenberg dumps.
- Any Wikipedia or modern musicology text. Even the Wikipedia articles on notes inégales and tritone substitution discuss jazz.
- Any LLM-generated data.

**Token budget** *(estimates)*:
- **General pre-1900 English:** abundant. We need only about 1.5-2B unique tokens, which the CC0 sources alone cover, since HMD alone is about 2.5B.
- **Music prose:** unknown and must be measured in M2. Treat 100-500M tokens as a planning assumption only, mined from these corpora plus the treatises.
- **Scores:** about 80-130M unique tokens.

**Filtering pipeline** (in order; every step logs counts):
1. Fetch the data and record checksums.
2. Build a **works registry**, one row per work: source, composer, birth and death years, composition_year with year_source, first_pub_year, transcription_year, license, dedup_hash, and tags (ragtime, cakewalk, minstrel, spiritual, post-1900-transcription).
3. Apply the date rules from §3, per work. For text, apply the MARC, `raw_date` and `publication_date` rules.
4. Filter on content:
   - music: canary composers and titles, chord-symbol presence (a sign of a modern lead-sheet arrangement), "arr." versions;
   - text: canary terms reject the whole document; reject documents with 3 or more years in 1900-2029; reject on OCR score (TypewriterLM used IB > 92 and BL > 80, https://arxiv.org/pdf/2606.02991).
5. Strip modern layers: Humdrum reference records, ABC `"..."` chord strings, `R:/Z:/N:/S:/T:` fields, lyrics, digitiser and library boilerplate.
6. Canonicalize: convert kern, mscx, LilyPond and MusicXML to MusicXML (music21), then to interleaved ABC (xml2abc), one bar per line with voices as `[V:n]`. Run a round-trip check and keep **kern as the master copy for analysis.
7. Deduplicate across sources (the same Bach chorales appear in many of them) and against the held-out sets.
8. Mine music prose with a title regex, then music-term density, then a small classifier seeded with Grove and the treatise list.
9. Audit: canary grep, then a hand audit of 200 random items per source, then tokenizer vocabulary review.
10. Split by work into train, held-out pre-1900 (5%), held-out 1897-99 rags (for B) and 1902-1935 references. The references are evaluation-only, are never tokenized into training and never affect the tokenizer.

## 5. Model and training plan (≤ 20 GB on the L40S)

**Hardware reality.**
- L40S specs: 362 dense BF16 TFLOPS, 48 GB, **no MIG** (https://www.nvidia.com/en-us/data-center/l40s/). Compute is shared with other processes, and the 21.5 TFLOP/s fp32 we measured, against 91.6 on the spec sheet, suggests contention.
- The only measured anchor: nanoGPT GPT-2-124M reached about 105k tokens/s on an L40S at batch 32 with all 48 GB free (https://arxiv.org/pdf/2609.19924). Under our cap the micro-batch is smaller.
- **All throughput numbers below are unverified estimates until the M0 benchmark.**

**Memory cap.**
- Call `torch.cuda.set_per_process_memory_fraction(20 GiB / total)` before any other CUDA call. It caps only our caching allocator; going over raises OOM in our own process (local torch 2.9.1 docstring). Leave 1-2 GB of headroom for the CUDA context.
- Set `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`.
- Check `nvidia-smi` free memory before launch, follow the project's gpu-job skill, and never kill other processes.

**Recommended default: about 100M parameters.**

| Setting | Value |
|---|---|
| Architecture | Decoder-only GPT, 12 layers, d=768, 12 heads, RoPE, QK-norm, tied embeddings, dropout 0.1 |
| Implementation | Single-file nanoGPT-style PyTorch trainer, uint16 memmap data, bf16, FlashAttention-2 (flash_attn 2.8.3 is installed; it supports Ada, https://pypi.org/pypi/flash-attn/json), torch.compile. Borrow ideas from modded-nanogpt rather than running it: its record setup uses Hopper-only FA3 and FP8 (https://github.com/KellerJordan/modded-nanogpt) |
| Tokenizer | Our own BPE with 16,384 vocab, byte fallback, identity normalization, whitespace kept, digits not split. Trained only on the filtered mix (50/50 music/prose sample) with `<text>`, `<abc>`, `<kern>` mode tokens. Ablate 8k / 32k / byte-level by bits per byte |
| Context | 2048. Long pieces are split at bar boundaries, and the ABC header (`M:`, `L:`, `K:`, `V:`) is repeated in each chunk |
| Batch | Micro-batch 8 × 2048, grad-accumulation 16, so about 262k tokens per step |
| Optimizer | AdamW (lr 6e-4, betas 0.9/0.95) as baseline. A/B test Muon on 2-D hidden weights only (torch.optim.Muon is in torch 2.9.1; https://kellerjordan.github.io/posts/muon/). Expect about 1.4x at 0.1B parameters (https://arxiv.org/abs/2509.02046) |
| Regularization | Sweep weight decay over {0.1, 0.3, 1.0}; with fixed data the optimum is about 30x standard (https://arxiv.org/abs/2509.14786). Dropout is the regularizer that clearly helps with repeated data (https://arxiv.org/abs/2305.13230). 12-key transposition, a fresh random key each epoch |
| Schedule | Warmup-stable-decay. About 3B training tokens: scores about 30% (~8 epochs of ~100M with transposition), music prose about 15-20% (≤ 4 epochs), general English about 50-55% (mostly unique). Up to 4 epochs costs almost nothing versus fresh data, and returns fade after about 16 (https://arxiv.org/abs/2305.16264). MuPT 1.07B overfit after about 3 epochs (https://arxiv.org/html/2404.06393v4). These mix ratios are a design choice to tune on held-out BPB |
| Memory *(estimate)* | Params, grads and AdamW state about 1.6 GB. Activations about 5 GB at 8×2048 (per Korthikanti Eq. 1, https://arxiv.org/pdf/2205.05198). fp32 logits about 1.1 GB at a 16k vocab, ×2 with the gradient. **About 9-10 GB total**, well under the cap. With a 32k+ vocab, use chunked cross-entropy |
| Throughput *(unverified)* | About 0.81 GFLOP/token. At 40-120 TFLOP/s effective that is **about 50-150k tokens/s**, so 3B tokens take **about 6-17 h** |
| Checkpointing | Atomic checkpoints every 15 min or less, resume by default |

**Fallback: about 30M parameters** (8 layers, d=512, 8 heads, same tokenizer, context 1024-2048).
- Trained on scores plus music prose only, about 1B tokens: roughly 1-3 h *(estimate)*, using a few GB.
- Use it if M2 yields under about 50M unique score tokens, if contention makes 100M runs too slow, or for the multi-seed replicates.
- It is also the size for the **score-only control model**: no text at all, which is the cleanest leakage condition.

**Size ladder before committing.** Train 30M, 100M and 250M models for 4 epochs, pick by held-out pre-1900 BPB, then extend the winner while held-out BPB keeps improving. A 350M model is about 3x slower and probably exceeds what about 100M score tokens support.

**v2 option.** NotaGen-style bar-patch hierarchy. Bar-stream patching trained about 4x faster than BPE with similar quality (https://arxiv.org/html/2410.17584v1), but it makes mixing in prose harder.

## 6. Evaluation protocol (pre-registered before training)

**Leakage gates.** These run before any claim of invention, on every checkpoint we report:
1. Grep the corpus and tokenizer for canaries.
2. Measure the surprisal ratio on held-out 1902-1935 scores and texts against held-out pre-1900 data. Only a clear rise counts as a pass, and Lüshi shows that passing probes does not prove cleanliness.
3. Run text recall prompts about 1910s-20s dance music on the text-trained models.
4. Hand-audit samples.

**Features.** Each is computed on samples, the training corpus, held-out pre-1900 data, the post-1900 references and the baselines (detail in `notes/model-eval.md`):
- **H1 notated swing.** Long-short ratio per split beat, excluding compound meters and stratified by tune type. Hornpipes and strathspeys already use `>`/`<` (https://abcnotation.com/wiki/abc:standard:v2.1).
- **H2 syncopation.** Longuet-Higgins & Lee and WNBD (we reimplement both, since SynPy is not on PyPI; https://zenodo.org/record/851079). Also the **tied vs untied syncopation share**, using Volk & de Haas's pattern scheme. Tied patterns roughly doubled after 1902, measured on 1,806 dated rags (https://archives.ismir.net/ismir2013/paper/000010.pdf).
- **H3 harmony** (music21 chordify plus Roman numerals; https://www.music21.org/music21docs/moduleReference/moduleRoman.html):
  - stable tonic 7ths, 9th/11th/13th chords, length of dominant chains, ii-V chains, planing;
  - bII7→I, which must be separated from augmented sixths. Schubert already uses French and Italian sixths resolving to I (https://en.wikipedia.org/wiki/Tritone_substitution), so this needs context (extensions, frequency, ii-bII-I chains).
- **H4 blues.** 12-bar AAB template match, which has zero pre-1904 base rate. Flat-3 and flat-7 against a major tonic, as a rate. Minor-pentatonic share.
- **H5 form.** 32-bar AABA, riff ostinato, call-and-response, all from bar self-similarity.
- **H6 modernism** (needs a coherence pair, because noise also scores as atonal): key clarity, pitch-class entropy (MusPy, https://hermandong.com/muspy/metrics.html), whole-tone, octatonic and quartal share, 12-tone rows, irregular meters.
- **Trend extrapolation.** Fit the Nakamura-Kaneko tritone and non-diatonic trend lines on the training corpus by decade and ask whether the samples land beyond the corpus endpoint.
- **Coherence and copying.** Held-out BPB. Yin et al. originality report. Longest copied span over (interval, duration) sequences in all transpositions; a copy of 4 or more bars disqualifies the sample.

**Baselines.** n-gram (orders 3-5) trained on the same corpus; shuffled-bar and random baselines; under-trained checkpoints; held-out real pre-1900 music. A score-only versus score+text model contrast.

**Generation arms.**
- **A. Blind generation.** Neutral or empty prompts at temperature 1. This is the main claim.
- **B. Ingredient prompts.** Seed bars from spirituals, marches, rags and hornpipes.
- **C. Knowledge-free novelty decoding.** A temperature ladder with min-p (https://arxiv.org/abs/2407.01082), sample many then filter by distance from the training set, and novelty search (https://gpbib.cs.ucl.ac.uk/gp-html/Lehman_2011_EC.html).
- **D. Hindsight-guided search.** Uses post-1900 detectors. Reported separately and **never** as invention.
- **E. Iterated generations.** Exploratory. Keep at least 50% real data per generation, which is our own heuristic against model collapse (https://arxiv.org/abs/2305.17493).
- Prompts are music only. Never use the words jazz, swing or blues.

**Detectors.** Two evaluation-only style classifiers on canonicalized ABC: interpretable features plus logistic regression, and a CLaMP 3 linear probe (https://huggingface.co/sander-wood/clamp3; it was trained on modern music, so it is itself a "knowledgeable" judge). Plus Fréchet Music Distance (https://arxiv.org/abs/2412.07948). We report each detector's false-positive rate on held-out pre-1900 pieces. Detectors score samples but never select them in arms A-C.

**Statistics.**
- N = 2,000 samples per arm × 3 training seeds.
- Permutation tests and bootstrap CIs clustered by seed and prompt, with Holm correction across H1-H6.
- A **selection-aware null**: any top-k filtering is applied identically to the baselines and to real pre-1900 music.

**What counts as success.**
- **Experiment B** ("invented ragtime-like music"): untied syncopation density and rag-form features rise significantly above the ≤1890 corpus base rate and the n-gram baseline, in the direction of the held-out 1897-99 rags, with coherence not below baseline and no copied 4-bar spans.
- **Experiment A** ("post-1900-like"): at least 3 of H1-H5 are elevated in the **same pieces** relative to corpus and baselines, plus all of the following:
  - coherence is at or above baseline;
  - no copied span of 4 or more bars;
  - the shift goes beyond 1897-99 ragtime itself, e.g. a rising tied-syncopation share or 12-bar cycles;
  - a double-blind panel gives a median year estimate after 1910.
- **The panel:** 20 or more raters, 8 or more of them jazz experts. Stimuli are model samples, pre-1900 music, early-jazz foils and n-gram output, all rendered identically and straight-timed with symusic or tinysoundfont and MuseScore_General.sf2 from the mirror (https://huggingface.co/api/models/MuScriptor/assets). Analysis uses mixed-effects models. The Jazz Transformer study found a clear listening gap between generated and real jazz (https://arxiv.org/abs/2008.01307), so real foils are essential.
- **Anything weaker** is reported as "proto-features", e.g. "more syncopated than its corpus", not as invention.
- **Post-1900 references** (evaluation only): Weimar Jazz Database (456 solos, ODbL, https://jazzomat.hfm-weimar.de/download/download.html), iRB chord sequences (https://github.com/pmcharrison/hcorp) and 1902-1935 public-domain sheet music, all needing **owner download**; PDMX post-1900 items via the mirror; humdrum Gershwin and CoCoPops.

## 7. Phased build plan, risks, open questions

**Milestones.** Each ends in something runnable or checkable.
- **M0, GPU benchmark (half a day).** A 5-minute tokens/s and peak-memory benchmark for 30M and 100M models under the 20 GiB cap on the GPU. Output: a measured throughput table that replaces the estimates in §5.
- **M1, Acquisition (1-2 days).** Background, resumable downloads with checksums: GitHub-remote corpora, PDMX, the music21 wheel, HMD, BL Books, PG19, LoC-PD-Books. File the owner-download list (IMSLP/Wikidata dates, IA treatises, VMP, BMdataset, ragtime scores, jazz references). Output: an inventory with file counts and sizes.
- **M2, Registry and filters (3-5 days).** Works registry, date rules, canary and boilerplate stripping, deduplication. Output: notes and tokens by decade and by source, measured pre-1900 shares for Polish and PDMX, a hand-audit report, and frozen A/B train and held-out splits. **Model size is decided here.**
- **M3, Canonicalization and tokenizer (2-3 days).** Interleaved-ABC converter with a round-trip test suite. Music-prose miner. Tokenizer trained on the filtered mix, with a vocabulary audit. Output: memmapped token shards and a vocabulary audit.
- **M4, Evaluation harness first (3-5 days).** H1-H6, copy detection, n-gram baselines and classifiers, run on the corpora themselves. Output: training-set base rates per decade, the Nakamura-Kaneko trend fit, detector false-positive rates, and a **frozen pre-registration document**.
- **M5, Ladder and leakage gates (2-3 days of GPU).** 30M, 100M and 250M models for 4 epochs, plus the Muon and weight-decay A/B. Output: a BPB-vs-size curve and leakage probe results.
- **M6, Main runs (about 1-2 weeks of GPU, estimate).** Experiments A and B at the chosen size: 1 seed at 100M plus 3 seeds at 30M, or 3 at 100M if throughput allows. Also the score-only control and a Dvořák/ragtime-text ablation.
- **M7, Generation and analysis (1 week plus the panel).** Arms A-E, statistics and the listening test. Output: the results report, including null results.

**Risks.**
1. **Too little clean score data.** Mitigate with the 30M fallback, transposition and heavy regularization.
2. **Silent leakage** through mis-dated items or editorial layers. Mitigate with the registry, audits and gates, and treat any positive result with suspicion until it is audited.
3. **Memorization dressed up as novelty.** Mitigate with copy checks and the selection-aware null.
4. **Ragtime confound.** Mitigate with Experiment B.
5. **Throughput under contention.** Mitigate with M0, checkpoints and a smaller fallback.
6. **Mirror failures on multi-GB first fetches.** Mitigate with ranged and resumable downloads.
7. **License exposure.** Applies to IB-derived text and NC/ND corpora.
8. **Biased evaluators.** CLaMP 3 and human raters know jazz. This is fine for scoring but makes every judgment hindsight.
9. **A likely null result.** Mitigate by pre-registering so that a null is publishable.

**Open questions for the owner.**
1. **Cutoff policy.** Run both A (≤1899, ragtime included) and B (≤1890, no ragtime), or only one?
2. **Text or not.** Should the primary model read prose (theory plus general English), with a score-only control? Or should it be score-only, which is cleaner but drops the "music theory" goal? English-only, or also French and German treatises?
3. **License posture.** Is IB-derived text (`mhla/pre1900-corpus`) acceptable? Our default avoids it by using CC0/PD text. Are non-commercial and no-derivatives corpora (DCML, Essen, BMdataset, MTC) acceptable for a private research experiment?
4. **Success criterion.** Sign off on §6 before training.
5. **Downloads.** Will you download, or request mirrors for, IMSLP/Wikidata date metadata, IA treatises, VMP, BMdataset, pre-1900 ragtime scores and the post-1900 jazz references?
6. **Post-1900 printings of older folk repertoire** (O'Neill 1903, Meertens field recordings): include or exclude? We recommend excluding them.
7. **Era tokens.** Should a composer or decade header token be trained? It allows period prompting but frames the task. We recommend not, at least in the default.
