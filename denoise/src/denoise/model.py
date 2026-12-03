"""Moliner and Valimaki's two-stage U-Net (vendored in _vendor/moliner, MIT, Aalto University), run the way the
authors' inference.py runs it: STFT 2048/512 with a Hamming window, 5-second segments with a 2048-sample Hann
crossfade, the second stage's output as the denoised spectrogram. Driven without hydra, with the published config
(conf/conf.yaml). TensorFlow on CPU; the model wants 44.1 kHz mono.
"""
from __future__ import annotations

import os

os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")      # the vendored U-Net is Keras 2 code (tf-keras)
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")      # CPU by default; set CUDA_VISIBLE_DEVICES to use a GPU

from types import SimpleNamespace  # noqa: E402

import numpy as np  # noqa: E402

SR = 44100
WIN, HOP = 2048, 512
SEG, OV = SR * 5, 2048
UNET = SimpleNamespace(activation="elu", use_csff=False, use_SAM=True, use_cam=False, use_fam=False,
                       use_fencoding=True, use_tdf=False, use_alttdfs=False, num_tfc=3, num_stages=3, depth=6,
                       f_dim=1025)

_model = None
_tf = None


def _load(weights_dir, threads: int | None):
    global _model, _tf
    if _model is not None:
        return _model, _tf
    import tensorflow as tf

    n = int(threads or os.environ.get("DENOISE_THREADS", "4"))
    try:
        tf.config.threading.set_intra_op_parallelism_threads(n)
        tf.config.threading.set_inter_op_parallelism_threads(1)
    except RuntimeError:   # already initialised in this process
        pass
    from ._vendor.moliner import unet
    from . import weights

    d = weights.resolve(weights_dir)
    m = unet.build_model_denoise(unet_args=UNET)
    m.load_weights(str(d / "checkpoint")).expect_partial()
    _model, _tf = m, tf
    return m, tf


def _stft(tf, x):
    s = tf.signal.stft(x, frame_length=WIN, window_fn=tf.signal.hamming_window, frame_step=HOP, pad_end=True)
    return tf.stack([tf.math.real(s), tf.math.imag(s)], axis=-1)


def _istft(tf, d):
    inv = tf.signal.inverse_stft_window_fn(HOP, forward_window_fn=tf.signal.hamming_window)
    d = tf.convert_to_tensor(d, dtype=tf.float32)
    return tf.signal.inverse_stft(tf.complex(d[..., 0], d[..., 1]), WIN, HOP, window_fn=inv)


def denoise(x: np.ndarray, weights_dir=None, threads: int | None = None) -> np.ndarray:
    """The model's full output for a 44.1 kHz mono signal (float64 in, float64 out, same length)."""
    m, tf = _load(weights_dir, threads)
    data = np.asarray(x, dtype=np.float32)
    win = np.hanning(2 * OV)
    wl, wr = win[:OV], win[OV:]
    den = np.zeros(len(data))
    p = 0
    while True:
        last = p + SEG >= len(data)
        s = data[p:p + SEG]
        n = len(s)
        if last:
            s = np.concatenate([s, np.zeros(SEG - n, dtype=np.float32)])
        S = _stft(tf, s)
        pred = m.predict(tf.data.Dataset.from_tensors(S).batch(1), verbose=0)[0]
        pt = np.array(_istft(tf, pred[0]))[:SEG]
        if p > 0:
            pt[:OV] *= wl
        if not last:
            pt[SEG - OV:] *= wr
            den[p:p + SEG] += pt
            p += SEG - OV
        else:
            den[p:] += pt[:n]
            break
    return den
