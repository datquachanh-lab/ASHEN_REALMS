"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R5.1 Full Roster (14 Chars + 5 Armor/Equipped)
========================================================================================
Expands the QA-approved (97/100) 16x16 Minecraft-style blocky face rework across
all 14 Race/Gender characters + exports standalone T1 & T7 armor .bbmodel files
(completing all 19 .bbmodel deliverables) and renders:
  - asset_workspace/m3_ux/r5_1/renders/r5_1_all14_daylight_sheet.png

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/r5_1/scripts/build_r5_1_all14.py
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any

import bpy

R51_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R51_DIR = os.path.dirname(R51_SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R51_DIR)
R5_SCRIPT_DIR = os.path.join(M3_UX_DIR, "r5", "scripts")

for p in (R5_SCRIPT_DIR, R51_SCRIPT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from export_r5_bbmodel import export_rigged_character_to_bbmodel
import build_r5_pilot_characters as r5c
import build_r5_armor_pilot as r5a
import build_r5_1_pilot as p6


# ---------------------------------------------------------------------------
# Remaining 8 Race/Gender 16x16 Blocky Minecraft Faces
# ---------------------------------------------------------------------------

def _face_high_elf_male(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#E8C4A4")
    skin_nose = r5c._hex("#CEA482")
    skin_jaw = r5c._hex("#B58966")
    hair_hi = r5c._hex("#FDE68A")
    hair_mid = r5c._hex("#EAB308")
    hair_lo = r5c._hex("#CA8A04")
    brow_col = r5c._hex("#926712")
    mouth_col = r5c._hex("#A87458")

    fg = p6.FaceGrid16(skin_base)
    fg.rect(0, 15, 15, 15, skin_jaw)
    # Blonde noble bangs + side locks
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(2, 0, 5, 1, hair_hi)
    fg.rect(10, 0, 13, 1, hair_hi)
    fg.rect(0, 3, 2, 3, hair_lo)
    fg.rect(13, 3, 15, 3, hair_lo)
    fg.rect(0, 3, 0, 13, hair_mid)
    fg.rect(15, 3, 15, 13, hair_mid)
    # 1-row brows
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    # Glowing emerald-green 3x2 MC eyes
    p6._paint_mc_eye(fg, 3, 7, True, r5c._hex("#ECFDF5"), r5c._hex("#10B981"), r5c._hex("#047857"))
    p6._paint_mc_eye(fg, 10, 7, False, r5c._hex("#ECFDF5"), r5c._hex("#10B981"), r5c._hex("#047857"))
    # Subtle 1-tone nose hint & 1-row mouth
    fg.rect(7, 10, 8, 10, skin_nose)
    fg.rect(6, 12, 9, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_high_elf_female(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#ECCBB0")
    skin_nose = r5c._hex("#D2AA8C")
    skin_jaw = r5c._hex("#B88E6E")
    hair_hi = r5c._hex("#FEF9C3")
    hair_mid = r5c._hex("#FDE68A")
    hair_lo = r5c._hex("#EAB308")
    brow_col = r5c._hex("#A16207")
    mouth_col = r5c._hex("#B57B64")

    fg = p6.FaceGrid16(skin_base)
    fg.rect(0, 15, 15, 15, skin_jaw)
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(3, 0, 6, 1, hair_hi)
    fg.rect(10, 0, 13, 1, hair_hi)
    fg.rect(0, 3, 2, 3, hair_lo)
    fg.rect(13, 3, 15, 3, hair_lo)
    fg.rect(0, 4, 1, 13, hair_mid)
    fg.rect(14, 4, 15, 13, hair_mid)
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    p6._paint_mc_eye(fg, 3, 7, True, r5c._hex("#FFFFFF"), r5c._hex("#D97706"), r5c._hex("#78350F"))
    p6._paint_mc_eye(fg, 10, 7, False, r5c._hex("#FFFFFF"), r5c._hex("#D97706"), r5c._hex("#78350F"))
    fg.rect(7, 10, 8, 10, skin_nose)
    fg.rect(7, 12, 8, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_dwarf_male(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#D69E76")
    skin_nose = r5c._hex("#BD825A")
    hair_hi = r5c._hex("#EA580C")
    hair_mid = r5c._hex("#B45309")
    hair_lo = r5c._hex("#7C2D12")
    brow_col = r5c._hex("#7C2D12")

    fg = p6.FaceGrid16(skin_base)
    # Ginger hair top + sideburns
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(2, 0, 6, 1, hair_hi)
    fg.rect(10, 0, 13, 1, hair_hi)
    fg.rect(0, 3, 1, 9, hair_lo)
    fg.rect(14, 3, 15, 9, hair_lo)
    # Full lower-face blocky beard
    fg.rect(0, 11, 15, 15, hair_mid)
    fg.rect(2, 12, 4, 14, hair_hi)
    fg.rect(11, 12, 13, 14, hair_hi)
    fg.rect(0, 14, 15, 15, hair_lo)
    # Brows & blue-steel eyes
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    p6._paint_mc_eye(fg, 3, 7, True, r5c._hex("#F8FAFC"), r5c._hex("#3B82F6"), r5c._hex("#1E3A8A"))
    p6._paint_mc_eye(fg, 10, 7, False, r5c._hex("#F8FAFC"), r5c._hex("#3B82F6"), r5c._hex("#1E3A8A"))
    fg.rect(7, 10, 8, 10, skin_nose)
    fg.rect(6, 12, 9, 12, r5c._hex("#7C2D12"))
    return fg.sample_32(lx, ly, w, h)


def _face_dwarf_female(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#E2AE88")
    skin_nose = r5c._hex("#C78F68")
    skin_jaw = r5c._hex("#AD7550")
    hair_hi = r5c._hex("#D97706")
    hair_mid = r5c._hex("#B45309")
    hair_lo = r5c._hex("#7C2D12")
    brow_col = r5c._hex("#7C2D12")
    mouth_col = r5c._hex("#9E5E48")

    fg = p6.FaceGrid16(skin_base)
    fg.rect(0, 15, 15, 15, skin_jaw)
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(2, 0, 6, 1, hair_hi)
    fg.rect(10, 0, 13, 1, hair_hi)
    fg.rect(0, 3, 2, 3, hair_lo)
    fg.rect(13, 3, 15, 3, hair_lo)
    fg.rect(0, 4, 1, 14, hair_mid)
    fg.rect(14, 4, 15, 14, hair_mid)
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    p6._paint_mc_eye(fg, 3, 7, True, r5c._hex("#FFFFFF"), r5c._hex("#2563EB"), r5c._hex("#1E3A8A"))
    p6._paint_mc_eye(fg, 10, 7, False, r5c._hex("#FFFFFF"), r5c._hex("#2563EB"), r5c._hex("#1E3A8A"))
    fg.rect(7, 10, 8, 10, skin_nose)
    fg.rect(7, 12, 8, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_drakari_female(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#E0A478")
    skin_nose = r5c._hex("#B87B50")
    skin_jaw = r5c._hex("#9C623B")
    scale_mid = r5c._hex("#B91C1C")
    scale_lo = r5c._hex("#7F1D1D")
    hair_hi = r5c._hex("#FDE047")
    hair_mid = r5c._hex("#F59E0B")
    hair_lo = r5c._hex("#D97706")
    mouth_col = r5c._hex("#9A4A35")

    fg = p6.FaceGrid16(skin_base)
    fg.rect(0, 15, 15, 15, skin_jaw)
    # Subtle crimson scale cheek/temple accent on right side
    fg.rect(12, 9, 14, 13, scale_mid)
    fg.rect(13, 12, 14, 14, scale_lo)
    # Fiery orange-gold hair bangs + long side locks
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(2, 0, 6, 1, hair_hi)
    fg.rect(10, 0, 13, 1, hair_hi)
    fg.rect(0, 3, 2, 3, hair_lo)
    fg.rect(13, 3, 15, 3, hair_lo)
    fg.rect(0, 4, 1, 14, hair_mid)
    fg.rect(14, 4, 15, 14, hair_mid)
    fg.rect(3, 5, 5, 5, r5c._hex("#7C2D12"))
    fg.rect(10, 5, 12, 5, r5c._hex("#7C2D12"))
    p6._paint_mc_eye(fg, 3, 7, True, r5c._hex("#FEF3C7"), r5c._hex("#D97706"), r5c._hex("#451A03"))
    p6._paint_mc_eye(fg, 10, 7, False, r5c._hex("#FEF08A"), r5c._hex("#DC2626"), r5c._hex("#7F1D1D"))
    fg.rect(7, 10, 8, 10, skin_nose)
    fg.rect(7, 12, 8, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_beastfolk_male(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#C98E63")
    skin_nose = r5c._hex("#9E623E")
    skin_jaw = r5c._hex("#854E2E")
    fur_hi = r5c._hex("#6B7280")
    fur_mid = r5c._hex("#4B5563")
    fur_lo = r5c._hex("#374151")
    brow_col = r5c._hex("#1F2937")
    mouth_col = r5c._hex("#6E3B23")

    fg = p6.FaceGrid16(skin_base)
    fg.rect(0, 15, 15, 15, skin_jaw)
    # Wolf-gray mane bangs & side fur
    fg.rect(0, 0, 15, 2, fur_mid)
    fg.rect(3, 0, 6, 1, fur_hi)
    fg.rect(10, 0, 12, 1, fur_hi)
    fg.rect(0, 3, 2, 3, fur_lo)
    fg.rect(13, 3, 15, 3, fur_lo)
    fg.rect(0, 3, 1, 9, fur_lo)
    fg.rect(14, 3, 15, 9, fur_lo)
    # Cheek war/fur markings
    fg.rect(2, 10, 3, 11, skin_nose)
    fg.rect(12, 10, 13, 11, skin_nose)
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    # Fierce amber-red 3x2 MC eyes
    p6._paint_mc_eye(fg, 3, 7, True, r5c._hex("#FEF3C7"), r5c._hex("#EF4444"), r5c._hex("#7F1D1D"))
    p6._paint_mc_eye(fg, 10, 7, False, r5c._hex("#FEF3C7"), r5c._hex("#EF4444"), r5c._hex("#7F1D1D"))
    fg.rect(7, 10, 8, 10, r5c._hex("#4B2E1E"))
    fg.rect(6, 12, 9, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_beastfolk_female(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    skin_base = r5c._hex("#DFAA84")
    skin_nose = r5c._hex("#C48A64")
    skin_jaw = r5c._hex("#A8704C")
    hair_hi = r5c._hex("#FB923C")
    hair_mid = r5c._hex("#EA580C")
    hair_lo = r5c._hex("#9A3412")
    brow_col = r5c._hex("#7C2D12")
    mouth_col = r5c._hex("#9E5E48")

    fg = p6.FaceGrid16(skin_base)
    fg.rect(0, 15, 15, 15, skin_jaw)
    # Fox-orange bangs + side locks
    fg.rect(0, 0, 15, 2, hair_mid)
    fg.rect(2, 0, 5, 1, hair_hi)
    fg.rect(10, 0, 13, 1, hair_hi)
    fg.rect(0, 3, 2, 3, hair_lo)
    fg.rect(13, 3, 15, 3, hair_lo)
    fg.rect(0, 4, 1, 13, hair_mid)
    fg.rect(14, 4, 15, 13, hair_mid)
    fg.rect(3, 5, 5, 5, brow_col)
    fg.rect(10, 5, 12, 5, brow_col)
    p6._paint_mc_eye(fg, 3, 7, True, r5c._hex("#FFFFFF"), r5c._hex("#F59E0B"), r5c._hex("#78350F"))
    p6._paint_mc_eye(fg, 10, 7, False, r5c._hex("#FFFFFF"), r5c._hex("#F59E0B"), r5c._hex("#78350F"))
    fg.rect(7, 10, 8, 10, skin_nose)
    fg.rect(7, 12, 8, 12, mouth_col)
    return fg.sample_32(lx, ly, w, h)


def _face_umbrakin_male(lx: int, ly: int, w: int, h: int) -> tuple[int, int, int]:
    """Umbrakin Male: obsidian void-plated helm/face with glowing amethyst eyes."""
    plate_hi = r5c._hex("#2E2347")
    plate_mid = r5c._hex("#1A122B")
    plate_lo = r5c._hex("#0D0817")
    rune_col = r5c._hex("#9333EA")

    fg = p6.FaceGrid16(plate_mid)
    fg.rect(0, 0, 15, 2, plate_lo)
    fg.rect(0, 14, 15, 15, plate_lo)
    fg.rect(7, 2, 8, 4, rune_col)
    fg.rect(3, 5, 5, 5, plate_hi)
    fg.rect(10, 5, 12, 5, plate_hi)
    # Glowing void-purple 3x2 MC eyes
    p6._paint_mc_eye(fg, 3, 7, True, r5c._hex("#F3E8FF"), r5c._hex("#C026D3"), r5c._hex("#6B21A8"))
    p6._paint_mc_eye(fg, 10, 7, False, r5c._hex("#F3E8FF"), r5c._hex("#C026D3"), r5c._hex("#6B21A8"))
    # Dark helm breather slit (minimal 1-row)
    fg.rect(6, 12, 9, 12, plate_lo)
    return fg.sample_32(lx, ly, w, h)


# ---------------------------------------------------------------------------
# Full 14 Roster Specs (Pilot 6 + Remaining 8)
# ---------------------------------------------------------------------------

REMAINING8_SPECS: list[dict[str, Any]] = [
    {
        "id": "high_elf_male",
        "label": "High Elf Male",
        "slim": False,
        "face_fn": _face_high_elf_male,
        "skin": ("#E8C4A4", "#CEA482", "#B58966"),
        "hair": ("#FDE68A", "#EAB308", "#CA8A04"),
        "primary": ("#EAB308", "#CA8A04", "#854D0E"),
        "secondary": ("#10B981", "#059669", "#047857"),
        "trim": ("#FDE047", "#D4A024", "#926712"),
        "boots": ("#CA8A04", "#854D0E", "#422006"),
        "legs": ("#059669", "#047857", "#064E3B"),
        "cape": ("#0D9488", "#0F766E", "#115E59"),
        "chest_style": "seraphim_bronze",
        "has_cloak": True,
        "has_wings": False,
        "has_halo": False,
        "has_crown": False,
        "has_hood": False,
        "has_elf_ears": True,
        "has_circlet": True,
    },
    {
        "id": "high_elf_female",
        "label": "High Elf Female",
        "slim": True,
        "face_fn": _face_high_elf_female,
        "skin": ("#ECCBB0", "#D2AA8C", "#B88E6E"),
        "hair": ("#FEF9C3", "#FDE68A", "#EAB308"),
        "primary": ("#FAF7F0", "#E5DEC9", "#C7BCA1"),
        "secondary": ("#10B981", "#059669", "#047857"),
        "trim": ("#FDE047", "#D4A024", "#926712"),
        "boots": ("#EAB308", "#CA8A04", "#854D0E"),
        "legs": ("#F3EAD8", "#D6CBB4", "#B3A68B"),
        "cape": ("#0D9488", "#0F766E", "#115E59"),
        "chest_style": "seraphim_bronze",
        "has_cloak": True,
        "has_wings": False,
        "has_halo": False,
        "has_crown": False,
        "has_hood": False,
        "has_elf_ears": True,
        "has_circlet": True,
    },
    {
        "id": "dwarf_male",
        "label": "Dwarf Male",
        "slim": False,
        "face_fn": _face_dwarf_male,
        "skin": ("#D69E76", "#BD825A", "#9E6642"),
        "hair": ("#EA580C", "#B45309", "#7C2D12"),
        "primary": ("#1E40AF", "#1E3A8A", "#172554"),
        "secondary": ("#94A3B8", "#64748B", "#475569"),
        "trim": ("#FACC15", "#CA8A04", "#854D0E"),
        "boots": ("#451A03", "#291002", "#170901"),
        "legs": ("#1E293B", "#0F172A", "#020617"),
        "cape": ("#1D4ED8", "#1E3A8A", "#172554"),
        "chest_style": "human_surcoat",
        "has_cloak": True,
        "has_wings": False,
        "has_halo": False,
        "has_crown": False,
        "has_hood": False,
        "has_beard": True,
    },
    {
        "id": "dwarf_female",
        "label": "Dwarf Female",
        "slim": True,
        "face_fn": _face_dwarf_female,
        "skin": ("#E2AE88", "#C78F68", "#AD7550"),
        "hair": ("#D97706", "#B45309", "#7C2D12"),
        "primary": ("#1E40AF", "#1E3A8A", "#172554"),
        "secondary": ("#94A3B8", "#64748B", "#475569"),
        "trim": ("#FACC15", "#CA8A04", "#854D0E"),
        "boots": ("#451A03", "#291002", "#170901"),
        "legs": ("#1E293B", "#0F172A", "#020617"),
        "cape": ("#1D4ED8", "#1E3A8A", "#172554"),
        "chest_style": "human_surcoat",
        "has_cloak": True,
        "has_wings": False,
        "has_halo": False,
        "has_crown": False,
        "has_hood": False,
        "has_braids": True,
    },
    {
        "id": "drakari_female",
        "label": "Drakari Female",
        "slim": True,
        "face_fn": _face_drakari_female,
        "skin": ("#E0A478", "#B87B50", "#9C623B"),
        "hair": ("#FDE047", "#F59E0B", "#D97706"),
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
        "has_drakari": True,
        "has_two_horns": True,
    },
    {
        "id": "beastfolk_male",
        "label": "Beastfolk Male",
        "slim": False,
        "face_fn": _face_beastfolk_male,
        "skin": ("#C98E63", "#9E623E", "#854E2E"),
        "hair": ("#6B7280", "#4B5563", "#374151"),
        "primary": ("#78350F", "#57260B", "#3B1806"),
        "secondary": ("#D6D3D1", "#A8A29E", "#78716C"),
        "trim": ("#94A3B8", "#64748B", "#475569"),
        "boots": ("#57260B", "#3B1806", "#1C0B02"),
        "legs": ("#374151", "#1F2937", "#111827"),
        "cape": ("#4B5563", "#374151", "#1F2937"),
        "chest_style": "human_surcoat",
        "has_cloak": False,
        "has_wings": False,
        "has_halo": False,
        "has_crown": False,
        "has_hood": False,
        "has_beast_ears": True,
        "has_beast_tail": True,
    },
    {
        "id": "beastfolk_female",
        "label": "Beastfolk Female",
        "slim": True,
        "face_fn": _face_beastfolk_female,
        "skin": ("#DFAA84", "#C48A64", "#A8704C"),
        "hair": ("#FB923C", "#EA580C", "#9A3412"),
        "primary": ("#7C2D12", "#5C1F0C", "#3B1206"),
        "secondary": ("#E7E5E4", "#D6D3D1", "#A8A29E"),
        "trim": ("#F59E0B", "#D97706", "#92400E"),
        "boots": ("#5C1F0C", "#3B1206", "#1F0802"),
        "legs": ("#44403C", "#292524", "#1C1917"),
        "cape": ("#EA580C", "#9A3412", "#7C2D12"),
        "chest_style": "human_surcoat",
        "has_cloak": False,
        "has_wings": False,
        "has_halo": False,
        "has_crown": False,
        "has_hood": False,
        "has_beast_ears": True,
        "has_beast_tail": True,
    },
    {
        "id": "umbrakin_male",
        "label": "Umbrakin Male",
        "slim": False,
        "face_fn": _face_umbrakin_male,
        "skin": ("#2E2347", "#1A122B", "#0D0817"),
        "hair": ("#1A122B", "#0D0817", "#05030A"),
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
        "has_crown": False,
        "has_hood": False,
        "has_two_horns": True,
    },
]


def build_extra_geometry(
    sc: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    spec: dict[str, Any],
    mat: bpy.types.Material,
) -> list[bpy.types.Object]:
    parts = p6.build_r51_geometry(sc, arm_obj, spec, mat)
    cid = spec["id"]

    def add(bone: str, name: str, fp: tuple[float, float, float], tp: tuple[float, float, float],
            duv: tuple[int, int, int, int]):
        parts.append(r5c.add_cuboid_to_bone(sc, arm_obj, bone, f"{cid}_{name}", fp, tp, mat, {}, duv))

    if spec.get("has_elf_ears"):
        add("head", "elf_ear_l", (4.0, -0.8, 26.8), (6.5, 0.8, 28.6), r5c.UV_SKIN)
        add("head", "elf_ear_r", (-6.5, -0.8, 26.8), (-4.0, 0.8, 28.6), r5c.UV_SKIN)

    if spec.get("has_circlet"):
        add("head", "circlet_band", (-4.4, -4.5, 31.2), (4.4, 4.5, 32.4), r5c.UV_TRIM)
        add("head", "circlet_gem", (-0.8, -4.7, 31.5), (0.8, -4.2, 33.2), r5c.UV_SECONDARY)

    if spec.get("has_beard"):
        add("head", "beard_main", (-3.5, -4.8, 20.8), (3.5, -2.8, 24.8), r5c.UV_HAIR)
        add("head", "beard_braid_l", (1.2, -5.0, 18.2), (3.0, -3.2, 21.2), r5c.UV_HAIR)
        add("head", "beard_braid_r", (-3.0, -5.0, 18.2), (-1.2, -3.2, 21.2), r5c.UV_HAIR)

    if spec.get("has_braids"):
        add("head", "hair_braid_l", (3.2, -3.2, 18.5), (4.8, -1.2, 27.5), r5c.UV_HAIR)
        add("head", "hair_braid_r", (-4.8, -3.2, 18.5), (-3.2, -1.2, 27.5), r5c.UV_HAIR)

    if spec.get("has_two_horns"):
        horn_uv = r5c.UV_SECONDARY if "drakari" in cid else r5c.UV_DARK_CORE
        add("horn_l", "horn_l_base", (2.8, -1.2, 31.5), (4.6, 1.0, 34.5), horn_uv)
        add("horn_l", "horn_l_tip", (3.2, -0.4, 34.2), (4.5, 1.8, 37.0), horn_uv)
        add("horn_r", "horn_r_base", (-4.6, -1.2, 31.5), (-2.8, 1.0, 34.5), horn_uv)
        add("horn_r", "horn_r_tip", (-4.5, -0.4, 34.2), (-3.2, 1.8, 37.0), horn_uv)

    if spec.get("has_beast_ears"):
        add("head", "beast_ear_l", (2.0, -1.2, 32.0), (4.2, 1.2, 35.2), r5c.UV_HAIR)
        add("head", "beast_ear_r", (-4.2, -1.2, 32.0), (-2.0, 1.2, 35.2), r5c.UV_HAIR)

    if spec.get("has_beast_tail"):
        add("hip", "beast_tail_base", (-1.5, 2.0, 10.5), (1.5, 5.5, 13.5), r5c.UV_HAIR)
        add("hip", "beast_tail_tip", (-1.3, 5.2, 9.0), (1.3, 9.2, 12.2), r5c.UV_SECONDARY)

    return parts


def main():
    # 1. Build remaining 8 characters (.png, .blend, .bbmodel)
    summary_rem: list[dict[str, Any]] = []
    for spec in REMAINING8_SPECS:
        cid = spec["id"]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.fps = p6.FPS

        tex_path = os.path.join(p6.DIR_TEX_CHAR, f"{cid}_128.png")
        blend_path = os.path.join(p6.DIR_BLEND_CHAR, f"{cid}_r51_rigged.blend")
        bb_path = os.path.join(p6.DIR_BB_CHAR, f"{cid}.bbmodel")

        _, mat = p6.build_r51_texture(spec, tex_path)
        arm_obj = r5c.create_rig_armature(sc, cid, spec["slim"])
        parts = build_extra_geometry(sc, arm_obj, spec, mat)
        p6.author_r51_animations(arm_obj, cid)

        cam_obj, _ = p6.setup_daylight_studio_scene(sc)
        bpy.ops.wm.save_as_mainfile(filepath=blend_path)

        bb_doc = export_rigged_character_to_bbmodel(arm_obj, bb_path, tex_path, cid, p6.TEX_W, p6.TEX_H, p6.FPS)

        # Render Face, Front, 3/4, Side in bright daylight
        r5c._reset_pose(arm_obj)
        arm_obj.animation_data.action = None
        bpy.context.view_layer.update()

        views = [
            ("face",  (0.0, -1.65, 1.78), (0.0, 0.0, 1.74), 52.0),
            ("front", (0.0, -3.8, 1.15),  (0.0, 0.0, 1.08), 45.0),
            ("3q",    (-2.9, -2.9, 1.55), (0.0, 0.0, 1.05), 45.0),
            ("side",  (-3.8, 0.0, 1.15),  (0.0, 0.0, 1.08), 45.0),
        ]
        for vname, cloc, ctgt, lens in views:
            cam_obj.data.lens = lens
            r5c.point_camera(cam_obj, cloc, ctgt)
            out_p = os.path.join(p6.DIR_TMP, f"{cid}_{vname}.png")
            r5c.render_image(sc, out_p, 384, 384)

        summary_rem.append({
            "id": cid,
            "slim": spec["slim"],
            "bbmodel": bb_path,
            "bb_elements": len(bb_doc["elements"]),
            "bb_animations": len(bb_doc["animations"]),
        })

    # 2. Export Standalone T1 & T7 Armor .bbmodel (completing 5 armor/equipped = 19 total)
    t1_tex_path = os.path.join(p6.DIR_TEX_ARMOR, "human_vanguard_t1_armor_128.png")
    t7_tex_path = os.path.join(p6.DIR_TEX_ARMOR, "human_vanguard_t7_armor_128.png")
    standalone_armor: list[dict[str, Any]] = []
    for tier, tex_path in (("t1", t1_tex_path), ("t7", t7_tex_path)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.fps = p6.FPS
        p6.setup_daylight_studio_scene(sc)

        img = r5a._paint_armor_texture(tier, tex_path)
        mat = r5a._create_pixel_material(f"Vanguard_{tier}_Mat", img)

        arm_id = f"human_vanguard_{tier}"
        arm_obj = r5c.create_rig_armature(sc, arm_id, slim=False)
        r5a.ensure_armor_bones(arm_obj, slim=False)
        r5a.build_vanguard_armor_geometry(sc, arm_obj, tier=tier, slim=False, mat=mat, prefix="armor")
        p6.author_r51_animations(arm_obj, arm_id)

        blend_out = os.path.join(p6.DIR_BLEND_ARMOR, f"human_vanguard_{tier}_r51_rigged.blend")
        bpy.ops.wm.save_as_mainfile(filepath=blend_out)

        bb_out = os.path.join(p6.DIR_BB_ARMOR, f"human_vanguard_{tier}_armor.bbmodel")
        doc = export_rigged_character_to_bbmodel(arm_obj, bb_out, tex_path, f"human_vanguard_{tier}_armor", 128, 128, p6.FPS)
        standalone_armor.append({
            "id": f"human_vanguard_{tier}_armor",
            "bbmodel": bb_out,
            "bb_elements": len(doc["elements"]),
            "bb_animations": len(doc["animations"]),
        })

    # 3. Stitch All-14 Daylight Roster Sheet (14 rows x 4 cols: Face, Front, 3/4, Side)
    all14_order = [
        "human_male", "human_female",
        "high_elf_male", "high_elf_female",
        "dwarf_male", "dwarf_female",
        "drakari_male", "drakari_female",
        "beastfolk_male", "beastfolk_female",
        "umbrakin_male", "umbrakin_female",
        "seraphim_male", "seraphim_female",
    ]
    roster_grid: list[list[str]] = []
    for cid in all14_order:
        roster_grid.append([
            os.path.join(p6.DIR_TMP, f"{cid}_face.png"),
            os.path.join(p6.DIR_TMP, f"{cid}_front.png"),
            os.path.join(p6.DIR_TMP, f"{cid}_3q.png"),
            os.path.join(p6.DIR_TMP, f"{cid}_side.png"),
        ])

    all14_sheet = os.path.join(p6.DIR_RENDERS, "r5_1_all14_daylight_sheet.png")
    r5c.stitch_grid_png(roster_grid, all14_sheet, 384, 384)

    manifest_path = os.path.join(p6.DIR_MANIFESTS, "R5_1_ALL19_BUILD_MANIFEST.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({
            "remaining_8": summary_rem,
            "standalone_armor": standalone_armor,
            "all14_daylight_sheet": all14_sheet,
            "total_bbmodel_expected": 19,
        }, f, indent=2)


if __name__ == "__main__":
    import traceback
    log_p = os.path.join(R51_SCRIPT_DIR, "run_all14_log.txt")
    try:
        with open(log_p, "w", encoding="utf-8") as lf:
            lf.write("R5.1 all14 build started\n")
        main()
        with open(log_p, "a", encoding="utf-8") as lf:
            lf.write("R5.1 all14 build COMPLETE\n")
    except Exception:
        with open(log_p, "a", encoding="utf-8") as lf:
            lf.write(traceback.format_exc())
        raise
