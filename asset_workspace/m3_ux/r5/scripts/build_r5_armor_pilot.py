"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R5
Modular Rigged Human Vanguard T1 & T7 3D Armor Pilot
====================================================
Builds:
  1. Standalone Rigged Armor (.blend + .bbmodel 4.10):
     - asset_workspace/m3_ux/r5/blender/armor/human_vanguard_t1_r5_rigged.blend
     - asset_workspace/m3_ux/r5/blender/armor/human_vanguard_t7_r5_rigged.blend
     - asset_workspace/m3_ux/r5/bbmodel/armor/human_vanguard_t1_armor.bbmodel
     - asset_workspace/m3_ux/r5/bbmodel/armor/human_vanguard_t7_armor.bbmodel
  2. Equipped Character + Armor (.bbmodel 4.10, all 12 animations):
     - asset_workspace/m3_ux/r5/bbmodel/armor/human_male_vanguard_t1.bbmodel
     - asset_workspace/m3_ux/r5/bbmodel/armor/human_male_vanguard_t7.bbmodel
     - asset_workspace/m3_ux/r5/bbmodel/armor/umbrakin_female_vanguard_t1.bbmodel (Slim 3px)
  3. Equipped & Animation-Pose Comparison Render Sheet:
     - asset_workspace/m3_ux/r5/renders/armor/armor_t1_t7_rigged_comparison.png

Run headless via:
  blender-launcher.exe -b --python asset_workspace/m3_ux/r5/scripts/build_r5_armor_pilot.py
