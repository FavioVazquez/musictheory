"""S6-auto scored sets (v2 section 14.4): groups, order rules, unique ids, the report's analysis population, and the
frozen-on-main check. No judge output is read."""

import json
import os
import subprocess
import sys

import pytest

from fixtures import ALL
from mteval.baselines import write_run
from mteval.copying import CopyIndex
from mteval.freezing import freeze
from mteval.io import iter_run
from mteval.piece import parse_abc
from mtjudge import scored as S

EXP = "main1909"


def test_groups_cover_section_9_comparison_pools():
    gs = S.groups(EXP, "/g", "/e")
    names = [g.name for g in gs]
    assert len(names) == len(set(names)) == 3 + 6 + 2 + 3 + 1 + 8
    by = {g.name: g for g in gs}
    assert [os.path.basename(d) for d in by["arm:C"].dirs] == [f"sel-v2-main1909-C-s{s}" for s in range(5)]
    assert by["arm:A"].dirs[0] == "/g/gen-v2-main1909-A-s0"
    assert by["base:ckpt30"].dirs[4] == "/g/gen-v2-main1909-ckpt30-s4"
    assert by["base:ngram3"].dirs[2] == "/e/base-v2-main1909-ngram3-s2"
    # the report's arm C names (scripts/run_reports.sh): <kind>_sel, and ckpt<n>_sel for the ckpt<n>C pools
    assert by["base:ckpt10_sel"].dirs[1] == "/e/sel-v2-main1909-ckpt10C-s1"
    assert by["base:random_sel"].dirs[0] == "/e/sel-v2-main1909-random-s0"
    rc = by["base:real_continuation"]
    assert rc.real and rc.dirs == ["/e/base-v2-main1909-real_continuation"]
    assert not any("B0" in n or "control" in n or "heldout" in n for n in names)


class _Pop:
    """Membership fixed in advance: every piece is in the population except ids listed in `out`."""

    chunk = 3

    def __init__(self, out=()):
        self.out, self.memo = set(out), {}

    def flags(self, items):
        for rd, it in items:
            self.memo[(rd, it.id)] = it.id not in self.out

    def member(self, rd, it):
        return self.memo[(rd, it.id)]


def _pools(tmp_path, n_dirs=3, n=6, prompt_bars=None):
    dirs = []
    for s in range(n_dirs):
        d = tmp_path / f"base-v2-main1909-ngram3-s{s}"
        rows = [{"prompt_bars": prompt_bars}] * n if prompt_bars is not None else None
        write_run(str(d), "ngram3", [ALL["hymn"]] * n, 101 + s, rows=rows)
        dirs.append(str(d))
    return dirs


def test_literal_order_interleaves_repeated_ids_and_ids_are_unique(tmp_path):
    dirs = _pools(tmp_path)
    got, info = S.take("base:ngram3", dirs, _Pop(out={"ngram3_00000"}), "literal", n=5)
    ids = [x["id"] for x in got]
    assert ids == ["base-v2-main1909-ngram3-s0/ngram3_00001", "base-v2-main1909-ngram3-s1/ngram3_00001",
                   "base-v2-main1909-ngram3-s2/ngram3_00001", "base-v2-main1909-ngram3-s0/ngram3_00002",
                   "base-v2-main1909-ngram3-s1/ngram3_00002"]
    assert info["not_analysed"] == 3 and info["per_stream"] == [5]


def test_per_seed_order_takes_an_equal_share_of_each_dir(tmp_path):
    dirs = _pools(tmp_path, n_dirs=3, n=6)
    got, info = S.take("g", dirs, _Pop(out={"ngram3_00001"}), "per_seed", n=7)
    assert info["per_stream"] == [3, 2, 2]
    assert [x["id"] for x in got][:3] == [f"base-v2-main1909-ngram3-s0/ngram3_0000{i}" for i in (0, 2, 3)]
    assert len({x["id"] for x in got}) == 7


