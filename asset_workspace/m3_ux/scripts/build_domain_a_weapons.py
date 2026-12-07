"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 Domain A Full Weapon Builder
======================================================================
Builds:
  1. Remaining 24 racial T1 3D voxel weapons:
     (human, high_elf, dwarf, drakari, beastfolk, umbrakin) x (vanguard, arcanist, ranger, warden)
     Completing 28/28 racial weapons alongside the 4 Seraphim Pilot T1 weapons.
  2. Modular T2..T7 Tier Evolution Showcase Models (including ART-D01 T6/T7 extensions):
     - seraphim_vanguard_broadsword_t2 .. seraphim_vanguard_broadsword_t7
     - human_vanguard_t2 .. human_vanguard_t7
  3. Tier Material / Trim Atlas Matrix (tier_t1..tier_t7.png + tier_atlas_matrix.json).

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/scripts/build_domain_a_weapons.py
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
UV_TRIM = (0, 0, 16, 16)       # Tile (0,0): Primary trim (Gold / Bronze / Pale Gold / Dark Silver)
UV_PRIMARY = (16, 0, 32, 16)   # Tile (1,0): Primary body (Steel / Ivory / Silver / Bone / Obsidian)
UV_SECONDARY = (32, 0, 48, 16) # Tile (2,0): Secondary metal/edge (Bright Steel / Dark Iron / Crimson)
UV_CRYSTAL = (48, 0, 64, 16)   # Tile (3,0): Gem / Rune / Crystal core
UV_GRIP = (0, 16, 16, 32)      # Tile (0,1): Leather / Hardwood grip
UV_ACCENT = (16, 16, 32, 32)   # Tile (1,1): Racial accent (Leaf / Stone / Horn / Sigil)
UV_GLOW = (32, 16, 48, 32)     # Tile (2,1): Luminous glow / Bowstring
UV_CORE = (48, 16, 64, 32)     # Tile (3,1): Dark structural core

RACE_PALETTES = {
    "seraphim": {
        "trim": ("#FFE573", "#F4B83A", "#C47F17", "#9E6410"),
        "primary": ("#FFFFFF", "#F5F1E6", "#D8D1C3", "#BFB7A8"),
        "secondary": ("#EEF4FC", "#B4C2D6", "#8A9AB3", "#64748C"),
        "crystal": ("#E0FBFF", "#7CE2FF", "#3EB8F7", "#124B82"),
        "grip": ("#6E5142", "#543D31", "#3D2B22", "#2E2019"),
        "accent": ("#FFFDF0", "#F2EDE0", "#F4B83A", "#A86C14"),
        "glow": ("#FFFDF0", "#FFF3B0", "#E6CE7A", "#C4A84D"),
        "core": ("#786B64", "#524844", "#383230", "#221E1C"),
    },
    "human": {
        "trim": ("#FFE066", "#E5A932", "#B87A14", "#8A560B"),
        "primary": ("#F1F5F9", "#CBD5E1", "#94A3B8", "#64748B"),
        "secondary": ("#E2E8F0", "#94A3B8", "#64748B", "#475569"),
        "crystal": ("#BAE6FD", "#38BDF8", "#2563EB", "#1E3A8A"),
        "grip": ("#78533D", "#5C3D2E", "#422B20", "#2B1B14"),
        "accent": ("#93C5FD", "#3B82F6", "#1D4ED8", "#1E3A8A"),
        "glow": ("#E0F2FE", "#93C5FD", "#60A5FA", "#3B82F6"),
        "core": ("#64748B", "#475569", "#334155", "#1E293B"),
    },
    "high_elf": {
        "trim": ("#FEF08A", "#FDE047", "#CA8A04", "#854D0E"),
        "primary": ("#F8FAFC", "#E2E8F0", "#CBD5E1", "#94A3B8"),
        "secondary": ("#86EFAC", "#22C55E", "#15803D", "#14532D"),
        "crystal": ("#E0F2FE", "#7DD3FC", "#38BDF8", "#0369A1"),
        "grip": ("#8D6E63", "#6D4C41", "#4E342E", "#3E2723"),
        "accent": ("#BBF7D0", "#4ADE80", "#16A34A", "#166534"),
        "glow": ("#ECFCCB", "#BEF264", "#86EFAC", "#4ADE80"),
        "core": ("#94A3B8", "#64748B", "#475569", "#334155"),
    },
    "dwarf": {
        "trim": ("#FCD34D", "#D97706", "#B45309", "#78350F"),
        "primary": ("#94A3B8", "#64748B", "#475569", "#334155"),
        "secondary": ("#D99B66", "#B4693E", "#7C3F1E", "#4A220D"),
        "crystal": ("#93C5FD", "#3B82F6", "#1D4ED8", "#1E3A8A"),
        "grip": ("#6B4423", "#4E3018", "#382210", "#241509"),
        "accent": ("#CBD5E1", "#94A3B8", "#64748B", "#475569"),
        "glow": ("#FEF08A", "#F59E0B", "#D97706", "#92400E"),
        "core": ("#475569", "#334155", "#1E293B", "#0F172A"),
    },
    "drakari": {
        "trim": ("#FBBF24", "#D97706", "#92400E", "#5C2608"),
        "primary": ("#EF4444", "#DC2626", "#991B1B", "#631010"),
        "secondary": ("#4B5563", "#374151", "#1F2937", "#111827"),
        "crystal": ("#FEF08A", "#FB923C", "#EA580C", "#9A3412"),
        "grip": ("#374151", "#1F2937", "#111827", "#090D16"),
        "accent": ("#F5EFE6", "#E7DEC8", "#C4B59B", "#8C7D65"),
        "glow": ("#FEF9C3", "#FACC15", "#F97316", "#DC2626"),
        "core": ("#27272A", "#18181B", "#09090B", "#050507"),
    },
    "beastfolk": {
        "trim": ("#D99B52", "#B47A38", "#7D5120", "#4F3110"),
        "primary": ("#FAF3E3", "#EDE3CD", "#C9BA9B", "#8F8064"),
        "secondary": ("#9CA3AF", "#6B7280", "#4B5563", "#374151"),
        "crystal": ("#A7F3D0", "#34D399", "#059669", "#065F46"),
        "grip": ("#9A6338", "#7C4D2B", "#54321A", "#381F0F"),
        "accent": ("#86EFAC", "#22C55E", "#15803D", "#14532D"),
        "glow": ("#D1FAE5", "#6EE7B7", "#34D399", "#10B981"),
        "core": ("#5C4033", "#3D2B1F", "#261A12", "#170F0A"),
    },
    "umbrakin": {
        "trim": ("#C4B5FD", "#8B5CF6", "#5B21B6", "#3B0764"),
        "primary": ("#94A3B8", "#64748B", "#475569", "#27272A"),
        "secondary": ("#4C1D95", "#2E1065", "#1E1B4B", "#0F0A24"),
        "crystal": ("#F3E8FF", "#C084FC", "#9333EA", "#581C87"),
        "grip": ("#4C3A57", "#36283D", "#231929", "#140D18"),
        "accent": ("#38304C", "#241E33", "#171321", "#0D0A14"),
        "glow": ("#FAF5FF", "#E9D5FF", "#C084FC", "#9333EA"),
        "core": ("#272236", "#1A1626", "#100D17", "#08060D"),
    },
}

