# Public timestamps of the pre-registrations

Each gist below holds the SHA-256 of one manifest file in this folder. Each manifest lists the SHA-256 of every
frozen pre-registration file as it stood on that date. To check a timestamp: hash the manifest and compare the
result with the gist, then hash each listed file and compare it with its line in the manifest.

| Date (UTC) | Gist | Manifest | sha256 of the manifest |
|---|---|---|---|
| 2026-11-24 07:59:58 | https://gist.github.com/FavioVazquez/76f4537b0f565d0d60ce8fa1c71aa69c | `docs/FROZEN-HASHES-2026-11-24.txt` | `9f795c5a9336eaf6e4033eae6d81534bbf8ed05c1d803e709aa83d8f2ed80ff1` |
| 2026-11-26 03:23:40 | https://gist.github.com/FavioVazquez/1dae6766edbe1ae7d4ff4ba26e2bc967 | `docs/FROZEN-HASHES-2026-11-26.txt` | `3256844748928ede2556d1e043220e1562b21e28999a7a811cedf7db0d7f8ec8` |
| 2026-11-30 04:38:17 | https://gist.github.com/FavioVazquez/e4b6ce3d0e0f3910c2268fd4ef0f035c | `docs/FROZEN-HASHES-2026-11-30.txt` | `763550513060f1331d3e50ada6fa378898e8ef08bdcb6999055a9ec57d62c0ea` |

The 2026-11-24 manifest records the bytes at each file's freeze commit. The public repository has no history, so
those frozen bytes ship in `docs/frozen-2026-11-24/`, at the same paths; each copy hashes to its line in the manifest.
The v2 and Experiment C protocols are byte prefixes of their current files. Phase one's frozen protocol ends with an
"Amendments" heading followed by the placeholder "(none yet)". Its first amendment replaced that one placeholder
line, and every other frozen line is unchanged (check with `diff`). The 2026-11-26 manifest's bytes ship in
`docs/frozen-2026-11-26/` (v2 Amendment 7 later extended `docs/v2/PREREGISTRATION.md` and `docs/v2/amendments.json`;
the JSON list's closing bracket moved, so its 2026-11-26 bytes are kept there). The 2026-11-30 manifest records the
current files as they ship.

The second gist's first revision (03:23:40) omitted the hash line by mistake; revision 2 (03:23:52) added it.
Files amended after a manifest's date no longer hash to that manifest's line, by design. The frozen bytes are kept
as shown above.
