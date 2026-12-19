"""Executive Word (.docx) report generator with modern editorial typography."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any, Dict, List

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from .charts import render_editorial_chart
from .themes import detect_cjk_font, get_theme, hex_to_rgb


def _rgb(hex_color: str) -> RGBColor:
    r, g, b = hex_to_rgb(hex_color)
    return RGBColor(r, g, b)


def _set_cell_border(cell: Any, top: str = "", bottom: str = "") -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("left", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "none")
        tcBorders.append(el)
    for side, spec in (("top", top), ("bottom", bottom)):
        el = OxmlElement(f"w:{side}")
        if spec:
            sz, col = spec.split(":")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), sz)
            el.set(qn("w:color"), col.lstrip("#"))
        else:
            el.set(qn("w:val"), "none")
        tcBorders.append(el)
    tcPr.append(tcBorders)


def _set_cell_shading(cell: Any, fill_hex: str) -> None:
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill_hex.lstrip("#"))
    cell._tc.get_or_add_tcPr().append(shd)


def _apply_font(run: Any, font_name: str, size_pt: float, color_hex: str, bold: bool = False) -> None:
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = _rgb(color_hex)


def generate_executive_docx(
    output_path: str | Path,
    title: str,
    subtitle: str,
    executive_summary: str,
    sections: List[Dict[str, Any]],
    theme_name: str = "editorial_ink",
    author: str = "Editorial Doc MCP",
) -> Path:
    theme = get_theme(theme_name)
    font = detect_cjk_font()
    doc = Document()

    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.95)
        sec.right_margin = Inches(0.95)

    # Masthead
    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_after = Pt(4)
    _apply_font(p_meta.add_run(author.upper()), font, 9, theme.accent, bold=True)

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(6)
    _apply_font(p_title.add_run(title), font, 22, theme.ink, bold=True)

    if subtitle:
        p_sub = doc.add_paragraph()
        p_sub.paragraph_format.space_after = Pt(14)
        _apply_font(p_sub.add_run(subtitle), font, 11.5, theme.muted)

    # Executive summary callout box (single cell with left accent bar)
    if executive_summary:
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        _set_cell_shading(cell, theme.surface)
        tcPr = cell._tc.get_or_add_tcPr()
        borders = OxmlElement("w:tcBorders")
        left = OxmlElement("w:left")
        left.set(qn("w:val"), "single")
        left.set(qn("w:sz"), "24")
        left.set(qn("w:color"), theme.accent.lstrip("#"))
        borders.append(left)
        for s in ("top", "right", "bottom"):
            el = OxmlElement(f"w:{s}")
            el.set(qn("w:val"), "none")
            borders.append(el)
        tcPr.append(borders)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        _apply_font(p.add_run("核心摘要  "), font, 10.5, theme.accent, bold=True)
        _apply_font(p.add_run(executive_summary), font, 10.5, theme.ink)
        doc.add_paragraph().paragraph_format.space_after = Pt(6)

    with tempfile.TemporaryDirectory() as tmpdir:
        for idx, sec in enumerate(sections, start=1):
            p_h = doc.add_paragraph()
            p_h.paragraph_format.space_before = Pt(14)
            p_h.paragraph_format.space_after = Pt(6)
            _apply_font(p_h.add_run(f"{idx:02d}  {sec.get('heading', '')}"), font, 14, theme.ink, bold=True)

            for para in sec.get("paragraphs", []):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.line_spacing = 1.35
                _apply_font(p.add_run(str(para)), font, 10.5, theme.ink)

            for b in sec.get("bullets", []):
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.2)
                p.paragraph_format.space_after = Pt(4)
                _apply_font(p.add_run("—  "), font, 10.5, theme.accent, bold=True)
                _apply_font(p.add_run(str(b)), font, 10.5, theme.ink)

            table_spec = sec.get("table")
            if table_spec and table_spec.get("headers") and table_spec.get("rows"):
                headers = table_spec["headers"]
                rows = table_spec["rows"]
                t = doc.add_table(rows=1 + len(rows), cols=len(headers))
                t.alignment = WD_TABLE_ALIGNMENT.CENTER
                for c_i, h_text in enumerate(headers):
                    cell = t.cell(0, c_i)
                    _set_cell_border(cell, top=f"12:{theme.ink}", bottom=f"6:{theme.ink}")
                    _set_cell_shading(cell, theme.surface)
                    p = cell.paragraphs[0]
                    _apply_font(p.add_run(str(h_text)), font, 9.5, theme.ink, bold=True)
                for r_i, r_vals in enumerate(rows, start=1):
                    is_last = r_i == len(rows)
                    for c_i, val in enumerate(r_vals):
                        cell = t.cell(r_i, c_i)
                        _set_cell_border(
                            cell,
                            bottom=f"12:{theme.ink}" if is_last else f"4:{theme.hairline}",
                        )
                        p = cell.paragraphs[0]
                        _apply_font(p.add_run(str(val)), font, 9.5, theme.ink)
                doc.add_paragraph().paragraph_format.space_after = Pt(4)

            if sec.get("chart"):
                cpath = Path(tmpdir) / f"doc_chart_{idx}.png"
                render_editorial_chart(cpath, sec["chart"], theme_name=theme_name)
                doc.add_picture(str(cpath), width=Inches(6.2))

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))
    return out
