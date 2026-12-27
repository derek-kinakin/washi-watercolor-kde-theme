#!/usr/bin/env python3
"""Generate the WashiWatercolor Kvantum 1.1.6 theme from KvOxygen geometry.

Preserves all 346 named nine-patch SVG elements and the 4 #b74aff
menu-shadow-hint markers from /usr/share/Kvantum/KvOxygen/KvOxygen.svg while
remapping every visual color to the Washi Watercolor palette (zero pure white,
zero pure black, zero neutral R==G==B greys).
"""

from __future__ import annotations

import pathlib
import re
import sys
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", XLINK_NS)

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_SVG = pathlib.Path("/usr/share/Kvantum/KvOxygen/KvOxygen.svg")
SRC_KV = pathlib.Path("/usr/share/Kvantum/KvOxygen/KvOxygen.kvconfig")
OUT_DIR = ROOT / "kvantum" / "WashiWatercolor"
OUT_SVG = OUT_DIR / "WashiWatercolor.svg"
OUT_KV = OUT_DIR / "WashiWatercolor.kvconfig"

# Kvantum's invisible shadow hint marker MUST stay intact.
PROTECTED_HEX = {"#b74aff"}

# Complete deterministic 6-digit hex color mapping for KvOxygen.svg.
HEX6_MAP = {
    # Pure/near whites -> sunlit warm washi tones
    "#fafafa": "#faf6ec",
    "#eceaea": "#f5efe4",
    "#ebebeb": "#f2ece0",
    "#eae8e7": "#efe9de",
    "#e8e5e4": "#ede6da",
    # Light/mid greys -> warm washi parchment & sand-umber bevel shades
    "#dedbda": "#e8e0d2",
    "#dad6d4": "#e5dcd0",
    "#d2d2d2": "#dfd5c5",
    "#ccc7c4": "#d9cebc",
    "#cac5c1": "#d5c9b6",
    "#bebebe": "#cec1ae",
    "#beb8b4": "#cbbda9",
    "#bdb7b5": "#c7b9a5",
    "#b7b4b1": "#c3b4a0",
    "#b4b4b4": "#bfb09c",
    "#b3b3b5": "#bcb0a1",
    "#a8a4a2": "#b4a593",
    "#a0a0a0": "#ae9f8e",
    "#9e948e": "#a89989",
    "#9d9d9d": "#a49686",
    "#969696": "#9c8e80",
    "#918b87": "#948679",
    # Dark greys & blacks -> warm plum-umber & deep indigo-sumi ink
    "#7e7e7e": "#7c7072",
    "#7b7b7b": "#766a6d",
    "#6e6e6e": "#685e66",
    "#5a5a5a": "#554e5e",
    "#505050": "#4a4556",
    "#464646": "#403c4e",
    "#3c3c3c": "#373649",
    "#373737": "#313346",
    "#141414": "#2b3245",
    "#040404": "#262d40",
    # Oxygen blues -> Mt. Fuji cerulean watercolor blues
    "#749fcc": "#8db4d8",
    "#639bd7": "#7ba5ce",
    "#3880cc": "#5e8cc0",
    "#3176bf": "#4b77ad",
    "#2d6caf": "#3f699e",
    "#356393": "#385c8c",
    "#0078f0": "#5b8ec4",
    "#005ab4": "#2e5487",
    # Oxygen red -> Pagoda vermilion
    "#bf3131": "#b23839",
}

# 3-digit hex tokens (negative lookahead prevents corrupting 6-digit hexes).
HEX3_MAP = {
    "#fff": "#fbf7ee",
    "#000": "#232b3d",
    "#aaa": "#b8aa98",
}

GENERAL_OVERRIDES = {
    "author": "Washi Watercolor",
    "comment": "Plastique-inspired 3D depth with Japanese watercolor washi palette",
    "scroll_width": "16",
    "scroll_min_extent": "48",
    "scroll_arrows": "true",
    "transient_scrollbar": "false",
    "attach_active_tab": "true",
    "joined_inactive_tabs": "true",
    "progressbar_thickness": "14",
    "spread_progressbar": "false",
    "textless_progressbar": "false",
    "menu_shadow_depth": "7",
    "tooltip_shadow_depth": "6",
    "merge_menubar_with_toolbar": "false",
    "groupbox_top_label": "true",
    "square_combo_button": "true",
    "animate_states": "true",
    "respect_DE": "true",
}

