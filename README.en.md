# focus-tui

> A terminal Pomodoro timer and focus tracker that helps you stay focused and understand your progress with local stats.

[![CI](https://github.com/dcz6360/focus-tui/actions/workflows/ci.yml/badge.svg)](https://github.com/dcz6360/focus-tui/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.9+-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![Version](https://img.shields.io/badge/version-0.1.0-orange)

[中文文档](./README.md)

`focus-tui` is a command-line Pomodoro app. It opens a full-screen TUI with a clear countdown, supports start / pause / skip / quit, records completed sessions in a local SQLite database, and provides weekly stats such as focused hours, streak, best focus hour, and daily distribution.

## Features

- Full-screen interactive TUI powered by [rich](https://github.com/Textualize/rich).
- Pomodoro work / break loop with configurable durations.
- Non-blocking keyboard controls across Windows, macOS, and Linux.
- Local persistence in `~/.focus-tui/sessions.db`; no network service required.
- Weekly and all-time statistics rendered as rich tables.
- Safe terminal cleanup on `Ctrl+C` or `Q`.
- Minimal runtime dependency: only `rich`; SQLite comes from the Python standard library.

## Installation

### pipx recommended

```bash
pipx install focus-tui
```

### pip

```bash
pip install focus-tui
```

### From source for development

```bash
git clone https://github.com/dcz6360/focus-tui.git
cd focus-tui
pip install -e .
```

Python 3.9 or newer is required.

## Usage

Start the timer with the default 25-minute work period and 5-minute break:

```bash
focus-tui
```

Customize durations in minutes:

```bash
focus-tui --work 30 --break 5
```

View stats:

```bash
focus-tui stats
focus-tui stats --all
```

Reset local data with confirmation:

```bash
focus-tui reset
```

Show help and version:

```bash
focus-tui --help
focus-tui --version
```

## Keyboard shortcuts

| Key | Action |
| --- | --- |
| `Space` | Start or pause the countdown |
| `N` | Skip the current phase |
| `Q` | Quit |
| `Ctrl+C` | Quit safely and restore the terminal |

## Data storage

- Database: `~/.focus-tui/sessions.db`.
- The directory and table are created automatically on first use.
- Override the database path with `FOCUS_TUI_DB=/path/to/sessions.db`.

## Development

```bash
pip install -e .
pip install pytest
python -m pytest tests/ -q
```

Please read [CONTRIBUTING.md](./CONTRIBUTING.md) before opening issues or pull requests.

## Repository

- GitHub: https://github.com/dcz6360/focus-tui
- Issues: https://github.com/dcz6360/focus-tui/issues

## License

[MIT](./LICENSE) © 2026 focus-tui contributors
