"""Build Unified OUC Kinetic V2 Multi-Slide PPTX (6-Slide Standard Deck: Cover + Photo + Divider + 2 Content + Ending).

Output:
  - OUC_Kinetic_V2.pptx : Unified 6-slide presentation (Cover + Photo Showcase + Section Divider +
                          2 Auto-Numbered Content Slides + Ending) with Morph-ready '!!L2_Kinetic_Corridor'
                          & '!!Bar_Transition_Header' and native dynamic '<a:fld type="slidenum">'

Slide 1 (Cover) Layering (bottom -> top):
  1. Bottom copy-safe picture layers: L0_Perspective_Stage, L1_Rings_Back (SVG + 4K PNG, survive Ctrl+A & cross-deck Ctrl+V!)
  2. Middle independent layers: !!L2_Kinetic_Corridor (bleed), L3_Center_Plinth, L4_Rings_Front (bleed), L5_FG_Visors_HUD (bleed)
  3. Very top editable surface: Equal-diameter OUC emblem (left) + FISE black horizontal logo (right) + centered titles & telemetry

Slide 2 (Section Divider) Layering (bottom -> top):
  1. Bottom copy-safe picture layer: L0_Divider_Dark_Stage (flat #0B152E grid + low-contrast CAD 'INFORMATION / SCIENCE AND / ENGINEERING')
  2. Middle independent layers:
       - L1_Polarimetry_Rings    : Complete unclipped concentric polarimetry rings (bleed, 3rd ring in Signal Yellow #F5C400!)
       - !!L2_Kinetic_Corridor   : Dark-mode luminous sweeping speed corridor (bleed, Morphs seamlessly from Slide 1!)
       - L3_Divider_Card         : Maximized floating right chamfered white card (7.90 x 5.04 in) with cyan/cobalt cel-shadow
       - !!Bar_Transition_Header : Stepped-chamfer deep-navy + cobalt bottom status bar (bleed, Morphs into Slide 3+ top header!)
  3. Very top editable surface:
       - Top-right pure-vector white-text FISE logo (ouc_fise_logo_white.svg)
       - Left 3-layer native editable hero chapter number '01' (Back yellow hollow wireframe + Mid cobalt fill + Front cyan/white stroke)
       - Right presentation-grade large typography (44 pt title, 14 pt subtitle, 3 editable 18.5 pt roadmap rows)
       - Bottom transitional status bar editable metadata
"""

from __future__ import annotations

import sys
import uuid
from pathlib import Path
from typing import Dict, Sequence, Tuple

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

from content_layouts import (
    populate_layout_3col_comparison,
    populate_layout_component_kit,
    populate_layout_cross_sea_validation,
    populate_layout_data_pipeline_sources,
    populate_layout_dual_curves_callouts,
    populate_layout_dual_mechanism_bridge,
    populate_layout_formula_params_table,
    populate_layout_gantt_schedule,
    populate_layout_innovations_nextsteps,
    populate_layout_kpi_ablation_confusion,
    populate_layout_model_bayesian_loop,
    populate_layout_optical_schematic_callouts,
    populate_layout_roadmap_pipeline,
    populate_toc_slide,
)
from render_content_layers import render_content_layers
from render_cover_layers import render_cover_layers
from render_divider_layers import render_divider_layers
from render_ending_layers import render_ending_layers
from v2_config import (
    ABYSS_INK,
    BLEED_H,
    BLEED_PX,
    BLEED_W,
    COBALT_MID,
    CONTENT_LAYER_ORDER,
    COVER_DOCK_BBOX,
    COVER_LAYER_ORDER,
    COVER_PLINTH_BBOX,
    DIVIDER_LAYER_ORDER,
    ENDING_LAYER_ORDER,
    FONT_CN,
    FONT_EN,
    FONT_EN_BLACK,
    GRID_ICE,
    ICE_CYAN,
    LAYERS_CONTENT_DIR,
    LAYERS_COVER_DIR,
    LAYERS_DIVIDER_DIR,
    LAYERS_ENDING_DIR,
    LAYERS_PHOTO_DIR,
    LOGO_FISE_BLACK_PNG,
    LOGO_FISE_BLACK_SVG,
    LOGO_FISE_WHITE_PNG,
    LOGO_FISE_WHITE_SVG,
    LOGO_OUC_EMBLEM_PNG,
    LOGO_OUC_EMBLEM_SVG,
    OCEAN_CYAN,
    OUC_COBALT,
    PAPER_BG,
    PHOTO_FRAME_BBOX,
    PPTX_DECK_OUT,
    SIGNAL_YELLOW,
    SLATE_BLUE,
    SLIDE_H_IN,
    SLIDE_W_IN,
    SURFACE_WHITE,
    ensure_dirs,
    hex_rgb,
    px_in_x,
    px_in_y,
)

ASVG_NS = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def _rgb(h: str) -> RGBColor:
    r, g, b = hex_rgb(h)
    return RGBColor(r, g, b)


def _no_shadow(shape) -> None:
    shape.shadow.inherit = False
    spPr = shape._element.spPr
    if spPr.find(qn("a:effectLst")) is None:
        etree.SubElement(spPr, qn("a:effectLst"))


def _attach_svg_blip(slide, blip_el, svg_path: Path, media_tag: str) -> None:
    """Attach native infinite-resolution <asvg:svgBlip> alongside PNG fallback inside <a:blip>, deduplicating shared URIs."""
    if not svg_path.exists():
        return
    partname = PackURI(f"/ppt/media/v2_{media_tag}.svg")
    sp = next((p for p in slide.part.package.iter_parts() if p.partname == partname), None)
    if sp is None:
        sp = Part(
            partname,
            "image/svg+xml",
            slide.part.package,
            svg_path.read_bytes(),
        )
    rid = slide.part.relate_to(sp, RT.IMAGE)
    el = etree.SubElement(blip_el, qn("a:extLst"))
    ex = etree.SubElement(el, qn("a:ext"), uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}")
    sb = etree.SubElement(ex, f"{{{ASVG_NS}}}svgBlip", nsmap={"asvg": ASVG_NS})
    sb.set(f"{{{R_NS}}}embed", rid)


def _set_bg_solid_fallback(slide, color_hex: str) -> None:
    """Set a lightweight solid <p:bg> fallback color matching the slide base while real artwork lives as copy-safe <p:pic>."""
    cSld = slide._element.cSld
    for old in cSld.findall(qn("p:bg")):
        cSld.remove(old)
    bg = etree.Element(qn("p:bg"))
    bgPr = etree.SubElement(bg, qn("p:bgPr"))
    sf = etree.SubElement(bgPr, qn("a:solidFill"))
    etree.SubElement(sf, qn("a:srgbClr"), val=color_hex.lstrip("#").upper())
    etree.SubElement(bgPr, qn("a:effectLst"))
    cSld.insert(0, bg)


