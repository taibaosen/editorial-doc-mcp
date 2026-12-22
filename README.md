# Editorial Doc MCP (`editorial-doc-mcp`)

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-taibaosen-editorial-doc-mcp-4910a50a/badge.svg)](https://www.tensorblock.co/mcp/servers/github-taibaosen-editorial-doc-mcp-4910a50a)
[![taibaosen/editorial-doc-mcp MCP server](https://glama.ai/mcp/servers/taibaosen/editorial-doc-mcp/badges/score.svg)](https://glama.ai/mcp/servers/taibaosen/editorial-doc-mcp)

**Publication-grade Chinese/English 300 DPI charts, 16:9 widescreen PowerPoint decks, executive Word reports, and formula-driven Excel workbooks via MCP & CLI — zero garbled CJK, zero purple AI-slop.**

[![CI](https://github.com/taibaosen/editorial-doc-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/taibaosen/editorial-doc-mcp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-141413.svg)](LICENSE)
[![Live Web Studio](https://img.shields.io/badge/Live%20Web%20Studio-Try%20Free-C2410C.svg)](https://taibaosen.github.io/editorial-doc-mcp/)
[![Sponsor on Afdian](https://img.shields.io/badge/Pro%20Pack%20%26%20Sponsor-%E7%88%B1%E5%8F%91%E7%94%B5-946CE6.svg)](https://ifdian.net/a/taibaosen)

[Online Web Studio (Zero-Login)](https://taibaosen.github.io/editorial-doc-mcp/) · [EHS 安全环保年终版工作台](https://taibaosen.github.io/ehs-yearend-studio/) · [2026 年终高定 Pro 交付包（爱发电）](https://ifdian.net/a/taibaosen)

---

![Editorial Doc Studio Web Preview](docs/assets/studio_preview.png)

![Editorial Doc MCP 300 DPI Output](docs/assets/demo/2026_editorial_demo_chart.png)

## Why `editorial-doc-mcp`?

Default LLM-generated Office files suffer from three persistent failures: garbled Chinese/CJK boxes in Matplotlib, loud purple neon gradients on heavy dark boxes, and static hardcoded Excel numbers without formulas.

`editorial-doc-mcp` fixes all three with deterministic editorial design systems:

- **4 Magazine-Grade Color Systems**: `editorial_ink` (warm ivory `#FAF9F5` + charcoal `#141413` + terracotta `#C2410C`), `swiss_slate`, `forest_paper`, and `terracotta_press`.
- **Automatic Cross-Platform CJK Font Discovery**: Auto-resolves `Microsoft YaHei`, `PingFang SC`, `Noto Sans CJK SC`, `Source Han Sans SC`, and `WenQuanYi Zen Hei` across Windows, macOS, and Linux.
- **Zero-Crash MCP Stdio Transport**: Works with FastMCP when present and includes a rock-solid zero-dependency JSON-RPC 2.0 MCP stdio fallback immune to Pydantic version drift.
- **One JSON Spec -> 4 Synchronized Formats**: Output `.pptx`, `.docx`, `.xlsx` (with live `=SUM()` formulas & native charts), and 300 DPI `.png` charts in a single tool call.

---

## Quick Start

### 1. Run Zero-Install via `uvx` (Recommended), Install as Agent Skill, or Install via `pip`

```bash
# Zero-install instant demo via uvx
uvx --from git+https://github.com/taibaosen/editorial-doc-mcp.git editorial-doc-mcp --demo --out ./demo_output

# Install as Agent Skill (Claude Code / Codex / Cursor / Antigravity)
npx skills add taibaosen/editorial-doc-mcp

# Or install into your Python environment
pip install git+https://github.com/taibaosen/editorial-doc-mcp.git
```

### 2. Run the 4-Format Local Demo

```bash
editorial-doc-mcp --demo --out ./demo_output
```

This generates:
- `2026_editorial_demo.pptx` (16:9 modern editorial deck)
- `2026_editorial_demo.docx` (executive Word report with three-line tables & embedded charts)
- `2026_editorial_demo.xlsx` (styled Excel workbook with live `=SUM(...)` formulas & native chart)
- `2026_editorial_demo_chart.png` (300 DPI publication PNG chart)

### 3. Configure in Claude Desktop / Cursor / Antigravity / Cline

```json
{
  "mcpServers": {
    "editorial-doc-mcp": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/taibaosen/editorial-doc-mcp.git", "editorial-doc-mcp"]
    }
  }
}
```

---

## Exposed MCP Tools

| Tool | Description |
| :--- | :--- |
| `render_editorial_chart` | Render standalone 300 DPI PNG charts (`hbar`, `bar`, `line`, `area`, `donut`, `waterfall`) with single-color focus highlighting, bridge connectors, and source footnotes. |
| `generate_editorial_pptx` | Build 16:9 widescreen decks with 5 clean layouts (`section`, `kpi`, `two_column`, `chart`, `bullets`) and generous whitespace. |
| `generate_executive_docx` | Build Word reports with editorial mastheads, left-bar executive callouts, academic three-line tables, and 300 DPI figures. |
| `generate_formula_xlsx` | Build styled multi-sheet Excel workbooks with frozen headers, auto column widths, live `=SUM()` summary rows, and native Excel bar charts. |
| `generate_yearend_suite` | Single-source publishing: pass one unified JSON spec to synchronously generate PPTX + DOCX + XLSX + PNG. |

---

## Free Online Studio (Zero Backend)

Try the live browser edition with zero installation or login — all exports run locally in your browser (including interactive Waterfall Bridges, 300 DPI PNG, 16:9 PPTX, and live-formula Excel):

👉 **[https://taibaosen.github.io/editorial-doc-mcp/](https://taibaosen.github.io/editorial-doc-mcp/)**

## Inspect Online on Glama MCP Directory

You can explore `editorial-doc-mcp` on the [Glama MCP Server Directory](https://glama.ai/mcp/servers/taibaosen/editorial-doc-mcp) before installing it locally:

- Browse all 5 exposed MCP tools and review the live quality score
- Test the server online with [Glama MCP Inspector](https://glama.ai/mcp/inspector)

[![taibaosen/editorial-doc-mcp MCP server](https://glama.ai/mcp/servers/taibaosen/editorial-doc-mcp/badges/score.svg)](https://glama.ai/mcp/servers/taibaosen/editorial-doc-mcp)

---

## 2026 Year-End Pro Pack & Support / 2026 年终高定 Pro 包与赞助

`editorial-doc-mcp` is **100% open-source under MIT**. If this project saved you hours during 2026 year-end reporting or you want the complete ready-to-present **2026 Year-End Commercial & EHS Pro Deliverable Suite** (20+ slide editable PPTX decks, full Word reports, Typst publication PDFs, formula Excel trackers, 15 industry JSON specs, and priority 1-on-1 customization):

👉 **Support & Unlock on Afdian (爱发电)**: [https://ifdian.net/a/taibaosen](https://ifdian.net/a/taibaosen)

---

## Development & Tests

```bash
pip install -e ".[dev]"
pytest -v
```
