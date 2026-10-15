"""Build the presentation PDF (and PNG previews) from content/deck.toml, the charts/ modules and style/*.toml."""
from __future__ import annotations

import inspect
import string
import tempfile
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

import matplotlib.pyplot as plt

from . import graphs as bg
from . import registry
from . import style as _style
from .layout_b import LayoutB
from .slides import Deck

SLIDE_TYPES = ("title", "agenda", "divider", "chart", "two_charts", "chart_full", "chart_sidebar", "numbers", "table", "text", "placeholder",
               "closing")
NEEDS_SECTION = ("divider", "chart", "two_charts", "chart_full", "chart_sidebar", "numbers", "table", "text", "placeholder")


class ContentError(ValueError):
    pass


class Context:
    """What the layout needs to know about the deck: info, sections, facts, charts, tables."""

    def __init__(self, content: dict, work_dir: Path):
        self.info = content["deck"]
        self.sections = content.get("section", [])
        self.facts = registry.all_facts()
        self.work = Path(work_dir)
        self._chart_cache = {}

    def fmt(self, s):
        if not isinstance(s, str) or "{" not in s:
            return s
        try:
            return string.Formatter().vformat(s, (), self.facts)
        except KeyError as e:
            raise ContentError(f"text uses {{{e.args[0]}}} but no @facts function defines it. "
                               f"Defined facts: {sorted(self.facts)}") from None

    def render_chart(self, name, size):
        key = (name, round(size[0], 3), round(size[1], 3))
        if key in self._chart_cache:
            return self._chart_cache[key]
        if name not in registry.CHARTS:
            raise ContentError(f"chart {name!r} is not defined. Defined charts: {sorted(registry.CHARTS)}")
        fn = registry.CHARTS[name]
        kwargs = {"mode": "slide", "figsize": tuple(size)}
        accepted = inspect.signature(fn).parameters
        fig = fn(**{k: v for k, v in kwargs.items() if k in accepted or any(
            p.kind == p.VAR_KEYWORD for p in accepted.values())})
        meta = dict(getattr(fig, "_boc_meta", {}))
        png = self.work / f"{name}_{size[0]:.2f}x{size[1]:.2f}.png"
        fig.savefig(png, dpi=_style.get().graphs.size.dpi, facecolor="white")
        plt.close(fig)
        self._chart_cache[key] = (png, meta)
        return png, meta

    def get_table(self, name):
        if name not in registry.TABLES:
            raise ContentError(f"table {name!r} is not defined. Defined tables: {sorted(registry.TABLES)}")
        return registry.TABLES[name]()


def load_content(path) -> dict:
    with open(path, "rb") as fh:
        return tomllib.load(fh)


def prepare_slides(content: dict) -> list:
    """Validate the slide list and add `frac` = how far through its section each slide is."""
    slides = [dict(s) for s in content.get("slide", [])]
    n_sections = len(content.get("section", []))
    if not slides:
        raise ContentError("content/deck.toml has no [[slide]] entries")
    for i, s in enumerate(slides, 1):
        t = s.get("type")
        if t not in SLIDE_TYPES:
            raise ContentError(f"slide {i}: type {t!r} is not one of {SLIDE_TYPES}")
        if t in NEEDS_SECTION:
            if not isinstance(s.get("section"), int) or not 1 <= s["section"] <= n_sections:
                raise ContentError(f"slide {i} ({t}): 'section' must be a number from 1 to {n_sections}")
    count = {}
    for s in slides:
        if s.get("section"):
            count[s["section"]] = count.get(s["section"], 0) + 1
    seen = {}
    for s in slides:
        sec = s.get("section")
        if sec:
            seen[sec] = seen.get(sec, 0) + 1
            s["frac"] = seen[sec] / count[sec]
    return slides