def _add_layer_picture(
    slide,
    png_path: Path,
    svg_path: Path,
    shape_name: str,
    media_tag: str,
    is_bleed: bool = False,
    crop_bbox: Tuple[int, int, int, int] | None = None,
):
    """Place a full-viewport, unified-bleed, or tight-cropped SVG+PNG layer at exact slide-aligned coordinates."""
    if crop_bbox is not None:
        x0, y0, x1, y1 = crop_bbox
        left_in = px_in_x(x0)
        top_in = px_in_y(y0)
        w_in = px_in_x(x1 - x0)
        h_in = px_in_y(y1 - y0)
    elif is_bleed:
        left_in = px_in_x(-BLEED_PX)
        top_in = px_in_y(-BLEED_PX)
        w_in = px_in_x(BLEED_W)
        h_in = px_in_y(BLEED_H)
    else:
        left_in, top_in, w_in, h_in = 0.0, 0.0, SLIDE_W_IN, SLIDE_H_IN

    pic = slide.shapes.add_picture(
        str(png_path),
        Inches(left_in),
        Inches(top_in),
        width=Inches(w_in),
        height=Inches(h_in),
    )
    pic.name = shape_name
    _attach_svg_blip(slide, pic._element.blipFill.blip, svg_path, media_tag)
    return pic


def _add_exact_svg_box(
    slide,
    fallback_png: Path,
    svg_path: Path,
    left_in: float,
    top_in: float,
    w_in: float,
    h_in: float,
    shape_name: str,
    tag: str,
):
    """Place a pure-vector SVG logo with exact caller-specified box dimensions."""
    if not fallback_png.exists():
        return None
    pic = slide.shapes.add_picture(
        str(fallback_png),
        Inches(left_in),
        Inches(top_in),
        width=Inches(w_in),
        height=Inches(h_in),
    )
    pic.name = shape_name
    _attach_svg_blip(slide, pic._element.blipFill.blip, svg_path, tag)
    return pic


def _style_run(
    run,
    size_pt: float,
    color_hex: str | None = ABYSS_INK,
    bold: bool = False,
    latin: str = FONT_EN,
    ea: str = FONT_CN,
    char_space: int | None = None,
    outline_hex: str | None = None,
    outline_pt: float = 1.5,
) -> None:
    """Style a PPTX text run with full ECMA-376 child ordering (<a:ln> -> fill -> fonts) for hollow/outlined text."""
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.name = latin
    if color_hex is not None:
        run.font.color.rgb = _rgb(color_hex)

    rPr = run._r.get_or_add_rPr()
    if char_space is not None:
        rPr.set("spc", str(char_space))

    # Ensure clean schema order: <a:ln> BEFORE fill (<a:noFill>/<a:solidFill>) BEFORE <a:latin>/<a:ea>/<a:cs>
    if color_hex is None:
        for old_fill in list(rPr.findall(qn("a:solidFill"))) + list(rPr.findall(qn("a:noFill"))):
            rPr.remove(old_fill)
        rPr.insert(0, etree.Element(qn("a:noFill")))

    if outline_hex is not None:
        for old_ln in list(rPr.findall(qn("a:ln"))):
            rPr.remove(old_ln)
        ln = etree.Element(qn("a:ln"), w=str(int(round(outline_pt * 12700))), cap="flat", cmpd="sng", algn="ctr")
        sf = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(sf, qn("a:srgbClr"), val=outline_hex.lstrip("#").upper())
        etree.SubElement(ln, qn("a:round"))
        rPr.insert(0, ln)

    for tag, fam in (("a:latin", latin), ("a:ea", ea), ("a:cs", latin)):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", fam)


def _textbox(
    slide,
    left_in: float,
    top_in: float,
    w_in: float,
    h_in: float,
    text: str,
    size_pt: float,
    color_hex: str | None = ABYSS_INK,
    bold: bool = False,
    latin: str = FONT_EN,
    ea: str = FONT_CN,
    align: PP_ALIGN = PP_ALIGN.CENTER,
    anchor: MSO_ANCHOR = MSO_ANCHOR.MIDDLE,
    char_space: int | None = None,
    outline_hex: str | None = None,
    outline_pt: float = 1.5,
    shape_name: str | None = None,
):
    tb = slide.shapes.add_textbox(Inches(left_in), Inches(top_in), Inches(w_in), Inches(h_in))
    if shape_name:
        tb.name = shape_name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    _style_run(
        r,
        size_pt=size_pt,
        color_hex=color_hex,
        bold=bold,
        latin=latin,
        ea=ea,
        char_space=char_space,
        outline_hex=outline_hex,
        outline_pt=outline_pt,
    )
    return tb


def _add_auto_slide_num_box(
    slide,
    left_in: float,
    top_in: float,
    w_in: float,
    h_in: float,
    prefix: str = "// ",
    cached_num: int = 3,
    size_pt: float = 8.8,
    color_hex: str = SLATE_BLUE,
    bold: bool = True,
    latin: str = FONT_EN,
    ea: str = FONT_CN,
    align: PP_ALIGN = PP_ALIGN.RIGHT,
    anchor: MSO_ANCHOR = MSO_ANCHOR.MIDDLE,
    char_space: int = 80,
    shape_name: str = "Content_Page_Index",
):
    """Create a textbox containing a prefix run plus a native PowerPoint <a:fld type='slidenum'> auto-updating field."""
    tb = slide.shapes.add_textbox(Inches(left_in), Inches(top_in), Inches(w_in), Inches(h_in))
    tb.name = shape_name
    tf = tb.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)

    p = tf.paragraphs[0]
    p.alignment = align

    if prefix:
        r_pre = p.add_run()
        r_pre.text = prefix
        _style_run(r_pre, size_pt=size_pt, color_hex=color_hex, bold=bold, latin=latin, ea=ea, char_space=char_space)

    # Append native DrawingML <a:fld id="{GUID}" type="slidenum"> so PowerPoint auto-updates on duplicate/insert/reorder
    fld = etree.SubElement(
        p._p,
        qn("a:fld"),
        id=f"{{{str(uuid.uuid4()).upper()}}}",
        type="slidenum",
    )
    rPr = etree.SubElement(
        fld,
        qn("a:rPr"),
        lang="en-US",
        sz=str(int(round(size_pt * 100))),
        b="1" if bold else "0",
        spc=str(char_space),
        dirty="0",
    )
    sf = etree.SubElement(rPr, qn("a:solidFill"))
    etree.SubElement(sf, qn("a:srgbClr"), val=color_hex.lstrip("#").upper())
    for tag, fam in (("a:latin", latin), ("a:ea", ea), ("a:cs", latin)):
        el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", fam)
    t_el = etree.SubElement(fld, qn("a:t"))
    t_el.text = str(cached_num)
    return tb


