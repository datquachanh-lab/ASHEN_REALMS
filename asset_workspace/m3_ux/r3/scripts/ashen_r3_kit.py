"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R3 Blender 5.3.0 Technical Art Kit
=============================================================================
Upgrades R2's flat 64x64 8-swatch kit to R3 production quality:
  - Bespoke 128x128 painted pixel-art texture generator:
      * Hammered steel bevels & honed edge highlights
      * Central recessed fuller grooves & engraved glowing runes
      * Diagonal wrapped leather grip & metallic collar bands
      * Antique gold / dark iron filigree relief
      * Faceted glowing gem cores with bezel & specular glint
      * ZERO flat 8-swatch diagonal-striped boxes!
  - Calibrated Minecraft Java 1.21.4 display transforms:
      * firstperson_righthand scale [0.36..0.44] with non-obstructive translation/angle
      * thirdperson_righthand, gui (45-deg framing), ground, fixed
  - Simulated Blender 1st-person POV render (*_fp_preview.png) at 1280x720 (70 deg FOV)
  - Standardized 9-view QA renders + UV layout + _stats.json + MC 1.21.4 JSON export
"""

from __future__ import annotations

import json
import math
import os
import random
from typing import Any, Callable, Iterable, Sequence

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
    r = _srgb_channel_to_linear(int(h[0:2], 16) / 255.0)
    g = _srgb_channel_to_linear(int(h[2:4], 16) / 255.0)
    b = _srgb_channel_to_linear(int(h[4:6], 16) / 255.0)
    return (r, g, b)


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
    """Convert 128x128 pixel UV rect [u0, v0, u1, v1] to Minecraft [0..16] UV rect."""
    return [round(float(v) / 8.0, 4) for v in uv_rect_128]


# ---------------------------------------------------------------------------
# 128x128 Bespoke Painted Pixel-Art Canvas & Weapon Texture Generator
# ---------------------------------------------------------------------------

class PixelCanvas:
    """Top-left origin RGBA pixel-art canvas (128x128 default) with procedural painterly tools."""

    def __init__(self, width: int = 128, height: int = 128, bg: tuple[float, float, float, float] = (0.08, 0.08, 0.10, 1.0)):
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

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[float, float, float, float]) -> None:
        for y in range(max(0, y0), min(self.height, y1)):
            for x in range(max(0, x0), min(self.width, x1)):
                self.buf[y * self.width + x] = color

    def paint_hammered_blade_face(
        self,
        rect: tuple[int, int, int, int],
        steel_hex: str,
        fuller_hex: str,
        rune_hex: str | None = None,
        outline_hex: str = "#1B1E26",
        has_runes: bool = False,
        seed: int = 101,
    ) -> None:
        """Paint a 32x64 (or arbitrary) blade face with dark outline, hammered bevels, central fuller, and optional runes."""
        x0, y0, x1, y1 = rect
        w = x1 - x0
        h = y1 - y0
        rng = random.Random(seed)
        steel = hex_to_rgba(steel_hex)
        steel_hi = mix_color(steel, (1.0, 1.0, 1.0, 1.0), 0.38)
        steel_mid = steel
        steel_sh = shade_color(steel, 0.68)
        fuller = hex_to_rgba(fuller_hex)
        fuller_dark = shade_color(fuller, 0.55)
        fuller_hi = mix_color(fuller, (1.0, 1.0, 1.0, 1.0), 0.28)
        outline = hex_to_rgba(outline_hex)

        cx = w // 2
        fuller_half = max(3, w // 6)

        for ly in range(h):
            for lx in range(w):
                # 1px crisp dark outline on left/right/top/bottom
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                elif abs(lx - cx) <= fuller_half and 4 <= ly < h - 5:
                    # Central recessed fuller groove
                    if abs(lx - cx) == fuller_half or ly == 4 or ly == h - 6:
                        c = fuller_dark
                    else:
                        jitter = rng.uniform(-0.05, 0.06)
                        c = shade_color(fuller, 1.0 + jitter)
                        if lx == cx - 1:
                            c = mix_color(c, fuller_hi, 0.25)
                else:
                    # Hammered beveled steel flank
                    dist_edge = min(lx, w - 1 - lx)
                    if dist_edge == 1:
                        c = steel_hi
                    elif dist_edge <= 3:
                        c = mix_color(steel_hi, steel_mid, 0.45)
                    elif dist_edge <= 5:
                        c = steel_mid
                    else:
                        c = steel_sh
                    # Subtle hammered dither
                    n = rng.uniform(-0.07, 0.07)
                    if (lx + ly * 2) % 7 == 0:
                        n += 0.04
                    c = shade_color(c, 1.0 + n)
                    # Top bevel highlight
                    if ly < 4 and dist_edge > 1:
                        c = mix_color(c, steel_hi, 0.3)

                self.set_px(x0 + lx, y0 + ly, c)

        # Optional engraved glowing runes down the fuller
        if has_runes and rune_hex:
            rune = hex_to_rgba(rune_hex)
            rune_glow = mix_color(rune, (1.0, 1.0, 1.0, 1.0), 0.45)
            # Repeating 5x7 rune glyphs every 9 px vertically
            glyphs = [
                [(0, 0), (1, 1), (2, 2), (1, 3), (0, 4), (0, 1), (0, 2), (0, 3)],  # Thurisaz-like
                [(0, 0), (2, 0), (1, 1), (1, 2), (1, 3), (0, 4), (2, 4), (0, 2), (2, 2)],  # Dagaz/X
                [(1, 0), (0, 1), (2, 1), (1, 2), (1, 3), (1, 4), (0, 3), (2, 3)],  # Algiz
            ]
            gy = 8
            gi = 0
            while gy + 6 < h - 6:
                g = glyphs[gi % len(glyphs)]
                for gx, gyy in g:
                    px = x0 + cx - 1 + gx
                    py = y0 + gy + gyy
                    self.set_px(px, py, rune_glow if (gx == 1 and gyy == 2) else rune)
                gy += 9
                gi += 1

    def paint_blade_edge(
        self,
        rect: tuple[int, int, int, int],
        steel_hex: str,
        outline_hex: str = "#1B1E26",
        seed: int = 102,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        steel = hex_to_rgba(steel_hex)
        hi = mix_color(steel, (1.0, 1.0, 1.0, 1.0), 0.48)
        sh = shade_color(steel, 0.65)
        outline = hex_to_rgba(outline_hex)
        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                elif lx < w // 2:
                    c = mix_color(hi, steel, lx / max(1, w // 2))
                else:
                    c = mix_color(steel, sh, (lx - w // 2) / max(1, w // 2))
                c = shade_color(c, 1.0 + rng.uniform(-0.05, 0.05))
                if ly % 12 == 6 and 2 <= lx <= w - 3:
                    c = shade_color(c, 0.78)
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_guard_filigree(
        self,
        rect: tuple[int, int, int, int],
        trim_hex: str,
        accent_hex: str,
        outline_hex: str = "#22180C",
        seed: int = 103,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        trim = hex_to_rgba(trim_hex)
        hi = mix_color(trim, (1.0, 0.98, 0.85, 1.0), 0.42)
        sh = shade_color(trim, 0.62)
        acc = hex_to_rgba(accent_hex)
        outline = hex_to_rgba(outline_hex)

        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1 or ly == 0 or ly == h - 1:
                    c = outline
                elif lx == 1 or ly == 1 or lx == w - 2 or ly == h - 2:
                    c = hi if (lx == 1 or ly == 1) else sh
                elif (lx % 8 == 0 or ly % 8 == 0) and 3 <= lx <= w - 4 and 3 <= ly <= h - 4:
                    c = sh
                elif (lx % 8 in (3, 4) and ly % 8 in (3, 4)) and 3 <= lx <= w - 4 and 3 <= ly <= h - 4:
                    c = mix_color(hi, acc, 0.35)
                else:
                    c = shade_color(trim, 1.0 + rng.uniform(-0.06, 0.06))
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_grip_wrap(
        self,
        rect: tuple[int, int, int, int],
        grip_hex: str,
        collar_hex: str,
        outline_hex: str = "#19120D",
        seed: int = 104,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        grip = hex_to_rgba(grip_hex)
        grip_hi = mix_color(grip, (1.0, 0.92, 0.82, 1.0), 0.22)
        grip_sh = shade_color(grip, 0.56)
        collar = hex_to_rgba(collar_hex)
        collar_hi = mix_color(collar, (1.0, 1.0, 1.0, 1.0), 0.35)
        outline = hex_to_rgba(outline_hex)

        for ly in range(h):
            for lx in range(w):
                if lx == 0 or lx == w - 1:
                    c = outline
                elif ly < 4 or ly >= h - 4:
                    # Metallic collar bands top & bottom
                    c = collar_hi if (ly in (1, h - 3)) else collar
                    if ly in (0, 3, h - 4, h - 1):
                        c = outline
                else:
                    # Diagonal leather wrap bands
                    diag = (lx + ly * 2) % 8
                    if diag == 0:
                        c = grip_sh
                    elif diag in (1, 2):
                        c = grip_hi
                    else:
                        c = grip
                    c = shade_color(c, 1.0 + rng.uniform(-0.07, 0.07))
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_gem_core(
        self,
        rect: tuple[int, int, int, int],
        gem_hex: str,
        bezel_hex: str,
        seed: int = 105,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        gem = hex_to_rgba(gem_hex)
        gem_dark = shade_color(gem, 0.48)
        gem_bright = mix_color(gem, (1.0, 1.0, 1.0, 1.0), 0.52)
        gem_spec = mix_color(gem, (1.0, 1.0, 1.0, 1.0), 0.88)
        bezel = hex_to_rgba(bezel_hex)
        bezel_sh = shade_color(bezel, 0.55)

        cx, cy = w * 0.5, h * 0.5
        rx, ry = w * 0.38, h * 0.38

        for ly in range(h):
            for lx in range(w):
                dx = (lx - cx + 0.5) / rx
                dy = (ly - cy + 0.5) / ry
                manh = abs(dx) + abs(dy)
                if manh > 1.18:
                    c = bezel_sh if (lx == 0 or ly == 0 or lx == w - 1 or ly == h - 1) else bezel
                elif manh > 0.96:
                    c = gem_dark
                elif manh > 0.52:
                    # Faceted quadrants
                    if dx < 0 and dy < 0:
                        c = gem_bright
                    elif dx >= 0 and dy >= 0:
                        c = shade_color(gem, 0.78)
                    else:
                        c = gem
                else:
                    c = gem_bright
                # Specular sparkle
                if -0.45 <= dx <= -0.15 and -0.45 <= dy <= -0.15:
                    c = gem_spec
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_pommel_cap(
        self,
        rect: tuple[int, int, int, int],
        metal_hex: str,
        accent_hex: str,
        seed: int = 106,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        m = hex_to_rgba(metal_hex)
        hi = mix_color(m, (1.0, 1.0, 1.0, 1.0), 0.35)
        sh = shade_color(m, 0.58)
        acc = hex_to_rgba(accent_hex)
        cx, cy = w // 2, h // 2

        for ly in range(h):
            for lx in range(w):
                dist = max(abs(lx - cx), abs(ly - cy))
                if lx == 0 or ly == 0 or lx == w - 1 or ly == h - 1:
                    c = sh
                elif dist <= 3:
                    c = acc
                elif dist == 4 or dist == 9:
                    c = hi
                else:
                    c = shade_color(m, 1.0 + rng.uniform(-0.06, 0.06))
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_runic_plate(
        self,
        rect: tuple[int, int, int, int],
        base_hex: str,
        glow_hex: str,
        seed: int = 107,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        base = hex_to_rgba(base_hex)
        base_sh = shade_color(base, 0.55)
        glow = hex_to_rgba(glow_hex)
        glow_core = mix_color(glow, (1.0, 1.0, 1.0, 1.0), 0.55)
        cx, cy = w // 2, h // 2

        for ly in range(h):
            for lx in range(w):
                dx = abs(lx - cx)
                dy = abs(ly - cy)
                d = math.hypot(dx, dy)
                if lx <= 1 or ly <= 1 or lx >= w - 2 or ly >= h - 2:
                    c = base_sh
                elif (dx == 0 or dy == 0) and d < w * 0.38:
                    c = glow_core if d < w * 0.16 else glow
                elif abs(dx - dy) <= 1 and d < w * 0.32:
                    c = glow
                elif abs(d - w * 0.34) <= 1.5:
                    c = glow
                elif d < w * 0.42:
                    t = max(0.0, 1.0 - d / (w * 0.42))
                    c = mix_color(base, glow, t * 0.35)
                else:
                    c = shade_color(base, 1.0 + rng.uniform(-0.07, 0.07))
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_secondary_surface(
        self,
        rect: tuple[int, int, int, int],
        sec_hex: str,
        trim_hex: str,
        grain_dir: str = "vertical",
        seed: int = 108,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        sec = hex_to_rgba(sec_hex)
        hi = mix_color(sec, (1.0, 1.0, 1.0, 1.0), 0.25)
        sh = shade_color(sec, 0.58)
        trim = hex_to_rgba(trim_hex)

        for ly in range(h):
            for lx in range(w):
                if lx == 0 or ly == 0 or lx == w - 1 or ly == h - 1:
                    c = sh
                elif lx == 1 or ly == 1:
                    c = hi
                elif (lx in (5, w - 6) and ly in (5, h - 6)):
                    c = trim
                else:
                    stripe = (lx if grain_dir == "vertical" else ly) % 6
                    base_c = shade_color(sec, 0.92 if stripe == 0 else (1.06 if stripe == 3 else 1.0))
                    c = shade_color(base_c, 1.0 + rng.uniform(-0.06, 0.06))
                self.set_px(x0 + lx, y0 + ly, c)

    def paint_accent_strip(
        self,
        rect: tuple[int, int, int, int],
        accent_hex: str,
        glow_hex: str,
        seed: int = 109,
    ) -> None:
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        rng = random.Random(seed)
        acc = hex_to_rgba(accent_hex)
        glow = hex_to_rgba(glow_hex)
        hi = mix_color(acc, (1.0, 1.0, 1.0, 1.0), 0.38)
        sh = shade_color(acc, 0.52)
        glow_core = mix_color(glow, (1.0, 1.0, 1.0, 1.0), 0.55)
        for ly in range(h):
            for lx in range(w):
                if ly == 0 or ly == h - 1 or lx == 0 or lx == w - 1:
                    c = sh
                elif ly == 1 or ly == h - 2:
                    c = hi
                elif (lx % 8 in (3, 4)) and (h // 2 - 2 <= ly <= h // 2 + 1):
                    c = glow_core if (lx % 8 == 3 and ly == h // 2) else glow
                elif lx % 8 in (0, 7) or ly in (3, h - 4):
                    c = shade_color(acc, 0.78)
                else:
                    c = shade_color(acc, 1.0 + rng.uniform(-0.05, 0.05))
                self.set_px(x0 + lx, y0 + ly, c)

    def save_png(self, out_path: str, image_name: str | None = None) -> bpy.types.Image:
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        name = image_name or os.path.splitext(os.path.basename(out_path))[0]
        if name in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[name])
        img = bpy.data.images.new(name, width=self.width, height=self.height, alpha=True)
        img.colorspace_settings.name = "sRGB"

        # Flip Y so top-left Canvas (y=0) maps to Blender bottom-left image buffer (y=H-1)
        flat: list[float] = []
        for by in range(self.height):
            ty = self.height - 1 - by
            row_start = ty * self.width
            for x in range(self.width):
                flat.extend(self.buf[row_start + x])

        img.pixels.foreach_set(flat)
        img.filepath_raw = os.path.abspath(out_path)
        img.file_format = "PNG"
        img.save()
        return img


def generate_weapon_texture_128(
    out_path: str,
    palette: dict[str, str],
    has_runes: bool = False,
    grain_dir: str = "vertical",
    seed: int = 42,
) -> bpy.types.Image:
    """
    Generate a bespoke 128x128 painted pixel-art weapon atlas PNG.
    Palette keys:
      steel, fuller, rune, trim, grip, gem, secondary, glow, outline
    """
    canvas = PixelCanvas(128, 128, bg=hex_to_rgba(palette.get("outline", "#181A22")))
    steel = palette.get("steel", "#C9D3E0")
    fuller = palette.get("fuller", "#2457A6")
    rune = palette.get("rune", "#F2C14E")
    trim = palette.get("trim", "#D4AF37")
    grip = palette.get("grip", "#5C3A21")
    gem = palette.get("gem", "#38BDF8")
    secondary = palette.get("secondary", "#475569")
    glow = palette.get("glow", "#7DD3FC")
    outline = palette.get("outline", "#181A22")

    canvas.paint_hammered_blade_face(UV128_BLADE_FACE, steel, fuller, rune, outline, has_runes=has_runes, seed=seed + 1)
    canvas.paint_blade_edge(UV128_BLADE_EDGE, steel, outline, seed=seed + 2)
    canvas.paint_guard_filigree(UV128_GUARD, trim, glow, outline, seed=seed + 3)
    canvas.paint_grip_wrap(UV128_GRIP, grip, trim, outline, seed=seed + 4)
    canvas.paint_gem_core(UV128_GEM, gem, trim, seed=seed + 5)
    canvas.paint_pommel_cap(UV128_POMMEL, trim, gem, seed=seed + 6)
    canvas.paint_runic_plate(UV128_RUNE_PLATE, secondary, glow, seed=seed + 7)
    canvas.paint_secondary_surface(UV128_SECONDARY, secondary, trim, grain_dir=grain_dir, seed=seed + 8)
    canvas.paint_accent_strip(UV128_STRING_TRIM, trim, steel, seed=seed + 9)
    canvas.paint_accent_strip(UV128_T7_ACCENT, trim, glow, seed=seed + 10)

    return canvas.save_png(out_path)


# ---------------------------------------------------------------------------
# Scene Reset & Collection Management
# ---------------------------------------------------------------------------

def ensure_collection(name: str, scene: bpy.types.Scene | None = None, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    sc = scene or bpy.context.scene
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    target_parent = parent or sc.collection
    if col.name not in target_parent.children:
        target_parent.children.link(col)
    return col


def link_object_to_collection(obj: bpy.types.Object, col: bpy.types.Collection, exclusive: bool = True) -> None:
    if exclusive:
        for existing in list(obj.users_collection):
            existing.objects.unlink(obj)
    if obj.name not in col.objects:
        col.objects.link(obj)


def reset_scene(scene_name: str | None = None) -> bpy.types.Scene:
    sc = bpy.context.scene
    if scene_name:
        sc.name = scene_name
    for obj in list(sc.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(sc.collection.children):
        sc.collection.children.unlink(col)
        if col.users == 0:
            bpy.data.collections.remove(col)
    for _ in range(3):
        try:
            bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
        except Exception:
            break
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    for col_name in STANDARD_COLLECTIONS:
        ensure_collection(col_name, scene=sc)
    return sc


# ---------------------------------------------------------------------------
# Voxel Cuboid Mesh Builder (128x128 UV, Outward Normals, Zero Z-Fighting)
# ---------------------------------------------------------------------------

def _pixel_uv_to_blender_uv(uv_rect: Sequence[float], tex_size: tuple[int, int]) -> tuple[float, float, float, float]:
    tw, th = float(tex_size[0]), float(tex_size[1])
    u0, v0, u1, v1 = [float(x) for x in uv_rect]
    return (u0 / tw, 1.0 - (v1 / th), u1 / tw, 1.0 - (v0 / th))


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

    x0, x1 = min(fx, tx) * PX, max(fx, tx) * PX
    y0, y1 = min(fy, ty) * PX, max(fy, ty) * PX
    z0, z1 = min(fz, tz) * PX, max(fz, tz) * PX

    if z_fight_inset_m > 0.0:
        x0 += z_fight_inset_m
        x1 -= z_fight_inset_m
        y0 += z_fight_inset_m
        y1 -= z_fight_inset_m
        z0 += z_fight_inset_m
        z1 -= z_fight_inset_m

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
    roughness: float = 0.72,
    metallic: float = 0.25,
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
        ("Studio_Key_Warm", 3.3, (1.0, 0.93, 0.82), (50.0, 12.0, -35.0)),
        ("Studio_Rim_Cool", 2.5, (0.70, 0.85, 1.0), (55.0, -10.0, 145.0)),
        ("Studio_Fill_Soft", 1.0, (0.90, 0.94, 1.0), (65.0, 0.0, 35.0)),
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
    """
    Simulate a Minecraft Java 1.21.4 1st-person POV viewport (1280x720, 70 deg vertical FOV)
    with a center crosshair reticle, placing a temporary transformed copy of the weapon in
    the player's right hand to verify zero screen obstruction.
    """
    sc = scene or bpy.context.scene
    studio_col = ensure_collection("Preview_Studio", scene=sc)

    # Temporarily hide original weapon objects so only the FP-positioned rig is in view
    prev_hide = [(o, o.hide_render) for o in weapon_objects]
    for o, _ in prev_hide:
        o.hide_render = True

    fp_objs: list[bpy.types.Object] = []
    # Right-hand anchor in eye space (eye at 0,0,0 looking along +Y, +X right, +Z up)
    hand_anchor = Vector((0.30, 0.88, -0.36))
    tx, ty, tz = [float(v) * PX for v in display_fp["translation"]]
    rx, ry, rz = [math.radians(float(v)) for v in display_fp["rotation"]]
    sx, sy, sz = [float(v) for v in display_fp["scale"]]

    # Map MC display transform into Blender 1st-person right-hand space:
    # tilts weapon forward (+Y) and slightly left/up in lower-right quadrant, clear of center crosshair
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

    # Add subtle center crosshair reticle at (0, 2.0, 0) so obstruction is visually obvious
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
    # Horizontal & vertical tiny bars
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

    # 70 deg vertical FOV camera (16:9)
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

    # Cleanup temporary FP rig & restore original visibility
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
# UV Layout Preview, Geometry Stats & MC 1.21.4 JSON Export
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
    tmp_name = "__ashen_r3_uv__"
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
        "pipeline_revision": "R3",
        "object_count": len(objs),
        "total_vertices": total_verts,
        "total_faces": total_faces,
        "total_triangles": total_tris,
        "textures": list(seen_imgs.values()),
        "bounding_box_m": {
            "min": [round(float(v), 5) for v in min_v],
            "max": [round(float(v), 5) for v in max_v],
            "dimensions": [round(float(v), 5) for v in dims],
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
        "credit": "ASHEN REALMS - M3-UX-S0 R3",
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
