"""Core document & chart generation API decoupled from MCP transport."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from .charts import render_editorial_chart as _render_chart
from .deck import generate_editorial_pptx as _gen_pptx
from .document import generate_executive_docx as _gen_docx
from .spreadsheet import generate_formula_xlsx as _gen_xlsx


def render_editorial_chart(
    output_path: str,
    chart_json: str,
    theme: str = "editorial_ink",
    bg_color: str = "",
) -> str:
    """Render a 300 DPI magazine-grade PNG chart (hbar, bar, line, area, donut) with CJK auto-fonts."""
    spec = json.loads(chart_json)
    out = _render_chart(output_path, spec, theme_name=theme, bg_color=bg_color)
    return json.dumps({"status": "ok", "path": str(out.resolve()), "theme": theme}, ensure_ascii=False)


def generate_editorial_pptx(
    output_path: str,
    title: str,
    slides_json: str,
    subtitle: str = "",
    presenter: str = "Editorial Doc MCP",
    theme: str = "editorial_ink",
    cover_image: str = "",
) -> str:
    """Generate a 16:9 modern editorial PowerPoint deck (.pptx) with zero purple AI-slop."""
    slides = json.loads(slides_json)
    out = _gen_pptx(
        output_path=output_path,
        title=title,
        subtitle=subtitle,
        presenter=presenter,
        slides=slides,
        theme_name=theme,
        cover_image=cover_image,
    )
    return json.dumps({"status": "ok", "path": str(out.resolve()), "slides": len(slides) + 1}, ensure_ascii=False)


def generate_executive_docx(
    output_path: str,
    title: str,
    sections_json: str,
    subtitle: str = "",
    executive_summary: str = "",
    theme: str = "editorial_ink",
    author: str = "Editorial Doc MCP",
) -> str:
    """Generate an executive Word (.docx) report with three-line tables, callouts, and 300 DPI charts."""
    sections = json.loads(sections_json)
    out = _gen_docx(
        output_path=output_path,
        title=title,
        subtitle=subtitle,
        executive_summary=executive_summary,
        sections=sections,
        theme_name=theme,
        author=author,
    )
    return json.dumps({"status": "ok", "path": str(out.resolve())}, ensure_ascii=False)


def generate_formula_xlsx(
    output_path: str,
    title: str,
    sheets_json: str,
    theme: str = "editorial_ink",
) -> str:
    """Generate a multi-sheet styled Excel (.xlsx) workbook with live SUM formulas and native charts."""
    sheets = json.loads(sheets_json)
    out = _gen_xlsx(output_path=output_path, title=title, sheets=sheets, theme_name=theme)
    return json.dumps({"status": "ok", "path": str(out.resolve()), "sheets": len(sheets)}, ensure_ascii=False)


def generate_yearend_suite(output_dir: str, base_name: str, spec_json: str) -> str:
    """Generate synchronized PPTX + DOCX + XLSX + 300 DPI chart PNG from a single unified JSON spec."""
    spec: Dict[str, Any] = json.loads(spec_json)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    theme = str(spec.get("theme", "editorial_ink"))
    title = str(spec.get("title", base_name))
    subtitle = str(spec.get("subtitle", ""))
    presenter = str(spec.get("presenter", "Editorial Doc MCP"))

    outputs: Dict[str, str] = {}
    if spec.get("slides"):
        outputs["pptx"] = str(
            _gen_pptx(out_dir / f"{base_name}.pptx", title, subtitle, presenter, spec["slides"], theme_name=theme).resolve()
        )
    if spec.get("sections"):
        outputs["docx"] = str(
            _gen_docx(
                out_dir / f"{base_name}.docx",
                title,
                subtitle,
                str(spec.get("executive_summary", "")),
                spec["sections"],
                theme_name=theme,
                author=presenter,
            ).resolve()
        )
    if spec.get("sheets"):
        outputs["xlsx"] = str(
            _gen_xlsx(out_dir / f"{base_name}.xlsx", title, spec["sheets"], theme_name=theme).resolve()
        )
    if spec.get("hero_chart"):
        outputs["chart_png"] = str(
            _render_chart(out_dir / f"{base_name}_chart.png", spec["hero_chart"], theme_name=theme).resolve()
        )
    return json.dumps({"status": "ok", "theme": theme, "outputs": outputs}, ensure_ascii=False)


def run_demo(output_dir: str = "./demo_output") -> Dict[str, str]:
    """Generate a complete verified sample suite for quick local verification."""
    spec = {
        "theme": "editorial_ink",
        "title": "2026 年度核心业务增长与效能复盘",
        "subtitle": "出版级零 AI 味中文文档自动生成示例 · Editorial Doc MCP",
        "presenter": "研发与数据效能中心",
        "executive_summary": "2026 全年核心系统交付周期缩短 42%，自动化覆盖率提升至 89.4%，单位算力产出同比提升 2.3 倍。",
        "hero_chart": {
            "type": "hbar",
            "title": "2026 各季度项目按期交付率对比",
            "subtitle": "Q4 引入自动化校验流水线后达到全年峰值（单位：%）",
            "source": "数据来源：内部工程效能看板（2026.01–2026.12）",
            "unit": "%",
            "highlight": ["Q4 冲刺期"],
            "labels": ["Q1 启动期", "Q2 扩展期", "Q3 优化期", "Q4 冲刺期"],
            "series": [{"name": "按期交付率", "values": [76.2, 82.5, 88.1, 95.8]}],
        },
        "slides": [
            {
                "layout": "kpi",
                "category": "EXECUTIVE SUMMARY",
                "title": "2026 全年核心交付指标一览",
                "kpis": [
                    {"label": "年度营收贡献", "value": "¥1,280万", "note": "同比去年增长 +34.6%"},
                    {"label": "按期交付率", "value": "95.8%", "note": "Q4 创全年历史新高"},
                    {"label": "自动化覆盖", "value": "89.4%", "note": "节省人工 4,200 小时"},
                    {"label": "线上零 P0 故障", "value": "365天", "note": "全年 SLA 99.98%"},
                ],
            },
            {
                "layout": "chart",
                "category": "PERFORMANCE",
                "title": "交付效率逐季跃升至 95.8%",
                "takeaway": "自动化流水线与标准化评审使返工率下降 61%。",
                "bullets": [
                    "Q1–Q2 完成核心模块解耦与统一数据口径",
                    "Q3 上线全链路自动化回归测试与性能门禁",
                    "Q4 高峰期并发项目数翻倍但零延期交付",
                ],
                "chart": {
                    "type": "hbar",
                    "title": "各季度按期交付率",
                    "unit": "%",
                    "highlight": ["Q4 冲刺期"],
                    "labels": ["Q1 启动期", "Q2 扩展期", "Q3 优化期", "Q4 冲刺期"],
                    "series": [{"name": "交付率", "values": [76.2, 82.5, 88.1, 95.8]}],
                },
            },
            {
                "layout": "two_column",
                "category": "ROADMAP",
                "title": "2026 关键突破与 2027 战略重点",
                "left_title": "2026 已落地成果",
                "left_items": [
                    "统一出版级报表流水线，汇报准备耗时由 2 天降至 30 分钟",
                    "核心服务响应 P99 从 620ms 优化至 145ms",
                    "建立跨团队指标词典，消除口径冲突",
                ],
                "right_title": "2027 核心增量目标",
                "right_items": [
                    "推进全员 AI 协同工作流，目标人效再提升 40%",
                    "建设自动化成本观测与弹性扩缩容体系",
                    "拓展 3 个高毛利标准化行业解决方案",
                ],
            },
        ],
        "sections": [
            {
                "heading": "年度核心指标复盘",
                "paragraphs": ["本年度通过架构收敛与工程自动化，实现了交付速度与质量的双重跃升。"],
                "table": {
                    "headers": ["季度", "上线项目数", "按期交付率(%)", "自动化覆盖(%)"],
                    "rows": [
                        ["Q1", 12, 76.2, 61.0],
                        ["Q2", 16, 82.5, 72.4],
                        ["Q3", 19, 88.1, 81.5],
                        ["Q4", 24, 95.8, 89.4],
                    ],
                },
                "chart": {
                    "type": "line",
                    "title": "全年自动化覆盖率趋势",
                    "unit": "%",
                    "labels": ["Q1", "Q2", "Q3", "Q4"],
                    "series": [{"name": "自动化率", "values": [61.0, 72.4, 81.5, 89.4]}],
                },
            }
        ],
        "sheets": [
            {
                "name": "年度KPI汇总",
                "title": "2026 季度核心交付台账",
                "headers": ["季度", "上线项目数", "节省人时(h)", "按期交付率(%)"],
                "rows": [
                    ["Q1", 12, 680, 76.2],
                    ["Q2", 16, 940, 82.5],
                    ["Q3", 19, 1180, 88.1],
                    ["Q4", 24, 1400, 95.8],
                ],
                "add_summary_row": True,
                "include_chart": True,
            }
        ],
    }
    res = json.loads(generate_yearend_suite(output_dir, "2026_editorial_demo", json.dumps(spec, ensure_ascii=False)))
    return res["outputs"]
