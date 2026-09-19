"""Entry point so the screener runs as ``python -m eda ...``."""

import sys

from .engine.cli import main

sys.exit(main())