TIER_TRIM_OVERRIDES = {
    1: None,
    2: ("#E2E8F0", "#94A3B8", "#64748B", "#475569"),  # T2 Reinforced Steel
    3: ("#FFE066", "#E5A932", "#B87A14", "#8A560B"),  # T3 Racial Gold
    4: ("#BAE6FD", "#38BDF8", "#0284C7", "#075985"),  # T4 Arcane Azure
    5: ("#FEF08A", "#FACC15", "#CA8A04", "#854D0E"),  # T5 Perfected Sun-Gold
    6: ("#F3E8FF", "#C084FC", "#9333EA", "#581C87"),  # T6 Ascendant Astral
    7: ("#FFFBEB", "#FDE047", "#F59E0B", "#B45309"),  # T7 Eternal Mythic
}


def _hex_to_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
        alpha,
    )


def make_palette_pixel_fn(palette: dict[str, tuple[str, str, str, str]]):
    """Return a pixel_fn(x, y, w, h) for a 64x64 8-tile pixel-art atlas."""
    tile_keys = [
        ("trim", "primary", "secondary", "crystal"),
        ("grip", "accent", "glow", "core"),
    ]

    def _pixel_fn(x: int, y: int, w: int, h: int) -> tuple[float, float, float, float]:
        tx = x // 16
        ty_top = (h - 1 - y) // 16
        lx = x % 16
        ly = (h - 1 - y) % 16
        if ty_top >= len(tile_keys) or tx >= 4:
            return _hex_to_rgba("#2A2D35")

        key = tile_keys[ty_top][tx]
        hi, mid, sh, edge = palette[key]

        if lx == 0 or lx == 15 or ly == 0 or ly == 15:
            return _hex_to_rgba(edge)
        if key == "crystal":
            if 5 <= lx <= 7 and 5 <= ly <= 7:
                return _hex_to_rgba(hi)
            if 4 <= lx <= 10 and 4 <= ly <= 10:
                return _hex_to_rgba(mid)
            if lx >= 12 or ly >= 12:
                return _hex_to_rgba(sh)
            return _hex_to_rgba(mid)
        if key == "grip":
            if ly % 4 == 0:
                return _hex_to_rgba(sh)
            if (lx + ly) % 5 == 0:
                return _hex_to_rgba(hi)
            return _hex_to_rgba(mid)
        if key == "glow":
            if 4 <= lx <= 11 and 4 <= ly <= 11:
                return _hex_to_rgba(hi)
            return _hex_to_rgba(mid)
        if lx <= 2 or ly <= 2:
            return _hex_to_rgba(hi)
        if lx >= 13 or ly >= 13:
            return _hex_to_rgba(sh)
        if (lx + ly) % 7 == 0:
            return _hex_to_rgba(hi)
        return _hex_to_rgba(mid)

    return _pixel_fn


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


