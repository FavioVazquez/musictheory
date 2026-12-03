# Vendored: Moliner and Välimäki's two-stage U-Net

- Source: https://github.com/eloimoliner/denoising-historical-recordings, commit
  `114fce7c849c5c5ed9c1c69bdb1610a5b949796b` (tag v1.0, the head of `master`, 2022-06-29).
- Authors: Eloi Moliner and Vesa Välimäki, Aalto University Acoustics Lab, Espoo, Finland.
- Licence: MIT, `Copyright (c) 2021 Eloi Moliner Juanpere` (the `LICENSE` file beside this one, copied unchanged).
- Files taken: `unet.py` only, **unchanged** (sha256 `91264259eeb18c75d7878c9f66a827ce33fb2ad36d6748d967504ed27e1dcbb4`,
  the same as in the fetched archive). The inference loop in `denoise/model.py` is a rewrite of the repository's
  `inference.py` without hydra; the settings are those of its `conf/conf.yaml` (STFT 2048/512, U-Net params).
- Not taken: training code, dataset loaders, configs, the Colab notebook, the weights.

Paper: E. Moliner and V. Välimäki, "A two-stage U-Net for high-fidelity denoising of historical recordings",
Proc. IEEE ICASSP 2022, Singapore. https://ieeexplore.ieee.org/document/9746977
