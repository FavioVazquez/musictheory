# Provenance

Everything in this package that came from elsewhere, pinned.

| What | From | Pin | Owner, country | Licence | How it is used |
|---|---|---|---|---|---|
| `src/denoise/_vendor/moliner/unet.py` | github.com/eloimoliner/denoising-historical-recordings | commit `114fce7c849c5c5ed9c1c69bdb1610a5b949796b` (tag v1.0, head of `master`); file sha256 `91264259eeb18c75d7878c9f66a827ce33fb2ad36d6748d967504ed27e1dcbb4` | Eloi Moliner, Aalto University, Finland | MIT | vendored unchanged |
| `src/denoise/_vendor/moliner/LICENSE` | same repo, same commit | sha256 `bb61f0b7d5184eb5954edecfa3ad1fe161005f3862402f0fd5ecd25df5048143` | same | MIT | copied unchanged |
| Inference settings (`model.py`) | same repo, `conf/conf.yaml` and `inference.py` | same commit | same | MIT | settings copied; loop rewritten without hydra |
| Weights v0.0 (`checkpoint.zip`, **not bundled**) | github.com/eloimoliner/denoising-historical-recordings/releases/tag/v0.0 (tag at `305b9ff`) | sha256 `964cda73631a60ca09def2640f71b48e97f3e3fee9a6bcaf4827dc1f91030ac9`, 264,031,940 bytes; members sha256 in `weights.py` | same | no separate terms stated; the repo's MIT text covers "software and associated documentation files" (checked 2026-11-28) | downloaded by the user's tool, checked by sha256 |
| Cutoff estimator (`dsp.measure_cutoff`) | this project's `course/scripts/check-gate.py` | 2026-11-28 | this project | MIT | ported |
| Low-pass and peaking filters | this project's `course/scripts/process-audio.py` | 2026-11-28 | this project | MIT | ported (the regression asserts the same output) |

Python packages come from PyPI (pinned in `uv.lock`): tensorflow-cpu 2.18.0 and tf-keras 2.18.0 (Google, US,
Apache-2.0), numpy, scipy (BSD-3), soundfile (BSD-3).