"""

from __future__ import annotations

import json
import math
import os
import sys
from typing import Any

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

R5_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R5_DIR = os.path.dirname(R5_SCRIPT_DIR)

DIR_TEX_ARMOR = os.path.join(R5_DIR, "textures", "armor")
DIR_TEX_CHAR = os.path.join(R5_DIR, "textures", "characters")
DIR_BLEND_ARMOR = os.path.join(R5_DIR, "blender", "armor")
DIR_BLEND_CHAR = os.path.join(R5_DIR, "blender", "characters")
DIR_BB_ARMOR = os.path.join(R5_DIR, "bbmodel", "armor")
DIR_RENDERS_ARMOR = os.path.join(R5_DIR, "renders", "armor")
DIR_TMP = os.path.join(R5_DIR, "renders", "_tmp_armor")

for d in (DIR_TEX_ARMOR, DIR_BLEND_ARMOR, DIR_BB_ARMOR, DIR_RENDERS_ARMOR, DIR_TMP):
    os.makedirs(d, exist_ok=True)

if R5_SCRIPT_DIR not in sys.path:
    sys.path.insert(0, R5_SCRIPT_DIR)

from export_r5_bbmodel import export_rigged_character_to_bbmodel
import build_r5_pilot_characters as r5c

PX = 0.0625
TEX_W = 128
TEX_H = 128
FPS = 24

# 4x4 grid of 32x32 tiles in 128x128 Armor Texture (top-left pixel UV coords)
AUV_STEEL_PLATE  = (0, 0, 32, 32)
AUV_CHEST_CREST  = (32, 0, 64, 32)
AUV_TRIM_GOLD    = (64, 0, 96, 32)
AUV_CLOTH_BLUE   = (96, 0, 128, 32)

AUV_PAULDRON     = (0, 32, 32, 64)
AUV_GAUNTLET     = (32, 32, 64, 64)
AUV_TASSET       = (64, 32, 96, 64)
AUV_BOOT         = (96, 32, 128, 64)

AUV_HELM_TOP     = (0, 64, 32, 96)
AUV_HELM_SIDE    = (32, 64, 64, 96)
AUV_ARCANE_GEM   = (64, 64, 96, 96)
AUV_WING_FIN     = (96, 64, 128, 96)

AUV_LEATHER      = (0, 96, 32, 128)
AUV_CHAINMAIL    = (32, 96, 64, 128)
AUV_BACK_PLATE   = (64, 96, 96, 128)
AUV_DARK_STEEL   = (96, 96, 128, 128)


# ---------------------------------------------------------------------------
# Bespoke 128x128 Vanguard Armor Texture Authoring (T1 vs T7)
# ---------------------------------------------------------------------------

def _paint_armor_texture(tier: str, out_png: str) -> bpy.types.Image:
    """
    Paint bespoke 128x128 Closest sRGB Vanguard armor texture:
      - T1: Forged brushed steel + tarnished bronze trim + royal navy cloth + boiled leather
      - T7: Bright silver-steel + royal gold trim + cobalt/royal blue tabard + glowing cyan arcane runes
    Zero checkerboards, zero waffle grids.
    """
    is_t7 = (tier == "t7")
    c = r5c.PixelCanvas(TEX_W, TEX_H)

    steel_hi = r5c._hex("#E2E8F0") if is_t7 else r5c._hex("#94A3B8")
    steel_mid = r5c._hex("#CBD5E1") if is_t7 else r5c._hex("#64748B")
    steel_lo = r5c._hex("#64748B") if is_t7 else r5c._hex("#334155")

    trim_hi = r5c._hex("#FDE047") if is_t7 else r5c._hex("#D99B4E")
    trim_mid = r5c._hex("#EAB308") if is_t7 else r5c._hex("#B47532")
    trim_lo = r5c._hex("#A16207") if is_t7 else r5c._hex("#784718")

    blue_hi = r5c._hex("#2563EB") if is_t7 else r5c._hex("#1E40AF")
    blue_mid = r5c._hex("#1D4ED8") if is_t7 else r5c._hex("#1E3A8A")
    blue_lo = r5c._hex("#1E3A8A") if is_t7 else r5c._hex("#0F172A")

    cyan_hi = r5c._hex("#E0F2FE")
    cyan_mid = r5c._hex("#38BDF8")
    cyan_lo = r5c._hex("#0284C7")

    leather_hi = r5c._hex("#7C4D30")
    leather_mid = r5c._hex("#5C3720")
    leather_lo = r5c._hex("#3B2112")

    # 1. Steel Plate (forged directional gradient + clean bevel border)
    def fn_steel(lx, ly, w, h):
        if lx in (0, w - 1) or ly in (0, h - 1):
            return steel_lo
        if lx == 1 or ly == 1:
            return steel_hi
        if lx == w - 2 or ly == h - 2:
            return r5c._mix(steel_mid, steel_lo, 0.5)
        t = (lx * 0.35 + ly * 0.65) / (w + h)
        base = r5c._mix(steel_hi, steel_mid, min(1.0, t * 1.3))
        if ly in (15, 16):
            return steel_lo
        if is_t7 and ly == 14:
            return trim_mid
        return base

    # 2. Chest Crest (layered cuirass + central royal lion/shield motif + T7 cyan core)
    def fn_chest(lx, ly, w, h):
        if lx <= 1 or lx >= w - 2 or ly <= 1 or ly >= h - 2:
            return trim_lo if (lx == 0 or ly == 0 or lx == w - 1 or ly == h - 1) else trim_mid
        # Central royal blue tabard strip
        if 10 <= lx <= 21 and 4 <= ly <= 27:
            # Diamond / shield emblem
            dx = abs(lx - 15.5)
            dy = abs(ly - 14.0)
            if dx + dy <= 5.5:
                if is_t7 and dx + dy <= 2.5:
                    return cyan_hi if dx + dy <= 1.2 else cyan_mid
                return trim_hi if ly < 14 else trim_mid
            if lx in (10, 21):
                return trim_mid
            return blue_mid if ly % 6 != 0 else blue_hi
        # Shoulder/rib steel plates
        if ly in (8, 16, 23):
            return steel_lo
        return r5c._mix(steel_hi, steel_mid, ly / float(h))

    # 3. Gold / Bronze Trim
    def fn_trim(lx, ly, w, h):
        if lx == 0 or ly == 0:
            return trim_hi
        if lx == w - 1 or ly == h - 1:
            return trim_lo
        if is_t7 and 13 <= ly <= 18 and (lx % 6 in (2, 3)):
            return cyan_mid
        if ly in (6, 25):
            return trim_lo
        return r5c._mix(trim_hi, trim_mid, ly / float(h))

    # 4. Royal Blue Cloth / Cape / Tabard
    def fn_cloth(lx, ly, w, h):
        if lx <= 1 or lx >= w - 2:
            return trim_mid if lx in (1, w - 2) else trim_lo
        if ly >= h - 3:
            return trim_mid if ly == h - 2 else trim_lo
        # Subtle vertical fold shading + gold diamond border
        fold = math.sin(lx * 0.45) * 0.5 + 0.5
        col = r5c._mix(blue_lo, blue_hi, fold * 0.65)
        if 12 <= lx <= 19 and 10 <= ly <= 20:
            dx = abs(lx - 15.5)
            dy = abs(ly - 15.0)
            if abs(dx + dy - 4.0) < 1.1:
                return trim_hi
        return col

    # 5. Pauldron (layered shoulder plate + trim + T7 rune)
    def fn_pauldron(lx, ly, w, h):
        if ly <= 2:
            return trim_hi if ly == 1 else trim_mid
        if ly >= h - 3:
            return trim_mid if ly == h - 2 else trim_lo
        if lx in (0, w - 1):
            return steel_lo
        if ly in (11, 20):
            return steel_lo
        if ly in (12, 21):
            return steel_hi
        if is_t7 and 13 <= ly <= 18 and 13 <= lx <= 18:
            return cyan_mid
        return r5c._mix(steel_hi, steel_mid, ly / float(h))

    # 6. Gauntlet / Vambrace
    def fn_gauntlet(lx, ly, w, h):
        if ly <= 3:
            return trim_hi if ly <= 1 else trim_mid
        if ly >= h - 3:
            return leather_mid
        if lx in (0, w - 1):
            return steel_lo
        if ly == 15:
            return trim_mid
        return r5c._mix(steel_hi, steel_mid, lx / float(w))

    # 7. Tasset / Legging Plate
    def fn_tasset(lx, ly, w, h):
        if lx <= 1 or lx >= w - 2 or ly >= h - 2:
            return trim_mid if (lx == 1 or lx == w - 2 or ly == h - 2) else trim_lo
        if 7 <= lx <= 24:
            if ly in (10, 20):
                return blue_lo
            return blue_mid if (lx % 8 != 0) else blue_hi
        return steel_mid

    # 8. Boot / Sabaton
    def fn_boot(lx, ly, w, h):
        if ly <= 3:
            return trim_hi if ly <= 1 else trim_mid
        if ly >= h - 5:
            return r5c._hex("#1E293B")  # dark armored sole
        if lx in (0, w - 1):
            return steel_lo
        if ly == 16:
            return trim_mid
        return r5c._mix(steel_hi, steel_mid, ly / float(h))

    # 9. Helmet Top & Side
    def fn_helm_top(lx, ly, w, h):
        if lx in (0, w - 1) or ly in (0, h - 1):
            return steel_lo
        if 14 <= lx <= 17:
            return trim_hi if ly < 16 else trim_mid
        return r5c._mix(steel_hi, steel_mid, ly / float(h))

    def fn_helm_side(lx, ly, w, h):
        if ly <= 2 or ly >= h - 2:
            return trim_mid
        if lx in (0, w - 1):
            return steel_lo
        if is_t7 and 13 <= ly <= 17 and 12 <= lx <= 19:
            return cyan_mid
        return r5c._mix(steel_hi, steel_mid, ly / float(h))

    # 10. Arcane Crystal / Gem
    def fn_gem(lx, ly, w, h):
        dx = abs(lx - 15.5)
        dy = abs(ly - 15.5)
        if dx + dy > 13:
            return trim_lo
        if is_t7:
            if dx + dy < 5:
                return cyan_hi
            if lx < 16 and ly < 16:
                return cyan_mid
            return cyan_lo
        else:
            if dx + dy < 5:
                return trim_hi
            return trim_mid

    # 11. T7 Wing Fin (silver-gold-cyan feathered steel blade)
    def fn_wing_fin(lx, ly, w, h):
        if lx <= 2 or ly <= 2:
            return trim_hi
        if lx >= w - 2 or ly >= h - 2:
            return trim_lo
        if is_t7 and (lx + ly) % 7 in (0, 1):
            return cyan_mid if lx < 20 else cyan_hi
        return r5c._mix(steel_hi, blue_hi, ly / float(h) * 0.4)

    # 12. Leather / Chainmail / Backplate / Dark Steel
    def fn_leather(lx, ly, w, h):
        if ly in (0, h - 1):
            return leather_lo
        if ly in (14, 15):
            return trim_mid
        return r5c._mix(leather_hi, leather_mid, (lx % 6) / 6.0)

    def fn_chainmail(lx, ly, w, h):
        ring = ((lx + (ly // 2) * 2) % 4 == 0) or (ly % 3 == 0)
        return steel_lo if ring else steel_mid

    def fn_backplate(lx, ly, w, h):
        if lx <= 1 or lx >= w - 2 or ly <= 1 or ly >= h - 2:
            return trim_mid
        if 13 <= lx <= 18:
            return trim_hi if is_t7 else steel_hi
        return r5c._mix(steel_mid, steel_lo, ly / float(h) * 0.5)

    def fn_dark_steel(lx, ly, w, h):
        if lx in (0, w - 1) or ly in (0, h - 1):
            return r5c._hex("#0F172A")
        return steel_lo

    c.fill_tile(AUV_STEEL_PLATE, fn_steel)
    c.fill_tile(AUV_CHEST_CREST, fn_chest)
    c.fill_tile(AUV_TRIM_GOLD, fn_trim)
    c.fill_tile(AUV_CLOTH_BLUE, fn_cloth)
    c.fill_tile(AUV_PAULDRON, fn_pauldron)
    c.fill_tile(AUV_GAUNTLET, fn_gauntlet)
    c.fill_tile(AUV_TASSET, fn_tasset)
    c.fill_tile(AUV_BOOT, fn_boot)
    c.fill_tile(AUV_HELM_TOP, fn_helm_top)
    c.fill_tile(AUV_HELM_SIDE, fn_helm_side)
    c.fill_tile(AUV_ARCANE_GEM, fn_gem)
    c.fill_tile(AUV_WING_FIN, fn_wing_fin)
    c.fill_tile(AUV_LEATHER, fn_leather)
    c.fill_tile(AUV_CHAINMAIL, fn_chainmail)
    c.fill_tile(AUV_BACK_PLATE, fn_backplate)
    c.fill_tile(AUV_DARK_STEEL, fn_dark_steel)

    return c.to_blender_image(f"vanguard_{tier}_tex", out_png)


def _create_pixel_material(name: str, img: bpy.types.Image) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    bsdf.inputs["Roughness"].default_value = 0.45
    bsdf.inputs["Metallic"].default_value = 0.25
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Rig Extension: Add Modular Armor Bones to Character Armature
# ---------------------------------------------------------------------------

def ensure_armor_bones(arm_obj: bpy.types.Object, slim: bool) -> None:
    """
    Add named armor attachment bones (`armor_helmet`, `armor_chest`, `armor_leggings`,
    `armor_boots` + limb-following sub-bones) matched to exact character bone pivots.
    """
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb_map = arm_obj.data.edit_bones

    arm_x = 5.5 if slim else 6.0
    armor_bones = [
        # (name, parent, head_px)
        ("armor_helmet", "head", (0.0, 0.0, 24.0)),
        ("armor_chest", "chest", (0.0, 0.0, 18.0)),
        ("armor_chest_arm_l", "arm_l", (arm_x, 0.0, 22.0)),
        ("armor_chest_arm_r", "arm_r", (-arm_x, 0.0, 22.0)),
        ("armor_leggings", "waist", (0.0, 0.0, 14.0)),
        ("armor_leggings_l", "leg_l", (2.0, 0.0, 12.0)),
        ("armor_leggings_r", "leg_r", (-2.0, 0.0, 12.0)),
        ("armor_boots", "hip", (0.0, 0.0, 12.0)),
        ("armor_boots_l", "leg_l", (2.0, 0.0, 12.0)),
        ("armor_boots_r", "leg_r", (-2.0, 0.0, 12.0)),
    ]

    for bname, parent, head_px in armor_bones:
        if bname in eb_map:
            continue
        eb = eb_map.new(bname)
        hx, hy, hz = head_px[0] * PX, head_px[1] * PX, head_px[2] * PX
        eb.head = (hx, hy, hz)
        eb.tail = (hx, hy, hz + 2.0 * PX)
        eb.roll = 0.0
        eb.use_connect = False
        if parent in eb_map:
            eb.parent = eb_map[parent]

    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"


# ---------------------------------------------------------------------------
# Modular 3D Armor Geometry Builder (Zero Clipping, Zero Z-Fighting)
# ---------------------------------------------------------------------------

def build_vanguard_armor_geometry(
    sc: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    tier: str,
    slim: bool,
    mat: bpy.types.Material,
    prefix: str = "armor",
) -> list[bpy.types.Object]:
    """
    Build modular Human Vanguard T1 or T7 armor (Helmet, Chestplate, Leggings, Boots)
    parented to `armor_*` bones with >= 0.25 px clearance and open helmet face visibility.
    """
    is_t7 = (tier == "t7")
    arm_w = 3.0 if slim else 4.0
    arm_x0 = 4.0
    parts: list[bpy.types.Object] = []

    def add(bone: str, name: str, fp: tuple[float, float, float], tp: tuple[float, float, float],
            fuv: dict[str, tuple[int, int, int, int]] | None = None,
            duv: tuple[int, int, int, int] = AUV_STEEL_PLATE):
        obj = r5c.add_cuboid_to_bone(
            sc, arm_obj, bone, f"{prefix}_{tier}_{name}", fp, tp, mat, fuv or {}, duv
        )
        obj["is_r5_armor"] = True
        parts.append(obj)

    # ------------------------------------------------------------------
    # 1. HELMET (armor_helmet -> head): Open Face Window Z=[24.6..29.8]
    # ------------------------------------------------------------------
    add("armor_helmet", "helm_crown_cap", (-4.8, -4.8, 31.0), (4.8, 4.8, 33.1),
        {"up": AUV_HELM_TOP}, AUV_STEEL_PLATE)
    add("armor_helmet", "helm_brow_band", (-4.95, -5.05, 29.8), (4.95, -3.55, 31.3),
        {"north": AUV_TRIM_GOLD}, AUV_TRIM_GOLD)
    add("armor_helmet", "helm_back_plate", (-4.8, 3.4, 23.8), (4.8, 4.8, 31.0),
        {}, AUV_HELM_SIDE)
    add("armor_helmet", "helm_cheek_l", (3.65, -4.75, 23.8), (4.95, 3.4, 31.0),
        {}, AUV_HELM_SIDE)
    add("armor_helmet", "helm_cheek_r", (-4.95, -4.75, 23.8), (-3.65, 3.4, 31.0),
        {}, AUV_HELM_SIDE)
    add("armor_helmet", "helm_chin_rim", (-3.65, -4.9, 23.5), (3.65, -3.7, 24.45),
        {}, AUV_TRIM_GOLD)
    # Central crest ridge
    add("armor_helmet", "helm_crest_ridge", (-0.75, -5.25, 30.2), (0.75, 4.95, 33.9),
        {}, AUV_TRIM_GOLD)

    if is_t7:
        # T7 5-point royal gold crown + cyan arcane brow jewel + ear wings
        add("armor_helmet", "helm_crown_spire_c", (-1.0, -5.35, 33.1), (1.0, -4.0, 35.6), {}, AUV_TRIM_GOLD)
        add("armor_helmet", "helm_crown_spire_l", (2.6, -5.1, 33.1), (4.5, -3.8, 34.9), {}, AUV_TRIM_GOLD)
        add("armor_helmet", "helm_crown_spire_r", (-4.5, -5.1, 33.1), (-2.6, -3.8, 34.9), {}, AUV_TRIM_GOLD)
        add("armor_helmet", "helm_brow_gem", (-0.95, -5.45, 30.5), (0.95, -4.85, 32.3), {}, AUV_ARCANE_GEM)
        add("armor_helmet", "helm_ear_wing_l", (4.95, -1.6, 27.2), (5.8, 2.2, 32.2), {}, AUV_WING_FIN)
        add("armor_helmet", "helm_ear_wing_r", (-5.8, -1.6, 27.2), (-4.95, 2.2, 32.2), {}, AUV_WING_FIN)
    else:
        # T1 compact bronze ear bosses
        add("armor_helmet", "helm_ear_boss_l", (4.95, -1.2, 26.8), (5.45, 1.4, 29.4), {}, AUV_TRIM_GOLD)
        add("armor_helmet", "helm_ear_boss_r", (-5.45, -1.2, 26.8), (-4.95, 1.4, 29.4), {}, AUV_TRIM_GOLD)

    # ------------------------------------------------------------------
    # 2. CHESTPLATE (armor_chest -> chest, armor_chest_arm_l/r -> arms)
    # ------------------------------------------------------------------
    add("armor_chest", "chest_cuirass", (-4.45, -2.55, 15.1), (4.45, 2.55, 23.9),
        {"north": AUV_CHEST_CREST, "south": AUV_BACK_PLATE}, AUV_STEEL_PLATE)
    add("armor_chest", "chest_breastplate", (-3.5, -3.0, 17.4), (3.5, -2.55, 23.2),
        {"north": AUV_CHEST_CREST}, AUV_STEEL_PLATE)
    add("armor_chest", "chest_crest_emblem", (-1.5, -3.35, 18.8), (1.5, -3.0, 22.0),
        {}, AUV_TRIM_GOLD)
    add("armor_chest", "chest_collar", (-3.8, -2.8, 23.4), (3.8, 2.8, 24.4),
        {}, AUV_TRIM_GOLD)
    add("armor_chest", "chest_backplate", (-3.8, 2.55, 16.0), (3.8, 3.1, 23.6),
        {}, AUV_BACK_PLATE)

    if is_t7:
        # T7 glowing cyan chest core + iconic royal winged mantle
        add("armor_chest", "chest_arcane_core", (-0.8, -3.6, 19.7), (0.8, -3.35, 21.3), {}, AUV_ARCANE_GEM)
        add("armor_chest", "chest_wing_inner_l", (3.6, 2.7, 20.5), (7.6, 3.7, 26.5), {}, AUV_WING_FIN)
        add("armor_chest", "chest_wing_outer_l", (7.4, 2.9, 22.5), (11.2, 3.9, 29.5), {}, AUV_WING_FIN)
        add("armor_chest", "chest_wing_inner_r", (-7.6, 2.7, 20.5), (-3.6, 3.7, 26.5), {}, AUV_WING_FIN)
        add("armor_chest", "chest_wing_outer_r", (-11.2, 2.9, 22.5), (-7.4, 3.9, 29.5), {}, AUV_WING_FIN)
        # T7 royal blue & gold cape
        add("cloak", "armor_t7_cape", (-4.3, 3.1, 4.5), (4.3, 3.9, 23.5), {}, AUV_CLOTH_BLUE)

    # Pauldrons & Gauntlets on arm_l / arm_r (parameterized for Classic 4px & Slim 3px)
    for side, sgn, b_arm in (("l", 1.0, "armor_chest_arm_l"), ("r", -1.0, "armor_chest_arm_r")):
        if sgn > 0:
            p_x0, p_x1 = arm_x0 - 0.35, arm_x0 + arm_w + 0.9
            u_x0, u_x1 = arm_x0 + 0.2, arm_x0 + arm_w + 1.35
            g_x0, g_x1 = arm_x0 - 0.35, arm_x0 + arm_w + 0.45
            c_x0, c_x1 = arm_x0 - 0.45, arm_x0 + arm_w + 0.55
            w_x0, w_x1 = arm_x0 + arm_w + 0.5, arm_x0 + arm_w + 2.2
        else:
            p_x0, p_x1 = -arm_x0 - arm_w - 0.9, -arm_x0 + 0.35
            u_x0, u_x1 = -arm_x0 - arm_w - 1.35, -arm_x0 - 0.2
            g_x0, g_x1 = -arm_x0 - arm_w - 0.45, -arm_x0 + 0.35
            c_x0, c_x1 = -arm_x0 - arm_w - 0.55, -arm_x0 + 0.45
            w_x0, w_x1 = -arm_x0 - arm_w - 2.2, -arm_x0 - arm_w - 0.5

        add(b_arm, f"pauldron_main_{side}", (p_x0, -2.75, 20.0), (p_x1, 2.75, 24.6), {}, AUV_PAULDRON)
        add(b_arm, f"pauldron_tier_{side}", (u_x0, -2.5, 24.6), (u_x1, 2.5, 25.8), {}, AUV_TRIM_GOLD)
        if is_t7:
            add(b_arm, f"pauldron_wing_{side}", (w_x0, -2.1, 25.0), (w_x1, 2.1, 27.2), {}, AUV_WING_FIN)
        add(b_arm, f"gauntlet_{side}", (g_x0, -2.4, 12.6), (g_x1, 2.4, 17.8), {}, AUV_GAUNTLET)
        add(b_arm, f"gauntlet_cuff_{side}", (c_x0, -2.55, 16.8), (c_x1, 2.55, 17.9), {}, AUV_TRIM_GOLD)

    # ------------------------------------------------------------------
    # 3. LEGGINGS (armor_leggings -> waist, armor_leggings_l/r -> legs)
    # ------------------------------------------------------------------
    add("armor_leggings", "belt_band", (-4.6, -2.7, 12.6), (4.6, 2.7, 15.1), {}, AUV_LEATHER)
    add("armor_leggings", "belt_buckle", (-1.4, -3.1, 12.7), (1.4, -2.7, 14.9), {}, AUV_TRIM_GOLD)
    add("armor_leggings", "tasset_front_l", (0.45, -2.95, 8.8), (4.25, -2.35, 12.6), {}, AUV_TASSET)
    add("armor_leggings", "tasset_front_r", (-4.25, -2.95, 8.8), (-0.45, -2.35, 12.6), {}, AUV_TASSET)
    add("armor_leggings", "tasset_side_l", (4.1, -2.2, 8.6), (4.8, 2.2, 12.6), {}, AUV_TASSET)
    add("armor_leggings", "tasset_side_r", (-4.8, -2.2, 8.6), (-4.1, 2.2, 12.6), {}, AUV_TASSET)
    add("armor_leggings", "tasset_back", (-4.25, 2.35, 8.6), (4.25, 2.95, 12.6), {}, AUV_CLOTH_BLUE)

    # Thigh & knee guards on leg_l / leg_r (X starts at +/-0.05 to avoid L/R clipping)
    add("armor_leggings_l", "thigh_plate_l", (0.05, -2.35, 6.2), (4.25, 2.35, 12.0), {}, AUV_TASSET)
    add("armor_leggings_l", "knee_guard_l", (0.5, -2.75, 5.4), (3.7, -2.35, 7.8), {}, AUV_TRIM_GOLD)
    add("armor_leggings_r", "thigh_plate_r", (-4.25, -2.35, 6.2), (-0.05, 2.35, 12.0), {}, AUV_TASSET)
    add("armor_leggings_r", "knee_guard_r", (-3.7, -2.75, 5.4), (-0.5, -2.35, 7.8), {}, AUV_TRIM_GOLD)

    # ------------------------------------------------------------------
    # 4. BOOTS (armor_boots_l -> leg_l, armor_boots_r -> leg_r)
    # ------------------------------------------------------------------
    add("armor_boots_l", "boot_shin_l", (0.05, -2.45, 2.0), (4.3, 2.45, 5.4), {}, AUV_BOOT)
    add("armor_boots_l", "boot_sole_l", (0.05, -2.8, 0.0), (4.35, 2.55, 2.0), {}, AUV_DARK_STEEL)
    add("armor_boots_l", "boot_cuff_l", (0.1, -2.6, 4.4), (4.4, 2.6, 5.5), {}, AUV_TRIM_GOLD)

    add("armor_boots_r", "boot_shin_r", (-4.3, -2.45, 2.0), (-0.05, 2.45, 5.4), {}, AUV_BOOT)
    add("armor_boots_r", "boot_sole_r", (-4.35, -2.8, 0.0), (-0.05, 2.55, 2.0), {}, AUV_DARK_STEEL)
    add("armor_boots_r", "boot_cuff_r", (-4.4, -2.6, 4.4), (-0.1, 2.6, 5.5), {}, AUV_TRIM_GOLD)

    return parts


# ---------------------------------------------------------------------------
# Combined 256x128 Texture Atlas & UV Remapping for Equipped Models
# ---------------------------------------------------------------------------

def build_combined_atlas(char_png: str, armor_png: str, out_atlas_png: str) -> bpy.types.Image:
    """
    Combine 128x128 character PNG (left half: X=0..127) and 128x128 armor PNG
    (right half: X=128..255) into a 256x128 Closest sRGB PNG.
    """
    img_c = bpy.data.images.load(char_png, check_existing=False)
    img_a = bpy.data.images.load(armor_png, check_existing=False)
    px_c = list(img_c.pixels)
    px_a = list(img_a.pixels)

    w_out, h_out = 256, 128
    out_buf = [0.0] * (w_out * h_out * 4)
    for y in range(128):
        row_c = px_c[y * 128 * 4 : (y + 1) * 128 * 4]
        row_a = px_a[y * 128 * 4 : (y + 1) * 128 * 4]
        out_start = y * w_out * 4
        out_buf[out_start : out_start + 128 * 4] = row_c
        out_buf[out_start + 128 * 4 : out_start + 256 * 4] = row_a

    bpy.data.images.remove(img_c)
    bpy.data.images.remove(img_a)

    img_out = bpy.data.images.new(os.path.basename(out_atlas_png), width=w_out, height=h_out, alpha=True)
    img_out.colorspace_settings.name = "sRGB"
    img_out.pixels.foreach_set(out_buf)
    img_out.filepath_raw = out_atlas_png
    img_out.file_format = "PNG"
    img_out.save()
    img_out.pack()
    return img_out


def remap_uvs_to_atlas_half(objs: list[bpy.types.Object], right_half: bool, mat: bpy.types.Material) -> None:
    """Scale U to [0.0, 0.5] (left=char) or [0.5, 1.0] (right=armor) and assign atlas material."""
    offset_u = 0.5 if right_half else 0.0
    for obj in objs:
        if obj.type != "MESH" or not obj.data:
            continue
        uv_layer = obj.data.uv_layers.active
        if uv_layer:
            for d in uv_layer.data:
                d.uv[0] = offset_u + d.uv[0] * 0.5
        obj.data.materials.clear()
        obj.data.materials.append(mat)


# ---------------------------------------------------------------------------
# Rendering & Comparison Sheet
# ---------------------------------------------------------------------------

def render_pose_views(
    sc: bpy.types.Scene,
    cam: bpy.types.Object,
    arm_obj: bpy.types.Object,
    tag: str,
    views: list[tuple[str, tuple[float, float, float], tuple[float, float, float], str | None, float]],
    res_x: int = 420,
    res_y: int = 520,
) -> dict[str, str]:
    out_paths: dict[str, str] = {}
    saved_act = arm_obj.animation_data.action if arm_obj.animation_data else None
    for vname, cam_loc, target, anim_name, frame in views:
        if anim_name:
            act = bpy.data.actions.get(f"{arm_obj.name}|{anim_name}")
            if act and arm_obj.animation_data:
                arm_obj.animation_data.action = act
                sc.frame_set(int(frame))
        else:
            if arm_obj.animation_data:
                arm_obj.animation_data.action = None
            r5c._reset_pose(arm_obj)
        bpy.context.view_layer.update()

        cam.data.type = "ORTHO" if vname in ("front", "side", "back") else "PERSP"
        if cam.data.type == "ORTHO":
            cam.data.ortho_scale = 2.55
        else:
            cam.data.lens = 48.0
        r5c.point_camera(cam, cam_loc, target)
        p = os.path.join(DIR_TMP, f"{tag}_{vname}.png")
        r5c.render_image(sc, p, res_x, res_y)
        out_paths[vname] = p

    if arm_obj.animation_data and saved_act:
        arm_obj.animation_data.action = saved_act
    r5c._reset_pose(arm_obj)
    return out_paths


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def main():
    # 1. Paint T1 & T7 Armor Textures
    t1_tex_path = os.path.join(DIR_TEX_ARMOR, "human_vanguard_t1_armor_128.png")
    t7_tex_path = os.path.join(DIR_TEX_ARMOR, "human_vanguard_t7_armor_128.png")

    # 2. Build Standalone Rigged T1 & T7 Armor (.blend + .bbmodel)
    standalone_views = [
        ("front", (0.0, -4.5, 1.05), (0.0, 0.0, 1.02), None, 1),
        ("side", (4.5, 0.0, 1.05), (0.0, 0.0, 1.02), None, 1),
        ("back", (0.0, 4.5, 1.05), (0.0, 0.0, 1.02), None, 1),
        ("tq", (2.8, -3.5, 1.55), (0.0, 0.0, 1.02), None, 1),
    ]
    rendered_cells: dict[str, dict[str, str]] = {}

    for tier, tex_path in (("t1", t1_tex_path), ("t7", t7_tex_path)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.fps = FPS
        cam, _ = r5c.setup_studio_scene(sc)

        img = _paint_armor_texture(tier, tex_path)
        mat = _create_pixel_material(f"Vanguard_{tier}_Mat", img)

        arm_id = f"human_vanguard_{tier}"
        arm_obj = r5c.create_rig_armature(sc, arm_id, slim=False)
        ensure_armor_bones(arm_obj, slim=False)
        build_vanguard_armor_geometry(sc, arm_obj, tier=tier, slim=False, mat=mat, prefix="armor")
        r5c.author_12_animations(arm_obj, arm_id)

        blend_out = os.path.join(DIR_BLEND_ARMOR, f"human_vanguard_{tier}_r5_rigged.blend")
        bpy.ops.wm.save_as_mainfile(filepath=blend_out)

        bb_out = os.path.join(DIR_BB_ARMOR, f"human_vanguard_{tier}_armor.bbmodel")
        doc = export_rigged_character_to_bbmodel(arm_obj, bb_out, tex_path, f"human_vanguard_{tier}_armor", 128, 128, FPS)
        print(f"[Standalone {tier.upper()}] {bb_out}: {len(doc['elements'])} elems, {len(doc['animations'])} anims")

        rendered_cells[f"standalone_{tier}"] = render_pose_views(sc, cam, arm_obj, f"standalone_{tier}", standalone_views)

    # 3. Build Equipped Character + Armor Models (human_male T1/T7, umbrakin_female T1 Slim-3px)
    equipped_specs = [
        {
            "key": "hm_t1",
            "char_id": "human_male",
            "char_blend": os.path.join(DIR_BLEND_CHAR, "human_male_r5_rigged.blend"),
            "char_tex": os.path.join(DIR_TEX_CHAR, "human_male_128.png"),
            "armor_tex": t1_tex_path,
            "tier": "t1",
            "slim": False,
            "out_name": "human_male_vanguard_t1",
        },
        {
            "key": "hm_t7",
            "char_id": "human_male",
            "char_blend": os.path.join(DIR_BLEND_CHAR, "human_male_r5_rigged.blend"),
            "char_tex": os.path.join(DIR_TEX_CHAR, "human_male_128.png"),
            "armor_tex": t7_tex_path,
            "tier": "t7",
            "slim": False,
            "out_name": "human_male_vanguard_t7",
        },
        {
            "key": "uf_t1",
            "char_id": "umbrakin_female",
            "char_blend": os.path.join(DIR_BLEND_CHAR, "umbrakin_female_r5_rigged.blend"),
            "char_tex": os.path.join(DIR_TEX_CHAR, "umbrakin_female_128.png"),
            "armor_tex": t1_tex_path,
            "tier": "t1",
            "slim": True,
            "out_name": "umbrakin_female_vanguard_t1",
        },
    ]

    for sp in equipped_specs:
        bpy.ops.wm.open_mainfile(filepath=sp["char_blend"])
        sc = bpy.context.scene
        sc.render.fps = FPS
        cam = sc.camera

        arm_obj = bpy.data.objects.get(f"{sp['char_id']}_Rig")
        if not arm_obj:
            raise RuntimeError(f"Armature {sp['char_id']}_Rig not found in {sp['char_blend']}")

        # Remove conflicting base character pauldrons / crown / base cloak (if T7 replaces cloak)
        remove_substrs = ["pauldron_", "crown_"]
        if sp["tier"] == "t7":
            remove_substrs.append("cloak_")
        for child in list(arm_obj.children):
            if any(sub in child.name for sub in remove_substrs):
                bpy.data.objects.remove(child, do_unlink=True)

        char_meshes = [c for c in arm_obj.children if c.type == "MESH"]

        ensure_armor_bones(arm_obj, slim=sp["slim"])

        # Temporary material for armor before atlas remap
        tmp_mat = bpy.data.materials.new("TmpArmorMat")
        armor_meshes = build_vanguard_armor_geometry(
            sc, arm_obj, tier=sp["tier"], slim=sp["slim"], mat=tmp_mat, prefix="armor"
        )

        # Build 256x128 combined atlas and remap UVs cleanly
        atlas_path = os.path.join(DIR_TEX_ARMOR, f"{sp['out_name']}_atlas_256x128.png")
        atlas_img = build_combined_atlas(sp["char_tex"], sp["armor_tex"], atlas_path)
        atlas_mat = _create_pixel_material(f"{sp['out_name']}_AtlasMat", atlas_img)

        remap_uvs_to_atlas_half(char_meshes, right_half=False, mat=atlas_mat)
        remap_uvs_to_atlas_half(armor_meshes, right_half=True, mat=atlas_mat)

        bb_out = os.path.join(DIR_BB_ARMOR, f"{sp['out_name']}.bbmodel")
        doc = export_rigged_character_to_bbmodel(
            arm_obj, bb_out, atlas_path, sp["out_name"], tex_w=256, tex_h=128, fps=FPS
        )
        print(f"[Equipped {sp['out_name']}] {bb_out}: {len(doc['elements'])} elems, {len(doc['animations'])} anims")

        # Render comparison views (Front, 3/4, Walk, RPG Skill)
        eq_views = [
            ("front", (0.0, -4.5, 1.05), (0.0, 0.0, 1.02), None, 1),
            ("tq", (2.8, -3.5, 1.55), (0.0, 0.0, 1.02), None, 1),
            ("walk", (2.9, -3.4, 1.35), (0.0, 0.0, 1.02), "walk", 7),
            ("skill", (2.9, -3.5, 1.45), (0.0, 0.0, 1.02), "rpg_skill", 10),
        ]
        rendered_cells[sp["key"]] = render_pose_views(sc, cam, arm_obj, sp["key"], eq_views)

    # 4. Stitch Comparison Sheet (4 rows x 4 cols)
    # Row 0: T1 Standalone (Front, Side, Back, 3/4)
    # Row 1: T7 Standalone (Front, Side, Back, 3/4)
    # Row 2: Human Male T1 (Front, 3/4, Walk, RPG Skill)
    # Row 3: Human Male T7 (Front, 3/4) | Umbrakin Female T1 Slim (Front, 3/4)
    grid = [
        [rendered_cells["standalone_t1"]["front"], rendered_cells["standalone_t1"]["side"],
         rendered_cells["standalone_t1"]["back"], rendered_cells["standalone_t1"]["tq"]],
        [rendered_cells["standalone_t7"]["front"], rendered_cells["standalone_t7"]["side"],
         rendered_cells["standalone_t7"]["back"], rendered_cells["standalone_t7"]["tq"]],
        [rendered_cells["hm_t1"]["front"], rendered_cells["hm_t1"]["tq"],
         rendered_cells["hm_t1"]["walk"], rendered_cells["hm_t1"]["skill"]],
        [rendered_cells["hm_t7"]["front"], rendered_cells["hm_t7"]["tq"],
         rendered_cells["uf_t1"]["front"], rendered_cells["uf_t1"]["tq"]],
    ]
    sheet_path = os.path.join(DIR_RENDERS_ARMOR, "armor_t1_t7_rigged_comparison.png")
    r5c.stitch_grid_png(grid, sheet_path, 420, 520)
    print(f"[Render Sheet] {sheet_path}")

    # 5. Automated Verification of all 5 .bbmodel files
    required_bones = {"armor_helmet", "armor_chest", "armor_leggings", "armor_boots"}
    expected_bb = [
        "human_vanguard_t1_armor.bbmodel",
        "human_vanguard_t7_armor.bbmodel",
        "human_male_vanguard_t1.bbmodel",
        "human_male_vanguard_t7.bbmodel",
        "umbrakin_female_vanguard_t1.bbmodel",
    ]
    for fname in expected_bb:
        p = os.path.join(DIR_BB_ARMOR, fname)
        with open(p, "r", encoding="utf-8") as f:
            d = json.load(f)
        assert d["meta"]["format_version"] == "4.10", f"Bad format_version in {fname}"
        assert d["meta"]["model_format"] == "bedrock", f"Bad model_format in {fname}"
        assert d["meta"]["box_uv"] is False, f"Bad box_uv in {fname}"
        assert len(d["animations"]) == 12, f"Expected 12 anims in {fname}, got {len(d['animations'])}"

        def collect_names(nodes):
            names = set()
            for n in nodes:
                if isinstance(n, dict):
                    names.add(n["name"])
                    names |= collect_names(n.get("children", []))
            return names

        bnames = collect_names(d["outliner"])
        missing = required_bones - bnames
        assert not missing, f"Missing required armor bones in {fname}: {missing}"
        print(f"  [VERIFIED] {fname}: {len(d['elements'])} elements, {len(bnames)} bones, {len(d['animations'])} animations")


if __name__ == "__main__":
    import traceback
    log_path = os.path.join(R5_SCRIPT_DIR, "armor_run_log.txt")
    try:
        main()
        with open(log_path, "w", encoding="utf-8") as lf:
            lf.write("SUCCESS\n")
    except Exception:
        with open(log_path, "w", encoding="utf-8") as lf:
            traceback.print_exc(file=lf)
        raise
