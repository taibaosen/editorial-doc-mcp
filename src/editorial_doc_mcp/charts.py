"""300 DPI magazine-grade editorial chart renderer (zero gray boxes, CJK-safe)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .themes import configure_matplotlib_fonts, get_theme


def render_editorial_chart(
    output_path: str | Path,
    spec: Dict[str, Any],
    theme_name: str = "editorial_ink",
    bg_color: str = "",
) -> Path:
    """Render a 300 DPI publication-quality PNG chart from a clean JSON spec."""
    configure_matplotlib_fonts()
    theme = get_theme(theme_name)
    bg = bg_color.strip() or theme.canvas

    chart_type = str(spec.get("type", "hbar")).lower().strip()
    title = str(spec.get("title", "")).strip()
    subtitle = str(spec.get("subtitle", "")).strip()
    source = str(spec.get("source", "")).strip()
    unit = str(spec.get("unit", "")).strip()
    highlight = set(str(x) for x in spec.get("highlight", []))
    labels: List[str] = [str(x) for x in spec.get("labels", [])]
    series_list: List[Dict[str, Any]] = spec.get("series", [])

    if not labels or not series_list:
        raise ValueError("chart spec requires non-empty 'labels' and 'series'")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(9.2, 5.4), dpi=300)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)

    palette = [theme.accent, theme.secondary, "#64748B", "#9A6B2F", "#475569"]

    def _fmt(val: float) -> str:
        num = f"{val:,.0f}" if abs(val - round(val)) < 1e-6 else f"{val:,.1f}"
        return f"{num}{unit}"

    if chart_type == "hbar":
        values = [float(v) for v in series_list[0]["values"]]
        y = np.arange(len(labels))[::-1]
        colors = [
            theme.accent if (not highlight or lbl in highlight) else theme.series_muted
            for lbl in labels
        ]
        bars = ax.barh(y, values, height=0.58, color=colors, edgecolor="none", zorder=3)
        ax.set_yticks(y)
        ax.set_yticklabels(labels, fontsize=11, color=theme.ink, fontweight="normal")
        ax.xaxis.set_visible(False)
        for spine in ("top", "right", "bottom"):
            ax.spines[spine].set_visible(False)
        ax.spines["left"].set_color(theme.hairline)
        ax.spines["left"].set_linewidth(1.0)
        ax.tick_params(axis="y", length=0, pad=10)

        max_v = max(values) if values else 1.0
        ax.set_xlim(0, max_v * 1.22 if max_v > 0 else 1.0)
        for bar, lbl, v in zip(bars, labels, values):
            is_hi = not highlight or lbl in highlight
            ax.text(
                bar.get_width() + max_v * 0.025,
                bar.get_y() + bar.get_height() / 2,
                _fmt(v),
                va="center",
                ha="left",
                fontsize=10.5,
                fontweight="bold" if is_hi else "normal",
                color=theme.ink if is_hi else theme.muted,
            )

    elif chart_type == "bar":
        x = np.arange(len(labels))
        n_series = len(series_list)
        width = min(0.62 / max(n_series, 1), 0.45)
        for idx, ser in enumerate(series_list):
            vals = [float(v) for v in ser["values"]]
            offset = (idx - (n_series - 1) / 2) * (width + 0.04)
            if n_series == 1:
                cols = [
                    theme.accent if (not highlight or lbl in highlight) else theme.series_muted
                    for lbl in labels
                ]
            else:
                cols = palette[idx % len(palette)]
            bars = ax.bar(x + offset, vals, width=width, label=ser.get("name", f"S{idx+1}"), color=cols, zorder=3)
            max_v = max(vals) if vals else 1.0
            for bar, v in zip(bars, vals):
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + max_v * 0.025,
                    _fmt(v),
                    ha="center",
                    va="bottom",
                    fontsize=9.5,
                    color=theme.ink,
                    fontweight="bold",
                )
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=10.5, color=theme.ink)
        ax.yaxis.grid(True, linestyle="-", linewidth=0.7, color=theme.hairline, zorder=0)
        ax.set_axisbelow(True)
        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
        ax.spines["bottom"].set_color(theme.hairline)
        ax.tick_params(axis="both", length=0, pad=8, colors=theme.muted)
        if n_series > 1:
            ax.legend(frameon=False, loc="upper left", ncol=min(n_series, 4), fontsize=9.5)

    elif chart_type in ("line", "area"):
        x = np.arange(len(labels))
        for idx, ser in enumerate(series_list):
            vals = [float(v) for v in ser["values"]]
            col = palette[idx % len(palette)]
            ax.plot(
                x,
                vals,
                marker="o",
                markersize=6,
                linewidth=2.4,
                color=col,
                label=ser.get("name", f"S{idx+1}"),
                zorder=4,
            )
            if chart_type == "area" and idx == 0:
                ax.fill_between(x, vals, alpha=0.14, color=col, zorder=2)
            for xi, v in zip(x, vals):
                ax.annotate(
                    _fmt(v),
                    (xi, v),
                    textcoords="offset points",
                    xytext=(0, 9),
                    ha="center",
                    fontsize=9.2,
                    color=theme.ink,
                    fontweight="bold" if idx == 0 else "normal",
                )
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=10.5, color=theme.ink)
        ax.yaxis.grid(True, linestyle="-", linewidth=0.7, color=theme.hairline, zorder=0)
        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
        ax.spines["bottom"].set_color(theme.hairline)
        ax.tick_params(axis="both", length=0, pad=8, colors=theme.muted)
        if len(series_list) > 1:
            ax.legend(frameon=False, loc="upper left", ncol=min(len(series_list), 4), fontsize=9.5)

    elif chart_type == "donut":
        vals = [float(v) for v in series_list[0]["values"]]
        total = sum(vals) or 1.0
        cols = [
            theme.accent if (lbl in highlight) else palette[(i + 1) % len(palette)]
            for i, lbl in enumerate(labels)
        ]
        if not highlight:
            cols = [palette[i % len(palette)] for i in range(len(labels))]
        wedges, _ = ax.pie(
            vals,
            startangle=90,
            counterclock=False,
            colors=cols,
            wedgeprops={"width": 0.36, "edgecolor": bg, "linewidth": 2.5},
        )
        ax.text(0, 0.06, _fmt(total), ha="center", va="center", fontsize=18, fontweight="bold", color=theme.ink)
        ax.text(0, -0.14, series_list[0].get("name", "总计"), ha="center", va="center", fontsize=10, color=theme.muted)
        legend_labels = [f"{lbl}  {_fmt(v)} ({v / total * 100:.1f}%)" for lbl, v in zip(labels, vals)]
        ax.legend(
            wedges,
            legend_labels,
            frameon=False,
            loc="center left",
            bbox_to_anchor=(0.95, 0.5),
            fontsize=10,
            labelcolor=theme.ink,
        )
    elif chart_type == "waterfall":
        vals = [float(v) for v in series_list[0]["values"]]
        totals = set(str(x) for x in spec.get("totals", []))
        x = np.arange(len(labels))
        running = 0.0
        bottoms: List[float] = []
        heights: List[float] = []
        colors: List[str] = []
        tops: List[float] = []
        for idx, (lbl, v) in enumerate(zip(labels, vals)):
            is_total = (idx == 0) or (idx == len(labels) - 1 and not totals) or (lbl in totals)
            if is_total:
                if idx == 0:
                    running = v
                bottoms.append(0.0)
                heights.append(running if (idx == len(labels) - 1 and v == 0) else v)
                tops.append(heights[-1])
                colors.append(theme.ink)
                running = heights[-1]
            else:
                start = running
                end = running + v
                bottoms.append(min(start, end))
                heights.append(abs(v))
                tops.append(end)
                colors.append(theme.secondary if v >= 0 else theme.accent)
                running = end
        bars = ax.bar(x, heights, bottom=bottoms, width=0.52, color=colors, zorder=3)
        max_top = max(max(tops), 1.0)
        min_bot = min(min(bottoms), 0.0)
        span = max(max_top - min_bot, 1.0)
        for i in range(len(labels) - 1):
            ax.plot([x[i] + 0.26, x[i + 1] - 0.26], [tops[i], tops[i]], linestyle="--", linewidth=0.9, color=theme.subtle, zorder=2)
        for idx, (bar, lbl, v) in enumerate(zip(bars, labels, vals)):
            is_total = (idx == 0) or (idx == len(labels) - 1 and not totals) or (lbl in totals)
            txt = _fmt(heights[idx]) if is_total else (("+" if v > 0 else "") + _fmt(v))
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bottoms[idx] + heights[idx] + span * 0.025,
                txt,
                ha="center",
                va="bottom",
                fontsize=9.5,
                fontweight="bold",
                color=theme.ink,
            )
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=10, color=theme.ink)
        ax.set_ylim(min_bot, max_top + span * 0.16)
        ax.yaxis.grid(True, linestyle="-", linewidth=0.7, color=theme.hairline, zorder=0)
        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
        ax.spines["bottom"].set_color(theme.hairline)
        ax.tick_params(axis="both", length=0, pad=8, colors=theme.muted)

    else:
        raise ValueError(f"Unsupported chart type: {chart_type}")

    # Editorial left-aligned masthead title + subtitle + hairline rule
    top_margin = 0.80 if subtitle else 0.85
    fig.subplots_adjust(left=0.22 if chart_type == "hbar" else 0.09, right=0.95 if chart_type != "donut" else 0.65, top=top_margin, bottom=0.13)

    if title:
        fig.text(0.05, 0.935, title, fontsize=15.5, fontweight="bold", color=theme.ink, ha="left", va="top")
    if subtitle:
        fig.text(0.05, 0.875, subtitle, fontsize=10.5, color=theme.muted, ha="left", va="top")
    if source:
        fig.text(0.05, 0.035, source, fontsize=8.8, color=theme.subtle, ha="left", va="bottom")

    fig.savefig(out, dpi=300, facecolor=bg)
    plt.close(fig)
    return out
