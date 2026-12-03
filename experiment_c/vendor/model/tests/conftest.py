from pathlib import Path

import pytest
import torch

# Tiny CPU models: many threads only add sync overhead on this 32-core box.
torch.set_num_threads(4)

# expc vendor patch (2026-11-24): two v2-only tests assume this tree sits at <repo>/model (they take the repo root as
# the model directory's parent). In experiment_c/vendor/model that parent is experiment_c/vendor, so `git archive
# main eval` exits 128 and main_runs.sh looks for vendor/runs/data/.../meta.json. Experiment C uses neither the arm E
# loop nor v2_chain.sh (it has its own scripts/c1750_*.sh); both tests pass upstream at 5e95ac4.
_VENDORED = Path(__file__).resolve().parents[1].parent.name == "vendor"
_NEEDS_REPO_LAYOUT = {
    "tests/test_arme.py::test_loop_end_to_end_on_cpu",
    "tests/test_v2_chain.py::test_chain_dry_run",
}


def pytest_collection_modifyitems(config, items):
    if not _VENDORED:
        return
    mark = pytest.mark.skip(reason="expc vendored copy: needs the <repo>/model layout (v2 arm E / v2_chain only; "
                                   "passes upstream at 5e95ac4)")
    root = Path(__file__).resolve().parents[1]
    for item in items:
        try:
            rel = Path(item.path).resolve().relative_to(root).as_posix()
        except ValueError:  # items from experiment_c/tests when run from experiment_c
            continue
        if f"{rel}::{item.name}" in _NEEDS_REPO_LAYOUT:
            item.add_marker(mark)


@pytest.fixture(autouse=True, scope="session")
def _canary_cache(tmp_path_factory):
    """Clean-file markers go to a temporary directory, never into runs/ (session scope: module fixtures read files too)."""
    import os
    os.environ["MTMODEL_CANARY_CACHE"] = str(tmp_path_factory.mktemp("canary-cache"))
    yield
    os.environ.pop("MTMODEL_CANARY_CACHE", None)
