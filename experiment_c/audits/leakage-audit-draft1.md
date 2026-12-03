# Leakage audit: Experiment C, draft-1 (cutoff 1750, targets 1760-1800)

**Verdict: BLOCKERS.** Three must be fixed before the tokenizer trains or the prereg is frozen:
- **B1 and B2 (data).** About 39 `c_train` records are post-1750 material or have no usable date. They carry the
  target style.
- **B3 (arm C only).** Arm C's selection uses population thresholds that were chosen after seeing how they treat the
  real 1760-1800 targets.

The tokenizer, the ABC canonical subset, arm A and the target import paths are clean.

Auditor: `leakage-auditor` agent, 2026-11-24, about 05:50-06:10 UTC. The audit is read-only. Its only output is this
file; scratch files are under `$TMPDIR`.

**What was audited.** Worktree `great-gauss-e54f64`, HEAD `e4892df`, which landed during the audit. Every audited file
on disk is byte-identical to HEAD.
- PREREGISTRATION.md `b34bb796…`, prereg.json `5cc1e826…`.
- Derived corpus files match `build/BUILD.json`:
  - train `c3dad5cc…`, val `ee9ad4d7…`, test `1245529b…`;
  - targets `8b4fbef1…`;
  - id lists match `split_summary.json`.

## Findings, by severity

