"""Test isolation: nothing a test does depends on state outside its own temporary folders, so the suite gives the
same result however the machine is loaded and whatever else runs (builds, other test runs, other lanes)."""

import pytest


@pytest.fixture(scope="session")
def _session_audio_cache(tmp_path_factory):
    return tmp_path_factory.mktemp("audio-cache")


@pytest.fixture(autouse=True)
def _isolated(monkeypatch, _session_audio_cache):
    # the audio cache: one per test session, never the shared studio/out/.cache that builds and other runs write
    from studio import page
    monkeypatch.setattr(page, "CACHE", _session_audio_cache)
    # the unseen-run guard caches its verdict per path: start every test with an empty cache (order independence)
    from studio import pools
    pools._GUARDED.clear()
    yield
    pools._GUARDED.clear()
