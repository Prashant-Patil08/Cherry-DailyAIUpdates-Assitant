
import sqlite3
from pathlib import Path
from datetime import datetime

from config.settings import DB_PATH

Path("database").mkdir(exist_ok=True)


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_conn()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_type TEXT DEFAULT 'daily',
        created_at TEXT NOT NULL,
        content TEXT NOT NULL,
        html TEXT
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS tracked_repos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_name TEXT NOT NULL,
        stars INTEGER DEFAULT 0,
        description TEXT,
        url TEXT,
        snapshot_date TEXT NOT NULL,
        UNIQUE(repo_name, snapshot_date)
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS tracked_models (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id TEXT NOT NULL,
        downloads INTEGER DEFAULT 0,
        likes INTEGER DEFAULT 0,
        snapshot_date TEXT NOT NULL,
        UNIQUE(model_id, snapshot_date)
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS tracked_papers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        arxiv_id TEXT NOT NULL,
        title TEXT NOT NULL,
        summary TEXT,
        snapshot_date TEXT NOT NULL,
        UNIQUE(arxiv_id)
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS tracked_news (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        url TEXT,
        source TEXT,
        snapshot_date TEXT NOT NULL,
        UNIQUE(url)
    )
    """)

    conn.commit()
    conn.close()

    print("[DB] Initialized.")


def save_report(
    content: str,
    html: str = "",
    report_type: str = "daily"
):

    conn = get_conn()

    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO reports
        (
            report_type,
            created_at,
            content,
            html
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            report_type,
            datetime.now().isoformat(),
            content,
            html
        )
    )

    report_id = cur.lastrowid

    conn.commit()
    conn.close()

    return report_id


def save_repos(repos: list):

    today = datetime.now().strftime(
        "%Y-%m-%d"
    )

    conn = get_conn()

    for repo in repos:

        try:

            conn.execute(
                """
                INSERT OR IGNORE
                INTO tracked_repos
                (
                    repo_name,
                    stars,
                    description,
                    url,
                    snapshot_date
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    repo.get("name"),
                    repo.get("stars", 0),
                    repo.get("description", ""),
                    repo.get("url", ""),
                    today
                )
            )

        except Exception:
            pass

    conn.commit()
    conn.close()


def save_models(models: list):

    today = datetime.now().strftime(
        "%Y-%m-%d"
    )

    conn = get_conn()

    for model in models:

        try:

            conn.execute(
                """
                INSERT OR IGNORE
                INTO tracked_models
                (
                    model_id,
                    downloads,
                    likes,
                    snapshot_date
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    model.get("id"),
                    model.get("downloads", 0),
                    model.get("likes", 0),
                    today
                )
            )

        except Exception:
            pass

    conn.commit()
    conn.close()


def save_papers(papers: list):

    conn = get_conn()

    for paper in papers:

        try:

            conn.execute(
                """
                INSERT OR IGNORE
                INTO tracked_papers
                (
                    arxiv_id,
                    title,
                    summary,
                    snapshot_date
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    paper.get(
                        "arxiv_id",
                        ""
                    ),
                    paper.get(
                        "title",
                        ""
                    ),
                    paper.get(
                        "summary",
                        ""
                    )[:500],
                    datetime.now().strftime(
                        "%Y-%m-%d"
                    )
                )
            )

        except Exception:
            pass

    conn.commit()
    conn.close()


def get_latest_report(
    offset: int = 0
):

    conn = get_conn()

    row = conn.execute(
        """
        SELECT
            id,
            report_type,
            created_at,
            content
        FROM reports
        ORDER BY id DESC
        LIMIT 1 OFFSET ?
        """,
        (offset,)
    ).fetchone()

    conn.close()

    if not row:
        return None

    return {
        "id": row[0],
        "type": row[1],
        "created_at": row[2],
        "content": row[3]
    }


def get_yesterday_repos():

    conn = get_conn()

    rows = conn.execute(
        """
        SELECT
            repo_name,
            stars
        FROM tracked_repos
        WHERE snapshot_date =
            date('now','-1 day')
        """
    ).fetchall()

    conn.close()

    return [
        {
            "name": row[0],
            "stars": row[1]
        }
        for row in rows
    ]


def get_yesterday_models():

    conn = get_conn()

    rows = conn.execute(
        """
        SELECT
            model_id,
            downloads
        FROM tracked_models
        WHERE snapshot_date =
            date('now','-1 day')
        """
    ).fetchall()

    conn.close()

    return [
        {
            "model_id": row[0],
            "downloads": row[1]
        }
        for row in rows
    ]


def get_all_reports(
    limit: int = 50
):

    conn = get_conn()

    rows = conn.execute(
        """
        SELECT
            id,
            report_type,
            created_at
        FROM reports
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,)
    ).fetchall()

    conn.close()

    return [
        {
            "id": row[0],
            "type": row[1],
            "created_at": row[2]
        }
        for row in rows
    ]


def get_report_by_id(
    report_id: int
):

    conn = get_conn()

    row = conn.execute(
        """
        SELECT
            id,
            report_type,
            created_at,
            content,
            html
        FROM reports
        WHERE id = ?
        """,
        (report_id,)
    ).fetchone()

    conn.close()

    if not row:
        return None

    return {
        "id": row[0],
        "type": row[1],
        "created_at": row[2],
        "content": row[3],
        "html": row[4]
    }


def get_stats():

    conn = get_conn()

    stats = {
        "reports":
            conn.execute(
                "SELECT COUNT(*) FROM reports"
            ).fetchone()[0],

        "repos":
            conn.execute(
                """
                SELECT COUNT(DISTINCT repo_name)
                FROM tracked_repos
                """
            ).fetchone()[0],

        "models":
            conn.execute(
                """
                SELECT COUNT(DISTINCT model_id)
                FROM tracked_models
                """
            ).fetchone()[0],

        "papers":
            conn.execute(
                "SELECT COUNT(*) FROM tracked_papers"
            ).fetchone()[0],
    }

    conn.close()

    return stats