def build_deck(content_path, out_pdf, charts_dir=None, style_dir=None, plan_path=None) -> Path:
    from .style import ROOT
    if style_dir:
        _style.load(style_dir)
    problems = _style.get().validate()
    if problems:
        raise ContentError("style problems:\n  " + "\n  ".join(problems))
    registry.load_user_modules(charts_dir or ROOT / "charts")
    content = load_content(content_path)
    slides = prepare_slides(content)
    out_pdf = Path(out_pdf)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        ctx = Context(content, Path(tmp))
        deck = Deck(out_pdf, title=content["deck"]["title"])
        layout = LayoutB(deck, ctx)
        plan = []
        for i, s in enumerate(slides, 1):
            try:
                getattr(layout, s["type"])(s)
            except (ValueError, KeyError) as e:
                raise ContentError(f"slide {i} ({s['type']}): {e}") from e
            sec = s.get("section")
            drafted = any("[" in t for k in ("text", "bullets", "subtitle", "cards") for t in _strings(s.get(k)))
            status = "placeholder" if s["type"] == "placeholder" else "needs text" if drafted else "built"
            plan.append(dict(n=i, type=s["type"], section=content["section"][sec - 1]["name"] if sec else "",
                             title=layout.last_title, owner=s.get("owner", ""), status=status))
        deck.save()
    if plan_path:
        write_plan(plan, plan_path, content)
    return out_pdf


def _strings(x):
    """All strings inside a value (str, list or dict), for spotting [bracketed] draft text."""
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from _strings(v)


def write_plan(plan, path, content):
    """slide_plan.md: one row per slide with its section, working title, owner and whether it is built."""
    lines = [f"# Slide plan: {content['deck']['title']}", "",
             "Generated by `python build.py` from `content/deck.toml`. Edit the deck file, not this one.", "",
             "| # | Section | Slide | Working title | Owner | Status |", "|---|---|---|---|---|---|"]
    owners = {}
    for p in plan:
        lines.append(f"| {p['n']} | {p['section']} | {p['type']} | {p['title']} | {p['owner']} | {p['status']} |")
        for name in [o.strip() for chunk in p["owner"].split("/") for o in chunk.split("+") if o.strip()]:
            owners.setdefault(name, []).append(p["n"])
    counts = {k: sum(p["status"] == k for p in plan) for k in ("built", "needs text", "placeholder")}
    lines += ["", f"{len(plan)} slides: {counts['built']} built, {counts['needs text']} need text (bracketed [text] left), "
              f"{counts['placeholder']} placeholders.", "", "## Slides by owner", ""]
    for name in sorted(owners):
        lines.append(f"- **{name}**: {', '.join(str(n) for n in owners[name])}")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def render_charts(outdir, mode="standalone", names=None):
    """Render every registered chart to PNG + PDF (standalone by default)."""
    from .style import ROOT
    registry.load_user_modules(ROOT / "charts")
    outdir = Path(outdir)
    made = []
    for name, fn in registry.CHARTS.items():
        if names and name not in names:
            continue
        fig = fn(mode=mode) if "mode" in inspect.signature(fn).parameters else fn()
        made += bg.save(fig, name, outdir)
    return made


def render_previews(pdf, outdir, scale=1.0, sheet_cols=3):
    """PNG of every page and one contact sheet, for quick viewing on GitHub."""
    import pypdfium2 as pdfium
    from PIL import Image
    pdf_doc = pdfium.PdfDocument(str(pdf))
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob("slide_*.png"):
        old.unlink()
    ims, paths = [], []
    for i in range(len(pdf_doc)):
        im = pdf_doc[i].render(scale=scale).to_pil().convert("RGB")
        p = outdir / f"slide_{i + 1:02d}.png"
        im.save(p, optimize=True)
        ims.append(im)
        paths.append(p)
    w, h = ims[0].size
    tw = 640
    th = int(h * tw / w)
    pad = 12
    rows = -(-len(ims) // sheet_cols)
    sheet = Image.new("RGB", (sheet_cols * tw + (sheet_cols + 1) * pad, rows * th + (rows + 1) * pad), "#E6EBEE")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((tw, th)), (pad + (i % sheet_cols) * (tw + pad), pad + (i // sheet_cols) * (th + pad)))
    sheet_path = outdir.parent / "preview_contact_sheet.png"
    sheet.save(sheet_path, optimize=True)
    return paths, sheet_path