| # | Sev | What | Where / evidence | Fix |
|---|---|---|---|---|
| B1 | **high** | **Erk, *Deutscher Liederschatz*: 19th-century piano settings in `c_train`.** The 7 settings are by Ludwig Erk (Peters, c.1859-1872), but each is dated by its melody's `!!!ODT` (~1750, 1702, 1743, 1724, "1717-1745", ~1750, 1730). Two are "~1750", which is circa and could be after 1750. The lyrics dates in the headers are later still: 1780, 1793, 1825, 1829. The notes are Erk's 4-5 voice block-chord accompaniment, a post-1750 texture. They score above the real targets on the galant cadence: `c_cadential64` mean **2.74** against 1.73 for the targets and 0.22 for `c_train`. | Ids `craigsapp__erk-liederschatz:kern/erk{032,098,137,146,157,180,419}`, all in `c_train`, 1,485 notes. Raw headers: e.g. erk032 `!!!ODT: ~1750`, `!!!LDT: 1780`, `!!!OCL: Erk, Ludwig`, `!!!GCO: Deutscher Liederschatz, Band 1`. Root cause: data `src/mtdata/kern.py:49-50`, `collection_year=(1890, "Erk, Deutscher Liederschatz (Peters, c.1859-1872); ODT per song when present")`. That rule is fine for 1909, wrong for 1750. | Exclude the whole source `craigsapp/erk-liederschatz` from the C pool. An arrangement collection is dated by its printing (>= 1859), never by its melody. Add this as a rule in `split.py`, not as an id list. |
| B2 | **high** | **Polish-archive composers whose "death" year is a floruit end, an approximate year, or an impossible lifespan.** These records are admitted as `composer_death_upper_bound`. For a floruit end (`>`), the year only says the composer was still active then, so it is a lower bound on activity, not an upper bound on composition. `split.py` applies `lifespan_ok` to targets only (`split.py:113-118`), never to the C pool. Near the cutoff: **Szczurowski** (20 records; CDT `1716/08/15-~1733`, i.e. dead at about 17 with 20 sacred works; RISM `pe30017605`. From memory, not verified here, he is documented into the 1770s). **Staromiejski** 7 (`<1737->1737`), **Krassowski** 1 (`<1737->1737`), **Hermanowski** 1 (`<1741->1743`), **Siwiński** 1 death-dated (`<1725->1725`; his 20 other records are PDT-dated 1726-1729, *after* the recorded "death", which shows the field is a floruit), **Fierszewicz** 2 (`<1702->1734`). The profiles are galant: Szczurowski `c_drum_bass` **0.477** (targets 0.084, `c_train` 0.018), `c_mel_acc_contrast` 0.346 (targets 0.280), `c_cadential64` 1.83 (targets 1.73). Staromiejski, Krassowski and Hermanowski: `c_drum_bass` 0.321, `c_broken_chord` 0.174 (targets 0.164). | Szczurowski: 17 `c_train`, 3 `c_test`, 36,228 notes (e.g. `pl-sa--172-a-v-2--001-001_szczurowski-jacek--msza-swiateczna-kyrie`, `!!!PDT:` empty). Staromiejski: 6 train, 1 val, 29,237 notes. Over the whole pool, **116 records (131,190 notes)** have a death bound that fails `lifespan_ok`, is a floruit `>`, is approximate `~`, or has no birth. **41 of them (75,439 notes; 35 train / 2 val / 4 test) are dated >= 1700.** The others are pre-1700 and cannot carry galant style. | Apply one date-evidence rule to the C pool: a `composer_death_upper_bound` date counts only if the death year is real. That means no floruit `>`, no `~` death, and `lifespan_ok(birth, death)` true. The minimum is dropping the 41 records dated >= 1700; dropping all 116 is the symmetric choice. **Do not choose which records to drop by their target scores** (`features_real.csv.gz`): that would be detector-driven curation (rule 4). I used the scores only to size the problem. Then re-run `split.py --write-build`, `guard_numbers.py` and `validate.py` under the rules already registered, and accept the outcome mechanically. |
| B3 | **high (arm C)** | **Arm C's selection filter was tuned on the targets.** Step 3 of PREREGISTRATION.md section 5.2 (line 219; `prereg.json` `arms.C.steps[1]`) keeps samples by the section 4.3/4.4 population. Both parts of that population were changed after measuring their effect on real 1760-1800 pieces: (a) the groove floor was dropped because it removes 32% of targets (line 140); (b) the guard was moved from p99/p1 to the `c_train` extremes because p99/p1 removed 9.4% of targets against 6.0% of `c_train` (line 168; `guard_numbers.py:6-8`). Both changes keep more target-like samples. Charter rule 5 requires selection to be "automatic and blind to post-cutoff knowledge", and the style profile of the 1760-1800 targets is that knowledge. Arm A has no selection, so there it is only an analysis choice (M1). | The registered pre-validation rule is DESIGN.md section 7, line 198 ("the coherence floors (p10 of `c_val`)", committed in 8592757 before any target was scored). | Arm C's primary selection uses the DESIGN.md section 7 rule as committed: the P1 two-part floor, voice bound, NLL floor, novelty. Run the post-validation population as a second selection of the same frozen pool. It is cheap and the generations are unchanged. Report both, verdict on the primary. Record this in "Changes from DESIGN.md". |
| M1 | medium | **Item 5: the analysis-floor change is a forking path, not a leak, for arm A.** Nothing reaches the model, and the reason given is sound: the groove floor is style-dependent and biases this test toward a null. But the disclosure is incomplete. **Two** target-informed changes were made in sequence (the floor, then the guard), plus a third look in section 4.5 at target separation under the new population. All of them move the same way. The section 4.4 heading still says "knowledge-free", and the thresholds were picked by their target-side removal. "Changes from DESIGN.md" (line 315) lists only 4.3: it omits the guard re-tuning, the 4.5 re-check, and the fact that step 3 of section 5.2 and S3c now depend on the change. | PREREGISTRATION.md:136-153, 156-177, 179-190, 315-318; `guard_numbers.py:6-8` | Rename 4.4 to "computed from `c_train`; threshold *choice* informed by target-side removal". Say that three population variants were examined (P1 floor; bar validity + p99/p1 guard; bar validity + extreme guard) and that the choice was made after seeing target removal rates. Report the arm A verdict under both P1's floor and the new population in the headline table. If they differ, the verdict sentence says so. Freeze the guard as "max/min of `c_train`", and recompute it only mechanically after B1/B2. List every change in the "Changes" section. |
| M2 | medium | **The trainer's date gate is weaker than the split rule.** `check_record` uses `earliest = min(year, first_pub_year)` (`model/src/mtmodel/corpus.py:166`). The split uses `max(...)`. No live leak today: 0 of 3,432 pool records have `first_pub_year > 1750`. But once `"c1750": 1750` is added (`corpus.py:24`), a record with year 1748 and first print 1790 would pass the gate. | `corpus.py:166-168` | For c1750, gate on `max(year, first_pub_year)` or on `expc_availability_year`. Note: changing it for main1909/calib1890 is the model lane's call. |
| M3 | medium | **Polish PDT dates that look copied from the floruit.** **Zieleniewicz** has 4 records with PDT 1724 = the *start* of CDT `<1724->1763`, so the composer was active after 1763. **Habermann** has 1 (PDT 1748; floruit `<1738->1762`). **Lechleitner** has 24 records (55,997 notes), placeholder lifespan `~1700-~1800`, PDTs 1726-1741. These are distinct per source and plausible as manuscript dates. | e.g. `pl-kk--kk-i-482--001-001_zieleniewicz-mathias--msza-isza-kyrie` (`!!!PDT: 1724`, `!!!CDT: <1724->1763`); `pl-sa--257-a-vii-17_habermann-jan-piotr--lauda-sion` | Drop Zieleniewicz (PDT equal to the floruit start is not independent evidence) unless RISM gives a source date. Keep Lechleitner and Habermann, but disclose them. Either way, write the rule down: "PDT equal to the first CDT year is not a date". |
| M4 | medium | **The arm C import guard is planned but not written, and its list is short.** `select_c.py` does not exist yet. The forbidden list in PREREGISTRATION.md:229 omits `mteval.theory` (the chord labeller behind `c_harm_stasis`, `c_half_cadence`, `c_cadential64`) and `mteval.copying`. `tests/test_coherence.py:41-42` includes both. Neither list names `expc.validate` or `expc.validate_population`, which import `expc.targets` and `mteval.stats`. | PREREGISTRATION.md:229; test_coherence.py:41-42 | Align the prereg list with the test and add `expc.validate*`. Test the transitive import closure in a subprocess, not only the AST of one file. Today the closure of `expc.coherence` is `{expc, expc.coherence, mteval, mteval.piece}`, which is clean. |
| M5 | medium | **Per-piece target scores for every training record are committed.** `results/validation/features_real.csv.gz` has 8 targets × 3,203 `c_train` ids, plus `c_val`, `c_test` and the targets. This is exactly the channel that would let corpus curation (including the B1/B2 fix) or arm C read detector values. | committed in e4892df | Add a rule to the prereg: no data, tokenizer, training, prompt or selection step may read `results/validation/*` or `results/guard/guard_values.csv.gz` except `validate*.py`. Consider moving the CSV under an `eval_only/` directory so the corpus guard refuses it. |
| L1 | low | **Item 2: shared music across sets.** Against targets, nothing new beyond validation's 3 removals: 0 shared composer surnames, and 0 targets with a >= 4-bar span against `c_val`+`c_test` except one 4.0-bar / 9-note match (`musedata__humdrum-haydn-symphonies:kern/sym101c` ↔ a Siwiński Agnus), almost certainly chance. Within the pool, `c_val` has 1 piece with >= 4 bars copied from `c_train`: Lilius *Missa … Patrem* ↔ Lilius *Missa a 4 voci Credo*, 18.1 bars. `c_test` has 5: Palestrina *Canite tuba* prima/secunda pars, 20 bars; Siwiński Requiem ↔ Sanctus of the same Mass, 4.6 bars; three spurious 9-10-note matches. ASAP and humdrum WTC have 0 shared BWV numbers. | copy check with `mteval.copying` (commands below) | Not a post-1750 leak. Disclose that movements and partes of one work can straddle `c_train`/`c_test`, which slightly lowers the `c_test` originality baseline (S4c). |
| L2 | low (clean) | **Item 3: the canonical ABC is clean** in all four files. Headers are only X/M/L/K/V; inline fields only `[V:]`, `[M:]`, `[K:]`. There are 0 quoted strings or chord symbols, 0 `!deco!`/`+deco+`, 0 `%` comments, 0 `w:` lyrics, 0 URLs and 0 years in the body. The body character set is notes only. The 1,415 pool records flagged `editorial_sigs=i` have their editorial accidentals stripped at build (`build_scores.py:182`). `clef=baritone` (2 records) is new but harmless. | scan below | None. |
| L3 | low | **Essen** (90): every date is a recorded early print ("YYYY gedruckt …", 1504-1692), so it fits the availability rule. One record is an editor's simplified version: `ccarh__essen-folksong-collection:europa/deutschl/ballad/deut3149` ("vom Hg. vereinfachte Fassung"). **SEILS** (29) is dated by the 1582 *Il Lauro Secco* anthology; the composer field is empty but the music is 16th century. | raw `!!` comments | Optionally drop deut3149. |
| L4 | low | **DESIGN.md was edited after validation** (8592757 → e4892df). The edits are prose and fact-check corrections only (Heartz citation, Bach print history, drum-bass wording). Sections 3, 5 and 7 are unchanged. | `git diff 8592757 e4892df -- experiment_c/DESIGN.md` | Add a line saying post-validation edits are prose only, with that diff command, so the "fixed before" claim can be checked. |
| L5 | low | **Option P.** Bach and the other death-bounded composers with real lifespans are acceptable: the works were composed by 1750, the canonical ABC has no editorial layer, and the DDMAL chorales come from the Dörffel B&H edition of Bach's harmonisations. The Polish *Stabat Mater* (Pergolesi, 12 movements) has standard scoring and no sign of a later arrangement. B2 is where option P really fails. | — | Disclose B2's rule as part of option P. |
| L6 | low | `mtselect.select.novelty` uses `NearestNeighbors(n_jobs=-1)` (`eval/src/mtselect/select.py:101`), i.e. all 32 cores. This is a CPU-budget issue, not leakage. | — | Cap it at 4 for C runs. |

