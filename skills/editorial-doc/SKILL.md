---
name: editorial-doc
description: Generate publication-grade Chinese/English 300 DPI editorial charts (PNG), 16:9 modern editorial PowerPoint decks (PPTX), executive Word reports (DOCX), and live-formula Excel workbooks (XLSX) via editorial-doc-mcp — zero garbled CJK, zero purple AI-slop.
---

# Editorial Doc Skill (`editorial-doc-mcp`)

Use this skill when generating Chinese/English executive reports, year-end presentations, KPI workbooks, or magazine-quality 300 DPI data charts.

## Design Standards

- **Never** use default Matplotlib gray frames or neon purple/cyan dark gradients.
- Pick one of the 4 curated palettes:
  - `editorial_ink` (default): warm ivory `#FAF9F5`, charcoal `#141413`, terracotta focus `#C2410C`
  - `swiss_slate`: clean white `#FFFFFF`, deep slate `#111827`, restrained cobalt `#1D4ED8`
  - `forest_paper`: parchment `#F8F9F6`, deep pine `#133A2E`, amber accent `#B45309` (ideal for EHS / ESG / manufacturing)
  - `terracotta_press`: warm sand `#FBF8F3`, ink `#1C1917`, clay `#9A3412`

## Quick Zero-Install Usage (`uvx`)

```bash
uvx --from git+https://github.com/taibaosen/editorial-doc-mcp.git editorial-doc-mcp --demo --out ./demo_output
```

## MCP Configuration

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

## Available MCP Tools

1. `render_editorial_chart(output_path, chart_json, theme)` — 300 DPI `hbar` / `bar` / `line` / `area` / `donut` with automatic CJK font discovery and single-color focus highlight.
2. `generate_editorial_pptx(output_path, title, slides_json, subtitle, presenter, theme)` — 16:9 decks with `section`, `kpi`, `two_column`, `chart`, and `bullets` layouts.
3. `generate_executive_docx(output_path, title, sections_json, subtitle, executive_summary, theme)` — executive Word reports with three-line tables and embedded 300 DPI figures.
4. `generate_formula_xlsx(output_path, title, sheets_json, theme)` — styled Excel workbooks with live `=SUM(...)` summary rows and native charts.
5. `generate_yearend_suite(output_dir, base_name, spec_json)` — single JSON spec outputting synchronized PPTX + DOCX + XLSX + PNG.
