"""Draw Yash's domestic graphs (housing, growth, labour market, expectations, slack checks) on their own.

Uses the team's chart style and helpers from ../../slides/src (boc_deck) but none of the deck: it only imports the
modules in charts/ and saves each registered graph as PNG and PDF.

    python research/domestic_charts/render_charts.py                      # every graph -> reports/domestic_charts/
    python research/domestic_charts/render_charts.py speed_limit job_flows
    python research/domestic_charts/render_charts.py --mode slide         # slide-sized versions (no titles)

Needs pandas and matplotlib (both in slides/requirements.txt).
"""
import argparse
import inspect
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "slides" / "src"))

import boc_deck.graphs as bg  # noqa: E402
from boc_deck import registry, style  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="graphs to draw (default: all)")
    ap.add_argument("--mode", default="standalone", choices=["standalone", "slide"])
    ap.add_argument("--out", default=str(REPO / "reports" / "domestic_charts"))
    a = ap.parse_args(argv)
    style.load()
    registry.load_user_modules(HERE / "charts")
    unknown = set(a.names) - set(registry.CHARTS)
    if unknown:
        sys.exit(f"unknown graph(s): {', '.join(sorted(unknown))}; have: {', '.join(registry.CHARTS)}")
    made = []
    for name, fn in registry.CHARTS.items():
        if a.names and name not in a.names:
            continue
        fig = fn(mode=a.mode) if "mode" in inspect.signature(fn).parameters else fn()
        made += bg.save(fig, name, a.out)
        print(name)
    print(f"wrote {len(made)} files to {a.out}")


if __name__ == "__main__":
    main()