**No galant-era composer in the pool.** I checked C.P.E./J.C. Bach, Stamitz, Sammartini, Haydn, Mozart, Gluck,
Galuppi, Hasse, D. Scarlatti, Telemann, Rameau, Handel, Graun, Quantz, Tartini, Jommelli, Wagenseil, Monn, Benda,
Holzbauer, Porpora, Leo and Durante: **0 records**. The only hits are Pergolesi (d. 1736, 11 records) and the
16th-century Pietro Vinci and Innocenzo Alberti. 0 pool records have `year` or `first_pub_year` > 1750, and none
lacks a year.

## Answers to the six questions

1. **Post-1750 dates or composers.** No record is dated after 1750 and no galant composer is present. But B1 (Erk's
   19th-century settings) and B2 (floruit and approximate death years: Szczurowski, Staromiejski, Krassowski,
   Hermanowski, Siwiński, Fierszewicz) let in material that may well be post-1750 and that measurably carries the
   target style. M3 (Zieleniewicz) is weaker. Option P is otherwise acceptable (L5).
2. **Shared pieces.** None beyond validation's 3 against targets. The within-pool cross-split overlaps are minor (L1).
3. **Editorial content in the ABC.** None (L2).
4. **Can target quantities reach generation, sampling or selection?** No code path today. `expc.targets` is imported
   only by `validate.py`, `validate_population.py` and the tests. `expc.coherence` is detector-free, transitively.
   `mtselect` descriptors (pc12, iv25, on16, density) and its imports (`mteval.freezing`, `io`, `piece`) are
   knowledge-free. The selection *rule* is not, because its population thresholds were tuned on targets (B3). Gaps:
   M4 (import list) and M5 (the per-piece target CSV).
