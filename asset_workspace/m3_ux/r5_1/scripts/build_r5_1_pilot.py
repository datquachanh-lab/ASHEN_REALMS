"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R5.1 Pilot 6 + 3 Armored
==================================================================
1. Crisp 16x16 Minecraft-style face grid upscaled 2x nearest-neighbor onto
   the 32x32 UV_FACE tile (2x2 texel MC blocks, ZERO semi-realistic noses,
   ZERO curved lips, ZERO portrait noise, ZERO 1px barcode hair stripes).
2. Builds 6 Pilot Characters:
   - human_male, human_female, seraphim_male, seraphim_female,
     umbrakin_female, drakari_male
3. Fixes R5-ANIM-001 (`turn`, `equip_interact`, `rpg_skill` upright yaw/pose).
4. Builds 3 Armored Models:
   - human_male_vanguard_t1, human_male_vanguard_t7, umbrakin_female_vanguard_t1
5. Renders in BRIGHT DAYLIGHT STUDIO LIGHTING:
   - r5_1_pilot6_daylight_sheet.png (Face, Front, 3/4, Side, Back)
   - r5_1_armor3_daylight_sheet.png (Front, 3/4, Side, Walk)
   - r5_1_distance_readability.png (1x / 0.5x / 0.25x scale readability)
   - r5_1_animations_upright_sheet.png (idle, walk, run, turn, equip_interact, rpg_skill, dash)
   - r5_1_face_before_after_comparison.png (R5 Before vs R5.1 After vs VREF-UI-MAIN)

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/r5_1/scripts/build_r5_1_pilot.py
"""

from __future__ import annotations

import json
import math
import os
import sys
from typing import Any

import bpy
from mathutils import Euler, Vector

R51_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R51_DIR = os.path.dirname(R51_SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R51_DIR)
R5_DIR = os.path.join(M3_UX_DIR, "r5")
R5_SCRIPT_DIR = os.path.join(R5_DIR, "scripts")
VREF_UI_DIR = os.path.join(M3_UX_DIR, "staging", "VREF-UI-MAIN")

for p in (R5_SCRIPT_DIR, R51_SCRIPT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from export_r5_bbmodel import export_rigged_character_to_bbmodel
import build_r5_pilot_characters as r5c
import build_r5_armor_pilot as r5a

DIR_TEX_CHAR = os.path.join(R51_DIR, "textures", "characters")
DIR_TEX_ARMOR = os.path.join(R51_DIR, "textures", "armor")
DIR_BLEND_CHAR = os.path.join(R51_DIR, "blender", "characters")
DIR_BLEND_ARMOR = os.path.join(R51_DIR, "blender", "armor")
DIR_BB_CHAR = os.path.join(R51_DIR, "bbmodel", "characters")
DIR_BB_ARMOR = os.path.join(R51_DIR, "bbmodel", "armor")
DIR_RENDERS = os.path.join(R51_DIR, "renders")
DIR_TMP = os.path.join(R51_DIR, "renders", "_tmp")
DIR_MANIFESTS = os.path.join(R51_DIR, "manifests")

for d in (
    DIR_TEX_CHAR, DIR_TEX_ARMOR,
    DIR_BLEND_CHAR, DIR_BLEND_ARMOR,
    DIR_BB_CHAR, DIR_BB_ARMOR,
    DIR_RENDERS, DIR_TMP, DIR_MANIFESTS,
):
    os.makedirs(d, exist_ok=True)

PX = 0.0625
TEX_W = 128
TEX_H = 128
FPS = 24


# ---------------------------------------------------------------------------
# 16x16 Minecraft-Style Face Grid (Upscaled 2x Nearest-Neighbor to 32x32)
# ---------------------------------------------------------------------------

class FaceGrid16:
    """16x16 top-left origin pixel grid for crisp 2x2 MC-block faces."""

    def __init__(self, base_rgb: tuple[int, int, int]):
        self.grid: list[list[tuple[int, int, int]]] = [
            [base_rgb for _ in range(16)] for _ in range(16)
        ]

    def set(self, x: int, y: int, rgb: tuple[int, int, int]) -> None:
        if 0 <= x < 16 and 0 <= y < 16:
            self.grid[y][x] = rgb

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        for y in range(max(0, y0), min(16, y1 + 1)):
            for x in range(max(0, x0), min(16, x1 + 1)):
                self.grid[y][x] = rgb

    def sample_32(self, lx: int, ly: int, _w: int, _h: int) -> tuple[int, int, int]:
        return self.grid[ly // 2][lx // 2]


def _paint_mc_eye(
    fg: FaceGrid16,
    x_left: int,
    y_top: int,
    is_left_eye: bool,
    sclera: tuple[int, int, int],
    iris: tuple[int, int, int],
    pupil: tuple[int, int, int],
    glint: tuple[int, int, int] = (255, 255, 255),
) -> None:
    """
    Paint a crisp 3x2 MC-px eye with 1-block highlight, sclera, iris, and pupil.
    Left eye (viewer's left): sclera on outer left, iris+pupil inner right.
    Right eye (viewer's right): iris+pupil inner left, sclera on outer right.
    """
    if is_left_eye:
        fg.set(x_left, y_top, sclera)
        fg.set(x_left, y_top + 1, sclera)
        fg.set(x_left + 1, y_top, glint)
        fg.set(x_left + 1, y_top + 1, iris)
        fg.set(x_left + 2, y_top, iris)
        fg.set(x_left + 2, y_top + 1, pupil)
    else:
        fg.set(x_left, y_top, iris)
        fg.set(x_left, y_top + 1, pupil)
        fg.set(x_left + 1, y_top, glint)
        fg.set(x_left + 1, y_top + 1, iris)
        fg.set(x_left + 2, y_top, sclera)
        fg.set(x_left + 2, y_top + 1, sclera)


def _paint_blocky_hair_tile(hi_hex: str, mid_hex: str, lo_hex: str):
    """2x2/4x4 blocky MC hair clusters — ZERO 1px vertical barcode stripes."""
    hi = r5c._hex(hi_hex)
    mid = r5c._hex(mid_hex)
    lo = r5c._hex(lo_hex)

    def fn(lx: int, ly: int, _w: int, _h: int) -> tuple[int, int, int]:
        cx = lx // 4
        cy = ly // 4
        h = (cx * 7 + cy * 13) % 5
        if h == 0:
            return hi
        if h in (1, 2):
            return mid
        return lo

    return fn


def _paint_clean_skin_tile(hi_hex: str, mid_hex: str, lo_hex: str):
    """Clean 2x2 blocky Minecraft skin tile without vertical gradient banding."""
    mid = r5c._hex(mid_hex)
    lo = r5c._hex(lo_hex)

    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
        if lx < 2 or lx >= w - 2 or ly >= h - 2:
            return lo
        return mid

    return fn


# ---------------------------------------------------------------------------
# 6 Pilot 16x16 Faces (Strict §3 DO/DO NOT Compliance)
# ---------------------------------------------------------------------------

def _face_human_male(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#C88A60")
    skin_nose = r5c._hex("#AF724A")
    skin_jaw = r5c._hex("#945B38")
    hair_hi = r5c._hex("#68412B")
    hair_mid = r5c._hex("#4E2F1E")
    hair_lo = r5c._hex("#351E12")
    brow_col = r5c._hex("#2E1A0F")
    mouth_col = r5c._hex("#7D472D")

    fg = FaceGrid16(skin_base)
    # Clean jaw frame
    fg.rect(0, 15, 15, 15, skin_jaw)
    # Blocky hair bangs (no 1px barcode stripes)
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(2, 0, 5, 1, hair_hi)
    fg.rect(10, 0, 13, 1, hair_hi)
    fg.rect(0, 3, 2, 3, hair_lo)
    fg.rect(5, 3, 7, 3, hair_lo)
    fg.rect(10, 3, 12, 3, hair_lo)
    fg.rect(14, 3, 15, 3, hair_lo)
    # Sideburns
    fg.rect(0, 3, 0, 6, hair_lo)
    fg.rect(15, 3, 15, 6, hair_lo)
    # Straight 1-row brows
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    # 3x2 MC eyes with 1-block highlight
    _paint_mc_eye(fg, 3, 7, True, r5c._hex("#F8FAFC"), r5c._hex("#6B4229"), r5c._hex("#1E120C"))
    _paint_mc_eye(fg, 10, 7, False, r5c._hex("#F8FAFC"), r5c._hex("#6B4229"), r5c._hex("#1E120C"))
    # Subtle 1-tone nose hint (no long vertical line)
    fg.rect(7, 10, 8, 10, skin_nose)
    # Minimal 1-row horizontal mouth
    fg.rect(6, 12, 9, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_human_female(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#DFAA84")
    skin_nose = r5c._hex("#C78E68")
    skin_jaw = r5c._hex("#AE7450")
    hair_hi = r5c._hex("#704732")
    hair_mid = r5c._hex("#543322")
    hair_lo = r5c._hex("#3A2114")
    brow_col = r5c._hex("#3A2114")
    mouth_col = r5c._hex("#9E5E48")

    fg = FaceGrid16(skin_base)
    fg.rect(0, 15, 15, 15, skin_jaw)
    # Layered female bangs + side locks
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(3, 0, 6, 1, hair_hi)
    fg.rect(10, 0, 13, 1, hair_hi)
    fg.rect(0, 3, 2, 3, hair_lo)
    fg.rect(3, 3, 4, 3, hair_mid)
    fg.rect(12, 3, 15, 3, hair_lo)
    fg.rect(0, 4, 1, 13, hair_mid)
    fg.rect(14, 4, 15, 13, hair_mid)
    fg.set(0, 13, hair_lo)
    fg.set(15, 13, hair_lo)
    # Straight 1-row brows
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    # 3x2 MC eyes
    _paint_mc_eye(fg, 3, 7, True, r5c._hex("#FFFFFF"), r5c._hex("#5B3724"), r5c._hex("#1A0F0A"))
    _paint_mc_eye(fg, 10, 7, False, r5c._hex("#FFFFFF"), r5c._hex("#5B3724"), r5c._hex("#1A0F0A"))
    # Subtle 1-tone nose hint
    fg.rect(7, 10, 8, 10, skin_nose)
    # Minimal 1-row mouth
    fg.rect(7, 12, 8, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_seraphim_male(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_top = r5c._hex("#7C5030")   # hood shadow at top
    skin_base = r5c._hex("#A87248")
    skin_nose = r5c._hex("#8E5C38")
    skin_jaw = r5c._hex("#6E4426")
    brow_col = r5c._hex("#4E2E18")
    mouth_col = r5c._hex("#6E4426")

    fg = FaceGrid16(skin_base)
    fg.rect(0, 0, 15, 2, skin_top)
    fg.rect(0, 15, 15, 15, skin_jaw)
    # Straight 1-row brows
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    # Glowing golden-amber 3x2 MC eyes with bright core
    _paint_mc_eye(fg, 3, 7, True, r5c._hex("#FEF08A"), r5c._hex("#F59E0B"), r5c._hex("#D97706"))
    _paint_mc_eye(fg, 10, 7, False, r5c._hex("#FEF08A"), r5c._hex("#F59E0B"), r5c._hex("#D97706"))
    # Subtle 1-tone nose hint
    fg.rect(7, 10, 8, 10, skin_nose)
    # Minimal 1-row mouth
    fg.rect(6, 12, 9, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_seraphim_female(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#DFB08C")
    skin_nose = r5c._hex("#C4926E")
    skin_jaw = r5c._hex("#A87654")
    hair_hi = r5c._hex("#FDE68A")
    hair_mid = r5c._hex("#F3C669")
    hair_lo = r5c._hex("#D9A443")
    brow_col = r5c._hex("#8A6024")
    mouth_col = r5c._hex("#9E664E")

    fg = FaceGrid16(skin_base)
    fg.rect(0, 15, 15, 15, skin_jaw)
    # Blonde bangs peeking asymmetrically under ivory hood
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(0, 3, 5, 3, hair_mid)
    fg.rect(0, 4, 3, 4, hair_lo)
    fg.rect(2, 1, 4, 2, hair_hi)
    fg.rect(0, 4, 1, 12, hair_mid)
    fg.rect(14, 3, 15, 10, hair_lo)
    # Straight 1-row brows
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    # Warm golden-amber 3x2 MC eyes
    _paint_mc_eye(fg, 3, 7, True, r5c._hex("#FFFFFF"), r5c._hex("#D97706"), r5c._hex("#78350F"))
    _paint_mc_eye(fg, 10, 7, False, r5c._hex("#FFFFFF"), r5c._hex("#D97706"), r5c._hex("#78350F"))
    # Subtle 1-tone nose hint
    fg.rect(7, 10, 8, 10, skin_nose)
    # Minimal 1-row mouth
    fg.rect(7, 12, 8, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_umbrakin_female(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#D6C6EE")
    skin_nose = r5c._hex("#BDA8DE")
    skin_jaw = r5c._hex("#A48CC9")
    hair_hi = r5c._hex("#F8FAFC")
    hair_mid = r5c._hex("#DCE3EE")
    hair_lo = r5c._hex("#A8B4C7")
    brow_col = r5c._hex("#5B4A7E")
    mouth_col = r5c._hex("#9476B8")

    fg = FaceGrid16(skin_base)
    fg.rect(0, 15, 15, 15, skin_jaw)
    # Sleek silver-white hair bob (clean blocky clusters, ZERO barcode stripes)
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(2, 0, 5, 1, hair_hi)
    fg.rect(10, 0, 13, 1, hair_hi)
    fg.rect(0, 3, 3, 3, hair_lo)
    fg.rect(6, 3, 9, 3, hair_lo)
    fg.rect(12, 3, 15, 3, hair_lo)
    fg.rect(0, 3, 1, 15, hair_mid)
    fg.rect(14, 3, 15, 15, hair_mid)
    fg.rect(1, 5, 1, 14, hair_lo)
    fg.rect(14, 5, 14, 14, hair_lo)
    # Straight 1-row brows
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    # Luminous glowing purple 3x2 MC eyes
    _paint_mc_eye(fg, 3, 7, True, r5c._hex("#F3E8FF"), r5c._hex("#C026D3"), r5c._hex("#581C87"))
    _paint_mc_eye(fg, 10, 7, False, r5c._hex("#F3E8FF"), r5c._hex("#C026D3"), r5c._hex("#581C87"))
    # Ultra-subtle nose hint
    fg.rect(7, 10, 8, 10, skin_nose)
    # Minimal 1-row mouth
    fg.rect(7, 12, 8, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_drakari_male(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#D99B6C")
    skin_nose = r5c._hex("#AE7046")
    skin_jaw = r5c._hex("#945A34")
    scale_mid = r5c._hex("#991B1B")
    scale_hi = r5c._hex("#DC2626")
    scale_lo = r5c._hex("#450A0A")
    hair_hi = r5c._hex("#FDE047")
    hair_mid = r5c._hex("#F59E0B")
    hair_lo = r5c._hex("#B45309")
    mouth_col = r5c._hex("#7C3A23")

    fg = FaceGrid16(skin_base)
    fg.rect(0, 15, 9, 15, skin_jaw)
    # Left half (viewer's right, x=10..15) crimson-obsidian dragon scales
    fg.rect(10, 3, 15, 15, scale_mid)
    fg.rect(12, 4, 15, 6, scale_lo)
    fg.rect(11, 10, 13, 12, scale_hi)
    fg.rect(14, 13, 15, 15, scale_lo)
    # Fiery orange-gold hair bangs
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(2, 0, 5, 1, hair_hi)
    fg.rect(8, 0, 11, 1, hair_hi)
    fg.rect(0, 3, 3, 3, hair_lo)
    fg.rect(5, 3, 7, 3, hair_lo)
    fg.rect(9, 3, 11, 3, hair_lo)
    # Straight 1-row brows
    fg.rect(3, 5, 5, 5, r5c._hex("#451A03"))
    fg.rect(10, 5, 12, 5, scale_lo)
    # Right eye (human-amber) & Left eye (glowing dragon gold-red)
    _paint_mc_eye(fg, 3, 7, True, r5c._hex("#FEF3C7"), r5c._hex("#B45309"), r5c._hex("#291405"))
    _paint_mc_eye(fg, 10, 7, False, r5c._hex("#FEF08A"), r5c._hex("#EF4444"), r5c._hex("#7F1D1D"))
    # Subtle 1-tone nose hint
    fg.set(7, 10, skin_nose)
    fg.set(8, 10, scale_lo)
    # Minimal 1-row mouth
    fg.rect(6, 12, 9, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


# ---------------------------------------------------------------------------
# Pilot 6 Specs
# ---------------------------------------------------------------------------

PILOT6_SPECS: list[dict[str, Any]] = [
    {
        "id": "human_male",
        "label": "Human Male",
        "slim": False,
        "face_fn": _face_human_male,
        "skin": ("#E5B38E", "#D69E76", "#B87E58"),
        "hair": ("#68412B", "#4E2F1E", "#351E12"),
        "primary": ("#2563EB", "#1D4ED8", "#1E3A8A"),
        "secondary": ("#CBD5E1", "#94A3B8", "#64748B"),
        "trim": ("#FACC15", "#CA8A04", "#854D0E"),
        "boots": ("#6B4226", "#4A2C17", "#2E1A0C"),
        "legs": ("#334155", "#1E293B", "#0F172A"),
        "cape": ("#1D4ED8", "#1E3A8A", "#172554"),
        "chest_style": "human_surcoat",
        "has_cloak": True,
        "has_wings": False,
        "has_halo": False,
        "has_crown": False,
        "has_hood": False,
        "has_ponytail": False,
        "has_drakari": False,
    },
    {
        "id": "human_female",
        "label": "Human Female",
        "slim": True,
        "face_fn": _face_human_female,
        "skin": ("#F2CCB0", "#E2B493", "#C79370"),
        "hair": ("#704732", "#543322", "#3A2114"),
        "primary": ("#2563EB", "#1D4ED8", "#1E3A8A"),
        "secondary": ("#CBD5E1", "#94A3B8", "#64748B"),
        "trim": ("#FACC15", "#CA8A04", "#854D0E"),
        "boots": ("#6B4226", "#4A2C17", "#2E1A0C"),
        "legs": ("#334155", "#1E293B", "#0F172A"),
        "cape": ("#1D4ED8", "#1E3A8A", "#172554"),
        "chest_style": "human_surcoat",
        "has_cloak": True,
        "has_wings": False,
        "has_halo": False,
        "has_crown": False,
        "has_hood": False,
        "has_ponytail": True,
        "has_drakari": False,
    },
    {
        "id": "seraphim_male",
        "label": "Seraphim Male",
        "slim": False,
        "face_fn": _face_seraphim_male,
        "skin": ("#A87248", "#8E5C38", "#6E4426"),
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
        "has_ponytail": False,
        "has_drakari": False,
    },
    {
        "id": "seraphim_female",
        "label": "Seraphim Female",
        "slim": True,
        "face_fn": _face_seraphim_female,
        "skin": ("#DFB08C", "#C4926E", "#A87654"),
        "hair": ("#FDE68A", "#F3C669", "#D9A443"),
        "primary": ("#FAF7F0", "#E5DEC9", "#C7BCA1"),
        "secondary": ("#FAF7F0", "#E5DEC9", "#C7BCA1"),
        "trim": ("#FDE047", "#D4A024", "#926712"),
        "boots": ("#E5B45B", "#B98332", "#7C5219"),
        "legs": ("#F3EAD8", "#D6CBB4", "#B3A68B"),
        "cape": ("#FAF7F0", "#E5DEC9", "#C7BCA1"),
        "chest_style": "seraphim_bronze",
        "has_cloak": False,
        "has_wings": True,
        "has_halo": True,
        "has_crown": False,
        "has_hood": True,
        "has_ponytail": False,
        "has_drakari": False,
    },
    {
        "id": "umbrakin_female",
        "label": "Umbrakin Female",
        "slim": True,
        "face_fn": _face_umbrakin_female,
        "skin": ("#EAE0FA", "#D8C8F0", "#BAA4DB"),
        "hair": ("#FFFFFF", "#E2E8F0", "#B6C2D4"),
        "primary": ("#24193E", "#170F2B", "#0D0819"),
        "secondary": ("#38265E", "#24193E", "#140D24"),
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
        "has_ponytail": False,
        "has_drakari": False,
    },
    {
        "id": "drakari_male",
        "label": "Drakari Male",
        "slim": False,
        "face_fn": _face_drakari_male,
        "skin": ("#D99B6C", "#BF8052", "#945A34"),
        "hair": ("#FDE047", "#F59E0B", "#B45309"),
        "primary": ("#1E1B24", "#121017", "#09080D"),
        "secondary": ("#B91C1C", "#7F1D1D", "#450A0A"),
        "trim": ("#FACC15", "#CA8A04", "#854D0E"),
        "boots": ("#7F1D1D", "#450A0A", "#1C0505"),
        "legs": ("#1E1B24", "#121017", "#09080D"),
        "cape": ("#991B1B", "#7F1D1D", "#450A0A"),
        "chest_style": "drakari_plate",
        "has_cloak": False,
        "has_wings": False,
        "has_halo": False,
        "has_crown": False,
        "has_hood": False,
        "has_ponytail": False,
        "has_drakari": True,
    },
]


def build_r51_texture(spec: dict[str, Any], tex_path: str) -> tuple[bpy.types.Image, bpy.types.Material]:
    cid = spec["id"]
    canvas = r5c.PixelCanvas(TEX_W, TEX_H)

    canvas.fill_tile(r5c.UV_FACE, spec["face_fn"])
    canvas.fill_tile(r5c.UV_SKIN, _paint_clean_skin_tile(*spec["skin"]))
    canvas.fill_tile(r5c.UV_HAIR, _paint_blocky_hair_tile(*spec["hair"]))
    canvas.fill_tile(r5c.UV_HAIR_DARK, _paint_blocky_hair_tile(*spec["hair"]))

    if spec["chest_style"] == "human_surcoat":
        canvas.fill_tile(r5c.UV_PRIMARY, r5c._paint_fabric_tile(*spec["primary"], trim=spec["trim"][0]))
        canvas.fill_tile(r5c.UV_CHEST, r5c._paint_fabric_tile(*spec["primary"], emblem="human_surcoat"))
        canvas.fill_tile(r5c.UV_SECONDARY, r5c._paint_plate_tile(*spec["secondary"]))
    elif spec["chest_style"] == "umbrakin_void":
        canvas.fill_tile(r5c.UV_PRIMARY, r5c._paint_plate_tile(*spec["primary"], rune="#A855F7", style="umbrakin_void"))
        canvas.fill_tile(r5c.UV_CHEST, r5c._paint_plate_tile(*spec["primary"], rune="#C026D3", style="umbrakin_void"))
        canvas.fill_tile(r5c.UV_SECONDARY, r5c._paint_plate_tile(*spec["secondary"], rune="#9333EA"))
    elif spec["chest_style"] == "drakari_plate":
        canvas.fill_tile(r5c.UV_PRIMARY, r5c._paint_plate_tile(*spec["primary"], rune="#F59E0B", style="umbrakin_void"))
        canvas.fill_tile(r5c.UV_CHEST, r5c._paint_plate_tile(*spec["primary"], rune="#FACC15", style="umbrakin_void"))
        canvas.fill_tile(r5c.UV_SECONDARY, r5c._paint_plate_tile(*spec["secondary"], rune="#F59E0B"))
    else:  # seraphim_bronze
        canvas.fill_tile(r5c.UV_PRIMARY, r5c._paint_plate_tile(*spec["primary"], rune="#FEF08A", style="seraphim_bronze"))
        canvas.fill_tile(r5c.UV_CHEST, r5c._paint_plate_tile(*spec["primary"], rune="#FEF08A", style="seraphim_bronze"))
        canvas.fill_tile(r5c.UV_SECONDARY, r5c._paint_fabric_tile(*spec["secondary"]))

    canvas.fill_tile(r5c.UV_TRIM, r5c._paint_plate_tile(*spec["trim"]))
    canvas.fill_tile(r5c.UV_BOOTS, r5c._paint_plate_tile(*spec["boots"]))
    canvas.fill_tile(r5c.UV_CAPE, r5c._paint_fabric_tile(*spec["cape"], trim=spec["trim"][0]))
    canvas.fill_tile(r5c.UV_LEGS, r5c._paint_plate_tile(*spec["legs"]))
    canvas.fill_tile(r5c.UV_ATTACH_1, r5c._paint_feather_tile("#FFFDF5", "#EDE6D6", "#CEC2AA"))
    canvas.fill_tile(r5c.UV_ATTACH_2, r5c._paint_feather_tile("#FEF3C7", "#E6D2A2", "#BFA46E"))
    canvas.fill_tile(r5c.UV_ACCENT, r5c._paint_plate_tile("#FFFDF0", "#FEF08A", "#FDE047"))
    canvas.fill_tile(r5c.UV_BACK_PLATE, r5c._paint_plate_tile(*spec["primary"]))
    canvas.fill_tile(r5c.UV_DARK_CORE, r5c._paint_plate_tile("#2A2238", "#1A1426", "#0D0914"))

    img = canvas.to_blender_image(f"Tex_{cid}_128", tex_path)

    mat_name = f"Mat_{cid}_R51"
    if mat_name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[mat_name])
    mat = bpy.data.materials.new(mat_name)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.80
    tex_node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex_node.image = img
    tex_node.interpolation = "Closest"
    mat.node_tree.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    return img, mat


def build_r51_geometry(
    sc: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    spec: dict[str, Any],
    mat: bpy.types.Material,
) -> list[bpy.types.Object]:
    parts = r5c.build_pilot_geometry(sc, arm_obj, spec, mat)
    cid = spec["id"]

    def add(bone: str, name: str, fp: tuple[float, float, float], tp: tuple[float, float, float],
            duv: tuple[int, int, int, int]):
        parts.append(r5c.add_cuboid_to_bone(sc, arm_obj, bone, f"{cid}_{name}", fp, tp, mat, {}, duv))

    if spec.get("has_ponytail"):
        add("head", "hair_ponytail_top", (-1.5, 4.0, 26.0), (1.5, 5.8, 30.5), r5c.UV_HAIR)
        add("head", "hair_ponytail_tip", (-1.2, 4.4, 21.5), (1.2, 6.0, 26.2), r5c.UV_HAIR)

    if spec.get("has_drakari"):
        # Left dragon horn + obsidian-crimson tail
        add("horn_l", "horn_l_base", (2.8, -1.2, 31.5), (4.6, 1.0, 34.5), r5c.UV_SECONDARY)
        add("horn_l", "horn_l_tip", (3.2, -0.4, 34.2), (4.5, 1.8, 37.0), r5c.UV_SECONDARY)
        add("hip", "dragon_tail_base", (-1.4, 2.0, 10.5), (1.4, 5.2, 13.0), r5c.UV_SECONDARY)
        add("hip", "dragon_tail_mid", (-1.1, 5.0, 8.5), (1.1, 8.6, 11.0), r5c.UV_SECONDARY)
        add("hip", "dragon_tail_tip", (-0.8, 8.4, 7.0), (0.8, 11.4, 9.2), r5c.UV_TRIM)

    return parts


# ---------------------------------------------------------------------------
# R5-ANIM-001 Fix: Upright `turn`, `equip_interact`, `rpg_skill`
# ---------------------------------------------------------------------------

def author_r51_animations(arm_obj: bpy.types.Object, cid: str) -> dict[str, int]:
    """
    Re-authors all 12 animations and fixes R5-ANIM-001:
    For vertical bones (tail=+Z), bone-local Y is world Z (yaw), while bone-local Z is roll.
    `turn`, `equip_interact`, and `rpg_skill` now yaw cleanly around bone-local Y (`ry`)
    with upright torso (`rz=0`)!
    """
    hero_frames = r5c.author_12_animations(arm_obj, cid)

    upright_overrides: dict[str, tuple[int, list[tuple[int, dict[str, Any]]]]] = {
        "turn": (7, [
            (1,  {"root": {"rot": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}}),
            (7,  {"root": {"rot": (0, -35, 0)}, "chest": {"rot": (2, -14, 0)}, "head": {"rot": (0, -10, 0)}, "leg_l": {"rot": (14, 0, 0)}, "leg_r": {"rot": (-14, 0, 0)}, "arm_l": {"rot": (-14, -6, 0)}, "arm_r": {"rot": (14, 6, 0)}, "cloak": {"rot": (10, 0, 0)}}),
            (13, {"root": {"rot": (0, -70, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
        ]),
        "equip_interact": (8, [
            (1,  {"chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}}),
            (8,  {"chest": {"rot": (4, 14, 0)}, "head": {"rot": (6, -8, 0)}, "arm_r": {"rot": (-82, 8, 0)}, "arm_l": {"rot": (-16, -6, 0)}}),
            (15, {"chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}}),
        ]),
        "rpg_skill": (13, [
            (1,  {"chest": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "halo": {"loc": (0, 0, 0)}}),
            (7,  {"hip": {"loc": (0, 0, -0.8)}, "chest": {"rot": (-8, -18, 0)}, "arm_l": {"rot": (-50, -16, 0)}, "arm_r": {"rot": (-120, 16, 0)}, "wing_l": {"rot": (0, 0, -28)}, "wing_r": {"rot": (0, 0, 28)}, "halo": {"loc": (0, 0, 1.5)}}),
            (13, {"hip": {"loc": (0, 0, 0.4)}, "chest": {"rot": (12, 22, 0)}, "arm_l": {"rot": (22, -12, 0)}, "arm_r": {"rot": (-95, 18, 0)}, "leg_l": {"rot": (-16, 0, 0)}, "leg_r": ({"rot": (18, 0, 0)}), "wing_l": {"rot": (0, 0, -18)}, "wing_r": {"rot": (0, 0, 18)}, "cloak": {"rot": (28, 0, 0)}, "halo": {"loc": (0, 0, 2.0)}}),
            (22, {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "wing_l": {"rot": (0, 0, -6)}, "wing_r": {"rot": (0, 0, 6)}, "cloak": {"rot": (4, 0, 0)}, "halo": {"loc": (0, 0, 0)}}),
        ]),
    }

    for anim_name, (hero_fr, kf_list) in upright_overrides.items():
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

        r5c._reset_pose(arm_obj)
        for fr, pose_dict in kf_list:
            r5c._key_pose(arm_obj, fr, pose_dict)
        hero_frames[anim_name] = hero_fr

    r5c._reset_pose(arm_obj)
    arm_obj.animation_data.action = None
    return hero_frames


# ---------------------------------------------------------------------------
# Bright Daylight Studio Lighting
# ---------------------------------------------------------------------------

def setup_daylight_studio_scene(sc: bpy.types.Scene) -> tuple[bpy.types.Object, bpy.types.Object]:
    sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("R51_Daylight_World")
    sc.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.55, 0.64, 0.76, 1.0)
        bg.inputs["Strength"].default_value = 0.75

    def add_light(name: str, ltype: str, loc: tuple[float, float, float],
                  rot_deg: tuple[float, float, float], energy: float, color=(1, 1, 1), size: float = 3.5):
        ldata = bpy.data.lights.new(name, type=ltype)
        ldata.energy = energy
        ldata.color = color
        if ltype == "AREA":
            ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        lobj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
        sc.collection.objects.link(lobj)

    add_light("Daylight_Key", "AREA", (-2.4, -3.2, 3.6), (52, 0, -35), 115.0, (1.0, 0.98, 0.94))
    add_light("Daylight_Fill", "AREA", (2.6, -2.8, 2.4), (62, 0, 40), 65.0, (0.88, 0.94, 1.0))
    add_light("Daylight_Rim", "AREA", (0.0, 3.2, 3.2), (-52, 0, 180), 80.0, (0.96, 0.99, 1.0))
    add_light("Daylight_BackFill", "AREA", (0.0, 3.4, 1.4), (-75, 0, 180), 50.0, (0.92, 0.95, 1.0))

    cam_data = bpy.data.cameras.new("R51_Cam")
    cam_data.lens = 45.0
    cam_obj = bpy.data.objects.new("R51_Cam", cam_data)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj
    return cam_obj, world


# ---------------------------------------------------------------------------
# Image Helpers (Resize Nearest-Neighbor & Crop via Blender Image API)
# ---------------------------------------------------------------------------

def _load_and_fit(path: str, dst_w: int, dst_h: int, crop_box: tuple[float, float, float, float] | None = None) -> list[float]:
    """
    Load an image, optionally crop (u0, v0_top, u1, v1_top in 0..1), and
    nearest-neighbor sample into dst_w x dst_h RGBA buffer (bottom-left origin).
    """
    if not os.path.exists(path):
        return [0.58, 0.67, 0.78, 1.0] * (dst_w * dst_h)
    img = bpy.data.images.load(path, check_existing=False)
    img.colorspace_settings.name = "sRGB"
    iw, ih = img.size[0], img.size[1]
    px = list(img.pixels)
    bpy.data.images.remove(img)

    u0, v0, u1, v1 = crop_box if crop_box else (0.0, 0.0, 1.0, 1.0)
    out = [0.0] * (dst_w * dst_h * 4)
    for dy in range(dst_h):
        # dy=0 is bottom in Blender buffer -> top fraction is 1 - dy/dst_h
        fy_top = v0 + (1.0 - (dy + 0.5) / dst_h) * (v1 - v0)
        sy = max(0, min(ih - 1, int((1.0 - fy_top) * ih)))
        for dx in range(dst_w):
            fx = u0 + ((dx + 0.5) / dst_w) * (u1 - u0)
            sx = max(0, min(iw - 1, int(fx * iw)))
            si = (sy * iw + sx) * 4
            di = (dy * dst_w + dx) * 4
            out[di:di + 4] = px[si:si + 4]
    return out


def _save_buf_png(buf: list[float], w: int, h: int, out_path: str) -> None:
    img = bpy.data.images.new("R51_Out", width=w, height=h, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(buf)
    img.filepath_raw = out_path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def _stitch_buffers(grid: list[list[list[float]]], cell_w: int, cell_h: int, out_path: str) -> None:
    rows = len(grid)
    cols = max(len(r) for r in grid)
    total_w = cols * cell_w
    total_h = rows * cell_h
    out_buf = [0.58, 0.67, 0.78, 1.0] * (total_w * total_h)

    for r_idx, row in enumerate(grid):
        for c_idx, cell in enumerate(row):
            y_dest_top = r_idx * cell_h
            x_dest_left = c_idx * cell_w
            for y in range(cell_h):
                y_out_bl = (total_h - 1) - (y_dest_top + y)
                y_in_bl = (cell_h - 1) - y
                src_off = y_in_bl * cell_w * 4
                dst_off = (y_out_bl * total_w + x_dest_left) * 4
                out_buf[dst_off:dst_off + cell_w * 4] = cell[src_off:src_off + cell_w * 4]

    _save_buf_png(out_buf, total_w, total_h, out_path)


def _make_distance_cell(src_png: str, scale: float, cell_w: int = 384, cell_h: int = 384) -> list[float]:
    """Place a rendered character at `scale` (1.0, 0.5, 0.25) centered in a daylight cell."""
    bg_r, bg_g, bg_b = 0.58, 0.67, 0.78
    out = [bg_r, bg_g, bg_b, 1.0] * (cell_w * cell_h)
    sub_w = max(16, int(round(cell_w * scale)))
    sub_h = max(16, int(round(cell_h * scale)))
    sub = _load_and_fit(src_png, sub_w, sub_h)
    ox = (cell_w - sub_w) // 2
    oy = (cell_h - sub_h) // 2
    for y in range(sub_h):
        dy = oy + y
        if dy < 0 or dy >= cell_h:
            continue
        for x in range(sub_w):
            dx = ox + x
            if dx < 0 or dx >= cell_w:
                continue
            si = (y * sub_w + x) * 4
            di = (dy * cell_w + dx) * 4
            out[di:di + 4] = sub[si:si + 4]
    return out


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def main():
    summary_chars: list[dict[str, Any]] = []
    pilot_grid: list[list[str]] = []
    anim_grid: list[list[str]] = []
    dist_grid: list[list[list[float]]] = []

    anim_check_order = ["idle", "walk", "run", "turn", "equip_interact", "rpg_skill", "dash"]

    for spec in PILOT6_SPECS:
        cid = spec["id"]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.fps = FPS

        tex_path = os.path.join(DIR_TEX_CHAR, f"{cid}_128.png")
        blend_path = os.path.join(DIR_BLEND_CHAR, f"{cid}_r51_rigged.blend")
        bb_path = os.path.join(DIR_BB_CHAR, f"{cid}.bbmodel")

        _, mat = build_r51_texture(spec, tex_path)
        arm_obj = r5c.create_rig_armature(sc, cid, spec["slim"])
        parts = build_r51_geometry(sc, arm_obj, spec, mat)
        hero_frames = author_r51_animations(arm_obj, cid)

        cam_obj, _ = setup_daylight_studio_scene(sc)
        bpy.ops.wm.save_as_mainfile(filepath=blend_path)

        bb_doc = export_rigged_character_to_bbmodel(arm_obj, bb_path, tex_path, cid, TEX_W, TEX_H, FPS)

        # Render Face Close-Up, Front, 3/4, Side, Back in bright daylight
        r5c._reset_pose(arm_obj)
        arm_obj.animation_data.action = None
        bpy.context.view_layer.update()

        views = [
            ("face",  (0.0, -1.65, 1.78), (0.0, 0.0, 1.74), 52.0),
            ("front", (0.0, -3.8, 1.15),  (0.0, 0.0, 1.08), 45.0),
            ("3q",    (-2.9, -2.9, 1.55), (0.0, 0.0, 1.05), 45.0),
            ("side",  (-3.8, 0.0, 1.15),  (0.0, 0.0, 1.08), 45.0),
            ("back",  (0.0, 3.8, 1.15),   (0.0, 0.0, 1.08), 45.0),
        ]
        row_paths = []
        front_path = ""
        for vname, cloc, ctgt, lens in views:
            cam_obj.data.lens = lens
            r5c.point_camera(cam_obj, cloc, ctgt)
            out_p = os.path.join(DIR_TMP, f"{cid}_{vname}.png")
            r5c.render_image(sc, out_p, 384, 384)
            row_paths.append(out_p)
            if vname == "front":
                front_path = out_p
        pilot_grid.append(row_paths)

        # Distance Readability (1x / 0.5x / 0.25x)
        dist_grid.append([
            _make_distance_cell(front_path, 1.0, 384, 384),
            _make_distance_cell(front_path, 0.5, 384, 384),
            _make_distance_cell(front_path, 0.25, 384, 384),
        ])

        # Upright Animation Verification Strip
        cam_obj.data.lens = 42.0
        r5c.point_camera(cam_obj, (-2.8, -3.2, 1.55), (0.0, 0.0, 1.02))
        row_anim = []
        for aname in anim_check_order:
            act = bpy.data.actions.get(f"{arm_obj.name}|{aname}")
            arm_obj.animation_data.action = act
            if act and hasattr(act, "slots") and len(act.slots) > 0:
                arm_obj.animation_data.action_slot = act.slots[0]
            sc.frame_set(hero_frames[aname])
            bpy.context.view_layer.update()
            out_a = os.path.join(DIR_TMP, f"{cid}_anim_{aname}.png")
            r5c.render_image(sc, out_a, 256, 256)
            row_anim.append(out_a)
        anim_grid.append(row_anim)

        summary_chars.append({
            "id": cid,
            "slim": spec["slim"],
            "tex": tex_path,
            "blend": blend_path,
            "bbmodel": bb_path,
            "mesh_parts": len(parts),
            "bb_elements": len(bb_doc["elements"]),
            "bb_animations": len(bb_doc["animations"]),
        })

    # Stitch Pilot 6 Daylight Sheet & Animation Sheet & Distance Readability
    pilot_sheet = os.path.join(DIR_RENDERS, "r5_1_pilot6_daylight_sheet.png")
    anim_sheet = os.path.join(DIR_RENDERS, "r5_1_animations_upright_sheet.png")
    dist_sheet = os.path.join(DIR_RENDERS, "r5_1_distance_readability.png")
    r5c.stitch_grid_png(pilot_grid, pilot_sheet, 384, 384)
    r5c.stitch_grid_png(anim_grid, anim_sheet, 256, 256)
    _stitch_buffers(dist_grid, 384, 384, dist_sheet)

    # ------------------------------------------------------------------
    # 3 Armored Models (using R5.1 Characters + Vanguard T1/T7 Armor)
    # ------------------------------------------------------------------
    t1_tex_path = os.path.join(DIR_TEX_ARMOR, "human_vanguard_t1_armor_128.png")
    t7_tex_path = os.path.join(DIR_TEX_ARMOR, "human_vanguard_t7_armor_128.png")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    r5a._paint_armor_texture("t1", t1_tex_path)
    r5a._paint_armor_texture("t7", t7_tex_path)

    equipped_specs = [
        {
            "key": "hm_t1",
            "char_id": "human_male",
            "char_blend": os.path.join(DIR_BLEND_CHAR, "human_male_r51_rigged.blend"),
            "char_tex": os.path.join(DIR_TEX_CHAR, "human_male_128.png"),
            "armor_tex": t1_tex_path,
            "tier": "t1",
            "slim": False,
            "out_name": "human_male_vanguard_t1",
        },
        {
            "key": "hm_t7",
            "char_id": "human_male",
            "char_blend": os.path.join(DIR_BLEND_CHAR, "human_male_r51_rigged.blend"),
            "char_tex": os.path.join(DIR_TEX_CHAR, "human_male_128.png"),
            "armor_tex": t7_tex_path,
            "tier": "t7",
            "slim": False,
            "out_name": "human_male_vanguard_t7",
        },
        {
            "key": "uf_t1",
            "char_id": "umbrakin_female",
            "char_blend": os.path.join(DIR_BLEND_CHAR, "umbrakin_female_r51_rigged.blend"),
            "char_tex": os.path.join(DIR_TEX_CHAR, "umbrakin_female_128.png"),
            "armor_tex": t1_tex_path,
            "tier": "t1",
            "slim": True,
            "out_name": "umbrakin_female_vanguard_t1",
        },
    ]

    armor_grid: list[list[str]] = []
    summary_armor: list[dict[str, Any]] = []

    for sp in equipped_specs:
        bpy.ops.wm.open_mainfile(filepath=sp["char_blend"])
        sc = bpy.context.scene
        sc.render.fps = FPS
        cam = sc.camera

        arm_obj = bpy.data.objects.get(f"{sp['char_id']}_Rig")
        remove_substrs = ["pauldron_", "crown_"]
        if sp["tier"] == "t7":
            remove_substrs.append("cloak_")
        for child in list(arm_obj.children):
            if any(sub in child.name for sub in remove_substrs):
                bpy.data.objects.remove(child, do_unlink=True)

        char_meshes = [c for c in arm_obj.children if c.type == "MESH"]
        r5a.ensure_armor_bones(arm_obj, slim=sp["slim"])

        tmp_mat = bpy.data.materials.new("TmpArmorMat")
        armor_meshes = r5a.build_vanguard_armor_geometry(
            sc, arm_obj, tier=sp["tier"], slim=sp["slim"], mat=tmp_mat, prefix="armor"
        )

        atlas_path = os.path.join(DIR_TEX_ARMOR, f"{sp['out_name']}_atlas_256x128.png")
        atlas_img = r5a.build_combined_atlas(sp["char_tex"], sp["armor_tex"], atlas_path)
        atlas_mat = r5a._create_pixel_material(f"{sp['out_name']}_AtlasMat", atlas_img)

        r5a.remap_uvs_to_atlas_half(char_meshes, right_half=False, mat=atlas_mat)
        r5a.remap_uvs_to_atlas_half(armor_meshes, right_half=True, mat=atlas_mat)

        blend_out = os.path.join(DIR_BLEND_ARMOR, f"{sp['out_name']}_r51_rigged.blend")
        bpy.ops.wm.save_as_mainfile(filepath=blend_out)

        bb_out = os.path.join(DIR_BB_ARMOR, f"{sp['out_name']}.bbmodel")
        doc = export_rigged_character_to_bbmodel(
            arm_obj, bb_out, atlas_path, sp["out_name"], tex_w=256, tex_h=128, fps=FPS
        )

        # Render Front, 3/4, Side, Walk in bright daylight
        r5c._reset_pose(arm_obj)
        arm_obj.animation_data.action = None
        bpy.context.view_layer.update()

        eq_views = [
            ("front", (0.0, -3.9, 1.12), (0.0, 0.0, 1.05), None, 1, 45.0),
            ("tq",    (-2.9, -3.0, 1.50), (0.0, 0.0, 1.05), None, 1, 45.0),
            ("side",  (-3.9, 0.0, 1.12), (0.0, 0.0, 1.05), None, 1, 45.0),
            ("walk",  (-2.9, -3.1, 1.40), (0.0, 0.0, 1.05), "walk", 7, 45.0),
        ]
        row_a = []
        for vname, cloc, ctgt, aname, fr, lens in eq_views:
            if aname:
                act = bpy.data.actions.get(f"{arm_obj.name}|{aname}")
                if act:
                    arm_obj.animation_data.action = act
                    if hasattr(act, "slots") and len(act.slots) > 0:
                        arm_obj.animation_data.action_slot = act.slots[0]
                    sc.frame_set(fr)
            else:
                arm_obj.animation_data.action = None
                r5c._reset_pose(arm_obj)
            bpy.context.view_layer.update()
            cam.data.type = "PERSP"
            cam.data.lens = lens
            r5c.point_camera(cam, cloc, ctgt)
            out_p = os.path.join(DIR_TMP, f"{sp['key']}_{vname}.png")
            r5c.render_image(sc, out_p, 384, 384)
            row_a.append(out_p)
        armor_grid.append(row_a)

        summary_armor.append({
            "id": sp["out_name"],
            "bbmodel": bb_out,
            "blend": blend_out,
            "bb_elements": len(doc["elements"]),
            "bb_animations": len(doc["animations"]),
        })

    armor_sheet = os.path.join(DIR_RENDERS, "r5_1_armor3_daylight_sheet.png")
    r5c.stitch_grid_png(armor_grid, armor_sheet, 384, 384)

    # ------------------------------------------------------------------
    # Before (R5) vs After (R5.1) vs VREF-UI-MAIN Comparison Sheet
    # ------------------------------------------------------------------
    # 3 rows (human_male, umbrakin_female, seraphim_male) x 3 cols (R5 Before | R5.1 After | VREF-UI-MAIN)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    comp_rows = [
        (
            os.path.join(R5_DIR, "renders", "_tmp", "human_male_face.png"),
            os.path.join(DIR_TMP, "human_male_face.png"),
            os.path.join(VREF_UI_DIR, "Human-Male.webp"),
        ),
        (
            os.path.join(R5_DIR, "renders", "_tmp", "umbrakin_female_face.png"),
            os.path.join(DIR_TMP, "umbrakin_female_face.png"),
            os.path.join(VREF_UI_DIR, "Umbrakin-Female.webp"),
        ),
        (
            os.path.join(R5_DIR, "renders", "_tmp", "seraphim_male_face.png"),
            os.path.join(DIR_TMP, "seraphim_male_face.png"),
            os.path.join(VREF_UI_DIR, "Seraphim-Male.webp"),
        ),
    ]
    comp_bufs: list[list[list[float]]] = []
    # VREF-UI-MAIN character viewport is centered around u=[0.48..0.68], v_top=[0.18..0.65]
    vref_crop = (0.49, 0.20, 0.67, 0.62)
    for r5_p, r51_p, vref_p in comp_rows:
        comp_bufs.append([
            _load_and_fit(r5_p, 384, 384),
            _load_and_fit(r51_p, 384, 384),
            _load_and_fit(vref_p, 384, 384, crop_box=vref_crop),
        ])
    comp_path = os.path.join(DIR_RENDERS, "r5_1_face_before_after_comparison.png")
    _stitch_buffers(comp_bufs, 384, 384, comp_path)

    manifest_path = os.path.join(DIR_MANIFESTS, "R5_1_PILOT_BUILD_MANIFEST.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({
            "characters": summary_chars,
            "armored": summary_armor,
            "renders": {
                "pilot6_daylight": pilot_sheet,
                "armor3_daylight": armor_sheet,
                "distance_readability": dist_sheet,
                "animations_upright": anim_sheet,
                "face_before_after_comparison": comp_path,
            },
        }, f, indent=2)


if __name__ == "__main__":
    import traceback
    log_p = os.path.join(R51_SCRIPT_DIR, "run_log.txt")
    try:
        with open(log_p, "w", encoding="utf-8") as lf:
            lf.write("R5.1 pilot build started\n")
        main()
        with open(log_p, "a", encoding="utf-8") as lf:
            lf.write("R5.1 pilot build COMPLETE\n")
    except Exception:
        with open(log_p, "a", encoding="utf-8") as lf:
            lf.write(traceback.format_exc())
        raise
