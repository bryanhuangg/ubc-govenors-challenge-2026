"""Registry: team members add charts, tables and facts by decorating a function in charts/*.py.

    from boc_deck import chart, table, facts
    import boc_deck.graphs as bg

    @chart("crude_prices")
    def crude_prices(mode="slide", figsize=None):
        return bg.line_chart(df, "date", ["brent"], mode=mode, figsize=figsize, title=..., ...)

    @table("top_industries")
    def top_industries():
        return [["Industry", "Ratio"], ["Agriculture", "2.62"]]

    @facts
    def numbers():
        return {"brent_peak": 138.2}       # use as {brent_peak:.0f} in content/deck.toml text
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

CHARTS: dict = {}
TABLES: dict = {}
FACTS: list = []


def chart(name: str):
    def deco(fn):
        CHARTS[name] = fn
        return fn
    return deco


def table(name: str):
    def deco(fn):
        TABLES[name] = fn
        return fn
    return deco


def facts(fn):
    FACTS.append(fn)
    return fn


def load_user_modules(charts_dir: Path):
    """Import every charts/*.py (files starting with _ are skipped)."""
    charts_dir = Path(charts_dir)
    for f in sorted(charts_dir.glob("*.py")):
        if f.name.startswith("_"):
            continue
        name = f"boc_charts_{f.stem}"
        if name in sys.modules:
            continue
        spec = importlib.util.spec_from_file_location(name, f)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)


def all_facts() -> dict:
    out = {}
    for fn in FACTS:
        out.update(fn())
    return out
