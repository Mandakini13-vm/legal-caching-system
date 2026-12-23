import time

from case_cache import CaseCache


def test_cache_returns_updated_data(tmp_path):
    db_path = str(tmp_path / "test.db")
    cache = CaseCache(db_path, ttl=60, enabled=True)

    original = cache.get_case(1)
    assert original["status"] == "Pending"

    cached = cache.get_case(1)
    assert cached["status"] == "Pending"

    assert cache.update_case(1, "Updated Contract", "Resolved")

    updated = cache.get_case(1)
    assert updated["title"] == "Updated Contract"
    assert updated["status"] == "Resolved"


def test_cache_expires_after_ttl(tmp_path):
    db_path = str(tmp_path / "test.db")
    cache = CaseCache(db_path, ttl=0.1, enabled=True)

    first = cache.get_case(1)
    assert first["status"] == "Pending"

    time.sleep(0.2)

    second = cache.get_case(1)
    assert second["status"] == "Pending"

    assert cache.stats()["hits"] == 0
    assert cache.stats()["misses"] == 2


def test_cache_disabled(tmp_path):
    db_path = str(tmp_path / "test.db")
    cache = CaseCache(db_path, ttl=60, enabled=False)

    cache.get_case(1)
    cache.get_case(1)

    stats = cache.stats()

    assert stats["enabled"] is False
    assert stats["hits"] == 0
    assert stats["misses"] == 2
    assert stats["entries"] == 0