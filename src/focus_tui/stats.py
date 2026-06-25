"""Rich-rendered statistics views for focus-tui."""

from __future__ import annotations

from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from . import storage


def _format_hour_range(hour: int) -> str:
    """Render an integer hour as a friendly ``HH:00 - HH+1:00`` range."""
    return f"{hour:02d}:00 - {(hour + 1) % 24:02d}:00"


def _empty_panel(console: Console, title: str) -> None:
    """Render a friendly empty-state panel when no sessions are recorded."""
    console.print(
        Panel(
            Text(
                "暂无专注记录。运行 focus-tui 开始你的第一个番茄钟吧！",
                style="yellow",
            ),
            title=title,
            border_style="cyan",
        )
    )


def _summary_table(stats: dict[str, Any], title: str) -> Table:
    """Build the headline metrics table."""
    hours = stats["total_focus_min"] / 60
    best = stats["best_hour"]
    best_text = _format_hour_range(best) if best is not None else "暂无数据"
    table = Table(title=title, show_header=True, header_style="bold magenta")
    table.add_column("指标", style="cyan", no_wrap=True)
    table.add_column("数值", style="green")
    table.add_row("专注时长", f"{stats['total_focus_min']} 分钟（{hours:.2f} 小时）")
    table.add_row("番茄钟数", str(stats["pomodoro_count"]))
    table.add_row("休息时长", f"{stats['break_min']} 分钟")
    table.add_row("总会话数", str(stats["session_count"]))
    table.add_row("连续天数 (streak)", f"{stats['streak']} 天")
    table.add_row("最佳专注时段", best_text)
    return table


def _daily_table(stats: dict[str, Any]) -> Table:
    """Build the per-day distribution table."""
    table = Table(title="按日分布", show_header=True, header_style="bold blue")
    table.add_column("日期", style="cyan", no_wrap=True)
    table.add_column("专注分钟", style="green", justify="right")
    for day in sorted(stats["daily"].keys()):
        table.add_row(day, str(stats["daily"][day]))
    return table


def render_stats(console: Console, *, all_time: bool = False) -> None:
    """Fetch stats from storage and render them to the console.

    When the database is empty a friendly panel is shown instead of an error.
    """
    if all_time:
        stats = storage.get_all_stats()
        title = "全部历史统计"
    else:
        stats = storage.get_weekly_stats()
        title = "本周统计"

    if stats["session_count"] == 0:
        _empty_panel(console, title)
        return

    console.print(_summary_table(stats, title))
    console.print(_daily_table(stats))
