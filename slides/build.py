#!/usr/bin/env python
"""Build the presentation, the style guide and the chart gallery.

    python build.py                 # check + presentation + style guide   (same as: python build.py all)
    python build.py deck            # output/BoC_Presentation.pdf  + output/preview/*.png
    python build.py guide           # output/BoC_Style_Guide.pdf
    python build.py charts          # every chart on its own (PNG + PDF) -> output/charts/
    python build.py charts crude_prices fuel_prices      # only these
    python build.py check           # validate style/*.toml and content/deck.toml, no output

Options:  --palette KEY   try a palette from style/palette_library.toml without editing any file
          --style-dir D   build with another style folder
          --content F     another deck file (default: content/deck.toml)
          --out D         output folder (default: output/)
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
    ap.add_argument("command", nargs="?", default="all", choices=["all", "deck", "guide", "charts", "check"])
    ap.add_argument("names", nargs="*", help="chart names (for 'charts')")
    ap.add_argument("--palette")
    ap.add_argument("--style-dir")
    ap.add_argument("--content", default=str(ROOT / "content" / "deck.toml"), help="deck content file")
    ap.add_argument("--out", default=str(ROOT / "output"))
    ap.add_argument("--mode", default="standalone", choices=["standalone", "slide"], help="for 'charts'")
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
        registry.load_user_modules(ROOT / "charts")
        content = deck.load_content(a.content)
        slides = deck.prepare_slides(content)
        print(f"style ok ({style.get().palette.name}); {len(slides)} slides, {len(registry.CHARTS)} charts")
        if a.command == "check":
            return 0
        if a.command in ("all", "deck"):
            pdf = deck.build_deck(a.content, out / "BoC_Presentation.pdf")
            pages, sheet = deck.render_previews(pdf, out / "preview")
            print(f"wrote {pdf.relative_to(ROOT) if pdf.is_relative_to(ROOT) else pdf} ({len(pages)} slides) and previews")
        if a.command in ("all", "guide"):
            g = guide.build_guide(out / "BoC_Style_Guide.pdf")
            print(f"wrote {g.relative_to(ROOT) if g.is_relative_to(ROOT) else g}")
        if a.command == "charts":
            made = deck.render_charts(out / "charts", a.mode, a.names or None)
            print(f"wrote {len(made)} files to {out / 'charts'}")
    except (deck.ContentError, KeyError, FileNotFoundError) as e:
        print(f"\nBuild failed: {e}")
        return 1
    print(f"done in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
