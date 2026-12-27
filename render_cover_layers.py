"""True 6-layer 4K + Pure-Vector SVG 3D-projected Architectural ACG Cover renderer with Off-Canvas Bleed.

Generates 6 individually saved high-precision transparent RGBA PNG (2x supersampled @ 300 DPI)
AND pure-vector SVG layers in output/layers/cover/ in strict bottom-to-top Z-order:
  - L0_perspective_stage.{png,svg} : 1920x1080 logical (3840x2160 PNG) — atmospheric paper + 3D grids + hollow CAD OUC & 1924
  - L1_rings_back.{png,svg}        : 1920x1080 logical (3840x2160 PNG) — back half of 3D rings (z <= 0.02) + cast shadows
  - L2_kinetic_corridor.{png,svg}  : 2560x1720 bleed  (5120x3440 PNG) — COMPLETE unclipped ~39 deg speed ribbons, chevrons,
                                     velocity hairlines & rectangular speed bars extending cleanly past slide edges!
  - L3_center_plinth.{png,svg}     : 1920x1080 logical (3840x2160 PNG) — centered floating chamfered white plinth + dark dock
  - L4_rings_front.{png,svg}       : 2560x1720 bleed  (5120x3440 PNG) — COMPLETE unclipped front half of 3D rings (z > 0.02)
                                     with full intact bottom curves & shadows extending cleanly below the slide edge!
  - L5_fg_visors_hud.{png,svg}     : 2560x1720 bleed  (5120x3440 PNG) — COMPLETE unclipped bottom-left & top-right corner visor
                                     blocks, parallel cyan/cobalt rectangular bars, yellow hazard ticks & viewfinder brackets!

Also saves both 4K PNG and pure-vector SVG composites in output/composites/:
  - cover_bg_L0_L1.{png,svg}       : Locked 4K/SVG slide background (L0 -> L1_rings_back, exact 1920x1080 viewport)
  - cover_full_preview.{png,svg}   : Full L0..L5 slide-viewport composite preview (1920x1080)
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from v2_config import (
    ABYSS_INK,
    BLEED_H,
    BLEED_PX,
    BLEED_W,
    COMPOSITE_DIR,
    COVER_DOCK_BBOX,
    COVER_LAYER_ORDER,
    COVER_PLINTH_BBOX,
    DEEP_NAVY,
    EXPORT_DPI,
    H_4K,
    H_BLEED_4K,
    ICE_CYAN,
    LAYERS_COVER_DIR,
    LAYERS_PHOTO_DIR,
    LOGICAL_H,
    LOGICAL_W,
    OCEAN_CYAN,
    OUC_COBALT,
    PAPER_EDGE,
    PHOTO_FRAME_BBOX,
    SCALE,
    SIGNAL_YELLOW,
    SLATE_BLUE,
    SURFACE_WHITE,
    W_4K,
    W_BLEED_4K,
    YELLOW_BRIGHT,
    ensure_dirs,
    hex_rgb,
    hex_rgba,
)

W, H, S = LOGICAL_W, LOGICAL_H, SCALE


# ---------------------------------------------------------------------------
# Pure-Vector SVG Collector (Zero Filters, Zero Negative ViewBox -> 100% PowerPoint Safe)
# ---------------------------------------------------------------------------
def _fmt_pts(pts: Sequence[Tuple[float, float]]) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def _rgba_hex_op(rgba: Tuple[int, int, int, int]) -> Tuple[str, float]:
    return f"#{rgba[0]:02X}{rgba[1]:02X}{rgba[2]:02X}", rgba[3] / 255.0


class SvgLayer:
    """Collects pure-vector SVG primitives in slide-logical coordinates ((0,0)=slide TL, (1920,1080)=slide BR)."""

    def __init__(self, layer_id: str) -> None:
        self.layer_id = layer_id
        self.defs: List[str] = []
        self.elements: List[str] = []

    def add_def(self, frag: str) -> None:
        self.defs.append(frag)

    def add(self, frag: str) -> None:
        self.elements.append(frag)

    def poly(
        self,
        pts: Sequence[Tuple[float, float]],
        fill: Tuple[int, int, int, int] | None = None,
        outline: Tuple[int, int, int, int] | None = None,
        width: float = 1.5,
        seam_stroke: bool = False,
    ) -> None:
        attrs = [f'points="{_fmt_pts(pts)}"']
        if fill is not None:
            fh, fo = _rgba_hex_op(fill)
            attrs.append(f'fill="{fh}"')
            if fo < 0.999:
                attrs.append(f'fill-opacity="{fo:.3f}"')
        else:
            attrs.append('fill="none"')

        if outline is not None:
            sh, so = _rgba_hex_op(outline)
            attrs.append(f'stroke="{sh}"')
            if so < 0.999:
                attrs.append(f'stroke-opacity="{so:.3f}"')
            attrs.append(f'stroke-width="{width:.2f}" stroke-linejoin="round"')
        elif seam_stroke and fill is not None:
            fh, fo = _rgba_hex_op(fill)
            attrs.append(f'stroke="{fh}"')
            if fo < 0.999:
                attrs.append(f'stroke-opacity="{fo:.3f}"')
            attrs.append('stroke-width="0.65" stroke-linejoin="round"')
        self.elements.append(f"<polygon {' '.join(attrs)}/>")

    def line(
        self,
        p0: Tuple[float, float],
        p1: Tuple[float, float],
        rgba: Tuple[int, int, int, int],
        width: float = 1.5,
        linecap: str = "butt",
    ) -> None:
        sh, so = _rgba_hex_op(rgba)
        op_attr = f' stroke-opacity="{so:.3f}"' if so < 0.999 else ""
        cap_attr = f' stroke-linecap="{linecap}"' if linecap != "butt" else ""
        self.elements.append(
            f'<line x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p1[0]:.2f}" y2="{p1[1]:.2f}" '
            f'stroke="{sh}"{op_attr} stroke-width="{width:.2f}"{cap_attr}/>'
        )

    def polyline(
        self,
        pts: Sequence[Tuple[float, float]],
        rgba: Tuple[int, int, int, int],
        width: float = 1.5,
        linecap: str = "round",
    ) -> None:
        sh, so = _rgba_hex_op(rgba)
        op_attr = f' stroke-opacity="{so:.3f}"' if so < 0.999 else ""
        self.elements.append(
            f'<polyline points="{_fmt_pts(pts)}" fill="none" stroke="{sh}"{op_attr} '
            f'stroke-width="{width:.2f}" stroke-linecap="{linecap}" stroke-linejoin="round"/>'
        )

    def soft_shadow_poly(
        self,
        pts: Sequence[Tuple[float, float]],
        offset: Tuple[float, float],
        blur_px: float,
        color_hex: str = ABYSS_INK,
        alpha: float = 0.16,
        steps: int = 8,
    ) -> None:
        """Pure-vector solid-core Gaussian feathered shadow (zero <feGaussianBlur>, zero hollow-middle stroke artifacts)."""
        ox, oy = offset
        # Deduplicate near-coincident consecutive vertices so outward miter normals stay clean
        shifted: List[Tuple[float, float]] = []
        for x, y in pts:
            px, py = x + ox, y + oy
            if not shifted or math.hypot(px - shifted[-1][0], py - shifted[-1][1]) > 0.25:
                shifted.append((px, py))
        if len(shifted) >= 2 and math.hypot(shifted[0][0] - shifted[-1][0], shifted[0][1] - shifted[-1][1]) <= 0.25:
            shifted.pop()
        if len(shifted) < 3:
            return

        # Stack monotonically dilated pure-fill polygons (stroke="none") with Gaussian-weighted opacity:
        # darkest right inside the shadow core and smoothly feathering outward to 0 with zero double-edge ridges!
        n_steps = max(2, int(steps))
        ts = np.linspace(0.0, 1.0, n_steps)
        weights = np.exp(-2.0 * (ts ** 2))
        weights /= float(weights.sum())
        # Solve per-layer alpha so cumulative core opacity 1 - prod(1 - op_k) matches target `alpha`
        target_a = max(0.0, min(0.95, float(alpha)))
        log_rem = math.log(max(1e-6, 1.0 - target_a))
        ops = [1.0 - math.exp(log_rem * float(w)) for w in weights]

        max_expand = max(0.5, float(blur_px) * 1.05)
        for idx in range(n_steps - 1, -1, -1):
            expand = max_expand * float(ts[idx])
            poly_pts = shifted if expand < 0.2 else _poly_inset(shifted, -expand)
            self.elements.append(
                f'<polygon points="{_fmt_pts(poly_pts)}" fill="{color_hex}" fill-opacity="{ops[idx]:.4f}"/>'
            )

    def to_group(self) -> str:
        inner = "\n    ".join(self.elements)
        return f'  <g id="{self.layer_id}">\n    {inner}\n  </g>'


def _compose_svg_doc(layers: Sequence[SvgLayer], bleed_px: int = 0) -> str:
    """Emit zero-origin SVG document (`0 0 W H` or `0 0 BLEED_W BLEED_H`) with clean clip & shift."""
    doc_w = W + 2 * bleed_px
    doc_h = H + 2 * bleed_px
    defs_lines = [f'    <clipPath id="canvas_clip"><rect x="0" y="0" width="{doc_w}" height="{doc_h}"/></clipPath>']
    seen_defs = set()
    for lyr in layers:
        for d in lyr.defs:
            if d not in seen_defs:
                seen_defs.add(d)
                defs_lines.append(f"    {d}")
    defs_block = "\n".join(defs_lines)
    groups_block = "\n".join(lyr.to_group() for lyr in layers)
    if bleed_px > 0:
        body = (
            f'  <g clip-path="url(#canvas_clip)">\n'
            f'    <g transform="translate({bleed_px},{bleed_px})">\n'
            f"{groups_block}\n"
            f"    </g>\n"
            f"  </g>\n"
        )
    else:
        body = f'  <g clip-path="url(#canvas_clip)">\n{groups_block}\n  </g>\n'
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{doc_w}" height="{doc_h}" '
        f'viewBox="0 0 {doc_w} {doc_h}" overflow="hidden">\n'
        f"  <defs>\n{defs_block}\n  </defs>\n"
        f"{body}"
        "</svg>\n"
    )


def _compose_cropped_svg_doc(layers: Sequence[SvgLayer], bbox: Tuple[int, int, int, int]) -> str:
    """Emit zero-origin tight-cropped SVG (`0 0 w h`) translating slide-logical bbox `(x0, y0, x1, y1)` to origin."""
    x0, y0, x1, y1 = bbox
    doc_w = x1 - x0
    doc_h = y1 - y0
    defs_lines = [f'    <clipPath id="canvas_clip"><rect x="0" y="0" width="{doc_w}" height="{doc_h}"/></clipPath>']
    seen_defs = set()
    for lyr in layers:
        for d in lyr.defs:
            if d not in seen_defs:
                seen_defs.add(d)
                defs_lines.append(f"    {d}")
    defs_block = "\n".join(defs_lines)
    groups_block = "\n".join(lyr.to_group() for lyr in layers)
    body = (
        f'  <g clip-path="url(#canvas_clip)">\n'
        f'    <g transform="translate({-x0},{-y0})">\n'
        f"{groups_block}\n"
        f"    </g>\n"
        f"  </g>\n"
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{doc_w}" height="{doc_h}" '
        f'viewBox="0 0 {doc_w} {doc_h}" overflow="hidden">\n'
        f"  <defs>\n{defs_block}\n  </defs>\n"
        f"{body}"
        "</svg>\n"
    )


def _crop_viewport_to_bbox(img: Image.Image, bbox: Tuple[int, int, int, int]) -> Image.Image:
    x0, y0, x1, y1 = bbox
    return img.crop((x0 * S, y0 * S, x1 * S, y1 * S))


# ---------------------------------------------------------------------------
# 2D Supersampled Drawing Helpers (supports both standard 1920x1080 & bleed 2560x1720 canvases)
# ---------------------------------------------------------------------------
def _new_layer(bleed: bool = False) -> Image.Image:
    return Image.new("RGBA", (W_BLEED_4K, H_BLEED_4K) if bleed else (W_4K, H_4K), (0, 0, 0, 0))


def _crop_bleed_to_viewport(img: Image.Image) -> Image.Image:
    pad = BLEED_PX * S
    return img.crop((pad, pad, pad + W_4K, pad + H_4K))


def _poly(
    draw: ImageDraw.ImageDraw,
    pts: Sequence[Tuple[float, float]],
    fill=None,
    outline=None,
    width: float = 1.5,
    svg: SvgLayer | None = None,
    seam_stroke: bool = False,
    off_px: float = 0.0,
):
    spts = [((x + off_px) * S, (y + off_px) * S) for x, y in pts]
    if fill is not None:
        draw.polygon(spts, fill=fill)
    if outline is not None:
        draw.line(spts + [spts[0]], fill=outline, width=max(1, int(round(width * S))), joint="curve")
    if svg is not None:
        svg.poly(pts, fill=fill, outline=outline, width=width, seam_stroke=seam_stroke)


def _line(
    draw: ImageDraw.ImageDraw,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    color,
    width: float = 1.5,
    svg: SvgLayer | None = None,
    linecap: str = "butt",
    off_px: float = 0.0,
):
    draw.line(
        [((p0[0] + off_px) * S, (p0[1] + off_px) * S), ((p1[0] + off_px) * S, (p1[1] + off_px) * S)],
        fill=color,
        width=max(1, int(round(width * S))),
    )
    if svg is not None:
        svg.line(p0, p1, color, width=width, linecap=linecap)


def _chamfer_rect(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    cut_tl: float = 34.0,
    cut_br: float = 34.0,
    cut_tr: float = 0.0,
    cut_bl: float = 0.0,
) -> List[Tuple[float, float]]:
    pts = []
    pts.append((x0 + cut_tl, y0) if cut_tl > 0 else (x0, y0))
    if cut_tr > 0:
        pts.extend([(x1 - cut_tr, y0), (x1, y0 + cut_tr)])
    else:
        pts.append((x1, y0))
    if cut_br > 0:
        pts.extend([(x1, y1 - cut_br), (x1 - cut_br, y1)])
    else:
        pts.append((x1, y1))
    if cut_bl > 0:
        pts.extend([(x0 + cut_bl, y1), (x0, y1 - cut_bl)])
    else:
        pts.append((x0, y1))
    if cut_tl > 0:
        pts.append((x0, y0 + cut_tl))
    return pts


def _tapered_ribbon(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    w0: float,
    w1: float,
) -> List[Tuple[float, float]]:
    """Build a crisp tapered perspective speed ribbon polygon from p0 (width w0) to p1 (width w1)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    dist = math.hypot(dx, dy)
    nx, ny = -dy / dist, dx / dist
    return [
        (p0[0] + nx * w0 * 0.5, p0[1] + ny * w0 * 0.5),
        (p1[0] + nx * w1 * 0.5, p1[1] + ny * w1 * 0.5),
        (p1[0] - nx * w1 * 0.5, p1[1] - ny * w1 * 0.5),
        (p0[0] - nx * w0 * 0.5, p0[1] - ny * w0 * 0.5),
    ]