def test_per_seed_tops_up_a_short_seed_from_the_next_seeds_in_cyclic_order(tmp_path):
    dirs = _pools(tmp_path, n_dirs=3, n=4)
    # seed 1 has a single analysed piece (ngram3_00003 is analysed only in s1: mark per dir)
    pop = _Pop()
    pop.flags = lambda items: pop.memo.update(
        {(rd, it.id): not (rd.endswith("s1") and it.id != "ngram3_00003") for rd, it in items})
    got, info = S.take("g", dirs, pop, "per_seed", n=9)
    # seed 1 is 2 short: seed 2 (next in cyclic order) gives its one spare piece, then seed 0 gives one
    assert info["per_stream"] == [4, 1, 4] and info["topped_up"] == 2 and len(got) == 9
    assert [x["id"] for x in got if "-s2/" in x["id"]][-1].endswith("ngram3_00003")
    assert [x["id"] for x in got if "-s0/" in x["id"]][-1].endswith("ngram3_00003")


def test_per_seed_takes_what_exists_when_the_group_is_short(tmp_path):
    got, info = S.take("g", _pools(tmp_path, n_dirs=2, n=3), _Pop(), "per_seed", n=10)
    assert len(got) == 6 and info["per_stream"] == [3, 3]


def test_short_pool_and_prompt_bars(tmp_path):
    dirs = _pools(tmp_path, n_dirs=1, n=4, prompt_bars=2)
    got, info = S.take("g", dirs, _Pop(), "per_seed", n=100)
    assert len(got) == 4 and info["per_stream"] == [4] and all(x["prompt_bars"] == 2 for x in got)


def test_unknown_order_is_refused(tmp_path):
    with pytest.raises(SystemExit):
        S.take("g", _pools(tmp_path, 1, 2), _Pop(), "round_robin", n=2)


def test_population_uses_the_report_rules(tmp_path):
    d = tmp_path / "run"
    write_run(str(d), "A", [ALL["hymn"], ALL["blues12"], ""], 0)
    items = list(iter_run(str(d)))
    # the copy index holds the blues: copying it disqualifies, the hymn stays; an empty text is not coherent
    idx = CopyIndex.build([("train-blues", parse_abc(ALL["blues12"]))])
    pop = S.Population({"coh_bar_validity": 0.0, "coh_groove_consistency": 0.0}, idx, dq_bars=4)
    pop.flags([(str(d), it) for it in items])
    assert [pop.member(str(d), it) for it in items] == [True, False, False]
    strict = S.Population({"coh_bar_validity": 2.0, "coh_groove_consistency": 0.0}, idx, dq_bars=4)
    strict.flags([(str(d), items[0])])
    assert strict.member(str(d), items[0]) is False  # a floor above any value fails coherence


def test_population_refuses_without_a_copy_index(tmp_path):
    d = tmp_path / "run"
    write_run(str(d), "A", [ALL["hymn"]], 0)
    with pytest.raises(SystemExit):
        S.Population({"coh_bar_validity": 0.0}, None, dq_bars=4)


DETECTORS = ("mteval.features", "mteval.theory", "mteval.classifier", "mteval.report", "mteval.extract",
             "mteval.trend", "mteval.baserates", "mteval.arm_e")


def test_scored_driver_loads_no_detector(tmp_path):
    d = tmp_path / "run"
    write_run(str(d), "A", [ALL["hymn"]], 0)
    code = ("import sys; from mtjudge import scored as S; from mteval.copying import CopyIndex; from mteval.io import "
            "iter_run; p = S.Population({'coh_bar_validity': 0.0}, CopyIndex.build([]), 4); "
            f"p.flags([('r', it) for it in iter_run({str(d)!r})]); "
            "print('\\n'.join(m for m in sys.modules if m.startswith('mteval')))")
    loaded = subprocess.run([sys.executable, "-c", code], check=True, capture_output=True, text=True).stdout.split()
    assert not [m for m in loaded if m.startswith(DETECTORS)], loaded


