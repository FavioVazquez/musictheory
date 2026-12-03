"""The Listen block's render of a v2 sample (studio.v2_listen; director 2026-12-01): only for the strongest verdict, list
(a) #1 of arm A from the published samples, the phase-one chain, and render.json with repository-relative paths.
Fail-first: main 8f50bdc has no studio.v2_listen."""
import json
from pathlib import Path

import pytest

from studio import page
from studio import v2_listen as L

ABC = "X:1\nT:fixture\nM:4/4\nL:1/8\nQ:1/4=96\nK:C\nCDEF GABc|c2B2 A2G2|]\n"


def _repo(tmp_path, monkeypatch, verdict=L.STRONGEST, rows=None, abc=ABC, pool="gen-v2-main1909-A-s0"):
    monkeypatch.setattr(L, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(L, "SAMPLES", tmp_path / "eval/results/v2/samples")
    rows = rows if rows is not None else [{"sample_id": "s100007", "pool": pool, "path": None},
                                          {"sample_id": "s100002", "pool": pool, "path": None}]
    for r in rows:
        f = tmp_path / "eval/results/v2/samples" / r["pool"] / f"{r['sample_id']}.abc"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(abc, encoding="utf-8")
    rep = tmp_path / "eval/results/v2/main1909/report.json"
    rep.parent.mkdir(parents=True, exist_ok=True)
    rep.write_text(json.dumps({"success": {"A": {"verdict": verdict}}, "examples": {"arms": {"A": {"first_by_id": rows}}}}))
    return rep, tmp_path / "studio/site/v2-listen"


@pytest.mark.parametrize("v", [None, "proto-features (H3)", "no elevation over its corpus and baselines", "post-1909-like"])
def test_anything_but_the_strongest_verdict_renders_nothing(tmp_path, monkeypatch, v):
    rep, out = _repo(tmp_path, monkeypatch, verdict=v)
    with pytest.raises(SystemExit, match="not the strongest"):
        L.render(rep, out, log=lambda *a: None)
    assert not out.exists()


def test_it_takes_list_a_number_one_as_the_report_orders_it(tmp_path, monkeypatch):
    rep, out = _repo(tmp_path, monkeypatch)
    got = L.render(rep, out, dry_run=True, log=lambda *a: None)
    assert got["sample_id"] == "s100007" and not out.exists()  # the first row, not the lowest id


@pytest.mark.parametrize("rows", [[], [{"sample_id": "../x", "pool": "p"}], [{"sample_id": "s1", "pool": "/abs"}]])
def test_a_missing_or_odd_list_is_refused(tmp_path, monkeypatch, rows):
    rep, out = _repo(tmp_path, monkeypatch, rows=[])
    data = json.loads(rep.read_text())
    data["examples"]["arms"]["A"]["first_by_id"] = rows
    rep.write_text(json.dumps(data))
    with pytest.raises(SystemExit):
        L.render(rep, out, dry_run=True, log=lambda *a: None)


def test_the_published_sample_must_be_in_the_checkout(tmp_path, monkeypatch):
    rep, out = _repo(tmp_path, monkeypatch)
    (L.SAMPLES / "gen-v2-main1909-A-s0" / "s100007.abc").unlink()
    with pytest.raises(SystemExit, match="not in this checkout"):
        L.render(rep, out, dry_run=True, log=lambda *a: None)


def test_tempo_marked():
    assert L.tempo_marked(ABC) and L.tempo_marked("X:1\nK:C\n[Q:1/4=80] CDEF|") and not L.tempo_marked("X:1\nK:C\nCDEF|")


@pytest.mark.skipif(not any((page.synth.ROOT / "soundfonts").glob("*.sf[23]")), reason="no SoundFont")
def test_the_render_writes_the_agreed_record(tmp_path, monkeypatch):
    rep, out = _repo(tmp_path, monkeypatch)
    rec = L.render(rep, out, log=lambda *a: None)
    on_disk = json.loads((out / "render.json").read_text(encoding="utf-8"))
    assert on_disk == rec
    for k in ("sample_id", "pool", "audio_path", "score_path", "tempo_marked", "quarter_bpm", "engine", "soundfont",
              "reverb", "fixes", "sha256", "render_spec"):
        assert k in rec, k
    assert rec["audio_path"] == "studio/site/v2-listen/s100007.mp3" and rec["score_path"] == "studio/site/v2-listen/s100007.svg"
    assert rec["source_path"] == "eval/results/v2/samples/gen-v2-main1909-A-s0/s100007.abc"
    assert rec["render_spec"] == "s100004" and rec["reverb"] == "room" and rec["tempo_marked"] is True
    assert rec["quarter_bpm"] == pytest.approx(96)
    text = (out / "render.json").read_text(encoding="utf-8")
    assert str(tmp_path) not in text and '"/' not in text  # no absolute paths
    mp3 = (out / "s100007.mp3").read_bytes()
    assert mp3[:3] == b"ID3" or mp3[0] == 0xFF
    assert len(mp3) <= L.MAX_MP3 and (out / "s100007.svg").stat().st_size <= L.MAX_SVG
    assert sorted(p.name for p in out.iterdir()) == ["render.json", "s100007.mp3", "s100007.svg"]


@pytest.mark.skipif(not any((page.synth.ROOT / "soundfonts").glob("*.sf[23]")), reason="no SoundFont")
def test_a_model_sample_without_a_header_is_read_as_the_gallery_reads_it(tmp_path, monkeypatch):
    # the model's interleaved ABC (no L:, K: or Q:), as phase-one s100004: read tolerantly, played at 120
    raw = "X:1\n[V:1]f3 c c A G A B|\n[V:1]B3 c g c2 B|\n[V:1]d2 c B2 A:|\n"
    rep, out = _repo(tmp_path, monkeypatch, abc=raw)
    rec = L.render(rep, out, log=lambda *a: None)
    assert rec["tempo_marked"] is False and rec["quarter_bpm"] == pytest.approx(120)
    assert (out / "s100007.svg").read_text(encoding="utf-8").lstrip().startswith("<svg")