def _clip_ray_to_box(
    p0: Tuple[float, float],
    dx: float,
    dy: float,
    xmin: float,
    xmax: float,
    ymin: float,
    ymax: float,
) -> Tuple[float, float]:
    """Return [t_min, t_max] where ray P(t) = p0 + t*(dx, dy) stays strictly inside [xmin, xmax] x [ymin, ymax]."""
    t_lo, t_hi = -1e9, 1e9
    for coord, delta, lo, hi in ((p0[0], dx, xmin, xmax), (p0[1], dy, ymin, ymax)):
        if abs(delta) < 1e-9:
            continue
        ta = (lo - coord) / delta
        tb = (hi - coord) / delta
        t_lo = max(t_lo, min(ta, tb))
        t_hi = min(t_hi, max(ta, tb))
    return t_lo, t_hi


def _chevron_rail(
    draw: ImageDraw.ImageDraw,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    count: int,
    size0: float,
    size1: float,
    color,
    width: float = 1.8,
    svg: SvgLayer | None = None,
    off_px: float = 0.0,
) -> None:
    """Perspective-tapered directional chevrons '>' accelerating along a thrust vector."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    dist = math.hypot(dx, dy)
    tx, ty = dx / dist, dy / dist
    nx, ny = -ty, tx
    for i in range(count):
        t = (i + 0.5) / count
        sz = size0 + (size1 - size0) * t
        cx, cy = p0[0] + dx * t, p0[1] + dy * t
        tip = (cx + tx * sz * 0.55, cy + ty * sz * 0.55)
        w1 = (cx - tx * sz * 0.5 + nx * sz * 0.62, cy - ty * sz * 0.5 + ny * sz * 0.62)
        w2 = (cx - tx * sz * 0.5 - nx * sz * 0.62, cy - ty * sz * 0.5 - ny * sz * 0.62)
        w_cur = width * (1.0 - 0.35 * t)
        draw.line(
            [
                ((w1[0] + off_px) * S, (w1[1] + off_px) * S),
                ((tip[0] + off_px) * S, (tip[1] + off_px) * S),
                ((w2[0] + off_px) * S, (w2[1] + off_px) * S),
            ],
            fill=color,
            width=max(1, int(round(w_cur * S))),
            joint="curve",
        )
        if svg is not None:
            svg.polyline([w1, tip, w2], color, width=w_cur, linecap="round")


def _soft_shadow_from_poly(
    pts: Sequence[Tuple[float, float]],
    offset: Tuple[float, float] = (14.0, 20.0),
    blur_px: float = 22.0,
    color_hex: str = ABYSS_INK,
    alpha: float = 0.16,
    svg: SvgLayer | None = None,
    bleed: bool = False,
) -> Image.Image:
    off_px = float(BLEED_PX) if bleed else 0.0
    sh = _new_layer(bleed=bleed)
    d = ImageDraw.Draw(sh)
    ox, oy = offset
    _poly(d, [(x + ox, y + oy) for x, y in pts], fill=hex_rgba(color_hex, alpha), off_px=off_px)
    if svg is not None:
        svg.soft_shadow_poly(pts, offset=offset, blur_px=blur_px, color_hex=color_hex, alpha=alpha)
    return sh.filter(ImageFilter.GaussianBlur(radius=blur_px * S))


# ---------------------------------------------------------------------------
# True 3D Pinhole Camera Projection Math
# ---------------------------------------------------------------------------
CAM_FOV_PX = 1480.0
CAM_DIST = 4.25
VP_X = W * 0.50   # 960
VP_Y = H * 0.505  # 545.4


def _rot_xyz(pt: np.ndarray, rx_deg: float, ry_deg: float, rz_deg: float) -> np.ndarray:
    rx, ry, rz = map(math.radians, (rx_deg, ry_deg, rz_deg))
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ (Ry @ (Rx @ pt))


def _project_3d(p: np.ndarray, cx: float = VP_X, cy: float = VP_Y) -> Tuple[float, float, float]:
    """Project 3D point (x right, y up, z toward viewer) -> screen (sx, sy, z_world)."""
    denom = max(0.35, CAM_DIST - float(p[2]))
    sx = cx + (float(p[0]) / denom) * CAM_FOV_PX
    sy = cy - (float(p[1]) / denom) * CAM_FOV_PX
    return sx, sy, float(p[2])


# ---------------------------------------------------------------------------
# True 3D Engineering CAD Glyph Engine (Double-Line Outline + 45 deg Perspective Hatching + Grid Ticks)
# ---------------------------------------------------------------------------
CAD_GLYPHS: Dict[str, Tuple[List[Tuple[float, float]], List[List[Tuple[float, float]]]]] = {
    "O": (
        [(0.18, 0.0), (0.82, 0.0), (1.0, 0.18), (1.0, 0.82), (0.82, 1.0), (0.18, 1.0), (0.0, 0.82), (0.0, 0.18)],
        [[(0.30, 0.22), (0.70, 0.22), (0.78, 0.30), (0.78, 0.70), (0.70, 0.78), (0.30, 0.78), (0.22, 0.70), (0.22, 0.30)]],
    ),
    "U": (
        [(0.0, 0.0), (0.23, 0.0), (0.23, 0.70), (0.31, 0.78), (0.69, 0.78), (0.77, 0.70), (0.77, 0.0), (1.0, 0.0),
         (1.0, 0.82), (0.82, 1.0), (0.18, 1.0), (0.0, 0.82)],
        [],
    ),
    "C": (
        [(0.18, 0.0), (0.84, 0.0), (1.0, 0.16), (1.0, 0.32), (0.77, 0.32), (0.77, 0.28), (0.70, 0.22), (0.30, 0.22),
         (0.22, 0.30), (0.22, 0.70), (0.30, 0.78), (0.70, 0.78), (0.77, 0.72), (0.77, 0.68), (1.0, 0.68),
         (1.0, 0.84), (0.84, 1.0), (0.18, 1.0), (0.0, 0.82), (0.0, 0.18)],
        [],
    ),
    "1": (
        [(0.34, 0.0), (0.66, 0.0), (0.66, 0.80), (0.90, 0.80), (0.90, 1.0), (0.12, 1.0), (0.12, 0.80),
         (0.42, 0.80), (0.42, 0.22), (0.18, 0.32), (0.18, 0.13)],
        [],
    ),
    "9": (
        [(0.18, 0.0), (0.82, 0.0), (1.0, 0.18), (1.0, 0.82), (0.82, 1.0), (0.14, 1.0), (0.14, 0.79),
         (0.71, 0.79), (0.78, 0.72), (0.78, 0.58), (0.18, 0.58), (0.0, 0.42), (0.0, 0.18)],
        [[(0.28, 0.20), (0.72, 0.20), (0.78, 0.26), (0.78, 0.36), (0.72, 0.40), (0.28, 0.40), (0.22, 0.36), (0.22, 0.26)]],
    ),
    "2": (
        [(0.18, 0.0), (0.82, 0.0), (1.0, 0.18), (1.0, 0.44), (0.82, 0.58), (0.28, 0.58), (0.22, 0.64), (0.22, 0.79),
         (1.0, 0.79), (1.0, 1.0), (0.0, 1.0), (0.0, 0.56), (0.18, 0.40), (0.72, 0.40), (0.78, 0.34), (0.78, 0.26),
         (0.72, 0.20), (0.28, 0.20), (0.22, 0.26), (0.22, 0.32), (0.0, 0.32), (0.0, 0.18)],
        [],
    ),
    "4": (
        [(0.58, 0.0), (0.84, 0.0), (0.84, 0.58), (1.0, 0.58), (1.0, 0.78), (0.84, 0.78), (0.84, 1.0),
         (0.61, 1.0), (0.61, 0.78), (0.0, 0.78), (0.0, 0.56)],
        [[(0.57, 0.28), (0.61, 0.28), (0.61, 0.58), (0.30, 0.58), (0.30, 0.54)]],
    ),
}


def _poly_inset(pts: Sequence[Tuple[float, float]], inset: float) -> List[Tuple[float, float]]:
    """Compute a clean mitered inner/outer offset loop for CAD double-line drafting with sign-safe clamping."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sgn = 1.0 if area > 0 else -1.0
    sgn_in = 1.0 if inset >= 0.0 else -1.0
    mag = abs(inset)
    out = []
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_curr = pts[i]
        p_next = pts[(i + 1) % n]
        e1 = (p_curr[0] - p_prev[0], p_curr[1] - p_prev[1])
        e2 = (p_next[0] - p_curr[0], p_next[1] - p_curr[1])
        l1, l2 = math.hypot(*e1) + 1e-9, math.hypot(*e2) + 1e-9
        n1 = (-sgn * e1[1] / l1, sgn * e1[0] / l1)
        n2 = (-sgn * e2[1] / l2, sgn * e2[0] / l2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        bl = math.hypot(bx, by)
        if bl < 1e-5:
            out.append((p_curr[0] + n1[0] * inset, p_curr[1] + n1[1] * inset))
        else:
            bx, by = bx / bl, by / bl
            dot = max(0.38, bx * n1[0] + by * n1[1])
            scale = sgn_in * min(mag / dot, mag * 1.65)
            out.append((p_curr[0] + bx * scale, p_curr[1] + by * scale))
    return out


def _clip_line_45_in_glyph(
    c_val: float, outer: Sequence[Tuple[float, float]], holes: Sequence[Sequence[Tuple[float, float]]]
) -> List[Tuple[Tuple[float, float], Tuple[float, float]]]:
    """Intersect 45 deg diagonal hatch line (u + v = c_val) with a 2D glyph polygon minus holes."""
    def _intersections(poly: Sequence[Tuple[float, float]]) -> List[float]:
        ts: List[float] = []
        n = len(poly)
        for i in range(n):
            u0, v0 = poly[i]
            u1, v1 = poly[(i + 1) % n]
            f0, f1 = (u0 + v0) - c_val, (u1 + v1) - c_val
            if (f0 <= 0.0 < f1) or (f1 <= 0.0 < f0):
                alpha = -f0 / (f1 - f0)
                u_hit = u0 + alpha * (u1 - u0)
                ts.append(u_hit)
        ts.sort()
        return ts

    all_ts = _intersections(outer)
    for h in holes:
        all_ts.extend(_intersections(h))
    all_ts.sort()
    segs: List[Tuple[Tuple[float, float], Tuple[float, float]]] = []
    for k in range(0, len(all_ts) - 1, 2):
        ua, ub = all_ts[k], all_ts[k + 1]
        if ub - ua > 0.015:
            segs.append(((ua, c_val - ua), (ub, c_val - ub)))
    return segs


def _loop_to_svg_subpath(pts: Sequence[Tuple[float, float]]) -> str:
    if not pts:
        return ""
    head = f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"
    tail = " ".join(f"L {x:.2f} {y:.2f}" for x, y in pts[1:])
    return f"{head} {tail} Z"


def _draw_cad_text_on_3d_plane(
    draw: ImageDraw.ImageDraw,
    svg: SvgLayer,
    text: str,
    plane_y: float,
    x_span: Tuple[float, float],
    z_top: float,
    z_bot: float,
    gap_ratio: float = 0.22,
    stroke_hex: str = OUC_COBALT,
    stroke_alpha: float = 0.44,
    hatch_alpha: float = 0.16,
    fill_alpha: float = 0.06,
) -> None:
    """Project CAD double-line hollow glyphs + 45 deg perspective hatching + dimension lines onto a 3D plane."""
    chars = [ch for ch in text if ch in CAD_GLYPHS]
    n = len(chars)
    if n == 0:
        return
    x0_all, x1_all = x_span
    total_w = x1_all - x0_all
    glyph_w = total_w / (n + (n - 1) * gap_ratio)
    step_x = glyph_w * (1.0 + gap_ratio)

    def uv_to_screen(gx0: float, u: float, v: float) -> Tuple[float, float]:
        xw = gx0 + u * glyph_w
        zw = z_top + v * (z_bot - z_top)
        sx, sy, _ = _project_3d(np.array([xw, plane_y, zw]))
        return sx, sy

    def project_loop(gx0: float, loop: Sequence[Tuple[float, float]], subs: int = 6) -> List[Tuple[float, float]]:
        pts_2d: List[Tuple[float, float]] = []
        m = len(loop)
        for i in range(m):
            u0, v0 = loop[i]
            u1, v1 = loop[(i + 1) % m]
            for j in range(subs):
                t = j / subs
                pts_2d.append(uv_to_screen(gx0, u0 + (u1 - u0) * t, v0 + (v1 - v0) * t))
        return pts_2d

    ext_col = hex_rgba(SLATE_BLUE, stroke_alpha * 0.65)
    dim_l0 = uv_to_screen(x0_all, -0.06, 0.0)
    dim_r0 = uv_to_screen(x0_all + (n - 1) * step_x, 1.06, 0.0)
    dim_l1 = uv_to_screen(x0_all, -0.06, 1.0)
    dim_r1 = uv_to_screen(x0_all + (n - 1) * step_x, 1.06, 1.0)
    _line(draw, dim_l0, dim_r0, ext_col, 1.0, svg=svg)
    _line(draw, dim_l1, dim_r1, ext_col, 1.0, svg=svg)

    col_outer = hex_rgba(stroke_hex, stroke_alpha)
    col_inner = hex_rgba(OUC_COBALT, stroke_alpha * 0.72)
    col_hatch = hex_rgba(stroke_hex, hatch_alpha)
    col_fill = hex_rgba(stroke_hex, fill_alpha)

    fill_mask = Image.new("L", (W_4K, H_4K), 0)
    fmd = ImageDraw.Draw(fill_mask)
    glyph_polys = []

    for idx, ch in enumerate(chars):
        gx0 = x0_all + idx * step_x
        outer, holes = CAD_GLYPHS[ch]
        p_out = project_loop(gx0, outer, subs=6)
        p_holes = [project_loop(gx0, h, subs=6) for h in holes]
        glyph_polys.append((gx0, outer, holes, p_out, p_holes))
        fmd.polygon([(x * S, y * S) for x, y in p_out], fill=255)
        for ph in p_holes:
            fmd.polygon([(x * S, y * S) for x, y in ph], fill=0)

    if fill_alpha > 0.0:
        tint_layer = Image.new("RGBA", (W_4K, H_4K), col_fill)
        m_arr = (np.asarray(fill_mask, dtype=np.float32) / 255.0) * col_fill[3]
        t_arr = np.array(tint_layer)
        t_arr[:, :, 3] = np.clip(np.round(m_arr), 0, 255).astype(np.uint8)
        draw._image.alpha_composite(Image.fromarray(t_arr, mode="RGBA"))

        fh, fo = _rgba_hex_op(col_fill)
        for _gx0, _outer, _holes, p_out, p_holes in glyph_polys:
            d_parts = [_loop_to_svg_subpath(p_out)] + [_loop_to_svg_subpath(ph) for ph in p_holes]
            svg.add(f'<path d="{" ".join(d_parts)}" fill="{fh}" fill-opacity="{fo:.3f}" fill-rule="evenodd"/>')

    for gx0, outer, holes, p_out, p_holes in glyph_polys:
        for k_h in range(1, 24):
            c_val = k_h * 0.088
            for (ua, va), (ub, vb) in _clip_line_45_in_glyph(c_val, outer, holes):
                _line(draw, uv_to_screen(gx0, ua, va), uv_to_screen(gx0, ub, vb), col_hatch, 1.1, svg=svg)

        _poly(draw, p_out, outline=col_outer, width=1.8, svg=svg)
        p_in = project_loop(gx0, _poly_inset(outer, 0.034), subs=6)
        _poly(draw, p_in, outline=col_inner, width=1.05, svg=svg)

        for hole, ph in zip(holes, p_holes):
            _poly(draw, ph, outline=col_outer, width=1.6, svg=svg)
            ph_out = project_loop(gx0, _poly_inset(hole, -0.026), subs=6)
            _poly(draw, ph_out, outline=col_inner, width=1.0, svg=svg)

        for u_t in (0.0, 1.0):
            _line(draw, uv_to_screen(gx0, u_t, -0.08), uv_to_screen(gx0, u_t, 0.0), ext_col, 1.05, svg=svg)
            _line(draw, uv_to_screen(gx0, u_t, 1.0), uv_to_screen(gx0, u_t, 1.08), ext_col, 1.05, svg=svg)
            cx_p, cy_p = uv_to_screen(gx0, u_t, 0.0)
            _line(draw, (cx_p - 4, cy_p), (cx_p + 4, cy_p), col_outer, 1.05, svg=svg)


# ---------------------------------------------------------------------------
# LAYER 0: Atmospheric Paper + 3D Perspective Floor/Ceiling Grid + Embedded CAD 'OUC' & '1924'
# ---------------------------------------------------------------------------
def build_L0_perspective_stage() -> Tuple[Image.Image, SvgLayer]:
    svg = SvgLayer("L0_perspective_stage")
    svg.add_def(
        '<radialGradient id="l0_paper_grad" cx="50%" cy="50%" r="68%" fx="50%" fy="50%">'
        '<stop offset="0%" stop-color="#F7F9FD"/>'
        f'<stop offset="100%" stop-color="{PAPER_EDGE}"/>'
        "</radialGradient>"
    )
    svg.add_def(
        '<radialGradient id="l0_mist_grad" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{OCEAN_CYAN}" stop-opacity="0.065"/>'
        f'<stop offset="65%" stop-color="{OCEAN_CYAN}" stop-opacity="0.022"/>'
        f'<stop offset="100%" stop-color="{OCEAN_CYAN}" stop-opacity="0.0"/>'
        "</radialGradient>"
    )
    svg.add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#l0_paper_grad)"/>')
    svg.add(f'<ellipse cx="{VP_X:.1f}" cy="{VP_Y:.1f}" rx="920" ry="280" fill="url(#l0_mist_grad)"/>')

    xs = np.linspace(-1.0, 1.0, W, dtype=np.float32)
    ys = np.linspace(-1.0, 1.0, H, dtype=np.float32)
    X, Y = np.meshgrid(xs, ys)
    rad = np.clip(np.sqrt((X * 0.88) ** 2 + (Y * 1.05) ** 2), 0.0, 1.35) / 1.35
    rad = rad ** 1.45

    c0 = np.array(hex_rgb("#F7F9FD"), dtype=np.float32)
    c1 = np.array(hex_rgb(PAPER_EDGE), dtype=np.float32)
    rgb = c0[None, None, :] * (1.0 - rad[..., None]) + c1[None, None, :] * rad[..., None]
    alpha = np.full((H, W, 1), 255.0, dtype=np.float32)
    base_1x = Image.fromarray(np.clip(np.concatenate([rgb, alpha], axis=-1), 0, 255).astype(np.uint8), mode="RGBA")
    layer = base_1x.resize((W_4K, H_4K), Image.Resampling.BILINEAR)

    mist = _new_layer(bleed=False)
    md = ImageDraw.Draw(mist)
    md.ellipse([(VP_X - 820) * S, (VP_Y - 220) * S, (VP_X + 820) * S, (VP_Y + 220) * S], fill=hex_rgba(OCEAN_CYAN, 0.05))
    mist = mist.filter(ImageFilter.GaussianBlur(radius=70 * S))
    layer.alpha_composite(mist)

    cad_layer = _new_layer(bleed=False)
    cdraw = ImageDraw.Draw(cad_layer)

    grid_configs = [
        (-1.42, 0.85, [2.25, 1.40, 0.55, -0.15, -0.84, -1.65, -2.65, -3.75, -4.86, -6.20]),
        ( 1.68, 0.72, [2.10, 1.10, 0.20, -0.60, -1.41, -2.25, -3.12, -4.15, -5.40, -6.80]),
    ]
    for plane_y, base_op, z_vals in grid_configs:
        for zi, zv in enumerate(z_vals):
            fade = max(0.14, 1.0 - zi / (len(z_vals) + 1.2))
            p_l = _project_3d(np.array([-10.5, plane_y, zv]))
            p_r = _project_3d(np.array([+10.5, plane_y, zv]))
            col = hex_rgba("#8DA5C4" if zi <= 4 else "#AFC3DB", base_op * fade)
            _line(cdraw, (p_l[0], p_l[1]), (p_r[0], p_r[1]), col, width=1.4 * fade + 0.5, svg=svg)

        for gx in np.linspace(-7.2, 7.2, 19):
            p_near = _project_3d(np.array([gx, plane_y, 2.35]))
            p_far = _project_3d(np.array([gx, plane_y, -7.00]))
            is_accent = abs(round(gx, 1)) in (0.0, 1.6, 3.2)
            col = hex_rgba("#839DBE" if is_accent else "#A6BCD5", base_op * (0.76 if is_accent else 0.52))
            _line(cdraw, (p_near[0], p_near[1]), (p_far[0], p_far[1]), col, width=1.3 if is_accent else 0.9, svg=svg)

    _draw_cad_text_on_3d_plane(
        cdraw, svg, text="OUC", plane_y=1.68, x_span=(-2.65, 2.65), z_top=-1.41, z_bot=-3.12,
        gap_ratio=0.30, stroke_hex=DEEP_NAVY, stroke_alpha=0.56, hatch_alpha=0.22, fill_alpha=0.055,
    )
    _draw_cad_text_on_3d_plane(
        cdraw, svg, text="1924", plane_y=-1.42, x_span=(-2.55, 2.55), z_top=-4.86, z_bot=-0.84,
        gap_ratio=0.22, stroke_hex=DEEP_NAVY, stroke_alpha=0.58, hatch_alpha=0.24, fill_alpha=0.06,
    )

    layer.alpha_composite(cad_layer)
    return layer, svg


# ---------------------------------------------------------------------------
# LAYERS 1 & 4: True 3D Back-Face-Culled Extruded Orbital Polarization Rings
# L1_rings_back (1920x1080) & L4_rings_front (2560x1720 BLEED -> 100% uncut bottom arcs!)
# ---------------------------------------------------------------------------
RingQuad = Tuple[
    float,
    List[Tuple[float, float]],
    Tuple[int, int, int, int],
    Tuple[int, int, int, int] | None,
]


def _generate_3d_ring_data(
    radius: float,
    band_w: float,
    extrude_h: float,
    rot_xyz: Tuple[float, float, float],
    center_3d: Tuple[float, float, float],
    z_split: float = 0.02,
    n_seg: int = 360,
    face_palette: Tuple[str, str, str] = (OCEAN_CYAN, OUC_COBALT, ABYSS_INK),
    accent_yellow_deg: Tuple[float, float] | None = None,
    wall_palette: Tuple[str, str] = (OUC_COBALT, ABYSS_INK),
    back_overlap_z: float = 0.08,
) -> Tuple[List[RingQuad], List[RingQuad], List[List[Tuple[float, float]]], List[List[Tuple[float, float]]]]:
    """Generate back-face-culled 3D beveled ring quads + continuous shadow ribbons for back/front halves."""
    rx, ry, rz = rot_xyz
    c3 = np.array(center_3d, dtype=np.float64)
    r_in = radius - band_w * 0.5
    r_out = radius + band_w * 0.5
    h_half = extrude_h * 0.5
    cam_pos = np.array([0.0, 0.0, CAM_DIST], dtype=np.float64)
    light_dir = np.array([-0.45, 0.72, 0.52])
    light_dir /= np.linalg.norm(light_dir)

    n_top = _rot_xyz(np.array([0.0, 1.0, 0.0]), rx, ry, rz)
    back_quads: List[RingQuad] = []
    front_quads: List[RingQuad] = []
    seg_info: List[Tuple[bool, Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]]] = []

    for i in range(n_seg):
        a0 = 2.0 * math.pi * (i / n_seg)
        a1 = 2.0 * math.pi * ((i + 1) / n_seg)
        am = 0.5 * (a0 + a1)
        deg_mid = (i + 0.5) * (360.0 / n_seg)
        is_yellow = accent_yellow_deg is not None and (accent_yellow_deg[0] <= deg_mid <= accent_yellow_deg[1])

        def ring_pt(rad: float, ang: float, y_off: float) -> np.ndarray:
            local = np.array([rad * math.cos(ang), y_off, rad * math.sin(ang)], dtype=np.float64)
            return _rot_xyz(local, rx, ry, rz) + c3

        to0, to1 = ring_pt(r_out, a0, +h_half), ring_pt(r_out, a1, +h_half)
        ti0, ti1 = ring_pt(r_in, a0, +h_half), ring_pt(r_in, a1, +h_half)
        bo0, bo1 = ring_pt(r_out, a0, -h_half), ring_pt(r_out, a1, -h_half)
        bi0, bi1 = ring_pt(r_in, a0, -h_half), ring_pt(r_in, a1, -h_half)

        p_mid = ring_pt(radius, am, 0.0)
        z_seg = float(p_mid[2])
        is_front = z_seg > z_split
        # Overlap back layer slightly underneath front layer along z_split to eliminate any 1px SVG AA seam!
        targets = [front_quads] if is_front else [back_quads]
        if is_front and z_seg <= z_split + back_overlap_z:
            targets.append(back_quads)

        n_out = _rot_xyz(np.array([math.cos(am), 0.0, math.sin(am)]), rx, ry, rz)
        lum_out = float(np.dot(n_out, light_dir))
        lum_top = float(np.dot(n_top, light_dir))

        def pick_cel(lum: float, is_wall: bool) -> Tuple[int, int, int, int]:
            if is_yellow:
                return hex_rgba(YELLOW_BRIGHT if lum > 0.1 else SIGNAL_YELLOW, 0.98)
            if is_wall:
                return hex_rgba(wall_palette[0] if lum > 0.25 else wall_palette[1], 0.96)
            if lum > 0.35:
                return hex_rgba(face_palette[0], 0.96)
            if lum > -0.10:
                return hex_rgba(face_palette[1], 0.96)
            return hex_rgba(face_palette[2], 0.96)

        v_out = cam_pos - 0.25 * (to0 + to1 + bo0 + bo1)
        if float(np.dot(n_out, v_out)) > 0.02:
            w_proj = [_project_3d(p) for p in (to0, to1, bo1, bo0)]
            q_out = (z_seg - 0.004, [(p[0], p[1]) for p in w_proj], pick_cel(lum_out, True), None)
            for tgt in targets:
                tgt.append(q_out)

        v_in = cam_pos - 0.25 * (ti0 + ti1 + bi0 + bi1)
        if float(np.dot(-n_out, v_in)) > 0.02:
            wi_proj = [_project_3d(p) for p in (ti0, ti1, bi1, bi0)]
            q_in = (z_seg - 0.005, [(p[0], p[1]) for p in wi_proj], pick_cel(-lum_out, True), None)
            for tgt in targets:
                tgt.append(q_in)

        t_proj = [_project_3d(p) for p in (to0, to1, ti1, ti0)]
        rim = hex_rgba(ICE_CYAN if not is_yellow else SURFACE_WHITE, 0.85) if lum_out > 0.05 else None
        q_top = (z_seg + 0.004, [(p[0], p[1]) for p in t_proj], pick_cel(lum_top + 0.35 * lum_out, False), rim)
        for tgt in targets:
            tgt.append(q_top)
        seg_info.append((is_front, (t_proj[0][0], t_proj[0][1]), (t_proj[1][0], t_proj[1][1]), (t_proj[3][0], t_proj[3][1]), (t_proj[2][0], t_proj[2][1])))

    def _extract_arc_ribbons(want_front: bool) -> List[List[Tuple[float, float]]]:
        flags = [s[0] == want_front for s in seg_info]
        if not any(flags):
            return []
        start_idx = 0
        for k in range(n_seg):
            if flags[k] and not flags[(k - 1) % n_seg]:
                start_idx = k
                break
        ribbons: List[List[Tuple[float, float]]] = []
        run: List[int] = []
        for step in range(n_seg):
            idx = (start_idx + step) % n_seg
            if flags[idx]:
                run.append(idx)
            elif run:
                outer_pts = [seg_info[j][1] for j in run] + [seg_info[run[-1]][2]]
                inner_pts = [seg_info[j][3] for j in run] + [seg_info[run[-1]][4]]
                ribbons.append(outer_pts + list(reversed(inner_pts)))
                run = []
        if run:
            outer_pts = [seg_info[j][1] for j in run] + [seg_info[run[-1]][2]]
            inner_pts = [seg_info[j][3] for j in run] + [seg_info[run[-1]][4]]
            ribbons.append(outer_pts + list(reversed(inner_pts)))
        return ribbons

    return back_quads, front_quads, _extract_arc_ribbons(False), _extract_arc_ribbons(True)