SECTION_OVERRIDES = {
    "IndicatorSpinBox": [
        "inherits=PanelButtonCommand",
        "indicator.element=arrow",
        "frame.top=3",
        "frame.bottom=3",
        "frame.left=3",
        "frame.right=3",
        "indicator.size=10",
        "text.margin.left=5",
        "text.margin.right=5",
        "text.normal.color=#2B3245",
    ],
    "ItemView": [
        "inherits=PanelButtonCommand",
        "text.margin=true",
        "frame.element=itemview",
        "interior.element=itemview",
        "frame.top=2",
        "frame.bottom=2",
        "frame.left=2",
        "frame.right=2",
        "text.margin.top=0",
        "text.margin.bottom=0",
        "text.margin.left=2",
        "text.margin.right=2",
        "text.normal.color=#2B3245",
        "text.focus.color=#33669E",
        "text.press.color=#FAF6EC",
        "text.toggle.color=#2B3245",
        "frame.expansion=6",
    ],
    "LineEdit": [
        "inherits=PanelButtonCommand",
        "frame.element=lineedit",
        "interior.element=lineedit",
        "text.margin.left=5",
        "text.margin.right=5",
    ],
    "Scrollbar": [
        "inherits=PanelButtonCommand",
        "indicator.element=arrow",
        "indicator.size=12",
        "frame.expansion=0",
    ],
    "ScrollbarGroove": [
        "inherits=PanelButtonCommand",
        "frame=true",
        "interior=true",
        "frame.element=groove",
        "interior.element=groove",
        "frame.top=3",
        "frame.bottom=3",
        "frame.left=3",
        "frame.right=3",
        "frame.expansion=0",
    ],
    "ScrollbarSlider": [
        "inherits=PanelButtonCommand",
        "frame=true",
        "interior=true",
        "frame.element=scrollbarslider",
        "interior.element=scrollbarslider",
        "indicator.element=grip",
        "indicator.size=10",
        "frame.top=4",
        "frame.bottom=4",
        "frame.left=4",
        "frame.right=4",
        "frame.expansion=0",
    ],
    "ToolTip": [
        "inherits=GenericFrame",
        "frame.top=4",
        "frame.bottom=4",
        "frame.left=4",
        "frame.right=4",
        "interior=true",
        "text.shadow=0",
        "text.margin=0",
        "text.normal.color=#2B3245",
        "interior.element=tooltip",
        "frame.element=tooltip",
        "frame.expansion=0",
    ],
}

GENERAL_COLORS = {
    "window.color": "#EFE9DE",
    "base.color": "#FAF6EC",
    "alt.base.color": "#F2ECE0",
    "button.color": "#EDE5D7",
    "light.color": "#FBF7EE",
    "mid.light.color": "#F4EFE4",
    "dark.color": "#8E7F72",
    "mid.color": "#C5B9A7",
    "highlight.color": "#4B77AD",
    "inactive.highlight.color": "#B86662",
    "text.color": "#2B3245",
    "window.text.color": "#2B3245",
    "button.text.color": "#2B3245",
    "disabled.text.color": "#8E848C",
    "tooltip.base.color": "#FAF5E8",
    "tooltip.text.color": "#2B3245",
    "highlight.text.color": "#FAF6EC",
    "link.color": "#33669E",
    "link.visited.color": "#7E557B",
    "progress.indicator.text.color": "#FAF6EC",
}

KV_COLOR_VALUE_MAP = {
    "black": "#2B3245",
    "white": "#FAF6EC",
    "#00000073": "#2B324573",
    "#000000c8": "#2B3245C8",
    "#0052aa": "#33669E",
    "#787878": "#5D5564",
    "#0057ae": "#33669E",
    "#452886": "#7E557B",
}


def _svg_rect(parent: ET.Element, x: int, y: int, w: int, h: int, fill: str, extra: str = "") -> None:
    style = f"fill:{fill}" + (f";{extra}" if extra else "")
    ET.SubElement(
        parent,
        f"{{{SVG_NS}}}rect",
        {"x": str(x), "y": str(y), "width": str(w), "height": str(h), "style": style},
    )


def _add_groove_9patch(parent: ET.Element, prefix: str, x: int, y: int, inner: int = 24) -> None:
    """Build a complete 9-patch recessed Plastique scrollbar groove (3px frame)."""
    f = 3
    interior = "#e3dacb"
    outer = "#b4a593"
    shadow = "#cfc3b2"
    rim = "#f2ece0"

    # Center interior
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": prefix})
    _svg_rect(g, x + f, y + f, inner, inner, interior)

    # Top-left (3x3)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-topleft"})
    _svg_rect(g, x, y, f, f, interior)
    _svg_rect(g, x, y, f, 1, outer)
    _svg_rect(g, x, y, 1, f, outer)
    _svg_rect(g, x + 1, y + 1, 2, 1, shadow)
    _svg_rect(g, x + 1, y + 2, 1, 1, shadow)

    # Top (inner x 3)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-top"})
    _svg_rect(g, x + f, y, inner, 1, outer)
    _svg_rect(g, x + f, y + 1, inner, 1, shadow)
    _svg_rect(g, x + f, y + 2, inner, 1, interior)

    # Top-right (3x3)
    rx = x + f + inner
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-topright"})
    _svg_rect(g, rx, y, f, f, interior)
    _svg_rect(g, rx, y, f, 1, outer)
    _svg_rect(g, rx + 2, y, 1, f, outer)
    _svg_rect(g, rx, y + 1, 2, 1, shadow)
    _svg_rect(g, rx + 1, y + 2, 1, 1, rim)

    # Left (3 x inner)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-left"})
    _svg_rect(g, x, y + f, 1, inner, outer)
    _svg_rect(g, x + 1, y + f, 1, inner, shadow)
    _svg_rect(g, x + 2, y + f, 1, inner, interior)

    # Right (3 x inner)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-right"})
    _svg_rect(g, rx, y + f, 1, inner, interior)
    _svg_rect(g, rx + 1, y + f, 1, inner, rim)
    _svg_rect(g, rx + 2, y + f, 1, inner, outer)

    # Bottom-left (3x3)
    by = y + f + inner
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottomleft"})
    _svg_rect(g, x, by, f, f, interior)
    _svg_rect(g, x, by, 1, f, outer)
    _svg_rect(g, x, by + 2, f, 1, outer)
    _svg_rect(g, x + 1, by, 1, 1, shadow)
    _svg_rect(g, x + 1, by + 1, 2, 1, rim)

    # Bottom (inner x 3)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottom"})
    _svg_rect(g, x + f, by, inner, 1, interior)
    _svg_rect(g, x + f, by + 1, inner, 1, rim)
    _svg_rect(g, x + f, by + 2, inner, 1, outer)

    # Bottom-right (3x3)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottomright"})
    _svg_rect(g, rx, by, f, f, interior)
    _svg_rect(g, rx, by + 2, f, 1, outer)
    _svg_rect(g, rx + 2, by, 1, f, outer)
    _svg_rect(g, rx + 1, by, 1, 2, rim)
    _svg_rect(g, rx, by + 1, 1, 1, rim)


