"""Write experiment_c/prereg.json (the machine-readable twin of PREREGISTRATION.md) from the committed result files.
Run: python3 -I src/expc/write_prereg_json.py"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
split = json.loads((ROOT / "results/split/split_summary.json").read_text())
val = json.loads((ROOT / "results/validation/validation.json").read_text())
g = json.loads((ROOT / "results/guard/guard_numbers.json").read_text())["numbers"]
import hashlib
man_path = ROOT / "data/build/c1750-v1/manifest.json"
built = json.loads(man_path.read_text())
man_sha = hashlib.sha256(man_path.read_bytes()).hexdigest()
pj = {
    "protocol": "experiment_c", "status": "draft-3 (freeze candidate)", "date": "2026-11-24",
    "charter": "docs/INTENT.md", "text": "experiment_c/PREREGISTRATION.md",
    "data_build": {"name": "c1750-v1", "path": "experiment_c/data/build/c1750-v1", "manifest_sha256": man_sha},
    "data": {"source_build": "v1.4.2", "manifest_sha256": split["manifest_sha256"], "rule": split["rule"],
             "dating_option": "P (director ruling 2026-11-24; composer-death dates need a usable lifespan; departs from the main availability rule)",
             "sensitivity_reference_corpus": "c_train records dated by more than composer death (option S, 1,983)",
             "excluded_sources": ["craigsapp/erk-liederschatz"], "ids_sha256": split["ids_sha256"],
             "derived_files": built["files"]},
    "code": {"vendor": "experiment_c/vendor/model", "model_lane_commit": "5e95ac4f76add22887f99af7eed779259cb7d27d",
             "provenance": "experiment_c/vendor/PROVENANCE.md", "configs": ["experiment_c/configs/c1750-30m.json",
                                                                          "experiment_c/configs/c1750-100m.json"],
             "prereg_dir": "docs/expc"},
    "gpu_window": "after runs/v2-chain.log 'CHAIN DONE' (model worktree, read-only) and no other job of ours on the GPU; until the v2 data manifest pin (v2 pilot priority); one job at a time; gpu-job budget; resumable",
    "training": {"experiment": "c1750", "cutoff": 1750, "date_gate": "max(year, first_pub_year) <= 1750",
                 "mix": "abc=1", "vocab": 16384, "aug_variants": 8,
                 "ladder": {"sizes": ["30m", "100m"], "budget_mults": [0.5, 1, 2], "budget_tpp": 20,
                            "budget_ref_abc_weight": 0.3, "seed": 1337, "rule": "1% within size, then 30m->100m",
                            "metric": "abc val BPB on untransposed c_val"},
                 "main_seeds": [0, 1, 2], "keep_fracs": [0.1, 0.3]},
    "populations": {
        "R": {"registered": "DESIGN.md at 8592757", "bar_validity_floor": val["floors_from_c_val"]["coh_bar_validity"],
              "groove_floor": val["floors_from_c_val"]["coh_groove_consistency"], "copy_disqualify_bars": 4},
        "N": {"bar_validity_floor": g["bar_validity_floor"], "guard_maxrun": g["guard_maxrun"],
              "guard_distinct": g["guard_distinct"], "copy_disqualify_bars": 4},
        "verdict_rule": "a wording holds only if it holds under both R and N; otherwise the weaker is the headline"},
    "arms": {"A": {"prompt": "X:1", "temperature": 1.0, "truncation": None, "n_per_seed": 2000},
             "C": {"pool_per_seed": 10000, "temperatures": [0.8, 1.0, 1.2, 1.5], "per_temperature": 2500,
                   "min_p": 0.05, "selection_population": "R",
                   "steps": ["freeze pool", "population R floor", "voice bound p1-p99 of mtselect reference sample of c_train",
                             "NLL <= p90 of own-model c_val NLL", "keep 2000 most novel (P1 descriptors)", "freeze kept"],
                   "keep": 2000, "heldout_sel": "c_test, keep fraction 0.2"},
             "C-N": {"exploratory": True, "rule": "same frozen pools as C; step 2 uses population N"}},
    "targets": {"feature_version": 1, "code": "experiment_c/src/expc/targets.py", "retained": val["retained"],
                "late_layer_eligible": val["late_layer_eligible"], "dropped": ["c_period4"], "late_layer": [1700, 1750]},
    "baselines": ["ngram3", "ngram4", "ngram5", "shuffle_bars", "shuffle_pitches", "uniform_random", "ckpt10", "ckpt30"],
    "baseline_seeds": [101, 102, 103],
    "statistics": {"seed": 20261121, "n_perm": 10000, "n_boot": 2000,
                   "holm_family": "retained targets within arm x reference", "bootstrap": "train_seed then piece",
                   "supported": "Holm p<0.05 and CI lower>0 vs c_train (arm C: heldout_sel) and best baseline"},
    "criteria": {"S1c": "every retained target supported",
                 "S2c": "share elevated (>c_train p95) on >=2 targets above c_train and every baseline, alpha 0.05 each",
                 "S3c": "population pass share >= best baseline (arm C: unselected pools)",
                 "S4c": "copies excluded; mean 16-beat originality >= lower end of c_test 95% CI",
                 "S5c": ">=1 late-layer-eligible target supported vs c_train 1700-1750 named composers, Holm across eligible"},
    "verdicts": {"all": "moved toward the 1760-1800 style in the sense pre-registered here",
                 "some": "proto-Classical features", "none": "no movement over its corpus and baselines"},
    "isolation": {"never_read_by_selection": ["experiment_c/results/ (any path)"],
                  "forbidden_imports_transitive": ["expc.targets", "expc.validate", "expc.validate_population",
                                                   "expc.guard_numbers", "mteval.features", "mteval.theory",
                                                   "mteval.stats", "mteval.report", "mteval.classifier", "mteval.copying"]},
}
(ROOT / "prereg.json").write_text(json.dumps(pj, indent=1) + "\n")
print("prereg.json written;", len(val["retained"]), "retained")