def _render_ring_half(
    layer_id: str,
    quads: Sequence[RingQuad],
    shadow_ribbons: Sequence[Sequence[Tuple[float, float]]],
    shadow_offset: Tuple[float, float],
    shadow_blur: float,
    shadow_alpha: float,
    rim_width: float,
    bleed: bool = False,
) -> Tuple[Image.Image, SvgLayer]:
    off_px = float(BLEED_PX) if bleed else 0.0
    layer = _new_layer(bleed=bleed)
    svg = SvgLayer(layer_id)

    sh = _new_layer(bleed=bleed)
    sd = ImageDraw.Draw(sh)
    ox, oy = shadow_offset
    for _z, pts, _col, _rim in quads:
        _poly(sd, [(x + ox, y + oy) for x, y in pts], fill=hex_rgba(ABYSS_INK, shadow_alpha), off_px=off_px)
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=shadow_blur * S)))

    for ribbon in shadow_ribbons:
        svg.soft_shadow_poly(
            ribbon, offset=shadow_offset, blur_px=shadow_blur, color_hex=ABYSS_INK, alpha=shadow_alpha, steps=5,
        )

    draw = ImageDraw.Draw(layer)
    for _z, pts, col, rim in quads:
        _poly(draw, pts, fill=col, svg=svg, seam_stroke=True, off_px=off_px)
        if rim is not None:
            _line(draw, pts[0], pts[1], rim, width=rim_width, svg=svg, linecap="round", off_px=off_px)

    return layer, svg


