"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 Pilot T1 Seraphim Weapons Builder
===========================================================================
Builds all 4 Pilot T1 Seraphim weapons in Blender 5.3.0 using ashen_blender_kit.py:
  1. seraphim_vanguard_broadsword_t1 (Dawn Aegis Blade)
  2. seraphim_arcanist_focus_t1     (Celestial Halo Focus)
  3. seraphim_ranger_bow_t1         (Lightwing Bow)
  4. seraphim_warden_mace_t1        (Sanctified Radiant Mace)

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/scripts/build_seraphim_pilot_weapons.py
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import traceback

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
M3_UX_DIR = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import ashen_blender_kit as abk

TEX_W = 64
TEX_H = 64
ORIGIN_PX = (8.0, 8.0, 0.0)

# Tile UV rects in 64x64 pixel space (4x4 grid of 16x16 tiles)
UV_GOLD = (0, 0, 16, 16)
UV_IVORY = (16, 0, 32, 16)
UV_STEEL = (32, 0, 48, 16)
UV_CRYSTAL = (48, 0, 64, 16)
UV_GRIP = (0, 16, 16, 32)
UV_GOLD_IVORY = (16, 16, 32, 32)
UV_GLOW = (32, 16, 48, 32)
UV_BRONZE = (48, 16, 64, 32)


def _hex_to_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
        alpha,
    )


def _seraphim_atlas_pixel(x: int, y: int, w: int, h: int) -> tuple[float, float, float, float]:
    """
    Procedural 64x64 pixel-art atlas for Seraphim Pilot T1 weapons.
    Blender image origin is bottom-left (y=0 bottom, y=63 top).
    _pixel_uv_to_blender_uv maps top-left (v0..v1) to bottom-left (1 - v1/th .. 1 - v0/th).
    So top row (v in 0..16) corresponds to y in 48..64, second row (v in 16..32) to y in 32..48.
    """
    tx = x // 16
    ty_top = (h - 1 - y) // 16  # 0 = top row, 1 = second row, etc.
    lx = x % 16
    ly = (h - 1 - y) % 16       # 0 = top of tile, 15 = bottom of tile
    border = lx == 0 or lx == 15 or ly == 0 or ly == 15
    inner_border = lx == 1 or lx == 14 or ly == 1 or ly == 14

    # Row 0: Gold, Ivory, Steel, Azure Crystal
    if ty_top == 0:
        if tx == 0:  # Sacred Gold
            if border:
                return _hex_to_rgba("#9E6410")
            if lx <= 2 or ly <= 2:
                return _hex_to_rgba("#FFE573")
            if lx >= 13 or ly >= 13:
                return _hex_to_rgba("#C47F17")
            if (lx + ly) % 7 == 0:
                return _hex_to_rgba("#FFD24C")
            return _hex_to_rgba("#F4B83A")

        if tx == 1:  # Ivory White
            if border:
                return _hex_to_rgba("#BFB7A8")
            if lx <= 2 or ly <= 2:
                return _hex_to_rgba("#FFFFFF")
            if lx >= 13 or ly >= 13:
                return _hex_to_rgba("#D8D1C3")
            return _hex_to_rgba("#F5F1E6")

        if tx == 2:  # Bright Steel
            if border:
                return _hex_to_rgba("#64748C")
            if lx <= 2 or ly <= 2:
                return _hex_to_rgba("#EEF4FC")
            if lx >= 13 or ly >= 13:
                return _hex_to_rgba("#8A9AB3")
            if (lx - ly) in (0, 1):
                return _hex_to_rgba("#DCE5F2")
            return _hex_to_rgba("#B4C2D6")

        if tx == 3:  # Azure Crystal
            if border:
                return _hex_to_rgba("#124B82")
            if 4 <= lx <= 9 and 4 <= ly <= 9:
                if 5 <= lx <= 7 and 5 <= ly <= 7:
                    return _hex_to_rgba("#E0FBFF")
                return _hex_to_rgba("#7CE2FF")
            if lx >= 12 or ly >= 12:
                return _hex_to_rgba("#1C75BD")
            return _hex_to_rgba("#3EB8F7")

    # Row 1: Leather Grip, Gold-Trimmed Ivory, Holy Glow, Dark Bronze
    if ty_top == 1:
        if tx == 0:  # Leather Grip
            if border:
                return _hex_to_rgba("#2E2019")
            if (ly % 4) == 0:
                return _hex_to_rgba("#3D2B22")
            if (lx + ly) % 5 == 0:
                return _hex_to_rgba("#6E5142")
            return _hex_to_rgba("#543D31")

        if tx == 1:  # Gold-Trimmed Ivory
            if border:
                return _hex_to_rgba("#A86C14")
            if inner_border:
                return _hex_to_rgba("#F4B83A")
            if lx <= 3 or ly <= 3:
                return _hex_to_rgba("#FFFFFF")
            return _hex_to_rgba("#F2EDE0")

        if tx == 2:  # Holy Glow / Bowstring
            if border:
                return _hex_to_rgba("#E6CE7A")
            if 4 <= lx <= 11 and 4 <= ly <= 11:
                return _hex_to_rgba("#FFFDF0")
            return _hex_to_rgba("#FFF3B0")

        if tx == 3:  # Dark Bronze / Iron Core
            if border:
                return _hex_to_rgba("#383230")
            if lx <= 2 or ly <= 2:
                return _hex_to_rgba("#786B64")
            return _hex_to_rgba("#524844")

    # Fallback neutral slate
    return _hex_to_rgba("#2A2D35")


