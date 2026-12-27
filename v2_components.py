"""Reusable Pure-Native PowerPoint UI, Diagram, Callout, Table & Chart Primitives for OUC Kinetic V2.

Strictly enforces OUC Kinetic V2 visual governance:
  - 4-color palette: #FFFFFF / #F2F5FA + #0B152E / #102044 + #0E4FA8 / #00A8E8 / #6BD4FA + <3% #F5C400
  - Zero magenta/purple, zero rainbows, zero emojis/icons/wingdings, zero drop-shadow clutter
  - Typography: Noto Sans SC (a:ea) + Arial (a:latin / a:cs) everywhere (zero Source Code Pro)
  - 100% native editable PPTX shapes, connectors, freeform callout lines, tables, and Excel-backed charts
  - Safe content grid: x = 0.375 .. 12.958 in (width 12.583 in), y = 0.94 .. 6.98 in (height 6.04 in)
"""

from __future__ import annotations

from typing import Iterable, List, Sequence, Tuple

from lxml import etree
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

from v2_config import (
    ABYSS_INK,
    COBALT_MID,
    DEEP_NAVY,
    FONT_CN,
    FONT_EN,
    GRID_ICE,
    ICE_CYAN,
    OCEAN_CYAN,
    OUC_COBALT,
    PAPER_BG,
    PAPER_EDGE,
    SIGNAL_YELLOW,
    SLATE_BLUE,
    SURFACE_WHITE,
    hex_rgb,
)

# Locked Content Safe Area (aligned pixel-exact to Header left badge 0.375 in & right FISE logo 12.958 in)
SAFE_L = 0.375
SAFE_R = 12.958
SAFE_W = SAFE_R - SAFE_L  # 12.583 in
SAFE_T = 0.940
SAFE_B = 6.980
SAFE_H = SAFE_B - SAFE_T  # 6.040 in

# Derived muted helper tints strictly inside the cold-paper / marine-navy gamut
TINT_CYAN_SOFT = "#EAF7FD"
TINT_COBALT_SOFT = "#EAF1FB"
TINT_YELLOW_SOFT = "#FFF8DB"
TINT_INK_SUB = "#243B64"
MUTED_BORDER = "#D4E0EE"
TEXT_BODY = "#1D2F4D"
TEXT_MUTED = "#5A708F"


def rgb(hex_color: str) -> RGBColor:
    r, g, b = hex_rgb(hex_color)
    return RGBColor(r, g, b)


def no_shadow(shape) -> None:
    shape.shadow.inherit = False
    spPr = shape._element.spPr
    if spPr.find(qn("a:effectLst")) is None:
        etree.SubElement(spPr, qn("a:effectLst"))


def style_run(
    run,
    size_pt: float,
    color_hex: str = ABYSS_INK,
    bold: bool = False,
    italic: bool = False,
    latin: str = FONT_EN,
    ea: str = FONT_CN,
    char_space: int | None = None,
) -> None:
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = latin
    run.font.color.rgb = rgb(color_hex)
    rPr = run._r.get_or_add_rPr()
    if char_space is not None:
        rPr.set("spc", str(char_space))
    for tag, fam in (("a:latin", latin), ("a:ea", ea), ("a:cs", latin)):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", fam)


def set_dash(line_obj, dash_type: str | None) -> None:
    """Apply OOXML preset dash pattern ('dash', 'sysDot', 'lgDash', 'dashDot', or None for solid)."""
    if not dash_type:
        return
    ln = line_obj._get_or_add_ln()
    for old in list(ln.findall(qn("a:prstDash"))):
        ln.remove(old)
    etree.SubElement(ln, qn("a:prstDash"), val=dash_type)


def set_line_ends(
    line_obj,
    head_type: str | None = None,
    tail_type: str | None = None,
    head_sz: str = "med",
    tail_sz: str = "med",
) -> None:
    """Attach native DrawingML headEnd/tailEnd markers ('oval', 'triangle', 'stealth', 'arrow')."""
    ln = line_obj._get_or_add_ln()
    for tag in ("a:headEnd", "a:tailEnd"):
        for old in list(ln.findall(qn(tag))):
            ln.remove(old)
    if head_type:
        etree.SubElement(ln, qn("a:headEnd"), type=head_type, w=head_sz, len=head_sz)
    if tail_type:
        etree.SubElement(ln, qn("a:tailEnd"), type=tail_type, w=tail_sz, len=tail_sz)


# ---------------------------------------------------------------------------
# Basic Architectural Shapes & Typography
# ---------------------------------------------------------------------------
def add_rect(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    fill: str | None = SURFACE_WHITE,
    line: str | None = None,
    line_pt: float = 1.0,
    dash: str | None = None,
    name: str | None = None,
):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    if name:
        sh.name = name
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line is not None:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(line_pt)
        set_dash(sh.line, dash)
    else:
        sh.line.fill.background()
    no_shadow(sh)
    return sh


