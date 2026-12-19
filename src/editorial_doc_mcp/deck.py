"""16:9 modern editorial PowerPoint (.pptx) generator."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any, Dict, List

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from .charts import render_editorial_chart
from .themes import detect_cjk_font, get_theme, hex_to_rgb


def _rgb(hex_color: str) -> RGBColor:
    r, g, b = hex_to_rgb(hex_color)
    return RGBColor(r, g, b)


def _set_bg(slide: Any, hex_color: str) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = _rgb(hex_color)


def _add_rect(slide: Any, x: float, y: float, w: float, h: float, fill_hex: str) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = _rgb(fill_hex)
    shape.line.fill.background()


def _add_text(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    font_name: str,
    size_pt: float,
    color_hex: str,
    bold: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
) -> Any:
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = _rgb(color_hex)
    return box


def generate_editorial_pptx(
    output_path: str | Path,
    title: str,
    subtitle: str,
    presenter: str,
    slides: List[Dict[str, Any]],
    theme_name: str = "editorial_ink",
    cover_image: str = "",
) -> Path:
    theme = get_theme(theme_name)
    font = detect_cjk_font()
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1. Cover slide
    s0 = prs.slides.add_slide(blank)
    _set_bg(s0, theme.canvas)
    _add_rect(s0, 0.85, 1.35, 0.9, 0.06, theme.accent)
    _add_text(s0, 0.85, 1.65, 7.6 if cover_image else 11.4, 1.8, title, font, 38, theme.ink, bold=True)
    if subtitle:
        _add_text(s0, 0.85, 3.6, 7.4 if cover_image else 10.6, 1.2, subtitle, font, 17, theme.muted)
    _add_rect(s0, 0.85, 6.25, 11.6, 0.015, theme.hairline)
    _add_text(s0, 0.85, 6.45, 8.0, 0.4, presenter or "Editorial Doc MCP", font, 12, theme.subtle)
    if cover_image and Path(cover_image).exists():
        s0.shapes.add_picture(str(cover_image), Inches(8.8), Inches(1.2), width=Inches(3.8))

    with tempfile.TemporaryDirectory() as tmpdir:
        for idx, spec in enumerate(slides, start=1):
            layout = str(spec.get("layout", "bullets")).lower().strip()
            slide = prs.slides.add_slide(blank)

            if layout == "section":
                _set_bg(slide, theme.dark_band)
                num = str(spec.get("number", f"{idx:02d}"))
                _add_text(slide, 0.9, 1.6, 3.0, 1.1, num, font, 52, theme.accent, bold=True)
                _add_text(slide, 0.9, 2.8, 11.2, 1.3, str(spec.get("title", "")), font, 34, theme.on_dark, bold=True)
                if spec.get("subtitle"):
                    _add_text(slide, 0.9, 4.25, 10.4, 1.0, str(spec["subtitle"]), font, 16, "#B0AEA5")
                continue

            _set_bg(slide, theme.canvas)
            cat = str(spec.get("category", "")).upper()
            if cat:
                _add_text(slide, 0.85, 0.45, 5.0, 0.3, cat, font, 10, theme.accent, bold=True)
            _add_text(slide, 0.85, 0.78, 11.5, 0.75, str(spec.get("title", "")), font, 26, theme.ink, bold=True)
            _add_rect(slide, 0.85, 1.56, 11.63, 0.015, theme.hairline)

            # Footer page number
            _add_text(slide, 11.6, 6.95, 0.9, 0.3, f"{idx + 1:02d}", font, 10, theme.subtle, align=PP_ALIGN.RIGHT)
            _add_text(slide, 0.85, 6.95, 7.0, 0.3, title, font, 9.5, theme.subtle)

            if layout == "kpi":
                kpis = spec.get("kpis", [])[:4]
                n = max(len(kpis), 1)
                col_w = 11.63 / n
                for k_i, item in enumerate(kpis):
                    x = 0.85 + k_i * col_w
                    if k_i > 0:
                        _add_rect(slide, x - 0.18, 2.25, 0.015, 3.4, theme.hairline)
                    _add_text(slide, x, 2.35, col_w - 0.35, 0.45, str(item.get("label", "")), font, 13, theme.muted, bold=True)
                    _add_text(slide, x, 2.95, col_w - 0.35, 1.2, str(item.get("value", "")), font, 40, theme.accent if k_i == 0 else theme.ink, bold=True)
                    _add_text(slide, x, 4.35, col_w - 0.35, 1.3, str(item.get("note", "")), font, 12.5, theme.muted)

            elif layout == "two_column":
                _add_text(slide, 0.85, 1.9, 5.5, 0.45, str(spec.get("left_title", "")), font, 16, theme.ink, bold=True)
                _add_rect(slide, 0.85, 2.4, 5.4, 0.03, theme.ink)
                _add_text(slide, 6.95, 1.9, 5.5, 0.45, str(spec.get("right_title", "")), font, 16, theme.accent, bold=True)
                _add_rect(slide, 6.95, 2.4, 5.5, 0.03, theme.accent)

                for col_x, key in ((0.85, "left_items"), (6.95, "right_items")):
                    y = 2.65
                    for bullet in spec.get(key, [])[:6]:
                        _add_text(slide, col_x, y, 5.45, 0.65, f"—  {bullet}", font, 13.5, theme.ink)
                        y += 0.68

            elif layout == "chart":
                chart_spec = spec.get("chart", {})
                if chart_spec:
                    cpath = Path(tmpdir) / f"chart_{idx}.png"
                    render_editorial_chart(cpath, chart_spec, theme_name=theme_name, bg_color=theme.canvas)
                    slide.shapes.add_picture(str(cpath), Inches(0.75), Inches(1.8), width=Inches(7.7))
                takeaway = str(spec.get("takeaway", ""))
                if takeaway:
                    _add_rect(slide, 8.75, 1.95, 0.06, 0.9, theme.accent)
                    _add_text(slide, 8.98, 1.95, 3.5, 1.15, takeaway, font, 14.5, theme.ink, bold=True)
                y = 3.35
                for b in spec.get("bullets", [])[:5]:
                    _add_text(slide, 8.8, y, 3.7, 0.65, f"·  {b}", font, 12.5, theme.muted)
                    y += 0.68

            else:  # bullets
                if spec.get("subtitle"):
                    _add_text(slide, 0.85, 1.82, 11.4, 0.55, str(spec["subtitle"]), font, 15, theme.muted)
                bullets = spec.get("bullets", [])
                start_y = 2.55 if spec.get("subtitle") else 2.05
                if len(bullets) <= 5:
                    y = start_y
                    for b in bullets:
                        _add_rect(slide, 0.85, y + 0.14, 0.12, 0.12, theme.accent)
                        _add_text(slide, 1.15, y, 11.2, 0.72, str(b), font, 15, theme.ink)
                        y += 0.82
                else:
                    half = (len(bullets) + 1) // 2
                    for col_idx, chunk in enumerate((bullets[:half], bullets[half:])):
                        x = 0.85 + col_idx * 6.0
                        y = start_y
                        for b in chunk:
                            _add_rect(slide, x, y + 0.12, 0.1, 0.1, theme.accent)
                            _add_text(slide, x + 0.25, y, 5.4, 0.68, str(b), font, 13.5, theme.ink)
                            y += 0.76

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return out
