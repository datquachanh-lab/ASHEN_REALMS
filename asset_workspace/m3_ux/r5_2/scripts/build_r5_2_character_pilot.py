"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R5.2 Representative Artistic Pilot
===========================================================================
Minecraft Skin First + Reference-Specific Custom 3D Hair Reconstruction
Strictly scoped to 3 pilots:
  - human_male
  - human_female
  - dwarf_female

Produces 3 reference-faithful candidates per pilot (9 total):
  - cand_a: Classic 8x8 Minecraft Skin Native + Clean Integer 3D Hair
  - cand_b: Refined 16x16 Coherent-Cluster MMORPG + Sculpted 3D Hair
  - cand_c: 8x8 Native Base + Transparent Outer Overlay Layer + Sculpted 3D Hair

Outputs:
  - Face texture previews, Clay hair-only renders, Daylight textured renders
  - Editable .blend, PNG textures, and BetterModel 2.2.0 .bbmodel (12 upright anims)
"""

from __future__ import annotations

import json
import math
import os
import sys
from typing import Any, Callable

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R52_DIR = os.path.dirname(SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R52_DIR)
R5_SCRIPT_DIR = os.path.join(M3_UX_DIR, "r5", "scripts")
R51_SCRIPT_DIR = os.path.join(M3_UX_DIR, "r5_1", "scripts")

for p in (R5_SCRIPT_DIR, R51_SCRIPT_DIR, SCRIPT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from export_r5_bbmodel import export_rigged_character_to_bbmodel
import build_r5_pilot_characters as r5c
import build_r5_1_pilot as r51

DIR_TEX = os.path.join(R52_DIR, "textures")
DIR_BLEND = os.path.join(R52_DIR, "blender")
DIR_BB = os.path.join(R52_DIR, "bbmodel")
DIR_CLAY = os.path.join(R52_DIR, "renders", "clay")
DIR_TEX_RENDER = os.path.join(R52_DIR, "renders", "textured")
DIR_TMP = os.path.join(R52_DIR, "renders", "_tmp")
DIR_CAND = os.path.join(R52_DIR, "candidates")

for d in (DIR_TEX, DIR_BLEND, DIR_BB, DIR_CLAY, DIR_TEX_RENDER, DIR_TMP, DIR_CAND):
    os.makedirs(d, exist_ok=True)

PX = 0.0625
TEX_W = 128
TEX_H = 128
FPS = 24

# Non-overlapping 128x128 UV Atlas
UV_FACE         = (0,   0,  32,  32)
UV_HEAD_SIDE_L  = (32,  0,  64,  32)
UV_HEAD_SIDE_R  = (64,  0,  96,  32)
UV_HEAD_BACK    = (96,  0, 128,  32)

UV_OVERLAY_FACE = (0,  32,  32,  64)  # RGBA transparent overlay
UV_HAIR_CROWN   = (32, 32,  64,  64)
UV_HAIR_STRAND  = (64, 32,  96,  64)
UV_HAIR_ACCENT  = (96, 32, 128,  64)

UV_SKIN         = (0,  64,  32,  96)
UV_CHEST        = (32, 64,  64,  96)
UV_PRIMARY      = (64, 64,  96,  96)
UV_SECONDARY    = (96, 64, 128,  96)

UV_LEGS         = (0,  96,  32, 128)
UV_BOOTS        = (32, 96,  64, 128)
UV_CAPE         = (64, 96,  96, 128)
UV_ARMOR_T1     = (96, 96, 112, 128)
UV_ARMOR_T7     = (112,96, 128, 128)


def _rgba(hex_s: str, a: int = 255) -> tuple[int, int, int, int]:
    r, g, b = r5c._hex(hex_s)
    return (r, g, b, a)


class PixelGrid:
    """N x N grid (8x8 or 16x16) upscaled nearest-neighbor into 32x32 UV tile."""
    def __init__(self, size: int, fill: tuple[int, int, int, int]):
        self.size = size
        self.grid = [[fill for _ in range(size)] for _ in range(size)]

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.size and 0 <= y < self.size:
            self.grid[y][x] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.size, y1 + 1)):
            for x in range(max(0, x0), min(self.size, x1 + 1)):
                self.grid[y][x] = col

    def sample_32(self, lx: int, ly: int) -> tuple[int, int, int, int]:
        scale = 32 // self.size
        return self.grid[ly // scale][lx // scale]


# ---------------------------------------------------------------------------
# Natural Cohesive Hair Tiles (ZERO checkerboard, ZERO 1px barcodes)
# ---------------------------------------------------------------------------

def _paint_natural_hair_crown(hi_h: str, mid_h: str, lo_h: str, deep_h: str):
    hi, mid, lo, deep = _rgba(hi_h), _rgba(mid_h), _rgba(lo_h), _rgba(deep_h)
    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int, int]:
        # Cohesive horizontal-swept lock bands with soft hue-shifted edge shadow
        if ly <= 2 or ly >= h - 3:
            return lo
        if lx <= 2 or lx >= w - 3:
            return deep if ly > h // 2 else lo
        # Subtle organic lock clusters (8x4 blocks, never 1px stripes or checkerboards)
        band = (lx // 6 + (ly // 8) * 2) % 4
        if ly < 10 and band in (1, 2):
            return hi
        if band == 0 and ly > 18:
            return lo
        return mid
    return fn


def _paint_natural_hair_strand(hi_h: str, mid_h: str, lo_h: str, braid: bool = False):
    hi, mid, lo = _rgba(hi_h), _rgba(mid_h), _rgba(lo_h)
    def fn(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int, int]:
        if braid:
            # Smooth 3-strand vertical braid highlight (zero checkerboard!)
            if lx < 3 or lx >= w - 3 or ly >= h - 3:
                return lo
            if 10 <= lx <= 21:
                return hi if (ly % 12) < 6 else mid
            return mid if ((lx + ly) % 10) < 5 else lo
        # Smooth vertical flow locks (wide 6px lock groups + soft tip shadow)
        if ly >= h - 4:
            return lo
        col_grp = (lx // 6) % 3
        if col_grp == 1 and ly < h - 8:
            return hi if ly < 12 else mid
        if col_grp == 2:
            return lo if ly > 16 else mid
        return mid
    return fn


def _paint_head_side(skin_mid_h: str, skin_lo_h: str, hair_hi_h: str, hair_mid_h: str, hair_lo_h: str, style: str, mirror: bool):
    """Paint side of head (8x8 MC density upscaled to 32x32) so sides are NEVER bald."""
    sm, sl = _rgba(skin_mid_h), _rgba(skin_lo_h)
    hh, hm, hl = _rgba(hair_hi_h), _rgba(hair_mid_h), _rgba(hair_lo_h)
    pg = PixelGrid(8, hm)
    # Top 2 rows hair crown
    pg.rect(0, 0, 7, 1, hh)
    pg.rect(0, 2, 7, 2, hm)
    if style == "human_male":
        # Front half (left side of east, right side of west) has ear/cheek cutout + sideburn
        if not mirror:
            # North is at x=0..3
            pg.rect(0, 3, 3, 7, sm)
            pg.rect(0, 3, 0, 5, hl)   # sideburn
            pg.rect(1, 4, 2, 5, sl)   # ear shadow
            pg.rect(4, 3, 7, 7, hm)   # back hair
            pg.rect(5, 6, 7, 7, hl)   # nape shadow
        else:
            pg.rect(4, 3, 7, 7, sm)
            pg.rect(7, 3, 7, 5, hl)
            pg.rect(5, 4, 6, 5, sl)
            pg.rect(0, 3, 3, 7, hm)
            pg.rect(0, 6, 2, 7, hl)
    else:
        # human_female & dwarf_female: full layered side hair framing ear/cheek peek
        if not mirror:
            pg.rect(0, 3, 1, 7, hl)   # front lock
            pg.rect(2, 4, 2, 6, sm)   # cheek/ear peek
            pg.rect(3, 3, 7, 7, hm)   # full back-side hair
            pg.rect(5, 4, 6, 6, hh)   # highlight lock
        else:
            pg.rect(6, 7, 7, 7, hl)
            pg.rect(6, 3, 7, 7, hl)
            pg.rect(5, 4, 5, 6, sm)
            pg.rect(0, 3, 4, 7, hm)
            pg.rect(1, 4, 2, 6, hh)
    return lambda lx, ly, w, h: pg.sample_32(lx, ly)


# ---------------------------------------------------------------------------
# Individual Face Painters (3 Candidates x 3 Pilots)
# ---------------------------------------------------------------------------

def make_face_and_overlay(cid: str, cand: str) -> tuple[Callable, Callable]:
    """Return (face_fn, overlay_fn) tailored specifically to `cid` and `cand`."""
    trans = (0, 0, 0, 0)

    if cid == "human_male":
        sk_hi = _rgba("#D99D73")
        sk_mid = _rgba("#C88A60")
        sk_lo = _rgba("#A66D48")
        sk_jaw = _rgba("#8B5535")
        h_hi = _rgba("#68412B")
        h_mid = _rgba("#4A2C1D")
        h_lo = _rgba("#301A10")
        eye_scl = _rgba("#F8FAFC")
        eye_iris = _rgba("#6B4229")
        eye_pup = _rgba("#1E120C")
        brow = _rgba("#2E1A0F")
        mouth = _rgba("#824A32")

        if cand in ("cand_a", "cand_c"):
            # Authentic 8x8 Minecraft Skin Native
            fg = PixelGrid(8, sk_mid)
            fg.rect(0, 7, 7, 7, sk_jaw)
            # Hairline (top 2 rows) + shadow
            fg.rect(0, 0, 7, 0, h_mid)
            fg.rect(2, 0, 5, 0, h_hi)
            fg.rect(0, 1, 1, 1, h_lo)
            fg.rect(6, 1, 7, 1, h_lo)
            if cand == "cand_a":
                fg.rect(2, 1, 5, 1, h_mid)
            # Brows (row 2)
            fg.rect(1, 2, 2, 2, brow)
            fg.rect(5, 2, 6, 2, brow)
            # 2x1 classic MC eyes (row 3) — sclera outer, iris/pupil inner
            fg.set(1, 3, eye_scl); fg.set(2, 3, eye_pup)
            fg.set(5, 3, eye_pup); fg.set(6, 3, eye_scl)
            # Subtle nose/cheek warmth
            fg.rect(3, 4, 4, 4, sk_lo)
            # Composed mouth
            fg.rect(3, 6, 4, 6, mouth)

            ov = PixelGrid(8, trans)
            if cand == "cand_c":
                # Transparent 3D outer skin overlay: swept bangs + sideburns
                ov.rect(0, 0, 7, 0, h_hi)
                ov.rect(0, 1, 2, 1, h_mid)
                ov.rect(4, 1, 7, 1, h_mid)
                ov.set(0, 2, h_lo); ov.set(7, 2, h_lo)
            return (lambda lx, ly, w, h: fg.sample_32(lx, ly),
                    lambda lx, ly, w, h: ov.sample_32(lx, ly))

        else:
            # cand_b: Refined 16x16 Coherent-Cluster MMORPG
            fg = PixelGrid(16, sk_mid)
            fg.rect(0, 15, 15, 15, sk_jaw)
            fg.rect(0, 0, 15, 1, h_mid)
            fg.rect(3, 0, 9, 1, h_hi)
            fg.rect(0, 2, 2, 3, h_lo)
            fg.rect(13, 2, 15, 3, h_lo)
            fg.rect(4, 2, 6, 2, h_lo)  # swept bang tip
            # Forehead cast shadow
            fg.rect(3, 3, 12, 3, _rgba("#B67B53"))
            # Brows (row 5)
            fg.rect(3, 5, 5, 5, brow)
            fg.rect(10, 5, 12, 5, brow)
            # 3x2 coherent eyes (rows 7..8) with crisp 1px shine
            fg.rect(3, 7, 3, 8, eye_scl); fg.set(4, 7, _rgba("#FFFFFF")); fg.set(4, 8, eye_iris); fg.rect(5, 7, 5, 8, eye_pup)
            fg.rect(12, 7, 12, 8, eye_scl); fg.set(11, 7, _rgba("#FFFFFF")); fg.set(11, 8, eye_iris); fg.rect(10, 7, 10, 8, eye_pup)
            # Nose hint + cheek highlight
            fg.rect(3, 10, 4, 10, sk_hi); fg.rect(11, 10, 12, 10, sk_hi)
            fg.rect(7, 10, 8, 10, sk_lo)
            # Mouth
            fg.rect(6, 12, 9, 12, mouth)
            ov = PixelGrid(8, trans)
            return (lambda lx, ly, w, h: fg.sample_32(lx, ly),
                    lambda lx, ly, w, h: ov.sample_32(lx, ly))

    elif cid == "human_female":
        sk_hi = _rgba("#F0C2A0")
        sk_mid = _rgba("#E2AE88")
        sk_lo = _rgba("#C68E68")
        sk_jaw = _rgba("#AD7552")
        blush = _rgba("#DF8E7A")
        h_hi = _rgba("#724833")
        h_mid = _rgba("#523122")
        h_lo = _rgba("#361E14")
        eye_scl = _rgba("#FFFFFF")
        eye_iris = _rgba("#5B3A4A")  # dark plum-brown from Human-Female.webp
        eye_pup = _rgba("#21121A")
        brow = _rgba("#3B2217")
        mouth = _rgba("#B56C5C")

        if cand in ("cand_a", "cand_c"):
            fg = PixelGrid(8, sk_mid)
            fg.rect(0, 7, 7, 7, sk_jaw)
            fg.rect(0, 0, 7, 1, h_mid)
            fg.rect(2, 0, 5, 0, h_hi)
            # Side hair framing on face edges
            fg.rect(0, 2, 0, 6, h_lo)
            fg.rect(7, 2, 7, 6, h_lo)
            # Delicate brows
            fg.rect(1, 2, 2, 2, brow); fg.rect(5, 2, 6, 2, brow)
            # 2x2 expressive female MC eyes (rows 3..4)
            fg.set(1, 3, eye_scl); fg.set(2, 3, eye_pup)
            fg.set(1, 4, eye_scl); fg.set(2, 4, eye_iris)
            fg.set(5, 3, eye_pup); fg.set(6, 3, eye_scl)
            fg.set(5, 4, eye_iris); fg.set(6, 4, eye_scl)
            # Soft cheek blush + gentle mouth
            fg.set(1, 5, blush); fg.set(6, 5, blush)
            fg.rect(3, 6, 4, 6, mouth)

            ov = PixelGrid(8, trans)
            if cand == "cand_c":
                ov.rect(0, 0, 7, 1, h_mid)
                ov.rect(1, 1, 2, 2, h_hi)
                ov.rect(5, 1, 6, 2, h_hi)
                ov.rect(0, 2, 0, 7, h_lo)
                ov.rect(7, 2, 7, 7, h_lo)
            return (lambda lx, ly, w, h: fg.sample_32(lx, ly),
                    lambda lx, ly, w, h: ov.sample_32(lx, ly))
        else:
            fg = PixelGrid(16, sk_mid)
            fg.rect(0, 15, 15, 15, sk_jaw)
            fg.rect(0, 0, 15, 2, h_mid)
            fg.rect(3, 0, 6, 1, h_hi); fg.rect(9, 0, 12, 1, h_hi)
            fg.rect(0, 3, 1, 14, h_lo); fg.rect(14, 3, 15, 14, h_lo)
            # Parted bangs shadow
            fg.rect(2, 3, 5, 3, h_mid); fg.rect(10, 3, 13, 3, h_mid)
            fg.rect(3, 5, 5, 5, brow); fg.rect(10, 5, 12, 5, brow)
            # 3x3 expressive eyes with top lash + highlight
            fg.rect(3, 6, 5, 6, _rgba("#2A171E"))
            fg.rect(10, 6, 12, 6, _rgba("#2A171E"))
            fg.rect(3, 7, 3, 8, eye_scl); fg.set(4, 7, _rgba("#FFFFFF")); fg.set(4, 8, eye_iris); fg.rect(5, 7, 5, 8, eye_pup)
            fg.rect(12, 7, 12, 8, eye_scl); fg.set(11, 7, _rgba("#FFFFFF")); fg.set(11, 8, eye_iris); fg.rect(10, 7, 10, 8, eye_pup)
            # Soft blush + nose dot + gentle smile
            fg.rect(2, 10, 3, 10, blush); fg.rect(12, 10, 13, 10, blush)
            fg.rect(7, 10, 8, 10, sk_lo)
            fg.rect(7, 12, 8, 12, mouth)
            ov = PixelGrid(8, trans)
            return (lambda lx, ly, w, h: fg.sample_32(lx, ly),
                    lambda lx, ly, w, h: ov.sample_32(lx, ly))

    else:  # dwarf_female
        sk_hi = _rgba("#F2C7A6")
        sk_mid = _rgba("#DFAC8A")
        sk_lo = _rgba("#C28B68")
        sk_jaw = _rgba("#A56E4C")
        blush = _rgba("#DF7864")  # signature rosy dwarf cheeks from Dwarf-Female.webp
        h_hi = _rgba("#E0823E")
        h_mid = _rgba("#C25E24")
        h_lo = _rgba("#8E3C12")
        eye_scl = _rgba("#FFFFFF")
        eye_iris = _rgba("#7A4624")  # warm amber-brown eyes matching Dwarf-Female.webp
        eye_pup = _rgba("#2A160B")
        brow = _rgba("#8E3C12")
        mouth = _rgba("#B05A4A")

        if cand in ("cand_a", "cand_c"):
            fg = PixelGrid(8, sk_mid)
            fg.rect(0, 7, 7, 7, sk_jaw)
            fg.rect(0, 0, 7, 1, h_mid)
            fg.set(2, 0, h_hi); fg.set(5, 0, h_hi)
            fg.rect(0, 2, 0, 5, h_lo); fg.rect(7, 2, 7, 5, h_lo)
            # Ginger brows
            fg.rect(1, 2, 2, 2, brow); fg.rect(5, 2, 6, 2, brow)
            # Warm 2x2 eyes
            fg.set(1, 3, eye_scl); fg.set(2, 3, eye_pup)
            fg.set(1, 4, eye_scl); fg.set(2, 4, eye_iris)
            fg.set(5, 3, eye_pup); fg.set(6, 3, eye_scl)
            fg.set(5, 4, eye_iris); fg.set(6, 4, eye_scl)
            # Signature rosy cheeks + warm nose + cheerful smile
            fg.set(1, 5, blush); fg.set(6, 5, blush)
            fg.rect(3, 4, 4, 4, sk_lo)
            fg.rect(3, 6, 4, 6, mouth)

            ov = PixelGrid(8, trans)
            if cand == "cand_c":
                # Center-parted wavy ginger overlay
                ov.rect(0, 0, 2, 1, h_hi); ov.rect(5, 0, 7, 1, h_hi)
                ov.set(0, 2, h_mid); ov.set(7, 2, h_mid)
            return (lambda lx, ly, w, h: fg.sample_32(lx, ly),
                    lambda lx, ly, w, h: ov.sample_32(lx, ly))
        else:
            fg = PixelGrid(16, sk_mid)
            fg.rect(0, 15, 15, 15, sk_jaw)
            fg.rect(0, 0, 15, 2, h_mid)
            fg.rect(2, 0, 5, 1, h_hi); fg.rect(10, 0, 13, 1, h_hi)
            fg.rect(0, 3, 1, 13, h_lo); fg.rect(14, 3, 15, 13, h_lo)
            fg.rect(3, 5, 5, 5, brow); fg.rect(10, 5, 12, 5, brow)
            # Friendly 3x2 eyes with bright highlight
            fg.rect(3, 7, 3, 8, eye_scl); fg.set(4, 7, _rgba("#FFFFFF")); fg.set(4, 8, eye_iris); fg.rect(5, 7, 5, 8, eye_pup)
            fg.rect(12, 7, 12, 8, eye_scl); fg.set(11, 7, _rgba("#FFFFFF")); fg.set(11, 8, eye_iris); fg.rect(10, 7, 10, 8, eye_pup)
            # Rosy cheeks + sturdy nose + cheerful smile
            fg.rect(2, 9, 4, 10, blush); fg.rect(11, 9, 13, 10, blush)
            fg.rect(7, 9, 8, 10, sk_lo)
            fg.rect(6, 12, 9, 12, mouth)
            ov = PixelGrid(8, trans)
            return (lambda lx, ly, w, h: fg.sample_32(lx, ly),
                    lambda lx, ly, w, h: ov.sample_32(lx, ly))


# ---------------------------------------------------------------------------
# Texture Atlas Builder (128x128 RGBA)
# ---------------------------------------------------------------------------

def build_pilot_texture(cid: str, cand: str, out_png: str) -> bpy.types.Image:
    if cid == "human_male":
        pal = {
            "sk_mid": "#C88A60", "sk_lo": "#A66D48",
            "h_hi": "#68412B", "h_mid": "#4A2C1D", "h_lo": "#301A10", "h_deep": "#22110A",
            "pri": "#1E40AF", "sec": "#94A3B8", "trim": "#D97706",
            "leg": "#1E293B", "boot": "#4A2C1D", "cape": "#1D4ED8", "acc": "#D97706",
        }
    elif cid == "human_female":
        pal = {
            "sk_mid": "#E2AE88", "sk_lo": "#C68E68",
            "h_hi": "#724833", "h_mid": "#523122", "h_lo": "#361E14", "h_deep": "#24120B",
            "pri": "#1E3A8A", "sec": "#CBD5E1", "trim": "#EAB308",
            "leg": "#1E293B", "boot": "#4A2C1D", "cape": "#1E40AF", "acc": "#1D4ED8",
        }
    else:  # dwarf_female
        pal = {
            "sk_mid": "#DFAC8A", "sk_lo": "#C28B68",
            "h_hi": "#E0823E", "h_mid": "#C25E24", "h_lo": "#8E3C12", "h_deep": "#642608",
            "pri": "#1E3A8A", "sec": "#94A3B8", "trim": "#F59E0B",
            "leg": "#292524", "boot": "#3F2618", "cape": "#2563EB", "acc": "#F59E0B",
        }

    face_fn, overlay_fn = make_face_and_overlay(cid, cand)

    def solid(hex_s: str):
        c = _rgba(hex_s)
        return lambda lx, ly, w, h: c

    def chest_fn(lx: int, ly: int, w: int, h: int):
        if 14 <= lx <= 17 and 4 <= ly <= 22:
            return _rgba(pal["trim"])
        if ly >= 24:
            return _rgba(pal["h_lo"]) if 12 <= lx <= 19 else _rgba(pal["trim"])
        if lx <= 2 or lx >= 29:
            return _rgba(pal["trim"])
        return _rgba(pal["pri"])

    def armor_fn(base_h: str, edge_h: str, trim_h: str):
        b, e, t = _rgba(base_h), _rgba(edge_h), _rgba(trim_h)
        def fn(lx: int, ly: int, w: int, h: int):
            if ly in (0, h - 1) or lx in (0, w - 1):
                return e
            if ly in (h // 2 - 1, h // 2):
                return t
            return b
        return fn

    tiles: list[tuple[tuple[int, int, int, int], Callable]] = [
        (UV_FACE, face_fn),
        (UV_HEAD_SIDE_L, _paint_head_side(pal["sk_mid"], pal["sk_lo"], pal["h_hi"], pal["h_mid"], pal["h_lo"], cid, False)),
        (UV_HEAD_SIDE_R, _paint_head_side(pal["sk_mid"], pal["sk_lo"], pal["h_hi"], pal["h_mid"], pal["h_lo"], cid, True)),
        (UV_HEAD_BACK, _paint_natural_hair_strand(pal["h_hi"], pal["h_mid"], pal["h_lo"], braid=False)),
        (UV_OVERLAY_FACE, overlay_fn),
        (UV_HAIR_CROWN, _paint_natural_hair_crown(pal["h_hi"], pal["h_mid"], pal["h_lo"], pal["h_deep"])),
        (UV_HAIR_STRAND, _paint_natural_hair_strand(pal["h_hi"], pal["h_mid"], pal["h_lo"], braid=(cid == "dwarf_female"))),
        (UV_HAIR_ACCENT, solid(pal["acc"])),
        (UV_SKIN, solid(pal["sk_mid"])),
        (UV_CHEST, chest_fn),
        (UV_PRIMARY, solid(pal["pri"])),
        (UV_SECONDARY, solid(pal["sec"])),
        (UV_LEGS, solid(pal["leg"])),
        (UV_BOOTS, solid(pal["boot"])),
        (UV_CAPE, solid(pal["cape"])),
        (UV_ARMOR_T1, armor_fn("#94A3B8", "#64748B", "#CBD5E1")),
        (UV_ARMOR_T7, armor_fn("#F59E0B", "#B45309", "#FEF08A")),
    ]

    buf = [0.0] * (TEX_W * TEX_H * 4)
    for (u0, v0, u1, v1), fn in tiles:
        tw, th = u1 - u0, v1 - v0
        for ly in range(th):
            for lx in range(tw):
                r, g, b, a = fn(lx, ly, tw, th)
                px = u0 + lx
                py = TEX_H - 1 - (v0 + ly)
                idx = (py * TEX_W + px) * 4
                buf[idx] = r / 255.0
                buf[idx + 1] = g / 255.0
                buf[idx + 2] = b / 255.0
                buf[idx + 3] = a / 255.0

    img = bpy.data.images.new(f"Tex_{cid}_{cand}", width=TEX_W, height=TEX_H, alpha=True)
    img.pixels.foreach_set(buf)
    img.filepath_raw = out_png
    img.file_format = "PNG"
    img.save()
    return img


def make_pixel_mat(img: bpy.types.Image, name: str) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    if hasattr(mat, "blend_method"):
        mat.blend_method = "CLIP"
    if hasattr(mat, "alpha_threshold"):
        mat.alpha_threshold = 0.5
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.78
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_clay_mat() -> bpy.types.Material:
    mat = bpy.data.materials.new(name="R52_Hair_Clay")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.86, 0.84, 0.80, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.65
    return mat


# ---------------------------------------------------------------------------
# Rig + Reference-Specific 3D Hair + Helmet-Compatible Bones
# ---------------------------------------------------------------------------

def build_r52_rig(sc: bpy.types.Scene, cid: str) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new(f"{cid}_Armature")
    arm_obj = bpy.data.objects.new(f"{cid}_Rig", arm_data)
    sc.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    is_dwarf = (cid == "dwarf_female")
    z_off = -2.0 if is_dwarf else 0.0

    bones_spec = [
        ("root", None, (0, 0, 0)),
        ("waist", "root", (0, 0, 12 + z_off)),
        ("chest", "waist", (0, 0, 15 + z_off)),
        ("head", "chest", (0, 0, 24 + z_off)),
        ("hair_crown", "head", (0, 0, 24 + z_off)),
        ("hair_fringe", "head", (0, 0, 24 + z_off)),
        ("hair_lower", "head", (0, 0, 24 + z_off)),
        ("armor_t1_helmet", "head", (0, 0, 24 + z_off)),
        ("armor_t7_helmet", "head", (0, 0, 24 + z_off)),
        ("armor_t1_chest", "chest", (0, 0, 15 + z_off)),
        ("arm_l", "chest", (5.5, 0, 22 + z_off)),
        ("arm_r", "chest", (-5.5, 0, 22 + z_off)),
        ("armor_t1_arm_l", "arm_l", (5.5, 0, 22 + z_off)),
        ("armor_t1_arm_r", "arm_r", (-5.5, 0, 22 + z_off)),
        ("leg_l", "root", (2.0, 0, 12 + z_off)),
        ("leg_r", "root", (-2.0, 0, 12 + z_off)),
        ("armor_t1_leg_l", "leg_l", (2.0, 0, 12 + z_off)),
        ("armor_t1_leg_r", "leg_r", (-2.0, 0, 12 + z_off)),
        ("armor_t1_boot_l", "leg_l", (2.0, 0, 4)),
        ("armor_t1_boot_r", "leg_r", (-2.0, 0, 4)),
        ("cloak", "chest", (0, 2.2, 23 + z_off)),
    ]

    eb_map = {}
    for bname, parent, head_px in bones_spec:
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


def build_pilot_geometry_r52(
    sc: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    cid: str,
    cand: str,
    mat: bpy.types.Material,
) -> tuple[list[bpy.types.Object], list[bpy.types.Object], list[bpy.types.Object]]:
    """Returns (all_parts, hair_parts, armor_parts)."""
    all_parts: list[bpy.types.Object] = []
    hair_parts: list[bpy.types.Object] = []
    armor_parts: list[bpy.types.Object] = []

    is_dwarf = (cid == "dwarf_female")
    z_off = -2.0 if is_dwarf else 0.0
    slim = (cid == "human_female")
    arm_w = 3.0 if slim else 4.0

    def add(bone: str, name: str, fp: tuple[float, float, float], tp: tuple[float, float, float],
            fuv: dict[str, tuple[int, int, int, int]] | None = None, duv: tuple[int, int, int, int] = UV_PRIMARY,
            group: str = "body"):
        obj = r5c.add_cuboid_to_bone(sc, arm_obj, bone, f"{cid}_{cand}_{name}", fp, tp, mat, fuv or {}, duv)
        all_parts.append(obj)
        if group == "hair":
            hair_parts.append(obj)
        elif group == "armor":
            armor_parts.append(obj)
        return obj

    # Head core with fully painted sides & back (ZERO bald sides!)
    add("head", "head_core", (-4, -4, 24 + z_off), (4, 4, 32 + z_off),
        {
            "north": UV_FACE,
            "east": UV_HEAD_SIDE_L,
            "west": UV_HEAD_SIDE_R,
            "south": UV_HEAD_BACK,
            "up": UV_HAIR_CROWN,
            "down": UV_SKIN,
        }, UV_SKIN)

    # Candidate C: Transparent outer skin overlay shell
    if cand == "cand_c":
        add("head", "head_overlay", (-4.32, -4.32, 23.68 + z_off), (4.32, 4.32, 32.32 + z_off),
            {"north": UV_OVERLAY_FACE}, UV_OVERLAY_FACE)

    # ---------------- REFERENCE-SPECIFIC 3D HAIR ----------------
    if cid == "human_male":
        # Swept stepped crown (multi-volume, asymmetric part, ZERO flat slab!)
        add("hair_crown", "hair_crown_base", (-4.35, -4.35, 31.0), (4.35, 4.35, 32.6), {}, UV_HAIR_CROWN, "hair")
        add("hair_crown", "hair_crown_sweep_r", (-4.1, -4.4, 32.5), (1.8, 3.8, 33.7), {}, UV_HAIR_CROWN, "hair")
        add("hair_crown", "hair_crown_sweep_l", (1.6, -4.2, 32.4), (4.1, 3.6, 33.4), {}, UV_HAIR_CROWN, "hair")
        add("hair_crown", "hair_crown_ridge", (-2.6, -3.5, 33.5), (1.2, 2.5, 34.2), {}, UV_HAIR_CROWN, "hair")
        # Fringe & sideburns
        add("hair_fringe", "hair_bang_l", (0.5, -4.55, 30.2), (3.8, -3.8, 31.5), {}, UV_HAIR_STRAND, "hair")
        add("hair_fringe", "hair_bang_r", (-3.8, -4.55, 30.4), (-0.4, -3.8, 31.6), {}, UV_HAIR_STRAND, "hair")
        add("hair_fringe", "hair_temple_l", (3.7, -4.1, 27.5), (4.45, -1.2, 31.5), {}, UV_HAIR_STRAND, "hair")
        add("hair_fringe", "hair_temple_r", (-4.45, -4.1, 27.5), (-3.7, -1.2, 31.5), {}, UV_HAIR_STRAND, "hair")
        # Tapered nape back hair
        add("hair_lower", "hair_back_upper", (-4.35, 3.3, 25.5), (4.35, 4.45, 31.5), {}, UV_HAIR_STRAND, "hair")
        add("hair_lower", "hair_back_nape", (-3.4, 3.4, 23.4), (3.4, 4.35, 26.0), {}, UV_HAIR_STRAND, "hair")

    elif cid == "human_female":
        # Rounded layered crown
        add("hair_crown", "hair_crown_base", (-4.35, -4.35, 31.0), (4.35, 4.35, 32.7), {}, UV_HAIR_CROWN, "hair")
        add("hair_crown", "hair_crown_dome", (-3.8, -3.8, 32.5), (3.8, 3.8, 33.6), {}, UV_HAIR_CROWN, "hair")
        # Soft parted bangs + cheek-to-shoulder framing locks
        add("hair_fringe", "hair_bang_l", (1.0, -4.55, 29.6), (4.1, -3.8, 31.6), {}, UV_HAIR_STRAND, "hair")
        add("hair_fringe", "hair_bang_r", (-4.1, -4.55, 29.6), (-1.0, -3.8, 31.6), {}, UV_HAIR_STRAND, "hair")
        add("hair_fringe", "hair_bang_mid", (-1.2, -4.5, 30.4), (1.2, -3.8, 31.6), {}, UV_HAIR_STRAND, "hair")
        add("hair_lower", "hair_sidelock_l", (3.6, -4.2, 21.6), (4.55, -1.8, 31.2), {}, UV_HAIR_STRAND, "hair")
        add("hair_lower", "hair_sidelock_r", (-4.55, -4.2, 21.6), (-3.6, -1.8, 31.2), {}, UV_HAIR_STRAND, "hair")
        add("hair_lower", "hair_back_base", (-4.35, 3.3, 24.5), (4.35, 4.45, 31.4), {}, UV_HAIR_STRAND, "hair")
        # Iconic HIGH PONYTAIL with blue hairband & 3-tier cascading tail!
        add("hair_lower", "ponytail_band", (-1.5, 4.2, 29.6), (1.5, 5.4, 31.6), {}, UV_HAIR_ACCENT, "hair")
        add("hair_lower", "ponytail_upper", (-1.8, 5.2, 26.5), (1.8, 7.6, 31.4), {}, UV_HAIR_STRAND, "hair")
        add("hair_lower", "ponytail_mid", (-1.5, 5.8, 22.0), (1.5, 8.0, 27.0), {}, UV_HAIR_STRAND, "hair")
        add("hair_lower", "ponytail_tip", (-1.1, 6.2, 18.2), (1.1, 7.8, 22.4), {}, UV_HAIR_STRAND, "hair")

    else:  # dwarf_female
        # Center-parted voluminous ginger wavy crown
        add("hair_crown", "hair_crown_l", (0.2, -4.4, 29.0), (4.45, 4.45, 31.2), {}, UV_HAIR_CROWN, "hair")
        add("hair_crown", "hair_crown_r", (-4.45, -4.4, 29.0), (-0.2, 4.45, 31.2), {}, UV_HAIR_CROWN, "hair")
        add("hair_crown", "hair_crown_wave_l", (0.4, -3.8, 31.0), (3.8, 3.8, 32.0), {}, UV_HAIR_CROWN, "hair")
        add("hair_crown", "hair_crown_wave_r", (-3.8, -3.8, 31.0), (-0.4, 3.8, 32.0), {}, UV_HAIR_CROWN, "hair")
        # Parted temple waves
        add("hair_fringe", "hair_wave_l", (2.6, -4.55, 27.0), (4.45, -2.5, 29.5), {}, UV_HAIR_STRAND, "hair")
        add("hair_fringe", "hair_wave_r", (-4.45, -4.55, 27.0), (-2.6, -2.5, 29.5), {}, UV_HAIR_STRAND, "hair")
        # Iconic TWO THICK 3D FRONT BRAIDS + gold clasps + wavy back hair
        add("hair_lower", "braid_l_top", (3.2, -4.4, 21.5), (4.85, -2.3, 27.5), {}, UV_HAIR_STRAND, "hair")
        add("hair_lower", "braid_l_mid", (2.6, -4.2, 16.5), (4.4, -2.2, 22.0), {}, UV_HAIR_STRAND, "hair")
        add("hair_lower", "braid_l_clasp", (2.5, -4.3, 15.6), (4.5, -2.1, 16.6), {}, UV_HAIR_ACCENT, "hair")
        add("hair_lower", "braid_l_tip", (2.8, -4.0, 13.6), (4.2, -2.3, 15.6), {}, UV_HAIR_STRAND, "hair")

        add("hair_lower", "braid_r_top", (-4.85, -4.4, 21.5), (-3.2, -2.3, 27.5), {}, UV_HAIR_STRAND, "hair")
        add("hair_lower", "braid_r_mid", (-4.4, -4.2, 16.5), (-2.6, -2.2, 22.0), {}, UV_HAIR_STRAND, "hair")
        add("hair_lower", "braid_r_clasp", (-4.5, -4.3, 15.6), (-2.5, -2.1, 16.6), {}, UV_HAIR_ACCENT, "hair")
        add("hair_lower", "braid_r_tip", (-4.2, -4.0, 13.6), (-2.8, -2.3, 15.6), {}, UV_HAIR_STRAND, "hair")

        add("hair_lower", "hair_back_upper", (-4.45, 3.3, 21.0), (4.45, 4.65, 29.4), {}, UV_HAIR_CROWN, "hair")
        add("hair_lower", "hair_back_wave", (-4.1, 3.4, 15.0), (4.1, 4.75, 21.4), {}, UV_HAIR_CROWN, "hair")

    # ---------------- HELMET & DYNAMIC ARMOR BONES ----------------
    # T1 Steel Open-Visor Helmet (tucks hair_crown cleanly, leaves face + lower hair visible!)
    add("armor_t1_helmet", "t1_helm_top", (-4.6, -4.6, 31.0 + z_off), (4.6, 4.6, 33.3 + z_off), {}, UV_ARMOR_T1, "armor")
    add("armor_t1_helmet", "t1_helm_back", (-4.6, 3.2, 25.0 + z_off), (4.6, 4.6, 31.2 + z_off), {}, UV_ARMOR_T1, "armor")
    add("armor_t1_helmet", "t1_helm_side_l", (3.6, -4.5, 26.0 + z_off), (4.6, 3.4, 31.2 + z_off), {}, UV_ARMOR_T1, "armor")
    add("armor_t1_helmet", "t1_helm_side_r", (-4.6, -4.5, 26.0 + z_off), (-3.6, 3.4, 31.2 + z_off), {}, UV_ARMOR_T1, "armor")
    add("armor_t1_helmet", "t1_helm_brow", (-4.6, -4.8, 30.0 + z_off), (4.6, -3.7, 31.3 + z_off), {}, UV_ARMOR_T1, "armor")

    # T7 Royal Gold Crowned Helmet
    add("armor_t7_helmet", "t7_helm_top", (-4.7, -4.7, 31.0 + z_off), (4.7, 4.7, 33.6 + z_off), {}, UV_ARMOR_T7, "armor")
    add("armor_t7_helmet", "t7_helm_crest", (-0.9, -4.9, 33.4 + z_off), (0.9, 4.5, 35.4 + z_off), {}, UV_ARMOR_T7, "armor")
    add("armor_t7_helmet", "t7_helm_back", (-4.7, 3.2, 25.0 + z_off), (4.7, 4.7, 31.2 + z_off), {}, UV_ARMOR_T7, "armor")
    add("armor_t7_helmet", "t7_helm_cheek_l", (3.7, -4.6, 25.4 + z_off), (4.7, 3.4, 31.2 + z_off), {}, UV_ARMOR_T7, "armor")
    add("armor_t7_helmet", "t7_helm_cheek_r", (-4.7, -4.6, 25.4 + z_off), (-3.7, 3.4, 31.2 + z_off), {}, UV_ARMOR_T7, "armor")

    # Torso, Arms, Legs, Boots, Cloak (matching locked concepts)
    add("waist", "pelvis_band", (-4.1, -2.1, 12.0 + z_off), (4.1, 2.1, 15.0 + z_off), {}, UV_CAPE)
    add("chest", "torso_chest", (-4.0, -2.0, 15.0 + z_off), (4.0, 2.0, 24.0 + z_off), {"north": UV_CHEST}, UV_PRIMARY)
    add("arm_l", "pauldron_l", (3.8, -2.4, 20.5 + z_off), (4.0 + arm_w + 0.6, 2.4, 24.3 + z_off), {}, UV_SECONDARY)
    add("arm_r", "pauldron_r", (-4.0 - arm_w - 0.6, -2.4, 20.5 + z_off), (-3.8, 2.4, 24.3 + z_off), {}, UV_SECONDARY)
    add("arm_l", "arm_l_mesh", (4.0, -2.0, 12.0 + z_off), (4.0 + arm_w, 2.0, 24.0 + z_off), {}, UV_PRIMARY)
    add("arm_r", "arm_r_mesh", (-4.0 - arm_w, -2.0, 12.0 + z_off), (-4.0, 2.0, 24.0 + z_off), {}, UV_PRIMARY)
    add("leg_l", "leg_l_mesh", (0.05, -2.0, 4.0), (3.95, 2.0, 12.0 + z_off), {}, UV_LEGS)
    add("leg_l", "boot_l_mesh", (0.0, -2.2, 0.0), (4.05, 2.2, 4.2), {}, UV_BOOTS)
    add("leg_r", "leg_r_mesh", (-3.95, -2.0, 4.0), (-0.05, 2.0, 12.0 + z_off), {}, UV_LEGS)
    add("leg_r", "boot_r_mesh", (-4.05, -2.2, 0.0), (0.0, 2.2, 4.2), {}, UV_BOOTS)
    add("cloak", "cloak_main", (-4.2, 2.0, 4.5), (4.2, 3.0, 23.5 + z_off), {}, UV_CAPE)

    # Dynamic Armor Chest/Arms/Legs/Boots (for Phase 12 TogglePart without swapping character!)
    add("armor_t1_chest", "t1_chestplate", (-4.35, -2.35, 14.8 + z_off), (4.35, 2.35, 24.2 + z_off), {}, UV_ARMOR_T1, "armor")
    add("armor_t1_arm_l", "t1_gauntlet_l", (3.7, -2.5, 11.8 + z_off), (4.0 + arm_w + 0.8, 2.5, 24.5 + z_off), {}, UV_ARMOR_T1, "armor")
    add("armor_t1_arm_r", "t1_gauntlet_r", (-4.0 - arm_w - 0.8, -2.5, 11.8 + z_off), (-3.7, 2.5, 24.5 + z_off), {}, UV_ARMOR_T1, "armor")
    add("armor_t1_leg_l", "t1_greave_l", (-0.1, -2.3, 4.1), (4.15, 2.3, 12.2 + z_off), {}, UV_ARMOR_T1, "armor")
    add("armor_t1_leg_r", "t1_greave_r", (-4.15, -2.3, 4.1), (0.1, 2.3, 12.2 + z_off), {}, UV_ARMOR_T1, "armor")
    add("armor_t1_boot_l", "t1_boot_l", (-0.15, -2.5, -0.05), (4.25, 2.5, 4.4), {}, UV_ARMOR_T1, "armor")
    add("armor_t1_boot_r", "t1_boot_r", (-4.25, -2.5, -0.05), (0.15, 2.5, 4.4), {}, UV_ARMOR_T1, "armor")

    return all_parts, hair_parts, armor_parts


# ---------------------------------------------------------------------------
# Studio Camera & Daylight Rendering
# ---------------------------------------------------------------------------

def setup_daylight_studio(sc: bpy.types.Scene) -> None:
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 512
    sc.render.resolution_y = 640
    sc.render.film_transparent = False
    world = bpy.data.worlds.new("R52_Daylight")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.58, 0.74, 0.94, 1.0)
        bg.inputs[1].default_value = 1.15

    sun = bpy.data.lights.new("Sun", type="SUN")
    sun.energy = 3.2
    sun_obj = bpy.data.objects.new("Sun", sun)
    sun_obj.rotation_euler = (math.radians(48), math.radians(15), math.radians(-35))
    sc.collection.objects.link(sun_obj)

    fill = bpy.data.lights.new("Fill", type="AREA")
    fill.energy = 140.0
    fill.size = 4.0
    fill_obj = bpy.data.objects.new("Fill", fill)
    fill_obj.location = (2.2, -3.0, 2.2)
    sc.collection.objects.link(fill_obj)


def render_4view_sheet(sc: bpy.types.Scene, target_z: float, out_png: str, cam_dist: float = 3.6) -> None:
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj

    views = [
        ("front", 0.0),
        ("three_quarter", 36.0),
        ("side", 90.0),
        ("back", 180.0),
    ]
    stem = os.path.splitext(out_png)[0]
    for vname, deg in views:
        rad = math.radians(deg)
        cx = math.sin(rad) * cam_dist
        cy = -math.cos(rad) * cam_dist
        cam_obj.location = (cx, cy, target_z + 0.15)
        direction = Vector((0.0, 0.0, target_z)) - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        p = f"{stem}_{vname}.png"
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)

    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)


def save_face_preview(tex_png: str, out_png: str) -> None:
    # Handled by post-render system Python PIL script
    pass


def main() -> None:
    pilots = ["human_male", "human_female", "dwarf_female"]
    candidates = ["cand_a", "cand_b", "cand_c"]

    for cid in pilots:
        for cand in candidates:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc = bpy.context.scene
            setup_daylight_studio(sc)

            tex_png = os.path.join(DIR_CAND, cid, f"{cid}_{cand}.png")
            img = build_pilot_texture(cid, cand, tex_png)
            mat = make_pixel_mat(img, f"Mat_{cid}_{cand}")
            clay_mat = make_clay_mat()

            arm_obj = build_r52_rig(sc, cid)
            all_parts, hair_parts, armor_parts = build_pilot_geometry_r52(sc, arm_obj, cid, cand, mat)

            # Hide armor pieces for base character preview
            for ao in armor_parts:
                ao.hide_render = True

            # Save face texture preview
            save_face_preview(tex_png, os.path.join(DIR_CAND, cid, f"{cid}_{cand}_face.png"))

            # 1) Textured 4-view daylight render (Front, 3/4, Side, Back)
            tex_sheet = os.path.join(DIR_TEX_RENDER, f"{cid}_{cand}_4view.png")
            render_4view_sheet(sc, 1.02, tex_sheet, cam_dist=3.5)

            # 2) Clay Hair-Only render (swap head+hair to matte clay, hide body/armor, darker backdrop for crisp silhouette)
            bg = sc.world.node_tree.nodes.get("Background")
            if bg:
                bg.inputs[0].default_value = (0.20, 0.24, 0.30, 1.0)
            for p in all_parts:
                if p not in hair_parts and "head_core" not in p.name:
                    p.hide_render = True
                else:
                    p.data.materials[0] = clay_mat
            clay_sheet = os.path.join(DIR_CLAY, f"{cid}_{cand}_hair_clay_4view.png")
            render_4view_sheet(sc, 1.68, clay_sheet, cam_dist=1.65)

            # Restore materials & visibility for .blend + .bbmodel export (cand_b primary + all saved)
            for p in all_parts:
                p.hide_render = False
                p.data.materials[0] = mat

            # Author all 12 upright BetterModel animations
            r51.author_r51_animations(arm_obj, cid)

            # Reset pose to rest before saving/exporting
            for pb in arm_obj.pose.bones:
                pb.location = (0, 0, 0)
                pb.rotation_euler = (0, 0, 0)
                pb.scale = (1, 1, 1)

            blend_path = os.path.join(DIR_CAND, cid, f"{cid}_{cand}.blend")
            bpy.ops.wm.save_as_mainfile(filepath=blend_path)

            bb_path = os.path.join(DIR_CAND, cid, f"{cid}_{cand}.bbmodel")
            export_rigged_character_to_bbmodel(arm_obj, bb_path, tex_png, f"{cid}_r52")
            print(f"[R5.2] Built {cid} {cand} -> {tex_sheet}, {clay_sheet}, {bb_path}")


if __name__ == "__main__":
    import traceback
    log_p = os.path.join(DIR_TMP, "py_trace.log")
    try:
        main()
        with open(log_p, "w", encoding="utf-8") as f:
            f.write("SUCCESS\n")
    except Exception:
        with open(log_p, "w", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        raise
