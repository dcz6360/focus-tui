"""SQLite storage layer for focus-tui session records.

The database lives at ``~/.focus-tui/sessions.db`` by default. The location can
be overridden with the ``FOCUS_TUI_DB`` environment variable, which keeps the
public API simple while remaining easy to test with a temporary path.
"""

from __future__ import annotations

import os
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Optional

# Default on-disk location for the session database.
DEFAULT_DB_PATH = Path.home() / ".focus-tui" / "sessions.db"

# Session type constants.
SESSION_TYPE_WORK = "WORK"
SESSION_TYPE_BREAK = "BREAK"

# Override the database path via this environment variable.
_ENV_OVERRIDE = "FOCUS_TUI_DB"


def _get_db_path() -> Path:
    """Return the configured database path, honoring the env override."""
    env = os.environ.get(_ENV_OVERRIDE)
    if env:
        return Path(env)
    return DEFAULT_DB_PATH


def _connect(db_path: Path) -> sqlite3.Connection:
    """Open a SQLite connection to the given path."""
    return sqlite3.connect(str(db_path))


def init_db(db_path: Optional[Path] = None) -> Path:
    """Create the data directory and sessions table if missing.

    Returns the resolved database path that was initialised.
    """
    path = db_path or _get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = _connect(path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                start_ts     REAL    NOT NULL,
                duration_min INTEGER NOT NULL,
                type         TEXT    NOT NULL,
                day          TEXT    NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_sessions_day ON sessions(day)"
        )
        conn.commit()
    finally:
        conn.close()
    return path


def record_session(
    start_ts: float,
    duration_min: int,
    session_type: str,
    db_path: Optional[Path] = None,
) -> None:
    """Persist a single completed session row."""
    path = db_path or _get_db_path()
    init_db(path)
    day = datetime.fromtimestamp(start_ts).strftime("%Y-%m-%d")
    conn = _connect(path)
    try:
        conn.execute(
            "INSERT INTO sessions (start_ts, duration_min, type, day) "
            "VALUES (?, ?, ?, ?)",
            (start_ts, duration_min, session_type, day),
        )
        conn.commit()
    finally:
        conn.close()


def _week_start(today: Optional[date] = None) -> date:
    """Return the Monday of the current (ISO) week."""
    today = today or date.today()
    return today - timedelta(days=today.weekday())


def _fetch_rows(db_path: Path, since_ts: Optional[float] = None) -> list[tuple]:
    """Read raw session rows, optionally filtered by a start timestamp."""
    conn = _connect(db_path)
    try:
        if since_ts is None:
            return conn.execute(
                "SELECT start_ts, duration_min, type, day FROM sessions"
            ).fetchall()
        return conn.execute(
            "SELECT start_ts, duration_min, type, day FROM sessions "
            "WHERE start_ts >= ?",
            (since_ts,),
        ).fetchall()
    finally:
        conn.close()


def get_weekly_stats(db_path: Optional[Path] = None) -> dict[str, Any]:
    """Return aggregated statistics for the current week (Monday onwards)."""
    path = db_path or _get_db_path()
    if not path.exists():
        return _empty_stats()
    start = _week_start()
    since_ts = datetime.combine(start, datetime.min.time()).timestamp()
    return _aggregate(_fetch_rows(path, since_ts))


def get_all_stats(db_path: Optional[Path] = None) -> dict[str, Any]:
    """Return aggregated statistics across the full recorded history."""
    path = db_path or _get_db_path()
    if not path.exists():
        return _empty_stats()
    return _aggregate(_fetch_rows(path))


def reset(db_path: Optional[Path] = None) -> None:
    """Delete every session row from the database (no-op if missing)."""
    path = db_path or _get_db_path()
    if not path.exists():
        return
    conn = _connect(path)
    try:
        conn.execute("DELETE FROM sessions")
        conn.commit()
    finally:
        conn.close()


def _empty_stats() -> dict[str, Any]:
    """Stats dictionary returned when no data is available."""
    return {
        "total_focus_min": 0,
        "break_min": 0,
        "pomodoro_count": 0,
        "session_count": 0,
        "streak": 0,
        "daily": {},
        "best_hour": None,
    }


def _aggregate(rows: list[tuple]) -> dict[str, Any]:
    """Aggregate raw rows into a stats dictionary."""
    total_focus_min = 0
    break_min = 0
    pomodoro_count = 0
    daily: dict[str, int] = {}
    hour_counts: dict[int, int] = {}
    work_days: set[str] = set()

    for start_ts, duration_min, stype, day in rows:
        if stype == SESSION_TYPE_WORK:
            total_focus_min += duration_min
            pomodoro_count += 1
            work_days.add(day)
        else:
            break_min += duration_min
        daily[day] = daily.get(day, 0) + duration_min
        hour = datetime.fromtimestamp(start_ts).hour
        hour_counts[hour] = hour_counts.get(hour, 0) + 1

    best_hour = max(hour_counts, key=hour_counts.get) if hour_counts else None
    return {
        "total_focus_min": total_focus_min,
        "break_min": break_min,
        "pomodoro_count": pomodoro_count,
        "session_count": len(rows),
        "streak": _compute_streak(work_days),
        "daily": daily,
        "best_hour": best_hour,
    }


def _compute_streak(work_days: set[str]) -> int:
    """Count consecutive days (ending today or yesterday) with work sessions."""
    if not work_days:
        return 0
    cursor = date.today()
    if cursor.strftime("%Y-%m-%d") not in work_days:
        cursor -= timedelta(days=1)
        if cursor.strftime("%Y-%m-%d") not in work_days:
            return 0
    streak = 0
    while cursor.strftime("%Y-%m-%d") in work_days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak
