"""
Cherry AI Research Intelligence Platform
Database connection and initialization.

Uses psycopg3 for Postgres + pgvector support.
"""

import os
import psycopg
from psycopg_pool import ConnectionPool
from contextlib import contextmanager

from app.db.schema import get_schema_sql


# Database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://cherry:cherry@localhost:5432/cherry")

# Connection pool (lazy init)
_pool: ConnectionPool = None


def get_pool() -> ConnectionPool:
    """Get or create the connection pool."""
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            conninfo=DATABASE_URL,
            min_size=2,
            max_size=10,
            open=True,
        )
    return _pool


def init_db():
    """
    Initialize database schema.
    Safe to call multiple times (uses IF NOT EXISTS).
    """
    schema_sql = get_schema_sql()
    
    with get_connection() as conn:
        # Execute full schema
        conn.execute(schema_sql)
        conn.commit()
    
    print("[DB] Schema initialized.")


@contextmanager
def get_connection():
    """Get a connection from the pool."""
    conn = get_pool().getconn()
    try:
        yield conn
    finally:
        get_pool().putconn(conn)


def close_pool():
    """Close the connection pool (for cleanup)."""
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


# ─────────────────────────────────────────────
# Source health tracking
# ─────────────────────────────────────────────

def record_source_success(source_name: str):
    """Record a successful collection for a source."""
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO sources (name, tier, type, url, last_success_at, failure_streak)
            VALUES (%s, 2, 'api', NULL, now(), 0)
            ON CONFLICT (name) DO UPDATE SET
                last_success_at = now(),
                failure_streak = 0
        """, (source_name,))
        conn.commit()


def record_source_failure(source_name: str):
    """Record a failed collection for a source."""
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO sources (name, tier, type, url, last_failure_at, failure_streak)
            VALUES (%s, 2, 'api', NULL, now(), 1)
            ON CONFLICT (name) DO UPDATE SET
                last_failure_at = now(),
                failure_streak = sources.failure_streak + 1
        """, (source_name,))
        conn.commit()


def get_unhealthy_sources(threshold: int = 3) -> list:
    """Get sources with failure streak >= threshold."""
    with get_connection() as conn:
        cur = conn.execute("""
            SELECT name, tier, type, failure_streak, last_success_at, last_failure_at
            FROM sources
            WHERE failure_streak >= %s
            ORDER BY failure_streak DESC
        """, (threshold,))
        return cur.fetchall()


# ─────────────────────────────────────────────
# Item operations
# ─────────────────────────────────────────────

def save_item(item_dict: dict) -> int:
    """
    Save a single item to the database.
    Returns the item ID.
    """
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO items (
                source_id, source_name, source_tier,
                title, canonical_url, url, summary, full_text, author,
                published_at, metrics, also_covered_by, raw_payload,
                primary_category, tags
            ) VALUES (
                (SELECT id FROM sources WHERE name = %s),
                %s, %s,
                %s, %s, %s, %s, %s, %s,
                %s, %s::jsonb, %s, %s::jsonb,
                %s, %s
            )
            ON CONFLICT (canonical_url) DO UPDATE SET
                title = EXCLUDED.title,
                summary = EXCLUDED.summary,
                also_covered_by = array_cat(items.also_covered_by, EXCLUDED.also_covered_by),
                metrics = items.metrics || EXCLUDED.metrics
            RETURNING id
        """, (
            item_dict.get("source_name"),
            item_dict.get("source_name"),
            item_dict.get("source_tier", 2),
            item_dict.get("title"),
            item_dict.get("canonical_url"),
            item_dict.get("url"),
            item_dict.get("summary"),
            item_dict.get("full_text"),
            item_dict.get("author"),
            item_dict.get("published_at"),
            item_dict.get("metrics", {}),
            item_dict.get("also_covered_by", []),
            item_dict.get("raw_payload", {}),
            item_dict.get("primary_category"),
            item_dict.get("tags", []),
        ))
        conn.commit()
        return cur.fetchone()[0]


def save_items_batch(items: list) -> list:
    """Save multiple items, return list of IDs."""
    return [save_item(item) for item in items]


# ─────────────────────────────────────────────
# Snapshot operations
# ─────────────────────────────────────────────

def save_daily_snapshot(snapshot_date: str, item_scores: list):
    """
    Save a daily snapshot of item scores.
    
    Args:
        snapshot_date: Date string 'YYYY-MM-DD'
        item_scores: List of dicts with item_id, score, score_breakdown, rank_in_category, global_rank
    """
    with get_connection() as conn:
        for item in item_scores:
            conn.execute("""
                INSERT INTO daily_snapshots (
                    snapshot_date, item_id, score, score_breakdown,
                    rank_in_category, global_rank
                ) VALUES (%s, %s, %s, %s::jsonb, %s, %s)
                ON CONFLICT (snapshot_date, item_id) DO UPDATE SET
                    score = EXCLUDED.score,
                    score_breakdown = EXCLUDED.score_breakdown,
                    rank_in_category = EXCLUDED.rank_in_category,
                    global_rank = EXCLUDED.global_rank
            """, (
                snapshot_date,
                item["item_id"],
                item["score"],
                item["score_breakdown"],
                item.get("rank_in_category"),
                item.get("global_rank"),
            ))
        conn.commit()


def get_snapshot(snapshot_date: str) -> dict:
    """
    Get a snapshot by date.
    Returns dict: {item_id: (score, rank_in_category)}
    """
    with get_connection() as conn:
        cur = conn.execute("""
            SELECT item_id, score, rank_in_category
            FROM daily_snapshots
            WHERE snapshot_date = %s
        """, (snapshot_date,))
        rows = cur.fetchall()
        return {row[0]: (row[1], row[2]) for row in rows}


# ─────────────────────────────────────────────
# Change event operations
# ─────────────────────────────────────────────

def save_change_events(snapshot_date: str, events: list):
    """Save change events for a date."""
    with get_connection() as conn:
        for event in events:
            conn.execute("""
                INSERT INTO change_events (snapshot_date, item_id, change_type, delta)
                VALUES (%s, %s, %s, %s::jsonb)
            """, (
                snapshot_date,
                event["item_id"],
                event["change_type"],
                event.get("delta", {}),
            ))
        conn.commit()


def get_change_events(snapshot_date: str) -> list:
    """Get change events for a date."""
    with get_connection() as conn:
        cur = conn.execute("""
            SELECT item_id, change_type, delta
            FROM change_events
            WHERE snapshot_date = %s
            ORDER BY change_type, item_id
        """, (snapshot_date,))
        return [
            {"item_id": row[0], "change_type": row[1], "delta": row[2]}
            for row in cur.fetchall()
        ]
