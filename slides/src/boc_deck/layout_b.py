"""Layout B: headline, progress bar of sections, plain text box. One method per slide type.

Zones come from style/layout.toml, colours from palette.toml and sizes from fonts.toml, so none of the
numbers below are hard-coded. Content (titles, text, sections) comes from content/deck.toml via a Context.
"""
from __future__ import annotations

import math

from .colors import contrast, tint
from .slides import Deck

WHITE = "#FFFFFF"


class LayoutB:
    name = "Layout B: headline + progress bar"

    def __init__(self, deck: Deck, ctx):
        self.d = deck
        self.ctx = ctx
        self.S = deck.S
        self.pal = deck.pal
        self.fs = deck.fs
        self.muted = self.pal.neutrals.muted
        self.grid = self.pal.neutrals.grid
        self.last_title = ""

    # ------------------------------------------------------------------------------------------ helpers
    def Z(self, group, name):
        return self.S.layout[group][name]

    @property
    def accent_on_dark(self):
        p = self.pal
        return p.accent if contrast(p.accent, p.ink) >= 3.0 else tint(p.accent, 0.5)

    def source_block(self, metas, source=None, notes=None):
        """Italic source line, then notes in regular, both muted. Several charts: sources are joined."""
        x, y, w, h = self.Z("common", "source")
        d = self.d
        if source is None:
            if len(metas) == 1:
                source, auto_notes = metas[0].get("source", ""), metas[0].get("notes", "")
            else:
                parts = [m["source"].replace("Source: ", "").rstrip(".") for m in metas]
                source = "Sources: " + "; ".join(f"{lab}, {p}" for lab, p in zip(("left", "right"), parts)) + "."
                auto_notes = " ".join(m["notes"] for m in metas if m.get("notes"))
            notes = auto_notes if notes is None else notes
        if source:
            used = d.text(source, x, y, w, size=self.fs.source, color=self.muted, italic=True,
                          leading=self.fs.source * 1.25)
        else:
            used = 0
        if notes:
            d.text(notes, x, y + used + 0.04, w, size=self.fs.notes, color=self.muted, leading=self.fs.notes * 1.28,
                   h=max(h - used - 0.04, 0.2))

    def progress(self, section, frac=1.0, dark=False, zone=None):
        """Small progress bar: a labelled segment per section; done = filled, current = filled by `frac`."""
        d, pal = self.d, self.pal
        cfg = self.S.layout.progress
        x, y, w, h = zone or cfg.zone
        secs = self.ctx.sections
        n = len(secs)
        gap, th = cfg.gap, cfg.track_height
        seg = (w - gap * (n - 1)) / n
        if dark:
            c_cur, c_done, c_up = WHITE, tint(pal.ink, 0.7), tint(pal.ink, 0.45)
            track, fill = tint(pal.ink, 0.18), self.accent_on_dark
        else:
            c_cur, c_done, c_up = pal.ink, self.muted, tint(self.muted, 0.35)
            track, fill = pal.band, pal.primary
        ty = y + h - th
        for i, s in enumerate(secs, 1):
            sx = x + (i - 1) * (seg + gap)
            cur = i == section
            col = c_cur if cur else (c_done if i < section else c_up)
            label = f"{i}  {s['name']}" if cfg.show_numbers else s["name"]
            d.text(label, sx, y, seg, size=self.fs.progress, color=col, bold=cur, max_lines=1)
            d.rect(sx, ty, seg, th, fill=track)
            if i < section:
                d.rect(sx, ty, seg, th, fill=fill)
            elif cur:
                f = frac if cfg.fill_within_section else 1.0
                d.rect(sx, ty, seg * f, th, fill=fill)
                if cfg.marker:
                    mh = cfg.marker_height
                    d.rect(sx + seg * f - 0.02, ty + th / 2 - mh / 2, 0.04, mh, fill=pal.accent)

    def frame(self, title, section, frac, subtitle=None):
        d, pal = self.d, self.pal
        self.last_title = title
        d.new_page()
        x, y, w, h = self.Z("common", "edge_bar")
        d.rect(x, y, w, h, fill=pal.primary)
        self.progress(section, frac)
        x, y, w, h = self.Z("common", "title")
        d.text(title, x, y, w, size=self.fs.title, color=pal.ink, bold=True, leading=self.fs.title_leading, h=h,
               max_lines=2, valign="bottom")   # bottom-anchored: the headline always sits just above the subtitle
        if subtitle:
            x, y, w, h = self.Z("common", "subtitle")
            d.text(subtitle, x, y, w, size=self.fs.subtitle, color=self.muted, italic=True, h=h, max_lines=1)
        x, y, w, h = self.Z("common", "page")
        d.text(str(d.page), x, y, w, size=self.fs.page, color=self.muted, align="right")

    def text_box(self, content, zone, size=None):
        """Plain text box: a paragraph (str) or bullets (list). No fill, no border."""
        x, y, w, h = zone
        size = size or self.fs.text
        if isinstance(content, (list, tuple)):
            self.d.bullets([self.ctx.fmt(c) for c in content], x, y, w, size=self.fs.bullets, color=self.pal.ink, h=h)
        else:
            self.d.text(self.ctx.fmt(content), x, y, w, size=size, color=self.pal.ink, leading=size * 1.35, h=h)

    # ------------------------------------------------------------------------------------------ full-bleed slides
    def _dark_base(self):
        d, pal = self.d, self.pal
        d.new_page(pal.ink)
        d.rect(0, 0, 0.16, d.H, fill=self.accent_on_dark)

    def title(self, s):
        d, pal, fs, ctx = self.d, self.pal, self.fs, self.ctx
        self._dark_base()
        ml = self.S.layout.full_bleed.margin_left
        self.last_title = ctx.info["title"]
        d.text("BANK OF CANADA GOVERNOR'S CHALLENGE", ml, 1.5, 11, size=13, color=self.accent_on_dark, bold=True)
        d.text(ctx.info["title"], ml, 2.1, 10.8, size=fs.deck_title, color=WHITE, bold=True,
               leading=fs.deck_title * 1.17, max_lines=3)
        d.text(ctx.info["subtitle"], ml, 4.25, 10.5, size=fs.deck_subtitle, color=tint(pal.ink, 0.75),
               leading=fs.deck_subtitle * 1.3, max_lines=2)
        d.line(ml, 5.7, ml + 2.5, 5.7, self.accent_on_dark, 2.5)
        d.text(ctx.info["author"], ml, 5.95, 8, size=15, color=WHITE, bold=True)
        d.text(f"{ctx.info['institute']}  |  {ctx.info['date']}", ml, 6.35, 9, size=12, color=tint(pal.ink, 0.7))

    def divider(self, s):
        d, pal, fs = self.d, self.pal, self.fs
        n = s["section"]
        sec = self.ctx.sections[n - 1]
        self._dark_base()
        self.last_title = sec["name"]
        self.progress(n, s.get("frac", 0.0), dark=True)
        ml = self.S.layout.full_bleed.margin_left
        d.text(f"SECTION {n}", ml, 2.55, 6, size=13, color=self.accent_on_dark, bold=True)
        d.text(sec["name"], ml, 2.95, 11, size=fs.section_title, color=WHITE, bold=True,
               leading=fs.section_title * 1.18, max_lines=2)
        d.text(sec.get("description", ""), ml, 4.2, 11, size=18, color=tint(pal.ink, 0.72), max_lines=2)
        x, y, w, h = self.Z("common", "page")
        d.text(str(d.page), x, y, w, size=fs.page, color=tint(pal.ink, 0.6), align="right")

    def closing(self, s):
        d, pal, ctx = self.d, self.pal, self.ctx
        self._dark_base()
        self.last_title = s.get("title", "Thank you")
        ml = self.S.layout.full_bleed.margin_left
        d.text(s.get("title", "Thank you"), ml, 2.7, 11, size=52, color=WHITE, bold=True, leading=60, max_lines=1)
        d.line(ml, 4.0, ml + 2.5, 4.0, self.accent_on_dark, 2.5)
        d.text(s.get("subtitle", "Questions and discussion"), ml, 4.25, 11, size=20, color=tint(pal.ink, 0.72))
        d.text(f"{ctx.info['author']}  |  {ctx.info['institute']}", ml, 6.4, 11, size=13, color=tint(pal.ink, 0.7))

    # ------------------------------------------------------------------------------------------ content slides
    def agenda(self, s):
        d, pal, ctx = self.d, self.pal, self.ctx
        self.frame(ctx.fmt(s.get("title", "What we will cover")), 0, 0.0)
        x, y, w, h = self.S.layout.agenda.cards
        gap = self.S.layout.agenda.gap
        n = len(ctx.sections)
        cols = 2 if n > 1 else 1
        rows = math.ceil(n / cols)
        cw, ch = (w - gap * (cols - 1)) / cols, (h - gap * (rows - 1)) / rows
        for i, sec in enumerate(ctx.sections):
            cx, cy = x + (i % cols) * (cw + gap), y + (i // cols) * (ch + gap)
            d.rect(cx, cy, cw, ch, fill=pal.panel)
            d.rect(cx, cy, 0.07, ch, fill=pal.accent)
            d.text(str(i + 1), cx + 0.35, cy + 0.2, 0.9, size=40, color=pal.primary, bold=True, leading=46)
            d.text(sec["name"], cx + 1.3, cy + 0.3, cw - 1.5, size=19, color=pal.ink, bold=True, leading=24,
                   max_lines=2)
            d.text(sec.get("description", ""), cx + 1.3, cy + 1.0, cw - 1.5, size=13, color=self.muted, leading=18,
                   max_lines=3)

    def chart(self, s):
        zone = self.Z("chart", "chart")
        png, meta = self.ctx.render_chart(s["chart"], zone[2:])
        self.frame(self.ctx.fmt(s.get("title", meta["title"])), s["section"], s["frac"],
                   self.ctx.fmt(s.get("subtitle", meta["subtitle"])))
        self.d.image(png, *zone)
        if s.get("text"):
            self.text_box(s["text"], self.Z("chart", "text"))
        self.source_block([meta], s.get("source"), s.get("notes"))

    def placeholder(self, s):
        """Marked empty chart slide for a graph that is not built yet. Replace it with a real chart slide."""
        d, pal = self.d, self.pal
        sub = self.ctx.fmt(s.get("subtitle", "Working title: replace it with the finding once the chart exists."))
        self.frame(self.ctx.fmt(s["title"]), s["section"], s["frac"], sub)
        x, y, w, h = self.Z("chart", "chart")
        d.rect(x, y, w, h, fill=pal.band, stroke=self.muted, lw=1.0, dash=(5, 4))
        owner = s.get("owner", "")
        d.text("CHART TO COME", x + 0.4, y + 0.35, w - 0.8, size=11, color=pal.primary, bold=True)
        d.text(self.ctx.fmt(s.get("note", "Describe the chart that goes here.")), x + 0.4, y + 0.75, w - 0.8,
               size=self.fs.text, color=pal.ink, leading=self.fs.text * 1.35, h=h - 1.6)
        if owner:
            d.text(f"Owner: {owner}", x + 0.4, y + h - 0.6, w - 0.8, size=12, color=self.muted, italic=True)
        if s.get("text"):
            self.text_box(s["text"], self.Z("chart", "text"))
        self.source_block([], s.get("source", "Source: [to be added]"), s.get("notes"))

    def chart_full(self, s):
        zone = self.Z("chart_full", "chart")
        png, meta = self.ctx.render_chart(s["chart"], zone[2:])
        self.frame(self.ctx.fmt(s.get("title", meta["title"])), s["section"], s["frac"],
                   self.ctx.fmt(s.get("subtitle", meta["subtitle"])))
        self.d.image(png, *zone)
        self.source_block([meta], s.get("source"), s.get("notes"))

    def two_charts(self, s):
        d, pal = self.d, self.pal
        names = s["charts"]
        zl, zr = self.Z("two_charts", "chart_l"), self.Z("two_charts", "chart_r")
        (pl, ml), (pr, mr) = (self.ctx.render_chart(names[0], zl[2:]), self.ctx.render_chart(names[1], zr[2:]))
        self.frame(self.ctx.fmt(s.get("title", f"{ml['title']} / {mr['title']}")), s["section"], s["frac"])
        heads = [self.ctx.fmt(c) for c in s["captions"]] if s.get("captions") else [ml["title"], mr["title"]]
        for side, png, meta, head in (("l", pl, ml, heads[0]), ("r", pr, mr, heads[1])):
            x, y, w, h = self.Z("two_charts", "caption_" + side)
            u = d.text(head, x, y, w, size=self.fs.subtitle - 1, color=pal.ink, bold=True, max_lines=1)
            d.text(meta["subtitle"], x, y + u + 0.03, w, size=self.fs.subtitle - 2, color=self.muted, italic=True,
                   h=h - u - 0.03, max_lines=2)
            d.image(png, *self.Z("two_charts", "chart_" + side))
        self.source_block([ml, mr], s.get("source"), s.get("notes"))

    def chart_sidebar(self, s):
        cfg = self.S.layout.chart_sidebar
        png, meta = self.ctx.render_chart(s['chart'], cfg.chart[2:])
        self.frame(self.ctx.fmt(s.get('title', meta['title'])), s['section'], s['frac'],
                   self.ctx.fmt(s.get('subtitle', meta['subtitle'])))
        self.d.image(png, *cfg.chart)
        sidebar = meta['sidebar']
        if [case['title'] for case in sidebar['cases']] != ['Baseline','-5%','-10%']:
            raise ValueError('Export sidebar expects Baseline, -5%, -10%')
        x,y,w,h = cfg.sidebar
        pad = cfg.padding
        self.d.rect(x,y,w,h,fill=self.pal.band,stroke=self.muted,dash=(3,3))
        self.d.text(sidebar['heading'],x+pad,y+cfg.heading_offset,w-2*pad,
                    size=self.fs.sidebar_heading,color=self.pal.primary,bold=True,max_lines=1)
        for i,case in enumerate(sidebar['cases']):
            top = y+cfg.case_offset+i*cfg.case_spacing
            self.d.text(f"{i+1}.  {case['title']}",x+pad,top,w-2*pad,
                        size=self.fs.sidebar_case,color=self.pal.ink,bold=True,h=cfg.body_offset)
            self.d.text(case['text'],x+pad,top+cfg.body_offset,w-2*pad,
                        size=self.fs.sidebar_body,color=self.pal.ink,h=cfg.case_spacing-cfg.body_offset)
        self.d.text(sidebar['note'],x+pad,y+h-cfg.note_height,w-2*pad,
                    size=self.fs.sidebar_note,color=self.muted,italic=True,h=cfg.note_height-.08)
        self.source_block([meta],s.get('source'),s.get('notes'))

    def numbers(self, s):
        d, pal, fs = self.d, self.pal, self.fs
        self.frame(self.ctx.fmt(s["title"]), s["section"], s["frac"], self.ctx.fmt(s.get("subtitle", "")) or None)
        x, y, w, h = self.S.layout.numbers.cards
        gap = self.S.layout.numbers.gap
        cards = s["cards"]
        n = len(cards)
        cw = (w - gap * (n - 1)) / n
        for i, c in enumerate(cards):
            cx = x + i * (cw + gap)
            d.rect(cx, y, cw, h, fill=pal.panel)
            d.rect(cx, y, cw, 0.09, fill=pal.primary)
            d.text(self.ctx.fmt(c["value"]), cx + 0.35, y + 0.4, cw - 0.6, size=fs.big_number, color=pal.primary,
                   bold=True, leading=fs.big_number * 1.16, max_lines=1)
            d.text(self.ctx.fmt(c["label"]), cx + 0.35, y + 1.65, cw - 0.7, size=fs.card_label, color=pal.ink,
                   bold=True, leading=fs.card_label * 1.3, h=0.8)
            d.text(self.ctx.fmt(c.get("detail", "")), cx + 0.35, y + 2.55, cw - 0.7, size=fs.card_detail,
                   color=self.muted, leading=fs.card_detail * 1.38, h=1.2)
        self.source_block([], s.get("source", ""), s.get("notes"))

    def table(self, s):
        d, pal, fs = self.d, self.pal, self.fs
        self.frame(self.ctx.fmt(s["title"]), s["section"], s["frac"], self.ctx.fmt(s.get("subtitle", "")) or None)
        x, y, w, h = self.S.layout.table.table
        rows = self.ctx.get_table(s["table"])
        shares = self.S.layout.table.column_shares
        if len(shares) != len(rows[0]):
            shares = [1 / len(rows[0])] * len(rows[0])
        col_w = [w * sh for sh in shares]
        aligns = s.get("align", ["left"] + ["right"] * (len(rows[0]) - 1))
        rh = min(self.S.layout.table.row_height, h / len(rows))
        d.table(x, y, col_w, rows, header_fill=pal.ink, header_color=WHITE, size=fs.table, row_h=rh, aligns=aligns,
                zebra=pal.panel)
        self.source_block([], s.get("source", ""), s.get("notes"))

    def text(self, s):
        self.frame(self.ctx.fmt(s["title"]), s["section"], s["frac"], self.ctx.fmt(s.get("subtitle", "")) or None)
        self.text_box(s["bullets"] if s.get("bullets") else s.get("text", ""), self.Z("text", "body"))
        self.source_block([], s.get("source", ""), s.get("notes"))
