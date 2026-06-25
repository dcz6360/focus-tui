# Contributing to focus-tui

Thanks for your interest in improving `focus-tui`. Contributions are welcome, including bug reports, documentation updates, tests, and code changes.

## Development setup

1. Fork and clone the repository:

   ```bash
   git clone https://github.com/dcz6360/focus-tui.git
   cd focus-tui
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   On macOS or Linux:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. Install the package and test dependency:

   ```bash
   python -m pip install --upgrade pip
   python -m pip install -e .
   python -m pip install pytest
   ```

## Running tests

Run the test suite before submitting changes:

```bash
python -m pytest tests/ -q
```

The tests use `FOCUS_TUI_DB` to redirect SQLite writes to temporary files, so they should not touch your personal focus history.

## Pull request checklist

- Keep changes focused and easy to review.
- Add or update tests when behavior changes.
- Update `README.md` and `README.en.md` when user-facing behavior changes.
- Run `python -m pytest tests/ -q` locally.
- Describe the motivation, implementation notes, and validation results in the pull request.

## Issue reports

When reporting a bug, include:

- Operating system and Python version.
- Installation method.
- Command you ran.
- Expected behavior and actual behavior.
- Any traceback or terminal output.

## Code style

- Prefer clear, small functions.
- Keep the CLI behavior predictable and cross-platform.
- Avoid adding new runtime dependencies unless they are necessary.
- Preserve local-first behavior; focus data should remain on the user's machine.
