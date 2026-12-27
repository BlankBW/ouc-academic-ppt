"""Clean 2-layer 4K + Pure-Vector SVG Renderer for OUC Kinetic V2 Academic Content Page Template.

Light-theme Morph mirror of Slide 2's bottom transitional bar (L4_divider_status_bar -> L1_content_header_bar):
  - L0_content_white_stage.{png,svg} : 1920x1080 logical (3840x2160 PNG) — 100% pure #FFFFFF academic canvas
                                       (zero footer lines or distractions!)
  - L1_content_header_bar.{png,svg}  : 2560x1720 bleed  (5120x3440 PNG) — cool architectural alabaster (#F2F5FA)
                                       top header bar (y=0..108 px, extending horizontally past slide edges) with
                                       bottom dual-accent hairline (full-width Ocean Cyan #00A8E8 + left Signal Yellow
                                       #F5C400 segment), named !!Bar_Transition_Header in PPTX for smooth Morph!

Also saves composite preview in output/composites/:
  - content_full_preview.{png,svg}
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

from PIL import Image, ImageDraw

from render_cover_layers import (
    SvgLayer,
    _compose_svg_doc,
    _crop_bleed_to_viewport,
    _line,
    _new_layer,
    _poly,
    _soft_shadow_from_poly,
)
from v2_config import (
    ABYSS_INK,
    BLEED_PX,
    COMPOSITE_DIR,
    CONTENT_LAYER_ORDER,
    EXPORT_DPI,
    H_4K,
    LAYERS_CONTENT_DIR,
    LOGICAL_H,
    LOGICAL_W,
    OCEAN_CYAN,
    PAPER_BG,
    PAPER_EDGE,
    SIGNAL_YELLOW,
    SURFACE_WHITE,
    W_4K,
    ensure_dirs,
    hex_rgba,
)

W, H = LOGICAL_W, LOGICAL_H


# ---------------------------------------------------------------------------
# LAYER 0: 100% Pure #FFFFFF Academic Content Canvas (1920x1080, Zero Footer Lines)
# ---------------------------------------------------------------------------
def build_L0_content_white_stage() -> Tuple[Image.Image, SvgLayer]:
    svg = SvgLayer("L0_content_white_stage")
    svg.add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{SURFACE_WHITE}"/>')
    layer = Image.new("RGBA", (W_4K, H_4K), hex_rgba(SURFACE_WHITE, 1.0))
    return layer, svg


# ---------------------------------------------------------------------------
# LAYER 1: Light-Theme Top Header Bar (2560x1720 BLEED, Morph Mirror of Divider L4!)
# ---------------------------------------------------------------------------
def build_L1_content_header_bar() -> Tuple[Image.Image, SvgLayer]:
    off_px = float(BLEED_PX)
    layer = _new_layer(bleed=True)
    svg = SvgLayer("L1_content_header_bar")

    xl, xr = -180.0, 2100.0
    y_top = -4.0     # 4 px top bleed prevents any sub-pixel gap along slide top edge
    y_bot = 108.0    # 108 px = 0.750 in tall clean academic header bar

    header_rect = [(xl, y_top), (xr, y_top), (xr, y_bot), (xl, y_bot)]

    # Very delicate architectural lift shadow separating #F2F5FA paper header from pure #FFFFFF body
    layer.alpha_composite(
        _soft_shadow_from_poly(
            header_rect, offset=(0.0, 3.0), blur_px=6.0, color_hex=ABYSS_INK, alpha=0.055, svg=svg, bleed=True
        )
    )

    draw = ImageDraw.Draw(layer)
    # 1. Cool architectural paper header fill (#F2F5FA — matches Cover's paper tone!)
    _poly(draw, header_rect, fill=hex_rgba(PAPER_BG, 1.0), svg=svg, off_px=off_px)

    # 2. Exact light-theme mirror of Divider L4's dual-accent dividing hairline along header bottom (y = 108 px):
    #    Full-width Ocean Cyan (#00A8E8) + crisp left Signal Yellow (#F5C400) highlight segment!
    _line(draw, (xl, y_bot), (xr, y_bot), hex_rgba(OCEAN_CYAN, 0.94), width=2.4, svg=svg, off_px=off_px)
    _line(draw, (xl, y_bot), (420.0, y_bot), hex_rgba(SIGNAL_YELLOW, 0.98), width=3.4, svg=svg, off_px=off_px)

    return layer, svg


def render_content_layers() -> Dict[str, Path]:
    ensure_dirs()

    L0_png, L0_svg = build_L0_content_white_stage()
    L1_png, L1_svg = build_L1_content_header_bar()

    layer_specs = [
        ("L0_content_white_stage", L0_png, L0_svg, False),
        ("L1_content_header_bar", L1_png, L1_svg, True),
    ]
    assert tuple(n for n, _, _, _ in layer_specs) == CONTENT_LAYER_ORDER

    valid_stems = set(CONTENT_LAYER_ORDER)
    for f in LAYERS_CONTENT_DIR.iterdir():
        if f.is_file() and f.stem not in valid_stems:
            f.unlink()

    saved: Dict[str, Path] = {}
    for name, img, svg_lyr, is_bleed in layer_specs:
        p_png = LAYERS_CONTENT_DIR / f"{name}.png"
        p_svg = LAYERS_CONTENT_DIR / f"{name}.svg"
        img.save(p_png, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
        p_svg.write_text(_compose_svg_doc([svg_lyr], bleed_px=BLEED_PX if is_bleed else 0), encoding="utf-8")
        saved[f"{name}_png"] = p_png
        saved[f"{name}_svg"] = p_svg

    full = L0_png.copy()
    full.alpha_composite(_crop_bleed_to_viewport(L1_png))
    full_png = COMPOSITE_DIR / "content_full_preview.png"
    full_svg = COMPOSITE_DIR / "content_full_preview.svg"
    full.convert("RGB").save(full_png, format="PNG", dpi=(EXPORT_DPI, EXPORT_DPI))
    full_svg.write_text(_compose_svg_doc([L0_svg, L1_svg], bleed_px=0), encoding="utf-8")
    saved["content_full_preview_png"] = full_png
    saved["content_full_preview_svg"] = full_svg

    return saved


if __name__ == "__main__":
    res = render_content_layers()
    for k, p in res.items():
        print(f"[CONTENT] {k:28s} -> {p.name} ({p.stat().st_size / 1024:.1f} KB)")