def _cuboid(
    name: str,
    from_px: tuple[float, float, float],
    to_px: tuple[float, float, float],
    uv_rect: tuple[int, int, int, int],
    layer: str = "base",
) -> dict:
    return {
        "name": name,
        "from_px": list(from_px),
        "to_px": list(to_px),
        "uv_rect": list(uv_rect),
        "layer": layer,
        "grid_step_px": 0.25,
    }


def build_vanguard_broadsword_specs() -> list[dict]:
    """Dawn Aegis Blade: Broadsword with winged gold crossguard, azure gem, ivory/steel blade & gold fuller."""
    c: list[dict] = []
    # Pommel (Z = -4 .. -1)
    c.append(_cuboid("pommel_base", (6.5, 6.75, -3.0), (9.5, 9.25, -1.0), UV_GOLD, "base"))
    c.append(_cuboid("pommel_tip", (7.25, 7.25, -4.0), (8.75, 8.75, -3.0), UV_GOLD, "trim"))
    c.append(_cuboid("pommel_wing_l", (5.5, 7.25, -2.5), (6.5, 8.75, -1.25), UV_GOLD, "trim"))
    c.append(_cuboid("pommel_wing_r", (9.5, 7.25, -2.5), (10.5, 8.75, -1.25), UV_GOLD, "trim"))
    c.append(_cuboid("pommel_gem", (7.25, 6.5, -2.75), (8.75, 9.5, -1.25), UV_CRYSTAL, "attach"))

    # Grip (Z = -1 .. 4)
    c.append(_cuboid("grip_core", (7.25, 7.25, -1.0), (8.75, 8.75, 4.0), UV_GRIP, "base"))
    c.append(_cuboid("grip_ring_low", (7.0, 7.0, 0.25), (9.0, 9.0, 1.0), UV_GOLD, "trim"))
    c.append(_cuboid("grip_ring_high", (7.0, 7.0, 2.75), (9.0, 9.0, 3.5), UV_GOLD, "trim"))

    # Winged Crossguard (Z = 4 .. 7.5)
    c.append(_cuboid("guard_hub", (6.25, 6.5, 4.0), (9.75, 9.5, 7.0), UV_GOLD, "base"))
    c.append(_cuboid("guard_gem", (7.0, 6.25, 4.5), (9.0, 9.75, 6.5), UV_CRYSTAL, "attach"))
    c.append(_cuboid("guard_arm_l", (3.5, 7.0, 4.5), (6.25, 9.0, 6.25), UV_GOLD, "trim"))
    c.append(_cuboid("guard_arm_r", (9.75, 7.0, 4.5), (12.5, 9.0, 6.25), UV_GOLD, "trim"))
    c.append(_cuboid("guard_tip_l", (2.0, 7.25, 5.25), (3.5, 8.75, 7.0), UV_GOLD, "trim"))
    c.append(_cuboid("guard_tip_r", (12.5, 7.25, 5.25), (14.0, 8.75, 7.0), UV_GOLD, "trim"))
    # Ivory wing accents rising from crossguard shoulders
    c.append(_cuboid("guard_wing_l", (4.0, 7.25, 6.25), (5.75, 8.75, 8.5), UV_IVORY, "attach"))
    c.append(_cuboid("guard_wing_r", (10.25, 7.25, 6.25), (12.0, 8.75, 8.5), UV_IVORY, "attach"))

    # Broadsword Blade (Z = 7 .. 26)
    c.append(_cuboid("blade_ricasso", (5.75, 7.25, 7.0), (10.25, 8.75, 9.5), UV_STEEL, "base"))
    c.append(_cuboid("blade_body", (5.5, 7.35, 9.5), (10.5, 8.65, 22.0), UV_IVORY, "base"))
    c.append(_cuboid("blade_edge_l", (5.0, 7.6, 10.0), (5.5, 8.4, 21.5), UV_STEEL, "trim"))
    c.append(_cuboid("blade_edge_r", (10.5, 7.6, 10.0), (11.0, 8.4, 21.5), UV_STEEL, "trim"))
    # Central golden fuller/spine
    c.append(_cuboid("blade_spine", (7.25, 7.0, 7.0), (8.75, 9.0, 22.5), UV_GOLD, "trim"))
    # Stepped tip
    c.append(_cuboid("blade_tip_1", (6.0, 7.45, 22.0), (10.0, 8.55, 23.75), UV_IVORY, "base"))
    c.append(_cuboid("blade_tip_2", (6.75, 7.55, 23.75), (9.25, 8.45, 25.0), UV_IVORY, "base"))
    c.append(_cuboid("blade_tip_3", (7.5, 7.65, 25.0), (8.5, 8.35, 26.25), UV_GOLD, "trim"))
    return c


