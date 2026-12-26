#!/usr/bin/env python3
"""Generate Prototype 2: the WashiWatercolor KDE Plasma 6.8 Desktop Style.

Produces plasma-desktoptheme/WashiWatercolor/ with:
  - metadata.json (X-Plasma-API: 5.0)
  - plasmarc (AdaptiveTransparency enabled)
  - colors (copied from color-scheme/WashiWatercolor.colors)
  - Core Plasma 6.8 SVGs across widgets/, dialogs/, solid/, opaque/, translucent/

All visible artwork uses strictly the Washi Watercolor palette (zero pure white
#FFFFFF, zero pure black #000000, zero neutral R==G==B greys). Standard Plasma
layout hint rects (hint-*, thick-hint-*, shadow-hint-*, *-hint-*) use invisible
KSvg marker colors.
"""

from __future__ import annotations

import pathlib
import shutil
import sys
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLOR_SCHEME_SRC = ROOT / "color-scheme" / "WashiWatercolor.colors"
OUT_DIR = ROOT / "plasma-desktoptheme" / "WashiWatercolor"

COLOR_SCHEME_CSS = """
.ColorScheme-Text { color:#2b3245; }
.ColorScheme-Background { color:#efe9de; }
.ColorScheme-Highlight { color:#4b77ad; }
.ColorScheme-ViewText { color:#2b3245; }
.ColorScheme-ViewBackground { color:#faf6ec; }
.ColorScheme-ViewHover { color:#7ba5ce; }
.ColorScheme-ViewFocus { color:#4b77ad; }
.ColorScheme-ButtonText { color:#2b3245; }
.ColorScheme-ButtonBackground { color:#ede5d7; }
.ColorScheme-ButtonHover { color:#7ba5ce; }
.ColorScheme-ButtonFocus { color:#4b77ad; }
.ColorScheme-PositiveText { color:#467e68; }
.ColorScheme-NeutralText { color:#c4783a; }
.ColorScheme-NegativeText { color:#b23839; }
""".strip()

# Washi Watercolor palette tokens
INK = "#2b3245"
SHADOW_INK = "#232b3d"
WASHI_LIGHT = "#fbf7ee"
VIEW_BG = "#faf6ec"
TOOLTIP_BG = "#faf5e8"
CARD_BG = "#f4efe4"
HEADER_BG = "#e8e0d2"
FOOTER_BG = "#eae3d6"
PANEL_BG = "#efe9de"
BUTTON_BG = "#ede5d7"
BUTTON_HOVER_BG = "#f5efe4"
BUTTON_FOCUS_BG = "#f2ece0"
BUTTON_PRESSED_BG = "#dfd5c5"
SUNKEN_BG = "#e5ddd0"
GROOVE_BG = "#e3dacb"

BORDER_UMBER = "#8e7f72"
BORDER_SAND = "#9c8e80"
BORDER_WARM = "#b4a593"
BORDER_LIGHT = "#c5b9a7"
BEVEL_SHADOW = "#cfc3b2"

SKY_SOFT = "#d7e6f3"
SKY_MID = "#bdd6ea"
SKY_HOVER = "#e3eef7"
SKY_VIEW_HOVER = "#e6eff7"
SKY_SEL_HOVER = "#c8ddf0"
SKY_PROGRESS = "#b4d0e6"
SKY_BORDER_TOP = "#8cb1d4"
SKY_BORDER_BOT = "#739cc4"
SKY_BAR_HOVER = "#7ba5ce"
SKY_ACTIVE_HOVER = "#5e8cc0"
CERULEAN = "#4b77ad"
CERULEAN_DEEP = "#385c8c"
INDIGO_DARK = "#2e5487"

ROSEWOOD = "#b86662"
SAKURA_BG = "#f0d3d2"
SAKURA_BORDER = "#c99390"
VERMILION = "#b23839"

# Standard invisible Plasma KSvg layout markers
HINT_MARGIN = "#ff00ff"
HINT_INSET = "#00ff00"
HINT_THICK = "#800080"
HINT_FLAG = "#ff6600"


def _make_svg(width: int, height: int) -> ET.Element:
    svg = ET.Element(
        f"{{{SVG_NS}}}svg",
        {
            "width": str(width),
            "height": str(height),
            "viewBox": f"0 0 {width} {height}",
            "version": "1.1",
        },
    )
    style = ET.SubElement(svg, f"{{{SVG_NS}}}style", {"id": "current-color-scheme", "type": "text/css"})
    style.text = COLOR_SCHEME_CSS
    return svg


def _rect(
    parent: ET.Element,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str,
    *,
    elem_id: str | None = None,
    opacity: float | None = None,
    fill_opacity: float | None = None,
    rx: float | None = None,
    stroke: str | None = None,
    stroke_width: float | None = None,
    stroke_opacity: float | None = None,
) -> ET.Element:
    attrs: dict[str, str] = {
        "x": f"{x:g}",
        "y": f"{y:g}",
        "width": f"{w:g}",
        "height": f"{h:g}",
    }
    if elem_id:
        attrs["id"] = elem_id
    if rx is not None:
        attrs["rx"] = f"{rx:g}"
        attrs["ry"] = f"{rx:g}"
    style_parts = [f"fill:{fill}"]
    if fill_opacity is not None:
        style_parts.append(f"fill-opacity:{fill_opacity:g}")
    if opacity is not None:
        style_parts.append(f"opacity:{opacity:g}")
    if stroke:
        style_parts.append(f"stroke:{stroke}")
        style_parts.append(f"stroke-width:{(stroke_width if stroke_width is not None else 1):g}")
        if stroke_opacity is not None:
            style_parts.append(f"stroke-opacity:{stroke_opacity:g}")
    else:
        style_parts.append("stroke:none")
    attrs["style"] = ";".join(style_parts)
    return ET.SubElement(parent, f"{{{SVG_NS}}}rect", attrs)


