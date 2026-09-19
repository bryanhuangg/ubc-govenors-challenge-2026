"""Entry point so the screener runs as ``python -m eda ...``."""

import sys

from .screen import main

sys.exit(main())
