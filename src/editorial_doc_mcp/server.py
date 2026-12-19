"""MCP stdio server (FastMCP when compatible + zero-dependency JSON-RPC 2.0 fallback) & CLI."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Callable, Dict, List

from . import __version__
from .core import (
    generate_editorial_pptx,
    generate_executive_docx,
    generate_formula_xlsx,
    generate_yearend_suite,
    render_editorial_chart,
    run_demo,
)

TOOL_REGISTRY: Dict[str, Dict[str, Any]] = {
    "render_editorial_chart": {
        "fn": render_editorial_chart,
        "description": "Render a 300 DPI magazine-grade PNG chart (hbar, bar, line, area, donut) with CJK auto-fonts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_path": {"type": "string"},
                "chart_json": {"type": "string"},
                "theme": {"type": "string", "default": "editorial_ink"},
                "bg_color": {"type": "string", "default": ""},
            },
            "required": ["output_path", "chart_json"],
        },
    },
    "generate_editorial_pptx": {
        "fn": generate_editorial_pptx,
        "description": "Generate a 16:9 modern editorial PowerPoint deck (.pptx) with zero purple AI-slop.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_path": {"type": "string"},
                "title": {"type": "string"},
                "slides_json": {"type": "string"},
                "subtitle": {"type": "string", "default": ""},
                "presenter": {"type": "string", "default": "Editorial Doc MCP"},
                "theme": {"type": "string", "default": "editorial_ink"},
                "cover_image": {"type": "string", "default": ""},
            },
            "required": ["output_path", "title", "slides_json"],
        },
    },
    "generate_executive_docx": {
        "fn": generate_executive_docx,
        "description": "Generate an executive Word (.docx) report with three-line tables, callouts, and 300 DPI charts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_path": {"type": "string"},
                "title": {"type": "string"},
                "sections_json": {"type": "string"},
                "subtitle": {"type": "string", "default": ""},
                "executive_summary": {"type": "string", "default": ""},
                "theme": {"type": "string", "default": "editorial_ink"},
                "author": {"type": "string", "default": "Editorial Doc MCP"},
            },
            "required": ["output_path", "title", "sections_json"],
        },
    },
    "generate_formula_xlsx": {
        "fn": generate_formula_xlsx,
        "description": "Generate a multi-sheet styled Excel (.xlsx) workbook with live SUM formulas and native charts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_path": {"type": "string"},
                "title": {"type": "string"},
                "sheets_json": {"type": "string"},
                "theme": {"type": "string", "default": "editorial_ink"},
            },
            "required": ["output_path", "title", "sheets_json"],
        },
    },
    "generate_yearend_suite": {
        "fn": generate_yearend_suite,
        "description": "Generate synchronized PPTX + DOCX + XLSX + 300 DPI chart PNG from a single unified JSON spec.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_dir": {"type": "string"},
                "base_name": {"type": "string"},
                "spec_json": {"type": "string"},
            },
            "required": ["output_dir", "base_name", "spec_json"],
        },
    },
}


def handle_jsonrpc_message(msg: Dict[str, Any]) -> Dict[str, Any] | None:
    """Process one MCP JSON-RPC 2.0 request cleanly without external framework coupling."""
    method = msg.get("method", "")
    req_id = msg.get("id")

    if method == "notifications/initialized" or req_id is None:
        return None

    if method == "initialize":
        proto = msg.get("params", {}).get("protocolVersion", "2024-11-05")
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": proto,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "editorial-doc-mcp", "version": __version__},
            },
        }

    if method == "tools/list":
        tools: List[Dict[str, Any]] = [
            {
                "name": name,
                "description": meta["description"],
                "inputSchema": meta["inputSchema"],
            }
            for name, meta in TOOL_REGISTRY.items()
        ]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}

    if method == "tools/call":
        params = msg.get("params", {})
        name = params.get("name", "")
        arguments = params.get("arguments", {}) or {}
        if name not in TOOL_REGISTRY:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {name}"},
            }
        fn: Callable[..., str] = TOOL_REGISTRY[name]["fn"]
        try:
            text_result = fn(**arguments)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": text_result}], "isError": False},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True},
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio() -> None:
    """Run MCP stdio server line-delimited JSON-RPC loop."""
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_jsonrpc_message(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


def main() -> None:
    parser = argparse.ArgumentParser(description="editorial-doc-mcp: Publication-grade Chinese/English docs & charts")
    parser.add_argument("--demo", action="store_true", help="Generate sample PPTX/DOCX/XLSX/PNG into --out")
    parser.add_argument("--out", default="./demo_output", help="Output directory for --demo")
    args = parser.parse_args()
    if args.demo:
        outputs = run_demo(args.out)
        print(json.dumps(outputs, indent=2, ensure_ascii=False))
        return

    try:
        from mcp.server.fastmcp import FastMCP  # type: ignore

        mcp = FastMCP("editorial-doc-mcp")
        for meta in TOOL_REGISTRY.values():
            mcp.tool()(meta["fn"])
        mcp.run()
    except Exception:
        serve_stdio()


if __name__ == "__main__":
    main()