def _path(
    parent: ET.Element,
    d: str,
    fill: str,
    *,
    elem_id: str | None = None,
    fill_opacity: float | None = None,
    stroke: str | None = None,
    stroke_width: float | None = None,
    stroke_opacity: float | None = None,
) -> ET.Element:
    attrs: dict[str, str] = {"d": d}
    if elem_id:
        attrs["id"] = elem_id
    style_parts = [f"fill:{fill}"]
    if fill_opacity is not None:
        style_parts.append(f"fill-opacity:{fill_opacity:g}")
    if stroke:
        style_parts.append(f"stroke:{stroke}")
        style_parts.append(f"stroke-width:{(stroke_width if stroke_width is not None else 1):g}")
        if stroke_opacity is not None:
            style_parts.append(f"stroke-opacity:{stroke_opacity:g}")
    else:
        style_parts.append("stroke:none")
    attrs["style"] = ";".join(style_parts)
    return ET.SubElement(parent, f"{{{SVG_NS}}}path", attrs)


def _hint(parent: ET.Element, elem_id: str, x: float, y: float, w: float, h: float, color: str) -> None:
    _rect(parent, x, y, w, h, color, elem_id=elem_id)


def _slice_id(prefix: str, part: str) -> str:
    return f"{prefix}{part}" if prefix else part


