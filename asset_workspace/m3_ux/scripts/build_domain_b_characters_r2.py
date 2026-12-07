"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 Domain B Character Builder (R2)
===========================================================================
Fixes DEF-R2-CHR-01 (orthogonal box UV projection & clean pixel hair/pelt
textures with zero 45-degree diagonal stretching) and DEF-R2-CHR-02
(VREF-UI-MAIN-faithful racial headgear, layered feathered Seraphim wings,
Beastfolk wolf-pelt hood + pointed ears + bone pauldrons, Umbrakin spiked
obsidian crown + white bangs + tattered cape, Drakari swept dragon horns +
long segmented tail, and Dwarf female clasped twin braids).

Preserves _r1.blend and outputs _r2.blend + updated renders & _stats.json.

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/scripts/build_domain_b_characters_r2.py
"""

from __future__ import annotations

import os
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
UV_FACE = (0, 0, 16, 16)
UV_SKIN = (16, 0, 32, 16)
UV_HAIR = (32, 0, 48, 16)
UV_PRIMARY = (48, 0, 64, 16)

UV_CHEST = (0, 16, 16, 32)
UV_SECONDARY = (16, 16, 32, 32)
UV_TRIM = (32, 16, 48, 32)
UV_BOOTS = (48, 16, 64, 32)

UV_CAPE = (0, 32, 16, 48)
UV_LEGS = (16, 32, 32, 48)
UV_ATTACH_1 = (32, 32, 48, 48)
UV_ATTACH_2 = (48, 32, 64, 48)

UV_ACCENT = (0, 48, 16, 64)
UV_HAIR_DARK = (16, 48, 32, 64)
UV_BACK_PLATE = (32, 48, 48, 64)
UV_DARK_CORE = (48, 48, 64, 64)


def hex_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
        float(alpha),
    )


def _shade_pattern(lx: int, ly: int, palette: tuple[str, ...]) -> str:
    """Crisp orthogonal Minecraft pixel-art shading across a 16x16 tile."""
    edge = (lx == 0 or ly == 0 or lx == 15 or ly == 15)
    if edge:
        return palette[-1]
    if (lx == 1 or ly == 1) and (lx % 2 == 0 or ly % 2 == 0):
        return palette[min(2, len(palette) - 1)]
    if (lx in (4, 5, 10) and ly in (3, 4)) or (lx in (2, 3) and ly in (2, 3)):
        return palette[0]
    return palette[1]


def _draw_hair_tile(lx: int, ly: int, hair: tuple[str, ...], dark: bool = False) -> str:
    """Orthogonal vertical-strand Minecraft hair texture (zero diagonal striping)."""
    hi = hair[0]
    mid = hair[1]
    lo = hair[-1]
    if dark:
        if lx % 4 == 0 and ly % 5 != 0:
            return mid
        if lx % 4 == 2 and ly % 4 == 0:
            return lo
        return lo if (lx % 2 == 1 and ly % 6 == 0) else mid
    if lx % 4 == 0 and ly % 6 != 5:
        return hi
    if lx % 4 == 2 and ly % 5 == 2:
        return lo
    return mid


def _draw_face_tile(
    lx: int,
    ly: int,
    skin: tuple[str, ...],
    hair: tuple[str, ...],
    eye_color: str,
    brow_color: str,
    sclera: str = "#F8FAFC",
    mouth_color: str = "#8C5843",
    bangs_rows: int = 3,
    half_dragon: bool = False,
    dragon_scale: tuple[str, ...] | None = None,
    hooded_shadow: bool = False,
    rosy_cheeks: bool = False,
    helm_visor: bool = False,
) -> str:
    if ly < bangs_rows:
        if ly == bangs_rows - 1 and lx in (3, 4, 11, 12):
            return hair[1]
        return _draw_hair_tile(lx, ly, hair, dark=False)
    if ly == bangs_rows and (lx < 2 or lx > 13):
        return hair[1]

    if hooded_shadow:
        if ly in (6, 7) and lx in (4, 5, 10, 11):
            return eye_color
        return skin[-1] if ly < 9 else skin[2]

    if helm_visor:
        if ly in (7, 8) and lx in (3, 4, 5, 10, 11, 12):
            return eye_color
        if ly < 5 or lx < 2 or lx > 13 or ly > 13:
            return hair[0] if lx % 2 == 0 else hair[1]
        return skin[1] if lx % 2 == 0 else skin[2]

    if half_dragon and dragon_scale and lx >= 9:
        if ly in (7, 8) and lx in (10, 11):
            return eye_color
        if ly == 6 and lx in (10, 11, 12):
            return dragon_scale[0]
        return dragon_scale[1] if lx % 2 == 0 else dragon_scale[2]

    if ly in (7, 8):
        if lx in (3, 12):
            return sclera
        if lx in (4, 5, 10, 11):
            return eye_color

    if ly == 5 and lx in (3, 4, 5, 10, 11, 12):
        return brow_color

    if rosy_cheeks and ly in (10, 11) and lx in (2, 3, 12, 13):
        return "#E07A68"

    if ly == 10 and lx in (7, 8):
        return skin[2]
    if ly == 12 and lx in (6, 7, 8, 9):
        return mouth_color

    return skin[0] if (lx in (6, 7, 8, 9) and ly in (3, 4, 9)) else skin[1]


def _draw_chest_tile(
    lx: int,
    ly: int,
    primary: tuple[str, ...],
    secondary: tuple[str, ...],
    trim: tuple[str, ...],
    skin: tuple[str, ...],
    accent: tuple[str, ...],
    style: str = "tunic_plate",
) -> str:
    if ly in (12, 13, 14):
        if lx in (6, 7, 8, 9):
            return trim[0] if ly == 13 else trim[1]
        return "#3B261B" if ly == 13 else "#24160E"

    if style == "feral_chest":
        if ly in (5, 6, 7) and lx in (6, 7, 8, 9):
            return accent[0] if lx % 2 == 0 else accent[1]
        if abs(lx - ly) <= 1 or abs((15 - lx) - ly) <= 1:
            return secondary[1]
        return skin[1] if lx % 2 == 0 else skin[2]

    if style == "feral_top":
        if ly < 4:
            return skin[1]
        if ly in (4, 5, 6, 7, 8):
            if lx in (6, 7, 8, 9) and ly in (5, 6):
                return accent[0]
            return primary[1] if lx % 2 == 0 else primary[2]
        return skin[1] if ly < 12 else primary[2]

    if ly < 3 and lx in (6, 7, 8, 9):
        return skin[1] if ly < 2 else trim[0]
    if lx in (7, 8) and ly in (4, 5, 6, 7, 8, 9):
        return accent[0] if ly in (5, 6) else trim[0]
    if ly in (3, 4) or lx in (1, 14):
        return trim[1] if lx in (1, 14) else secondary[1]
    return _shade_pattern(lx, ly, primary)


def create_character_atlas(out_path: str, spec: dict[str, Any]) -> None:
    pal = spec["palette"]

    def pixel_fn(x: int, y: int, w: int, h: int) -> tuple[float, float, float, float]:
        top_y = (h - 1) - y
        tx, ty = x // 16, top_y // 16
        lx, ly = x % 16, top_y % 16

        if (tx, ty) == (0, 0):
            hx = _draw_face_tile(
                lx, ly,
                skin=pal["skin"],
                hair=pal["hair"],
                eye_color=pal["eye"],
                brow_color=pal.get("brow", pal["hair"][1]),
                sclera=pal.get("sclera", "#F8FAFC"),
                mouth_color=pal.get("mouth", "#8C5843"),
                bangs_rows=spec.get("bangs_rows", 3),
                half_dragon=spec.get("half_dragon", False),
                dragon_scale=pal.get("attach_1"),
                hooded_shadow=spec.get("hooded_shadow", False),
                rosy_cheeks=spec.get("rosy_cheeks", False),
                helm_visor=spec.get("helm_visor", False),
            )
        elif (tx, ty) == (1, 0):
            hx = _shade_pattern(lx, ly, pal["skin"])
        elif (tx, ty) == (2, 0):
            hx = _draw_hair_tile(lx, ly, pal["hair"], dark=False)
        elif (tx, ty) == (3, 0):
            hx = _shade_pattern(lx, ly, pal["primary"])
        elif (tx, ty) == (0, 1):
            hx = _draw_chest_tile(
                lx, ly,
                primary=pal["primary"],
                secondary=pal["secondary"],
                trim=pal["trim"],
                skin=pal["skin"],
                accent=pal["accent"],
                style=spec.get("chest_style", "tunic_plate"),
            )
        elif (tx, ty) == (1, 1):
            hx = _shade_pattern(lx, ly, pal["secondary"])
        elif (tx, ty) == (2, 1):
            hx = _shade_pattern(lx, ly, pal["trim"])
        elif (tx, ty) == (3, 1):
            hx = _shade_pattern(lx, ly, pal["boots"])
        elif (tx, ty) == (0, 2):
            hx = _shade_pattern(lx, ly, pal["cape"])
        elif (tx, ty) == (1, 2):
            hx = _shade_pattern(lx, ly, pal["legs"])
        elif (tx, ty) == (2, 2):
            hx = _shade_pattern(lx, ly, pal["attach_1"])
        elif (tx, ty) == (3, 2):
            hx = _shade_pattern(lx, ly, pal["attach_2"])
        elif (tx, ty) == (0, 3):
            hx = _shade_pattern(lx, ly, pal["accent"])
        elif (tx, ty) == (1, 3):
            hx = _draw_hair_tile(lx, ly, pal["hair"], dark=True)
        elif (tx, ty) == (2, 3):
            hx = _shade_pattern(lx, ly, pal.get("back_plate", pal["primary"]))
        else:
            hx = _shade_pattern(lx, ly, pal.get("dark_core", ("#27272A", "#18181B", "#09090B")))
        return hex_rgba(hx, 1.0)

    abk.create_solid_pixel_png(out_path, TEX_W, TEX_H, pixel_fn, image_name=spec["id"])


# ---------------------------------------------------------------------------
# Modular Character Geometry Builders
# ---------------------------------------------------------------------------

def _head_faces(hair_top: bool = True, hair_back: bool = True, hair_sides: bool = True) -> dict[str, tuple[int, int, int, int]]:
    return {
        "north": UV_FACE,
        "south": UV_HAIR_DARK if hair_back else UV_SKIN,
        "east": UV_HAIR if hair_sides else UV_SKIN,
        "west": UV_HAIR if hair_sides else UV_SKIN,
        "up": UV_HAIR if hair_top else UV_SKIN,
        "down": UV_SKIN,
    }


def _make_base_body(spec: dict[str, Any], mat: bpy.types.Material) -> list[bpy.types.Object]:
    objs: list[bpy.types.Object] = []
    leg_h = spec.get("leg_h", 12.0)
    torso_h = spec.get("torso_h", 12.0)
    arm_w = 3.0 if spec.get("slim_arms", False) else 4.0
    torso_w = spec.get("torso_w", 8.0)

    z_hip = leg_h
    z_shoulder = leg_h + torso_h
    z_head_top = z_shoulder + 8.0

    # Head (8x8x8) - full 16x16 face/skin/hair tiles
    head_cuboids = [
        {
            "from_px": (-4.0, -4.0, z_shoulder),
            "to_px": (4.0, 4.0, z_head_top),
            "faces_uv": _head_faces(
                hair_top=not spec.get("hooded_shadow", False),
                hair_back=not spec.get("hooded_shadow", False),
                hair_sides=not spec.get("hooded_shadow", False),
            ),
        }
    ]
    objs.append(abk.build_voxel_batch(
        "Head", head_cuboids, origin_px=(0.0, 0.0, z_shoulder),
        material=mat, collection="Voxel_Base", grid_step_px=0.5, tex_size=(TEX_W, TEX_H),
        box_uv=False,
    ))

    hw = torso_w * 0.5
    torso_cuboids = [
        {
            "from_px": (-hw, -2.0, z_hip),
            "to_px": (hw, 2.0, z_shoulder),
            "faces_uv": {
                "north": UV_CHEST,
                "south": UV_BACK_PLATE,
                "east": UV_PRIMARY,
                "west": UV_PRIMARY,
                "up": UV_PRIMARY,
                "down": UV_DARK_CORE,
            },
        }
    ]
    objs.append(abk.build_voxel_batch(
        "Torso", torso_cuboids, origin_px=(0.0, 0.0, z_hip),
        material=mat, collection="Voxel_Base", grid_step_px=0.5, tex_size=(TEX_W, TEX_H),
        box_uv=False,
    ))

    arm_uv = UV_SKIN if spec.get("bare_arms", False) else UV_PRIMARY
    arm_faces = {
        "north": arm_uv, "south": arm_uv, "east": arm_uv, "west": arm_uv,
        "up": UV_SECONDARY, "down": UV_SKIN,
    }
    objs.append(abk.build_voxel_batch(
        "Arm_L",
        [{"from_px": (hw, -2.0, z_hip), "to_px": (hw + arm_w, 2.0, z_shoulder), "faces_uv": arm_faces}],
        origin_px=(hw, 0.0, z_shoulder - 2.0),
        material=mat, collection="Voxel_Base", grid_step_px=0.5, tex_size=(TEX_W, TEX_H),
        box_uv=True,
    ))

    r_arm_uv = UV_ATTACH_1 if spec.get("dragon_right_arm", False) else arm_uv
    r_arm_faces = {
        "north": r_arm_uv, "south": r_arm_uv, "east": r_arm_uv, "west": r_arm_uv,
        "up": UV_ATTACH_1 if spec.get("dragon_right_arm", False) else UV_SECONDARY,
        "down": UV_ATTACH_1 if spec.get("dragon_right_arm", False) else UV_SKIN,
    }
    objs.append(abk.build_voxel_batch(
        "Arm_R",
        [{"from_px": (-hw - arm_w, -2.0, z_hip), "to_px": (-hw, 2.0, z_shoulder), "faces_uv": r_arm_faces}],
        origin_px=(-hw, 0.0, z_shoulder - 2.0),
        material=mat, collection="Voxel_Base", grid_step_px=0.5, tex_size=(TEX_W, TEX_H),
        box_uv=True,
    ))

    leg_faces = {
        "north": UV_LEGS, "south": UV_LEGS, "east": UV_LEGS, "west": UV_LEGS,
        "up": UV_DARK_CORE, "down": UV_BOOTS,
    }
    objs.append(abk.build_voxel_batch(
        "Leg_L",
        [{"from_px": (0.0, -2.0, 0.0), "to_px": (hw, 2.0, z_hip), "faces_uv": leg_faces}],
        origin_px=(hw * 0.5, 0.0, z_hip),
        material=mat, collection="Voxel_Base", grid_step_px=0.5, tex_size=(TEX_W, TEX_H),
        box_uv=True,
    ))
    objs.append(abk.build_voxel_batch(
        "Leg_R",
        [{"from_px": (-hw, -2.0, 0.0), "to_px": (0.0, 2.0, z_hip), "faces_uv": leg_faces}],
        origin_px=(-hw * 0.5, 0.0, z_hip),
        material=mat, collection="Voxel_Base", grid_step_px=0.5, tex_size=(TEX_W, TEX_H),
        box_uv=True,
    ))

    return objs


def _make_trim_layers(spec: dict[str, Any], mat: bpy.types.Material) -> list[bpy.types.Object]:
    """Build outer hair, hoods, crowns, pauldrons, armor trim, boots, tunic/skirt, and cape in Voxel_Trim."""
    objs: list[bpy.types.Object] = []
    leg_h = spec.get("leg_h", 12.0)
    torso_h = spec.get("torso_h", 12.0)
    arm_w = 3.0 if spec.get("slim_arms", False) else 4.0
    torso_w = spec.get("torso_w", 8.0)
    hw = torso_w * 0.5
    z_hip = leg_h
    z_shoulder = leg_h + torso_h
    z_head_top = z_shoulder + 8.0

    # 1. Hair / Hood / Helm Crown layer (box_uv=True for crisp 1:1 orthogonal pixels)
    hair_cuboids: list[dict[str, Any]] = []
    hair_style = spec.get("hair_style", "short")
    if hair_style == "short":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 2.0), "to_px": (4.5, 4.5, z_head_top + 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 2.0, z_shoulder), "to_px": (4.5, 4.5, z_head_top - 2.0), "uv_rect": UV_HAIR_DARK},
        ])
    elif hair_style == "ponytail":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 2.0), "to_px": (4.5, 4.5, z_head_top + 0.5), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, -1.0, z_shoulder - 3.0), "to_px": (4.5, 4.5, z_head_top - 2.0), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-2.0, 4.5, z_shoulder - 5.0), "to_px": (2.0, 6.5, z_head_top - 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-1.5, 4.25, z_head_top - 2.0), "to_px": (1.5, 5.5, z_head_top - 1.0), "uv_rect": UV_TRIM},
        ])
    elif hair_style == "long_noble":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 0.5), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 2.0, z_shoulder - 5.0), "to_px": (4.5, 4.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-4.5, -3.5, z_shoulder - 3.0), "to_px": (-3.5, 2.0, z_head_top - 1.5), "uv_rect": UV_HAIR},
            {"from_px": (3.5, -3.5, z_shoulder - 3.0), "to_px": (4.5, 2.0, z_head_top - 1.5), "uv_rect": UV_HAIR},
        ])
    elif hair_style == "dwarf_beard":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 0.5), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 2.0, z_shoulder), "to_px": (4.5, 4.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-3.5, -5.0, z_shoulder - 1.0), "to_px": (3.5, -3.5, z_shoulder + 2.5), "uv_rect": UV_HAIR},
            {"from_px": (-2.5, -5.25, z_shoulder - 4.0), "to_px": (2.5, -3.5, z_shoulder - 1.0), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-1.5, -5.0, z_shoulder - 6.0), "to_px": (1.5, -3.5, z_shoulder - 4.0), "uv_rect": UV_HAIR},
        ])
    elif hair_style == "dwarf_braids":
        # Full ginger crown + parted bangs + clasped twin braids (VREF Dwarf-Female.webp)
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.75), "to_px": (4.5, 4.5, z_head_top + 0.75), "uv_rect": UV_HAIR},
            {"from_px": (-3.0, -4.75, z_head_top - 2.25), "to_px": (-0.5, -4.0, z_head_top - 1.0), "uv_rect": UV_HAIR},
            {"from_px": (0.5, -4.75, z_head_top - 2.25), "to_px": (3.0, -4.0, z_head_top - 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 1.5, z_shoulder - 4.5), "to_px": (4.5, 4.75, z_head_top - 1.75), "uv_rect": UV_HAIR_DARK},
            # Left braid (+X): 3 stepped segments + 2 metallic gold clasps
            {"from_px": (2.75, -4.5, z_shoulder - 0.5), "to_px": (4.75, -2.5, z_shoulder + 2.0), "uv_rect": UV_HAIR},
            {"from_px": (2.5, -4.75, z_shoulder - 1.25), "to_px": (5.0, -2.25, z_shoulder - 0.5), "uv_rect": UV_TRIM},
            {"from_px": (2.75, -4.5, z_shoulder - 3.5), "to_px": (4.5, -2.75, z_shoulder - 1.25), "uv_rect": UV_HAIR_DARK},
            {"from_px": (2.5, -4.75, z_shoulder - 4.25), "to_px": (4.75, -2.5, z_shoulder - 3.5), "uv_rect": UV_TRIM},
            {"from_px": (3.0, -4.25, z_shoulder - 5.5), "to_px": (4.25, -3.0, z_shoulder - 4.25), "uv_rect": UV_HAIR},
            # Right braid (-X): 3 stepped segments + 2 metallic gold clasps
            {"from_px": (-4.75, -4.5, z_shoulder - 0.5), "to_px": (-2.75, -2.5, z_shoulder + 2.0), "uv_rect": UV_HAIR},
            {"from_px": (-5.0, -4.75, z_shoulder - 1.25), "to_px": (-2.5, -2.25, z_shoulder - 0.5), "uv_rect": UV_TRIM},
            {"from_px": (-4.5, -4.5, z_shoulder - 3.5), "to_px": (-2.75, -2.75, z_shoulder - 1.25), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-4.75, -4.75, z_shoulder - 4.25), "to_px": (-2.5, -2.5, z_shoulder - 3.5), "uv_rect": UV_TRIM},
            {"from_px": (-4.25, -4.25, z_shoulder - 5.5), "to_px": (-3.0, -3.0, z_shoulder - 4.25), "uv_rect": UV_HAIR},
        ])
    elif hair_style == "spiky_flame":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-3.5, -3.5, z_head_top + 1.0), "to_px": (1.5, 2.5, z_head_top + 2.0), "uv_rect": UV_HAIR},
            {"from_px": (-2.0, -4.75, z_head_top - 2.25), "to_px": (1.0, -4.0, z_head_top - 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 2.0, z_shoulder - 1.0), "to_px": (4.5, 4.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
        ])
    elif hair_style == "long_wild":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 1.0), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 1.5, z_shoulder - 5.5), "to_px": (4.5, 4.75, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-4.5, -3.5, z_shoulder - 3.0), "to_px": (-3.25, 1.5, z_head_top - 1.5), "uv_rect": UV_HAIR},
            {"from_px": (3.25, -3.5, z_shoulder - 3.0), "to_px": (4.5, 1.5, z_head_top - 1.5), "uv_rect": UV_HAIR},
        ])
    elif hair_style == "wolf_pelt_hood":
        # Layered wolf-pelt hood + fur mane (VREF Beastfolk-Male.webp)
        hair_cuboids.extend([
            {"from_px": (-4.75, -4.75, z_head_top - 1.5), "to_px": (4.75, 5.0, z_head_top + 1.25), "uv_rect": UV_HAIR},
            {"from_px": (-3.25, -5.0, z_head_top - 2.0), "to_px": (3.25, -4.25, z_head_top + 0.5), "uv_rect": UV_HAIR_DARK},
            # Cheek fur tufts
            {"from_px": (-4.75, -3.5, z_shoulder + 1.0), "to_px": (-3.5, 1.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (3.5, -3.5, z_shoulder + 1.0), "to_px": (4.75, 1.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            # Thick layered back wolf pelt mane
            {"from_px": (-4.75, 1.5, z_shoulder - 2.5), "to_px": (4.75, 5.25, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-3.5, 2.5, z_shoulder - 4.5), "to_px": (3.5, 5.0, z_shoulder - 2.5), "uv_rect": UV_HAIR},
        ])
    elif hair_style == "void_helm":
        hair_cuboids.extend([
            {"from_px": (-4.5, -4.5, z_shoulder - 0.25), "to_px": (4.5, 4.5, z_head_top + 0.75), "uv_rect": UV_SECONDARY},
            {"from_px": (-2.0, -4.75, z_head_top - 1.0), "to_px": (2.0, -4.25, z_head_top + 1.0), "uv_rect": UV_TRIM},
        ])
    elif hair_style == "void_crown_bob":
        # White/silver bangs + bob + spiked obsidian crown (VREF Umbrakin-Female.webp)
        hair_cuboids.extend([
            # Silver bob base + back + side locks
            {"from_px": (-4.5, -4.5, z_head_top - 1.5), "to_px": (4.5, 4.5, z_head_top + 0.5), "uv_rect": UV_HAIR},
            {"from_px": (-4.5, 1.0, z_shoulder - 2.5), "to_px": (4.5, 4.5, z_head_top - 1.5), "uv_rect": UV_HAIR_DARK},
            {"from_px": (-4.5, -4.0, z_shoulder - 2.0), "to_px": (-3.25, 1.0, z_head_top - 1.5), "uv_rect": UV_HAIR},
            {"from_px": (3.25, -4.0, z_shoulder - 2.0), "to_px": (4.5, 1.0, z_head_top - 1.5), "uv_rect": UV_HAIR},
            # Stepped white bangs framing the face
            {"from_px": (-4.25, -4.75, z_head_top - 2.75), "to_px": (-1.75, -4.0, z_head_top - 1.25), "uv_rect": UV_HAIR},
            {"from_px": (1.75, -4.75, z_head_top - 2.75), "to_px": (4.25, -4.0, z_head_top - 1.25), "uv_rect": UV_HAIR},
            {"from_px": (-1.25, -4.75, z_head_top - 2.25), "to_px": (1.25, -4.0, z_head_top - 1.25), "uv_rect": UV_HAIR},
            # Obsidian crown base ring
            {"from_px": (-4.75, -4.75, z_head_top + 0.25), "to_px": (4.75, 4.75, z_head_top + 1.25), "uv_rect": UV_DARK_CORE},
            # Center tall obsidian spike + purple gem
            {"from_px": (-1.0, -5.0, z_head_top + 1.25), "to_px": (1.0, -3.75, z_head_top + 3.25), "uv_rect": UV_DARK_CORE},
            {"from_px": (-0.75, -5.25, z_head_top + 0.75), "to_px": (0.75, -4.25, z_head_top + 2.0), "uv_rect": UV_TRIM},
            # Flanking front spikes
            {"from_px": (-3.75, -5.0, z_head_top + 1.25), "to_px": (-2.25, -3.75, z_head_top + 2.75), "uv_rect": UV_DARK_CORE},
            {"from_px": (2.25, -5.0, z_head_top + 1.25), "to_px": (3.75, -3.75, z_head_top + 2.75), "uv_rect": UV_DARK_CORE},
            # Side & rear crown spikes
            {"from_px": (-5.0, -1.25, z_head_top + 1.25), "to_px": (-3.75, 0.75, z_head_top + 2.5), "uv_rect": UV_DARK_CORE},
            {"from_px": (3.75, -1.25, z_head_top + 1.25), "to_px": (5.0, 0.75, z_head_top + 2.5), "uv_rect": UV_DARK_CORE},
            {"from_px": (-2.5, 3.75, z_head_top + 1.25), "to_px": (-1.0, 5.0, z_head_top + 2.25), "uv_rect": UV_DARK_CORE},
            {"from_px": (1.0, 3.75, z_head_top + 1.25), "to_px": (2.5, 5.0, z_head_top + 2.25), "uv_rect": UV_DARK_CORE},
        ])
    elif hair_style in ("seraphim_hood", "seraphim_hood_hair"):
        # Draped Seraphim hood with gold trim & layered cowl (VREF Seraphim-Male/Female.webp)
        hair_cuboids.extend([
            {"from_px": (-4.75, -4.5, z_head_top - 1.0), "to_px": (4.75, 4.75, z_head_top + 0.75), "uv_rect": UV_PRIMARY},
            {"from_px": (-4.0, -5.0, z_head_top - 0.5), "to_px": (4.0, -4.25, z_head_top + 0.5), "uv_rect": UV_TRIM},
            # Side drapes tapering down onto shoulders
            {"from_px": (-4.75, -3.5, z_shoulder - 0.5), "to_px": (-3.75, 4.75, z_head_top - 1.0), "uv_rect": UV_PRIMARY},
            {"from_px": (3.75, -3.5, z_shoulder - 0.5), "to_px": (4.75, 4.75, z_head_top - 1.0), "uv_rect": UV_PRIMARY},
            {"from_px": (-5.0, -2.5, z_shoulder - 1.5), "to_px": (-3.75, 2.5, z_shoulder + 1.5), "uv_rect": UV_PRIMARY},
            {"from_px": (3.75, -2.5, z_shoulder - 1.5), "to_px": (5.0, 2.5, z_shoulder + 1.5), "uv_rect": UV_PRIMARY},
            # Back cowl
            {"from_px": (-4.75, 3.5, z_shoulder - 2.0), "to_px": (4.75, 5.0, z_head_top - 1.0), "uv_rect": UV_PRIMARY},
        ])
        if hair_style == "seraphim_hood_hair":
            hair_cuboids.extend([
                {"from_px": (-4.25, -4.5, z_shoulder - 3.5), "to_px": (-2.75, -1.75, z_head_top - 1.25), "uv_rect": UV_HAIR},
                {"from_px": (2.75, -4.5, z_shoulder - 3.5), "to_px": (4.25, -1.75, z_head_top - 1.25), "uv_rect": UV_HAIR},
                {"from_px": (-3.0, -4.5, z_head_top - 2.25), "to_px": (1.5, -3.75, z_head_top - 1.0), "uv_rect": UV_HAIR},
            ])

    if spec.get("circlet", False):
        hair_cuboids.extend([
            {"from_px": (-4.75, -4.75, z_head_top - 1.25), "to_px": (4.75, 4.75, z_head_top - 0.25), "uv_rect": UV_TRIM},
            {"from_px": (-1.0, -5.0, z_head_top - 1.5), "to_px": (1.0, -4.25, z_head_top + 0.75), "uv_rect": UV_ACCENT},
        ])

    if hair_cuboids:
        objs.append(abk.build_voxel_batch(
            "Head_Trim", hair_cuboids, origin_px=(0.0, 0.0, z_shoulder),
            material=mat, collection="Voxel_Trim", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))

    # 2. Pauldrons, Bone Pauldrons, Belt, Skirt, Boots
    armor_cuboids: list[dict[str, Any]] = []
    if spec.get("bone_pauldrons", False):
        # Beastfolk bone-skull shoulder pauldrons with bone horns (VREF Beastfolk-Male/Female.webp)
        armor_cuboids.extend([
            {"from_px": (hw - 0.25, -2.5, z_shoulder - 3.5), "to_px": (hw + arm_w + 1.0, 2.5, z_shoulder + 0.75), "uv_rect": UV_SECONDARY},
            {"from_px": (-hw - arm_w - 1.0, -2.5, z_shoulder - 3.5), "to_px": (-hw + 0.25, 2.5, z_shoulder + 0.75), "uv_rect": UV_SECONDARY},
            # Bone horn spikes on each pauldron
            {"from_px": (hw + arm_w + 0.25, -1.0, z_shoulder + 0.25), "to_px": (hw + arm_w + 2.0, 1.0, z_shoulder + 2.25), "uv_rect": UV_ACCENT},
            {"from_px": (-hw - arm_w - 2.0, -1.0, z_shoulder + 0.25), "to_px": (-hw - arm_w - 0.25, 1.0, z_shoulder + 2.25), "uv_rect": UV_ACCENT},
            # Leather strap under-trim
            {"from_px": (hw, -2.75, z_shoulder - 3.75), "to_px": (hw + arm_w + 0.75, 2.75, z_shoulder - 2.75), "uv_rect": UV_PRIMARY},
            {"from_px": (-hw - arm_w - 0.75, -2.75, z_shoulder - 3.75), "to_px": (-hw, 2.75, z_shoulder - 2.75), "uv_rect": UV_PRIMARY},
        ])
    elif spec.get("pauldrons", True):
        pauldron_uv = UV_ATTACH_1 if spec.get("dragon_right_arm", False) else UV_SECONDARY
        armor_cuboids.extend([
            {"from_px": (hw - 0.25, -2.5, z_shoulder - 4.0), "to_px": (hw + arm_w + 0.75, 2.5, z_shoulder + 0.75), "uv_rect": UV_SECONDARY},
            {"from_px": (-hw - arm_w - 0.75, -2.5, z_shoulder - 4.0), "to_px": (-hw + 0.25, 2.5, z_shoulder + 0.75), "uv_rect": pauldron_uv},
        ])
        if spec.get("spiked_pauldrons", False):
            armor_cuboids.extend([
                {"from_px": (-hw - arm_w - 0.5, -1.0, z_shoulder + 0.75), "to_px": (-hw - arm_w + 1.0, 1.0, z_shoulder + 2.25), "uv_rect": UV_DARK_CORE},
                {"from_px": (-hw - 1.5, -1.0, z_shoulder + 0.75), "to_px": (-hw, 1.0, z_shoulder + 2.0), "uv_rect": UV_DARK_CORE},
            ])

    if spec.get("belt_trim", True):
        armor_cuboids.extend([
            {"from_px": (-hw - 0.25, -2.25, z_hip + 0.25), "to_px": (hw + 0.25, 2.25, z_hip + 2.0), "uv_rect": UV_BOOTS},
            {"from_px": (-1.5, -2.5, z_hip + 0.25), "to_px": (1.5, -2.0, z_hip + 2.25), "uv_rect": UV_TRIM},
        ])
    if spec.get("tunic_skirt", False):
        armor_cuboids.append({"from_px": (-hw - 0.25, -2.5, z_hip - 5.0), "to_px": (hw + 0.25, 2.5, z_hip), "uv_rect": UV_PRIMARY})
    elif spec.get("loincloth", False):
        armor_cuboids.append({"from_px": (-2.0, -2.5, z_hip - 4.5), "to_px": (2.0, -1.5, z_hip), "uv_rect": UV_CAPE})

    if spec.get("boots", True):
        boot_h = spec.get("boot_h", 4.0)
        armor_cuboids.extend([
            {"from_px": (0.25, -2.5, 0.0), "to_px": (hw + 0.25, 2.5, boot_h), "uv_rect": UV_BOOTS},
            {"from_px": (-hw - 0.25, -2.5, 0.0), "to_px": (-0.25, 2.5, boot_h), "uv_rect": UV_BOOTS},
        ])

    if armor_cuboids:
        objs.append(abk.build_voxel_batch(
            "Armor_Shared", armor_cuboids, origin_px=(0.0, 0.0, z_hip),
            material=mat, collection="Voxel_Trim", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))

    # 3. Cape (with multi-strip jagged tattered edges)
    if spec.get("cape", False):
        cape_bottom = spec.get("cape_bottom", 3.0)
        cape_cuboids = [
            {"from_px": (-hw, 2.25, cape_bottom + 1.5), "to_px": (hw, 3.25, z_shoulder), "uv_rect": UV_CAPE},
        ]
        if spec.get("tattered_cape", False):
            cape_cuboids.extend([
                {"from_px": (-hw, 2.25, cape_bottom - 2.5), "to_px": (-2.25, 3.25, cape_bottom + 1.5), "uv_rect": UV_CAPE},
                {"from_px": (-1.5, 2.25, cape_bottom - 1.25), "to_px": (0.25, 3.25, cape_bottom + 1.5), "uv_rect": UV_CAPE},
                {"from_px": (0.75, 2.25, cape_bottom - 2.0), "to_px": (2.0, 3.25, cape_bottom + 1.5), "uv_rect": UV_CAPE},
                {"from_px": (2.5, 2.25, cape_bottom - 3.0), "to_px": (hw, 3.25, cape_bottom + 1.5), "uv_rect": UV_CAPE},
            ])
        else:
            cape_cuboids.append({"from_px": (-hw, 2.25, cape_bottom), "to_px": (hw, 3.25, cape_bottom + 1.5), "uv_rect": UV_CAPE})

        objs.append(abk.build_voxel_batch(
            "Cape", cape_cuboids, origin_px=(0.0, 2.5, z_shoulder),
            material=mat, collection="Voxel_Trim", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))

    return objs


def _make_attachments(spec: dict[str, Any], mat: bpy.types.Material) -> list[bpy.types.Object]:
    """Build modular ears, swept horns, segmented tails, layered feathered wings, and halo."""
    objs: list[bpy.types.Object] = []
    leg_h = spec.get("leg_h", 12.0)
    torso_h = spec.get("torso_h", 12.0)
    z_hip = leg_h
    z_shoulder = leg_h + torso_h
    z_head_top = z_shoulder + 8.0

    # Elf / Wolf / Fox Ears
    ear_type = spec.get("ears")
    if ear_type == "elf":
        objs.append(abk.build_voxel_batch(
            "Ear_L",
            [
                {"from_px": (4.0, -1.0, z_shoulder + 3.0), "to_px": (7.0, 1.0, z_shoulder + 4.5), "uv_rect": UV_SKIN},
                {"from_px": (6.5, -0.5, z_shoulder + 4.0), "to_px": (8.5, 1.0, z_shoulder + 5.5), "uv_rect": UV_SKIN},
            ],
            origin_px=(4.0, 0.0, z_shoulder + 3.5),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.5, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))
        objs.append(abk.build_voxel_batch(
            "Ear_R",
            [
                {"from_px": (-7.0, -1.0, z_shoulder + 3.0), "to_px": (-4.0, 1.0, z_shoulder + 4.5), "uv_rect": UV_SKIN},
                {"from_px": (-8.5, -0.5, z_shoulder + 4.0), "to_px": (-6.5, 1.0, z_shoulder + 5.5), "uv_rect": UV_SKIN},
            ],
            origin_px=(-4.0, 0.0, z_shoulder + 3.5),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.5, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))
    elif ear_type in ("wolf", "fox"):
        # 3-stepped pointed ears (VREF Beastfolk-Male/Female.webp)
        tip_h = 4.75 if ear_type == "fox" else 4.25
        objs.append(abk.build_voxel_batch(
            "Ear_L",
            [
                {"from_px": (1.5, -1.0, z_head_top + 1.0), "to_px": (4.5, 1.5, z_head_top + 2.5), "uv_rect": UV_HAIR},
                {"from_px": (2.0, -0.75, z_head_top + 2.5), "to_px": (4.0, 1.25, z_head_top + 3.5), "uv_rect": UV_HAIR},
                {"from_px": (2.5, -0.5, z_head_top + 3.5), "to_px": (3.5, 0.75, z_head_top + tip_h), "uv_rect": UV_HAIR_DARK},
                {"from_px": (2.25, -1.25, z_head_top + 1.25), "to_px": (3.5, -0.5, z_head_top + 3.0), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(3.0, 0.0, z_head_top + 1.0),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))
        objs.append(abk.build_voxel_batch(
            "Ear_R",
            [
                {"from_px": (-4.5, -1.0, z_head_top + 1.0), "to_px": (-1.5, 1.5, z_head_top + 2.5), "uv_rect": UV_HAIR},
                {"from_px": (-4.0, -0.75, z_head_top + 2.5), "to_px": (-2.0, 1.25, z_head_top + 3.5), "uv_rect": UV_HAIR},
                {"from_px": (-3.5, -0.5, z_head_top + 3.5), "to_px": (-2.5, 0.75, z_head_top + tip_h), "uv_rect": UV_HAIR_DARK},
                {"from_px": (-3.5, -1.25, z_head_top + 1.25), "to_px": (-2.25, -0.5, z_head_top + 3.0), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(-3.0, 0.0, z_head_top + 1.0),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))

    # Horns
    horn_type = spec.get("horns")
    if horn_type == "drakari":
        # 4-segment swept-back curved dragon horns (VREF Drakari-Male/Female.webp)
        objs.append(abk.build_voxel_batch(
            "Horn_L",
            [
                {"from_px": (2.75, -1.0, z_head_top + 0.25), "to_px": (4.75, 1.25, z_head_top + 2.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (3.25, 0.75, z_head_top + 1.75), "to_px": (5.0, 2.75, z_head_top + 3.75), "uv_rect": UV_ATTACH_1},
                {"from_px": (3.75, 2.25, z_head_top + 3.25), "to_px": (5.0, 4.25, z_head_top + 5.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (4.0, 3.75, z_head_top + 4.75), "to_px": (4.75, 5.5, z_head_top + 6.5), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(3.5, 0.0, z_head_top + 0.5),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))
        objs.append(abk.build_voxel_batch(
            "Horn_R",
            [
                {"from_px": (-4.75, -1.0, z_head_top + 0.25), "to_px": (-2.75, 1.25, z_head_top + 2.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (-5.0, 0.75, z_head_top + 1.75), "to_px": (-3.25, 2.75, z_head_top + 3.75), "uv_rect": UV_ATTACH_1},
                {"from_px": (-5.0, 2.25, z_head_top + 3.25), "to_px": (-3.75, 4.25, z_head_top + 5.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (-4.75, 3.75, z_head_top + 4.75), "to_px": (-4.0, 5.5, z_head_top + 6.5), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(-3.5, 0.0, z_head_top + 0.5),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))
    elif horn_type == "umbrakin":
        objs.append(abk.build_voxel_batch(
            "Horn_L",
            [
                {"from_px": (3.0, -1.0, z_head_top + 0.5), "to_px": (5.5, 1.5, z_head_top + 2.5), "uv_rect": UV_DARK_CORE},
                {"from_px": (4.0, -0.5, z_head_top + 2.5), "to_px": (6.0, 1.5, z_head_top + 5.5), "uv_rect": UV_DARK_CORE},
                {"from_px": (4.25, 0.0, z_head_top + 5.5), "to_px": (5.25, 1.25, z_head_top + 7.0), "uv_rect": UV_TRIM},
            ],
            origin_px=(4.0, 0.0, z_head_top + 0.5),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))
        objs.append(abk.build_voxel_batch(
            "Horn_R",
            [
                {"from_px": (-5.5, -1.0, z_head_top + 0.5), "to_px": (-3.0, 1.5, z_head_top + 2.5), "uv_rect": UV_DARK_CORE},
                {"from_px": (-6.0, -0.5, z_head_top + 2.5), "to_px": (-4.0, 1.5, z_head_top + 5.5), "uv_rect": UV_DARK_CORE},
                {"from_px": (-5.25, 0.0, z_head_top + 5.5), "to_px": (-4.25, 1.25, z_head_top + 7.0), "uv_rect": UV_TRIM},
            ],
            origin_px=(-4.0, 0.0, z_head_top + 0.5),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))

    # Tail
    tail_type = spec.get("tail")
    if tail_type == "dragon":
        # Long 6-segment sweeping dragon tail with dorsal spines (VREF Drakari-Female/Male.webp)
        objs.append(abk.build_voxel_batch(
            "Tail_01",
            [
                {"from_px": (-1.5, 2.0, z_hip - 1.0), "to_px": (1.5, 5.5, z_hip + 2.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (-1.5, 5.0, z_hip - 4.5), "to_px": (1.5, 8.5, z_hip - 1.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (-1.5, 8.0, 3.5), "to_px": (1.5, 11.5, 7.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (-1.0, 10.5, 1.0), "to_px": (2.5, 13.5, 4.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (2.0, 11.5, 0.75), "to_px": (5.25, 14.0, 3.25), "uv_rect": UV_ATTACH_1},
                {"from_px": (5.0, 10.5, 0.75), "to_px": (7.5, 12.75, 2.75), "uv_rect": UV_ATTACH_2},
                # Dorsal spines
                {"from_px": (-0.5, 6.25, z_hip - 1.0), "to_px": (0.5, 7.5, z_hip + 0.25), "uv_rect": UV_ATTACH_2},
                {"from_px": (-0.5, 9.25, 7.0), "to_px": (0.5, 10.5, 8.25), "uv_rect": UV_ATTACH_2},
                {"from_px": (0.25, 11.5, 4.0), "to_px": (1.25, 12.75, 5.25), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(0.0, 2.0, z_hip + 0.5),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))
    elif tail_type in ("wolf", "fox"):
        objs.append(abk.build_voxel_batch(
            "Tail_01",
            [
                {"from_px": (-1.5, 2.0, z_hip - 1.0), "to_px": (1.5, 5.5, z_hip + 2.0), "uv_rect": UV_ATTACH_1},
                {"from_px": (-2.0, 5.0, z_hip - 3.5), "to_px": (2.0, 9.5, z_hip + 0.5), "uv_rect": UV_ATTACH_1},
                {"from_px": (-1.5, 9.0, z_hip - 4.5), "to_px": (1.5, 12.0, z_hip - 1.0), "uv_rect": UV_ATTACH_2},
            ],
            origin_px=(0.0, 2.0, z_hip + 0.5),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.5, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))

    # Layered Feathered Angel Wings & Halo (VREF Seraphim-Male/Female.webp)
    if spec.get("wings") == "angel":
        def _wing_cuboids(sign: float) -> list[dict[str, Any]]:
            def xpair(a: float, b: float) -> tuple[float, float]:
                xa, xb = sign * a, sign * b
                return (min(xa, xb), max(xa, xb))

            parts: list[dict[str, Any]] = []
            # Upper sweeping leading-edge arch (3 stepped segments)
            for x0, x1, y0, y1, z0, z1, uv in [
                (1.5, 6.0, 2.25, 3.75, z_shoulder - 1.5, z_shoulder + 2.0, UV_ATTACH_1),
                (5.5, 10.5, 2.75, 4.25, z_shoulder + 1.5, z_shoulder + 5.5, UV_ATTACH_1),
                (10.0, 15.5, 3.25, 4.75, z_shoulder + 4.5, z_shoulder + 8.5, UV_ATTACH_1),
            ]:
                xa, xb = xpair(x0, x1)
                parts.append({"from_px": (xa, y0, z0), "to_px": (xb, y1, z1), "uv_rect": uv})

            # 6 stepped primary feather blades hanging from the upper arch
            feathers = [
                (13.5, 16.5, 3.5, 4.75, z_shoulder + 1.5, z_shoulder + 6.5, UV_ATTACH_2),
                (11.0, 13.75, 3.25, 4.5, z_shoulder - 1.5, z_shoulder + 4.5, UV_ATTACH_1),
                (8.5, 11.25, 3.0, 4.25, z_shoulder - 4.0, z_shoulder + 2.5, UV_ATTACH_2),
                (6.0, 8.75, 2.75, 4.0, z_hip + 2.5, z_shoulder + 1.0, UV_ATTACH_1),
                (3.75, 6.25, 2.5, 3.75, z_hip + 1.0, z_shoulder - 1.0, UV_ATTACH_2),
                (1.75, 4.0, 2.25, 3.5, z_hip + 0.5, z_shoulder - 2.0, UV_ATTACH_1),
            ]
            for x0, x1, y0, y1, z0, z1, uv in feathers:
                xa, xb = xpair(x0, x1)
                parts.append({"from_px": (xa, y0, z0), "to_px": (xb, y1, z1), "uv_rect": uv})

            # Secondary inner covert feather layer (offset in Y for 3D depth)
            coverts = [
                (4.0, 9.0, 2.0, 3.0, z_shoulder - 3.5, z_shoulder + 0.5, UV_ATTACH_2),
                (8.5, 13.0, 2.25, 3.25, z_shoulder - 1.0, z_shoulder + 3.0, UV_ATTACH_2),
            ]
            for x0, x1, y0, y1, z0, z1, uv in coverts:
                xa, xb = xpair(x0, x1)
                parts.append({"from_px": (xa, y0, z0), "to_px": (xb, y1, z1), "uv_rect": uv})
            return parts

        objs.append(abk.build_voxel_batch(
            "Wing_L", _wing_cuboids(1.0), origin_px=(1.5, 2.5, z_shoulder - 1.0),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))
        objs.append(abk.build_voxel_batch(
            "Wing_R", _wing_cuboids(-1.0), origin_px=(-1.5, 2.5, z_shoulder - 1.0),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.25, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))

    if spec.get("halo", False):
        objs.append(abk.build_voxel_batch(
            "Halo",
            [
                {"from_px": (-4.0, -4.0, z_head_top + 2.5), "to_px": (4.0, -3.0, z_head_top + 3.5), "uv_rect": UV_TRIM},
                {"from_px": (-4.0, 3.0, z_head_top + 2.5), "to_px": (4.0, 4.0, z_head_top + 3.5), "uv_rect": UV_TRIM},
                {"from_px": (-4.0, -3.0, z_head_top + 2.5), "to_px": (-3.0, 3.0, z_head_top + 3.5), "uv_rect": UV_TRIM},
                {"from_px": (3.0, -3.0, z_head_top + 2.5), "to_px": (4.0, 3.0, z_head_top + 3.5), "uv_rect": UV_TRIM},
            ],
            origin_px=(0.0, 0.0, z_head_top + 3.0),
            material=mat, collection="Voxel_Attachments", grid_step_px=0.5, tex_size=(TEX_W, TEX_H),
            box_uv=True,
        ))

    return objs


# ---------------------------------------------------------------------------
# 14 Race x Gender Character Specifications (Faithful to VREF-UI-MAIN)
# ---------------------------------------------------------------------------

CHARACTER_SPECS: list[dict[str, Any]] = [
    {
        "id": "human_male",
        "slim_arms": False,
        "hair_style": "short",
        "cape": True,
        "cape_bottom": 4.0,
        "bangs_rows": 3,
        "palette": {
            "skin": ("#E2AC88", "#D09670", "#B57954"),
            "hair": ("#5E3A28", "#4A2C1D", "#361E13"),
            "eye": "#3B281E",
            "primary": ("#2563EB", "#1D4ED8", "#1E3A8A"),
            "secondary": ("#CBD5E1", "#94A3B8", "#64748B"),
            "trim": ("#FACC15", "#EAB308", "#CA8A04"),
            "boots": ("#6B4423", "#4E3018", "#382210"),
            "cape": ("#2563EB", "#1D4ED8", "#1E3A8A"),
            "legs": ("#334155", "#1E293B", "#0F172A"),
            "attach_1": ("#94A3B8", "#64748B", "#475569"),
            "attach_2": ("#FACC15", "#CA8A04", "#854D0E"),
            "accent": ("#FDE047", "#EAB308", "#CA8A04"),
        },
    },
    {
        "id": "human_female",
        "slim_arms": True,
        "hair_style": "ponytail",
        "cape": False,
        "tunic_skirt": True,
        "bangs_rows": 4,
        "palette": {
            "skin": ("#F2C5A7", "#E2AC88", "#C88E6B"),
            "hair": ("#5E3A28", "#4A2C1D", "#361E13"),
            "eye": "#2E3B6E",
            "primary": ("#2563EB", "#1D4ED8", "#1E3A8A"),
            "secondary": ("#E2E8F0", "#94A3B8", "#64748B"),
            "trim": ("#FACC15", "#EAB308", "#CA8A04"),
            "boots": ("#6B4423", "#4E3018", "#382210"),
            "cape": ("#1D4ED8", "#1E3A8A", "#172554"),
            "legs": ("#1E293B", "#0F172A", "#090D16"),
            "attach_1": ("#94A3B8", "#64748B", "#475569"),
            "attach_2": ("#FACC15", "#CA8A04", "#854D0E"),
            "accent": ("#FDE047", "#EAB308", "#CA8A04"),
        },
    },
    {
        "id": "high_elf_male",
        "slim_arms": False,
        "hair_style": "long_noble",
        "circlet": True,
        "ears": "elf",
        "cape": True,
        "tattered_cape": True,
        "cape_bottom": 3.0,
        "bangs_rows": 2,
        "palette": {
            "skin": ("#F7DAC0", "#E8C3A3", "#CE9E7B"),
            "hair": ("#EFE2A8", "#DCC87A", "#B89E52"),
            "eye": "#4ADE80",
            "sclera": "#86EFAC",
            "primary": ("#22C55E", "#15803D", "#14532D"),
            "secondary": ("#FDE047", "#EAB308", "#CA8A04"),
            "trim": ("#FEF08A", "#EAB308", "#A16207"),
            "boots": ("#EAB308", "#CA8A04", "#854D0E"),
            "cape": ("#2DD4BF", "#0D9488", "#115E59"),
            "legs": ("#FDE047", "#15803D", "#14532D"),
            "attach_1": ("#F7DAC0", "#E8C3A3", "#CE9E7B"),
            "attach_2": ("#4ADE80", "#22C55E", "#15803D"),
            "accent": ("#6EE7B7", "#10B981", "#047857"),
        },
    },
    {
        "id": "high_elf_female",
        "slim_arms": True,
        "hair_style": "long_noble",
        "circlet": True,
        "ears": "elf",
        "cape": True,
        "tattered_cape": True,
        "tunic_skirt": True,
        "cape_bottom": 3.0,
        "bangs_rows": 3,
        "palette": {
            "skin": ("#FAE2CC", "#ECC9AA", "#D1A684"),
            "hair": ("#F5EBBF", "#E6D28A", "#C4AC5C"),
            "eye": "#D97706",
            "primary": ("#F8FAFC", "#E2E8F0", "#CBD5E1"),
            "secondary": ("#FDE047", "#EAB308", "#CA8A04"),
            "trim": ("#FEF08A", "#EAB308", "#A16207"),
            "boots": ("#FDE047", "#CA8A04", "#854D0E"),
            "cape": ("#2DD4BF", "#0D9488", "#115E59"),
            "legs": ("#F8FAFC", "#15803D", "#14532D"),
            "attach_1": ("#FAE2CC", "#ECC9AA", "#D1A684"),
            "attach_2": ("#4ADE80", "#22C55E", "#15803D"),
            "accent": ("#6EE7B7", "#10B981", "#047857"),
        },
    },
    {
        "id": "dwarf_male",
        "slim_arms": False,
        "leg_h": 10.0,
        "torso_h": 10.0,
        "hair_style": "dwarf_beard",
        "cape": True,
        "cape_bottom": 3.0,
        "bangs_rows": 2,
        "palette": {
            "skin": ("#EAB395", "#D69878", "#B57859"),
            "hair": ("#D16032", "#B84A24", "#8F3416"),
            "eye": "#3B82F6",
            "primary": ("#3B6E8C", "#2C5268", "#1E3A4C"),
            "secondary": ("#CBD5E1", "#94A3B8", "#64748B"),
            "trim": ("#FACC15", "#D97706", "#92400E"),
            "boots": ("#334155", "#1E293B", "#0F172A"),
            "cape": ("#2563EB", "#1D4ED8", "#1E3A8A"),
            "legs": ("#1E293B", "#0F172A", "#090D16"),
            "attach_1": ("#94A3B8", "#64748B", "#475569"),
            "attach_2": ("#D16032", "#B84A24", "#8F3416"),
            "accent": ("#FACC15", "#EAB308", "#B45309"),
        },
    },
    {
        "id": "dwarf_female",
        "slim_arms": False,
        "leg_h": 10.0,
        "torso_h": 10.0,
        "hair_style": "dwarf_braids",
        "cape": True,
        "tunic_skirt": True,
        "cape_bottom": 3.0,
        "bangs_rows": 3,
        "rosy_cheeks": True,
        "palette": {
            "skin": ("#F0BD9F", "#DDA282", "#BD8062"),
            "hair": ("#D16032", "#B84A24", "#8F3416"),
            "eye": "#3B82F6",
            "primary": ("#2563EB", "#1D4ED8", "#1E3A8A"),
            "secondary": ("#CBD5E1", "#94A3B8", "#64748B"),
            "trim": ("#FACC15", "#D97706", "#92400E"),
            "boots": ("#334155", "#1E293B", "#0F172A"),
            "cape": ("#2563EB", "#1D4ED8", "#1E3A8A"),
            "legs": ("#1E293B", "#0F172A", "#090D16"),
            "attach_1": ("#94A3B8", "#64748B", "#475569"),
            "attach_2": ("#D16032", "#B84A24", "#8F3416"),
            "accent": ("#FACC15", "#EAB308", "#B45309"),
        },
    },
    {
        "id": "drakari_male",
        "slim_arms": False,
        "hair_style": "spiky_flame",
        "horns": "drakari",
        "tail": "dragon",
        "cape": True,
        "tattered_cape": True,
        "spiked_pauldrons": True,
        "dragon_right_arm": True,
        "half_dragon": True,
        "bare_arms": True,
        "cape_bottom": 4.0,
        "bangs_rows": 3,
        "palette": {
            "skin": ("#D99B72", "#BD7E56", "#965E3B"),
            "hair": ("#FACC15", "#F97316", "#EA580C"),
            "eye": "#EF4444",
            "primary": ("#27272A", "#18181B", "#09090B"),
            "secondary": ("#3F3F46", "#27272A", "#18181B"),
            "trim": ("#FACC15", "#EAB308", "#B45309"),
            "boots": ("#991B1B", "#7F1D1D", "#450A0A"),
            "cape": ("#DC2626", "#991B1B", "#7F1D1D"),
            "legs": ("#27272A", "#18181B", "#09090B"),
            "attach_1": ("#DC2626", "#B91C1C", "#7F1D1D"),
            "attach_2": ("#F97316", "#DC2626", "#7F1D1D"),
            "accent": ("#FACC15", "#F97316", "#DC2626"),
        },
    },
    {
        "id": "drakari_female",
        "slim_arms": True,
        "hair_style": "long_wild",
        "horns": "drakari",
        "tail": "dragon",
        "cape": True,
        "tattered_cape": True,
        "dragon_right_arm": True,
        "tunic_skirt": True,
        "cape_bottom": 4.0,
        "bangs_rows": 3,
        "palette": {
            "skin": ("#EBB490", "#D1936E", "#AD714E"),
            "hair": ("#FB923C", "#F97316", "#EA580C"),
            "eye": "#EF4444",
            "primary": ("#27272A", "#18181B", "#09090B"),
            "secondary": ("#3F3F46", "#27272A", "#18181B"),
            "trim": ("#FACC15", "#EAB308", "#B45309"),
            "boots": ("#27272A", "#18181B", "#09090B"),
            "cape": ("#DC2626", "#991B1B", "#7F1D1D"),
            "legs": ("#27272A", "#18181B", "#09090B"),
            "attach_1": ("#DC2626", "#B91C1C", "#7F1D1D"),
            "attach_2": ("#F97316", "#DC2626", "#7F1D1D"),
            "accent": ("#FACC15", "#F97316", "#DC2626"),
        },
    },
    {
        "id": "beastfolk_male",
        "slim_arms": False,
        "hair_style": "wolf_pelt_hood",
        "ears": "wolf",
        "tail": "wolf",
        "bone_pauldrons": True,
        "cape": False,
        "bare_arms": True,
        "loincloth": True,
        "chest_style": "feral_chest",
        "boot_h": 3.0,
        "bangs_rows": 2,
        "palette": {
            "skin": ("#D4A37E", "#B88662", "#916445"),
            "hair": ("#64748B", "#475569", "#334155"),
            "eye": "#EF4444",
            "primary": ("#6B4423", "#4E3018", "#382210"),
            "secondary": ("#EDE3CD", "#C9BA9B", "#8F8064"),
            "trim": ("#94A3B8", "#64748B", "#475569"),
            "boots": ("#6B4423", "#4E3018", "#382210"),
            "cape": ("#991B1B", "#7F1D1D", "#450A0A"),
            "legs": ("#475569", "#334155", "#1E293B"),
            "attach_1": ("#64748B", "#475569", "#334155"),
            "attach_2": ("#E2E8F0", "#CBD5E1", "#94A3B8"),
            "accent": ("#FAF3E3", "#EDE3CD", "#C9BA9B"),
        },
    },
    {
        "id": "beastfolk_female",
        "slim_arms": True,
        "hair_style": "long_wild",
        "ears": "fox",
        "tail": "fox",
        "bone_pauldrons": True,
        "cape": False,
        "bare_arms": True,
        "tunic_skirt": True,
        "chest_style": "feral_top",
        "boot_h": 4.0,
        "bangs_rows": 3,
        "palette": {
            "skin": ("#EBBFA0", "#D4A37E", "#B88662"),
            "hair": ("#F97316", "#EA580C", "#C2410C"),
            "eye": "#F59E0B",
            "primary": ("#7C2D12", "#6B4423", "#4E3018"),
            "secondary": ("#EDE3CD", "#C9BA9B", "#8F8064"),
            "trim": ("#94A3B8", "#64748B", "#475569"),
            "boots": ("#6B4423", "#4E3018", "#382210"),
            "cape": ("#991B1B", "#7F1D1D", "#450A0A"),
            "legs": ("#475569", "#334155", "#1E293B"),
            "attach_1": ("#F97316", "#EA580C", "#C2410C"),
            "attach_2": ("#FAF3E3", "#EDE3CD", "#CBD5E1"),
            "accent": ("#FAF3E3", "#EDE3CD", "#C9BA9B"),
        },
    },
    {
        "id": "umbrakin_male",
        "slim_arms": False,
        "hair_style": "void_helm",
        "horns": "umbrakin",
        "cape": True,
        "tattered_cape": True,
        "helm_visor": True,
        "cape_bottom": 3.0,
        "bangs_rows": 2,
        "palette": {
            "skin": ("#272236", "#1A1626", "#100D17"),
            "hair": ("#272236", "#1A1626", "#100D17"),
            "eye": "#E879F9",
            "primary": ("#2E1065", "#1E1B4B", "#0F0A24"),
            "secondary": ("#4C1D95", "#2E1065", "#1E1B4B"),
            "trim": ("#C084FC", "#9333EA", "#581C87"),
            "boots": ("#1E1B4B", "#0F0A24", "#08060D"),
            "cape": ("#581C87", "#3B0764", "#1E1B4B"),
            "legs": ("#1E1B4B", "#0F0A24", "#08060D"),
            "attach_1": ("#272236", "#1A1626", "#100D17"),
            "attach_2": ("#E9D5FF", "#C084FC", "#9333EA"),
            "accent": ("#F3E8FF", "#C084FC", "#9333EA"),
        },
    },
    {
        "id": "umbrakin_female",
        "slim_arms": True,
        "hair_style": "void_crown_bob",
        "cape": True,
        "tattered_cape": True,
        "cape_bottom": 3.0,
        "bangs_rows": 3,
        "palette": {
            "skin": ("#EDE9FE", "#DDD6FE", "#C4B5FD"),
            "hair": ("#F1F5F9", "#CBD5E1", "#94A3B8"),
            "eye": "#C084FC",
            "primary": ("#2E1065", "#1E1B4B", "#0F0A24"),
            "secondary": ("#4C1D95", "#2E1065", "#1E1B4B"),
            "trim": ("#C084FC", "#9333EA", "#581C87"),
            "boots": ("#1E1B4B", "#0F0A24", "#08060D"),
            "cape": ("#581C87", "#3B0764", "#1E1B4B"),
            "legs": ("#1E1B4B", "#0F0A24", "#08060D"),
            "attach_1": ("#272236", "#1A1626", "#100D17"),
            "attach_2": ("#E9D5FF", "#C084FC", "#9333EA"),
            "accent": ("#F3E8FF", "#C084FC", "#9333EA"),
        },
    },
    {
        "id": "seraphim_male",
        "slim_arms": False,
        "hair_style": "seraphim_hood",
        "wings": "angel",
        "halo": True,
        "hooded_shadow": True,
        "cape": False,
        "bangs_rows": 0,
        "palette": {
            "skin": ("#524844", "#383230", "#221E1C"),
            "hair": ("#F5F1E6", "#D8D1C3", "#BFB7A8"),
            "eye": "#FACC15",
            "primary": ("#F4B83A", "#C47F17", "#9E6410"),
            "secondary": ("#FFFFFF", "#F5F1E6", "#D8D1C3"),
            "trim": ("#FFE573", "#F4B83A", "#C47F17"),
            "boots": ("#C47F17", "#9E6410", "#784A0A"),
            "cape": ("#F5F1E6", "#D8D1C3", "#BFB7A8"),
            "legs": ("#C47F17", "#9E6410", "#784A0A"),
            "attach_1": ("#FFFFFF", "#F5F1E6", "#E5DFD2"),
            "attach_2": ("#F5F1E6", "#D8D1C3", "#BFB7A8"),
            "accent": ("#FFE573", "#F4B83A", "#C47F17"),
        },
    },
    {
        "id": "seraphim_female",
        "slim_arms": True,
        "hair_style": "seraphim_hood_hair",
        "wings": "angel",
        "halo": True,
        "cape": False,
        "tunic_skirt": True,
        "bangs_rows": 2,
        "palette": {
            "skin": ("#FAE2CC", "#ECC9AA", "#D1A684"),
            "hair": ("#FEF08A", "#FDE047", "#EAB308"),
            "eye": "#D97706",
            "primary": ("#FFFFFF", "#F5F1E6", "#E5DFD2"),
            "secondary": ("#FFE573", "#F4B83A", "#C47F17"),
            "trim": ("#FFE573", "#F4B83A", "#C47F17"),
            "boots": ("#F5F1E6", "#D8D1C3", "#C47F17"),
            "cape": ("#F5F1E6", "#D8D1C3", "#BFB7A8"),
            "legs": ("#FFFFFF", "#F5F1E6", "#D8D1C3"),
            "attach_1": ("#FFFFFF", "#F5F1E6", "#E5DFD2"),
            "attach_2": ("#F5F1E6", "#D8D1C3", "#BFB7A8"),
            "accent": ("#FFE573", "#F4B83A", "#C47F17"),
        },
    },
]


def build_character(spec: dict[str, Any]) -> dict[str, Any]:
    cid = spec["id"]
    sc = abk.reset_scene(scene_name=cid)

    tex_path = os.path.join(M3_UX_DIR, "textures", "characters", f"{cid}.png")
    blend_path = os.path.join(M3_UX_DIR, "blender", "characters", f"{cid}_r2.blend")
    render_dir = os.path.join(M3_UX_DIR, "renders", "characters", cid)
    os.makedirs(render_dir, exist_ok=True)
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)

    create_character_atlas(tex_path, spec)
    mat = abk.create_pixel_atlas_material(
        name=f"M_{cid}",
        image_path=tex_path,
        colorspace="sRGB",
        roughness=0.85,
        metallic=0.0,
        use_alpha=False,
    )

    objs: list[bpy.types.Object] = []
    objs.extend(_make_base_body(spec, mat))
    objs.extend(_make_trim_layers(spec, mat))
    objs.extend(_make_attachments(spec, mat))

    abk.setup_studio_lighting(scene=sc)
    abk.setup_cameras(target_objects=objs, scene=sc, ortho_padding=1.32, persp_lens_mm=50.0)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend_path))

    for view_name in ("front", "back", "left", "right", "three_quarter", "transparent"):
        out_png = os.path.join(render_dir, f"{cid}_{view_name}.png")
        abk.render_camera_view(
            cam_name=view_name,
            out_path=out_png,
            width=512,
            height=512,
            transparent=(view_name == "transparent"),
            engine="BLENDER_EEVEE",
            samples=16,
            scene=sc,
        )

    uv_png = os.path.join(render_dir, f"{cid}_uv.png")
    abk.export_uv_layout(objs, uv_png, size=(512, 512))

    stats_json = os.path.join(render_dir, f"{cid}_stats.json")
    stats = abk.export_geometry_stats_json(stats_json, objects=objs, scene=sc)
    return {
        "id": cid,
        "blend": blend_path,
        "texture": tex_path,
        "triangles": stats["total_triangles"],
        "objects": stats["object_count"],
        "ngons": stats.get("ngons", 0),
        "non_manifold": stats.get("non_manifold_edges", 0),
        "transforms_applied": stats.get("transforms_applied", True),
        "bbox_px": stats["bounding_box_px"],
    }


def main() -> None:
    only_id = None
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        if "--only" in args:
            idx = args.index("--only")
            if idx + 1 < len(args):
                only_id = args[idx + 1]

    targets = [s for s in CHARACTER_SPECS if only_id is None or s["id"] == only_id]
    if not targets:
        print(f"No matching character spec for --only {only_id!r}")
        sys.exit(1)

    results = []
    for spec in targets:
        try:
            res = build_character(spec)
            results.append(res)
            print(
                f"[OK] {res['id']}: {res['objects']} objs, {res['triangles']} tris, "
                f"ngons={res['ngons']}, non_manifold={res['non_manifold']}, "
                f"transforms_applied={res['transforms_applied']}"
            )
        except Exception:
            print(f"[FAIL] {spec['id']}")
            traceback.print_exc()
            sys.exit(1)

    print(f"Completed {len(results)}/{len(targets)} R2 character models.")


if __name__ == "__main__":
    main()
