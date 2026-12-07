"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 Domain A Weapon Builder (R2)
===========================================================================
Fixes DEF-R2-WPN-01, DEF-R2-WPN-02, DEF-R2-WPN-03 (saving _r2.blend and
preserving _r1.blend), and builds all 9 secondary/missing gameplay weapon
lines across all 7 races at T1 so 12/12 weapon lines have dedicated 3D voxel
geometry:
  - Vanguard: greatsword (primary), longsword, warhammer
  - Arcanist: staff, grimoire, wand (plus R2 fix for drakari_arcanist_t1 focus)
  - Ranger:   longbow (primary), crossbow, twin_daggers
  - Warden:   tower_mace (primary), halberd, runic_blade

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/scripts/build_domain_a_weapons_r2.py
Optional CLI args after '--':
  --only <comma_separated_weapon_ids>
  --skip-renders   (for fast geometry/export smoke check)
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
import build_domain_a_weapons as r1

TEX_W = 64
TEX_H = 64
ORIGIN_PX = (8.0, 8.0, 0.0)

UV_TRIM = r1.UV_TRIM
UV_PRIMARY = r1.UV_PRIMARY
UV_SECONDARY = r1.UV_SECONDARY
UV_CRYSTAL = r1.UV_CRYSTAL
UV_GRIP = r1.UV_GRIP
UV_ACCENT = r1.UV_ACCENT
UV_GLOW = r1.UV_GLOW
UV_CORE = r1.UV_CORE

ALL_RACES = ("human", "high_elf", "dwarf", "drakari", "beastfolk", "umbrakin", "seraphim")