def build_arcanist_focus_specs() -> list[dict]:
    """Celestial Halo Focus: Slender staff with gold bands, winged collar, golden sun-halo & floating crystal core."""
    c: list[dict] = []
    # Pommel (Z = -4 .. -1)
    c.append(_cuboid("pommel_base", (7.0, 7.0, -3.0), (9.0, 9.0, -1.0), UV_GOLD, "base"))
    c.append(_cuboid("pommel_tip", (7.5, 7.5, -4.0), (8.5, 8.5, -3.0), UV_GOLD, "trim"))
    c.append(_cuboid("pommel_wing_l", (6.0, 7.5, -2.5), (7.0, 8.5, -1.5), UV_GOLD, "trim"))
    c.append(_cuboid("pommel_wing_r", (9.0, 7.5, -2.5), (10.0, 8.5, -1.5), UV_GOLD, "trim"))
    c.append(_cuboid("pommel_gem", (7.5, 6.75, -2.5), (8.5, 9.25, -1.5), UV_CRYSTAL, "attach"))

    # Staff Shaft (Z = -1 .. 11)
    c.append(_cuboid("shaft_core", (7.25, 7.25, -1.0), (8.75, 8.75, 11.0), UV_GRIP, "base"))
    for idx, z0 in enumerate((1.0, 4.0, 7.0, 9.5)):
        c.append(_cuboid(f"shaft_band_{idx}", (7.0, 7.0, z0), (9.0, 9.0, z0 + 0.75), UV_GOLD, "trim"))

    # Winged Collar (Z = 11 .. 14)
    c.append(_cuboid("collar_base", (6.5, 6.75, 11.0), (9.5, 9.25, 13.75), UV_GOLD, "base"))
    c.append(_cuboid("collar_gem", (7.25, 6.5, 11.75), (8.75, 9.5, 13.25), UV_CRYSTAL, "attach"))
    c.append(_cuboid("collar_wing_l", (5.0, 7.25, 12.25), (6.5, 8.75, 13.75), UV_GOLD, "trim"))
    c.append(_cuboid("collar_wing_r", (9.5, 7.25, 12.25), (11.0, 8.75, 13.75), UV_GOLD, "trim"))

    # Celestial Halo Ring (Z = 13.75 .. 24.25, X = 2.75 .. 13.25)
    c.append(_cuboid("halo_bot", (6.0, 7.0, 13.75), (10.0, 9.0, 15.0), UV_GOLD, "base"))
    c.append(_cuboid("halo_top", (6.0, 7.0, 23.0), (10.0, 9.0, 24.25), UV_GOLD, "base"))
    c.append(_cuboid("halo_left", (2.75, 7.0, 17.0), (4.0, 9.0, 21.0), UV_GOLD, "base"))
    c.append(_cuboid("halo_right", (12.0, 7.0, 17.0), (13.25, 9.0, 21.0), UV_GOLD, "base"))
    # Diagonal stepped ring corners
    c.append(_cuboid("halo_bl", (4.0, 7.1, 15.0), (6.0, 8.9, 17.0), UV_GOLD, "base"))
    c.append(_cuboid("halo_br", (10.0, 7.1, 15.0), (12.0, 8.9, 17.0), UV_GOLD, "base"))
    c.append(_cuboid("halo_tl", (4.0, 7.1, 21.0), (6.0, 8.9, 23.0), UV_GOLD, "base"))
    c.append(_cuboid("halo_tr", (10.0, 7.1, 21.0), (12.0, 8.9, 23.0), UV_GOLD, "base"))

    # Sun-rays around halo (overlapping cleanly with halo ring)
    c.append(_cuboid("ray_top", (7.5, 7.35, 24.0), (8.5, 8.65, 26.0), UV_GOLD, "trim"))
    c.append(_cuboid("ray_left", (1.25, 7.35, 18.5), (3.0, 8.65, 19.5), UV_GOLD, "trim"))
    c.append(_cuboid("ray_right", (13.0, 7.35, 18.5), (14.75, 8.65, 19.5), UV_GOLD, "trim"))
    c.append(_cuboid("ray_tl", (3.25, 7.4, 21.75), (4.75, 8.6, 23.25), UV_IVORY, "trim"))
    c.append(_cuboid("ray_tr", (11.25, 7.4, 21.75), (12.75, 8.6, 23.25), UV_IVORY, "trim"))

    # Floating Celestial Crystal Core (Z = 16.75 .. 21.25)
    c.append(_cuboid("core_crystal", (6.25, 6.75, 17.25), (9.75, 9.25, 20.75), UV_CRYSTAL, "attach"))
    c.append(_cuboid("core_v", (7.0, 6.5, 16.5), (9.0, 9.5, 21.5), UV_CRYSTAL, "attach"))
    c.append(_cuboid("core_h", (5.75, 7.0, 18.0), (10.25, 9.0, 20.0), UV_GLOW, "attach"))
    return c