def _add_bevel_card_9patch(
    parent: ET.Element,
    prefix: str,
    x: int,
    y: int,
    inner_w: int,
    inner_h: int,
    edge: int,
    fill: str,
    border: str,
    tl_bevel: str | None,
    br_bevel: str | None,
    *,
    fill_opacity: float = 1.0,
    border_width: int = 1,
    corner_cut: int = 1,
    bevel_opacity: float = 0.85,
    border_opacity: float = 1.0,
    center_border_override: dict[str, str] | None = None,
) -> None:
    """Create a pixel-crisp 9-patch card with optional subtle corner chamfer and inner bevels.

    corner_cut: 0 = sharp square, 1 = crisp 1px rounded corner, 2 = softer 2px corner.
    """
    p = f"{prefix}-" if prefix else ""
    rx = x + edge + inner_w
    by = y + edge + inner_h
    bw = border_width
    fo = fill_opacity
    bo = border_opacity
    top_border = (center_border_override or {}).get("top", border)
    bot_border = (center_border_override or {}).get("bottom", border)
    left_border = (center_border_override or {}).get("left", border)
    right_border = (center_border_override or {}).get("right", border)

    # Center
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}center"})
    _rect(g, x + edge, y + edge, inner_w, inner_h, fill, fill_opacity=fo)

    def _corner_fill_path(cx: int, cy: int, which: str, cut: int) -> None:
        if cut <= 0:
            _rect(g, cx, cy, edge, edge, fill, fill_opacity=fo)
            return
        if which == "tl":
            d = f"M {cx + cut},{cy} H {cx + edge} V {cy + edge} H {cx} V {cy + cut} Q {cx},{cy} {cx + cut},{cy} Z"
        elif which == "tr":
            d = f"M {cx},{cy} H {cx + edge - cut} Q {cx + edge},{cy} {cx + edge},{cy + cut} V {cy + edge} H {cx} Z"
        elif which == "bl":
            d = f"M {cx},{cy} H {cx + edge} V {cy + edge} H {cx + cut} Q {cx},{cy + edge} {cx},{cy + edge - cut} Z"
        else:
            d = f"M {cx},{cy} H {cx + edge} V {cy + edge - cut} Q {cx + edge},{cy + edge} {cx + edge - cut},{cy + edge} H {cx} Z"
        _path(g, d, fill, fill_opacity=fo)

    def _corner_stroke(cx: int, cy: int, which: str, cut: int, bcol: str, bevel_col: str | None) -> None:
        if bcol and bw > 0:
            if cut <= 0:
                if which == "tl":
                    _rect(g, cx, cy, edge, bw, bcol, fill_opacity=bo)
                    _rect(g, cx, cy + bw, bw, edge - bw, bcol, fill_opacity=bo)
                elif which == "tr":
                    _rect(g, cx, cy, edge, bw, bcol, fill_opacity=bo)
                    _rect(g, cx + edge - bw, cy + bw, bw, edge - bw, bcol, fill_opacity=bo)
                elif which == "bl":
                    _rect(g, cx, cy, bw, edge - bw, bcol, fill_opacity=bo)
                    _rect(g, cx, cy + edge - bw, edge, bw, bcol, fill_opacity=bo)
                else:
                    _rect(g, cx + edge - bw, cy, bw, edge - bw, bcol, fill_opacity=bo)
                    _rect(g, cx, cy + edge - bw, edge, bw, bcol, fill_opacity=bo)
            else:
                o = bw / 2.0
                if which == "tl":
                    d = f"M {cx + o},{cy + edge} V {cy + cut + o} Q {cx + o},{cy + o} {cx + cut + o},{cy + o} H {cx + edge}"
                elif which == "tr":
                    d = f"M {cx},{cy + o} H {cx + edge - cut - o} Q {cx + edge - o},{cy + o} {cx + edge - o},{cy + cut + o} V {cy + edge}"
                elif which == "bl":
                    d = f"M {cx + o},{cy} V {cy + edge - cut - o} Q {cx + o},{cy + edge - o} {cx + cut + o},{cy + edge - o} H {cx + edge}"
                else:
                    d = f"M {cx + edge - o},{cy} V {cy + edge - cut - o} Q {cx + edge - o},{cy + edge - o} {cx + edge - cut - o},{cy + edge - o} H {cx}"
                _path(g, d, "none", stroke=bcol, stroke_width=bw, stroke_opacity=bo)

        if bevel_col and edge > bw + 1:
            if which == "tl":
                _rect(g, cx + bw + max(0, cut - 1), cy + bw, edge - bw - max(0, cut - 1), 1, bevel_col, fill_opacity=bevel_opacity)
                _rect(g, cx + bw, cy + bw + max(0, cut - 1), 1, edge - bw - max(0, cut - 1), bevel_col, fill_opacity=bevel_opacity)
            elif which == "tr":
                _rect(g, cx, cy + bw, edge - bw - max(0, cut - 1), 1, tl_bevel or bevel_col, fill_opacity=bevel_opacity)
                _rect(g, cx + edge - bw - 1, cy + bw + max(0, cut - 1), 1, edge - bw - max(0, cut - 1), br_bevel or bevel_col, fill_opacity=bevel_opacity)
            elif which == "bl":
                _rect(g, cx + bw, cy, 1, edge - bw - max(0, cut - 1), tl_bevel or bevel_col, fill_opacity=bevel_opacity)
                _rect(g, cx + bw + max(0, cut - 1), cy + edge - bw - 1, edge - bw - max(0, cut - 1), 1, br_bevel or bevel_col, fill_opacity=bevel_opacity)
            else:
                _rect(g, cx + edge - bw - 1, cy, 1, edge - bw - max(0, cut - 1), bevel_col, fill_opacity=bevel_opacity)
                _rect(g, cx, cy + edge - bw - 1, edge - bw - max(0, cut - 1), 1, bevel_col, fill_opacity=bevel_opacity)

    # Top-left
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}topleft"})
    _corner_fill_path(x, y, "tl", corner_cut)
    _corner_stroke(x, y, "tl", corner_cut, top_border, tl_bevel)

    # Top
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}top"})
    _rect(g, x + edge, y, inner_w, edge, fill, fill_opacity=fo)
    if top_border and bw > 0:
        _rect(g, x + edge, y, inner_w, bw, top_border, fill_opacity=bo)
    if tl_bevel and edge > bw:
        _rect(g, x + edge, y + bw, inner_w, 1, tl_bevel, fill_opacity=bevel_opacity)

    # Top-right
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}topright"})
    _corner_fill_path(rx, y, "tr", corner_cut)
    _corner_stroke(rx, y, "tr", corner_cut, top_border, br_bevel or tl_bevel)

    # Left
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}left"})
    _rect(g, x, y + edge, edge, inner_h, fill, fill_opacity=fo)
    if left_border and bw > 0:
        _rect(g, x, y + edge, bw, inner_h, left_border, fill_opacity=bo)
    if tl_bevel and edge > bw:
        _rect(g, x + bw, y + edge, 1, inner_h, tl_bevel, fill_opacity=bevel_opacity)

    # Right
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}right"})
    _rect(g, rx, y + edge, edge, inner_h, fill, fill_opacity=fo)
    if right_border and bw > 0:
        _rect(g, rx + edge - bw, y + edge, bw, inner_h, right_border, fill_opacity=bo)
    if br_bevel and edge > bw:
        _rect(g, rx + edge - bw - 1, y + edge, 1, inner_h, br_bevel, fill_opacity=bevel_opacity)

    # Bottom-left
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}bottomleft"})
    _corner_fill_path(x, by, "bl", corner_cut)
    _corner_stroke(x, by, "bl", corner_cut, bot_border, br_bevel or tl_bevel)

    # Bottom
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}bottom"})
    _rect(g, x + edge, by, inner_w, edge, fill, fill_opacity=fo)
    if bot_border and bw > 0:
        _rect(g, x + edge, by + edge - bw, inner_w, bw, bot_border, fill_opacity=bo)
    if br_bevel and edge > bw:
        _rect(g, x + edge, by + edge - bw - 1, inner_w, 1, br_bevel, fill_opacity=bevel_opacity)

    # Bottom-right
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}bottomright"})
    _corner_fill_path(rx, by, "br", corner_cut)
    _corner_stroke(rx, by, "br", corner_cut, bot_border, br_bevel)