def _render_ring_half_layered(
    layer_id: str,
    ring_passes: Sequence[Tuple[Sequence[RingQuad], Sequence[Sequence[Tuple[float, float]]]]],
    shadow_offset: Tuple[float, float],
    shadow_blur: float,
    shadow_alpha: float,
    rim_width: float,
    bleed: bool = False,
    shadow_steps: int = 8,
) -> Tuple[Image.Image, SvgLayer]:
    """Render back-to-front ring passes so upper rings cast smooth, continuous shadows onto lower rings."""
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
            _poly(sd, [(x + ox, y + oy) for x, y in pts], fill=hex_rgba(ABYSS_INK, shadow_alpha), off_px=off_px)
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=shadow_blur * S)))

        for ribbon in shadow_ribbons:
            svg.soft_shadow_poly(
                ribbon, offset=shadow_offset, blur_px=shadow_blur, color_hex=ABYSS_INK, alpha=shadow_alpha, steps=shadow_steps,
            )

        draw = ImageDraw.Draw(layer)
        for _z, pts, col, rim in quads:
            _poly(draw, pts, fill=col, svg=svg, seam_stroke=True, off_px=off_px)
            if rim is not None:
                _line(draw, pts[0], pts[1], rim, width=rim_width, svg=svg, linecap="round", off_px=off_px)

    return layer, svg


