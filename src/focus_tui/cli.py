"""Command-line entry point and subcommand dispatch for focus-tui."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from . import __version__


def _build_parser() -> argparse.ArgumentParser:
    """Build the top-level argument parser with Chinese help text."""
    parser = argparse.ArgumentParser(
        prog="focus-tui",
        description="终端番茄钟 & 专注追踪器 —— 在终端中专注工作、追踪效率。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例:\n"
            "  focus-tui                       启动交互式番茄钟（默认）\n"
            "  focus-tui --work 30 --break 5   自定义工作与休息时长\n"
            "  focus-tui stats                 查看本周专注统计\n"
            "  focus-tui stats --all           查看全部历史统计\n"
            "  focus-tui reset                 清空所有专注记录\n"
        ),
    )
    parser.add_argument(
        "--work",
        type=int,
        default=25,
        metavar="分钟",
        help="单个番茄钟的工作时长（分钟，默认 25）",
    )
    parser.add_argument(
        "--break",
        dest="break_min",
        type=int,
        default=5,
        metavar="分钟",
        help="休息时长（分钟，默认 5）",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"focus-tui {__version__}",
    )

    sub = parser.add_subparsers(dest="command", metavar="<子命令>")
    stats_parser = sub.add_parser("stats", help="显示专注统计摘要")
    stats_parser.add_argument(
        "--all",
        action="store_true",
        help="显示全部历史统计，而非仅本周",
    )
    sub.add_parser("reset", help="清空专注数据库")
    return parser


def _run_stats(all_time: bool) -> int:
    """Render stats to the console."""
    from rich.console import Console

    from . import stats

    console = Console()
    stats.render_stats(console, all_time=all_time)
    return 0


def _run_reset() -> int:
    """Prompt for confirmation then clear the database."""
    from rich.console import Console
    from rich.prompt import Confirm

    from . import storage

    console = Console()
    confirmed = Confirm.ask(
        "确定要清空所有专注记录吗？此操作不可恢复", default=False
    )
    if confirmed:
        storage.reset()
        console.print("[bold green]已清空全部专注记录。[/bold green]")
    else:
        console.print("[dim]已取消，未做任何更改。[/dim]")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Parse arguments and dispatch to the selected subcommand."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "stats":
        return _run_stats(all_time=args.all)
    if args.command == "reset":
        return _run_reset()

    # Default: launch the interactive TUI.
    from . import tui

    tui.run(work_min=args.work, break_min=args.break_min)
    return 0


if __name__ == "__main__":
    sys.exit(main())
