"""S6-auto judge 2 runner (v2 pre-registration section 14.2): MAEST style activations for rendered excerpts.

Run with the miniforge python (torch 2.9.1, transformers 4.57.6, safetensors present; the eval venv stays light),
CPU only, inside a scope (4 cores / 32G):

    bash model/scripts/scoped.sh 32G 4 ~/miniforge3/bin/python3 -I eval/scripts/s6_judge2.py \
        --renders <renders.jsonl> --model-dir eval/out/models/discogs-maest-30s-pw-129e \
        --prereg docs/v2/prereg.json --amendments docs/v2/amendments.json --out <activations.jsonl> [--threads 4]

renders.jsonl rows: {"key", "wav", "sha256", "synth", "soundfont_sha256", "velocity"} (one per excerpt; key = whatever
the batch key uses). Each WAV must be 16 kHz, mono, 16-bit PCM (the studio's renders, section 14.2 as amended by
Amendment 3: FluidSynth 2.6.0, pinned MuseScore_General.sf2, velocity 80); only its first 30 s are used.
Checks before any audio is read: the protocol is prereg.json overlaid with amendments.json (mtselect.protocol); every
pinned model file's SHA-256 (s6_auto.judge2.files_sha256), the vendored feature extractor's SHA-256, each row's synth,
SoundFont SHA-256 and velocity against s6_auto.judge2.render (any other renderer is refused), and each WAV's own
SHA-256 against the render manifest. Offline: no hub access, no
trust_remote_code. Output rows: {"key", "wav_sha256", "activations": {label: sigmoid(logit)}} for all 400 labels
(explicit sigmoid, never the pipeline's softmax). Scores (jazz family / ragtime) are computed by mtjudge.s6 from these.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(os.path.dirname(HERE), "src", "mtjudge", "vendor", "feature_extraction_maest.py")
PROTOCOL = os.path.join(os.path.dirname(HERE), "src", "mtselect", "protocol.py")  # standard library only
RENDER_FIELDS = ("synth", "soundfont_sha256", "velocity")  # each render row must match the protocol
SR, SECONDS = 16000, 30


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pins(model_dir: str, pins: dict) -> None:
    for name, want in pins.items():
        p = VENDOR if name == "feature_extraction_maest.py" else os.path.join(model_dir, name)
        if not os.path.exists(p) or sha256(p) != want:
            raise SystemExit(f"{p}: missing or sha256 differs from the pinned {want[:12]}...")


def load_protocol(prereg: str, amendments: str) -> dict:
    spec = importlib.util.spec_from_file_location("mt_protocol", PROTOCOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.load(prereg, amendments, require_committed=False)


def check_render_rows(rows: list[dict], render: dict) -> None:
    """Refuse any render not made as the protocol's s6_auto.judge2.render says (Amendment 3: FluidSynth 2.6.0)."""
    for k in RENDER_FIELDS:
        if k not in render:
            raise SystemExit(f"protocol s6_auto.judge2.render has no {k!r} (Amendment 3 not in amendments.json?)")
    for r in rows:
        for k in RENDER_FIELDS:
            if r.get(k) != render[k]:
                raise SystemExit(f"{r.get('key')}: render {k} = {r.get(k)!r}, the protocol requires {render[k]!r} "
                                 f"(section 14.2, Amendment 3)")


def read_wav(path: str):
    import numpy as np

    with wave.open(path, "rb") as w:
        if w.getframerate() != SR or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise SystemExit(f"{path}: needs 16 kHz mono 16-bit PCM, got {w.getframerate()} Hz, "
                             f"{w.getnchannels()} ch, {8 * w.getsampwidth()}-bit")
        n = min(w.getnframes(), SR * SECONDS)
        x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768.0
    return x


def load_extractor(model_dir: str):
    spec = importlib.util.spec_from_file_location("feature_extraction_maest", VENDOR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    cfg = json.load(open(os.path.join(model_dir, "preprocessor_config.json")))
    for k in ("auto_map", "feature_extractor_type"):
        cfg.pop(k, None)
    return mod.MAESTFeatureExtractor(**cfg)


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="s6-judge2", description=__doc__.split("\n\n")[0])
    p.add_argument("--renders", required=True)
    p.add_argument("--model-dir", required=True)
    p.add_argument("--prereg", required=True, help="docs/v2/prereg.json (pins and labels)")
    p.add_argument("--amendments", required=True, help="docs/v2/amendments.json (overlaid on prereg.json)")
    p.add_argument("--out", required=True)
    p.add_argument("--threads", type=int, default=4)
    a = p.parse_args(argv)
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    judge2 = load_protocol(a.prereg, a.amendments)["s6_auto"]["judge2"]
    check_pins(a.model_dir, judge2["files_sha256"])
    rows = [json.loads(x) for x in open(a.renders) if x.strip()]
    check_render_rows(rows, judge2["render"])
    for r in rows:
        if sha256(r["wav"]) != r["sha256"]:
            raise SystemExit(f"{r['wav']}: sha256 differs from the render manifest")
    import torch
    from transformers import ASTForAudioClassification

    torch.set_num_threads(a.threads)
    model = ASTForAudioClassification.from_pretrained(a.model_dir, local_files_only=True).eval()
    labels = [model.config.id2label[i] for i in range(model.config.num_labels)]
    fx = load_extractor(a.model_dir)
    done = set()
    if os.path.exists(a.out):  # resumable by row
        done = {json.loads(x)["key"] for x in open(a.out) if x.strip()}
    with open(a.out, "a", encoding="utf-8") as fh, torch.no_grad():
        for r in rows:
            if r["key"] in done:
                continue
            feats = fx(read_wav(r["wav"]), sampling_rate=SR, return_tensors="pt")
            logits = model(**feats).logits[0]
            act = torch.sigmoid(logits).tolist()
            fh.write(json.dumps({"key": r["key"], "wav_sha256": r["sha256"],
                                 "activations": dict(zip(labels, [round(v, 6) for v in act]))}) + "\n")
            fh.flush()
    print(f"{len(rows) - len(done)} excerpts scored -> {a.out}")


if __name__ == "__main__":
    sys.exit(main())
