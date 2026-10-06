"""Build the human-readable style guide PDF from the live style files, so it always matches the code.

Every colour, size and position printed in the guide is read from style/*.toml and content/deck.toml.
The pages are the same size as a slide (13.333 x 7.5 in), so type samples are shown at their true size.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import matplotlib
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from . import deck as _deck
from . import graphs as bg
from . import registry
from . import style as _style
from .colors import contrast, shade, tint
from .layout_b import LayoutB
from .slides import Deck

WHITE = "#FFFFFF"


def _mono():
    p = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSansMono.ttf"
    try:
        pdfmetrics.registerFont(TTFont("BOC-MONO", str(p)))
        return True
    except Exception:
        return False


def _code(lines):
    """Markup for a monospaced block."""
    esc = [l.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(" ", "&nbsp;") for l in lines]
    return "<font name='BOC-MONO'>" + "<br/>".join(esc) + "</font>"


class Guide:
    def __init__(self, path):
        self.S = _style.get()
        self.d = Deck(path, "Presentation style guide")
        self.pal = self.S.palette
        self.fs = self.S.fonts.slides
        self.muted = self.pal.neutrals.muted
        self.grid = self.pal.neutrals.grid
        self.mono = _mono()
        self.n = 0

    # ------------------------------------------------------------------------------------------ page chrome
    def page(self, title, sub=None):
        d, pal = self.d, self.pal
        d.new_page()
        self.n += 1
        d.rect(0, 0, 0.16, d.H, fill=pal.primary)
        d.text(title, 0.6, 0.4, 12.1, size=26, color=pal.ink, bold=True, max_lines=1)
        if sub:
            d.text(sub, 0.6, 0.95, 12.1, size=12.5, color=self.muted, italic=True, max_lines=2)
        d.text(f"{self.S.fonts.family.name}  |  Presentation style guide", 0.6, 7.08, 8, size=9, color=self.muted)
        d.text(str(self.n), 11.9, 7.08, 0.83, size=9, color=self.muted, align="right")

    def label(self, s, x, y, w=6):
        self.d.text(s.upper(), x, y, w, size=10, color=self.pal.primary, bold=True)

    def arrow(self, x0, y0, x1, y1, color):
        d = self.d
        d.line(x0, y0, x1, y1, color, 1.6)
        d.polyline([(x1 - 0.12, y1 - 0.07), (x1, y1), (x1 - 0.12, y1 + 0.07)], color, 1.6)

    # ------------------------------------------------------------------------------------------ pages
    def cover(self, info):
        d, pal = self.d, self.pal
        d.new_page(pal.ink)
        self.n += 1
        on_dark = pal.accent if contrast(pal.accent, pal.ink) >= 3 else tint(pal.accent, 0.5)
        d.rect(0, 0, 0.16, d.H, fill=on_dark)
        d.text("BANK OF CANADA GOVERNOR'S CHALLENGE", 0.9, 1.7, 11, size=13, color=on_dark, bold=True)
        d.text("Presentation style guide", 0.9, 2.2, 11, size=48, color=WHITE, bold=True, leading=56)
        d.text("Slides, graphs, fonts and colours. One style for everyone on the team.", 0.9, 3.5, 10.5, size=20,
               color=tint(pal.ink, 0.75), leading=26)
        d.line(0.9, 4.7, 3.4, 4.7, on_dark, 2.5)
        d.text(f"{info['institute']}  |  Layout B (headline + progress bar)  |  {pal.name} palette", 0.9, 4.95, 11,
               size=13, color=tint(pal.ink, 0.7))
        d.text("This guide is generated from the style files (style/*.toml), so it always shows what the code produces. "
               "Change a style file, rebuild, and this guide updates too.", 0.9, 6.2, 10.5, size=11.5,
               color=tint(pal.ink, 0.6), leading=16)

    def system(self):
        self.page("How it fits together",
                  "Four small style files control everything. Charts, slides and this guide all read them.")
        d, pal = self.d, self.pal
        # columns
        cols = [(0.6, "1  STYLE (edit to restyle)", [
            ("palette.toml", "colours: ink, primary, accent, series"),
            ("fonts.toml", "font family and every text size"),
            ("graphs.toml", "line widths, grid, axes, bars, legend"),
            ("layout.toml", "position of every block; progress bar")]),
                (4.9, "2  CONTENT (edit to change the story)", [
                    ("content/deck.toml", "slide order, headlines, text, sections"),
                    ("charts/*.py", "one file per topic: the graphs"),
                    ("charts/facts.py", "numbers quoted in the text"),
                    ("data/", "CSV files behind the graphs")]),
                (9.2, "3  OUTPUT (generated)", [
                    ("BoC_Presentation.pdf", "the whole deck, 16:9"),
                    ("slide_plan.md", "who owns which slide"),
                    ("preview/*.png", "one image per slide"),
                    ("BoC_Style_Guide.pdf", "this guide")])]
        for x, head, rows in cols:
            self.label(head, x, 1.6, 4)
            for i, (a, b) in enumerate(rows):
                y = 2.0 + i * 0.95
                d.rect(x, y, 3.55, 0.8, fill=pal.panel)
                d.rect(x, y, 0.07, 0.8, fill=pal.accent if x < 9 else pal.primary)
                d.text(a, x + 0.22, y + 0.1, 3.2, size=12.5, color=pal.ink, bold=True)
                d.text(b, x + 0.22, y + 0.42, 3.25, size=10, color=self.muted)
        self.arrow(4.2, 3.4, 4.8, 3.4, pal.primary)
        self.arrow(8.5, 3.4, 9.1, 3.4, pal.primary)
        d.text("python build.py", 4.3, 3.0, 1.2, size=8, color=self.muted)
        d.text("<b>Three rules.</b>  (1) Colours, sizes and positions live in the style files only; never type them into a "
               "chart or a slide.  (2) Every chart is a function that passes <i>mode</i> and <i>figsize</i> through, so it "
               "works on a slide and on its own.  (3) After any edit run <i>python build.py</i> (or push to GitHub, which "
               "rebuilds automatically) and check the preview.", 0.6, 6.0, 12.1, size=12, color=pal.ink, markup=True,
               leading=17)

    def palette(self):
        p, d = self.pal, self.d
        self.page(f"Colour palette: {p.name}",
                  f"From {p.source}. {p.note}")
        self.label("Palette as published", 0.6, 1.5)
        for i, c in enumerate(p.raw):
            x = 0.6 + i * 1.5
            d.rect(x, 1.8, 1.4, 1.05, fill=c, stroke="#D5DBDF", lw=0.6)
            d.text(c, x, 2.9, 1.4, size=11, color=p.ink, bold=True)
        self.label("Roles", 0.6, 3.45)
        roles = [("Ink", p.ink, "Headlines, body text, dark slides"), ("Primary", p.primary, "Main series, edge bar, progress bar"),
                 ("Accent", p.accent, "Highlights, markers, rules (fill only)"), ("Panel", p.panel, "Cards and callouts"),
                 ("Band", p.band, "Shaded periods, bar track")]
        for i, (n, c, use) in enumerate(roles):
            x = 0.6 + i * 1.5
            d.rect(x, 3.75, 1.4, 0.6, fill=c, stroke="#D5DBDF", lw=0.6)
            d.text(f"<b>{n}</b>  {c}", x, 4.4, 1.45, size=9, color=p.ink, markup=True)
            d.text(use, x, 4.78, 1.4, size=8.5, color=self.muted, leading=10.5)
        self.label("Chart series, in order", 0.6, 5.55)
        for i, c in enumerate(p.series):
            d.rect(0.6 + i * 0.95, 5.85, 0.85, 0.45, fill=c)
            d.text(f"{i + 1}", 0.6 + i * 0.95, 6.33, 0.85, size=9, color=self.muted, align="center")
        self.label("Event lines", 5.7, 5.55)
        for i, c in enumerate(p.events):
            d.rect(5.7 + i * 0.95, 5.85, 0.85, 0.45, fill=c)
        self.label("Neutrals", 8.7, 5.55)
        for i, (k, c) in enumerate(p.neutrals.items()):
            if k == "white":
                continue
            d.rect(8.7 + i * 0.62, 5.85, 0.55, 0.45, fill=c, stroke="#D5DBDF", lw=0.5)
            d.text(k.replace("_", " "), 8.7 + i * 0.62 - 0.05, 6.33, 0.68, size=7.5, color=self.muted, align="center")
        # contrast checks (right column)
        self.label("Legibility checks", 8.5, 1.5)
        checks = [("Ink on white", p.ink, WHITE), ("White on primary", WHITE, p.primary), ("Ink on panel", p.ink, p.panel),
                  ("Muted grey on white", p.neutrals.muted, WHITE), ("Accent on white", p.accent, WHITE),
                  ("White on ink", WHITE, p.ink)]
        for i, (n, a, b) in enumerate(checks):
            y = 1.85 + i * 0.28
            ratio = contrast(a, b)
            d.text(n, 8.5, y, 2.4, size=10, color=p.ink)
            d.text(f"{ratio:.1f} : 1", 10.9, y, 0.8, size=10, color=p.ink, bold=True)
            d.text("text ok" if ratio >= 4.5 else "large text / fills only", 11.7, y, 1.5, size=8.5,
                   color=self.muted if ratio >= 4.5 else p.accent)
        d.text("Text needs 4.5 : 1, large text and graphics 3 : 1. The accent is for fills, never for text on white.",
               8.5, 3.6, 4.2, size=9.5, color=self.muted, italic=True, leading=12)
        d.text("<b>Using colour.</b> One accent per slide. Series colours in order, never decoration. Pale colours (panel, "
               "band) are backgrounds only. To change the palette edit <i>style/palette.toml</i>; "
               "<i>palette_library.toml</i> holds every palette the team tried.", 8.5, 4.2, 4.2, size=10, color=p.ink,
               markup=True, leading=14)

    def fonts(self):
        d, f, p = self.d, self.fs, self.pal
        fam = self.S.fonts.family
        self.page(f"Fonts: {fam.name}",
                  f"One family for slides and graphs. In PowerPoint use {fam.name} if installed, otherwise "
                  f"{fam.powerpoint_fallback} (near-identical proportions). Samples below are at true size.")
        self.label("On slides (pt)", 0.6, 1.5)
        samples = [("title", "Headline states the finding", True, False, p.ink), ("subtitle", "Chart descriptor in italic", False, True, self.muted),
                   ("text", "Text box under a chart, plain paragraph", False, False, p.ink),
                   ("bullets", "Bullet list item", False, False, p.ink), ("table", "Table body text", False, False, p.ink),
                   ("source", "Source: provider, table ID.", False, True, self.muted),
                   ("notes", "Notes: caveats and what markers mean.", False, False, self.muted),
                   ("progress", "1  Global oil shocks (progress bar)", True, False, p.ink),
                   ("page", "12 (page number)", False, False, self.muted)]
        y = 1.85
        for key, sample, bold, italic, col in samples:
            size = f[key]
            used = d.text(sample, 0.6, y, 6.9, size=size, color=col, bold=bold, italic=italic)
            d.text(f"{key}  {size} pt", 7.3, y + max(used - 0.2, 0), 1.5, size=8.5, color=self.muted)
            y += max(used, 0.2) + 0.13
        d.text(f"Big numbers {f.big_number} pt bold, deck title {f.deck_title} pt, section titles {f.section_title} pt. "
               f"Nothing on a slide is smaller than {f.minimum} pt.", 0.6, y + 0.1, 8.0, size=10, color=self.muted,
               leading=13)
        g = self.S.fonts.graphs
        self.label("Inside graphs (pt)", 8.9, 1.5)
        rows = [["Element", "Size", "Style"], ["Title", g.title, "bold"], ["Subtitle", g.subtitle, "italic"],
                ["Axis titles, ticks, legend", f"{g.label} / {g.tick} / {g.legend}", ""], ["Source", g.source, "italic"],
                ["Notes", g.notes, ""], ["Event labels", g.event, "bold"], ["Value labels", g.value, ""]]
        d.table(8.9, 1.8, [2.1, 1.1, 0.7], [[str(c) for c in r] for r in rows], header_color=p.ink, size=10, row_h=0.36,
                rule=self.grid, header_rule=p.ink)
        d.text(f"Slide-mode graphs are drawn {g.slide_scale:g}x larger ({g.tick * g.slide_scale:g} pt ticks) because "
               "the graph is placed at its own size and read from a distance.", 8.9, 4.9, 3.9, size=10, color=p.ink,
               leading=14)
        d.text("<b>To change</b> a size, edit <i>style/fonts.toml</i>. To change the font, set <i>[family] name</i> there "
               "(the font must be installed; its file is found automatically).", 8.9, 5.7, 3.9, size=10, color=p.ink,
               markup=True, leading=14)

    # ---- layout pages
    def _wireframe(self, zones, x0, y0, scale, tint_cols):
        d = self.d
        d.rect(x0, y0, self.d.W * scale, self.d.H * scale, fill=WHITE, stroke="#9AA5AB", lw=1.2)
        for i, (name, z) in enumerate(zones.items()):
            x, y, w, h = z
            d.rect(x0 + x * scale, y0 + y * scale, w * scale, h * scale, fill=tint_cols[i % len(tint_cols)],
                   stroke=self.pal.primary, lw=0.8)
            if w * scale > 0.45 and h * scale > 0.16:
                d.text(str(i + 1), x0 + x * scale + 0.04, y0 + y * scale + 0.0, 0.4, size=8, color=self.pal.ink,
                       bold=True)

    def _zone_notes(self, group, name, z):
        f, L = self.fs, self.S.layout
        w, h = z[2], z[3]
        notes = {
            ("common", "edge_bar"): "Edge bar, full height, primary colour.",
            ("progress", "zone"): f"Progress bar: {f.progress} pt section names over a thin track (see next page).",
            ("common", "title"): f"Headline: bold {f.title} pt, ink, at most 2 lines. States the finding, not the topic.",
            ("common", "subtitle"): f"Chart descriptor: italic {f.subtitle} pt, grey. Taken from the chart.",
            ("common", "source"): f"Source line (italic {f.source} pt) and notes ({f.notes} pt), grey.",
            ("common", "page"): f"Page number, {f.page} pt, right-aligned.",
            ("chart", "chart"): f"Chart image {w:g} x {h:g} in. The graph is drawn at exactly this size.",
            ("chart", "text"): f"Text box: plain text, {f.text} pt, ink. No fill, no border. 2 to 3 lines.",
            ("chart_full", "chart"): f"Chart image {w:g} x {h:g} in. No text box.",
            ("two_charts", "caption_l"): f"Heading (bold {f.subtitle - 1:g} pt) and descriptor (italic {f.subtitle - 2:g} pt).",
            ("two_charts", "caption_r"): "Same, right chart.",
            ("two_charts", "chart_l"): f"Left chart image {w:g} x {h:g} in.",
            ("two_charts", "chart_r"): f"Right chart image {w:g} x {h:g} in.",
            ("numbers", "cards"): f"Key-number cards: {f.big_number} pt value, {f.card_label} pt label, {f.card_detail} pt detail.",
            ("table", "table"): f"Table: header in ink, rows {L.table.row_height:g} in, {f.table} pt.",
            ("text", "body"): f"Bullets, {f.bullets} pt, no more than 4.",
            ("agenda", "cards"): "One card per section, two columns.",
        }
        return notes.get((group, name), name)

    def layout_main(self):
        L = self.S.layout
        self.page("Layout B: the chart slide",
                  "Headline, progress bar, one wide chart, a plain text box. Positions in inches from the top-left of a "
                  "16:9 slide (13.333 x 7.5 in): use them as text box and picture positions in PowerPoint.")
        zones = {}
        notes = {}
        for group, name in (("common", "edge_bar"), ("progress", "zone"), ("common", "title"), ("common", "subtitle"),
                            ("chart", "chart"), ("chart", "text"), ("common", "source"), ("common", "page")):
            z = L[group][name]
            zones[f"{group}.{name}"] = z
            notes[f"{group}.{name}"] = self._zone_notes(group, name, z)
        sc = 0.64
        self._wireframe(zones, 0.6, 1.5, sc, [tint(self.pal.primary, 0.82), tint(self.pal.accent, 0.75),
                                              tint(self.pal.ink, 0.85), self.pal.panel])
        x0 = 0.6 + self.d.W * sc + 0.4
        self.label("Zones  [x, y, width, height]", x0, 1.5, 4)
        y = 1.82
        for i, (k, z) in enumerate(zones.items(), 1):
            self.d.text(f"<b>{i}  {k.split('.')[1]}</b>   <font size='8.5' color='{self.muted}'>"
                        f"{z[0]:g}, {z[1]:g}, {z[2]:g}, {z[3]:g}</font>", x0, y, 12.73 - x0, size=10, color=self.pal.ink,
                        markup=True)
            u = self.d.text(notes[k], x0 + 0.22, y + 0.19, 12.73 - x0 - 0.22, size=8.8, color=self.muted, leading=11)
            y += 0.19 + u + 0.1
        self.d.text("Zones live in <i>style/layout.toml</i>. Move or resize one there and every slide, and the graph inside "
                    "it, follows on the next build.", 0.6, 1.5 + self.d.H * sc + 0.15, 8, size=10, color=self.pal.ink,
                    markup=True, leading=13)

    def progress(self, ctx):
        d, p = self.d, self.pal
        cfg = self.S.layout.progress
        self.page("The progress bar",
                  "A progression of sections, small and quiet, on every content slide. It replaces a section tag.")
        lay = LayoutB(d, ctx)
        examples = [("Section 1, part way through", 1, 0.4, False), ("Section 3, nearly done", 3, 0.75, False)]
        y = 1.55
        for title, sec, frac, dark in examples:
            d.text(title, 0.6, y, 6, size=10, color=self.muted, italic=True)
            lay.progress(sec, frac, dark, zone=[0.6, y + 0.3, 12.13, 0.36])
            y += 0.9
        d.rect(0.6, y, 12.13, 0.85, fill=p.ink)
        lay.progress(2, 0.5, True, zone=[0.6, y + 0.3, 12.13, 0.36])
        d.text("On dark slides (dividers)", 0.6, y + 0.04, 6, size=9, color=tint(p.ink, 0.7), italic=True)
        y += 1.1
        self.label("Anatomy", 0.6, y)
        items = [("Section names", f"{self.fs.progress} pt, with number. Current section bold ink, finished ones grey, "
                                     "upcoming ones light grey."),
                 ("Track", f"{cfg.track_height:g} in thick, one segment per section, {cfg.gap:g} in apart."),
                 ("Fill", "Finished sections are filled in the primary colour; the current section is filled by how far "
                          "through it you are."),
                 ("Marker", "Small accent tick at the current position.")]
        for i, (a, b) in enumerate(items):
            x = 0.6 + (i % 2) * 6.2
            yy = y + 0.3 + (i // 2) * 0.7
            d.text(f"<b>{a}.</b> {b}", x, yy, 5.9, size=10.5, color=p.ink, markup=True, leading=14)
        d.text("<b>Rules.</b> 3 to 6 sections; names under about 26 characters (the build stops with a message if a name is "
               "too long). Sections are defined in <i>content/deck.toml</i>; look in <i>[progress]</i> of "
               "<i>style/layout.toml</i> for sizes and switches. Title and closing slides show no bar.", 0.6, y + 1.75,
               12.1, size=10.5, color=p.ink, markup=True, leading=14.5)

    def slide_types(self, thumbs):
        d, p = self.d, self.pal
        self.page("Slide types", f"{len(thumbs)} slide types cover the deck. Pick by what the slide has to do. One of each is in content/examples.toml.")
        info = {"title": "Title: dark, once", "agenda": "Agenda: one card per section", "divider": "Divider: opens a section",
                "chart": "Chart: headline, wide chart, text box", "chart_full": "Full chart: no text box",
                "two_charts": "Two charts: a comparison", "numbers": "Numbers: 2 to 4 key figures",
                "table": "Table: exact values", "text": "Text: bullets, no chart", "closing": "Closing: dark, once",
                "placeholder": "Placeholder: a graph still to come"}
        w = 2.2
        h = w * d.H / d.W
        for i, (t, png) in enumerate(thumbs.items()):
            x = 0.6 + (i % 5) * (w + 0.18)
            y = 1.45 + (i // 5) * (h + 0.64)
            d.image(png, x, y, w, h)
            d.rect(x, y, w, h, stroke="#C9D1D6", lw=0.7)
            d.text(info[t], x, y + h + 0.05, w, size=8.8, color=p.ink, bold=True, leading=10.5)
            d.text(t, x, y + h + 0.43, w, size=7.5, color=self.muted, italic=True)

    def slide_rules(self):
        d, p, f = self.d, self.pal, self.fs
        self.page("Writing and formatting slides", "What goes where, and how much of it.")
        rules = [
            ("Headline", f"State the finding in one line (two at most), sentence case, bold {f.title} pt. 'Crude oil "
                         "prices spiked after the war began', not 'Oil prices'."),
            ("Chart descriptor", f"Italic {f.subtitle} pt under the headline: what is plotted, the period and the units. "
                                 "It comes from the chart, so edit it in the chart file."),
            ("Text box", f"A plain paragraph or up to four bullets, {f.text} pt, under the chart. Two to three lines. "
                         "Say what the chart cannot: the number, the date, the so-what. No fill, no border."),
            ("Source line", f"Italic {f.source} pt, starts 'Source:', names the provider and table ID. Notes ({f.notes} pt) "
                            "carry caveats, the sample and what markers mean."),
            ("Numbers", "Quote numbers from charts/facts.py (e.g. {brent_peak:.0f}) so text and chart cannot disagree."),
            ("Tables", "Seven rows or fewer. Right-align numbers. Source below the table."),
            ("Sections", "Each slide belongs to one section; the progress bar shows where you are. A divider opens each section."),
            ("Space", "Margins 0.6 in. One idea per slide. White space separates blocks: no extra boxes around charts."),
        ]
        for i, (a, b) in enumerate(rules):
            x = 0.6 + (i % 2) * 6.2
            y = 1.55 + (i // 2) * 1.35
            d.rect(x, y, 0.06, 1.1, fill=p.accent)
            d.text(a, x + 0.2, y, 5.6, size=12.5, color=p.ink, bold=True)
            d.text(b.replace("{brent_peak:.0f}", "{brent_peak}"), x + 0.2, y + 0.3, 5.7, size=10.5, color=self.muted,
                   leading=14)

    # ---- graph pages
    def graph_anatomy(self):
        d, p = self.d, self.pal
        self.page("Anatomy of a graph", "Every graph has the same parts in the same places. Positions follow the live code.")
        fn = registry.CHARTS["crude_prices"]
        fig = fn(mode="standalone")
        boxes = bg.anatomy_boxes(fig)
        W, H = fig.get_size_inches()
        with tempfile.TemporaryDirectory() as tmp:
            png = Path(tmp) / "anatomy.png"
            fig.savefig(png, dpi=self.S.graphs.size.dpi, facecolor="white")
            w = 8.6
            h = w * H / W
            ox, oy = 0.6, 1.55
            d.image(png, ox, oy, w, h)
        d.rect(ox, oy, w, h, stroke="#D5DBDF", lw=0.8)
        g, gt = self.S.graphs, self.S.fonts.graphs
        order = [("title", "Title", f"Bold {gt.title} pt, ink. States the finding in one line."),
                 ("subtitle", "Subtitle", f"Italic {gt.subtitle} pt, grey. What is plotted: frequency, period, units."),
                 ("event_label", "Event label", f"Bold {gt.event} pt, coloured like its line. Date first."),
                 ("event_line", "Event line", f"Dashed, {g.lines.event_width:g} pt; dash pattern and colour differ per event."),
                 ("ylabel", "Axis title", "Units on the title; $ % or pp on the ticks; true minus sign."),
                 ("grid", "Grid", f"Pale grey, {g.grid.width:g} pt, behind the data."),
                 ("series", "Series", f"{g.lines.width:g} pt solid lines, palette colours in order."),
                 ("axes", "Axes", "Left and bottom lines only. No top or right frame."),
                 ("legend", "Legend", "No frame, centred under the axis; omitted for one series."),
                 ("source", "Source", f"Italic {gt.source} pt, starts 'Source:', names provider and table."),
                 ("notes", "Notes", f"{gt.notes} pt. Caveats, sample, what a marker means.")]
        k = 0
        y = 1.55
        for key, name, text in order:
            if key not in boxes:
                continue
            k += 1
            px, py = boxes[key]
            self._marker(k, ox + px / W * w, oy + py / H * h)
            self._marker(k, 9.55, y + 0.12)
            d.text(f"<b>{name}.</b> {text}", 9.85, y, 2.9, size=9, color=p.ink, markup=True, leading=11.5)
            y += 0.47
        import matplotlib.pyplot as plt
        plt.close(fig)

    def _marker(self, n, x, y):
        self.d.circle(x, y, 0.125, self.pal.accent)
        self.d.text(str(n), x - 0.15, y - 0.09, 0.3, size=8.5, color=self.pal.ink, bold=True, align="center")

    def graph_spec(self):
        d, p, g = self.d, self.pal, self.S.graphs
        self.page("Graph specification",
                  "Every number here is in style/graphs.toml. Edit it there and all graphs change on the next build.")
        rows = [["Setting", "Value", "Key in graphs.toml"],
                ["Line width (standalone / slide)", f"{g.lines.width:g} pt / {g.lines.width_slide:g} pt", "[lines] width, width_slide"],
                ["Event line width and dashes", f"{g.lines.event_width:g} pt; {len(g.lines.event_dashes)} patterns", "[lines] event_width, event_dashes"],
                ["Bar group width", f"{g.bars.group_width:g} (bars touch within a group)", "[bars] group_width"],
                ["Stacked bar edge", f"{g.bars.stacked_edge_width:g} pt white", "[bars] stacked_edge*"],
                ["Error bars", f"{g.bars.error_width:g} pt, {g.bars.error_cap} pt caps, near black", "[bars] error_*"],
                ["Axis line and ticks", f"{g.axes.line_width:g} pt, ticks {g.axes.tick_length} pt out; left and bottom only", "[axes]"],
                ["Grid", f"{g.grid.width:g} pt pale grey; bars: value axis only", "[grid]"],
                ["Legend", f"{g.legend.position}, frame {'on' if g.legend.frame else 'off'}", "[legend]"],
                ["Figure size", f"{g.size.standalone[0]:g} x {g.size.standalone[1]:g} in standalone; slide = its zone", "[size]"],
                ["Resolution", f"{g.size.dpi} dpi PNG plus vector PDF", "[size] dpi"]]
        d.table(0.6, 1.55, [3.5, 4.6, 2.9], rows, header_color=p.ink, size=10, row_h=0.36, rule=self.grid,
                header_rule=p.ink, bold_first_col=True)
        y = 5.7
        self.label("Two modes", 0.6, y - 0.05)
        d.text("<b>standalone</b>: title, subtitle, source and notes are drawn on the image. For reports and hand-outs.<br/>"
               "<b>slide</b>: chart and legend only, built at the exact size of its slide zone with text "
               f"{self.S.fonts.graphs.slide_scale:g}x larger. The slide shows the title, descriptor and source, read from "
               "the chart, so nothing is written twice.", 0.6, y + 0.25, 12.1, size=10.5, color=p.ink, markup=True,
               leading=15)

    def graph_gallery(self):
        d, p = self.d, self.pal
        names = list(registry.CHARTS)
        self.page("Graph gallery", "Every chart in charts/*.py, standalone mode. Add a chart and it appears here.")
        with tempfile.TemporaryDirectory() as tmp:
            made = []
            for name in names:
                fn = registry.CHARTS[name]
                fig = fn(mode="standalone")
                path = Path(tmp) / f"{name}.png"
                fig.savefig(path, dpi=110, facecolor="white")
                W, H = fig.get_size_inches()
                import matplotlib.pyplot as plt
                plt.close(fig)
                made.append((name, path, H / W))
            cols, w = 3, 3.95
            for i, (name, path, ratio) in enumerate(made[:6]):
                x = 0.6 + (i % cols) * (w + 0.14)
                y = 1.5 + (i // cols) * 2.8
                h = w * ratio
                d.image(path, x, y, w, h)
                d.rect(x, y, w, h, stroke="#D5DBDF", lw=0.6)
                d.text(f"<b>{name}</b>", x, y + h + 0.05, w, size=9.5, color=p.ink, markup=True)

    def graph_rules(self):
        d, p = self.d, self.pal
        self.page("Before you send a graph", "Ten checks. A graph that passes all ten is on-style.")
        checks = [
            "Title states a finding in one line, sentence case (no 'Figure 1:').",
            "Subtitle gives frequency, period and units.",
            "Source line starts 'Source:' and names the provider and table.",
            "Notes cover caveats, sample, and what any marker or band means.",
            "Axis titles carry units; tick labels use $, % or pp consistently.",
            "No top or right frame; grid pale; no chart border or background fill.",
            "Colours come from the palette, in order; accent only for emphasis.",
            "Legend only for two or more series; no legend frame.",
            "Event labels do not overlap (the build warns if they do).",
            "Built through boc_deck.graphs and saved with bg.save(); file name is topic_measure.",
        ]
        for i, c in enumerate(checks):
            x = 0.6 + (i // 5) * 6.2
            y = 1.6 + (i % 5) * 0.85
            d.text(str(i + 1), x, y, 0.8, size=26, color=p.primary, bold=True, leading=30)
            d.text(c, x + 0.85, y + 0.05, 4.95, size=12, color=p.ink, leading=16)
        d.text("<b>Avoid:</b> 3-D effects, dual y-axes (use stacked panels), rainbow palettes, grid darker than the data, "
               f"text under {self.S.fonts.graphs.notes:g} pt, more than six series, long axis titles in a small panel "
               "(shorten them).", 0.6, 6.2, 12.1, size=11, color=self.muted, markup=True, leading=15)

    def editing(self):
        d, p = self.d, self.pal
        self.page("Editing, building and GitHub", "Who edits what, and how the deck is rebuilt.")
        rows = [["I want to change", "Edit", "Suggested owner"],
                ["Colours", "style/palette.toml", "Style owner"],
                ["Font or any text size", "style/fonts.toml", "Style owner"],
                ["Line thickness, grid, axes, bars, legend", "style/graphs.toml", "Graph owner"],
                ["Where a block sits on a slide; the progress bar", "style/layout.toml", "Slide owner"],
                ["Slide order, headlines, text, sections", "content/deck.toml", "Everyone"],
                ["A graph (or add one)", "charts/<topic>.py  (copy charts/_template.py)", "Whoever owns the topic"],
                ["A number quoted in text", "charts/facts.py", "Whoever owns the topic"]]
        d.table(0.6, 1.55, [4.7, 4.9, 2.5], rows, header_color=p.ink, size=10.5, row_h=0.36, rule=self.grid,
                header_rule=p.ink, bold_first_col=True)
        self.label("Build locally", 0.6, 4.7)
        lines = ["pip install -r requirements.txt", "python build.py              # the whole deck + slide plan",
                 "python build_guide.py        # this guide", "python build_guide.py --charts   # each graph alone"]
        d.rect(0.6, 5.0, 5.8, 1.3, fill="#F3F6F7")
        d.text(_code(lines) if self.mono else "<br/>".join(lines), 0.8, 5.12, 5.5, size=9.5, color=p.ink, markup=True,
               leading=15)
        self.label("Build on GitHub", 6.9, 4.7)
        d.text("Push or open a pull request: the <i>Build slides</i> workflow rebuilds the deck and guide, and attaches them "
               "as a download on the run page. On main it also commits the refreshed PDFs and previews to "
               "<i>slides/output/</i>, which GitHub shows directly in the browser. Run it by hand from the Actions tab "
               "(Run workflow).", 6.9, 5.0, 5.8, size=10.5, color=p.ink, markup=True, leading=14.5)

    def decisions(self):
        d, p = self.d, self.pal
        self.page("Decisions and open items", "What the team chose, so nobody has to ask again.")
        rows = [["Decision", "Choice", "Where it is set"],
                ["Layout", "B: headline, progress bar of sections, plain text box (no so-what strip)", "layout.toml, layout_b.py"],
                ["Palette", f"{p.name} (Coolors 'Navy' collection)", "palette.toml"],
                ["Font", f"{self.S.fonts.family.name}, same in slides and graphs", "fonts.toml"],
                ["Line weight", f"Thinner than the reference graphs: {self.S.graphs.lines.width:g} pt (was 3.2 pt)", "graphs.toml"],
                ["Graph modes", "Standalone and slide; slide mode hands the text to the slide", "graphs.py"],
                ["Slide size", "16:9, 13.333 x 7.5 in (PowerPoint default)", "layout.toml"],
                ["Output", "PDF now; PowerPoint (.pptx) later if needed", ""]]
        d.table(0.6, 1.55, [2.2, 6.9, 3.0], rows, header_color=p.ink, size=10.5, row_h=0.4, rule=self.grid,
                header_rule=p.ink, bold_first_col=True)
        d.text("<b>Open items.</b> The deck subtitle, the section 4 slide and the closing slide are placeholders. Chart text "
               "is draft wording. Section names must stay short enough for the progress bar. The sample charts use project "
               "data copied into <i>data/</i>.", 0.6, 5.2, 12.1, size=11, color=p.ink, markup=True, leading=15)


def build_guide(path) -> Path:
    from .style import ROOT
    problems = _style.get().validate()
    if problems:
        raise _deck.ContentError("style problems:\n  " + "\n  ".join(problems))
    registry.load_user_modules(ROOT / "charts")
    content = _deck.load_content(ROOT / "content" / "deck.toml")
    examples = _deck.load_content(ROOT / "content" / "examples.toml")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        # build the real deck once to take thumbnails of each slide type
        sample = tmp / "sample.pdf"
        _deck.build_deck(ROOT / "content" / "examples.toml", sample)
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(str(sample))
        slides = _deck.prepare_slides(examples)
        thumbs = {}
        for i, s in enumerate(slides):
            if s["type"] not in thumbs:
                png = tmp / f"thumb_{s['type']}.png"
                doc[i].render(scale=0.9).to_pil().convert("RGB").save(png)
                thumbs[s["type"]] = png
        doc.close()
        order = ["title", "agenda", "divider", "chart", "chart_full", "two_charts", "numbers", "table", "text", "placeholder",
                 "closing"]
        thumbs = {k: thumbs[k] for k in order if k in thumbs}
        ctx = _deck.Context(content, tmp)
        g = Guide(path)
        g.cover(content["deck"])
        g.system()
        g.palette()
        g.fonts()
        g.layout_main()
        g.progress(ctx)
        g.slide_types(thumbs)
        g.slide_rules()
        g.graph_anatomy()
        g.graph_spec()
        g.graph_gallery()
        g.graph_rules()
        g.editing()
        g.decisions()
        g.d.save()
    return path
