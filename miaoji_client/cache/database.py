from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


class CacheDatabase:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path.home() / ".miaoji" / "cache.sqlite3"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def _init_schema(self) -> None:
        with self.connect() as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
            conn.execute("CREATE TABLE IF NOT EXISTS pending_sync (id INTEGER PRIMARY KEY AUTOINCREMENT, endpoint TEXT NOT NULL, payload TEXT NOT NULL)")

    def set_json(self, key: str, value: Any) -> None:
        with self.connect() as conn:
            conn.execute("REPLACE INTO kv(key, value) VALUES(?, ?)", (key, json.dumps(value, ensure_ascii=False)))

    def get_json(self, key: str, default: Any = None) -> Any:
        with self.connect() as conn:
            row = conn.execute("SELECT value FROM kv WHERE key=?", (key,)).fetchone()
        return default if row is None else json.loads(row[0])

    def enqueue_sync(self, endpoint: str, payload: dict[str, Any]) -> None:
        with self.connect() as conn:
            conn.execute("INSERT INTO pending_sync(endpoint, payload) VALUES(?, ?)", (endpoint, json.dumps(payload, ensure_ascii=False)))
