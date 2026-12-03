# v2 stage-5 final report: main1909

The final v2 stage-5 report: the confirmatory report (PREREGISTRATION v2 sections 10-16) with its pre-registered sensitivity reruns merged in (`eval report-v2-merge`), published as it was made except that machine paths are redacted. Read `report.md`; `report.json` holds every number. The fact-check is `FACT_CHECK.md`.

## Provenance

- eval code at report time: `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`; protocol commit: `cff4acd510021c327434e723f4ae960b5a0dbe43`.
- merged and published at eval commit `477ba5b72e7a9c13e815159fd23bb15a8815b833`; report facts re-read from eval/v2/report_facts.json (sha256 `184d4fb4d8ba8eca2e6d3afd9fac1b45c293109bdbff2d1e7a42da28c4c24383`).
- source reports (git-ignored run folders, not published):
  - `runs/report-v2-main1909/report.json`: sha256 `6b845674062b229f007e30a077e5903150b2b892f7b103b731012117e7a48ce9`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`
  - `runs/report-v2-main1909/s6refresh/report.json`: sha256 `17c2a947c0b9b8a8fc1810701a7ab9f702ee9d14c693682239d01505aaea4b79`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`; S6 block recomputed later by report-v2-s6-refresh (commits in report fact s6_gate_collection)
  - `runs/report-v2-main1909-strict_coherence/report.json`: sha256 `4e2733a21d790f282ab1678a3409e0f165f771fa6a422c0f760f69b451eb5b64`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`
  - `runs/report-v2-main1909-strict_coherence/s6refresh/report.json`: sha256 `da33c8bcc09ce9a3a64e6009afb9412482b74c126f3579684b1353e5ddd8410d`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`; S6 block recomputed later by report-v2-s6-refresh (commits in report fact s6_gate_collection)
  - `runs/report-v2-main1909-no_omr/report.json`: sha256 `c3bf41c0ddae0621fcb73948dfcc2a732d65b8324ae87f2dd200d93998b5e94d`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`
  - `runs/report-v2-main1909-no_omr/s6refresh/report.json`: sha256 `65a813c1d37a92e55bb83f823283402c522a72d3c3005a41fcba15ff70fbf34c`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`; S6 block recomputed later by report-v2-s6-refresh (commits in report fact s6_gate_collection)
  - `runs/report-v2-main1909-arm_C_phase_one_rule/report.json`: sha256 `7d621e20b7029190f95beca3bc6cedf00d26bf3a134b503464dbd268b1f9a604`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`
  - `runs/report-v2-main1909-arm_C_phase_one_rule/s6refresh/report.json`: sha256 `f262b07a4c55e843ec0662e006b34229159feb8f647c2d39b1413a27ef965b31`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`; S6 block recomputed later by report-v2-s6-refresh (commits in report fact s6_gate_collection)

## Redaction note

Only paths changed, as in phase one: a path into a lane's worktree became a lane prefix plus the repository-relative path (`model-lane:runs/gen-v2-main1909-A-s0` is `runs/gen-v2-main1909-A-s0` in the model lane's worktree; likewise `eval-lane:` and `data-lane:`). `report.md` is rendered from the redacted `report.json` by the report's own renderer, so a path the original rendering had shortened (to a home-relative path, or to a repository-relative path for the eval lane's own worktree) now carries its lane prefix too. Masking every path in both versions leaves them identical (checked by `eval/scripts/publish_v2.py`). `paths` counts the lane-prefixed paths in the published file.

| file | sha256 original (merged) | sha256 published | paths |
|---|---|---|---|
| report.json | `576616eb3c7f6420ea434feef0ce548015c3434c4e53db265178b184b58fe1cd` | `78cae7ee7f2030776e8d9d9fb9df014e095ae7a2ddcb5ba998b8e5bac4cf8219` | 363 |
| report.md | `a8d8284f55db366c74cdf8cd617edcb1336f27387d7cc903b534dbda4fb16151` | `12fd611ebd889b3604bb705f4aa4d018e7a2748bcf862358eb70dd27b3d85977` | 87 |

S6-auto scored sets: `eval/results/v2/s6/main1909/` (keys and judge-1 rows).

The generated sample pools are not published with this report; they follow after launch, once the copy-disqualified samples are removed and the text lines are checked against the text corpus (owner ruling 2026-12-02; report fact v2_samples_held).