def _add_slider_9patch(
    parent: ET.Element,
    prefix: str,
    x: int,
    y: int,
    interior: str,
    border: str,
    tl_bevel: str,
    br_bevel: str,
    corner: str = "#e3dacb",
    inner: int = 24,
) -> None:
    """Build a complete 9-patch raised Plastique scrollbar slider (4px frame)."""
    f = 4
    rx = x + f + inner
    by = y + f + inner

    # Center interior
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": prefix})
    _svg_rect(g, x + f, y + f, inner, inner, interior)

    # Top-left (4x4)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-topleft"})
    _svg_rect(g, x, y, f, f, interior)
    _svg_rect(g, x, y, f, 1, border)
    _svg_rect(g, x, y, 1, f, border)
    _svg_rect(g, x, y, 1, 1, corner)
    _svg_rect(g, x + 1, y + 1, 3, 1, tl_bevel)
    _svg_rect(g, x + 1, y + 2, 1, 2, tl_bevel)

    # Top (inner x 4)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-top"})
    _svg_rect(g, x + f, y, inner, 1, border)
    _svg_rect(g, x + f, y + 1, inner, 1, tl_bevel)
    _svg_rect(g, x + f, y + 2, inner, 2, interior)

    # Top-right (4x4)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-topright"})
    _svg_rect(g, rx, y, f, f, interior)
    _svg_rect(g, rx, y, f, 1, border)
    _svg_rect(g, rx + 3, y, 1, f, border)
    _svg_rect(g, rx + 3, y, 1, 1, corner)
    _svg_rect(g, rx, y + 1, 2, 1, tl_bevel)
    _svg_rect(g, rx + 2, y + 1, 1, 3, br_bevel)

    # Left (4 x inner)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-left"})
    _svg_rect(g, x, y + f, 1, inner, border)
    _svg_rect(g, x + 1, y + f, 1, inner, tl_bevel)
    _svg_rect(g, x + 2, y + f, 2, inner, interior)

    # Right (4 x inner)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-right"})
    _svg_rect(g, rx, y + f, 2, inner, interior)
    _svg_rect(g, rx + 2, y + f, 1, inner, br_bevel)
    _svg_rect(g, rx + 3, y + f, 1, inner, border)

    # Bottom-left (4x4)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottomleft"})
    _svg_rect(g, x, by, f, f, interior)
    _svg_rect(g, x, by, 1, f, border)
    _svg_rect(g, x, by + 3, f, 1, border)
    _svg_rect(g, x, by + 3, 1, 1, corner)
    _svg_rect(g, x + 1, by, 1, 3, tl_bevel)
    _svg_rect(g, x + 2, by + 2, 2, 1, br_bevel)

    # Bottom (inner x 4)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottom"})
    _svg_rect(g, x + f, by, inner, 2, interior)
    _svg_rect(g, x + f, by + 2, inner, 1, br_bevel)
    _svg_rect(g, x + f, by + 3, inner, 1, border)

    # Bottom-right (4x4)
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottomright"})
    _svg_rect(g, rx, by, f, f, interior)
    _svg_rect(g, rx, by + 3, f, 1, border)
    _svg_rect(g, rx + 3, by, 1, f, border)
    _svg_rect(g, rx + 3, by + 3, 1, 1, corner)
    _svg_rect(g, rx, by + 2, 3, 1, br_bevel)
    _svg_rect(g, rx + 2, by, 1, 2, br_bevel)


def _add_grip(parent: ET.Element, elem_id: str, x: int, y: int, dot_color: str) -> None:
    """Build a 12x12 symmetrical 3x3 Plastique embossed grip indicator."""
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": elem_id})
    _svg_rect(g, x, y, 12, 12, "#efe9de", "fill-opacity:0")
    for dy in (2, 5, 8):
        for dx in (2, 5, 8):
            _svg_rect(g, x + dx + 1, y + dy + 1, 1, 1, "#fbf7ee")
            _svg_rect(g, x + dx, y + dy, 1, 1, dot_color)


