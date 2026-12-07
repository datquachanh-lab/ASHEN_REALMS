"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R3 Armor Pilot Builder
=================================================================
Builds the 8 Human Vanguard T1 & T7 Armor Pieces in Blender 5.3.0:
  - human_vanguard_t1_{helmet, chestplate, leggings, boots}
  - human_vanguard_t7_{helmet, chestplate, leggings, boots}

Outputs:
  - asset_workspace/m3_ux/r3/textures/armor/human_vanguard_t{1,7}_128.png
  - asset_workspace/m3_ux/r3/blender/armor/<piece_id>_r3.blend
  - asset_workspace/m3_ux/r3/renders/armor/<piece_id>/*.png + _stats.json
  - asset_workspace/m3_ux/prototype_pack_r3/assets/ashen/items/armor/<piece_id>.json
  - asset_workspace/m3_ux/prototype_pack_r3/assets/ashen/models/item/armor/<piece_id>.json
  - asset_workspace/m3_ux/prototype_pack_r3/assets/ashen/textures/item/armor/human_vanguard_t{1,7}.png

Run headless via Blender 5.3.0:
  blender-launcher.exe -b --python asset_workspace/m3_ux/r3/scripts/build_r3_armor_pilot.py
"""

from __future__ import annotations

import json
import os
import random
import shutil
import sys
import traceback
from typing import Any

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R3_DIR = os.path.dirname(SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R3_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import ashen_r3_kit as r3

ORIGIN_PX = (8.0, 8.0, 0.0)

ARMOR_DISPLAY_PRESETS: dict[str, dict[str, dict[str, list[float]]]] = {
    "armor_helmet": {
        "thirdperson_righthand": {"rotation": [0, -90, 35], "translation": [0, 3.0, 0.5], "scale": [0.54, 0.54, 0.54]},
        "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [2.4, 1.4, -0.8], "scale": [0.38, 0.38, 0.38]},
        "gui":                   {"rotation": [30, 225, 0], "translation": [0.0, 1.0, 0], "scale": [0.76, 0.76, 0.76]},
        "ground":                {"rotation": [0, 0, 0],    "translation": [0, 3.0, 0], "scale": [0.42, 0.42, 0.42]},
        "fixed":                 {"rotation": [0, 0, 0],    "translation": [0, 1.0, 0], "scale": [0.68, 0.68, 0.68]},
    },
    "armor_chestplate": {
        "thirdperson_righthand": {"rotation": [0, -90, 35], "translation": [0, 2.5, 0.5], "scale": [0.50, 0.50, 0.50]},
        "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [2.4, 1.2, -0.8], "scale": [0.36, 0.36, 0.36]},
        "gui":                   {"rotation": [30, 225, 0], "translation": [0.0, 0.5, 0], "scale": [0.70, 0.70, 0.70]},
        "ground":                {"rotation": [0, 0, 0],    "translation": [0, 3.0, 0], "scale": [0.40, 0.40, 0.40]},
        "fixed":                 {"rotation": [0, 0, 0],    "translation": [0, 0.5, 0], "scale": [0.64, 0.64, 0.64]},
    },
    "armor_leggings": {
        "thirdperson_righthand": {"rotation": [0, -90, 35], "translation": [0, 2.5, 0.5], "scale": [0.52, 0.52, 0.52]},
        "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [2.4, 1.2, -0.8], "scale": [0.36, 0.36, 0.36]},
        "gui":                   {"rotation": [30, 225, 0], "translation": [0.0, 0.5, 0], "scale": [0.74, 0.74, 0.74]},
        "ground":                {"rotation": [0, 0, 0],    "translation": [0, 3.0, 0], "scale": [0.40, 0.40, 0.40]},
        "fixed":                 {"rotation": [0, 0, 0],    "translation": [0, 0.5, 0], "scale": [0.66, 0.66, 0.66]},
    },
    "armor_boots": {
        "thirdperson_righthand": {"rotation": [0, -90, 35], "translation": [0, 2.5, 0.5], "scale": [0.54, 0.54, 0.54]},
        "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [2.4, 1.4, -0.8], "scale": [0.38, 0.38, 0.38]},
        "gui":                   {"rotation": [30, 225, 0], "translation": [0.0, 1.2, 0], "scale": [0.76, 0.76, 0.76]},
        "ground":                {"rotation": [0, 0, 0],    "translation": [0, 3.0, 0], "scale": [0.42, 0.42, 0.42]},
        "fixed":                 {"rotation": [0, 0, 0],    "translation": [0, 1.0, 0], "scale": [0.68, 0.68, 0.68]},
    },
}

PALETTES: dict[str, dict[str, Any]] = {
    "human_vanguard_t1": {
        "steel": "#98A4B8",
        "surcoat": "#1F3B73",
        "trim": "#8F6B3E",      # Brushed bronze
        "grip": "#4E3422",      # Saddle leather
        "gem": "#3A5F94",       # Muted slate-sapphire stud
        "secondary": "#7D889B", # Forged iron-steel
        "chain": "#4B5260",     # Dark chainmail
        "glow": "#7DA3D6",
        "outline": "#171A21",
        "is_t7": False,
        "seed": 4101,
    },
    "human_vanguard_t7": {
        "steel": "#D6DFEC",     # Bright pale steel
        "surcoat": "#224694",   # Royal Kingdom Blue
        "trim": "#D9AE3E",      # Sovereign Warm Gold
        "grip": "#49352D",      # Royal dark leather
        "gem": "#38BDF8",       # Glowing Azure Crystal
        "secondary": "#C4CFE0", # Polished royal steel
        "chain": "#3C465C",     # Blued steel mail
        "glow": "#7DD3FC",      # Azure rune glow
        "outline": "#141824",
        "is_t7": True,
        "seed": 4707,
    },
}


def generate_armor_texture_128(out_path: str, pal: dict[str, Any]) -> bpy.types.Image:
    """Paint a bespoke 128x128 pixel-art armor atlas with hammered plate, surcoat, chainmail, leather, filigree, and gem."""
    canvas = r3.PixelCanvas(128, 128, bg=r3.hex_to_rgba(pal["outline"]))
    seed = int(pal["seed"])
    is_t7 = bool(pal["is_t7"])

    # Breastplate / Surcoat face (0,0,32,64)
    canvas.paint_hammered_blade_face(
        r3.UV128_BLADE_FACE,
        steel_hex=pal["steel"],
        fuller_hex=pal["surcoat"],
        rune_hex=pal["glow"] if is_t7 else None,
        outline_hex=pal["outline"],
        has_runes=is_t7,
        seed=seed + 1,
    )
    # Bevel edge (32,0,48,64)
    canvas.paint_blade_edge(r3.UV128_BLADE_EDGE, pal["steel"], pal["outline"], seed=seed + 2)
    # Gorget & Crown filigree (48,0,80,32)
    canvas.paint_guard_filigree(r3.UV128_GUARD, pal["trim"], pal["glow"], pal["outline"], seed=seed + 3)
    # Leather straps & belt (80,0,112,32)
    canvas.paint_grip_wrap(r3.UV128_GRIP, pal["grip"], pal["trim"], pal["outline"], seed=seed + 4)
    # Faceted Gem / Crest core (48,32,80,64)
    canvas.paint_gem_core(r3.UV128_GEM, pal["gem"], pal["trim"], seed=seed + 5)
    # Pauldron medallion / boss (80,32,112,64)
    canvas.paint_pommel_cap(r3.UV128_POMMEL, pal["trim"], pal["gem"], seed=seed + 6)
    # Royal tabard & greaves plate (0,64,48,112)
    canvas.paint_runic_plate(r3.UV128_RUNE_PLATE, pal["surcoat"], pal["glow"] if is_t7 else pal["trim"], seed=seed + 7)
    # Hammered steel secondary plate (48,64,96,112)
    canvas.paint_secondary_surface(r3.UV128_SECONDARY, pal["secondary"], pal["trim"], grain_dir="horizontal", seed=seed + 8)
    # Chainmail & undersuit (96,64,128,112)
    x0, y0, x1, y1 = r3.UV128_STRING_TRIM
    rng = random.Random(seed + 9)
    chain = r3.hex_to_rgba(pal["chain"])
    chain_hi = r3.mix_color(chain, (1.0, 1.0, 1.0, 1.0), 0.30)
    chain_sh = r3.shade_color(chain, 0.55)
    for ly in range(y1 - y0):
        for lx in range(x1 - x0):
            ring = ((lx % 4) in (1, 2)) ^ ((ly % 4) in (1, 2))
            c = chain_hi if ring else chain_sh
            c = r3.shade_color(c, 1.0 + rng.uniform(-0.06, 0.06))
            canvas.set_px(x0 + lx, y0 + ly, c)

    # Bottom accent trim strip (0,112,128,128)
    canvas.paint_accent_strip(r3.UV128_T7_ACCENT, pal["trim"], pal["glow"] if is_t7 else pal["steel"], seed=seed + 10)
    return canvas.save_png(out_path)


def _cuboid(
    name: str,
    from_px: tuple[float, float, float],
    to_px: tuple[float, float, float],
    uv_rect: tuple[int, int, int, int] = r3.UV128_SECONDARY,
    faces_uv: dict[str, tuple[int, int, int, int]] | None = None,
    layer: str = "base",
    rot_x_deg: float | None = None,
    rot_y_deg: float | None = None,
    rot_z_deg: float | None = None,
    pivot_px: tuple[float, float, float] | None = None,
) -> dict[str, Any]:
    spec: dict[str, Any] = {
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


# ---------------------------------------------------------------------------
# Human Vanguard T1 & T7 Geometry Builders (Zero Floating Cubes)
# ---------------------------------------------------------------------------

def build_helmet(is_t7: bool) -> list[dict[str, Any]]:
    c = [
        # Grounded gorget collar base
        _cuboid("gorget_collar", (4.25, 4.25, 0.75), (11.75, 11.75, 2.5), r3.UV128_GUARD if is_t7 else r3.UV128_SECONDARY, layer="base"),
        # Inner mail coif
        _cuboid("coif_core", (4.5, 4.5, 2.25), (11.5, 11.5, 10.5), r3.UV128_STRING_TRIM, layer="base"),
        # Sculpted steel dome
        _cuboid("helm_dome", (4.0, 4.0, 7.25), (12.0, 12.0, 11.25), r3.UV128_SECONDARY, layer="base"),
        _cuboid("helm_crown_cap", (4.75, 4.75, 11.0), (11.25, 11.25, 12.0), r3.UV128_RUNE_PLATE if is_t7 else r3.UV128_SECONDARY, layer="base"),
        # Cheek & jaw guards (connected to dome and gorget)
        _cuboid("cheek_l", (3.75, 3.75, 2.25), (4.75, 11.25, 8.0), r3.UV128_SECONDARY, layer="base"),
        _cuboid("cheek_r", (11.25, 3.75, 2.25), (12.25, 11.25, 8.0), r3.UV128_SECONDARY, layer="base"),
        # Neck guard / aventail
        _cuboid("neck_guard", (4.0, 10.5, 2.0), (12.0, 12.25, 8.0), r3.UV128_RUNE_PLATE if is_t7 else r3.UV128_STRING_TRIM, layer="base"),
        # Brow band
        _cuboid("brow_band", (3.65, 3.5, 7.75), (12.35, 12.35, 9.0), r3.UV128_GUARD, layer="trim"),
    ]
    if not is_t7:
        # T1 Visored Vanguard Helm: slotted steel visor + nasal bar + central crest ridge
        c.extend([
            _cuboid("visor_plate", (4.25, 3.15, 5.25), (11.75, 4.5, 8.0), r3.UV128_BLADE_EDGE, layer="trim"),
            _cuboid("visor_slit_bridge", (7.35, 2.95, 3.5), (8.65, 4.35, 8.5), r3.UV128_GUARD, layer="trim"),
            _cuboid("chin_guard", (4.5, 3.35, 2.25), (11.5, 4.65, 4.25), r3.UV128_SECONDARY, layer="base"),
            _cuboid("crest_ridge", (7.25, 3.75, 11.25), (8.75, 12.25, 12.75), r3.UV128_T7_ACCENT, layer="attach"),
        ])
    else:
        # T7 Sovereign Crowned Helm: 5-point gold crown, azure crystal crest, swept temple wings
        c.extend([
            _cuboid("crown_band", (3.5, 3.35, 8.5), (12.5, 12.5, 10.0), r3.UV128_T7_ACCENT, layer="trim"),
            _cuboid("crown_spire_center", (7.15, 3.15, 9.75), (8.85, 4.35, 14.0), r3.UV128_T7_ACCENT, layer="attach"),
            _cuboid("crown_spire_fl", (4.0, 3.25, 9.75), (5.5, 4.35, 12.75), r3.UV128_T7_ACCENT, layer="attach"),
            _cuboid("crown_spire_fr", (10.5, 3.25, 9.75), (12.0, 4.35, 12.75), r3.UV128_T7_ACCENT, layer="attach"),
            _cuboid("crown_spire_bl", (4.0, 11.25, 9.75), (5.5, 12.45, 12.5), r3.UV128_T7_ACCENT, layer="attach"),
            _cuboid("crown_spire_br", (10.5, 11.25, 9.75), (12.0, 12.45, 12.5), r3.UV128_T7_ACCENT, layer="attach"),
            _cuboid("crown_gem_bezel", (6.85, 2.95, 8.65), (9.15, 3.85, 11.15), r3.UV128_GUARD, layer="trim"),
            _cuboid("crown_gem_core", (7.35, 2.75, 9.15), (8.65, 3.45, 10.65), r3.UV128_GEM, layer="attach"),
            _cuboid("visor_cheek_trim_l", (3.55, 3.4, 2.5), (4.65, 4.6, 8.25), r3.UV128_T7_ACCENT, layer="trim"),
            _cuboid("visor_cheek_trim_r", (11.35, 3.4, 2.5), (12.45, 4.6, 8.25), r3.UV128_T7_ACCENT, layer="trim"),
            _cuboid("temple_wing_l", (2.65, 5.25, 8.0), (4.15, 10.5, 12.0), r3.UV128_RUNE_PLATE, layer="attach", rot_y_deg=22.5, pivot_px=(4.0, 8.0, 9.5)),
            _cuboid("temple_wing_r", (11.85, 5.25, 8.0), (13.35, 10.5, 12.0), r3.UV128_RUNE_PLATE, layer="attach", rot_y_deg=-22.5, pivot_px=(12.0, 8.0, 9.5)),
        ])
    return c


def build_chestplate(is_t7: bool) -> list[dict[str, Any]]:
    c = [
        # Torso core & backplate
        _cuboid("torso_core", (4.25, 5.25, 1.5), (11.75, 10.75, 11.75), r3.UV128_RUNE_PLATE if is_t7 else r3.UV128_STRING_TRIM, layer="base"),
        # Sculpted gorget
        _cuboid("gorget_base", (5.0, 4.85, 11.25), (11.0, 11.15, 13.0), r3.UV128_GUARD if is_t7 else r3.UV128_SECONDARY, layer="trim"),
        _cuboid("gorget_front_bevel", (5.75, 4.4, 10.5), (10.25, 5.35, 12.5), r3.UV128_T7_ACCENT if is_t7 else r3.UV128_GUARD, layer="trim"),
        # Breastplate & Backplate
        _cuboid("breastplate", (4.5, 4.35, 5.25), (11.5, 5.5, 11.5), r3.UV128_BLADE_FACE, layer="base"),
        _cuboid("backplate", (4.5, 10.5, 4.5), (11.5, 11.65, 11.5), r3.UV128_SECONDARY, layer="base"),
        # Surcoat lower skirt & leather belt
        _cuboid("surcoat_front", (4.85, 4.65, 1.25), (11.15, 5.45, 5.5), r3.UV128_RUNE_PLATE, layer="base"),
        _cuboid("belt_band", (4.0, 4.45, 2.75), (12.0, 11.55, 4.25), r3.UV128_GRIP, layer="trim"),
        _cuboid("belt_buckle", (6.85, 4.15, 2.5), (9.15, 4.9, 4.5), r3.UV128_GUARD, layer="attach"),
        # Layered Pauldrons (firmly overlapped onto shoulders!)
        _cuboid("pauldron_l_base", (1.65, 5.0, 8.75), (4.85, 11.0, 12.25), r3.UV128_SECONDARY, layer="base"),
        _cuboid("pauldron_r_base", (11.15, 5.0, 8.75), (14.35, 11.0, 12.25), r3.UV128_SECONDARY, layer="base"),
        _cuboid("pauldron_l_cap", (1.35, 5.25, 11.5), (4.65, 10.75, 13.25), r3.UV128_GUARD if is_t7 else r3.UV128_BLADE_EDGE, layer="trim", rot_y_deg=22.5, pivot_px=(4.5, 8.0, 11.75)),
        _cuboid("pauldron_r_cap", (11.35, 5.25, 11.5), (14.65, 10.75, 13.25), r3.UV128_GUARD if is_t7 else r3.UV128_BLADE_EDGE, layer="trim", rot_y_deg=-22.5, pivot_px=(11.5, 8.0, 11.75)),
        # Upper vambrace/armguards
        _cuboid("armguard_l", (2.0, 5.5, 4.5), (4.45, 10.5, 9.0), r3.UV128_STRING_TRIM, layer="base"),
        _cuboid("armguard_r", (11.55, 5.5, 4.5), (14.0, 10.5, 9.0), r3.UV128_STRING_TRIM, layer="base"),
    ]
    if not is_t7:
        c.extend([
            _cuboid("chest_crest_t1", (7.0, 4.05, 7.0), (9.0, 4.75, 10.25), r3.UV128_GUARD, layer="attach"),
            _cuboid("pauldron_boss_l", (1.35, 6.75, 9.5), (2.15, 9.25, 11.5), r3.UV128_POMMEL, layer="attach"),
            _cuboid("pauldron_boss_r", (13.85, 6.75, 9.5), (14.65, 9.25, 11.5), r3.UV128_POMMEL, layer="attach"),
        ])
    else:
        c.extend([
            # Articulated T7 Lion/Shield Crest + Azure Gem Core
            _cuboid("chest_crest_frame", (6.15, 3.95, 6.25), (9.85, 4.75, 10.5), r3.UV128_T7_ACCENT, layer="trim"),
            _cuboid("chest_gem_core", (7.15, 3.65, 7.35), (8.85, 4.35, 9.35), r3.UV128_GEM, layer="attach"),
            # Sovereign 3rd-tier winged pauldron fins + medallions
            _cuboid("pauldron_wing_l", (0.4, 5.5, 11.75), (3.25, 10.5, 14.75), r3.UV128_T7_ACCENT, layer="attach", rot_y_deg=22.5, pivot_px=(3.25, 8.0, 12.0)),
            _cuboid("pauldron_wing_r", (12.75, 5.5, 11.75), (15.6, 10.5, 14.75), r3.UV128_T7_ACCENT, layer="attach", rot_y_deg=-22.5, pivot_px=(12.75, 8.0, 12.0)),
            _cuboid("pauldron_gem_l", (1.15, 6.65, 9.4), (2.05, 9.35, 11.75), r3.UV128_GEM, layer="attach"),
            _cuboid("pauldron_gem_r", (13.95, 6.65, 9.4), (14.85, 9.35, 11.75), r3.UV128_GEM, layer="attach"),
            _cuboid("cuff_l", (1.75, 5.25, 4.25), (4.5, 10.75, 6.0), r3.UV128_T7_ACCENT, layer="trim"),
            _cuboid("cuff_r", (11.5, 5.25, 4.25), (14.25, 10.75, 6.0), r3.UV128_T7_ACCENT, layer="trim"),
        ])
    return c


def build_leggings(is_t7: bool) -> list[dict[str, Any]]:
    c = [
        # Heavy belt & waist chassis
        _cuboid("waist_chassis", (3.75, 5.25, 10.25), (12.25, 10.75, 12.75), r3.UV128_GRIP, layer="base"),
        _cuboid("waist_buckle", (6.85, 4.85, 10.35), (9.15, 5.65, 12.65), r3.UV128_T7_ACCENT if is_t7 else r3.UV128_GUARD, layer="trim"),
        # Left & Right armored cuisses (connected at hip chassis)
        _cuboid("leg_l_plate", (4.0, 5.5, 1.75), (7.65, 10.5, 10.5), r3.UV128_RUNE_PLATE if is_t7 else r3.UV128_STRING_TRIM, layer="base"),
        _cuboid("leg_r_plate", (8.35, 5.5, 1.75), (12.0, 10.5, 10.5), r3.UV128_RUNE_PLATE if is_t7 else r3.UV128_STRING_TRIM, layer="base"),
        # Front & back royal tabard
        _cuboid("tabard_front", (6.25, 4.95, 4.5), (9.75, 5.65, 10.65), r3.UV128_RUNE_PLATE, layer="trim"),
        _cuboid("tabard_back", (6.25, 10.35, 4.5), (9.75, 11.05, 10.65), r3.UV128_RUNE_PLATE, layer="trim"),
        # Side tassets
        _cuboid("tasset_l", (3.25, 5.75, 6.25), (4.35, 10.25, 10.75), r3.UV128_SECONDARY, layer="trim"),
        _cuboid("tasset_r", (11.65, 5.75, 6.25), (12.75, 10.25, 10.75), r3.UV128_SECONDARY, layer="trim"),
        # Knee cops
        _cuboid("knee_l", (4.35, 4.75, 3.25), (7.3, 5.75, 5.75), r3.UV128_GUARD if is_t7 else r3.UV128_SECONDARY, layer="attach"),
        _cuboid("knee_r", (8.7, 4.75, 3.25), (11.65, 5.75, 5.75), r3.UV128_GUARD if is_t7 else r3.UV128_SECONDARY, layer="attach"),
    ]
    if is_t7:
        c.extend([
            _cuboid("knee_gem_l", (5.15, 4.45, 3.85), (6.5, 5.1, 5.15), r3.UV128_GEM, layer="attach"),
            _cuboid("knee_gem_r", (9.5, 4.45, 3.85), (10.85, 5.1, 5.15), r3.UV128_GEM, layer="attach"),
            _cuboid("tasset_trim_l", (3.0, 6.0, 6.5), (3.55, 10.0, 10.5), r3.UV128_T7_ACCENT, layer="attach"),
            _cuboid("tasset_trim_r", (12.45, 6.0, 6.5), (13.0, 10.0, 10.5), r3.UV128_T7_ACCENT, layer="attach"),
        ])
    return c


def build_boots(is_t7: bool) -> list[dict[str, Any]]:
    c = [
        # Soles & Sabatons
        _cuboid("boot_l_sole", (3.75, 3.75, 0.0), (7.5, 10.75, 2.25), r3.UV128_GRIP, layer="base"),
        _cuboid("boot_r_sole", (8.5, 3.75, 0.0), (12.25, 10.75, 2.25), r3.UV128_GRIP, layer="base"),
        _cuboid("boot_l_toecap", (3.9, 3.45, 0.75), (7.35, 6.5, 3.25), r3.UV128_SECONDARY, layer="trim"),
        _cuboid("boot_r_toecap", (8.65, 3.45, 0.75), (12.1, 6.5, 3.25), r3.UV128_SECONDARY, layer="trim"),
        # Shin greaves
        _cuboid("boot_l_greave", (4.0, 5.25, 2.0), (7.25, 10.5, 8.25), r3.UV128_SECONDARY, layer="base"),
        _cuboid("boot_r_greave", (8.75, 5.25, 2.0), (12.0, 10.5, 8.25), r3.UV128_SECONDARY, layer="base"),
        # Top cuff & shin plate
        _cuboid("boot_l_cuff", (3.75, 4.85, 6.75), (7.5, 10.75, 8.75), r3.UV128_GUARD if is_t7 else r3.UV128_RUNE_PLATE, layer="trim"),
        _cuboid("boot_r_cuff", (8.5, 4.85, 6.75), (12.25, 10.75, 8.75), r3.UV128_GUARD if is_t7 else r3.UV128_RUNE_PLATE, layer="trim"),
        _cuboid("boot_l_shin", (4.5, 4.75, 3.0), (6.75, 5.5, 7.25), r3.UV128_BLADE_EDGE, layer="attach"),
        _cuboid("boot_r_shin", (9.25, 4.75, 3.0), (11.5, 5.5, 7.25), r3.UV128_BLADE_EDGE, layer="attach"),
    ]
    if is_t7:
        c.extend([
            _cuboid("boot_l_wing", (3.1, 7.25, 4.5), (4.15, 11.5, 8.5), r3.UV128_T7_ACCENT, layer="attach", rot_x_deg=-22.5, pivot_px=(3.8, 9.5, 6.0)),
            _cuboid("boot_r_wing", (11.85, 7.25, 4.5), (12.9, 11.5, 8.5), r3.UV128_T7_ACCENT, layer="attach", rot_x_deg=-22.5, pivot_px=(12.2, 9.5, 6.0)),
            _cuboid("boot_l_gem", (5.0, 4.5, 6.85), (6.25, 5.15, 8.35), r3.UV128_GEM, layer="attach"),
            _cuboid("boot_r_gem", (9.75, 4.5, 6.85), (11.0, 5.15, 8.35), r3.UV128_GEM, layer="attach"),
        ])
    return c


SLOT_BUILDERS = {
    "helmet":     ("armor_helmet",     build_helmet),
    "chestplate": ("armor_chestplate", build_chestplate),
    "leggings":   ("armor_leggings",   build_leggings),
    "boots":      ("armor_boots",      build_boots),
}


def export_armor_mc_json(
    out_model_json_path: str,
    cuboids: list[dict[str, Any]],
    texture_ref: str,
    display_preset: str,
    item_def_json_path: str,
    item_model_ref: str,
) -> None:
    elements = []
    for c in cuboids:
        f_mc = r3.blender_to_mc_coords(c["from_px"])
        t_mc = r3.blender_to_mc_coords(c["to_px"])
        mc_from = [min(f_mc[i], t_mc[i]) for i in range(3)]
        mc_to = [max(f_mc[i], t_mc[i]) for i in range(3)]
        default_uv128 = c.get("uv_rect", r3.UV128_SECONDARY)
        faces_uv = c.get("faces_uv") or {}
        faces = {
            fname: {"uv": r3.uv128_to_mc16(faces_uv.get(fname, default_uv128)), "texture": "#0"}
            for fname in r3.MC_FACE_NAMES
        }
        elem: dict[str, Any] = {"name": c["name"], "from": mc_from, "to": mc_to, "faces": faces}
        if c.get("rotation"):
            elem["rotation"] = c["rotation"]
        elements.append(elem)

    model_doc = {
        "credit": "ASHEN REALMS - M3-UX-S0 R3",
        "textures": {"0": texture_ref, "particle": texture_ref},
        "elements": elements,
        "display": ARMOR_DISPLAY_PRESETS[display_preset],
    }
    os.makedirs(os.path.dirname(os.path.abspath(out_model_json_path)), exist_ok=True)
    with open(out_model_json_path, "w", encoding="utf-8") as f:
        json.dump(model_doc, f, indent=2)

    os.makedirs(os.path.dirname(os.path.abspath(item_def_json_path)), exist_ok=True)
    with open(item_def_json_path, "w", encoding="utf-8") as f:
        json.dump({"model": {"type": "minecraft:model", "model": item_model_ref}}, f, indent=2)


def produce_armor_piece(tier_id: str, slot: str, pal: dict[str, Any]) -> dict[str, Any]:
    piece_id = f"{tier_id}_{slot}"
    display_preset, builder_fn = SLOT_BUILDERS[slot]
    cuboids = builder_fn(bool(pal["is_t7"]))

    r3.reset_scene(scene_name=f"ASHEN_R3_{piece_id}")
    r3.setup_studio_lighting()

    tex_path = os.path.join(R3_DIR, "textures", "armor", f"{tier_id}_128.png")
    img = generate_armor_texture_128(tex_path, pal)
    mat = r3.create_pixel_atlas_material(f"Mat_{tier_id}_R3", image=img, roughness=0.68, metallic=0.35 if pal["is_t7"] else 0.25)

    layer_groups: dict[str, list[dict[str, Any]]] = {"base": [], "trim": [], "attach": []}
    for spec in cuboids:
        layer_groups.get(spec.get("layer", "base"), layer_groups["base"]).append(spec)

    created_objs: list[bpy.types.Object] = []
    for lname, col_name in [("base", "Voxel_Base"), ("trim", "Voxel_Trim"), ("attach", "Voxel_Attachments")]:
        if layer_groups[lname]:
            obj = r3.build_voxel_batch(
                name=f"{piece_id}_{lname}",
                cuboids=layer_groups[lname],
                origin_px=ORIGIN_PX,
                material=mat,
                collection=col_name,
                tex_size=(128, 128),
            )
            created_objs.append(obj)

    r3.setup_cameras(created_objs)

    blend_path = os.path.join(R3_DIR, "blender", "armor", f"{piece_id}_r3.blend")
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    render_dir = os.path.join(R3_DIR, "renders", "armor", piece_id)
    os.makedirs(render_dir, exist_ok=True)
    for cam_name in ("front", "back", "left", "right", "three_quarter", "transparent", "icon"):
        r3.render_camera_view(cam_name, os.path.join(render_dir, f"{piece_id}_{cam_name}.png"), width=512, height=512)

    r3.export_uv_layout(created_objs, os.path.join(render_dir, f"{piece_id}_uv.png"), size=(512, 512))
    r3.render_firstperson_pov(
        created_objs,
        ARMOR_DISPLAY_PRESETS[display_preset]["firstperson_righthand"],
        os.path.join(render_dir, f"{piece_id}_fp_preview.png"),
        width=1280,
        height=720,
    )
    stats = r3.export_geometry_stats_json(os.path.join(render_dir, f"{piece_id}_stats.json"), created_objs)

    pack_ashen = os.path.join(M3_UX_DIR, "prototype_pack_r3", "assets", "ashen")
    pack_tex = os.path.join(pack_ashen, "textures", "item", "armor", f"{tier_id}.png")
    os.makedirs(os.path.dirname(pack_tex), exist_ok=True)
    shutil.copy2(tex_path, pack_tex)

    export_armor_mc_json(
        out_model_json_path=os.path.join(pack_ashen, "models", "item", "armor", f"{piece_id}.json"),
        cuboids=cuboids,
        texture_ref=f"ashen:item/armor/{tier_id}",
        display_preset=display_preset,
        item_def_json_path=os.path.join(pack_ashen, "items", "armor", f"{piece_id}.json"),
        item_model_ref=f"ashen:item/armor/{piece_id}",
    )

    return {"id": piece_id, "tris": stats["total_triangles"], "bbox_px": stats["bounding_box_px"]}


def main() -> None:
    log_path = os.path.join(R3_DIR, "renders", "armor", "_build_armor_pilot.log")
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    results = []
    for tier_id in ("human_vanguard_t1", "human_vanguard_t7"):
        for slot in ("helmet", "chestplate", "leggings", "boots"):
            res = produce_armor_piece(tier_id, slot, PALETTES[tier_id])
            results.append(res)
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump({"status": "OK", "count": len(results), "pieces": results}, f, indent=2)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        err_path = os.path.join(R3_DIR, "renders", "armor", "_build_armor_pilot_ERROR.log")
        os.makedirs(os.path.dirname(err_path), exist_ok=True)
        with open(err_path, "w", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        sys.exit(1)
