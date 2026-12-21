import hashlib
import json
import sqlite3
from contextlib import closing

import config


def _conn():
    conn = sqlite3.connect(config.DB_PATH, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS verdicts (
            claim_hash TEXT PRIMARY KEY,
            claim      TEXT,
            result     TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    return conn


def _hash(key: str) -> str:
    return hashlib.sha256(key.strip().lower().encode()).hexdigest()


def get_cached(key: str):
    """`key` should encode the claim AND the pipeline settings (see pipeline.cache_key)."""
    with closing(_conn()) as conn:
        row = conn.execute(
            "SELECT result FROM verdicts "
            "WHERE claim_hash = ? AND created_at >= datetime('now', ?)",
            (_hash(key), f"-{config.CACHE_TTL_DAYS} days"),
        ).fetchone()
    return json.loads(row[0]) if row else None


def save_cached(claim: str, key: str, result: dict) -> None:
    with closing(_conn()) as conn, conn:
        conn.execute(
            "INSERT OR REPLACE INTO verdicts (claim_hash, claim, result) VALUES (?, ?, ?)",
            (_hash(key), claim, json.dumps(result)),
        )


def get_history(limit: int = 20) -> list[dict]:
    """Most recent checks, one row per distinct claim."""
    with closing(_conn()) as conn:
        rows = conn.execute(
            "SELECT result, created_at FROM verdicts ORDER BY created_at DESC LIMIT ?",
            (limit * 3,),
        ).fetchall()
    seen, out = set(), []
    for r, t in rows:
        item = {**json.loads(r), "created_at": t}
        k = item["claim"].strip().lower()
        if k in seen:
            continue
        seen.add(k)
        out.append(item)
        if len(out) == limit:
            break
    return out


def clear_cache() -> None:
    with closing(_conn()) as conn, conn:
        conn.execute("DELETE FROM verdicts")