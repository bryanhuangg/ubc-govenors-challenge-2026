"""Graph functions. Every number and colour comes from style/*.toml (palette, fonts, graphs).

    import boc_deck.graphs as bg
    fig = bg.line_chart(df, "date", ["brent", "wti"], ["Brent crude", "WTI crude"], title=..., subtitle=...,
                        source="Source: ...", ylabel="Dollars per barrel", yfmt="${x:,.0f}")
    bg.save(fig, "crude_prices", "out/")

Two modes
    mode="standalone"   title, subtitle, source and notes drawn on the image (reports, hand-outs)
    mode="slide"        chart and legend only, at exactly the size of the slide zone (figsize=(w, h));
                        title, subtitle, source and notes are kept in fig._boc_meta for the slide to display

Custom chart types: make_canvas(...) -> draw on canvas.axes[0] -> style_axes(ax) -> finish(canvas, handles, labels).
"""
from __future__ import annotations

import json
import math
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from . import style as _style  # noqa: E402
from .colors import contrast, luminance, shade, tint  # noqa: E402,F401


def S():
    return _style.get()


def N(key: str) -> str:
    """Neutral colour from palette.toml (text, axis, muted, grid, zero_line)."""
    return S().palette.neutrals[key]


def F(name: str, scale: float = 1.0) -> float:
    """Graph font size in pt from fonts.toml."""
    return S().fonts.graphs[name] * scale


class _Palette:
    """Live view of the active palette, so P["ink"] always reflects palette.toml."""

    def __getitem__(self, k):
        p = S().palette
        if k == "series":
            return list(p.series)
        if k == "events":
            return list(p.events)
        return p[k]


P = _Palette()


def _dashes():
    out = []
    for d in S().graphs.lines.event_dashes:
        on, off = (float(v) for v in str(d).split(","))
        out.append((0, (on, off)))
    return out or [(0, (3, 2))]


def line_width(mode):
    L = S().graphs.lines
    return L.width_slide if mode == "slide" else L.width


def apply_style(scale=1.0):
    g, ax = S().graphs, S().graphs.axes
    fam = S().fonts.family.name
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": [fam, "DejaVu Sans"],
        "axes.unicode_minus": True, "pdf.fonttype": 42, "svg.fonttype": "none",
        "text.color": N("text"), "axes.labelcolor": N("text"), "axes.edgecolor": N("axis"),
        "axes.linewidth": ax.line_width, "axes.spines.top": ax.show_top, "axes.spines.right": ax.show_right,
        "axes.labelsize": F("label", scale), "xtick.labelsize": F("tick", scale), "ytick.labelsize": F("tick", scale),
        "xtick.color": N("axis"), "ytick.color": N("axis"), "xtick.labelcolor": "#333333", "ytick.labelcolor": "#333333",
        "xtick.major.size": ax.tick_length, "ytick.major.size": ax.tick_length,
        "xtick.major.width": ax.line_width, "ytick.major.width": ax.line_width, "legend.frameon": g.legend.frame,
        "legend.fontsize": F("legend", scale), "grid.color": N("grid"), "grid.linewidth": g.grid.width,
        "axes.axisbelow": True, "figure.dpi": 100, "savefig.dpi": g.size.dpi,
        "lines.solid_capstyle": "round" if g.lines.round_caps else "butt", "hatch.linewidth": 1.0,
        "axes.prop_cycle": plt.cycler(color=P["series"]),
    })


# --------------------------------------------------------------------------------------------- canvas / layout


@dataclass
class Canvas:
    fig: plt.Figure
    axes: list
    gs: object
    mode: str
    scale: float
    meta: dict
    legend_y: float = 0.0
    event_zone: float = 0.0
    parts: dict = field(default_factory=dict)


def _renderer(fig):
    return fig.canvas.get_renderer()


def _text_w_in(fig, s, size, **kw):
    t = fig.text(0, 0, s, fontsize=size, **kw)
    w = t.get_window_extent(_renderer(fig)).width / fig.dpi
    t.remove()
    return w