def build_racial_vanguard(race: str, tier: int = 1) -> list[dict]:
    """Build Vanguard Broadsword specs tailored to each race and tier (T1..T7)."""
    c: list[dict] = []
    # Pommel
    c.append(_cuboid("pommel_base", (6.5, 6.75, -3.0), (9.5, 9.25, -1.0), UV_TRIM, "base"))
    c.append(_cuboid("pommel_tip", (7.25, 7.25, -4.0), (8.75, 8.75, -3.0), UV_TRIM, "trim"))
    c.append(_cuboid("pommel_gem", (7.25, 6.5, -2.75), (8.75, 9.5, -1.25), UV_CRYSTAL, "attach"))

    # Grip
    c.append(_cuboid("grip_core", (7.25, 7.25, -1.0), (8.75, 8.75, 4.0), UV_GRIP, "base"))
    c.append(_cuboid("grip_ring_1", (7.0, 7.0, 0.5), (9.0, 9.0, 1.25), UV_TRIM, "trim"))
    c.append(_cuboid("grip_ring_2", (7.0, 7.0, 2.5), (9.0, 9.0, 3.25), UV_TRIM, "trim"))

    # Crossguard (race-specific silhouettes)
    c.append(_cuboid("guard_hub", (6.25, 6.5, 4.0), (9.75, 9.5, 7.0), UV_TRIM, "base"))
    c.append(_cuboid("guard_gem", (7.0, 6.25, 4.5), (9.0, 9.75, 6.5), UV_CRYSTAL, "attach"))

    if race in ("human", "seraphim"):
        c.append(_cuboid("guard_arm_l", (3.5, 7.0, 4.5), (6.25, 9.0, 6.25), UV_TRIM, "trim"))
        c.append(_cuboid("guard_arm_r", (9.75, 7.0, 4.5), (12.5, 9.0, 6.25), UV_TRIM, "trim"))
        c.append(_cuboid("guard_tip_l", (2.25, 7.25, 5.25), (3.5, 8.75, 7.0), UV_TRIM, "trim"))
        c.append(_cuboid("guard_tip_r", (12.5, 7.25, 5.25), (13.75, 8.75, 7.0), UV_TRIM, "trim"))
    elif race == "high_elf":
        c.append(_cuboid("guard_leaf_l", (3.0, 7.25, 5.0), (6.25, 8.75, 6.5), UV_SECONDARY, "trim"))
        c.append(_cuboid("guard_leaf_r", (9.75, 7.25, 5.0), (13.0, 8.75, 6.5), UV_SECONDARY, "trim"))
        c.append(_cuboid("guard_curl_l", (2.0, 7.5, 6.25), (3.5, 8.5, 8.0), UV_TRIM, "trim"))
        c.append(_cuboid("guard_curl_r", (12.5, 7.5, 6.25), (14.0, 8.5, 8.0), UV_TRIM, "trim"))
    elif race == "dwarf":
        c.append(_cuboid("guard_block_l", (3.25, 6.5, 4.25), (6.25, 9.5, 6.75), UV_SECONDARY, "trim"))
        c.append(_cuboid("guard_block_r", (9.75, 6.5, 4.25), (12.75, 9.5, 6.75), UV_SECONDARY, "trim"))
        c.append(_cuboid("guard_lug_l", (2.5, 7.0, 4.75), (3.25, 9.0, 6.25), UV_TRIM, "trim"))
        c.append(_cuboid("guard_lug_r", (12.75, 7.0, 4.75), (13.5, 9.0, 6.25), UV_TRIM, "trim"))
    elif race == "drakari":
        c.append(_cuboid("guard_fang_l", (3.5, 7.0, 4.5), (6.25, 9.0, 6.25), UV_SECONDARY, "trim"))
        c.append(_cuboid("guard_fang_r", (9.75, 7.0, 4.5), (12.5, 9.0, 6.25), UV_SECONDARY, "trim"))
        c.append(_cuboid("guard_horn_l", (2.25, 7.25, 5.5), (3.75, 8.75, 8.25), UV_ACCENT, "attach"))
        c.append(_cuboid("guard_horn_r", (12.25, 7.25, 5.5), (13.75, 8.75, 8.25), UV_ACCENT, "attach"))
    elif race == "beastfolk":
        c.append(_cuboid("guard_bone_l", (3.25, 7.0, 4.5), (6.25, 9.0, 6.5), UV_PRIMARY, "trim"))
        c.append(_cuboid("guard_bone_r", (9.75, 7.0, 4.5), (12.75, 9.0, 6.5), UV_PRIMARY, "trim"))
        c.append(_cuboid("guard_claw_l", (2.25, 7.25, 5.75), (3.5, 8.75, 8.0), UV_PRIMARY, "attach"))
        c.append(_cuboid("guard_claw_r", (12.5, 7.25, 5.75), (13.75, 8.75, 8.0), UV_PRIMARY, "attach"))
    elif race == "umbrakin":
        c.append(_cuboid("guard_wing_l", (3.25, 7.0, 4.75), (6.25, 9.0, 6.5), UV_SECONDARY, "trim"))
        c.append(_cuboid("guard_wing_r", (9.75, 7.0, 4.75), (12.75, 9.0, 6.5), UV_SECONDARY, "trim"))
        c.append(_cuboid("guard_spike_l", (2.0, 7.25, 5.5), (3.5, 8.75, 8.25), UV_CRYSTAL, "attach"))
        c.append(_cuboid("guard_spike_r", (12.5, 7.25, 5.5), (14.0, 8.75, 8.25), UV_CRYSTAL, "attach"))

    # Blade
    blade_w = 5.5 if race == "dwarf" else (4.25 if race == "high_elf" else 4.75)
    x_min, x_max = 8.0 - blade_w / 2.0, 8.0 + blade_w / 2.0
    c.append(_cuboid("blade_body", (x_min, 7.35, 7.0), (x_max, 8.65, 22.0), UV_PRIMARY, "base"))
    c.append(_cuboid("blade_edge_l", (x_min - 0.5, 7.6, 8.5), (x_min, 8.4, 21.5), UV_SECONDARY, "trim"))
    c.append(_cuboid("blade_edge_r", (x_max, 7.6, 8.5), (x_max + 0.5, 8.4, 21.5), UV_SECONDARY, "trim"))
    fuller_uv = UV_CRYSTAL if race in ("human", "drakari", "umbrakin") else (UV_SECONDARY if race == "high_elf" else UV_TRIM)
    c.append(_cuboid("blade_spine", (7.35, 7.0, 7.0), (8.65, 9.0, 22.5), fuller_uv, "trim"))

    if race == "beastfolk":
        for idx, z0 in enumerate((10.0, 14.0, 18.0)):
            c.append(_cuboid(f"blade_tooth_l_{idx}", (x_min - 1.0, 7.5, z0), (x_min - 0.25, 8.5, z0 + 1.25), UV_PRIMARY, "attach"))
            c.append(_cuboid(f"blade_tooth_r_{idx}", (x_max + 0.25, 7.5, z0 + 0.75), (x_max + 1.0, 8.5, z0 + 2.0), UV_PRIMARY, "attach"))

    c.append(_cuboid("blade_tip_1", (x_min + 0.5, 7.45, 22.0), (x_max - 0.5, 8.55, 23.75), UV_PRIMARY, "base"))
    c.append(_cuboid("blade_tip_2", (7.0, 7.55, 23.75), (9.0, 8.45, 25.0), UV_PRIMARY, "base"))
    c.append(_cuboid("blade_tip_3", (7.5, 7.65, 25.0), (8.5, 8.35, 26.25), UV_TRIM, "trim"))

    # Modular Tier Evolution Extensions (T2..T7)
    if tier >= 2:
        c.append(_cuboid("t2_ricasso_collar", (x_min - 0.5, 7.0, 7.0), (x_max + 0.5, 9.0, 8.5), UV_TRIM, "trim"))
    if tier >= 3:
        c.append(_cuboid("t3_shoulder_l", (4.0, 7.25, 6.25), (5.5, 8.75, 9.0), UV_ACCENT, "attach"))
        c.append(_cuboid("t3_shoulder_r", (10.5, 7.25, 6.25), (12.0, 8.75, 9.0), UV_ACCENT, "attach"))
    if tier >= 4:
        c.append(_cuboid("t4_rune_low", (7.15, 6.85, 10.5), (8.85, 9.15, 12.25), UV_CRYSTAL, "attach"))
        c.append(_cuboid("t4_rune_high", (7.15, 6.85, 16.5), (8.85, 9.15, 18.25), UV_CRYSTAL, "attach"))
    if tier >= 5:
        c.append(_cuboid("t5_wing_l", (1.25, 7.35, 6.75), (3.0, 8.65, 9.75), UV_TRIM, "trim"))
        c.append(_cuboid("t5_wing_r", (13.0, 7.35, 6.75), (14.75, 8.65, 9.75), UV_TRIM, "trim"))
        c.append(_cuboid("t5_pommel_crown", (6.0, 7.0, -4.5), (10.0, 9.0, -3.25), UV_CRYSTAL, "attach"))
    if tier >= 6:  # ART-D01 T6 Ascendant Extension
        c.append(_cuboid("t6_vane_l", (3.25, 7.45, 11.0), (4.5, 8.55, 18.5), UV_GLOW, "attach"))
        c.append(_cuboid("t6_vane_r", (11.5, 7.45, 11.0), (12.75, 8.55, 18.5), UV_GLOW, "attach"))
        c.append(_cuboid("t6_crest_top", (6.5, 7.25, 25.0), (9.5, 8.75, 27.25), UV_GLOW, "attach"))
    if tier >= 7:  # ART-D01 T7 Eternal Mythic Extension
        c.append(_cuboid("t7_aureole_l", (0.5, 7.5, 9.5), (2.25, 8.5, 15.0), UV_CRYSTAL, "attach"))
        c.append(_cuboid("t7_aureole_r", (13.75, 7.5, 9.5), (15.5, 8.5, 15.0), UV_CRYSTAL, "attach"))
        c.append(_cuboid("t7_crown_spire", (7.25, 7.35, 27.25), (8.75, 8.65, 29.25), UV_CRYSTAL, "attach"))
    return c


