"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Batch 4 Medieval Soldiers & Ranged (V3 High-Detail)
  1. valthera_fallen_militia       (Normal · HUMANOID_MOB · Fallen Valthera Militia)
  2. valthera_hollow_archer        (Normal · HUMANOID_MOB · Watchtower Skirmisher)
  3. valthera_hollow_sharpshooter  (Elite  · HUMANOID_MOB · Gale-Eye Arbalist)
  4. valthera_runic_warden_corrupt (Elite  · HUMANOID_MOB · Shattered Banneret)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import bpy

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from build_valthera_mob_pilots import (  # noqa: E402
    add_angled_cuboid,
    author_animations,
    clear_scene,
    create_armature,
    export_angled_bbmodel,
    make_atlas_material,
    render_4_views,
    setup_studio,
    tile,
)


def _std_humanoid_clips(arm_r_idle=-14, arm_l_idle=-16, attack_r=-110):
    return {
        "idle": [
            (1, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (arm_r_idle, 0, 0)}, "arm_l": {"rot": (arm_l_idle, 0, 0)}, "cloak": {"rot": (5, 0, 0)}}),
            (17, {"chest": {"rot": (7, 0, 0)}, "arm_r": {"rot": (arm_r_idle + 4, 0, 0)}, "arm_l": {"rot": (arm_l_idle + 4, 0, 0)}, "cloak": {"rot": (11, 0, 0)}}),
            (33, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (arm_r_idle, 0, 0)}, "arm_l": {"rot": (arm_l_idle, 0, 0)}, "cloak": {"rot": (5, 0, 0)}}),
        ],
        "walk": [
            (1, {"leg_l": {"rot": (24, 0, 0)}, "leg_r": {"rot": (-24, 0, 0)}, "arm_l": {"rot": (-18, 0, 0)}, "arm_r": {"rot": (8, 0, 0)}, "cloak": {"rot": (14, 0, 0)}}),
            (11, {"hip": {"loc": (0, 0, 0.5)}, "leg_l": {"rot": (-24, 0, 0)}, "leg_r": {"rot": (24, 0, 0)}, "arm_l": {"rot": (8, 0, 0)}, "arm_r": {"rot": (-18, 0, 0)}, "cloak": {"rot": (20, 0, 0)}}),
            (21, {"hip": {"loc": (0, 0, 0)}, "leg_l": {"rot": (24, 0, 0)}, "leg_r": {"rot": (-24, 0, 0)}, "arm_l": {"rot": (-18, 0, 0)}, "arm_r": {"rot": (8, 0, 0)}, "cloak": {"rot": (14, 0, 0)}}),
        ],
        "attack": [
            (1, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (arm_r_idle, 0, 0)}}),
            (7, {"chest": {"rot": (-10, 0, -22)}, "arm_r": {"rot": (attack_r, 0, -14)}, "arm_l": {"rot": (-32, 0, 12)}}),
            (13, {"chest": {"rot": (16, 0, 26)}, "arm_r": {"rot": (18, 0, 22)}, "arm_l": {"rot": (10, 0, -10)}}),
            (20, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (arm_r_idle, 0, 0)}, "arm_l": {"rot": (arm_l_idle, 0, 0)}}),
        ],
        "hurt": [
            (1, {"chest": {"rot": (4, 0, 0)}}),
            (4, {"chest": {"rot": (-16, 0, 12)}, "head": {"rot": (-18, 0, -10)}}),
            (10, {"chest": {"rot": (4, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
        ],
        "death": [
            (1, {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (4, 0, 0)}}),
            (10, {"hip": {"loc": (0, 1.8, -5.0)}, "chest": {"rot": (32, 0, 10)}, "leg_l": {"rot": (-50, 0, 0)}, "leg_r": {"rot": (-50, 0, 0)}}),
            (20, {"hip": {"loc": (0, 2.8, -10.2)}, "chest": {"rot": (80, 0, 14)}, "leg_l": {"rot": (-82, 0, 0)}, "leg_r": {"rot": (-78, 0, 0)}}),
        ],
    }


def build_militia(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_fallen_militia"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.68, metallic=0.25)

    arm = create_armature(sc, "Militia", [
        ("root", None, (0, 0, 0)), ("hip", "root", (0, 0, 12.0)), ("waist", "hip", (0, 0, 15.5)),
        ("chest", "waist", (0, 0, 19.5)), ("head", "chest", (0, 0, 27.0)),
        ("arm_l", "chest", (6.0, 0, 25.0)), ("arm_r", "chest", (-6.0, 0, 25.0)),
        ("offhand_l", "arm_l", (7.6, -1.5, 16.5)), ("weapon_r", "arm_r", (-7.0, -2.5, 15.0)),
        ("leg_l", "hip", (2.4, 0, 12.0)), ("leg_r", "hip", (-2.4, 0, 12.0)), ("cloak", "chest", (0, 2.6, 26.0)),
    ])
    uv_face, uv_steel, uv_lth, uv_tab = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_buckler, uv_blade, uv_oak, uv_bronze = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_lth, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"mil_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Articulated Militia Legs: cuisses, contoured shins, angled knees, beveled boots
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 2.4 * sgn
        add(bnm, f"thigh_{side}", (cx - 1.8, -1.9, 6.8), (cx + 1.8, 1.9, 12.2), uv_lth, rot=(0, -3 * sgn, 0), orig=(cx, 0, 12.0))
        add(bnm, f"shin_{side}", (cx - 1.75, -1.9, 2.2), (cx + 1.75, 1.9, 7.2), uv_steel, rot=(4, -2 * sgn, 0), orig=(cx, 0, 7.0))
        add(bnm, f"shin_r_{side}", (cx - 0.55, -2.4, 2.6), (cx + 0.55, -1.7, 6.8), uv_bronze, rot=(4, -2 * sgn, 0), orig=(cx, -2.0, 4.7))
        add(bnm, f"knee_{side}", (cx - 1.65, -2.8, 6.0), (cx + 1.65, -1.6, 8.8), uv_steel, {"up": uv_bronze}, rot=(16, 0, 0), orig=(cx, -2.1, 7.4))
        add(bnm, f"boot_{side}", (cx - 1.9, -3.0, 0.0), (cx + 1.9, 2.2, 2.4), uv_lth, {"up": uv_steel})
        add(bnm, f"boot_toe_{side}", (cx - 1.4, -3.9, 0.0), (cx + 1.4, -2.7, 1.6), uv_steel, rot=(14, 0, 0), orig=(cx, -3.0, 0.8))

    # Tapered Waist + Belt + Flared Tassets + 2-Panel Split Tabard + V-Beveled Breastplate
    add("hip", "pelvis", (-4.0, -2.2, 11.8), (4.0, 2.2, 15.6), uv_lth)
    add("hip", "belt", (-4.4, -2.6, 14.0), (4.4, 2.6, 15.6), uv_oak, {"north": uv_bronze})
    add("hip", "buckle", (-1.1, -3.0, 13.8), (1.1, -2.3, 15.8), uv_bronze)
    add("hip", "tabard_f1", (-2.3, -2.8, 10.0), (2.3, -2.2, 14.4), uv_tab, rot=(-6, 0, 0), orig=(0, -2.5, 14.2))
    add("hip", "tabard_f2", (-1.9, -3.2, 6.2), (1.9, -2.6, 10.4), uv_tab, rot=(-14, 0, 0), orig=(0, -2.9, 10.2))
    add("hip", "tasset_l1", (3.6, -2.3, 9.4), (5.0, 2.3, 14.4), uv_lth, {"east": uv_steel}, rot=(0, 18, 0), orig=(4.0, 0, 14.2))
    add("hip", "tasset_r1", (-5.0, -2.3, 9.4), (-3.6, 2.3, 14.4), uv_lth, {"west": uv_steel}, rot=(0, -18, 0), orig=(-4.0, 0, 14.2))
    add("waist", "waist_c", (-3.9, -2.2, 15.4), (3.9, 2.2, 19.6), uv_lth, {"north": uv_tab})
    add("chest", "cuirass", (-4.6, -2.6, 19.4), (4.6, 2.6, 26.8), uv_lth, {"north": uv_tab})
    add("chest", "breast_l", (0.2, -3.4, 20.2), (4.3, -2.2, 26.2), uv_steel, rot=(6, 0, -12), orig=(2.2, -2.8, 23.2))
    add("chest", "breast_r", (-4.3, -3.4, 20.2), (-0.2, -2.2, 26.2), uv_steel, rot=(6, 0, 12), orig=(-2.2, -2.8, 23.2))
    add("chest", "gorget_f", (-3.8, -3.5, 25.8), (3.8, -1.8, 27.6), uv_steel, rot=(18, 0, 0), orig=(0, -2.6, 26.7))
    add("chest", "gorget_b", (-3.8, 1.8, 26.0), (3.8, 3.4, 27.6), uv_steel, rot=(-16, 0, 0), orig=(0, 2.6, 26.8))

    # Double-Layered Asymmetric Militia Pauldrons + Elbow Guards + Gauntlets
    add("arm_l", "pad_l1", (4.4, -2.9, 24.2), (8.8, 2.9, 27.2), uv_steel, rot=(0, -20, 0), orig=(5.0, 0, 26.2))
    add("arm_l", "pad_l2", (5.6, -2.5, 22.0), (9.2, 2.5, 24.6), uv_lth, rot=(0, -32, 0), orig=(6.2, 0, 24.2))
    add("arm_l", "arm_l_u", (4.8, -1.9, 18.8), (8.0, 1.9, 24.4), uv_lth, rot=(0, -6, 0), orig=(6.2, 0, 24.0))
    add("arm_l", "couter_l", (6.2, -1.5, 17.8), (8.6, 2.2, 20.0), uv_steel, rot=(-10, -20, 0), orig=(7.4, 0.3, 18.9))
    add("arm_l", "gaunt_l", (5.0, -2.1, 14.0), (8.2, 2.1, 19.2), uv_steel, rot=(-10, 0, 0), orig=(6.6, 0, 19.0))
    add("arm_r", "pad_r1", (-8.8, -2.9, 24.2), (-4.4, 2.9, 27.2), uv_lth, {"up": uv_steel}, rot=(0, 20, 0), orig=(-5.0, 0, 26.2))
    add("arm_r", "pad_r2", (-9.2, -2.5, 22.0), (-5.6, 2.5, 24.6), uv_steel, rot=(0, 32, 0), orig=(-6.2, 0, 24.2))
    add("arm_r", "arm_r_u", (-8.0, -1.9, 18.8), (-4.8, 1.9, 24.4), uv_lth, rot=(0, 6, 0), orig=(-6.2, 0, 24.0))
    add("arm_r", "couter_r", (-8.6, -1.5, 17.8), (-6.2, 2.2, 20.0), uv_steel, rot=(-10, 20, 0), orig=(-7.4, 0.3, 18.9))
    add("arm_r", "gaunt_r", (-8.2, -2.1, 14.0), (-5.0, 2.1, 19.2), uv_steel, rot=(-14, 0, 0), orig=(-6.6, 0, 19.0))

    # Sculpted Cracked Iron Kettle Helm (beveled dome + riveted cheek straps + asymmetric chipped brim!)
    add("head", "helm_core", (-3.8, -3.8, 27.2), (3.8, 3.8, 34.4), uv_steel, {"north": uv_face})
    add("head", "helm_dome", (-3.2, -3.2, 34.2), (3.2, 3.2, 35.8), uv_steel)
    add("head", "helm_cheek_l", (3.0, -4.2, 27.4), (4.2, -0.8, 32.0), uv_lth, rot=(0, 8, -12), orig=(3.6, -2.5, 29.7))
    add("head", "helm_cheek_r", (-4.2, -4.2, 27.4), (-3.0, -0.8, 32.0), uv_lth, rot=(0, -8, 12), orig=(-3.6, -2.5, 29.7))
    add("head", "kettle_brim_f", (-5.0, -5.2, 32.0), (4.6, -3.4, 33.4), uv_steel, rot=(16, 0, -4), orig=(0, -4.2, 32.7))
    add("head", "kettle_brim_b", (-4.8, 3.4, 32.0), (4.8, 5.2, 33.4), uv_steel, rot=(-18, 0, 0), orig=(0, 4.2, 32.7))
    add("head", "kettle_brim_l", (3.4, -4.4, 32.0), (5.0, 4.4, 33.4), uv_steel, rot=(0, -16, 0), orig=(4.2, 0, 32.7))
    add("head", "kettle_brim_r", (-4.6, -3.0, 32.0), (-3.4, 4.2, 33.4), uv_steel, rot=(0, 16, 0), orig=(-4.0, 0.5, 32.7))

    # Octagonal Banded Wooden Buckler + Notched Militia Shortsword
    add("offhand_l", "buckler_main", (8.4, -4.4, 13.6), (9.6, 2.4, 20.4), uv_buckler, rot=(0, -8, 0), orig=(9.0, -1.0, 17.0))
    add("offhand_l", "buckler_diag", (8.5, -4.0, 14.0), (9.5, 2.0, 20.0), uv_buckler, rot=(45, -8, 0), orig=(9.0, -1.0, 17.0))
    add("offhand_l", "buckler_boss", (9.3, -2.2, 15.8), (10.3, 0.2, 18.2), uv_steel, rot=(45, -8, 0), orig=(9.7, -1.0, 17.0))
    add("weapon_r", "sw_pommel", (-7.4, -0.6, 14.2), (-6.0, 0.8, 15.6), uv_bronze, rot=(45, 0, 0), orig=(-6.7, 0.1, 14.9))
    add("weapon_r", "sw_grip", (-7.2, -4.6, 14.3), (-6.2, -0.4, 15.5), uv_oak)
    add("weapon_r", "sw_guard_u", (-7.4, -5.8, 15.2), (-6.0, -4.4, 18.2), uv_steel, rot=(-20, 0, 0), orig=(-6.7, -5.0, 15.4))
    add("weapon_r", "sw_guard_d", (-7.4, -5.8, 11.6), (-6.0, -4.4, 14.6), uv_steel, rot=(20, 0, 0), orig=(-6.7, -5.0, 14.4))
    add("weapon_r", "sw_blade1", (-7.1, -15.4, 13.8), (-6.3, -5.6, 16.0), uv_blade)
    add("weapon_r", "sw_tip", (-7.0, -19.2, 14.3), (-6.4, -15.2, 15.5), uv_blade)
    add("cloak", "cape_1", (-4.6, 2.8, 18.0), (4.6, 3.6, 26.2), uv_tab, rot=(10, 0, 0), orig=(0, 3.1, 26.0))
    add("cloak", "cape_2", (-5.0, 4.0, 11.4), (5.0, 4.8, 18.4), uv_tab, rot=(18, 0, 0), orig=(0, 4.3, 18.2))
    add("cloak", "cape_hl", (0.2, 5.2, 7.2), (5.2, 6.0, 11.8), uv_tab, rot=(24, -6, 6), orig=(2.7, 5.6, 11.6))
    add("cloak", "cape_hr", (-5.2, 5.2, 8.2), (-0.2, 6.0, 11.8), uv_tab, rot=(20, 6, -6), orig=(-2.7, 5.6, 11.6))

    anims = author_animations(arm, _std_humanoid_clips())
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    blend_path = MOB_ROOT / "blender" / f"{cid}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
    bb_doc = export_angled_bbmodel(arm, bb_path, tex, cid)
    return {"mob_id": cid, "tier": "Normal", "archetype": "HUMANOID_MOB", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_archer(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_hollow_archer"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.84, metallic=0.08)

    arm = create_armature(sc, "Archer", [
        ("root", None, (0, 0, 0)), ("hip", "root", (0, 0, 12.0)), ("waist", "hip", (0, 0, 15.5)),
        ("chest", "waist", (0, 0, 19.5)), ("head", "chest", (0, 0, 26.8)),
        ("arm_l", "chest", (5.8, 0, 24.8)), ("arm_r", "chest", (-5.8, 0, 24.8)),
        ("offhand_l", "arm_l", (7.0, -5.5, 19.0)), ("weapon_r", "arm_r", (-6.6, -3.5, 16.5)),
        ("leg_l", "hip", (2.3, 0, 12.0)), ("leg_r", "hip", (-2.3, 0, 12.0)), ("cloak", "chest", (0, 2.6, 26.0)),
    ])
    uv_face, uv_cloak, uv_lth, uv_wood = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_quiv, uv_steel, uv_fletch, uv_green = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_cloak, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"arch_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Agile Ranger Boots, Leather Shin Wraps & Angled Knee Pads
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 2.3 * sgn
        add(bnm, f"thigh_{side}", (cx - 1.7, -1.8, 6.8), (cx + 1.7, 1.8, 12.2), uv_green, rot=(0, -2 * sgn, 0), orig=(cx, 0, 12.0))
        add(bnm, f"shin_{side}", (cx - 1.65, -1.8, 2.4), (cx + 1.65, 1.8, 7.2), uv_lth, rot=(4, -2 * sgn, 0), orig=(cx, 0, 7.0))
        add(bnm, f"cuff_{side}", (cx - 1.85, -2.1, 5.4), (cx + 1.85, 2.1, 7.4), uv_cloak, rot=(8, 0, 0), orig=(cx, 0, 6.4))
        add(bnm, f"boot_{side}", (cx - 1.8, -2.9, 0.0), (cx + 1.8, 2.1, 2.5), uv_lth)
        add(bnm, f"toe_{side}", (cx - 1.35, -3.7, 0.0), (cx + 1.35, -2.6, 1.6), uv_lth, rot=(14, 0, 0), orig=(cx, -2.9, 0.8))

    # Layered Forest Ranger Tunic + Utility Belt + Pouch + Quiver with 4 Arrows!
    add("hip", "pelvis", (-3.9, -2.1, 11.8), (3.9, 2.1, 15.6), uv_lth)
    add("hip", "belt", (-4.3, -2.5, 14.0), (4.3, 2.5, 15.6), uv_wood)
    add("hip", "pouch_r", (-5.1, -1.6, 10.6), (-3.5, 1.6, 14.2), uv_lth, rot=(0, -14, 0), orig=(-4.1, 0, 14.0))
    add("hip", "skirt_f1", (-2.4, -2.7, 9.8), (2.4, -2.1, 14.2), uv_cloak, rot=(-6, 0, 0), orig=(0, -2.4, 14.0))
    add("hip", "skirt_f2", (-2.0, -3.1, 6.4), (2.0, -2.5, 10.2), uv_cloak, rot=(-14, 0, 0), orig=(0, -2.8, 10.0))
    add("hip", "hip_flap_l", (3.5, -2.2, 8.8), (4.8, 2.2, 14.2), uv_green, rot=(0, 16, 0), orig=(4.0, 0, 14.0))
    add("waist", "waist_c", (-3.7, -2.1, 15.4), (3.7, 2.1, 19.6), uv_lth)
    add("chest", "tunic", (-4.4, -2.5, 19.4), (4.4, 2.5, 26.6), uv_green, {"north": uv_lth})
    add("chest", "chest_strap", (-4.5, -2.9, 21.0), (4.5, 2.8, 22.8), uv_lth, rot=(0, 28, 0), orig=(0, 0, 22.8))
    add("chest", "cowl_collar", (-4.8, -3.2, 24.8), (4.8, 3.2, 27.4), uv_cloak, rot=(8, 0, 0), orig=(0, 0, 26.1))
    add("chest", "quiver_box", (-1.8, 2.8, 17.6), (2.4, 5.4, 28.4), uv_quiv, rot=(0, 24, 0), orig=(0.4, 4.0, 23.0))
    add("chest", "arrow_f1", (0.8, 3.4, 27.6), (2.0, 4.6, 31.0), uv_fletch, rot=(0, 24, 0), orig=(1.4, 4.0, 28.0))
    add("chest", "arrow_f2", (-0.6, 3.6, 27.0), (0.6, 4.8, 30.4), uv_fletch, rot=(0, 24, 0), orig=(0.0, 4.2, 27.6))
    add("chest", "arrow_f3", (0.2, 4.0, 27.4), (1.4, 5.2, 30.8), uv_fletch, rot=(0, 24, 0), orig=(0.8, 4.6, 28.0))

    # Asymmetric Ranger Shoulders (Leaf-Mantle Left + Leather Archer Guard Right)
    add("arm_l", "sh_l1", (4.2, -2.9, 24.0), (8.4, 2.9, 27.0), uv_cloak, rot=(0, -22, 0), orig=(4.8, 0, 26.0))
    add("arm_l", "sh_l2", (5.4, -2.4, 21.8), (8.6, 2.4, 24.4), uv_green, rot=(0, -32, 0), orig=(6.0, 0, 24.0))
    add("arm_l", "arm_l_u", (4.6, -2.6, 18.8), (7.6, 1.4, 24.4), uv_green, rot=(-38, 0, 0), orig=(6.0, 0, 24.0))
    add("arm_l", "arm_l_f", (4.8, -7.2, 17.8), (7.6, -2.2, 20.6), uv_lth, rot=(-10, 0, 0), orig=(6.2, -2.4, 19.2))
    add("arm_r", "sh_r1", (-8.4, -2.9, 24.0), (-4.2, 2.9, 27.0), uv_lth, rot=(0, 22, 0), orig=(-4.8, 0, 26.0))
    add("arm_r", "arm_r_u", (-7.6, -1.8, 18.8), (-4.6, 1.8, 24.4), uv_green)
    add("arm_r", "arm_r_f", (-7.6, -4.4, 15.6), (-4.8, -0.4, 19.2), uv_lth, rot=(-28, 0, 0), orig=(-6.2, -1.0, 18.8))

    # Sculpted Deep Forest-Green Ranger Hood (beveled brow + side flaps + sweeping hood tail!)
    add("head", "head_c", (-3.7, -3.7, 27.0), (3.7, 3.7, 34.2), uv_cloak, {"north": uv_face})
    add("head", "hood_top", (-4.3, -4.8, 33.2), (4.3, 4.4, 35.4), uv_cloak, rot=(12, 0, 0), orig=(0, 0, 34.3))
    add("head", "hood_l", (3.1, -4.6, 27.4), (4.4, 1.8, 33.8), uv_cloak, rot=(0, -6, -12), orig=(3.7, -1.4, 30.6))
    add("head", "hood_r", (-4.4, -4.6, 27.4), (-3.1, 1.8, 33.8), uv_cloak, rot=(0, 6, 12), orig=(-3.7, -1.4, 30.6))
    add("head", "hood_tail1", (-3.2, 3.4, 30.4), (3.2, 6.8, 34.4), uv_cloak, rot=(-30, 0, 0), orig=(0, 4.0, 33.6))
    add("head", "hood_tail2", (-2.2, 5.8, 27.6), (2.2, 8.8, 31.2), uv_green, rot=(-48, 0, 0), orig=(0, 6.4, 30.4))

    # Sculpted Medieval Recurve Longbow + Nocked Arrow in Left Hand!
    add("offhand_l", "bow_grip", (5.6, -8.2, 16.8), (7.0, -6.6, 21.8), uv_lth)
    add("offhand_l", "bow_u1", (5.7, -7.8, 21.6), (6.9, -6.4, 27.2), uv_wood, rot=(-18, 0, 0), orig=(6.3, -7.2, 21.8))
    add("offhand_l", "bow_u2", (5.8, -6.2, 26.4), (6.8, -4.8, 30.8), uv_wood, rot=(-36, 0, 0), orig=(6.3, -5.6, 26.8))
    add("offhand_l", "bow_d1", (5.7, -7.8, 11.4), (6.9, -6.4, 17.0), uv_wood, rot=(18, 0, 0), orig=(6.3, -7.2, 16.8))
    add("offhand_l", "bow_d2", (5.8, -6.2, 7.8), (6.8, -4.8, 12.2), uv_wood, rot=(36, 0, 0), orig=(6.3, -5.6, 11.8))
    add("offhand_l", "bow_string", (6.1, -4.6, 8.6), (6.5, -4.2, 30.0), uv_fletch)
    add("offhand_l", "arrow_shaft", (5.9, -12.6, 19.0), (6.7, -4.0, 19.7), uv_wood)
    add("offhand_l", "arrow_head", (5.7, -14.4, 18.8), (6.9, -12.4, 19.9), uv_steel)

    # 5-Panel Layered Leaf-Hem Ranger Cloak!
    add("cloak", "cape_1", (-4.8, 2.8, 18.2), (4.8, 3.6, 26.4), uv_cloak, rot=(10, 0, 0), orig=(0, 3.1, 26.2))
    add("cloak", "cape_2", (-5.4, 4.0, 11.4), (5.4, 4.8, 18.6), uv_cloak, rot=(16, 0, 0), orig=(0, 4.3, 18.4))
    add("cloak", "cape_hc", (-2.0, 5.4, 5.8), (2.0, 6.2, 11.8), uv_green, rot=(22, 0, 0), orig=(0, 5.8, 11.6))
    add("cloak", "cape_hl", (1.8, 5.2, 7.2), (5.6, 6.0, 11.8), uv_cloak, rot=(26, -6, 6), orig=(3.7, 5.6, 11.6))
    add("cloak", "cape_hr", (-5.6, 5.2, 6.6), (-1.8, 6.0, 11.8), uv_cloak, rot=(20, 6, -6), orig=(-3.7, 5.6, 11.6))

    anims = author_animations(arm, _std_humanoid_clips(arm_r_idle=-24, arm_l_idle=-10, attack_r=-50))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    blend_path = MOB_ROOT / "blender" / f"{cid}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
    bb_doc = export_angled_bbmodel(arm, bb_path, tex, cid)
    return {"mob_id": cid, "tier": "Normal", "archetype": "HUMANOID_MOB", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_arbalist(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_hollow_sharpshooter"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.58, metallic=0.30)

    arm = create_armature(sc, "Arbalist", [
        ("root", None, (0, 0, 0)), ("hip", "root", (0, 0, 12.2)), ("waist", "hip", (0, 0, 16.0)),
        ("chest", "waist", (0, 0, 20.0)), ("head", "chest", (0, 0, 27.5)),
        ("arm_l", "chest", (6.2, 0, 25.2)), ("arm_r", "chest", (-6.2, 0, 25.2)),
        ("offhand_l", "arm_l", (7.0, -4.0, 17.5)), ("weapon_r", "arm_r", (-6.8, -5.0, 18.0)),
        ("leg_l", "hip", (2.5, 0, 12.2)), ("leg_r", "hip", (-2.5, 0, 12.2)), ("cloak", "chest", (0, 2.8, 26.5)),
    ])
    uv_face, uv_lth, uv_bronze, uv_steel = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_cloak, uv_wood, uv_bolt, uv_dk = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_lth, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"arb_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Articulated Greaves: cuisses, contoured shin ridges, spiked knee poleyns, beveled sabatons
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 2.5 * sgn
        add(bnm, f"thigh_{side}", (cx - 1.85, -2.0, 7.0), (cx + 1.85, 2.0, 12.4), uv_lth, rot=(0, -3 * sgn, 0), orig=(cx, 0, 12.2))
        add(bnm, f"cuisse_{side}", (cx - 2.0, -2.4, 8.2), (cx + 2.0, -1.5, 11.8), uv_dk, rot=(-6, -3 * sgn, 0), orig=(cx, -2.0, 10.0))
        add(bnm, f"shin_{side}", (cx - 1.8, -2.0, 2.2), (cx + 1.8, 2.0, 7.4), uv_steel, rot=(4, -2 * sgn, 0), orig=(cx, 0, 7.2))
        add(bnm, f"shin_ridge_{side}", (cx - 0.6, -2.5, 2.6), (cx + 0.6, -1.7, 7.0), uv_bronze, rot=(4, -2 * sgn, 0), orig=(cx, -2.1, 4.8))
        add(bnm, f"knee_{side}", (cx - 1.75, -3.0, 6.2), (cx + 1.75, -1.7, 9.2), uv_bronze, rot=(18, 0, 0), orig=(cx, -2.2, 7.6))
        add(bnm, f"knee_stud_{side}", (cx - 0.55, -3.6, 7.1), (cx + 0.55, -2.6, 8.3), uv_steel, rot=(28, 0, 0), orig=(cx, -3.0, 7.7))
        add(bnm, f"boot_{side}", (cx - 2.0, -3.2, 0.0), (cx + 2.0, 2.2, 2.5), uv_dk, {"up": uv_bronze})
        add(bnm, f"boot_toe_{side}", (cx - 1.5, -4.2, 0.0), (cx + 1.5, -2.8, 1.7), uv_bronze, rot=(14, 0, 0), orig=(cx, -3.2, 0.8))

    # Tapered Waist + Utility Belt + Bolt Quiver + 4 Flared Tassets + Diagonal Bolt Bandolier!
    add("hip", "pelvis", (-4.2, -2.3, 12.0), (4.2, 2.3, 16.0), uv_lth)
    add("hip", "belt", (-4.6, -2.7, 14.2), (4.6, 2.7, 15.8), uv_dk, {"north": uv_bronze})
    add("hip", "buckle", (-1.3, -3.1, 14.0), (1.3, -2.4, 16.1), uv_bronze)
    add("hip", "bolt_case", (3.6, -1.8, 9.2), (5.7, 2.0, 15.0), uv_lth, {"up": uv_bolt}, rot=(0, 14, 0), orig=(4.4, 0, 14.8))
    add("hip", "bolt_tip1", (4.0, -1.2, 14.8), (4.7, -0.5, 17.2), uv_bolt, rot=(0, 14, 0), orig=(4.4, -0.8, 15.0))
    add("hip", "bolt_tip2", (4.8, 0.2, 14.8), (5.5, 0.9, 17.0), uv_bolt, rot=(0, 14, 0), orig=(5.1, 0.5, 15.0))
    add("hip", "tasset_r1", (-5.3, -2.5, 9.2), (-3.7, 2.5, 15.0), uv_bronze, rot=(0, -18, 0), orig=(-4.2, 0, 14.6))
    add("hip", "tasset_r2", (-5.6, -2.1, 7.0), (-4.2, 2.1, 10.2), uv_steel, rot=(0, -26, 0), orig=(-4.6, 0, 9.8))
    add("hip", "tasset_f", (-2.4, -2.9, 8.6), (2.4, -2.2, 14.4), uv_cloak, rot=(-10, 0, 0), orig=(0, -2.5, 14.2))
    add("waist", "waist_c", (-4.0, -2.3, 15.8), (4.0, 2.3, 20.0), uv_lth)
    add("waist", "ab_lame", (-3.8, -2.9, 16.6), (3.8, -2.0, 18.8), uv_dk, rot=(8, 0, 0), orig=(0, -2.4, 17.7))

    # V-Tapered Sculpted Crossbowman Cuirass + Angled Breast Bevels + Diagonal Bolt Bandolier!
    add("chest", "brigandine", (-4.9, -2.8, 19.8), (4.9, 2.8, 27.2), uv_lth, {"north": uv_bronze})
    add("chest", "breast_l", (0.3, -3.6, 20.6), (4.6, -2.3, 26.6), uv_steel, {"up": uv_bronze}, rot=(6, 0, -12), orig=(2.4, -2.9, 23.6))
    add("chest", "breast_r", (-4.6, -3.6, 20.6), (-0.3, -2.3, 26.6), uv_steel, {"up": uv_bronze}, rot=(6, 0, 12), orig=(-2.4, -2.9, 23.6))
    add("chest", "bandolier", (-4.8, -3.9, 22.0), (4.8, -3.0, 23.6), uv_dk, rot=(6, 26, 0), orig=(0, -3.4, 22.8))
    add("chest", "gorget_f", (-4.0, -3.8, 26.2), (4.0, -2.0, 28.2), uv_bronze, rot=(18, 0, 0), orig=(0, -2.9, 27.2))
    add("chest", "gorget_b", (-4.0, 2.0, 26.4), (4.0, 3.6, 28.2), uv_bronze, rot=(-16, 0, 0), orig=(0, 2.8, 27.3))

    # Triple-Tiered Reinforced Bronze Firing Shoulder (right) + Sculpted Elbow Couters + Leather Left Guard
    add("arm_r", "pauldron_r1", (-9.9, -3.4, 25.0), (-4.6, 3.4, 28.4), uv_bronze, rot=(0, 20, 0), orig=(-5.2, 0, 27.2))
    add("arm_r", "pauldron_r2", (-10.6, -3.0, 22.4), (-6.0, 3.0, 25.6), uv_steel, rot=(0, 32, 0), orig=(-6.6, 0, 25.0))
    add("arm_r", "pauldron_r3", (-10.4, -2.5, 20.2), (-6.8, 2.5, 23.0), uv_bronze, rot=(0, 40, 0), orig=(-7.4, 0, 22.4))
    add("arm_r", "arm_r_u", (-8.2, -2.0, 19.2), (-5.0, 2.0, 24.6), uv_lth, rot=(0, 6, 0), orig=(-6.4, 0, 24.2))
    add("arm_r", "couter_r", (-9.0, -1.6, 18.0), (-6.4, 2.2, 20.4), uv_bronze, rot=(-12, 20, 0), orig=(-7.7, 0.3, 19.2))
    add("arm_r", "arm_r_f", (-8.2, -5.2, 16.4), (-5.2, -0.6, 19.8), uv_steel, rot=(-28, 0, 0), orig=(-6.6, -1.2, 19.2))

    add("arm_l", "pauldron_l1", (4.6, -2.9, 24.6), (8.8, 2.9, 27.6), uv_lth, {"up": uv_bronze}, rot=(0, -20, 0), orig=(5.2, 0, 26.6))
    add("arm_l", "pauldron_l2", (5.8, -2.5, 22.2), (9.2, 2.5, 25.0), uv_bronze, rot=(0, -32, 0), orig=(6.4, 0, 24.6))
    add("arm_l", "arm_l_u", (5.0, -2.0, 19.2), (8.2, 2.0, 24.6), uv_lth, rot=(0, -6, 0), orig=(6.4, 0, 24.2))
    add("arm_l", "couter_l", (6.4, -1.6, 18.0), (9.0, 2.2, 20.4), uv_steel, rot=(-12, -20, 0), orig=(7.7, 0.3, 19.2))
    add("arm_l", "arm_l_f", (5.2, -5.0, 16.4), (8.2, -0.6, 19.8), uv_steel, rot=(-26, 0, 0), orig=(6.6, -1.2, 19.2))

    # Sculpted German Gothic Sallet Helm (beveled crown, angled visor, cheek plates, 2-part lobster tail + side plume!)
    add("head", "helm_c", (-4.0, -4.0, 27.8), (4.0, 4.0, 35.0), uv_steel, {"north": uv_face, "up": uv_bronze})
    add("head", "helm_crown", (-3.4, -3.4, 34.8), (3.4, 3.4, 36.4), uv_steel, {"up": uv_bronze})
    add("head", "helm_crest", (-0.8, -3.8, 36.0), (0.8, 3.8, 37.6), uv_bronze)
    add("head", "sallet_visor", (-4.4, -5.0, 32.0), (4.4, -3.4, 34.2), uv_bronze, rot=(18, 0, 0), orig=(0, -4.1, 33.1))
    add("head", "sallet_cheek_l", (3.2, -4.4, 27.6), (4.5, -0.6, 32.8), uv_steel, rot=(0, 8, -14), orig=(3.8, -2.5, 30.2))
    add("head", "sallet_cheek_r", (-4.5, -4.4, 27.6), (-3.2, -0.6, 32.8), uv_steel, rot=(0, -8, 14), orig=(-3.8, -2.5, 30.2))
    add("head", "sallet_tail1", (-3.9, 3.2, 29.2), (3.9, 6.2, 33.4), uv_steel, rot=(-26, 0, 0), orig=(0, 3.8, 32.6))
    add("head", "sallet_tail2", (-3.5, 5.2, 26.6), (3.5, 7.8, 30.2), uv_bronze, rot=(-42, 0, 0), orig=(0, 5.8, 29.6))
    add("head", "side_plume", (3.6, 0.2, 34.0), (5.0, 5.4, 36.6), uv_cloak, rot=(-24, -18, 12), orig=(4.2, 1.2, 34.8))

    # Sculpted Compound Steel Arbalest Crossbow (tiller stock, crank windlass, 4-segment recurved bow prod!)
    add("weapon_r", "xbow_stock", (-7.6, -15.4, 17.0), (-5.8, -2.0, 19.2), uv_wood)
    add("weapon_r", "xbow_butt", (-7.5, -3.0, 15.6), (-5.9, -0.4, 18.8), uv_wood, rot=(16, 0, 0), orig=(-6.7, -2.0, 17.8))
    add("weapon_r", "xbow_rail", (-7.3, -15.8, 19.0), (-6.1, -4.0, 19.8), uv_bronze)
    add("weapon_r", "xbow_crank_l", (-5.8, -7.2, 17.4), (-4.8, -5.2, 19.4), uv_bronze, rot=(45, 0, 0), orig=(-5.3, -6.2, 18.4))
    add("weapon_r", "xbow_crank_r", (-8.6, -7.2, 17.4), (-7.6, -5.2, 19.4), uv_bronze, rot=(45, 0, 0), orig=(-8.1, -6.2, 18.4))
    add("weapon_r", "xbow_stirrup", (-7.8, -17.8, 17.2), (-5.6, -15.2, 19.6), uv_steel)
    add("weapon_r", "xbow_limb_l1", (-6.2, -15.2, 18.2), (-1.4, -13.6, 19.4), uv_steel, rot=(0, 0, -14), orig=(-5.8, -14.4, 18.8))
    add("weapon_r", "xbow_limb_l2", (-1.8, -14.0, 18.3), (2.4, -12.6, 19.3), uv_bronze, rot=(0, 0, -34), orig=(-1.4, -13.4, 18.8))
    add("weapon_r", "xbow_limb_r1", (-12.0, -15.2, 18.2), (-7.2, -13.6, 19.4), uv_steel, rot=(0, 0, 14), orig=(-7.6, -14.4, 18.8))
    add("weapon_r", "xbow_limb_r2", (-15.8, -14.0, 18.3), (-11.6, -12.6, 19.3), uv_bronze, rot=(0, 0, 34), orig=(-12.0, -13.4, 18.8))
    add("weapon_r", "xbow_bolt", (-7.0, -19.2, 19.6), (-6.4, -6.2, 20.3), uv_bolt)

    # 5-Panel Asymmetric Scout Half-Cape (draped dynamically!)
    add("cloak", "cape_mantle", (-5.4, 2.6, 24.4), (5.4, 3.8, 27.4), uv_cloak, rot=(6, 0, 0), orig=(0, 3.1, 27.0))
    add("cloak", "cape_top", (-5.0, 3.0, 17.8), (5.0, 3.8, 25.0), uv_cloak, rot=(10, 0, 0), orig=(0, 3.3, 24.8))
    add("cloak", "cape_mid", (-5.4, 4.0, 10.6), (5.4, 4.8, 18.2), uv_cloak, rot=(16, 0, 0), orig=(0, 4.3, 18.0))
    add("cloak", "cape_hl", (0.2, 5.4, 5.2), (5.8, 6.2, 11.2), uv_cloak, rot=(22, -6, 6), orig=(3.0, 5.8, 11.0))
    add("cloak", "cape_hr", (-5.8, 5.4, 6.4), (-0.2, 6.2, 11.2), uv_cloak, rot=(18, 6, -6), orig=(-3.0, 5.8, 11.0))

    anims = author_animations(arm, _std_humanoid_clips(arm_r_idle=-10, arm_l_idle=-16, attack_r=-28))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    blend_path = MOB_ROOT / "blender" / f"{cid}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
    bb_doc = export_angled_bbmodel(arm, bb_path, tex, cid)
    return {"mob_id": cid, "tier": "Elite", "archetype": "HUMANOID_MOB", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_banneret(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_runic_warden_corrupt"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.46, metallic=0.38)

    arm = create_armature(sc, "Banneret", [
        ("root", None, (0, 0, 0)), ("hip", "root", (0, 0, 12.5)), ("waist", "hip", (0, 0, 16.0)),
        ("chest", "waist", (0, 0, 20.5)), ("head", "chest", (0, 0, 28.0)),
        ("arm_l", "chest", (6.6, 0, 25.5)), ("arm_r", "chest", (-6.6, 0, 25.5)),
        ("offhand_l", "arm_l", (7.8, -2.5, 16.5)), ("weapon_r", "arm_r", (-7.6, -2.5, 15.5)),
        ("leg_l", "hip", (2.6, 0, 12.5)), ("leg_r", "hip", (-2.6, 0, 12.5)), ("cloak", "chest", (0, 3.0, 27.0)),
    ])
    uv_face, uv_steel, uv_gold, uv_banner = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_chest, uv_wood, uv_mace, uv_cloth = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_steel, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"ban_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Articulated Knightly Greaves: cuisses, shin ridges, spiked knee poleyns, beveled sabatons + heel spurs
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 2.6 * sgn
        add(bnm, f"thigh_{side}", (cx - 1.9, -2.1, 7.2), (cx + 1.9, 2.1, 12.6), uv_steel, rot=(0, -3 * sgn, 0), orig=(cx, 0, 12.5))
        add(bnm, f"cuisse_{side}", (cx - 2.05, -2.5, 8.2), (cx + 2.05, -1.6, 12.2), uv_steel, rot=(-6, -3 * sgn, 0), orig=(cx, -2.0, 10.2))
        add(bnm, f"shin_{side}", (cx - 1.85, -2.0, 2.2), (cx + 1.85, 2.0, 7.6), uv_steel, rot=(4, -2 * sgn, 0), orig=(cx, 0, 7.4))
        add(bnm, f"shin_ridge_{side}", (cx - 0.6, -2.6, 2.6), (cx + 0.6, -1.8, 7.2), uv_gold, rot=(4, -2 * sgn, 0), orig=(cx, -2.2, 4.9))
        add(bnm, f"knee_{side}", (cx - 1.75, -3.1, 6.2), (cx + 1.75, -1.8, 9.3), uv_gold, rot=(16, 0, 0), orig=(cx, -2.2, 7.7))
        add(bnm, f"knee_spike_{side}", (cx - 0.5, -3.8, 7.1), (cx + 0.5, -2.8, 8.3), uv_steel, rot=(28, 0, 0), orig=(cx, -3.2, 7.7))
        add(bnm, f"boot_{side}", (cx - 2.1, -3.2, 0.0), (cx + 2.1, 2.4, 2.5), uv_steel, {"up": uv_gold})
        add(bnm, f"boot_toe_{side}", (cx - 1.5, -4.3, 0.0), (cx + 1.5, -2.8, 1.8), uv_gold, rot=(14, 0, 0), orig=(cx, -3.2, 0.8))
        add(bnm, f"spur_{side}", (cx - 0.45, 2.2, 0.8), (cx + 0.45, 3.5, 1.5), uv_gold, rot=(-10, 0, 0), orig=(cx, 2.4, 1.2))

    # Tapered Waist + Gold Belt + 4 Overlapping Flared Tassets + 3-Panel Flowing Tabard!
    add("hip", "pelvis", (-4.2, -2.4, 12.2), (4.2, 2.4, 16.0), uv_steel)
    add("hip", "belt", (-4.5, -2.8, 14.4), (4.5, 2.8, 16.0), uv_gold)
    add("hip", "buckle", (-1.3, -3.3, 14.1), (1.3, -2.5, 16.3), uv_gold, rot=(0, 45, 0), orig=(0, -2.9, 15.2))
    add("hip", "tabard_1", (-2.5, -2.9, 10.2), (2.5, -2.35, 14.8), uv_banner, rot=(-6, 0, 0), orig=(0, -2.5, 14.8))
    add("hip", "tabard_2", (-2.1, -3.3, 6.2), (2.1, -2.7, 10.6), uv_banner, rot=(-14, 0, 0), orig=(0, -2.8, 10.5))
    add("hip", "tabard_3", (-1.5, -3.9, 4.0), (1.5, -3.3, 6.6), uv_cloth, rot=(-22, 0, 0), orig=(0, -3.5, 6.4))
    add("hip", "tasset_l1", (3.8, -2.6, 9.2), (5.4, 2.6, 15.0), uv_steel, {"east": uv_gold}, rot=(0, 18, 0), orig=(4.2, 0, 14.8))
    add("hip", "tasset_l2", (4.2, -2.2, 7.0), (5.6, 2.2, 10.2), uv_gold, rot=(0, 26, 0), orig=(4.6, 0, 10.0))
    add("hip", "tasset_r1", (-5.4, -2.6, 9.2), (-3.8, 2.6, 15.0), uv_steel, {"west": uv_gold}, rot=(0, -18, 0), orig=(-4.2, 0, 14.8))
    add("hip", "tasset_r2", (-5.6, -2.2, 7.0), (-4.2, 2.2, 10.2), uv_gold, rot=(0, -26, 0), orig=(-4.6, 0, 10.0))
    add("waist", "waist_c", (-4.1, -2.4, 15.8), (4.1, 2.4, 20.2), uv_steel)
    add("waist", "ab_lame1", (-3.8, -3.0, 16.4), (3.8, -2.1, 18.0), uv_gold, rot=(8, 0, 0), orig=(0, -2.5, 17.2))
    add("waist", "ab_lame2", (-4.0, -3.1, 18.0), (4.0, -2.2, 19.6), uv_steel, rot=(6, 0, 0), orig=(0, -2.6, 18.8))

    # V-Tapered Sculpted Cuirass + Angled Breastplate Bevels + Raised Sternum Crest + 2-Piece Gorget!
    add("chest", "cuirass", (-5.2, -2.9, 20.0), (5.2, 2.9, 27.6), uv_steel, {"north": uv_chest})
    add("chest", "breast_l", (0.3, -3.7, 20.6), (4.9, -2.4, 27.0), uv_steel, {"north": uv_chest, "up": uv_gold}, rot=(6, 0, -13), orig=(2.5, -3.0, 23.8))
    add("chest", "breast_r", (-4.9, -3.7, 20.6), (-0.3, -2.4, 27.0), uv_steel, {"north": uv_chest, "up": uv_gold}, rot=(6, 0, 13), orig=(-2.5, -3.0, 23.8))
    add("chest", "sternum", (-0.7, -4.1, 20.4), (0.7, -3.2, 27.0), uv_gold, rot=(8, 0, 0), orig=(0, -3.6, 23.7))
    add("chest", "gorget_f", (-4.0, -3.9, 26.4), (4.0, -2.0, 28.4), uv_gold, rot=(20, 0, 0), orig=(0, -2.9, 27.4))
    add("chest", "gorget_b", (-4.0, 2.0, 26.6), (4.0, 3.8, 28.6), uv_gold, rot=(-18, 0, 0), orig=(0, 2.9, 27.6))

    # Triple-Tiered Sloped Pauldrons + Shoulder Finials + Elbow Couters + Knuckle Cuffs!
    for side, sgn, bnm in (("l", 1.0, "arm_l"), ("r", -1.0, "arm_r")):
        ax = 6.8 * sgn
        add(bnm, f"pauldron1_{side}", (4.8 if sgn > 0 else -9.8, -3.4, 25.2), (9.8 if sgn > 0 else -4.8, 3.4, 28.6), uv_steel, {"up": uv_gold}, rot=(0, -18 * sgn, 0), orig=(5.4 * sgn, 0, 27.4))
        add(bnm, f"pauldron2_{side}", (6.0 if sgn > 0 else -10.5, -3.1, 22.6), (10.5 if sgn > 0 else -6.0, 3.1, 25.8), uv_gold, rot=(0, -30 * sgn, 0), orig=(6.6 * sgn, 0, 25.2))
        add(bnm, f"pauldron3_{side}", (6.8 if sgn > 0 else -10.4, -2.6, 20.4), (10.4 if sgn > 0 else -6.8, 2.6, 23.2), uv_steel, rot=(0, -38 * sgn, 0), orig=(7.4 * sgn, 0, 22.6))
        add(bnm, f"sh_finial_{side}", (7.6 if sgn > 0 else -9.2, -0.8, 27.6), (9.2 if sgn > 0 else -7.6, 0.8, 31.2), uv_gold, rot=(-10, -24 * sgn, 0), orig=(8.4 * sgn, 0, 28.0))
        add(bnm, f"arm_u_{side}", (ax - 1.6, -2.0, 19.0), (ax + 1.6, 2.0, 24.6), uv_steel, rot=(0, -6 * sgn, 0), orig=(ax, 0, 24.2))
        add(bnm, f"couter_{side}", (ax + 0.2 * sgn - 1.2, -1.6, 17.8), (ax + 0.2 * sgn + 1.2, 2.5, 20.4), uv_gold, rot=(-12, -22 * sgn, 0), orig=(ax + 0.2 * sgn, 0.5, 19.1))
        add(bnm, f"gaunt_{side}", (ax - 1.8, -2.3, 14.0), (ax + 1.8, 2.3, 19.4), uv_steel, {"up": uv_gold}, rot=(-12, 0, 0), orig=(ax, 0, 19.0))
        add(bnm, f"knuckle_{side}", (ax - 1.6, -2.8, 13.2), (ax + 1.6, -1.4, 14.8), uv_gold, rot=(-12, 0, 0), orig=(ax, -2.1, 14.0))

    # Sculpted Faceted Greathelm (beveled crown, angled cheeks, chin guard, winged brow, 4-part flowing plume!)
    add("head", "helm_c", (-4.0, -4.0, 28.2), (4.0, 4.0, 35.6), uv_steel, {"north": uv_face, "up": uv_gold})
    add("head", "helm_crown", (-3.4, -3.4, 35.4), (3.4, 3.4, 37.0), uv_steel, {"up": uv_gold})
    add("head", "helm_brow", (-4.5, -4.9, 32.8), (4.5, -3.4, 34.6), uv_gold, rot=(14, 0, 0), orig=(0, -4.1, 33.7))
    add("head", "helm_cheek_l", (3.2, -4.5, 28.0), (4.5, -0.6, 33.4), uv_steel, rot=(0, 8, -14), orig=(3.8, -2.5, 30.7))
    add("head", "helm_cheek_r", (-4.5, -4.5, 28.0), (-3.2, -0.6, 33.4), uv_steel, rot=(0, -8, 14), orig=(-3.8, -2.5, 30.7))
    add("head", "helm_chin", (-2.5, -4.6, 27.6), (2.5, -3.4, 29.8), uv_steel, rot=(-12, 0, 0), orig=(0, -4.0, 28.7))
    add("head", "plume_1", (-1.0, -2.4, 36.8), (1.0, 2.8, 39.2), uv_gold, rot=(-10, 0, 0), orig=(0, 0.2, 37.2))
    add("head", "plume_2", (-1.1, 1.8, 35.4), (1.1, 6.0, 39.2), uv_cloth, rot=(-32, 0, 0), orig=(0, 3.0, 38.0))
    add("head", "plume_3", (-0.9, 4.6, 32.0), (0.9, 8.2, 36.2), uv_cloth, rot=(-52, 0, 0), orig=(0, 5.6, 35.4))

    # Left Hand: Tall Rippling 7-Panel Tattered Valthera War Banner (44px tall!)
    add("offhand_l", "ban_pole", (7.1, -3.6, 2.0), (8.3, -2.4, 44.0), uv_wood)
    add("offhand_l", "ban_butt", (6.9, -3.8, 0.4), (8.5, -2.2, 2.6), uv_gold)
    add("offhand_l", "ban_finial", (6.8, -3.9, 43.8), (8.6, -2.1, 47.8), uv_gold, rot=(0, 45, 0), orig=(7.7, -3.0, 45.8))
    add("offhand_l", "ban_bar", (2.4, -3.7, 40.4), (13.0, -2.3, 41.8), uv_gold)
    add("offhand_l", "ban_tassel_l", (12.4, -3.5, 37.0), (13.4, -2.5, 40.6), uv_gold, rot=(8, -8, 0), orig=(12.9, -3.0, 40.4))
    add("offhand_l", "ban_tassel_r", (2.0, -3.5, 37.0), (3.0, -2.5, 40.6), uv_gold, rot=(8, 8, 0), orig=(2.5, -3.0, 40.4))
    add("offhand_l", "ban_flag_top", (3.0, -3.4, 31.6), (12.4, -2.6, 40.6), uv_banner, rot=(6, 0, 0), orig=(7.7, -3.0, 40.4))
    add("offhand_l", "ban_flag_mid", (3.2, -2.6, 25.0), (12.2, -1.8, 32.0), uv_banner, rot=(14, 0, 0), orig=(7.7, -2.2, 31.8))
    add("offhand_l", "ban_flag_tl", (7.8, -1.4, 19.6), (12.0, -0.6, 25.6), uv_cloth, rot=(22, -6, 4), orig=(9.9, -1.0, 25.4))
    add("offhand_l", "ban_flag_tr", (3.4, -1.4, 21.2), (7.6, -0.6, 25.6), uv_banner, rot=(18, 6, -4), orig=(5.5, -1.0, 25.4))

    # Right Hand: Sculpted 6-Flanged Gothic War Mace!
    add("weapon_r", "mace_pom", (-8.3, -1.0, 14.1), (-6.7, 0.6, 15.7), uv_gold, rot=(45, 0, 0), orig=(-7.5, -0.2, 14.9))
    add("weapon_r", "mace_haft", (-8.1, -17.0, 14.4), (-6.9, -0.4, 15.6), uv_wood)
    add("weapon_r", "mace_collar", (-8.4, -17.6, 14.0), (-6.6, -15.6, 16.0), uv_gold)
    add("weapon_r", "mace_core", (-8.6, -22.2, 13.8), (-6.4, -17.0, 16.2), uv_gold)
    add("weapon_r", "mace_flange_v", (-8.0, -22.8, 11.8), (-7.0, -16.6, 18.2), uv_mace)
    add("weapon_r", "mace_flange_h", (-10.6, -22.8, 14.5), (-4.4, -16.6, 15.5), uv_mace)
    add("weapon_r", "mace_flange_d1", (-8.0, -22.4, 12.2), (-7.0, -17.0, 17.8), uv_mace, rot=(0, 45, 0), orig=(-7.5, -19.7, 15.0))
    add("weapon_r", "mace_flange_d2", (-8.0, -22.4, 12.2), (-7.0, -17.0, 17.8), uv_mace, rot=(0, -45, 0), orig=(-7.5, -19.7, 15.0))
    add("weapon_r", "mace_tip", (-8.2, -25.4, 14.3), (-6.8, -22.0, 15.7), uv_mace)

    # 6-Panel Wind-Swept Battle-Torn Royal Cape!
    add("cloak", "cape_mantle", (-5.8, 2.6, 24.4), (5.8, 3.8, 27.6), uv_banner, rot=(6, 0, 0), orig=(0, 3.2, 27.2))
    add("cloak", "cape_1", (-5.4, 3.0, 18.4), (5.4, 3.8, 25.0), uv_cloth, rot=(10, 0, 0), orig=(0, 3.3, 24.8))
    add("cloak", "cape_2", (-5.9, 4.0, 11.2), (5.9, 4.8, 18.8), uv_cloth, rot=(16, 0, 0), orig=(0, 4.3, 18.6))
    add("cloak", "cape_hc", (-2.4, 5.6, 4.2), (2.4, 6.4, 11.8), uv_banner, rot=(22, 0, 0), orig=(0, 6.0, 11.6))
    add("cloak", "cape_hl", (2.2, 5.4, 5.6), (6.4, 6.2, 11.8), uv_cloth, rot=(26, -6, 6), orig=(4.3, 5.8, 11.6))
    add("cloak", "cape_hr", (-6.4, 5.4, 5.0), (-2.2, 6.2, 11.8), uv_cloth, rot=(20, 6, -6), orig=(-4.3, 5.8, 11.6))

    anims = author_animations(arm, _std_humanoid_clips())
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    blend_path = MOB_ROOT / "blender" / f"{cid}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
    bb_doc = export_angled_bbmodel(arm, bb_path, tex, cid)
    return {"mob_id": cid, "tier": "Elite", "archetype": "HUMANOID_MOB", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def main() -> None:
    manifest = []
    for builder in (build_militia, build_archer, build_arbalist, build_banneret):
        sc = clear_scene()
        info = builder(sc)
        manifest.append(info)
        print(f"BUILT_BATCH4 {info['mob_id']}: cuboids={info['cuboids']} bones={info['bones']}", flush=True)
    (MOB_ROOT / "manifests" / "world_01_batch4_manifest.json").write_text(json.dumps({"batch": 4, "mobs": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
