"""boc_deck: one editable style (style/*.toml) drives the graphs, the slides and the style guide."""
from . import style  # noqa: F401
from .registry import chart, table, facts  # noqa: F401

__version__ = "1.0"
