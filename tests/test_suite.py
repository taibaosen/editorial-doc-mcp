"""End-to-end automated tests verifying PPTX, DOCX, XLSX, 300 DPI PNG, and MCP JSON-RPC protocol."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from openpyxl import load_workbook
from PIL import Image

from editorial_doc_mcp.core import render_editorial_chart, run_demo
from editorial_doc_mcp.server import handle_jsonrpc_message


def test_render_all_chart_types(tmp_path: Path) -> None:
    for ctype in ("hbar", "bar", "line", "area", "donut", "waterfall"):
        out = tmp_path / f"chart_{ctype}.png"
        vals = [100, 35, -12, 123] if ctype == "waterfall" else [70, 80, 88, 96]
        spec = {
            "type": ctype,
            "title": f"测试图表 {ctype}",
            "subtitle": "副标题校验中文渲染无乱码",
            "source": "来源：pytest",
            "unit": "%" if ctype != "waterfall" else "万",
            "highlight": ["Q4"],
            "labels": ["年初基线", "新增订阅", "成本变化", "年末净值"] if ctype == "waterfall" else ["Q1", "Q2", "Q3", "Q4"],
            "series": [{"name": "达成率", "values": vals}],
        }
        res = json.loads(render_editorial_chart(str(out), json.dumps(spec, ensure_ascii=False), theme="editorial_ink"))
        assert res["status"] == "ok"
        assert out.exists() and out.stat().st_size > 15_000
        with Image.open(out) as im:
            assert im.width >= 2000 and im.height >= 1200


def test_full_yearend_suite(tmp_path: Path) -> None:
    outputs = run_demo(str(tmp_path))
    for key in ("pptx", "docx", "xlsx", "chart_png"):
        p = Path(outputs[key])
        assert p.exists() and p.stat().st_size > 5_000

    with zipfile.ZipFile(outputs["pptx"]) as zf:
        assert "ppt/presentation.xml" in zf.namelist()
    with zipfile.ZipFile(outputs["docx"]) as zf:
        assert "word/document.xml" in zf.namelist()

    wb = load_workbook(outputs["xlsx"], data_only=False)
    ws = wb["年度KPI汇总"]
    assert ws["B8"].value == "=SUM(B4:B7)"
    assert ws["C8"].value == "=SUM(C4:C7)"


def test_mcp_jsonrpc_protocol(tmp_path: Path) -> None:
    init_resp = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init_resp is not None and init_resp["result"]["serverInfo"]["name"] == "editorial-doc-mcp"

    list_resp = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert list_resp is not None and len(list_resp["result"]["tools"]) == 5

    chart_path = str(tmp_path / "rpc_chart.png")
    call_resp = handle_jsonrpc_message(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "render_editorial_chart",
                "arguments": {
                    "output_path": chart_path,
                    "chart_json": json.dumps(
                        {
                            "type": "hbar",
                            "title": "MCP 协议直出校验",
                            "labels": ["A", "B"],
                            "series": [{"name": "值", "values": [40, 90]}],
                        },
                        ensure_ascii=False,
                    ),
                },
            },
        }
    )
    assert call_resp is not None and call_resp["result"]["isError"] is False
    assert Path(chart_path).exists()
