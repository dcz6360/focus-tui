"""Interactive TUI countdown loop using rich Live.

The countdown runs in the terminal alternate screen buffer. Keyboard input is
polled in a non-blocking, cross-platform way: ``msvcrt`` on Windows and
``select`` on Unix (with cbreak mode enabled by :class:`_TerminalRaw`).
"""

from __future__ import annotations

import sys
import time
from typing import Optional

from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.text import Text

from . import storage

# TUI phase states.
STATE_WORK = "WORK"
STATE_BREAK = "BREAK"
STATE_PAUSED = "PAUSED"

# Polling interval (seconds) for the main loop; balances responsiveness/CPU.
_TICK = 0.1


def _key_pressed() -> Optional[str]:
    """Return a single pressed character, or ``None`` when nothing is pressed.

    Cross-platform and non-blocking: ``msvcrt`` on Windows, ``select`` on Unix.
    On Unix the caller must enable cbreak mode (see :class:`_TerminalRaw`).
    """
    if sys.platform == "win32":
        import msvcrt

        if msvcrt.kbhit():
            return msvcrt.getch().decode("utf-8", errors="ignore")
        return None

    import select

    ready, _, _ = select.select([sys.stdin], [], [], 0)
    if ready:
        return sys.stdin.read(1)
    return None


class _TerminalRaw:
    """Context manager enabling raw single-key input on Unix; no-op on Windows."""

    def __init__(self) -> None:
        self._fd: Optional[int] = None
        self._old: Optional[list] = None

    def __enter__(self) -> "_TerminalRaw":
        if sys.platform != "win32":
            import termios
            import tty

            self._fd = sys.stdin.fileno()
            self._old = termios.tcgetattr(self._fd)
            tty.setcbreak(self._fd)
        return self

    def __exit__(self, *exc_info: object) -> None:
        if self._old is not None and self._fd is not None:
            import termios

            termios.tcsetattr(self._fd, termios.TCSADRAIN, self._old)


def _format_time(seconds: int) -> str:
    """Format seconds as ``MM:SS`` or ``HH:MM:SS`` past one hour."""
    seconds = max(0, seconds)
    if seconds >= 3600:
        hours, rem = divmod(seconds, 3600)
        minutes, secs = divmod(rem, 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    minutes, secs = divmod(seconds, 60)
    return f"{minutes:02d}:{secs:02d}"


def _build_panel(
    state: str,
    remaining: int,
    completed: int,
    work_min: int,
    break_min: int,
) -> Panel:
    """Compose the live countdown panel."""
    style = {
        STATE_WORK: "bold red",
        STATE_BREAK: "bold green",
        STATE_PAUSED: "bold yellow",
    }.get(state, "bold white")
    countdown = Text(_format_time(remaining), style=style)
    status = Text(f"[ {state} ]", style=style)
    info = Text(
        f"已完成番茄钟: {completed}    工作 {work_min} 分钟 / 休息 {break_min} 分钟",
        style="cyan",
    )
    hint = Text("[Space] 开始/暂停    [N] 跳过    [Q] 退出", style="dim")
    body = Group(
        Align.center(status),
        Align.center(countdown),
        Align.center(info),
        Align.center(hint),
    )
    return Panel(body, title="focus-tui 番茄钟", border_style="cyan")


def _complete_phase(
    state: str, work_min: int, break_min: int, completed: int
) -> tuple[str, int, int]:
    """Switch phase after a natural completion, recording the finished session.

    Returns ``(new_state, new_remaining, new_completed)``.
    """
    if state == STATE_WORK:
        storage.record_session(time.time(), work_min, storage.SESSION_TYPE_WORK)
        return STATE_BREAK, break_min * 60, completed + 1
    storage.record_session(time.time(), break_min, storage.SESSION_TYPE_BREAK)
    return STATE_WORK, work_min * 60, completed


def _skip_phase(state: str, work_min: int, break_min: int) -> tuple[str, int]:
    """Switch phase on a manual skip WITHOUT recording a session.

    Returns ``(new_state, new_remaining)``.
    """
    if state == STATE_WORK:
        return STATE_BREAK, break_min * 60
    return STATE_WORK, work_min * 60


def run(work_min: int = 25, break_min: int = 5) -> None:
    """Run the interactive pomodoro countdown until the user quits."""
    console = Console()
    completed = 0
    state = STATE_WORK
    remaining = work_min * 60
    paused = False
    last_tick = time.monotonic()

    try:
        with _TerminalRaw():
            with Live(
                _build_panel(state, remaining, completed, work_min, break_min),
                console=console,
                refresh_per_second=8,
                screen=True,
            ) as live:
                while True:
                    key = _key_pressed()
                    if key:
                        low = key.lower()
                        if low == " ":
                            paused = not paused
                            last_tick = time.monotonic()
                        elif low == "n":
                            # Skip without recording the in-progress phase.
                            state, remaining = _skip_phase(
                                state, work_min, break_min
                            )
                            last_tick = time.monotonic()
                        elif low == "q":
                            break

                    now = time.monotonic()
                    if not paused:
                        if now - last_tick >= 1.0:
                            elapsed = int(now - last_tick)
                            remaining -= elapsed
                            last_tick += elapsed
                        if remaining <= 0:
                            state, remaining, completed = _complete_phase(
                                state, work_min, break_min, completed
                            )
                            last_tick = time.monotonic()
                            console.beep()

                    display = STATE_PAUSED if paused else state
                    live.update(
                        _build_panel(
                            display, remaining, completed, work_min, break_min
                        )
                    )
                    time.sleep(_TICK)
    except KeyboardInterrupt:
        pass
    finally:
        console.print("[bold cyan]已退出 focus-tui，祝你专注愉快！[/bold cyan]")
