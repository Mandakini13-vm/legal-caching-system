from case_cache import CaseCache


def test_cache_returns_updated_data(tmp_path):
    db_path = str(tmp_path / "test.db")
    cache = CaseCache(db_path, ttl=60, enabled=True)

    # First request: database se data load hoga
    original = cache.get_case(1)
    assert original["status"] == "Pending"

    # Second request: cache hit hona chahiye
    cached = cache.get_case(1)
    assert cached["status"] == "Pending"

    # Update ke baad old cache invalidate hona chahiye
    assert cache.update_case(1, "Updated Contract", "Resolved")

    updated = cache.get_case(1)

    assert updated["title"] == "Updated Contract"
    assert updated["status"] == "Resolved"