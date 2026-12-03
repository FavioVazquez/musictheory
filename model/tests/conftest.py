import pytest
import torch

# Tiny CPU models: many threads only add sync overhead on this 32-core box.
torch.set_num_threads(4)


@pytest.fixture(autouse=True, scope="session")
def _canary_cache(tmp_path_factory):
    """Clean-file markers go to a temporary directory, never into runs/ (session scope: module fixtures read files too)."""
    import os
    os.environ["MTMODEL_CANARY_CACHE"] = str(tmp_path_factory.mktemp("canary-cache"))
    yield
    os.environ.pop("MTMODEL_CANARY_CACHE", None)
