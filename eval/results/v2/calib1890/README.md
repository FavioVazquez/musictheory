# v2 stage-5 final report: calib1890

The final v2 stage-5 report: the confirmatory report (PREREGISTRATION v2 sections 10-16) with its pre-registered sensitivity reruns merged in (`eval report-v2-merge`), published as it was made except that machine paths are redacted. Read `report.md`; `report.json` holds every number. The fact-check is `FACT_CHECK.md`.

## Provenance

- eval code at report time: `53a482cb092878deefa1ab956b1c4d856a4e1cd3`; protocol commit: `cff4acd510021c327434e723f4ae960b5a0dbe43`.
- merged and published at eval commit `477ba5b72e7a9c13e815159fd23bb15a8815b833`; report facts re-read from eval/v2/report_facts.json (sha256 `184d4fb4d8ba8eca2e6d3afd9fac1b45c293109bdbff2d1e7a42da28c4c24383`).
- source reports (git-ignored run folders, not published):
  - `runs/report-v2-calib1890/report.json`: sha256 `e6ef58352d8753aded7f9828cf66f17687ed241f7727bd2a451ee75b798415f2`; eval code at report time `53a482cb092878deefa1ab956b1c4d856a4e1cd3`
  - `runs/report-v2-calib1890/s6refresh/report.json`: sha256 `62fc6e9148a25352f8ccabbf51af29214eee71927d6f5523778435c1f4ade9cd`; eval code at report time `53a482cb092878deefa1ab956b1c4d856a4e1cd3`; S6 block recomputed later by report-v2-s6-refresh (commits in report fact s6_gate_collection)
  - `runs/report-v2-calib1890-strict_coherence/report.json`: sha256 `c0cf449b05a89c810df385ce847347fbc215a59a1f5313f6cdce305041cbf84b`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`
  - `runs/report-v2-calib1890-strict_coherence/s6refresh/report.json`: sha256 `6dfaac0d7fc7c2c5e1e401b9bdb48052d5c942a82ffb3a8ad8c19dc2231a4dd8`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`; S6 block recomputed later by report-v2-s6-refresh (commits in report fact s6_gate_collection)
  - `runs/report-v2-calib1890-no_omr/report.json`: sha256 `3d5eb89944c1f37a5fc54e1d2689e574300019b809377461338d176a479fafbd`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`
  - `runs/report-v2-calib1890-no_omr/s6refresh/report.json`: sha256 `f4bb8d8208d4e8dbbeb115aa558e1325c28fc33a7d752bae2ec05dc54a8b9f45`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`; S6 block recomputed later by report-v2-s6-refresh (commits in report fact s6_gate_collection)
  - `runs/report-v2-calib1890-arm_C_phase_one_rule/report.json`: sha256 `5003ec107bd52f9b17f6ad932819f4722539b25ea428526f81771da913d1f601`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`
  - `runs/report-v2-calib1890-arm_C_phase_one_rule/s6refresh/report.json`: sha256 `7b2d31a6e932d5f5a7cf41ff002acfef33876b51a7ed9a793ec8d101e491c2e1`; eval code at report time `1f7d06d0b7738e02371d759e47d0a1e00d4501f3`; S6 block recomputed later by report-v2-s6-refresh (commits in report fact s6_gate_collection)

## Redaction note

Only paths changed, as in phase one: a path into a lane's worktree became a lane prefix plus the repository-relative path (`model-lane:runs/gen-v2-main1909-A-s0` is `runs/gen-v2-main1909-A-s0` in the model lane's worktree; likewise `eval-lane:` and `data-lane:`). `report.md` is rendered from the redacted `report.json` by the report's own renderer, so a path the original rendering had shortened (to a home-relative path, or to a repository-relative path for the eval lane's own worktree) now carries its lane prefix too. Masking every path in both versions leaves them identical (checked by `eval/scripts/publish_v2.py`). `paths` counts the lane-prefixed paths in the published file.

| file | sha256 original (merged) | sha256 published | paths |
|---|---|---|---|
| report.json | `26c3b651cf2d14550088bcca817587e34925d149f1c2e8de04e567a7a786d109` | `a4e5397854807c0fabf3e2e78c0b1332064ebacebc38a83ba474e31b1f3c5991` | 363 |
| report.md | `c090d6235fa0abe1f821be705e6f489f9b6ff94f247beaad0c5dab691ef46c92` | `d8baf9c31d4a36938ef72c286d9ec57c9e5481d086b2ac7342b71d379b2e3505` | 87 |

S6-auto scored sets: `eval/results/v2/s6/calib1890/` (keys and judge-1 rows).

The generated sample pools are not published with this report; they follow after launch, once the copy-disqualified samples are removed and the text lines are checked against the text corpus (owner ruling 2026-12-02; report fact v2_samples_held).
