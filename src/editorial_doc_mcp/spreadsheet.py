"""Formula-driven Excel (.xlsx) workbook generator with editorial styling."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from .themes import detect_cjk_font, get_theme


def generate_formula_xlsx(
    output_path: str | Path,
    title: str,
    sheets: List[Dict[str, Any]],
    theme_name: str = "editorial_ink",
) -> Path:
    """Create a multi-sheet styled Excel workbook with live formulas and native chart."""
    theme = get_theme(theme_name)
    font_name = detect_cjk_font()
    wb = Workbook()
    wb.remove(wb.active)

    ink = theme.ink.lstrip("#")
    accent = theme.accent.lstrip("#")
    surface = theme.surface.lstrip("#")
    hairline = theme.hairline.lstrip("#")

    thin = Side(style="thin", color=hairline)
    med_ink = Side(style="medium", color=ink)

    for s_spec in sheets:
        ws = wb.create_sheet(title=str(s_spec.get("name", "Sheet1"))[:31])
        ws.views.sheetView[0].showGridLines = True

        headers: List[str] = s_spec.get("headers", [])
        rows: List[List[Any]] = s_spec.get("rows", [])
        add_summary = bool(s_spec.get("add_summary_row", True))

        # Title banner
        ws["A1"] = s_spec.get("title", title)
        ws["A1"].font = Font(name=font_name, size=14, bold=True, color=ink)
        ws.row_dimensions[1].height = 28

        # Header row (row 3)
        header_row = 3
        ws.row_dimensions[header_row].height = 24
        for col_idx, h in enumerate(headers, start=1):
            c = ws.cell(row=header_row, column=col_idx, value=h)
            c.font = Font(name=font_name, size=10.5, bold=True, color=ink)
            c.fill = PatternFill("solid", fgColor=surface)
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.border = Border(top=med_ink, bottom=med_ink)

        # Data rows
        data_start = 4
        for r_offset, row in enumerate(rows):
            r_num = data_start + r_offset
            ws.row_dimensions[r_num].height = 22
            for c_idx, val in enumerate(row, start=1):
                c = ws.cell(row=r_num, column=c_idx, value=val)
                c.font = Font(name=font_name, size=10, color=ink)
                c.border = Border(bottom=thin)
                if isinstance(val, (int, float)) or (isinstance(val, str) and val.startswith("=")):
                    c.alignment = Alignment(horizontal="right", vertical="center")
                    if isinstance(val, float):
                        c.number_format = "#,##0.00"
                    elif isinstance(val, int):
                        c.number_format = "#,##0"
                else:
                    c.alignment = Alignment(horizontal="left", vertical="center")

        data_end = data_start + len(rows) - 1

        # Live Excel SUM summary row for numeric columns
        if add_summary and rows:
            sum_row = data_end + 1
            ws.row_dimensions[sum_row].height = 24
            ws.cell(row=sum_row, column=1, value="合计 / Summary").font = Font(name=font_name, size=10.5, bold=True, color=accent)
            ws.cell(row=sum_row, column=1).border = Border(top=thin, bottom=med_ink)
            ws.cell(row=sum_row, column=1).fill = PatternFill("solid", fgColor=surface)
            for c_idx in range(2, len(headers) + 1):
                col_letter = get_column_letter(c_idx)
                sample_vals = [r[c_idx - 1] for r in rows if c_idx - 1 < len(r)]
                numeric = any(isinstance(v, (int, float)) for v in sample_vals)
                cell = ws.cell(row=sum_row, column=c_idx)
                cell.border = Border(top=thin, bottom=med_ink)
                cell.fill = PatternFill("solid", fgColor=surface)
                if numeric:
                    cell.value = f"=SUM({col_letter}{data_start}:{col_letter}{data_end})"
                    cell.font = Font(name=font_name, size=10.5, bold=True, color=accent)
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                    cell.number_format = "#,##0.##"

        # Auto column widths
        for c_idx in range(1, len(headers) + 1):
            col_letter = get_column_letter(c_idx)
            max_len = len(str(headers[c_idx - 1]))
            for r in rows:
                if c_idx - 1 < len(r):
                    max_len = max(max_len, len(str(r[c_idx - 1])))
            ws.column_dimensions[col_letter].width = min(max(max_len * 1.55 + 4, 14), 38)

        ws.freeze_panes = "A4"

        # Optional embedded native Excel BarChart
        if s_spec.get("include_chart", True) and rows and len(headers) >= 2:
            numeric_cols = [
                c_i for c_i in range(2, len(headers) + 1)
                if any(isinstance(r[c_i - 1], (int, float)) for r in rows if c_i - 1 < len(r))
            ]
            if numeric_cols:
                chart = BarChart()
                chart.title = s_spec.get("chart_title", f"{s_spec.get('name', '指标')} 对比")
                chart.style = 10
                chart.y_axis.title = ""
                chart.legend.position = "b"
                data_ref = Reference(ws, min_col=numeric_cols[0], max_col=numeric_cols[-1], min_row=header_row, max_row=data_end)
                cats_ref = Reference(ws, min_col=1, min_row=data_start, max_row=data_end)
                chart.add_data(data_ref, titles_from_data=True)
                chart.set_categories(cats_ref)
                chart.width = 16
                chart.height = 9
                ws.add_chart(chart, f"{get_column_letter(len(headers) + 2)}3")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out))
    return out