def add_oval(
    slide,
    cx: float,
    cy: float,
    d: float,
    fill: str | None = OCEAN_CYAN,
    line: str | None = None,
    line_pt: float = 1.0,
    name: str | None = None,
):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - d / 2.0), Inches(cy - d / 2.0), Inches(d), Inches(d))
    if name:
        sh.name = name
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line is not None:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    no_shadow(sh)
    return sh


def add_text(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    text: str,
    size_pt: float = 11.0,
    color: str = ABYSS_INK,
    bold: bool = False,
    italic: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.18,
    char_space: int | None = None,
    pad: Tuple[float, float, float, float] = (0.04, 0.04, 0.02, 0.02),
    word_wrap: bool = True,
    name: str | None = None,
):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = word_wrap
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(pad[0])
    tf.margin_right = Inches(pad[1])
    tf.margin_top = Inches(pad[2])
    tf.margin_bottom = Inches(pad[3])

    lines = text.split("\n")
    for idx, line_str in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line_str
        style_run(r, size_pt=size_pt, color_hex=color, bold=bold, italic=italic, char_space=char_space)
    return tb


def add_rich_paragraphs(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    paragraphs: Sequence[Sequence[Tuple[str, float, str, bool]]],
    align: PP_ALIGN = PP_ALIGN.LEFT,
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.20,
    space_after_pt: float = 4.0,
    pad: Tuple[float, float, float, float] = (0.05, 0.05, 0.03, 0.03),
    name: str | None = None,
):
    """Multi-paragraph styled textbox. Each paragraph is a sequence of (text, size_pt, color_hex, bold)."""
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(pad[0])
    tf.margin_right = Inches(pad[1])
    tf.margin_top = Inches(pad[2])
    tf.margin_bottom = Inches(pad[3])

    for p_idx, runs in enumerate(paragraphs):
        p = tf.paragraphs[0] if p_idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        if p_idx < len(paragraphs) - 1 and space_after_pt > 0:
            p.space_after = Pt(space_after_pt)
        for txt, sz, col, bld in runs:
            r = p.add_run()
            r.text = txt
            style_run(r, size_pt=sz, color_hex=col, bold=bld)
    return tb


def add_badge(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    text: str,
    fill: str = ABYSS_INK,
    text_color: str = SURFACE_WHITE,
    accent_right: str | None = None,
    size_pt: float = 9.5,
    bold: bool = True,
    line: str | None = None,
):
    add_rect(slide, l, t, w, h, fill=fill, line=line, line_pt=0.75)
    if accent_right:
        add_rect(slide, l + w, t, 0.045, h, fill=accent_right)
    add_text(
        slide, l, t, w, h, text=text, size_pt=size_pt, color=text_color, bold=bold,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, pad=(0.01, 0.01, 0.0, 0.0), word_wrap=False,
    )


def add_section_kicker(
    slide,
    l: float,
    t: float,
    w: float,
    label_en: str,
    title_cn: str,
    accent: str = OUC_COBALT,
) -> float:
    """Architectural sub-header strip with crisp left accent block & thin bottom hairline. Returns y below."""
    add_rect(slide, l, t + 0.03, 0.065, 0.24, fill=accent)
    add_rich_paragraphs(
        slide, l + 0.13, t, w - 0.13, 0.30,
        paragraphs=[[(title_cn, 13.0, ABYSS_INK, True), (f"   //  {label_en}", 9.0, SLATE_BLUE, True)]],
        anchor=MSO_ANCHOR.MIDDLE, space_after_pt=0, pad=(0.0, 0.0, 0.0, 0.0),
    )
    add_rect(slide, l, t + 0.32, w, 0.015, fill=GRID_ICE)
    add_rect(slide, l, t + 0.32, min(1.35, w * 0.35), 0.022, fill=accent)
    return t + 0.39


def add_card(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    fill: str = SURFACE_WHITE,
    border: str = MUTED_BORDER,
    border_pt: float = 1.0,
    top_bar: str | None = None,
    top_bar_h: float = 0.055,
    left_bar: str | None = None,
    left_bar_w: float = 0.065,
    title: str | None = None,
    badge: str | None = None,
    badge_fill: str = ABYSS_INK,
    badge_text_color: str = SURFACE_WHITE,
    title_size: float = 12.5,
    header_fill: str | None = None,
) -> float:
    """Architectural flat card with optional top/left chromatic bar & structured header. Returns interior top y."""
    add_rect(slide, l, t, w, h, fill=fill, line=border, line_pt=border_pt)
    if top_bar:
        add_rect(slide, l, t, w, top_bar_h, fill=top_bar)
    if left_bar:
        add_rect(slide, l, t, left_bar_w, h, fill=left_bar)

    y_cur = t + (top_bar_h if top_bar else 0.0)
    if title is not None:
        hdr_h = 0.40
        if header_fill:
            add_rect(slide, l + (left_bar_w if left_bar else 0.0), y_cur,
                     w - (left_bar_w if left_bar else 0.0), hdr_h, fill=header_fill)
        x_in = l + (left_bar_w if left_bar else 0.0) + 0.14
        if badge:
            bw = max(0.42, min(1.52, 0.22 + len(badge) * 0.088))
            add_badge(slide, x_in, y_cur + 0.075, bw, 0.25, badge, fill=badge_fill,
                      text_color=badge_text_color, size_pt=9.0)
            x_in += bw + 0.10
        add_text(
            slide, x_in, y_cur + 0.02, l + w - x_in - 0.10, hdr_h - 0.04,
            text=title, size_pt=title_size, color=ABYSS_INK, bold=True,
            anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
        )
        add_rect(slide, l + (left_bar_w if left_bar else 0.0), y_cur + hdr_h,
                 w - (left_bar_w if left_bar else 0.0), 0.012, fill=GRID_ICE)
        return y_cur + hdr_h + 0.08
    return y_cur + 0.10


