"""Tests for the focus_tui.storage module.

The database path is redirected to a per-test temporary file via the
``FOCUS_TUI_DB`` environment variable, keeping tests hermetic and fast.
"""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from focus_tui import storage


@pytest.fixture
def isolated_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point storage at a throwaway database inside tmp_path."""
    db_path = tmp_path / "sessions.db"
    monkeypatch.setenv("FOCUS_TUI_DB", str(db_path))
    return db_path


def test_record_session_and_weekly_stats_roundtrip(isolated_db: Path) -> None:
    """Recorded WORK/BREAK sessions should be reflected in weekly stats."""
    storage.init_db()
    now = time.time()

    # All sessions today so they are guaranteed within the current week.
    storage.record_session(now, 25, storage.SESSION_TYPE_WORK)
    storage.record_session(now, 25, storage.SESSION_TYPE_WORK)
    storage.record_session(now, 5, storage.SESSION_TYPE_BREAK)

    stats = storage.get_weekly_stats()

    assert stats["total_focus_min"] == 50  # two work sessions
    assert stats["break_min"] == 5
    assert stats["pomodoro_count"] == 2
    assert stats["session_count"] == 3  # two work + one break this week
    assert stats["streak"] >= 1
    assert stats["best_hour"] is not None
    today = time.strftime("%Y-%m-%d", time.localtime(now))
    assert today in stats["daily"]


def test_all_stats_includes_history(isolated_db: Path) -> None:
    """get_all_stats should include sessions from prior weeks."""
    storage.init_db()
    now = time.time()
    # A session dated 30 days ago (outside the current week).
    storage.record_session(now - 86400 * 30, 50, storage.SESSION_TYPE_WORK)

    weekly = storage.get_weekly_stats()
    assert weekly["session_count"] == 0  # not in the current week

    all_stats = storage.get_all_stats()
    assert all_stats["session_count"] == 1
    assert all_stats["total_focus_min"] == 50
    assert all_stats["pomodoro_count"] == 1


def test_reset_clears_all_data(isolated_db: Path) -> None:
    """reset() should remove every recorded session."""
    storage.init_db()
    now = time.time()
    storage.record_session(now, 25, storage.SESSION_TYPE_WORK)
    storage.record_session(now, 5, storage.SESSION_TYPE_BREAK)
    assert storage.get_all_stats()["session_count"] == 2

    storage.reset()

    stats = storage.get_all_stats()
    assert stats["session_count"] == 0
    assert stats["total_focus_min"] == 0
    assert stats["pomodoro_count"] == 0
    assert stats["break_min"] == 0


def test_empty_database_is_safe(isolated_db: Path) -> None:
    """Stats on a non-existent database must not raise but return zeros."""
    stats = storage.get_weekly_stats()
    assert stats["session_count"] == 0
    assert stats["total_focus_min"] == 0
    # reset on a missing database is a no-op, not an error.
    storage.reset()