5. **The floor change.** For arm A it is a forking path with partial disclosure (M1). For arm C it is a leak into
   selection under charter rule 5 (B3). The direction of every change favours a positive result. The stated motive,
   avoiding a null bias, is legitimate, but it has to be shown with both populations side by side.
6. **Anything else.** The trainer date gate uses `min` (M2). Guard and validation numbers will move after the B1/B2
   fix, so the prereg must say now that they are recomputed mechanically under the frozen rule. S6c's `music-judge` is
   evaluation-only after freezing, which is acceptable as long as its scores never feed arm C or later generations.

## Commands run (all read-only; Python with `-I`; working directory `experiment_c/` unless noted)

```
sha256sum build/c1750/*.jsonl build/eval_only/*.jsonl results/split/ids_*.txt prereg.json PREREGISTRATION.md
git -C .. show HEAD:<file> | sha256sum            # each audited file vs HEAD e4892df
git diff 8592757 e4892df -- experiment_c/DESIGN.md
# pool scan: python3 -I on build/c1750/*.jsonl -> Counter of year_source, source, tags; year/fp > 1750; death > 1750
# raw headers (data worktree busy-brattain-21ebd2, read-only):
/usr/bin/grep -E '^!!!(OTL|ONB|ODT|OCL|COM|LYR|LDT|GCO)' data/raw/github/craigsapp__erk-liederschatz/kern/erk{032,098,137,146,157,180,419}.krn
/usr/bin/grep -E '^!!!' data/raw/github/pl-wnifc__humdrum-polish-scores/pl-kk/kern/pl-kk--kk-i-482--001-001_zieleniewicz-*.krn
# Polish CDT/PDT classifier: parse !!!CDT death part; flag '>' floruit, '~' approx, expc.split.lifespan_ok False
/usr/bin/grep -n "erk-liederschatz" -A1 data/src/mtdata/kern.py          # kern.py:49-50
# features of suspect groups: pandas over results/validation/features_real.csv.gz (severity only, no decision)
# ABC subset: regex scan of every record for header letters, inline fields, quoted strings, !deco!, %, w:, URLs, years
# copy check: mteval.copying CopyIndex(c_train) for c_val/c_test; CopyIndex(c_val+c_test) for targets (37 s, 1 core)
python3 -I -B -m pytest -q -p no:cacheprovider tests/test_coherence.py       # 4 passed
python3 -I -B -c "import sys; sys.path.insert(0,'src'); import expc.coherence; print([m for m in sys.modules if m.startswith(('expc','mteval'))])"
/usr/bin/grep -rn --include='*.py' "expc\.targets|features_real" ..           # importers of the targets
/usr/bin/grep -n "earliest = min\|CUTOFFS = " ../model/src/mtmodel/corpus.py
```

The copy-check script is at `$TMPDIR/.../scratchpad/copycheck.py`. It builds `CopyIndex` with the default k=8 and
reports `longest_copy(...).longest_bars >= 4`.

**Not verified:**
- Szczurowski's real dates. I used the record's own impossible lifespan; check RISM `pe30017605`.
- The RISM source dates behind the Polish PDTs.
- Whether the Erk melodies marked "~1750" were printed by 1750. Moot once Erk is excluded.
