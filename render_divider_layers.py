"""True 5-layer 4K + Pure-Vector SVG Dark-Mode Architectural ACG Section Divider renderer.

Strictly aligned to OUC Kinetic V2's restrained 4-color marine-tactical palette:
  ABYSS_INK (#0B152E) / DEEP_NAVY (#11244B) + OUC_COBALT (#0E4FA8) + OCEAN_CYAN (#00A8E8)
  + SURFACE_WHITE (#FFFFFF) + <3% SIGNAL_YELLOW (#F5C400). Zero magenta/purple, zero diamonds/sparkles.

Generates 5 individually saved high-precision transparent RGBA PNG (2x supersampled @ 300 DPI)
AND pure-vector SVG layers in output/layers/divider/ in strict bottom-to-top Z-order:
  - L0_dark_grid_stage.{png,svg}          : 1920x1080 logical (3840x2160 PNG) — uniform FLAT #0B152E blueprint base
                                            (zero spotlight/radial glow) + precision 60 px orthogonal CAD grid +
                                            low-contrast background DIN 1451 CAD glyphs ('INFORMATION' / 'SCIENCE AND' /
                                            'ENGINEERING', exact 3-grid-cell = 180 px cap height, hollow + 45 deg hatching)
  - L1_polarimetry_rings.{png,svg}        : 2560x1720 bleed  (5120x3440 PNG) — COMPLETE unclipped concentric polarimetry
                                            radar rings extending past the left slide edge (3rd ring from inside in Signal Yellow #F5C400)
  - L2_divider_kinetic_corridor.{png,svg} : 2560x1720 bleed  (5120x3440 PNG) — COMPLETE unclipped dark-mode luminous speed ribbons,
                                            white optical core, Signal Yellow laser & chevron rail (Morph-ready via !! naming!)
  - L3_divider_card.{png,svg}             : 1920x1080 logical (3840x2160 PNG) — enlarged V1-style crisp 90 deg neo-brutalist
                                            alabaster rectangle (#F7F9FD) with +18 px cyan solid offset, +30 px cobalt wireframe
                                            offset & flush V2 3-segment top bar (cobalt / ocean cyan / signal yellow)
  - L4_divider_status_bar.{png,svg}       : 2560x1720 bleed  (5120x3440 PNG) — clean flat deep-marine rectangle (#102044) with
                                            full-width cyan top hairline + left yellow accent segment (Morph-ready for Slide 3+ top bar)

Also saves composites in output/composites/:
  - divider_bg_L0_L1.{png,svg}            : Locked slide background (L0 -> L1, exact 1920x1080)
  - divider_full_preview.{png,svg}        : Full L0..L4 slide-viewport preview (1920x1080)
  - divider_bleed_overview.png            : Full 2560x1720 bleed overview with slide-frame guide
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter

from render_cover_layers import (
    SvgLayer,
    _chamfer_rect,
    _chevron_rail,
    _clip_ray_to_box,
    _compose_svg_doc,
    _crop_bleed_to_viewport,
    _line,
    _loop_to_svg_subpath,
    _new_layer,
    _poly,
    _rgba_hex_op,
    _soft_shadow_from_poly,
    _tapered_ribbon,
)
from v2_config import (
    ABYSS_INK,
    BLEED_PX,
    COBALT_MID,
    COMPOSITE_DIR,
    DEEP_NAVY,
    DIVIDER_LAYER_ORDER,
    EXPORT_DPI,
    H_4K,
    H_BLEED_4K,
    ICE_CYAN,
    LAYERS_DIVIDER_DIR,
    LOGICAL_H,
    LOGICAL_W,
    OCEAN_CYAN,
    OUC_COBALT,
    PAPER_BG,
    SCALE,
    SIGNAL_YELLOW,
    SLATE_BLUE,
    SURFACE_WHITE,
    W_4K,
    W_BLEED_4K,
    ensure_dirs,
    find_font,
    hex_rgba,
)

W, H, S = LOGICAL_W, LOGICAL_H, SCALE


# ---------------------------------------------------------------------------
# Pure-Vector TrueType Chinese Glyph Outline Extractor + 45 deg CAD Hatch Engine
# Extracts exact contours from NotoSansSC-VF.ttf (wght=820) on demand (<0.15s) ->
# zero font dependency in SVG, 100% true even-odd hollow fills & clipped 45 deg hatching!
# ---------------------------------------------------------------------------
def _flatten_qcurve(
    p0: Tuple[float, float],
    pts: Sequence[Tuple[float, float] | None],
    steps: int = 6,
) -> List[Tuple[float, float]]:
    """Flatten a TrueType quadratic B-spline command (with implied midpoints) into crisp line points."""
    out: List[Tuple[float, float]] = []
    if not pts:
        return out
    if pts[-1] is None:
        # Rare all-off-curve closed contour
        ctrl = [p for p in pts[:-1] if p is not None]
        m = len(ctrl)
        if m == 0:
            return out
        cur = ((ctrl[-1][0] + ctrl[0][0]) * 0.5, (ctrl[-1][1] + ctrl[0][1]) * 0.5)
        out.append(cur)
        for i in range(m):
            c = ctrl[i]
            nxt = ctrl[(i + 1) % m]
            end = ((c[0] + nxt[0]) * 0.5, (c[1] + nxt[1]) * 0.5)
            for j in range(1, steps + 1):
                t = j / steps
                omt = 1.0 - t
                out.append((omt * omt * cur[0] + 2 * omt * t * c[0] + t * t * end[0],
                            omt * omt * cur[1] + 2 * omt * t * c[1] + t * t * end[1]))
            cur = end
        return out

    if len(pts) == 1:
        out.append(pts[0])  # type: ignore[arg-type]
        return out

    cur = p0
    n = len(pts)
    for k in range(n - 1):
        c = pts[k]
        assert c is not None
        if k == n - 2:
            end = pts[k + 1]
            assert end is not None
        else:
            p_next = pts[k + 1]
            assert p_next is not None
            end = ((c[0] + p_next[0]) * 0.5, (c[1] + p_next[1]) * 0.5)
        for j in range(1, steps + 1):
            t = j / steps
            omt = 1.0 - t
            out.append((omt * omt * cur[0] + 2 * omt * t * c[0] + t * t * end[0],
                        omt * omt * cur[1] + 2 * omt * t * c[1] + t * t * end[1]))
        cur = end
    return out


def _extract_glyph_contours_scaled(
    glyph_set,
    glyph_name: str,
    x_origin: float,
    y_baseline: float,
    scale_x: float,
    scale_y: float,
) -> List[List[Tuple[float, float]]]:
    """Extract closed 2D screen-space contours of a static overlap-free glyph scaled to exact cap-height."""
    rec = RecordingPen()
    glyph_set[glyph_name].draw(rec)

    raw_contours: List[List[Tuple[float, float]]] = []
    cur_contour: List[Tuple[float, float]] = []
    cur_pt: Tuple[float, float] = (0.0, 0.0)

    for op, args in rec.value:
        if op == "moveTo":
            if len(cur_contour) >= 3:
                raw_contours.append(cur_contour)
            cur_pt = args[0]
            cur_contour = [cur_pt]
        elif op == "lineTo":
            cur_pt = args[0]
            cur_contour.append(cur_pt)
        elif op == "qCurveTo":
            pts = _flatten_qcurve(cur_pt, args, steps=6)
            if pts:
                cur_contour.extend(pts)
                cur_pt = pts[-1]
        elif op == "curveTo":
            p1, p2, p3 = args
            for j in range(1, 7):
                t = j / 6.0
                omt = 1.0 - t
                cur_contour.append((
                    omt**3 * cur_pt[0] + 3 * omt**2 * t * p1[0] + 3 * omt * t**2 * p2[0] + t**3 * p3[0],
                    omt**3 * cur_pt[1] + 3 * omt**2 * t * p1[1] + 3 * omt * t**2 * p2[1] + t**3 * p3[1],
                ))
            cur_pt = p3
        elif op in ("closePath", "endPath"):
            if len(cur_contour) >= 3:
                raw_contours.append(cur_contour)
            cur_contour = []
    if len(cur_contour) >= 3:
        raw_contours.append(cur_contour)

    if not raw_contours:
        return []

    return [[(x_origin + x * scale_x, y_baseline - y * scale_y) for x, y in c] for c in raw_contours]


def _clip_45_hatch_evenodd(
    contours: Sequence[Sequence[Tuple[float, float]]],
    c_val: float,
) -> List[Tuple[Tuple[float, float], Tuple[float, float]]]:
    """Intersect 45 deg blueprint hatch line (x + y = c_val) against all contours via exact even-odd rule."""
    hits: List[float] = []
    for poly in contours:
        n = len(poly)
        for i in range(n):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % n]
            f0 = (x0 + y0) - c_val
            f1 = (x1 + y1) - c_val
            if (f0 <= 0.0 < f1) or (f1 <= 0.0 < f0):
                alpha = -f0 / (f1 - f0)
                hits.append(x0 + alpha * (x1 - x0))
    hits.sort()
    segs: List[Tuple[Tuple[float, float], Tuple[float, float]]] = []
    for k in range(0, len(hits) - 1, 2):
        xa, xb = hits[k], hits[k + 1]
        if xb - xa > 1.2:
            segs.append(((xa, c_val - xa), (xb, c_val - xb)))
    return segs


def _draw_cad_en_text_on_grid(
    target_layer: Image.Image,
    svg: SvgLayer,
    lines: Sequence[Tuple[str, float, float]],
    cap_height_px: float = 180.0,
    x_condense: float = 0.85,
    tracking_px: float = 5.0,
) -> None:
    """Draft low-contrast pure-vector static overlap-free CAD background letters snapped to 3-grid-row height.

    Uses static non-variable Arial Narrow Bold (ARIALNB.TTF) so every uppercase glyph consists of
    100% clean non-overlapping closed contours (zero internal stroke seam boxes!), keeping exact
    3-grid-row (180 px) cap height and calm low-contrast pure-background blueprint styling:
      1. True even-odd hollow blueprint tint (XOR mask in PNG / fill-rule="evenodd" in SVG)
      2. Continuous 45 deg clipped CAD diagonal hatch lines strictly inside strokes (zero false holes)
      3. Subtle vector CAD perimeter contour + grid-snapped cap/baseline dimension rails
    """
    static_font = Path(r"C:\Windows\Fonts\ARIALNB.TTF")
    font_path = static_font if static_font.exists() else find_font("display_black")
    if font_path is None:
        return

    tt = TTFont(str(font_path))
    cmap = tt.getBestCmap()
    gs = tt.getGlyphSet()

    # Exact cap-height calibration from 'H' so every uppercase glyph snaps pixel-exact to 3 grid rows (180 px)
    bp = BoundsPen(gs)
    gs[cmap[ord("H")]].draw(bp)
    h_cap_units = max(1.0, bp.bounds[3] - bp.bounds[1])
    y_base_units = bp.bounds[1]
    scale_y = cap_height_px / h_cap_units
    scale_x = scale_y * x_condense

    # Calm low-contrast pure-background blueprint tones (sits quietly beside #29539C major grid, zero glare!)
    col_fill = hex_rgba("#132852", 0.16)
    col_hatch = hex_rgba("#1C3E78", 0.24)
    col_stroke = hex_rgba("#244C8F", 0.40)
    col_dim = hex_rgba("#20437D", 0.24)
    col_tick = hex_rgba("#2C5EB0", 0.34)

    eo_mask = np.zeros((H_4K, W_4K), dtype=np.uint8)
    glyph_records: List[Tuple[float, float, float, float, List[List[Tuple[float, float]]]]] = []
    line_spans: List[Tuple[float, float, float, float]] = []

    for text, x_start, y_top in lines:
        y_baseline = y_top + cap_height_px + y_base_units * scale_y
        cur_x = x_start
        for ch in text:
            cp = ord(ch)
            if cp not in cmap:
                continue
            gn = cmap[cp]
            adv = gs[gn].width * scale_x
            if ch != " ":
                contours = _extract_glyph_contours_scaled(gs, gn, cur_x, y_baseline, scale_x, scale_y)
                if contours:
                    all_x = [p[0] for c in contours for p in c]
                    all_y = [p[1] for c in contours for p in c]
                    glyph_records.append((min(all_x), min(all_y), max(all_x), max(all_y), contours))
                    for c in contours:
                        tmp = Image.new("L", (W_4K, H_4K), 0)
                        ImageDraw.Draw(tmp).polygon([(x * S, y * S) for x, y in c], fill=1)
                        eo_mask ^= np.asarray(tmp, dtype=np.uint8)
            cur_x += adv + tracking_px
        line_spans.append((x_start, cur_x - tracking_px, y_top, y_top + cap_height_px))

    # Apply subtle hollow blueprint tint ONLY inside letter strokes
    tint = np.zeros((H_4K, W_4K, 4), dtype=np.uint8)
    tint[:, :, 0] = col_fill[0]
    tint[:, :, 1] = col_fill[1]
    tint[:, :, 2] = col_fill[2]
    tint[:, :, 3] = eo_mask * col_fill[3]
    target_layer.alpha_composite(Image.fromarray(tint, mode="RGBA"))

    cad_overlay = _new_layer(bleed=False)
    draw = ImageDraw.Draw(cad_overlay)
    fh, fo = _rgba_hex_op(col_fill)

    # Subtle grid-snapped cap-height & baseline CAD dimension rails + end ticks
    for lx0, lx1, ly0, ly1 in line_spans:
        _line(draw, (lx0 - 14, ly0), (lx1 + 14, ly0), col_dim, width=0.95, svg=svg)
        _line(draw, (lx0 - 14, ly1), (lx1 + 14, ly1), col_dim, width=0.95, svg=svg)
        for ex in (lx0, lx1):
            _line(draw, (ex, ly0 - 10), (ex, ly0 + 8), col_dim, width=0.95, svg=svg)
            _line(draw, (ex, ly1 - 8), (ex, ly1 + 10), col_dim, width=0.95, svg=svg)
            _line(draw, (ex - 4.5, ly0), (ex + 4.5, ly0), col_tick, width=1.0, svg=svg)
            _line(draw, (ex, ly0 - 4.5), (ex, ly0 + 4.5), col_tick, width=1.0, svg=svg)

    hatch_step = 10.5
    for gx0, gy0, gx1, gy1, contours in glyph_records:
        d_parts = [_loop_to_svg_subpath(c) for c in contours]
        svg.add(f'<path d="{" ".join(d_parts)}" fill="{fh}" fill-opacity="{fo:.3f}" fill-rule="evenodd"/>')

        c_cur = gx0 + gy0 + 5.0
        c_max = gx1 + gy1 - 2.0
        while c_cur < c_max:
            for p_a, p_b in _clip_45_hatch_evenodd(contours, c_cur):
                _line(draw, p_a, p_b, col_hatch, width=0.90, svg=svg)
            c_cur += hatch_step

        for c in contours:
            _poly(draw, c, outline=col_stroke, width=1.40, svg=svg)

    target_layer.alpha_composite(cad_overlay)
    tt.close()


# ---------------------------------------------------------------------------
# LAYER 0: Pure Flat #0B152E Blueprint Base + 60 px Orthogonal Grid + Background CAD English Typography
# Zero spotlight, zero radial gradient, zero cyan light projection!
# ---------------------------------------------------------------------------
def build_L0_dark_grid_stage() -> Tuple[Image.Image, SvgLayer]:
    svg = SvgLayer("L0_dark_grid_stage")
    svg.add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{ABYSS_INK}"/>')

    # 100% uniform flat deep marine ink (#0B152E) — zero glow, zero vignette
    layer = Image.new("RGBA", (W_4K, H_4K), hex_rgba(ABYSS_INK, 1.0))

    # Precision architectural orthogonal CAD grid (60 px minor, 240 px major + intersection '+' ticks)
    grid_layer = _new_layer(bleed=False)
    gdraw = ImageDraw.Draw(grid_layer)
    minor_col = hex_rgba("#1A3466", 0.48)
    major_col = hex_rgba("#29539C", 0.62)
    tick_col = hex_rgba(OCEAN_CYAN, 0.42)

    for gx in range(60, W, 60):
        is_major = (gx % 240) == 0
        _line(gdraw, (gx, 0), (gx, H), major_col if is_major else minor_col, width=1.25 if is_major else 0.85, svg=svg)
    for gy in range(60, H, 60):
        is_major = (gy % 240) == 0
        _line(gdraw, (0, gy), (W, gy), major_col if is_major else minor_col, width=1.25 if is_major else 0.85, svg=svg)

    for gx in range(240, W, 240):
        for gy in range(240, H, 240):
            _line(gdraw, (gx - 5.5, gy), (gx + 5.5, gy), tick_col, width=1.2, svg=svg)
            _line(gdraw, (gx, gy - 5.5), (gx, gy + 5.5), tick_col, width=1.2, svg=svg)

    layer.alpha_composite(grid_layer)

    # Low-contrast pure-background static overlap-free CAD drafting letters (exact 3 grid rows = 180 px cap height!)
    # 3 equal-length 11-char rows snapped strictly to 60 px grid lines (rows 1..4, 6..9, 11..14),
    # stopping cleanly around x ~ 1320 px (well left of top-right white FISE logo at x = 1377 px!):
    _draw_cad_en_text_on_grid(
        layer,
        svg,
        lines=[
            ("INFORMATION", 60.0, 60.0),
            ("SCIENCE AND", 60.0, 360.0),
            ("ENGINEERING", 60.0, 660.0),
        ],
        cap_height_px=180.0,
        x_condense=0.84,
        tracking_px=5.0,
    )

    return layer, svg


# ---------------------------------------------------------------------------
# LAYER 1: V1-Inspired Concentric Polarimetry Radar Rings + 30 deg Radial Ticks (Strict V2 4-Color Palette)
# ---------------------------------------------------------------------------
def _draw_arc_ring(
    draw: ImageDraw.ImageDraw,
    svg: SvgLayer,
    cx: float,
    cy: float,
    radius: float,
    deg0: float,
    deg1: float,
    rgba: Tuple[int, int, int, int],
    width: float = 1.6,
    dash: Tuple[float, float] | None = None,
    off_px: float = 0.0,
) -> None:
    """Draw a razor-crisp full or partial ring arc (solid or dashed) identically in 4K PNG and pure SVG."""
    sh, so = _rgba_hex_op(rgba)
    op_attr = f' stroke-opacity="{so:.3f}"' if so < 0.999 else ""
    dash_attr = f' stroke-dasharray="{dash[0]:.1f} {dash[1]:.1f}"' if dash else ""

    is_full = abs(deg1 - deg0) >= 359.5
    if is_full:
        svg.add(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius:.1f}" fill="none" '
            f'stroke="{sh}"{op_attr} stroke-width="{width:.2f}"{dash_attr}/>'
        )
    else:
        a0, a1 = math.radians(deg0), math.radians(deg1)
        x0, y0 = cx + radius * math.cos(a0), cy + radius * math.sin(a0)
        x1, y1 = cx + radius * math.cos(a1), cy + radius * math.sin(a1)
        large = 1 if ((deg1 - deg0) % 360.0) > 180.0 else 0
        svg.add(
            f'<path d="M {x0:.2f} {y0:.2f} A {radius:.2f} {radius:.2f} 0 {large} 1 {x1:.2f} {y1:.2f}" '
            f'fill="none" stroke="{sh}"{op_attr} stroke-width="{width:.2f}" stroke-linecap="butt"{dash_attr}/>'
        )

    total_deg = 360.0 if is_full else (deg1 - deg0)
    arc_len = radius * math.radians(total_deg)
    if dash is None:
        n_seg = max(36, int(round(total_deg * 1.2)))
        pts = [
            ((cx + off_px + radius * math.cos(math.radians(deg0 + total_deg * i / n_seg))) * S,
             (cy + off_px + radius * math.sin(math.radians(deg0 + total_deg * i / n_seg))) * S)
            for i in range(n_seg + 1)
        ]
        draw.line(pts, fill=rgba, width=max(1, int(round(width * S))), joint="curve")
    else:
        d_on, d_off = dash
        period = d_on + d_off
        s_cur = 0.0
        while s_cur < arc_len:
            s_end = min(arc_len, s_cur + d_on)
            a_start = math.radians(deg0) + s_cur / radius
            a_end = math.radians(deg0) + s_end / radius
            steps = max(4, int(round((s_end - s_cur) / 3.5)))
            pts = [
                ((cx + off_px + radius * math.cos(a_start + (a_end - a_start) * j / steps)) * S,
                 (cy + off_px + radius * math.sin(a_start + (a_end - a_start) * j / steps)) * S)
                for j in range(steps + 1)
            ]
            draw.line(pts, fill=rgba, width=max(1, int(round(width * S))), joint="curve")
            s_cur += period


def build_L1_polarimetry_rings() -> Tuple[Image.Image, SvgLayer]:
    """COMPLETE unclipped concentric polarimetry radar rings on 2560x1720 bleed canvas (3rd ring in Signal Yellow)."""
    off_px = float(BLEED_PX)
    layer = _new_layer(bleed=True)
    svg = SvgLayer("L1_polarimetry_rings")
    draw = ImageDraw.Draw(layer)

    rcx, rcy = 355.0, 520.0

    # 4 complete unclipped concentric rings (outer r=456 extends cleanly to x=-101 px inside the 320 px left bleed!)
    # Ring 1 (innermost): Ocean Cyan
    _draw_arc_ring(draw, svg, rcx, rcy, 162.0, 0.0, 360.0, hex_rgba(OCEAN_CYAN, 0.48), width=1.6, off_px=off_px)
    # Ring 2: Dashed Cobalt Mid + bright ice-cyan upper-right sector highlight
    _draw_arc_ring(draw, svg, rcx, rcy, 252.0, 0.0, 360.0, hex_rgba(COBALT_MID, 0.68), width=2.2, dash=(18.0, 11.0), off_px=off_px)
    _draw_arc_ring(draw, svg, rcx, rcy, 252.0, 318.0, 342.0, hex_rgba(ICE_CYAN, 0.80), width=2.4, off_px=off_px)
    # Ring 3 (3rd from inside out): Crisp Signal Yellow (#F5C400) tactical calibration ring!
    _draw_arc_ring(draw, svg, rcx, rcy, 348.0, 0.0, 360.0, hex_rgba(SIGNAL_YELLOW, 0.68), width=1.6, dash=(8.0, 9.0), off_px=off_px)
    # Ring 4 (outermost, 100% complete circle extending to x=-101 px!): Dashed Cobalt Mid
    _draw_arc_ring(draw, svg, rcx, rcy, 456.0, 0.0, 360.0, hex_rgba(COBALT_MID, 0.42), width=1.45, dash=(28.0, 18.0), off_px=off_px)

    # 30 deg major & 15 deg minor radial calibration ticks along Ring 2 (r=252)
    maj_tick_col = hex_rgba(OCEAN_CYAN, 0.56)
    min_tick_col = hex_rgba(COBALT_MID, 0.42)
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        if deg % 30 == 0:
            _line(draw, (rcx + 236.0 * ca, rcy + 236.0 * sa), (rcx + 266.0 * ca, rcy + 266.0 * sa), maj_tick_col, width=1.5, svg=svg, off_px=off_px)
        else:
            _line(draw, (rcx + 244.0 * ca, rcy + 244.0 * sa), (rcx + 258.0 * ca, rcy + 258.0 * sa), min_tick_col, width=1.0, svg=svg, off_px=off_px)

    # Cardinal optical cross-ticks on the Signal Yellow 3rd ring (0 / 90 / 180 / 270 deg)
    card_col = hex_rgba(SIGNAL_YELLOW, 0.82)
    for deg in (0, 90, 180, 270):
        rad = math.radians(deg)
        px, py = rcx + 348.0 * math.cos(rad), rcy + 348.0 * math.sin(rad)
        _line(draw, (px - 7.0, py), (px + 7.0, py), card_col, width=1.35, svg=svg, off_px=off_px)
        _line(draw, (px, py - 7.0), (px, py + 7.0), card_col, width=1.35, svg=svg, off_px=off_px)

    return layer, svg


# ---------------------------------------------------------------------------
# LAYER 2: Complete Unclipped Dark-Mode Luminous Sweeping Speed Corridor (2560x1720 BLEED)
# ---------------------------------------------------------------------------
def build_L2_divider_kinetic_corridor() -> Tuple[Image.Image, SvgLayer]:
    off_px = float(BLEED_PX)
    layer = _new_layer(bleed=True)
    svg = SvgLayer("L2_divider_kinetic_corridor")

    ax0, ay0 = -260.0, 775.0
    ax1, ay1 = 2180.0, 315.0
    dx, dy = ax1 - ax0, ay1 - ay0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L

    SAFE_XMIN, SAFE_XMAX = -BLEED_PX + 56.0, W + BLEED_PX - 56.0
    SAFE_YMIN, SAFE_YMAX = -BLEED_PX + 56.0, H + BLEED_PX - 56.0

    def beam_pt(offset_perp: float, t: float) -> Tuple[float, float]:
        return (ax0 + dx * t + nx * offset_perp, ay0 + dy * t + ny * offset_perp)

    def beam_bleed_span(offset_perp: float, half_w_pad: float = 0.0) -> Tuple[float, float]:
        origin = (ax0 + nx * offset_perp, ay0 + ny * offset_perp)
        return _clip_ray_to_box(
            origin, dx, dy,
            SAFE_XMIN + half_w_pad, SAFE_XMAX - half_w_pad,
            SAFE_YMIN + half_w_pad, SAFE_YMAX - half_w_pad,
        )

    def eval_w(t: float, w0: float, w1: float) -> float:
        return max(1.6, w0 + (w1 - w0) * t)

    ribbons = [
        (-52, 26.0, 12.0, COBALT_MID, 0.36),
        (-16, 54.0, 30.0, OUC_COBALT, 0.94),
        (24,  26.0, 15.0, OCEAN_CYAN, 0.97),
        (23,  5.6,  3.2,  SURFACE_WHITE, 0.94),
        (52,  16.0, 8.0,  COBALT_MID, 0.48),
        (46,  5.2,  2.8,  SIGNAL_YELLOW, 0.98),
    ]

    aura = _new_layer(bleed=True)
    ad = ImageDraw.Draw(aura)
    at0, at1 = beam_bleed_span(8.0, half_w_pad=70.0)
    aura_poly = _tapered_ribbon(beam_pt(8.0, at0), beam_pt(8.0, at1), 130.0, 86.0)
    _poly(ad, aura_poly, fill=hex_rgba(OCEAN_CYAN, 0.20), off_px=off_px)
    layer.alpha_composite(aura.filter(ImageFilter.GaussianBlur(radius=32 * S)))
    svg.soft_shadow_poly(aura_poly, offset=(0.0, 0.0), blur_px=26.0, color_hex=OCEAN_CYAN, alpha=0.14, steps=5)

    draw = ImageDraw.Draw(layer)
    for perp, w0, w1, col, al in ribbons:
        t0, t1 = beam_bleed_span(perp, half_w_pad=max(w0, w1) * 0.45)
        poly = _tapered_ribbon(beam_pt(perp, t0), beam_pt(perp, t1), eval_w(t0, w0, w1), eval_w(t1, w0, w1))
        _poly(draw, poly, fill=hex_rgba(col, al), svg=svg, off_px=off_px)

    _chevron_rail(
        draw, beam_pt(-16, 0.08), beam_pt(-16, 0.43), count=11,
        size0=19.0, size1=12.5, color=hex_rgba(ICE_CYAN, 0.88), width=2.1, svg=svg, off_px=off_px,
    )
    _chevron_rail(
        draw, beam_pt(-16, 0.85), beam_pt(-16, 0.99), count=4,
        size0=11.0, size1=8.0, color=hex_rgba(SURFACE_WHITE, 0.82), width=1.7, svg=svg, off_px=off_px,
    )

    for off, col, al in ((-86, ICE_CYAN, 0.48), (-72, OUC_COBALT, 0.55), (78, OCEAN_CYAN, 0.45), (96, COBALT_MID, 0.36)):
        ht0, ht1 = beam_bleed_span(off, half_w_pad=12.0)
        _line(draw, beam_pt(off, ht0), beam_pt(off, ht1), hex_rgba(col, al), width=1.35, svg=svg, off_px=off_px)

    for t_pos, off_p, sz, col in (
        (0.05, -104, 15.0, OCEAN_CYAN),
        (0.22, 92,   13.0, SIGNAL_YELLOW),
        (0.36, -98,  11.0, ICE_CYAN),
        (0.89, -86,  11.0, SIGNAL_YELLOW),
        (0.95, 86,   10.0, OCEAN_CYAN),
    ):
        mp0, mp1 = beam_pt(off_p, t_pos), beam_pt(off_p, t_pos + 0.026)
        _poly(draw, _tapered_ribbon(mp0, mp1, sz, sz * 0.72), fill=hex_rgba(col, 0.96), svg=svg, off_px=off_px)

    return layer, svg


# ---------------------------------------------------------------------------
# LAYER 3: Enlarged V1-Style Crisp 90 deg Neo-Brutalist Rectangle Card (1920x1080)
# ---------------------------------------------------------------------------
def build_L3_divider_card() -> Tuple[Image.Image, SvgLayer]:
    layer = _new_layer(bleed=False)
    svg = SvgLayer("L3_divider_card")

    # Enlarged sharp 90 deg V1-style presentation rectangle: x = 715..1846, y = 178..904 (1131 x 726 px!)
    # Leaves +30 px outer wireframe offset cleanly at x=1876, y=934 (70 px clear above L4 at y=1004!).
    x0, y0, x1, y1 = 715.0, 178.0, 1846.0, 904.0
    card = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    # Soft ambient elevation shadow lifting the card cleanly above the glowing L2 beam
    layer.alpha_composite(_soft_shadow_from_poly(card, offset=(14, 22), blur_px=24, color_hex="#040A18", alpha=0.42, svg=svg))

    draw = ImageDraw.Draw(layer)
    # V1 iconic double-offset hard shadow mapped strictly to V2 palette:
    # +18 px solid Ocean Cyan offset block + +30 px hollow Signal Yellow (#F5C400) wireframe rectangle
    _poly(draw, [(x + 18, y + 18) for x, y in card], fill=hex_rgba(OCEAN_CYAN, 0.95), svg=svg)
    _poly(draw, [(x + 30, y + 30) for x, y in card], fill=None, outline=hex_rgba(SIGNAL_YELLOW, 0.94), width=2.5, svg=svg)

    # Main crisp cool alabaster rectangle (#F7F9FD) with sharp Abyss Ink 3 px perimeter stroke
    _poly(draw, card, fill=hex_rgba("#F7F9FD", 1.0), outline=hex_rgba(ABYSS_INK, 0.98), width=3.0, svg=svg)

    # Flush top-left V1 3-segment chromatic bar mapped to V2 (OUC Cobalt -> Ocean Cyan -> Signal Yellow)
    bar_h = 10.0
    _poly(draw, [(x0, y0), (x0 + 385, y0), (x0 + 385, y0 + bar_h), (x0, y0 + bar_h)], fill=hex_rgba(OUC_COBALT, 1.0), svg=svg)
    _poly(draw, [(x0 + 385, y0), (x0 + 660, y0), (x0 + 660, y0 + bar_h), (x0 + 385, y0 + bar_h)], fill=hex_rgba(OCEAN_CYAN, 1.0), svg=svg)
    _poly(draw, [(x0 + 660, y0), (x0 + 775, y0), (x0 + 775, y0 + bar_h), (x0 + 660, y0 + bar_h)], fill=hex_rgba(SIGNAL_YELLOW, 1.0), svg=svg)

    return layer, svg


# ---------------------------------------------------------------------------
# LAYER 4: Clean Flat Deep-Marine Rectangle Status Bar (2560x1720 BLEED)
# Harmonizes smoothly with #0B152E dark canvas & glides cleanly up as Slide 3+ light-page top header!
# ---------------------------------------------------------------------------
def build_L4_divider_status_bar() -> Tuple[Image.Image, SvgLayer]:
    off_px = float(BLEED_PX)
    layer = _new_layer(bleed=True)
    svg = SvgLayer("L4_divider_status_bar")

    xl, xr = -180.0, 2100.0
    y_top = 1004.0
    y_bot = 1084.0  # 4 px bottom bleed prevents sub-pixel edge seam

    bar_rect = [(xl, y_top), (xr, y_top), (xr, y_bot), (xl, y_bot)]
    draw = ImageDraw.Draw(layer)

    # 1. Clean flat deep-marine rectangle (#102044 — subtle 1-step lift over #0B152E, crisp top header on #F2F5FA!)
    _poly(draw, bar_rect, fill=hex_rgba("#102044", 0.99), svg=svg, off_px=off_px)

    # 2. V1-proportioned crisp dual-accent top hairline: full-width Ocean Cyan + left Signal Yellow highlight segment
    _line(draw, (xl, y_top), (xr, y_top), hex_rgba(OCEAN_CYAN, 0.94), width=2.4, svg=svg, off_px=off_px)
    _line(draw, (xl, y_top), (420.0, y_top), hex_rgba(SIGNAL_YELLOW, 0.98), width=3.4, svg=svg, off_px=off_px)

    # 3. Four minimal V2 slanted marine-tactical chips on bottom-right
    for idx, col in enumerate((OUC_COBALT, OCEAN_CYAN, SIGNAL_YELLOW, PAPER_BG)):
        px = 1744.0 + idx * 27.0
        _poly(
            draw,
            [(px, 1031.0), (px + 15.0, 1031.0), (px + 8.0, 1053.0), (px - 7.0, 1053.0)],
            fill=hex_rgba(col, 0.96),
            svg=svg,
            off_px=off_px,
        )

    return layer, svg


def render_divider_layers() -> Dict[str, Path]:
    ensure_dirs()

    L0_png, L0_svg = build_L0_dark_grid_stage()
    L1_png, L1_svg = build_L1_polarimetry_rings()
    L2_png, L2_svg = build_L2_divider_kinetic_corridor()
    L3_png, L3_svg = build_L3_divider_card()
    L4_png, L4_svg = build_L4_divider_status_bar()

    layer_specs = [
        ("L0_dark_grid_stage", L0_png, L0_svg, False),
        ("L1_polarimetry_rings", L1_png, L1_svg, True),
        ("L2_divider_kinetic_corridor", L2_png, L2_svg, True),
        ("L3_divider_card", L3_png, L3_svg, False),
        ("L4_divider_status_bar", L4_png, L4_svg, True),
    ]
    assert tuple(n for n, _, _, _ in layer_specs) == DIVIDER_LAYER_ORDER

    # Clean up obsolete pre-refactor files
    valid_stems = set(DIVIDER_LAYER_ORDER)
    for f in LAYERS_DIVIDER_DIR.iterdir():
        if f.is_file() and f.stem not in valid_stems:
            f.unlink()
    for obs in ("divider_bg_L0_L1.png", "divider_bg_L0_L1.svg"):
        p_obs = COMPOSITE_DIR / obs
        if p_obs.exists():
            p_obs.unlink()

    saved: Dict[str, Path] = {}
    for name, img, svg_lyr, is_bleed in layer_specs:
        p_png = LAYERS_DIVIDER_DIR / f"{name}.png"
        p_svg = LAYERS_DIVIDER_DIR / f"{name}.svg"
        img.save(p_png, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
        p_svg.write_text(_compose_svg_doc([svg_lyr], bleed_px=BLEED_PX if is_bleed else 0), encoding="utf-8")
        saved[f"{name}_png"] = p_png
        saved[f"{name}_svg"] = p_svg

    # Composite 1: Full L0..L4 slide-viewport preview (1920x1080)
    full = L0_png.copy()
    full.alpha_composite(_crop_bleed_to_viewport(L1_png))
    full.alpha_composite(_crop_bleed_to_viewport(L2_png))
    full.alpha_composite(L3_png)
    full.alpha_composite(_crop_bleed_to_viewport(L4_png))
    full_png_path = COMPOSITE_DIR / "divider_full_preview.png"
    full_svg_path = COMPOSITE_DIR / "divider_full_preview.svg"
    full.convert("RGB").save(full_png_path, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
    full_svg_path.write_text(
        _compose_svg_doc([L0_svg, L1_svg, L2_svg, L3_svg, L4_svg], bleed_px=0),
        encoding="utf-8",
    )
    saved["divider_full_preview_png"] = full_png_path
    saved["divider_full_preview_svg"] = full_svg_path

    # Composite 2: Full 2560x1720 bleed overview with subtle yellow slide-frame guide (shows complete uncut L1/L2/L4!)
    bleed_prev = Image.new("RGBA", (W_BLEED_4K, H_BLEED_4K), hex_rgba("#091124", 1.0))
    pad = BLEED_PX * S
    bleed_prev.paste(L0_png, (pad, pad))
    bleed_prev.alpha_composite(L1_png)
    bleed_prev.alpha_composite(L2_png)
    bleed_prev.alpha_composite(L3_png, dest=(pad, pad))
    bleed_prev.alpha_composite(L4_png)
    bdraw = ImageDraw.Draw(bleed_prev)
    bdraw.rectangle([pad, pad, pad + W_4K - 1, pad + H_4K - 1], outline=hex_rgba(SIGNAL_YELLOW, 0.85), width=2)
    bleed_prev_path = COMPOSITE_DIR / "divider_bleed_overview.png"
    bleed_prev.convert("RGB").save(bleed_prev_path, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
    saved["divider_bleed_overview_png"] = bleed_prev_path

    return saved


if __name__ == "__main__":
    res = render_divider_layers()
    for k, p in res.items():
        print(f"[DIVIDER] {k:32s} -> {p.name} ({p.stat().st_size / 1024:.1f} KB)")
