"""Design tokens & 3D camera settings for OUC Kinetic V2 (Multi-Layer Architectural ACG Edition).

Strict Restrained 4-Color Palette:
  - PAPER_BG      : #F2F5FA (Cool architectural alabaster)
  - SURFACE_WHITE : #FFFFFF (Floating centered title plinth)
  - ABYSS_INK     : #0B152E (Deep structural navy-black)
  - OUC_COBALT    : #0E4FA8 (OUC heritage cobalt blue)
  - OCEAN_CYAN    : #00A8E8 (Luminous ocean cyan)
  - SIGNAL_YELLOW : #F5C400 (High-visibility tactical marine yellow, strictly <3% area)
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_LOGOS_DIR = ROOT_DIR / "assets" / "logos"
OUTPUT_DIR = ROOT_DIR / "output"
LAYERS_COVER_DIR = OUTPUT_DIR / "layers" / "cover"
LAYERS_PHOTO_DIR = OUTPUT_DIR / "layers" / "photo"
LAYERS_DIVIDER_DIR = OUTPUT_DIR / "layers" / "divider"
LAYERS_CONTENT_DIR = OUTPUT_DIR / "layers" / "content"
LAYERS_ENDING_DIR = OUTPUT_DIR / "layers" / "ending"
COMPOSITE_DIR = OUTPUT_DIR / "composites"
PPTX_DECK_OUT = ROOT_DIR / "OUC_Kinetic_V2.pptx"

# Self-contained pure-vector transparent OUC/FISE SVG logos & PNG fallbacks
LOGO_FISE_BLACK_SVG = ASSETS_LOGOS_DIR / "ouc_fise_logo_black.svg"
LOGO_FISE_BLACK_PNG = ASSETS_LOGOS_DIR / "ouc_fise_logo_black.png"
LOGO_FISE_WHITE_SVG = ASSETS_LOGOS_DIR / "ouc_fise_logo_white.svg"
LOGO_FISE_WHITE_PNG = ASSETS_LOGOS_DIR / "ouc_fise_logo_white.png"
LOGO_OUC_EMBLEM_SVG = ASSETS_LOGOS_DIR / "ouc_university_emblem.svg"
LOGO_OUC_EMBLEM_PNG = ASSETS_LOGOS_DIR / "ouc_university_emblem.png"

# Strict Disciplined Marine-Tactical 4-Color Palette
PAPER_BG = "#F2F5FA"
PAPER_EDGE = "#E4ECF6"
SURFACE_WHITE = "#FFFFFF"
ABYSS_INK = "#0B152E"
DEEP_NAVY = "#11244B"
OUC_COBALT = "#0E4FA8"
COBALT_MID = "#1B6BD1"
OCEAN_CYAN = "#00A8E8"
ICE_CYAN = "#6BD4FA"
SLATE_BLUE = "#4B6282"
GRID_ICE = "#CFDCEB"
SIGNAL_YELLOW = "#F5C400"
YELLOW_BRIGHT = "#FFD83B"

# Canonical strict bottom-to-top 7-layer Z-order for V2 Cover (tight-cropped L3 plinth + independent dock)
COVER_LAYER_ORDER = (
    "L0_perspective_stage",
    "L1_rings_back",
    "L2_kinetic_corridor",
    "L3_center_plinth",
    "L3_cover_dock",
    "L4_rings_front",
    "L5_fg_visors_hud",
)

# Tight-cropped slide-logical bounding boxes (x0, y0, x1, y1) for non-full-viewport architectural cards
# Trims all excess full-slide transparent margin while preserving full soft drop shadows without clipping
COVER_PLINTH_BBOX = (232, 304, 1728, 734)   # 1496 x 430 px (white chamfered card only)
COVER_DOCK_BBOX = (302, 664, 1648, 798)     # 1346 x 134 px (dark telemetry dock only)
PHOTO_FRAME_BBOX = (232, 172, 1728, 992)    # 1496 x 820 px (large pure-white photo card, zero dock)

# Canonical strict bottom-to-top 5-layer Z-order for V2 Section Divider
DIVIDER_LAYER_ORDER = (
    "L0_dark_grid_stage",
    "L1_polarimetry_rings",
    "L2_divider_kinetic_corridor",
    "L3_divider_card",
    "L4_divider_status_bar",
)

# Canonical strict bottom-to-top 2-layer Z-order for V2 Content Template
CONTENT_LAYER_ORDER = (
    "L0_content_white_stage",
    "L1_content_header_bar",
)

# Canonical strict bottom-to-top 4-layer Z-order for V2 Dark-Mode Ending / Q&A
ENDING_LAYER_ORDER = (
    "L0_ending_dark_stage",
    "L1_ending_rings_back",
    "L2_ending_rings_front",
    "L3_ending_fg_hud",
)

# Logical 1920x1080 coordinates rendered natively at 2x = 4K (3840x2160) @ 300 DPI
LOGICAL_W = 1920
LOGICAL_H = 1080
SCALE = 2
W_4K = LOGICAL_W * SCALE  # 3840
H_4K = LOGICAL_H * SCALE  # 2160
EXPORT_DPI = 300

# Unified off-canvas bleed margin (+320 px on every side -> logical 2560x1720 / 5120x3440 @ 2x)
# Keeps L2 ribbons/lines, L4 bottom ring arcs, and L5 corner visor blocks/bars 100% intact beyond slide edges
BLEED_PX = 320
BLEED_W = LOGICAL_W + 2 * BLEED_PX  # 2560
BLEED_H = LOGICAL_H + 2 * BLEED_PX  # 1720
W_BLEED_4K = BLEED_W * SCALE        # 5120
H_BLEED_4K = BLEED_H * SCALE        # 3440

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.500

FONT_CN = "Noto Sans SC"
FONT_EN = "Arial"
FONT_EN_BLACK = "Arial Black"
FONT_MONO = "Source Code Pro"

WIN_FONTS = Path(r"C:\Windows\Fonts")


def hex_rgb(h: str) -> Tuple[int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def hex_rgba(h: str, alpha: float = 1.0) -> Tuple[int, int, int, int]:
    r, g, b = hex_rgb(h)
    a = int(round(max(0.0, min(1.0, alpha)) * 255))
    return (r, g, b, a)


def px_in_x(px: float) -> float:
    return (px / LOGICAL_W) * SLIDE_W_IN


def px_in_y(py: float) -> float:
    return (py / LOGICAL_H) * SLIDE_H_IN


def find_font(role: str) -> Path | None:
    mapping = {
        "display_black": [WIN_FONTS / "ariblk.ttf", WIN_FONTS / "arialbd.ttf"],
        "mono_bold": [WIN_FONTS / "SourceCodePro-Bold.ttf", WIN_FONTS / "consolab.ttf"],
        "cn_bold": [WIN_FONTS / "NotoSansSC-VF.ttf", WIN_FONTS / "msyhbd.ttc"],
    }
    for p in mapping.get(role, []):
        if p.exists():
            return p
    return None


def ensure_dirs() -> None:
    for d in (
        OUTPUT_DIR,
        LAYERS_COVER_DIR,
        LAYERS_PHOTO_DIR,
        LAYERS_DIVIDER_DIR,
        LAYERS_CONTENT_DIR,
        LAYERS_ENDING_DIR,
        COMPOSITE_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)
