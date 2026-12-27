"""True 4-layer 4K + Pure-Vector SVG Dark-Mode Architectural ACG Ending / Q&A renderer.

Strictly aligned to OUC Kinetic V2's restrained 4-color marine-tactical palette:
  ABYSS_INK (#0B152E) / DEEP_NAVY (#102044) + OUC_COBALT (#0E4FA8) + OCEAN_CYAN (#00A8E8)
  + SURFACE_WHITE (#FFFFFF) + <3% SIGNAL_YELLOW (#F5C400). Zero magenta/purple, zero stars/diamonds.

Dark-mode curtain-call counterpart to Slide 1 Cover's bright architectural perspective stage:
  - L0_ending_dark_stage.{png,svg}  : 1920x1080 logical (3840x2160 PNG) — inverted abyssal depth stage
                                      (outer #102044 darkening smoothly toward #050B18 vanishing core,
                                      zero bright glow / zero <feGaussianBlur>) + dark-mode 1-point
                                      perspective ceiling/floor CAD grids + mirrored CAD 'OUC' & '1924'
  - L1_ending_rings_back.{png,svg}  : 1920x1080 logical (3840x2160 PNG) — back half of compact, wide-angle
                                      (~35 deg) counter-tilted concentric 3D polarimetry rings (zero 3D clash)
  - L2_ending_rings_front.{png,svg} : 2560x1720 bleed  (5120x3440 PNG) — front half of compact 3D orbital
                                      polarimetry rings contained cleanly inside the 16:9 viewport with bleed safety
  - L3_ending_fg_hud.{png,svg}      : 2560x1720 bleed  (5120x3440 PNG) — pure diagonal Architectural ACG
                                      evolution of Cover L5: ONLY bottom-left & top-right dark-marine visor
                                      blades + parallel cyan/cobalt bars + bottom-left micro Signal Yellow ticks
                                      (top-left & bottom-right kept 100% clean)

Also saves composites in output/composites/:
  - ending_full_preview.{png,svg}   : Full L0..L3 slide-viewport preview (1920x1080)
  - ending_bleed_overview.png       : Full 2560x1720 bleed overview with yellow slide-frame guide
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from render_cover_layers import (
    RingQuad,
    SvgLayer,
    _compose_svg_doc,
    _crop_bleed_to_viewport,
    _draw_cad_text_on_3d_plane,
    _fmt_pts,
    _generate_3d_ring_data,
    _line,
    _new_layer,
    _poly,
    _project_3d,
    _soft_shadow_from_poly,
)
from v2_config import (
    ABYSS_INK,
    BLEED_PX,
    COBALT_MID,
    COMPOSITE_DIR,
    ENDING_LAYER_ORDER,
    EXPORT_DPI,
    H_4K,
    H_BLEED_4K,
    ICE_CYAN,
    LAYERS_ENDING_DIR,
    LOGICAL_H,
    LOGICAL_W,
    OCEAN_CYAN,
    OUC_COBALT,
    SCALE,
    SIGNAL_YELLOW,
    W_4K,
    W_BLEED_4K,
    ensure_dirs,
    hex_rgb,
    hex_rgba,
)

W, H, S = LOGICAL_W, LOGICAL_H, SCALE


# ---------------------------------------------------------------------------
# LAYER 0: Inverted Abyssal Depth Stage (Darker Toward Center, Zero Glow) + 3D Grid + CAD 'OUC' & '1924'
# ---------------------------------------------------------------------------
def build_L0_ending_dark_stage() -> Tuple[Image.Image, SvgLayer]:
    svg = SvgLayer("L0_ending_dark_stage")

    # Inverted spatial depth gradient: darker abyssal core (#050B18) at vanishing center ->
    # rich deep-marine (#102044) along outer architectural walls (zero bright glow, zero <feGaussianBlur>)
    svg.add_def(
        '<radialGradient id="e0_abyss_depth_grad" cx="50%" cy="50%" r="68%" fx="50%" fy="50%">'
        '<stop offset="0%" stop-color="#050B18"/>'
        '<stop offset="42%" stop-color="#081228"/>'
        f'<stop offset="74%" stop-color="{ABYSS_INK}"/>'
        '<stop offset="100%" stop-color="#102044"/>'
        "</radialGradient>"
    )
    svg.add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#e0_abyss_depth_grad)"/>')

    # Exact matching 4K PNG inverted radial depth gradient (zero spotlight/halo)
    xs = np.linspace(-1.0, 1.0, W, dtype=np.float32)
    ys = np.linspace(-1.0, 1.0, H, dtype=np.float32)
    X, Y = np.meshgrid(xs, ys)
    rad = np.clip(np.sqrt((X * 0.86) ** 2 + (Y * 1.04) ** 2) / 1.32, 0.0, 1.0)

    c0 = np.array(hex_rgb("#050B18"), dtype=np.float32)
    c1 = np.array(hex_rgb("#081228"), dtype=np.float32)
    c2 = np.array(hex_rgb(ABYSS_INK), dtype=np.float32)
    c3 = np.array(hex_rgb("#102044"), dtype=np.float32)

    m1 = rad <= 0.42
    m2 = (rad > 0.42) & (rad <= 0.74)
    t1 = np.clip(rad / 0.42, 0.0, 1.0)[..., None]
    t2 = np.clip((rad - 0.42) / 0.32, 0.0, 1.0)[..., None]
    t3 = np.clip((rad - 0.74) / 0.26, 0.0, 1.0)[..., None]
    rgb = np.where(
        m1[..., None],
        c0 * (1.0 - t1) + c1 * t1,
        np.where(m2[..., None], c1 * (1.0 - t2) + c2 * t2, c2 * (1.0 - t3) + c3 * t3),
    )

    alpha = np.full((H, W, 1), 255.0, dtype=np.float32)
    base_1x = Image.fromarray(np.clip(np.concatenate([rgb, alpha], axis=-1), 0, 255).astype(np.uint8), mode="RGBA")
    layer = base_1x.resize((W_4K, H_4K), Image.Resampling.BILINEAR)

    # Dark-mode 1-point perspective ceiling & floor CAD grids (mirroring Cover L0 geometry)
    cad_layer = _new_layer(bleed=False)
    cdraw = ImageDraw.Draw(cad_layer)

    grid_configs = [
        (-1.42, 0.76, [2.25, 1.40, 0.55, -0.15, -0.84, -1.65, -2.65, -3.75, -4.86, -6.20]),
        ( 1.68, 0.68, [2.10, 1.10, 0.20, -0.60, -1.41, -2.25, -3.12, -4.15, -5.40, -6.80]),
    ]
    for plane_y, base_op, z_vals in grid_configs:
        for zi, zv in enumerate(z_vals):
            fade = max(0.16, 1.0 - zi / (len(z_vals) + 1.1))
            p_l = _project_3d(np.array([-10.5, plane_y, zv]))
            p_r = _project_3d(np.array([+10.5, plane_y, zv]))
            col = hex_rgba("#2B58A4" if zi <= 4 else "#1A376B", base_op * fade)
            _line(cdraw, (p_l[0], p_l[1]), (p_r[0], p_r[1]), col, width=1.35 * fade + 0.45, svg=svg)

        for gx in np.linspace(-7.2, 7.2, 19):
            p_near = _project_3d(np.array([gx, plane_y, 2.35]))
            p_far = _project_3d(np.array([gx, plane_y, -7.00]))
            is_accent = abs(round(gx, 1)) in (0.0, 1.6, 3.2)
            col = hex_rgba("#3064BA" if is_accent else "#1C3B72", base_op * (0.68 if is_accent else 0.44))
            _line(cdraw, (p_near[0], p_near[1]), (p_far[0], p_far[1]), col, width=1.25 if is_accent else 0.85, svg=svg)

    # Low-contrast mirrored CAD perspective lettering:
    # Ceiling 'OUC' cleanly below top-left logos (y~128..218 px) & above upper ring apex
    _draw_cad_text_on_3d_plane(
        cdraw, svg, text="OUC", plane_y=1.68, x_span=(-2.65, 2.65), z_top=-1.70, z_bot=-3.55,
        gap_ratio=0.30, stroke_hex=COBALT_MID, stroke_alpha=0.40, hatch_alpha=0.20, fill_alpha=0.055,
    )
    # Floor '1924' matches Cover L0 floor perspective anchor (completely unobstructed with zero bottom text!)
    _draw_cad_text_on_3d_plane(
        cdraw, svg, text="1924", plane_y=-1.42, x_span=(-2.55, 2.55), z_top=-4.86, z_bot=-0.84,
        gap_ratio=0.22, stroke_hex=COBALT_MID, stroke_alpha=0.42, hatch_alpha=0.22, fill_alpha=0.060,
    )

    layer.alpha_composite(cad_layer)
    return layer, svg


# ---------------------------------------------------------------------------
# LAYERS 1 & 2: Compact, Wide-Cross-Angle (~35 deg) Concentric 3D Orbital Polarimetry Rings
# L1_ending_rings_back (1920x1080) & L2_ending_rings_front (2560x1720 BLEED)
# ---------------------------------------------------------------------------
def _render_dark_ring_half_layered(
    layer_id: str,
    ring_passes: Sequence[Tuple[Sequence[RingQuad], Sequence[Sequence[Tuple[float, float]]]]],
    shadow_offset: Tuple[float, float],
    shadow_blur: float,
    shadow_alpha: float,
    rim_width: float,
    bleed: bool = False,
    shadow_steps: int = 8,
) -> Tuple[Image.Image, SvgLayer]:
    """Render back-to-front dark-mode ring passes so the upper inner ring casts seamless shadow onto the outer ring."""
    off_px = float(BLEED_PX) if bleed else 0.0
    layer = _new_layer(bleed=bleed)
    svg = SvgLayer(layer_id)
    ox, oy = shadow_offset

    for quads, shadow_ribbons in ring_passes:
        if not quads:
            continue
        sh = _new_layer(bleed=bleed)
        sd = ImageDraw.Draw(sh)
        for _z, pts, _col, _rim in quads:
            _poly(sd, [(x + ox, y + oy) for x, y in pts], fill=hex_rgba("#030712", shadow_alpha), off_px=off_px)
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=shadow_blur * S)))

        for ribbon in shadow_ribbons:
            svg.soft_shadow_poly(
                ribbon, offset=shadow_offset, blur_px=shadow_blur, color_hex="#030712", alpha=shadow_alpha, steps=shadow_steps,
            )

        draw = ImageDraw.Draw(layer)
        for _z, pts, col, rim in quads:
            _poly(draw, pts, fill=col, svg=svg, seam_stroke=True, off_px=off_px)
            if rim is not None:
                _line(draw, pts[0], pts[1], rim, width=rim_width, svg=svg, linecap="round", off_px=off_px)

    return layer, svg


def _render_ending_L2_front_seamless(
    f1: Sequence[RingQuad],
    f2: Sequence[RingQuad],
    sf1: Sequence[Sequence[Tuple[float, float]]],
    sf2: Sequence[Sequence[Tuple[float, float]]],
    shadow_offset: Tuple[float, float],
    shadow_blur: float,
    shadow_alpha: float,
    rim_width: float,
    y_zone_split: float = 780.0,
    shadow_steps: int = 8,
) -> Tuple[Image.Image, SvgLayer]:
    """Render Ending L2_ending_rings_front with exact 1x ground shadow AND seamless nested ring-over-ring shadows.

    Nested astrolabe occlusion order on Ending L2 split cleanly across open space at y=780 px:
      - Upper-right zone (y < 780):  Inner Ring 2 (thin) crosses IN FRONT of Outer Ring 1 (thick) -> R2 casts shadow onto R1,
        matching R2's exact shadow falling onto L1_ending_rings_back across R1's z_split with zero horizontal cutoff!
      - Lower zone (y >= 780):       Outer Ring 1 (thick) crosses IN FRONT of Inner Ring 2 (thin) at BOTH lower-left (~900)
        and lower-right (~985) crossings -> R1 casts shadow onto R2!
    """
    off_px = float(BLEED_PX)
    layer = _new_layer(bleed=True)
    svg = SvgLayer("L2_ending_rings_front")
    ox, oy = shadow_offset
    sh_hex = "#030712"

    def _blur_shadow_img(quads: Sequence[RingQuad]) -> Image.Image:
        sh = _new_layer(bleed=True)
        sd = ImageDraw.Draw(sh)
        for _z, pts, _col, _rim in quads:
            _poly(sd, [(x + ox, y + oy) for x, y in pts], fill=hex_rgba(sh_hex, shadow_alpha), off_px=off_px)
        return sh.filter(ImageFilter.GaussianBlur(radius=shadow_blur * S))

    def _draw_quads_img(quads: Sequence[RingQuad]) -> Image.Image:
        im = _new_layer(bleed=True)
        d = ImageDraw.Draw(im)
        for _z, pts, col, rim in quads:
            _poly(d, pts, fill=col, seam_stroke=True, off_px=off_px)
            if rim is not None:
                _line(d, pts[0], pts[1], rim, width=rim_width, linecap="round", off_px=off_px)
        return im

    def _emit_quads_svg(quads: Sequence[RingQuad]) -> None:
        for _z, pts, col, rim in quads:
            svg.poly(pts, fill=col, seam_stroke=True)
            if rim is not None:
                svg.line(pts[0], pts[1], rim, width=rim_width, linecap="round")

    def _clip_shadow_to_mask(shadow_img: Image.Image, target_img: Image.Image) -> Image.Image:
        sh_arr = np.asarray(shadow_img, dtype=np.float32)
        mk_arr = np.asarray(target_img.split()[3], dtype=np.float32) / 255.0
        out = sh_arr.copy()
        out[:, :, 3] = np.clip(np.round(sh_arr[:, :, 3] * mk_arr), 0, 255)
        return Image.fromarray(out.astype(np.uint8), mode="RGBA")

    def _emit_clipped_shadow_svg(
        clip_id: str,
        target_quads: Sequence[RingQuad],
        caster_ribbons: Sequence[Sequence[Tuple[float, float]]],
    ) -> None:
        if not target_quads or not caster_ribbons:
            return
        clip_polys = "".join(f'<polygon points="{_fmt_pts(pts)}"/>' for _z, pts, _c, _r in target_quads)
        svg.add_def(f'<clipPath id="{clip_id}">{clip_polys}</clipPath>')
        tmp = SvgLayer("tmp")
        for ribbon in caster_ribbons:
            tmp.soft_shadow_poly(
                ribbon, offset=shadow_offset, blur_px=shadow_blur, color_hex=sh_hex, alpha=shadow_alpha, steps=shadow_steps,
            )
        inner = "\n      ".join(tmp.elements)
        svg.add(f'<g clip-path="url(#{clip_id})">\n      {inner}\n    </g>')

    def _mean_y(q: RingQuad) -> float:
        return sum(p[1] for p in q[1]) / len(q[1])

    f1_lower = sorted([q for q in f1 if _mean_y(q) >= y_zone_split], key=lambda q: q[0])
    f1_upper = sorted([q for q in f1 if _mean_y(q) < y_zone_split], key=lambda q: q[0])
    f2_lower = sorted([q for q in f2 if _mean_y(q) >= y_zone_split], key=lambda q: q[0])
    f2_all = sorted(f2, key=lambda q: q[0])

    # Seamless 6-step painter order (ZERO clip seam across R1's z_split at y=598, exact 1x shadow everywhere!):
    #   1. R1 full unbroken ground shadow
    #   2. R1 upper-right zone (y < 780, behind R2) -> joins L1 back-overlap seamlessly
    #   3. R2 full unbroken shadow (UNCLIPPED -> darkens L1 R1_back & L2 R1_upper in ONE continuous pass!)
    #   4. All R2 front quads (unbroken!)
    #   5. R1 shadow clipped strictly to R2 lower zone (y >= 780, both lower R1-over-R2 crossings!)
    #   6. R1 lower quads (y >= 780, cleanly on top of R2)
    sh1_full = _blur_shadow_img(f1)
    sh2_full = _blur_shadow_img(f2)

    layer.alpha_composite(sh1_full)
    layer.alpha_composite(_draw_quads_img(f1_upper))
    layer.alpha_composite(sh2_full)
    im_r2_lower = _draw_quads_img(f2_lower)
    layer.alpha_composite(_draw_quads_img(f2_all))
    layer.alpha_composite(_clip_shadow_to_mask(sh1_full, im_r2_lower))
    layer.alpha_composite(_draw_quads_img(f1_lower))

    for ribbon in sf1:
        svg.soft_shadow_poly(
            ribbon, offset=shadow_offset, blur_px=shadow_blur, color_hex=sh_hex, alpha=shadow_alpha, steps=shadow_steps,
        )
    _emit_quads_svg(f1_upper)
    for ribbon in sf2:
        svg.soft_shadow_poly(
            ribbon, offset=shadow_offset, blur_px=shadow_blur, color_hex=sh_hex, alpha=shadow_alpha, steps=shadow_steps,
        )
    _emit_quads_svg(f2_all)
    _emit_clipped_shadow_svg("clip_ending_L2_r2_lower", f2_lower, sf1)
    _emit_quads_svg(f1_lower)

    return layer, svg


def build_ending_rings_L1_and_L2() -> Tuple[Image.Image, SvgLayer, Image.Image, SvgLayer]:
    """Build concentric nested 3D rings (outer ring interlocking in front of steeper inner ring below) with seamless shadows."""
    # Strictly concentric 3D center (0.00, 0.145, -0.40): inner r_out=2.102 < outer r_in=2.243 everywhere ->
    # zero 3D collision, dramatic astrolabe interlock with visible lower-left & lower-right crossings + bottom bleed!
    ring_center = (0.00, 0.145, -0.40)
    z_split = -0.38
    dark_wall_palette = (OUC_COBALT, "#163366")

    # Outer bold orbital ring: shallower pitch (29.5 deg) sweeps boldly IN FRONT of inner ring at lower crossings
    b1, f1, sb1, sf1 = _generate_3d_ring_data(
        radius=2.30,
        band_w=0.114,
        extrude_h=0.060,
        rot_xyz=(29.5, -6.0, -11.5),
        center_3d=ring_center,
        z_split=z_split,
        n_seg=360,
        face_palette=(OCEAN_CYAN, COBALT_MID, OUC_COBALT),
        accent_yellow_deg=(292.0, 306.0),
        wall_palette=dark_wall_palette,
    )
    # Inner slender orbital ring: steeper counter-tilted pitch (51.5 deg, +15.5 deg roll) nests cleanly inside & crosses
    # OVER outer ring at top-left & right-mid while passing BEHIND outer ring across both lower front crossings!
    b2, f2, sb2, sf2 = _generate_3d_ring_data(
        radius=2.08,
        band_w=0.044,
        extrude_h=0.028,
        rot_xyz=(51.5, 8.5, 15.5),
        center_3d=ring_center,
        z_split=z_split,
        n_seg=360,
        face_palette=(ICE_CYAN, OCEAN_CYAN, COBALT_MID),
        accent_yellow_deg=(126.0, 138.0),
        wall_palette=dark_wall_palette,
    )

    # Identical shadow parameters across L1 & L2 guarantee 100% seamless continuous shadows across z_split!
    L1_png, L1_svg = _render_dark_ring_half_layered(
        "L1_ending_rings_back",
        [(sorted(b1, key=lambda q: q[0]), sb1), (sorted(b2, key=lambda q: q[0]), sb2)],
        shadow_offset=(10.0, 16.0),
        shadow_blur=12.0,
        shadow_alpha=0.44,
        rim_width=1.4,
        bleed=False,
        shadow_steps=8,
    )
    L2_png, L2_svg = _render_ending_L2_front_seamless(
        f1, f2, sf1, sf2,
        shadow_offset=(10.0, 16.0),
        shadow_blur=12.0,
        shadow_alpha=0.44,
        rim_width=1.8,
        y_zone_split=780.0,
        shadow_steps=8,
    )
    return L1_png, L1_svg, L2_png, L2_svg


# ---------------------------------------------------------------------------
# LAYER 3: Diagonal Architectural ACG Corner Visors — Bottom-Left & Top-Right ONLY (2560x1720 BLEED)
# Mirrors Cover L5 diagonal geometry; top-left (logos) & bottom-right kept 100% clean
# ---------------------------------------------------------------------------
def build_L3_ending_fg_hud() -> Tuple[Image.Image, SvgLayer]:
    off_px = float(BLEED_PX)
    layer = _new_layer(bleed=True)
    svg = SvgLayer("L3_ending_fg_hud")

    # Bottom-left visor blade (clean ~45 deg diagonal crossing viewport at (0, 895) & (185, 1080),
    # extending ~160 px cleanly into the 320 px bleed!)
    bl_p0 = (-160.0, 735.0)
    bl_p1 = (345.0, 1240.0)
    bl_blade = [bl_p0, bl_p1, (-160.0, 1240.0)]
    inv_s2 = 1.0 / math.sqrt(2.0)
    bl_nx, bl_ny = +inv_s2, -inv_s2
    s0_a = (bl_p0[0] + bl_nx * 18.0, bl_p0[1] + bl_ny * 18.0)
    s0_b = (bl_p1[0] + bl_nx * 18.0, bl_p1[1] + bl_ny * 18.0)
    bl_strip = [
        (s0_a[0] + bl_nx * 17.0, s0_a[1] + bl_ny * 17.0),
        (s0_b[0] + bl_nx * 17.0, s0_b[1] + bl_ny * 17.0),
        s0_b,
        s0_a,
    ]
    bl_line_p0 = (s0_a[0] + bl_nx * 30.0, s0_a[1] + bl_ny * 30.0)
    bl_line_p1 = (s0_b[0] + bl_nx * 30.0, s0_b[1] + bl_ny * 30.0)

    # Top-right visor blade (matching ~45 deg diagonal crossing viewport at (1735, 0) & (1920, 185),
    # extending ~160 px cleanly into the 320 px bleed!)
    tr_p0 = (1575.0, -160.0)
    tr_p1 = (2080.0, 345.0)
    tr_blade = [tr_p0, (2080.0, -160.0), tr_p1]
    tr_nx, tr_ny = -inv_s2, +inv_s2
    t0_a = (tr_p0[0] + tr_nx * 18.0, tr_p0[1] + tr_ny * 18.0)
    t0_b = (tr_p1[0] + tr_nx * 18.0, tr_p1[1] + tr_ny * 18.0)
    tr_strip = [
        t0_a,
        t0_b,
        (t0_b[0] + tr_nx * 17.0, t0_b[1] + tr_ny * 17.0),
        (t0_a[0] + tr_nx * 17.0, t0_a[1] + tr_ny * 17.0),
    ]
    tr_line_p0 = (t0_a[0] + tr_nx * 30.0, t0_a[1] + tr_ny * 30.0)
    tr_line_p1 = (t0_b[0] + tr_nx * 30.0, t0_b[1] + tr_ny * 30.0)

    for poly_s, off in ((bl_blade, (10.0, -10.0)), (tr_blade, (-10.0, 12.0))):
        layer.alpha_composite(
            _soft_shadow_from_poly(poly_s, offset=off, blur_px=15.0, color_hex="#030712", alpha=0.45, svg=svg, bleed=True)
        )

    draw = ImageDraw.Draw(layer)
    _poly(draw, bl_blade, fill=hex_rgba("#102044", 0.97), outline=hex_rgba(COBALT_MID, 0.52), width=1.4, svg=svg, off_px=off_px)
    _poly(draw, bl_strip, fill=hex_rgba(OCEAN_CYAN, 0.92), svg=svg, off_px=off_px)
    _line(draw, bl_line_p0, bl_line_p1, hex_rgba(OUC_COBALT, 0.52), width=1.8, svg=svg, off_px=off_px)

    _poly(draw, tr_blade, fill=hex_rgba("#102044", 0.97), outline=hex_rgba(COBALT_MID, 0.52), width=1.4, svg=svg, off_px=off_px)
    _poly(draw, tr_strip, fill=hex_rgba(OUC_COBALT, 0.92), svg=svg, off_px=off_px)
    _line(draw, tr_line_p0, tr_line_p1, hex_rgba(OCEAN_CYAN, 0.52), width=1.8, svg=svg, off_px=off_px)

    # Tactical Signal Yellow micro-hazard ticks tucked inside bottom-left foreground blade (Cover L5 motif)
    for i in range(4):
        hx = 26.0 + i * 22.0
        hy = 1024.0
        _poly(
            draw,
            [(hx, hy), (hx + 11.0, hy), (hx + 20.0, hy + 23.0), (hx + 9.0, hy + 23.0)],
            fill=hex_rgba(SIGNAL_YELLOW, 0.98),
            svg=svg,
            off_px=off_px,
        )

    return layer, svg


def render_ending_layers() -> Dict[str, Path]:
    ensure_dirs()

    L0_png, L0_svg = build_L0_ending_dark_stage()
    L1_png, L1_svg, L2_png, L2_svg = build_ending_rings_L1_and_L2()
    L3_png, L3_svg = build_L3_ending_fg_hud()

    layer_specs = [
        ("L0_ending_dark_stage", L0_png, L0_svg, False),
        ("L1_ending_rings_back", L1_png, L1_svg, False),
        ("L2_ending_rings_front", L2_png, L2_svg, True),
        ("L3_ending_fg_hud", L3_png, L3_svg, True),
    ]
    assert tuple(n for n, _, _, _ in layer_specs) == ENDING_LAYER_ORDER

    valid_stems = set(ENDING_LAYER_ORDER)
    for f in LAYERS_ENDING_DIR.iterdir():
        if f.is_file() and f.stem not in valid_stems:
            f.unlink()

    saved: Dict[str, Path] = {}
    for name, img, svg_lyr, is_bleed in layer_specs:
        p_png = LAYERS_ENDING_DIR / f"{name}.png"
        p_svg = LAYERS_ENDING_DIR / f"{name}.svg"
        img.save(p_png, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
        p_svg.write_text(_compose_svg_doc([svg_lyr], bleed_px=BLEED_PX if is_bleed else 0), encoding="utf-8")
        saved[f"{name}_png"] = p_png
        saved[f"{name}_svg"] = p_svg

    # Composite 1: Full L0..L3 slide-viewport preview (1920x1080)
    full = L0_png.copy()
    full.alpha_composite(L1_png)
    full.alpha_composite(_crop_bleed_to_viewport(L2_png))
    full.alpha_composite(_crop_bleed_to_viewport(L3_png))
    full_png = COMPOSITE_DIR / "ending_full_preview.png"
    full_svg = COMPOSITE_DIR / "ending_full_preview.svg"
    full.convert("RGB").save(full_png, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
    full_svg.write_text(_compose_svg_doc([L0_svg, L1_svg, L2_svg, L3_svg], bleed_px=0), encoding="utf-8")
    saved["ending_full_preview_png"] = full_png
    saved["ending_full_preview_svg"] = full_svg

    # Composite 2: Full 2560x1720 bleed overview with yellow slide-frame guide
    bleed_prev = Image.new("RGBA", (W_BLEED_4K, H_BLEED_4K), hex_rgba("#0B152E", 1.0))
    pad = BLEED_PX * S
    bleed_prev.paste(L0_png, (pad, pad))
    bleed_prev.alpha_composite(L1_png, dest=(pad, pad))
    bleed_prev.alpha_composite(L2_png)
    bleed_prev.alpha_composite(L3_png)
    bdraw = ImageDraw.Draw(bleed_prev)
    bdraw.rectangle([pad, pad, pad + W_4K - 1, pad + H_4K - 1], outline=hex_rgba(SIGNAL_YELLOW, 0.85), width=2)
    bleed_prev_path = COMPOSITE_DIR / "ending_bleed_overview.png"
    bleed_prev.convert("RGB").save(bleed_prev_path, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
    saved["ending_bleed_overview_png"] = bleed_prev_path

    return saved


if __name__ == "__main__":
    res = render_ending_layers()
    for k, p in res.items():
        print(f"[ENDING] {k:30s} -> {p.name} ({p.stat().st_size / 1024:.1f} KB)")