def _restyle_itemview_toggled(root: ET.Element) -> None:
    """Switch unfocused/sidebar itemview-toggled highlight to Pale Fuji Sky Wash."""
    defs = root.find(f"{{{SVG_NS}}}defs")
    if defs is None:
        raise ValueError("Missing <defs> element in SVG")

    fuji_grad = ET.SubElement(defs, f"{{{SVG_NS}}}linearGradient", {"id": "washiFujiSkyToggledGrad"})
    ET.SubElement(fuji_grad, f"{{{SVG_NS}}}stop", {"offset": "0", "style": "stop-color:#bdd6ea"})
    ET.SubElement(fuji_grad, f"{{{SVG_NS}}}stop", {"offset": "1", "style": "stop-color:#d7e6f3"})

    target_grads = {"linearGradient6720", "linearGradient6722", "linearGradient6421"}
    retargeted = set()
    border_styles = {
        "itemview-toggled-top": "fill:#8cb1d4;fill-rule:evenodd",
        "itemview-toggled-topleft": "fill:#8cb1d4;fill-rule:evenodd",
        "itemview-toggled-topright": "fill:#8cb1d4;fill-rule:evenodd",
        "itemview-toggled-bottom": "fill:#739cc4;fill-rule:evenodd",
        "itemview-toggled-bottomleft": "fill:#739cc4;fill-rule:evenodd",
        "itemview-toggled-bottomright": "fill:#739cc4;fill-rule:evenodd",
    }
    restyled_borders = set()

    for elem in root.iter():
        eid = elem.attrib.get("id", "")
        if eid in target_grads:
            elem.attrib[f"{{{XLINK_NS}}}href"] = "#washiFujiSkyToggledGrad"
            retargeted.add(eid)
        elif eid in border_styles:
            elem.attrib["style"] = border_styles[eid]
            restyled_borders.add(eid)

    missing_grads = target_grads - retargeted
    missing_borders = set(border_styles) - restyled_borders
    if missing_grads:
        raise ValueError(f"Missing itemview-toggled gradients: {sorted(missing_grads)}")
    if missing_borders:
        raise ValueError(f"Missing itemview-toggled border slices: {sorted(missing_borders)}")

    print("Restyled itemview-toggled highlight to Pale Fuji Sky Wash")


def _svg_path(parent: ET.Element, d: str, style: str) -> None:
    ET.SubElement(parent, f"{{{SVG_NS}}}path", {"d": d, "style": style})


def _add_tooltip_corner_frame(parent: ET.Element, cx: int, cy: int, which: str) -> None:
    """Draw a 4x4 rounded (r=3) warm-cream tooltip corner frame using filled paths only.

    Using stroke-free filled paths guarantees QSvgRenderer::boundsOnElement() returns
    exact integer slice dimensions without QtSvg inflating bounds by stroke-width/2.
    """
    fill = "#faf5e8"
    border = "#9c8e80"
    hi = "#fbf7ee"
    sh = "#c5b9a7"
    s2 = 0.70710678  # sqrt(2)/2

    if which == "tl":
        fill_d = f"M {cx + 3},{cy} H {cx + 4} V {cy + 4} H {cx} V {cy + 3} A 3,3 0 0 1 {cx + 3},{cy} Z"
        border_d = (
            f"M {cx + 3},{cy} H {cx + 4} V {cy + 1} H {cx + 3}"
            f" A 2,2 0 0 0 {cx + 1},{cy + 3} V {cy + 4} H {cx} V {cy + 3}"
            f" A 3,3 0 0 1 {cx + 3},{cy} Z"
        )
        bevel_parts = [
            (
                f"M {cx + 3},{cy + 1} H {cx + 4} V {cy + 2} H {cx + 3}"
                f" A 1,1 0 0 0 {cx + 2},{cy + 3} V {cy + 4} H {cx + 1} V {cy + 3}"
                f" A 2,2 0 0 1 {cx + 3},{cy + 1} Z",
                hi,
                "0.85",
            ),
        ]
    elif which == "tr":
        ox, oy = cx + 1 + 2 * s2, cy + 3 - 2 * s2
        ix, iy = cx + 1 + s2, cy + 3 - s2
        fill_d = f"M {cx},{cy} H {cx + 1} A 3,3 0 0 1 {cx + 4},{cy + 3} V {cy + 4} H {cx} Z"
        border_d = (
            f"M {cx},{cy} H {cx + 1} A 3,3 0 0 1 {cx + 4},{cy + 3} V {cy + 4}"
            f" H {cx + 3} V {cy + 3} A 2,2 0 0 0 {cx + 1},{cy + 1} H {cx} Z"
        )
        bevel_parts = [
            (
                f"M {cx},{cy + 1} H {cx + 1} A 2,2 0 0 1 {ox:.4f},{oy:.4f}"
                f" L {ix:.4f},{iy:.4f} A 1,1 0 0 0 {cx + 1},{cy + 2} H {cx} Z",
                hi,
                "0.85",
            ),
            (
                f"M {ox:.4f},{oy:.4f} A 2,2 0 0 1 {cx + 3},{cy + 3} V {cy + 4}"
                f" H {cx + 2} V {cy + 3} A 1,1 0 0 0 {ix:.4f},{iy:.4f} Z",
                sh,
                "0.65",
            ),
        ]
    elif which == "bl":
        ox, oy = cx + 3 - 2 * s2, cy + 1 + 2 * s2
        ix, iy = cx + 3 - s2, cy + 1 + s2
        fill_d = f"M {cx},{cy} H {cx + 4} V {cy + 4} H {cx + 3} A 3,3 0 0 1 {cx},{cy + 1} Z"
        border_d = (
            f"M {cx},{cy} H {cx + 1} V {cy + 1} A 2,2 0 0 0 {cx + 3},{cy + 3}"
            f" H {cx + 4} V {cy + 4} H {cx + 3} A 3,3 0 0 1 {cx},{cy + 1} Z"
        )
        bevel_parts = [
            (
                f"M {cx + 1},{cy} H {cx + 2} V {cy + 1} A 1,1 0 0 0 {ix:.4f},{iy:.4f}"
                f" L {ox:.4f},{oy:.4f} A 2,2 0 0 1 {cx + 1},{cy + 1} Z",
                hi,
                "0.85",
            ),
            (
                f"M {ox:.4f},{oy:.4f} A 2,2 0 0 0 {cx + 3},{cy + 3} H {cx + 4}"
                f" V {cy + 2} H {cx + 3} A 1,1 0 0 1 {ix:.4f},{iy:.4f} Z",
                sh,
                "0.65",
            ),
        ]
    else:
        fill_d = f"M {cx},{cy} H {cx + 4} V {cy + 1} A 3,3 0 0 1 {cx + 1},{cy + 4} H {cx} Z"
        border_d = (
            f"M {cx + 3},{cy} H {cx + 4} V {cy + 1} A 3,3 0 0 1 {cx + 1},{cy + 4}"
            f" H {cx} V {cy + 3} H {cx + 1} A 2,2 0 0 0 {cx + 3},{cy + 1} Z"
        )
        bevel_parts = [
            (
                f"M {cx + 2},{cy} H {cx + 3} V {cy + 1} A 2,2 0 0 1 {cx + 1},{cy + 3}"
                f" H {cx} V {cy + 2} H {cx + 1} A 1,1 0 0 0 {cx + 2},{cy + 1} Z",
                sh,
                "0.65",
            ),
        ]

    _svg_path(parent, fill_d, f"fill:{fill};stroke:none")
    for bd, bcol, bop in bevel_parts:
        _svg_path(parent, bd, f"fill:{bcol};fill-opacity:{bop};stroke:none")
    _svg_path(parent, border_d, f"fill:{border};stroke:none")