def _add_shadow_9patch(
    parent: ET.Element,
    x: int,
    y: int,
    inner_w: int,
    inner_h: int,
    spread: int = 10,
    radius: int = 4,
    with_inset_hints: bool = True,
) -> None:
    """Create soft layered indigo drop-shadow 9-patch + Plasma shadow hints."""
    rx = x + spread + inner_w
    by = y + spread + inner_h

    # Stepped soft shadow bands (outermost -> innermost)
    bands = [
        (0, 0.025),
        (2, 0.035),
        (4, 0.045),
        (6, 0.055),
        (8, 0.070),
    ]

    # Transparent center
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": "shadow-center"})
    _rect(g, x + spread, y + spread, inner_w, inner_h, SHADOW_INK, fill_opacity=0)

    # Top
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": "shadow-top"})
    for off, alpha in bands:
        _rect(g, x + spread, y + off, inner_w, spread - off, SHADOW_INK, fill_opacity=alpha)

    # Bottom (slightly deeper drop shadow downwards)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": "shadow-bottom"})
    for off, alpha in bands:
        _rect(g, x + spread, by, inner_w, spread - off, SHADOW_INK, fill_opacity=alpha * 1.15)

    # Left
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": "shadow-left"})
    for off, alpha in bands:
        _rect(g, x + off, y + spread, spread - off, inner_h, SHADOW_INK, fill_opacity=alpha)

    # Right
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": "shadow-right"})
    for off, alpha in bands:
        _rect(g, rx, y + spread, spread - off, inner_h, SHADOW_INK, fill_opacity=alpha)

    # Corners (concentric rounded corner arcs)
    for cname, cx, cy, sx, sy in [
        ("shadow-topleft", x, y, x + spread, y + spread),
        ("shadow-topright", rx, y, rx, y + spread),
        ("shadow-bottomleft", x, by, x + spread, by),
        ("shadow-bottomright", rx, by, rx, by),
    ]:
        g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": cname})
        # Anchor bounding box transparently so KSvg gets exact spread x spread size
        _rect(g, cx, cy, spread, spread, SHADOW_INK, fill_opacity=0)
        for off, alpha in bands:
            r = max(1, radius + spread - off)
            if cname == "shadow-topleft":
                d = f"M {sx},{sy - r} A {r},{r} 0 0 0 {sx - r},{sy} L {sx},{sy} Z"
            elif cname == "shadow-topright":
                d = f"M {sx},{sy - r} A {r},{r} 0 0 1 {sx + r},{sy} L {sx},{sy} Z"
            elif cname == "shadow-bottomleft":
                d = f"M {sx - r},{sy} A {r},{r} 0 0 0 {sx},{sy + r} L {sx},{sy} Z"
            else:
                d = f"M {sx + r},{sy} A {r},{r} 0 0 1 {sx},{sy + r} L {sx},{sy} Z"
            _path(g, d, SHADOW_INK, fill_opacity=alpha * (1.15 if "bottom" in cname else 1.0))

    # Shadow hints
    mid_x = x + spread + inner_w // 2 - 1
    mid_y = y + spread + inner_h // 2 - 1
    _hint(parent, "shadow-hint-top-margin", mid_x, y, 2, spread, HINT_MARGIN)
    _hint(parent, "shadow-hint-bottom-margin", mid_x, by, 2, spread, HINT_MARGIN)
    _hint(parent, "shadow-hint-left-margin", x, mid_y, spread, 2, HINT_MARGIN)
    _hint(parent, "shadow-hint-right-margin", rx, mid_y, spread, 2, HINT_MARGIN)
    if with_inset_hints:
        _hint(parent, "shadow-hint-top-inset", mid_x + 4, y, 2, spread, HINT_INSET)
        _hint(parent, "shadow-hint-bottom-inset", mid_x + 4, by, 2, spread, HINT_INSET)
        _hint(parent, "shadow-hint-left-inset", x, mid_y + 4, spread, 2, HINT_INSET)
        _hint(parent, "shadow-hint-right-inset", rx, mid_y + 4, spread, 2, HINT_INSET)


def _add_mask_9patch(parent: ET.Element, x: int, y: int, inner_w: int, inner_h: int, edge: int, corner_cut: int) -> None:
    """Create crisp matching silhouette mask-* 9-patch for Plasma blur/clipping."""
    _add_bevel_card_9patch(
        parent,
        "mask",
        x,
        y,
        inner_w,
        inner_h,
        edge,
        INK,
        "",
        None,
        None,
        fill_opacity=1.0,
        border_width=0,
        corner_cut=corner_cut,
    )


def _write_svg(rel_path: str, svg: ET.Element) -> None:
    out = OUT_DIR / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    xml = ET.tostring(svg, encoding="unicode")
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<!-- Generated by scripts/build_plasma_theme.py for Washi Watercolor Plasma 6.8 -->\n"
        + xml
        + "\n"
    )
    out.write_text(content, encoding="utf-8")


def build_surface_card(
    rel_path: str,
    fill: str,
    border: str,
    tl_bevel: str,
    br_bevel: str | None,
    *,
    fill_opacity: float = 1.0,
    corner_cut: int = 3,
    margin: int = 4,
    include_thick: bool = False,
    include_mask: bool = True,
) -> None:
    """Build a panel-background, dialog background, widget background, or tooltip SVG."""
    edge = 6
    inner = 32
    spread = 10
    svg = _make_svg(200, 120)

    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)

    # Main 9-patch card at (10, 10)
    cx, cy = 10, 10
    _add_bevel_card_9patch(
        svg,
        "",
        cx,
        cy,
        inner,
        inner,
        edge,
        fill,
        border,
        tl_bevel,
        br_bevel,
        fill_opacity=fill_opacity,
        border_width=1,
        corner_cut=corner_cut,
    )
    # Content margin hints
    mid_x = cx + edge + inner // 2 - 2
    mid_y = cy + edge + inner // 2 - 2
    _hint(svg, "hint-top-margin", mid_x, cy, 4, margin, HINT_MARGIN)
    _hint(svg, "hint-bottom-margin", mid_x, cy + 2 * edge + inner - margin, 4, margin, HINT_MARGIN)
    _hint(svg, "hint-left-margin", cx, mid_y, margin, 4, HINT_MARGIN)
    _hint(svg, "hint-right-margin", cx + 2 * edge + inner - margin, mid_y, margin, 4, HINT_MARGIN)

    if include_thick:
        _rect(svg, 10, 68, 12, 12, fill, elem_id="thick-center", fill_opacity=0)
        _hint(svg, "thick-hint-top-margin", 34, 68, 4, 8, HINT_THICK)
        _hint(svg, "thick-hint-bottom-margin", 34, 96, 4, 8, HINT_THICK)
        _hint(svg, "thick-hint-left-margin", 24, 82, 8, 4, HINT_THICK)
        _hint(svg, "thick-hint-right-margin", 44, 82, 8, 4, HINT_THICK)

    # Shadow 9-patch at (70, 6)
    _add_shadow_9patch(svg, 70, 6, inner, inner, spread=spread, radius=corner_cut, with_inset_hints=True)

    # Mask 9-patch at (140, 10)
    if include_mask:
        _add_mask_9patch(svg, 140, 10, inner, inner, edge, corner_cut)

    _write_svg(rel_path, svg)


