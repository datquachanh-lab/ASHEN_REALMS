"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R3.1 High-Craft Character Upgrader
============================================================================
Upgrades ALL 14 character models into:
  - asset_workspace/m3_ux/r3/blender/characters/<cid>_r3_1.blend
  - asset_workspace/m3_ux/r3/textures/characters_r3_1/<cid>.png (128x128 Closest sRGB)
  - asset_workspace/m3_ux/r3/renders/characters_r3_1/<cid>/ (7 views + _stats.json)
  - asset_workspace/m3_ux/prototype_pack_r3_hotfix_01/ (copying validated R3 weapons/armor/skills
    from prototype_pack_r3/ and replacing character/ with R3.1 STATIC_DISPLAY_ONLY exports)
  - asset_workspace/m3_ux/r3/manifests/R3_1_CHARACTER_EXPORTS.json

Never overwrites _r1, _r2, or _r3 .blend files, originals/, or src/.

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/r3/scripts/build_r3_1_characters.py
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

R3_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R3_DIR = os.path.dirname(R3_SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R3_DIR)
R2_SCRIPT_DIR = os.path.join(M3_UX_DIR, "scripts")

for p in (R3_SCRIPT_DIR, R2_SCRIPT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import ashen_blender_kit as abk
import build_domain_b_characters_r2 as r2

TEX_W = 128
TEX_H = 128
TILE = 32

# 4x4 grid of 32x32 tiles in top-left pixel UV space (128x128 total)
UV128_FACE = (0, 0, 32, 32)
UV128_SKIN = (32, 0, 64, 32)
UV128_HAIR = (64, 0, 96, 32)
UV128_PRIMARY = (96, 0, 128, 32)

UV128_CHEST = (0, 32, 32, 64)
UV128_SECONDARY = (32, 32, 64, 64)
UV128_TRIM = (64, 32, 96, 64)
UV128_BOOTS = (96, 32, 128, 64)

UV128_CAPE = (0, 64, 32, 96)
UV128_LEGS = (32, 64, 64, 96)
UV128_ATTACH_1 = (64, 64, 96, 96)
UV128_ATTACH_2 = (96, 64, 128, 96)

UV128_ACCENT = (0, 96, 32, 128)
UV128_HAIR_DARK = (32, 96, 64, 128)
UV128_BACK_PLATE = (64, 96, 96, 128)
UV128_DARK_CORE = (96, 96, 128, 128)

UV64_TO_UV128 = {
    r2.UV_FACE: UV128_FACE,
    r2.UV_SKIN: UV128_SKIN,
    r2.UV_HAIR: UV128_HAIR,
    r2.UV_PRIMARY: UV128_PRIMARY,
    r2.UV_CHEST: UV128_CHEST,
    r2.UV_SECONDARY: UV128_SECONDARY,
    r2.UV_TRIM: UV128_TRIM,
    r2.UV_BOOTS: UV128_BOOTS,
    r2.UV_CAPE: UV128_CAPE,
    r2.UV_LEGS: UV128_LEGS,
    r2.UV_ATTACH_1: UV128_ATTACH_1,
    r2.UV_ATTACH_2: UV128_ATTACH_2,
    r2.UV_ACCENT: UV128_ACCENT,
    r2.UV_HAIR_DARK: UV128_HAIR_DARK,
    r2.UV_BACK_PLATE: UV128_BACK_PLATE,
    r2.UV_DARK_CORE: UV128_DARK_CORE,
}

MC_FACE_NAMES = ("north", "east", "south", "west", "up", "down")
MC_OFFSET = (8.0, -8.0, 8.0)

CHARACTER_DISPLAY_TRANSFORMS: dict[str, dict[str, list[float]]] = {
    "gui": {
        "rotation": [30, 225, 0],
        "translation": [0.0, -1.5, 0.0],
        "scale": [0.42, 0.42, 0.42],
    },
    "fixed": {
        "rotation": [0, 0, 0],
        "translation": [0.0, -1.5, 0.0],
        "scale": [0.45, 0.45, 0.45],
    },
    "ground": {
        "rotation": [0, 0, 0],
        "translation": [0.0, 3.0, 0.0],
        "scale": [0.28, 0.28, 0.28],
    },
    "head": {
        "rotation": [0, 0, 0],
        "translation": [0.0, 6.0, 0.0],
        "scale": [0.45, 0.45, 0.45],
    },
    "thirdperson_righthand": {
        "rotation": [0, 45, 0],
        "translation": [0.0, 2.5, 0.0],
        "scale": [0.25, 0.25, 0.25],
    },
    "firstperson_righthand": {
        "rotation": [0, 45, 0],
        "translation": [1.5, 1.0, 0.0],
        "scale": [0.22, 0.22, 0.22],
    },
}


# ---------------------------------------------------------------------------
# Color Utilities
# ---------------------------------------------------------------------------

def _hex_to_rgb(hx: str) -> tuple[int, int, int]:
    h = hx.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02X}{max(0, min(255, g)):02X}{max(0, min(255, b)):02X}"


def _mix(hx_a: str, hx_b: str, t: float) -> str:
    ra, ga, ba = _hex_to_rgb(hx_a)
    rb, gb, bb = _hex_to_rgb(hx_b)
    return _rgb_to_hex(
        int(round(ra + (rb - ra) * t)),
        int(round(ga + (gb - ga) * t)),
        int(round(ba + (bb - ba) * t)),
    )


