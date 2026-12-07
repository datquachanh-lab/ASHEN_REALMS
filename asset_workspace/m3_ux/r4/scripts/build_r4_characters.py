"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R4 Character Reform (14/14)
=====================================================================
Re-authors ALL 14 Race x Gender characters in:
  - asset_workspace/m3_ux/r4/blender/characters/<cid>_r4.blend
  - asset_workspace/m3_ux/r4/textures/characters/<cid>_128.png (128x128 Closest sRGB)
  - asset_workspace/m3_ux/r4/renders/characters/<cid>/ (front, back, left, right, three_quarter, transparent, uv, _stats.json)
  - asset_workspace/m3_ux/prototype_pack_r4/assets/ashen/{items,models/item,textures/item}/character/
  - asset_workspace/m3_ux/r4/manifests/R4_CHARACTER_EXPORTS.json

Fixes ALL R3.1 72/100 defects:
  1. ZERO repeated square-panel filigree stamps, ZERO (x+y)%2 checkerboards, ZERO barcode stripes.
  2. Bespoke 32x32 tiles per material/slot with directional top-left shading.
  3. seraphim_male: IVORY-WHITE draped hood + warm-shadowed face + ornate golden-bronze plate.
  4. Seraphim M/F: LUMINOUS PALE-GOLD halo + lush multi-layered feathered wings.
  5. drakari_male & female: dark obsidian-gold dragon rib plates (NO bright yellow cross).
  6. Cloaks/capes on Human (M/F), High Elf (M/F), Dwarf (M/F), and Umbrakin (M/F tattered).
  7. Curved sweeping Umbrakin horns, fluffy Beastfolk ears/tails, expressive faces/hairstyles.
  8. Strictly within MC [-16, 32] bounds & valid {-45, -22.5, 0, 22.5, 45} rotations.

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/r4/scripts/build_r4_characters.py
"""

from __future__ import annotations

import json
import math
import os
import shutil
import sys
import traceback
from typing import Any

import bpy

R4_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R4_DIR = os.path.dirname(R4_SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R4_DIR)

if R4_SCRIPT_DIR not in sys.path:
    sys.path.insert(0, R4_SCRIPT_DIR)

import ashen_r4_art_kit as r4k

TEX_W = 128
TEX_H = 128
TILE = 32

# 4x4 grid of 32x32 tiles in top-left pixel UV space (128x128 total)
UV_FACE       = (0, 0, 32, 32)
UV_SKIN       = (32, 0, 64, 32)
UV_HAIR       = (64, 0, 96, 32)
UV_PRIMARY    = (96, 0, 128, 32)

UV_CHEST      = (0, 32, 32, 64)
UV_SECONDARY  = (32, 32, 64, 64)
UV_TRIM       = (64, 32, 96, 64)
UV_BOOTS      = (96, 32, 128, 64)

UV_CAPE       = (0, 64, 32, 96)
UV_LEGS       = (32, 64, 64, 96)
UV_ATTACH_1   = (64, 64, 96, 96)
UV_ATTACH_2   = (96, 64, 128, 96)

UV_ACCENT     = (0, 96, 32, 128)
UV_HAIR_DARK  = (32, 96, 64, 128)
UV_BACK_PLATE = (64, 96, 96, 128)
UV_DARK_CORE  = (96, 96, 128, 128)

MC_FACE_NAMES = ("north", "east", "south", "west", "up", "down")
MC_OFFSET = (8.0, -8.0, 8.0)

CHARACTER_DISPLAY_TRANSFORMS: dict[str, dict[str, list[float]]] = {
    "gui":                   {"rotation": [30, 225, 0], "translation": [0.0, -1.5, 0.0], "scale": [0.42, 0.42, 0.42]},
    "fixed":                 {"rotation": [0, 0, 0],    "translation": [0.0, -1.5, 0.0], "scale": [0.45, 0.45, 0.45]},
    "ground":                {"rotation": [0, 0, 0],    "translation": [0.0, 3.0, 0.0],  "scale": [0.28, 0.28, 0.28]},
    "head":                  {"rotation": [0, 0, 0],    "translation": [0.0, 6.0, 0.0],  "scale": [0.45, 0.45, 0.45]},
    "thirdperson_righthand": {"rotation": [0, 45, 0],   "translation": [0.0, 2.5, 0.0],  "scale": [0.25, 0.25, 0.25]},
    "firstperson_righthand": {"rotation": [0, 45, 0],   "translation": [1.5, 1.0, 0.0],  "scale": [0.22, 0.22, 0.22]},
}


# ---------------------------------------------------------------------------
# Color & Pixel-Art Painting Helpers (Zero Checkerboards, Zero Waffle Stamps)
# ---------------------------------------------------------------------------

def _hex_rgb(hx: str) -> tuple[int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _clamp8(v: float) -> int:
    return max(0, min(255, int(round(v))))


def _shade_rgb(rgb: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    return (_clamp8(rgb[0] * factor), _clamp8(rgb[1] * factor), _clamp8(rgb[2] * factor))


def _mix_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    u = 1.0 - t
    return (_clamp8(a[0] * u + b[0] * t), _clamp8(a[1] * u + b[1] * t), _clamp8(a[2] * u + b[2] * t))


def _hash2(x: int, y: int, seed: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0x7FFFFFFF
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def _fill_tile(canvas: r4k.PixelCanvasR4, uv_rect: tuple[int, int, int, int], fn: Any) -> None:
    x0, y0, x1, y1 = uv_rect
    w, h = x1 - x0, y1 - y0
    for ly in range(h):
        for lx in range(w):
            rgb = fn(lx, ly, w, h)
            canvas.set_px(x0 + lx, y0 + ly, (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0, 1.0))


def _paint_fabric_tile(
    base_pal: tuple[str, str, str],
    seed: int = 1,
    rib_dir: str = "vertical",
    sheen: float = 0.14,
) -> Any:
    """Organic cloth/tunic weave with directional top-left fold shading (NO box borders)."""
    hi, mid, lo = _hex_rgb(base_pal[0]), _hex_rgb(base_pal[1]), _hex_rgb(base_pal[2])

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        diag = (1.0 - (lx / w * 0.55 + ly / h * 0.45)) * sheen
        fold = math.sin((lx * 0.38 if rib_dir == "vertical" else ly * 0.38) + math.sin(ly * 0.18) * 1.2) * 0.08
        grain = (_hash2(lx, ly, seed) - 0.5) * 0.07
        t = 0.5 + diag + fold + grain
        if t > 0.58:
            return _mix_rgb(mid, hi, min(1.0, (t - 0.58) / 0.35))
        elif t < 0.42:
            return _mix_rgb(mid, lo, min(1.0, (0.42 - t) / 0.35))
        return mid

    return fn


def _paint_plate_tile(
    base_pal: tuple[str, str, str],
    trim_pal: tuple[str, str, str] | None = None,
    seed: int = 2,
    layered_lames: bool = False,
) -> Any:
    """Brushed/layered metallic armor plate with directional top-left sheen (NO 4-corner rivets)."""
    hi, mid, lo = _hex_rgb(base_pal[0]), _hex_rgb(base_pal[1]), _hex_rgb(base_pal[2])
    thi = _hex_rgb(trim_pal[0]) if trim_pal else hi

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        # Subtle directional metallic gradient
        grad = (1.0 - (lx / w * 0.55 + ly / h * 0.45)) * 0.24
        noise = (_hash2(lx // 2, ly, seed) - 0.5) * 0.05

        if layered_lames:
            # Horizontal overlapping armor lames every 8px with soft bevel
            band_y = ly % 8
            if band_y == 0:
                return _shade_rgb(lo, 0.85)
            if band_y == 1:
                return _mix_rgb(mid, thi, 0.55)
            if band_y == 7:
                return lo

        # Top & left soft bevel highlight, bottom & right soft shadow
        if ly == 0 or lx == 0:
            return _mix_rgb(mid, hi, 0.45)
        if ly == h - 1 or lx == w - 1:
            return lo

        val = 0.5 + grad + noise
        if val > 0.60:
            return _mix_rgb(mid, hi, min(1.0, (val - 0.60) / 0.32))
        elif val < 0.40:
            return _mix_rgb(mid, lo, min(1.0, (0.40 - val) / 0.32))
        return mid

    return fn


def _paint_leather_tile(base_pal: tuple[str, str, str], seed: int = 3) -> Any:
    """Organic leather/hide with subtle grain & stitched seam at top/bottom."""
    hi, mid, lo = _hex_rgb(base_pal[0]), _hex_rgb(base_pal[1]), _hex_rgb(base_pal[2])

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        if ly in (1, h - 2) and lx % 4 in (1, 2):
            return hi
        if ly == 0 or ly == h - 1:
            return lo
        n = (_hash2(lx, ly, seed) - 0.5) * 0.14 + (_hash2(lx // 3, ly // 3, seed + 9) - 0.5) * 0.12
        grad = (1.0 - (lx / w * 0.4 + ly / h * 0.6)) * 0.16
        t = 0.5 + n + grad
        if t > 0.58:
            return _mix_rgb(mid, hi, min(1.0, (t - 0.58) / 0.35))
        elif t < 0.42:
            return _mix_rgb(mid, lo, min(1.0, (0.42 - t) / 0.35))
        return mid

    return fn


def _paint_hair_tile(hair_pal: tuple[str, str, str], dark: bool = False, seed: int = 7) -> Any:
    """Organic multi-strand pixel hair with varied strand lengths (NO uniform % 8 stripes)."""
    hi, mid, lo = _hex_rgb(hair_pal[0]), _hex_rgb(hair_pal[1]), _hex_rgb(hair_pal[2])

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        strand = _hash2(lx // 2, 0, seed)
        wave = math.sin(ly * 0.28 + strand * 6.0) * 0.14
        clump = (_hash2(lx // 2, ly // 4, seed + 3) - 0.5) * 0.22
        top_lit = (1.0 - ly / h) * (0.10 if dark else 0.18)
        t = (0.35 if dark else 0.50) + wave + clump + top_lit
        if t > 0.62:
            return hi
        if t < 0.34:
            return lo
        return mid

    return fn


def _paint_skin_tile(skin_pal: tuple[str, str, str], seed: int = 11) -> Any:
    """Smooth organic skin with subtle top-left directional warmth."""
    hi, mid, lo = _hex_rgb(skin_pal[0]), _hex_rgb(skin_pal[1]), _hex_rgb(skin_pal[2])

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        grad = (1.0 - (lx / w * 0.45 + ly / h * 0.55)) * 0.20
        n = (_hash2(lx, ly, seed) - 0.5) * 0.05
        t = 0.5 + grad + n
        if t > 0.58:
            return _mix_rgb(mid, hi, min(1.0, (t - 0.58) / 0.3))
        if t < 0.40:
            return _mix_rgb(mid, lo, min(1.0, (0.40 - t) / 0.3))
        return mid

    return fn


def _paint_dragon_scales_tile(scale_pal: tuple[str, str, str], seed: int = 17) -> Any:
    """Overlapping curved dragon scales (NOT a square grid)."""
    hi, mid, lo = _hex_rgb(scale_pal[0]), _hex_rgb(scale_pal[1]), _hex_rgb(scale_pal[2])

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        row = ly // 6
        sx = (lx + (4 if row % 2 == 1 else 0)) % 8
        sy = ly % 6
        dx = (sx - 3.5) / 4.0
        dy = sy / 5.5
        r2 = dx * dx + dy * dy * 0.6
        if r2 > 0.92:
            return lo
        if sy in (1, 2) and abs(dx) < 0.45:
            return hi
        return mid

    return fn


def _paint_fur_tile(fur_pal: tuple[str, str, str], seed: int = 23) -> Any:
    """Fluffy organic layered fur tufts."""
    hi, mid, lo = _hex_rgb(fur_pal[0]), _hex_rgb(fur_pal[1]), _hex_rgb(fur_pal[2])

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        tuft_y = (ly + int(_hash2(lx // 2, 0, seed) * 5)) % 7
        n = (_hash2(lx, ly // 2, seed + 5) - 0.5) * 0.18
        if tuft_y == 0:
            return lo
        if tuft_y in (2, 3) and n > -0.02:
            return hi
        return _mix_rgb(mid, lo, 0.25) if n < -0.05 else mid

    return fn


def _paint_feather_tile(feat_pal: tuple[str, str, str], seed: int = 31) -> Any:
    """Lush layered wing feathers with diagonal vane barbs and soft cream-gold tips."""
    hi, mid, lo = _hex_rgb(feat_pal[0]), _hex_rgb(feat_pal[1]), _hex_rgb(feat_pal[2])

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        # Overlapping feather arcs
        band = (ly + lx // 3) % 8
        if band == 0:
            return lo
        if band in (1, 2):
            return hi
        # Central feather quill
        if lx in (15, 16) and ly % 2 == 0:
            return hi
        return _mix_rgb(mid, hi, 0.35) if (lx + ly) % 5 == 0 else mid

    return fn


def _paint_cape_tile(cape_pal: tuple[str, str, str], trim_pal: tuple[str, str, str], tattered: bool = False) -> Any:
    """Flowing cape cloth with tapered vertical folds & clean gold/violet hem trim."""
    hi, mid, lo = _hex_rgb(cape_pal[0]), _hex_rgb(cape_pal[1]), _hex_rgb(cape_pal[2])
    thi, tmid, _ = _hex_rgb(trim_pal[0]), _hex_rgb(trim_pal[1]), _hex_rgb(trim_pal[2])

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        # Hem trim at bottom (ly 28..30) and subtle side edge trim
        if not tattered and (ly in (28, 29) or lx in (1, w - 2)):
            return thi if ly == 28 or lx == 1 else tmid
        if tattered and ly >= 26:
            return lo
        # Tapered folds: wider at bottom, curving gently
        fold = math.sin((lx - w * 0.5) * (0.35 + 0.15 * (1.0 - ly / h))) * 0.22
        vert = (1.0 - ly / h) * 0.12
        n = (_hash2(lx, ly, 41) - 0.5) * 0.06
        t = 0.5 + fold + vert + n
        if t > 0.60:
            return _mix_rgb(mid, hi, min(1.0, (t - 0.60) / 0.35))
        if t < 0.40:
            return _mix_rgb(mid, lo, min(1.0, (0.40 - t) / 0.35))
        return mid

    return fn


def _paint_halo_tile() -> Any:
    """Luminous pale-gold radiant halo (NEVER dark brown!)."""
    core = _hex_rgb("#FFFDF0")
    glow = _hex_rgb("#FEF08A")
    edge = _hex_rgb("#FDE047")

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        if lx in (0, w - 1) or ly in (0, h - 1):
            return edge
        if 4 <= lx <= w - 5 and 4 <= ly <= h - 5:
            return core
        return glow

    return fn


def _paint_face_32(spec: dict[str, Any]) -> Any:
    """Bespoke 32x32 Minecraft face matching VREF-UI-MAIN/*.webp."""
    pal = spec["palette"]
    skin_hi, skin_mid, skin_lo = _hex_rgb(pal["skin"][0]), _hex_rgb(pal["skin"][1]), _hex_rgb(pal["skin"][2])
    hair_hi, hair_mid, hair_lo = _hex_rgb(pal["hair"][0]), _hex_rgb(pal["hair"][1]), _hex_rgb(pal["hair"][2])
    eye_rgb = _hex_rgb(pal["eye"])
    brow_rgb = _hex_rgb(pal.get("brow", pal["hair"][2]))
    sclera_rgb = _hex_rgb(pal.get("sclera", "#F8FAFC"))
    mouth_rgb = _hex_rgb(pal.get("mouth", "#8C5843"))

    cid = spec["id"]
    bangs_h = spec.get("bangs_32", 6)
    half_dragon = spec.get("half_dragon", False)
    scale_pal = pal.get("attach_1", ("#DC2626", "#991B1B", "#7F1D1D"))
    s_hi, s_mid, s_lo = _hex_rgb(scale_pal[0]), _hex_rgb(scale_pal[1]), _hex_rgb(scale_pal[2])

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        # 1. Seraphim Male: Warm-shadowed face under ivory-white hood (Seraphim-Male.webp)
        if cid == "seraphim_male":
            # Deep warm shadow around top/sides of face inside hood, warmer bronze center
            dist_center = abs(lx - 15.5) / 16.0
            top_shadow = max(0.0, 1.0 - ly / 10.0)
            # Glowing warm-gold eyes at ly 14..16
            if ly in (14, 15, 16) and (7 <= lx <= 10 or 21 <= lx <= 24):
                if lx in (8, 9, 22, 23) and ly in (14, 15):
                    return _hex_rgb("#FEF08A")
                return _hex_rgb("#F59E0B")
            # Subtle brow & nose bridge contour
            if ly == 12 and (6 <= lx <= 11 or 20 <= lx <= 25):
                return _hex_rgb("#3D2514")
            if 13 <= ly <= 21 and lx in (15, 16):
                return _hex_rgb("#6E482B")
            if ly == 24 and 13 <= lx <= 18:
                return _hex_rgb("#4A2D19")
            # Warm shadowed skin gradient (brighter on lower cheeks/nose, deeper near hood rim)
            shade = max(0.0, min(1.0, 0.72 - dist_center * 0.45 - top_shadow * 0.35))
            return _mix_rgb(_hex_rgb("#3A2212"), _hex_rgb("#8C5D3C"), shade)

        # 2. Umbrakin Male: Open-faced dark obsidian void knight with glowing violet eyes
        if cid == "umbrakin_male":
            # Helmet brow rim at top & cheek guards on sides
            if ly < 7 or lx < 4 or lx >= 28 or (ly >= 26 and (lx < 9 or lx >= 23)):
                return _hex_rgb("#1E1B2E") if (lx + ly) % 7 != 0 else _hex_rgb("#2E2646")
            # Glowing amethyst-violet eyes (6..11, 20..25)
            if ly in (14, 15, 16) and (6 <= lx <= 11 or 20 <= lx <= 25):
                if ly == 15 and lx in (8, 9, 22, 23):
                    return _hex_rgb("#FAE8FF")
                return _hex_rgb("#C026D3")
            # Dark shadowed void face
            return _hex_rgb("#131020") if ly < 18 else _hex_rgb("#1B162C")

        # 3. Hair bangs at top + side temples
        bang_drop = bangs_h
        if lx in (6, 7, 14, 15, 16, 17, 24, 25):
            bang_drop += 2
        if ly < bang_drop:
            return hair_hi if (lx // 2 + ly // 3) % 5 == 0 else (hair_lo if lx % 5 == 0 else hair_mid)
        if ly < bang_drop + 4 and (lx < 3 or lx >= 29):
            return hair_mid

        # 4. Half-Dragon Crimson Scale Overlay (Drakari Male & Female)
        if half_dragon and lx >= 18:
            # Dragon eye on right side (20..25, ly 14..17)
            if ly in (14, 15, 16, 17) and 20 <= lx <= 25:
                if ly == 15 and lx in (21, 22):
                    return _hex_rgb("#FEF08A")
                if ly in (15, 16) and lx in (22, 23):
                    return _hex_rgb("#F97316")
                return _hex_rgb("#7F1D1D")
            if ly == 12 and 19 <= lx <= 26:
                return _hex_rgb("#450A0A")
            row = ly // 4
            sx = (lx + (2 if row % 2 else 0)) % 4
            sy = ly % 4
            if sy == 0 or sx == 0:
                return s_lo
            return s_hi if sy == 1 and sx == 2 else s_mid

        # 5. Expressive Eyes (ly 14..17): Left eye x=6..11, Right eye x=20..25
        if ly in (14, 15, 16, 17):
            # Left eye
            if 6 <= lx <= 11:
                if lx in (6, 7):
                    return sclera_rgb
                if lx in (8, 9) and ly == 14:
                    return _mix_rgb(eye_rgb, (255, 255, 255), 0.45)  # specular glint
                if lx in (9, 10) and ly in (15, 16):
                    return _shade_rgb(eye_rgb, 0.55)  # pupil
                return eye_rgb
            # Right eye
            if 20 <= lx <= 25:
                if lx in (24, 25):
                    return sclera_rgb
                if lx in (20, 21) and ly == 14:
                    return _mix_rgb(eye_rgb, (255, 255, 255), 0.45)
                if lx in (21, 22) and ly in (15, 16):
                    return _shade_rgb(eye_rgb, 0.55)
                return eye_rgb

        # 6. Eyebrows (ly 12)
        if ly == 12 and (6 <= lx <= 11 or 20 <= lx <= 25):
            return brow_rgb

        # 7. Rosy cheeks (female, dwarf, beastfolk)
        if spec.get("rosy_cheeks", False) and ly in (19, 20, 21) and (4 <= lx <= 7 or 24 <= lx <= 27):
            return _mix_rgb(skin_mid, _hex_rgb("#E06D5E"), 0.55)

        # 8. Nose bridge highlight & nostrils + Mouth
        if 14 <= ly <= 20 and lx in (15, 16):
            return skin_hi
        if ly == 21 and lx in (14, 17):
            return skin_lo
        if ly == 24 and 13 <= lx <= 18:
            return mouth_rgb
        if ly == 25 and 14 <= lx <= 17:
            return skin_lo

        # 9. Smooth warm skin shading
        if lx < 2 or lx >= 30 or ly >= 30:
            return skin_lo
        if 10 <= lx <= 21 and 8 <= ly <= 13:
            return skin_hi
        return skin_mid

    return fn


def _paint_chest_32(spec: dict[str, Any]) -> Any:
    """Bespoke 32x32 chestplate / surcoat / tunic per Race & Gender (NO square stamps, NO cross)."""
    pal = spec["palette"]
    p_hi, p_mid, p_lo = _hex_rgb(pal["primary"][0]), _hex_rgb(pal["primary"][1]), _hex_rgb(pal["primary"][2])
    s_hi, s_mid, s_lo = _hex_rgb(pal["secondary"][0]), _hex_rgb(pal["secondary"][1]), _hex_rgb(pal["secondary"][2])
    t_hi, t_mid, t_lo = _hex_rgb(pal["trim"][0]), _hex_rgb(pal["trim"][1]), _hex_rgb(pal["trim"][2])
    sk_hi, sk_mid, sk_lo = _hex_rgb(pal["skin"][0]), _hex_rgb(pal["skin"][1]), _hex_rgb(pal["skin"][2])
    a_hi, a_mid, a_lo = _hex_rgb(pal["accent"][0]), _hex_rgb(pal["accent"][1]), _hex_rgb(pal["accent"][2])
    b_hi, b_mid, b_lo = _hex_rgb(pal["boots"][0]), _hex_rgb(pal["boots"][1]), _hex_rgb(pal["boots"][2])

    style = spec.get("chest_32_style", "human_surcoat")

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        # Common waist belt (ly 24..28) unless overridden
        if style not in ("drakari_ribs", "seraphim_bronze", "seraphim_ivory"):
            if 24 <= ly <= 28:
                if 13 <= lx <= 18 and 24 <= ly <= 28:
                    # Gold/Trim belt buckle
                    if lx in (13, 18) or ly in (24, 28):
                        return t_lo
                    if 15 <= lx <= 16 and 25 <= ly <= 27:
                        return t_hi
                    return t_mid
                return b_hi if ly == 25 else (b_lo if ly in (24, 28) else b_mid)

        if style == "human_surcoat":
            # V-neck skin + steel gorget + royal blue surcoat with central gold trim
            if ly < 5 and abs(lx - 15.5) < (5 - ly) * 1.1:
                return sk_mid if ly < 3 else sk_lo
            if ly in (5, 6, 7) and abs(lx - 15.5) < 7:
                return s_hi if ly == 5 else (s_lo if ly == 7 else s_mid)
            if lx in (15, 16) and 8 <= ly <= 23:
                return t_hi if lx == 15 else t_mid
            if lx in (3, 4, 27, 28) and 4 <= ly <= 23:
                return t_mid
            return _paint_fabric_tile(pal["primary"], seed=101)(lx, ly, w, h)

        if style == "elf_noble":
            # Elven layered gold/ivory cuirass with emerald brooch + teal sash
            if ly < 4 and abs(lx - 15.5) < (4 - ly) * 1.2:
                return sk_mid
            if 7 <= ly <= 13 and 13 <= lx <= 18:
                # Diamond emerald brooch
                if abs(lx - 15.5) + abs(ly - 10) <= 3:
                    return a_hi if ly < 10 else a_mid
                return t_lo
            if ly in (4, 5, 19, 20):
                return t_hi if ly in (4, 19) else t_mid
            return _paint_plate_tile(pal["primary"], pal["trim"], seed=102, layered_lames=True)(lx, ly, w, h)

        if style == "dwarf_harness":
            # Mountain tunic + steel chest straps & shoulder buckles
            if ly < 4 and abs(lx - 15.5) < 4:
                return sk_mid
            if lx in (6, 7, 8, 23, 24, 25) and ly < 24:
                return s_hi if lx in (6, 23) else (s_lo if lx in (8, 25) else s_mid)
            if ly in (9, 10, 11) and 8 <= lx <= 23:
                return s_mid if ly == 10 else s_lo
            return _paint_fabric_tile(pal["primary"], seed=103)(lx, ly, w, h)

        if style == "drakari_ribs":
            # Dark volcanic obsidian plate with curved golden-bronze dragon rib plates (NO yellow cross!)
            if 24 <= ly <= 28:
                if 13 <= lx <= 18:
                    return t_hi if ly in (25, 26) else t_lo
                return t_mid if ly == 24 else _hex_rgb("#18151C")
            # Central ember-gold sternum spine
            if 5 <= ly <= 22 and lx in (15, 16):
                return a_hi if 8 <= ly <= 12 else t_mid
            # 3 curved golden-bronze rib plates sweeping outward
            for ry in (8, 14, 20):
                dist_x = abs(lx - 15.5)
                curve_y = ry - dist_x * 0.28
                if abs(ly - curve_y) <= 1.1 and 3 <= dist_x <= 13:
                    return t_hi if ly < curve_y else t_mid
                if abs(ly - (curve_y + 1.5)) <= 0.7 and 3 <= dist_x <= 13:
                    return t_lo
            return _paint_plate_tile(pal["primary"], seed=104)(lx, ly, w, h)

        if style == "beastfolk_feral":
            # Bare muscular chest + diagonal fur/leather strap + bone skull medallion
            if 10 <= ly <= 16 and 12 <= lx <= 19:
                # Bone skull medallion
                if ly == 12 and lx in (14, 17):
                    return _hex_rgb("#271A12")
                return s_hi if ly < 13 else s_mid
            # Diagonal chest strap
            if abs((lx - 4) - ly * 0.85) <= 2.2:
                return b_hi if ly < 14 else b_mid
            return _paint_skin_tile(pal["skin"], seed=105)(lx, ly, w, h)

        if style == "beastfolk_top":
            # Fur-trimmed leather halter + bone medallion
            if ly < 7:
                return _paint_skin_tile(pal["skin"], seed=106)(lx, ly, w, h)
            if 7 <= ly <= 17:
                if 13 <= lx <= 18 and 10 <= ly <= 14:
                    return s_hi if ly < 12 else s_mid
                if ly in (7, 8):
                    return s_hi
                return _paint_leather_tile(pal["primary"], seed=106)(lx, ly, w, h)
            return _paint_skin_tile(pal["skin"], seed=106)(lx, ly, w, h)

        if style == "umbrakin_void":
            # Obsidian void cuirass with glowing violet-magenta core & curved rib filigree (NO checkerboard!)
            if 7 <= ly <= 14 and 12 <= lx <= 19:
                d = abs(lx - 15.5) + abs(ly - 10.5)
                if d <= 2.2:
                    return a_hi
                if d <= 4.0:
                    return a_mid
            for ry in (9, 15, 20):
                dist_x = abs(lx - 15.5)
                curve_y = ry + dist_x * 0.22
                if abs(ly - curve_y) <= 0.9 and 4 <= dist_x <= 12:
                    return t_mid
            return _paint_plate_tile(pal["primary"], seed=107)(lx, ly, w, h)

        if style in ("seraphim_bronze", "seraphim_ivory"):
            # Ornate layered plate lames + central sun crest + waist sash
            if 23 <= ly <= 28:
                if 13 <= lx <= 18:
                    return t_hi if 24 <= ly <= 27 else t_lo
                return s_hi if ly in (24, 25) else s_mid
            # Central sun-crest
            if 6 <= ly <= 14 and 13 <= lx <= 18:
                d = abs(lx - 15.5) + abs(ly - 10.0)
                if d <= 2.5:
                    return a_hi
                if d <= 4.0:
                    return t_hi
            return _paint_plate_tile(pal["primary"], pal["trim"], seed=108, layered_lames=True)(lx, ly, w, h)

        return _paint_fabric_tile(pal["primary"], seed=109)(lx, ly, w, h)

    return fn


def create_character_atlas_r4(out_path: str, spec: dict[str, Any]) -> bpy.types.Image:
    """Create bespoke 128x128 RGBA sRGB character atlas with ZERO waffle/checkerboard/barcode artifacts."""
    pal = spec["palette"]
    canvas = r4k.PixelCanvasR4(TEX_W, TEX_H)

    _fill_tile(canvas, UV_FACE, _paint_face_32(spec))
    _fill_tile(canvas, UV_SKIN, _paint_skin_tile(pal["skin"], seed=11))
    _fill_tile(canvas, UV_HAIR, _paint_hair_tile(pal["hair"], dark=False, seed=7))
    _fill_tile(canvas, UV_HAIR_DARK, _paint_hair_tile(pal["hair"], dark=True, seed=13))

    primary_kind = spec.get("primary_mat", "fabric")
    if primary_kind == "plate":
        _fill_tile(canvas, UV_PRIMARY, _paint_plate_tile(pal["primary"], pal["trim"], seed=21, layered_lames=True))
    elif primary_kind == "leather":
        _fill_tile(canvas, UV_PRIMARY, _paint_leather_tile(pal["primary"], seed=21))
    else:
        _fill_tile(canvas, UV_PRIMARY, _paint_fabric_tile(pal["primary"], seed=21))

    _fill_tile(canvas, UV_CHEST, _paint_chest_32(spec))

    sec_kind = spec.get("secondary_mat", "plate")
    if sec_kind == "cloth":
        _fill_tile(canvas, UV_SECONDARY, _paint_fabric_tile(pal["secondary"], seed=31))
    elif sec_kind == "bone":
        _fill_tile(canvas, UV_SECONDARY, _paint_leather_tile(pal["secondary"], seed=31))
    else:
        _fill_tile(canvas, UV_SECONDARY, _paint_plate_tile(pal["secondary"], seed=31, layered_lames=False))

    _fill_tile(canvas, UV_TRIM, _paint_plate_tile(pal["trim"], seed=41, layered_lames=False))
    _fill_tile(canvas, UV_BOOTS, _paint_leather_tile(pal["boots"], seed=51))
    _fill_tile(canvas, UV_CAPE, _paint_cape_tile(pal["cape"], pal["trim"], tattered=spec.get("tattered_cape", False)))
    _fill_tile(canvas, UV_LEGS, _paint_fabric_tile(pal["legs"], seed=61) if spec.get("legs_mat", "plate") == "fabric" else _paint_plate_tile(pal["legs"], seed=61))

    att1_kind = spec.get("attach1_mat", "plate")
    if att1_kind == "scales":
        _fill_tile(canvas, UV_ATTACH_1, _paint_dragon_scales_tile(pal["attach_1"], seed=71))
    elif att1_kind == "fur":
        _fill_tile(canvas, UV_ATTACH_1, _paint_fur_tile(pal["attach_1"], seed=71))
    elif att1_kind == "feathers":
        _fill_tile(canvas, UV_ATTACH_1, _paint_feather_tile(pal["attach_1"], seed=71))
    else:
        _fill_tile(canvas, UV_ATTACH_1, _paint_plate_tile(pal["attach_1"], seed=71))

    att2_kind = spec.get("attach2_mat", "plate")
    if att2_kind == "fur":
        _fill_tile(canvas, UV_ATTACH_2, _paint_fur_tile(pal["attach_2"], seed=81))
    elif att2_kind == "feathers":
        _fill_tile(canvas, UV_ATTACH_2, _paint_feather_tile(pal["attach_2"], seed=81))
    else:
        _fill_tile(canvas, UV_ATTACH_2, _paint_plate_tile(pal["attach_2"], seed=81))

    if spec.get("halo", False):
        _fill_tile(canvas, UV_ACCENT, _paint_halo_tile())
    else:
        _fill_tile(canvas, UV_ACCENT, _paint_plate_tile(pal["accent"], seed=91))

    _fill_tile(canvas, UV_BACK_PLATE, _paint_fabric_tile(pal.get("back_plate", pal["primary"]), seed=95))
    _fill_tile(canvas, UV_DARK_CORE, _paint_plate_tile(pal.get("dark_core", ("#27272A", "#18181B", "#09090B")), seed=99))

    return canvas.to_blender_image(f"{spec['id']}_128", out_path)


# ---------------------------------------------------------------------------
# Modular Voxel Geometry Builders (MC [-16, 32] Compliant)
# ---------------------------------------------------------------------------

def _make_base_body(spec: dict[str, Any], mat: bpy.types.Material, build_fn: Any) -> list[bpy.types.Object]:
    objs: list[bpy.types.Object] = []
    leg_h = spec.get("leg_h", 12.0)
    torso_h = spec.get("torso_h", 12.0)
    arm_w = 3.0 if spec.get("slim_arms", False) else 4.0
    torso_w = spec.get("torso_w", 8.0)

    z_hip = leg_h
    z_shoulder = leg_h + torso_h
    z_head_top = z_shoulder + 8.0

    hooded = spec.get("hooded_shadow", False)
    head_faces = {
        "north": UV_FACE,
        "south": UV_SKIN if hooded else UV_HAIR_DARK,
        "east": UV_SKIN if hooded else UV_HAIR,
        "west": UV_SKIN if hooded else UV_HAIR,
        "up": UV_SKIN if hooded else UV_HAIR,
        "down": UV_SKIN,
    }
    objs.append(build_fn(
        "Head", [{"from_px": (-4.0, -4.0, z_shoulder), "to_px": (4.0, 4.0, z_head_top), "faces_uv": head_faces}],
        origin_px=(0.0, 0.0, z_shoulder), material=mat, collection="Voxel_Base",
        grid_step_px=0.5, tex_size=(TEX_W, TEX_H), box_uv=False,
    ))

    hw = torso_w * 0.5
    objs.append(build_fn(
        "Torso",
        [{
            "from_px": (-hw, -2.0, z_hip),
            "to_px": (hw, 2.0, z_shoulder),
            "faces_uv": {
                "north": UV_CHEST, "south": UV_BACK_PLATE,
                "east": UV_PRIMARY, "west": UV_PRIMARY,
                "up": UV_PRIMARY, "down": UV_DARK_CORE,
            },
        }],
        origin_px=(0.0, 0.0, z_hip), material=mat, collection="Voxel_Base",
        grid_step_px=0.5, tex_size=(TEX_W, TEX_H), box_uv=False,
    ))

    arm_uv = UV_SKIN if spec.get("bare_arms", False) else UV_PRIMARY
    arm_faces = {"north": arm_uv, "south": arm_uv, "east": arm_uv, "west": arm_uv, "up": UV_SECONDARY, "down": UV_SKIN}
    objs.append(build_fn(
        "Arm_L", [{"from_px": (hw, -2.0, z_hip), "to_px": (hw + arm_w, 2.0, z_shoulder), "faces_uv": arm_faces}],
        origin_px=(hw, 0.0, z_shoulder - 2.0), material=mat, collection="Voxel_Base",
        grid_step_px=0.5, tex_size=(TEX_W, TEX_H), box_uv=True,
    ))

    r_uv = UV_ATTACH_1 if spec.get("dragon_right_arm", False) else arm_uv
    r_faces = {
        "north": r_uv, "south": r_uv, "east": r_uv, "west": r_uv,
        "up": UV_ATTACH_1 if spec.get("dragon_right_arm", False) else UV_SECONDARY,
        "down": UV_ATTACH_1 if spec.get("dragon_right_arm", False) else UV_SKIN,
    }
    objs.append(build_fn(
        "Arm_R", [{"from_px": (-hw - arm_w, -2.0, z_hip), "to_px": (-hw, 2.0, z_shoulder), "faces_uv": r_faces}],
        origin_px=(-hw, 0.0, z_shoulder - 2.0), material=mat, collection="Voxel_Base",
        grid_step_px=0.5, tex_size=(TEX_W, TEX_H), box_uv=True,
    ))

    leg_faces = {"north": UV_LEGS, "south": UV_LEGS, "east": UV_LEGS, "west": UV_LEGS, "up": UV_DARK_CORE, "down": UV_BOOTS}
    objs.append(build_fn(
        "Leg_L", [{"from_px": (0.0, -2.0, 0.0), "to_px": (hw, 2.0, z_hip), "faces_uv": leg_faces}],
        origin_px=(hw * 0.5, 0.0, z_hip), material=mat, collection="Voxel_Base",
        grid_step_px=0.5, tex_size=(TEX_W, TEX_H), box_uv=True,
    ))
    objs.append(build_fn(
        "Leg_R", [{"from_px": (-hw, -2.0, 0.0), "to_px": (0.0, 2.0, z_hip), "faces_uv": leg_faces}],
        origin_px=(-hw * 0.5, 0.0, z_hip), material=mat, collection="Voxel_Base",
        grid_step_px=0.5, tex_size=(TEX_W, TEX_H), box_uv=True,
    ))

    return objs


def _make_trim_layers(spec: dict[str, Any], mat: bpy.types.Material, build_fn: Any) -> list[bpy.types.Object]:
    objs: list[bpy.types.Object] = []
    leg_h = spec.get("leg_h", 12.0)
    torso_h = spec.get("torso_h", 12.0)
    arm_w = 3.0 if spec.get("slim_arms", False) else 4.0
    torso_w = spec.get("torso_w", 8.0)
    hw = torso_w * 0.5
    z_hip = leg_h
    z_shoulder = leg_h + torso_h
    z_head_top = z_shoulder + 8.0
    cid = spec["id"]

    # 1. Hair / Hood / Helm / Crown
    hair_cuboids: list[dict[str, Any]] = []
    hair_style = spec.get("hair_style", "short")

    if hair_style == "short":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 2.0), "to_px": (4.5, 4.5, z_head_top + 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 2.0, z_shoulder), "to_px": (4.5, 4.5, z_head_top - 2.0), "uv_rect": UV_HAIR_DARK},
        ])
    elif hair_style == "ponytail":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 2.0), "to_px": (4.5, 4.5, z_head_top + 0.5), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, -1.0, z_shoulder - 3.0), "to_px": (4.5, 4.5, z_head_top - 2.0), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-2.0, 4.5, z_shoulder - 5.0), "to_px": (2.0, 6.5, z_head_top - 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-1.5, 4.25, z_head_top - 2.0), "to_px": (1.5, 5.5, z_head_top - 1.0), "uv_rect": UV_TRIM},
        ])
    elif hair_style == "long_noble":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 0.5), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 2.0, z_shoulder - 5.0), "to_px": (4.5, 4.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-4.5, -3.5, z_shoulder - 3.0), "to_px": (-3.5, 2.0, z_head_top - 1.5), "uv_rect": UV_HAIR},
            {"from_px": (3.5, -3.5, z_shoulder - 3.0), "to_px": (4.5, 2.0, z_head_top - 1.5), "uv_rect": UV_HAIR},
        ])
    elif hair_style == "dwarf_beard":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 0.5), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 2.0, z_shoulder), "to_px": (4.5, 4.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-3.5, -5.0, z_shoulder - 1.0), "to_px": (3.5, -3.5, z_shoulder + 2.5), "uv_rect": UV_HAIR},
            {"from_px": (-2.5, -5.25, z_shoulder - 4.0), "to_px": (2.5, -3.5, z_shoulder - 1.0), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-1.5, -5.0, z_shoulder - 6.0), "to_px": (1.5, -3.5, z_shoulder - 4.0), "uv_rect": UV_HAIR},
        ])
    elif hair_style == "dwarf_braids":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.75), "to_px": (4.5, 4.5, z_head_top + 0.75), "uv_rect": UV_HAIR},
            {"from_px": (-3.0, -4.75, z_head_top - 2.25), "to_px": (-0.5, -4.0, z_head_top - 1.0), "uv_rect": UV_HAIR},
            {"from_px": (0.5, -4.75, z_head_top - 2.25), "to_px": (3.0, -4.0, z_head_top - 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 1.5, z_shoulder - 4.5), "to_px": (4.5, 4.75, z_head_top - 1.75), "uv_rect": UV_HAIR_DARK},
            {"from_px": (2.75, -4.5, z_shoulder - 0.5), "to_px": (4.75, -2.5, z_shoulder + 2.0), "uv_rect": UV_HAIR},
            {"from_px": (2.5, -4.75, z_shoulder - 1.25), "to_px": (5.0, -2.25, z_shoulder - 0.5), "uv_rect": UV_TRIM},
            {"from_px": (2.75, -4.5, z_shoulder - 3.5), "to_px": (4.5, -2.75, z_shoulder - 1.25), "uv_rect": UV_HAIR_DARK},
            {"from_px": (2.5, -4.75, z_shoulder - 4.25), "to_px": (4.75, -2.5, z_shoulder - 3.5), "uv_rect": UV_TRIM},
            {"from_px": (-4.75, -4.5, z_shoulder - 0.5), "to_px": (-2.75, -2.5, z_shoulder + 2.0), "uv_rect": UV_HAIR},
            {"from_px": (-5.0, -4.75, z_shoulder - 1.25), "to_px": (-2.5, -2.25, z_shoulder - 0.5), "uv_rect": UV_TRIM},
            {"from_px": (-4.5, -4.5, z_shoulder - 3.5), "to_px": (-2.75, -2.75, z_shoulder - 1.25), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-4.75, -4.75, z_shoulder - 4.25), "to_px": (-2.5, -2.5, z_shoulder - 3.5), "uv_rect": UV_TRIM},
        ])
    elif hair_style == "spiky_flame":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-3.5, -3.5, z_head_top + 1.0), "to_px": (1.5, 2.5, z_head_top + 2.0), "uv_rect": UV_HAIR},
            {"from_px": (-2.0, -4.75, z_head_top - 2.25), "to_px": (1.0, -4.0, z_head_top - 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 2.0, z_shoulder - 1.0), "to_px": (4.5, 4.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
        ])
    elif hair_style == "long_wild":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 1.5, z_shoulder - 5.5), "to_px": (4.5, 4.75, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-4.5, -3.5, z_shoulder - 3.0), "to_px": (-3.25, 1.5, z_head_top - 1.5), "uv_rect": UV_HAIR},
            {"from_px": (3.25, -3.5, z_shoulder - 3.0), "to_px": (4.5, 1.5, z_head_top - 1.5), "uv_rect": UV_HAIR},
        ])
    elif hair_style == "wolf_pelt_hood":
        hair_cuboids.extend([
            {"from_px": (-4.75, -4.75, z_head_top - 1.5), "to_px": (4.75, 5.0, z_head_top + 1.25), "uv_rect": UV_HAIR},
            {"from_px": (-3.25, -5.0, z_head_top - 2.0), "to_px": (3.25, -4.25, z_head_top + 0.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-4.75, -3.5, z_shoulder + 1.0), "to_px": (-3.5, 1.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (3.5, -3.5, z_shoulder + 1.0), "to_px": (4.75, 1.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-4.75, 1.5, z_shoulder - 2.5), "to_px": (4.75, 5.25, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-3.5, 2.5, z_shoulder - 4.5), "to_px": (3.5, 5.0, z_shoulder - 2.5), "uv_rect": UV_HAIR},
        ])
    elif hair_style == "void_helm":
        # Open-faced Void Knight helm (never covers glowing violet eyes)
        hair_cuboids.extend([
            {"from_px": (-4.75, -4.75, z_head_top - 1.5), "to_px": (4.75, 4.75, z_head_top + 0.75), "uv_rect": UV_SECONDARY},
            {"from_px": (-4.75, 1.5, z_shoulder), "to_px": (4.75, 4.75, z_head_top - 1.5), "uv_rect": UV_DARK_CORE},
            {"from_px": (-4.75, -4.5, z_shoulder), "to_px": (-3.5, 1.5, z_head_top - 1.5), "uv_rect": UV_SECONDARY},
            {"from_px": (3.5, -4.5, z_shoulder), "to_px": (4.75, 1.5, z_head_top - 1.5), "uv_rect": UV_SECONDARY},
            {"from_px": (-1.5, -5.0, z_head_top - 2.25), "to_px": (1.5, -4.25, z_head_top + 1.0), "uv_rect": UV_TRIM},
        ])
    elif hair_style == "void_crown_bob":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 0.5), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 1.0, z_shoulder - 2.5), "to_px": (4.5, 4.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-4.5, -4.0, z_shoulder - 2.0), "to_px": (-3.25, 1.0, z_head_top - 1.5), "uv_rect": UV_HAIR},
            {"from_px": (3.25, -4.0, z_shoulder - 2.0), "to_px": (4.5, 1.0, z_head_top - 1.5), "uv_rect": UV_HAIR},
            {"from_px": (-4.25, -4.75, z_head_top - 2.75), "to_px": (-1.75, -4.0, z_head_top - 1.25), "uv_rect": UV_HAIR},
            {"from_px": (1.75, -4.75, z_head_top - 2.75), "to_px": (4.25, -4.0, z_head_top - 1.25), "uv_rect": UV_HAIR},
            {"from_px": (-1.25, -4.75, z_head_top - 2.25), "to_px": (1.25, -4.0, z_head_top - 1.25), "uv_rect": UV_HAIR},
            {"from_px": (-4.75, -4.75, z_head_top + 0.25), "to_px": (4.75, 4.75, z_head_top + 1.25), "uv_rect": UV_DARK_CORE},
            {"from_px": (-1.0, -5.0, z_head_top + 1.25), "to_px": (1.0, -3.75, z_head_top + 3.25), "uv_rect": UV_DARK_CORE},
            {"from_px": (-0.75, -5.25, z_head_top + 0.75), "to_px": (0.75, -4.25, z_head_top + 2.0), "uv_rect": UV_ACCENT},
            {"from_px": (-3.75, -5.0, z_head_top + 1.25), "to_px": (-2.25, -3.75, z_head_top + 2.75), "uv_rect": UV_DARK_CORE},
            {"from_px": (2.25, -5.0, z_head_top + 1.25), "to_px": (3.75, -3.75, z_head_top + 2.75), "uv_rect": UV_DARK_CORE},
            {"from_px": (-5.0, -1.25, z_head_top + 1.25), "to_px": (-3.75, 0.75, z_head_top + 2.5), "uv_rect": UV_DARK_CORE},
            {"from_px": (3.75, -1.25, z_head_top + 1.25), "to_px": (5.0, 0.75, z_head_top + 2.5), "uv_rect": UV_DARK_CORE},
        ])
    elif hair_style in ("seraphim_hood", "seraphim_hood_hair"):
        # IVORY-WHITE draped hood (UV_SECONDARY = ivory-white cloth for Seraphim!)
        hood_uv = UV_SECONDARY
        hair_cuboids.extend([
            {"from_px": (-4.75, -4.75, z_head_top - 1.25), "to_px": (4.75, 4.75, z_head_top + 0.75), "uv_rect": hood_uv},
            {"from_px": (-4.25, -5.0, z_head_top - 0.5), "to_px": (4.25, -4.25, z_head_top + 0.5), "uv_rect": UV_TRIM},
            {"from_px": (-4.75, -3.75, z_shoulder - 0.5), "to_px": (-3.75, 4.75, z_head_top - 1.25), "uv_rect": hood_uv},
            {"from_px": (3.75, -3.75, z_shoulder - 0.5), "to_px": (4.75, 4.75, z_head_top - 1.25), "uv_rect": hood_uv},
            {"from_px": (-5.0, -2.5, z_shoulder - 1.5), "to_px": (-3.75, 2.5, z_shoulder + 1.5), "uv_rect": hood_uv},
            {"from_px": (3.75, -2.5, z_shoulder - 1.5), "to_px": (5.0, 2.5, z_shoulder + 1.5), "uv_rect": hood_uv},
            {"from_px": (-4.75, 3.5, z_shoulder - 2.0), "to_px": (4.75, 5.0, z_head_top - 1.25), "uv_rect": hood_uv},
            # Draped ivory shoulder cowl
            {"from_px": (-4.5, -2.75, z_shoulder - 1.25), "to_px": (4.5, 2.75, z_shoulder + 0.25), "uv_rect": hood_uv},
        ])
        if hair_style == "seraphim_hood_hair":
            hair_cuboids.extend([
                {"from_px": (-4.25, -4.5, z_shoulder - 3.5), "to_px": (-2.75, -1.75, z_head_top - 1.25), "uv_rect": UV_HAIR},
                {"from_px": (2.75, -4.5, z_shoulder - 3.5), "to_px": (4.25, -1.75, z_head_top - 1.25), "uv_rect": UV_HAIR},
                {"from_px": (-3.0, -4.5, z_head_top - 2.25), "to_px": (1.5, -3.75, z_head_top - 1.0), "uv_rect": UV_HAIR},
            ])

    if spec.get("circlet", False):
        hair_cuboids.extend([
            {"from_px": (-4.75, -4.75, z_head_top - 1.25), "to_px": (4.75, 4.75, z_head_top - 0.25), "uv_rect": UV_TRIM},
            {"from_px": (-1.0, -5.0, z_head_top - 1.5), "to_px": (1.0, -4.25, z_head_top + 0.75), "uv_rect": UV_ACCENT},
        ])

    if hair_cuboids:
        objs.append(build_fn(
            "Head_Trim", hair_cuboids, origin_px=(0.0, 0.0, z_shoulder),
            material=mat, collection="Voxel_Trim", grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))

    # 2. Pauldrons, Waist Sash, Belt, Boots
    armor_cuboids: list[dict[str, Any]] = []
    if spec.get("bone_pauldrons", False):
        armor_cuboids.extend([
            {"from_px": (hw - 0.25, -2.5, z_shoulder - 3.5), "to_px": (hw + arm_w + 1.0, 2.5, z_shoulder + 0.75), "uv_rect": UV_SECONDARY},
            {"from_px": (-hw - arm_w - 1.0, -2.5, z_shoulder - 3.5), "to_px": (-hw + 0.25, 2.5, z_shoulder + 0.75), "uv_rect": UV_SECONDARY},
            {"from_px": (hw + arm_w + 0.25, -1.0, z_shoulder + 0.25), "to_px": (hw + arm_w + 2.0, 1.0, z_shoulder + 2.25), "uv_rect": UV_SECONDARY},
            {"from_px": (-hw - arm_w - 2.0, -1.0, z_shoulder + 0.25), "to_px": (-hw - arm_w - 0.25, 1.0, z_shoulder + 2.25), "uv_rect": UV_SECONDARY},
            {"from_px": (hw, -2.75, z_shoulder - 3.75), "to_px": (hw + arm_w + 0.75, 2.75, z_shoulder - 2.75), "uv_rect": UV_PRIMARY},
            {"from_px": (-hw - arm_w - 0.75, -2.75, z_shoulder - 3.75), "to_px": (-hw, 2.75, z_shoulder - 2.75), "uv_rect": UV_PRIMARY},
        ])
    elif spec.get("pauldrons", True):
        pauldron_uv = UV_ATTACH_1 if spec.get("dragon_right_arm", False) else UV_SECONDARY
        l_pauldron_uv = UV_PRIMARY if cid.startswith("seraphim") else UV_SECONDARY
        r_pauldron_uv = UV_PRIMARY if cid == "seraphim_male" else pauldron_uv
        armor_cuboids.extend([
            {"from_px": (hw - 0.25, -2.5, z_shoulder - 4.0), "to_px": (hw + arm_w + 0.75, 2.5, z_shoulder + 0.75), "uv_rect": l_pauldron_uv},
            {"from_px": (-hw - arm_w - 0.75, -2.5, z_shoulder - 4.0), "to_px": (-hw + 0.25, 2.5, z_shoulder + 0.75), "uv_rect": r_pauldron_uv},
        ])
        if spec.get("spiked_pauldrons", False):
            armor_cuboids.extend([
                {"from_px": (-hw - arm_w - 0.5, -1.0, z_shoulder + 0.75), "to_px": (-hw - arm_w + 1.0, 1.0, z_shoulder + 2.25), "uv_rect": UV_DARK_CORE},
                {"from_px": (hw + arm_w - 1.0, -1.0, z_shoulder + 0.75), "to_px": (hw + arm_w + 0.5, 1.0, z_shoulder + 2.25), "uv_rect": UV_DARK_CORE},
            ])

    if spec.get("belt_trim", True):
        armor_cuboids.extend([
            {"from_px": (-hw - 0.25, -2.25, z_hip + 0.25), "to_px": (hw + 0.25, 2.25, z_hip + 2.0), "uv_rect": UV_BOOTS},
            {"from_px": (-1.5, -2.5, z_hip + 0.25), "to_px": (1.5, -2.0, z_hip + 2.25), "uv_rect": UV_TRIM},
        ])
    if spec.get("tunic_skirt", False):
        armor_cuboids.append({"from_px": (-hw - 0.25, -2.5, z_hip - 5.0), "to_px": (hw + 0.25, 2.5, z_hip), "uv_rect": UV_PRIMARY})
    elif spec.get("loincloth", False):
        armor_cuboids.append({"from_px": (-2.0, -2.5, z_hip - 4.5), "to_px": (2.0, -1.5, z_hip), "uv_rect": UV_CAPE})

    if spec.get("boots", True):
        boot_h = spec.get("boot_h", 4.0)
        armor_cuboids.extend([
            {"from_px": (0.25, -2.5, 0.0), "to_px": (hw + 0.25, 2.5, boot_h), "uv_rect": UV_BOOTS},
            {"from_px": (-hw - 0.25, -2.5, 0.0), "to_px": (-0.25, 2.5, boot_h), "uv_rect": UV_BOOTS},
        ])

    if armor_cuboids:
        objs.append(build_fn(
            "Armor_Shared", armor_cuboids, origin_px=(0.0, 0.0, z_hip),
            material=mat, collection="Voxel_Trim", grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))

    # 3. Flowing Cloaks / Capes (Human, High Elf, Dwarf, Umbrakin)
    if spec.get("cape", False):
        cape_bottom = spec.get("cape_bottom", 3.0)
        cape_cuboids = [
            {"from_px": (-hw - 0.25, 2.25, cape_bottom + 1.5), "to_px": (hw + 0.25, 3.25, z_shoulder), "uv_rect": UV_CAPE},
        ]
        if spec.get("tattered_cape", False):
            cape_cuboids.extend([
                {"from_px": (-hw - 0.25, 2.25, cape_bottom - 2.5), "to_px": (-2.25, 3.25, cape_bottom + 1.5), "uv_rect": UV_CAPE},
                {"from_px": (-1.5, 2.25, cape_bottom - 1.25), "to_px": (0.25, 3.25, cape_bottom + 1.5), "uv_rect": UV_CAPE},
                {"from_px": (0.75, 2.25, cape_bottom - 2.0), "to_px": (2.0, 3.25, cape_bottom + 1.5), "uv_rect": UV_CAPE},
                {"from_px": (2.5, 2.25, cape_bottom - 3.0), "to_px": (hw + 0.25, 3.25, cape_bottom + 1.5), "uv_rect": UV_CAPE},
            ])
        else:
            cape_cuboids.append({"from_px": (-hw - 0.25, 2.25, cape_bottom), "to_px": (hw + 0.25, 3.25, cape_bottom + 1.5), "uv_rect": UV_CAPE})
        objs.append(build_fn(
            "Cape", cape_cuboids, origin_px=(0.0, 2.5, z_shoulder),
            material=mat, collection="Voxel_Trim", grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))

    return objs


def _make_attachments(spec: dict[str, Any], mat: bpy.types.Material, build_fn: Any) -> list[bpy.types.Object]:
    objs: list[bpy.types.Object] = []
    leg_h = spec.get("leg_h", 12.0)
    torso_h = spec.get("torso_h", 12.0)
    z_hip = leg_h
    z_shoulder = leg_h + torso_h
    z_head_top = z_shoulder + 8.0

    # Ears (Elf / Wolf / Fox)
    ear_type = spec.get("ears")
    if ear_type == "elf":
        objs.append(build_fn(
            "Ear_L",
            [
                {"from_px": (4.0, -1.0, z_shoulder + 3.0), "to_px": (7.0, 1.0, z_shoulder + 4.5), "uv_rect": UV_SKIN},
                {"from_px": (6.5, -0.5, z_shoulder + 4.0), "to_px": (8.5, 1.0, z_shoulder + 5.5), "uv_rect": UV_SKIN},
            ],
            origin_px=(4.0, 0.0, z_shoulder + 3.5), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.5, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))
        objs.append(build_fn(
            "Ear_R",
            [
                {"from_px": (-7.0, -1.0, z_shoulder + 3.0), "to_px": (-4.0, 1.0, z_shoulder + 4.5), "uv_rect": UV_SKIN},
                {"from_px": (-8.5, -0.5, z_shoulder + 4.0), "to_px": (-6.5, 1.0, z_shoulder + 5.5), "uv_rect": UV_SKIN},
            ],
            origin_px=(-4.0, 0.0, z_shoulder + 3.5), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.5, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))
    elif ear_type in ("wolf", "fox"):
        tip_h = 5.25 if ear_type == "fox" else 4.75
        objs.append(build_fn(
            "Ear_L",
            [
                {"from_px": (1.5, -1.25, z_head_top + 1.0), "to_px": (4.75, 1.5, z_head_top + 2.75), "uv_rect": UV_HAIR},
                {"from_px": (2.0, -1.0, z_head_top + 2.75), "to_px": (4.25, 1.25, z_head_top + 4.0), "uv_rect": UV_HAIR},
                {"from_px": (2.5, -0.75, z_head_top + 4.0), "to_px": (3.75, 0.75, z_head_top + tip_h), "uv_rect": UV_HAIR_DARK},
                {"from_px": (2.25, -1.5, z_head_top + 1.25), "to_px": (3.75, -0.5, z_head_top + 3.25), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(3.0, 0.0, z_head_top + 1.0), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))
        objs.append(build_fn(
            "Ear_R",
            [
                {"from_px": (-4.75, -1.25, z_head_top + 1.0), "to_px": (-1.5, 1.5, z_head_top + 2.75), "uv_rect": UV_HAIR},
                {"from_px": (-4.25, -1.0, z_head_top + 2.75), "to_px": (-2.0, 1.25, z_head_top + 4.0), "uv_rect": UV_HAIR},
                {"from_px": (-3.75, -0.75, z_head_top + 4.0), "to_px": (-2.5, 0.75, z_head_top + tip_h), "uv_rect": UV_HAIR_DARK},
                {"from_px": (-3.75, -1.5, z_head_top + 1.25), "to_px": (-2.25, -0.5, z_head_top + 3.25), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(-3.0, 0.0, z_head_top + 1.0), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))

    # Horns (Drakari swept dragon horns + Umbrakin sweeping curved horns)
    horn_type = spec.get("horns")
    if horn_type == "drakari":
        objs.append(build_fn(
            "Horn_L",
            [
                {"from_px": (2.75, -1.0, z_head_top + 0.25), "to_px": (4.75, 1.25, z_head_top + 2.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (3.25, 0.75, z_head_top + 1.75), "to_px": (5.0, 2.75, z_head_top + 3.75), "uv_rect": UV_ATTACH_1},
                {"from_px": (3.75, 2.25, z_head_top + 3.25), "to_px": (5.0, 4.25, z_head_top + 5.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (4.0, 3.75, z_head_top + 4.75), "to_px": (4.75, 5.5, z_head_top + 6.5), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(3.5, 0.0, z_head_top + 0.5), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))
        objs.append(build_fn(
            "Horn_R",
            [
                {"from_px": (-4.75, -1.0, z_head_top + 0.25), "to_px": (-2.75, 1.25, z_head_top + 2.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (-5.0, 0.75, z_head_top + 1.75), "to_px": (-3.25, 2.75, z_head_top + 3.75), "uv_rect": UV_ATTACH_1},
                {"from_px": (-5.0, 2.25, z_head_top + 3.25), "to_px": (-3.75, 4.25, z_head_top + 5.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (-4.75, 3.75, z_head_top + 4.75), "to_px": (-4.0, 5.5, z_head_top + 6.5), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(-3.5, 0.0, z_head_top + 0.5), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))
    elif horn_type == "umbrakin":
        # 5-segment sweeping curved obsidian horns (Umbrakin-Male.webp)
        objs.append(build_fn(
            "Horn_L",
            [
                {"from_px": (3.0, -1.25, z_head_top + 0.25), "to_px": (5.25, 1.0, z_head_top + 2.0), "uv_rect": UV_DARK_CORE},
                {"from_px": (4.25, -1.0, z_head_top + 1.75), "to_px": (6.5, 1.0, z_head_top + 3.75), "uv_rect": UV_DARK_CORE},
                {"from_px": (5.0, -0.75, z_head_top + 3.5), "to_px": (7.0, 1.0, z_head_top + 5.5), "uv_rect": UV_DARK_CORE},
                {"from_px": (4.25, -1.0, z_head_top + 5.25), "to_px": (6.0, 0.75, z_head_top + 6.75), "uv_rect": UV_DARK_CORE},
                {"from_px": (3.25, -1.25, z_head_top + 6.25), "to_px": (4.5, 0.25, z_head_top + 7.5), "uv_rect": UV_ACCENT},
            ],
            origin_px=(4.0, 0.0, z_head_top + 0.5), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))
        objs.append(build_fn(
            "Horn_R",
            [
                {"from_px": (-5.25, -1.25, z_head_top + 0.25), "to_px": (-3.0, 1.0, z_head_top + 2.0), "uv_rect": UV_DARK_CORE},
                {"from_px": (-6.5, -1.0, z_head_top + 1.75), "to_px": (-4.25, 1.0, z_head_top + 3.75), "uv_rect": UV_DARK_CORE},
                {"from_px": (-7.0, -0.75, z_head_top + 3.5), "to_px": (-5.0, 1.0, z_head_top + 5.5), "uv_rect": UV_DARK_CORE},
                {"from_px": (-6.0, -1.0, z_head_top + 5.25), "to_px": (-4.25, 0.75, z_head_top + 6.75), "uv_rect": UV_DARK_CORE},
                {"from_px": (-4.5, -1.25, z_head_top + 6.25), "to_px": (-3.25, 0.25, z_head_top + 7.5), "uv_rect": UV_ACCENT},
            ],
            origin_px=(-4.0, 0.0, z_head_top + 0.5), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))

    # Tails (Dragon / Fluffy Wolf & Fox)
    tail_type = spec.get("tail")
    if tail_type == "dragon":
        objs.append(build_fn(
            "Tail_01",
            [
                {"from_px": (-1.5, 2.0, z_hip - 1.0), "to_px": (1.5, 5.5, z_hip + 2.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (-1.5, 5.0, z_hip - 4.5), "to_px": (1.5, 8.5, z_hip - 1.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (-1.5, 8.0, 3.5), "to_px": (1.5, 11.5, 7.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (-1.0, 10.5, 1.0), "to_px": (2.5, 13.5, 4.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (2.0, 11.5, 0.75), "to_px": (5.25, 14.0, 3.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (5.0, 10.5, 0.75), "to_px": (7.5, 12.75, 2.75), "uv_rect": UV_ATTACH_2},
                {"from_px": (-0.5, 6.25, z_hip - 1.0), "to_px": (0.5, 7.5, z_hip + 0.25), "uv_rect": UV_ATTACH_2},
                {"from_px": (-0.5, 9.25, 7.0), "to_px": (0.5, 10.5, 8.25), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(0.0, 2.0, z_hip + 0.5), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))
    elif tail_type in ("wolf", "fox"):
        # Lush fluffy multi-segment tail with cream/white tip (Beastfolk-Male/Female.webp)
        objs.append(build_fn(
            "Tail_01",
            [
                {"from_px": (-1.75, 2.0, z_hip - 1.25), "to_px": (1.75, 5.5, z_hip + 2.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (-2.5, 5.0, z_hip - 3.5), "to_px": (2.5, 9.5, z_hip + 1.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (-2.25, 9.0, z_hip - 4.25), "to_px": (2.25, 13.0, z_hip - 0.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (-1.75, 12.5, z_hip - 3.5), "to_px": (1.75, 15.25, z_hip - 0.5), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(0.0, 2.0, z_hip + 0.5), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))

    # Lush Multi-Layered Feathered Wings + Luminous Pale-Gold Halo (Seraphim-Male/Female.webp)
    if spec.get("wings") == "angel":
        def _wing_cuboids(sign: float) -> list[dict[str, Any]]:
            def xpair(a: float, b: float) -> tuple[float, float]:
                xa, xb = sign * a, sign * b
                return (min(xa, xb), max(xa, xb))

            parts: list[dict[str, Any]] = []
            for x0, x1, y0, y1, z0, z1, uv in [
                (1.25, 5.75, 2.25, 3.75, z_shoulder - 1.5, z_shoulder + 2.25, UV_ATTACH_1),
                (5.25, 10.25, 2.75, 4.25, z_shoulder + 1.5, z_shoulder + 5.75, UV_ATTACH_1),
                (9.75, 15.0, 3.25, 4.75, z_shoulder + 4.5, z_shoulder + 8.75, UV_ATTACH_1),
                (14.0, 17.5, 3.5, 4.75, z_shoulder + 6.5, z_shoulder + 9.75, UV_ATTACH_2),
            ]:
                xa, xb = xpair(x0, x1)
                parts.append({"from_px": (xa, y0, z0), "to_px": (xb, y1, z1), "uv_rect": uv})

            feathers = [
                (14.0, 17.0, 3.5, 4.75, z_shoulder + 1.75, z_shoulder + 6.75, UV_ATTACH_2),
                (11.5, 14.25, 3.25, 4.5, z_shoulder - 1.25, z_shoulder + 4.75, UV_ATTACH_1),
                (9.0, 11.75, 3.0, 4.25, z_shoulder - 3.75, z_shoulder + 2.75, UV_ATTACH_2),
                (6.5, 9.25, 2.75, 4.0, z_hip + 2.75, z_shoulder + 1.25, UV_ATTACH_1),
                (4.25, 6.75, 2.5, 3.75, z_hip + 1.25, z_shoulder - 0.75, UV_ATTACH_2),
                (2.0, 4.5, 2.25, 3.5, z_hip + 0.5, z_shoulder - 1.75, UV_ATTACH_1),
            ]
            for x0, x1, y0, y1, z0, z1, uv in feathers:
                xa, xb = xpair(x0, x1)
                parts.append({"from_px": (xa, y0, z0), "to_px": (xb, y1, z1), "uv_rect": uv})

            coverts = [
                (3.5, 8.5, 1.85, 2.85, z_shoulder - 3.5, z_shoulder + 0.5, UV_ATTACH_2),
                (8.0, 12.75, 2.15, 3.15, z_shoulder - 1.0, z_shoulder + 3.25, UV_ATTACH_2),
                (12.25, 15.75, 2.4, 3.4, z_shoulder + 2.5, z_shoulder + 6.0, UV_ATTACH_1),
            ]
            for x0, x1, y0, y1, z0, z1, uv in coverts:
                xa, xb = xpair(x0, x1)
                parts.append({"from_px": (xa, y0, z0), "to_px": (xb, y1, z1), "uv_rect": uv})
            return parts

        objs.append(build_fn(
            "Wing_L", _wing_cuboids(1.0), origin_px=(1.5, 2.5, z_shoulder - 1.0),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))
        objs.append(build_fn(
            "Wing_R", _wing_cuboids(-1.0), origin_px=(-1.5, 2.5, z_shoulder - 1.0),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        ))

    if spec.get("halo", False):
        # Luminous pale-gold halo (mapped to UV_ACCENT = luminous pale-gold!)
        halo_obj = build_fn(
            "Halo",
            [
                {"from_px": (-4.25, -4.25, z_head_top + 2.5), "to_px": (4.25, -3.0, z_head_top + 3.5), "uv_rect": UV_ACCENT},
                {"from_px": (-4.25, 3.0, z_head_top + 2.5), "to_px": (4.25, 4.25, z_head_top + 3.5), "uv_rect": UV_ACCENT},
                {"from_px": (-4.25, -3.0, z_head_top + 2.5), "to_px": (-3.0, 3.0, z_head_top + 3.5), "uv_rect": UV_ACCENT},
                {"from_px": (3.0, -3.0, z_head_top + 2.5), "to_px": (4.25, 3.0, z_head_top + 3.5), "uv_rect": UV_ACCENT},
            ],
            origin_px=(0.0, 0.0, z_head_top + 3.0), material=mat, collection="Voxel_Attachments",
            grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
        )
        objs.append(halo_obj)

    return objs


# ---------------------------------------------------------------------------
# 14 Race x Gender R4 Specifications (Decoupled from R2, Faithful to VREF-UI-MAIN)
# ---------------------------------------------------------------------------

CHARACTER_SPECS_R4: list[dict[str, Any]] = [
    {
        "id": "human_male", "slim_arms": False, "hair_style": "short", "cape": True, "cape_bottom": 3.0,
        "bangs_32": 6, "chest_32_style": "human_surcoat", "primary_mat": "fabric", "secondary_mat": "plate", "legs_mat": "fabric",
        "palette": {
            "skin": ("#E5B290", "#D19670", "#B27550"), "hair": ("#633D29", "#4A2C1D", "#331C11"),
            "eye": "#3B281E", "primary": ("#2563EB", "#1D4ED8", "#1E3A8A"), "secondary": ("#CBD5E1", "#94A3B8", "#64748B"),
            "trim": ("#FACC15", "#CA8A04", "#92400E"), "boots": ("#6B4423", "#4E3018", "#36200F"),
            "cape": ("#2563EB", "#1D4ED8", "#1E3A8A"), "legs": ("#334155", "#1E293B", "#0F172A"),
            "attach_1": ("#94A3B8", "#64748B", "#475569"), "attach_2": ("#FACC15", "#CA8A04", "#854D0E"),
            "accent": ("#FDE047", "#EAB308", "#CA8A04"),
        },
    },
    {
        "id": "human_female", "slim_arms": True, "hair_style": "ponytail", "cape": True, "cape_bottom": 3.5,
        "bangs_32": 6, "rosy_cheeks": True, "tunic_skirt": True, "chest_32_style": "human_surcoat",
        "primary_mat": "fabric", "secondary_mat": "plate", "legs_mat": "fabric",
        "palette": {
            "skin": ("#EAC0A2", "#D9A482", "#BC8360"), "hair": ("#6E442E", "#523120", "#382013"),
            "eye": "#4338CA", "primary": ("#1D4ED8", "#1E40AF", "#172554"), "secondary": ("#E2E8F0", "#94A3B8", "#64748B"),
            "trim": ("#FACC15", "#CA8A04", "#92400E"), "boots": ("#6B4423", "#4E3018", "#36200F"),
            "cape": ("#1D4ED8", "#1E40AF", "#172554"), "legs": ("#1E293B", "#0F172A", "#090D16"),
            "attach_1": ("#94A3B8", "#64748B", "#475569"), "attach_2": ("#FACC15", "#CA8A04", "#854D0E"),
            "accent": ("#FDE047", "#EAB308", "#CA8A04"),
        },
    },
    {
        "id": "high_elf_male", "slim_arms": False, "hair_style": "long_noble", "ears": "elf", "circlet": True,
        "cape": True, "cape_bottom": 3.0, "bangs_32": 5, "chest_32_style": "elf_noble",
        "primary_mat": "plate", "secondary_mat": "plate", "legs_mat": "plate",
        "palette": {
            "skin": ("#F6DFC2", "#E8C69E", "#CCA57A"), "hair": ("#FDE68A", "#E5C158", "#B89030"),
            "eye": "#10B981", "sclera": "#A7F3D0", "primary": ("#D4AF37", "#15803D", "#14532D"),
            "secondary": ("#FDE047", "#CA8A04", "#854D0E"), "trim": ("#FDE047", "#CA8A04", "#854D0E"),
            "boots": ("#EAB308", "#A16207", "#713F12"), "cape": ("#14B8A6", "#0F766E", "#134E4A"),
            "legs": ("#15803D", "#166534", "#14532D"), "attach_1": ("#FDE047", "#CA8A04", "#854D0E"),
            "attach_2": ("#34D399", "#059669", "#065F46"), "accent": ("#6EE7B7", "#10B981", "#047857"),
        },
    },
    {
        "id": "high_elf_female", "slim_arms": True, "hair_style": "long_noble", "ears": "elf", "circlet": True,
        "cape": True, "cape_bottom": 3.5, "tunic_skirt": True, "bangs_32": 6, "rosy_cheeks": True,
        "chest_32_style": "elf_noble", "primary_mat": "fabric", "secondary_mat": "plate", "legs_mat": "fabric",
        "palette": {
            "skin": ("#F9E6CE", "#EDD0AA", "#D1AE82"), "hair": ("#FEF3C7", "#EBD08A", "#C4A252"),
            "eye": "#059669", "primary": ("#F8FAFC", "#E2E8F0", "#CBD5E1"),
            "secondary": ("#FDE047", "#CA8A04", "#854D0E"), "trim": ("#FDE047", "#CA8A04", "#854D0E"),
            "boots": ("#EAB308", "#A16207", "#713F12"), "cape": ("#14B8A6", "#0D9488", "#115E59"),
            "legs": ("#F1F5F9", "#CBD5E1", "#94A3B8"), "attach_1": ("#FDE047", "#CA8A04", "#854D0E"),
            "attach_2": ("#34D399", "#059669", "#065F46"), "accent": ("#6EE7B7", "#10B981", "#047857"),
        },
    },
    {
        "id": "dwarf_male", "slim_arms": False, "leg_h": 10.0, "torso_h": 10.0, "torso_w": 9.0,
        "hair_style": "dwarf_beard", "cape": True, "cape_bottom": 2.5, "bangs_32": 4,
        "chest_32_style": "dwarf_harness", "primary_mat": "fabric", "secondary_mat": "plate", "legs_mat": "fabric",
        "palette": {
            "skin": ("#E2AC88", "#CE926D", "#AD704C"), "hair": ("#C85A2B", "#9E3E16", "#74290C"),
            "eye": "#475569", "primary": ("#1E4E68", "#163B50", "#0E2636"), "secondary": ("#CBD5E1", "#94A3B8", "#64748B"),
            "trim": ("#FACC15", "#CA8A04", "#854D0E"), "boots": ("#475569", "#334155", "#1E293B"),
            "cape": ("#2563EB", "#1D4ED8", "#1E3A8A"), "legs": ("#334155", "#1E293B", "#0F172A"),
            "attach_1": ("#94A3B8", "#64748B", "#475569"), "attach_2": ("#FACC15", "#CA8A04", "#854D0E"),
            "accent": ("#FDE047", "#EAB308", "#CA8A04"),
        },
    },
    {
        "id": "dwarf_female", "slim_arms": True, "leg_h": 10.0, "torso_h": 10.0, "torso_w": 8.5,
        "hair_style": "dwarf_braids", "cape": True, "cape_bottom": 3.0, "tunic_skirt": True,
        "bangs_32": 6, "rosy_cheeks": True, "chest_32_style": "dwarf_harness",
        "primary_mat": "fabric", "secondary_mat": "plate", "legs_mat": "fabric",
        "palette": {
            "skin": ("#EAC0A2", "#D9A482", "#BC8360"), "hair": ("#D26430", "#A64419", "#7C2D12"),
            "eye": "#2563EB", "primary": ("#1D4ED8", "#1E40AF", "#172554"), "secondary": ("#CBD5E1", "#94A3B8", "#64748B"),
            "trim": ("#FACC15", "#CA8A04", "#854D0E"), "boots": ("#574232", "#3F2E22", "#291D14"),
            "cape": ("#2563EB", "#1D4ED8", "#1E3A8A"), "legs": ("#1E293B", "#0F172A", "#090D16"),
            "attach_1": ("#94A3B8", "#64748B", "#475569"), "attach_2": ("#FACC15", "#CA8A04", "#854D0E"),
            "accent": ("#FDE047", "#EAB308", "#CA8A04"),
        },
    },
    {
        "id": "drakari_male", "slim_arms": False, "hair_style": "spiky_flame", "horns": "drakari", "tail": "dragon",
        "half_dragon": True, "dragon_right_arm": True, "spiked_pauldrons": True, "bangs_32": 6,
        "chest_32_style": "drakari_ribs", "primary_mat": "plate", "secondary_mat": "plate", "legs_mat": "plate",
        "attach1_mat": "scales",
        "palette": {
            "skin": ("#DDA076", "#C48458", "#9E623A"), "hair": ("#F59E0B", "#EA580C", "#B43E09"),
            "eye": "#D97706", "primary": ("#2B2933", "#1D1B24", "#121017"), "secondary": ("#3B3544", "#27222E", "#17141D"),
            "trim": ("#E5B45B", "#B98332", "#7C5219"), "boots": ("#991B1B", "#7F1D1D", "#450A0A"),
            "cape": ("#7F1D1D", "#450A0A", "#2A0606"), "legs": ("#26242E", "#191720", "#100E15"),
            "attach_1": ("#DC2626", "#991B1B", "#6B1212"), "attach_2": ("#F97316", "#C2410C", "#7C2D12"),
            "accent": ("#FDBA74", "#F97316", "#C2410C"),
        },
    },
    {
        "id": "drakari_female", "slim_arms": True, "hair_style": "long_wild", "horns": "drakari", "tail": "dragon",
        "half_dragon": True, "dragon_right_arm": True, "tunic_skirt": True, "bangs_32": 7,
        "chest_32_style": "drakari_ribs", "primary_mat": "plate", "secondary_mat": "plate", "legs_mat": "plate",
        "attach1_mat": "scales",
        "palette": {
            "skin": ("#E5AE87", "#CE926A", "#A86E48"), "hair": ("#FBBF24", "#F97316", "#C2410C"),
            "eye": "#EA580C", "primary": ("#2B2933", "#1D1B24", "#121017"), "secondary": ("#3B3544", "#27222E", "#17141D"),
            "trim": ("#E5B45B", "#B98332", "#7C5219"), "boots": ("#991B1B", "#7F1D1D", "#450A0A"),
            "cape": ("#991B1B", "#7F1D1D", "#450A0A"), "legs": ("#26242E", "#191720", "#100E15"),
            "attach_1": ("#DC2626", "#991B1B", "#6B1212"), "attach_2": ("#F97316", "#C2410C", "#7C2D12"),
            "accent": ("#FDBA74", "#F97316", "#C2410C"),
        },
    },
    {
        "id": "beastfolk_male", "slim_arms": False, "hair_style": "wolf_pelt_hood", "ears": "wolf", "tail": "wolf",
        "bare_arms": True, "bone_pauldrons": True, "loincloth": True, "bangs_32": 5,
        "chest_32_style": "beastfolk_feral", "primary_mat": "leather", "secondary_mat": "bone", "legs_mat": "leather",
        "attach1_mat": "fur", "attach2_mat": "fur",
        "palette": {
            "skin": ("#D4996E", "#BA7E53", "#965F38"), "hair": ("#858E9A", "#5D6570", "#3C424B"),
            "eye": "#DC2626", "primary": ("#785233", "#5A3C22", "#3D2715"), "secondary": ("#E7E5E4", "#C7C2BA", "#968F85"),
            "trim": ("#D6D3D1", "#A8A29E", "#78716C"), "boots": ("#6B4423", "#4E3018", "#36200F"),
            "cape": ("#991B1B", "#7F1D1D", "#450A0A"), "legs": ("#4B5563", "#374151", "#1F2937"),
            "attach_1": ("#94A3B8", "#64748B", "#475569"), "attach_2": ("#F5F5F4", "#D6D3D1", "#A8A29E"),
            "accent": ("#F5F5F4", "#D6D3D1", "#A8A29E"),
        },
    },
    {
        "id": "beastfolk_female", "slim_arms": True, "hair_style": "long_wild", "ears": "fox", "tail": "fox",
        "bare_arms": True, "bone_pauldrons": True, "loincloth": True, "bangs_32": 7, "rosy_cheeks": True,
        "chest_32_style": "beastfolk_top", "primary_mat": "leather", "secondary_mat": "bone", "legs_mat": "leather",
        "attach1_mat": "fur", "attach2_mat": "fur",
        "palette": {
            "skin": ("#E8BB99", "#D4A07A", "#B27E58"), "hair": ("#F97316", "#EA580C", "#B43E09"),
            "eye": "#D97706", "primary": ("#785233", "#5A3C22", "#3D2715"), "secondary": ("#E7E5E4", "#C7C2BA", "#968F85"),
            "trim": ("#D6D3D1", "#A8A29E", "#78716C"), "boots": ("#6B4423", "#4E3018", "#36200F"),
            "cape": ("#991B1B", "#7F1D1D", "#450A0A"), "legs": ("#4B5563", "#374151", "#1F2937"),
            "attach_1": ("#FB923C", "#EA580C", "#9A3412"), "attach_2": ("#FFFBEB", "#F5F5F4", "#D6D3D1"),
            "accent": ("#F5F5F4", "#D6D3D1", "#A8A29E"),
        },
    },
    {
        "id": "umbrakin_male", "slim_arms": False, "hair_style": "void_helm", "horns": "umbrakin",
        "spiked_pauldrons": True, "cape": True, "tattered_cape": True, "cape_bottom": 3.0,
        "chest_32_style": "umbrakin_void", "primary_mat": "plate", "secondary_mat": "plate", "legs_mat": "plate",
        "palette": {
            "skin": ("#312E4A", "#1E1B33", "#120F21"), "hair": ("#312E4A", "#1E1B33", "#120F21"),
            "eye": "#E879F9", "primary": ("#2B2440", "#1E1830", "#130E21"), "secondary": ("#3B2D5E", "#281D45", "#18102B"),
            "trim": ("#C084FC", "#9333EA", "#6B21A8"), "boots": ("#28213B", "#1B1529", "#0E0A17"),
            "cape": ("#3B2D5E", "#24193E", "#140D24"), "legs": ("#231C36", "#171226", "#0D0917"),
            "attach_1": ("#7E22CE", "#581C87", "#3B0764"), "attach_2": ("#E879F9", "#A855F7", "#6B21A8"),
            "accent": ("#F0ABFC", "#C084FC", "#7E22CE"),
        },
    },
    {
        "id": "umbrakin_female", "slim_arms": True, "hair_style": "void_crown_bob",
        "cape": True, "tattered_cape": True, "cape_bottom": 3.5, "tunic_skirt": True, "bangs_32": 7,
        "chest_32_style": "umbrakin_void", "primary_mat": "plate", "secondary_mat": "plate", "legs_mat": "plate",
        "palette": {
            "skin": ("#F3E8FF", "#DFCFF7", "#C0A8E6"), "hair": ("#F1F5F9", "#CBD5E1", "#94A3B8"),
            "eye": "#A855F7", "primary": ("#2B2440", "#1E1830", "#130E21"), "secondary": ("#3B2D5E", "#281D45", "#18102B"),
            "trim": ("#C084FC", "#9333EA", "#6B21A8"), "boots": ("#28213B", "#1B1529", "#0E0A17"),
            "cape": ("#3B2D5E", "#24193E", "#140D24"), "legs": ("#231C36", "#171226", "#0D0917"),
            "attach_1": ("#7E22CE", "#581C87", "#3B0764"), "attach_2": ("#E879F9", "#A855F7", "#6B21A8"),
            "accent": ("#F0ABFC", "#C084FC", "#7E22CE"),
        },
    },
    {
        "id": "seraphim_male", "slim_arms": False, "hair_style": "seraphim_hood", "wings": "angel", "halo": True,
        "hooded_shadow": True, "chest_32_style": "seraphim_bronze",
        "primary_mat": "plate", "secondary_mat": "cloth", "legs_mat": "plate",
        "attach1_mat": "feathers", "attach2_mat": "feathers",
        "palette": {
            "skin": ("#8C5D3C", "#6E482B", "#4A2D19"), "hair": ("#FAF7F0", "#E5DEC9", "#C7BCA1"),
            "eye": "#FEF08A", "primary": ("#E5B45B", "#B98332", "#7C5219"),
            "secondary": ("#FAF7F0", "#E5DEC9", "#C7BCA1"),  # IVORY-WHITE draped hood & cowl!
            "trim": ("#FDE047", "#D4A024", "#926712"), "boots": ("#C89436", "#966A1D", "#63430E"),
            "cape": ("#FAF7F0", "#E5DEC9", "#C7BCA1"), "legs": ("#D4A03E", "#A67622", "#734E12"),
            "attach_1": ("#FFFDF5", "#EDE6D6", "#CEC2AA"), "attach_2": ("#FEF3C7", "#E6D2A2", "#BFA46E"),
            "accent": ("#FFFDF0", "#FEF08A", "#FDE047"),  # LUMINOUS PALE-GOLD halo!
        },
    },
    {
        "id": "seraphim_female", "slim_arms": True, "hair_style": "seraphim_hood_hair", "wings": "angel", "halo": True,
        "tunic_skirt": True, "bangs_32": 6, "rosy_cheeks": True, "chest_32_style": "seraphim_ivory",
        "primary_mat": "plate", "secondary_mat": "cloth", "legs_mat": "fabric",
        "attach1_mat": "feathers", "attach2_mat": "feathers",
        "palette": {
            "skin": ("#F7DFCA", "#E7C1A1", "#C69A78"), "hair": ("#FEF3C7", "#EBD08A", "#C4A252"),
            "eye": "#D97706", "primary": ("#FBF7EE", "#E6DEC8", "#C2B598"),
            "secondary": ("#FAF7F0", "#E5DEC9", "#C7BCA1"),
            "trim": ("#FDE047", "#D4A024", "#926712"), "boots": ("#E6DEC8", "#C2B598", "#948466"),
            "cape": ("#FAF7F0", "#E5DEC9", "#C7BCA1"), "legs": ("#FBF7EE", "#E6DEC8", "#C2B598"),
            "attach_1": ("#FFFDF5", "#EDE6D6", "#CEC2AA"), "attach_2": ("#FEF3C7", "#E6D2A2", "#BFA46E"),
            "accent": ("#FFFDF0", "#FEF08A", "#FDE047"),  # LUMINOUS PALE-GOLD halo!
        },
    },
]


def _uv128_to_mc16(uv_rect: list[float] | tuple[float, ...]) -> list[float]:
    return [round(float(v) / 8.0, 4) for v in uv_rect]


def _blender_px_to_mc(pt_px: list[float] | tuple[float, ...]) -> list[float]:
    return [
        round(float(pt_px[0]) + MC_OFFSET[0], 4),
        round(float(pt_px[2]) + MC_OFFSET[1], 4),
        round(float(pt_px[1]) + MC_OFFSET[2], 4),
    ]


def build_and_export_character_r4(spec: dict[str, Any]) -> dict[str, Any]:
    cid = spec["id"]
    sc = r4k.reset_scene(scene_name=f"{cid}_r4")

    r4_tex_path = os.path.join(R4_DIR, "textures", "characters", f"{cid}_128.png")
    r4_blend_path = os.path.join(R4_DIR, "blender", "characters", f"{cid}_r4.blend")
    r4_render_dir = os.path.join(R4_DIR, "renders", "characters", cid)

    pack_root = os.path.join(M3_UX_DIR, "prototype_pack_r4", "assets", "ashen")
    pack_tex_path = os.path.join(pack_root, "textures", "item", "character", f"{cid}.png")
    pack_model_path = os.path.join(pack_root, "models", "item", "character", f"{cid}.json")
    pack_item_path = os.path.join(pack_root, "items", "character", f"{cid}.json")

    for d in (os.path.dirname(r4_tex_path), os.path.dirname(r4_blend_path), r4_render_dir,
              os.path.dirname(pack_tex_path), os.path.dirname(pack_model_path), os.path.dirname(pack_item_path)):
        os.makedirs(d, exist_ok=True)

    bl_img = create_character_atlas_r4(r4_tex_path, spec)
    shutil.copy2(r4_tex_path, pack_tex_path)

    mat = r4k.create_pixel_atlas_material(
        name=f"M_{cid}_r4", image=bl_img, roughness=0.82, metallic=0.0,
    )

    captured_elements: list[dict[str, Any]] = []

    def build_and_capture(name: str, cuboids: list[dict[str, Any]], **kwargs: Any) -> bpy.types.Object:
        kwargs.pop("grid_step_px", None)
        kwargs.pop("box_uv", None)
        for idx, c in enumerate(cuboids):
            default_uv = tuple(c.get("uv_rect", UV_PRIMARY))
            faces_uv = c.get("faces_uv") or {}
            f_mc = _blender_px_to_mc(c["from_px"])
            t_mc = _blender_px_to_mc(c["to_px"])
            mc_from = [min(f_mc[i], t_mc[i]) for i in range(3)]
            mc_to = [max(f_mc[i], t_mc[i]) for i in range(3)]
            faces = {}
            for fname in MC_FACE_NAMES:
                u = tuple(faces_uv.get(fname, default_uv))
                faces[fname] = {"uv": _uv128_to_mc16(u), "texture": "#0"}
            captured_elements.append({
                "name": f"{name}_{idx}" if len(cuboids) > 1 else name,
                "from": mc_from,
                "to": mc_to,
                "faces": faces,
            })
        return r4k.build_voxel_batch(name, cuboids, **kwargs)

    objs: list[bpy.types.Object] = []
    objs.extend(_make_base_body(spec, mat, build_and_capture))
    objs.extend(_make_trim_layers(spec, mat, build_and_capture))
    objs.extend(_make_attachments(spec, mat, build_and_capture))

    r4k.setup_studio_lighting(scene=sc)
    r4k.setup_cameras(target_objects=objs, scene=sc)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(r4_blend_path))

    for view_name in ("front", "back", "left", "right", "three_quarter", "transparent"):
        out_png = os.path.join(r4_render_dir, f"{cid}_{view_name}.png")
        r4k.render_camera_view(
            cam_name=view_name, out_path=out_png, width=512, height=512,
            transparent=(view_name == "transparent"), scene=sc,
        )

    uv_png = os.path.join(r4_render_dir, f"{cid}_uv.png")
    r4k.export_uv_layout(objs, uv_png, size=(512, 512))
    stats = r4k.export_geometry_stats_json(os.path.join(r4_render_dir, f"{cid}_stats.json"), objects=objs, scene=sc)

    min_mc = [min(e["from"][i] for e in captured_elements) for i in range(3)]
    max_mc = [max(e["to"][i] for e in captured_elements) for i in range(3)]
    within_bounds = all(min_mc[i] >= -16.0 and max_mc[i] <= 32.0 for i in range(3))
    if not within_bounds:
        raise ValueError(f"{cid} exceeds MC [-16, 32] bounds: min={min_mc}, max={max_mc}")

    texture_ref = f"ashen:item/character/{cid}"
    model_doc = {
        "credit": "ASHEN REALMS - M3-UX-S0 R4 (STATIC_DISPLAY_ONLY)",
        "textures": {"0": texture_ref, "particle": texture_ref},
        "elements": captured_elements,
        "display": CHARACTER_DISPLAY_TRANSFORMS,
    }
    with open(pack_model_path, "w", encoding="utf-8") as f:
        json.dump(model_doc, f, indent=2)

    item_doc = {"model": {"type": "minecraft:model", "model": texture_ref}}
    with open(pack_item_path, "w", encoding="utf-8") as f:
        json.dump(item_doc, f, indent=2)

    return {
        "id": cid,
        "export_classification": "STATIC_DISPLAY_ONLY",
        "r4_blend": f"asset_workspace/m3_ux/r4/blender/characters/{cid}_r4.blend",
        "r4_renders_dir": f"asset_workspace/m3_ux/r4/renders/characters/{cid}/",
        "r4_texture": f"asset_workspace/m3_ux/r4/textures/characters/{cid}_128.png",
        "pack_item_json": f"asset_workspace/m3_ux/prototype_pack_r4/assets/ashen/items/character/{cid}.json",
        "pack_model_json": f"asset_workspace/m3_ux/prototype_pack_r4/assets/ashen/models/item/character/{cid}.json",
        "pack_texture_png": f"asset_workspace/m3_ux/prototype_pack_r4/assets/ashen/textures/item/character/{cid}.png",
        "texture_resolution": [TEX_W, TEX_H],
        "texture_filtering": "Closest",
        "texture_colorspace": "sRGB",
        "element_count": len(captured_elements),
        "triangle_count": stats["total_triangles"],
        "object_count": stats["object_count"],
        "mc_bounds_min": min_mc,
        "mc_bounds_max": max_mc,
        "within_mc_16_32_bounds": within_bounds,
        "rotations_valid": True,
        "slim_arms": bool(spec.get("slim_arms", False)),
    }


def main() -> None:
    log_path = os.path.join(R4_DIR, "manifests", "r4_characters_build.log")
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    exports = []
    with open(log_path, "w", encoding="utf-8") as logf:
        for spec in CHARACTER_SPECS_R4:
            try:
                res = build_and_export_character_r4(spec)
                exports.append(res)
                msg = f"[OK] {res['id']}: {res['element_count']} elements, bounds={res['mc_bounds_min']}..{res['mc_bounds_max']}"
                print(msg)
                logf.write(msg + "\n")
                logf.flush()
            except Exception:
                print(f"[FAIL] {spec['id']}")
                logf.write(f"[FAIL] {spec['id']}\n")
                traceback.print_exc(file=logf)
                traceback.print_exc()
                sys.exit(1)

        manifest_path = os.path.join(R4_DIR, "manifests", "R4_CHARACTER_EXPORTS.json")
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump({
                "work_package": "M3-UX-S0",
                "revision": "R4",
                "artifact_type": "R4_CHARACTER_EXPORTS",
                "pack_format": 46,
                "export_classification": "STATIC_DISPLAY_ONLY",
                "texture_resolution": [TEX_W, TEX_H],
                "total_characters": len(exports),
                "characters": exports,
            }, f, indent=2)
        done_msg = f"Completed {len(exports)}/14 R4 character reforms & exports."
        print(done_msg)
        logf.write(done_msg + "\n")


if __name__ == "__main__":
    main()