def build_plasmoidheading() -> None:
    svg = _make_svg(120, 60)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)

    # Header: warm aged-washi with subtle top highlight and crisp 1px bottom separator
    _add_bevel_card_9patch(
        svg,
        "header",
        10,
        10,
        28,
        20,
        6,
        HEADER_BG,
        "",
        WASHI_LIGHT,
        None,
        border_width=1,
        corner_cut=0,
        center_border_override={"top": "", "left": "", "right": "", "bottom": BORDER_LIGHT},
    )
    # Footer: warm washi with crisp 1px top separator
    _add_bevel_card_9patch(
        svg,
        "footer",
        64,
        10,
        28,
        20,
        6,
        FOOTER_BG,
        "",
        None,
        None,
        border_width=1,
        corner_cut=0,
        center_border_override={"top": BORDER_LIGHT, "left": "", "right": "", "bottom": ""},
    )
    _hint(svg, "hint-top-margin", 28, 10, 4, 6, HINT_MARGIN)
    _hint(svg, "hint-bottom-margin", 28, 36, 4, 6, HINT_MARGIN)
    _hint(svg, "hint-left-margin", 10, 24, 6, 4, HINT_MARGIN)
    _hint(svg, "hint-right-margin", 44, 24, 6, 4, HINT_MARGIN)
    _write_svg("widgets/plasmoidheading.svg", svg)


def _add_task_edge_bar(
    parent: ET.Element,
    prefix: str,
    x: int,
    y: int,
    inner_w: int,
    inner_h: int,
    edge: int,
    orient: str,
    color: str,
    thickness: int,
) -> None:
    """Draw a crisp active/inactive/attention accent bar along the panel edge."""
    rx = x + edge + inner_w
    by = y + edge + inner_h

    def find_g(part: str) -> ET.Element:
        target = f"{prefix}-{part}"
        for elem in parent:
            if elem.attrib.get("id") == target:
                return elem
        raise ValueError(f"Missing task slice {target}")

    if orient == "":  # south / bottom edge
        _rect(find_g("bottom"), x + edge, by + edge - thickness, inner_w, thickness, color)
        _rect(find_g("bottomleft"), x + 1, by + edge - thickness, edge - 1, thickness, color)
        _rect(find_g("bottomright"), rx, by + edge - thickness, edge - 1, thickness, color)
    elif orient == "north-":  # top edge
        _rect(find_g("top"), x + edge, y, inner_w, thickness, color)
        _rect(find_g("topleft"), x + 1, y, edge - 1, thickness, color)
        _rect(find_g("topright"), rx, y, edge - 1, thickness, color)
    elif orient == "west-":  # left edge
        _rect(find_g("left"), x, y + edge, thickness, inner_h, color)
        _rect(find_g("topleft"), x, y + 1, thickness, edge - 1, color)
        _rect(find_g("bottomleft"), x, by, thickness, edge - 1, color)
    elif orient == "east-":  # right edge
        _rect(find_g("right"), rx + edge - thickness, y + edge, thickness, inner_h, color)
        _rect(find_g("topright"), rx + edge - thickness, y + 1, thickness, edge - 1, color)
        _rect(find_g("bottomright"), rx + edge - thickness, by, thickness, edge - 1, color)


def build_tasks() -> None:
    """Build widgets/tasks.svg with 6 states x 4 panel orientations (24 9-patch prefixes)."""
    states = [
        # (name, fill, fill_opacity, border, tl_bevel, br_bevel, bar_color, bar_thickness)
        ("normal", CARD_BG, 1.0, BORDER_LIGHT, WASHI_LIGHT, BEVEL_SHADOW, ROSEWOOD, 2),
        ("focus", SKY_SOFT, 1.0, SKY_BORDER_BOT, WASHI_LIGHT, SKY_MID, CERULEAN, 3),
        ("hover", SKY_HOVER, 1.0, SKY_BAR_HOVER, WASHI_LIGHT, SKY_MID, SKY_BAR_HOVER, 2),
        ("attention", SAKURA_BG, 1.0, SAKURA_BORDER, WASHI_LIGHT, "#e4bab8", VERMILION, 3),
        ("minimized", HEADER_BG, 0.78, BORDER_LIGHT, None, None, None, 0),
        ("progress", SKY_PROGRESS, 1.0, CERULEAN, WASHI_LIGHT, SKY_BORDER_TOP, CERULEAN_DEEP, 3),
    ]
    orientations = ["", "north-", "west-", "east-"]

    edge = 4
    inner_w, inner_h = 28, 20
    col_step, row_step = 48, 40
    svg = _make_svg(16 + len(states) * col_step, 20 + len(orientations) * row_step)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)

    for r_idx, orient in enumerate(orientations):
        for c_idx, (st_name, fill, fo, border, tl_b, br_b, bar_col, bar_th) in enumerate(states):
            prefix = f"{orient}{st_name}"
            x = 12 + c_idx * col_step
            y = 14 + r_idx * row_step
            _add_bevel_card_9patch(
                svg,
                prefix,
                x,
                y,
                inner_w,
                inner_h,
                edge,
                fill,
                border,
                tl_b,
                br_b,
                fill_opacity=fo,
                border_width=1,
                corner_cut=2,
            )
            if bar_col and bar_th > 0:
                _add_task_edge_bar(svg, prefix, x, y, inner_w, inner_h, edge, orient, bar_col, bar_th)

    # Margin hints on default normal task button
    nx, ny = 12, 14
    _hint(svg, "normal-hint-top-margin", nx + 16, ny, 4, 4, HINT_MARGIN)
    _hint(svg, "normal-hint-bottom-margin", nx + 16, ny + inner_h + 2 * edge - 4, 4, 4, HINT_MARGIN)
    _hint(svg, "normal-hint-left-margin", nx, ny + 12, 4, 4, HINT_MARGIN)
    _hint(svg, "normal-hint-right-margin", nx + inner_w + 2 * edge - 4, ny + 12, 4, 4, HINT_MARGIN)

    _write_svg("widgets/tasks.svg", svg)