def build_ranger_bow_specs() -> list[dict]:
    """Lightwing Bow: Symmetrical winged ivory/gold bow limbs curving in Y-Z with azure riser & taut string."""
    c: list[dict] = []
    # Central Riser / Grip (Z = 6 .. 12, Y = 9 .. 11.5)
    c.append(_cuboid("riser_grip", (7.25, 9.25, 6.5), (8.75, 11.25, 11.5), UV_GRIP, "base"))
    c.append(_cuboid("riser_plate_f", (6.75, 11.0, 7.25), (9.25, 12.0, 10.75), UV_GOLD, "trim"))
    c.append(_cuboid("riser_gem", (7.25, 11.5, 8.25), (8.75, 12.5, 9.75), UV_CRYSTAL, "attach"))
    c.append(_cuboid("riser_gem_side", (6.5, 9.5, 8.25), (9.5, 11.0, 9.75), UV_CRYSTAL, "attach"))
    c.append(_cuboid("riser_guard_u", (7.0, 9.0, 11.5), (9.0, 11.5, 12.75), UV_GOLD, "trim"))
    c.append(_cuboid("riser_guard_l", (7.0, 9.0, 5.25), (9.0, 11.5, 6.5), UV_GOLD, "trim"))

    # Symmetric Upper (Z > 9) and Lower (Z < 9) Wing Limbs
    # Stepped arc curving from Y=10.5 back to Y=4.0 as Z moves away from center
    limb_steps = [
        # (dz_start, dz_end, y_back, y_front, half_w_ivory, half_w_gold)
        (3.75, 6.0, 8.25, 10.25, 1.25, 0.75),
        (6.0, 8.5, 6.75, 8.75, 1.5, 0.85),
        (8.5, 11.0, 5.25, 7.25, 1.25, 0.75),
        (11.0, 13.25, 4.0, 5.75, 0.9, 0.6),
    ]
    for side, sign in (("u", 1.0), ("l", -1.0)):
        zc = 9.0
        for idx, (z0, z1, yb, yf, hw_iv, hw_gd) in enumerate(limb_steps):
            za = zc + sign * z0
            zb = zc + sign * z1
            z_min, z_max = min(za, zb), max(za, zb)
            c.append(_cuboid(f"limb_{side}_{idx}_ivory", (8.0 - hw_iv, yb, z_min), (8.0 + hw_iv, yf, z_max), UV_IVORY, "base"))
            c.append(_cuboid(f"limb_{side}_{idx}_gold", (8.0 - hw_gd, yf - 0.35, z_min), (8.0 + hw_gd, yf + 0.5, z_max), UV_GOLD, "trim"))

        # Wing feather fins jutting outward in X
        fz0 = zc + sign * 6.5
        fz1 = zc + sign * 9.5
        c.append(_cuboid(f"wing_fin_{side}_l", (5.5, 6.25, min(fz0, fz1)), (6.75, 7.75, max(fz0, fz1)), UV_IVORY, "attach"))
        c.append(_cuboid(f"wing_fin_{side}_r", (9.25, 6.25, min(fz0, fz1)), (10.5, 7.75, max(fz0, fz1)), UV_IVORY, "attach"))

        # Golden Nock Tip
        tz0 = zc + sign * 13.25
        tz1 = zc + sign * 14.5
        c.append(_cuboid(f"limb_tip_{side}", (7.5, 3.75, min(tz0, tz1)), (8.5, 5.0, max(tz0, tz1)), UV_GOLD, "trim"))

    # Taut Bowstring connecting upper and lower nocks (Z = -4.25 .. 22.25)
    c.append(_cuboid("bowstring", (7.8, 3.85, -4.25), (8.2, 4.25, 22.25), UV_GLOW, "attach"))
    return c


