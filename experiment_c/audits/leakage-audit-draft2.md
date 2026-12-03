# Leakage audit: Experiment C, draft-2 (fix verification only)

**Verdict: CLEAN WITH NOTES.** The three draft-1 blockers are fixed. One rule gap remains: 2 Fierszewicz records are
still in `c_train` (N1). It is small and not a blocker, but it should be closed or disclosed before the freeze.
M2, M4 and M5 are now written commitments. They still have to be checked in code at the tokenizer and selection
audits.

Auditor: `leakage-auditor` agent, 2026-11-24. This is a fix-verification pass only, not a new full audit. It is
read-only, and its only output is this file.

**What was audited.** Commit `55fc228`; the working tree is clean for `experiment_c/`.
- Derived files match `build/BUILD.json`:
  - train `e6be4a4f…` (3,147 records);
  - val `ccec4ecc…` (83);
  - test `9e4130a0…` (141);
  - targets `988c65f2…` (212).
- `results/split/ids_*.txt` match `split_summary.json`.
- PREREGISTRATION.md `7aff2d81…`, prereg.json `ea6801f8…`.

## Blockers from draft-1

| # | Status | Evidence |
|---|---|---|
| B1 Erk | **fixed** | `split.py` `EXCLUDED_SOURCES` is checked first in `classify()`. There are **0** `erk-liederschatz` records in `build/c1750/{train,val,test}.jsonl` and `build/eval_only/target_1760_1800.jsonl`. `split_summary.json` shows 216 Erk records excluded: 7 from the pool and 21 from the targets. The targets fell from 233 to 212 (`git diff e4892df 55fc228 -- results/split/ids_target.txt`: `erk008` … `erk416`). Removing those 21 targets is also correct: they were 1760-1800 Lieder in Erk's 19th-century settings, so the held-out style sample had been contaminated too. |
| B2 floruit deaths | **fixed for the named cases, one gap** | 0 records remain for Szczurowski, Staromiejski, Krassowski or Hermanowski. The one death-dated Siwiński record is gone; his 20 PDT-dated records stay, by design. 54 records are excluded under "dated only by a composer death that is not a usable lifespan". **Gap (N1):** Fierszewicz's 2 records (`pl-kk--kk-i-11--006_fierszewicz-daniel--o-salutaris-hostia`, `pl-kk--kk-i-376--003_fierszewicz-daniel--adoro-te-devote`; `c_train`, 306 notes, year 1734, `composer_death_upper_bound`) are **still in `c_train`**. Their CDT is `<1702->1734`, a floruit. It spans 32 years, so it passes `lifespan_ok` (>= 25 years, not a placeholder). `lifespan_ok` measures span length; it cannot see the `>` / `~` markers, because the build's `composer_death` field drops them. So the comment at `split.py:111-113` ("floruit ends … are not death dates") states a stronger rule than the code applies. The same mechanism keeps Różycki (9 records, `~1635-~1703`, approximate death). He is a 17th-century composer, so there is no galant risk. |
| B3 arm C selection | **fixed; sufficient** | Section 5.2 step 3 now uses population R, the P1 two-part floor from DESIGN.md at 8592757. `prereg.json` agrees: `arms.C.selection_population: "R"`, step "population R floor", and `C-N.exploratory: true` on the same frozen pools. Arm C-N gets its own selection-aware null and no verdict. This meets charter rule 5 for the headline arm C: no selection threshold that carries a verdict was chosen with target knowledge. The R floors were recomputed mechanically on the corrected `c_val` (0.6104 → 0.6088 bar validity, 0.9265 → 0.9264 groove), with the rule unchanged. That is fine. |

## Medium items from draft-1

| # | Status | Evidence / note |
|---|---|---|
| M1 | **fixed** | Section 4.3: a verdict wording holds only if it holds under both R and N, and otherwise the weaker one is the headline (`prereg.json` `verdict_rule`). The disclosure now names both post-validation choices and the section 4.5 re-check. The section 4.4 heading no longer says "knowledge-free". This closes the forking-path concern: N can only lower the verdict, never raise it. |
| M2 | **committed, not yet implemented** | Section 3 Gate bullet and `prereg.json` `date_gate: "max(year, first_pub_year) <= 1750"`. `model/src/mtmodel/corpus.py:166` still uses `min`; that is the model lane's file. Precondition: verify it at the tokenizer audit, before any C training. |
| M3 | **disclosed; acceptable** | Section 10 discloses PDT-dated floruit cases (Zieleniewicz). I withdraw part of my draft-1 reasoning. A PDT equal to the floruit start is what you would expect when RISM derives the floruit from the earliest dated source, so it is not evidence of copying. |
| M4 | **committed, not yet implemented** | Section 5.2 and `prereg.json` `isolation.forbidden_imports_transitive` list `expc.targets`, `expc.validate`, `expc.validate_population`, `expc.guard_numbers`, `mteval.features`, `mteval.theory`, `mteval.stats`, `mteval.report`, `mteval.classifier` and `mteval.copying`. That list is complete. `select_c.py` and its test do not exist yet, so check them before generation. |
| M5 | **committed (rule only)** | Selection may not read `results/validation/` or `results/guard/guard_values.csv.gz`. Small wording error: `guard_values.csv.gz` holds bar validity, run and distinct share, not target scores. The target scores are in `results/validation/features_real.csv.gz`, which is still committed there. Enforcement depends on the future `select_c` test. Make that test also check that `select_c.py` opens no path under `results/`. |