def build_button() -> None:
    """Build widgets/button.svg with Plastique 3D bevels and toolbutton styles."""
    specs = [
        # (prefix, fill, border, tl_bevel, br_bevel, bw, margin)
        ("normal", BUTTON_BG, BORDER_SAND, WASHI_LIGHT, BORDER_LIGHT, 1, 6),
        ("hover", BUTTON_HOVER_BG, SKY_ACTIVE_HOVER, WASHI_LIGHT, SKY_MID, 1, 6),
        ("focus", BUTTON_FOCUS_BG, CERULEAN, WASHI_LIGHT, SKY_BORDER_TOP, 2, 6),
        ("pressed", BUTTON_PRESSED_BG, BORDER_UMBER, BORDER_LIGHT, WASHI_LIGHT, 1, 6),
        ("toolbutton-hover", SKY_SOFT, SKY_BORDER_TOP, WASHI_LIGHT, SKY_MID, 1, 4),
        ("toolbutton-focus", SKY_HOVER, CERULEAN, WASHI_LIGHT, SKY_BORDER_TOP, 2, 4),
        ("toolbutton-pressed", SKY_MID, CERULEAN, SKY_BORDER_TOP, WASHI_LIGHT, 1, 4),
    ]
    edge = 6
    inner_w, inner_h = 28, 22
    svg = _make_svg(360, 120)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)

    for idx, (prefix, fill, border, tl_b, br_b, bw, margin) in enumerate(specs):
        col = idx % 4
        row = idx // 4
        x = 12 + col * 58
        y = 12 + row * 50
        _add_bevel_card_9patch(
            svg,
            prefix,
            x,
            y,
            inner_w,
            inner_h,
            edge,
            fill,
            border,
            tl_b,
            br_b,
            border_width=bw,
            corner_cut=2,
        )
        _hint(svg, f"{prefix}-hint-top-margin", x + 18, y, 4, margin, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-bottom-margin", x + 18, y + inner_h + 2 * edge - margin, 4, margin, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-left-margin", x, y + 15, margin, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-right-margin", x + inner_w + 2 * edge - margin, y + 15, margin, 4, HINT_MARGIN)

    # Subtle button shadow + mask
    _add_shadow_9patch(svg, 250, 10, inner_w, inner_h, spread=4, radius=2, with_inset_hints=False)
    _add_bevel_card_9patch(svg, "mask-normal", 250, 62, inner_w, inner_h, edge, INK, "", None, None, border_width=0, corner_cut=2)

    _write_svg("widgets/button.svg", svg)


def build_viewitem() -> None:
    """Build widgets/viewitem.svg with Pale Fuji Sky Wash selection."""
    specs = [
        ("normal", PANEL_BG, 0.0, "", 0.0, None, None, None),
        ("hover", SKY_VIEW_HOVER, 1.0, "#a5c4de", 1.0, WASHI_LIGHT, None, None),
        ("selected", SKY_SOFT, 1.0, SKY_BORDER_TOP, 1.0, WASHI_LIGHT, SKY_MID, {"top": SKY_BORDER_TOP, "bottom": SKY_BORDER_BOT, "left": SKY_BORDER_TOP, "right": SKY_BORDER_BOT}),
        ("selected+hover", SKY_SEL_HOVER, 1.0, CERULEAN, 1.0, WASHI_LIGHT, SKY_BORDER_TOP, None),
    ]
    edge = 4
    inner_w, inner_h = 28, 20
    svg = _make_svg(210, 50)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)

    for idx, (prefix, fill, fo, border, bo, tl_b, br_b, override) in enumerate(specs):
        x = 10 + idx * 48
        y = 10
        _add_bevel_card_9patch(
            svg,
            prefix,
            x,
            y,
            inner_w,
            inner_h,
            edge,
            fill,
            border,
            tl_b,
            br_b,
            fill_opacity=fo,
            border_opacity=bo,
            border_width=1 if border else 0,
            corner_cut=2,
            center_border_override=override,
        )

    _write_svg("widgets/viewitem.svg", svg)


