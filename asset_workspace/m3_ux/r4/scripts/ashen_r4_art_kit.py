"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R4 Blender 5.3.0 Technical Art Kit
=============================================================================
R4 Hero-Craft Weapon Art Kit (replaces R3's waffle-grid/barcode patterns):
  - BANS all looped waffle grids, (x+y)%2 checkerboards, and barcode stripes.
  - Directional top-left metallic shading gradients & beveled steel chamfers.
  - Single focal emblems per race (Human crest, Seraphim sun-wing, Dwarf anvil,
    Drakari dragon-flame, Umbrakin occult star, High Elf sylvan leaf).
  - Hand-painted glowing runes with 1px inner aura.
  - Organic leather wraps, living wood/leaf grain, obsidian/horn, and multi-faceted
    crystal gems with dark bezel + top-left specular glint.
  - Preserves R3's calibrated Minecraft Java 1.21.4 display transforms
    (firstperson_righthand scale [0.36..0.40]) + 1280x720 fp_preview.png.
"""

from __future__ import annotations

import json
import math
import os
import random
from typing import Any, Iterable, Sequence

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

PX = 0.0625  # 1 Minecraft pixel = 1/16 block = 0.0625 m
VALID_MC_ROTATIONS = (-45.0, -22.5, 0.0, 22.5, 45.0)
MC_FACE_NAMES = ("north", "east", "south", "west", "up", "down")

STANDARD_COLLECTIONS = (
    "Voxel_Base",
    "Voxel_Trim",
    "Voxel_Attachments",
    "Preview_Studio",
)

# 128x128 Semantic Atlas Regions (top-left pixel coordinates)
UV128_BLADE_FACE  = (0, 0, 32, 64)
UV128_BLADE_EDGE  = (32, 0, 48, 64)
UV128_GUARD       = (48, 0, 80, 32)
UV128_GRIP        = (80, 0, 112, 32)
UV128_GEM         = (48, 32, 80, 64)
UV128_POMMEL      = (80, 32, 112, 64)
UV128_RUNE_PLATE  = (0, 64, 48, 112)
UV128_SECONDARY   = (48, 64, 96, 112)
UV128_STRING_TRIM = (96, 64, 128, 112)
UV128_T7_ACCENT   = (0, 112, 128, 128)

CALIBRATED_DISPLAY_PRESETS: dict[str, dict[str, dict[str, list[float]]]] = {
    "broadsword": {
        "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.64, 0.64, 0.64]},
        "firstperson_righthand": {"rotation": [0, -90, 22], "translation": [2.4, 1.2, -0.8], "scale": [0.38, 0.38, 0.38]},
        "gui":                   {"rotation": [30, 225, 0], "translation": [-1.0, -1.5, 0], "scale": [0.56, 0.56, 0.56]},
        "ground":                {"rotation": [0, 0, 45],   "translation": [0, 3.5, 0],    "scale": [0.38, 0.38, 0.38]},
        "fixed":                 {"rotation": [0, 0, -45],  "translation": [0, -1.5, 0],   "scale": [0.58, 0.58, 0.58]},
    },
    "broadsword_t7": {
        "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.62, 0.62, 0.62]},
        "firstperson_righthand": {"rotation": [0, -90, 22], "translation": [2.4, 1.0, -0.9], "scale": [0.36, 0.36, 0.36]},
        "gui":                   {"rotation": [30, 225, 0], "translation": [-1.0, -1.5, 0], "scale": [0.52, 0.52, 0.52]},
        "ground":                {"rotation": [0, 0, 45],   "translation": [0, 3.5, 0],    "scale": [0.36, 0.36, 0.36]},
        "fixed":                 {"rotation": [0, 0, -45],  "translation": [0, -1.5, 0],   "scale": [0.54, 0.54, 0.54]},
    },
    "mace_focus": {
        "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.64, 0.64, 0.64]},
        "firstperson_righthand": {"rotation": [0, -90, 24], "translation": [2.3, 1.3, -0.7], "scale": [0.40, 0.40, 0.40]},
        "gui":                   {"rotation": [30, 225, 0], "translation": [-0.8, -1.2, 0], "scale": [0.56, 0.56, 0.56]},
        "ground":                {"rotation": [0, 0, 45],   "translation": [0, 3.5, 0],    "scale": [0.38, 0.38, 0.38]},
        "fixed":                 {"rotation": [0, 0, -45],  "translation": [0, -1.2, 0],   "scale": [0.58, 0.58, 0.58]},
    },
    "warhammer": {
        "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.64, 0.64, 0.64]},
        "firstperson_righthand": {"rotation": [0, -90, 24], "translation": [2.4, 1.1, -0.8], "scale": [0.38, 0.38, 0.38]},
        "gui":                   {"rotation": [30, 225, 0], "translation": [-1.0, -1.4, 0], "scale": [0.55, 0.55, 0.55]},
        "ground":                {"rotation": [0, 0, 45],   "translation": [0, 3.5, 0],    "scale": [0.38, 0.38, 0.38]},
        "fixed":                 {"rotation": [0, 0, -45],  "translation": [0, -1.4, 0],   "scale": [0.56, 0.56, 0.56]},
    },
    "bow": {
        "thirdperson_righthand": {"rotation": [-80, 260, -40], "translation": [-1.0, -2.0, 2.5], "scale": [0.68, 0.68, 0.68]},
        "firstperson_righthand": {"rotation": [0, -90, 20],   "translation": [2.5, 1.5, -0.6],  "scale": [0.40, 0.40, 0.40]},
        "gui":                   {"rotation": [30, 225, 0],   "translation": [0.0, -0.5, 0],   "scale": [0.56, 0.56, 0.56]},
        "ground":                {"rotation": [0, 0, 45],     "translation": [0, 3.5, 0],      "scale": [0.40, 0.40, 0.40]},
        "fixed":                 {"rotation": [0, 0, -45],    "translation": [0, -0.5, 0],     "scale": [0.58, 0.58, 0.58]},
    },
}


# ---------------------------------------------------------------------------
# Color & Math Helpers
# ---------------------------------------------------------------------------

def _srgb_channel_to_linear(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgb(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    return (
        _srgb_channel_to_linear(int(h[0:2], 16) / 255.0),
        _srgb_channel_to_linear(int(h[2:4], 16) / 255.0),
        _srgb_channel_to_linear(int(h[4:6], 16) / 255.0),
    )


def hex_to_rgba(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, float(alpha))


def _clamp01(v: float) -> float:
    return max(0.0, min(1.0, v))


def shade_color(rgba: Sequence[float], factor: float) -> tuple[float, float, float, float]:
    return (
        _clamp01(rgba[0] * factor),
        _clamp01(rgba[1] * factor),
        _clamp01(rgba[2] * factor),
        rgba[3] if len(rgba) > 3 else 1.0,
    )


def mix_color(a: Sequence[float], b: Sequence[float], t: float) -> tuple[float, float, float, float]:
    t = _clamp01(t)
    return (
        a[0] * (1.0 - t) + b[0] * t,
        a[1] * (1.0 - t) + b[1] * t,
        a[2] * (1.0 - t) + b[2] * t,
        (a[3] if len(a) > 3 else 1.0) * (1.0 - t) + (b[3] if len(b) > 3 else 1.0) * t,
    )


def snap_to_grid(val: float, step: float = 1.0) -> float:
    if step <= 0:
        return float(val)
    return round(val / step) * step


def blender_to_mc_coords(pt_px: Sequence[float]) -> list[float]:
    return [round(float(pt_px[0]), 4), round(float(pt_px[2]), 4), round(float(pt_px[1]), 4)]


def uv128_to_mc16(uv_rect_128: Sequence[float]) -> list[float]:
    return [round(float(v) / 8.0, 4) for v in uv_rect_128]


def _dir_light_factor(lx: int, ly: int, w: int, h: int, strength: float = 0.22) -> float:
    """Top-left directional light gradient in [-strength, +strength]."""
    nx = (lx / max(1, w - 1)) * 2.0 - 1.0
    ny = (ly / max(1, h - 1)) * 2.0 - 1.0
    return (-0.65 * nx - 0.75 * ny) * strength


# ---------------------------------------------------------------------------
# Hand-Painted 5x7 / 7x9 Rune & Emblem Bitmaps (Zero Waffle Grids!)
# ---------------------------------------------------------------------------

RUNE_GLYPHS_5X7 = [
    [
        ".###.",
        "#...#",
        "###..",
        "#.#..",
        "#..#.",
        "#...#",
        ".###.",
    ],
    [
        "..#..",
        ".###.",
        "#.#.#",
        "..#..",
        "#.#.#",
        ".###.",
        "..#..",
    ],
    [
        "#...#",
        ".#.#.",
        "..#..",
        ".###.",
        "..#..",
        ".#.#.",
        "#...#",
    ],
    [
        ".###.",
        "#.#.#",
        "..#..",
        ".###.",
        "..#..",
        ".###.",
        "..#..",
    ],
]

RACE_EMBLEMS_13X13 = {
    "human": [
        "......#......",
        ".....###.....",
        "....#####....",
        "..###.#.###..",
        ".#..#####..#.",
        ".#...###...#.",
        "..#..###..#..",
        "...#.###.#...",
        "....#####....",
        ".....###.....",
        ".....###.....",
        "......#......",
        ".............",
    ],
    "seraphim": [
        "......#......",
        "..#..###..#..",
        ".###.###.###.",
        "#####.#.#####",
        ".###########.",
        "..#########..",
        "...##.#.##...",
        "....#####....",
        ".....###.....",
        "....#.#.#....",
        "...#..#..#...",
        "......#......",
        ".............",
    ],
    "dwarf": [
        ".###########.",
        ".###########.",
        "...#######...",
        "....#####....",
        "....#####....",
        "...#######...",
        "..#########..",
        ".###########.",
        "....#####....",
        "....#####....",
        "...#######...",
        "..#########..",
        ".............",
    ],
    "drakari": [
        "......#......",
        "....#.#.#....",
        "...#######...",
        "..###.#.###..",
        ".###.###.###.",
        ".##.#####.##.",
        ".#..#####..#.",
        "....#####....",
        "...##.#.##...",
        "..##..#..##..",
        ".#....#....#.",
        ".............",
        ".............",
    ],
    "umbrakin": [
        "......#......",
        ".....###.....",
        "..#..###..#..",
        "...#######...",
        ".####.#.####.",
        "###..###..###",
        ".####.#.####.",
        "...#######...",
        "..#..###..#..",
        ".....###.....",
        "......#......",
        ".............",
        ".............",
    ],
    "high_elf": [
        "......#......",
        ".....###.....",
        "....#####....",
        "...##.#.##...",
        "..###.#.###..",
        ".###.###.###.",
        ".##..###..##.",
        "..#..###..#..",
        "....#####....",
        ".....###.....",
        "......#......",
        ".............",
        ".............",
    ],
}


# ---------------------------------------------------------------------------
# 128x128 Painterly Pixel-Art Canvas (R4)
# ---------------------------------------------------------------------------

class PixelCanvasR4:
    """Top-left origin RGBA pixel-art canvas (128x128) with painterly R4 shaders."""

    def __init__(self, width: int = 128, height: int = 128, bg: tuple[float, float, float, float] = (0.07, 0.08, 0.11, 1.0)):
        self.width = int(width)
        self.height = int(height)
        self.buf: list[tuple[float, float, float, float]] = [bg] * (self.width * self.height)

    def set_px(self, x: int, y: int, color: tuple[float, float, float, float]) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            self.buf[y * self.width + x] = color

    def get_px(self, x: int, y: int) -> tuple[float, float, float, float]:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.buf[y * self.width + x]
        return (0.0, 0.0, 0.0, 1.0)

    def _draw_bitmap(self, x0: int, y0: int, rows: list[str], color: tuple[float, float, float, float], glow_color: tuple[float, float, float, float] | None = None) -> None:
        h = len(rows)
        w = len(rows[0]) if h else 0
        if glow_color is not None:
            for ry in range(h):
                for rx in range(w):
                    if rows[ry][rx] == "#":
                        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                            nx, ny = rx + dx, ry + dy
                            if not (0 <= nx < w and 0 <= ny < h and rows[ny][nx] == "#"):
                                prev = self.get_px(x0 + nx, y0 + ny)
                                self.set_px(x0 + nx, y0 + ny, mix_color(prev, glow_color, 0.48))
        for ry in range(h):
            for rx in range(w):
                if rows[ry][rx] == "#":
                    self.set_px(x0 + rx, y0 + ry, color)

    def paint_beveled_blade_face(
        self,
        rect: tuple[int, int, int, int],
        steel_hex: str,
        fuller_hex: str,
        rune_hex: str | None = None,
        outline_hex: str = "#141821",
        has_runes: bool = False,
        seed: int = 101,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        steel = hex_to_rgba(steel_hex)
        steel_hi = mix_color(steel, (1.0, 1.0, 1.0, 1.0), 0.45)
        steel_sh = shade_color(steel, 0.62)
        fuller = hex_to_rgba(fuller_hex)
        fuller_dark = shade_color(fuller, 0.50)
        fuller_hi = mix_color(fuller, (1.0, 1.0, 1.0, 1.0), 0.34)
        outline = hex_to_rgba(outline_hex)

        cx = w // 2
        fuller_half = max(3, w // 5)

        for ly in range(h):
            for lx in range(w):
                light = _dir_light_factor(lx, ly, w, h, 0.16)
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                elif abs(lx - cx) <= fuller_half and 4 <= ly < h - 5:
                    # Deep recessed fuller with top-left lip shadow & bottom-right catchlight
                    if lx - cx == -fuller_half or ly == 4:
                        c = fuller_dark
                    elif lx - cx == fuller_half or ly == h - 6:
                        c = mix_color(fuller, steel_hi, 0.25)
                    else:
                        grad = 1.0 - (ly / max(1, h - 1)) * 0.20
                        c = shade_color(fuller, grad + light * 0.4 + rng.uniform(-0.025, 0.025))
                        if abs(lx - (cx - 1)) <= 1:
                            c = mix_color(c, fuller_hi, 0.22)
                else:
                    # Broad beveled steel chamfer
                    dist_edge = min(lx, w - 1 - lx)
                    if dist_edge == 1:
                        c = steel_hi
                    elif dist_edge <= 3:
                        c = mix_color(steel_hi, steel, 0.45)
                    elif dist_edge <= 5:
                        c = steel
                    else:
                        c = mix_color(steel, steel_sh, 0.55)
                    # Directional top-left highlight & subtle forge grain (no checkerboard)
                    c = shade_color(c, 1.0 + light + rng.uniform(-0.03, 0.03))
                    if ly <= 3 and dist_edge > 1:
                        c = mix_color(c, steel_hi, 0.35)
                self.set_px(x0 + lx, y0 + ly, c)

        if has_runes and rune_hex:
            rune = hex_to_rgba(rune_hex)
            rune_core = mix_color(rune, (1.0, 1.0, 1.0, 1.0), 0.40)
            gy = 9
            gi = 0
            while gy + 8 < h - 7:
                self._draw_bitmap(x0 + cx - 2, y0 + gy, RUNE_GLYPHS_5X7[gi % len(RUNE_GLYPHS_5X7)], rune_core, rune)
                gy += 12
                gi += 1

    def paint_beveled_blade_edge(
        self,
        rect: tuple[int, int, int, int],
        steel_hex: str,
        outline_hex: str = "#141821",
        seed: int = 102,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        steel = hex_to_rgba(steel_hex)
        hi = mix_color(steel, (1.0, 1.0, 1.0, 1.0), 0.52)
        sh = shade_color(steel, 0.60)
        outline = hex_to_rgba(outline_hex)
        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                else:
                    t = lx / max(1, w - 1)
                    base = mix_color(hi, sh, t)
                    c = shade_color(base, 1.0 + _dir_light_factor(lx, ly, w, h, 0.14) + rng.uniform(-0.02, 0.02))
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_sculpted_metal_emblem(
        self,
        rect: tuple[int, int, int, int],
        metal_hex: str,
        accent_hex: str,
        race: str = "human",
        outline_hex: str = "#1C140A",
        seed: int = 103,
    ) -> None:
        """Beveled metallic plate with directional gradient + single focal emblem (NO waffle grid)."""
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        metal = hex_to_rgba(metal_hex)
        hi = mix_color(metal, (1.0, 0.98, 0.88, 1.0), 0.45)
        sh = shade_color(metal, 0.58)
        acc = hex_to_rgba(accent_hex)
        outline = hex_to_rgba(outline_hex)

        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                elif lx == 1 or ly == 1:
                    c = hi
                elif lx == w - 2 or ly == h - 2:
                    c = sh
                elif lx == 2 or ly == 2 or lx == w - 3 or ly == h - 3:
                    c = mix_color(metal, hi if (lx == 2 or ly == 2) else sh, 0.35)
                else:
                    c = shade_color(metal, 1.0 + _dir_light_factor(lx, ly, w, h, 0.20) + rng.uniform(-0.025, 0.025))
                self.set_px(x0 + lx, y0 + ly, c)

        # Single centered focal emblem
        emblem = RACE_EMBLEMS_13X13.get(race, RACE_EMBLEMS_13X13["human"])
        ex = x0 + (w - 13) // 2
        ey = y0 + (h - 13) // 2
        self._draw_bitmap(ex, ey, emblem, mix_color(hi, acc, 0.35), sh)

    def paint_organic_leather_grip(
        self,
        rect: tuple[int, int, int, int],
        grip_hex: str,
        ring_hex: str,
        outline_hex: str = "#170F08",
        seed: int = 104,
    ) -> None:
        """Organic diagonal leather wraps with realistic fold shadows & stitched grain."""
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        grip = hex_to_rgba(grip_hex)
        hi = mix_color(grip, (0.95, 0.78, 0.60, 1.0), 0.28)
        sh = shade_color(grip, 0.48)
        ring = hex_to_rgba(ring_hex)
        outline = hex_to_rgba(outline_hex)

        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                elif ly <= 2 or ly >= h - 3:
                    c = mix_color(ring, sh, 0.3 if ly >= h - 3 else 0.0)
                else:
                    # Smooth wrap bands (every 7px diagonal with soft gradient, no harsh stripes)
                    phase = ((lx + ly * 2) % 10) / 10.0
                    fold = math.sin(phase * math.pi)
                    c = mix_color(sh, hi, fold * 0.75)
                    c = shade_color(c, 1.0 + _dir_light_factor(lx, ly, w, h, 0.16) + rng.uniform(-0.03, 0.03))
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_faceted_gem(
        self,
        rect: tuple[int, int, int, int],
        gem_hex: str,
        bezel_hex: str,
        glow_hex: str,
        outline_hex: str = "#111622",
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        gem = hex_to_rgba(gem_hex)
        gem_hi = mix_color(gem, (1.0, 1.0, 1.0, 1.0), 0.58)
        gem_mid = mix_color(gem, hex_to_rgba(glow_hex), 0.35)
        gem_sh = shade_color(gem, 0.42)
        bezel = hex_to_rgba(bezel_hex)
        bezel_hi = mix_color(bezel, (1.0, 0.98, 0.85, 1.0), 0.38)
        bezel_sh = shade_color(bezel, 0.55)
        outline = hex_to_rgba(outline_hex)

        cx, cy = w * 0.5, h * 0.5
        rad = min(w, h) * 0.40

        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                    self.set_px(x0 + lx, y0 + ly, c)
                    continue
                dx = lx - cx
                dy = ly - cy
                d_oct = max(abs(dx) + abs(dy) * 0.72, abs(dy) + abs(dx) * 0.72)
                if d_oct <= rad:
                    if d_oct > rad - 1.6:
                        c = outline
                    elif dx < -rad * 0.15 and dy < -rad * 0.15:
                        c = gem_hi
                    elif dx + dy < 0:
                        c = gem_mid
                    else:
                        c = mix_color(gem, gem_sh, min(1.0, d_oct / max(1.0, rad)))
                else:
                    c = shade_color(bezel, 1.0 + _dir_light_factor(lx, ly, w, h, 0.22))
                    if lx <= 2 or ly <= 2:
                        c = bezel_hi
                    elif lx >= w - 3 or ly >= h - 3:
                        c = bezel_sh
                self.set_px(x0 + lx, y0 + ly, c)

        # Crisp top-left specular glint
        gx, gy = x0 + int(cx - rad * 0.38), y0 + int(cy - rad * 0.38)
        for oy in range(2):
            for ox in range(2):
                self.set_px(gx + ox, gy + oy, (1.0, 1.0, 1.0, 1.0))

    def paint_rune_plate(
        self,
        rect: tuple[int, int, int, int],
        plate_hex: str,
        rune_hex: str,
        glow_hex: str,
        race: str = "human",
        outline_hex: str = "#12151E",
        seed: int = 105,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        plate = hex_to_rgba(plate_hex)
        hi = mix_color(plate, (1.0, 1.0, 1.0, 1.0), 0.22)
        sh = shade_color(plate, 0.55)
        rune = hex_to_rgba(rune_hex)
        glow = hex_to_rgba(glow_hex)
        outline = hex_to_rgba(outline_hex)

        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                elif lx == 1 or ly == 1:
                    c = hi
                elif lx == w - 2 or ly == h - 2:
                    c = sh
                else:
                    c = shade_color(plate, 1.0 + _dir_light_factor(lx, ly, w, h, 0.16) + rng.uniform(-0.025, 0.025))
                self.set_px(x0 + lx, y0 + ly, c)

        emblem = RACE_EMBLEMS_13X13.get(race, RACE_EMBLEMS_13X13["human"])
        # Scale 2x cleanly into center of 48x48 plate
        ex0 = x0 + (w - 26) // 2
        ey0 = y0 + (h - 26) // 2
        for ry, row in enumerate(emblem):
            for rx, ch in enumerate(row):
                if ch == "#":
                    for sy in range(2):
                        for sx in range(2):
                            self.set_px(ex0 + rx * 2 + sx, ey0 + ry * 2 + sy, mix_color(rune, (1.0, 1.0, 1.0, 1.0), 0.25))
                else:
                    # 1px aura check
                    has_n = any(
                        0 <= ry + dy < len(emblem) and 0 <= rx + dx < len(row) and emblem[ry + dy][rx + dx] == "#"
                        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    )
                    if has_n:
                        for sy in range(2):
                            for sx in range(2):
                                prev = self.get_px(ex0 + rx * 2 + sx, ey0 + ry * 2 + sy)
                                self.set_px(ex0 + rx * 2 + sx, ey0 + ry * 2 + sy, mix_color(prev, glow, 0.35))

    def paint_organic_secondary(
        self,
        rect: tuple[int, int, int, int],
        sec_hex: str,
        accent_hex: str,
        mode: str = "metal",
        outline_hex: str = "#141720",
        seed: int = 106,
    ) -> None:
        """Organic wood/leaf, dark forged iron, or bone/horn shading (no grids)."""
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        sec = hex_to_rgba(sec_hex)
        hi = mix_color(sec, (1.0, 1.0, 1.0, 1.0), 0.30)
        sh = shade_color(sec, 0.56)
        acc = hex_to_rgba(accent_hex)
        outline = hex_to_rgba(outline_hex)

        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                elif lx == 1 or ly == 1:
                    c = hi
                elif lx == w - 2 or ly == h - 2:
                    c = sh
                else:
                    if mode == "wood_leaf":
                        wave = math.sin(lx * 0.32 + math.sin(ly * 0.18) * 1.4) * 0.12
                        c = shade_color(sec, 1.0 + wave + _dir_light_factor(lx, ly, w, h, 0.16))
                        if abs(lx - w // 2) <= 1 and 4 <= ly < h - 4:
                            c = mix_color(c, acc, 0.30)
                    else:
                        c = shade_color(sec, 1.0 + _dir_light_factor(lx, ly, w, h, 0.18) + rng.uniform(-0.025, 0.025))
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_t7_filigree_bar(
        self,
        rect: tuple[int, int, int, int],
        trim_hex: str,
        glow_hex: str,
        outline_hex: str = "#16120B",
        seed: int = 107,
    ) -> None:
        """Ornate gilded filigree + glowing arcane vein (NO barcode stripes)."""
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        trim = hex_to_rgba(trim_hex)
        hi = mix_color(trim, (1.0, 0.98, 0.86, 1.0), 0.45)
        sh = shade_color(trim, 0.55)
        glow = hex_to_rgba(glow_hex)
        glow_core = mix_color(glow, (1.0, 1.0, 1.0, 1.0), 0.45)
        outline = hex_to_rgba(outline_hex)

        cy = h // 2
        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                elif ly == 1:
                    c = hi
                elif ly == h - 2:
                    c = sh
                elif abs(ly - cy) <= 1 and 4 <= lx < w - 4:
                    # Continuous glowing arcane vein with rhythmic diamond nodes every 16px
                    c = glow_core if ly == cy else glow
                elif (lx % 16 in (7, 8, 9)) and abs(ly - cy) <= 3:
                    c = glow if abs(ly - cy) <= 2 else hi
                else:
                    c = shade_color(trim, 1.0 + _dir_light_factor(lx, ly, w, h, 0.16) + rng.uniform(-0.02, 0.02))
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_bowstring(self, rect: tuple[int, int, int, int], outline_hex: str = "#2B2214") -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        cord = hex_to_rgba("#E7DEC8")
        hi = hex_to_rgba("#FFFDF5")
        sh = hex_to_rgba("#B6A98A")
        outline = hex_to_rgba(outline_hex)
        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1:
                    c = outline
                elif lx < w // 2:
                    c = hi
                elif lx > w * 2 // 3:
                    c = sh
                else:
                    c = cord
                self.set_px(x0 + lx, y0 + ly, c)

    def to_blender_image(self, name: str, out_png_path: str) -> bpy.types.Image:
        os.makedirs(os.path.dirname(os.path.abspath(out_png_path)), exist_ok=True)
        if name in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[name])
        img = bpy.data.images.new(name, width=self.width, height=self.height, alpha=True)
        img.colorspace_settings.name = "sRGB"
        flat: list[float] = []
        for row in range(self.height - 1, -1, -1):
            start = row * self.width
            for px in self.buf[start : start + self.width]:
                flat.extend(px)
        img.pixels.foreach_set(flat)
        img.filepath_raw = os.path.abspath(out_png_path)
        img.file_format = "PNG"
        img.save()
        img.colorspace_settings.name = "sRGB"
        return img


def generate_weapon_texture_128_r4(
    out_png_path: str,
    palette: dict[str, str],
    race: str = "human",
    has_runes: bool = False,
    sec_mode: str = "metal",
    seed: int = 101,
) -> bpy.types.Image:
    canvas = PixelCanvasR4(128, 128, bg=hex_to_rgba(palette.get("outline", "#131722")))
    outline = palette.get("outline", "#131722")
    canvas.paint_beveled_blade_face(UV128_BLADE_FACE, palette["steel"], palette["fuller"], palette.get("rune"), outline, has_runes=has_runes, seed=seed)
    canvas.paint_beveled_blade_edge(UV128_BLADE_EDGE, palette["steel"], outline, seed=seed + 1)
    canvas.paint_sculpted_metal_emblem(UV128_GUARD, palette["trim"], palette["glow"], race=race, outline_hex=outline, seed=seed + 2)
    canvas.paint_organic_leather_grip(UV128_GRIP, palette["grip"], palette["trim"], outline_hex=outline, seed=seed + 3)
    canvas.paint_faceted_gem(UV128_GEM, palette["gem"], palette["trim"], palette["glow"], outline_hex=outline)
    canvas.paint_sculpted_metal_emblem(UV128_POMMEL, palette["trim"], palette["gem"], race=race, outline_hex=outline, seed=seed + 4)
    canvas.paint_rune_plate(UV128_RUNE_PLATE, palette["secondary"], palette["rune"], palette["glow"], race=race, outline_hex=outline, seed=seed + 5)
    canvas.paint_organic_secondary(UV128_SECONDARY, palette["secondary"], palette["trim"], mode=sec_mode, outline_hex=outline, seed=seed + 6)
    canvas.paint_bowstring(UV128_STRING_TRIM, outline_hex=outline)
    canvas.paint_t7_filigree_bar(UV128_T7_ACCENT, palette["trim"], palette["glow"], outline_hex=outline, seed=seed + 7)
    return canvas.to_blender_image(os.path.basename(out_png_path), out_png_path)


# ---------------------------------------------------------------------------
# Scene, Collections & Voxel Mesh Builders
# ---------------------------------------------------------------------------

def ensure_collection(name: str, parent: bpy.types.Collection | None = None, scene: bpy.types.Scene | None = None) -> bpy.types.Collection:
    sc = scene or bpy.context.scene
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    target_parent = parent or sc.collection
    if col.name not in target_parent.children:
        target_parent.children.link(col)
    return col


def link_object_to_collection(obj: bpy.types.Object, collection: bpy.types.Collection, exclusive: bool = True) -> None:
    if exclusive:
        for col in list(obj.users_collection):
            col.objects.unlink(obj)
    if obj.name not in collection.objects:
        collection.objects.link(obj)


def reset_scene(scene_name: str = "ASHEN_R4_Weapon") -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = scene_name
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    for cname in STANDARD_COLLECTIONS:
        ensure_collection(cname, scene=sc)
    return sc


def _pixel_uv_to_blender_uv(uv_rect_px: Sequence[float], tex_size: tuple[int, int] = (128, 128)) -> tuple[float, float, float, float]:
    w, h = float(tex_size[0]), float(tex_size[1])
    u0, v0, u1, v1 = [float(v) for v in uv_rect_px]
    eps_u, eps_v = 0.25 / w, 0.25 / h
    return (
        min(u0, u1) / w + eps_u,
        1.0 - max(v0, v1) / h + eps_v,
        max(u0, u1) / w - eps_u,
        1.0 - min(v0, v1) / h - eps_v,
    )


def _add_cuboid_to_bmesh(
    bm: bmesh.types.BMesh,
    from_px: Sequence[float],
    to_px: Sequence[float],
    origin_px: Sequence[float] = (8.0, 8.0, 0.0),
    grid_step_px: float | None = 0.25,
    z_fight_inset_m: float = 0.0004,
    uv_layer: bmesh.types.BMLayerItem | None = None,
    uv_rect: Sequence[float] = UV128_SECONDARY,
    faces_uv: dict[str, Sequence[float]] | None = None,
    tex_size: tuple[int, int] = (128, 128),
    rotation_deg: tuple[float, float, float] | None = None,
    pivot_px: Sequence[float] | None = None,
) -> list[bmesh.types.BMFace]:
    fx, fy, fz = [float(v) for v in from_px]
    tx, ty, tz = [float(v) for v in to_px]
    if grid_step_px is not None:
        fx, fy, fz = snap_to_grid(fx, grid_step_px), snap_to_grid(fy, grid_step_px), snap_to_grid(fz, grid_step_px)
        tx, ty, tz = snap_to_grid(tx, grid_step_px), snap_to_grid(ty, grid_step_px), snap_to_grid(tz, grid_step_px)

    x0, x1 = min(fx, tx) * PX + z_fight_inset_m, max(fx, tx) * PX - z_fight_inset_m
    y0, y1 = min(fy, ty) * PX + z_fight_inset_m, max(fy, ty) * PX - z_fight_inset_m
    z0, z1 = min(fz, tz) * PX + z_fight_inset_m, max(fz, tz) * PX - z_fight_inset_m

    ox, oy, oz = [float(v) * PX for v in origin_px]
    x0, x1 = x0 - ox, x1 - ox
    y0, y1 = y0 - oy, y1 - oy
    z0, z1 = z0 - oz, z1 - oz

    corners = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    verts = [bm.verts.new(c) for c in corners]

    if rotation_deg is not None and any(abs(a) > 1e-6 for a in rotation_deg):
        piv = Vector(pivot_px if pivot_px is not None else origin_px) * PX - Vector((ox, oy, oz))
        rot_mat = Euler([math.radians(a) for a in rotation_deg], "XYZ").to_matrix().to_4x4()
        for v in verts:
            v.co = piv + (rot_mat @ (v.co - piv))

    face_defs = [
        ("north", (verts[0], verts[1], verts[5], verts[4])),
        ("south", (verts[2], verts[3], verts[7], verts[6])),
        ("west",  (verts[3], verts[0], verts[4], verts[7])),
        ("east",  (verts[1], verts[2], verts[6], verts[5])),
        ("down",  (verts[3], verts[2], verts[1], verts[0])),
        ("up",    (verts[4], verts[5], verts[6], verts[7])),
    ]

    created: list[bmesh.types.BMFace] = []
    for fname, fverts in face_defs:
        face = bm.faces.new(fverts)
        face.smooth = False
        if uv_layer is not None:
            rect = faces_uv.get(fname, uv_rect) if faces_uv else uv_rect
            bu0, bv0, bu1, bv1 = _pixel_uv_to_blender_uv(rect, tex_size)
            quad_uvs = [(bu0, bv0), (bu1, bv0), (bu1, bv1), (bu0, bv1)]
            for idx, loop in enumerate(face.loops):
                loop[uv_layer].uv = quad_uvs[idx]
        created.append(face)
    return created


def build_voxel_batch(
    name: str,
    cuboids: Iterable[dict[str, Any]],
    origin_px: Sequence[float] = (8.0, 8.0, 0.0),
    material: bpy.types.Material | None = None,
    collection: str | bpy.types.Collection = "Voxel_Base",
    tex_size: tuple[int, int] = (128, 128),
    scene: bpy.types.Scene | None = None,
) -> bpy.types.Object:
    sc = scene or bpy.context.scene
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    for spec in cuboids:
        _add_cuboid_to_bmesh(
            bm=bm,
            from_px=spec["from_px"],
            to_px=spec["to_px"],
            origin_px=origin_px,
            grid_step_px=spec.get("grid_step_px", 0.25),
            z_fight_inset_m=float(spec.get("z_fight_inset_m", 0.0004)),
            uv_layer=uv_layer,
            uv_rect=spec.get("uv_rect", UV128_SECONDARY),
            faces_uv=spec.get("faces_uv"),
            tex_size=tex_size,
            rotation_deg=spec.get("rotation_deg"),
            pivot_px=spec.get("pivot_px"),
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = False

    obj = bpy.data.objects.new(name, mesh)
    obj.location = (float(origin_px[0]) * PX, float(origin_px[1]) * PX, float(origin_px[2]) * PX)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)
    if material is not None:
        obj.data.materials.append(material)

    col = ensure_collection(collection, scene=sc) if isinstance(collection, str) else collection
    link_object_to_collection(obj, col, exclusive=True)
    return obj


# ---------------------------------------------------------------------------
# Material, Studio Lighting & Standardized Cameras
# ---------------------------------------------------------------------------

def create_pixel_atlas_material(
    name: str,
    image: bpy.types.Image,
    roughness: float = 0.58,
    metallic: float = 0.38,
) -> bpy.types.Material:
    image.colorspace_settings.name = "sRGB"
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = float(roughness)
    bsdf.inputs["Metallic"].default_value = float(metallic)

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Closest"
    tex.extension = "CLIP"
    tex.location = (-320, 220)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    return mat


def setup_studio_lighting(scene: bpy.types.Scene | None = None) -> None:
    sc = scene or bpy.context.scene
    studio_col = ensure_collection("Preview_Studio", scene=sc)
    world = sc.world or bpy.data.worlds.new("ASHEN_Studio_World")
    sc.world = world
    if world.node_tree is None:
        world.use_nodes = True
    bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None) or world.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*hex_to_linear_rgb("#1E2026"), 1.0)
    bg.inputs["Strength"].default_value = 1.0

    for obj in list(studio_col.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)

    for lname, energy, color, rot in [
        ("Studio_Key_Warm", 3.4, (1.0, 0.94, 0.84), (48.0, 14.0, -35.0)),
        ("Studio_Rim_Cool", 2.4, (0.72, 0.86, 1.0), (55.0, -10.0, 145.0)),
        ("Studio_Fill_Soft", 1.1, (0.92, 0.95, 1.0), (65.0, 0.0, 35.0)),
    ]:
        ldata = bpy.data.lights.new(f"{lname}_Data", type="SUN")
        ldata.energy = energy
        ldata.color = color
        ldata.angle = math.radians(12.0)
        lobj = bpy.data.objects.new(lname, ldata)
        lobj.rotation_euler = Euler([math.radians(a) for a in rot], "XYZ")
        link_object_to_collection(lobj, studio_col, exclusive=True)

    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
    except TypeError:
        pass
    sc.view_settings.exposure = 0.0


def compute_bounds(objects: Iterable[bpy.types.Object] | None = None, scene: bpy.types.Scene | None = None) -> tuple[Vector, Vector, Vector]:
    sc = scene or bpy.context.scene
    objs = [o for o in (objects or sc.objects) if o.type == "MESH"]
    if not objs:
        return Vector((-0.5, -0.5, 0.0)), Vector((0.5, 0.5, 1.0)), Vector((1.0, 1.0, 1.0))
    bpy.context.view_layer.update()
    xs, ys, zs = [], [], []
    for obj in objs:
        mat = obj.matrix_world
        for corner in obj.bound_box:
            wc = mat @ Vector(corner)
            xs.append(wc.x)
            ys.append(wc.y)
            zs.append(wc.z)
    min_v = Vector((min(xs), min(ys), min(zs)))
    max_v = Vector((max(xs), max(ys), max(zs)))
    return min_v, max_v, max_v - min_v


def _point_camera_at(cam_obj: bpy.types.Object, target: Vector) -> None:
    cam_obj.rotation_euler = (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()


def setup_cameras(target_objects: Iterable[bpy.types.Object] | None = None, scene: bpy.types.Scene | None = None) -> dict[str, bpy.types.Object]:
    sc = scene or bpy.context.scene
    studio_col = ensure_collection("Preview_Studio", scene=sc)
    min_v, max_v, dims = compute_bounds(target_objects, scene=sc)
    center = (min_v + max_v) * 0.5
    max_dim = max(dims.x, dims.y, dims.z, PX * 4.0)
    ortho_scale = max_dim * 1.38
    dist = max_dim * 3.0

    for obj in list(studio_col.objects):
        if obj.type == "CAMERA" and obj.name.startswith("Cam_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    specs = {
        "front":         {"type": "ORTHO", "pos": center + Vector((0.0, -dist, 0.0)), "ortho_scale": ortho_scale},
        "back":          {"type": "ORTHO", "pos": center + Vector((0.0, +dist, 0.0)), "ortho_scale": ortho_scale},
        "left":          {"type": "ORTHO", "pos": center + Vector((-dist, 0.0, 0.0)), "ortho_scale": ortho_scale},
        "right":         {"type": "ORTHO", "pos": center + Vector((+dist, 0.0, 0.0)), "ortho_scale": ortho_scale},
        "three_quarter": {"type": "PERSP", "pos": center + Vector((1.0, -1.0, 0.72)).normalized() * (max_dim * 2.35), "lens": 50.0},
        "transparent":   {"type": "PERSP", "pos": center + Vector((1.0, -1.0, 0.72)).normalized() * (max_dim * 2.35), "lens": 50.0},
        "icon":          {"type": "ORTHO", "pos": center + Vector((1.0, -1.0, 0.85)).normalized() * dist, "ortho_scale": max_dim * 1.50},
    }
    cameras: dict[str, bpy.types.Object] = {}
    for key, cfg in specs.items():
        cdata = bpy.data.cameras.new(f"Cam_{key}_Data")
        cdata.type = cfg["type"]
        if cfg["type"] == "ORTHO":
            cdata.ortho_scale = cfg["ortho_scale"]
        else:
            cdata.lens = cfg["lens"]
        cdata.clip_start = 0.01
        cdata.clip_end = 1000.0
        cobj = bpy.data.objects.new(f"Cam_{key}", cdata)
        cobj.location = cfg["pos"]
        _point_camera_at(cobj, center)
        link_object_to_collection(cobj, studio_col, exclusive=True)
        cameras[key] = cobj
    sc.camera = cameras["three_quarter"]
    return cameras


def render_camera_view(
    cam_name: str,
    out_path: str,
    width: int = 512,
    height: int = 512,
    transparent: bool | None = None,
    scene: bpy.types.Scene | None = None,
) -> str:
    sc = scene or bpy.context.scene
    obj_name = cam_name if cam_name.startswith("Cam_") else f"Cam_{cam_name}"
    cam_obj = bpy.data.objects.get(obj_name)
    if cam_obj is None:
        raise KeyError(f"Camera {obj_name!r} not found.")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    prev_cam = sc.camera
    prev_trans = sc.render.film_transparent

    sc.camera = cam_obj
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        sc.render.engine = "BLENDER_WORKBENCH"
    if hasattr(sc, "eevee") and hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = 16

    sc.render.resolution_x = int(width)
    sc.render.resolution_y = int(height)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.film_transparent = (cam_name in ("transparent", "icon")) if transparent is None else bool(transparent)
    sc.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)

    sc.camera = prev_cam
    sc.render.film_transparent = prev_trans
    return os.path.abspath(out_path)


def render_firstperson_pov(
    weapon_objects: Sequence[bpy.types.Object],
    display_fp: dict[str, list[float]],
    out_path: str,
    width: int = 1280,
    height: int = 720,
    scene: bpy.types.Scene | None = None,
) -> str:
    sc = scene or bpy.context.scene
    studio_col = ensure_collection("Preview_Studio", scene=sc)

    prev_hide = [(o, o.hide_render) for o in weapon_objects]
    for o, _ in prev_hide:
        o.hide_render = True

    fp_objs: list[bpy.types.Object] = []
    hand_anchor = Vector((0.30, 0.88, -0.36))
    tx, ty, tz = [float(v) * PX for v in display_fp["translation"]]
    rx, ry, rz = [math.radians(float(v)) for v in display_fp["rotation"]]
    sx, sy, sz = [float(v) for v in display_fp["scale"]]

    fp_loc = hand_anchor + Vector((tx * 0.25, -tz * 0.25, ty * 0.25))
    fp_rot = Euler((math.radians(38.0) + rx * 0.15, math.radians(-14.0) + rz * 0.15, math.radians(-28.0) - ry * 0.15), "XYZ")

    for src in weapon_objects:
        dup = src.copy()
        dup.data = src.data.copy()
        dup.hide_render = False
        dup.hide_viewport = False
        dup.location = fp_loc
        dup.rotation_euler = fp_rot
        dup.scale = (sx, sy, sz)
        link_object_to_collection(dup, studio_col, exclusive=True)
        fp_objs.append(dup)

    cross_mat = bpy.data.materials.new("__FP_Crosshair_Mat")
    cross_nt = cross_mat.node_tree
    cross_bsdf = next(n for n in cross_nt.nodes if n.type == "BSDF_PRINCIPLED")
    cross_bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    if "Emission Color" in cross_bsdf.inputs:
        cross_bsdf.inputs["Emission Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    if "Emission Strength" in cross_bsdf.inputs:
        cross_bsdf.inputs["Emission Strength"].default_value = 2.0

    cross_mesh = bpy.data.meshes.new("__FP_Crosshair_Mesh")
    cbm = bmesh.new()
    for (fx, fy, fz), (tx2, ty2, tz2) in [
        ((-0.025, 2.0, -0.003), (0.025, 2.0, 0.003)),
        ((-0.003, 2.0, -0.025), (0.003, 2.0, 0.025)),
    ]:
        bmesh.ops.create_cube(cbm, size=1.0, matrix=Matrix.Translation(((fx + tx2) * 0.5, (fy + ty2) * 0.5, (fz + tz2) * 0.5)) @ Matrix.Diagonal((tx2 - fx, ty2 - fy, tz2 - fz, 1.0)))
    cbm.to_mesh(cross_mesh)
    cbm.free()
    cross_obj = bpy.data.objects.new("__FP_Crosshair", cross_mesh)
    cross_obj.data.materials.append(cross_mat)
    link_object_to_collection(cross_obj, studio_col, exclusive=True)
    fp_objs.append(cross_obj)

    cdata = bpy.data.cameras.new("Cam_fp_preview_Data")
    cdata.type = "PERSP"
    cdata.sensor_width = 36.0
    cdata.sensor_height = 20.25
    cdata.lens = 14.46
    cdata.clip_start = 0.01
    cdata.clip_end = 100.0
    cobj = bpy.data.objects.new("Cam_fp_preview", cdata)
    cobj.location = Vector((0.0, 0.0, 0.0))
    _point_camera_at(cobj, Vector((0.0, 2.0, 0.0)))
    link_object_to_collection(cobj, studio_col, exclusive=True)

    prev_cam = sc.camera
    prev_trans = sc.render.film_transparent
    sc.camera = cobj
    sc.render.film_transparent = False
    sc.render.resolution_x = int(width)
    sc.render.resolution_y = int(height)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sc.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)

    sc.camera = prev_cam
    sc.render.film_transparent = prev_trans
    for dup in fp_objs:
        mesh_ref = dup.data
        bpy.data.objects.remove(dup, do_unlink=True)
        if mesh_ref and mesh_ref.users == 0:
            bpy.data.meshes.remove(mesh_ref)
    bpy.data.objects.remove(cobj, do_unlink=True)
    bpy.data.cameras.remove(cdata, do_unlink=True)
    bpy.data.materials.remove(cross_mat, do_unlink=True)
    for o, h in prev_hide:
        o.hide_render = h
    return os.path.abspath(out_path)


# ---------------------------------------------------------------------------
# UV Layout, Stats & MC 1.21.4 JSON Export
# ---------------------------------------------------------------------------

def _draw_line_rgba(buf: list[float], w: int, h: int, x0: int, y0: int, x1: int, y1: int, color: tuple[float, float, float, float]) -> None:
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx - dy
    while True:
        if 0 <= x0 < w and 0 <= y0 < h:
            idx = (y0 * w + x0) * 4
            buf[idx], buf[idx + 1], buf[idx + 2], buf[idx + 3] = color
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def export_uv_layout(objects: Iterable[bpy.types.Object], out_png_path: str, size: tuple[int, int] = (512, 512)) -> str:
    w, h = int(size[0]), int(size[1])
    buf = [0.118, 0.125, 0.149, 1.0] * (w * h)
    for i in range(1, 8):
        gx = int(round((i / 8.0) * (w - 1)))
        gy = int(round((i / 8.0) * (h - 1)))
        _draw_line_rgba(buf, w, h, gx, 0, gx, h - 1, (0.22, 0.24, 0.29, 1.0))
        _draw_line_rgba(buf, w, h, 0, gy, w - 1, gy, (0.22, 0.24, 0.29, 1.0))

    for obj in objects:
        if obj.type != "MESH" or not obj.data.uv_layers:
            continue
        uv_data = obj.data.uv_layers.active.data
        for poly in obj.data.polygons:
            loops = list(poly.loop_indices)
            n = len(loops)
            for i in range(n):
                u0, v0 = uv_data[loops[i]].uv
                u1, v1 = uv_data[loops[(i + 1) % n]].uv
                px0, py0 = max(0, min(w - 1, int(round(u0 * (w - 1))))), max(0, min(h - 1, int(round(v0 * (h - 1)))))
                px1, py1 = max(0, min(w - 1, int(round(u1 * (w - 1))))), max(0, min(h - 1, int(round(v1 * (h - 1)))))
                _draw_line_rgba(buf, w, h, px0, py0, px1, py1, (0.83, 0.69, 0.22, 1.0))

    os.makedirs(os.path.dirname(os.path.abspath(out_png_path)), exist_ok=True)
    tmp_name = "__ashen_r4_uv__"
    if tmp_name in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[tmp_name])
    img = bpy.data.images.new(tmp_name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    img.filepath_raw = os.path.abspath(out_png_path)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return os.path.abspath(out_png_path)


def export_geometry_stats_json(out_json_path: str, objects: Iterable[bpy.types.Object], scene: bpy.types.Scene | None = None) -> dict[str, Any]:
    sc = scene or bpy.context.scene
    objs = [o for o in objects if o.type == "MESH"]
    total_tris = total_verts = total_faces = 0
    per_object = []
    seen_imgs: dict[str, Any] = {}

    for obj in objs:
        mesh = obj.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        tri_count = sum(max(1, len(f.verts) - 2) for f in bm.faces)
        ngon_count = sum(1 for f in bm.faces if len(f.verts) > 4)
        non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
        zero_area = sum(1 for f in bm.faces if f.calc_area() <= 1e-8)
        bm.free()

        rot = [round(math.degrees(a), 4) for a in obj.rotation_euler]
        scl = [round(s, 4) for s in obj.scale]
        transforms_applied = all(abs(a) < 1e-4 for a in rot) and all(abs(s - 1.0) < 1e-4 for s in scl)
        total_tris += tri_count
        total_verts += len(mesh.vertices)
        total_faces += len(mesh.polygons)

        for mat in mesh.materials:
            if mat and mat.node_tree:
                for node in mat.node_tree.nodes:
                    if node.type == "TEX_IMAGE" and node.image:
                        im = node.image
                        seen_imgs[im.name] = {
                            "name": im.name,
                            "resolution": [int(im.size[0]), int(im.size[1])],
                            "colorspace": im.colorspace_settings.name,
                            "interpolation": node.interpolation,
                            "filepath": im.filepath,
                        }

        per_object.append({
            "name": obj.name,
            "vertices": len(mesh.vertices),
            "faces": len(mesh.polygons),
            "triangles": tri_count,
            "ngons": ngon_count,
            "non_manifold_edges": non_manifold,
            "zero_area_faces": zero_area,
            "transforms_applied": transforms_applied,
            "dimensions_m": [round(float(d), 5) for d in obj.dimensions],
        })

    min_v, max_v, dims = compute_bounds(objs, scene=sc)
    stats = {
        "blender_version": bpy.app.version_string,
        "pipeline_revision": "R4",
        "object_count": len(objs),
        "total_vertices": total_verts,
        "total_faces": total_faces,
        "total_triangles": total_tris,
        "textures": list(seen_imgs.values()),
        "bounding_box_m": {
            "min": [round(float(v), 5) for v in min_v],
            "max": [round(float(v), 5) for v in max_v],
            "dimensions": [round(float(d), 5) for d in dims],
        },
        "bounding_box_px": [round(float(d / PX), 3) for d in dims],
        "objects": per_object,
    }
    os.makedirs(os.path.dirname(os.path.abspath(out_json_path)), exist_ok=True)
    with open(out_json_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    return stats


def _validate_mc_rotation(rot_spec: dict[str, Any] | None) -> dict[str, Any] | None:
    if rot_spec is None:
        return None
    angle = float(rot_spec.get("angle", 0.0))
    if angle not in VALID_MC_ROTATIONS:
        raise ValueError(f"Invalid Minecraft rotation angle {angle}; must be one of {VALID_MC_ROTATIONS}.")
    axis = rot_spec.get("axis", "y")
    if axis not in ("x", "y", "z"):
        raise ValueError(f"Invalid rotation axis {axis!r}.")
    origin = [round(float(v), 4) for v in rot_spec.get("origin", [8.0, 8.0, 8.0])]
    out = {"origin": origin, "axis": axis, "angle": angle}
    if "rescale" in rot_spec:
        out["rescale"] = bool(rot_spec["rescale"])
    return out


def export_mc_item_json(
    out_model_json_path: str,
    cuboids: Iterable[dict[str, Any]],
    texture_ref: str,
    display_preset: str = "broadsword",
    item_def_json_path: str | None = None,
    item_model_ref: str | None = None,
) -> dict[str, Any]:
    elements = []
    for c in cuboids:
        f_mc = blender_to_mc_coords(c["from_px"])
        t_mc = blender_to_mc_coords(c["to_px"])
        mc_from = [min(f_mc[i], t_mc[i]) for i in range(3)]
        mc_to = [max(f_mc[i], t_mc[i]) for i in range(3)]

        default_uv128 = c.get("uv_rect", UV128_SECONDARY)
        faces_uv = c.get("faces_uv") or {}
        faces = {}
        for fname in MC_FACE_NAMES:
            uv128 = faces_uv.get(fname, default_uv128)
            faces[fname] = {"uv": uv128_to_mc16(uv128), "texture": "#0"}

        elem: dict[str, Any] = {
            "name": c.get("name", "cuboid"),
            "from": mc_from,
            "to": mc_to,
            "faces": faces,
        }
        rot = _validate_mc_rotation(c.get("rotation"))
        if rot is not None:
            elem["rotation"] = rot
        elements.append(elem)

    display = CALIBRATED_DISPLAY_PRESETS[display_preset]
    model_doc = {
        "credit": "ASHEN REALMS - M3-UX-S0 R4",
        "textures": {"0": texture_ref, "particle": texture_ref},
        "elements": elements,
        "display": display,
    }
    os.makedirs(os.path.dirname(os.path.abspath(out_model_json_path)), exist_ok=True)
    with open(out_model_json_path, "w", encoding="utf-8") as f:
        json.dump(model_doc, f, indent=2)

    if item_def_json_path and item_model_ref:
        os.makedirs(os.path.dirname(os.path.abspath(item_def_json_path)), exist_ok=True)
        with open(item_def_json_path, "w", encoding="utf-8") as f:
            json.dump({"model": {"type": "minecraft:model", "model": item_model_ref}}, f, indent=2)

    return model_doc
