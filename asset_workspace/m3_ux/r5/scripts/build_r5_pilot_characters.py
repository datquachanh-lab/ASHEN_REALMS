"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R5 Pilot 3 Rigged Characters
========================================================================
Builds the 3 Owner-locked Pilot characters:
  - human_male
  - umbrakin_female
  - seraphim_male

Outputs:
  1. High-craft 128x128 Closest sRGB textures (Priority Facial Artwork):
     asset_workspace/m3_ux/r5/textures/characters/<cid>_128.png
  2. Rigged Blender 5.3.0 .blend files (15 bones + 5 locators + 12 animations):
     asset_workspace/m3_ux/r5/blender/characters/<cid>_r5_rigged.blend
  3. Blockbench 4.10 .bbmodel exports:
     asset_workspace/m3_ux/r5/bbmodel/characters/<cid>.bbmodel
  4. Visual QA Render Sheets:
     asset_workspace/m3_ux/r5/renders/characters/pilot3_face_and_rig_comparison.png
     asset_workspace/m3_ux/r5/renders/characters/pilot3_animations_sheet.png

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/r5/scripts/build_r5_pilot_characters.py
"""

from __future__ import annotations

import json
import math
import os
import sys
from typing import Any

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

R5_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R5_DIR = os.path.dirname(R5_SCRIPT_DIR)
DIR_TEX = os.path.join(R5_DIR, "textures", "characters")
DIR_BLEND = os.path.join(R5_DIR, "blender", "characters")
DIR_BB = os.path.join(R5_DIR, "bbmodel", "characters")
DIR_RENDERS = os.path.join(R5_DIR, "renders", "characters")
DIR_TMP = os.path.join(R5_DIR, "renders", "_tmp")

for d in (DIR_TEX, DIR_BLEND, DIR_BB, DIR_RENDERS, DIR_TMP):
    os.makedirs(d, exist_ok=True)

if R5_SCRIPT_DIR not in sys.path:
    sys.path.insert(0, R5_SCRIPT_DIR)

from export_r5_bbmodel import export_rigged_character_to_bbmodel

PX = 0.0625
TEX_W = 128
TEX_H = 128
FPS = 24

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


# ---------------------------------------------------------------------------
# Color & Pixel-Art Helpers
# ---------------------------------------------------------------------------

def _hex(hx: str) -> tuple[int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _clamp8(v: float) -> int:
    return max(0, min(255, int(round(v))))


def _mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    u = 1.0 - t
    return (_clamp8(a[0] * u + b[0] * t), _clamp8(a[1] * u + b[1] * t), _clamp8(a[2] * u + b[2] * t))


def _shade(rgb: tuple[int, int, int], f: float) -> tuple[int, int, int]:
    return (_clamp8(rgb[0] * f), _clamp8(rgb[1] * f), _clamp8(rgb[2] * f))


class PixelCanvas:
    """Top-left origin RGBA canvas that saves crisp sRGB PNG via Blender."""

    def __init__(self, width: int = 128, height: int = 128):
        self.w = width
        self.h = height
        self.buf = [0.0] * (width * height * 4)

    def set_px(self, x: int, y_top: int, rgb: tuple[int, int, int], a: float = 1.0) -> None:
        if x < 0 or x >= self.w or y_top < 0 or y_top >= self.h:
            return
        y_bl = (self.h - 1) - y_top
        idx = (y_bl * self.w + x) * 4
        self.buf[idx] = rgb[0] / 255.0
        self.buf[idx + 1] = rgb[1] / 255.0
        self.buf[idx + 2] = rgb[2] / 255.0
        self.buf[idx + 3] = a

    def fill_tile(self, rect: tuple[int, int, int, int], fn: Any) -> None:
        x0, y0, x1, y1 = rect
        tw, th = x1 - x0, y1 - y0
        for ly in range(th):
            for lx in range(tw):
                self.set_px(x0 + lx, y0 + ly, fn(lx, ly, tw, th))

    def to_blender_image(self, name: str, png_path: str) -> bpy.types.Image:
        if name in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[name])
        img = bpy.data.images.new(name, width=self.w, height=self.h, alpha=True)
        img.colorspace_settings.name = "sRGB"
        img.pixels.foreach_set(self.buf)
        img.filepath_raw = png_path
        img.file_format = "PNG"
        img.save()
        img.pack()
        return img


# ---------------------------------------------------------------------------
# Priority Facial Artwork Reconstruction (32x32 Bespoke Per Pilot)
# ---------------------------------------------------------------------------

def _paint_human_male_face(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    """
    Human-Male.webp faithful 32x32 face:
    - Layered dark-brown hair fringe + sideburns
    - Strong confident eyebrows, expressive brown eyes (sclera, iris, pupil, specular)
    - Sculpted nose bridge + warm cheek/jaw shading + confident mouth
    """
    skin_hi = _hex("#EDC09D")
    skin_mid = _hex("#D89E76")
    skin_lo = _hex("#B47650")
    skin_deep = _hex("#945A38")

    hair_hi = _hex("#6B422B")
    hair_mid = _hex("#4A2C1D")
    hair_lo = _hex("#2E190F")

    # Asymmetric sculpted hair bangs
    bang_profile = [
        7, 7, 6, 6, 7, 8, 8, 7, 6, 6, 7, 7, 8, 9, 9, 8,
        7, 6, 6, 7, 8, 8, 7, 6, 6, 7, 7, 8, 7, 7, 7, 7
    ]
    if ly < bang_profile[lx]:
        # Hair strand shading (vertical lock variation, no checkerboards)
        strand = (lx % 4 == 0)
        if ly == bang_profile[lx] - 1:
            return hair_lo
        if ly <= 2:
            return hair_hi if not strand else hair_mid
        return hair_mid if not strand else hair_lo

    # Sideburns
    if (lx < 3 or lx >= 29) and ly < 15:
        return hair_lo if ly >= 13 else hair_mid

    # 1px hair-cast shadow right under bangs
    if ly == bang_profile[lx]:
        return _mix(skin_lo, hair_lo, 0.25)

    # Eyebrows (ly 11..12, slightly angled inward for determined hero look)
    if (ly == 11 and (6 <= lx <= 10 or 21 <= lx <= 25)) or (ly == 12 and (9 <= lx <= 11 or 20 <= lx <= 22)):
        return _hex("#2B170E")

    # Expressive Eyes (ly 13..17)
    if 13 <= ly <= 17:
        # Upper lash line
        if ly == 13 and (6 <= lx <= 11 or 20 <= lx <= 25):
            return _hex("#3A2116")
        # Left eye (lx 6..11)
        if 6 <= lx <= 11 and 14 <= ly <= 17:
            if lx in (6, 7):
                return _hex("#F8FAFC") if ly != 14 else _hex("#E2E8F0")  # sclera
            if lx in (8, 9) and ly == 14:
                return _hex("#FFFFFF")  # bright specular glint
            if lx in (9, 10) and ly in (15, 16):
                return _hex("#1E120C")  # pupil
            if ly == 17:
                return _hex("#3A2419")  # lower iris shadow
            return _hex("#6B4229")  # rich chestnut iris
        # Right eye (lx 20..25)
        if 20 <= lx <= 25 and 14 <= ly <= 17:
            if lx in (24, 25):
                return _hex("#F8FAFC") if ly != 14 else _hex("#E2E8F0")
            if lx in (21, 22) and ly == 14:
                return _hex("#FFFFFF")
            if lx in (21, 22) and ly in (15, 16):
                return _hex("#1E120C")
            if ly == 17:
                return _hex("#3A2419")
            return _hex("#6B4229")

    # Nose bridge & tip (lx 15..16, ly 14..22)
    if 14 <= ly <= 21 and lx == 15:
        return skin_hi
    if 14 <= ly <= 21 and lx == 16:
        return skin_lo
    if ly == 22 and lx in (14, 15, 16, 17):
        return skin_deep if lx in (14, 17) else skin_lo

    # Confident mouth & lower lip shadow (ly 25..26)
    if ly == 25 and 13 <= lx <= 18:
        return _hex("#8C523B")
    if ly == 26 and 14 <= lx <= 17:
        return skin_lo

    # Cheek & jaw contour shading
    edge_dist = min(lx, 31 - lx)
    if ly >= 29 or edge_dist <= 1:
        return skin_lo
    if 19 <= ly <= 23 and (5 <= lx <= 11 or 20 <= lx <= 26):
        return _mix(skin_mid, skin_hi, 0.45)
    return skin_mid


def _paint_umbrakin_female_face(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    """
    Umbrakin-Female.webp faithful 32x32 face:
    - Sleek silver-white hair bob framing both sides + clean layered bangs
    - Pale alabaster-lavender skin with soft contour
    - Luminous glowing amethyst-violet eyes with crisp speculars
    """
    skin_hi = _hex("#F5EEFF")
    skin_mid = _hex("#E4D5FA")
    skin_lo = _hex("#C3ADE6")

    hair_hi = _hex("#F8FAFC")
    hair_mid = _hex("#DCE3EE")
    hair_lo = _hex("#A8B4C7")
    hair_edge = _hex("#7E8CA3")

    # Sleek silver-white hair framing sides & bangs
    bang_profile = [
        11, 10, 9, 8, 8, 7, 7, 6, 7, 8, 8, 7, 7, 8, 9, 10,
        10, 9, 8, 7, 7, 8, 8, 7, 6, 7, 7, 8, 8, 9, 10, 11
    ]
    # Side locks framing face
    if (lx < 3 or lx >= 29) and ly < 28:
        return hair_edge if (lx in (2, 29)) else (hair_hi if lx in (0, 31) else hair_mid)
    if ly < bang_profile[lx]:
        if ly == bang_profile[lx] - 1:
            return hair_lo
        if lx % 5 == 0:
            return hair_lo
        if lx % 5 == 2:
            return hair_hi
        return hair_mid

    # Soft hair shadow under bangs
    if ly == bang_profile[lx]:
        return _mix(skin_lo, hair_edge, 0.35)

    # Delicate brows (ly 11)
    if ly == 11 and (6 <= lx <= 11 or 20 <= lx <= 25):
        return _hex("#6B5B8E")

    # Luminous Amethyst-Violet Eyes (ly 13..17)
    if 13 <= ly <= 17:
        if ly == 13 and (5 <= lx <= 11 or 20 <= lx <= 26):
            return _hex("#3B2459")  # dark upper lash
        if 6 <= lx <= 11 and 14 <= ly <= 17:
            if lx == 6:
                return _hex("#F3E8FF")  # pale lavender sclera
            if lx in (7, 8) and ly == 14:
                return _hex("#FFFFFF")  # crisp specular
            if lx in (9, 10) and ly in (15, 16):
                return _hex("#7E22CE")  # deep violet pupil
            if ly == 16 and lx in (7, 8):
                return _hex("#F0ABFC")  # glowing pink-violet lower iris
            return _hex("#C026D3")  # radiant amethyst iris
        if 20 <= lx <= 25 and 14 <= ly <= 17:
            if lx == 25:
                return _hex("#F3E8FF")
            if lx in (21, 22) and ly == 14:
                return _hex("#FFFFFF")
            if lx in (21, 22) and ly in (15, 16):
                return _hex("#7E22CE")
            if ly == 16 and lx in (23, 24):
                return _hex("#F0ABFC")
            return _hex("#C026D3")

    # Subtle violet under-eye glow
    if ly == 18 and (6 <= lx <= 11 or 20 <= lx <= 25):
        return _mix(skin_mid, _hex("#C084FC"), 0.3)

    # Delicate nose & rose-plum lips
    if 15 <= ly <= 20 and lx in (15, 16):
        return skin_hi if lx == 15 else skin_lo
    if ly == 21 and lx in (15, 16):
        return skin_lo
    if ly == 24 and 13 <= lx <= 18:
        return _hex("#9D6B9E")
    if ly == 25 and 14 <= lx <= 17:
        return _hex("#C084B8")

    # Soft cheek blush & chin contour
    if ly in (19, 20) and (5 <= lx <= 8 or 23 <= lx <= 26):
        return _mix(skin_mid, _hex("#D8A8E8"), 0.45)
    if ly >= 29 or lx <= 3 or lx >= 28:
        return skin_lo
    return skin_mid


def _paint_seraphim_male_face(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    """
    Seraphim-Male.webp faithful 32x32 face:
    - Deep warm-shadowed face recessed inside ivory-white draped hood
    - Rich umber-mahogany shadow at top/sides, warm golden-amber bounce light on nose/cheeks
    - Luminous warm-gold glowing eyes with soft amber aura
    """
    deep_shadow = _hex("#2B180C")
    mid_shadow = _hex("#4A2B16")
    warm_skin = _hex("#825332")
    gold_bounce = _hex("#AD7547")

    # Distance from face center-lower light focal point (15.5, 20.0)
    dx = (lx - 15.5) / 15.5
    dy = (ly - 20.0) / 14.0
    # Top hood shadow is strongest for ly < 10
    hood_occ = max(0.0, 1.0 - ly / 12.0) * 0.85
    side_occ = (abs(dx) ** 1.6) * 0.75
    light = max(0.0, min(1.0, 0.92 - hood_occ - side_occ - max(0.0, dy) * 0.25))

    # Brow ridge shadow (ly 11..12)
    if ly in (11, 12) and (6 <= lx <= 12 or 19 <= lx <= 25):
        return _mix(deep_shadow, mid_shadow, 0.3)

    # Luminous Warm-Gold Eyes (ly 14..16, with soft 1px amber glow)
    if 13 <= ly <= 17:
        for cx in (8.5, 22.5):
            ex = abs(lx - cx)
            ey = abs(ly - 15.0)
            if ex <= 1.2 and ey <= 0.8:
                return _hex("#FFFBEB") if (ex <= 0.6 and ly == 15) else _hex("#FEF08A")
            if ex <= 2.2 and ey <= 1.2:
                return _hex("#F59E0B")
            if ex <= 3.0 and ey <= 1.8:
                return _mix(mid_shadow, _hex("#D97706"), 0.45)

    # Sculpted nose bridge catching warm golden bounce light
    if 14 <= ly <= 21 and lx in (15, 16):
        return _mix(warm_skin, gold_bounce, 0.85 if lx == 15 else 0.45)
    if ly == 22 and lx in (14, 15, 16, 17):
        return mid_shadow

    # Calm solemn mouth
    if ly == 25 and 13 <= lx <= 18:
        return _hex("#3B2010")

    if light < 0.35:
        return _mix(deep_shadow, mid_shadow, light / 0.35)
    elif light < 0.7:
        return _mix(mid_shadow, warm_skin, (light - 0.35) / 0.35)
    else:
        return _mix(warm_skin, gold_bounce, (light - 0.7) / 0.3)


# ---------------------------------------------------------------------------
# Body & Armor Material Tile Painters (Zero Checkerboards, Zero Waffle Grids)
# ---------------------------------------------------------------------------

def _paint_fabric_tile(hi: str, mid: str, lo: str, trim: str | None = None, emblem: str | None = None):
    c_hi, c_mid, c_lo = _hex(hi), _hex(mid), _hex(lo)
    c_trim = _hex(trim) if trim else None

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        # Vertical cloth fold shading
        fold = math.sin(lx * 0.45) * 0.15 + (1.0 - ly / h) * 0.25
        base = _mix(c_lo, c_hi, max(0.0, min(1.0, 0.45 + fold)))
        if c_trim and (lx in (0, 1, w - 2, w - 1) or ly in (h - 2, h - 1)):
            return c_trim
        if emblem == "human_surcoat":
            if 14 <= lx <= 17 and 4 <= ly <= 24:
                return _hex("#FACC15") if lx in (15, 16) else _hex("#CA8A04")
            if ly in (26, 27, 28, 29):
                if 13 <= lx <= 18:
                    return _hex("#FACC15")  # gold belt buckle
                return _hex("#5C3A21")  # leather belt
        return base

    return fn


def _paint_plate_tile(hi: str, mid: str, lo: str, rune: str | None = None, style: str = "plate"):
    c_hi, c_mid, c_lo = _hex(hi), _hex(mid), _hex(lo)
    c_rune = _hex(rune) if rune else None

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        # Horizontal layered lames (every 8 px) with crisp top-left bevel
        lame_y = ly % 8
        if lame_y == 0:
            return _shade(c_lo, 0.78)
        if lame_y == 1:
            return c_hi
        if lx in (0, w - 1):
            return c_lo
        if style == "umbrakin_void" and c_rune:
            # Glowing void rib lines & central diamond core
            if 14 <= lx <= 17 and 7 <= ly <= 12 and abs(lx - 15.5) + abs(ly - 9.5) <= 2.5:
                return _hex("#F0ABFC")
            if ly in (10, 15, 20) and (5 <= lx <= 11 or 20 <= lx <= 26):
                return c_rune
            if ly in (26, 27, 28) and 13 <= lx <= 18:
                return c_rune
        if style == "seraphim_bronze" and c_rune:
            # Central radiant sun-diamond on chest
            if 13 <= lx <= 18 and 7 <= ly <= 14 and abs(lx - 15.5) + abs(ly - 10.5) <= 3.0:
                return _hex("#FFFBEB") if abs(lx - 15.5) + abs(ly - 10.5) <= 1.5 else _hex("#FEF08A")
            if ly in (25, 26, 27):
                return _hex("#FAF7F0") if lx < 12 or lx > 19 else _hex("#FDE047")
        grad = 0.65 - (lx / w) * 0.25 - (lame_y / 8.0) * 0.2
        return _mix(c_lo, c_hi, max(0.0, min(1.0, grad)))

    return fn


def _paint_feather_tile(hi: str, mid: str, lo: str):
    c_hi, c_mid, c_lo = _hex(hi), _hex(mid), _hex(lo)

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        diag = (lx + ly * 2) % 7
        if diag == 0:
            return c_lo
        if diag == 1:
            return c_hi
        return _mix(c_mid, c_hi, max(0.0, 1.0 - ly / h) * 0.5)

    return fn


def _paint_hair_tile(hi: str, mid: str, lo: str):
    c_hi, c_mid, c_lo = _hex(hi), _hex(mid), _hex(lo)

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        if lx % 4 == 0:
            return c_lo
        if lx % 4 == 2:
            return c_hi
        return _mix(c_mid, c_hi, max(0.0, 1.0 - ly / h) * 0.35)

    return fn


# ---------------------------------------------------------------------------
# Pilot Character Specifications
# ---------------------------------------------------------------------------

PILOTS: list[dict[str, Any]] = [
    {
        "id": "human_male",
        "label": "Human Male",
        "slim": False,
        "face_fn": _paint_human_male_face,
        "skin": ("#EDC09D", "#D89E76", "#B47650"),
        "hair": ("#6B422B", "#4A2C1D", "#2E190F"),
        "primary": ("#2563EB", "#1D4ED8", "#1E3A8A"),
        "secondary": ("#CBD5E1", "#94A3B8", "#64748B"),
        "trim": ("#FACC15", "#CA8A04", "#92400E"),
        "boots": ("#6B4423", "#4E3018", "#36200F"),
        "legs": ("#334155", "#1E293B", "#0F172A"),
        "cape": ("#2563EB", "#1D4ED8", "#1E3A8A"),
        "chest_style": "human_surcoat",
        "has_cloak": True,
        "has_wings": False,
        "has_halo": False,
        "has_crown": False,
        "has_hood": False,
    },
    {
        "id": "umbrakin_female",
        "label": "Umbrakin Female",
        "slim": True,
        "face_fn": _paint_umbrakin_female_face,
        "skin": ("#F5EEFF", "#E4D5FA", "#C3ADE6"),
        "hair": ("#F8FAFC", "#DCE3EE", "#A8B4C7"),
        "primary": ("#2B2440", "#1E1830", "#130E21"),
        "secondary": ("#3B2D5E", "#281D45", "#18102B"),
        "trim": ("#C084FC", "#9333EA", "#6B21A8"),
        "boots": ("#28213B", "#1B1529", "#0E0A17"),
        "legs": ("#231C36", "#171226", "#0D0917"),
        "cape": ("#3B2D5E", "#24193E", "#140D24"),
        "chest_style": "umbrakin_void",
        "has_cloak": True,
        "has_wings": False,
        "has_halo": False,
        "has_crown": True,
        "has_hood": False,
    },
    {
        "id": "seraphim_male",
        "label": "Seraphim Male",
        "slim": False,
        "face_fn": _paint_seraphim_male_face,
        "skin": ("#AD7547", "#825332", "#4A2B16"),
        "hair": ("#FAF7F0", "#E5DEC9", "#C7BCA1"),
        "primary": ("#E5B45B", "#B98332", "#7C5219"),
        "secondary": ("#FAF7F0", "#E5DEC9", "#C7BCA1"),
        "trim": ("#FDE047", "#D4A024", "#926712"),
        "boots": ("#C89436", "#966A1D", "#63430E"),
        "legs": ("#D4A03E", "#A67622", "#734E12"),
        "cape": ("#FAF7F0", "#E5DEC9", "#C7BCA1"),
        "chest_style": "seraphim_bronze",
        "has_cloak": False,
        "has_wings": True,
        "has_halo": True,
        "has_crown": False,
        "has_hood": True,
    },
]


def build_pilot_texture(spec: dict[str, Any], tex_path: str) -> tuple[bpy.types.Image, bpy.types.Material]:
    cid = spec["id"]
    canvas = PixelCanvas(TEX_W, TEX_H)

    canvas.fill_tile(UV_FACE, spec["face_fn"])
    canvas.fill_tile(UV_SKIN, _paint_fabric_tile(*spec["skin"]))
    canvas.fill_tile(UV_HAIR, _paint_hair_tile(*spec["hair"]))
    canvas.fill_tile(UV_HAIR_DARK, _paint_hair_tile(*spec["hair"]))

    if spec["chest_style"] == "human_surcoat":
        canvas.fill_tile(UV_PRIMARY, _paint_fabric_tile(*spec["primary"], trim=spec["trim"][0]))
        canvas.fill_tile(UV_CHEST, _paint_fabric_tile(*spec["primary"], emblem="human_surcoat"))
        canvas.fill_tile(UV_SECONDARY, _paint_plate_tile(*spec["secondary"]))
    elif spec["chest_style"] == "umbrakin_void":
        canvas.fill_tile(UV_PRIMARY, _paint_plate_tile(*spec["primary"], rune="#A855F7", style="umbrakin_void"))
        canvas.fill_tile(UV_CHEST, _paint_plate_tile(*spec["primary"], rune="#C026D3", style="umbrakin_void"))
        canvas.fill_tile(UV_SECONDARY, _paint_plate_tile(*spec["secondary"], rune="#9333EA"))
    else:  # seraphim_bronze
        canvas.fill_tile(UV_PRIMARY, _paint_plate_tile(*spec["primary"], rune="#FEF08A", style="seraphim_bronze"))
        canvas.fill_tile(UV_CHEST, _paint_plate_tile(*spec["primary"], rune="#FEF08A", style="seraphim_bronze"))
        canvas.fill_tile(UV_SECONDARY, _paint_fabric_tile(*spec["secondary"]))

    canvas.fill_tile(UV_TRIM, _paint_plate_tile(*spec["trim"]))
    canvas.fill_tile(UV_BOOTS, _paint_plate_tile(*spec["boots"]))
    canvas.fill_tile(UV_CAPE, _paint_fabric_tile(*spec["cape"], trim=spec["trim"][0]))
    canvas.fill_tile(UV_LEGS, _paint_plate_tile(*spec["legs"]))
    canvas.fill_tile(UV_ATTACH_1, _paint_feather_tile("#FFFDF5", "#EDE6D6", "#CEC2AA"))
    canvas.fill_tile(UV_ATTACH_2, _paint_feather_tile("#FEF3C7", "#E6D2A2", "#BFA46E"))
    canvas.fill_tile(UV_ACCENT, _paint_plate_tile("#FFFDF0", "#FEF08A", "#FDE047"))
    canvas.fill_tile(UV_BACK_PLATE, _paint_plate_tile(*spec["primary"]))
    canvas.fill_tile(UV_DARK_CORE, _paint_plate_tile("#2A2238", "#1A1426", "#0D0914"))

    img = canvas.to_blender_image(f"Tex_{cid}_128", tex_path)

    mat_name = f"Mat_{cid}_R5"
    if mat_name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[mat_name])
    mat = bpy.data.materials.new(mat_name)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.82
    tex_node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex_node.image = img
    tex_node.interpolation = "Closest"
    mat.node_tree.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    return img, mat


# ---------------------------------------------------------------------------
# Rigged Armature & Mesh Builder
# ---------------------------------------------------------------------------

def create_rig_armature(sc: bpy.types.Scene, cid: str, slim: bool) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new(f"{cid}_Armature")
    arm_obj = bpy.data.objects.new(f"{cid}_Rig", arm_data)
    sc.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    arm_x = 5.5 if slim else 6.0
    bones_def = [
        # (name, parent, head_px)
        ("root", None, (0.0, 0.0, 0.0)),
        ("hip", "root", (0.0, 0.0, 12.0)),
        ("waist", "hip", (0.0, 0.0, 14.0)),
        ("chest", "waist", (0.0, 0.0, 18.0)),
        ("head", "chest", (0.0, 0.0, 24.0)),
        ("arm_l", "chest", (arm_x, 0.0, 22.0)),
        ("arm_r", "chest", (-arm_x, 0.0, 22.0)),
        ("leg_l", "hip", (2.0, 0.0, 12.0)),
        ("leg_r", "hip", (-2.0, 0.0, 12.0)),
        ("cloak", "chest", (0.0, 2.1, 23.5)),
        ("wing_l", "chest", (2.0, 2.2, 21.0)),
        ("wing_r", "chest", (-2.0, 2.2, 21.0)),
        ("halo", "head", (0.0, 0.0, 34.0)),
        ("horn_l", "head", (3.5, 0.0, 31.0)),
        ("horn_r", "head", (-3.5, 0.0, 31.0)),
        # 5 standard locators
        ("loc_helmet", "head", (0.0, 0.0, 32.0)),
        ("loc_chest", "chest", (0.0, -2.5, 19.0)),
        ("loc_hand_r", "arm_r", (-arm_x, 0.0, 13.0)),
        ("loc_hand_l", "arm_l", (arm_x, 0.0, 13.0)),
        ("loc_back", "chest", (0.0, 3.0, 19.0)),
    ]

    eb_map: dict[str, bpy.types.EditBone] = {}
    for bname, parent, head_px in bones_def:
        eb = arm_data.edit_bones.new(bname)
        hx, hy, hz = head_px[0] * PX, head_px[1] * PX, head_px[2] * PX
        eb.head = (hx, hy, hz)
        eb.tail = (hx, hy, hz + 2.0 * PX)
        eb.roll = 0.0
        eb.use_connect = False
        if parent and parent in eb_map:
            eb.parent = eb_map[parent]
        eb_map[bname] = eb

    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    return arm_obj


def add_cuboid_to_bone(
    sc: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    bone_name: str,
    part_name: str,
    from_px: tuple[float, float, float],
    to_px: tuple[float, float, float],
    mat: bpy.types.Material,
    face_uvs: dict[str, tuple[int, int, int, int]],
    default_uv: tuple[int, int, int, int],
) -> bpy.types.Object:
    """Create a pixel-aligned cuboid mesh parented to `bone_name` with per-face UV rects."""
    cx = (from_px[0] + to_px[0]) * 0.5 * PX
    cy = (from_px[1] + to_px[1]) * 0.5 * PX
    cz = (from_px[2] + to_px[2]) * 0.5 * PX
    sx = abs(to_px[0] - from_px[0]) * PX
    sy = abs(to_px[1] - from_px[1]) * PX
    sz = abs(to_px[2] - from_px[2]) * PX

    mesh = bpy.data.meshes.new(f"{part_name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * sx + cx
        v.co.y = v.co.y * sy + cy
        v.co.z = v.co.z * sz + cz
    bm.to_mesh(mesh)
    bm.free()

    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        if abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z):
            fname = "east" if n.x > 0 else "west"
        elif abs(n.y) >= abs(n.x) and abs(n.y) >= abs(n.z):
            fname = "south" if n.y > 0 else "north"
        else:
            fname = "up" if n.z > 0 else "down"

        u0, v0, u1, v1 = face_uvs.get(fname, default_uv)
        # Convert top-left pixel coords to Blender bottom-left UV coords
        bu0, bu1 = u0 / TEX_W, u1 / TEX_W
        bv0, bv1 = 1.0 - (v1 / TEX_H), 1.0 - (v0 / TEX_H)

        # Map loop vertices cleanly by face-local 2D coordinates so face never flips upside down
        verts_2d = []
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if fname in ("north", "south"):
                px_u = co.x if fname == "north" else -co.x
                px_v = co.z
            elif fname in ("east", "west"):
                px_u = -co.y if fname == "east" else co.y
                px_v = co.z
            else:
                px_u = co.x
                px_v = -co.y if fname == "up" else co.y
            verts_2d.append((li, px_u, px_v))

        min_u = min(t[1] for t in verts_2d)
        max_u = max(t[1] for t in verts_2d)
        min_v = min(t[2] for t in verts_2d)
        max_v = max(t[2] for t in verts_2d)
        du = max(1e-6, max_u - min_u)
        dv = max(1e-6, max_v - min_v)
        for li, pu, pv in verts_2d:
            tu = (pu - min_u) / du
            tv = (pv - min_v) / dv
            uv_layer.data[li].uv = (bu0 + tu * (bu1 - bu0), bv0 + tv * (bv1 - bv0))

    obj = bpy.data.objects.new(part_name, mesh)
    obj.data.materials.append(mat)
    sc.collection.objects.link(obj)

    # Parent to bone while keeping world-space coordinates exact (upright Z-up)
    bone = arm_obj.data.bones[bone_name]
    obj.parent = arm_obj
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    bone_len = (bone.tail_local - bone.head_local).length
    m_bone_tail = arm_obj.matrix_world @ bone.matrix_local @ Matrix.Translation((0.0, bone_len, 0.0))
    obj.matrix_parent_inverse = m_bone_tail.inverted()
    obj.location = (0.0, 0.0, 0.0)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)
    return obj


def build_pilot_geometry(
    sc: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    spec: dict[str, Any],
    mat: bpy.types.Material,
) -> list[bpy.types.Object]:
    cid = spec["id"]
    slim = spec["slim"]
    arm_w = 3.0 if slim else 4.0
    arm_x0 = 4.0

    parts: list[bpy.types.Object] = []

    def add(bone: str, name: str, fp: tuple[float, float, float], tp: tuple[float, float, float],
            fuv: dict[str, tuple[int, int, int, int]] | None = None, duv: tuple[int, int, int, int] = UV_PRIMARY):
        parts.append(add_cuboid_to_bone(sc, arm_obj, bone, f"{cid}_{name}", fp, tp, mat, fuv or {}, duv))

    # Head ([-4..4], [-4..4], [24..32]) — North (-Y) is front face!
    add("head", "head_core", (-4, -4, 24), (4, 4, 32),
        {"north": UV_FACE, "east": UV_SKIN, "west": UV_SKIN, "south": UV_HAIR, "up": UV_HAIR, "down": UV_SKIN}, UV_SKIN)

    # Hair / Hood / Crown
    if spec["has_hood"]:
        # Seraphim Male: 3D Ivory-white draped hood framing the shadowed face
        add("head", "hood_top", (-4.6, -4.6, 30.8), (4.6, 4.6, 32.8), {}, UV_SECONDARY)
        add("head", "hood_back", (-4.6, 2.8, 23.6), (4.6, 4.6, 31.2), {}, UV_SECONDARY)
        add("head", "hood_left", (3.6, -4.5, 23.8), (4.6, 3.2, 31.2), {}, UV_SECONDARY)
        add("head", "hood_right", (-4.6, -4.5, 23.8), (-3.6, 3.2, 31.2), {}, UV_SECONDARY)
        add("head", "hood_gold_trim", (-4.4, -4.7, 30.6), (4.4, -3.6, 31.6), {}, UV_TRIM)
    else:
        # Top hair cap
        add("head", "hair_top", (-4.3, -4.3, 30.5), (4.3, 4.3, 32.5), {}, UV_HAIR)
        add("head", "hair_back", (-4.3, 3.2, 24.0), (4.3, 4.3, 31.0), {}, UV_HAIR)
        if cid == "umbrakin_female":
            # Side hair locks framing face
            add("head", "hair_lock_l", (3.5, -4.2, 21.5), (4.5, -1.5, 31.0), {}, UV_HAIR)
            add("head", "hair_lock_r", (-4.5, -4.2, 21.5), (-3.5, -1.5, 31.0), {}, UV_HAIR)
        if spec["has_crown"]:
            # Umbrakin obsidian jagged crown + central amethyst gem
            add("head", "crown_band", (-4.5, -4.5, 32.2), (4.5, 4.5, 33.4), {}, UV_DARK_CORE)
            add("head", "crown_spire_c", (-1.0, -4.6, 33.4), (1.0, -3.4, 35.2), {}, UV_DARK_CORE)
            add("head", "crown_spire_l", (2.6, -4.6, 33.4), (4.4, -3.4, 34.8), {}, UV_DARK_CORE)
            add("head", "crown_spire_r", (-4.4, -4.6, 33.4), (-2.6, -3.4, 34.8), {}, UV_DARK_CORE)
            add("head", "crown_gem", (-0.8, -4.8, 33.2), (0.8, -4.2, 34.6), {}, UV_TRIM)

    # Torso: Waist/Pelvis + Chest
    add("waist", "pelvis_band", (-4.1, -2.1, 12.0), (4.1, 2.1, 15.0), {}, UV_TRIM)
    add("chest", "torso_chest", (-4, -2, 15), (4, 2, 24),
        {"north": UV_CHEST, "south": UV_BACK_PLATE}, UV_PRIMARY)

    # Shoulder Pauldrons
    add("arm_l", "pauldron_l", (arm_x0 - 0.3, -2.5, 20.5), (arm_x0 + arm_w + 0.7, 2.5, 24.4), {}, UV_SECONDARY)
    add("arm_r", "pauldron_r", (-arm_x0 - arm_w - 0.7, -2.5, 20.5), (-arm_x0 + 0.3, 2.5, 24.4), {}, UV_SECONDARY)

    # Arms
    add("arm_l", "arm_l_mesh", (arm_x0, -2, 12), (arm_x0 + arm_w, 2, 24), {}, UV_PRIMARY)
    add("arm_r", "arm_r_mesh", (-arm_x0 - arm_w, -2, 12), (-arm_x0, 2, 24), {}, UV_PRIMARY)

    # Legs + Boots
    add("leg_l", "leg_l_mesh", (0.05, -2, 4), (3.95, 2, 12), {}, UV_LEGS)
    add("leg_l", "boot_l_mesh", (0.0, -2.2, 0), (4.05, 2.2, 4.2), {}, UV_BOOTS)
    add("leg_r", "leg_r_mesh", (-3.95, -2, 4), (-0.05, 2, 12), {}, UV_LEGS)
    add("leg_r", "boot_r_mesh", (-4.05, -2.2, 0), (0.0, 2.2, 4.2), {}, UV_BOOTS)

    # Cloak (Human Male & Umbrakin Female)
    if spec["has_cloak"]:
        add("cloak", "cloak_main", (-4.2, 2.0, 5.0), (4.2, 3.0, 23.6), {}, UV_CAPE)
        if cid == "umbrakin_female":
            add("cloak", "cloak_tatter_l", (1.6, 2.1, 2.8), (4.0, 2.9, 5.2), {}, UV_CAPE)
            add("cloak", "cloak_tatter_r", (-4.0, 2.1, 2.8), (-1.6, 2.9, 5.2), {}, UV_CAPE)

    # Halo & Wings (Seraphim Male)
    if spec["has_halo"]:
        add("halo", "halo_front", (-3.2, -3.2, 34.4), (3.2, -2.2, 35.4), {}, UV_ACCENT)
        add("halo", "halo_back", (-3.2, 2.2, 34.4), (3.2, 3.2, 35.4), {}, UV_ACCENT)
        add("halo", "halo_left", (2.2, -2.4, 34.4), (3.2, 2.4, 35.4), {}, UV_ACCENT)
        add("halo", "halo_right", (-3.2, -2.4, 34.4), (-2.2, 2.4, 35.4), {}, UV_ACCENT)

    if spec["has_wings"]:
        for side, sgn, bname in (("l", 1.0, "wing_l"), ("r", -1.0, "wing_r")):
            x0, x1 = (2.0, 6.0) if sgn > 0 else (-6.0, -2.0)
            add(bname, f"wing_{side}_inner", (x0, 2.2, 16.0), (x1, 3.4, 24.5), {}, UV_ATTACH_1)
            x2, x3 = (5.5, 11.5) if sgn > 0 else (-11.5, -5.5)
            add(bname, f"wing_{side}_mid", (x2, 2.6, 17.5), (x3, 3.8, 27.0), {}, UV_ATTACH_1)
            x4, x5 = (10.5, 15.5) if sgn > 0 else (-15.5, -10.5)
            add(bname, f"wing_{side}_outer", (x4, 3.0, 20.0), (x5, 4.1, 29.0), {}, UV_ATTACH_2)

    return parts


# ---------------------------------------------------------------------------
# 12 Keyframe Animations (Authoring & Baking into Blender 5.3 Actions)
# ---------------------------------------------------------------------------

def _key_pose(arm_obj: bpy.types.Object, frame: float, bone_poses: dict[str, dict[str, tuple[float, float, float]]]):
    for bname, channels in bone_poses.items():
        pb = arm_obj.pose.bones.get(bname)
        if not pb:
            continue
        if "rot" in channels:
            rx, ry, rz = channels["rot"]
            pb.rotation_euler = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ")
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        if "loc" in channels:
            lx, ly, lz = channels["loc"]
            pb.location = (lx * PX, ly * PX, lz * PX)
            pb.keyframe_insert(data_path="location", frame=frame)


def _reset_pose(arm_obj: bpy.types.Object):
    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def author_12_animations(arm_obj: bpy.types.Object, cid: str) -> dict[str, int]:
    """
    Create all 12 keyframe animations on `arm_obj`.
    Returns {anim_name: preview_hero_frame} for the 12-pose animation strip.
    """
    if not arm_obj.animation_data:
        arm_obj.animation_data_create()

    # Define keyframes in (frame, {bone: {"rot": (rx,ry,rz deg), "loc": (lx,ly,lz px)}})
    # Reminder: Blender Z-up: +X rot pitches forward/down, +Z rot yaws left, +Y rot rolls
    clips: dict[str, tuple[int, list[tuple[int, dict[str, Any]]]]] = {
        "idle": (13, [
            (1,  {"chest": {"rot": (0, 0, 0)}, "arm_l": {"rot": (2, -3, 0)}, "arm_r": {"rot": (-2, 3, 0)}, "cloak": {"rot": (4, 0, 0)}, "wing_l": {"rot": (0, 0, -6)}, "wing_r": {"rot": (0, 0, 6)}, "halo": {"loc": (0, 0, 0)}}),
            (25, {"chest": {"rot": (2.5, 0, 0)}, "arm_l": {"rot": (-2, -5, 0)}, "arm_r": {"rot": (2, 5, 0)}, "cloak": {"rot": (7, 0, 0)}, "wing_l": {"rot": (0, 0, -12)}, "wing_r": {"rot": (0, 0, 12)}, "halo": {"loc": (0, 0, 0.7)}}),
            (49, {"chest": {"rot": (0, 0, 0)}, "arm_l": {"rot": (2, -3, 0)}, "arm_r": {"rot": (-2, 3, 0)}, "cloak": {"rot": (4, 0, 0)}, "wing_l": {"rot": (0, 0, -6)}, "wing_r": {"rot": (0, 0, 6)}, "halo": {"loc": (0, 0, 0)}}),
        ]),
        "walk": (7, [
            (1,  {"hip": {"loc": (0, 0, 0)}, "waist": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, -3, 0)}, "arm_r": {"rot": (0, 3, 0)}, "cloak": {"rot": (8, 0, 0)}}),
            (7,  {"hip": {"loc": (0, 0, 0.7)}, "waist": {"rot": (0, 0, -6)}, "leg_l": {"rot": (28, 0, 0)}, "leg_r": {"rot": (-28, 0, 0)}, "arm_l": {"rot": (-26, -3, 0)}, "arm_r": {"rot": (26, 3, 0)}, "cloak": {"rot": (14, 0, 0)}}),
            (13, {"hip": {"loc": (0, 0, 0)}, "waist": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, -3, 0)}, "arm_r": {"rot": (0, 3, 0)}, "cloak": {"rot": (10, 0, 0)}}),
            (19, {"hip": {"loc": (0, 0, 0.7)}, "waist": {"rot": (0, 0, 6)}, "leg_l": {"rot": (-28, 0, 0)}, "leg_r": {"rot": (28, 0, 0)}, "arm_l": {"rot": (26, -3, 0)}, "arm_r": {"rot": (-26, 3, 0)}, "cloak": {"rot": (14, 0, 0)}}),
            (25, {"hip": {"loc": (0, 0, 0)}, "waist": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, -3, 0)}, "arm_r": {"rot": (0, 3, 0)}, "cloak": {"rot": (8, 0, 0)}}),
        ]),
        "run": (5, [
            (1,  {"hip": {"loc": (0, 0, 0.4)}, "chest": {"rot": (14, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, -5, 0)}, "arm_r": {"rot": (0, 5, 0)}, "cloak": {"rot": (28, 0, 0)}}),
            (5,  {"hip": {"loc": (0, 0, 1.4)}, "chest": {"rot": (16, 0, -10)}, "leg_l": {"rot": (45, 0, 0)}, "leg_r": {"rot": (-42, 0, 0)}, "arm_l": {"rot": (-44, -6, 0)}, "arm_r": {"rot": (44, 6, 0)}, "cloak": {"rot": (38, 0, 0)}}),
            (9,  {"hip": {"loc": (0, 0, 0.4)}, "chest": {"rot": (14, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, -5, 0)}, "arm_r": {"rot": (0, 5, 0)}, "cloak": {"rot": (30, 0, 0)}}),
            (13, {"hip": {"loc": (0, 0, 1.4)}, "chest": {"rot": (16, 0, 10)}, "leg_l": {"rot": (-42, 0, 0)}, "leg_r": {"rot": (45, 0, 0)}, "arm_l": {"rot": (44, -6, 0)}, "arm_r": {"rot": (-44, 6, 0)}, "cloak": {"rot": (38, 0, 0)}}),
            (17, {"hip": {"loc": (0, 0, 0.4)}, "chest": {"rot": (14, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, -5, 0)}, "arm_r": {"rot": (0, 5, 0)}, "cloak": {"rot": (28, 0, 0)}}),
        ]),
        "jump": (11, [
            (1,  {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}}),
            (4,  {"hip": {"loc": (0, 0, -2.0)}, "chest": {"rot": (14, 0, 0)}, "leg_l": {"rot": (-18, 0, 0)}, "leg_r": {"rot": (-18, 0, 0)}, "arm_l": {"rot": (25, -8, 0)}, "arm_r": {"rot": (25, 8, 0)}}),
            (11, {"hip": {"loc": (0, 0, 4.5)}, "chest": {"rot": (-8, 0, 0)}, "leg_l": {"rot": (-25, 0, 0)}, "leg_r": {"rot": (22, 0, 0)}, "arm_l": {"rot": (-110, -14, 0)}, "arm_r": {"rot": (-110, 14, 0)}, "wing_l": {"rot": (0, 0, -25)}, "wing_r": {"rot": (0, 0, 25)}, "cloak": {"rot": (22, 0, 0)}}),
            (15, {"hip": {"loc": (0, 0, 4.0)}, "chest": {"rot": (-5, 0, 0)}, "leg_l": {"rot": (-20, 0, 0)}, "leg_r": {"rot": (18, 0, 0)}, "arm_l": {"rot": (-95, -16, 0)}, "arm_r": {"rot": (-95, 16, 0)}, "wing_l": {"rot": (0, 0, -22)}, "wing_r": {"rot": (0, 0, 22)}, "cloak": {"rot": (26, 0, 0)}}),
        ]),
        "fall": (8, [
            (1,  {"hip": {"loc": (0, 0, 2.5)}, "chest": {"rot": (-6, 0, 0)}, "arm_l": {"rot": (-75, -24, 0)}, "arm_r": {"rot": (-75, 24, 0)}, "leg_l": {"rot": (16, 0, 0)}, "leg_r": {"rot": (-22, 0, 0)}, "cloak": {"rot": (45, 0, 0)}, "wing_l": {"rot": (0, 0, -28)}, "wing_r": {"rot": (0, 0, 28)}}),
            (8,  {"hip": {"loc": (0, 0, 3.0)}, "chest": {"rot": (-4, 0, 0)}, "arm_l": {"rot": (-88, -28, 0)}, "arm_r": {"rot": (-88, 28, 0)}, "leg_l": {"rot": (22, 0, 0)}, "leg_r": {"rot": (-16, 0, 0)}, "cloak": {"rot": (52, 0, 0)}, "wing_l": {"rot": (0, 0, -35)}, "wing_r": {"rot": (0, 0, 35)}}),
            (15, {"hip": {"loc": (0, 0, 2.5)}, "chest": {"rot": (-6, 0, 0)}, "arm_l": {"rot": (-75, -24, 0)}, "arm_r": {"rot": (-75, 24, 0)}, "leg_l": {"rot": (16, 0, 0)}, "leg_r": {"rot": (-22, 0, 0)}, "cloak": {"rot": (45, 0, 0)}, "wing_l": {"rot": (0, 0, -28)}, "wing_r": {"rot": (0, 0, 28)}}),
        ]),
        "landing": (5, [
            (1,  {"hip": {"loc": (0, 0, 1.5)}, "chest": {"rot": (5, 0, 0)}, "leg_l": {"rot": (-12, 0, 0)}, "leg_r": {"rot": (10, 0, 0)}, "arm_l": {"rot": (-40, -15, 0)}, "arm_r": {"rot": (-40, 15, 0)}}),
            (5,  {"hip": {"loc": (0, 0, -3.0)}, "chest": {"rot": (22, 0, 0)}, "leg_l": {"rot": (-26, 0, 0)}, "leg_r": {"rot": (20, 0, 0)}, "arm_l": {"rot": (20, -18, 0)}, "arm_r": {"rot": (20, 18, 0)}, "cloak": {"rot": (20, 0, 0)}}),
            (12, {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
        ]),
        "sneak": (15, [
            (1,  {"hip": {"loc": (0, 0, -2.5)}, "chest": {"rot": (24, 0, 0)}, "head": {"rot": (-20, 0, 0)}, "leg_l": {"rot": (-15, 0, 0)}, "leg_r": {"rot": (15, 0, 0)}, "arm_l": {"rot": (-18, -6, 0)}, "arm_r": {"rot": (-18, 6, 0)}, "cloak": {"rot": (16, 0, 0)}}),
            (15, {"hip": {"loc": (0, 0, -2.8)}, "chest": {"rot": (26, 0, -5)}, "head": {"rot": (-22, 0, 5)}, "leg_l": {"rot": (18, 0, 0)}, "leg_r": {"rot": (-18, 0, 0)}, "arm_l": {"rot": (-26, -6, 0)}, "arm_r": {"rot": (-10, 6, 0)}, "cloak": {"rot": (20, 0, 0)}}),
            (29, {"hip": {"loc": (0, 0, -2.5)}, "chest": {"rot": (24, 0, 0)}, "head": {"rot": (-20, 0, 0)}, "leg_l": {"rot": (-15, 0, 0)}, "leg_r": {"rot": (15, 0, 0)}, "arm_l": {"rot": (-18, -6, 0)}, "arm_r": {"rot": (-18, 6, 0)}, "cloak": {"rot": (16, 0, 0)}}),
        ]),
        "turn": (7, [
            (1,  {"root": {"rot": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}}),
            (7,  {"root": {"rot": (0, 0, -35)}, "chest": {"rot": (4, 0, -18)}, "head": {"rot": (0, 0, -12)}, "leg_l": {"rot": (16, 0, 0)}, "leg_r": {"rot": (-16, 0, 0)}, "arm_l": {"rot": (-15, -6, 0)}, "arm_r": {"rot": (15, 6, 0)}, "cloak": {"rot": (12, 0, 15)}}),
            (13, {"root": {"rot": (0, 0, -70)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
        ]),
        "equip_interact": (8, [
            (1,  {"chest": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}}),
            (8,  {"chest": {"rot": (6, 0, 12)}, "head": {"rot": (8, 0, -6)}, "arm_r": {"rot": (-78, 10, -12)}, "arm_l": {"rot": (-18, -6, 0)}}),
            (15, {"chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}}),
        ]),
        "rpg_skill": (13, [
            (1,  {"chest": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "halo": {"loc": (0, 0, 0)}}),
            (7,  {"hip": {"loc": (0, 0, -1.0)}, "chest": {"rot": (-12, 0, -22)}, "arm_l": {"rot": (-55, -20, 0)}, "arm_r": {"rot": (-125, 18, 0)}, "wing_l": {"rot": (0, 0, -30)}, "wing_r": {"rot": (0, 0, 30)}, "halo": {"loc": (0, 0, 1.5)}}),
            (13, {"hip": {"loc": (0, 0, 0.5)}, "chest": {"rot": (16, 0, 26)}, "arm_l": {"rot": (24, -14, 0)}, "arm_r": {"rot": (-95, 12, 22)}, "leg_l": {"rot": (-18, 0, 0)}, "leg_r": {"rot": (20, 0, 0)}, "wing_l": {"rot": (0, 0, -18)}, "wing_r": {"rot": (0, 0, 18)}, "cloak": {"rot": (32, 0, -12)}, "halo": {"loc": (0, 0, 2.0)}}),
            (22, {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "wing_l": {"rot": (0, 0, -6)}, "wing_r": {"rot": (0, 0, 6)}, "cloak": {"rot": (4, 0, 0)}, "halo": {"loc": (0, 0, 0)}}),
        ]),
        "dash": (7, [
            (1,  {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}}),
            (7,  {"hip": {"loc": (0, -3.0, -1.5)}, "chest": {"rot": (32, 0, 0)}, "head": {"rot": (-26, 0, 0)}, "arm_l": {"rot": (58, -14, 0)}, "arm_r": {"rot": (58, 14, 0)}, "leg_l": {"rot": (-32, 0, 0)}, "leg_r": {"rot": (38, 0, 0)}, "cloak": {"rot": (58, 0, 0)}, "wing_l": {"rot": (15, 0, -24)}, "wing_r": {"rot": (15, 0, 24)}}),
            (13, {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "cloak": {"rot": (4, 0, 0)}, "wing_l": {"rot": (0, 0, -6)}, "wing_r": {"rot": (0, 0, 6)}}),
        ]),
        "defeat": (25, [
            (1,  {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}}),
            (10, {"hip": {"loc": (0, 1.5, -4.5)}, "chest": {"rot": (28, 0, 10)}, "head": {"rot": (22, 0, 0)}, "leg_l": {"rot": (-55, 0, 0)}, "leg_r": {"rot": (-55, 0, 0)}, "arm_l": {"rot": (-25, -18, 0)}, "arm_r": {"rot": (-25, 18, 0)}}),
            (25, {"hip": {"loc": (0, 2.0, -9.5)}, "chest": {"rot": (78, 8, 0)}, "head": {"rot": (25, 0, 15)}, "leg_l": {"rot": (-82, 0, 0)}, "leg_r": {"rot": (-78, 0, 0)}, "arm_l": {"rot": (40, -35, 0)}, "arm_r": {"rot": (45, 35, 0)}, "cloak": {"rot": (18, 0, 0)}, "wing_l": {"rot": (25, 0, -30)}, "wing_r": {"rot": (25, 0, 30)}, "halo": {"loc": (0, 0, -2.0)}}),
            (29, {"hip": {"loc": (0, 2.0, -9.5)}, "chest": {"rot": (78, 8, 0)}, "head": {"rot": (25, 0, 15)}, "leg_l": {"rot": (-82, 0, 0)}, "leg_r": {"rot": (-78, 0, 0)}, "arm_l": {"rot": (40, -35, 0)}, "arm_r": {"rot": (45, 35, 0)}, "cloak": {"rot": (18, 0, 0)}, "wing_l": {"rot": (25, 0, -30)}, "wing_r": {"rot": (25, 0, 30)}, "halo": {"loc": (0, 0, -2.0)}}),
        ]),
    }

    hero_frames: dict[str, int] = {}
    for anim_name, (hero_fr, kf_list) in clips.items():
        act_name = f"{arm_obj.name}|{anim_name}"
        if act_name in bpy.data.actions:
            bpy.data.actions.remove(bpy.data.actions[act_name])
        act = bpy.data.actions.new(act_name)
        act.use_fake_user = True
        act["r5_anim_owner"] = arm_obj.name
        act["r5_anim_name"] = anim_name
        arm_obj.animation_data.action = act
        if hasattr(act, "slots") and len(act.slots) == 0:
            slot = act.slots.new(id_type="OBJECT", name=arm_obj.name)
            arm_obj.animation_data.action_slot = slot

        _reset_pose(arm_obj)
        for fr, pose_dict in kf_list:
            _key_pose(arm_obj, fr, pose_dict)
        hero_frames[anim_name] = hero_fr

    _reset_pose(arm_obj)
    arm_obj.animation_data.action = None
    return hero_frames


# ---------------------------------------------------------------------------
# Studio Lighting, Rendering & Contact Sheet Stitching
# ---------------------------------------------------------------------------

def setup_studio_scene(sc: bpy.types.Scene) -> tuple[bpy.types.Object, bpy.types.Object]:
    sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("R5_Studio_World")
    sc.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.06, 0.065, 0.08, 1.0)
        bg.inputs["Strength"].default_value = 0.7

    def add_light(name: str, ltype: str, loc: tuple[float, float, float], rot_deg: tuple[float, float, float], energy: float, color=(1, 1, 1)):
        ldata = bpy.data.lights.new(name, type=ltype)
        ldata.energy = energy
        ldata.color = color
        if ltype == "AREA":
            ldata.size = 3.0
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        lobj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
        sc.collection.objects.link(lobj)

    add_light("Key_Light", "AREA", (-2.2, -3.0, 3.2), (55, 0, -35), 140.0, (1.0, 0.97, 0.92))
    add_light("Fill_Light", "AREA", (2.5, -2.5, 2.2), (65, 0, 42), 65.0, (0.85, 0.92, 1.0))
    add_light("Rim_Light", "AREA", (0.0, 2.8, 3.0), (-55, 0, 180), 95.0, (0.95, 0.98, 1.0))

    cam_data = bpy.data.cameras.new("R5_Cam")
    cam_data.lens = 45.0
    cam_obj = bpy.data.objects.new("R5_Cam", cam_data)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj
    return cam_obj, world


def point_camera(cam_obj: bpy.types.Object, loc: tuple[float, float, float], target: tuple[float, float, float]):
    cam_obj.location = loc
    direction = Vector(target) - Vector(loc)
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = rot_quat.to_euler()


def render_image(sc: bpy.types.Scene, out_path: str, res_x: int, res_y: int) -> None:
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


def stitch_grid_png(tile_paths: list[list[str]], out_path: str, cell_w: int, cell_h: int) -> None:
    """Stitch a 2D grid of PNGs using Blender's Image API (zero external PIL dependency)."""
    rows = len(tile_paths)
    cols = max(len(r) for r in tile_paths)
    total_w = cols * cell_w
    total_h = rows * cell_h
    out_buf = [0.08] * (total_w * total_h * 4)

    for r_idx, row in enumerate(tile_paths):
        for c_idx, p in enumerate(row):
            if not os.path.exists(p):
                continue
            img = bpy.data.images.load(p)
            img.colorspace_settings.name = "sRGB"
            px = list(img.pixels)
            iw, ih = img.size[0], img.size[1]
            y_dest_top = r_idx * cell_h
            x_dest_left = c_idx * cell_w
            for y in range(min(ih, cell_h)):
                y_out_bl = (total_h - 1) - (y_dest_top + y)
                y_in_bl = (ih - 1) - y
                src_off = y_in_bl * iw * 4
                dst_off = (y_out_bl * total_w + x_dest_left) * 4
                span = min(iw, cell_w) * 4
                out_buf[dst_off:dst_off + span] = px[src_off:src_off + span]
            bpy.data.images.remove(img)

    out_img = bpy.data.images.new("StitchedSheet", width=total_w, height=total_h, alpha=True)
    out_img.colorspace_settings.name = "sRGB"
    out_img.pixels.foreach_set(out_buf)
    out_img.filepath_raw = out_path
    out_img.file_format = "PNG"
    out_img.save()
    bpy.data.images.remove(out_img)


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def main():
    summary: list[dict[str, Any]] = []
    comp_grid: list[list[str]] = []
    anim_grid: list[list[str]] = []

    anim_order = [
        "idle", "walk", "run", "jump", "fall", "landing",
        "sneak", "turn", "equip_interact", "rpg_skill", "dash", "defeat",
    ]

    for spec in PILOTS:
        cid = spec["id"]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.fps = FPS

        tex_path = os.path.join(DIR_TEX, f"{cid}_128.png")
        blend_path = os.path.join(DIR_BLEND, f"{cid}_r5_rigged.blend")
        bb_path = os.path.join(DIR_BB, f"{cid}.bbmodel")

        _, mat = build_pilot_texture(spec, tex_path)
        arm_obj = create_rig_armature(sc, cid, spec["slim"])
        parts = build_pilot_geometry(sc, arm_obj, spec, mat)
        hero_frames = author_12_animations(arm_obj, cid)

        cam_obj, _ = setup_studio_scene(sc)

        # Save clean rigged .blend
        bpy.ops.wm.save_as_mainfile(filepath=blend_path)

        # Export .bbmodel 4.10
        bb_doc = export_rigged_character_to_bbmodel(arm_obj, bb_path, tex_path, cid, TEX_W, TEX_H, FPS)

        # Render Face Close-Up + Front / Side / Back / 3/4
        _reset_pose(arm_obj)
        arm_obj.animation_data.action = None
        bpy.context.view_layer.update()

        views = [
            ("face",  (0.0, -1.65, 1.78), (0.0, 0.0, 1.74), 52.0),
            ("front", (0.0, -3.8, 1.15),  (0.0, 0.0, 1.08), 45.0),
            ("side",  (-3.8, 0.0, 1.15),  (0.0, 0.0, 1.08), 45.0),
            ("back",  (0.0, 3.8, 1.15),   (0.0, 0.0, 1.08), 45.0),
            ("3q",    (-2.9, -2.9, 1.55), (0.0, 0.0, 1.05), 45.0),
        ]
        row_comp = []
        for vname, cloc, ctgt, lens in views:
            cam_obj.data.lens = lens
            point_camera(cam_obj, cloc, ctgt)
            out_p = os.path.join(DIR_TMP, f"{cid}_{vname}.png")
            render_image(sc, out_p, 384, 384)
            row_comp.append(out_p)
        comp_grid.append(row_comp)

        # Render 12-pose animation strip
        cam_obj.data.lens = 42.0
        point_camera(cam_obj, (-2.8, -3.2, 1.55), (0.0, 0.0, 1.02))
        row_anim = []
        for aname in anim_order:
            act = bpy.data.actions.get(f"{arm_obj.name}|{aname}")
            arm_obj.animation_data.action = act
            if act and hasattr(act, "slots") and len(act.slots) > 0:
                arm_obj.animation_data.action_slot = act.slots[0]
            sc.frame_set(hero_frames[aname])
            bpy.context.view_layer.update()
            out_a = os.path.join(DIR_TMP, f"{cid}_anim_{aname}.png")
            render_image(sc, out_a, 256, 256)
            row_anim.append(out_a)
        anim_grid.append(row_anim)

        summary.append({
            "id": cid,
            "tex": tex_path,
            "blend": blend_path,
            "bbmodel": bb_path,
            "mesh_parts": len(parts),
            "bones": len(arm_obj.data.bones),
            "bb_elements": len(bb_doc["elements"]),
            "bb_animations": [a["name"] for a in bb_doc["animations"]],
        })

    # Stitch comparison sheets
    comp_sheet_path = os.path.join(DIR_RENDERS, "pilot3_face_and_rig_comparison.png")
    anim_sheet_path = os.path.join(DIR_RENDERS, "pilot3_animations_sheet.png")
    stitch_grid_png(comp_grid, comp_sheet_path, 384, 384)
    stitch_grid_png(anim_grid, anim_sheet_path, 256, 256)

    manifest_path = os.path.join(R5_DIR, "manifests", "R5_PILOT3_BUILD_MANIFEST.json")
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({
            "pilots": summary,
            "comparison_sheet": comp_sheet_path,
            "animations_sheet": anim_sheet_path,
        }, f, indent=2)


if __name__ == "__main__":
    import traceback
    log_p = os.path.join(R5_SCRIPT_DIR, "run_log.txt")
    try:
        with open(log_p, "w", encoding="utf-8") as lf:
            lf.write("R5 build started\n")
        main()
        with open(log_p, "a", encoding="utf-8") as lf:
            lf.write("R5 build COMPLETE\n")
    except Exception:
        with open(log_p, "a", encoding="utf-8") as lf:
            lf.write(traceback.format_exc())
        raise