def _add_tooltip_widgets(root: ET.Element) -> None:
    """Add all 21 Kvantum warm-cream tooltip elements (9-patch + shadows + hints)."""
    defs = root.find(f"{{{SVG_NS}}}defs")
    if defs is None:
        raise ValueError("Missing <defs> element in SVG")

    fill = "#faf5e8"
    border = "#9c8e80"
    hi = "#fbf7ee"
    sh = "#c5b9a7"
    shadow_ink = "#232b3d"

    f = 4
    inner = 32
    r = 3

    # 1. tooltip-normal* 9-patch at (24, 1340)
    nx, ny = 24, 1340
    nrx = nx + f + inner
    nby = ny + f + inner

    tt_group = ET.SubElement(root, f"{{{SVG_NS}}}g", {"id": "washi-tooltip-widgets"})

    ET.SubElement(
        tt_group,
        f"{{{SVG_NS}}}rect",
        {
            "id": "tooltip-normal",
            "x": str(nx + f),
            "y": str(ny + f),
            "width": str(inner),
            "height": str(inner),
            "style": f"fill:{fill};stroke:none",
        },
    )

    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-normal-top"})
    _svg_rect(g, nx + f, ny, inner, f, fill)
    _svg_rect(g, nx + f, ny, inner, 1, border)
    _svg_rect(g, nx + f, ny + 1, inner, 1, hi, "fill-opacity:0.85")

    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-normal-bottom"})
    _svg_rect(g, nx + f, nby, inner, f, fill)
    _svg_rect(g, nx + f, nby + 2, inner, 1, sh, "fill-opacity:0.65")
    _svg_rect(g, nx + f, nby + 3, inner, 1, border)

    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-normal-left"})
    _svg_rect(g, nx, ny + f, f, inner, fill)
    _svg_rect(g, nx, ny + f, 1, inner, border)
    _svg_rect(g, nx + 1, ny + f, 1, inner, hi, "fill-opacity:0.85")

    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-normal-right"})
    _svg_rect(g, nrx, ny + f, f, inner, fill)
    _svg_rect(g, nrx + 2, ny + f, 1, inner, sh, "fill-opacity:0.65")
    _svg_rect(g, nrx + 3, ny + f, 1, inner, border)

    for which, cx, cy in [
        ("tl", nx, ny),
        ("tr", nrx, ny),
        ("bl", nx, nby),
        ("br", nrx, nby),
    ]:
        suffix = {"tl": "topleft", "tr": "topright", "bl": "bottomleft", "br": "bottomright"}[which]
        g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": f"tooltip-normal-{suffix}"})
        _svg_rect(g, cx, cy, f, f, fill, "fill-opacity:0")
        _add_tooltip_corner_frame(g, cx, cy, which)

    # 2. tooltip-shadow-* slices at (120, 1336) with st=4, sl=6, sr=6, sb=6
    st, sl, sr, sb = 4, 6, 6, 6
    sx, sy = 120, 1336
    fx0 = sx + sl
    fx1 = fx0 + f
    fx2 = fx1 + inner
    fx3 = fx2 + f
    fx4 = fx3 + sr
    fy0 = sy + st
    fy1 = fy0 + f
    fy2 = fy1 + inner
    fy3 = fy2 + f
    fy4 = fy3 + sb

    def _add_lin_grad(gid: str, x1: float, y1: float, x2: float, y2: float, peak_alpha: float) -> None:
        lg = ET.SubElement(
            defs,
            f"{{{SVG_NS}}}linearGradient",
            {
                "id": gid,
                "gradientUnits": "userSpaceOnUse",
                "x1": f"{x1:g}",
                "y1": f"{y1:g}",
                "x2": f"{x2:g}",
                "y2": f"{y2:g}",
            },
        )
        ET.SubElement(lg, f"{{{SVG_NS}}}stop", {"offset": "0", "style": f"stop-color:{shadow_ink};stop-opacity:{peak_alpha:g}"})
        ET.SubElement(lg, f"{{{SVG_NS}}}stop", {"offset": "0.5", "style": f"stop-color:{shadow_ink};stop-opacity:{peak_alpha * 0.35:g}"})
        ET.SubElement(lg, f"{{{SVG_NS}}}stop", {"offset": "1", "style": f"stop-color:{shadow_ink};stop-opacity:0"})

    def _add_rad_grad(gid: str, cx: float, cy: float, rx: float, ry: float, peak_alpha: float) -> None:
        inner_offset = r / max(rx, ry) if rx == ry else r / rx
        attrs: dict[str, str] = {
            "id": gid,
            "gradientUnits": "userSpaceOnUse",
            "cx": "0",
            "cy": "0",
            "r": "1",
            "gradientTransform": f"translate({cx:g},{cy:g}) scale({rx:g},{ry:g})",
        }
        rg = ET.SubElement(defs, f"{{{SVG_NS}}}radialGradient", attrs)
        ET.SubElement(rg, f"{{{SVG_NS}}}stop", {"offset": "0", "style": f"stop-color:{shadow_ink};stop-opacity:{peak_alpha:g}"})
        ET.SubElement(rg, f"{{{SVG_NS}}}stop", {"offset": f"{inner_offset:.4f}", "style": f"stop-color:{shadow_ink};stop-opacity:{peak_alpha:g}"})
        mid_offset = inner_offset + (1.0 - inner_offset) * 0.5
        ET.SubElement(rg, f"{{{SVG_NS}}}stop", {"offset": f"{mid_offset:.4f}", "style": f"stop-color:{shadow_ink};stop-opacity:{peak_alpha * 0.35:g}"})
        ET.SubElement(rg, f"{{{SVG_NS}}}stop", {"offset": "1", "style": f"stop-color:{shadow_ink};stop-opacity:0"})

    _add_lin_grad("washiTooltipShadowTop", fx1, fy0, fx1, sy, 0.16)
    _add_lin_grad("washiTooltipShadowBottom", fx1, fy3, fx1, fy4, 0.28)
    _add_lin_grad("washiTooltipShadowLeft", fx0, fy1, sx, fy1, 0.20)
    _add_lin_grad("washiTooltipShadowRight", fx3, fy1, fx4, fy1, 0.22)

    _add_rad_grad("washiTooltipShadowTL", fx0 + r, fy0 + r, r + sl, r + st, 0.18)
    _add_rad_grad("washiTooltipShadowTR", fx3 - r, fy0 + r, r + sr, r + st, 0.19)
    _add_rad_grad("washiTooltipShadowBL", fx0 + r, fy3 - r, r + sl, r + sb, 0.24)
    _add_rad_grad("washiTooltipShadowBR", fx3 - r, fy3 - r, r + sr, r + sb, 0.26)

    # Top shadow+frame (32 x 8)
    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-shadow-top"})
    _svg_rect(g, fx1, sy, inner, st + f, fill, "fill-opacity:0")
    _svg_rect(g, fx1, sy, inner, st, "url(#washiTooltipShadowTop)")
    _svg_rect(g, fx1, fy0, inner, f, fill)
    _svg_rect(g, fx1, fy0, inner, 1, border)
    _svg_rect(g, fx1, fy0 + 1, inner, 1, hi, "fill-opacity:0.85")

    # Bottom frame+shadow (32 x 10)
    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-shadow-bottom"})
    _svg_rect(g, fx1, fy2, inner, f + sb, fill, "fill-opacity:0")
    _svg_rect(g, fx1, fy3, inner, sb, "url(#washiTooltipShadowBottom)")
    _svg_rect(g, fx1, fy2, inner, f, fill)
    _svg_rect(g, fx1, fy2 + 2, inner, 1, sh, "fill-opacity:0.65")
    _svg_rect(g, fx1, fy2 + 3, inner, 1, border)

    # Left shadow+frame (10 x 32)
    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-shadow-left"})
    _svg_rect(g, sx, fy1, sl + f, inner, fill, "fill-opacity:0")
    _svg_rect(g, sx, fy1, sl, inner, "url(#washiTooltipShadowLeft)")
    _svg_rect(g, fx0, fy1, f, inner, fill)
    _svg_rect(g, fx0, fy1, 1, inner, border)
    _svg_rect(g, fx0 + 1, fy1, 1, inner, hi, "fill-opacity:0.85")

    # Right frame+shadow (10 x 32)
    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-shadow-right"})
    _svg_rect(g, fx2, fy1, f + sr, inner, fill, "fill-opacity:0")
    _svg_rect(g, fx3, fy1, sr, inner, "url(#washiTooltipShadowRight)")
    _svg_rect(g, fx2, fy1, f, inner, fill)
    _svg_rect(g, fx2 + 2, fy1, 1, inner, sh, "fill-opacity:0.65")
    _svg_rect(g, fx2 + 3, fy1, 1, inner, border)

    # Corner shadow+frame slices
    corner_specs = [
        ("tl", "topleft", sx, sy, sl + f, st + f, fx0, fy0, "url(#washiTooltipShadowTL)"),
        ("tr", "topright", fx2, sy, f + sr, st + f, fx2, fy0, "url(#washiTooltipShadowTR)"),
        ("bl", "bottomleft", sx, fy2, sl + f, f + sb, fx0, fy2, "url(#washiTooltipShadowBL)"),
        ("br", "bottomright", fx2, fy2, f + sr, f + sb, fx2, fy2, "url(#washiTooltipShadowBR)"),
    ]
    for which, suffix, gx, gy, gw, gh, cx, cy, grad in corner_specs:
        g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": f"tooltip-shadow-{suffix}"})
        _svg_rect(g, gx, gy, gw, gh, fill, "fill-opacity:0")
        _svg_rect(g, gx, gy, gw, gh, grad)
        _add_tooltip_corner_frame(g, cx, cy, which)

    # 3. 4 unrotated Kvantum shadow hint markers (#b74aff)
    for hid, hx, hy, hw, hh in [
        ("tooltip-shadow-hint-top", 200, 1340, 2, st),
        ("tooltip-shadow-hint-bottom", 206, 1340, 2, sb),
        ("tooltip-shadow-hint-left", 212, 1340, sl, 2),
        ("tooltip-shadow-hint-right", 222, 1340, sr, 2),
    ]:
        ET.SubElement(
            tt_group,
            f"{{{SVG_NS}}}rect",
            {
                "id": hid,
                "x": str(hx),
                "y": str(hy),
                "width": str(hw),
                "height": str(hh),
                "style": "fill:#b74aff;stroke:none",
            },
        )

    print("Added 21 warm-cream Kvantum tooltip SVG elements")