def build_tabbar() -> None:
    """Build widgets/tabbar.svg with Pale Fuji Sky Wash + Cerulean active bar."""
    edge = 4
    inner_w, inner_h = 28, 20
    orients = [
        ("north-active-tab", "north-"),
        ("south-active-tab", ""),
        ("west-active-tab", "west-"),
        ("east-active-tab", "east-"),
    ]
    svg = _make_svg(220, 56)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)

    for idx, (prefix, orient) in enumerate(orients):
        x = 10 + idx * 50
        y = 12
        _add_bevel_card_9patch(
            svg,
            prefix,
            x,
            y,
            inner_w,
            inner_h,
            edge,
            SKY_SOFT,
            SKY_BORDER_TOP,
            WASHI_LIGHT,
            None,
            fill_opacity=0.55,
            border_width=1,
            corner_cut=2,
        )
        _add_task_edge_bar(svg, prefix, x, y, inner_w, inner_h, edge, orient, CERULEAN, 3)
        _hint(svg, f"{prefix}-hint-top-margin", x + 16, y, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-bottom-margin", x + 16, y + inner_h + 2 * edge - 4, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-left-margin", x, y + 12, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-right-margin", x + inner_w + 2 * edge - 4, y + 12, 4, 4, HINT_MARGIN)

    _write_svg("widgets/tabbar.svg", svg)


def build_frame() -> None:
    """Build widgets/frame.svg (plain, raised, sunken)."""
    specs = [
        ("plain", PANEL_BG, BORDER_LIGHT, None, None),
        ("raised", CARD_BG, BORDER_SAND, WASHI_LIGHT, BORDER_LIGHT),
        ("sunken", SUNKEN_BG, BORDER_SAND, BEVEL_SHADOW, WASHI_LIGHT),
    ]
    edge = 4
    inner_w, inner_h = 28, 22
    svg = _make_svg(170, 56)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)

    for idx, (prefix, fill, border, tl_b, br_b) in enumerate(specs):
        x = 10 + idx * 50
        y = 12
        _add_bevel_card_9patch(
            svg,
            prefix,
            x,
            y,
            inner_w,
            inner_h,
            edge,
            fill,
            border,
            tl_b,
            br_b,
            border_width=1,
            corner_cut=2,
        )
        _hint(svg, f"{prefix}-hint-top-margin", x + 16, y, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-bottom-margin", x + 16, y + inner_h + 2 * edge - 4, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-left-margin", x, y + 13, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-right-margin", x + inner_w + 2 * edge - 4, y + 13, 4, 4, HINT_MARGIN)

    _write_svg("widgets/frame.svg", svg)


def build_lineedit() -> None:
    """Build widgets/lineedit.svg with 5px horizontal / 4px vertical text margins."""
    specs = [
        ("base", VIEW_BG, BORDER_SAND, SUNKEN_BG, WASHI_LIGHT, 1),
        ("hover", VIEW_BG, SKY_BAR_HOVER, SUNKEN_BG, WASHI_LIGHT, 1),
        ("focus", VIEW_BG, CERULEAN, SKY_SOFT, WASHI_LIGHT, 2),
        ("focusframe", VIEW_BG, CERULEAN, SKY_SOFT, WASHI_LIGHT, 2),
    ]
    edge = 5
    inner_w, inner_h = 28, 18
    svg = _make_svg(230, 56)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)

    for idx, (prefix, fill, border, tl_b, br_b, bw) in enumerate(specs):
        x = 10 + idx * 52
        y = 12
        _add_bevel_card_9patch(
            svg,
            prefix,
            x,
            y,
            inner_w,
            inner_h,
            edge,
            fill,
            border,
            tl_b,
            br_b,
            border_width=bw,
            corner_cut=2,
        )
        _hint(svg, f"{prefix}-hint-top-margin", x + 17, y, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-bottom-margin", x + 17, y + inner_h + 2 * edge - 4, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-left-margin", x, y + 12, 5, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-right-margin", x + inner_w + 2 * edge - 5, y + 12, 5, 4, HINT_MARGIN)

    _write_svg("widgets/lineedit.svg", svg)


def build_bar_meter(rel_path: str, vertical: bool = False) -> None:
    """Build bar_meter_horizontal.svg / bar_meter_vertical.svg."""
    edge = 3
    inner_w, inner_h = (6, 28) if vertical else (28, 6)
    svg = _make_svg(110, 64)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)
    _hint(svg, "hint-bar-size", 0, 6, 8, 8, HINT_FLAG)

    _add_bevel_card_9patch(
        svg,
        "bar-inactive",
        16,
        12,
        inner_w,
        inner_h,
        edge,
        GROOVE_BG,
        BORDER_WARM,
        BEVEL_SHADOW,
        WASHI_LIGHT,
        border_width=1,
        corner_cut=1,
    )
    ax, ay = (46, 12) if vertical else (16, 36)
    _add_bevel_card_9patch(
        svg,
        "bar-active",
        ax,
        ay,
        inner_w,
        inner_h,
        edge,
        CERULEAN,
        INDIGO_DARK,
        SKY_BAR_HOVER,
        None,
        border_width=1,
        corner_cut=1,
    )
    _write_svg(rel_path, svg)


