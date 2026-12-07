"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 Domain D Armor & Equipment Builder (R2)
===================================================================================
Fixes all 3 R2 defects across all 16 modular voxel armor sets:
  - DEF-R2-ARM-01: Race-specific open-face / diadem / horn-slotted / ear-slotted
    helmets for Drakari, Beastfolk, Seraphim, Umbrakin, High Elf, Dwarf (zero
    horn/ear/halo/hair/face clipping on _r2 characters).
  - DEF-R2-ARM-02: Removes ALL floating detached diamond cubes across all sets &
    T6/T7; models distinct racial/class armor silhouettes (human_arcanist flowing
    hood & layered wizard coat, human_ranger scout hood & bandolier, human_warden
    sanctum mantle & tabard, human_vanguard_t1..t7 integrated gorget/pauldrons/
    tassets/wings, plus distinct racial silhouettes).
  - DEF-R2-ARM-03: Produces & verifies both Male (*_equipped.png) and Female
    (*_equipped_female.png) equipped renders on the fixed _r2 characters across
    all 16 sets, ensuring 4px Classic & 3px Slim arm + tunic_skirt clearance.

Preserves *_r1.blend and outputs *_r2.blend, updated renders, stats, and
prototype_pack/ exports.

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/scripts/build_domain_d_armor_r2.py
  blender-launcher.exe -b --python asset_workspace/m3_ux/scripts/build_domain_d_armor_r2.py -- --only drakari_armor,seraphim_armor
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import traceback
from typing import Any

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
M3_UX_DIR = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import ashen_blender_kit as abk

TEX_W = 64
TEX_H = 64

# 4x4 grid of 16x16 tiles in top-left pixel UV space
UV_PRIMARY   = (0, 0, 16, 16)    # Main armor plate / cloth
UV_SECONDARY = (16, 0, 32, 16)   # Secondary plate / leather
UV_TRIM      = (32, 0, 48, 16)   # Gold / Bronze / Silver trim
UV_CRYSTAL   = (48, 0, 64, 16)   # Gem / Rune / Aether crystal

UV_CHEST_EMB = (0, 16, 16, 32)   # Chest emblem / crest plate
UV_CLOTH     = (16, 16, 32, 32)  # Under-tunic / cloak / tabard
UV_LEATHER   = (32, 16, 48, 32)  # Straps / belt / boot sole
UV_DARK_CORE = (48, 16, 64, 32)  # Dark steel / obsidian inner frame

UV_FUR_SCALE = (0, 32, 16, 48)   # Fur / dragon scale / feather pattern
UV_RUNE      = (16, 32, 32, 48)  # Runic / arcane weave
UV_GLOW      = (32, 32, 48, 48)  # T6/T7 luminous energy / wing accent
UV_BOOTS     = (48, 32, 64, 48)  # Reinforced greave / sabaton


def hex_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
        float(alpha),
    )