def _shade_color(hx: str, factor: float) -> str:
    r, g, b = _hex_to_rgb(hx)
    if factor >= 1.0:
        t = min(1.0, factor - 1.0)
        return _rgb_to_hex(
            int(round(r + (255 - r) * t)),
            int(round(g + (255 - g) * t)),
            int(round(b + (255 - b) * t)),
        )
    return _rgb_to_hex(int(round(r * factor)), int(round(g * factor)), int(round(b * factor)))


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


# ---------------------------------------------------------------------------
# High-Craft 32x32 Pixel-Art Tile Painters (128x128 Atlas)
# ---------------------------------------------------------------------------

def _paint_skin_tile(lx: int, ly: int, skin: tuple[str, ...]) -> str:
    hi, mid, lo = skin[0], skin[1], skin[-1]
    deep = _shade_color(lo, 0.85)
    # Soft ambient occlusion near edges + subtle pixel grain
    if lx in (0, 31) or ly in (0, 31):
        return deep
    if lx in (1, 30) or ly in (1, 30):
        return lo
    if 6 <= lx <= 25 and 5 <= ly <= 22:
        h = _hash2(lx, ly, 11)
        if h < 28:
            return hi
        if h > 235:
            return _mix(mid, lo, 0.4)
        return _mix(hi, mid, 0.35) if (lx + ly) % 7 == 0 else mid
    return lo if _hash2(lx, ly, 12) < 40 else mid


