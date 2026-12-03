"""The vendored sampler's in-file unseen mark (expc vendor patch from model/patches/expc-vendored-sample-unseen-mark.diff,
see vendor/PROVENANCE.md): every --unseen sample file starts with "%unseen v2-prereg-0.6 <run id>", seen files never do.
Experiment C itself never samples with --unseen; this keeps the vendored copy in step with the model lane's rule."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor" / "model"
sys.path.insert(0, str(VENDOR / "src"))

from mtmodel.corpus import iter_records  # noqa: E402
from mtmodel.prepare import prepare  # noqa: E402
from mtmodel.sample import UNSEEN_MARK, sample, unseen_mark_line  # noqa: E402
from mtmodel.sample import main as sample_main  # noqa: E402
from mtmodel.tokenizer import save_tokenizer, train_tokenizer  # noqa: E402
from mtmodel.train import train  # noqa: E402

TOY = VENDOR / "fixtures" / "toy_corpus.jsonl"


@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):
    import os
    os.environ.setdefault("MTMODEL_CANARY_CACHE", str(tmp_path_factory.mktemp("canary-cache")))
    d = tmp_path_factory.mktemp("data")
    texts = [r.get("abc") or r["text"] for r in iter_records([TOY], "main1909")]
    save_tokenizer(train_tokenizer(texts, 300), d / "tok.json", "main1909")
    prepare([str(TOY)], [], "main1909", str(d / "tok.json"), 32, str(d), val_frac=0.25, augment_epochs=3)
    return d


def tiny(run, data):
    train(dict(run=str(run), data=str(data), preset="tiny", n_layer=2, n_head=2, n_embd=32, block_size=32,
               micro_batch=4, grad_accum=2, max_steps=2, warmup_steps=1, decay_frac=0.25, eval_interval=2,
               eval_iters=1, log_interval=1, device="cpu", compile=False, dropout=0.0))


def sample_files(run):
    return sorted(p for p in (run / "samples").iterdir() if p.suffix in (".abc", ".txt"))


def test_mark_line_format():
    assert UNSEEN_MARK == "%unseen v2-prereg-0.6"
    assert unseen_mark_line("c1750-x-s0") == "%unseen v2-prereg-0.6 c1750-x-s0\n"
    for bad in ("", "a\nb", "a\rb"):
        with pytest.raises(ValueError):
            unseen_mark_line(bad)


def test_unseen_sample_files_start_with_the_mark(tmp_path, data_dir):
    run = tmp_path / "unseen-run"
    tiny(run, data_dir)
    sample(str(run), "latest", None, n_total=3, max_new_tokens=8, batch=2, device="cpu", unseen=True)
    sample_main(["--run", str(run), "--checkpoint", "latest", "--n-total", "5", "--max-new-tokens", "8",
                 "--device", "cpu", "--unseen"])  # the CLI path, resuming the same pool
    files = sample_files(run)
    assert len(files) == 5
    for f in files:
        assert f.read_text(encoding="utf-8").splitlines()[0] == f"{UNSEEN_MARK} unseen-run", f


def test_seen_sample_files_carry_no_mark(tmp_path, data_dir):
    run = tmp_path / "seen-run"
    tiny(run, data_dir)
    sample(str(run), "latest", None, n_total=2, max_new_tokens=8, device="cpu")
    files = sample_files(run)
    assert len(files) == 2 and not any(UNSEEN_MARK in f.read_text(encoding="utf-8") for f in files)