def build_racial_arcanist(race: str) -> list[dict]:
    """Build Arcanist Arcane Focus specs tailored to each race."""
    c: list[dict] = []
    # Pommel & Shaft
    c.append(_cuboid("pommel_base", (7.0, 7.0, -3.0), (9.0, 9.0, -1.0), UV_TRIM, "base"))
    c.append(_cuboid("pommel_gem", (7.5, 6.75, -2.5), (8.5, 9.25, -1.5), UV_CRYSTAL, "attach"))
    c.append(_cuboid("shaft_core", (7.25, 7.25, -1.0), (8.75, 8.75, 11.5), UV_GRIP, "base"))
    for idx, z0 in enumerate((1.5, 4.75, 8.0, 10.25)):
        c.append(_cuboid(f"shaft_band_{idx}", (7.0, 7.0, z0), (9.0, 9.0, z0 + 0.75), UV_TRIM, "trim"))

    # Collar
    c.append(_cuboid("collar_base", (6.5, 6.75, 11.5), (9.5, 9.25, 14.0), UV_TRIM, "base"))
    c.append(_cuboid("collar_gem", (7.25, 6.5, 12.0), (8.75, 9.5, 13.5), UV_CRYSTAL, "attach"))

    if race == "dwarf":
        # Anvilcore Focus: heavy runic anvil frame
        c.append(_cuboid("anvil_base", (4.0, 6.5, 14.0), (12.0, 9.5, 16.0), UV_PRIMARY, "base"))
        c.append(_cuboid("anvil_top", (3.5, 6.5, 22.0), (12.5, 9.5, 24.0), UV_PRIMARY, "base"))
        c.append(_cuboid("anvil_pillar_l", (3.75, 6.75, 15.75), (5.5, 9.25, 22.25), UV_SECONDARY, "trim"))
        c.append(_cuboid("anvil_pillar_r", (10.5, 6.75, 15.75), (12.25, 9.25, 22.25), UV_SECONDARY, "trim"))
    else:
        ring_uv = UV_SECONDARY if race in ("high_elf", "drakari") else (UV_GRIP if race == "beastfolk" else UV_TRIM)
        c.append(_cuboid("halo_bot", (5.75, 7.0, 14.0), (10.25, 9.0, 15.25), ring_uv, "base"))
        c.append(_cuboid("halo_top", (5.75, 7.0, 22.75), (10.25, 9.0, 24.0), ring_uv, "base"))
        c.append(_cuboid("halo_left", (3.0, 7.0, 16.5), (4.25, 9.0, 21.5), ring_uv, "base"))
        c.append(_cuboid("halo_right", (11.75, 7.0, 16.5), (13.0, 9.0, 21.5), ring_uv, "base"))
        c.append(_cuboid("halo_bl", (4.0, 7.1, 15.0), (6.0, 8.9, 16.75), UV_TRIM, "trim"))
        c.append(_cuboid("halo_br", (10.0, 7.1, 15.0), (12.0, 8.9, 16.75), UV_TRIM, "trim"))
        c.append(_cuboid("halo_tl", (4.0, 7.1, 21.25), (6.0, 8.9, 23.0), UV_TRIM, "trim"))
        c.append(_cuboid("halo_tr", (10.0, 7.1, 21.25), (12.0, 8.9, 23.0), UV_TRIM, "trim"))

    # Radial outer accents (connected)
    accent_uv = UV_ACCENT if race in ("high_elf", "beastfolk", "drakari") else UV_TRIM
    c.append(_cuboid("focus_fin_top", (7.35, 7.35, 23.75), (8.65, 8.65, 25.75), accent_uv, "trim"))
    c.append(_cuboid("focus_fin_l", (1.5, 7.35, 18.25), (3.25, 8.65, 19.75), accent_uv, "trim"))
    c.append(_cuboid("focus_fin_r", (12.75, 7.35, 18.25), (14.5, 8.65, 19.75), accent_uv, "trim"))

    # Crystal Core
    c.append(_cuboid("core_crystal", (6.25, 6.75, 17.0), (9.75, 9.25, 21.0), UV_CRYSTAL, "attach"))
    c.append(_cuboid("core_v", (7.0, 6.5, 16.25), (9.0, 9.5, 21.75), UV_CRYSTAL, "attach"))
    c.append(_cuboid("core_glow", (5.75, 7.0, 18.0), (10.25, 9.0, 20.0), UV_GLOW, "attach"))
    return c


