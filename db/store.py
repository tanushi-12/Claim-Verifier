import hashlib
import json
import sqlite3
from contextlib import closing

from config import CACHE_TTL_DAYS, DB_PATH


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS verdicts (
            claim_hash TEXT PRIMARY KEY,
            claim      TEXT,
            result     TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    return conn


def _hash(claim: str) -> str:
    return hashlib.sha256(claim.strip().lower().encode()).hexdigest()


def get_cached(claim: str):
    with closing(_conn()) as conn:
        row = conn.execute(
            "SELECT result FROM verdicts "
            "WHERE claim_hash = ? AND created_at >= datetime('now', ?)",
            (_hash(claim), f"-{CACHE_TTL_DAYS} days"),
        ).fetchone()
    return json.loads(row[0]) if row else None


def save_cached(claim: str, result: dict) -> None:
    with closing(_conn()) as conn, conn:
        conn.execute(
            "INSERT OR REPLACE INTO verdicts (claim_hash, claim, result) VALUES (?, ?, ?)",
            (_hash(claim), claim, json.dumps(result)),
        )


def get_history(limit: int = 20) -> list[dict]:
    with closing(_conn()) as conn:
        rows = conn.execute(
            "SELECT result, created_at FROM verdicts ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [{**json.loads(r), "created_at": t} for r, t in rows]


def clear_cache() -> None:
    with closing(_conn()) as conn, conn:
        conn.execute("DELETE FROM verdicts")