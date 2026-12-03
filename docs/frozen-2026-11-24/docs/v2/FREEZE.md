# v2 pre-registration freeze

**Frozen by the director on 2026-11-23, before any v2 model was trained (size ladder included) and before any v2
generation existed.**

| Item | Value |
|---|---|
| Protocol | `docs/v2/PREREGISTRATION.md` (sha256 `a8ab4d211fc63b1323a2a571b33c5dd199d585a397dc6ded9275a4b777204bae`) |
| Machine-readable twin | `docs/v2/prereg.json` (sha256 `dbae70004caad11dc94416ab882fc0a7fc3a6d9bdcff253cf651133451f465ba`) |
| Power file | `docs/v2/power.json` (sha256 `c48bc55a8477d4d56009df3facb42ce43a317b1bcbcc46344dd7102e9ffab1a7`) |
| Copied from | eval lane commit `ab5ea01` (`eval/v2/`, branch claude/lane-eval-da2024), byte-identical |
| Judge 1 agent | `.claude/agents/music-judge.md` (sha256 `458fb4a9d5e328fcf6235451a448983b8bbbf67faba31c54f783c8176c33803b`), committed with this freeze |
| A4 data rule | `docs/v2/A4-RULE.md` (sha256 `e631adcbacb08fc33d4b5122234e4e57d2ce4ed90cb3265b3264550e2c9e793a`), committed before the data lane's class report |
| Data frame | data lane FRAME.md rules `b24f86e`, draw `20791c5`, amendments A1-A3 `d91650e` (cited in section 2 by full sha256) |
| Data builds pinned | v1.4.2 (`e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21`) for the ladder and ablation; v2 = null until the manifest amendment, before any training on v2 data |
| Reviews | eval lane leakage-auditor: final audit CLEAN WITH NOTES, addendum CLEAN WITH NOTES, verification of every should-fix item; fact-checker: no wrong number (review log in the protocol). The last commit (`ab5ea01`, auditor-proposed wording for V-1/V-2) was not re-audited; the director reviewed it |
| Owner sign-off | 2026-11-23 ~14:50 UTC, plan rev 3 "Approved, use the whole card up to 42 GiB"; S6-auto "Both judges" |

Director rulings recorded with this freeze (to be appended as Amendment 1 by the eval lane, verbatim):
- **N-3 (calib1890 exclusion):** catalogue subject headings (e.g. LoC "Ragtime music", "Cakewalks", "Coon songs",
  "Two-steps") may be used to **exclude** records from calib1890 only, never to admit, tag or exclude anything else.
  Each exclusion is logged with its heading, and the count is reported.
- **A4:** as `docs/v2/A4-RULE.md`.

Rules from here are as phase one's `docs/FREEZE.md`: these files are not edited; every change is a dated, reasoned
amendment appended to `docs/v2/PREREGISTRATION.md` section 18 and committed separately. The model lane's trainer
refuses v2 configs unless `docs/v2/PREREGISTRATION.md` and `docs/v2/prereg.json` are committed on main and unchanged.
The heading's "DRAFT" wording is left as copied so the files stay byte-identical to the eval lane's.