def _render_cover_L4_front_seamless(
    f1: Sequence[RingQuad],
    f2: Sequence[RingQuad],
    sf1: Sequence[Sequence[Tuple[float, float]]],
    sf2: Sequence[Sequence[Tuple[float, float]]],
    shadow_offset: Tuple[float, float],
    shadow_blur: float,
    shadow_alpha: float,
    rim_width: float,
    x_zone_split: float = 1520.0,
    shadow_steps: int = 8,
) -> Tuple[Image.Image, SvgLayer]:
    """Render Cover L4_rings_front with exact 1x ground shadow AND seamless ring-over-ring cast shadows.

    On Cover L4:
      - Left/bottom crossings (x < 1520): Ring 1 (thick) is in front of Ring 2 (thin) -> R1 casts shadow onto R2.
      - Right crossing (x >= 1520):       Ring 2 (thin) is in front of Ring 1 (thick) -> R2 casts shadow onto R1,
        continuing R2's exact shadow seamlessly across R1's z_split boundary from L1_rings_back into L4_rings_front!
    """
    off_px = float(BLEED_PX)
    layer = _new_layer(bleed=True)
    svg = SvgLayer("L4_rings_front")
    ox, oy = shadow_offset

    def _blur_shadow_img(quads: Sequence[RingQuad]) -> Image.Image:
        sh = _new_layer(bleed=True)
        sd = ImageDraw.Draw(sh)
        for _z, pts, _col, _rim in quads:
            _poly(sd, [(x + ox, y + oy) for x, y in pts], fill=hex_rgba(ABYSS_INK, shadow_alpha), off_px=off_px)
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
                ribbon, offset=shadow_offset, blur_px=shadow_blur, color_hex=ABYSS_INK, alpha=shadow_alpha, steps=shadow_steps,
            )
        inner = "\n      ".join(tmp.elements)
        svg.add(f'<g clip-path="url(#{clip_id})">\n      {inner}\n    </g>')

    # Partition R1_front & R2_front at the exact maximum-separation point on the right arc (x>=1650, y=875,
    # where R1 is 90.6 px from R2 and 71.9 px from R2's shifted shadow -> ZERO shadow reaches across the split!).
    # Overlap f1_upper_right by ~13 px underneath f1_main so there is zero 1px AA gap at y=875.
    def _mean_xy(q: RingQuad) -> Tuple[float, float]:
        n = len(q[1])
        return sum(p[0] for p in q[1]) / n, sum(p[1] for p in q[1]) / n

    def _is_upper_right(q: RingQuad, y_cut: float = 875.0) -> bool:
        mx, my = _mean_xy(q)
        return mx >= 1650.0 and my < y_cut

    f1_left = sorted([q for q in f1 if not _is_upper_right(q, 875.0)], key=lambda q: q[0])
    f1_right = sorted([q for q in f1 if _is_upper_right(q, 888.0)], key=lambda q: q[0])
    f2_left = sorted([q for q in f2 if not _is_upper_right(q, 875.0)], key=lambda q: q[0])
    f2_all = sorted(f2, key=lambda q: q[0])

    # Seamless 6-step painter order (ZERO clip seam across R1's z_split at y=565, exact 1x shadow everywhere!):
    #   1. R1 full unbroken ground shadow
    #   2. R1 right zone (behind R2) -> sits solidly over L1 back-overlap
    #   3. R2 full unbroken shadow (UNCLIPPED -> darkens L1 R1_back & L4 R1_right in one continuous pass!)
    #   4. All R2 front quads (unbroken!)
    #   5. R1 shadow clipped strictly to R2 left/bottom zone (R1 over R2 crossings)
    #   6. R1 left/bottom quads (on top of R2)
    sh1_full = _blur_shadow_img(f1)
    sh2_full = _blur_shadow_img(f2)

    layer.alpha_composite(sh1_full)
    layer.alpha_composite(_draw_quads_img(f1_right))
    layer.alpha_composite(sh2_full)
    im_r2_left = _draw_quads_img(f2_left)
    layer.alpha_composite(_draw_quads_img(f2_all))
    layer.alpha_composite(_clip_shadow_to_mask(sh1_full, im_r2_left))
    layer.alpha_composite(_draw_quads_img(f1_left))

    for ribbon in sf1:
        svg.soft_shadow_poly(
            ribbon, offset=shadow_offset, blur_px=shadow_blur, color_hex=ABYSS_INK, alpha=shadow_alpha, steps=shadow_steps,
        )
    _emit_quads_svg(f1_right)
    for ribbon in sf2:
        svg.soft_shadow_poly(
            ribbon, offset=shadow_offset, blur_px=shadow_blur, color_hex=ABYSS_INK, alpha=shadow_alpha, steps=shadow_steps,
        )
    _emit_quads_svg(f2_all)
    _emit_clipped_shadow_svg("clip_cover_L4_r2_left", f2_left, sf1)
    _emit_quads_svg(f1_left)

    return layer, svg