def _rect(
    slide,
    l_in: float,
    t_in: float,
    w_in: float,
    h_in: float,
    fill_hex: str,
    line_hex: str | None = None,
    line_pt: float = 1.0,
):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l_in), Inches(t_in), Inches(w_in), Inches(h_in))
    sh.fill.solid()
    sh.fill.fore_color.rgb = _rgb(fill_hex)
    if line_hex is not None:
        sh.line.color.rgb = _rgb(line_hex)
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    _no_shadow(sh)
    return sh


# ---------------------------------------------------------------------------
# SLIDE 1: V2 ARCHITECTURAL ACG COVER
# ---------------------------------------------------------------------------
def add_cover_slide(prs: Presentation, layers: Dict[str, Path]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg_solid_fallback(slide, PAPER_BG)

    # TIER 1 & 2 (All 6 Independent Copy-Safe Visual Layers — L0 & L1 survive Ctrl+A and cross-deck Ctrl+V!)
    _add_layer_picture(
        slide,
        png_path=layers["L0_perspective_stage_png"],
        svg_path=layers["L0_perspective_stage_svg"],
        shape_name="L0_Perspective_Stage",
        media_tag="cover_L0_perspective_stage",
        is_bleed=False,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L1_rings_back_png"],
        svg_path=layers["L1_rings_back_svg"],
        shape_name="L1_Rings_Back",
        media_tag="cover_L1_rings_back",
        is_bleed=False,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L2_kinetic_corridor_png"],
        svg_path=layers["L2_kinetic_corridor_svg"],
        shape_name="!!L2_Kinetic_Corridor",
        media_tag="cover_L2_kinetic_corridor",
        is_bleed=True,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L3_center_plinth_png"],
        svg_path=layers["L3_center_plinth_svg"],
        shape_name="L3_Center_Plinth",
        media_tag="cover_L3_center_plinth",
        crop_bbox=COVER_PLINTH_BBOX,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L3_cover_dock_png"],
        svg_path=layers["L3_cover_dock_svg"],
        shape_name="L3_Cover_Dock",
        media_tag="cover_L3_cover_dock",
        crop_bbox=COVER_DOCK_BBOX,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L4_rings_front_png"],
        svg_path=layers["L4_rings_front_svg"],
        shape_name="L4_Rings_Front",
        media_tag="cover_L4_rings_front",
        is_bleed=True,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L5_fg_visors_hud_png"],
        svg_path=layers["L5_fg_visors_hud_svg"],
        shape_name="L5_FG_Visors_HUD",
        media_tag="cover_L5_fg_visors_hud",
        is_bleed=True,
    )

    # TIER 3 (Top Editable Surface): Equal-visual-diameter OUC emblem (left) + FISE horizontal logo (right)
    target_circle_in = 0.640
    cy_header_in = 0.610

    h_ouc = target_circle_in / (88.0 / 90.0)
    w_ouc = h_ouc
    left_ouc = 0.630
    top_ouc = cy_header_in - h_ouc / 2.0

    fise_circle_ratio = (2.0 * 244.0 * 0.172) / 92.0
    h_fise = target_circle_in / fise_circle_ratio
    w_fise = h_fise * (460.0 / 92.0)
    top_fise = cy_header_in - h_fise / 2.0
    ouc_circle_right = left_ouc + w_ouc * (89.0 / 90.0)
    fise_internal_left = w_fise * ((4.0 + (250.0 - 244.0) * 0.172) / 460.0)
    left_fise = ouc_circle_right + 0.150 - fise_internal_left

    _add_exact_svg_box(
        slide, LOGO_OUC_EMBLEM_PNG, LOGO_OUC_EMBLEM_SVG,
        left_ouc, top_ouc, w_ouc, h_ouc, "Logo_OUC_Emblem", "cover_ouc_emblem",
    )
    _add_exact_svg_box(
        slide, LOGO_FISE_BLACK_PNG, LOGO_FISE_BLACK_SVG,
        left_fise, top_fise, w_fise, h_fise, "Logo_FISE_Horizontal", "cover_fise_black",
    )

    # Center title stack optically centered inside white plinth interior (y=2.264..4.667 in, midpoint 3.465 in)
    cx = SLIDE_W_IN / 2.0
    _textbox(
        slide, 1.85, 2.74, SLIDE_W_IN - 3.70, 0.80,
        text="基于光谱和偏振的海洋颗粒物分类研究",
        size_pt=38.0, color_hex=ABYSS_INK, bold=True, char_space=40,
        shape_name="Cover_Title_CN",
    )
    _rect(slide, cx - 2.30, 3.63, 1.85, 0.036, OUC_COBALT)
    _rect(slide, cx - 0.35, 3.63, 0.70, 0.036, SIGNAL_YELLOW)
    _rect(slide, cx + 0.45, 3.63, 1.85, 0.036, OCEAN_CYAN)
    _textbox(
        slide, 2.10, 3.79, SLIDE_W_IN - 4.20, 0.44,
        text="Classification of Marine Suspended Particles via Joint Spectral and Polarimetric Signatures",
        size_pt=12.5, color_hex=SLATE_BLUE, bold=False, latin=FONT_EN, char_space=30,
        shape_name="Cover_Subtitle_EN",
    )

    # Bottom dark dock metadata vertically & horizontally centered inside dock (y=4.667..5.194 in, midpoint 4.931 in)
    tb = slide.shapes.add_textbox(Inches(2.50), Inches(4.71), Inches(SLIDE_W_IN - 5.00), Inches(0.44))
    tb.name = "Cover_Dock_Metadata"
    tf = tb.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    for txt, sz, col, bld, lat in (
        ("汇报人：[姓名]", 10.6, SURFACE_WHITE, True, FONT_EN),
        ("   //   ", 10.2, OCEAN_CYAN, True, FONT_EN),
        ("指导教师：[导师姓名]", 10.6, SURFACE_WHITE, True, FONT_EN),
        ("   //   ", 10.2, SIGNAL_YELLOW, True, FONT_EN),
        ("中国海洋大学 · 信息科学与工程学部", 10.6, SURFACE_WHITE, True, FONT_EN),
        ("   //   ", 10.2, ICE_CYAN, True, FONT_EN),
        ("2026.08", 10.2, SIGNAL_YELLOW, True, FONT_EN),
    ):
        r = p.add_run()
        r.text = txt
        _style_run(r, size_pt=sz, color_hex=col, bold=bld, latin=lat)


# ---------------------------------------------------------------------------
# SLIDE 2: V2 PHOTO SHOWCASE FRAME (Tight-Cropped Large Pure-White Card + L4_Rings_Front on Very Top!)
# ---------------------------------------------------------------------------
def add_photo_showcase_slide(prs: Presentation, layers: Dict[str, Path]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg_solid_fallback(slide, PAPER_BG)

    # Bottom -> Top: L0 -> L1 -> !!L2 -> L3_Photo_Frame -> L5_FG_Visors_HUD -> Top-Left Logos -> L4_Rings_Front (Top!)
    _add_layer_picture(
        slide,
        png_path=layers["L0_perspective_stage_png"],
        svg_path=layers["L0_perspective_stage_svg"],
        shape_name="L0_Perspective_Stage",
        media_tag="cover_L0_perspective_stage",
        is_bleed=False,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L1_rings_back_png"],
        svg_path=layers["L1_rings_back_svg"],
        shape_name="L1_Rings_Back",
        media_tag="cover_L1_rings_back",
        is_bleed=False,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L2_kinetic_corridor_png"],
        svg_path=layers["L2_kinetic_corridor_svg"],
        shape_name="!!L2_Kinetic_Corridor",
        media_tag="cover_L2_kinetic_corridor",
        is_bleed=True,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L3_photo_frame_png"],
        svg_path=layers["L3_photo_frame_svg"],
        shape_name="L3_Photo_Frame",
        media_tag="photo_L3_frame",
        crop_bbox=PHOTO_FRAME_BBOX,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L5_fg_visors_hud_png"],
        svg_path=layers["L5_fg_visors_hud_svg"],
        shape_name="L5_FG_Visors_HUD",
        media_tag="cover_L5_fg_visors_hud",
        is_bleed=True,
    )

    # Top-Left Equal-Visual-Diameter OUC Emblem + FISE Black Horizontal Logo (exact Cover header calibration)
    target_circle_in = 0.640
    cy_header_in = 0.610

    h_ouc = target_circle_in / (88.0 / 90.0)
    w_ouc = h_ouc
    left_ouc = 0.630
    top_ouc = cy_header_in - h_ouc / 2.0

    fise_circle_ratio = (2.0 * 244.0 * 0.172) / 92.0
    h_fise = target_circle_in / fise_circle_ratio
    w_fise = h_fise * (460.0 / 92.0)
    top_fise = cy_header_in - h_fise / 2.0
    ouc_circle_right = left_ouc + w_ouc * (89.0 / 90.0)
    fise_internal_left = w_fise * ((4.0 + (250.0 - 244.0) * 0.172) / 460.0)
    left_fise = ouc_circle_right + 0.150 - fise_internal_left

    _add_exact_svg_box(
        slide, LOGO_OUC_EMBLEM_PNG, LOGO_OUC_EMBLEM_SVG,
        left_ouc, top_ouc, w_ouc, h_ouc, "Logo_OUC_Emblem", "cover_ouc_emblem",
    )
    _add_exact_svg_box(
        slide, LOGO_FISE_BLACK_PNG, LOGO_FISE_BLACK_SVG,
        left_fise, top_fise, w_fise, h_fise, "Logo_FISE_Horizontal", "cover_fise_black",
    )

    # Foreground lower 3D polarimetry rings placed on the very top layer for dramatic 3D wrap-around depth
    _add_layer_picture(
        slide,
        png_path=layers["L4_rings_front_png"],
        svg_path=layers["L4_rings_front_svg"],
        shape_name="L4_Rings_Front",
        media_tag="cover_L4_rings_front",
        is_bleed=True,
    )


# ---------------------------------------------------------------------------
# SECTION DIVIDER: V2 DARK-MODE ARCHITECTURAL SECTION DIVIDER (Parameterized 01..10)
# ---------------------------------------------------------------------------
def add_divider_slide(
    prs: Presentation,
    layers: Dict[str, Path],
    section_code: str = "01",
    title_cn: str = "研究背景与科学目标",
    subtitle_en: str = "RESEARCH BACKGROUND & SCIENTIFIC OBJECTIVES",
    roadmap: Sequence[Tuple[str, str, str]] | None = None,
) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg_solid_fallback(slide, ABYSS_INK)

    # TIER 1 & 2 (All 5 Independent Copy-Safe Visual Layers — L0 placed as bottom <p:pic> so paste preserves it!)
    _add_layer_picture(
        slide,
        png_path=layers["L0_dark_grid_stage_png"],
        svg_path=layers["L0_dark_grid_stage_svg"],
        shape_name="L0_Divider_Dark_Stage",
        media_tag="divider_L0_dark_grid_stage",
        is_bleed=False,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L1_polarimetry_rings_png"],
        svg_path=layers["L1_polarimetry_rings_svg"],
        shape_name="L1_Polarimetry_Rings",
        media_tag="divider_L1_polarimetry_rings",
        is_bleed=True,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L2_divider_kinetic_corridor_png"],
        svg_path=layers["L2_divider_kinetic_corridor_svg"],
        shape_name="!!L2_Kinetic_Corridor",
        media_tag="divider_L2_kinetic_corridor",
        is_bleed=True,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L3_divider_card_png"],
        svg_path=layers["L3_divider_card_svg"],
        shape_name="L3_Divider_Card",
        media_tag="divider_L3_card",
        is_bleed=False,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L4_divider_status_bar_png"],
        svg_path=layers["L4_divider_status_bar_svg"],
        shape_name="!!Bar_Transition_Header",
        media_tag="divider_L4_status_bar",
        is_bleed=True,
    )

    # TIER 3 (Very Top Editable Surface Layer):
    # 1. Top-Right Pure-Vector White-Text FISE Horizontal Logo (aligned cleanly to card right edge x=1846 px!)
    h_fise_w = 0.660
    w_fise_w = h_fise_w * (460.0 / 92.0)  # 3.300 in (exact 5:1 SVG aspect)
    left_fise_w = px_in_x(1846.0) - w_fise_w
    _add_exact_svg_box(
        slide, LOGO_FISE_WHITE_PNG, LOGO_FISE_WHITE_SVG,
        left_fise_w, 0.250, w_fise_w, h_fise_w, "Logo_FISE_White", "divider_fise_white",
    )

    # 2. Left Hero Giant 3-Layer Native Editable Chapter Number ('01'..'10', exact 3-layer hollow wireframe depth!)
    num_x = px_in_x(86.0)    # 0.597 in
    num_y = px_in_y(362.0)   # 2.514 in (cleanly below '工程' at y<=328 px and perched dynamically above L2 beam!)
    num_w = 4.10
    num_h = 2.35
    num_pt = 166.0

    # Layer 2A (Back-bottom-right offset): True hollow Signal Yellow wireframe outline
    _textbox(
        slide, num_x + 0.13, num_y + 0.11, num_w, num_h,
        text=section_code, size_pt=num_pt, color_hex=None, bold=True, latin=FONT_EN_BLACK, ea=FONT_CN,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE,
        outline_hex=SIGNAL_YELLOW, outline_pt=2.3, shape_name=f"Num_{section_code}_Back_Wireframe",
    )
    # Layer 2B (Mid-top-left offset): Solid OUC Cobalt body
    _textbox(
        slide, num_x - 0.06, num_y - 0.05, num_w, num_h,
        text=section_code, size_pt=num_pt, color_hex=OUC_COBALT, bold=True, latin=FONT_EN_BLACK, ea=FONT_CN,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, shape_name=f"Num_{section_code}_Mid_Cobalt",
    )
    # Layer 2C (Front core): Luminous Ocean Cyan fill + crisp Pure White outline
    _textbox(
        slide, num_x, num_y, num_w, num_h,
        text=section_code, size_pt=num_pt, color_hex=OCEAN_CYAN, bold=True, latin=FONT_EN_BLACK, ea=FONT_CN,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE,
        outline_hex=SURFACE_WHITE, outline_pt=1.8, shape_name=f"Num_{section_code}_Front_Cyan",
    )

    # 3. Right Maximized V1-Style Rectangle Card Editable Content (card x=715..1846, y=178..904 px -> 1.306..6.278 in)
    cl = px_in_x(768.0)   # 5.333 in
    cw = px_in_x(1024.0)  # 7.111 in

    _textbox(
        slide, cl, 1.60, cw, 0.84,
        text=title_cn,
        size_pt=44.0, color_hex=ABYSS_INK, bold=True,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, char_space=30,
        shape_name="Divider_Title_CN",
    )
    _textbox(
        slide, cl, 2.48, cw, 0.34,
        text=subtitle_en,
        size_pt=13.5, color_hex=OUC_COBALT, bold=True, latin=FONT_EN,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, char_space=80,
        shape_name="Divider_Subtitle_EN",
    )

    # Crisp V2 tri-color chromatic divider rule inside card
    _rect(slide, cl, 2.98, 2.35, 0.036, OUC_COBALT)
    _rect(slide, cl + 2.43, 2.98, 0.72, 0.036, SIGNAL_YELLOW)
    _rect(slide, cl + 3.23, 2.98, cw - 3.23, 0.018, GRID_ICE)

    # 3 Large Presentation-Grade Editable Roadmap Rows
    rows = roadmap or (
        ("01", OUC_COBALT,    "海洋颗粒物生态与固有光学意义"),
        ("02", OCEAN_CYAN,    "单一维度光学观测的类间混叠瓶颈"),
        ("03", SIGNAL_YELLOW, "快照式光谱—偏振联合分类目标"),
    )
    ry = 3.26
    row_h = 0.74
    row_stride = 0.90
    for code, accent, cn_t in rows:
        _rect(slide, cl, ry, cw, row_h, fill_hex=SURFACE_WHITE, line_hex=GRID_ICE, line_pt=1.0)
        _rect(slide, cl, ry, 0.66, row_h, fill_hex=ABYSS_INK)
        _rect(slide, cl + 0.66, ry, 0.07, row_h, fill_hex=accent)
        _textbox(
            slide, cl, ry, 0.66, row_h,
            text=code, size_pt=16.0, color_hex=SURFACE_WHITE, bold=True, latin=FONT_EN,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        )
        _textbox(
            slide, cl + 0.86, ry, cw - 1.00, row_h,
            text=cn_t, size_pt=18.5, color_hex=ABYSS_INK, bold=True,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE,
        )
        ry += row_stride

    # Bottom flat dark transitional bar (!!Bar_Transition_Header) kept cleanly text-free for seamless Morph!


# ---------------------------------------------------------------------------
# CONTENT BASE: V2 ACADEMIC PURE-WHITE CONTENT TEMPLATE (Morph Header Mirror + Auto Dynamic Slide Number!)
# ---------------------------------------------------------------------------
def add_content_slide(
    prs: Presentation,
    layers: Dict[str, Path],
    slide_title: str = "研究背景：海洋悬浮颗粒物多维光学特征",
    section_code: str = "01",
    cached_page_num: int = 3,
):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg_solid_fallback(slide, SURFACE_WHITE)

    # TIER 1 & 2 (Copy-Safe Pure-White Canvas + Morph Top Header Bar — keeps white backdrop even on dark decks!)
    _add_layer_picture(
        slide,
        png_path=layers["L0_content_white_stage_png"],
        svg_path=layers["L0_content_white_stage_svg"],
        shape_name="L0_Content_White_Stage",
        media_tag="content_L0_white_stage",
        is_bleed=False,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L1_content_header_bar_png"],
        svg_path=layers["L1_content_header_bar_svg"],
        shape_name="!!Bar_Transition_Header",
        media_tag="content_L1_header_bar",
        is_bleed=True,
    )

    # TIER 3 (Very Top Editable Surface Layer):
    # 1. Top-Left Section Badge ('01'..'10'/'KIT') + Current Slide Title — vertically centered on cy = 0.375 in!
    header_h_in = px_in_y(108.0)  # 0.750 in
    cy_hdr = header_h_in / 2.0    # 0.375 in

    badge_l = 0.375  # 54 px
    badge_w = 0.460 if len(section_code) <= 2 else 0.580
    badge_h = 0.455
    badge_t = cy_hdr - badge_h / 2.0  # 0.1475 in
    badge_pt = 14.5 if len(section_code) <= 2 else 12.2
    _rect(slide, badge_l, badge_t, badge_w, badge_h, fill_hex=ABYSS_INK)
    _rect(slide, badge_l + badge_w, badge_t, 0.050, badge_h, fill_hex=OUC_COBALT)
    _textbox(
        slide, badge_l, badge_t, badge_w, badge_h,
        text=section_code, size_pt=badge_pt, color_hex=SURFACE_WHITE, bold=True, latin=FONT_EN,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, shape_name="Content_Section_Badge",
    )

    title_l = badge_l + badge_w + 0.050 + 0.180
    title_w = 8.800 - (badge_w - 0.460)
    title_h = 0.480
    title_t = cy_hdr - title_h / 2.0  # 0.1350 in -> pixel-exact vertical center alignment with badge & FISE logo!
    _textbox(
        slide, title_l, title_t, title_w, title_h,
        text=slide_title,
        size_pt=24.0 if len(slide_title) >= 21 else 25.0, color_hex=ABYSS_INK, bold=True,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, char_space=20,
        shape_name="Content_Slide_Title",
    )

    # 2. Top-Right Pure-Vector Black-Text FISE Horizontal Logo (right-aligned to 12.958 in = 1866 px, centered on cy_hdr!)
    h_fise = 0.540
    w_fise = h_fise * (460.0 / 92.0)  # 2.700 in (exact 5:1 SVG ratio)
    left_fise = px_in_x(1866.0) - w_fise
    top_fise = cy_hdr - h_fise / 2.0  # 0.1050 in
    _add_exact_svg_box(
        slide, LOGO_FISE_BLACK_PNG, LOGO_FISE_BLACK_SVG,
        left_fise, top_fise, w_fise, h_fise, "Logo_FISE_Header", "content_fise_black",
    )

    # 3. Bottom-Right Native Automatic Slide Number ('// <slidenum>', updates automatically on duplicate/insert/reorder!)
    _add_auto_slide_num_box(
        slide, px_in_x(1720.0), px_in_y(1030.0), px_in_x(146.0), px_in_y(36.0),
        prefix="// ", cached_num=cached_page_num, size_pt=9.0, color_hex=SLATE_BLUE,
        bold=True, latin=FONT_EN, ea=FONT_CN, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE,
        char_space=70, shape_name="Content_Page_Index",
    )
    return slide


# ---------------------------------------------------------------------------
# SLIDE 4: V2 DARK-MODE ARCHITECTURAL ACG ENDING / Q&A (No Morph Binding)
# ---------------------------------------------------------------------------
def add_ending_slide(prs: Presentation, layers: Dict[str, Path]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg_solid_fallback(slide, ABYSS_INK)

    # TIER 1 & 2 (All 4 Independent Copy-Safe Visual Layers — L0 placed as bottom <p:pic>, zero '!!' Morph naming)
    _add_layer_picture(
        slide,
        png_path=layers["L0_ending_dark_stage_png"],
        svg_path=layers["L0_ending_dark_stage_svg"],
        shape_name="L0_Ending_Dark_Stage",
        media_tag="ending_L0_dark_stage",
        is_bleed=False,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L1_ending_rings_back_png"],
        svg_path=layers["L1_ending_rings_back_svg"],
        shape_name="L1_Ending_Rings_Back",
        media_tag="ending_L1_rings_back",
        is_bleed=False,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L2_ending_rings_front_png"],
        svg_path=layers["L2_ending_rings_front_svg"],
        shape_name="L2_Ending_Rings_Front",
        media_tag="ending_L2_rings_front",
        is_bleed=True,
    )
    _add_layer_picture(
        slide,
        png_path=layers["L3_ending_fg_hud_png"],
        svg_path=layers["L3_ending_fg_hud_svg"],
        shape_name="L3_Ending_FG_HUD",
        media_tag="ending_L3_fg_hud",
        is_bleed=True,
    )

    # TIER 3 (Very Top Editable Surface Layer):
    cx = SLIDE_W_IN / 2.0

    # 1. Top-Left Equal-Visual-Diameter OUC Standard Emblem (with exact-diameter crisp white circular disc)
    #    + White-Text FISE Horizontal Logo — pixel-exact position & ratio mirror of Slide 1 Cover!
    target_circle_in = 0.640
    cy_header_in = 0.610

    h_ouc = target_circle_in / (88.0 / 90.0)
    w_ouc = h_ouc
    left_ouc = 0.630
    top_ouc = cy_header_in - h_ouc / 2.0

    # Exact-diameter pure-white circular backing disc tucked flush behind official OUC emblem outer blue rim
    disc_d = target_circle_in - 0.004  # 0.636 in -> zero white fringe peeking outside official blue rim
    disc_l = left_ouc + (w_ouc - disc_d) / 2.0
    disc_t = cy_header_in - disc_d / 2.0
    disc = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(disc_l), Inches(disc_t), Inches(disc_d), Inches(disc_d))
    disc.name = "Logo_OUC_Emblem_WhiteDisc"
    disc.fill.solid()
    disc.fill.fore_color.rgb = _rgb(SURFACE_WHITE)
    disc.line.fill.background()
    _no_shadow(disc)

    fise_circle_ratio = (2.0 * 244.0 * 0.172) / 92.0
    h_fise = target_circle_in / fise_circle_ratio
    w_fise = h_fise * (460.0 / 92.0)
    top_fise = cy_header_in - h_fise / 2.0
    ouc_circle_right = left_ouc + w_ouc * (89.0 / 90.0)
    fise_internal_left = w_fise * ((4.0 + (250.0 - 244.0) * 0.172) / 460.0)
    left_fise = ouc_circle_right + 0.150 - fise_internal_left

    _add_exact_svg_box(
        slide, LOGO_OUC_EMBLEM_PNG, LOGO_OUC_EMBLEM_SVG,
        left_ouc, top_ouc, w_ouc, h_ouc, "Logo_OUC_Emblem_Ending", "ending_ouc_emblem",
    )
    _add_exact_svg_box(
        slide, LOGO_FISE_WHITE_PNG, LOGO_FISE_WHITE_SVG,
        left_fise, top_fise, w_fise, h_fise, "Logo_FISE_White_Ending", "ending_fise_white",
    )

    # 2. All Retained Editable Typography Precisely Centered (Horizontally on cx & Optically on Slide Vertical Midpoint)
    _textbox(
        slide, 2.30, 2.74, SLIDE_W_IN - 4.60, 0.86,
        text="THANK YOU",
        size_pt=52.0, color_hex=SURFACE_WHITE, bold=True, latin=FONT_EN_BLACK, char_space=170,
        shape_name="Ending_Hero_EN",
    )
    _textbox(
        slide, 2.40, 3.66, SLIDE_W_IN - 4.80, 0.44,
        text="感谢聆听 · 敬请各位专家批评指正",
        size_pt=22.0, color_hex=PAPER_BG, bold=True, char_space=45,
        shape_name="Ending_Headline_CN",
    )

    # Crisp V2 tri-color chromatic divider rule centered pixel-exact on cx
    _rect(slide, cx - 2.05, 4.22, 1.65, 0.036, OUC_COBALT)
    _rect(slide, cx - 0.30, 4.22, 0.60, 0.036, SIGNAL_YELLOW)
    _rect(slide, cx + 0.40, 4.22, 1.65, 0.036, OCEAN_CYAN)

    # Compact single-line centered editable signature & email directly beneath tri-color divider rule
    tb_meta = slide.shapes.add_textbox(Inches(2.40), Inches(4.41), Inches(SLIDE_W_IN - 4.80), Inches(0.34))
    tb_meta.name = "Ending_Contact_Metadata"
    tf_m = tb_meta.text_frame
    tf_m.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_m = tf_m.paragraphs[0]
    p_m.alignment = PP_ALIGN.CENTER
    for txt, sz, col, bld, lat in (
        ("汇报人：[姓名]", 11.0, SURFACE_WHITE, True, FONT_EN),
        ("    //    ", 10.5, SIGNAL_YELLOW, True, FONT_EN),
        ("yourname@stu.ouc.edu.cn", 11.0, SURFACE_WHITE, True, FONT_EN),
    ):
        r = p_m.add_run()
        r.text = txt
        _style_run(r, size_pt=sz, color_hex=col, bold=bld, latin=lat)


def _save_safe(prs: Presentation, target: Path) -> Path:
    try:
        prs.save(str(target))
        return target
    except PermissionError:
        alt = target.with_name(f"{target.stem}_latest.pptx")
        prs.save(str(alt))
        return alt


def _load_cached_layers(layer_dir: Path, names: Sequence[str], extra: Sequence[Tuple[str, Path]] = ()) -> Dict[str, Path] | None:
    out: Dict[str, Path] = {}
    for n in names:
        p_png = layer_dir / f"{n}.png"
        p_svg = layer_dir / f"{n}.svg"
        if not (p_png.exists() and p_svg.exists()):
            return None
        out[f"{n}_png"] = p_png
        out[f"{n}_svg"] = p_svg
    for n, d in extra:
        p_png = d / f"{n}.png"
        p_svg = d / f"{n}.svg"
        if not (p_png.exists() and p_svg.exists()):
            return None
        out[f"{n}_png"] = p_png
        out[f"{n}_svg"] = p_svg
    return out


def build_v2_deck(reuse_layers: bool = False) -> Path:
    ensure_dirs()
    cover_layers = (_load_cached_layers(LAYERS_COVER_DIR, COVER_LAYER_ORDER, [("L3_photo_frame", LAYERS_PHOTO_DIR)]) if reuse_layers else None) or render_cover_layers()
    divider_layers = (_load_cached_layers(LAYERS_DIVIDER_DIR, DIVIDER_LAYER_ORDER) if reuse_layers else None) or render_divider_layers()
    content_layers = (_load_cached_layers(LAYERS_CONTENT_DIR, CONTENT_LAYER_ORDER) if reuse_layers else None) or render_content_layers()
    ending_layers = (_load_cached_layers(LAYERS_ENDING_DIR, ENDING_LAYER_ORDER) if reuse_layers else None) or render_ending_layers()

    # Unified 27-slide Extended V2 Presentation:
    # Cover + Photo + TOC + 5 Report Chapters (Dividers 01-05 + 12 Zero-Repeat Content Layouts)
    # + 1 Copy-Ready Component Kit + 5 Spare Dividers (06-10) + Ending
    deck = Presentation()
    deck.slide_width = Inches(SLIDE_W_IN)
    deck.slide_height = Inches(SLIDE_H_IN)

    # Slide 1: Cover (100% locked)
    add_cover_slide(deck, cover_layers)
    # Slide 2: Photo Showcase (100% locked)
    add_photo_showcase_slide(deck, cover_layers)

    # Slide 3: TOC / Report Overview
    s3 = add_content_slide(deck, content_layers, "汇报目录与核心研究架构总览", "00", cached_page_num=3)
    populate_toc_slide(s3)

    # --- CHAPTER 01: Research Background & Objectives (Slides 4-6) ---
    add_divider_slide(
        deck, divider_layers,
        section_code="01",
        title_cn="研究背景与科学目标",
        subtitle_en="RESEARCH BACKGROUND & SCIENTIFIC OBJECTIVES",
        roadmap=(
            ("01", OUC_COBALT,    "海洋颗粒物生态与固有光学意义"),
            ("02", OCEAN_CYAN,    "单一维度光学观测的类间混叠瓶颈"),
            ("03", SIGNAL_YELLOW, "快照式光谱—偏振联合分类目标"),
        ),
    )
    s5 = add_content_slide(deck, content_layers, "研究背景：海洋颗粒物多维光学观测瓶颈", "01", cached_page_num=5)
    populate_layout_3col_comparison(s5)
    s6 = add_content_slide(deck, content_layers, "研究现状：物理机理模型与数据驱动方法对比", "01", cached_page_num=6)
    populate_layout_dual_mechanism_bridge(s6)

    # --- CHAPTER 02: Research Plan, Optical System & Data (Slides 7-10) ---
    add_divider_slide(
        deck, divider_layers,
        section_code="02",
        title_cn="研究思路与实验系统",
        subtitle_en="METHODOLOGY, OPTICAL SYSTEM & DATASET CONSTRUCTION",
        roadmap=(
            ("01", OUC_COBALT,    "三阶段递进式总体技术路线框架"),
            ("02", OCEAN_CYAN,    "快照式光谱—偏振双通道测量装置"),
            ("03", SIGNAL_YELLOW, "多源颗粒样本库与五步质控预处理"),
        ),
    )
    s8 = add_content_slide(deck, content_layers, "研究目标与总体技术路线图", "02", cached_page_num=8)
    populate_layout_roadmap_pipeline(s8)
    s9 = add_content_slide(deck, content_layers, "快照式光谱—偏振双通道测量系统原理", "02", cached_page_num=9)
    populate_layout_optical_schematic_callouts(s9)
    s10 = add_content_slide(deck, content_layers, "多源样本数据集构建与预处理管线", "02", cached_page_num=10)
    populate_layout_data_pipeline_sources(s10)

    # --- CHAPTER 03: Joint Classification Model & Physics Constraints (Slides 11-13) ---
    add_divider_slide(
        deck, divider_layers,
        section_code="03",
        title_cn="联合分类模型与机理",
        subtitle_en="PHYSICS-GUIDED MULTIMODAL MODEL & OPTIMIZATION",
        roadmap=(
            ("01", OUC_COBALT,    "Stokes / Mueller 散射物理表征方程"),
            ("02", OCEAN_CYAN,    "物理可实现性约束与跨模态对齐损失"),
            ("03", SIGNAL_YELLOW, "双分支交叉注意力与贝叶斯闭环优化"),
        ),
    )
    s12 = add_content_slide(deck, content_layers, "光谱—偏振联合物理表征与数学模型", "03", cached_page_num=12)
    populate_layout_formula_params_table(s12)
    s13 = add_content_slide(deck, content_layers, "双分支特征融合网络与贝叶斯参数优化", "03", cached_page_num=13)
    populate_layout_model_bayesian_loop(s13)

    # --- CHAPTER 04: Experiments & Cross-Sea Generalization (Slides 14-17) ---
    add_divider_slide(
        deck, divider_layers,
        section_code="04",
        title_cn="实验结果与泛化分析",
        subtitle_en="EXPERIMENTAL EVALUATION & CROSS-SEA GENERALIZATION",
        roadmap=(
            ("01", OUC_COBALT,    "典型海洋颗粒物光谱与 DoLP 特征解耦"),
            ("02", OCEAN_CYAN,    "多模型消融性能大表与四类混淆矩阵"),
            ("03", SIGNAL_YELLOW, "黄渤海 / 东海 / 南海实测迁移精度验证"),
        ),
    )
    s15 = add_content_slide(deck, content_layers, "典型海洋颗粒物光谱与偏振特征对比分析", "04", cached_page_num=15)
    populate_layout_dual_curves_callouts(s15)
    s16 = add_content_slide(deck, content_layers, "多模型消融实验与四类颗粒物分类性能", "04", cached_page_num=16)
    populate_layout_kpi_ablation_confusion(s16)
    s17 = add_content_slide(deck, content_layers, "跨海区实测泛化验证与模型精度对比", "04", cached_page_num=17)
    populate_layout_cross_sea_validation(s17)

    # --- CHAPTER 05: Innovations & Project Schedule (Slides 18-20) ---
    add_divider_slide(
        deck, divider_layers,
        section_code="05",
        title_cn="创新点与进度安排",
        subtitle_en="KEY INNOVATIONS, SCHEDULE & NEXT-STAGE PLAN",
        roadmap=(
            ("01", OUC_COBALT,    "机理约束表征与跨水体迁移两大创新点"),
            ("02", OCEAN_CYAN,    "亚微米细分、样机封装与全季节扩样计划"),
            ("03", SIGNAL_YELLOW, "2025.10 - 2026.12 阶段甘特表与里程碑"),
        ),
    )
    s19 = add_content_slide(deck, content_layers, "核心创新点与下一步工作计划", "05", cached_page_num=19)
    populate_layout_innovations_nextsteps(s19)
    s20 = add_content_slide(deck, content_layers, "研究进度安排与阶段里程碑甘特表", "05", cached_page_num=20)
    populate_layout_gantt_schedule(s20)

    # --- SLIDE 21: Reusable Component Kit Cheat-Sheet ---
    s21 = add_content_slide(deck, content_layers, "模板组件速取板：图形 · 标示线 · 表格 · 文本样式", "KIT", cached_page_num=21)
    populate_layout_component_kit(s21)

    # --- SPARE SECTION DIVIDERS 06..10 (Slides 22-26, ready to pick/reorder without manual 3-layer edits!) ---
    spare_dividers = (
        (
            "06", "实验数据与误差分析", "DATA QUALITY & UNCERTAINTY ANALYSIS",
            (
                ("01", OUC_COBALT,    "多源样本质控与系统辐射偏振定标"),
                ("02", OCEAN_CYAN,    "浊度扰动与微气泡噪声敏感性检验"),
                ("03", SIGNAL_YELLOW, "误差传递边界与模型置信度评估"),
            ),
        ),
        (
            "07", "关键技术与工程实现", "KEY TECHNOLOGIES & SYSTEM ENGINEERING",
            (
                ("01", OUC_COBALT,    "快照双通道光路紧凑化机械集成"),
                ("02", OCEAN_CYAN,    "FPGA 硬件级微秒同步与边缘推理"),
                ("03", SIGNAL_YELLOW, "100 m 级水密耐压封装与暗室防反"),
            ),
        ),
        (
            "08", "跨区域应用与对比评估", "MULTI-REGION APPLICATION & BENCHMARK",
            (
                ("01", OUC_COBALT,    "近岸高浊度水体颗粒成分精细分离"),
                ("02", OCEAN_CYAN,    "赤潮藻华生消过程动态剖面追踪"),
                ("03", SIGNAL_YELLOW, "微塑料污染热点海域快速走航筛查"),
            ),
        ),
        (
            "09", "阶段成果与论文发表", "RESEARCH ACHIEVEMENTS & PUBLICATIONS",
            (
                ("01", OUC_COBALT,    "已发表及在审高水平 SCI 期刊论文"),
                ("02", OCEAN_CYAN,    "发明专利、软件著作权与开源代码库"),
                ("03", SIGNAL_YELLOW, "航次海试任务与科研项目支撑情况"),
            ),
        ),
        (
            "10", "总结展望与答辩备录", "CONCLUSIONS, OUTLOOK & APPENDIX",
            (
                ("01", OUC_COBALT,    "核心科学结论与关键性能指标汇总"),
                ("02", OCEAN_CYAN,    "面向深远海智能光学监测的未来展望"),
                ("03", SIGNAL_YELLOW, "专家答疑补充图表与参数推导备录"),
            ),
        ),
    )
    for sc, tc, se, rm in spare_dividers:
        add_divider_slide(deck, divider_layers, section_code=sc, title_cn=tc, subtitle_en=se, roadmap=rm)

    # Slide 27: Ending (100% locked)
    add_ending_slide(deck, ending_layers)
    saved_deck = _save_safe(deck, PPTX_DECK_OUT)

    print("=" * 88)
    print(f"OUC Kinetic V2 ({len(deck.slides)}-Slide Extended Report & Template Deck) // Build Complete")
    print("=" * 88)
    print(f"  [DECK  ] Unified {len(deck.slides)}-Slide PPTX -> {saved_deck} ({saved_deck.stat().st_size / 1024:.1f} KB)")
    print(
        f"  [LAYERS] Cover+Photo: {len(cover_layers)} | Divider(x10): {len(divider_layers)} | "
        f"Content(x14): {len(content_layers)} | Ending: {len(ending_layers)}"
    )
    print("=" * 88)
    return saved_deck


if __name__ == "__main__":
    build_v2_deck(reuse_layers="--reuse-layers" in sys.argv)