def _replace_scrollbar_svg_elements(svg_text: str) -> str:
    """Replace KvOxygen's incomplete 12px scrollbar slices, restyle itemview-toggled, and add tooltips."""
    root = ET.fromstring(svg_text)
    _restyle_itemview_toggled(root)

    # Remove all elements whose id starts with groove-normal or scrollbarslider-.
    removed = 0
    for parent in list(root.iter()):
        for child in list(parent):
            eid = child.attrib.get("id", "")
            if eid.startswith("groove-normal") or eid.startswith("scrollbarslider-"):
                parent.remove(child)
                removed += 1

    # Expand canvas height to house complete 9-patch scrollbar and tooltip assets.
    root.attrib["width"] = "450"
    root.attrib["height"] = "1440"

    sb_group = ET.SubElement(root, f"{{{SVG_NS}}}g", {"id": "washi-scrollbar-widgets"})
    _add_groove_9patch(sb_group, "groove-normal", 24, 1264, inner=24)
    _add_slider_9patch(
        sb_group,
        "scrollbarslider-normal",
        84,
        1264,
        interior="#efe9de",
        border="#9c8e80",
        tl_bevel="#fbf7ee",
        br_bevel="#c5b9a7",
        corner="#e3dacb",
        inner=24,
    )
    _add_slider_9patch(
        sb_group,
        "scrollbarslider-focused",
        148,
        1264,
        interior="#d7e6f3",
        border="#4b77ad",
        tl_bevel="#fbf7ee",
        br_bevel="#9ac0df",
        corner="#e3dacb",
        inner=24,
    )
    _add_slider_9patch(
        sb_group,
        "scrollbarslider-pressed",
        212,
        1264,
        interior="#bfd6eb",
        border="#2e5487",
        tl_bevel="#7ba5ce",
        br_bevel="#e8f0f7",
        corner="#e3dacb",
        inner=24,
    )
    _add_grip(sb_group, "grip-normal", 284, 1274, "#8e7f72")
    _add_grip(sb_group, "grip-focused", 316, 1274, "#385c8c")
    _add_grip(sb_group, "grip-pressed", 348, 1274, "#2e5487")

    _add_tooltip_widgets(root)

    print(f"Replaced {removed} incomplete KvOxygen scrollbar elements with 39 full 9-patch elements")
    return ET.tostring(root, encoding="unicode", xml_declaration=False)


