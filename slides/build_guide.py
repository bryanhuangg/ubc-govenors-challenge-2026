#!/usr/bin/env python
"""Build the style guide (PDF for people), or preview the graphs on their own.

    python build_guide.py                        # output/BoC_Style_Guide.pdf
    python build_guide.py --charts               # every graph alone (PNG + PDF) -> output/charts/
    python build_guide.py --charts crude_prices  # only these

Options: --palette KEY, --style-dir D, --out D, --mode standalone|slide (with --charts)
The presentation itself is built by build.py.
"""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from boc_deck import deck, guide, registry, style  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--charts", nargs="*", default=None, metavar="NAME",
                    help="render graphs on their own instead of the guide (all, or the names given)")
    ap.add_argument("--palette")
    ap.add_argument("--style-dir")
    ap.add_argument("--out", default=str(ROOT / "output"))
    ap.add_argument("--mode", default="standalone", choices=["standalone", "slide"])
    a = ap.parse_args(argv)
    out = Path(a.out)
    style.load(a.style_dir)
    if a.palette:
        style.use_palette(a.palette)
    t0 = time.time()
    try:
        problems = style.get().validate()
        if problems:
            print("Style problems:\n  " + "\n  ".join(problems))
            return 1
        if a.charts is not None:
            made = deck.render_charts(out / "charts", a.mode, a.charts or None)
            print(f"wrote {len(made)} files to {out / 'charts'}")
        else:
            print(f"wrote {guide.build_guide(out / 'BoC_Style_Guide.pdf')}")
    except (deck.ContentError, KeyError, FileNotFoundError) as e:
        print(f"\nBuild failed: {e}")
        return 1
    print(f"done in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
