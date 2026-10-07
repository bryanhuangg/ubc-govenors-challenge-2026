#!/usr/bin/env python
"""Build the whole presentation, and nothing else.

    python build.py

Reads   content/deck.toml  (the outline: 25 slides, 6 sections)  + charts/*.py  + style/*.toml
Writes  output/BoC_Presentation.pdf          the deck, every slide
        output/preview/slide_NN.png          one image per slide
        output/preview_contact_sheet.png     all slides on one page
        output/slide_plan.md                 slide, section, working title, owner, status

Options (all optional):
    --palette KEY    try a palette from style/palette_library.toml without editing any file
    --style-dir D    build with another style folder
    --content F      another deck file (default: content/deck.toml)
    --out D          output folder (default: output/)

The style guide is built by build_guide.py.
"""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from boc_deck import deck, registry, style  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--palette")
    ap.add_argument("--style-dir")
    ap.add_argument("--content", default=str(ROOT / "content" / "deck.toml"))
    ap.add_argument("--out", default=str(ROOT / "output"))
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
        print(f"style ok ({style.get().palette.name}); {len(slides)} slides in {len(content['section'])} sections")
        pdf = deck.build_deck(a.content, out / "BoC_Presentation.pdf", plan_path=out / "slide_plan.md")
        pages, _ = deck.render_previews(pdf, out / "preview")
        n_ph = sum(s["type"] == "placeholder" for s in slides)
        print(f"wrote {out / 'BoC_Presentation.pdf'}: {len(pages)} slides ({n_ph} placeholders), previews, slide_plan.md")
    except (deck.ContentError, KeyError, FileNotFoundError) as e:
        print(f"\nBuild failed: {e}")
        return 1
    print(f"done in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