def build_svg() -> None:
    if not SRC_SVG.is_file():
        raise FileNotFoundError(f"Missing reference SVG: {SRC_SVG}")
    text = SRC_SVG.read_text(encoding="utf-8")

    # Sanity-check every 6-digit hex token is either mapped or protected.
    found6 = {m.lower() for m in re.findall(r"#[0-9a-fA-F]{6}", text)}
    unmapped6 = sorted(found6 - set(HEX6_MAP) - PROTECTED_HEX)
    if unmapped6:
        raise ValueError(f"Unmapped 6-digit hex colors in KvOxygen.svg: {unmapped6}")

    # Replace 6-digit hex colors via single-pass regex.
    hex6_re = re.compile(r"#[0-9a-fA-F]{6}(?![0-9a-fA-F])")

    def repl6(match: re.Match[str]) -> str:
        tok = match.group(0).lower()
        if tok in PROTECTED_HEX:
            return tok
        return HEX6_MAP[tok]

    text = hex6_re.sub(repl6, text)

    # Replace 3-digit hex tokens without touching 6-digit hex codes.
    hex3_re = re.compile(r"#(?:fff|000|aaa)(?![0-9a-fA-F])", re.IGNORECASE)
    text = hex3_re.sub(lambda m: HEX3_MAP[m.group(0).lower()], text)

    # Replace incomplete 12px scrollbar elements with complete 9-patch Plastique elements.
    text = _replace_scrollbar_svg_elements(text)

    attribution = (
        "<!-- WashiWatercolor Kvantum SVG: derived from Tsu Jan's GPLv3 "
        "KvOxygen.svg nine-patch geometry, remapped to the Washi Watercolor "
        "Japanese watercolor palette (no pure white, black, or neutral grey), "
        "with custom 9-patch Plastique scrollbar elements. -->\n"
    )
    if text.startswith("<?xml"):
        decl_end = text.index("?>") + 2
        text = text[:decl_end] + "\n" + attribution + text[decl_end:].lstrip("\n")
    else:
        text = attribution + text

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(text, encoding="utf-8")
    print(f"Wrote {OUT_SVG} ({len(text)} bytes)")