def _wrap(fig, text, size, max_w_in, **kw):
    """Greedy word wrap using measured text width; respects existing line breaks."""
    out = []
    for para in str(text).split("\n"):
        line = ""
        for word in para.split():
            trial = (line + " " + word).strip()
            if line and _text_w_in(fig, trial, size, **kw) > max_w_in:
                out.append(line)
                line = word
            else:
                line = trial
        out.append(line)
    return "\n".join(out)


def _h_in(fig, t):
    return t.get_window_extent(_renderer(fig)).height / fig.dpi


def make_canvas(*, title="", subtitle="", source="", notes="", mode="standalone", figsize=None, nrows=1,
                height_ratios=None, hspace=0.10, legend_labels=None, event_lines=0, xlabel=False) -> Canvas:
    """Create the figure, draw the title block and footer (standalone mode), reserve space for legend and event labels.

    legend_labels: labels that will appear in the legend (sizes the legend zone). event_lines: lines in the tallest
    event label (0 = no events).
    """
    g = S().graphs
    scale = S().fonts.graphs.slide_scale if mode == "slide" else 1.0
    apply_style(scale)
    W, H = figsize or (g.size.slide_default if mode == "slide" else g.size.standalone)
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_facecolor("white")
    margin = 0.012 * W
    text_w = W - 2 * margin
    top_used, bottom_used = 0.12, 0.10
    parts = {}
    if mode == "standalone":
        if title:
            t = fig.text(margin / W, 1 - top_used / H, _wrap(fig, title, F("title"), text_w, fontweight="bold"),
                         fontsize=F("title"), fontweight="bold" if g.text.title_bold else "normal", color=P["ink"],
                         ha="left", va="top")
            parts["title"] = t
            top_used += _h_in(fig, t) + 0.07
        sub_style = "italic" if g.text.subtitle_italic else "normal"
        src_style = "italic" if g.text.source_italic else "normal"
        if subtitle:
            t = fig.text(margin / W, 1 - top_used / H, _wrap(fig, subtitle, F("subtitle"), text_w, style=sub_style),
                         fontsize=F("subtitle"), style=sub_style, color=N("muted"), ha="left", va="top", linespacing=1.35)
            parts["subtitle"] = t
            top_used += _h_in(fig, t) + 0.05
        if notes:
            t = fig.text(margin / W, bottom_used / H, _wrap(fig, notes, F("notes"), text_w), fontsize=F("notes"),
                         color=N("muted"), ha="left", va="bottom", linespacing=1.3)
            parts["notes"] = t
            bottom_used += _h_in(fig, t) + 0.05
        if source:
            t = fig.text(margin / W, bottom_used / H, _wrap(fig, source, F("source"), text_w, style=src_style),
                         fontsize=F("source"), style=src_style, color=N("muted"), ha="left", va="bottom", linespacing=1.3)
            parts["source"] = t
            bottom_used += _h_in(fig, t) + 0.05
        top_used += 0.10
        bottom_used += 0.08
    else:
        top_used, bottom_used = 0.10, 0.06

    legend_rows = 0
    if legend_labels and len(legend_labels) > 1:
        widths = [_text_w_in(fig, str(l), F("legend", scale)) + 0.62 + 0.25 for l in legend_labels]
        ncol = max(1, min(len(widths), int((W * 0.96) // max(widths))))
        legend_rows = math.ceil(len(widths) / ncol)
    legend_h = (0.07 + 0.25 * legend_rows * scale) if legend_rows else 0.0
    tick_zone = 0.36 * scale + (0.28 * scale if xlabel else 0.0)
    event_zone = (0.06 + 0.185 * event_lines * (F("event") / 9.5) * scale) if event_lines else 0.0

    top = 1 - (top_used + event_zone) / H
    bottom = (bottom_used + legend_h + tick_zone) / H
    gs = fig.add_gridspec(nrows, 1, left=0.08, right=0.985, top=top, bottom=bottom, hspace=hspace,
                          height_ratios=height_ratios)
    axes = [fig.add_subplot(gs[i, 0]) for i in range(nrows)]
    meta = dict(title=title, subtitle=subtitle, source=source, notes=notes, mode=mode)
    parts["axes"] = axes
    return Canvas(fig, axes, gs, mode, scale, meta, legend_y=bottom_used / H, event_zone=event_zone, parts=parts)


def style_axes(ax, grid="both", zero_line=True, ylim=None):
    """Left and bottom axis lines only (per graphs.toml), light grid, outward ticks."""
    a, gr = S().graphs.axes, S().graphs.grid
    ax.spines["top"].set_visible(a.show_top)
    ax.spines["right"].set_visible(a.show_right)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(N("axis"))
        ax.spines[side].set_linewidth(a.line_width)
    ax.tick_params(axis="both", which="major", direction="out", length=a.tick_length, width=a.line_width)
    ax.grid(False)
    if gr.show:
        if grid in ("both", "y"):
            ax.grid(axis="y", color=N("grid"), linewidth=gr.width)
        if grid in ("both", "x"):
            ax.grid(axis="x", color=N("grid"), linewidth=gr.width)
    ax.set_facecolor("white")
    if ylim is not None:
        ax.set_ylim(*ylim)
    if zero_line:
        lo, hi = ax.get_ylim()
        if lo < 0 < hi:
            ax.axhline(0, color=N("zero_line"), linewidth=1.1, zorder=1.5)


def fmt(spec):
    """Tick formatter from a format string such as '${x:,.0f}', '{x:.1f}%', or a callable. True minus sign."""
    if spec is None:
        return None
    if callable(spec):
        return FuncFormatter(lambda x, p: spec(x))
    return FuncFormatter(lambda x, p: spec.format(x=x).replace("-", "−"))


def date_ticks(ax, x, every=None, label=None):
    """Tick every `every` months, labelled '%b %y' (or '%Y' for yearly or longer). Chosen from the span if omitted."""
    x = pd.to_datetime(pd.Series(x))
    span_m = (x.max().year - x.min().year) * 12 + x.max().month - x.min().month
    if every is None:
        every = next(m for m in (1, 2, 3, 6, 12, 24, 60) if span_m / m <= 9)
    label = label or ("%Y" if every >= 12 else "%b %y")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=range(1, 13, every) if every < 12 else 1,
                                                   interval=1 if every < 12 else every // 12))
    ax.xaxis.set_major_formatter(mdates.DateFormatter(label))
    pad = pd.Timedelta(days=max(8, span_m * 30 * 0.02))
    ax.set_xlim(x.min() - pad, x.max() + pad)
    for lab in ax.get_xticklabels():
        lab.set_ha("center")


def add_events(canvas: Canvas, events, axes=None):
    """Dashed vertical lines through all panels and bold coloured labels above the top panel.

    events: list of dicts {date, label, color (optional), align ('left'|'center'|'right', optional)}.
    """
    axes = axes or canvas.axes
    colors = P["events"]
    dashes = _dashes()
    texts, lines = [], []
    ew = S().graphs.lines.event_width
    for i, ev in enumerate(events):
        c = ev.get("color", colors[i % len(colors)])
        ls = dashes[i % len(dashes)]
        d = pd.to_datetime(ev["date"])
        for ax in axes:
            lines.append(ax.axvline(d, color=c, linewidth=ew * canvas.scale ** 0.5, linestyle=ls, zorder=3))
        texts.append(axes[0].text(d, 1.03, ev["label"], transform=axes[0].get_xaxis_transform(),
                                  ha=ev.get("align", "center"), va="bottom", color=c,
                                  fontsize=F("event", canvas.scale), fontweight="bold", linespacing=1.25, clip_on=False))
    canvas.parts["event_texts"], canvas.parts["event_lines"] = texts, lines
    canvas.fig.canvas.draw()
    boxes = [t.get_window_extent(_renderer(canvas.fig)) for t in texts]
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if boxes[i].overlaps(boxes[j]):
                warnings.warn(f"event labels overlap: {events[i]['label']!r} and {events[j]['label']!r}; "
                              "shorten them, change their align, or drop one", stacklevel=3)


def add_band(ax, x0, x1, text="", y=0.97):
    """Pale shaded band (period of interest) with an italic label at the top."""
    ax.axvspan(x0, x1, color=P["band"], zorder=0.5, linewidth=0)
    if text:
        xm = x0 + (x1 - x0) / 2
        ax.text(xm, y, text, transform=ax.get_xaxis_transform(), ha="center", va="top",
                style="italic" if S().graphs.band.label_italic else "normal", color=N("muted"),
                fontsize=F("annotation") * 0.95, linespacing=1.25)


def note_in_axes(ax, text, color=None, loc="upper left"):
    """Italic annotation inside the plot, e.g. 'Higher = weaker CAD'."""
    x, ha = (0.015, "left") if "left" in loc else (0.985, "right")
    y, va = (0.95, "top") if "upper" in loc else (0.05, "bottom")
    ax.text(x, y, text, transform=ax.transAxes, ha=ha, va=va, style="italic", color=color or P["primary"],
            fontsize=F("annotation") * 1.05)


def legend(canvas: Canvas, handles, labels, where=None):
    """Frameless legend. 'below' = centred under the axis; 'inside' = upper left of the first panel."""
    where = where or S().graphs.legend.position
    if len(handles) <= 1 and where == "below":
        return None
    fs = F("legend", canvas.scale)
    if where == "inside":
        leg = canvas.axes[0].legend(handles, labels, loc="upper left", frameon=False, fontsize=fs, handlelength=1.3,
                                    labelspacing=0.35, bbox_to_anchor=(0.005, 0.99))
        canvas.parts["legend"] = leg
        return leg
    fig = canvas.fig
    W = fig.get_figwidth()
    widths = [_text_w_in(fig, str(l), fs) + 0.62 + 0.25 for l in labels]
    ncol = max(1, min(len(widths), int((W * 0.96) // max(widths))))
    n = len(labels)
    order = [r * ncol + c for c in range(ncol) for r in range(math.ceil(n / ncol)) if r * ncol + c < n]  # row-major
    handles, labels = [handles[i] for i in order], [labels[i] for i in order]
    centre = (canvas.gs.left + canvas.gs.right) / 2
    leg = fig.legend(handles, labels, loc="lower center", ncol=ncol, frameon=S().graphs.legend.frame, fontsize=fs,
                     bbox_to_anchor=(centre, canvas.legend_y - 0.005), handlelength=1.8, columnspacing=1.6,
                     handletextpad=0.6, labelspacing=0.3)
    canvas.parts["legend"] = leg
    return leg


def _fit_horizontal(canvas: Canvas, pad_in=0.12):
    """Shift the left/right plot edges so tick labels and axis titles are never clipped."""
    fig = canvas.fig
    W = fig.get_figwidth()
    for _ in range(2):
        fig.canvas.draw()
        r = _renderer(fig)
        boxes = [ax.get_tightbbox(r) for ax in canvas.axes]
        x0 = min(b.x0 for b in boxes) / fig.dpi
        x1 = max(b.x1 for b in boxes) / fig.dpi
        left, right = canvas.gs.left, canvas.gs.right
        if x0 < pad_in:
            left += (pad_in - x0) / W
        if x1 > W - pad_in:
            right -= (x1 - (W - pad_in)) / W
        canvas.gs.update(left=left, right=right)


def finish(canvas: Canvas, handles=None, labels=None, legend_where=None):
    """Margin fitting, legend; returns the figure ready for save()."""
    _fit_horizontal(canvas)
    if handles and labels:
        legend(canvas, handles, labels, legend_where)
    canvas.fig._boc_meta = canvas.meta
    canvas.fig._boc_parts = canvas.parts
    return canvas.fig


# --------------------------------------------------------------------------------------------- chart types


def _series_colors(n, colors=None):
    base = colors or P["series"]
    return [base[i % len(base)] for i in range(n)]


def panel_chart(df, x, panels, *, title="", subtitle="", source="", notes="", mode="standalone", events=None,
                band=None, figsize=None, height_ratios=None, xlabel="", date_every=None, legend_where=None):
    """One or more stacked line panels that share a date axis.

    panels: list of dicts with
        y: list of columns   labels: legend labels (None entries are left out of the legend)   colors: optional
        ylabel, yfmt, ylim, note (italic text in plot), note_color, ycolor (colour the y title to match a series),
        styles: optional list of linestyles, hline: optional y value for a reference line.
    events: list of {date, label, [color], [align]} drawn across all panels.   band: (x0, x1, text) on every panel.
    """
    legend_where = legend_where or S().graphs.legend.position
    xs = pd.to_datetime(df[x])
    all_labels = [l for p in panels for l in p.get("labels", p["y"]) if l is not None]
    ev_lines = max((ev["label"].count("\n") + 1 for ev in events), default=0) if events else 0
    cv = make_canvas(title=title, subtitle=subtitle, source=source, notes=notes, mode=mode, figsize=figsize,
                     nrows=len(panels), height_ratios=height_ratios,
                     legend_labels=all_labels if legend_where == "below" else None, event_lines=ev_lines,
                     xlabel=bool(xlabel), hspace=0.14 if len(panels) > 1 else 0)
    handles, labels = [], []
    color_i = 0
    lw = line_width(mode)
    for ax, p in zip(cv.axes, panels):
        cols = p["y"]
        labs = p.get("labels", cols)
        cols_c = p.get("colors") or [P["series"][(color_i + k) % len(P["series"])] for k in range(len(cols))]
        color_i += len(cols)
        for k, c in enumerate(cols):
            ok = df[c].notna().to_numpy()
            ax.plot(xs[ok], df[c][ok], color=cols_c[k], linewidth=lw,
                    linestyle=(p.get("styles") or ["-"] * len(cols))[k],
                    solid_capstyle="round" if S().graphs.lines.round_caps else "butt", zorder=4)
            if labs[k] is not None:
                handles.append(Line2D([0], [0], color=cols_c[k], linewidth=S().graphs.legend.handle_width,
                                      solid_capstyle="butt"))
                labels.append(labs[k])
        if "ylim" in p:
            ax.set_ylim(*p["ylim"])
        style_axes(ax, "both", zero_line=True)
        if band:
            add_band(ax, pd.to_datetime(band[0]), pd.to_datetime(band[1]), band[2] if ax is cv.axes[0] else "")
        if p.get("hline") is not None:
            ax.axhline(p["hline"], color=N("zero_line"), linewidth=1.1, linestyle=(0, (4, 3)), zorder=1.5)
        if p.get("yfmt"):
            ax.yaxis.set_major_formatter(fmt(p["yfmt"]))
        if p.get("ylabel"):
            ax.set_ylabel(p["ylabel"], labelpad=8, color=cols_c[0] if p.get("ycolor") else N("text"))
        if p.get("note"):
            note_in_axes(ax, p["note"], p.get("note_color", cols_c[0]))
        date_ticks(ax, xs, date_every)
        if ax is not cv.axes[-1]:
            ax.tick_params(axis="x", labelbottom=False)
    if xlabel:
        cv.axes[-1].set_xlabel(xlabel, labelpad=6)
    if events:
        add_events(cv, events)
    return finish(cv, handles, labels, legend_where)


def line_chart(df, x, y, labels=None, *, ylabel="", yfmt=None, ylim=None, colors=None, styles=None, note=None, **kw):
    """Single-panel line chart. See panel_chart for the shared keyword arguments (title, subtitle, source, ...)."""
    y = [y] if isinstance(y, str) else list(y)
    panel = dict(y=y, labels=labels or y, ylabel=ylabel, yfmt=yfmt, colors=colors, styles=styles)
    if ylim:
        panel["ylim"] = ylim
    if note:
        panel["note"] = note
    return panel_chart(df, x, [panel], **kw)


def bar_chart(categories, series, *, kind="grouped", orientation="v", colors=None, bar_colors=None, legend_items=None,
              err=None, band=None, line=None, value_labels=None, ylabel="", xlabel="", yfmt=None, ylim=None,
              title="", subtitle="", source="", notes="", mode="standalone", figsize=None, legend_where=None,
              hatch=None, label_rotation=0):
    """Grouped, stacked or single-series bars, vertical ('v') or horizontal ('h').

    categories: list of labels.   series: dict {legend label: list of values} (None label = no legend entry).
    err: dict {series label: (lower_error, upper_error)} black whiskers (grouped only).
    band: (first_cat_index, last_cat_index, text) shaded band behind those categories (vertical only).
    line: (label, values) overlaid as a black line (stacked, vertical).   bar_colors: per-bar colours (single series).
    legend_items: list of (label, colour) to build the legend by hand.   value_labels: e.g. '{v:.2f}'.
    hatch: set of series labels drawn with diagonal hatching (projections).
    """
    legend_where = legend_where or S().graphs.legend.position
    b = S().graphs.bars
    horiz = orientation == "h"
    names = list(series)
    n = len(names)
    cols = _series_colors(n, colors)
    cats = list(categories)
    xs = np.arange(len(cats))
    leg_labels = [k for k in names if k] if not legend_items else [l for l, _ in legend_items]
    if line and not legend_items:
        leg_labels = leg_labels + [line[0]]
    cv = make_canvas(title=title, subtitle=subtitle, source=source, notes=notes, mode=mode, figsize=figsize,
                     legend_labels=leg_labels if (len(leg_labels) > 1 and legend_where == "below") else None,
                     xlabel=bool(xlabel) or (horiz and bool(ylabel)))
    ax = cv.axes[0]
    handles, labels = [], []
    w = b.group_width / n if kind == "grouped" else b.stacked_width
    pos_base = np.zeros(len(cats))
    neg_base = np.zeros(len(cats))
    hatch = hatch or set()
    for i, name in enumerate(names):
        vals = np.array([np.nan if v is None else v for v in series[name]], float)
        if kind == "grouped":
            off = (i - (n - 1) / 2) * w
            pos = xs + off
            kws = dict(color=cols[i], linewidth=0, zorder=3)
            (ax.barh if horiz else ax.bar)(pos, vals, **({"height": w} if horiz else {"width": w}), **kws)
            if err and name in err:
                lo, hi = err[name]
                kwe = dict(color=b.error_color, capsize=b.error_cap, elinewidth=b.error_width, capthick=b.error_width,
                           zorder=5, linestyle="none")
                if horiz:
                    ax.errorbar(vals, pos, xerr=[lo, hi], **kwe)
                else:
                    ax.errorbar(pos, vals, yerr=[lo, hi], **kwe)
            if value_labels:
                for p_, v in zip(pos, vals):
                    if np.isnan(v):
                        continue
                    if horiz:
                        ax.text(v + (ax.get_xlim()[1] - ax.get_xlim()[0]) * 0.01, p_, value_labels.format(v=v),
                                va="center", ha="left", fontsize=F("value", cv.scale), color=N("text"))
                    else:
                        ax.text(p_, v, value_labels.format(v=v), va="bottom" if v >= 0 else "top", ha="center",
                                fontsize=F("value", cv.scale), color=N("text"))
        else:  # stacked: positives and negatives stack separately from zero
            base = np.where(vals >= 0, pos_base, neg_base)
            kws = dict(color=cols[i], linewidth=b.stacked_edge_width, edgecolor=b.stacked_edge, zorder=3,
                       hatch="///" if name in hatch else None)
            if horiz:
                ax.barh(xs, vals, height=w, left=base, **kws)
            else:
                ax.bar(xs, vals, width=w, bottom=base, **kws)
            pos_base = pos_base + np.where(vals >= 0, vals, 0)
            neg_base = neg_base + np.where(vals < 0, vals, 0)
        if name and not legend_items:
            handles.append(Patch(facecolor=cols[i], edgecolor="none"))
            labels.append(name)
    if bar_colors and n == 1 and kind == "grouped":
        for patch, c in zip(ax.patches, bar_colors):
            patch.set_facecolor(c)
    if legend_items:
        handles = [Patch(facecolor=c, edgecolor="none") for _, c in legend_items]
        labels = [l for l, _ in legend_items]
    if line:
        ax.plot(xs, np.array(line[1], float), color="#111111", linewidth=line_width(mode), zorder=6,
                solid_capstyle="round")
        handles.append(Line2D([0], [0], color="#111111", linewidth=S().graphs.legend.handle_width))
        labels.append(line[0])
    if ylim:
        (ax.set_xlim if horiz else ax.set_ylim)(*ylim)
    value_grid = "x" if horiz else "y"
    grid = value_grid if S().graphs.grid.bars_value_axis_only else "both"
    if horiz:
        ax.set_yticks(xs)
        ax.set_yticklabels(cats)
        ax.invert_yaxis()
        ax.set_ylim(len(cats) - 0.4, -0.6)
        style_axes(ax, grid, zero_line=False)
        ax.tick_params(axis="y", length=0)
        if yfmt:
            ax.xaxis.set_major_formatter(fmt(yfmt))
        if ylabel:
            ax.set_xlabel(ylabel, labelpad=6)
    else:
        ax.set_xticks(xs)
        ax.set_xticklabels(cats, rotation=label_rotation, ha="right" if label_rotation else "center")
        ax.set_xlim(-0.6, len(cats) - 0.4)
        style_axes(ax, grid, zero_line=True)
        if yfmt:
            ax.yaxis.set_major_formatter(fmt(yfmt))
        if ylabel:
            ax.set_ylabel(ylabel, labelpad=8)
        if xlabel:
            ax.set_xlabel(xlabel, labelpad=6)
        if band:
            ax.axvspan(band[0] - 0.5, band[1] + 0.5, color=P["band"], zorder=0.5, linewidth=0)
            if band[2]:
                ax.text((band[0] + band[1]) / 2, 0.97, band[2], transform=ax.get_xaxis_transform(), ha="center",
                        va="top", style="italic", color=N("muted"), fontsize=F("annotation", cv.scale) * 0.95,
                        linespacing=1.25)
    return finish(cv, handles, labels, legend_where)


# --------------------------------------------------------------------------------------------- saving and inspection


def save(fig, stem, outdir=".", formats=("png", "pdf")):
    """Write stem.png / stem.pdf (and stem.json with title, subtitle, source, notes in slide mode)."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    dpi = S().graphs.size.dpi
    paths = []
    for f in formats:
        p = outdir / f"{stem}.{f}"
        fig.savefig(p, dpi=dpi, facecolor="white")
        paths.append(p)
    meta = getattr(fig, "_boc_meta", None)
    if meta and meta.get("mode") == "slide":
        p = outdir / f"{stem}.json"
        p.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
        paths.append(p)
    plt.close(fig)
    return paths


def anatomy_boxes(fig):
    """Positions (inches from the top-left of the figure) of the parts of a standalone graph, for the style guide.

    Returns {name: (x, y)} anchor points for: title, subtitle, event_label, event_line, ylabel, grid, series, axes,
    legend, source, notes (those that exist).
    """
    parts = getattr(fig, "_boc_parts", {})
    fig.canvas.draw()
    r = _renderer(fig)
    W, H = fig.get_size_inches()

    def box(artist):
        b = artist.get_window_extent(r)
        return b.x0 / fig.dpi, H - b.y1 / fig.dpi, b.width / fig.dpi, b.height / fig.dpi

    out = {}
    for k in ("title", "subtitle", "source", "notes"):
        if k in parts:
            x, y, w, h = box(parts[k])
            out[k] = (x + w + 0.12, y + h / 2)
    ax = parts["axes"][0]
    if parts.get("event_texts"):
        x, y, w, h = box(parts["event_texts"][0])
        out["event_label"] = (x + w / 2, y - 0.1)
    if parts.get("event_lines"):
        ln = parts["event_lines"][0]
        xd = ln.get_xdata()[0]
        px = ax.transData.transform((mdates.date2num(xd) if not isinstance(xd, (int, float)) else xd, 0))[0]
        bb = ax.get_window_extent(r)
        out["event_line"] = (px / fig.dpi, H - (bb.y0 + 0.35 * bb.height) / fig.dpi)
    yl = ax.yaxis.label.get_window_extent(r)
    out["ylabel"] = (yl.x0 / fig.dpi - 0.1, H - (yl.y0 + yl.height / 2) / fig.dpi)
    bb = ax.get_window_extent(r)
    out["grid"] = (bb.x0 / fig.dpi + 0.35 * bb.width / fig.dpi, H - (bb.y0 + 0.78 * bb.height) / fig.dpi)
    out["axes"] = (bb.x0 / fig.dpi - 0.1, H - (bb.y0 + 0.3 * bb.height) / fig.dpi)
    if ax.lines:
        ln = ax.lines[0]
        i = int(len(ln.get_xdata()) * 0.55)
        px, py = ax.transData.transform((mdates.date2num(ln.get_xdata()[i]), ln.get_ydata()[i]))
        out["series"] = (px / fig.dpi, H - py / fig.dpi - 0.14)
    if parts.get("legend") is not None:
        x, y, w, h = box(parts["legend"])
        out["legend"] = (x + w + 0.12, y + h / 2)
    return out