def build_rings_L1_and_L4() -> Tuple[Image.Image, SvgLayer, Image.Image, SvgLayer]:
    """Build L1_rings_back (1920x1080) and L4_rings_front (2560x1720 BLEED with seamless 3D ring shadows)."""
    b1, f1, sb1, sf1 = _generate_3d_ring_data(
        radius=2.28, band_w=0.140, extrude_h=0.072, rot_xyz=(28.0, -6.0, -8.5), center_3d=(0.03, 0.18, -0.08),
        n_seg=360, face_palette=(OCEAN_CYAN, OUC_COBALT, ABYSS_INK), accent_yellow_deg=(312.0, 326.0),
    )
    b2, f2, sb2, sf2 = _generate_3d_ring_data(
        radius=2.18, band_w=0.052, extrude_h=0.034, rot_xyz=(33.0, 11.0, 13.0), center_3d=(-0.02, 0.12, -0.14),
        n_seg=360, face_palette=(ICE_CYAN, OCEAN_CYAN, DEEP_NAVY), accent_yellow_deg=(118.0, 130.0),
    )

    # Back half: R2 sits strictly in front of R1 at upper crossing -> draw R1 pass then R2 pass
    L1_png, L1_svg = _render_ring_half_layered(
        "L1_rings_back",
        [(sorted(b1, key=lambda q: q[0]), sb1), (sorted(b2, key=lambda q: q[0]), sb2)],
        shadow_offset=(10.0, 18.0), shadow_blur=14.0, shadow_alpha=0.16, rim_width=1.6, bleed=False, shadow_steps=8,
    )
    # Front half: exact seamless ring-over-ring shadow continuity across R1's z_split boundary!
    L4_png, L4_svg = _render_cover_L4_front_seamless(
        f1, f2, sf1, sf2,
        shadow_offset=(10.0, 18.0), shadow_blur=12.0, shadow_alpha=0.22, rim_width=2.2,
        x_zone_split=1520.0, shadow_steps=8,
    )
    return L1_png, L1_svg, L4_png, L4_svg


# ---------------------------------------------------------------------------
# LAYER 2: Complete Unclipped Off-Canvas-Bleeding ~39 deg Kinetic Thrust Corridor (2560x1720 BLEED)
# Every ribbon, speed rectangle & hairline extends cleanly ~220-270 px beyond the slide boundary
# and terminates with crisp intact end-caps strictly inside [-270, 2190] x [-270, 1350]!
# ---------------------------------------------------------------------------
def build_L2_kinetic_corridor() -> Tuple[Image.Image, SvgLayer]:
    off_px = float(BLEED_PX)
    layer = _new_layer(bleed=True)
    svg = SvgLayer("L2_kinetic_corridor")

    ax0, ay0 = -120.0, 1380.0
    ax1, ay1 = 2040.0, -305.0
    dx, dy = ax1 - ax0, ay1 - ay0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L

    # Safe margin inside bleed canvas [-320, 2240] x [-320, 1400] so end-caps & shadows are 100% unclipped!
    SAFE_XMIN, SAFE_XMAX = -BLEED_PX + 56.0, W + BLEED_PX - 56.0
    SAFE_YMIN, SAFE_YMAX = -BLEED_PX + 56.0, H + BLEED_PX - 56.0

    def corridor_pt(offset_perp: float, t: float) -> Tuple[float, float]:
        return (ax0 + dx * t + nx * offset_perp, ay0 + dy * t + ny * offset_perp)

    def corridor_bleed_span(offset_perp: float, half_w_pad: float = 0.0) -> Tuple[float, float]:
        """Exact [t0, t1] where the corridor ray stays inside the unclipped bleed box (with width margin)."""
        origin = (ax0 + nx * offset_perp, ay0 + ny * offset_perp)
        return _clip_ray_to_box(
            origin, dx, dy,
            SAFE_XMIN + half_w_pad, SAFE_XMAX - half_w_pad,
            SAFE_YMIN + half_w_pad, SAFE_YMAX - half_w_pad,
        )

    def eval_width(t: float, orig_t0: float, orig_t1: float, w0: float, w1: float) -> float:
        u = (t - orig_t0) / max(orig_t1 - orig_t0, 1e-6)
        return max(1.4, w0 + (w1 - w0) * u)

    ribbons = [
        # (perp_offset, orig_t0, orig_t1, w_start, w_end, color_hex, alpha, cast_shadow)
        (-115, 0.00, 1.05, 86.0, 14.0, ABYSS_INK, 0.96, True),
        (-42,  0.00, 1.08, 44.0, 8.0,  OUC_COBALT, 0.92, True),
        (16,   0.00, 1.12, 16.0, 3.0,  OCEAN_CYAN, 0.96, False),
        (58,   0.04, 1.10, 56.0, 10.0, OUC_COBALT, 0.24, False),
        (118,  0.08, 1.06, 22.0, 3.5,  ABYSS_INK, 0.80, True),
        (150,  0.02, 1.12, 8.5,  1.8,  OCEAN_CYAN, 0.85, False),
        (-8,   0.00, 1.12, 5.5,  1.6,  SIGNAL_YELLOW, 0.98, False),
    ]

    ribbon_polys = []
    for perp, ot0, ot1, w0, w1, col, al, do_sh in ribbons:
        t_lo, t_hi = corridor_bleed_span(perp, half_w_pad=max(w0, w1) * 0.45)
        p0 = corridor_pt(perp, t_lo)
        p1 = corridor_pt(perp, t_hi)
        wa = eval_width(t_lo, ot0, ot1, w0, w1)
        wb = eval_width(t_hi, ot0, ot1, w0, w1)
        ribbon_polys.append((_tapered_ribbon(p0, p1, wa, wb), col, al, do_sh))

    # Elevation shadows cast onto L0 & L1_rings_back
    shadow_layer = _new_layer(bleed=True)
    sd = ImageDraw.Draw(shadow_layer)
    for poly, _col, _al, do_sh in ribbon_polys:
        if not do_sh:
            continue
        _poly(sd, [(x + 14, y + 20) for x, y in poly], fill=hex_rgba(ABYSS_INK, 0.18), off_px=off_px)
        svg.soft_shadow_poly(poly, offset=(14.0, 20.0), blur_px=14.0, color_hex=ABYSS_INK, alpha=0.18, steps=4)
    layer.alpha_composite(shadow_layer.filter(ImageFilter.GaussianBlur(radius=14 * S)))

    # Luminous cyan spine glow extending cleanly across the bleed span
    glow = _new_layer(bleed=True)
    gd = ImageDraw.Draw(glow)
    gt0, gt1 = corridor_bleed_span(10, half_w_pad=32.0)
    glow_poly = _tapered_ribbon(corridor_pt(10, gt0), corridor_pt(10, gt1), eval_width(gt0, 0.0, 1.1, 48, 12), eval_width(gt1, 0.0, 1.1, 48, 12))
    _poly(gd, glow_poly, fill=hex_rgba(OCEAN_CYAN, 0.22), off_px=off_px)
    layer.alpha_composite(glow.filter(ImageFilter.GaussianBlur(radius=18 * S)))
    svg.soft_shadow_poly(glow_poly, offset=(0.0, 0.0), blur_px=16.0, color_hex=OCEAN_CYAN, alpha=0.16, steps=4)

    draw = ImageDraw.Draw(layer)
    for poly, col, al, _ in ribbon_polys:
        _poly(draw, poly, fill=hex_rgba(col, al), svg=svg, off_px=off_px)

    # Perspective-tapered directional chevron rails
    _chevron_rail(
        draw, corridor_pt(-115, 0.04), corridor_pt(-115, 0.44), count=10,
        size0=23, size1=11, color=hex_rgba(OCEAN_CYAN, 0.80), width=2.2, svg=svg, off_px=off_px,
    )
    _chevron_rail(
        draw, corridor_pt(-42, 0.62), corridor_pt(-42, 0.99), count=9,
        size0=15, size1=6.5, color=hex_rgba(SURFACE_WHITE, 0.85), width=1.8, svg=svg, off_px=off_px,
    )

    # Parallel ultra-fine technical velocity hairlines extended completely across bleed zone
    for off, col, al in ((-172, OUC_COBALT, 0.45), (186, OUC_COBALT, 0.35), (212, OCEAN_CYAN, 0.40)):
        ht0, ht1 = corridor_bleed_span(off, half_w_pad=12.0)
        _line(draw, corridor_pt(off, ht0), corridor_pt(off, ht1), hex_rgba(col, al), width=1.3, svg=svg, off_px=off_px)

    # Complete intact parallelogram / rectangular speed blocks along the corridor (including off-canvas bleed ends!)
    for t_pos, off_p, sz, col in (
        (0.04, 178, 20, OUC_COBALT),
        (0.18, -195, 22, SIGNAL_YELLOW),
        (0.24, 178, 16, OCEAN_CYAN),
        (0.76, -152, 14, OCEAN_CYAN),
        (0.83, 148, 12, SIGNAL_YELLOW),
        (0.98, -152, 12, OUC_COBALT),
    ):
        mp0, mp1 = corridor_pt(off_p, t_pos), corridor_pt(off_p, t_pos + 0.028)
        _poly(draw, _tapered_ribbon(mp0, mp1, sz, sz * 0.65), fill=hex_rgba(col, 0.95), svg=svg, off_px=off_px)

    return layer, svg


