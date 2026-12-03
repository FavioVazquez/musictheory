# Experiment C pre-registration freeze

**Frozen by the director on 2026-11-24, before any Experiment C tokenizer, data preparation or model existed.**

| Item | Value |
|---|---|
| Protocol | `docs/expc/PREREGISTRATION.md` (sha256 `53cd52bd502d56866e60315fb14aae2308aeb175bdb449f5e5ada1cea1cb0776`) |
| Machine-readable twin | `docs/expc/prereg.json` (sha256 `76b46d7938961be0c6b9d9609708f817d264768c33aee7cc7f439716061d2162`) |
| Copied from | expc lane commit `0eea683` (branch claude/great-gauss-e54f64), byte-identical |
| Data build pinned | `experiment_c/data/build/c1750-v1/manifest.json` sha256 `5276c16acfcacf791f841675ac24bbc50ee4ab7ec26632d5bf82c0f420bf201f` (derived read-only from data build v1.4.2) |
| Reviews | expc leakage-auditor: draft-1 BLOCKERS (fixed), draft-2 CLEAN WITH NOTES, draft-3 diff CLEAN WITH NOTES; fact-checker on historical wording. The final two fail-closed vendor patches (`0eea683`, the auditor's own N1/N2 fixes) were reviewed by the director, not re-audited |
| Owner | lane started by the owner 2026-11-24 from the director's proposal; "you have my approval on all of this and things needed" (2026-11-24 ~05:05 UTC) |

Director rulings recorded in the protocol: dating option P (composer-death bound, a stated departure from the main
experiment's availability rule, with a print-dated sensitivity); trainer vendored from model lane `5e95ac4`; GPU only in
windows when no v2 job of ours runs, v2 has priority. Rules as `docs/FREEZE.md`: no edits, dated amendments appended.
Experiment C is a calibration: it never changes the wording of any phase-one or v2 verdict.