def build_warden_mace_specs() -> list[dict]:
    """Sanctified Radiant Mace: Heavy flanged haft, armored bolster, 3D crossed sun-cage & radiant crystal core."""
    c: list[dict] = []
    # Heavy Pommel (Z = -4 .. -1)
    c.append(_cuboid("pommel_base", (6.5, 6.5, -3.25), (9.5, 9.5, -1.0), UV_GOLD, "base"))
    c.append(_cuboid("pommel_tip", (7.25, 7.25, -4.25), (8.75, 8.75, -3.25), UV_GOLD, "trim"))
    c.append(_cuboid("pommel_gem", (7.25, 6.25, -2.75), (8.75, 9.75, -1.5), UV_CRYSTAL, "attach"))

    # Heavy Warden Haft (Z = -1 .. 11.5)
    c.append(_cuboid("haft_core", (7.0, 7.0, -1.0), (9.0, 9.0, 11.5), UV_GRIP, "base"))
    for idx, z0 in enumerate((0.5, 3.5, 6.5, 9.5)):
        c.append(_cuboid(f"haft_band_{idx}", (6.75, 6.75, z0), (9.25, 9.25, z0 + 1.0), UV_GOLD, "trim"))

    # Armored Bolster / Collar (Z = 11.5 .. 14.5)
    c.append(_cuboid("bolster_core", (6.0, 6.0, 11.5), (10.0, 10.0, 14.5), UV_GOLD, "base"))
    c.append(_cuboid("bolster_gem_fb", (7.0, 5.75, 12.25), (9.0, 10.25, 13.75), UV_CRYSTAL, "attach"))
    c.append(_cuboid("bolster_gem_lr", (5.75, 7.0, 12.25), (10.25, 9.0, 13.75), UV_CRYSTAL, "attach"))

    # 3D Crossed Sun-Cage Mace Head (Z = 14.5 .. 24.5) - solidly joined
    # X-plane ring
    c.append(_cuboid("cage_x_bot", (4.0, 6.75, 14.5), (12.0, 9.25, 16.0), UV_GOLD, "base"))
    c.append(_cuboid("cage_x_top", (4.0, 6.75, 23.0), (12.0, 9.25, 24.5), UV_GOLD, "base"))
    c.append(_cuboid("cage_x_l", (3.0, 6.75, 15.5), (4.5, 9.25, 23.5), UV_GOLD, "base"))
    c.append(_cuboid("cage_x_r", (11.5, 6.75, 15.5), (13.0, 9.25, 23.5), UV_GOLD, "base"))
    # Y-plane ring (gives 3D bulk for Warden Mace!)
    c.append(_cuboid("cage_y_f", (6.75, 3.0, 15.5), (9.25, 4.5, 23.5), UV_GOLD, "base"))
    c.append(_cuboid("cage_y_b", (6.75, 11.5, 15.5), (9.25, 13.0, 23.5), UV_GOLD, "base"))
    c.append(_cuboid("cage_y_bot", (6.75, 4.0, 14.5), (9.25, 12.0, 16.0), UV_GOLD, "base"))
    c.append(_cuboid("cage_y_top", (6.75, 4.0, 23.0), (9.25, 12.0, 24.5), UV_GOLD, "base"))

    # Heavy 3D Radiant Spikes
    c.append(_cuboid("spike_top", (7.25, 7.25, 24.5), (8.75, 8.75, 26.5), UV_IVORY, "trim"))
    c.append(_cuboid("spike_l", (1.25, 7.25, 18.75), (3.0, 8.75, 20.25), UV_IVORY, "trim"))
    c.append(_cuboid("spike_r", (13.0, 7.25, 18.75), (14.75, 8.75, 20.25), UV_IVORY, "trim"))
    c.append(_cuboid("spike_f", (7.25, 1.25, 18.75), (8.75, 3.0, 20.25), UV_IVORY, "trim"))
    c.append(_cuboid("spike_b", (7.25, 13.0, 18.75), (8.75, 14.75, 20.25), UV_IVORY, "trim"))

    # Sanctified Azure Crystal Core inside cage
    c.append(_cuboid("mace_core", (5.5, 5.5, 17.0), (10.5, 10.5, 22.0), UV_CRYSTAL, "attach"))
    c.append(_cuboid("mace_core_glow", (6.5, 6.5, 16.25), (9.5, 9.5, 22.75), UV_GLOW, "attach"))
    return c