# ---------------------------------------------------------------------------
# LAYER 3A/3B & SLIDE 2 PHOTO FRAME: Tight-Cropped Chamfered White Cards + Independent Dark Telemetry Dock
# ---------------------------------------------------------------------------
def _build_chamfer_white_card(
    layer_id: str,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    shadow_alpha: float = 0.18,
) -> Tuple[Image.Image, SvgLayer]:
    """Render a floating chamfered pure-white ACG plinth card (no bottom dock) in full slide-logical coordinates."""
    layer = _new_layer(bleed=False)
    svg = SvgLayer(layer_id)

    plinth = _chamfer_rect(x0, y0, x1, y1, cut_tl=44, cut_br=44, cut_tr=14, cut_bl=14)
    layer.alpha_composite(
        _soft_shadow_from_poly(plinth, offset=(14, 22), blur_px=20, color_hex=ABYSS_INK, alpha=shadow_alpha, svg=svg)
    )

    draw = ImageDraw.Draw(layer)
    _poly(draw, [(x + 12, y + 12) for x, y in plinth], fill=hex_rgba(OUC_COBALT, 0.90), svg=svg)
    _poly(draw, [(x + 18, y + 18) for x, y in plinth], fill=None, outline=hex_rgba(OCEAN_CYAN, 0.72), width=1.8, svg=svg)
    _poly(draw, plinth, fill=hex_rgba(SURFACE_WHITE, 0.98), outline=hex_rgba(ABYSS_INK, 0.92), width=2.4, svg=svg)

    # Top 4-segment V2 chromatic accent bar along upper bevel
    _poly(draw, [(x0 + 44, y0), (820, y0), (820, y0 + 8), (x0 + 36, y0 + 8)], fill=hex_rgba(ABYSS_INK, 0.95), svg=svg)
    _poly(draw, [(820, y0), (1290, y0), (1290, y0 + 8), (820, y0 + 8)], fill=hex_rgba(OUC_COBALT, 0.95), svg=svg)
    _poly(draw, [(1290, y0), (1535, y0), (1535, y0 + 8), (1290, y0 + 8)], fill=hex_rgba(OCEAN_CYAN, 0.98), svg=svg)
    _poly(draw, [(1542, y0), (1618, y0), (1618, y0 + 8), (1542, y0 + 8)], fill=hex_rgba(SIGNAL_YELLOW, 1.0), svg=svg)

    # Diagonal bevel highlights & subtle inner registration corners
    _line(draw, (x0, y0 + 44), (x0 + 44, y0), hex_rgba(OCEAN_CYAN, 1.0), width=4.0, svg=svg)
    _line(draw, (x1 - 44, y1), (x1, y1 - 44), hex_rgba(OUC_COBALT, 1.0), width=4.0, svg=svg)

    for tx, ty, sx, sy in ((x0 + 26, y1 - 26, 1, -1), (x1 - 26, y0 + 26, -1, 1)):
        _line(draw, (tx, ty), (tx + sx * 18, ty), hex_rgba(OUC_COBALT, 0.65), 1.8, svg=svg)
        _line(draw, (tx, ty), (tx, ty + sy * 18), hex_rgba(OUC_COBALT, 0.65), 1.8, svg=svg)

    return layer, svg


def build_L3_center_plinth() -> Tuple[Image.Image, SvgLayer]:
    """Cover white title plinth ONLY (saved tightly cropped to COVER_PLINTH_BBOX)."""
    return _build_chamfer_white_card("L3_center_plinth", 250, 318, 1670, 672, shadow_alpha=0.18)


def build_L3_cover_dock() -> Tuple[Image.Image, SvgLayer]:
    """Cover dark telemetry dock ONLY (saved tightly cropped to COVER_DOCK_BBOX)."""
    layer = _new_layer(bleed=False)
    svg = SvgLayer("L3_cover_dock")

    dock = _chamfer_rect(318, 672, 1602, 748, cut_tl=0, cut_br=24, cut_tr=0, cut_bl=24)
    layer.alpha_composite(
        _soft_shadow_from_poly(dock, offset=(10, 16), blur_px=16, color_hex=ABYSS_INK, alpha=0.22, svg=svg)
    )

    draw = ImageDraw.Draw(layer)
    _poly(draw, dock, fill=hex_rgba(ABYSS_INK, 0.98), svg=svg)
    _line(draw, (318, 672), (1602, 672), hex_rgba(OCEAN_CYAN, 0.95), width=2.4, svg=svg)
    _poly(draw, [(348, 698), (362, 698), (356, 722), (342, 722)], fill=hex_rgba(SIGNAL_YELLOW, 1.0), svg=svg)
    _poly(draw, [(1558, 698), (1570, 698), (1564, 722), (1552, 722)], fill=hex_rgba(OCEAN_CYAN, 0.95), svg=svg)

    return layer, svg


def build_L3_photo_frame() -> Tuple[Image.Image, SvgLayer]:
    """Slide 2 large pure-white photo showcase frame (1420x744 px, zero dock, tight-cropped to PHOTO_FRAME_BBOX)."""
    return _build_chamfer_white_card("L3_photo_frame", 250, 186, 1670, 930, shadow_alpha=0.20)


# ---------------------------------------------------------------------------
# LAYER 5: Complete Unclipped Foreground Visors, Parallel Rectangular Bars & Viewfinder HUD (2560x1720 BLEED)
# Extends cleanly ~150-190 px outside slide edges with complete intact blades & parallel rectangular bars!
# ---------------------------------------------------------------------------
def build_L5_fg_visors_hud() -> Tuple[Image.Image, SvgLayer]:
    off_px = float(BLEED_PX)
    layer = _new_layer(bleed=True)
    svg = SvgLayer("L5_fg_visors_hud")

    # Bottom-left visor blade (exact slope of (-80,770)->(265,1140) -> crosses slide at (0,855.8) & (209.1,1080.0))
    # Extended cleanly ~160 px past left & bottom slide edges (strictly inside [-320, 2240] x [-320, 1400]!)
    bl_p0 = (-160.0, 684.2)
    bl_p1 = (355.0, 1236.5)
    bl_blade = [bl_p0, bl_p1, (-160.0, 1236.5)]
    # Complete parallel cyan rectangular bar (thickness 21.5 px) running cleanly alongside bl_blade
    bl_dx, bl_dy = bl_p1[0] - bl_p0[0], bl_p1[1] - bl_p0[1]
    bl_L = math.hypot(bl_dx, bl_dy)
    bl_nx, bl_ny = bl_dy / bl_L, -bl_dx / bl_L  # unit normal pointing up-right away from bl_blade
    s0_a = (bl_p0[0] + bl_nx * 24.0, bl_p0[1] + bl_ny * 24.0)
    s0_b = (bl_p1[0] + bl_nx * 24.0, bl_p1[1] + bl_ny * 24.0)
    bl_strip = [
        (s0_a[0] + bl_nx * 21.5, s0_a[1] + bl_ny * 21.5),
        (s0_b[0] + bl_nx * 21.5, s0_b[1] + bl_ny * 21.5),
        s0_b,
        s0_a,
    ]
    # Crisp thin parallel accent line outside bl_strip completing L5's framing lines
    bl_line_p0 = (s0_a[0] + bl_nx * 36.0, s0_a[1] + bl_ny * 36.0)
    bl_line_p1 = (s0_b[0] + bl_nx * 36.0, s0_b[1] + bl_ny * 36.0)

    # Top-right visor blade (exact 45 deg slope -> crosses slide at (1705,0) & (1920,215))
    # Extended cleanly ~165 px past top & right slide edges
    tr_p0 = (1555.0, -150.0)
    tr_p1 = (2090.0, 385.0)
    tr_blade = [tr_p0, (2090.0, -150.0), tr_p1]
    # Complete parallel cobalt rectangular bar (thickness 20.5 px) running cleanly alongside tr_blade
    inv_s2 = 1.0 / math.sqrt(2.0)
    tr_nx, tr_ny = -inv_s2, inv_s2  # unit normal pointing down-left away from tr_blade
    t0_a = (tr_p0[0] + tr_nx * 20.0, tr_p0[1] + tr_ny * 20.0)
    t0_b = (tr_p1[0] + tr_nx * 20.0, tr_p1[1] + tr_ny * 20.0)
    tr_strip = [
        t0_a,
        t0_b,
        (t0_b[0] + tr_nx * 20.5, t0_b[1] + tr_ny * 20.5),
        (t0_a[0] + tr_nx * 20.5, t0_a[1] + tr_ny * 20.5),
    ]
    tr_line_p0 = (t0_a[0] + tr_nx * 35.0, t0_a[1] + tr_ny * 35.0)
    tr_line_p1 = (t0_b[0] + tr_nx * 35.0, t0_b[1] + tr_ny * 35.0)

    for poly_s, off in ((bl_blade, (10, -10)), (tr_blade, (-12, 14))):
        layer.alpha_composite(_soft_shadow_from_poly(poly_s, offset=off, blur_px=16, alpha=0.22, svg=svg, bleed=True))

    draw = ImageDraw.Draw(layer)
    _poly(draw, bl_blade, fill=hex_rgba(ABYSS_INK, 0.96), svg=svg, off_px=off_px)
    _poly(draw, bl_strip, fill=hex_rgba(OCEAN_CYAN, 0.95), svg=svg, off_px=off_px)
    _line(draw, bl_line_p0, bl_line_p1, hex_rgba(OUC_COBALT, 0.55), width=2.0, svg=svg, off_px=off_px)

    _poly(draw, tr_blade, fill=hex_rgba(ABYSS_INK, 0.95), svg=svg, off_px=off_px)
    _poly(draw, tr_strip, fill=hex_rgba(OUC_COBALT, 0.92), svg=svg, off_px=off_px)
    _line(draw, tr_line_p0, tr_line_p1, hex_rgba(OCEAN_CYAN, 0.55), width=2.0, svg=svg, off_px=off_px)

    # Tactical Signal Yellow micro-hazard ticks tucked inside bottom-left foreground visor
    for i in range(4):
        hx = 26 + i * 24
        hy = 1018
        _poly(draw, [(hx, hy), (hx + 12, hy), (hx + 22, hy + 26), (hx + 10, hy + 26)], fill=hex_rgba(SIGNAL_YELLOW, 0.98), svg=svg, off_px=off_px)

    # Viewfinder corner registration brackets framing the 16:9 lens (clean clearance from top-left OUC emblem)
    _line(draw, (34, 32), (84, 32), hex_rgba(ABYSS_INK, 0.85), 2.2, svg=svg, off_px=off_px)
    _line(draw, (34, 32), (34, 82), hex_rgba(ABYSS_INK, 0.85), 2.2, svg=svg, off_px=off_px)
    _line(draw, (34, 32), (60, 32), hex_rgba(SIGNAL_YELLOW, 1.0), 3.2, svg=svg, off_px=off_px)

    _line(draw, (1812, 1038), (1872, 1038), hex_rgba(ABYSS_INK, 0.85), 2.2, svg=svg, off_px=off_px)
    _line(draw, (1872, 984), (1872, 1038), hex_rgba(ABYSS_INK, 0.85), 2.2, svg=svg, off_px=off_px)
    _line(draw, (1844, 1038), (1872, 1038), hex_rgba(OCEAN_CYAN, 1.0), 3.2, svg=svg, off_px=off_px)

    return layer, svg


