"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R3 Pilot Weapon Builder
==================================================================
Builds the 9 Representative Pilot Weapons using ashen_r3_kit.py:
  1. human_vanguard_t1              (Royal Bastion Broadsword T1)
  2. human_vanguard_t7              (Royal Bastion Broadsword T7)
  3. seraphim_vanguard_broadsword_t1 (Dawn Aegis Blade T1)
  4. seraphim_vanguard_broadsword_t7 (Dawn Aegis Blade T7)
  5. dwarf_vanguard_t1              (Runeforge Cleaver T1)
  6. drakari_arcanist_t1            (Pyreheart Focus T1)
  7. umbrakin_warden_t1             (Twilight Seal Mace T1)
  8. high_elf_ranger_t1             (Sylvan Whisper Bow T1)
  9. human_vanguard_warhammer_t1    (Royal Bastion Warhammer T1)

Run headless via Blender 5.3.0:
  blender.exe -b --python asset_workspace/m3_ux/r3/scripts/build_r3_pilot_weapons.py
"""

from __future__ import annotations

import os
import shutil
import sys
import traceback

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R3_DIR = os.path.dirname(SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R3_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import ashen_r3_kit as r3

ORIGIN_PX = (8.0, 8.0, 0.0)


def _cuboid(
    name: str,
    from_px: tuple[float, float, float],
    to_px: tuple[float, float, float],
    uv_rect: tuple[int, int, int, int] = r3.UV128_SECONDARY,
    faces_uv: dict[str, tuple[int, int, int, int]] | None = None,
    layer: str = "base",
    rot_y_deg: float | None = None,
    rot_x_deg: float | None = None,
    rot_z_deg: float | None = None,
    pivot_px: tuple[float, float, float] | None = None,
) -> dict:
    spec: dict = {
        "name": name,
        "from_px": list(from_px),
        "to_px": list(to_px),
        "uv_rect": uv_rect,
        "faces_uv": faces_uv,
        "layer": layer,
        "grid_step_px": 0.25,
    }
    if pivot_px is None:
        pivot_px = (
            (from_px[0] + to_px[0]) * 0.5,
            (from_px[1] + to_px[1]) * 0.5,
            (from_px[2] + to_px[2]) * 0.5,
        )
    if rot_y_deg is not None and abs(rot_y_deg) > 1e-6:
        spec["rotation_deg"] = (0.0, float(rot_y_deg), 0.0)
        spec["pivot_px"] = list(pivot_px)
        spec["rotation"] = {"origin": r3.blender_to_mc_coords(pivot_px), "axis": "z", "angle": -float(rot_y_deg)}
    elif rot_x_deg is not None and abs(rot_x_deg) > 1e-6:
        spec["rotation_deg"] = (float(rot_x_deg), 0.0, 0.0)
        spec["pivot_px"] = list(pivot_px)
        spec["rotation"] = {"origin": r3.blender_to_mc_coords(pivot_px), "axis": "x", "angle": -float(rot_x_deg)}
    elif rot_z_deg is not None and abs(rot_z_deg) > 1e-6:
        spec["rotation_deg"] = (0.0, 0.0, float(rot_z_deg))
        spec["pivot_px"] = list(pivot_px)
        spec["rotation"] = {"origin": r3.blender_to_mc_coords(pivot_px), "axis": "y", "angle": float(rot_z_deg)}
    return spec


def _blade_faces() -> dict[str, tuple[int, int, int, int]]:
    return {
        "north": r3.UV128_BLADE_FACE,
        "south": r3.UV128_BLADE_FACE,
        "east":  r3.UV128_BLADE_EDGE,
        "west":  r3.UV128_BLADE_EDGE,
        "up":    r3.UV128_BLADE_EDGE,
        "down":  r3.UV128_BLADE_EDGE,
    }


def _grip_faces() -> dict[str, tuple[int, int, int, int]]:
    return {
        "north": r3.UV128_GRIP,
        "south": r3.UV128_GRIP,
        "east":  r3.UV128_GRIP,
        "west":  r3.UV128_GRIP,
        "up":    r3.UV128_POMMEL,
        "down":  r3.UV128_POMMEL,
    }


# ---------------------------------------------------------------------------
# 1-4. Broadsword Builders (Human T1/T7, Seraphim T1/T7, Dwarf T1)
# ---------------------------------------------------------------------------

def build_broadsword(race: str, tier: int = 1) -> list[dict]:
    c: list[dict] = []
    bf = _blade_faces()
    gf = _grip_faces()
    is_t7 = tier >= 7

    # Pommel
    if race == "seraphim":
        c.append(_cuboid("pommel_hub", (6.75, 6.75, -2.5), (9.25, 9.25, -0.5), r3.UV128_POMMEL, layer="base"))
        c.append(_cuboid("pommel_gem", (7.25, 6.5, -2.25), (8.75, 9.5, -0.75), r3.UV128_GEM, layer="attach"))
        c.append(_cuboid("pommel_halo_l", (5.25, 7.25, -3.5), (6.75, 8.75, -1.0), r3.UV128_GUARD, layer="trim"))
        c.append(_cuboid("pommel_halo_r", (9.25, 7.25, -3.5), (10.75, 8.75, -1.0), r3.UV128_GUARD, layer="trim"))
        c.append(_cuboid("pommel_tip", (6.0, 7.25, -4.25), (10.0, 8.75, -3.25), r3.UV128_T7_ACCENT if is_t7 else r3.UV128_GUARD, layer="trim"))
    elif race == "dwarf":
        c.append(_cuboid("pommel_anvil", (6.25, 6.5, -2.75), (9.75, 9.5, -0.5), r3.UV128_POMMEL, layer="base"))
        c.append(_cuboid("pommel_crest", (7.0, 6.25, -3.75), (9.0, 9.75, -2.5), r3.UV128_GUARD, layer="trim"))
        c.append(_cuboid("pommel_gem", (7.25, 6.0, -2.25), (8.75, 10.0, -1.0), r3.UV128_GEM, layer="attach"))
    else:  # human
        c.append(_cuboid("pommel_base", (6.5, 6.5, -2.5), (9.5, 9.5, -0.5), r3.UV128_POMMEL, layer="base"))
        c.append(_cuboid("pommel_tip", (7.25, 7.0, -3.75), (8.75, 9.0, -2.5), r3.UV128_GUARD, layer="trim"))
        c.append(_cuboid("pommel_gem", (7.25, 6.25, -2.25), (8.75, 9.75, -0.75), r3.UV128_GEM, layer="attach"))

    # Wrapped Leather Grip + Collar Rings
    c.append(_cuboid("grip_shaft", (7.0, 7.0, -0.5), (9.0, 9.0, 5.5), r3.UV128_GRIP, gf, layer="base"))
    c.append(_cuboid("grip_collar_bot", (6.75, 6.75, -0.5), (9.25, 9.25, 0.5), r3.UV128_GUARD, layer="trim"))
    c.append(_cuboid("grip_collar_mid", (6.85, 6.85, 2.25), (9.15, 9.15, 3.0), r3.UV128_GUARD, layer="trim"))
    c.append(_cuboid("grip_collar_top", (6.75, 6.75, 4.75), (9.25, 9.25, 5.5), r3.UV128_GUARD, layer="trim"))

    # Crossguard
    c.append(_cuboid("guard_hub", (6.25, 6.25, 5.5), (9.75, 9.75, 7.75), r3.UV128_GUARD, layer="trim"))
    c.append(_cuboid("guard_gem", (7.25, 6.0, 5.75), (8.75, 10.0, 7.5), r3.UV128_GEM, layer="attach"))

    if race == "human":
        c.append(_cuboid("guard_arm_l", (2.75, 6.75, 6.0), (6.25, 9.25, 7.5), r3.UV128_GUARD, layer="trim"))
        c.append(_cuboid("guard_arm_r", (9.75, 6.75, 6.0), (13.25, 9.25, 7.5), r3.UV128_GUARD, layer="trim"))
        c.append(_cuboid("guard_hook_l", (2.25, 6.5, 6.75), (3.5, 9.5, 8.75), r3.UV128_GUARD, layer="trim"))
        c.append(_cuboid("guard_hook_r", (12.5, 6.5, 6.75), (13.75, 9.5, 8.75), r3.UV128_GUARD, layer="trim"))
        c.append(_cuboid("guard_prong", (7.25, 6.75, 7.75), (8.75, 9.25, 10.25), r3.UV128_GUARD, layer="trim"))
    elif race == "seraphim":
        c.append(_cuboid("guard_wing_l1", (2.5, 6.75, 6.0), (6.25, 9.25, 7.5), r3.UV128_GUARD, layer="trim", rot_y_deg=-22.5, pivot_px=(6.25, 8.0, 6.75)))
        c.append(_cuboid("guard_wing_r1", (9.75, 6.75, 6.0), (13.5, 9.25, 7.5), r3.UV128_GUARD, layer="trim", rot_y_deg=22.5, pivot_px=(9.75, 8.0, 6.75)))
        c.append(_cuboid("guard_feather_l", (3.25, 7.0, 7.75), (5.5, 9.0, 10.0), r3.UV128_T7_ACCENT if is_t7 else r3.UV128_GUARD, layer="trim", rot_y_deg=-22.5, pivot_px=(5.5, 8.0, 7.75)))
        c.append(_cuboid("guard_feather_r", (10.5, 7.0, 7.75), (12.75, 9.0, 10.0), r3.UV128_T7_ACCENT if is_t7 else r3.UV128_GUARD, layer="trim", rot_y_deg=22.5, pivot_px=(10.5, 8.0, 7.75)))
    elif race == "dwarf":
        c.append(_cuboid("guard_block_l", (2.75, 6.5, 5.75), (6.25, 9.5, 7.75), r3.UV128_GUARD, layer="trim"))
        c.append(_cuboid("guard_block_r", (9.75, 6.5, 5.75), (13.25, 9.5, 7.75), r3.UV128_GUARD, layer="trim"))
        c.append(_cuboid("guard_lug_l", (2.25, 6.75, 5.25), (3.5, 9.25, 8.5), r3.UV128_SECONDARY, layer="base"))
        c.append(_cuboid("guard_lug_r", (12.5, 6.75, 5.25), (13.75, 9.25, 8.5), r3.UV128_SECONDARY, layer="base"))

    # Blade Geometry
    blade_w = 2.0 if race != "dwarf" else 2.5
    blade_top = 25.0 if not is_t7 else 27.5
    c.append(_cuboid("blade_main", (8.0 - blade_w, 7.25, 7.75), (8.0 + blade_w, 8.75, blade_top), r3.UV128_BLADE_FACE, bf, layer="base"))
    # Raised central spine/fuller ridge for 3D relief
    c.append(_cuboid("blade_fuller_ridge", (7.25, 7.0, 8.25), (8.75, 9.0, blade_top - 2.5), r3.UV128_RUNE_PLATE if (race == "dwarf" or is_t7) else r3.UV128_BLADE_FACE, bf, layer="attach"))
    # Stepped voxel tip
    c.append(_cuboid("blade_tip_1", (8.0 - blade_w * 0.72, 7.35, blade_top), (8.0 + blade_w * 0.72, 8.65, blade_top + 1.75), r3.UV128_BLADE_EDGE, layer="base"))
    c.append(_cuboid("blade_tip_2", (7.4, 7.5, blade_top + 1.75), (8.6, 8.5, blade_top + 3.0), r3.UV128_BLADE_EDGE, layer="base"))

    # T7 Evolved Silhouette & Enchanted Filigree
    if is_t7:
        c.append(_cuboid("t7_wing_l", (1.25, 7.0, 7.25), (3.25, 9.0, 11.25), r3.UV128_T7_ACCENT, layer="trim", rot_y_deg=-22.5, pivot_px=(3.25, 8.0, 7.25)))
        c.append(_cuboid("t7_wing_r", (12.75, 7.0, 7.25), (14.75, 9.0, 11.25), r3.UV128_T7_ACCENT, layer="trim", rot_y_deg=22.5, pivot_px=(12.75, 8.0, 7.25)))
        c.append(_cuboid("t7_flank_l", (5.25, 7.4, 10.5), (6.0, 8.6, 22.0), r3.UV128_T7_ACCENT, layer="trim"))
        c.append(_cuboid("t7_flank_r", (10.0, 7.4, 10.5), (10.75, 8.6, 22.0), r3.UV128_T7_ACCENT, layer="trim"))
        c.append(_cuboid("t7_crown_gem", (7.25, 6.75, 22.5), (8.75, 9.25, 24.5), r3.UV128_GEM, layer="attach"))

    return c


# ---------------------------------------------------------------------------
# 5. Drakari Arcanist T1 (Pyreheart Focus)
# ---------------------------------------------------------------------------

def build_drakari_arcanist_t1() -> list[dict]:
    c: list[dict] = []
    gf = _grip_faces()
    # Spiked obsidian pommel
    c.append(_cuboid("pommel_base", (6.75, 6.75, -2.5), (9.25, 9.25, -0.5), r3.UV128_POMMEL, layer="trim"))
    c.append(_cuboid("pommel_spike", (7.25, 7.25, -4.0), (8.75, 8.75, -2.5), r3.UV128_GEM, layer="attach"))
    # Shaft with obsidian scale + ember collars
    c.append(_cuboid("shaft_lower", (7.15, 7.15, -0.5), (8.85, 8.85, 13.5), r3.UV128_GRIP, gf, layer="base"))
    for z in (1.5, 5.5, 9.5, 13.5):
        c.append(_cuboid(f"shaft_ring_{z}", (6.75, 6.75, z), (9.25, 9.25, z + 1.0), r3.UV128_GUARD, layer="trim"))
    # Neck & Dragon-Horn Crown cradling the Pyreheart Orb
    c.append(_cuboid("crown_base", (6.0, 6.25, 14.5), (10.0, 9.75, 16.5), r3.UV128_GUARD, layer="trim"))
    c.append(_cuboid("horn_l_low", (3.75, 6.75, 15.5), (6.0, 9.25, 19.5), r3.UV128_SECONDARY, layer="base", rot_y_deg=-22.5, pivot_px=(6.0, 8.0, 16.0)))
    c.append(_cuboid("horn_r_low", (10.0, 6.75, 15.5), (12.25, 9.25, 19.5), r3.UV128_SECONDARY, layer="base", rot_y_deg=22.5, pivot_px=(10.0, 8.0, 16.0)))
    c.append(_cuboid("horn_l_top", (3.5, 7.0, 19.5), (5.5, 9.0, 23.25), r3.UV128_GUARD, layer="trim", rot_y_deg=22.5, pivot_px=(4.5, 8.0, 19.5)))
    c.append(_cuboid("horn_r_top", (10.5, 7.0, 19.5), (12.5, 9.0, 23.25), r3.UV128_GUARD, layer="trim", rot_y_deg=-22.5, pivot_px=(11.5, 8.0, 19.5)))
    c.append(_cuboid("crown_arch", (5.5, 7.0, 23.0), (10.5, 9.0, 24.75), r3.UV128_GUARD, layer="trim"))
    # Blazing Pyreheart Core Orb
    c.append(_cuboid("pyre_orb_core", (6.0, 6.0, 17.5), (10.0, 10.0, 21.5), r3.UV128_GEM, layer="attach"))
    c.append(_cuboid("pyre_orb_rune", (6.5, 5.75, 18.0), (9.5, 10.25, 21.0), r3.UV128_RUNE_PLATE, layer="attach"))
    return c


# ---------------------------------------------------------------------------
# 6. Umbrakin Warden T1 (Twilight Seal Mace)
# ---------------------------------------------------------------------------

def build_umbrakin_warden_t1() -> list[dict]:
    c: list[dict] = []
    gf = _grip_faces()
    c.append(_cuboid("pommel_seal", (6.5, 6.5, -2.75), (9.5, 9.5, -0.5), r3.UV128_POMMEL, layer="trim"))
    c.append(_cuboid("pommel_spike", (7.25, 7.25, -4.0), (8.75, 8.75, -2.75), r3.UV128_GEM, layer="attach"))
    c.append(_cuboid("shaft_main", (7.1, 7.1, -0.5), (8.9, 8.9, 14.5), r3.UV128_GRIP, gf, layer="base"))
    for z in (2.0, 6.5, 11.0, 14.0):
        c.append(_cuboid(f"shaft_band_{z}", (6.75, 6.75, z), (9.25, 9.25, z + 1.0), r3.UV128_GUARD, layer="trim"))
    # Star-Seal Mace Head + Amethyst Core
    c.append(_cuboid("mace_core", (6.0, 6.0, 16.5), (10.0, 10.0, 20.5), r3.UV128_GEM, layer="attach"))
    c.append(_cuboid("seal_ring_l", (3.75, 6.75, 16.0), (5.5, 9.25, 21.0), r3.UV128_SECONDARY, layer="base"))
    c.append(_cuboid("seal_ring_r", (10.5, 6.75, 16.0), (12.25, 9.25, 21.0), r3.UV128_SECONDARY, layer="base"))
    c.append(_cuboid("seal_ring_top", (5.5, 6.75, 21.0), (10.5, 9.25, 22.75), r3.UV128_SECONDARY, layer="base"))
    c.append(_cuboid("seal_ring_bot", (5.5, 6.75, 14.5), (10.5, 9.25, 16.25), r3.UV128_SECONDARY, layer="base"))
    # 4 Cardinal Amethyst Spikes
    c.append(_cuboid("spike_top", (7.0, 7.0, 22.75), (9.0, 9.0, 25.25), r3.UV128_GEM, layer="attach"))
    c.append(_cuboid("spike_left", (1.5, 7.0, 17.5), (3.75, 9.0, 19.5), r3.UV128_GEM, layer="attach"))
    c.append(_cuboid("spike_right", (12.25, 7.0, 17.5), (14.5, 9.0, 19.5), r3.UV128_GEM, layer="attach"))
    c.append(_cuboid("spike_front", (7.0, 4.25, 17.5), (9.0, 6.0, 19.5), r3.UV128_RUNE_PLATE, layer="attach"))
    c.append(_cuboid("spike_back", (7.0, 10.0, 17.5), (9.0, 11.75, 19.5), r3.UV128_RUNE_PLATE, layer="attach"))
    return c


# ---------------------------------------------------------------------------
# 7. High Elf Ranger T1 (Sylvan Whisper Bow)
# ---------------------------------------------------------------------------

def build_high_elf_ranger_t1() -> list[dict]:
    c: list[dict] = []
    gf = _grip_faces()
    # Center Riser & Grip
    c.append(_cuboid("riser_grip", (7.0, 7.0, 5.5), (9.0, 9.0, 10.5), r3.UV128_GRIP, gf, layer="base"))
    c.append(_cuboid("riser_collar_b", (6.75, 6.75, 5.0), (9.25, 9.25, 5.75), r3.UV128_GUARD, layer="trim"))
    c.append(_cuboid("riser_collar_t", (6.75, 6.75, 10.25), (9.25, 9.25, 11.0), r3.UV128_GUARD, layer="trim"))
    c.append(_cuboid("riser_gem", (7.25, 6.25, 7.25), (8.75, 9.75, 8.75), r3.UV128_GEM, layer="attach"))
    # Upper Curved Limb (negative X-rotation tilts +Z toward +Y in Blender Z-up)
    c.append(_cuboid("limb_u1", (7.25, 7.1, 10.75), (8.75, 8.9, 15.25), r3.UV128_SECONDARY, layer="base", rot_x_deg=-22.5, pivot_px=(8.0, 8.0, 10.75)))
    c.append(_cuboid("limb_u2", (7.35, 8.6, 14.5), (8.65, 10.2, 19.0), r3.UV128_SECONDARY, layer="base", rot_x_deg=-45.0, pivot_px=(8.0, 9.4, 14.5)))
    c.append(_cuboid("leaf_u", (7.0, 7.8, 13.0), (9.0, 9.6, 16.0), r3.UV128_RUNE_PLATE, layer="attach", rot_x_deg=-22.5, pivot_px=(8.0, 8.6, 13.5)))
    c.append(_cuboid("tip_u", (7.4, 11.4, 17.5), (8.6, 13.4, 19.0), r3.UV128_GUARD, layer="trim"))
    # Lower Curved Limb (positive X-rotation tilts -Z toward +Y in Blender Z-up)
    c.append(_cuboid("limb_l1", (7.25, 7.1, 0.75), (8.75, 8.9, 5.25), r3.UV128_SECONDARY, layer="base", rot_x_deg=22.5, pivot_px=(8.0, 8.0, 5.25)))
    c.append(_cuboid("limb_l2", (7.35, 8.6, -3.0), (8.65, 10.2, 1.5), r3.UV128_SECONDARY, layer="base", rot_x_deg=45.0, pivot_px=(8.0, 9.4, 1.5)))
    c.append(_cuboid("leaf_l", (7.0, 7.8, 0.0), (9.0, 9.6, 3.0), r3.UV128_RUNE_PLATE, layer="attach", rot_x_deg=22.5, pivot_px=(8.0, 8.6, 2.5)))
    c.append(_cuboid("tip_l", (7.4, 11.4, -3.0), (8.6, 13.4, -1.5), r3.UV128_GUARD, layer="trim"))
    # Taut Bowstring
    c.append(_cuboid("bowstring", (7.75, 12.25, -2.0), (8.25, 12.75, 18.0), r3.UV128_STRING_TRIM, layer="trim"))
    return c


# ---------------------------------------------------------------------------
# 8. Human Vanguard Warhammer T1
# ---------------------------------------------------------------------------

def build_human_vanguard_warhammer_t1() -> list[dict]:
    c: list[dict] = []
    gf = _grip_faces()
    bf = _blade_faces()
    c.append(_cuboid("pommel_base", (6.5, 6.5, -2.5), (9.5, 9.5, -0.5), r3.UV128_POMMEL, layer="trim"))
    c.append(_cuboid("pommel_gem", (7.25, 6.25, -2.25), (8.75, 9.75, -0.75), r3.UV128_GEM, layer="attach"))
    c.append(_cuboid("haft_main", (7.0, 7.0, -0.5), (9.0, 9.0, 15.5), r3.UV128_GRIP, gf, layer="base"))
    for z in (1.5, 6.5, 11.5, 14.75):
        c.append(_cuboid(f"haft_collar_{z}", (6.75, 6.75, z), (9.25, 9.25, z + 1.0), r3.UV128_GUARD, layer="trim"))
    # Heavy Warhammer Head
    c.append(_cuboid("hammer_core", (4.5, 5.5, 15.75), (11.5, 10.5, 21.25), r3.UV128_BLADE_FACE, bf, layer="base"))
    c.append(_cuboid("hammer_face_l", (2.5, 5.25, 15.5), (4.5, 10.75, 21.5), r3.UV128_SECONDARY, layer="base"))
    c.append(_cuboid("hammer_face_r", (11.5, 5.25, 15.5), (13.5, 10.75, 21.5), r3.UV128_SECONDARY, layer="base"))
    c.append(_cuboid("hammer_band_l", (4.25, 5.25, 15.5), (5.25, 10.75, 21.5), r3.UV128_GUARD, layer="trim"))
    c.append(_cuboid("hammer_band_r", (10.75, 5.25, 15.5), (11.75, 10.75, 21.5), r3.UV128_GUARD, layer="trim"))
    c.append(_cuboid("hammer_crest_top", (7.0, 6.75, 21.25), (9.0, 9.25, 24.5), r3.UV128_GUARD, layer="trim"))
    c.append(_cuboid("hammer_gem_f", (7.0, 5.0, 17.5), (9.0, 5.75, 19.5), r3.UV128_GEM, layer="attach"))
    c.append(_cuboid("hammer_gem_b", (7.0, 10.25, 17.5), (9.0, 11.0, 19.5), r3.UV128_GEM, layer="attach"))
    return c


# ---------------------------------------------------------------------------
# Palettes & Pilot Job Table
# ---------------------------------------------------------------------------

PALETTES = {
    "human_t1": {
        "steel": "#CBD5E1", "fuller": "#1D4ED8", "rune": "#93C5FD",
        "trim": "#D4AF37", "grip": "#5C3A21", "gem": "#38BDF8",
        "secondary": "#475569", "glow": "#60A5FA", "outline": "#161B26",
    },
    "human_t7": {
        "steel": "#E2E8F0", "fuller": "#1E40AF", "rune": "#FDE047",
        "trim": "#F59E0B", "grip": "#4A2C18", "gem": "#0EA5E9",
        "secondary": "#334155", "glow": "#38BDF8", "outline": "#111827",
    },
    "seraphim_t1": {
        "steel": "#F1F5F9", "fuller": "#D4AF37", "rune": "#FEF08A",
        "trim": "#EAB308", "grip": "#6B4423", "gem": "#38BDF8",
        "secondary": "#CBD5E1", "glow": "#7DD3FC", "outline": "#1E293B",
    },
    "seraphim_t7": {
        "steel": "#FFFFFF", "fuller": "#F59E0B", "rune": "#FEF9C3",
        "trim": "#FACC15", "grip": "#78350F", "gem": "#22D3EE",
        "secondary": "#E2E8F0", "glow": "#BAE6FD", "outline": "#1E293B",
    },
    "dwarf_t1": {
        "steel": "#CBD5E1", "fuller": "#27272A", "rune": "#F59E0B",
        "trim": "#D97706", "grip": "#57351E", "gem": "#3B82F6",
        "secondary": "#52525B", "glow": "#FBBF24", "outline": "#18181B",
    },
    "drakari_t1": {
        "steel": "#3F3F46", "fuller": "#991B1B", "rune": "#F97316",
        "trim": "#B45309", "grip": "#27272A", "gem": "#FB923C",
        "secondary": "#27272A", "glow": "#FDBA74", "outline": "#140C0C",
    },
    "umbrakin_t1": {
        "steel": "#64748B", "fuller": "#4C1D95", "rune": "#C084FC",
        "trim": "#7C3AED", "grip": "#1E1B2E", "gem": "#A855F7",
        "secondary": "#312E81", "glow": "#D8B4FE", "outline": "#0F0B1A",
    },
    "high_elf_t1": {
        "steel": "#E2E8F0", "fuller": "#15803D", "rune": "#4ADE80",
        "trim": "#D4AF37", "grip": "#4D3422", "gem": "#22C55E",
        "secondary": "#D6D3D1", "glow": "#86EFAC", "outline": "#14261C",
    },
}

PILOT_JOBS = [
    ("human_vanguard_t1",               PALETTES["human_t1"],    False, "broadsword",    lambda: build_broadsword("human", 1)),
    ("human_vanguard_t7",               PALETTES["human_t7"],    True,  "broadsword_t7", lambda: build_broadsword("human", 7)),
    ("seraphim_vanguard_broadsword_t1", PALETTES["seraphim_t1"], False, "broadsword",    lambda: build_broadsword("seraphim", 1)),
    ("seraphim_vanguard_broadsword_t7", PALETTES["seraphim_t7"], True,  "broadsword_t7", lambda: build_broadsword("seraphim", 7)),
    ("dwarf_vanguard_t1",               PALETTES["dwarf_t1"],    True,  "broadsword",    lambda: build_broadsword("dwarf", 1)),
    ("drakari_arcanist_t1",             PALETTES["drakari_t1"],  True,  "mace_focus",    build_drakari_arcanist_t1),
    ("umbrakin_warden_t1",              PALETTES["umbrakin_t1"], True,  "mace_focus",    build_umbrakin_warden_t1),
    ("high_elf_ranger_t1",              PALETTES["high_elf_t1"], True,  "bow",           build_high_elf_ranger_t1),
    ("human_vanguard_warhammer_t1",     PALETTES["human_t1"],    False, "warhammer",     build_human_vanguard_warhammer_t1),
]


def produce_pilot_weapon(weapon_id: str, palette: dict[str, str], has_runes: bool, display_preset: str, cuboids: list[dict]) -> dict:
    r3.reset_scene(scene_name=f"ASHEN_R3_{weapon_id}")
    r3.setup_studio_lighting()

    tex_path = os.path.join(R3_DIR, "textures", "weapons", f"{weapon_id}_128.png")
    img = r3.generate_weapon_texture_128(tex_path, palette=palette, has_runes=has_runes, seed=abs(hash(weapon_id)) % 10000)
    mat = r3.create_pixel_atlas_material(f"Mat_{weapon_id}_R3", image=img, roughness=0.70, metallic=0.28)

    layer_groups = {"base": [], "trim": [], "attach": []}
    for spec in cuboids:
        layer_groups.get(spec.get("layer", "base"), layer_groups["base"]).append(spec)

    created_objs: list[bpy.types.Object] = []
    for lname, col_name in [("base", "Voxel_Base"), ("trim", "Voxel_Trim"), ("attach", "Voxel_Attachments")]:
        if layer_groups[lname]:
            obj = r3.build_voxel_batch(
                name=f"{weapon_id}_{lname}",
                cuboids=layer_groups[lname],
                origin_px=ORIGIN_PX,
                material=mat,
                collection=col_name,
                tex_size=(128, 128),
            )
            created_objs.append(obj)

    r3.setup_cameras(created_objs)

    # Save clean .blend BEFORE temporary FP rig
    blend_path = os.path.join(R3_DIR, "blender", "weapons", f"{weapon_id}_r3.blend")
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    # Renders
    render_dir = os.path.join(R3_DIR, "renders", "weapons", weapon_id)
    os.makedirs(render_dir, exist_ok=True)
    for cam_name in ("front", "back", "left", "right", "three_quarter", "transparent", "icon"):
        r3.render_camera_view(cam_name, os.path.join(render_dir, f"{weapon_id}_{cam_name}.png"), width=512, height=512)

    r3.export_uv_layout(created_objs, os.path.join(render_dir, f"{weapon_id}_uv.png"), size=(512, 512))
    r3.render_firstperson_pov(
        created_objs,
        r3.CALIBRATED_DISPLAY_PRESETS[display_preset]["firstperson_righthand"],
        os.path.join(render_dir, f"{weapon_id}_fp_preview.png"),
        width=1280,
        height=720,
    )
    stats = r3.export_geometry_stats_json(os.path.join(render_dir, f"{weapon_id}_stats.json"), created_objs)

    # Export to prototype_pack_r3/assets/ashen/
    pack_ashen = os.path.join(M3_UX_DIR, "prototype_pack_r3", "assets", "ashen")
    pack_tex = os.path.join(pack_ashen, "textures", "item", "weapon", f"{weapon_id}.png")
    os.makedirs(os.path.dirname(pack_tex), exist_ok=True)
    shutil.copy2(tex_path, pack_tex)

    model_json = os.path.join(pack_ashen, "models", "item", "weapon", f"{weapon_id}.json")
    item_json = os.path.join(pack_ashen, "items", "weapon", f"{weapon_id}.json")
    r3.export_mc_item_json(
        out_model_json_path=model_json,
        cuboids=cuboids,
        texture_ref=f"ashen:item/weapon/{weapon_id}",
        display_preset=display_preset,
        item_def_json_path=item_json,
        item_model_ref=f"ashen:item/weapon/{weapon_id}",
    )

    return {"id": weapon_id, "tris": stats["total_triangles"], "bbox_px": stats["bounding_box_px"]}


def main() -> None:
    results = []
    for wid, pal, has_runes, preset, builder_fn in PILOT_JOBS:
        print(f"[R3-WPN] Building {wid} ...")
        res = produce_pilot_weapon(wid, pal, has_runes, preset, builder_fn())
        results.append(res)
        print(f"[R3-WPN] OK {wid}: tris={res['tris']} bbox_px={res['bbox_px']}")
    print(f"[R3-WPN] COMPLETE {len(results)}/9 pilot weapons.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
