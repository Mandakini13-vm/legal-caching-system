import sqlite3
import time
from threading import Lock


class CaseCache:
    def __init__(self, db_path, ttl=60, enabled=True):
        self.db_path = db_path
        self.ttl = ttl
        self.enabled = enabled
        self.cache = {}
        self.lock = Lock()
        self.hits = 0
        self.misses = 0

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS cases (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    status TEXT NOT NULL
                )
            """)
            conn.execute("""
                INSERT OR IGNORE INTO cases
                (id, title, status)
                VALUES (1, 'Sample Contract Dispute', 'Pending')
            """)

    def get_case(self, case_id):
        with self.lock:
            now = time.monotonic()

            if self.enabled and case_id in self.cache:
                expires, case = self.cache[case_id]
                if now < expires:
                    self.hits += 1
                    return case.copy()
                del self.cache[case_id]

            self.misses += 1

            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute(
                    "SELECT * FROM cases WHERE id = ?",
                    (case_id,)
                ).fetchone()

            if row is None:
                return None

            case = dict(row)

            if self.enabled:
                self.cache[case_id] = (
                    time.monotonic() + self.ttl,
                    case.copy()
                )

            return case

    def update_case(self, case_id, title, status):
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    """
                    UPDATE cases
                    SET title = ?, status = ?
                    WHERE id = ?
                    """,
                    (title, status, case_id)
                )
                if cursor.rowcount == 0:
                    return False

            # Database commit hone ke baad cache clear karo.
            self.cache.pop(case_id, None)
            return True

    def stats(self):
        with self.lock:
            return {
                "enabled": self.enabled,
                "hits": self.hits,
                "misses": self.misses,
                "entries": len(self.cache)
            }