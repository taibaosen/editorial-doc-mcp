"""Curated editorial palettes and cross-platform CJK font discovery."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import matplotlib
from matplotlib import font_manager


@dataclass(frozen=True)
class EditorialTheme:
    name: str
    canvas: str
    surface: str
    ink: str
    muted: str
    subtle: str
    hairline: str
    accent: str
    accent_soft: str
    secondary: str
    series_muted: str
    dark_band: str
    on_dark: str


THEMES: Dict[str, EditorialTheme] = {
    "editorial_ink": EditorialTheme(
        name="editorial_ink",
        canvas="#FAF9F5",
        surface="#F5F4ED",
        ink="#141413",
        muted="#5E5D59",
        subtle="#87867F",
        hairline="#DEDCD1",
        accent="#C2410C",
        accent_soft="#FDECE4",
        secondary="#1E3A5F",
        series_muted="#C8C5BA",
        dark_band="#141413",
        on_dark="#FAF9F5",
    ),
    "swiss_slate": EditorialTheme(
        name="swiss_slate",
        canvas="#FFFFFF",
        surface="#F6F7F9",
        ink="#111827",
        muted="#4B5563",
        subtle="#6B7280",
        hairline="#E5E7EB",
        accent="#1D4ED8",
        accent_soft="#EFF6FF",
        secondary="#0F766E",
        series_muted="#CBD5E1",
        dark_band="#0F172A",
        on_dark="#F8FAFC",
    ),
    "forest_paper": EditorialTheme(
        name="forest_paper",
        canvas="#F8F9F6",
        surface="#EFF2EC",
        ink="#141E19",
        muted="#4A5A52",
        subtle="#73847B",
        hairline="#D5DDD7",
        accent="#133A2E",
        accent_soft="#E3EFEA",
        secondary="#B45309",
        series_muted="#BFC9C2",
        dark_band="#133A2E",
        on_dark="#F8F9F6",
    ),
    "terracotta_press": EditorialTheme(
        name="terracotta_press",
        canvas="#FBF8F3",
        surface="#F3EDE3",
        ink="#1C1917",
        muted="#57534E",
        subtle="#78716C",
        hairline="#E2D9CC",
        accent="#9A3412",
        accent_soft="#FBE9DF",
        secondary="#3F6212",
        series_muted="#D6CFC4",
        dark_band="#1C1917",
        on_dark="#FBF8F3",
    ),
}

CJK_FONT_CANDIDATES: List[str] = [
    "Microsoft YaHei",
    "PingFang SC",
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "Hiragino Sans GB",
    "WenQuanYi Zen Hei",
    "SimHei",
    "STHeiti",
    "DejaVu Sans",
]


def get_theme(name: str = "editorial_ink") -> EditorialTheme:
    return THEMES.get(name.strip().lower(), THEMES["editorial_ink"])


def detect_cjk_font() -> str:
    """Return the highest-priority installed font supporting Chinese + Latin glyphs."""
    available = {f.name for f in font_manager.fontManager.ttflist}
    for candidate in CJK_FONT_CANDIDATES:
        if candidate in available:
            return candidate
    for fname in available:
        low = fname.lower()
        if any(tok in low for tok in ("yahei", "pingfang", "noto sans cjk", "source han", "heiti", "simsun")):
            return fname
    return "DejaVu Sans"


def configure_matplotlib_fonts() -> str:
    font_name = detect_cjk_font()
    matplotlib.rcParams["font.family"] = "sans-serif"
    matplotlib.rcParams["font.sans-serif"] = [font_name, "DejaVu Sans", "Arial"]
    matplotlib.rcParams["axes.unicode_minus"] = False
    return font_name


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