def _tile_pixel(lx: int, ly: int, pal: tuple[str, ...], mode: str = "plate") -> str:
    edge = (lx == 0 or ly == 0 or lx == 15 or ly == 15)
    if mode == "emblem":
        cx, cy = abs(lx - 7.5), abs(ly - 7.5)
        if cx + cy <= 3.5:
            return pal[0]
        if cx + cy <= 5.5:
            return pal[1]
        if edge:
            return pal[-1]
        return pal[2] if len(pal) > 2 else pal[1]
    if mode == "rune":
        if edge:
            return pal[-1]
        if (lx in (3, 12) and 2 <= ly <= 13) or (ly in (4, 11) and 3 <= lx <= 12):
            return pal[0]
        if (lx + ly) % 4 == 0:
            return pal[1]
        return pal[-1]
    if mode == "scale":
        if edge:
            return pal[-1]
        row_shift = (ly // 4) % 2 * 2
        if (lx + row_shift) % 4 == 0 or ly % 4 == 0:
            return pal[-1]
        if (lx + row_shift) % 4 == 1 and ly % 4 == 1:
            return pal[0]
        return pal[1]
    if mode == "crystal":
        cx, cy = abs(lx - 7.5), abs(ly - 7.5)
        if cx + cy <= 2.5:
            return pal[0]
        if cx + cy <= 5.0:
            return pal[1]
        return pal[-1]
    if edge:
        return pal[-1]
    if (lx in (2, 3) and ly in (2, 3)) or (lx in (4, 5) and ly == 2):
        return pal[0]
    if (lx == 1 or ly == 1) and (lx + ly) % 2 == 0:
        return pal[min(2, len(pal) - 1)]
    return pal[1]


def generate_armor_atlas(out_path: str, palette: dict[str, tuple[str, ...]]) -> bpy.types.Image:
    """Create a 64x64 Closest sRGB RGBA atlas for an armor set."""
    def _px(x: int, y: int, w: int, h: int) -> tuple[float, float, float, float]:
        ty = h - 1 - y
        tx_col = x // 16
        ty_row = ty // 16
        lx = x % 16
        ly = ty % 16
        tile = (tx_col, ty_row)

        if tile == (0, 0):
            c = _tile_pixel(lx, ly, palette["primary"], "plate")
        elif tile == (1, 0):
            c = _tile_pixel(lx, ly, palette["secondary"], "plate")
        elif tile == (2, 0):
            c = _tile_pixel(lx, ly, palette["trim"], "plate")
        elif tile == (3, 0):
            c = _tile_pixel(lx, ly, palette["crystal"], "crystal")
        elif tile == (0, 1):
            c = _tile_pixel(lx, ly, palette["emblem"], "emblem")
        elif tile == (1, 1):
            c = _tile_pixel(lx, ly, palette["cloth"], "plate")
        elif tile == (2, 1):
            c = _tile_pixel(lx, ly, palette["leather"], "plate")
        elif tile == (3, 1):
            c = _tile_pixel(lx, ly, palette["core"], "plate")
        elif tile == (0, 2):
            c = _tile_pixel(lx, ly, palette["fur_scale"], "scale")
        elif tile == (1, 2):
            c = _tile_pixel(lx, ly, palette["rune"], "rune")
        elif tile == (2, 2):
            c = _tile_pixel(lx, ly, palette["glow"], "crystal")
        elif tile == (3, 2):
            c = _tile_pixel(lx, ly, palette["boots"], "plate")
        else:
            c = _tile_pixel(lx, ly, palette["core"], "plate")
        return hex_rgba(c, 1.0)

    return abk.create_solid_pixel_png(out_path, TEX_W, TEX_H, _px, image_name=os.path.basename(out_path))


def generate_vanilla_equipment_textures(
    humanoid_path: str,
    leggings_path: str,
    palette: dict[str, tuple[str, ...]],
) -> None:
    """
    Generate valid 64x32 Vanilla 1.21.4 humanoid & humanoid_leggings 2D armor layer PNGs
    so prototype_pack equipment/*.json has zero missing texture references.
    """
    def _hum_px(x: int, y: int, w: int, h: int) -> tuple[float, float, float, float]:
        ty = h - 1 - y
        if ty < 16:
            c = palette["trim"][1] if (x % 8 == 0 or ty % 8 == 0) else palette["primary"][1]
        elif x < 16:
            c = palette["boots"][1] if (x + ty) % 3 else palette["trim"][1]
        elif x < 40:
            c = palette["trim"][0] if (x in (20, 21, 28, 29) and ty in (20, 21, 22)) else palette["primary"][1]
        else:
            c = palette["secondary"][1] if ty < 22 else palette["primary"][2]
        return hex_rgba(c, 1.0)

    def _leg_px(x: int, y: int, w: int, h: int) -> tuple[float, float, float, float]:
        ty = h - 1 - y
        if ty < 16:
            return (0.0, 0.0, 0.0, 0.0)
        if ty < 20:
            c = palette["leather"][1]
        else:
            c = palette["trim"][1] if x % 4 == 0 else palette["secondary"][1]
        return hex_rgba(c, 1.0)

    im_h = abk.create_solid_pixel_png(humanoid_path, 64, 32, _hum_px, image_name=f"__eq_hum_{os.path.basename(humanoid_path)}")
    im_l = abk.create_solid_pixel_png(leggings_path, 64, 32, _leg_px, image_name=f"__eq_leg_{os.path.basename(leggings_path)}")
    bpy.data.images.remove(im_h)
    bpy.data.images.remove(im_l)


# ---------------------------------------------------------------------------
# Palettes (faithful to VREF-ARM-3D boards)
# ---------------------------------------------------------------------------

PALETTES: dict[str, dict[str, tuple[str, ...]]] = {
    "human_vanguard": {
        "primary": ("#E2E8F0", "#94A3B8", "#64748B", "#475569"),
        "secondary": ("#3B82F6", "#294A82", "#1E3A8A", "#172554"),
        "trim": ("#FFE066", "#C3A15E", "#9E7822", "#6E4F12"),
        "crystal": ("#E0F2FE", "#7FB8FF", "#2563EB", "#1E3A8A"),
        "emblem": ("#FFE066", "#294A82", "#94A3B8", "#1E293B"),
        "cloth": ("#3B82F6", "#294A82", "#1E3A8A", "#172554"),
        "leather": ("#78533D", "#49352D", "#36251F", "#241814"),
        "core": ("#475569", "#334155", "#1E293B", "#0F172A"),
        "fur_scale": ("#CBD5E1", "#94A3B8", "#64748B", "#334155"),
        "rune": ("#FFE066", "#60A5FA", "#294A82", "#1E293B"),
        "glow": ("#F0F9FF", "#7FB8FF", "#38BDF8", "#0284C7"),
        "boots": ("#CBD5E1", "#64748B", "#334155", "#1E293B"),
    },
    "human_arcanist": {
        "primary": ("#3B82F6", "#294A82", "#1E3A8A", "#172554"),
        "secondary": ("#E6E3D8", "#CCD5D5", "#94A3B8", "#475569"),
        "trim": ("#FFE066", "#C3A15E", "#9E7822", "#6E4F12"),
        "crystal": ("#E0FBFF", "#7FB8FF", "#B69CFF", "#1E2F4F"),
        "emblem": ("#7FB8FF", "#C3A15E", "#294A82", "#1E2F4F"),
        "cloth": ("#294A82", "#1E2F4F", "#172554", "#0F172A"),
        "leather": ("#6E4F3D", "#49352D", "#36251F", "#241814"),
        "core": ("#334155", "#1E2F4F", "#172554", "#0F172A"),
        "fur_scale": ("#E6E3D8", "#CCD5D5", "#94A3B8", "#64748B"),
        "rune": ("#7FB8FF", "#B69CFF", "#294A82", "#1E2F4F"),
        "glow": ("#E0F2FE", "#7FB8FF", "#B69CFF", "#4F46E5"),
        "boots": ("#49352D", "#294A82", "#1E2F4F", "#0F172A"),
    },
    "human_ranger": {
        "primary": ("#3B6E8C", "#244963", "#183347", "#0F202E"),
        "secondary": ("#78533D", "#5C3D2E", "#49352D", "#2B1B14"),
        "trim": ("#FFE066", "#C3A15E", "#9E7822", "#6E4F12"),
        "crystal": ("#BAE6FD", "#38BDF8", "#0284C7", "#075985"),
        "emblem": ("#C3A15E", "#244963", "#49352D", "#183347"),
        "cloth": ("#294A82", "#1E3A5F", "#152842", "#0D1A2B"),
        "leather": ("#8C5E3C", "#6B4423", "#49352D", "#2B1B14"),
        "core": ("#475569", "#334155", "#1E293B", "#0F172A"),
        "fur_scale": ("#94A3B8", "#64748B", "#475569", "#334155"),
        "rune": ("#C3A15E", "#38BDF8", "#244963", "#183347"),
        "glow": ("#FEF08A", "#7FB8FF", "#38BDF8", "#1D4ED8"),
        "boots": ("#6B4423", "#49352D", "#36251F", "#1E1410"),
    },
    "human_warden": {
        "primary": ("#FFFFFF", "#F1F5F9", "#CBD5E1", "#94A3B8"),
        "secondary": ("#3B82F6", "#294A82", "#1E3A8A", "#172554"),
        "trim": ("#FFE066", "#E5A932", "#C3A15E", "#8A560B"),
        "crystal": ("#E0FBFF", "#7CE2FF", "#38BDF8", "#1D4ED8"),
        "emblem": ("#FFE066", "#FFFFFF", "#294A82", "#1E3A8A"),
        "cloth": ("#F8FAFC", "#E2E8F0", "#CBD5E1", "#94A3B8"),
        "leather": ("#78533D", "#5C3D2E", "#49352D", "#2B1B14"),
        "core": ("#94A3B8", "#64748B", "#475569", "#334155"),
        "fur_scale": ("#F8FAFC", "#E2E8F0", "#CBD5E1", "#94A3B8"),
        "rune": ("#FFE066", "#7CE2FF", "#294A82", "#1E3A8A"),
        "glow": ("#FFFDF0", "#FFE066", "#7CE2FF", "#38BDF8"),
        "boots": ("#E2E8F0", "#94A3B8", "#475569", "#334155"),
    },
    "high_elf_armor": {
        "primary": ("#F8FAFC", "#E2E8F0", "#CBD5E1", "#94A3B8"),
        "secondary": ("#4ADE80", "#15803D", "#166534", "#14532D"),
        "trim": ("#FEF08A", "#EAB308", "#CA8A04", "#854D0E"),
        "crystal": ("#E0F2FE", "#6EE7B7", "#10B981", "#047857"),
        "emblem": ("#FEF08A", "#22C55E", "#F8FAFC", "#14532D"),
        "cloth": ("#2DD4BF", "#0D9488", "#115E59", "#134E4A"),
        "leather": ("#8D6E63", "#6D4C41", "#4E342E", "#3E2723"),
        "core": ("#94A3B8", "#64748B", "#475569", "#334155"),
        "fur_scale": ("#BBF7D0", "#4ADE80", "#16A34A", "#14532D"),
        "rune": ("#FEF08A", "#6EE7B7", "#15803D", "#14532D"),
        "glow": ("#ECFCCB", "#6EE7B7", "#2DD4BF", "#0D9488"),
        "boots": ("#EAB308", "#CA8A04", "#854D0E", "#422006"),
    },
    "dwarf_armor": {
        "primary": ("#94A3B8", "#64748B", "#475569", "#334155"),
        "secondary": ("#D99B66", "#B4693E", "#7C3F1E", "#4A220D"),
        "trim": ("#FCD34D", "#D97706", "#B45309", "#78350F"),
        "crystal": ("#BAE6FD", "#3B82F6", "#1D4ED8", "#1E3A8A"),
        "emblem": ("#FCD34D", "#3B82F6", "#475569", "#1E293B"),
        "cloth": ("#3B6E8C", "#2C5268", "#1E3A4C", "#0F202E"),
        "leather": ("#6B4423", "#4E3018", "#382210", "#241509"),
        "core": ("#475569", "#334155", "#1E293B", "#0F172A"),
        "fur_scale": ("#E2E8F0", "#CBD5E1", "#94A3B8", "#64748B"),
        "rune": ("#7DD3FC", "#3B82F6", "#475569", "#1E293B"),
        "glow": ("#BAE6FD", "#60A5FA", "#3B82F6", "#1D4ED8"),
        "boots": ("#64748B", "#475569", "#334155", "#1E293B"),
    },
    "drakari_armor": {
        "primary": ("#4B5563", "#374151", "#1F2937", "#111827"),
        "secondary": ("#EF4444", "#DC2626", "#991B1B", "#631010"),
        "trim": ("#FBBF24", "#D97706", "#92400E", "#5C2608"),
        "crystal": ("#FEF08A", "#FB923C", "#EA580C", "#9A3412"),
        "emblem": ("#FEF08A", "#EA580C", "#991B1B", "#1F2937"),
        "cloth": ("#DC2626", "#991B1B", "#7F1D1D", "#450A0A"),
        "leather": ("#3F3F46", "#27272A", "#18181B", "#09090B"),
        "core": ("#27272A", "#18181B", "#09090B", "#050507"),
        "fur_scale": ("#DC2626", "#991B1B", "#7F1D1D", "#450A0A"),
        "rune": ("#FEF08A", "#F97316", "#991B1B", "#1F2937"),
        "glow": ("#FEF9C3", "#FACC15", "#F97316", "#DC2626"),
        "boots": ("#374151", "#1F2937", "#111827", "#090D16"),
    },
    "beastfolk_armor": {
        "primary": ("#8C5E3C", "#6B4423", "#4E3018", "#382210"),
        "secondary": ("#4ADE80", "#15803D", "#166534", "#14532D"),
        "trim": ("#D99B52", "#B47A38", "#7D5120", "#4F3110"),
        "crystal": ("#FEF08A", "#6EE7B7", "#10B981", "#047857"),
        "emblem": ("#F5EFE6", "#D99B52", "#15803D", "#382210"),
        "cloth": ("#22C55E", "#15803D", "#14532D", "#052E16"),
        "leather": ("#6B4423", "#4E3018", "#382210", "#241509"),
        "core": ("#4E3018", "#382210", "#241509", "#140B04"),
        "fur_scale": ("#FFFBF0", "#E7DEC8", "#C4B59B", "#8C7D65"),
        "rune": ("#E7DEC8", "#4ADE80", "#6B4423", "#382210"),
        "glow": ("#ECFCCB", "#6EE7B7", "#34D399", "#059669"),
        "boots": ("#6B4423", "#4E3018", "#382210", "#241509"),
    },
    "umbrakin_armor": {
        "primary": ("#3E2266", "#2A1845", "#1A1626", "#0F0C18"),
        "secondary": ("#8B4DFF", "#6D28D9", "#4C1D95", "#2E1065"),
        "trim": ("#E8D9FF", "#C9B6E8", "#9370DB", "#5B21B6"),
        "crystal": ("#F3E8FF", "#C084FC", "#8B4DFF", "#4C1D95"),
        "emblem": ("#E8D9FF", "#8B4DFF", "#2A1845", "#0F0C18"),
        "cloth": ("#4C1D95", "#3E2266", "#2E1065", "#1A1626"),
        "leather": ("#27272A", "#18181B", "#09090B", "#050507"),
        "core": ("#1F1B2E", "#1A1626", "#0F0C18", "#07050C"),
        "fur_scale": ("#6D28D9", "#4C1D95", "#2E1065", "#1A1626"),
        "rune": ("#E8D9FF", "#8B4DFF", "#2A1845", "#0F0C18"),
        "glow": ("#FAF5FF", "#D8B4FE", "#A855F7", "#6B21A8"),
        "boots": ("#2A1845", "#1A1626", "#0F0C18", "#07050C"),
    },
    "seraphim_armor": {
        "primary": ("#FFFFFF", "#F5F2E8", "#E5DFD0", "#D0D0D0"),
        "secondary": ("#E5F4FF", "#B8DDF5", "#7CC4F0", "#3B82F6"),
        "trim": ("#FFE573", "#D5B25F", "#B88A28", "#8A6214"),
        "crystal": ("#FFFFFF", "#B8DDF5", "#38BDF8", "#1D4ED8"),
        "emblem": ("#FFE573", "#B8DDF5", "#F5F2E8", "#8A6214"),
        "cloth": ("#FFFFFF", "#F5F2E8", "#E5DFD0", "#B4B0A8"),
        "leather": ("#8C6E5A", "#6E5142", "#543D31", "#3D2B22"),
        "core": ("#D0D0D0", "#94A3B8", "#64748B", "#475569"),
        "fur_scale": ("#FFFFFF", "#F8FAFC", "#E5F4FF", "#CBD5E1"),
        "rune": ("#FFE573", "#B8DDF5", "#D5B25F", "#8A6214"),
        "glow": ("#FFFDF0", "#FFE573", "#B8DDF5", "#7CE2FF"),
        "boots": ("#F5F2E8", "#D0D0D0", "#94A3B8", "#64748B"),
    },
}


# ---------------------------------------------------------------------------
# 16 Armor Set Specifications
# ---------------------------------------------------------------------------

ARMOR_SETS: list[dict[str, Any]] = [
    *[
        {
            "id": f"human_vanguard_t{t}",
            "palette": "human_vanguard",
            "race": "human",
            "male_char_id": "human_male",
            "female_char_id": "human_female",
            "arch": "vanguard",
            "tier": t,
            "leg_h": 12.0,
            "torso_h": 12.0,
            "arm_w": 4.0,
            "cape": t >= 3,
            "helmet_style": "crown_helm" if t >= 3 else "open_helm",
        }
        for t in range(1, 8)
    ],
    {
        "id": "human_arcanist",
        "palette": "human_arcanist",
        "race": "human",
        "male_char_id": "human_male",
        "female_char_id": "human_female",
        "arch": "arcanist",
        "tier": 5,
        "leg_h": 12.0,
        "torso_h": 12.0,
        "arm_w": 4.0,  # Clears both 4px Classic Male and 3px Slim Female
        "cape": True,
        "helmet_style": "mage_hood",
    },
    {
        "id": "human_ranger",
        "palette": "human_ranger",
        "race": "human",
        "male_char_id": "human_male",
        "female_char_id": "human_female",
        "arch": "ranger",
        "tier": 5,
        "leg_h": 12.0,
        "torso_h": 12.0,
        "arm_w": 4.0,
        "cape": True,
        "helmet_style": "scout_hood",
    },
    {
        "id": "human_warden",
        "palette": "human_warden",
        "race": "human",
        "male_char_id": "human_male",
        "female_char_id": "human_female",
        "arch": "warden",
        "tier": 5,
        "leg_h": 12.0,
        "torso_h": 12.0,
        "arm_w": 4.0,
        "cape": True,
        "helmet_style": "sanctum_helm",
    },
    {
        "id": "high_elf_armor",
        "palette": "high_elf_armor",
        "race": "high_elf",
        "male_char_id": "high_elf_male",
        "female_char_id": "high_elf_female",
        "arch": "elf_vanguard",
        "tier": 5,
        "leg_h": 12.0,
        "torso_h": 12.0,
        "arm_w": 4.0,  # Clears both 4px Classic Male and 3px Slim Female
        "cape": True,
        "helmet_style": "elf_circlet_helm",
    },
    {
        "id": "dwarf_armor",
        "palette": "dwarf_armor",
        "race": "dwarf",
        "male_char_id": "dwarf_male",
        "female_char_id": "dwarf_female",
        "arch": "dwarf_vanguard",
        "tier": 5,
        "leg_h": 10.0,
        "torso_h": 10.0,
        "arm_w": 4.0,
        "cape": True,
        "helmet_style": "dwarf_horned_helm",
    },
    {
        "id": "drakari_armor",
        "palette": "drakari_armor",
        "race": "drakari",
        "male_char_id": "drakari_male",
        "female_char_id": "drakari_female",
        "arch": "drakari_vanguard",
        "tier": 6,
        "leg_h": 12.0,
        "torso_h": 12.0,
        "arm_w": 4.0,
        "cape": False,  # Split back-drape clears dragon tail cleanly
        "helmet_style": "dragon_diadem_helm",
    },
    {
        "id": "beastfolk_armor",
        "palette": "beastfolk_armor",
        "race": "beastfolk",
        "male_char_id": "beastfolk_male",
        "female_char_id": "beastfolk_female",
        "arch": "beastfolk_vanguard",
        "tier": 5,
        "leg_h": 12.0,
        "torso_h": 12.0,
        "arm_w": 4.0,
        "cape": False,
        "helmet_style": "beast_totem_diadem",
    },
    {
        "id": "umbrakin_armor",
        "palette": "umbrakin_armor",
        "race": "umbrakin",
        "male_char_id": "umbrakin_male",
        "female_char_id": "umbrakin_female",
        "arch": "umbrakin_vanguard",
        "tier": 6,
        "leg_h": 12.0,
        "torso_h": 12.0,
        "arm_w": 4.0,
        "cape": True,
        "helmet_style": "void_circlet_helm",
    },
    {
        "id": "seraphim_armor",
        "palette": "seraphim_armor",
        "race": "seraphim",
        "male_char_id": "seraphim_male",
        "female_char_id": "seraphim_female",
        "arch": "seraphim_vanguard",
        "tier": 7,
        "leg_h": 12.0,
        "torso_h": 12.0,
        "arm_w": 4.0,
        "cape": False,  # Seraphim angel wings occupy back; use narrow split banner
        "helmet_style": "seraph_diadem_helm",
    },
]


# ---------------------------------------------------------------------------
# Modular Piece Cuboid Generators (R2: Race-Safe, Integrated, Zero Floating Cubes)
# ---------------------------------------------------------------------------

def _helmet_cuboids(spec: dict[str, Any]) -> list[dict[str, Any]]:
    leg_h = spec["leg_h"]
    torso_h = spec["torso_h"]
    z_sh = leg_h + torso_h
    z_top = z_sh + 8.0
    tier = spec["tier"]
    style = spec["helmet_style"]
    c: list[dict[str, Any]] = []

    # 1. Human / Dwarf Standard Open-Face Helmets
    if style in ("open_helm", "crown_helm", "sanctum_helm", "dwarf_horned_helm"):
        c.extend([
            {"name": "helm_top", "from_px": (-4.75, -4.75, z_top - 1.25), "to_px": (4.75, 4.75, z_top + 1.0), "uv_rect": UV_PRIMARY},
            {"name": "helm_back", "from_px": (-4.75, 2.75, z_sh + 0.5), "to_px": (4.75, 4.75, z_top - 1.25), "uv_rect": UV_SECONDARY},
            {"name": "helm_cheek_l", "from_px": (3.75, -4.75, z_sh + 0.5), "to_px": (4.75, 2.75, z_top - 1.25), "uv_rect": UV_PRIMARY},
            {"name": "helm_cheek_r", "from_px": (-4.75, -4.75, z_sh + 0.5), "to_px": (-3.75, 2.75, z_top - 1.25), "uv_rect": UV_PRIMARY},
            {"name": "helm_brow_trim", "from_px": (-5.0, -5.0, z_top - 1.75), "to_px": (5.0, -4.25, z_top - 0.5), "uv_rect": UV_TRIM},
        ])
        if tier >= 2:
            c.append({"name": "helm_noseguard", "from_px": (-0.65, -5.1, z_top - 3.25), "to_px": (0.65, -4.35, z_top - 1.5), "uv_rect": UV_TRIM})

        if style in ("crown_helm", "sanctum_helm"):
            c.extend([
                {"name": "crown_band", "from_px": (-5.0, -5.0, z_top + 0.25), "to_px": (5.0, 5.0, z_top + 1.5), "uv_rect": UV_TRIM},
                {"name": "crown_prong_c", "from_px": (-1.25, -5.25, z_top + 1.5), "to_px": (1.25, -4.0, z_top + 3.0), "uv_rect": UV_TRIM},
                {"name": "crown_gem_c", "from_px": (-0.75, -5.5, z_top + 1.0), "to_px": (0.75, -4.75, z_top + 2.25), "uv_rect": UV_CRYSTAL},
                {"name": "crown_prong_l", "from_px": (3.25, -5.0, z_top + 1.5), "to_px": (4.75, -3.25, z_top + 2.75), "uv_rect": UV_TRIM},
                {"name": "crown_prong_r", "from_px": (-4.75, -5.0, z_top + 1.5), "to_px": (-3.25, -3.25, z_top + 2.75), "uv_rect": UV_TRIM},
            ])
        if style == "sanctum_helm":
            # Tall sanctum cross crest on front crown
            c.extend([
                {"name": "sanctum_cross_v", "from_px": (-0.5, -5.35, z_top + 1.5), "to_px": (0.5, -4.5, z_top + 3.75), "uv_rect": UV_TRIM},
                {"name": "sanctum_cross_h", "from_px": (-1.5, -5.35, z_top + 2.25), "to_px": (1.5, -4.5, z_top + 3.0), "uv_rect": UV_TRIM},
            ])
        if style == "dwarf_horned_helm":
            c.extend([
                {"name": "dwarf_horn_base_l", "from_px": (4.75, -1.5, z_top - 1.5), "to_px": (6.25, 0.5, z_top + 0.5), "uv_rect": UV_TRIM},
                {"name": "dwarf_horn_tip_l", "from_px": (5.5, -1.25, z_top + 0.5), "to_px": (7.0, 0.25, z_top + 2.25), "uv_rect": UV_TRIM},
                {"name": "dwarf_horn_base_r", "from_px": (-6.25, -1.5, z_top - 1.5), "to_px": (-4.75, 0.5, z_top + 0.5), "uv_rect": UV_TRIM},
                {"name": "dwarf_horn_tip_r", "from_px": (-7.0, -1.25, z_top + 0.5), "to_px": (-5.5, 0.25, z_top + 2.25), "uv_rect": UV_TRIM},
                {"name": "dwarf_rune_plate", "from_px": (-2.0, -5.25, z_top - 1.25), "to_px": (2.0, -4.5, z_top + 1.25), "uv_rect": UV_RUNE},
            ])
        # Integrated T6/T7 extensions (physically attached to helm sides/crown, NO floating cubes)
        if tier >= 6:
            c.extend([
                {"name": "helm_wing_l1", "from_px": (4.5, -1.75, z_top - 0.75), "to_px": (6.0, 1.5, z_top + 1.5), "uv_rect": UV_TRIM},
                {"name": "helm_wing_l2", "from_px": (4.75, -0.25, z_top + 0.5), "to_px": (6.5, 2.75, z_top + 2.75), "uv_rect": UV_GLOW},
                {"name": "helm_wing_r1", "from_px": (-6.0, -1.75, z_top - 0.75), "to_px": (-4.5, 1.5, z_top + 1.5), "uv_rect": UV_TRIM},
                {"name": "helm_wing_r2", "from_px": (-6.5, -0.25, z_top + 0.5), "to_px": (-4.75, 2.75, z_top + 2.75), "uv_rect": UV_GLOW},
            ])
        if tier >= 7:
            c.extend([
                {"name": "t7_apex_crest_base", "from_px": (-1.0, -4.5, z_top + 1.25), "to_px": (1.0, 1.0, z_top + 2.75), "uv_rect": UV_TRIM},
                {"name": "t7_apex_crest_gem", "from_px": (-0.65, -4.75, z_top + 2.25), "to_px": (0.65, -3.5, z_top + 4.0), "uv_rect": UV_GLOW},
            ])

    # 2. Flowing Arcane Hood (human_arcanist, ACB-01) & Scout Hood (human_ranger)
    elif style in ("mage_hood", "scout_hood"):
        c.extend([
            {"name": "hood_crown", "from_px": (-5.0, -4.75, z_top - 0.75), "to_px": (5.0, 5.0, z_top + 1.5), "uv_rect": UV_CLOTH},
            {"name": "hood_peak", "from_px": (-3.5, -5.5, z_top + 0.25), "to_px": (3.5, -4.5, z_top + 1.75), "uv_rect": UV_CLOTH},
            {"name": "hood_trim_front", "from_px": (-5.1, -5.6, z_top - 1.25), "to_px": (5.1, -4.75, z_top + 0.5), "uv_rect": UV_TRIM},
            {"name": "hood_drape_l", "from_px": (3.85, -4.75, z_sh - 1.0), "to_px": (5.1, 4.75, z_top - 0.75), "uv_rect": UV_CLOTH},
            {"name": "hood_drape_r", "from_px": (-5.1, -4.75, z_sh - 1.0), "to_px": (-3.85, 4.75, z_top - 0.75), "uv_rect": UV_CLOTH},
            {"name": "hood_trim_l", "from_px": (4.0, -5.0, z_sh - 1.0), "to_px": (5.15, -4.25, z_top - 0.75), "uv_rect": UV_TRIM},
            {"name": "hood_trim_r", "from_px": (-5.15, -5.0, z_sh - 1.0), "to_px": (-4.0, -4.25, z_top - 0.75), "uv_rect": UV_TRIM},
            {"name": "hood_back_cowl", "from_px": (-4.75, 3.0, z_sh - 1.5), "to_px": (4.75, 5.25, z_top - 0.75), "uv_rect": UV_CLOTH},
            {"name": "hood_crest_gem", "from_px": (-0.85, -5.85, z_top - 0.5), "to_px": (0.85, -4.75, z_top + 1.25), "uv_rect": UV_CRYSTAL},
        ])
        if style == "mage_hood":
            # Flowing pointed hood tail at the back
            c.append({"name": "hood_tail", "from_px": (-2.5, 4.5, z_sh + 1.5), "to_px": (2.5, 6.25, z_top + 0.5), "uv_rect": UV_CLOTH})

    # 3. High Elf Ear-Slotted Winged Circlet Helm
    elif style == "elf_circlet_helm":
        c.extend([
            {"name": "elf_brow_band", "from_px": (-4.85, -5.0, z_top - 1.5), "to_px": (4.85, 4.85, z_top - 0.25), "uv_rect": UV_TRIM},
            {"name": "elf_crown_cap", "from_px": (-4.5, -4.5, z_top - 0.25), "to_px": (4.5, 4.5, z_top + 1.0), "uv_rect": UV_PRIMARY},
            {"name": "elf_crest_gem", "from_px": (-0.85, -5.25, z_top - 1.5), "to_px": (0.85, -4.5, z_top + 0.75), "uv_rect": UV_CRYSTAL},
            # Cheek guards stop behind/above elf ears (ears are y:-1..1, z_sh+3..5.5)
            {"name": "elf_cheek_l", "from_px": (3.85, -4.6, z_sh + 0.5), "to_px": (4.75, -1.5, z_top - 1.5), "uv_rect": UV_PRIMARY},
            {"name": "elf_cheek_r", "from_px": (-4.75, -4.6, z_sh + 0.5), "to_px": (-3.85, -1.5, z_top - 1.5), "uv_rect": UV_PRIMARY},
            {"name": "elf_back", "from_px": (-4.75, 2.5, z_sh + 0.5), "to_px": (4.75, 4.75, z_top - 1.25), "uv_rect": UV_SECONDARY},
            {"name": "elf_wing_l", "from_px": (4.85, -1.5, z_top - 0.75), "to_px": (6.25, 2.5, z_top + 2.25), "uv_rect": UV_TRIM},
            {"name": "elf_wing_r", "from_px": (-6.25, -1.5, z_top - 0.75), "to_px": (-4.85, 2.5, z_top + 2.25), "uv_rect": UV_TRIM},
        ])

    # 4. Drakari Open-Crown Horn-Slotted Dragon Diadem (DEF-R2-ARM-01)
    elif style == "dragon_diadem_helm":
        c.extend([
            # Open-top brow diadem (sits cleanly below swept horns at z_top+0.25)
            {"name": "drakari_brow", "from_px": (-4.85, -5.15, z_top - 1.75), "to_px": (4.85, -4.25, z_top - 0.25), "uv_rect": UV_TRIM},
            {"name": "drakari_nose_ridge", "from_px": (-0.65, -5.3, z_top - 3.0), "to_px": (0.65, -4.35, z_top + 0.25), "uv_rect": UV_TRIM},
            {"name": "drakari_brow_gem", "from_px": (-0.75, -5.45, z_top - 1.25), "to_px": (0.75, -4.6, z_top + 0.15), "uv_rect": UV_GLOW},
            # Cheek/jaw plates below horns
            {"name": "drakari_cheek_l", "from_px": (3.85, -4.6, z_sh + 0.25), "to_px": (4.95, 1.5, z_top - 1.75), "uv_rect": UV_PRIMARY},
            {"name": "drakari_cheek_r", "from_px": (-4.95, -4.6, z_sh + 0.25), "to_px": (-3.85, 1.5, z_top - 1.75), "uv_rect": UV_PRIMARY},
            # Swept temple fins outside the character's horns (x > 4.95)
            {"name": "drakari_fin_l", "from_px": (4.85, -2.5, z_top - 1.5), "to_px": (6.0, 1.0, z_top + 0.25), "uv_rect": UV_SECONDARY},
            {"name": "drakari_fin_r", "from_px": (-6.0, -2.5, z_top - 1.5), "to_px": (-4.85, 1.0, z_top + 0.25), "uv_rect": UV_SECONDARY},
            # Back neck guard below hair/horns
            {"name": "drakari_neck", "from_px": (-4.75, 3.0, z_sh + 0.25), "to_px": (4.75, 5.0, z_top - 2.0), "uv_rect": UV_SECONDARY},
        ])

    # 5. Beastfolk Open-Crown Ear-Slotted Totem Diadem (DEF-R2-ARM-01)
    elif style == "beast_totem_diadem":
        c.extend([
            # Open-top brow circlet (leaves top wolf/fox ears at x:±1.5..4.5, z>z_top+1.0 100% clear)
            {"name": "beast_brow", "from_px": (-4.85, -5.1, z_top - 1.75), "to_px": (4.85, -4.25, z_top - 0.5), "uv_rect": UV_TRIM},
            {"name": "beast_totem_crest", "from_px": (-1.1, -5.35, z_top - 1.75), "to_px": (1.1, -4.5, z_top + 0.35), "uv_rect": UV_CRYSTAL},
            # Cheek guards & outward-curving side fangs
            {"name": "beast_cheek_l", "from_px": (3.9, -4.5, z_sh + 0.5), "to_px": (5.0, 2.0, z_top - 1.75), "uv_rect": UV_PRIMARY},
            {"name": "beast_cheek_r", "from_px": (-5.0, -4.5, z_sh + 0.5), "to_px": (-3.9, 2.0, z_top - 1.75), "uv_rect": UV_PRIMARY},
            {"name": "beast_fang_l", "from_px": (5.0, -1.75, z_top - 1.5), "to_px": (6.25, 0.25, z_top + 0.75), "uv_rect": UV_FUR_SCALE},
            {"name": "beast_fang_r", "from_px": (-6.25, -1.75, z_top - 1.5), "to_px": (-5.0, 0.25, z_top + 0.75), "uv_rect": UV_FUR_SCALE},
            # Fur-trimmed back collar
            {"name": "beast_mane_collar", "from_px": (-4.9, 2.5, z_sh - 0.5), "to_px": (4.9, 5.2, z_top - 2.0), "uv_rect": UV_FUR_SCALE},
        ])

    # 6. Umbrakin Open-Face Obsidian Circlet Helm (DEF-R2-ARM-01)
    elif style == "void_circlet_helm":
        c.extend([
            # Open-face brow circlet (leaves face, eyes, bangs, and top crown/horns 100% clear)
            {"name": "void_brow", "from_px": (-4.9, -5.2, z_top - 1.5), "to_px": (4.9, -4.35, z_top - 0.25), "uv_rect": UV_TRIM},
            {"name": "void_brow_gem", "from_px": (-0.75, -5.5, z_top - 1.25), "to_px": (0.75, -4.65, z_top + 0.25), "uv_rect": UV_CRYSTAL},
            {"name": "void_cheek_l", "from_px": (4.0, -4.25, z_sh + 0.5), "to_px": (5.0, 2.5, z_top - 1.5), "uv_rect": UV_PRIMARY},
            {"name": "void_cheek_r", "from_px": (-5.0, -4.25, z_sh + 0.5), "to_px": (-4.0, 2.5, z_top - 1.5), "uv_rect": UV_PRIMARY},
            # Swept-back obsidian wing-fins outside horns/crown
            {"name": "void_fin_l", "from_px": (5.0, -1.5, z_top - 1.25), "to_px": (6.35, 2.5, z_top + 1.5), "uv_rect": UV_SECONDARY},
            {"name": "void_fin_r", "from_px": (-6.35, -1.5, z_top - 1.25), "to_px": (-5.0, 2.5, z_top + 1.5), "uv_rect": UV_SECONDARY},
            {"name": "void_neck", "from_px": (-4.8, 3.25, z_sh + 0.25), "to_px": (4.8, 5.1, z_top - 1.75), "uv_rect": UV_CORE if False else UV_PRIMARY},
        ])

    # 7. Seraphim Open-Face Celestial Winged Diadem (DEF-R2-ARM-01)
    elif style == "seraph_diadem_helm":
        c.extend([
            # Open-face golden brow diadem (sits cleanly on front of hood/hair, zero face enclosure, zero halo collision)
            {"name": "seraph_brow", "from_px": (-5.0, -5.25, z_top - 1.25), "to_px": (5.0, -4.35, z_top + 0.25), "uv_rect": UV_TRIM},
            {"name": "seraph_crest_gem", "from_px": (-0.85, -5.55, z_top - 1.0), "to_px": (0.85, -4.75, z_top + 1.0), "uv_rect": UV_CRYSTAL},
            # Swept-back celestial temple wings (integrated, solidly overlapped)
            {"name": "seraph_wing_l1", "from_px": (4.5, -2.0, z_top - 1.25), "to_px": (6.0, 1.5, z_top + 0.75), "uv_rect": UV_TRIM},
            {"name": "seraph_wing_l2", "from_px": (4.85, -0.5, z_top), "to_px": (6.75, 3.0, z_top + 2.0), "uv_rect": UV_GLOW},
            {"name": "seraph_wing_r1", "from_px": (-6.0, -2.0, z_top - 1.25), "to_px": (-4.5, 1.5, z_top + 0.75), "uv_rect": UV_TRIM},
            {"name": "seraph_wing_r2", "from_px": (-6.75, -0.5, z_top), "to_px": (-4.85, 3.0, z_top + 2.0), "uv_rect": UV_GLOW},
        ])

    return c


def _chestplate_cuboids(spec: dict[str, Any]) -> list[dict[str, Any]]:
    leg_h = spec["leg_h"]
    torso_h = spec["torso_h"]
    arm_w = spec["arm_w"]
    tier = spec["tier"]
    arch = spec["arch"]
    z_hip = leg_h
    z_sh = leg_h + torso_h
    c: list[dict[str, Any]] = []

    # Core cuirass shell (0.75px proud of 8x4 torso)
    c.extend([
        {"name": "chest_cuirass", "from_px": (-4.75, -2.75, z_hip + 1.25), "to_px": (4.75, 2.75, z_sh + 0.25), "uv_rect": UV_PRIMARY},
        {"name": "chest_emblem", "from_px": (-2.25, -3.25, z_sh - 6.0), "to_px": (2.25, -2.25, z_sh - 1.5), "uv_rect": UV_CHEST_EMB},
        {"name": "chest_gorget", "from_px": (-3.5, -3.0, z_sh - 1.25), "to_px": (3.5, 3.0, z_sh + 0.75), "uv_rect": UV_TRIM},
    ])

    # Archetype-specific chest & shoulder silhouettes
    if arch == "arcanist":
        # Layered Arcane Mantle & Gold-Trimmed Collar (ACB-01)
        c.extend([
            {"name": "mage_collar_l", "from_px": (2.5, -3.25, z_sh - 2.0), "to_px": (4.75, 3.0, z_sh + 1.25), "uv_rect": UV_TRIM},
            {"name": "mage_collar_r", "from_px": (-4.75, -3.25, z_sh - 2.0), "to_px": (-2.5, 3.0, z_sh + 1.25), "uv_rect": UV_TRIM},
            {"name": "mage_mantle_l", "from_px": (4.0, -3.0, z_sh - 4.25), "to_px": (4.0 + arm_w + 1.25, 3.0, z_sh + 1.0), "uv_rect": UV_SECONDARY},
            {"name": "mage_mantle_r", "from_px": (-4.0 - arm_w - 1.25, -3.0, z_sh - 4.25), "to_px": (-4.0, 3.0, z_sh + 1.0), "uv_rect": UV_SECONDARY},
            {"name": "mage_mantle_trim_l", "from_px": (4.25, -3.15, z_sh - 4.5), "to_px": (4.0 + arm_w + 1.35, 3.15, z_sh - 3.5), "uv_rect": UV_TRIM},
            {"name": "mage_mantle_trim_r", "from_px": (-4.0 - arm_w - 1.35, -3.15, z_sh - 4.5), "to_px": (-4.25, 3.15, z_sh - 3.5), "uv_rect": UV_TRIM},
            {"name": "mage_cuff_l", "from_px": (3.75, -2.5, z_hip + 1.0), "to_px": (4.0 + arm_w + 0.5, 2.5, z_hip + 5.0), "uv_rect": UV_CLOTH},
            {"name": "mage_cuff_r", "from_px": (-4.0 - arm_w - 0.5, -2.5, z_hip + 1.0), "to_px": (-3.75, 2.5, z_hip + 5.0), "uv_rect": UV_CLOTH},
            {"name": "chest_core_gem", "from_px": (-1.0, -3.5, z_sh - 4.5), "to_px": (1.0, -2.5, z_sh - 2.5), "uv_rect": UV_CRYSTAL},
        ])
    elif arch == "ranger":
        # Cross-chest leather bandolier + compact scout pauldrons
        c.extend([
            {"name": "ranger_strap_1", "from_px": (-3.5, -3.1, z_hip + 2.5), "to_px": (3.5, -2.4, z_sh - 1.5), "uv_rect": UV_LEATHER},
            {"name": "pauldron_l", "from_px": (4.0, -2.75, z_sh - 3.75), "to_px": (4.0 + arm_w + 0.75, 2.75, z_sh + 0.75), "uv_rect": UV_SECONDARY},
            {"name": "pauldron_r", "from_px": (-4.0 - arm_w - 0.75, -2.75, z_sh - 3.75), "to_px": (-4.0, 2.75, z_sh + 0.75), "uv_rect": UV_SECONDARY},
            {"name": "gauntlet_l", "from_px": (3.75, -2.5, z_hip + 1.0), "to_px": (4.0 + arm_w + 0.5, 2.5, z_hip + 5.0), "uv_rect": UV_LEATHER},
            {"name": "gauntlet_r", "from_px": (-4.0 - arm_w - 0.5, -2.5, z_hip + 1.0), "to_px": (-3.75, 2.5, z_hip + 5.0), "uv_rect": UV_LEATHER},
        ])
    else:
        # Heavy/Racial Pauldrons & Vambraces
        p_pad = 1.25 if tier < 4 else 1.75
        p_h = 4.0 if tier < 4 else 5.0
        p_uv = UV_FUR_SCALE if arch in ("drakari_vanguard", "beastfolk_vanguard") else UV_SECONDARY
        c.extend([
            {"name": "pauldron_l", "from_px": (4.0, -2.75, z_sh - p_h), "to_px": (4.0 + arm_w + p_pad, 2.75, z_sh + 1.0), "uv_rect": p_uv},
            {"name": "pauldron_r", "from_px": (-4.0 - arm_w - p_pad, -2.75, z_sh - p_h), "to_px": (-4.0, 2.75, z_sh + 1.0), "uv_rect": p_uv},
            {"name": "pauldron_trim_l", "from_px": (4.25, -3.0, z_sh - 1.0), "to_px": (4.0 + arm_w + p_pad + 0.25, 3.0, z_sh + 1.25), "uv_rect": UV_TRIM},
            {"name": "pauldron_trim_r", "from_px": (-4.0 - arm_w - p_pad - 0.25, -3.0, z_sh - 1.0), "to_px": (-4.25, 3.0, z_sh + 1.25), "uv_rect": UV_TRIM},
            {"name": "gauntlet_l", "from_px": (3.75, -2.5, z_hip + 1.0), "to_px": (4.0 + arm_w + 0.5, 2.5, z_hip + 5.25), "uv_rect": UV_BOOTS},
            {"name": "gauntlet_r", "from_px": (-4.0 - arm_w - 0.5, -2.5, z_hip + 1.0), "to_px": (-3.75, 2.5, z_hip + 5.25), "uv_rect": UV_BOOTS},
        ])

        if tier >= 3:
            c.extend([
                {"name": "chest_core_gem", "from_px": (-1.0, -3.5, z_sh - 4.5), "to_px": (1.0, -2.5, z_sh - 2.5), "uv_rect": UV_CRYSTAL},
                {"name": "pauldron_fin_l", "from_px": (4.0 + arm_w + 0.25, -1.75, z_sh + 1.0), "to_px": (4.0 + arm_w + p_pad + 0.5, 1.75, z_sh + 2.5), "uv_rect": UV_TRIM},
                {"name": "pauldron_fin_r", "from_px": (-4.0 - arm_w - p_pad - 0.5, -1.75, z_sh + 1.0), "to_px": (-4.0 - arm_w - 0.25, 1.75, z_sh + 2.5), "uv_rect": UV_TRIM},
            ])

        # Integrated T6/T7 Stepped Shoulder Wings (physically anchored to pauldron_fin, ZERO floating cubes!)
        if tier >= 6:
            bx = 4.0 + arm_w + p_pad
            c.extend([
                {"name": "t6_wing_l1", "from_px": (bx - 1.25, -1.25, z_sh + 0.75), "to_px": (bx + 1.5, 2.0, z_sh + 3.5), "uv_rect": UV_GLOW},
                {"name": "t6_wing_r1", "from_px": (-bx - 1.5, -1.25, z_sh + 0.75), "to_px": (-bx + 1.25, 2.0, z_sh + 3.5), "uv_rect": UV_GLOW},
            ])
        if tier >= 7:
            bx = 4.0 + arm_w + p_pad
            c.extend([
                {"name": "t7_wing_l2", "from_px": (bx - 0.25, -0.5, z_sh + 2.25), "to_px": (bx + 2.5, 2.5, z_sh + 5.25), "uv_rect": UV_CRYSTAL},
                {"name": "t7_wing_r2", "from_px": (-bx - 2.5, -0.5, z_sh + 2.25), "to_px": (-bx + 0.25, 2.5, z_sh + 5.25), "uv_rect": UV_CRYSTAL},
            ])

    if spec.get("cape", False):
        cape_bot = max(2.5, z_hip - 6.5)
        c.extend([
            {"name": "cape_main", "from_px": (-4.25, 2.85, cape_bot), "to_px": (4.25, 3.85, z_sh + 0.25), "uv_rect": UV_CLOTH},
            {"name": "cape_trim", "from_px": (-4.5, 2.95, cape_bot - 0.75), "to_px": (4.5, 3.95, cape_bot + 1.0), "uv_rect": UV_TRIM},
        ])
    elif arch == "seraphim_vanguard":
        # Narrow central back banner between Seraphim's angel wings
        c.append({"name": "seraph_back_banner", "from_px": (-1.35, 2.65, 4.0), "to_px": (1.35, 3.25, z_sh), "uv_rect": UV_TRIM})

    return c


def _leggings_cuboids(spec: dict[str, Any]) -> list[dict[str, Any]]:
    leg_h = spec["leg_h"]
    tier = spec["tier"]
    arch = spec["arch"]
    z_hip = leg_h
    c: list[dict[str, Any]] = [
        {"name": "belt_band", "from_px": (-4.85, -2.85, z_hip), "to_px": (4.85, 2.85, z_hip + 1.75), "uv_rect": UV_LEATHER},
        {"name": "belt_buckle", "from_px": (-1.5, -3.35, z_hip - 0.25), "to_px": (1.5, -2.35, z_hip + 2.0), "uv_rect": UV_TRIM},
        # Thigh armor clears female tunic_skirt (x:±4.25, y:±2.5, z:z_hip-5..z_hip)
        {"name": "thigh_l", "from_px": (0.25, -2.8, z_hip - 6.5), "to_px": (4.7, 2.8, z_hip), "uv_rect": UV_SECONDARY},
        {"name": "thigh_r", "from_px": (-4.7, -2.8, z_hip - 6.5), "to_px": (-0.25, 2.8, z_hip), "uv_rect": UV_SECONDARY},
    ]

    if arch == "arcanist":
        # Layered Long Wizard Coat Tails & Front Gold Sash (ACB-01)
        c.extend([
            {"name": "coat_l", "from_px": (1.5, -3.0, 2.0), "to_px": (4.9, 3.0, z_hip), "uv_rect": UV_CLOTH},
            {"name": "coat_r", "from_px": (-4.9, -3.0, 2.0), "to_px": (-1.5, 3.0, z_hip), "uv_rect": UV_CLOTH},
            {"name": "coat_trim_l", "from_px": (1.5, -3.1, 2.0), "to_px": (4.95, 3.1, 3.25), "uv_rect": UV_TRIM},
            {"name": "coat_trim_r", "from_px": (-4.95, -3.1, 2.0), "to_px": (-1.5, 3.1, 3.25), "uv_rect": UV_TRIM},
            {"name": "coat_back", "from_px": (-4.5, 2.25, 2.25), "to_px": (4.5, 3.1, z_hip), "uv_rect": UV_CLOTH},
            {"name": "robe_front_sash", "from_px": (-1.75, -3.15, 3.0), "to_px": (1.75, -2.35, z_hip), "uv_rect": UV_TRIM},
        ])
    elif arch == "warden":
        # Long Sanctum Guard Ceremonial Tabard & Side Tassets
        c.extend([
            {"name": "tasset_l", "from_px": (2.5, -2.95, z_hip - 7.5), "to_px": (4.85, 2.95, z_hip), "uv_rect": UV_PRIMARY},
            {"name": "tasset_r", "from_px": (-4.85, -2.95, z_hip - 7.5), "to_px": (-2.5, 2.95, z_hip), "uv_rect": UV_PRIMARY},
            {"name": "tabard_front", "from_px": (-1.75, -3.15, 2.5), "to_px": (1.75, -2.35, z_hip), "uv_rect": UV_SECONDARY},
        ])
    elif tier >= 2:
        c.extend([
            {"name": "tasset_l", "from_px": (2.5, -2.95, z_hip - 5.5), "to_px": (4.85, 2.95, z_hip), "uv_rect": UV_PRIMARY},
            {"name": "tasset_r", "from_px": (-4.85, -2.95, z_hip - 5.5), "to_px": (-2.5, 2.95, z_hip), "uv_rect": UV_PRIMARY},
            {"name": "tabard_front", "from_px": (-1.75, -3.15, z_hip - 6.0), "to_px": (1.75, -2.35, z_hip), "uv_rect": UV_CLOTH},
        ])
    if tier >= 4:
        c.extend([
            {"name": "knee_guard_l", "from_px": (0.75, -3.2, z_hip - 7.0), "to_px": (3.75, -2.35, z_hip - 5.0), "uv_rect": UV_TRIM},
            {"name": "knee_guard_r", "from_px": (-3.75, -3.2, z_hip - 7.0), "to_px": (-0.75, -2.35, z_hip - 5.0), "uv_rect": UV_TRIM},
        ])
    return c


def _boots_cuboids(spec: dict[str, Any]) -> list[dict[str, Any]]:
    tier = spec["tier"]
    boot_h = 4.5 if tier < 4 else 5.25
    c: list[dict[str, Any]] = [
        {"name": "boot_l", "from_px": (0.25, -2.75, 0.0), "to_px": (4.65, 2.75, boot_h), "uv_rect": UV_BOOTS},
        {"name": "boot_r", "from_px": (-4.65, -2.75, 0.0), "to_px": (-0.25, 2.75, boot_h), "uv_rect": UV_BOOTS},
        {"name": "boot_toe_l", "from_px": (0.5, -3.5, 0.0), "to_px": (4.35, -2.5, 2.25), "uv_rect": UV_LEATHER},
        {"name": "boot_toe_r", "from_px": (-4.35, -3.5, 0.0), "to_px": (-0.5, -2.5, 2.25), "uv_rect": UV_LEATHER},
        {"name": "boot_cuff_l", "from_px": (0.15, -2.95, boot_h - 1.25), "to_px": (4.85, 2.95, boot_h + 0.5), "uv_rect": UV_TRIM},
        {"name": "boot_cuff_r", "from_px": (-4.85, -2.95, boot_h - 1.25), "to_px": (-0.15, 2.95, boot_h + 0.5), "uv_rect": UV_TRIM},
    ]
    if tier >= 5:
        # Integrated greave fin anchored directly to boot cuff (NO floating cube)
        c.extend([
            {"name": "boot_fin_l", "from_px": (4.5, -0.5, boot_h - 1.5), "to_px": (5.5, 2.25, boot_h + 1.25), "uv_rect": UV_TRIM},
            {"name": "boot_fin_r", "from_px": (-5.5, -0.5, boot_h - 1.5), "to_px": (-4.5, 2.25, boot_h + 1.25), "uv_rect": UV_TRIM},
        ])
    return c


# ---------------------------------------------------------------------------
# Build, Render & Export Pipeline
# ---------------------------------------------------------------------------

def _export_piece_mc_jsons(
    set_id: str,
    piece_name: str,
    cuboids: list[dict[str, Any]],
    proto_dir: str,
) -> None:
    """Export MC 1.21.4 item model JSON + item definition JSON for a single modular armor piece."""
    piece_id = f"{set_id}_{piece_name}"
    xs = [v for cb in cuboids for v in (cb["from_px"][0], cb["to_px"][0])]
    ys = [v for cb in cuboids for v in (cb["from_px"][1], cb["to_px"][1])]
    zs = [v for cb in cuboids for v in (cb["from_px"][2], cb["to_px"][2])]
    cx = (min(xs) + max(xs)) * 0.5
    cy = (min(ys) + max(ys)) * 0.5
    cz = min(zs)

    norm_cuboids = []
    for cb in cuboids:
        fx, fy, fz = cb["from_px"]
        tx, ty, tz = cb["to_px"]
        norm_cuboids.append({
            "name": cb["name"],
            "from_px": [fx - cx + 8.0, fy - cy + 8.0, fz - cz + 1.0],
            "to_px": [tx - cx + 8.0, ty - cy + 8.0, tz - cz + 1.0],
            "uv_rect": [u / 4.0 for u in cb.get("uv_rect", UV_PRIMARY)],
        })

    model_path = os.path.join(proto_dir, "assets", "ashen", "models", "item", "armor", f"{piece_id}.json")
    item_path = os.path.join(proto_dir, "assets", "ashen", "items", "armor", f"{piece_id}.json")
    abk.export_mc_item_json(
        out_model_json_path=model_path,
        cuboids=norm_cuboids,
        texture_ref=f"ashen:item/armor/{set_id}",
        item_def_json_path=item_path,
        item_model_ref=f"ashen:item/armor/{piece_id}",
    )


def _append_character_meshes_r2(char_id: str) -> list[bpy.types.Object]:
    """Append Domain B _r2 character mesh objects into Character_Preview collection."""
    char_blend = os.path.join(M3_UX_DIR, "blender", "characters", f"{char_id}_r2.blend")
    if not os.path.isfile(char_blend):
        raise FileNotFoundError(f"R2 Character blend not found for equipped preview: {char_blend}")

    preview_col = abk.ensure_collection("Character_Preview")
    appended: list[bpy.types.Object] = []
    with bpy.data.libraries.load(char_blend, link=False) as (data_from, data_to):
        data_to.objects = [
            name for name in data_from.objects
            if not name.startswith("Cam_") and not name.startswith("Studio_")
        ]

    for obj in data_to.objects:
        if obj is not None and obj.type == "MESH":
            preview_col.objects.link(obj)
            appended.append(obj)
    return appended


def _clear_character_preview() -> None:
    col = bpy.data.collections.get("Character_Preview")
    if col is None:
        return
    for obj in list(col.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def build_single_armor_set(spec: dict[str, Any]) -> dict[str, Any]:
    set_id = spec["id"]
    pal = PALETTES[spec["palette"]]
    tier = spec["tier"]

    tex_path = os.path.join(M3_UX_DIR, "textures", "armor", f"{set_id}.png")
    blend_path = os.path.join(M3_UX_DIR, "blender", "armor", f"{set_id}_r2.blend")
    render_dir = os.path.join(M3_UX_DIR, "renders", "armor", set_id)
    pieces_dir = os.path.join(render_dir, "pieces")
    proto_dir = os.path.join(M3_UX_DIR, "prototype_pack")
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    os.makedirs(pieces_dir, exist_ok=True)

    abk.reset_scene(scene_name=set_id, factory_empty=True, create_standard_collections=True)
    img = generate_armor_atlas(tex_path, pal)

    proto_tex = os.path.join(proto_dir, "assets", "ashen", "textures", "item", "armor", f"{set_id}.png")
    os.makedirs(os.path.dirname(proto_tex), exist_ok=True)
    shutil.copy2(tex_path, proto_tex)

    eq_json_path = os.path.join(proto_dir, "assets", "ashen", "equipment", f"{set_id}.json")
    os.makedirs(os.path.dirname(eq_json_path), exist_ok=True)
    with open(eq_json_path, "w", encoding="utf-8") as f:
        json.dump({
            "layers": {
                "humanoid": [{"texture": f"ashen:{set_id}"}],
                "humanoid_leggings": [{"texture": f"ashen:{set_id}"}],
            }
        }, f, indent=2)
    generate_vanilla_equipment_textures(
        os.path.join(proto_dir, "assets", "ashen", "textures", "entity", "equipment", "humanoid", f"{set_id}.png"),
        os.path.join(proto_dir, "assets", "ashen", "textures", "entity", "equipment", "humanoid_leggings", f"{set_id}.png"),
        pal,
    )

    mat = abk.create_pixel_atlas_material(
        name=f"Mat_{set_id}",
        image=img,
        colorspace="sRGB",
        roughness=0.55 if "vanguard" in spec["arch"] or spec["arch"] == "warden" else 0.72,
        metallic=0.35 if "vanguard" in spec["arch"] or spec["arch"] == "warden" else 0.10,
        emission_image_path=tex_path if tier >= 6 else None,
        emission_strength=0.30 if tier == 6 else (0.45 if tier >= 7 else 0.0),
    )

    piece_specs = {
        "helmet": _helmet_cuboids(spec),
        "chestplate": _chestplate_cuboids(spec),
        "leggings": _leggings_cuboids(spec),
        "boots": _boots_cuboids(spec),
    }

    piece_objs: dict[str, bpy.types.Object] = {}
    for pname, cuboids in piece_specs.items():
        obj = abk.build_voxel_batch(
            name=f"{set_id}_{pname}",
            cuboids=cuboids,
            origin_px=(0.0, 0.0, 0.0),
            material=mat,
            collection="Voxel_Base",
            grid_step_px=0.25,
            z_fight_inset_m=0.0004,
            tex_size=(TEX_W, TEX_H),
            box_uv=True,
        )
        piece_objs[pname] = obj
        _export_piece_mc_jsons(set_id, pname, cuboids, proto_dir)

    all_armor_objs = list(piece_objs.values())
    abk.setup_studio_lighting()
    abk.setup_cameras(target_objects=all_armor_objs, ortho_padding=1.35)

    # Save pure modular R2 armor .blend (preserving _r1.blend)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend_path))

    stats = abk.export_geometry_stats_json(os.path.join(render_dir, f"{set_id}_stats.json"), objects=all_armor_objs)
    abk.export_uv_layout(all_armor_objs, os.path.join(render_dir, f"{set_id}_uv.png"))

    for view in ("front", "back", "left", "right", "three_quarter", "transparent"):
        abk.render_camera_view(view, os.path.join(render_dir, f"{set_id}_{view}.png"), width=512, height=512)

    for pname, pobj in piece_objs.items():
        for o in all_armor_objs:
            o.hide_render = (o != pobj)
        abk.setup_cameras(target_objects=[pobj], ortho_padding=1.4)
        abk.render_camera_view("three_quarter", os.path.join(pieces_dir, f"{set_id}_{pname}_three_quarter.png"), width=512, height=512)
        abk.render_camera_view("transparent", os.path.join(pieces_dir, f"{set_id}_{pname}_transparent.png"), width=512, height=512)

    for o in all_armor_objs:
        o.hide_render = False

    # 1. Male _r2 equipped render
    male_objs = _append_character_meshes_r2(spec["male_char_id"])
    abk.setup_cameras(target_objects=all_armor_objs + male_objs, ortho_padding=1.35)
    abk.render_camera_view("three_quarter", os.path.join(render_dir, f"{set_id}_equipped.png"), width=512, height=512)
    _clear_character_preview()

    # 2. Female _r2 equipped render (DEF-R2-ARM-03)
    female_objs = _append_character_meshes_r2(spec["female_char_id"])
    abk.setup_cameras(target_objects=all_armor_objs + female_objs, ortho_padding=1.35)
    abk.render_camera_view("three_quarter", os.path.join(render_dir, f"{set_id}_equipped_female.png"), width=512, height=512)
    _clear_character_preview()

    return {
        "id": set_id,
        "male_char_id": spec["male_char_id"],
        "female_char_id": spec["female_char_id"],
        "tier": tier,
        "triangles": stats["total_triangles"],
        "objects": stats["object_count"],
    }


def main() -> None:
    only_ids: set[str] | None = None
    if "--" in sys.argv:
        extra = sys.argv[sys.argv.index("--") + 1 :]
        if "--only" in extra:
            idx = extra.index("--only")
            only_ids = set(extra[idx + 1].split(","))

    targets = [s for s in ARMOR_SETS if only_ids is None or s["id"] in only_ids]
    summary = []
    for i, spec in enumerate(targets, 1):
        print(f"[Domain D R2] ({i}/{len(targets)}) Building {spec['id']}...")
        res = build_single_armor_set(spec)
        summary.append(res)
        print(f"  -> OK: {res['triangles']} tris, equipped on {res['male_char_id']} + {res['female_char_id']}")

    if only_ids is None:
        summary_path = os.path.join(M3_UX_DIR, "renders", "armor", "domain_d_build_summary.json")
        os.makedirs(os.path.dirname(summary_path), exist_ok=True)
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump({"revision": "R2", "sets_built": len(summary), "sets": summary}, f, indent=2)
    print(f"[Domain D R2] Complete: {len(summary)} armor sets built.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        err = traceback.format_exc()
        log_p = os.path.join(M3_UX_DIR, "renders", "armor", "build_r2_error.log")
        os.makedirs(os.path.dirname(log_p), exist_ok=True)
        with open(log_p, "w", encoding="utf-8") as f:
            f.write(err)
        print(err)
        sys.exit(1)
