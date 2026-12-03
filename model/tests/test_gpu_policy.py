from mtmodel import gpu


def snap(total=46068, used=0, lane=0, foreign=0, foreign_pids=()):
    return {"gpu_mem_total_mib": total, "gpu_mem_used_mib": used, "lane_used_mib": lane,
            "foreign_used_mib": foreign, "foreign_pids": list(foreign_pids)}


def test_card_ours_alone_allows_42_gib():
    s = snap(used=0)  # 46068 MiB = 44.99 GiB card, nothing on it
    assert 41.9 <= gpu.lane_total_gib(s) <= 42.0
    assert 41.9 <= gpu.launch_budget_gib(s) <= 42.0
    s = snap(used=22 * 1024, lane=22 * 1024)  # our runs already hold 22 GiB
    assert 19.9 <= gpu.launch_budget_gib(s) <= 20.0
    assert gpu.over_budget(s) is None
    assert gpu.over_budget(snap(used=42 * 1024, lane=42 * 1024)) is None
    assert gpu.launch_budget_gib(snap(used=42 * 1024, lane=42 * 1024)) == 0.0


def test_no_expiry():
    assert not hasattr(gpu, "weekend_allowance_active")
    assert gpu.lane_total_gib(snap()) == gpu.lane_total_gib(snap())  # no clock in the rule


def test_over_42_gib_is_over_budget():
    assert "card ours alone" in gpu.over_budget(snap(used=43 * 1024, lane=43 * 1024))


def test_foreign_process_tightens():
    s = snap(used=(33 + 16) * 1024 - 3000, lane=33 * 1024, foreign=16 * 1024 - 3000, foreign_pids=[42])
    assert gpu.lane_total_gib(s) <= 20.0
    assert gpu.launch_budget_gib(s) == 0.0
    assert "foreign GPU pids [42]" in gpu.over_budget(s)


def test_foreign_process_small_card_share():
    # a 30 GiB foreign process leaves 15 GiB: min(20, 15 - 4) = 11
    s = snap(used=30 * 1024, foreign=30 * 1024, foreign_pids=[7])
    assert abs(gpu.lane_total_gib(s) - (46068 / 1024 - 30 - 4)) < 1e-6
    assert gpu.launch_budget_gib(s) <= 11.0
    assert gpu.over_budget(snap(used=40 * 1024, lane=10 * 1024, foreign=30 * 1024, foreign_pids=[7])) is None
