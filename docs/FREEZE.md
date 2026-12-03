# Pre-registration freeze

**Frozen by the director on 2026-11-22, before any model was trained on the real corpus.**

| Item | Value |
|---|---|
| Protocol | `docs/PREREGISTRATION.md` (sha256 `4ce8c02de8969331a2cec77435ce46444a78fff7434c359d04fae21b3f9782e7`) |
| Machine-readable twin | `docs/prereg.json` (sha256 `27bc230e2595156018f7efde608165aec3caa000c9f387c828b6cbe857c686d6`) |
| Copied from | eval lane commit `c91aabf` (merged on main in `501f614`), byte-identical |
| Data build pinned | v1.4.2, `data/build/v1.4.2/manifest.json` sha256 `e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21` |
| Data verdict | data lane leakage-auditor, targeted v1.4.2 check: **CLEAN** (`data/build/v1.4.2/LEAKAGE_AUDIT.md`); model lane canary 0 hits on all four text files; both v1.4.2 tokenizers audited **CLEAN** |
| Owner sign-off on criteria | 2026-11-21, "start with defaults" (docs/INTENT.md, "Decisions accepted by the owner") |

Rules from here:
- `docs/PREREGISTRATION.md` and `docs/prereg.json` are not edited. Any change is a dated, reasoned amendment
  appended to the PREREGISTRATION.md "Amendments" section, committed separately, and flagged in reports; analyses not
  listed in the protocol are reported as exploratory.
- The model lane's trainer refuses `data/build` corpora unless these two files are committed and unchanged, and the
  data it trains on matches the pinned manifest (or a re-verified byte-identical equivalence).
- The heading's "DRAFT" wording is left as copied, so the files stay byte-identical to the eval lane's; this file
  records that they are frozen.