def build_racial_ranger(race: str) -> list[dict]:
    """Build Ranger Quick Bow specs tailored to each race."""
    c: list[dict] = []
    # Central Riser
    c.append(_cuboid("riser_grip", (7.25, 9.25, 6.5), (8.75, 11.25, 11.5), UV_GRIP, "base"))
    c.append(_cuboid("riser_plate", (6.75, 11.0, 7.25), (9.25, 12.0, 10.75), UV_TRIM, "trim"))
    c.append(_cuboid("riser_gem_f", (7.25, 11.5, 8.25), (8.75, 12.5, 9.75), UV_CRYSTAL, "attach"))
    c.append(_cuboid("riser_gem_s", (6.5, 9.5, 8.25), (9.5, 11.0, 9.75), UV_CRYSTAL, "attach"))
    c.append(_cuboid("riser_guard_u", (7.0, 9.0, 11.5), (9.0, 11.5, 12.75), UV_TRIM, "trim"))
    c.append(_cuboid("riser_guard_l", (7.0, 9.0, 5.25), (9.0, 11.5, 6.5), UV_TRIM, "trim"))

    limb_uv = UV_PRIMARY if race in ("high_elf", "beastfolk") else (UV_SECONDARY if race == "drakari" else UV_GRIP)
    limb_steps = [
        (3.75, 6.0, 8.25, 10.25, 1.25, 0.75),
        (6.0, 8.5, 6.75, 8.75, 1.45, 0.85),
        (8.5, 11.0, 5.25, 7.25, 1.2, 0.75),
        (11.0, 13.25, 4.0, 5.75, 0.9, 0.6),
    ]
    for side, sign in (("u", 1.0), ("l", -1.0)):
        zc = 9.0
        for idx, (z0, z1, yb, yf, hw_m, hw_t) in enumerate(limb_steps):
            za, zb = zc + sign * z0, zc + sign * z1
            z_min, z_max = min(za, zb), max(za, zb)
            c.append(_cuboid(f"limb_{side}_{idx}", (8.0 - hw_m, yb, z_min), (8.0 + hw_m, yf, z_max), limb_uv, "base"))
            c.append(_cuboid(f"limb_trim_{side}_{idx}", (8.0 - hw_t, yf - 0.35, z_min), (8.0 + hw_t, yf + 0.5, z_max), UV_TRIM, "trim"))
        fz0, fz1 = zc + sign * 6.5, zc + sign * 9.5
        c.append(_cuboid(f"wing_{side}_l", (5.5, 6.25, min(fz0, fz1)), (6.75, 7.75, max(fz0, fz1)), UV_ACCENT, "attach"))
        c.append(_cuboid(f"wing_{side}_r", (9.25, 6.25, min(fz0, fz1)), (10.5, 7.75, max(fz0, fz1)), UV_ACCENT, "attach"))
        tz0, tz1 = zc + sign * 13.25, zc + sign * 14.5
        c.append(_cuboid(f"nock_{side}", (7.5, 3.75, min(tz0, tz1)), (8.5, 5.0, max(tz0, tz1)), UV_TRIM, "trim"))

    c.append(_cuboid("bowstring", (7.8, 3.85, -4.25), (8.2, 4.25, 22.25), UV_GLOW, "attach"))
    return c