def _paint_hair_tile(lx: int, ly: int, hair: tuple[str, ...], dark: bool = False, braided: bool = False) -> str:
    hi, mid, lo = hair[0], hair[1], hair[-1]
    deep = _shade_color(lo, 0.72)
    if dark:
        hi, mid, lo = _mix(mid, lo, 0.35), lo, deep

    if braided:
        # Interlocking chevron braid pattern
        band = (ly // 4) % 2
        cx = 15.5 + (2.0 if band == 0 else -2.0)
        dist = abs(lx - cx)
        if (ly % 4) == 0:
            return deep
        if dist < 3.5:
            return hi if (ly % 4) == 1 else mid
        if dist < 7.0:
            return mid if (lx + ly) % 3 != 0 else lo
        return lo if lx % 4 != 0 else deep

    # Rich multi-tone vertical & slightly wavy pixel hair strands
    wave = int(round(math.sin(ly * 0.35 + (lx // 4) * 0.9) * 0.8))
    sx = (lx + wave) % 8
    h = _hash2(lx, ly, 23)
    if sx in (1, 2) and (ly % 9) not in (0, 8):
        return hi if h > 50 else mid
    if sx in (4, 5) and (ly % 7) == 0:
        return deep
    if sx in (0, 6):
        return lo
    if ly < 3 or ly > 29:
        return lo
    return _mix(hi, mid, 0.45) if h < 45 else mid


def _paint_face_tile(lx: int, ly: int, spec: dict[str, Any]) -> str:
    pal = spec["palette"]
    skin = pal["skin"]
    hair = pal["hair"]
    eye = pal["eye"]
    brow = pal.get("brow", hair[1])
    sclera = pal.get("sclera", "#F8FAFC")
    mouth = pal.get("mouth", "#8C5843")
    cid = spec["id"]

    # 1. Seraphim Male: Warm-shadowed hood over warm-toned face + glowing golden eyes
    # Matches VREF-UI-MAIN/Seraphim-Male.webp (warm brown shadow under ivory hood, NOT flat black!)
    if cid == "seraphim_male":
        # Top & side hood shadow rim
        if ly < 5 or lx < 3 or lx > 28:
            return _mix("#4A3520", "#2E1F12", 0.55) if (lx + ly) % 3 == 0 else "#3D2B19"
        # Deep warm shadow upper face
        if ly < 11:
            base = _mix("#6B4B2E", "#4A3520", 0.5)
        elif ly < 22:
            base = _mix("#8C623E", "#5C3E24", 0.45)
        else:
            base = _mix("#7A5334", "#4A3520", 0.5)
        # Glowing golden-amber eyes with bright core
        if ly in (14, 15, 16):
            if lx in (8, 9, 10, 21, 22, 23):
                if ly == 15 and lx in (9, 22):
                    return "#FFFBEB"
                return "#FDE047" if ly == 15 else "#D97706"
        # Subtle brow shadow & nose bridge
        if ly == 12 and lx in (7, 8, 9, 10, 21, 22, 23, 24):
            return "#2E1F12"
        if ly in (18, 19, 20) and lx in (15, 16):
            return _shade_color(base, 0.82)
        if ly == 24 and lx in (13, 14, 15, 16, 17, 18):
            return "#4A3520"
        return _shade_color(base, 0.94) if _hash2(lx, ly, 31) < 55 else base

    # 2. Umbrakin Male: Void Knight visor with glowing violet eyes + dark obsidian face
    if spec.get("helm_visor", False):
        dc = pal.get("dark_core", ("#27272A", "#18181B", "#09090B"))
        if ly < 10 or lx < 4 or lx > 27 or ly > 26:
            return _shade_color(dc[1], 0.85) if (lx + ly) % 2 == 0 else dc[2]
        # Glowing purple visor eyes
        if ly in (14, 15, 16) and lx in (7, 8, 9, 10, 21, 22, 23, 24):
            if ly == 15 and lx in (8, 9, 22, 23):
                return "#FDF4FF"
            return eye
        # Subtle purple rune cheeks
        if ly in (19, 20) and lx in (6, 25):
            return pal["trim"][1]
        return pal["skin"][1] if (lx + ly) % 3 != 0 else pal["skin"][2]

    # 3. Hair bangs (layered with dark shadow row underneath)
    bangs_px = spec.get("bangs_rows", 3) * 2
    bang_edge = bangs_px + (2 if (lx // 4) % 2 == 0 else 0)
    if cid == "high_elf_female":
        # Parted center bangs
        if abs(lx - 15.5) < 3.5 and ly >= 4:
            bang_edge = max(3, bangs_px - 3)
    if ly < bang_edge:
        return _paint_hair_tile(lx, ly, hair, dark=False)
    if ly == bang_edge:
        return _shade_color(skin[-1], 0.78)  # hair cast shadow on forehead
    if ly < bang_edge + 5 and (lx < 3 or lx > 28):
        return _paint_hair_tile(lx, ly, hair, dark=False)

    # 4. Half-dragon scaled right side (Drakari Male & Female)
    if spec.get("half_dragon", False) and lx >= 18:
        dscale = pal["attach_1"]
        # Dragon eye
        if ly in (14, 15, 16) and lx in (20, 21, 22, 23):
            if ly == 15 and lx in (21, 22):
                return "#FEF08A"
            return eye
        if ly == 12 and lx in (19, 20, 21, 22, 23, 24):
            return dscale[0]
        # Overlapping dragon scales
        sx = (lx + (2 if (ly // 3) % 2 else 0)) % 4
        sy = ly % 3
        if sy == 0 or sx == 0:
            return dscale[-1]
        return dscale[0] if (lx + ly) % 5 == 0 else dscale[1]

    # 5. Expressive High-Craft Eyes (sclera, iris, pupil, catchlight)
    if ly in (14, 15, 16, 17):
        # Left eye (lx 6..11), Right eye (lx 20..25)
        if lx in (6, 7, 24, 25):
            return sclera if ly in (15, 16) else _mix(sclera, skin[2], 0.35)
        if lx in (8, 9, 10, 11, 20, 21, 22, 23):
            if ly == 14:
                return _shade_color(eye, 0.65)  # upper lash/lid
            if ly == 15 and lx in (8, 22):
                return "#FFFFFF"  # crisp eye catchlight
            if ly in (15, 16) and lx in (9, 10, 21, 22):
                return _shade_color(eye, 0.55) if (ly == 16 and lx in (9, 22)) else eye
            return eye

    # 6. Sculpted Eyebrows
    if ly in (11, 12) and lx in (6, 7, 8, 9, 10, 11, 20, 21, 22, 23, 24, 25):
        if ly == 12 or lx in (7, 8, 9, 10, 21, 22, 23, 24):
            return brow

    # 7. Rosy cheeks (Dwarf Female / Beastfolk Female)
    if spec.get("rosy_cheeks", False) and ly in (19, 20, 21) and lx in (4, 5, 6, 25, 26, 27):
        return _mix("#E07A68", skin[1], 0.35)

    # 8. Nose bridge & Mouth
    if ly in (19, 20) and lx in (15, 16):
        return skin[2]
    if ly == 21 and lx in (14, 15, 16, 17):
        return _shade_color(skin[2], 0.9)
    if ly in (24, 25) and lx in (12, 13, 14, 15, 16, 17, 18, 19):
        if ly == 24 and lx in (13, 14, 15, 16, 17, 18):
            return mouth
        return _mix(mouth, skin[2], 0.5)

    # 9. Soft facial shading (forehead highlight, side contour)
    if lx in (0, 31) or ly == 31:
        return _shade_color(skin[-1], 0.85)
    if lx in (1, 2, 29, 30) or ly in (29, 30):
        return skin[-1]
    if 10 <= lx <= 21 and (8 <= ly <= 11 or 18 <= ly <= 22):
        return skin[0] if _hash2(lx, ly, 33) < 90 else _mix(skin[0], skin[1], 0.5)
    return skin[1]


def _paint_armor_tile(lx: int, ly: int, pal: tuple[str, ...], trim: tuple[str, ...] | None = None, ornate: bool = True) -> str:
    hi, mid, lo = pal[0], pal[1], pal[-1]
    deep = _shade_color(lo, 0.72)
    # Beveled metallic/fabric border
    if lx in (0, 31) or ly in (0, 31):
        return deep
    if lx in (1, 30) or ly in (1, 30):
        return hi if (lx == 1 or ly == 1) else lo
    if ornate and trim and (lx in (2, 29) or ly in (2, 29)):
        return trim[1] if (lx + ly) % 3 != 0 else trim[0]
    # Corner rivets
    if ornate and lx in (4, 27) and ly in (4, 27):
        return trim[0] if trim else hi
    # Diagonal specular sheen + subtle hammered grain
    diag = lx + ly
    if 12 <= diag <= 16 and 5 <= lx <= 25:
        return hi
    if 17 <= diag <= 20 and 5 <= lx <= 25:
        return _mix(hi, mid, 0.5)
    if _hash2(lx, ly, 41) < 25:
        return lo
    return mid


def _paint_chest_tile(lx: int, ly: int, spec: dict[str, Any]) -> str:
    pal = spec["palette"]
    primary = pal["primary"]
    secondary = pal["secondary"]
    trim = pal["trim"]
    skin = pal["skin"]
    accent = pal["accent"]
    style = spec.get("chest_style", "tunic_plate")
    cid = spec["id"]

    # Layered belt + ornate metallic buckle (bottom band ly 24..29)
    if 24 <= ly <= 29:
        if 12 <= lx <= 19:
            if ly in (25, 28) or lx in (12, 19):
                return trim[0]
            if lx in (15, 16) and ly in (26, 27):
                return accent[0]
            return trim[1]
        if ly in (24, 29):
            return "#1E120B"
        return "#4A2E1E" if ly == 26 else "#321E12"

    # Feral Beastfolk chest (crossed leather straps + bone skull pendant + muscle shading)
    if style in ("feral_chest", "feral_top"):
        if style == "feral_top" and ly < 8:
            return _paint_skin_tile(lx, ly, skin)
        # Central bone/fang medallion
        if 12 <= lx <= 19 and 10 <= ly <= 16:
            if (lx in (13, 18) and ly in (12, 13)) or ly == 15:
                return "#3A2818"
            return accent[0] if (lx + ly) % 2 == 0 else accent[1]
        # Crossed leather harness straps
        if abs(lx - ly) <= 2 or abs((31 - lx) - ly) <= 2:
            if abs(lx - ly) == 2 or abs((31 - lx) - ly) == 2:
                return secondary[-1]
            return secondary[0] if (lx + ly) % 4 == 0 else secondary[1]
        if style == "feral_top" and 8 <= ly <= 18:
            return _paint_armor_tile(lx, ly, primary, trim, ornate=False)
        return _paint_skin_tile(lx, ly, skin)

    # Neckline V-cut
    if ly < 6 and 12 <= lx <= 19:
        if ly == 5 or lx in (12, 19):
            return trim[0]
        return _paint_skin_tile(lx, ly, skin)

    # Ornate center filigree / chest emblem (Seraphim, High Elf, Drakari, Umbrakin, Human, Dwarf)
    if cid.startswith("seraphim"):
        # Sunburst/angelic filigree breastplate
        if 13 <= lx <= 18 and 8 <= ly <= 21:
            return accent[0] if (lx in (15, 16) or ly in (13, 14)) else trim[0]
        if ly in (9, 10, 17, 18) and 6 <= lx <= 25:
            return trim[0] if ly in (9, 17) else trim[1]
    elif cid.startswith("umbrakin"):
        # Glowing void-rune ribcage/sigil
        if 14 <= lx <= 17 and 9 <= ly <= 21:
            return accent[0] if (lx + ly) % 2 == 0 else trim[0]
        if ly in (11, 16) and (8 <= lx <= 12 or 19 <= lx <= 23):
            return trim[1]
    elif cid.startswith("drakari"):
        # Gold-trimmed volcanic scale/plate harness
        if (lx in (14, 15, 16, 17) and 8 <= ly <= 22) or (ly in (12, 13) and 7 <= lx <= 24):
            return trim[0] if (lx + ly) % 2 == 0 else trim[1]
    elif cid.startswith("high_elf"):
        # Emerald chest gem + gold filigree
        if 13 <= lx <= 18 and 10 <= ly <= 15:
            if 14 <= lx <= 17 and 11 <= ly <= 14:
                return accent[0] if (lx == 15 and ly == 12) else accent[1]
            return trim[0]
        if lx in (15, 16) and 16 <= ly <= 23:
            return trim[0]
    else:
        # Human / Dwarf knight crest + vertical trim
        if 14 <= lx <= 17 and 8 <= ly <= 22:
            if 10 <= ly <= 14:
                return accent[0] if (lx + ly) % 2 == 0 else accent[1]
            return trim[0]

    # Shoulder/side trim lines
    if ly in (6, 7) or lx in (2, 3, 28, 29):
        return trim[1] if lx in (2, 29) else secondary[1]
    return _paint_armor_tile(lx, ly, primary, trim, ornate=True)


def _paint_scales_tile(lx: int, ly: int, pal: tuple[str, ...]) -> str:
    hi, mid, lo = pal[0], pal[1], pal[-1]
    deep = _shade_color(lo, 0.65)
    row = ly // 4
    sx = (lx + (2 if row % 2 else 0)) % 5
    sy = ly % 4
    if sy == 0 or sx == 0:
        return deep
    if sy == 1 and sx in (2, 3):
        return hi
    if _hash2(lx, ly, 51) < 35:
        return lo
    return mid


def _paint_fur_tile(lx: int, ly: int, pal: tuple[str, ...]) -> str:
    hi, mid, lo = pal[0], pal[1], pal[-1]
    deep = _shade_color(lo, 0.72)
    tuft = (lx // 3 + ly // 4) % 2
    h = _hash2(lx, ly, 61)
    if (ly + (lx % 3)) % 6 == 0:
        return deep
    if tuft == 0 and h < 90:
        return hi
    if h > 210:
        return lo
    return mid


def _paint_feather_tile(lx: int, ly: int, pal: tuple[str, ...]) -> str:
    hi, mid, lo = pal[0], pal[1], pal[-1]
    # Vertical quill shaft + diagonal feather barbs
    if lx in (15, 16):
        return hi
    barb = (abs(lx - 15) + ly) % 4
    if barb == 0:
        return lo
    if barb == 1:
        return hi
    return mid


def _paint_boots_tile(lx: int, ly: int, boots: tuple[str, ...], trim: tuple[str, ...]) -> str:
    hi, mid, lo = boots[0], boots[1], boots[-1]
    if ly < 4:
        return trim[1] if ly in (1, 2) else trim[0]  # top cuff trim
    if ly in (10, 11, 20, 21):
        return _shade_color(lo, 0.7)  # leather/plate strap
    if ly in (10, 20) and lx in (14, 15, 16, 17):
        return trim[0]  # strap buckle
    if ly >= 28:
        return _shade_color(lo, 0.6)  # boot sole
    return _paint_armor_tile(lx, ly, boots, trim=None, ornate=False)


def _paint_cape_tile(lx: int, ly: int, cape: tuple[str, ...], trim: tuple[str, ...]) -> str:
    hi, mid, lo = cape[0], cape[1], cape[-1]
    if lx in (0, 1, 30, 31) or ly in (30, 31):
        return trim[1] if (lx + ly) % 2 == 0 else trim[0]
    # Vertical cloth folds
    fold = math.sin(lx * 0.55)
    if fold > 0.55:
        return hi
    if fold < -0.55:
        return lo
    return mid


def create_character_atlas_r3_1(out_path: str, spec: dict[str, Any]) -> None:
    pal = spec["palette"]
    cid = spec["id"]
    braided = cid.startswith("dwarf")
    is_drakari = cid.startswith("drakari")
    is_beastfolk = cid.startswith("beastfolk")
    is_seraphim = cid.startswith("seraphim")

    def pixel_fn(x: int, y: int, w: int, h: int) -> tuple[float, float, float, float]:
        top_y = (h - 1) - y
        tx, ty = x // TILE, top_y // TILE
        lx, ly = x % TILE, top_y % TILE

        if (tx, ty) == (0, 0):
            hx = _paint_face_tile(lx, ly, spec)
        elif (tx, ty) == (1, 0):
            hx = _paint_skin_tile(lx, ly, pal["skin"])
        elif (tx, ty) == (2, 0):
            hx = _paint_hair_tile(lx, ly, pal["hair"], dark=False, braided=braided)
        elif (tx, ty) == (3, 0):
            hx = _paint_armor_tile(lx, ly, pal["primary"], pal["trim"], ornate=True)
        elif (tx, ty) == (0, 1):
            hx = _paint_chest_tile(lx, ly, spec)
        elif (tx, ty) == (1, 1):
            if is_beastfolk:
                hx = _paint_fur_tile(lx, ly, pal["secondary"])
            else:
                hx = _paint_armor_tile(lx, ly, pal["secondary"], pal["trim"], ornate=True)
        elif (tx, ty) == (2, 1):
            hx = _paint_armor_tile(lx, ly, pal["trim"], ornate=False)
        elif (tx, ty) == (3, 1):
            hx = _paint_boots_tile(lx, ly, pal["boots"], pal["trim"])
        elif (tx, ty) == (0, 2):
            hx = _paint_cape_tile(lx, ly, pal["cape"], pal["trim"])
        elif (tx, ty) == (1, 2):
            hx = _paint_armor_tile(lx, ly, pal["legs"], pal["trim"], ornate=True)
        elif (tx, ty) == (2, 2):
            if is_drakari:
                hx = _paint_scales_tile(lx, ly, pal["attach_1"])
            elif is_beastfolk:
                hx = _paint_fur_tile(lx, ly, pal["attach_1"])
            elif is_seraphim:
                hx = _paint_feather_tile(lx, ly, pal["attach_1"])
            else:
                hx = _paint_armor_tile(lx, ly, pal["attach_1"], pal["trim"], ornate=True)
        elif (tx, ty) == (3, 2):
            if is_seraphim:
                hx = _paint_feather_tile(lx, ly, pal["attach_2"])
            elif is_beastfolk:
                hx = _paint_fur_tile(lx, ly, pal["attach_2"])
            else:
                hx = _paint_armor_tile(lx, ly, pal["attach_2"], ornate=False)
        elif (tx, ty) == (0, 3):
            hx = _paint_armor_tile(lx, ly, pal["accent"], ornate=False)
        elif (tx, ty) == (1, 3):
            hx = _paint_hair_tile(lx, ly, pal["hair"], dark=True, braided=braided)
        elif (tx, ty) == (2, 3):
            hx = _paint_armor_tile(lx, ly, pal.get("back_plate", pal["primary"]), pal["trim"], ornate=True)
        else:
            hx = _paint_armor_tile(lx, ly, pal.get("dark_core", ("#27272A", "#18181B", "#09090B")), ornate=False)

        return r2.hex_rgba(hx, 1.0)

    abk.create_solid_pixel_png(out_path, TEX_W, TEX_H, pixel_fn, image_name=f"T_{cid}_r3_1")


# ---------------------------------------------------------------------------
# Refined R3.1 Voxel Geometry Patches (MC [-16, 32] & Valid Rotations)
# ---------------------------------------------------------------------------

def _uv128_to_mc16(uv_rect: list[float] | tuple[float, ...]) -> list[float]:
    return [round(float(v) / 8.0, 4) for v in uv_rect]


def _blender_px_to_mc(pt_px: list[float] | tuple[float, ...]) -> list[float]:
    return [
        round(float(pt_px[0]) + MC_OFFSET[0], 4),
        round(float(pt_px[2]) + MC_OFFSET[1], 4),
        round(float(pt_px[1]) + MC_OFFSET[2], 4),
    ]


def _patch_r3_1_geometry() -> None:
    """Enhance R2 trim & attachment geometry for R3.1 while keeping MC bounds & valid rotations."""
    orig_make_trim = r2._make_trim_layers
    orig_make_attach = r2._make_attachments

    def r3_1_make_trim(spec: dict[str, Any], mat: bpy.types.Material) -> list[bpy.types.Object]:
        cid = spec["id"]
        leg_h = spec.get("leg_h", 12.0)
        torso_h = spec.get("torso_h", 12.0)
        z_hip = leg_h
        z_shoulder = leg_h + torso_h
        z_head_top = z_shoulder + 8.0

        # Open-faced Void Knight helm for umbrakin_male
        if cid == "umbrakin_male":
            spec_copy = dict(spec)
            spec_copy["hair_style"] = "_skip_void_helm"
            objs = orig_make_trim(spec_copy, mat)
            helm_cuboids = [
                {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 0.75), "uv_rect": r2.UV_SECONDARY},
                {"from_px": (-4.5, 1.25, z_shoulder - 0.25), "to_px": (4.5, 4.5, z_head_top - 1.5), "uv_rect": r2.UV_SECONDARY},
                {"from_px": (-4.5, -4.35, z_shoulder - 0.25), "to_px": (-3.5, 1.25, z_head_top - 1.5), "uv_rect": r2.UV_SECONDARY},
                {"from_px": (3.5, -4.35, z_shoulder - 0.25), "to_px": (4.5, 1.25, z_head_top - 1.5), "uv_rect": r2.UV_SECONDARY},
                {"from_px": (-3.5, -4.35, z_shoulder - 0.25), "to_px": (3.5, -3.25, z_shoulder + 2.0), "uv_rect": r2.UV_DARK_CORE},
                {"from_px": (-2.0, -4.75, z_head_top - 1.25), "to_px": (2.0, -4.25, z_head_top + 1.0), "uv_rect": r2.UV_TRIM},
            ]
            objs.append(abk.build_voxel_batch(
                "Head_Trim", helm_cuboids, origin_px=(0.0, 0.0, z_shoulder),
                material=mat, collection="Voxel_Trim", grid_step_px=0.5, tex_size=(TEX_W, TEX_H), box_uv=False,
            ))
            return objs

        objs = orig_make_trim(spec, mat)

        # Add draped fur collar for Beastfolk
        if cid.startswith("beastfolk"):
            collar_cuboids = [
                {"from_px": (-4.75, -2.5, z_shoulder - 1.5), "to_px": (4.75, 2.75, z_shoulder + 0.5), "uv_rect": r2.UV_SECONDARY},
                {"from_px": (-5.5, -2.0, z_shoulder - 2.25), "to_px": (-3.5, 2.25, z_shoulder + 0.75), "uv_rect": r2.UV_ATTACH_1},
                {"from_px": (3.5, -2.0, z_shoulder - 2.25), "to_px": (5.5, 2.25, z_shoulder + 0.75), "uv_rect": r2.UV_ATTACH_1},
            ]
            objs.append(abk.build_voxel_batch(
                "Fur_Collar", collar_cuboids, origin_px=(0.0, 0.0, z_shoulder),
                material=mat, collection="Voxel_Trim", grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
            ))

        # Add gold-trimmed draped hood cowl for Seraphim Male
        if cid == "seraphim_male":
            cowl_cuboids = [
                {"from_px": (-4.75, -4.75, z_head_top - 0.5), "to_px": (4.75, -4.0, z_head_top + 0.75), "uv_rect": r2.UV_TRIM},
                {"from_px": (-4.5, -2.75, z_shoulder - 1.25), "to_px": (4.5, 2.75, z_shoulder + 0.25), "uv_rect": r2.UV_CAPE},
            ]
            objs.append(abk.build_voxel_batch(
                "Hood_Cowl", cowl_cuboids, origin_px=(0.0, 0.0, z_shoulder),
                material=mat, collection="Voxel_Trim", grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
            ))

        # Add layered waist sash/tasset trim for High Elf & Human
        if cid.startswith("high_elf") or cid.startswith("human"):
            sash_cuboids = [
                {"from_px": (-4.25, -2.35, z_hip - 2.0), "to_px": (4.25, 2.35, z_hip + 0.5), "uv_rect": r2.UV_TRIM},
            ]
            objs.append(abk.build_voxel_batch(
                "Waist_Sash", sash_cuboids, origin_px=(0.0, 0.0, z_hip),
                material=mat, collection="Voxel_Trim", grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
            ))

        return objs

    def r3_1_make_attach(spec: dict[str, Any], mat: bpy.types.Material) -> list[bpy.types.Object]:
        objs = orig_make_attach(spec, mat)
        leg_h = spec.get("leg_h", 12.0)
        torso_h = spec.get("torso_h", 12.0)
        z_shoulder = leg_h + torso_h
        z_head_top = z_shoulder + 8.0

        # Add radiant inner halo glow ring for Seraphim
        if spec.get("halo", False):
            objs.append(abk.build_voxel_batch(
                "Halo_Radiant_Corners",
                [
                    {"from_px": (-4.5, -4.5, z_head_top + 2.75), "to_px": (-3.5, -3.5, z_head_top + 3.25), "uv_rect": r2.UV_ACCENT},
                    {"from_px": (3.5, -4.5, z_head_top + 2.75), "to_px": (4.5, -3.5, z_head_top + 3.25), "uv_rect": r2.UV_ACCENT},
                    {"from_px": (-4.5, 3.5, z_head_top + 2.75), "to_px": (-3.5, 4.5, z_head_top + 3.25), "uv_rect": r2.UV_ACCENT},
                    {"from_px": (3.5, 3.5, z_head_top + 2.75), "to_px": (4.5, 4.5, z_head_top + 3.25), "uv_rect": r2.UV_ACCENT},
                ],
                origin_px=(0.0, 0.0, z_head_top + 3.0),
                material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H), box_uv=True,
            ))
        return objs

    r2._make_trim_layers = r3_1_make_trim
    r2._make_attachments = r3_1_make_attach


# ---------------------------------------------------------------------------
# Build, Render, and Export R3.1
# ---------------------------------------------------------------------------

def build_and_export_character_r3_1(spec: dict[str, Any]) -> dict[str, Any]:
    cid = spec["id"]
    sc = abk.reset_scene(scene_name=f"{cid}_r3_1")

    r3_1_tex_path = os.path.join(R3_DIR, "textures", "characters_r3_1", f"{cid}.png")
    r3_1_blend_path = os.path.join(R3_DIR, "blender", "characters", f"{cid}_r3_1.blend")
    r3_1_render_dir = os.path.join(R3_DIR, "renders", "characters_r3_1", cid)

    pack_root = os.path.join(M3_UX_DIR, "prototype_pack_r3_hotfix_01", "assets", "ashen")
    pack_tex_path = os.path.join(pack_root, "textures", "item", "character", f"{cid}.png")
    pack_model_path = os.path.join(pack_root, "models", "item", "character", f"{cid}.json")
    pack_item_path = os.path.join(pack_root, "items", "character", f"{cid}.json")

    for d in (
        os.path.dirname(r3_1_tex_path),
        os.path.dirname(r3_1_blend_path),
        r3_1_render_dir,
        os.path.dirname(pack_tex_path),
        os.path.dirname(pack_model_path),
        os.path.dirname(pack_item_path),
    ):
        os.makedirs(d, exist_ok=True)

    # 1. Generate 128x128 high-craft pixel texture
    create_character_atlas_r3_1(r3_1_tex_path, spec)
    shutil.copy2(r3_1_tex_path, pack_tex_path)

    mat = abk.create_pixel_atlas_material(
        name=f"M_{cid}_r3_1",
        image_path=r3_1_tex_path,
        colorspace="sRGB",
        roughness=0.82,
        metallic=0.0,
        use_alpha=False,
    )

    # 2. Capture cuboids with 128x128 UV mapping for MC 1.21.4 Item JSON
    captured_elements: list[dict[str, Any]] = []
    orig_build_voxel_batch = abk.build_voxel_batch

    def capturing_build_voxel_batch(name: str, cuboids: list[dict[str, Any]], **kwargs: Any) -> bpy.types.Object:
        # Remap 64x64 UV rects from R2 specs to 128x128 UV rects for Blender
        remapped_cuboids = []
        for idx, c in enumerate(cuboids):
            c_copy = dict(c)
            default_uv64 = c.get("uv_rect", r2.UV_PRIMARY)
            default_uv128 = UV64_TO_UV128.get(tuple(default_uv64), UV128_PRIMARY)
            c_copy["uv_rect"] = default_uv128

            faces_uv64 = c.get("faces_uv") or {}
            faces_uv128 = {}
            for fname in MC_FACE_NAMES:
                u64 = tuple(faces_uv64.get(fname, default_uv64))
                faces_uv128[fname] = UV64_TO_UV128.get(u64, default_uv128)
            if faces_uv64:
                c_copy["faces_uv"] = faces_uv128
            remapped_cuboids.append(c_copy)

            f_mc = _blender_px_to_mc(c["from_px"])
            t_mc = _blender_px_to_mc(c["to_px"])
            mc_from = [min(f_mc[i], t_mc[i]) for i in range(3)]
            mc_to = [max(f_mc[i], t_mc[i]) for i in range(3)]

            faces = {}
            for fname in MC_FACE_NAMES:
                faces[fname] = {"uv": _uv128_to_mc16(faces_uv128[fname]), "texture": "#0"}

            captured_elements.append({
                "name": f"{name}_{idx}" if len(cuboids) > 1 else name,
                "from": mc_from,
                "to": mc_to,
                "faces": faces,
            })

        kwargs["tex_size"] = (TEX_W, TEX_H)
        return orig_build_voxel_batch(name, remapped_cuboids, **kwargs)

    # Temporarily set r2.TEX_W/H to 128 so any internal tex_size=(TEX_W, TEX_H) matches
    orig_r2_w, orig_r2_h = r2.TEX_W, r2.TEX_H
    r2.TEX_W, r2.TEX_H = TEX_W, TEX_H
    abk.build_voxel_batch = capturing_build_voxel_batch
    try:
        objs: list[bpy.types.Object] = []
        objs.extend(r2._make_base_body(spec, mat))
        objs.extend(r2._make_trim_layers(spec, mat))
        objs.extend(r2._make_attachments(spec, mat))
    finally:
        abk.build_voxel_batch = orig_build_voxel_batch
        r2.TEX_W, r2.TEX_H = orig_r2_w, orig_r2_h

    abk.setup_studio_lighting(scene=sc)
    abk.setup_cameras(target_objects=objs, scene=sc, ortho_padding=1.32, persp_lens_mm=50.0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(r3_1_blend_path))

    for view_name in ("front", "back", "left", "right", "three_quarter", "transparent"):
        out_png = os.path.join(r3_1_render_dir, f"{cid}_{view_name}.png")
        abk.render_camera_view(
            cam_name=view_name,
            out_path=out_png,
            width=512,
            height=512,
            transparent=(view_name == "transparent"),
            engine="BLENDER_EEVEE",
            samples=16,
            scene=sc,
        )

    uv_png = os.path.join(r3_1_render_dir, f"{cid}_uv.png")
    abk.export_uv_layout(objs, uv_png, size=(512, 512))
    stats = abk.export_geometry_stats_json(os.path.join(r3_1_render_dir, f"{cid}_stats.json"), objects=objs, scene=sc)

    min_mc = [min(e["from"][i] for e in captured_elements) for i in range(3)]
    max_mc = [max(e["to"][i] for e in captured_elements) for i in range(3)]
    within_bounds = all(min_mc[i] >= -16.0 and max_mc[i] <= 32.0 for i in range(3))
    if not within_bounds:
        raise ValueError(f"{cid} exceeds MC [-16, 32] bounds: min={min_mc}, max={max_mc}")

    texture_ref = f"ashen:item/character/{cid}"
    model_doc = {
        "credit": "ASHEN REALMS - M3-UX-S0 R3.1 (STATIC_DISPLAY_ONLY)",
        "textures": {
            "0": texture_ref,
            "particle": texture_ref,
        },
        "elements": captured_elements,
        "display": CHARACTER_DISPLAY_TRANSFORMS,
    }
    with open(pack_model_path, "w", encoding="utf-8") as f:
        json.dump(model_doc, f, indent=2)

    item_doc = {
        "model": {
            "type": "minecraft:model",
            "model": texture_ref,
        }
    }
    with open(pack_item_path, "w", encoding="utf-8") as f:
        json.dump(item_doc, f, indent=2)

    return {
        "id": cid,
        "export_classification": "STATIC_DISPLAY_ONLY",
        "r3_1_blend": f"asset_workspace/m3_ux/r3/blender/characters/{cid}_r3_1.blend",
        "r3_1_renders_dir": f"asset_workspace/m3_ux/r3/renders/characters_r3_1/{cid}/",
        "r3_1_texture": f"asset_workspace/m3_ux/r3/textures/characters_r3_1/{cid}.png",
        "pack_item_json": f"asset_workspace/m3_ux/prototype_pack_r3_hotfix_01/assets/ashen/items/character/{cid}.json",
        "pack_model_json": f"asset_workspace/m3_ux/prototype_pack_r3_hotfix_01/assets/ashen/models/item/character/{cid}.json",
        "pack_texture_png": f"asset_workspace/m3_ux/prototype_pack_r3_hotfix_01/assets/ashen/textures/item/character/{cid}.png",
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


def _prepare_hotfix_pack_base() -> None:
    """Copy validated R3 weapons/armor/skills/tooltips from prototype_pack_r3/ into prototype_pack_r3_hotfix_01/."""
    src_pack = os.path.join(M3_UX_DIR, "prototype_pack_r3")
    dst_pack = os.path.join(M3_UX_DIR, "prototype_pack_r3_hotfix_01")
    if os.path.exists(dst_pack):
        shutil.rmtree(dst_pack)
    shutil.copytree(src_pack, dst_pack)
    # Remove old R3 character files so R3.1 replaces them cleanly
    for sub in ("items/character", "models/item/character", "textures/item/character"):
        p = os.path.join(dst_pack, "assets", "ashen", sub)
        if os.path.exists(p):
            shutil.rmtree(p)


def main() -> None:
    _prepare_hotfix_pack_base()
    _patch_r3_1_geometry()

    exports = []
    for spec in r2.CHARACTER_SPECS:
        try:
            res = build_and_export_character_r3_1(spec)
            exports.append(res)
            print(
                f"[OK] {res['id']}: {res['element_count']} elements, "
                f"tex={res['texture_resolution']}, "
                f"mc_bounds=[{res['mc_bounds_min']} .. {res['mc_bounds_max']}], "
                f"within_bounds={res['within_mc_16_32_bounds']}"
            )
        except Exception:
            print(f"[FAIL] {spec['id']}")
            err_path = os.path.join(R3_DIR, "r3_1_error.log")
            with open(err_path, "w", encoding="utf-8") as ef:
                ef.write(f"[FAIL] {spec['id']}\n")
                traceback.print_exc(file=ef)
            traceback.print_exc()
            sys.exit(1)

    manifest_path = os.path.join(R3_DIR, "manifests", "R3_1_CHARACTER_EXPORTS.json")
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    manifest = {
        "work_package": "M3-UX-S0",
        "revision": "R3.1",
        "artifact_type": "R3_1_CHARACTER_EXPORTS",
        "pack_format": 46,
        "export_classification": "STATIC_DISPLAY_ONLY",
        "texture_resolution": [TEX_W, TEX_H],
        "total_characters": len(exports),
        "characters": exports,
    }
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"Completed {len(exports)}/14 R3.1 high-craft character builds & exports.")


if __name__ == "__main__":
    main()