def add_takeaway_banner(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    tag: str,
    body_runs: Sequence[Tuple[str, float, str, bool]],
    dark: bool = True,
    accent: str = SIGNAL_YELLOW,
) -> None:
    """High-contrast summary takeaway banner (dark #0B152E or light #F2F5FA)."""
    bg = ABYSS_INK if dark else PAPER_BG
    border = None if dark else MUTED_BORDER
    add_rect(slide, l, t, w, h, fill=bg, line=border, line_pt=0.9)
    add_rect(slide, l, t, 0.085, h, fill=accent)
    tag_w = max(0.95, 0.24 + len(tag) * 0.16)
    tag_fill = accent if dark else ABYSS_INK
    tag_txt = ABYSS_INK if (dark and accent == SIGNAL_YELLOW) else SURFACE_WHITE
    add_badge(slide, l + 0.18, t + (h - 0.30) / 2.0, tag_w, 0.30, tag,
              fill=tag_fill, text_color=tag_txt, size_pt=9.5, bold=True)
    x_txt = l + 0.18 + tag_w + 0.16
    add_rich_paragraphs(
        slide, x_txt, t + 0.03, l + w - x_txt - 0.16, h - 0.06,
        paragraphs=[body_runs], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.18,
        space_after_pt=0, pad=(0.0, 0.0, 0.0, 0.0),
    )


def add_bullet_row(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    marker: str,
    marker_fill: str,
    marker_txt_color: str,
    runs: Sequence[Tuple[str, float, str, bool]],
    row_fill: str | None = None,
    center_v: bool = False,
) -> None:
    """Structured single-point row with crisp square/rectangular marker (+ / - / 01) instead of emoji."""
    if row_fill:
        add_rect(slide, l, t, w, h, fill=row_fill, line=None)
    mw = 0.22 if len(marker) <= 2 else 0.42
    mh = 0.22
    m_top = (t + (h - mh) / 2.0) if center_v else (t + 0.03)
    add_badge(slide, l + 0.04, m_top, mw, mh, marker, fill=marker_fill,
              text_color=marker_txt_color, size_pt=8.5, bold=True)
    add_rich_paragraphs(
        slide, l + 0.04 + mw + 0.08, t + (0.0 if center_v else 0.015), w - mw - 0.15, h - (0.0 if center_v else 0.02),
        paragraphs=[runs], anchor=MSO_ANCHOR.MIDDLE if center_v else MSO_ANCHOR.TOP, line_spacing=1.16,
        space_after_pt=0, pad=(0.0, 0.0, 0.0, 0.0),
    )


# ---------------------------------------------------------------------------
# Connectors, Flow Arrows & Engineering Callout Leader Lines (标示线 / 引出线)
# ---------------------------------------------------------------------------
def add_line_connector(
    slide,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str = OUC_COBALT,
    width_pt: float = 1.6,
    dash: str | None = None,
    head_type: str | None = None,
    tail_type: str | None = None,
    head_sz: str = "med",
    tail_sz: str = "med",
):
    """Native PowerPoint straight connector with exact DrawingML arrowheads/dots."""
    cxn = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    cxn.line.color.rgb = rgb(color)
    cxn.line.width = Pt(width_pt)
    set_dash(cxn.line, dash)
    set_line_ends(cxn.line, head_type=head_type, tail_type=tail_type, head_sz=head_sz, tail_sz=tail_sz)
    no_shadow(cxn)
    return cxn


