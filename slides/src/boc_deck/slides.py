"""Drawing primitives for the slides (reportlab -> PDF, 16:9). Fonts and colours come from style/*.toml.

All positions are in inches from the TOP-LEFT of the slide (13.333 x 7.5 in), so a zone in layout.toml is the same
position you would use for a text box or picture in PowerPoint.
"""
from __future__ import annotations

import html
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import Paragraph

from . import style as _style

PT = 72.0
FONT_NAMES = {"regular": "BOC", "bold": "BOC-B", "italic": "BOC-I", "bold_italic": "BOC-BI"}


def register_fonts():
    """Register the font family from fonts.toml with the PDF writer."""
    files = _style.font_files()
    for k, name in FONT_NAMES.items():
        pdfmetrics.registerFont(TTFont(name, files[k]))
    pdfmetrics.registerFontFamily("BOC", normal="BOC", bold="BOC-B", italic="BOC-I", boldItalic="BOC-BI")
    return files


def _c(h):
    return HexColor(h)


class Deck:
    def __init__(self, path, title="Presentation"):
        register_fonts()
        self.S = _style.get()
        self.W = self.S.layout.slide.width
        self.H = self.S.layout.slide.height
        self.path = str(path)
        self.c = rl_canvas.Canvas(self.path, pagesize=(self.W * PT, self.H * PT), invariant=1)
        self.c.setTitle(title)
        self.c.setAuthor(self.S.palette.get("author", "Bank of Canada Governor's Challenge team"))
        self.page = 0

    @property
    def pal(self):
        return self.S.palette

    @property
    def fs(self):
        return self.S.fonts.slides

    # ---- page control
    def new_page(self, bg_color="#FFFFFF"):
        if self.page:
            self.c.showPage()
        self.page += 1
        self.rect(0, 0, self.W, self.H, fill=bg_color)

    def save(self):
        self.c.showPage()
        self.c.save()

    # ---- primitives
    def _xy(self, x, y, h=0):
        return x * PT, (self.H - y - h) * PT

    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.75, radius=0, dash=None):
        c = self.c
        c.saveState()
        if fill:
            c.setFillColor(_c(fill))
        if stroke:
            c.setStrokeColor(_c(stroke))
            c.setLineWidth(lw)
            if dash:
                c.setDash(*dash)
        px, py = self._xy(x, y, h)
        if radius:
            c.roundRect(px, py, w * PT, h * PT, radius * PT, fill=1 if fill else 0, stroke=1 if stroke else 0)
        else:
            c.rect(px, py, w * PT, h * PT, fill=1 if fill else 0, stroke=1 if stroke else 0)
        c.restoreState()

    def line(self, x0, y0, x1, y1, color="#CCCCCC", lw=0.75):
        c = self.c
        c.saveState()
        c.setStrokeColor(_c(color))
        c.setLineWidth(lw)
        c.line(x0 * PT, (self.H - y0) * PT, x1 * PT, (self.H - y1) * PT)
        c.restoreState()

    def polyline(self, pts, color, lw=3):
        c = self.c
        c.saveState()
        c.setStrokeColor(_c(color))
        c.setLineWidth(lw)
        c.setLineJoin(1)
        c.setLineCap(1)
        p = c.beginPath()
        p.moveTo(pts[0][0] * PT, (self.H - pts[0][1]) * PT)
        for x, y in pts[1:]:
            p.lineTo(x * PT, (self.H - y) * PT)
        c.drawPath(p, stroke=1, fill=0)
        c.restoreState()

    def circle(self, x, y, r, fill):
        c = self.c
        c.saveState()
        c.setFillColor(_c(fill))
        c.circle(x * PT, (self.H - y) * PT, r * PT, fill=1, stroke=0)
        c.restoreState()

    def image(self, path, x, y, w, h):
        self.c.drawImage(str(path), x * PT, (self.H - y - h) * PT, w * PT, h * PT, mask="auto")

    def text(self, s, x, y, w, size=14, color="#222222", bold=False, italic=False, align="left", leading=None,
             h=None, valign="top", markup=False, max_lines=None):
        """Wrapped text box. Returns the height used (inches). Raises if the text does not fit `h` or `max_lines`."""
        font = FONT_NAMES["bold_italic" if bold and italic else "bold" if bold else "italic" if italic else "regular"]
        st = ParagraphStyle("p", fontName=font, fontSize=size, leading=leading or size * 1.28, textColor=_c(color),
                            alignment={"left": TA_LEFT, "center": TA_CENTER, "right": TA_RIGHT}[align])
        txt = s if markup else html.escape(str(s)).replace("\n", "<br/>")
        para = Paragraph(txt, st)
        pw, ph = para.wrap(w * PT, 10000)
        if max_lines and ph > max_lines * st.leading + 1:
            raise ValueError(f"text exceeds {max_lines} line(s) in a {w:.1f} in wide box: {str(s)[:80]!r}")
        used = ph / PT
        off = 0
        if h is not None and valign != "top":
            off = (h - used) / (2 if valign == "middle" else 1)
        if h is not None and used > h + 0.02:
            raise ValueError(f"text overflows its {w:.2f} x {h:.2f} in box ({used:.2f} in high): {str(s)[:80]!r}")
        para.drawOn(self.c, x * PT, (self.H - y - off) * PT - ph)
        return used

    def bullets(self, items, x, y, w, size=15, color="#222222", bullet_color=None, gap=0.16, h=None):
        """Bulleted list with a square bullet; returns height used (inches)."""
        used = 0
        st = ParagraphStyle("b", fontName=FONT_NAMES["regular"], fontSize=size, leading=size * 1.32,
                            textColor=_c(color), leftIndent=size * 1.15, bulletIndent=0,
                            bulletFontName=FONT_NAMES["bold"], bulletFontSize=size,
                            bulletColor=_c(bullet_color or self.pal.accent))
        for it in items:
            para = Paragraph(html.escape(it) if "<" not in it else it, st, bulletText="▪")
            pw, ph = para.wrap(w * PT, 10000)
            if h is not None and used + ph / PT > h + 0.02:
                raise ValueError(f"bullets overflow their {w:.2f} x {h:.2f} in box: {it[:60]!r}")
            para.drawOn(self.c, x * PT, (self.H - y - used) * PT - ph)
            used += ph / PT + gap
        return used - gap

    def sparkline(self, xs, ys, x, y, w, h, color="#FFFFFF", lw=3):
        lo, hi = min(ys), max(ys)
        pts = [(x + w * (a - xs[0]) / (xs[-1] - xs[0]), y + h * (1 - (b - lo) / (hi - lo))) for a, b in zip(xs, ys)]
        self.polyline(pts, color, lw)

    def table(self, x, y, col_w, rows, *, header_fill=None, header_color="#222222", size=13, row_h=0.42, aligns=None,
              zebra=None, rule=None, header_rule=None, bold_first_col=False):
        """Simple table; rows[0] is the header. Returns the bottom y (inches)."""
        n_cols = len(col_w)
        aligns = aligns or ["left"] * n_cols
        total = sum(col_w)
        for r, row in enumerate(rows):
            top = y + r * row_h
            if r == 0 and header_fill:
                self.rect(x, top, total, row_h, fill=header_fill)
            elif r > 0 and zebra and r % 2 == 0:
                self.rect(x, top, total, row_h, fill=zebra)
            cx = x
            for ci, cell in enumerate(row):
                pad = 0.12
                self.text(str(cell), cx + pad, top, col_w[ci] - 2 * pad, size=size,
                          color=header_color if r == 0 else "#222222", bold=(r == 0) or (bold_first_col and ci == 0),
                          align=aligns[ci], h=row_h, valign="middle")
                cx += col_w[ci]
            if rule and r > 0:
                self.line(x, top + row_h, x + total, top + row_h, rule, 0.75)
        if header_rule:
            self.line(x, y + row_h, x + total, y + row_h, header_rule, 2.0)
        return y + len(rows) * row_h