def build_racial_warden(race: str) -> list[dict]:
    """Build Warden Radiant Mace specs tailored to each race."""
    c: list[dict] = []
    c.append(_cuboid("pommel_base", (6.5, 6.5, -3.25), (9.5, 9.5, -1.0), UV_TRIM, "base"))
    c.append(_cuboid("pommel_tip", (7.25, 7.25, -4.25), (8.75, 8.75, -3.25), UV_TRIM, "trim"))
    c.append(_cuboid("pommel_gem", (7.25, 6.25, -2.75), (8.75, 9.75, -1.5), UV_CRYSTAL, "attach"))

    c.append(_cuboid("haft_core", (7.0, 7.0, -1.0), (9.0, 9.0, 11.5), UV_GRIP, "base"))
    for idx, z0 in enumerate((0.5, 3.5, 6.5, 9.5)):
        c.append(_cuboid(f"haft_band_{idx}", (6.75, 6.75, z0), (9.25, 9.25, z0 + 1.0), UV_TRIM, "trim"))

    c.append(_cuboid("bolster_core", (6.0, 6.0, 11.5), (10.0, 10.0, 14.5), UV_TRIM, "base"))
    c.append(_cuboid("bolster_gem_fb", (7.0, 5.75, 12.25), (9.0, 10.25, 13.75), UV_CRYSTAL, "attach"))
    c.append(_cuboid("bolster_gem_lr", (5.75, 7.0, 12.25), (10.25, 9.0, 13.75), UV_CRYSTAL, "attach"))

    if race == "dwarf":
        # Oathhammer Mace: solid heavy hammer head with bronze/gold bands
        c.append(_cuboid("hammer_head", (3.0, 4.5, 15.0), (13.0, 11.5, 23.0), UV_PRIMARY, "base"))
        c.append(_cuboid("hammer_band_l", (3.5, 4.25, 14.75), (5.0, 11.75, 23.25), UV_TRIM, "trim"))
        c.append(_cuboid("hammer_band_r", (11.0, 4.25, 14.75), (12.5, 11.75, 23.25), UV_TRIM, "trim"))
        c.append(_cuboid("hammer_rune_fb", (6.75, 4.25, 17.0), (9.25, 11.75, 21.0), UV_CRYSTAL, "attach"))
        c.append(_cuboid("hammer_crown", (6.5, 6.5, 23.0), (9.5, 9.5, 25.0), UV_TRIM, "trim"))
    else:
        cage_uv = UV_SECONDARY if race in ("drakari", "umbrakin") else UV_TRIM
        c.append(_cuboid("cage_x_bot", (4.0, 6.75, 14.5), (12.0, 9.25, 16.0), cage_uv, "base"))
        c.append(_cuboid("cage_x_top", (4.0, 6.75, 23.0), (12.0, 9.25, 24.5), cage_uv, "base"))
        c.append(_cuboid("cage_x_l", (3.0, 6.75, 15.5), (4.5, 9.25, 23.5), cage_uv, "base"))
        c.append(_cuboid("cage_x_r", (11.5, 6.75, 15.5), (13.0, 9.25, 23.5), cage_uv, "base"))
        c.append(_cuboid("cage_y_f", (6.75, 3.0, 15.5), (9.25, 4.5, 23.5), cage_uv, "base"))
        c.append(_cuboid("cage_y_b", (6.75, 11.5, 15.5), (9.25, 13.0, 23.5), cage_uv, "base"))
        c.append(_cuboid("cage_y_bot", (6.75, 4.0, 14.5), (9.25, 12.0, 16.0), cage_uv, "base"))
        c.append(_cuboid("cage_y_top", (6.75, 4.0, 23.0), (9.25, 12.0, 24.5), cage_uv, "base"))

        spike_uv = UV_ACCENT if race in ("beastfolk", "drakari") else UV_PRIMARY
        c.append(_cuboid("spike_top", (7.25, 7.25, 24.5), (8.75, 8.75, 26.5), spike_uv, "trim"))
        c.append(_cuboid("spike_l", (1.25, 7.25, 18.75), (3.0, 8.75, 20.25), spike_uv, "trim"))
        c.append(_cuboid("spike_r", (13.0, 7.25, 18.75), (14.75, 8.75, 20.25), spike_uv, "trim"))
        c.append(_cuboid("spike_f", (7.25, 1.25, 18.75), (8.75, 3.0, 20.25), spike_uv, "trim"))
        c.append(_cuboid("spike_b", (7.25, 13.0, 18.75), (8.75, 14.75, 20.25), spike_uv, "trim"))

        c.append(_cuboid("mace_core", (5.5, 5.5, 17.0), (10.5, 10.5, 22.0), UV_CRYSTAL, "attach"))
        c.append(_cuboid("mace_core_glow", (6.5, 6.5, 16.25), (9.5, 9.5, 22.75), UV_GLOW, "attach"))
    return c


