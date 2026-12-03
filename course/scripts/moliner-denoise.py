"""Version B of the owner's blind A/B page and the "moliner" step of scripts/process-audio.py (director 2026-11-27): Moliner and Valimaki's two-stage U-Net for historical
recordings (Aalto, MIT; third_party/denoising-historical-recordings@114fce7c849c, weights v0.0 checkpoint.zip from the
GitHub release through ). The repo's own inference loop (inference.py run()), unchanged in substance, driven
without hydra, with the published config (conf/conf.yaml: stft 2048/512, unet params). Writes the full denoised signal
and the residual; the caller mixes a mild strength.
Usage: TF_USE_LEGACY_KERAS=1 work/dhr/.venv/bin/python scripts/moliner-denoise.py IN.wav OUT_denoised.wav OUT_residual.wav  (44.1 kHz mono in)"""
import sys
from types import SimpleNamespace as NS
from pathlib import Path

import os
REPO = Path(__file__).resolve().parents[2] / "third_party" / "denoising-historical-recordings@114fce7c849c"   # docs/provenance.md
sys.path.insert(0, str(REPO))

import numpy as np            # noqa: E402
import soundfile as sf        # noqa: E402
import tensorflow as tf       # noqa: E402
import unet                   # noqa: E402

UNET = NS(activation="elu", use_csff=False, use_SAM=True, use_cam=False, use_fam=False, use_fencoding=True,
          use_tdf=False, use_alttdfs=False, num_tfc=3, num_stages=3, depth=6, f_dim=1025)
WIN, HOP = 2048, 512
model = unet.build_model_denoise(unet_args=UNET)
model.load_weights(os.environ.get("DHR_WEIGHTS", str(Path(__file__).resolve().parent.parent / "work" / "dhr" / "trained_model" / "checkpoint"))).expect_partial()


def do_stft(x):
    s = tf.signal.stft(x, frame_length=WIN, window_fn=tf.signal.hamming_window, frame_step=HOP, pad_end=True)
    return tf.stack([tf.math.real(s), tf.math.imag(s)], axis=-1)


def do_istft(d):
    inv = tf.signal.inverse_stft_window_fn(HOP, forward_window_fn=tf.signal.hamming_window)
    d = tf.convert_to_tensor(d, dtype=tf.float32)
    return tf.signal.inverse_stft(tf.complex(d[..., 0], d[..., 1]), WIN, HOP, window_fn=inv)   # repo: d0 + 1j*d1 (TF 2.3)


data, sr = sf.read(sys.argv[1])
assert sr == 44100 and data.ndim == 1, (sr, data.shape)
data = data.astype(np.float32)
seg, ov = 44100 * 5, 2048
win = np.hanning(2 * ov)
wl, wr = win[:ov], win[ov:]
den, res = np.zeros(len(data)), np.zeros(len(data))
p = 0
while True:
    last = p + seg >= len(data)
    s = data[p:p + seg]
    n = len(s)
    if last:
        s = np.concatenate([s, np.zeros(seg - n, dtype=np.float32)])
    S = do_stft(s)
    pred = model.predict(tf.data.Dataset.from_tensors(S).batch(1), verbose=0)[0]
    r = S - pred[0]
    pt, rt = np.array(do_istft(pred[0]))[:seg], np.array(do_istft(r))[:seg]
    if p > 0:
        pt[:ov] *= wl
        rt[:ov] *= wl
    if not last:
        pt[seg - ov:] *= wr
        rt[seg - ov:] *= wr
        den[p:p + seg] += pt
        res[p:p + seg] += rt
        p += seg - ov
    else:
        den[p:] += pt[:n]
        res[p:] += rt[:n]
        break
sf.write(sys.argv[2], den, 44100, subtype="FLOAT")
sf.write(sys.argv[3], res, 44100, subtype="FLOAT")
print("denoised", sys.argv[1], len(data) / 44100, "s")