def render_cover_layers() -> Dict[str, Path]:
    ensure_dirs()

    L0_png, L0_svg = build_L0_perspective_stage()
    L1_png, L1_svg, L4_png, L4_svg = build_rings_L1_and_L4()
    L2_png, L2_svg = build_L2_kinetic_corridor()
    L3_plinth_png, L3_plinth_svg = build_L3_center_plinth()
    L3_dock_png, L3_dock_svg = build_L3_cover_dock()
    L3_photo_png, L3_photo_svg = build_L3_photo_frame()
    L5_png, L5_svg = build_L5_fg_visors_hud()

    # (name, png_image, svg_layer, is_bleed_canvas, tight_crop_bbox)
    layer_specs = [
        ("L0_perspective_stage", L0_png, L0_svg, False, None),
        ("L1_rings_back", L1_png, L1_svg, False, None),
        ("L2_kinetic_corridor", L2_png, L2_svg, True, None),
        ("L3_center_plinth", L3_plinth_png, L3_plinth_svg, False, COVER_PLINTH_BBOX),
        ("L3_cover_dock", L3_dock_png, L3_dock_svg, False, COVER_DOCK_BBOX),
        ("L4_rings_front", L4_png, L4_svg, True, None),
        ("L5_fg_visors_hud", L5_png, L5_svg, True, None),
    ]
    assert tuple(n for n, _, _, _, _ in layer_specs) == COVER_LAYER_ORDER

    valid_layer_stems = set(COVER_LAYER_ORDER)
    for f in LAYERS_COVER_DIR.iterdir():
        if f.is_file() and f.stem not in valid_layer_stems:
            f.unlink()
    for obs in ("cover_bg_L0_L4.png", "cover_bg_L0_L4.svg", "cover_bg_L0_L3.png", "cover_bg_L0_L3.svg", "cover_fg_L4_L5.png", "cover_fg_L4_L5.svg"):
        p_obs = COMPOSITE_DIR / obs
        if p_obs.exists():
            p_obs.unlink()

    saved: Dict[str, Path] = {}
    for name, img, svg_lyr, is_bleed, crop_bbox in layer_specs:
        p_png = LAYERS_COVER_DIR / f"{name}.png"
        p_svg = LAYERS_COVER_DIR / f"{name}.svg"
        if crop_bbox is not None:
            _crop_viewport_to_bbox(img, crop_bbox).save(p_png, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
            p_svg.write_text(_compose_cropped_svg_doc([svg_lyr], crop_bbox), encoding="utf-8")
        else:
            img.save(p_png, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
            p_svg.write_text(_compose_svg_doc([svg_lyr], bleed_px=BLEED_PX if is_bleed else 0), encoding="utf-8")
        saved[f"{name}_png"] = p_png
        saved[f"{name}_svg"] = p_svg

    # Dedicated Slide 2 tight-cropped pure-white Photo Showcase Frame in output/layers/photo/
    p_photo_png = LAYERS_PHOTO_DIR / "L3_photo_frame.png"
    p_photo_svg = LAYERS_PHOTO_DIR / "L3_photo_frame.svg"
    _crop_viewport_to_bbox(L3_photo_png, PHOTO_FRAME_BBOX).save(p_photo_png, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
    p_photo_svg.write_text(_compose_cropped_svg_doc([L3_photo_svg], PHOTO_FRAME_BBOX), encoding="utf-8")
    saved["L3_photo_frame_png"] = p_photo_png
    saved["L3_photo_frame_svg"] = p_photo_svg

    # Composite 1: Locked slide background L0 -> L1_rings_back (exact 1920x1080 viewport)
    bg_comp = L0_png.copy()
    bg_comp.alpha_composite(L1_png)
    bg_png_path = COMPOSITE_DIR / "cover_bg_L0_L1.png"
    bg_svg_path = COMPOSITE_DIR / "cover_bg_L0_L1.svg"
    bg_comp.convert("RGB").save(bg_png_path, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
    bg_svg_path.write_text(_compose_svg_doc([L0_svg, L1_svg], bleed_px=0), encoding="utf-8")
    saved["cover_bg_L0_L1_png"] = bg_png_path
    saved["cover_bg_L0_L1_svg"] = bg_svg_path

    # Composite 2: Full Cover L0..L5 slide-viewport preview (1920x1080)
    full = bg_comp.copy()
    full.alpha_composite(_crop_bleed_to_viewport(L2_png))
    full.alpha_composite(L3_plinth_png)
    full.alpha_composite(L3_dock_png)
    full.alpha_composite(_crop_bleed_to_viewport(L4_png))
    full.alpha_composite(_crop_bleed_to_viewport(L5_png))
    full_png_path = COMPOSITE_DIR / "cover_full_preview.png"
    full_svg_path = COMPOSITE_DIR / "cover_full_preview.svg"
    full.convert("RGB").save(full_png_path, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
    full_svg_path.write_text(
        _compose_svg_doc([L0_svg, L1_svg, L2_svg, L3_plinth_svg, L3_dock_svg, L4_svg, L5_svg], bleed_px=0),
        encoding="utf-8",
    )
    saved["cover_full_preview_png"] = full_png_path
    saved["cover_full_preview_svg"] = full_svg_path

    # Composite 3: Slide 2 Photo Showcase preview (L4_rings_front on top matching PPTX Z-order!)
    photo_full = bg_comp.copy()
    photo_full.alpha_composite(_crop_bleed_to_viewport(L2_png))
    photo_full.alpha_composite(L3_photo_png)
    photo_full.alpha_composite(_crop_bleed_to_viewport(L5_png))
    photo_full.alpha_composite(_crop_bleed_to_viewport(L4_png))
    photo_full_png = COMPOSITE_DIR / "photo_full_preview.png"
    photo_full_svg = COMPOSITE_DIR / "photo_full_preview.svg"
    photo_full.convert("RGB").save(photo_full_png, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
    photo_full_svg.write_text(
        _compose_svg_doc([L0_svg, L1_svg, L2_svg, L3_photo_svg, L5_svg, L4_svg], bleed_px=0),
        encoding="utf-8",
    )
    saved["photo_full_preview_png"] = photo_full_png
    saved["photo_full_preview_svg"] = photo_full_svg

    # Composite 4: Full bleed overview (2560x1720 showing slide frame boundary + complete off-canvas L2/L4/L5!)
    bleed_prev = Image.new("RGBA", (W_BLEED_4K, H_BLEED_4K), hex_rgba("#E8EEF6", 1.0))
    pad = BLEED_PX * S
    bleed_prev.paste(bg_comp, (pad, pad))
    bleed_prev.alpha_composite(L2_png)
    bleed_prev.alpha_composite(L3_plinth_png, dest=(pad, pad))
    bleed_prev.alpha_composite(L3_dock_png, dest=(pad, pad))
    bleed_prev.alpha_composite(L4_png)
    bleed_prev.alpha_composite(L5_png)
    bdraw = ImageDraw.Draw(bleed_prev)
    bdraw.rectangle([pad, pad, pad + W_4K - 1, pad + H_4K - 1], outline=hex_rgba(SIGNAL_YELLOW, 0.85), width=2)
    bleed_prev_path = COMPOSITE_DIR / "cover_bleed_overview.png"
    bleed_prev.convert("RGB").save(bleed_prev_path, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
    saved["cover_bleed_overview_png"] = bleed_prev_path

    return saved


if __name__ == "__main__":
    res = render_cover_layers()
    for k, p in res.items():
        print(f"[ASSET] {k:28s} -> {p.name} ({p.stat().st_size / 1024:.1f} KB)")
