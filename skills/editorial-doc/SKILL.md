---
name: editorial-doc
description: 无 AI 味中文出版级文档与 300 DPI 图表生成技能（联动 editorial-doc-mcp）。当用户需要制作 2026 年终汇报 PPTX、商业/研发 Word 研报、带动态公式 Excel 台账或 300 DPI 杂志级中英文图表（含横向条形、折线、环形、咨询瀑布桥图 waterfall）时激活，彻底告别蓝紫渐变模板与 Matplotlib 中文乱码。
---

# Editorial Doc 中文出版级文档与图表技能 (`editorial-doc-mcp`)

当用户需要产出专业中文/英文商业报告、年终述职 PPT、带公式 Excel 或 300 DPI 杂志级数据图表时使用本技能。

## 审美与排版硬规范（彻底去 AI 味）

- **严禁**使用 Matplotlib 默认灰底边框、刺眼蓝紫霓虹暗黑渐变或满屏圆角灰框卡片。
- 优先选用内置 4 套现代出版色盘：
  - `editorial_ink`（默认）：暖象牙纸白 `#FAF9F5` + 炭黑墨字 `#141413` + 砖红高亮 `#C2410C`
  - `swiss_slate`：极净白 `#FFFFFF` + 深岩炭 `#111827` + 克制藏青 `#1D4ED8`
  - `forest_paper`：温润米白 `#F8F9F6` + 深松墨绿 `#133A2E` + 古铜强调 `#B45309`（EHS / ESG / 制造行业首选）
  - `terracotta_press`：暖沙纸底 `#FBF8F3` + 陶土刊印 `#9A3412`

## 零安装试跑与 MCP 配置

```bash
# 一行零安装运行 4 端示例
uvx --from git+https://github.com/taibaosen/editorial-doc-mcp.git editorial-doc-mcp --demo --out ./demo_output
```

MCP 客户端配置（Claude Code / Cursor / Windsurf / Antigravity）：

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

## 可调用的 5 个 MCP 工具

1. `render_editorial_chart(output_path, chart_json, theme)` — 300 DPI 杂志级图表 PNG（`hbar` / `bar` / `line` / `area` / `donut` / `waterfall` 咨询瀑布桥图），跨平台自动匹配中文字体零乱码。
2. `generate_editorial_pptx(output_path, title, slides_json, subtitle, presenter, theme)` — 16:9 现代编辑部风 PPTX（`section`、`kpi`、`two_column`、`chart`、`bullets`）。
3. `generate_executive_docx(output_path, title, sections_json, subtitle, executive_summary, theme)` — 含三线表、左色条核心摘要与 300 DPI 配图的 Word 报告。
4. `generate_formula_xlsx(output_path, title, sheets_json, theme)` — 带真实 `=SUM(...)` 动态公式与原生图表的 Excel 工作簿。
5. `generate_yearend_suite(output_dir, base_name, spec_json)` — 单份 JSON 同步产出 PPTX + DOCX + XLSX + PNG 四端联动文件。