def _git(d, *a):
    return subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a],
                          check=True, capture_output=True)


def test_on_main_requires_the_manifest_committed_on_main_and_matching(tmp_path):
    run = tmp_path / "runs" / "base-v2-main1909-ngram3-s0"
    write_run(str(run), "ngram3", [ALL["hymn"]] * 2, 101)
    fz = tmp_path / "frozen"
    fz.mkdir()
    _git(fz, "init", "-q", "-b", "main")
    path = freeze(str(run), str(fz))
    assert S.on_main(str(run), str(fz))[0] is False  # not tracked yet
    _git(fz, "add", os.path.basename(path))
    _git(fz, "commit", "-q", "-m", "freeze")
    ok, msg = S.on_main(str(run), str(fz))
    assert ok, msg
    _git(fz, "checkout", "-q", "-b", "lane")
    d = json.load(open(path))
    d["n"] = 99
    json.dump(d, open(path, "w"))
    _git(fz, "commit", "-q", "-am", "edit on the lane only")
    assert S.on_main(str(run), str(fz)) == (False, f"{os.path.basename(path)} differs from main")
    assert S.on_main(str(tmp_path / "runs" / "absent"), str(fz))[0] is False


def test_scored_analysis_refuses_unfrozen_dirs(tmp_path):
    gs = tmp_path / "gate_sets.json"
    gs.write_text(json.dumps({"heldout": {EXP: []}, "anchors_pre": {EXP: []}, "anchors_post": []}))
    with pytest.raises(SystemExit, match="not frozen"):
        S.scored_analysis(EXP, str(tmp_path / "g"), str(tmp_path / "e"), str(tmp_path / "fz"), str(tmp_path),
                          str(gs), "per_seed", {}, CopyIndex.build([]), 4)


def test_extraction_errors_counts_scored_pieces_the_report_drops(tmp_path, monkeypatch):
    import pandas as pd

    from mteval import report

    tables = {"gen-v2-main1909-A-s0": pd.DataFrame({"id": ["A_00000", "A_00001"], "error": ["", "PieceTooLong: x"]}),
              "base-v2-main1909-ngram3-s1": pd.DataFrame({"id": ["ngram3_00001"], "error": ["ValueError: y"]})}
    monkeypatch.setattr(report, "run_features", lambda rd, workers=None: tables[os.path.basename(rd)])
    scores = {"arm:A": {"gen-v2-main1909-A-s0/A_00000": 1.0, "gen-v2-main1909-A-s0/A_00001": 1.0},
              "base:ngram3": {"base-v2-main1909-ngram3-s1/ngram3_00001": 1.0},
              "heldout": {"rec1": 1.0}, "base:x": {"nowhere/A_00000": 1.0}}
    r = S.extraction_errors(scores, ["/r/gen-v2-main1909-A-s0", "/r/base-v2-main1909-ngram3-s1"])
    assert r["n"] == 2 and r["per_group"] == {"arm:A": 1, "base:ngram3": 1} and r["unresolved_ids"] == 1
    assert r["ids"]["arm:A"] == ["gen-v2-main1909-A-s0/A_00001"]


def test_the_protocol_overlay_sets_the_order_to_per_seed():
    from mtselect.protocol import effective

    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pre = effective(os.path.join(here, "v2", "prereg.json"))
    assert pre["s6_auto"]["scored_sets"]["rule"].startswith("per seed")
    assert "piece_id" in pre["s6_auto"]["scored_sets"]


def test_cli_refuses_an_order_other_than_the_protocols(tmp_path):
    from mteval.cli import main

    with pytest.raises(SystemExit, match="protocol's scored-set rule is per_seed"):
        main(["s6-scored-batches", "--experiment", EXP, "--order", "literal", "--gen-runs", str(tmp_path),
              "--eval-runs", str(tmp_path), "--build", str(tmp_path), "--gate-sets", str(tmp_path / "g.json"),
              "--index", str(tmp_path / "i.npz"), "--dry-run"])
