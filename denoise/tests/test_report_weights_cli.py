import hashlib
import io
import json
import zipfile

import numpy as np
import pytest
import soundfile as sf

from conftest import SR, band_noise
from denoise import cli, report, weights


# ---------------------------------------------------------------------------------------------- report
def test_report_on_identity_is_neutral(record):
    r = report.compare(record, record, SR)
    assert r["onset_change_db"] == pytest.approx(0.0, abs=1e-6)
    assert all(v == pytest.approx(0.0, abs=1e-6) for v in r["musical_noise_dpsi"].values() if v is not None)
    assert all(v == pytest.approx(0.0, abs=1e-6) for v in r["hf_kept_db"].values())


def test_musical_noise_index_rises_for_birdies(rng):
    """Musical noise: random short sinusoids that come and go in the noise-only passages. dpsi (in band) must rise
    well above 0, and stay near 0 when the noise is only turned down."""
    from conftest import melody

    n = 8 * SR
    music = np.concatenate([melody(n // 2, rng, rest_every=100), np.zeros(n - n // 2)])
    music[-SR // 2:] = 0.3 * np.sin(2 * np.pi * 440 * np.arange(SR // 2) / SR)   # the span runs to the end
    o = music + band_noise(n, 0, 16700, -45, rng)
    S = report.dsp.spectrogram(o, SR)
    p = music + 0.2 * (o - music)
    r0 = report.compare(o, p, SR)
    assert abs(r0["musical_noise_dpsi"]["inband"]) < 0.2, r0["musical_noise_dpsi"]
    for t0 in S.t[S.quiet]:
        for _ in range(3):
            f = rng.uniform(400, 2500)
            i = int(t0 * SR)
            k = np.arange(min(int(0.03 * SR), n - i))
            p[i:i + len(k)] += 0.01 * np.hanning(len(k)) * np.sin(2 * np.pi * f * k / SR)
    r = report.compare(o, p, SR)
    assert r["musical_noise_dpsi"]["inband"] > 0.5, r["musical_noise_dpsi"]


def test_hf_kept_shows_a_band_left_untouched(record, rng):
    """The 2026-11-28 diagnosis in miniature: everything above 3 kHz taken down except 14.5-16.7 kHz."""
    n = len(record)
    import scipy.signal as ss

    low = ss.sosfiltfilt(ss.butter(8, 3000, fs=SR, output="sos"), record)
    kept = ss.sosfiltfilt(ss.butter(8, [14500, 17000], btype="band", fs=SR, output="sos"), record)
    p = low + kept
    r = report.compare(record, p, SR)
    assert r["hf_kept_db"]["4000-8000"] < -20
    assert r["hf_kept_db"]["14500-17000"] > -3


# --------------------------------------------------------------------------------------------- weights
def _fake_release(tmp_path, monkeypatch, corrupt=False):
    files = {"checkpoint": b"model_checkpoint_path: \"checkpoint\"\n", "checkpoint.index": b"idx" * 10,
             "checkpoint.data-00000-of-00001": bytes(range(256)) * 40}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for k, v in files.items():
            z.writestr(k, v)
        z.writestr("../evil", b"never extracted")
    blob = buf.getvalue()
    src = tmp_path / "checkpoint.zip"
    src.write_bytes(blob)
    rel = {"url": src.as_uri(), "sha256": hashlib.sha256(blob if not corrupt else b"x").hexdigest(),
           "size": len(blob), "files": {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}}
    monkeypatch.setitem(weights.RELEASES, "test", rel)
    return rel


def test_weights_fetch_by_sha256(tmp_path, monkeypatch):
    _fake_release(tmp_path, monkeypatch)
    d = weights.fetch("test", dest=tmp_path / "cache")
    assert (d / "checkpoint.index").read_bytes() == b"idx" * 10
    assert not (tmp_path / "evil").exists() and not (tmp_path / "cache" / "evil").exists()
    assert weights.fetch("test", dest=tmp_path / "cache") == d   # cached: verified stamp, no download


def test_weights_reject_a_wrong_archive(tmp_path, monkeypatch):
    _fake_release(tmp_path, monkeypatch, corrupt=True)
    with pytest.raises(weights.WeightsError):
        weights.fetch("test", dest=tmp_path / "cache")
    assert not (tmp_path / "cache" / "moliner-test" / "checkpoint.zip.part").exists()


def test_weights_dir_with_a_changed_file_is_refused(tmp_path, monkeypatch):
    _fake_release(tmp_path, monkeypatch)
    d = weights.fetch("test", dest=tmp_path / "cache")
    (d / "checkpoint.index").write_bytes(b"tampered")
    with pytest.raises(weights.WeightsError):
        weights.resolve(d, release="test")


# ------------------------------------------------------------------------------------------------- CLI
def test_cli_lowpass_and_report_without_the_model(tmp_path, record):
    inp, out = tmp_path / "in.wav", tmp_path / "out.wav"
    sf.write(inp, record, SR, subtype="FLOAT")
    assert cli.main([str(inp), str(out), "--strength", "0", "--lowpass", "auto", "--notch", "auto", "--report"]) == 0
    rep = json.loads((tmp_path / "out.wav.report.json").read_text())
    assert rep["steps"][0]["step"] == "notch-detect"
    assert any(s["step"] == "lowpass" for s in rep["steps"])
    assert "better" not in json.dumps({k: v for k, v in rep.items() if k != "note"})
    y, sr = sf.read(out)
    assert sr == SR and len(y) == len(record)


def test_cli_rejects_strength_above_one(tmp_path, capsys):
    with pytest.raises(SystemExit):
        cli.main(["a.wav", "b.wav", "--strength", "1.5"])
