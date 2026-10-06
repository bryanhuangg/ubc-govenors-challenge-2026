"""Load the four style files (style/*.toml) and expose them as attribute-style dictionaries.

    from boc_deck import style
    S = style.get()
    S.palette.ink            "#143340"
    S.fonts.slides.title     28
    S.graphs.lines.width     2.5
    S.layout.chart.chart     [0.6, 2.28, 12.13, 3.4]

Set BOC_STYLE_DIR (or call style.load(path)) to build with a different style folder.
"""
from __future__ import annotations

import os
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:          # Python 3.10
    import tomli as tomllib

from .colors import contrast, is_hex

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DIR = ROOT / "style"
FILES = ("palette", "fonts", "graphs", "layout")


class Box(dict):
    """dict with attribute access, recursively."""

    def __getattr__(self, k):
        try:
            v = self[k]
        except KeyError:
            raise AttributeError(k) from None
        return Box(v) if isinstance(v, dict) and not isinstance(v, Box) else v


class Style:
    def __init__(self, directory):
        self.dir = Path(directory)
        for name in FILES:
            with open(self.dir / f"{name}.toml", "rb") as fh:
                setattr(self, name, Box(tomllib.load(fh)))

    def validate(self) -> list:
        """Return a list of problems (empty when the style files are consistent)."""
        problems = []
        p = self.palette
        for key in ("ink", "primary", "accent", "panel", "band"):
            if not is_hex(p.get(key)):
                problems.append(f"palette.toml: {key} is not a #RRGGBB colour")
        for key in ("series", "events", "raw"):
            for c in p.get(key, []):
                if not is_hex(c):
                    problems.append(f"palette.toml: {key} has an invalid colour {c!r}")
        for k, c in p.get("neutrals", {}).items():
            if not is_hex(c):
                problems.append(f"palette.toml: neutrals.{k} is not a #RRGGBB colour")
        if not problems and contrast(p.ink, "#FFFFFF") < 4.5:
            problems.append(f"palette.toml: ink {p.ink} is too light for text on white "
                            f"(contrast {contrast(p.ink, '#FFFFFF'):.1f}, needs 4.5)")
        W, H = self.layout.slide.width, self.layout.slide.height
        for section, zones in self.layout.items():
            if not isinstance(zones, dict):
                continue
            for name, z in zones.items():
                if isinstance(z, list) and len(z) == 4:
                    x, y, w, h = z
                    if x < -1e-9 or y < -1e-9 or x + w > W + 1e-9 or y + h > H + 1e-9:
                        problems.append(f"layout.toml: [{section}] {name} {z} runs off the {W} x {H} in slide")
        for k, v in self.fonts.slides.items():
            if k != "title_leading" and isinstance(v, (int, float)) and v < self.fonts.slides.minimum and k != "minimum":
                problems.append(f"fonts.toml: slides.{k} = {v} pt is below the minimum {self.fonts.slides.minimum} pt")
        return problems


_STYLE: Style | None = None


def load(directory=None) -> Style:
    global _STYLE
    _STYLE = Style(directory or os.environ.get("BOC_STYLE_DIR") or DEFAULT_DIR)
    return _STYLE


def get() -> Style:
    return _STYLE if _STYLE is not None else load()


def library() -> dict:
    with open(get().dir / "palette_library.toml", "rb") as fh:
        return tomllib.load(fh)


def use_palette(key: str) -> Box:
    """Switch to a palette from palette_library.toml for this run (does not edit any file)."""
    s = get()
    lib = library()
    if key not in lib:
        raise KeyError(f"unknown palette {key!r}; choose from {sorted(lib)}")
    neutrals = s.palette.get("neutrals", {})
    s.palette = Box(dict(lib[key], neutrals=neutrals))
    return s.palette


def font_files() -> dict:
    """Paths to the regular / bold / italic / bold-italic files of the font family (for the PDF writer)."""
    import matplotlib
    from matplotlib import font_manager as fm
    f = get().fonts.family
    out = {}
    fallback = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    names = {"regular": ("normal", "normal", "DejaVuSans.ttf"), "bold": ("bold", "normal", "DejaVuSans-Bold.ttf"),
             "italic": ("normal", "italic", "DejaVuSans-Oblique.ttf"),
             "bold_italic": ("bold", "italic", "DejaVuSans-BoldOblique.ttf")}
    for k, (weight, sty, dv) in names.items():
        path = f.get(k) or ""
        if not path:
            try:
                path = fm.findfont(fm.FontProperties(family=f.name, weight=weight, style=sty),
                                   fallback_to_default=False)
            except Exception:
                path = ""
        if not path or not str(path).lower().endswith(".ttf") or not Path(path).exists():
            path = str(fallback / dv)
        out[k] = str(path)
    return out