def _scale_uv_for_mc(uv_rect: list[int] | tuple[int, ...]) -> list[float]:
    sx = 16.0 / float(TEX_W)
    sy = 16.0 / float(TEX_H)
    return [
        round(uv_rect[0] * sx, 4),
        round(uv_rect[1] * sy, 4),
        round(uv_rect[2] * sx, 4),
        round(uv_rect[3] * sy, 4),
    ]


def produce_weapon(weapon_id: str, display_name: str, specs: list[dict]) -> dict:
    abk.reset_scene(scene_name=weapon_id, factory_empty=True, create_standard_collections=True)

    tex_path = os.path.join(M3_UX_DIR, "textures", "weapons", f"{weapon_id}.png")
    pack_tex_path = os.path.join(M3_UX_DIR, "prototype_pack", "assets", "ashen", "textures", "item", "weapon", f"{weapon_id}.png")
    blend_path = os.path.join(M3_UX_DIR, "blender", "weapons", f"{weapon_id}_r1.blend")
    render_dir = os.path.join(M3_UX_DIR, "renders", "weapons", weapon_id)
    uv_path = os.path.join(render_dir, f"{weapon_id}_uv.png")
    stats_path = os.path.join(render_dir, f"{weapon_id}_stats.json")
    mc_model_path = os.path.join(M3_UX_DIR, "prototype_pack", "assets", "ashen", "models", "item", "weapon", f"{weapon_id}.json")
    mc_item_path = os.path.join(M3_UX_DIR, "prototype_pack", "assets", "ashen", "items", "weapon", f"{weapon_id}.json")

    os.makedirs(render_dir, exist_ok=True)
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    os.makedirs(os.path.dirname(pack_tex_path), exist_ok=True)

    # 1. Create Closest sRGB pixel-art texture atlas and copy to prototype_pack
    img = abk.create_solid_pixel_png(
        out_path=tex_path,
        width=TEX_W,
        height=TEX_H,
        pixel_fn=_seraphim_atlas_pixel,
        image_name=f"{weapon_id}_atlas",
    )
    shutil.copy2(tex_path, pack_tex_path)

    mat = abk.create_pixel_atlas_material(
        name=f"Mat_{weapon_id}",
        image=img,
        colorspace="sRGB",
        roughness=0.55,
        metallic=0.15,
        use_alpha=False,
    )

    # 2. Build batched voxel meshes by collection layer
    layer_map = {
        "base": ("Voxel_Base", f"{weapon_id}_Base"),
        "trim": ("Voxel_Trim", f"{weapon_id}_Trim"),
        "attach": ("Voxel_Attachments", f"{weapon_id}_Attachments"),
    }
    created_objs = []
    for layer_key, (col_name, obj_name) in layer_map.items():
        layer_specs = [s for s in specs if s.get("layer", "base") == layer_key]
        if not layer_specs:
            continue
        obj = abk.build_voxel_batch(
            name=obj_name,
            cuboids=layer_specs,
            origin_px=ORIGIN_PX,
            material=mat,
            collection=col_name,
            grid_step_px=0.25,
            z_fight_inset_m=0.0005,
            tex_size=(TEX_W, TEX_H),
        )
        created_objs.append(obj)

    # 3. Studio lighting & standardized cameras
    abk.setup_studio_lighting()
    abk.setup_cameras(target_objects=created_objs, ortho_padding=1.35)

    # 4. Save _r1 .blend
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend_path))

    # 5. Render 7 required views
    render_views = ("front", "back", "left", "right", "three_quarter", "transparent", "icon")
    rendered_paths = {}
    for view in render_views:
        out_png = os.path.join(render_dir, f"{weapon_id}_{view}.png")
        abk.render_camera_view(cam_name=view, out_path=out_png, width=512, height=512)
        rendered_paths[view] = out_png

    # 6. Export UV preview
    abk.export_uv_layout(objects=created_objs, out_png_path=uv_path, size=(512, 512))

    # 7. Export geometry stats JSON
    stats = abk.export_geometry_stats_json(out_json_path=stats_path, objects=created_objs)
    stats["weapon_id"] = weapon_id
    stats["display_name"] = display_name
    stats["cuboid_count"] = len(specs)
    with open(stats_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    # 8. Export Minecraft 1.21.4 3D Item JSON & Item Definition JSON
    mc_cuboids = []
    for s in specs:
        mc_cuboids.append({
            "name": s["name"],
            "from_px": s["from_px"],
            "to_px": s["to_px"],
            "uv_rect": _scale_uv_for_mc(s["uv_rect"]),
        })

    abk.export_mc_item_json(
        out_model_json_path=mc_model_path,
        cuboids=mc_cuboids,
        texture_ref=f"ashen:item/weapon/{weapon_id}",
        credit="ASHEN REALMS - M3-UX-S0",
        item_def_json_path=mc_item_path,
        item_model_ref=f"ashen:item/weapon/{weapon_id}",
    )

    return {
        "weapon_id": weapon_id,
        "blend": blend_path,
        "texture": tex_path,
        "pack_texture": pack_tex_path,
        "uv": uv_path,
        "stats": stats_path,
        "mc_model": mc_model_path,
        "mc_item": mc_item_path,
        "renders": rendered_paths,
        "cuboids": len(specs),
        "triangles": stats["total_triangles"],
    }


def main() -> None:
    weapons = [
        ("seraphim_vanguard_broadsword_t1", "Dawn Aegis Blade", build_vanguard_broadsword_specs()),
        ("seraphim_arcanist_focus_t1", "Celestial Halo Focus", build_arcanist_focus_specs()),
        ("seraphim_ranger_bow_t1", "Lightwing Bow", build_ranger_bow_specs()),
        ("seraphim_warden_mace_t1", "Sanctified Radiant Mace", build_warden_mace_specs()),
    ]
    results = []
    for wid, dname, specs in weapons:
        results.append(produce_weapon(wid, dname, specs))

    summary_path = os.path.join(M3_UX_DIR, "renders", "weapons", "pilot_weapons_build_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump({"status": "OK", "weapons": results}, f, indent=2)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        err_path = os.path.join(M3_UX_DIR, "renders", "weapons", "pilot_weapons_build_error.log")
        os.makedirs(os.path.dirname(err_path), exist_ok=True)
        with open(err_path, "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        raise
