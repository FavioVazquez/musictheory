# Eval artefacts: what may be published now (2026-11-26, updated the same day)

For the build-in-public launch (director, 2026-11-26). Checked against eval/v2/PREREGISTRATION.md
(frozen text plus A1-A6) and the charter's no-cheating rules. The deciding rules:
- **Section 1.6:** unseen pools are never shown until every v2 report they could inform is final.
- **Section 3.5:** the pilot's share, copy rate and counts are reported; its samples are never rendered.
- **Section 11:** each stage's report is published as it lands.
- **Section 14:** all S6 prompts, batch files, keys, outputs and model ids are published.

Nothing under "Publish now" reads a generated sample or its scores; training diagnostics (validation BPB) are a separate case, noted below. A scan of tracked eval/ files (excluding eval/frozen) found no machine paths.

## Publish now

| Artefact | Path | Note |
|---|---|---|
| v2 pre-registration, frozen text + Amendments 1-6 | docs/v2/ on main (= eval/v2/PREREGISTRATION.md, prereg.json) | Publishing timestamps the registration. Every later amendment is appended, dated, and published too |
| Amendment overlay, frozen numbers | eval/v2/amendments.json, frozen_numbers.json | Pinned by sha in A6 |
| Report schema, report facts | eval/v2/REPORT_SCHEMA.md, report_facts.json | Dated disclosures and limitations; none uses a generated sample. ladder_30m_budget_grid holds the 30M ladder's validation BPBs: these are training diagnostics that Amendment 2 already cites to set the budget, so they are protocol disclosure and may be published. The no-outputs rule covers generated samples and their scores (director, 2026-11-26) |
| S6-auto validation gate on real pieces | eval/results/s6_gate_v2/*.json, eval/v2/s6/gate_sets.json (ids only) | Judge 1 passed both experiments; judge 2 (MAEST) failed both, so S6-auto rests on judge 1. Publish with the report_facts items s6_judge2_failed_gate and s6_v2_small_sets. Label it as the gate for model id claude-opus-5-5 (Amendment 4) |
| Base rates, section 4.2 numbers | eval/results/baserates_v2/, baserates_v1*/ | Held-out and reference data only |
| Detector and gate definitions | eval/src/ (mteval features, mtcoh, copying, mtselect, mtjudge), eval/tests/ | Publishing them cannot steer the model: training data and prompts are frozen (charter rule 4) |
| v2 prompt lists | eval/prompts/v2/ | Pinned by sha in A6; pre-1910 seed bars only. The data lane confirms the per-source licences |
| Leakage and tag audits | eval/v2/audits/ | Publish as they are. Score credits taken from public metadata (a MusicXML arranger credit on PDMX, an OpenScore contributor) are attribution and may ship, in these audits and in other lanes' files (director, 2026-11-26). The neutral labels in prompt_tags_v2_run8.md and _run9.md were a precaution and stay |
| Judge-1 agent prompt | .claude/agents/music-judge.md, sha256 458fb4a9d5e328fcf6235451a448983b8bbbf67faba31c54f783c8176c33803b | Director 2026-11-26: publish (section 14). The sha equals the frozen value in section 14.1; main's file matches it |
| Phase-one final reports | eval/results/phase1/{main1909,calib1890,control}/ (from runs/report-v1.4.2-*, code b4b604b) | Final and approved 2026-11-23; v2 does not re-analyse them. Machine paths are redacted to lane prefixes; the README gives each file's original and published sha256. Ship with the Frog Legs known-issue note |

## Must wait

| Artefact | Until | Why |
|---|---|---|
| Pilot samples (any render, listing, statistic or excerpt) | Every v2 report they could inform is final | Section 1.6 unseen pool; section 3.5 never renders them |
| Pilot copy rate, counts, per-check numbers | The final v2 report | Director: only the public-safe line below until then. Section 3.5 puts them in the report |
| v2 generations, detector outputs, H1-H6, S1-S6 results | Each stage's report (section 11): main and calib after stage 5, arm E after stage 6, scale check last | Rule 4: detectors score frozen outputs only, after the hashes are committed |
| Arm E generation 0-3 pools, gen-0 coherence shares | Every report they inform is final | Section 1.6 unseen pools |
| 100M/250M/500M ladder BPBs and the chosen v2 recipe (size, budget) | The v2 report (director, 2026-11-26) | Checked: the pre-registration publishes none of them early. Section 3.3 says every rung is reported, without a date. Section 11 schedules reports by stage. Only the 30M numbers are already disclosed (Amendment 2's noise table, report_facts ladder_30m_budget_grid). No amendment or prereg.json key records a later rung or the choice. The public pilot line names neither |
| S6 scored-set batches, keys, judge outputs | After those runs (needs a separate owner go) | Keys before the runs would break blindness |
| S6 gate batch files, keys, judge transcripts (runs/s6/, git-ignored) | Released with the full S6 analysis | Section 14 requires them eventually. Three reasons to wait: under Amendment 4 a model-id change in the scored runs reruns the gate; transcripts hold machine paths (18 in one file), so they need a path scrub; excerpts need the data lane's licence check |
| eval/frozen/*.json | With the README note (director ruling 2026-11-24) | 67 of 209 hold absolute paths; the release leak scan flags them |

## Pilot gate: public-safe line

The line will be sent when the gate runs. Other figures wait for the final report.
- `Pilot coherence gate: PASS. <share> of the 500 pilot samples are coherent and not copies (bar 0.50).`
- `Pilot coherence gate: FAIL. <share> ... (bar 0.50). The pre-declared remedy applies: the token budget doubles and
  the pilot is retrained once (pre-registration section 3.5).`

The bar, the 500-sample denominator and the remedy are already public in the pre-registration.