def add_polyline(
    slide,
    points: Sequence[Tuple[float, float]],
    color: str = OUC_COBALT,
    width_pt: float = 1.5,
    dash: str | None = None,
    head_type: str | None = None,
    tail_type: str | None = None,
    head_sz: str = "med",
    tail_sz: str = "med",
):
    """Draw a native multi-segment polyline (<a:custGeom> when 2D, straight connector when colinear)."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    if len(points) == 2 or (max(xs) - min(xs) < 1e-4) or (max(ys) - min(ys) < 1e-4):
        return add_line_connector(
            slide, points[0][0], points[0][1], points[-1][0], points[-1][1],
            color=color, width_pt=width_pt, dash=dash,
            head_type=head_type, tail_type=tail_type, head_sz=head_sz, tail_sz=tail_sz,
        )
    fb = slide.shapes.build_freeform(Inches(points[0][0]), Inches(points[0][1]))
    fb.add_line_segments([(Inches(x), Inches(y)) for x, y in points[1:]], close=False)
    sh = fb.convert_to_shape()
    sh.fill.background()
    sh.line.color.rgb = rgb(color)
    sh.line.width = Pt(width_pt)
    set_dash(sh.line, dash)
    set_line_ends(sh.line, head_type=head_type, tail_type=tail_type, head_sz=head_sz, tail_sz=tail_sz)
    no_shadow(sh)
    return sh


def add_callout_leader(
    slide,
    anchor_pt: Tuple[float, float],
    elbow_pt: Tuple[float, float],
    shelf_end_x: float,
    title: str,
    subtitle: str | None = None,
    color: str = OUC_COBALT,
    dot_color: str | None = None,
    dash: str | None = None,
    width_pt: float = 1.35,
    label_above: bool = True,
    text_w: float | None = None,
    title_size: float = 9.8,
    sub_size: float = 8.4,
) -> None:
    """Precision engineering callout leader line (锚点圆点 + 折线引出标示线 + 水平托线 + 文字标牌).

    All components are 100% native PowerPoint editable shapes.
    """
    ax, ay = anchor_pt
    ex, ey = elbow_pt
    pts = [(ax, ay), (ex, ey), (shelf_end_x, ey)]
    add_polyline(slide, pts, color=color, width_pt=width_pt, dash=dash)

    # Crisp double-ring target dot at anchor point
    d_col = dot_color or color
    add_oval(slide, ax, ay, 0.115, fill=SURFACE_WHITE, line=d_col, line_pt=1.5)
    add_oval(slide, ax, ay, 0.055, fill=d_col, line=None)

    # Position label cleanly along horizontal shelf
    goes_right = shelf_end_x >= ex
    shelf_l = ex if goes_right else shelf_end_x
    shelf_w = abs(shelf_end_x - ex)
    box_w = text_w if text_w is not None else max(shelf_w, 1.30)
    box_l = shelf_l if goes_right else (shelf_end_x - max(0.0, box_w - shelf_w))
    align = PP_ALIGN.LEFT if goes_right else PP_ALIGN.RIGHT

    if label_above:
        add_text(
            slide, box_l, ey - 0.24, box_w, 0.22,
            text=title, size_pt=title_size, color=ABYSS_INK, bold=True,
            align=align, anchor=MSO_ANCHOR.BOTTOM, pad=(0.02, 0.02, 0.0, 0.01),
        )
        if subtitle:
            add_text(
                slide, box_l, ey + 0.03, box_w, 0.28,
                text=subtitle, size_pt=sub_size, color=SLATE_BLUE, bold=False,
                align=align, anchor=MSO_ANCHOR.TOP, line_spacing=1.12, pad=(0.02, 0.02, 0.01, 0.0),
            )
    else:
        add_text(
            slide, box_l, ey + 0.03, box_w, 0.22,
            text=title, size_pt=title_size, color=ABYSS_INK, bold=True,
            align=align, anchor=MSO_ANCHOR.TOP, pad=(0.02, 0.02, 0.01, 0.0),
        )
        if subtitle:
            add_text(
                slide, box_l, ey + 0.24, box_w, 0.26,
                text=subtitle, size_pt=sub_size, color=SLATE_BLUE, bold=False,
                align=align, anchor=MSO_ANCHOR.TOP, line_spacing=1.12, pad=(0.02, 0.02, 0.0, 0.0),
            )


def add_dimension_span(
    slide,
    x1: float,
    x2: float,
    y: float,
    label: str,
    color: str = OUC_COBALT,
    tick_h: float = 0.14,
    label_above: bool = True,
) -> None:
    """Horizontal CAD-style double-arrow dimension / range scale bar (双向尺寸标尺线)."""
    add_line_connector(slide, x1, y - tick_h / 2.0, x1, y + tick_h / 2.0, color=color, width_pt=1.2)
    add_line_connector(slide, x2, y - tick_h / 2.0, x2, y + tick_h / 2.0, color=color, width_pt=1.2)
    add_line_connector(
        slide, x1, y, x2, y, color=color, width_pt=1.35,
        head_type="triangle", tail_type="triangle", head_sz="sm", tail_sz="sm",
    )
    ty = y - 0.23 if label_above else y + 0.04
    add_text(
        slide, x1, ty, x2 - x1, 0.20, text=label, size_pt=8.8, color=color, bold=True,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
    )


def add_bracket_group(
    slide,
    x1: float,
    x2: float,
    y_open: float,
    y_tip: float,
    label: str,
    color: str = SLATE_BLUE,
) -> None:
    """Square architectural grouping bracket (直角分组标示括弧)."""
    mid_y = (y_open + y_tip) / 2.0
    xm = (x1 + x2) / 2.0
    add_polyline(slide, [(x1, y_open), (x1, mid_y), (x2, mid_y), (x2, y_open)], color=color, width_pt=1.25)
    add_line_connector(slide, xm, mid_y, xm, y_tip, color=color, width_pt=1.25)
    ty = y_tip + 0.02 if y_tip > y_open else y_tip - 0.22
    add_text(
        slide, x1, ty, x2 - x1, 0.20, text=label, size_pt=8.8, color=ABYSS_INK, bold=True,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
    )


def add_flow_node(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    title: str,
    subtitle: str | None = None,
    step_code: str | None = None,
    fill: str = SURFACE_WHITE,
    border: str = OUC_COBALT,
    accent_top: str | None = None,
    title_color: str = ABYSS_INK,
    sub_color: str = SLATE_BLUE,
    title_pt: float = 10.5,
    sub_pt: float = 8.6,
    border_pt: float = 1.25,
):
    """Crisp native flowchart / schematic block with optional step badge & subtitle."""
    add_rect(slide, l, t, w, h, fill=fill, line=border, line_pt=border_pt)
    y_top = t
    if accent_top:
        add_rect(slide, l, t, w, 0.05, fill=accent_top)
        y_top = t + 0.05
    if step_code:
        sw = max(0.36, 0.14 + len(step_code) * 0.08)
        add_badge(slide, l + 0.07, y_top + 0.06, sw, 0.20, step_code,
                  fill=accent_top or border, text_color=SURFACE_WHITE if (accent_top or border) != SIGNAL_YELLOW else ABYSS_INK,
                  size_pt=8.0)
        y_top += 0.25

    avail_h = (t + h) - y_top - 0.04
    if subtitle:
        add_rich_paragraphs(
            slide, l + 0.07, y_top + 0.02, w - 0.14, avail_h,
            paragraphs=[
                [(title, title_pt, title_color, True)],
                [(subtitle, sub_pt, sub_color, False)],
            ],
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
            line_spacing=1.14, space_after_pt=2.5, pad=(0.02, 0.02, 0.01, 0.01),
        )
    else:
        add_text(
            slide, l + 0.06, y_top + 0.02, w - 0.12, avail_h,
            text=title, size_pt=title_pt, color=title_color, bold=True,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
            line_spacing=1.14, pad=(0.02, 0.02, 0.01, 0.01),
        )


def add_kpi_tile(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    value: str,
    label: str,
    delta: str | None = None,
    accent: str = OUC_COBALT,
    dark: bool = False,
) -> None:
    """High-impact quantitative KPI metric card."""
    bg = ABYSS_INK if dark else SURFACE_WHITE
    val_col = SURFACE_WHITE if dark else (ABYSS_INK if accent == SIGNAL_YELLOW else accent)
    lbl_col = PAPER_BG if dark else ABYSS_INK
    sub_col = ICE_CYAN if dark else SLATE_BLUE
    add_rect(slide, l, t, w, h, fill=bg, line=None if dark else MUTED_BORDER, line_pt=1.0)
    add_rect(slide, l, t, w, 0.055, fill=accent)
    val_pt = 25.0 if h >= 1.00 else 21.0
    val_h = 0.46 if h >= 1.00 else 0.36
    lbl_y = t + (0.55 if h >= 1.00 else 0.45)
    sub_y = t + (0.78 if h >= 1.00 else 0.66)
    add_text(
        slide, l + 0.14, t + 0.09, w - 0.28, val_h,
        text=value, size_pt=val_pt, color=val_col, bold=True,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
    )
    add_text(
        slide, l + 0.14, lbl_y, w - 0.28, 0.23,
        text=label, size_pt=10.0 if h >= 1.00 else 9.2, color=lbl_col, bold=True,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
    )
    if delta:
        add_text(
            slide, l + 0.14, sub_y, w - 0.28, 0.21,
            text=delta, size_pt=8.5 if h >= 1.00 else 8.0, color=sub_col, bold=False,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
        )


# ---------------------------------------------------------------------------
# Native Academic Tables (Three-Line / Highlight Comparison / Confusion Matrix)
# ---------------------------------------------------------------------------
def _set_cell_border(tcPr, side: str, color_hex: str | None, width_pt: float = 0.75) -> None:
    """Set or remove an individual cell border ('lnL', 'lnR', 'lnT', 'lnB') cleanly in OOXML."""
    tag = qn(f"a:{side}")
    for old in list(tcPr.findall(tag)):
        tcPr.remove(old)
    ln = etree.Element(tag, w=str(int(round(width_pt * 12700))), cap="flat", cmpd="sng", algn="ctr")
    if color_hex is None:
        etree.SubElement(ln, qn("a:noFill"))
    else:
        sf = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(sf, qn("a:srgbClr"), val=color_hex.lstrip("#").upper())
    # Ensure exact ECMA-376 child ordering in tcPr: lnL, lnR, lnT, lnB come BEFORE fills!
    order = [qn("a:lnL"), qn("a:lnR"), qn("a:lnT"), qn("a:lnB")]
    idx_me = order.index(tag)
    insert_pos = 0
    for child in tcPr:
        if child.tag in order and order.index(child.tag) < idx_me:
            insert_pos += 1
        elif child.tag in order:
            break
        else:
            break
    tcPr.insert(insert_pos, ln)


def _set_cell_fill(tcPr, color_hex: str | None) -> None:
    for old in list(tcPr.findall(qn("a:solidFill"))) + list(tcPr.findall(qn("a:noFill"))):
        tcPr.remove(old)
    if color_hex is None:
        etree.SubElement(tcPr, qn("a:noFill"))
    else:
        sf = etree.SubElement(tcPr, qn("a:solidFill"))
        etree.SubElement(sf, qn("a:srgbClr"), val=color_hex.lstrip("#").upper())


def _disable_default_table_style(table) -> None:
    tblPr = table._tbl.tblPr
    tblPr.set("firstRow", "0")
    tblPr.set("bandRow", "0")
    tblPr.set("firstCol", "0")
    tblPr.set("bandCol", "0")
    for old in list(tblPr.findall(qn("a:tableStyleId"))):
        tblPr.remove(old)
    # No Style, No Grid — prevents PowerPoint from overriding custom cell fills/borders
    st = etree.SubElement(tblPr, qn("a:tableStyleId"))
    st.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"


def _format_cell_text(
    cell,
    text: str,
    size_pt: float,
    color_hex: str,
    bold: bool = False,
    align: PP_ALIGN = PP_ALIGN.CENTER,
    pad_lr: float = 0.06,
    pad_tb: float = 0.03,
) -> None:
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.set("marL", str(int(Inches(pad_lr))))
    tcPr.set("marR", str(int(Inches(pad_lr))))
    tcPr.set("marT", str(int(Inches(pad_tb))))
    tcPr.set("marB", str(int(Inches(pad_tb))))
    tf = cell.text_frame
    tf.word_wrap = True
    lines = str(text).split("\n")
    for idx, line_str in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = 1.12
        r = p.add_run()
        r.text = line_str
        style_run(r, size_pt=size_pt, color_hex=color_hex, bold=bold)


def add_academic_table(
    slide,
    l: float,
    t: float,
    col_widths: Sequence[float],
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    row_h: float = 0.34,
    header_h: float = 0.38,
    style: str = "three_line",
    col_aligns: Sequence[PP_ALIGN] | None = None,
    highlight_rows: Sequence[int] = (),
    highlight_cells: Sequence[Tuple[int, int]] = (),
    font_size: float = 9.8,
    header_size: float = 10.2,
):
    """Create a razor-sharp native PPTX academic table.

    style:
      - 'three_line' : Classic publication three-line table (thick top/bottom Abyss Ink, crisp mid rule, zero vertical lines)
      - 'modern'     : Deep-navy header (#0B152E) + subtle zebra striping (#F2F5FA) + clean horizontal dividers
    """
    n_rows = 1 + len(rows)
    n_cols = len(headers)
    total_w = sum(col_widths)
    total_h = header_h + len(rows) * row_h

    gframe = slide.shapes.add_table(n_rows, n_cols, Inches(l), Inches(t), Inches(total_w), Inches(total_h))
    tbl = gframe.table
    _disable_default_table_style(tbl)

    for c_idx, cw in enumerate(col_widths):
        tbl.columns[c_idx].width = Inches(cw)
    tbl.rows[0].height = Inches(header_h)
    for r_idx in range(1, n_rows):
        tbl.rows[r_idx].height = Inches(row_h)

    aligns = col_aligns or [PP_ALIGN.CENTER] * n_cols
    hl_row_set = set(highlight_rows)
    hl_cell_set = set(highlight_cells)

    # Header row
    for c_idx, h_txt in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        tcPr = cell._tc.get_or_add_tcPr()
        if style == "three_line":
            _set_cell_fill(tcPr, PAPER_BG)
            _set_cell_border(tcPr, "lnT", ABYSS_INK, 1.8)
            _set_cell_border(tcPr, "lnB", ABYSS_INK, 1.1)
            _set_cell_border(tcPr, "lnL", None)
            _set_cell_border(tcPr, "lnR", None)
            _format_cell_text(cell, h_txt, header_size, ABYSS_INK, bold=True, align=aligns[c_idx])
        else:
            _set_cell_fill(tcPr, ABYSS_INK)
            _set_cell_border(tcPr, "lnT", ABYSS_INK, 1.0)
            _set_cell_border(tcPr, "lnB", OCEAN_CYAN, 1.6)
            _set_cell_border(tcPr, "lnL", None)
            _set_cell_border(tcPr, "lnR", None)
            _format_cell_text(cell, h_txt, header_size, SURFACE_WHITE, bold=True, align=aligns[c_idx])

    # Data rows
    for r_i, row_vals in enumerate(rows):
        is_last = r_i == len(rows) - 1
        is_hl_row = r_i in hl_row_set
        for c_i, val in enumerate(row_vals):
            cell = tbl.cell(r_i + 1, c_i)
            tcPr = cell._tc.get_or_add_tcPr()
            is_hl_cell = (r_i, c_i) in hl_cell_set

            if is_hl_cell:
                bg = TINT_YELLOW_SOFT
                fg = ABYSS_INK
                bld = True
            elif is_hl_row:
                bg = TINT_CYAN_SOFT
                fg = ABYSS_INK
                bld = (c_i == 0) or True
            else:
                bg = SURFACE_WHITE if (style == "three_line" or r_i % 2 == 0) else PAPER_BG
                fg = ABYSS_INK if c_i == 0 else TEXT_BODY
                bld = (c_i == 0)

            _set_cell_fill(tcPr, bg)
            _set_cell_border(tcPr, "lnL", None)
            _set_cell_border(tcPr, "lnR", None)
            _set_cell_border(tcPr, "lnT", None)
            if is_last:
                _set_cell_border(tcPr, "lnB", ABYSS_INK, 1.8 if style == "three_line" else 1.4)
            else:
                _set_cell_border(tcPr, "lnB", GRID_ICE if not is_hl_row else OCEAN_CYAN, 0.65)

            _format_cell_text(cell, val, font_size, fg, bold=bld, align=aligns[c_i])

    return gframe


def add_confusion_matrix_table(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    labels: Sequence[str],
    matrix: Sequence[Sequence[float]],
    font_size: float = 9.5,
):
    """Native PPTX color-coded normalized confusion matrix table (100% editable cell-by-cell)."""
    n = len(labels)
    gframe = slide.shapes.add_table(n + 1, n + 1, Inches(l), Inches(t), Inches(w), Inches(h))
    tbl = gframe.table
    _disable_default_table_style(tbl)

    first_w = w * 0.28
    cell_w = (w - first_w) / n
    hdr_h = h * 0.21
    row_h = (h - hdr_h) / n

    tbl.columns[0].width = Inches(first_w)
    for j in range(n):
        tbl.columns[j + 1].width = Inches(cell_w)
    tbl.rows[0].height = Inches(hdr_h)
    for i in range(n):
        tbl.rows[i + 1].height = Inches(row_h)

    # Corner header
    c0 = tbl.cell(0, 0)
    tcPr0 = c0._tc.get_or_add_tcPr()
    _set_cell_fill(tcPr0, ABYSS_INK)
    for s in ("lnL", "lnR", "lnT", "lnB"):
        _set_cell_border(tcPr0, s, SURFACE_WHITE, 0.75)
    _format_cell_text(c0, "真实 \\ 预测", 8.5, SURFACE_WHITE, bold=True, align=PP_ALIGN.CENTER, pad_lr=0.02, pad_tb=0.01)

    for j, lbl in enumerate(labels):
        c = tbl.cell(0, j + 1)
        tcPr = c._tc.get_or_add_tcPr()
        _set_cell_fill(tcPr, DEEP_NAVY)
        for s in ("lnL", "lnR", "lnT", "lnB"):
            _set_cell_border(tcPr, s, SURFACE_WHITE, 0.75)
        _format_cell_text(c, lbl, 9.0, SURFACE_WHITE, bold=True, align=PP_ALIGN.CENTER, pad_lr=0.02, pad_tb=0.01)

    for i, lbl in enumerate(labels):
        rl = tbl.cell(i + 1, 0)
        tcPr_r = rl._tc.get_or_add_tcPr()
        _set_cell_fill(tcPr_r, PAPER_BG)
        for s in ("lnL", "lnR", "lnT", "lnB"):
            _set_cell_border(tcPr_r, s, SURFACE_WHITE, 0.75)
        _format_cell_text(rl, lbl, 9.0, ABYSS_INK, bold=True, align=PP_ALIGN.CENTER, pad_lr=0.02, pad_tb=0.01)

        for j in range(n):
            val = matrix[i][j]
            cell = tbl.cell(i + 1, j + 1)
            tcPr = cell._tc.get_or_add_tcPr()
            if i == j:
                bg = OUC_COBALT if val >= 95.0 else COBALT_MID
                fg = SURFACE_WHITE
                bld = True
            elif val >= 2.0:
                bg = "#D6EEFA"
                fg = ABYSS_INK
                bld = True
            elif val > 0.0:
                bg = PAPER_BG
                fg = SLATE_BLUE
                bld = False
            else:
                bg = SURFACE_WHITE
                fg = "#9FB2C9"
                bld = False
            _set_cell_fill(tcPr, bg)
            for s in ("lnL", "lnR", "lnT", "lnB"):
                _set_cell_border(tcPr, s, SURFACE_WHITE, 0.9)
            _format_cell_text(cell, f"{val:.1f}%", font_size, fg, bold=bld, align=PP_ALIGN.CENTER, pad_lr=0.01, pad_tb=0.01)
    return gframe


# ---------------------------------------------------------------------------
# Native Editable PowerPoint Charts (XY Smooth Curves & Clustered Columns)
# ---------------------------------------------------------------------------
def _apply_chart_text_font(chart_part_el, size_pt: float = 8.8, color_hex: str = SLATE_BLUE, bold: bool = False) -> None:
    """Attach clean Arial + Noto Sans SC <c:txPr> to a chart axis, legend, or data label XML node."""
    C_NS = "http://schemas.openxmlformats.org/drawingml/2006/chart"
    for old in list(chart_part_el.findall(f"{{{C_NS}}}txPr")):
        chart_part_el.remove(old)
    txPr = etree.SubElement(chart_part_el, f"{{{C_NS}}}txPr")
    etree.SubElement(txPr, qn("a:bodyPr"))
    etree.SubElement(txPr, qn("a:lstStyle"))
    p = etree.SubElement(txPr, qn("a:p"))
    pPr = etree.SubElement(p, qn("a:pPr"))
    defRPr = etree.SubElement(
        pPr, qn("a:defRPr"),
        sz=str(int(round(size_pt * 100))),
        b="1" if bold else "0",
    )
    sf = etree.SubElement(defRPr, qn("a:solidFill"))
    etree.SubElement(sf, qn("a:srgbClr"), val=color_hex.lstrip("#").upper())
    for tag, fam in (("a:latin", FONT_EN), ("a:ea", FONT_CN), ("a:cs", FONT_EN)):
        el = etree.SubElement(defRPr, qn(tag))
        el.set("typeface", fam)
    etree.SubElement(p, qn("a:endParaRPr"), lang="zh-CN")


def _style_chart_axis(axis, min_val=None, max_val=None, major_unit=None, show_grid: bool = True, num_fmt: str | None = None) -> None:
    if min_val is not None:
        axis.minimum_scale = min_val
    if max_val is not None:
        axis.maximum_scale = max_val
    if major_unit is not None:
        axis.major_unit = major_unit
    axis.has_major_gridlines = show_grid
    if show_grid:
        axis.major_gridlines.format.line.color.rgb = rgb(GRID_ICE)
        axis.major_gridlines.format.line.width = Pt(0.6)
    axis.format.line.color.rgb = rgb("#A7BDD6")
    axis.format.line.width = Pt(0.9)
    if num_fmt:
        axis.tick_labels.number_format = num_fmt
    _apply_chart_text_font(axis._element, size_pt=8.5, color_hex=SLATE_BLUE, bold=False)


def add_xy_curve_chart(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    series_list: Sequence[Tuple[str, Sequence[Tuple[float, float]], str, str | None]],
    x_min: float,
    x_max: float,
    x_step: float,
    y_min: float,
    y_max: float,
    y_step: float,
    x_fmt: str = "0",
    y_fmt: str = "0.0",
):
    """Native editable PowerPoint XY smooth line chart styled cleanly in V2 palette."""
    cd = XyChartData()
    for s_name, pts, _, _ in series_list:
        ser = cd.add_series(s_name)
        for xv, yv in pts:
            ser.add_data_point(xv, yv)

    cf = slide.shapes.add_chart(
        XL_CHART_TYPE.XY_SCATTER_SMOOTH_NO_MARKERS,
        Inches(l), Inches(t), Inches(w), Inches(h), cd,
    )
    chart = cf.chart
    chart.has_title = False
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    _apply_chart_text_font(chart.legend._element, size_pt=8.5, color_hex=ABYSS_INK, bold=True)

    _style_chart_axis(chart.category_axis, min_val=x_min, max_val=x_max, major_unit=x_step, show_grid=True, num_fmt=x_fmt)
    _style_chart_axis(chart.value_axis, min_val=y_min, max_val=y_max, major_unit=y_step, show_grid=True, num_fmt=y_fmt)

    for idx, (_, _, col_hex, dash_style) in enumerate(series_list):
        ser = chart.series[idx]
        ser.smooth = True
        ser.format.line.color.rgb = rgb(col_hex)
        ser.format.line.width = Pt(2.15)
        set_dash(ser.format.line, dash_style)

    return cf


def add_clustered_column_chart(
    slide,
    l: float,
    t: float,
    w: float,
    h: float,
    categories: Sequence[str],
    series_list: Sequence[Tuple[str, Sequence[float], str]],
    y_min: float = 0.0,
    y_max: float = 100.0,
    y_step: float = 20.0,
    num_fmt: str = "0",
    show_labels: bool = True,
):
    """Native editable PowerPoint clustered column chart styled cleanly in V2 palette."""
    cd = CategoryChartData()
    cd.categories = list(categories)
    for s_name, vals, _ in series_list:
        cd.add_series(s_name, tuple(vals))

    cf = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(l), Inches(t), Inches(w), Inches(h), cd,
    )
    chart = cf.chart
    chart.has_title = False
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    _apply_chart_text_font(chart.legend._element, size_pt=8.8, color_hex=ABYSS_INK, bold=True)

    chart.plots[0].gap_width = 105
    chart.plots[0].overlap = -15

    _style_chart_axis(chart.category_axis, show_grid=False)
    _style_chart_axis(chart.value_axis, min_val=y_min, max_val=y_max, major_unit=y_step, show_grid=True, num_fmt=num_fmt)

    for idx, (_, _, col_hex) in enumerate(series_list):
        ser = chart.series[idx]
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = rgb(col_hex)
        ser.format.line.fill.background()
        if show_labels:
            ser.has_data_labels = True
            dl = ser.data_labels
            dl.show_value = True
            dl.show_category_name = False
            dl.show_series_name = False
            dl.show_legend_key = False
            dl.position = XL_LABEL_POSITION.OUTSIDE_END
            dl.number_format = "0.0"
            _apply_chart_text_font(dl._element, size_pt=8.2, color_hex=ABYSS_INK, bold=True)

    return cf