def build_slider() -> None:
    """Build widgets/slider.svg with warm Plastique circular knobs."""
    svg = _make_svg(160, 80)
    _hint(svg, "hint-handle-size", 0, 0, 20, 20, HINT_FLAG)

    def add_knob(elem_id: str, cx: int, cy: int, border: str, ring: str, core: str, shadow_only: bool = False) -> None:
        g = ET.SubElement(svg, f"{{{SVG_NS}}}g", {"id": elem_id})
        _rect(g, cx - 10, cy - 10, 20, 20, PANEL_BG, fill_opacity=0)
        if shadow_only:
            ET.SubElement(
                g,
                f"{{{SVG_NS}}}circle",
                {"cx": str(cx), "cy": str(cy + 1), "r": "8", "style": f"fill:{SHADOW_INK};fill-opacity:0.22;stroke:none"},
            )
            return
        ET.SubElement(
            g,
            f"{{{SVG_NS}}}circle",
            {"cx": str(cx), "cy": str(cy), "r": "8", "style": f"fill:{core};stroke:{border};stroke-width:1.25"},
        )
        ET.SubElement(
            g,
            f"{{{SVG_NS}}}circle",
            {"cx": str(cx), "cy": str(cy), "r": "6.5", "style": f"fill:none;stroke:{ring};stroke-width:1"},
        )
        ET.SubElement(
            g,
            f"{{{SVG_NS}}}circle",
            {"cx": str(cx), "cy": str(cy), "r": "2", "style": f"fill:{border};fill-opacity:0.65;stroke:none"},
        )

    for row, orient in enumerate(("horizontal", "vertical")):
        cy = 22 + row * 36
        add_knob(f"{orient}-slider-handle", 34, cy, BORDER_UMBER, WASHI_LIGHT, CARD_BG)
        add_knob(f"{orient}-slider-hover", 66, cy, CERULEAN, SKY_SOFT, SKY_VIEW_HOVER)
        add_knob(f"{orient}-slider-focus", 98, cy, INDIGO_DARK, SKY_BAR_HOVER, SKY_SOFT)
        add_knob(f"{orient}-slider-shadow", 130, cy, BORDER_UMBER, WASHI_LIGHT, CARD_BG, shadow_only=True)

    _write_svg("widgets/slider.svg", svg)


def build_metadata_and_config() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    metadata = """{
    "KPlugin": {
        "Authors": [
            {
                "Name": "Washi Watercolor Theme"
            }
        ],
        "Description": "Warm washi paper panels, Plastique 3D depth, and Whistler cerulean/rosewood accents for KDE Plasma 6",
        "EnabledByDefault": true,
        "Id": "WashiWatercolor",
        "License": "GPL-2.0-or-later",
        "Name": "Washi Watercolor",
        "Version": "0.2.0"
    },
    "X-Plasma-API": "5.0"
}
"""
    (OUT_DIR / "metadata.json").write_text(metadata, encoding="utf-8")

    plasmarc = """[Wallpaper]
defaultWallpaperTheme=WashiWatercolor
defaultFileSuffix=.png
defaultWidth=3840
defaultHeight=2160

[AdaptiveTransparency]
enabled=true

[ContrastEffect]
enabled=false
"""
    (OUT_DIR / "plasmarc").write_text(plasmarc, encoding="utf-8")

    if not COLOR_SCHEME_SRC.is_file():
        raise FileNotFoundError(f"Missing color scheme: {COLOR_SCHEME_SRC}")
    shutil.copyfile(COLOR_SCHEME_SRC, OUT_DIR / "colors")


def main() -> int:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    build_metadata_and_config()

    # Panel backgrounds (all adaptive transparency variants)
    for rel, alpha in [
        ("widgets/panel-background.svg", 1.0),
        ("solid/widgets/panel-background.svg", 1.0),
        ("opaque/widgets/panel-background.svg", 1.0),
        ("translucent/widgets/panel-background.svg", 0.90),
    ]:
        build_surface_card(
            rel,
            PANEL_BG,
            BORDER_SAND,
            WASHI_LIGHT,
            BORDER_LIGHT,
            fill_opacity=alpha,
            corner_cut=3,
            margin=4,
            include_thick=True,
            include_mask=True,
        )

    # Dialogs / Popups (Kickoff, System Tray, Calendar, Applets)
    for rel, alpha in [
        ("dialogs/background.svg", 0.95),
        ("opaque/dialogs/background.svg", 1.0),
    ]:
        build_surface_card(
            rel,
            CARD_BG,
            BORDER_UMBER,
            WASHI_LIGHT,
            BEVEL_SHADOW,
            fill_opacity=alpha,
            corner_cut=4,
            margin=4,
            include_thick=False,
            include_mask=True,
        )

    # Desktop widget card backgrounds
    for rel, alpha in [
        ("widgets/background.svg", 1.0),
        ("solid/widgets/background.svg", 1.0),
        ("translucent/widgets/background.svg", 0.88),
    ]:
        build_surface_card(
            rel,
            CARD_BG,
            BORDER_WARM,
            WASHI_LIGHT,
            BEVEL_SHADOW,
            fill_opacity=alpha,
            corner_cut=3,
            margin=6,
            include_thick=False,
            include_mask=True,
        )

    # Tooltips
    for rel, alpha in [
        ("widgets/tooltip.svg", 1.0),
        ("solid/widgets/tooltip.svg", 1.0),
        ("opaque/widgets/tooltip.svg", 1.0),
        ("translucent/widgets/tooltip.svg", 0.95),
    ]:
        build_surface_card(
            rel,
            TOOLTIP_BG,
            BORDER_SAND,
            WASHI_LIGHT,
            BORDER_LIGHT,
            fill_opacity=alpha,
            corner_cut=3,
            margin=6,
            include_thick=False,
            include_mask=True,
        )

    build_plasmoidheading()
    build_tasks()
    build_button()
    build_viewitem()
    build_tabbar()
    build_frame()
    build_lineedit()
    build_bar_meter("widgets/bar_meter_horizontal.svg", vertical=False)
    build_bar_meter("widgets/bar_meter_vertical.svg", vertical=True)
    build_slider()

    svgs = sorted(OUT_DIR.rglob("*.svg"))
    print(f"Built Plasma Desktop Style at {OUT_DIR} ({len(svgs)} SVGs + metadata.json, plasmarc, colors)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