def _scale_uv_for_mc(uv_rect: list[int] | tuple[int, ...]) -> list[float]:
    sx = 16.0 / float(TEX_W)
    sy = 16.0 / float(TEX_H)
    return [round(uv_rect[0] * sx, 4), round(uv_rect[1] * sy, 4), round(uv_rect[2] * sx, 4), round(uv_rect[3] * sy, 4)]


def produce_weapon(weapon_id: str, race: str, tier: int, specs: list[dict]) -> dict:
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

    palette = dict(RACE_PALETTES[race])
    if tier in TIER_TRIM_OVERRIDES and TIER_TRIM_OVERRIDES[tier] is not None:
        palette["trim"] = TIER_TRIM_OVERRIDES[tier]

    img = abk.create_solid_pixel_png(
        out_path=tex_path,
        width=TEX_W,
        height=TEX_H,
        pixel_fn=make_palette_pixel_fn(palette),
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

    rendered_paths = {}
    for view in ("front", "back", "left", "right", "three_quarter", "transparent", "icon"):
        out_png = os.path.join(render_dir, f"{weapon_id}_{view}.png")
        abk.render_camera_view(cam_name=view, out_path=out_png, width=512, height=512, samples=8)
        rendered_paths[view] = out_png

    abk.export_uv_layout(objects=created_objs, out_png_path=uv_path, size=(512, 512))

    stats = abk.export_geometry_stats_json(out_json_path=stats_path, objects=created_objs)
    stats["weapon_id"] = weapon_id
    stats["race"] = race
    stats["tier"] = tier
    stats["cuboid_count"] = len(specs)
    with open(stats_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    mc_cuboids = [
        {"name": s["name"], "from_px": s["from_px"], "to_px": s["to_px"], "uv_rect": _scale_uv_for_mc(s["uv_rect"])}
        for s in specs
    ]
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
        "race": race,
        "tier": tier,
        "cuboids": len(specs),
        "triangles": stats["total_triangles"],
        "blend": blend_path,
        "mc_model": mc_model_path,
    }


def export_tier_atlas_matrix() -> str:
    """Generate T1..T7 tier trim atlases and tier_atlas_matrix.json covering all 28 racial weapon lines."""
    tier_dir = os.path.join(M3_UX_DIR, "textures", "weapons", "tiers")
    os.makedirs(tier_dir, exist_ok=True)
    tier_files = {}
    for t in range(1, 8):
        pal = dict(RACE_PALETTES["human"])
        if TIER_TRIM_OVERRIDES[t] is not None:
            pal["trim"] = TIER_TRIM_OVERRIDES[t]
        out_png = os.path.join(tier_dir, f"tier_t{t}_trim.png")
        abk.create_solid_pixel_png(out_png, TEX_W, TEX_H, make_palette_pixel_fn(pal), image_name=f"tier_t{t}")
        tier_files[f"T{t}"] = out_png

    matrix_doc = {
        "schema": "ASHEN_REALMS_TIER_ATLAS_MATRIX_V1",
        "tiers": {
            "T1": {"label": "Base", "trim_material": "Racial Base", "atlas": tier_files["T1"]},
            "T2": {"label": "Reinforced", "trim_material": "Tempered Steel", "atlas": tier_files["T2"]},
            "T3": {"label": "Racial Motif", "trim_material": "Racial Gold", "atlas": tier_files["T3"]},
            "T4": {"label": "Enhanced", "trim_material": "Arcane Azure", "atlas": tier_files["T4"]},
            "T5": {"label": "Perfected", "trim_material": "Sun-Gold", "atlas": tier_files["T5"]},
            "T6": {"label": "Ascendant (ART-D01)", "trim_material": "Astral Amethyst", "atlas": tier_files["T6"]},
            "T7": {"label": "Eternal Mythic (ART-D01)", "trim_material": "Mythic Aureole", "atlas": tier_files["T7"]},
        },
        "weapon_lines": [
            f"{r}_{c}"
            for r in ("human", "high_elf", "dwarf", "drakari", "beastfolk", "umbrakin", "seraphim")
            for c in ("vanguard", "arcanist", "ranger", "warden")
        ],
    }
    matrix_path = os.path.join(M3_UX_DIR, "textures", "weapons", "tier_atlas_matrix.json")
    with open(matrix_path, "w", encoding="utf-8") as f:
        json.dump(matrix_doc, f, indent=2)
    return matrix_path


def main() -> None:
    results = []
    # 1. 24 remaining racial T1 weapons
    races = ("human", "high_elf", "dwarf", "drakari", "beastfolk", "umbrakin")
    builders = {
        "vanguard": build_racial_vanguard,
        "arcanist": build_racial_arcanist,
        "ranger": build_racial_ranger,
        "warden": build_racial_warden,
    }
    for race in races:
        for cls, fn in builders.items():
            wid = f"{race}_{cls}_t1"
            results.append(produce_weapon(wid, race, 1, fn(race)))

    # 2. T2..T7 Tier Evolution Showcase Models (Seraphim & Human Vanguard)
    for t in range(2, 8):
        results.append(produce_weapon(f"seraphim_vanguard_broadsword_t{t}", "seraphim", t, build_racial_vanguard("seraphim", t)))
        results.append(produce_weapon(f"human_vanguard_t{t}", "human", t, build_racial_vanguard("human", t)))

    # 3. Tier Material / Trim Atlas Matrix
    matrix_path = export_tier_atlas_matrix()

    summary_path = os.path.join(M3_UX_DIR, "renders", "weapons", "domain_a_build_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump({"status": "OK", "count": len(results), "tier_matrix": matrix_path, "weapons": results}, f, indent=2)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        err_path = os.path.join(M3_UX_DIR, "renders", "weapons", "domain_a_build_error.log")
        os.makedirs(os.path.dirname(err_path), exist_ok=True)
        with open(err_path, "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        raise