def build_kvconfig() -> None:
    if not SRC_KV.is_file():
        raise FileNotFoundError(f"Missing reference kvconfig: {SRC_KV}")
    lines = SRC_KV.read_text(encoding="utf-8").splitlines()

    section = ""
    out_lines: list[str] = [
        "# WashiWatercolor Kvantum 1.1.6 configuration",
        "# Derived from Tsu Jan's KvOxygen.kvconfig with Qt Plastique + Washi Watercolor refinements.",
        "",
    ]
    seen_general: set[str] = set()
    seen_colors: set[str] = set()
    seen_sections: set[str] = set()

    def flush_missing_general() -> None:
        for k, v in GENERAL_OVERRIDES.items():
            if k not in seen_general:
                out_lines.append(f"{k}={v}")
                seen_general.add(k)

    def flush_missing_colors() -> None:
        for k, v in GENERAL_COLORS.items():
            if k not in seen_colors:
                out_lines.append(f"{k}={v}")
                seen_colors.add(k)

    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            if section == "%General":
                flush_missing_general()
            elif section == "GeneralColors":
                flush_missing_colors()
            section = stripped[1:-1]
            seen_sections.add(section)
            out_lines.append(raw)
            if section in SECTION_OVERRIDES:
                out_lines.extend(SECTION_OVERRIDES[section])
            continue

        if section in SECTION_OVERRIDES:
            if stripped == "":
                out_lines.append(raw)
            continue

        if "=" in raw and not stripped.startswith("#"):
            key, val = raw.split("=", 1)
            key_s = key.strip()
            val_s = val.strip()

            if section == "%General" and key_s in GENERAL_OVERRIDES:
                out_lines.append(f"{key_s}={GENERAL_OVERRIDES[key_s]}")
                seen_general.add(key_s)
                continue

            if section == "GeneralColors" and key_s in GENERAL_COLORS:
                out_lines.append(f"{key_s}={GENERAL_COLORS[key_s]}")
                seen_colors.add(key_s)
                continue

            if "color" in key_s.lower():
                mapped = KV_COLOR_VALUE_MAP.get(val_s.lower())
                if mapped is not None:
                    out_lines.append(f"{key_s}={mapped}")
                    continue

        out_lines.append(raw)

    if section == "%General":
        flush_missing_general()
    elif section == "GeneralColors":
        flush_missing_colors()

    for sec_name, sec_lines in SECTION_OVERRIDES.items():
        if sec_name not in seen_sections:
            out_lines.append("")
            out_lines.append(f"[{sec_name}]")
            out_lines.extend(sec_lines)

    out_text = "\n".join(out_lines) + "\n"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_KV.write_text(out_text, encoding="utf-8")
    print(f"Wrote {OUT_KV} ({len(out_text)} bytes)")


def main() -> int:
    build_svg()
    build_kvconfig()
    return 0


if __name__ == "__main__":
    sys.exit(main())