def _cuboid(
    name: str,
    from_px: tuple[float, float, float],
    to_px: tuple[float, float, float],
    uv_rect: tuple[int, int, int, int],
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
        "uv_rect": list(uv_rect),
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
        spec["rotation"] = {
            "origin": abk.blender_to_mc_coords(pivot_px),
            "axis": "z",
            "angle": -float(rot_y_deg),
        }
    elif rot_x_deg is not None and abs(rot_x_deg) > 1e-6:
        spec["rotation_deg"] = (float(rot_x_deg), 0.0, 0.0)
        spec["pivot_px"] = list(pivot_px)
        spec["rotation"] = {
            "origin": abk.blender_to_mc_coords(pivot_px),
            "axis": "x",
            "angle": -float(rot_x_deg),
        }
    elif rot_z_deg is not None and abs(rot_z_deg) > 1e-6:
        spec["rotation_deg"] = (0.0, 0.0, float(rot_z_deg))
        spec["pivot_px"] = list(pivot_px)
        spec["rotation"] = {
            "origin": abk.blender_to_mc_coords(pivot_px),
            "axis": "y",
            "angle": float(rot_z_deg),
        }
    return spec


# ===========================================================================
# DEF-R2-WPN-01 & DEF-R2-WPN-03: Racial Vanguard & Clean T1..T7 Evolution
# ===========================================================================

def build_racial_vanguard_r2(race: str, tier: int = 1) -> list[dict]:
    c: list[dict] = []

    # --- Pommel & Grip ---
    if race == "seraphim":
        # Haloed hilt/pommel ring (Dawn Aegis Blade)
        c.append(_cuboid("pommel_hub", (6.75, 6.75, -2.5), (9.25, 9.25, -0.75), UV_TRIM, "base"))
        c.append(_cuboid("pommel_gem", (7.25, 6.5, -2.25), (8.75, 9.5, -1.0), UV_CRYSTAL, "attach"))
        c.append(_cuboid("pommel_halo_l", (5.0, 7.25, -3.75), (6.75, 8.75, -1.0), UV_TRIM, "trim"))
        c.append(_cuboid("pommel_halo_r", (9.25, 7.25, -3.75), (11.0, 8.75, -1.0), UV_TRIM, "trim"))
        c.append(_cuboid("pommel_halo_bot", (5.5, 7.25, -4.5), (10.5, 8.75, -3.25), UV_GLOW, "attach"))
    elif race == "dwarf":
        c.append(_cuboid("pommel_anvil", (5.75, 6.5, -3.5), (10.25, 9.5, -1.0), UV_SECONDARY, "base"))
        c.append(_cuboid("pommel_cap", (6.75, 6.75, -4.25), (9.25, 9.25, -3.25), UV_TRIM, "trim"))
        c.append(_cuboid("pommel_rune", (7.25, 6.25, -2.75), (8.75, 9.75, -1.5), UV_CRYSTAL, "attach"))
    elif race == "beastfolk":
        c.append(_cuboid("pommel_bone", (6.25, 6.75, -3.25), (9.75, 9.25, -1.0), UV_PRIMARY, "base"))
        c.append(_cuboid("pommel_fang", (7.0, 7.25, -4.75), (8.5, 8.75, -3.0), UV_ACCENT, "attach", rot_y_deg=-22.5, pivot_px=(7.75, 8.0, -3.0)))
        c.append(_cuboid("pommel_totem", (7.25, 6.5, -2.75), (8.75, 9.5, -1.5), UV_CRYSTAL, "attach"))
    else:
        c.append(_cuboid("pommel_base", (6.5, 6.75, -3.0), (9.5, 9.25, -1.0), UV_TRIM, "base"))
        c.append(_cuboid("pommel_tip", (7.25, 7.25, -4.0), (8.75, 8.75, -3.0), UV_TRIM, "trim"))
        c.append(_cuboid("pommel_gem", (7.25, 6.5, -2.75), (8.75, 9.5, -1.25), UV_CRYSTAL, "attach"))

    c.append(_cuboid("grip_core", (7.15, 7.15, -1.0), (8.85, 8.85, 4.0), UV_GRIP, "base"))
    c.append(_cuboid("grip_ring_1", (6.9, 6.9, 0.5), (9.1, 9.1, 1.25), UV_TRIM, "trim"))
    c.append(_cuboid("grip_ring_2", (6.9, 6.9, 2.5), (9.1, 9.1, 3.25), UV_TRIM, "trim"))

    # --- Crossguard ---
    c.append(_cuboid("guard_hub", (6.0, 6.5, 4.0), (10.0, 9.5, 7.0), UV_TRIM, "base"))
    c.append(_cuboid("guard_gem", (7.0, 6.25, 4.5), (9.0, 9.75, 6.5), UV_CRYSTAL, "attach"))

    if race == "seraphim":
        # Swept feathered winged crossguard
        c.append(_cuboid("guard_wing_in_l", (3.25, 7.0, 4.5), (6.25, 9.0, 6.5), UV_TRIM, "trim", rot_y_deg=-22.5, pivot_px=(6.0, 8.0, 5.5)))
        c.append(_cuboid("guard_wing_in_r", (9.75, 7.0, 4.5), (12.75, 9.0, 6.5), UV_TRIM, "trim", rot_y_deg=22.5, pivot_px=(10.0, 8.0, 5.5)))
        c.append(_cuboid("guard_feather_l1", (1.25, 7.25, 5.75), (4.0, 8.75, 7.75), UV_PRIMARY, "attach", rot_y_deg=-22.5, pivot_px=(3.75, 8.0, 6.5)))
        c.append(_cuboid("guard_feather_r1", (12.0, 7.25, 5.75), (14.75, 8.75, 7.75), UV_PRIMARY, "attach", rot_y_deg=22.5, pivot_px=(12.25, 8.0, 6.5)))
        c.append(_cuboid("guard_feather_l2", (2.25, 7.35, 4.0), (4.75, 8.65, 5.5), UV_ACCENT, "trim"))
        c.append(_cuboid("guard_feather_r2", (11.25, 7.35, 4.0), (13.75, 8.65, 5.5), UV_ACCENT, "trim"))
    elif race == "dwarf":
        # Chunky Runeforge anvil crossguard
        c.append(_cuboid("guard_anvil_l", (2.5, 6.25, 4.0), (6.25, 9.75, 7.0), UV_SECONDARY, "trim"))
        c.append(_cuboid("guard_anvil_r", (9.75, 6.25, 4.0), (13.5, 9.75, 7.0), UV_SECONDARY, "trim"))
        c.append(_cuboid("guard_rivet_l", (3.25, 6.0, 4.75), (4.5, 10.0, 6.25), UV_TRIM, "attach"))
        c.append(_cuboid("guard_rivet_r", (11.5, 6.0, 4.75), (12.75, 10.0, 6.25), UV_TRIM, "attach"))
    elif race == "beastfolk":
        # Bone & fang crossguard
        c.append(_cuboid("guard_bone_l", (3.0, 6.75, 4.5), (6.25, 9.25, 6.75), UV_PRIMARY, "trim"))
        c.append(_cuboid("guard_bone_r", (9.75, 6.75, 4.5), (13.0, 9.25, 6.75), UV_PRIMARY, "trim"))
        c.append(_cuboid("guard_claw_l", (1.75, 7.25, 5.5), (3.75, 8.75, 8.5), UV_ACCENT, "attach", rot_y_deg=-22.5, pivot_px=(3.25, 8.0, 5.5)))
        c.append(_cuboid("guard_claw_r", (12.25, 7.25, 5.5), (14.25, 8.75, 8.5), UV_ACCENT, "attach", rot_y_deg=22.5, pivot_px=(12.75, 8.0, 5.5)))
    else:
        # Human Royal Bastion crossguard
        c.append(_cuboid("guard_arm_l", (3.25, 7.0, 4.5), (6.25, 9.0, 6.25), UV_TRIM, "trim"))
        c.append(_cuboid("guard_arm_r", (9.75, 7.0, 4.5), (12.75, 9.0, 6.25), UV_TRIM, "trim"))
        c.append(_cuboid("guard_tip_l", (2.0, 7.25, 5.25), (3.5, 8.75, 7.25), UV_TRIM, "trim"))
        c.append(_cuboid("guard_tip_r", (12.5, 7.25, 5.25), (14.0, 8.75, 7.25), UV_TRIM, "trim"))

    # --- Blade (Distinct Racial Silhouettes) ---
    if race == "dwarf":
        # Runeforge Cleaver: wide asymmetric heavy cleaver
        c.append(_cuboid("cleaver_neck", (5.25, 7.15, 7.0), (10.75, 8.85, 10.5), UV_SECONDARY, "base"))
        c.append(_cuboid("cleaver_body_low", (4.5, 7.25, 10.5), (11.75, 8.75, 17.0), UV_PRIMARY, "base"))
        c.append(_cuboid("cleaver_body_hi", (4.25, 7.25, 17.0), (12.5, 8.75, 22.5), UV_PRIMARY, "base"))
        c.append(_cuboid("cleaver_spine", (4.0, 6.9, 7.0), (5.5, 9.1, 23.0), UV_SECONDARY, "trim"))
        c.append(_cuboid("cleaver_edge", (11.75, 7.55, 10.5), (13.0, 8.45, 22.0), UV_TRIM, "trim"))
        c.append(_cuboid("cleaver_tip_1", (4.5, 7.35, 22.5), (11.0, 8.65, 24.5), UV_PRIMARY, "base"))
        c.append(_cuboid("cleaver_tip_2", (4.75, 7.45, 24.5), (8.5, 8.55, 26.0), UV_TRIM, "trim"))
        for idx, z0 in enumerate((11.5, 15.0, 18.5)):
            c.append(_cuboid(f"cleaver_rune_{idx}", (7.0, 6.95, z0), (9.25, 9.05, z0 + 1.5), UV_CRYSTAL, "attach"))
        x_min, x_max = 4.5, 11.75
    elif race == "beastfolk":
        # Wildmane Cleaver: curved jagged bone-fang cleaver
        c.append(_cuboid("fang_base", (5.75, 7.25, 7.0), (10.25, 8.75, 12.0), UV_PRIMARY, "base"))
        c.append(_cuboid("fang_mid", (6.25, 7.25, 11.75), (10.75, 8.75, 17.5), UV_PRIMARY, "base", rot_y_deg=22.5, pivot_px=(8.0, 8.0, 12.0)))
        c.append(_cuboid("fang_spine_l", (5.5, 6.95, 7.0), (6.75, 9.05, 19.5), UV_CORE, "trim"))
        c.append(_cuboid("fang_hook_tip", (7.5, 7.35, 17.25), (11.25, 8.65, 24.0), UV_PRIMARY, "base", rot_y_deg=22.5, pivot_px=(8.75, 8.0, 17.5)))
        c.append(_cuboid("fang_tip_point", (9.5, 7.5, 23.25), (11.5, 8.5, 26.0), UV_ACCENT, "attach", rot_y_deg=45.0, pivot_px=(10.25, 8.0, 23.5)))
        # Jagged serrated teeth along cutting edge
        for idx, (z0, xoff) in enumerate(((9.5, 10.0), (13.0, 10.75), (16.5, 11.25), (20.0, 11.5))):
            c.append(_cuboid(f"fang_tooth_{idx}", (xoff, 7.45, z0), (xoff + 1.5, 8.55, z0 + 1.5), UV_ACCENT, "attach", rot_y_deg=22.5, pivot_px=(xoff, 8.0, z0 + 0.75)))
        x_min, x_max = 5.75, 10.25
    else:
        # Human & Seraphim straight/radiant broadsword (with tier evolution)
        w_bonus = 0.25 * max(0, tier - 3) if tier >= 4 else 0.0
        blade_w = 4.75 + w_bonus
        x_min, x_max = 8.0 - blade_w / 2.0, 8.0 + blade_w / 2.0
        blade_top = 22.0 + (0.5 * max(0, tier - 4) if tier >= 5 else 0.0)
        c.append(_cuboid("blade_body", (x_min, 7.3, 7.0), (x_max, 8.7, blade_top), UV_PRIMARY, "base"))
        c.append(_cuboid("blade_edge_l", (x_min - 0.5, 7.55, 8.25), (x_min, 8.45, blade_top - 0.5), UV_SECONDARY, "trim"))
        c.append(_cuboid("blade_edge_r", (x_max, 7.55, 8.25), (x_max + 0.5, 8.45, blade_top - 0.5), UV_SECONDARY, "trim"))
        fuller_uv = UV_TRIM if race == "seraphim" else UV_CRYSTAL
        c.append(_cuboid("blade_fuller", (7.35, 7.0, 7.0), (8.65, 9.0, blade_top + 0.25), fuller_uv, "trim"))
        c.append(_cuboid("blade_tip_1", (x_min + 0.5, 7.4, blade_top), (x_max - 0.5, 8.6, blade_top + 1.75), UV_PRIMARY, "base"))
        c.append(_cuboid("blade_tip_2", (7.0, 7.5, blade_top + 1.75), (9.0, 8.5, blade_top + 3.0), UV_PRIMARY, "base"))
        c.append(_cuboid("blade_tip_3", (7.5, 7.6, blade_top + 3.0), (8.5, 8.4, blade_top + 4.25), UV_TRIM, "trim"))

    # --- Clean Integrated Tier Evolution (DEF-R2-WPN-03, ZERO floating sticks!) ---
    if tier >= 2:
        c.append(_cuboid("t2_ricasso_collar", (x_min - 0.65, 7.0, 7.0), (x_max + 0.65, 9.0, 8.75), UV_TRIM, "trim"))
        c.append(_cuboid("t2_pommel_collar", (6.25, 6.75, -1.25), (9.75, 9.25, -0.5), UV_TRIM, "trim"))
    if tier >= 3:
        c.append(_cuboid("t3_guard_shoulder_l", (4.0, 7.15, 5.75), (6.0, 8.85, 8.25), UV_ACCENT, "trim"))
        c.append(_cuboid("t3_guard_shoulder_r", (10.0, 7.15, 5.75), (12.0, 8.85, 8.25), UV_ACCENT, "trim"))
        c.append(_cuboid("t3_fuller_inlay_low", (7.25, 6.85, 9.25), (8.75, 9.15, 12.25), UV_CRYSTAL, "attach"))
    if tier >= 4:
        c.append(_cuboid("t4_fuller_inlay_mid", (7.25, 6.85, 13.75), (8.75, 9.15, 17.5), UV_CRYSTAL, "attach"))
        c.append(_cuboid("t4_guard_flange_l", (2.5, 7.25, 6.25), (4.5, 8.75, 9.25), UV_CRYSTAL, "attach", rot_y_deg=-22.5, pivot_px=(4.0, 8.0, 6.5)))
        c.append(_cuboid("t4_guard_flange_r", (11.5, 7.25, 6.25), (13.5, 8.75, 9.25), UV_CRYSTAL, "attach", rot_y_deg=22.5, pivot_px=(12.0, 8.0, 6.5)))
    if tier >= 5:
        c.append(_cuboid("t5_blade_flange_l", (x_min - 1.0, 7.35, 7.5), (x_min + 0.25, 8.65, 13.5), UV_TRIM, "trim"))
        c.append(_cuboid("t5_blade_flange_r", (x_max - 0.25, 7.35, 7.5), (x_max + 1.0, 8.65, 13.5), UV_TRIM, "trim"))
        c.append(_cuboid("t5_pommel_crown", (6.0, 7.0, -4.75), (10.0, 9.0, -3.25), UV_CRYSTAL, "attach"))
    if tier >= 6:
        # Integrated stepped blade shoulders & glowing fuller vein (physically attached to blade_body!)
        c.append(_cuboid("t6_blade_wing_l", (x_min - 1.25, 7.4, 13.0), (x_min + 0.25, 8.6, 19.0), UV_GLOW, "attach"))
        c.append(_cuboid("t6_blade_wing_r", (x_max - 0.25, 7.4, 13.0), (x_max + 1.25, 8.6, 19.0), UV_GLOW, "attach"))
        c.append(_cuboid("t6_fuller_vein", (7.5, 6.8, 17.5), (8.5, 9.2, 22.0), UV_GLOW, "attach"))
    if tier >= 7:
        # Eternal Mythic: integrated crystal-edged blade ribs & radiant guard crown (zero floating sticks!)
        c.append(_cuboid("t7_mythic_rib_l", (x_min - 1.5, 7.45, 8.75), (x_min - 0.25, 8.55, 16.5), UV_CRYSTAL, "attach"))
        c.append(_cuboid("t7_mythic_rib_r", (x_max + 0.25, 7.45, 8.75), (x_max + 1.5, 8.55, 16.5), UV_CRYSTAL, "attach"))
        c.append(_cuboid("t7_guard_crest_l", (1.25, 7.3, 6.75), (3.5, 8.7, 10.5), UV_GLOW, "attach", rot_y_deg=-22.5, pivot_px=(3.25, 8.0, 7.0)))
        c.append(_cuboid("t7_guard_crest_r", (12.5, 7.3, 6.75), (14.75, 8.7, 10.5), UV_GLOW, "attach", rot_y_deg=22.5, pivot_px=(12.75, 8.0, 7.0)))
        c.append(_cuboid("t7_tip_spire", (7.4, 7.55, 25.5), (8.6, 8.45, 28.5), UV_CRYSTAL, "attach"))

    return c


# ===========================================================================
# DEF-R2-WPN-02: Drakari Arcanist, Umbrakin Warden, High Elf Ranger
# ===========================================================================

def build_drakari_arcanist_r2() -> list[dict]:
    """Pyreheart Focus: glowing rune magma orb, spiked dragon-claw cage, spiked pommel."""
    c: list[dict] = []
    # Spiked dragon-tail pommel
    c.append(_cuboid("pommel_hub", (6.75, 6.75, -2.5), (9.25, 9.25, -0.5), UV_TRIM, "base"))
    c.append(_cuboid("pommel_gem", (7.25, 6.5, -2.25), (8.75, 9.5, -1.0), UV_GLOW, "attach"))
    c.append(_cuboid("pommel_spike", (7.25, 7.25, -5.0), (8.75, 8.75, -2.5), UV_ACCENT, "attach"))
    c.append(_cuboid("pommel_barb_l", (5.5, 7.35, -3.5), (7.0, 8.65, -1.5), UV_SECONDARY, "trim", rot_y_deg=-45.0, pivot_px=(6.75, 8.0, -2.0)))
    c.append(_cuboid("pommel_barb_r", (9.0, 7.35, -3.5), (10.5, 8.65, -1.5), UV_SECONDARY, "trim", rot_y_deg=45.0, pivot_px=(9.25, 8.0, -2.0)))

    # Shaft
    c.append(_cuboid("shaft_core", (7.15, 7.15, -0.5), (8.85, 8.85, 11.5), UV_GRIP, "base"))
    for idx, z0 in enumerate((1.5, 4.75, 8.0)):
        c.append(_cuboid(f"shaft_scale_{idx}", (6.85, 6.85, z0), (9.15, 9.15, z0 + 1.0), UV_PRIMARY, "trim"))

    # Dragon-neck collar
    c.append(_cuboid("collar_base", (6.25, 6.5, 11.5), (9.75, 9.5, 14.25), UV_SECONDARY, "base"))
    c.append(_cuboid("collar_ember", (7.0, 6.25, 12.0), (9.0, 9.75, 13.75), UV_GLOW, "attach"))

    # Spiked Dragon-Claw Cage (4 curved claws wrapping the magma orb)
    c.append(_cuboid("claw_l_low", (3.75, 7.0, 13.5), (6.5, 9.0, 17.5), UV_SECONDARY, "base", rot_y_deg=-22.5, pivot_px=(6.25, 8.0, 14.0)))
    c.append(_cuboid("claw_l_up", (3.25, 7.1, 17.0), (5.5, 8.9, 22.0), UV_PRIMARY, "trim", rot_y_deg=22.5, pivot_px=(4.5, 8.0, 17.5)))
    c.append(_cuboid("claw_l_tip", (4.5, 7.35, 21.5), (6.5, 8.65, 24.5), UV_ACCENT, "attach", rot_y_deg=45.0, pivot_px=(5.0, 8.0, 22.0)))

    c.append(_cuboid("claw_r_low", (9.5, 7.0, 13.5), (12.25, 9.0, 17.5), UV_SECONDARY, "base", rot_y_deg=22.5, pivot_px=(9.75, 8.0, 14.0)))
    c.append(_cuboid("claw_r_up", (10.5, 7.1, 17.0), (12.75, 8.9, 22.0), UV_PRIMARY, "trim", rot_y_deg=-22.5, pivot_px=(11.5, 8.0, 17.5)))
    c.append(_cuboid("claw_r_tip", (9.5, 7.35, 21.5), (11.5, 8.65, 24.5), UV_ACCENT, "attach", rot_y_deg=-45.0, pivot_px=(11.0, 8.0, 22.0)))

    c.append(_cuboid("claw_spike_l", (1.5, 7.35, 17.5), (3.75, 8.65, 19.25), UV_ACCENT, "attach"))
    c.append(_cuboid("claw_spike_r", (12.25, 7.35, 17.5), (14.5, 8.65, 19.25), UV_ACCENT, "attach"))

    # Glowing Rune Magma Orb (layered voxel sphere + glowing rune face)
    c.append(_cuboid("magma_orb_core", (6.0, 6.25, 16.5), (10.0, 9.75, 20.5), UV_CRYSTAL, "attach"))
    c.append(_cuboid("magma_orb_mid", (5.5, 6.75, 17.0), (10.5, 9.25, 20.0), UV_GLOW, "attach"))
    c.append(_cuboid("magma_orb_v", (6.75, 6.5, 15.75), (9.25, 9.5, 21.25), UV_GLOW, "attach"))
    c.append(_cuboid("magma_rune_f", (7.4, 5.95, 17.25), (8.6, 10.05, 19.75), UV_GLOW, "attach"))
    c.append(_cuboid("magma_rune_h", (6.75, 5.95, 18.0), (9.25, 10.05, 19.0), UV_GLOW, "attach"))
    return c


def build_umbrakin_warden_r2() -> list[dict]:
    """Twilight Seal Mace: 8-pointed star sigil with radiating crystal spikes."""
    c: list[dict] = []
    # Pommel & Haft
    c.append(_cuboid("pommel_base", (6.5, 6.5, -3.25), (9.5, 9.5, -1.0), UV_SECONDARY, "base"))
    c.append(_cuboid("pommel_spike", (7.25, 7.25, -4.75), (8.75, 8.75, -3.25), UV_CRYSTAL, "attach"))
    c.append(_cuboid("haft_core", (7.0, 7.0, -1.0), (9.0, 9.0, 11.5), UV_GRIP, "base"))
    for idx, z0 in enumerate((1.0, 4.5, 8.0)):
        c.append(_cuboid(f"haft_band_{idx}", (6.75, 6.75, z0), (9.25, 9.25, z0 + 1.0), UV_TRIM, "trim"))
    c.append(_cuboid("bolster_core", (5.75, 5.75, 11.5), (10.25, 10.25, 14.5), UV_SECONDARY, "base"))
    c.append(_cuboid("bolster_gem", (7.0, 5.5, 12.25), (9.0, 10.5, 13.75), UV_CRYSTAL, "attach"))

    # 8-Pointed Star Sigil centered at (8, 8, 19.5)
    piv = (8.0, 8.0, 19.5)
    c.append(_cuboid("star_ring_v", (7.0, 6.5, 14.25), (9.0, 9.5, 24.75), UV_SECONDARY, "base"))
    c.append(_cuboid("star_ring_h", (2.75, 6.5, 18.5), (13.25, 9.5, 20.5), UV_SECONDARY, "base"))
    c.append(_cuboid("star_diag_1", (7.15, 6.75, 14.5), (8.85, 9.25, 24.5), UV_TRIM, "trim", rot_y_deg=45.0, pivot_px=piv))
    c.append(_cuboid("star_diag_2", (7.15, 6.75, 14.5), (8.85, 9.25, 24.5), UV_TRIM, "trim", rot_y_deg=-45.0, pivot_px=piv))
    # Depth cross-ribs (kept narrower in Y so central crystal shines)
    c.append(_cuboid("star_depth_f", (7.0, 5.25, 18.75), (9.0, 10.75, 20.25), UV_SECONDARY, "base"))

    # 8 Radiating Crystal Spikes
    c.append(_cuboid("spike_n", (7.25, 7.25, 24.5), (8.75, 8.75, 27.0), UV_CRYSTAL, "attach"))
    c.append(_cuboid("spike_w", (0.5, 7.25, 18.75), (3.0, 8.75, 20.25), UV_CRYSTAL, "attach"))
    c.append(_cuboid("spike_e", (13.0, 7.25, 18.75), (15.5, 8.75, 20.25), UV_CRYSTAL, "attach"))
    c.append(_cuboid("spike_ne", (7.35, 7.35, 24.25), (8.65, 8.65, 26.5), UV_GLOW, "attach", rot_y_deg=45.0, pivot_px=piv))
    c.append(_cuboid("spike_nw", (7.35, 7.35, 24.25), (8.65, 8.65, 26.5), UV_GLOW, "attach", rot_y_deg=-45.0, pivot_px=piv))
    c.append(_cuboid("spike_se", (7.35, 7.35, 12.5), (8.65, 8.65, 14.75), UV_GLOW, "attach", rot_y_deg=-45.0, pivot_px=piv))
    c.append(_cuboid("spike_sw", (7.35, 7.35, 12.5), (8.65, 8.65, 14.75), UV_GLOW, "attach", rot_y_deg=45.0, pivot_px=piv))

    # Central Amethyst Core (proud of cross-ribs so it glows cleanly)
    c.append(_cuboid("twilight_core", (6.0, 5.0, 17.5), (10.0, 11.0, 21.5), UV_CRYSTAL, "attach"))
    c.append(_cuboid("twilight_glow", (6.75, 4.5, 18.25), (9.25, 11.5, 20.75), UV_GLOW, "attach"))
    return c


def build_high_elf_ranger_r2() -> list[dict]:
    """Sylvan Whisper Bow: sweeping curved elven limbs + leaf/wing motifs."""
    c: list[dict] = []
    # Ornate Gold & Emerald Riser
    c.append(_cuboid("riser_grip", (7.25, 9.5, 6.75), (8.75, 11.25, 11.25), UV_GRIP, "base"))
    c.append(_cuboid("riser_collar", (6.75, 10.75, 7.25), (9.25, 12.25, 10.75), UV_TRIM, "trim"))
    c.append(_cuboid("riser_gem", (7.25, 11.75, 8.25), (8.75, 12.75, 9.75), UV_CRYSTAL, "attach"))

    # Sweeping Curved Elven Limbs (seamless overlap in Y-Z plane)
    for side, sign in (("u", 1.0), ("l", -1.0)):
        zc = 9.0
        # Inner limb sweeping up/down and slightly back
        z1a, z1b = (zc + 1.5, zc + 6.5) if sign > 0 else (zc - 6.5, zc - 1.5)
        c.append(_cuboid(f"limb_{side}_1", (7.1, 8.75, z1a), (8.9, 10.75, z1b), UV_PRIMARY, "base", rot_x_deg=-22.5 * sign, pivot_px=(8.0, 9.75, zc + sign * 2.0)))
        # Mid limb curving back gracefully
        z2a, z2b = (zc + 5.25, zc + 10.5) if sign > 0 else (zc - 10.5, zc - 5.25)
        c.append(_cuboid(f"limb_{side}_2", (7.2, 6.25, z2a), (8.8, 8.75, z2b), UV_PRIMARY, "base", rot_x_deg=-22.5 * sign, pivot_px=(8.0, 7.75, zc + sign * 6.0)))
        # Outer recurve tip meeting bowstring cleanly
        z3a, z3b = (zc + 9.5, zc + 13.75) if sign > 0 else (zc - 13.75, zc - 9.5)
        c.append(_cuboid(f"limb_{side}_3", (7.35, 3.75, z3a), (8.65, 6.25, z3b), UV_TRIM, "trim", rot_x_deg=-22.5 * sign, pivot_px=(8.0, 5.5, zc + sign * 10.0)))
        # Leaf & Wing Motifs attached directly to limbs
        lz0, lz1 = (zc + 5.5, zc + 9.0) if sign > 0 else (zc - 9.0, zc - 5.5)
        c.append(_cuboid(f"leaf_wing_{side}_l", (5.75, 6.75, lz0), (7.5, 8.5, lz1), UV_ACCENT, "attach", rot_y_deg=-22.5, pivot_px=(7.35, 7.6, (lz0 + lz1) * 0.5)))
        c.append(_cuboid(f"leaf_wing_{side}_r", (8.5, 6.75, lz0), (10.25, 8.5, lz1), UV_ACCENT, "attach", rot_y_deg=22.5, pivot_px=(8.65, 7.6, (lz0 + lz1) * 0.5)))
        tz0, tz1 = (zc + 12.25, zc + 14.5) if sign > 0 else (zc - 14.5, zc - 12.25)
        c.append(_cuboid(f"leaf_tip_{side}", (7.4, 3.35, tz0), (8.6, 5.0, tz1), UV_SECONDARY, "attach"))

    c.append(_cuboid("bowstring", (7.85, 3.65, -4.0), (8.15, 4.05, 22.0), UV_GLOW, "attach"))
    return c


# ===========================================================================
# 9 Secondary / Missing Weapon Lines (Modularly Mapped Across 7 Races)
# ===========================================================================

def _racial_guard_accents(c: list[dict], race: str, z_base: float, width_px: float = 3.5) -> None:
    """Add compact racial crossguard motifs around (8, 8, z_base)."""
    if race == "seraphim":
        c.append(_cuboid("r_wing_l", (8.0 - width_px - 1.5, 7.35, z_base), (8.0 - width_px + 0.5, 8.65, z_base + 2.25), UV_PRIMARY, "attach", rot_y_deg=-22.5))
        c.append(_cuboid("r_wing_r", (8.0 + width_px - 0.5, 7.35, z_base), (8.0 + width_px + 1.5, 8.65, z_base + 2.25), UV_PRIMARY, "attach", rot_y_deg=22.5))
    elif race == "high_elf":
        c.append(_cuboid("r_leaf_l", (8.0 - width_px - 1.25, 7.35, z_base + 0.25), (8.0 - width_px + 0.5, 8.65, z_base + 2.0), UV_ACCENT, "attach", rot_y_deg=-22.5))
        c.append(_cuboid("r_leaf_r", (8.0 + width_px - 0.5, 7.35, z_base + 0.25), (8.0 + width_px + 1.25, 8.65, z_base + 2.0), UV_ACCENT, "attach", rot_y_deg=22.5))
    elif race == "drakari":
        c.append(_cuboid("r_horn_l", (8.0 - width_px - 1.0, 7.35, z_base + 0.5), (8.0 - width_px + 0.25, 8.65, z_base + 2.75), UV_ACCENT, "attach", rot_y_deg=-22.5))
        c.append(_cuboid("r_horn_r", (8.0 + width_px - 0.25, 7.35, z_base + 0.5), (8.0 + width_px + 1.0, 8.65, z_base + 2.75), UV_ACCENT, "attach", rot_y_deg=22.5))
    elif race == "beastfolk":
        c.append(_cuboid("r_fang_l", (8.0 - width_px - 1.0, 7.35, z_base), (8.0 - width_px + 0.25, 8.65, z_base + 2.0), UV_PRIMARY, "attach"))
        c.append(_cuboid("r_fang_r", (8.0 + width_px - 0.25, 7.35, z_base), (8.0 + width_px + 1.0, 8.65, z_base + 2.0), UV_PRIMARY, "attach"))
    elif race == "umbrakin":
        c.append(_cuboid("r_spike_l", (8.0 - width_px - 1.25, 7.35, z_base + 0.25), (8.0 - width_px + 0.25, 8.65, z_base + 2.5), UV_CRYSTAL, "attach", rot_y_deg=-22.5))
        c.append(_cuboid("r_spike_r", (8.0 + width_px - 0.25, 7.35, z_base + 0.25), (8.0 + width_px + 1.25, 8.65, z_base + 2.5), UV_CRYSTAL, "attach", rot_y_deg=22.5))


def build_vanguard_longsword(race: str) -> list[dict]:
    c: list[dict] = [
        _cuboid("pommel", (6.75, 7.0, -2.5), (9.25, 9.0, -0.75), UV_TRIM, "base"),
        _cuboid("pommel_gem", (7.35, 6.75, -2.25), (8.65, 9.25, -1.0), UV_CRYSTAL, "attach"),
        _cuboid("grip", (7.35, 7.35, -0.75), (8.65, 8.65, 3.75), UV_GRIP, "base"),
        _cuboid("guard_hub", (6.25, 6.75, 3.75), (9.75, 9.25, 5.75), UV_TRIM, "base"),
        _cuboid("guard_l", (3.75, 7.25, 4.0), (6.25, 8.75, 5.5), UV_TRIM, "trim"),
        _cuboid("guard_r", (9.75, 7.25, 4.0), (12.25, 8.75, 5.5), UV_TRIM, "trim"),
        _cuboid("blade_body", (6.5, 7.45, 5.75), (9.5, 8.55, 20.5), UV_PRIMARY, "base"),
        _cuboid("blade_fuller", (7.55, 7.25, 5.75), (8.45, 8.75, 19.0), UV_SECONDARY, "trim"),
        _cuboid("blade_tip_1", (7.0, 7.55, 20.5), (9.0, 8.45, 22.25), UV_PRIMARY, "base"),
        _cuboid("blade_tip_2", (7.5, 7.65, 22.25), (8.5, 8.35, 23.75), UV_TRIM, "trim"),
    ]
    _racial_guard_accents(c, race, 4.5, 3.5)
    return c


def build_vanguard_warhammer(race: str) -> list[dict]:
    c: list[dict] = [
        _cuboid("pommel", (6.75, 6.75, -3.5), (9.25, 9.25, -1.25), UV_TRIM, "base"),
        _cuboid("haft", (7.15, 7.15, -1.25), (8.85, 8.85, 16.5), UV_GRIP, "base"),
        _cuboid("haft_band_1", (6.9, 6.9, 3.0), (9.1, 9.1, 4.0), UV_TRIM, "trim"),
        _cuboid("haft_band_2", (6.9, 6.9, 10.0), (9.1, 9.1, 11.0), UV_TRIM, "trim"),
        _cuboid("collar", (6.25, 6.25, 16.0), (9.75, 9.75, 18.25), UV_TRIM, "trim"),
        _cuboid("head_core", (4.0, 5.75, 18.25), (12.0, 10.25, 23.5), UV_PRIMARY, "base"),
        _cuboid("face_l", (2.5, 5.5, 18.0), (4.0, 10.5, 23.75), UV_SECONDARY, "trim"),
        _cuboid("face_r", (12.0, 5.5, 18.0), (13.5, 10.5, 23.75), UV_SECONDARY, "trim"),
        _cuboid("rune_fb", (6.75, 5.45, 19.25), (9.25, 10.55, 22.25), UV_CRYSTAL, "attach"),
        _cuboid("top_pike", (7.15, 7.15, 23.5), (8.85, 8.85, 26.5), UV_TRIM, "attach"),
    ]
    if race in ("drakari", "beastfolk", "umbrakin"):
        c.append(_cuboid("spike_l", (1.25, 7.25, 20.0), (2.5, 8.75, 21.75), UV_ACCENT, "attach"))
        c.append(_cuboid("spike_r", (13.5, 7.25, 20.0), (14.75, 8.75, 21.75), UV_ACCENT, "attach"))
    return c


def build_arcanist_staff(race: str) -> list[dict]:
    c: list[dict] = [
        _cuboid("ferrule", (7.0, 7.0, -4.0), (9.0, 9.0, -1.5), UV_TRIM, "trim"),
        _cuboid("shaft", (7.25, 7.25, -1.5), (8.75, 8.75, 20.0), UV_GRIP, "base"),
        _cuboid("ring_1", (6.9, 6.9, 6.0), (9.1, 9.1, 7.0), UV_TRIM, "trim"),
        _cuboid("ring_2", (6.9, 6.9, 14.0), (9.1, 9.1, 15.0), UV_TRIM, "trim"),
        _cuboid("collar", (6.25, 6.25, 19.75), (9.75, 9.75, 21.75), UV_TRIM, "base"),
        _cuboid("cradle_l", (4.5, 7.1, 21.5), (6.5, 8.9, 25.5), UV_SECONDARY, "trim", rot_y_deg=-22.5, pivot_px=(6.25, 8.0, 21.75)),
        _cuboid("cradle_r", (9.5, 7.1, 21.5), (11.5, 8.9, 25.5), UV_SECONDARY, "trim", rot_y_deg=22.5, pivot_px=(9.75, 8.0, 21.75)),
        _cuboid("orb_core", (6.5, 6.5, 22.75), (9.5, 9.5, 26.25), UV_CRYSTAL, "attach"),
        _cuboid("orb_glow", (7.0, 6.25, 23.5), (9.0, 9.75, 25.5), UV_GLOW, "attach"),
        _cuboid("finial_top", (7.35, 7.35, 26.75), (8.65, 8.65, 29.0), UV_TRIM, "trim"),
    ]
    _racial_guard_accents(c, race, 20.5, 2.5)
    return c


def build_arcanist_grimoire(race: str) -> list[dict]:
    c: list[dict] = [
        # Open/bound Arcane Tome
        _cuboid("spine", (7.0, 6.25, 4.0), (9.0, 8.25, 17.5), UV_TRIM, "base"),
        _cuboid("cover_l", (2.5, 7.0, 4.25), (7.25, 8.25, 17.25), UV_SECONDARY, "base", rot_y_deg=22.5, pivot_px=(7.25, 7.5, 10.75)),
        _cuboid("cover_r", (8.75, 7.0, 4.25), (13.5, 8.25, 17.25), UV_SECONDARY, "base", rot_y_deg=-22.5, pivot_px=(8.75, 7.5, 10.75)),
        _cuboid("pages_l", (3.25, 8.1, 4.75), (7.4, 9.35, 16.75), UV_PRIMARY, "base", rot_y_deg=22.5, pivot_px=(7.25, 8.5, 10.75)),
        _cuboid("pages_r", (8.6, 8.1, 4.75), (12.75, 9.35, 16.75), UV_PRIMARY, "base", rot_y_deg=-22.5, pivot_px=(8.75, 8.5, 10.75)),
        _cuboid("clasp_top", (6.5, 6.0, 15.5), (9.5, 8.5, 17.25), UV_TRIM, "trim"),
        _cuboid("clasp_bot", (6.5, 6.0, 4.25), (9.5, 8.5, 6.0), UV_TRIM, "trim"),
        _cuboid("sigil_core", (6.25, 9.25, 8.75), (9.75, 10.5, 12.75), UV_CRYSTAL, "attach"),
        _cuboid("sigil_glow", (7.0, 9.5, 9.5), (9.0, 10.85, 12.0), UV_GLOW, "attach"),
    ]
    if race in ("seraphim", "high_elf", "umbrakin"):
        c.append(_cuboid("crest_top", (7.0, 6.75, 17.5), (9.0, 8.5, 19.75), UV_ACCENT, "attach"))
    return c


def build_arcanist_wand(race: str) -> list[dict]:
    c: list[dict] = [
        _cuboid("pommel", (7.0, 7.0, 0.0), (9.0, 9.0, 2.0), UV_TRIM, "base"),
        _cuboid("handle", (7.25, 7.25, 2.0), (8.75, 8.75, 7.0), UV_GRIP, "base"),
        _cuboid("collar", (6.65, 6.65, 7.0), (9.35, 9.35, 8.5), UV_TRIM, "trim"),
        _cuboid("shaft_mid", (7.4, 7.4, 8.5), (8.6, 8.6, 14.5), UV_SECONDARY, "base"),
        _cuboid("tip_collar", (6.85, 6.85, 14.25), (9.15, 9.15, 15.5), UV_TRIM, "trim"),
        _cuboid("tip_crystal", (7.0, 7.0, 15.5), (9.0, 9.0, 18.75), UV_CRYSTAL, "attach"),
        _cuboid("tip_glow", (7.4, 6.75, 16.25), (8.6, 9.25, 18.0), UV_GLOW, "attach"),
    ]
    _racial_guard_accents(c, race, 14.25, 1.5)
    return c


def build_ranger_crossbow(race: str) -> list[dict]:
    c: list[dict] = [
        # Stock & Rail along Y-axis (front = -Y, back = +Y)
        _cuboid("stock", (7.15, 4.0, 7.0), (8.85, 14.5, 9.25), UV_GRIP, "base"),
        _cuboid("butt", (7.0, 13.5, 6.25), (9.0, 15.5, 9.75), UV_TRIM, "trim"),
        _cuboid("grip", (7.35, 10.0, 3.5), (8.65, 11.75, 7.25), UV_GRIP, "base"),
        _cuboid("rail_trim", (7.0, 2.0, 8.75), (9.0, 10.5, 9.75), UV_SECONDARY, "trim"),
        _cuboid("stirrup", (6.5, 0.5, 7.25), (9.5, 2.5, 9.0), UV_TRIM, "trim"),
        # Prod (bow arms)
        _cuboid("prod_hub", (6.25, 2.0, 7.25), (9.75, 4.5, 9.5), UV_TRIM, "base"),
        _cuboid("prod_l", (1.25, 3.25, 7.65), (6.5, 4.75, 9.15), UV_PRIMARY, "base", rot_z_deg=22.5, pivot_px=(6.25, 3.75, 8.4)),
        _cuboid("prod_r", (9.5, 3.25, 7.65), (14.75, 4.75, 9.15), UV_PRIMARY, "base", rot_z_deg=-22.5, pivot_px=(9.75, 3.75, 8.4)),
        # String & Loaded Bolt
        _cuboid("string_l", (1.75, 5.25, 8.2), (8.0, 5.65, 8.6), UV_GLOW, "attach", rot_z_deg=-22.5, pivot_px=(8.0, 5.45, 8.4)),
        _cuboid("string_r", (8.0, 5.25, 8.2), (14.25, 5.65, 8.6), UV_GLOW, "attach", rot_z_deg=22.5, pivot_px=(8.0, 5.45, 8.4)),
        _cuboid("bolt_shaft", (7.65, 1.5, 9.65), (8.35, 9.5, 10.35), UV_CRYSTAL, "attach"),
    ]
    if race in ("dwarf", "drakari", "umbrakin"):
        c.append(_cuboid("sight_crest", (7.25, 7.5, 9.75), (8.75, 9.0, 11.25), UV_ACCENT, "attach"))
    return c


def build_ranger_twin_daggers(race: str) -> list[dict]:
    c: list[dict] = []
    for side, cx in (("l", 4.5), ("r", 11.5)):
        c.extend([
            _cuboid(f"{side}_pommel", (cx - 0.9, 7.25, 0.0), (cx + 0.9, 8.75, 1.5), UV_TRIM, "base"),
            _cuboid(f"{side}_gem", (cx - 0.5, 7.0, 0.35), (cx + 0.5, 9.0, 1.15), UV_CRYSTAL, "attach"),
            _cuboid(f"{side}_grip", (cx - 0.65, 7.4, 1.5), (cx + 0.65, 8.6, 5.25), UV_GRIP, "base"),
            _cuboid(f"{side}_guard", (cx - 1.75, 7.15, 5.25), (cx + 1.75, 8.85, 6.5), UV_TRIM, "trim"),
            _cuboid(f"{side}_blade", (cx - 1.0, 7.5, 6.5), (cx + 1.0, 8.5, 14.5), UV_PRIMARY, "base"),
            _cuboid(f"{side}_edge", (cx - 0.35, 7.35, 6.5), (cx + 0.35, 8.65, 14.0), UV_SECONDARY, "trim"),
            _cuboid(f"{side}_tip", (cx - 0.55, 7.6, 14.5), (cx + 0.55, 8.4, 16.5), UV_ACCENT, "attach"),
        ])
    return c


def build_warden_halberd(race: str) -> list[dict]:
    c: list[dict] = [
        _cuboid("butt_cap", (7.0, 7.0, -4.0), (9.0, 9.0, -1.5), UV_TRIM, "trim"),
        _cuboid("pole", (7.2, 7.2, -1.5), (8.8, 8.8, 25.0), UV_GRIP, "base"),
        _cuboid("pole_band_1", (6.9, 6.9, 6.0), (9.1, 9.1, 7.0), UV_TRIM, "trim"),
        _cuboid("pole_band_2", (6.9, 6.9, 17.5), (9.1, 9.1, 18.75), UV_TRIM, "trim"),
        _cuboid("socket", (6.5, 6.5, 19.0), (9.5, 9.5, 24.5), UV_SECONDARY, "base"),
        # Broad Crescent Axe Blade (+X)
        _cuboid("axe_neck", (9.25, 7.25, 20.0), (12.25, 8.75, 23.5), UV_PRIMARY, "base"),
        _cuboid("axe_edge", (12.0, 7.45, 18.5), (14.25, 8.55, 25.0), UV_PRIMARY, "base"),
        _cuboid("axe_trim", (13.75, 7.6, 18.75), (14.75, 8.4, 24.75), UV_TRIM, "trim"),
        # Back Armor-Piercing Fluke (-X)
        _cuboid("fluke", (3.75, 7.35, 21.0), (6.75, 8.65, 22.75), UV_SECONDARY, "trim", rot_y_deg=-22.5, pivot_px=(6.75, 8.0, 22.0)),
        # Top Spear Point
        _cuboid("spear_base", (7.0, 7.25, 24.5), (9.0, 8.75, 27.5), UV_PRIMARY, "base"),
        _cuboid("spear_tip", (7.45, 7.5, 27.5), (8.55, 8.5, 30.0), UV_CRYSTAL, "attach"),
        _cuboid("socket_rune", (7.15, 6.25, 21.0), (8.85, 9.75, 22.75), UV_CRYSTAL, "attach"),
    ]
    return c


def build_warden_runic_blade(race: str) -> list[dict]:
    c: list[dict] = [
        _cuboid("pommel", (6.5, 6.75, -3.0), (9.5, 9.25, -1.0), UV_TRIM, "base"),
        _cuboid("pommel_gem", (7.25, 6.5, -2.75), (8.75, 9.5, -1.25), UV_CRYSTAL, "attach"),
        _cuboid("grip", (7.15, 7.15, -1.0), (8.85, 8.85, 4.0), UV_GRIP, "base"),
        _cuboid("guard_hub", (5.75, 6.5, 4.0), (10.25, 9.5, 7.0), UV_SECONDARY, "base"),
        _cuboid("guard_sigil_l", (2.75, 7.1, 4.5), (5.75, 8.9, 6.75), UV_TRIM, "trim"),
        _cuboid("guard_sigil_r", (10.25, 7.1, 4.5), (13.25, 8.9, 6.75), UV_TRIM, "trim"),
        _cuboid("blade_body", (5.5, 7.3, 7.0), (10.5, 8.7, 22.0), UV_PRIMARY, "base"),
        _cuboid("blade_edge_l", (5.0, 7.55, 7.5), (5.5, 8.45, 21.5), UV_SECONDARY, "trim"),
        _cuboid("blade_edge_r", (10.5, 7.55, 7.5), (11.0, 8.45, 21.5), UV_SECONDARY, "trim"),
        _cuboid("rune_channel", (7.25, 7.0, 7.0), (8.75, 9.0, 21.5), UV_CRYSTAL, "attach"),
        _cuboid("rune_glyph_1", (6.75, 6.85, 10.5), (9.25, 9.15, 12.0), UV_GLOW, "attach"),
        _cuboid("rune_glyph_2", (6.75, 6.85, 15.5), (9.25, 9.15, 17.0), UV_GLOW, "attach"),
        _cuboid("blade_tip_1", (6.25, 7.4, 22.0), (9.75, 8.6, 24.0), UV_PRIMARY, "base"),
        _cuboid("blade_tip_2", (7.25, 7.55, 24.0), (8.75, 8.45, 26.0), UV_TRIM, "trim"),
    ]
    _racial_guard_accents(c, race, 5.25, 4.5)
    return c


# ===========================================================================
# Production Runner (Saves _r2.blend, Preserves _r1.blend, Exports All Assets)
# ===========================================================================

def _scale_uv_for_mc(uv_rect: list[int] | tuple[int, ...]) -> list[float]:
    sx = 16.0 / float(TEX_W)
    sy = 16.0 / float(TEX_H)
    return [round(uv_rect[0] * sx, 4), round(uv_rect[1] * sy, 4), round(uv_rect[2] * sx, 4), round(uv_rect[3] * sy, 4)]


def produce_weapon_r2(weapon_id: str, race: str, tier: int, specs: list[dict], skip_renders: bool = False) -> dict:
    abk.reset_scene(scene_name=weapon_id, factory_empty=True, create_standard_collections=True)

    tex_path = os.path.join(M3_UX_DIR, "textures", "weapons", f"{weapon_id}.png")
    pack_tex_path = os.path.join(M3_UX_DIR, "prototype_pack", "assets", "ashen", "textures", "item", "weapon", f"{weapon_id}.png")
    blend_path = os.path.join(M3_UX_DIR, "blender", "weapons", f"{weapon_id}_r2.blend")
    render_dir = os.path.join(M3_UX_DIR, "renders", "weapons", weapon_id)
    uv_path = os.path.join(render_dir, f"{weapon_id}_uv.png")
    stats_path = os.path.join(render_dir, f"{weapon_id}_stats.json")
    mc_model_path = os.path.join(M3_UX_DIR, "prototype_pack", "assets", "ashen", "models", "item", "weapon", f"{weapon_id}.json")
    mc_item_path = os.path.join(M3_UX_DIR, "prototype_pack", "assets", "ashen", "items", "weapon", f"{weapon_id}.json")

    os.makedirs(render_dir, exist_ok=True)
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    os.makedirs(os.path.dirname(pack_tex_path), exist_ok=True)

    palette = dict(r1.RACE_PALETTES[race])
    if tier in r1.TIER_TRIM_OVERRIDES and r1.TIER_TRIM_OVERRIDES[tier] is not None:
        palette["trim"] = r1.TIER_TRIM_OVERRIDES[tier]

    img = abk.create_solid_pixel_png(
        out_path=tex_path,
        width=TEX_W,
        height=TEX_H,
        pixel_fn=r1.make_palette_pixel_fn(palette),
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

    abk.setup_studio_lighting()
    abk.setup_cameras(target_objects=created_objs, ortho_padding=1.35)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend_path))

    if not skip_renders:
        for view in ("front", "back", "left", "right", "three_quarter", "transparent", "icon"):
            out_png = os.path.join(render_dir, f"{weapon_id}_{view}.png")
            abk.render_camera_view(cam_name=view, out_path=out_png, width=512, height=512, samples=8)
        abk.export_uv_layout(objects=created_objs, out_png_path=uv_path, size=(512, 512))

    stats = abk.export_geometry_stats_json(out_json_path=stats_path, objects=created_objs)
    stats["weapon_id"] = weapon_id
    stats["race"] = race
    stats["tier"] = tier
    stats["revision"] = "R2"
    stats["cuboid_count"] = len(specs)
    with open(stats_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    mc_cuboids = []
    for s in specs:
        entry = {
            "name": s["name"],
            "from_px": s["from_px"],
            "to_px": s["to_px"],
            "uv_rect": _scale_uv_for_mc(s["uv_rect"]),
        }
        if "rotation" in s:
            entry["rotation"] = s["rotation"]
        mc_cuboids.append(entry)

    abk.export_mc_item_json(
        out_model_json_path=mc_model_path,
        cuboids=mc_cuboids,
        texture_ref=f"ashen:item/weapon/{weapon_id}",
        credit="ASHEN REALMS - M3-UX-S0 R2",
        item_def_json_path=mc_item_path,
        item_model_ref=f"ashen:item/weapon/{weapon_id}",
    )

    return {
        "weapon_id": weapon_id,
        "race": race,
        "tier": tier,
        "cuboids": len(specs),
        "triangles": stats["total_triangles"],
        "blend": blend_path,
        "mc_model": mc_model_path,
    }


def collect_jobs() -> list[tuple[str, str, int, list[dict]]]:
    jobs: list[tuple[str, str, int, list[dict]]] = []

    # 1. DEF-R2-WPN-01 & DEF-R2-WPN-03: Human T1..T7, Seraphim T1..T7, Dwarf T1, Beastfolk T1
    for t in range(1, 8):
        jobs.append((f"human_vanguard_t{t}", "human", t, build_racial_vanguard_r2("human", t)))
        jobs.append((f"seraphim_vanguard_broadsword_t{t}", "seraphim", t, build_racial_vanguard_r2("seraphim", t)))
    jobs.append(("dwarf_vanguard_t1", "dwarf", 1, build_racial_vanguard_r2("dwarf", 1)))
    jobs.append(("beastfolk_vanguard_t1", "beastfolk", 1, build_racial_vanguard_r2("beastfolk", 1)))

    # 2. DEF-R2-WPN-02: Drakari Arcanist, Umbrakin Warden, High Elf Ranger
    jobs.append(("drakari_arcanist_t1", "drakari", 1, build_drakari_arcanist_r2()))
    jobs.append(("umbrakin_warden_t1", "umbrakin", 1, build_umbrakin_warden_r2()))
    jobs.append(("high_elf_ranger_t1", "high_elf", 1, build_high_elf_ranger_r2()))

    # 3. 9 Secondary/Missing Weapon Lines x 7 Races at T1 (completing 12/12 lines)
    secondary_builders = (
        ("vanguard_longsword", build_vanguard_longsword),
        ("vanguard_warhammer", build_vanguard_warhammer),
        ("arcanist_staff", build_arcanist_staff),
        ("arcanist_grimoire", build_arcanist_grimoire),
        ("arcanist_wand", build_arcanist_wand),
        ("ranger_crossbow", build_ranger_crossbow),
        ("ranger_twin_daggers", build_ranger_twin_daggers),
        ("warden_halberd", build_warden_halberd),
        ("warden_runic_blade", build_warden_runic_blade),
    )
    for line_key, fn in secondary_builders:
        for race in ALL_RACES:
            wid = f"{race}_{line_key}_t1"
            jobs.append((wid, race, 1, fn(race)))

    return jobs


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only_ids = None
    skip_renders = "--skip-renders" in argv
    if "--only" in argv:
        idx = argv.index("--only")
        if idx + 1 < len(argv):
            only_ids = {x.strip() for x in argv[idx + 1].split(",") if x.strip()}

    jobs = collect_jobs()
    if only_ids is not None:
        jobs = [j for j in jobs if j[0] in only_ids]

    results = []
    for wid, race, tier, specs in jobs:
        results.append(produce_weapon_r2(wid, race, tier, specs, skip_renders=skip_renders))

    summary_path = os.path.join(M3_UX_DIR, "renders", "weapons", "domain_a_r2_build_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump({"status": "OK", "count": len(results), "weapons": results}, f, indent=2)
    print(f"[R2 WEAPONS] Built {len(results)} weapon models successfully.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        err_path = os.path.join(M3_UX_DIR, "renders", "weapons", "domain_a_r2_build_error.log")
        os.makedirs(os.path.dirname(err_path), exist_ok=True)
        with open(err_path, "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        raise
