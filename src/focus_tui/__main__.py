"""Enable running as ``python -m focus_tui``."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
