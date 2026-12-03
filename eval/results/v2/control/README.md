# v2 stage-5 final report: control

The final v2 stage-5 report: the score-only control's descriptive report (scored against main1909, never as a baseline; PREREGISTRATION v2 section 16) with its strict_coherence and no_omr reruns merged in (`eval report-v2-merge`), published as it was made except that machine paths are redacted. Read `report.md`; `report.json` holds every number. The fact-check is `FACT_CHECK.md`.

## Provenance

- eval code at report time: `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`; protocol commit: `cff4acd510021c327434e723f4ae960b5a0dbe43`.
- merged and published at eval commit `477ba5b72e7a9c13e815159fd23bb15a8815b833`; report facts re-read from eval/v2/report_facts.json (sha256 `184d4fb4d8ba8eca2e6d3afd9fac1b45c293109bdbff2d1e7a42da28c4c24383`).
- source reports (git-ignored run folders, not published):
  - `runs/report-v2-control/report.json`: sha256 `061dfc7ded84656a31f926788907148734fedb22277703b481818c59bbf67319`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`
  - `runs/report-v2-control-strict_coherence/report.json`: sha256 `8b3f0cfc3e2924a286f9b9eecb345e144b5e5b0ed5fa45d51cdb8ccc596ac9ba`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`
  - `runs/report-v2-control-no_omr/report.json`: sha256 `c6979507f0b61a6c675338302357d626fcb629b7cce37e36fe0292ead6dc706c`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`

## Redaction note

Only paths changed, as in phase one: a path into a lane's worktree became a lane prefix plus the repository-relative path (`model-lane:runs/gen-v2-main1909-A-s0` is `runs/gen-v2-main1909-A-s0` in the model lane's worktree; likewise `eval-lane:` and `data-lane:`). `report.md` is rendered from the redacted `report.json` by the report's own renderer, so a path the original rendering had shortened (to a home-relative path, or to a repository-relative path for the eval lane's own worktree) now carries its lane prefix too. Masking every path in both versions leaves them identical (checked by `eval/scripts/publish_v2.py`). `paths` counts the lane-prefixed paths in the published file.

| file | sha256 original (merged) | sha256 published | paths |
|---|---|---|---|
| report.json | `d68b97ba55e988b0cd66b9092e083869139a2ffa3702905027695d0c00340622` | `1e00bf32540036a1949e7d42b159b8f0f2d842ef1cb1a6640c071caf553f092e` | 12 |
| report.md | `123a2fd6c887206efd9ea6977d4c509cd1519d4b1491da70627773d89e3f4858` | `e3ce5ab26de8f8ea1e96b0104e69a778ba2056519b1e2f23ffc87322980ac7ef` | 7 |

The generated sample pools are not published with this report; they follow after launch, once the copy-disqualified samples are removed and the text lines are checked against the text corpus (owner ruling 2026-12-02; report fact v2_samples_held).
