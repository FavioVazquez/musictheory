import numpy as np
import pytest
import scipy.signal as ss

from conftest import SR, band_db, band_noise, melody
from denoise import api, dsp


# --------------------------------------------------------------------------------------------- the mix
def test_mix_endpoints_and_midpoint(rng):
    o, d = rng.standard_normal(1000), rng.standard_normal(1000)
    assert np.array_equal(dsp.mix(o, d, 0.0), o)
    assert np.allclose(dsp.mix(o, d, 1.0), d)
    assert np.allclose(dsp.mix(o, d, 0.5), (o + d) / 2)


@pytest.mark.parametrize("s", [-0.1, 1.01])
def test_mix_rejects_strength_outside_0_1(s):
    with pytest.raises(ValueError):
        dsp.mix(np.zeros(4), np.zeros(4), s)


# ------------------------------------------------------------------------------------------- the cutoff
def test_cutoff_finds_the_records_band(record):
    c = dsp.measure_cutoff(record, SR)
    assert 2500 <= c["cutoff_hz"] <= 4500, c


def test_cutoff_capped_at_6k_on_acoustic_records(rng):
    n = 6 * SR
    x = melody(n, rng, top=15000) + band_noise(n, 0, 20000, -50, rng)
    assert dsp.measure_cutoff(x, SR, acoustic=True)["cutoff_hz"] <= 6000
    assert dsp.measure_cutoff(x, SR, acoustic=False)["cutoff_hz"] > 6000


# ------------------------------------------------------------------------------------------- low-pass
def test_lowpass_is_zero_phase():
    t = np.arange(SR) / SR
    x = np.sin(2 * np.pi * 500 * t)
    y = dsp.lowpass(x, SR, 3300)
    c = ss.correlate(y[SR // 4: 3 * SR // 4], x[SR // 4: 3 * SR // 4], mode="full")
    assert abs(int(np.argmax(c)) - (SR // 2 - 1)) == 0     # peak at lag 0: no delay
    assert abs(band_db(y, 400, 600) - band_db(x, 400, 600)) < 0.2


def test_lowpass_auto_removes_the_high_band_the_model_leaves(rng):
    """The 2026-11-28 diagnosis: after Moliner the only noise left is the 14.5-16.7 kHz band (the model's suppression
    fades out above ~13 kHz). Low-pass auto must take that band down by >= 30 dB and leave the music within 0.5 dB."""
    n = 8 * SR
    music = melody(n, rng)
    residue = band_noise(n, 14500, 16700, -50, rng)
    x = music + residue
    y = api.process(x, SR, strength=0.0, lowpass="auto").audio
    assert band_db(x, 14500, 16700) - band_db(y, 14500, 16700) >= 30
    assert abs(band_db(y, 150, 1500) - band_db(x, 150, 1500)) < 0.5


def test_lowpass_explicit_hz_matches_the_course_filter(record):
    """The course's shipped low-pass: butter(2, fc) as sos, sosfiltfilt (course/scripts/process-audio.py)."""
    want = ss.sosfiltfilt(ss.butter(2, 3279, btype="low", fs=SR, output="sos"), record)
    got = api.process(record, SR, strength=0.0, lowpass=3279).audio
    assert np.max(np.abs(got - want)) < 1e-12


# -------------------------------------------------------------------------------------------- steady tones
def test_finds_a_steady_tone_under_the_hiss(record):
    n = len(record)
    tone = 10 ** (-48 / 20) * np.sqrt(2) * np.sin(2 * np.pi * 9123.0 * np.arange(n) / SR)
    tones = dsp.find_steady_tones(record + tone, SR, fmin=3000)
    assert len(tones) == 1, [t.as_dict() for t in tones]
    assert abs(tones[0].hz - 9123.0) < 1.5


def test_notch_auto_removes_the_tone_and_spares_the_hiss_beside_it(record):
    n = len(record)
    x = record + 10 ** (-48 / 20) * np.sqrt(2) * np.sin(2 * np.pi * 9123.0 * np.arange(n) / SR)
    res = api.process(x, SR, strength=0.0, lowpass="off", notch="auto")
    y = res.audio
    assert [s for s in res.steps if s["step"] == "notch"], res.steps
    assert band_db(x, 9113, 9133) - band_db(y, 9113, 9133) >= 15
    assert abs(band_db(y, 8800, 9050) - band_db(x, 8800, 9050)) < 0.5
    assert abs(band_db(y, 9200, 9450) - band_db(x, 9200, 9450)) < 0.5


def test_a_moving_melody_is_not_a_steady_tone(rng):
    n = 8 * SR
    x = melody(n, rng, top=8000) + band_noise(n, 0, 16700, -50, rng)
    assert dsp.find_steady_tones(x, SR, fmin=500) == []


def test_ignores_lines_far_below_the_audible_floor(record):
    """Moliner's output carries a comb at multiples of 44100/512 Hz around 17-21 kHz, about 100 dB under the music.
    It is a measurement artefact, not a whine: the detector must not report it (and notch auto must not cut it)."""
    n = len(record)
    t = np.arange(n) / SR
    comb = sum(10 ** (-105 / 20) * np.sin(2 * np.pi * k * SR / 512 * t + k) for k in range(200, 245))
    x = record + comb
    assert dsp.find_steady_tones(x, SR, fmin=3000) == []
    assert dsp.find_steady_tones(x, SR, fmin=3000, audible_range_db=1e9) != []   # the guard is what keeps them out


# ------------------------------------------------------------------------------------------------ level
def test_gain_is_plain_gain_no_limiter(record):
    y = api.process(record * 4, SR, strength=0.0, lowpass="off", gain_db=6.0).audio
    assert np.max(np.abs(y)) > 1.0                           # nothing caps the peak
    assert np.allclose(y, record * 4 * 10 ** (6 / 20))


def test_fixed_point_output_scales_by_plain_gain(tmp_path, record):
    x = record / np.max(np.abs(record)) * 1.5
    info = api.save(tmp_path / "o.flac", x)
    import soundfile as sf

    y, _ = sf.read(tmp_path / "o.flac")
    assert info["scaled_from_peak"] == pytest.approx(1.5, abs=1e-3)
    assert np.max(np.abs(y)) == pytest.approx(0.999, abs=1e-4)
    assert np.corrcoef(x, y)[0, 1] > 0.999999


def test_float_wav_keeps_peaks_over_one(tmp_path, record):
    x = record / np.max(np.abs(record)) * 1.5
    info = api.save(tmp_path / "o.wav", x)
    import soundfile as sf

    y, _ = sf.read(tmp_path / "o.wav")
    assert info["scaled_from_peak"] is None
    assert np.max(np.abs(y)) == pytest.approx(1.5, rel=1e-6)


def test_strength_zero_and_no_steps_is_the_identity(record):
    res = api.process(record, SR, strength=0.0, lowpass="off")
    assert np.array_equal(res.audio, record)
    assert res.steps == []


# ------------------------------------------------------------------------------------------- the default preset
def test_default_preset_is_the_owners_blind_pick():
    """Director 2026-11-28: the owner's blind page 3 picked the model at 1.0, then the low-pass at 1.15 x the
    record's cutoff, on 7 of 7 records. That is the default, in the CLI and in the API."""
    import inspect

    from denoise import cli

    a = cli.parser().parse_args(["in.wav", "out.wav"])
    assert (a.strength, a.lowpass, a.notch) == (1.0, "auto", "off")
    sig = inspect.signature(api.process).parameters
    assert (sig["strength"].default, sig["lowpass"].default, sig["notch"].default) == (1.0, "auto", "off")