## Remaining pool records dated 1700 or later whose composer dates look like a floruit

All of these are Polish archive records with a recorded `!!!PDT` (manuscript or publication year), except the 2
Fierszewicz and 9 Różycki records, which are death-dated (see N1). Anonymous records (Anonim 6, M.M. 4) have no
composer dates, and Stachowicz (1658-1699, PDT 1707, a posthumous copy) does not count here.

| composer | CDT | records (train/val/test) | notes | PDT years |
|---|---|---|---:|---|
| Lechleitner, F. S. | `~1700-~1800` | 24 (17/6/1) | 55,997 | 1726-1741 |
| Siwiński, A. | `<1725->1725` | 20 (15/2/3) | 18,458 | 1726-1729 |
| Boczkowski, K. | `~1650-~1749` | 3 (0/1/2) | 7,182 | 1700 |
| Krzewdzieński, P. | `<1722->1723` | 1 (1/0/0) | 5,083 | 1723 |
| Kobierkowicz, J. | `<1721->=1735` | 3 (3/0/0) | 4,161 | 1740 |
| Sieprawski, P. | `<1706->1737` | 1 (1/0/0) | 3,932 | 1716 |
| Kraus, J. | `<1736->1736` | 1 (1/0/0) | 1,957 | 1747 |
| Zieleniewicz, M. | `<1724->1763` | 4 (4/0/0) | 1,914 | 1724 |
| Habermann, J. P. | `<1738->1762` | 1 (1/0/0) | 860 | 1748 |
| **total** | | **58 (43/9/6)** | **99,544** | |

In `c_train` these are 43 records and 67,032 notes, **2.79%** of `c_train`'s 2,399,994 notes.

**I consider this acceptable.** A PDT dates the source itself. It bounds the composition from above whatever the
composer's floruit says, which is how the charter dates works (by composition or publication date, not by guess).
The remaining risk is a wrong PDT, and that is disclosed in section 10. Two improvements are worth making before the
freeze:
- add this count (58 records, 99.5k notes, 2.8% of `c_train` notes) to section 10, so the limitation can be checked;
- the director may want to spot-check Lechleitner (the largest share) against RISM.

## Notes to close before the freeze

- **N1 (low).** Close the floruit gap with a target-blind rule. Either read the raw `!!!CDT` death marker in
  `split.py` (pool records dated by composer death whose death is `>` floruit are excluded; this drops Fierszewicz,
  2 records, and nothing else that is dated >= 1700), or disclose the 2 records in section 10. Also correct the
  `split.py` comment and the Changes section, which currently state the stronger rule. Do not pick the records by
  their target scores.
- **N2.** M2 and M4 must be verified in code: the trainer gate uses `max`, and the transitive import test for
  `select_c.py` exists.
- **N3.** M5 wording (`guard_values.csv.gz` holds no target scores), plus the `results/` path check in the
  `select_c` test.

## Commands run (read-only; working directory `experiment_c/`)

```
git log --oneline -4; git status --short experiment_c; git diff --stat e4892df 55fc228 -- experiment_c
sha256sum build/c1750/*.jsonl build/eval_only/*.jsonl results/split/ids_*.txt PREREGISTRATION.md prereg.json
git diff e4892df 55fc228 -- experiment_c/src/expc/split.py experiment_c/results/split/ids_target.txt
python3 -I  <count Erk records and named composers per set; classify raw !!!CDT of pool records dated >= 1700
             (data worktree busy-brattain-21ebd2, read-only) for '<' / '>' / '~' / span < 25 / PDT outside lifespan>
python3 -I -c "<split_summary.json exclusions>"; guard_numbers.json; head results/validation/VALIDATION.md
sed -n '/^### 4.3/,/^### 4.4/p;/^### 5.2/,/^## 6/p;/^## 10/,$p' PREREGISTRATION.md
python3 -I  <prereg.json arms / isolation / date_gate / verdict_rule; c_train note share of the PDT-floruit group>
```
