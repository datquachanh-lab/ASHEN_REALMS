"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Batch 6 Final 5 Medieval Models (V3 High-Detail)
Completes all 23/23 World 01 models:
  1. valthera_pebble_golem     (Normal         · HEAVY_CONSTRUCT · Rubble Sprite)
  2. valthera_ash_cultist      (Normal         · HUMANOID_MOB    · Acolyte of Ash)
  3. valthera_moss_sentinel    (Elite          · HEAVY_CONSTRUCT · Sanctuary Stone Sentinel)
  4. valthera_gilded_warhound  (Mini Boss      · QUADRUPED_BEAST · Blighted Maw Alpha)
  5. valthera_fallen_guardian  (World Guardian · HUMANOID_MOB    · The Fallen Guardian - Floor 1 Boss)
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
from build_valthera_mob_batch4 import _std_humanoid_clips  # noqa: E402
from build_valthera_mob_batch5 import _std_quad_clips  # noqa: E402


def _std_construct_clips():
    return {
        "idle": [
            (1, {"torso": {"rot": (3, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "arm_l": {"rot": (-6, 0, 0)}}),
            (19, {"torso": {"loc": (0, 0, -0.4), "rot": (6, 0, 0)}, "core_crystal": {"loc": (0, -0.3, 0)}, "arm_r": {"rot": (-4, 0, 0)}}),
            (37, {"torso": {"loc": (0, 0, 0), "rot": (3, 0, 0)}, "core_crystal": {"loc": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}}),
        ],
        "walk": [
            (1, {"leg_l": {"rot": (20, 0, 0)}, "leg_r": {"rot": (-20, 0, 0)}, "arm_r": {"rot": (16, 0, 0)}, "arm_l": {"rot": (-16, 0, 0)}}),
            (13, {"pelvis": {"loc": (0, 0, 0.7)}, "leg_l": {"rot": (-20, 0, 0)}, "leg_r": {"rot": (20, 0, 0)}, "arm_r": {"rot": (-16, 0, 0)}, "arm_l": {"rot": (16, 0, 0)}}),
            (25, {"pelvis": {"loc": (0, 0, 0)}, "leg_l": {"rot": (20, 0, 0)}, "leg_r": {"rot": (-20, 0, 0)}, "arm_r": {"rot": (16, 0, 0)}, "arm_l": {"rot": (-16, 0, 0)}}),
        ],
        "attack": [
            (1, {"torso": {"rot": (0, 0, 0)}, "shoulder_r": {"rot": (0, 0, 0)}, "shoulder_l": {"rot": (0, 0, 0)}}),
            (10, {"torso": {"rot": (-16, 0, 0)}, "shoulder_r": {"rot": (-110, 0, 0)}, "shoulder_l": {"rot": (-110, 0, 0)}}),
            (16, {"torso": {"rot": (28, 0, 0)}, "shoulder_r": {"rot": (-18, 0, 0)}, "shoulder_l": {"rot": (-18, 0, 0)}}),
            (24, {"torso": {"rot": (3, 0, 0)}, "shoulder_r": {"rot": (0, 0, 0)}, "shoulder_l": {"rot": (0, 0, 0)}}),
        ],
        "hurt": [(1, {"torso": {"rot": (0, 0, 0)}}), (5, {"torso": {"rot": (-12, 0, -8)}}), (12, {"torso": {"rot": (3, 0, 0)}})],
        "death": [(1, {"pelvis": {"loc": (0, 0, 0)}}), (20, {"pelvis": {"loc": (0, 0, -10.0)}, "torso": {"rot": (82, 0, 6)}})],
    }


def build_pebble(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_pebble_golem"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.90, metallic=0.05)

    arm = create_armature(sc, "Pebble", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 8.0)), ("torso", "pelvis", (0, 0, 12.5)),
        ("core_crystal", "torso", (0, -4.5, 16.0)), ("head", "torso", (0, -2.5, 21.0)),
        ("shoulder_l", "torso", (6.8, 0, 19.5)), ("shoulder_r", "torso", (-6.8, 0, 19.5)),
        ("arm_l", "shoulder_l", (7.8, 0, 14.0)), ("arm_r", "shoulder_r", (-7.8, 0, 14.0)),
        ("leg_l", "pelvis", (3.6, 0, 8.0)), ("leg_r", "pelvis", (-3.6, 0, 8.0)),
    ])
    uv_face, uv_st, uv_ms, uv_core = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_wood, uv_dk = tile(0, 1), tile(1, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_st, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"peb_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Sculpted Asymmetric Rubble Cobble Construct (layered granite rocks, moss tufts, jammed wooden beam, 3-toe feet!)
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 3.6 * sgn
        add(bnm, f"foot_{side}", (cx - 2.2, -3.0, 0.0), (cx + 2.2, 2.6, 2.8), uv_dk)
        add(bnm, f"toe_{side}_1", (cx - 1.6, -4.4, 0.0), (cx - 0.3, -2.8, 1.8), uv_st, rot=(16, 0, 8), orig=(cx - 0.9, -3.0, 0.9))
        add(bnm, f"toe_{side}_2", (cx + 0.3, -4.4, 0.0), (cx + 1.6, -2.8, 1.8), uv_st, rot=(16, 0, -8), orig=(cx + 0.9, -3.0, 0.9))
        add(bnm, f"shin_{side}", (cx - 1.9, -2.2, 2.6), (cx + 1.9, 2.2, 8.4), uv_st, {"north": uv_ms}, rot=(6, -4 * sgn, 0), orig=(cx, 0, 5.5))
        add(bnm, f"knee_{side}", (cx - 2.1, -3.1, 6.0), (cx + 2.1, -1.5, 9.2), uv_ms, rot=(18, 0, 0), orig=(cx, -2.2, 7.6))
    add("pelvis", "pelvis_c", (-4.2, -2.8, 7.8), (4.2, 2.8, 12.2), uv_dk)
    add("torso", "chest_c", (-5.8, -4.4, 12.0), (5.8, 3.8, 21.0), uv_ms, {"up": uv_ms}, rot=(8, 0, 0), orig=(0, 0, 16.5))
    add("torso", "chest_bevel_l", (1.6, -5.2, 13.0), (6.4, -1.2, 20.4), uv_st, {"up": uv_ms}, rot=(10, -8, -16), orig=(4.0, -3.2, 16.7))
    add("torso", "chest_bevel_r", (-6.4, -5.2, 13.0), (-1.6, -1.2, 20.4), uv_ms, {"up": uv_ms}, rot=(10, 8, 16), orig=(-4.0, -3.2, 16.7))
    add("torso", "back_rock1", (-3.2, 3.0, 15.6), (2.4, 6.8, 24.4), uv_st, {"up": uv_ms}, rot=(-20, 10, 0), orig=(-0.4, 4.8, 17.0))
    add("torso", "wood_beam", (1.6, 1.4, 17.6), (4.0, 4.2, 27.6), uv_wood, rot=(-22, -26, 0), orig=(2.8, 2.8, 19.0))
    add("core_crystal", "core_bezel", (-2.6, -5.2, 13.4), (2.6, -4.0, 18.6), uv_dk, rot=(8, 45, 0), orig=(0, -4.6, 16.0))
    add("core_crystal", "core_g", (-1.8, -5.6, 14.2), (1.8, -4.6, 17.8), uv_core, rot=(8, 45, 0), orig=(0, -5.1, 16.0))
    add("head", "head_c", (-3.2, -5.6, 20.4), (3.2, -0.4, 25.4), uv_st, {"north": uv_face, "up": uv_ms}, rot=(10, 0, 0), orig=(0, -3.0, 22.8))
    add("head", "head_brow", (-3.6, -6.2, 23.6), (3.6, -3.4, 25.4), uv_dk, {"up": uv_ms}, rot=(18, 0, 0), orig=(0, -4.8, 24.5))
    add("shoulder_l", "sh_l", (5.4, -3.6, 16.2), (10.8, 3.2, 22.2), uv_ms, rot=(6, -18, 0), orig=(6.8, 0, 19.5))
    add("shoulder_l", "sh_l_rock", (6.6, -2.4, 21.4), (10.4, 2.2, 24.8), uv_st, {"up": uv_ms}, rot=(-10, -28, 0), orig=(8.4, 0, 22.0))
    add("arm_l", "arm_l_u", (6.2, -2.6, 11.4), (9.8, 1.8, 16.8), uv_dk, rot=(8, -6, 0), orig=(8.0, -0.4, 16.2))
    add("arm_l", "arm_l_c", (5.8, -4.0, 5.8), (10.6, 2.2, 12.4), uv_st, {"up": uv_ms}, rot=(-14, 0, 0), orig=(8.2, -0.8, 12.0))
    add("shoulder_r", "sh_r", (-11.8, -4.0, 15.8), (-5.4, 3.6, 23.2), uv_st, {"up": uv_ms}, rot=(8, 22, 0), orig=(-6.8, 0, 19.5))
    add("shoulder_r", "sh_r_rock", (-11.2, -2.2, 22.2), (-7.2, 2.4, 26.2), uv_ms, rot=(-14, 32, 0), orig=(-9.0, 0, 22.8))
    add("arm_r", "arm_r_u", (-10.6, -2.6, 11.4), (-6.4, 2.0, 16.6), uv_dk, rot=(10, 6, 0), orig=(-8.5, -0.4, 16.0))
    add("arm_r", "arm_r_c", (-12.4, -4.8, 4.2), (-6.4, 2.4, 12.4), uv_ms, rot=(-16, 6, 0), orig=(-9.2, -1.2, 12.0))

    anims = author_animations(arm, _std_construct_clips())
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Normal", "archetype": "HEAVY_CONSTRUCT", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_cultist(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_ash_cultist"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.84, metallic=0.14)

    arm = create_armature(sc, "Cultist", [
        ("root", None, (0, 0, 0)), ("hip", "root", (0, 0, 12.0)), ("waist", "hip", (0, 0, 15.5)),
        ("chest", "waist", (0, 0, 19.5)), ("head", "chest", (0, 0, 27.0)),
        ("arm_l", "chest", (5.8, 0, 24.8)), ("arm_r", "chest", (-5.8, 0, 24.8)),
        ("offhand_l", "arm_l", (6.8, -2.0, 15.5)), ("weapon_r", "arm_r", (-7.0, -3.0, 15.5)),
        ("leg_l", "hip", (2.2, 0, 12.0)), ("leg_r", "hip", (-2.2, 0, 12.0)), ("cloak", "chest", (0, 2.6, 26.0)),
    ])
    uv_face, uv_robe, uv_bronze, uv_wood = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_lan, uv_dark = tile(0, 1), tile(1, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_robe, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"clt_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Sculpted Medieval Brown-Robed Monk / Acolyte of Ash (draped split robes, cowl hood, 4-ribbed hanging iron lantern!)
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 2.2 * sgn
        add(bnm, f"leg_{side}", (cx - 1.6, -1.8, 2.0), (cx + 1.6, 1.8, 12.2), uv_dark)
        add(bnm, f"boot_{side}", (cx - 1.8, -2.8, 0.0), (cx + 1.8, 2.0, 2.2), uv_wood)
    add("hip", "robe_core", (-4.1, -2.3, 11.4), (4.1, 2.3, 15.8), uv_robe)
    add("hip", "skirt_l", (3.2, -2.6, 3.4), (4.8, 2.6, 13.8), uv_robe, rot=(0, 12, 0), orig=(3.8, 0, 13.6))
    add("hip", "skirt_r", (-4.8, -2.6, 3.4), (-3.2, 2.6, 13.8), uv_robe, rot=(0, -12, 0), orig=(-3.8, 0, 13.6))
    add("hip", "skirt_b", (-4.5, 2.0, 3.0), (4.5, 3.2, 13.8), uv_robe, rot=(12, 0, 0), orig=(0, 2.4, 13.6))
    add("hip", "rope_belt", (-4.6, -2.8, 14.0), (4.6, 2.8, 15.6), uv_bronze)
    add("hip", "beads_l", (2.8, -3.0, 9.2), (3.8, -2.0, 14.2), uv_bronze, rot=(-8, 10, 0), orig=(3.3, -2.5, 14.0))
    add("hip", "stole_f1", (-2.0, -3.0, 9.6), (2.0, -2.3, 15.2), uv_robe, {"north": uv_bronze}, rot=(-6, 0, 0), orig=(0, -2.6, 15.0))
    add("hip", "stole_f2", (-1.7, -3.5, 4.0), (1.7, -2.8, 10.0), uv_robe, {"north": uv_bronze}, rot=(-12, 0, 0), orig=(0, -3.1, 9.8))
    add("waist", "waist_c", (-3.9, -2.2, 15.6), (3.9, 2.2, 19.8), uv_robe)
    add("chest", "chest_c", (-4.5, -2.6, 19.6), (4.5, 2.6, 27.0), uv_robe)
    add("chest", "sash_l", (1.2, -3.1, 20.0), (4.2, -2.2, 26.6), uv_bronze, rot=(6, -6, -10), orig=(2.7, -2.6, 23.3))
    add("chest", "sash_r", (-4.2, -3.1, 20.0), (-1.2, -2.2, 26.6), uv_bronze, rot=(6, 6, 10), orig=(-2.7, -2.6, 23.3))
    add("chest", "mantle_f", (-5.4, -3.3, 24.4), (5.4, 3.3, 27.4), uv_robe, {"up": uv_bronze}, rot=(8, 0, 0), orig=(0, 0, 26.0))
    for side, sgn, bnm in (("l", 1.0, "arm_l"), ("r", -1.0, "arm_r")):
        ax = 6.0 * sgn
        add(bnm, f"sh_{side}", (4.2 if sgn > 0 else -8.6, -3.0, 24.4), (8.6 if sgn > 0 else -4.2, 3.0, 27.4), uv_robe, {"up": uv_bronze}, rot=(0, -22 * sgn, 0), orig=(4.8 * sgn, 0, 26.6))
        add(bnm, f"up_{side}", (ax - 1.5, -1.9, 19.2), (ax + 1.5, 1.9, 24.8), uv_robe)
        add(bnm, f"bell_{side}", (ax - 2.1, -2.6, 14.4), (ax + 2.1, 2.4, 19.8), uv_robe, {"north": uv_bronze}, rot=(-14, -8 * sgn, 0), orig=(ax, -0.2, 19.4))
    add("head", "head_c", (-3.7, -3.7, 27.2), (3.7, 3.7, 34.4), uv_dark, {"north": uv_face})
    add("head", "cowl_top", (-4.4, -4.8, 33.4), (4.4, 4.4, 35.6), uv_robe, rot=(12, 0, 0), orig=(0, 0, 34.5))
    add("head", "cowl_l", (3.1, -4.6, 27.4), (4.4, 1.8, 33.8), uv_robe, rot=(0, -6, -12), orig=(3.7, -1.4, 30.6))
    add("head", "cowl_r", (-4.4, -4.6, 27.4), (-3.1, 1.8, 33.8), uv_robe, rot=(0, 6, 12), orig=(-3.7, -1.4, 30.6))
    add("head", "cowl_tail1", (-3.2, 3.4, 30.2), (3.2, 7.0, 34.4), uv_robe, rot=(-32, 0, 0), orig=(0, 4.0, 33.6))
    add("head", "cowl_tail2", (-2.2, 5.8, 27.2), (2.2, 8.8, 31.0), uv_dark, rot=(-50, 0, 0), orig=(0, 6.4, 30.2))
    # Wooden Pilgrim Staff with Hanging Iron Cage Lantern!
    add("weapon_r", "staff", (-7.8, -4.2, 1.0), (-6.4, -2.8, 33.0), uv_wood)
    add("weapon_r", "staff_ring", (-8.0, -4.4, 28.0), (-6.2, -2.6, 29.6), uv_bronze)
    add("weapon_r", "crook1", (-7.8, -8.4, 32.2), (-6.4, -2.8, 33.8), uv_bronze, rot=(-12, 0, 0), orig=(-7.1, -3.5, 33.0))
    add("weapon_r", "lan_cap", (-8.6, -9.6, 31.2), (-5.6, -6.6, 32.6), uv_bronze)
    add("weapon_r", "lantern", (-8.1, -9.1, 26.8), (-6.1, -7.1, 31.4), uv_lan)
    add("weapon_r", "lan_base", (-8.5, -9.5, 25.8), (-5.7, -6.7, 27.0), uv_bronze)
    add("cloak", "cape_1", (-4.8, 2.8, 17.6), (4.8, 3.6, 26.4), uv_robe, rot=(10, 0, 0), orig=(0, 3.1, 26.2))
    add("cloak", "cape_2", (-5.4, 4.0, 10.6), (5.4, 4.8, 18.0), uv_robe, rot=(16, 0, 0), orig=(0, 4.3, 17.8))
    add("cloak", "cape_hl", (0.2, 5.4, 5.2), (5.8, 6.2, 11.2), uv_robe, rot=(22, -6, 6), orig=(3.0, 5.8, 11.0))
    add("cloak", "cape_hr", (-5.8, 5.4, 6.2), (-0.2, 6.2, 11.2), uv_robe, rot=(18, 6, -6), orig=(-3.0, 5.8, 11.0))

    anims = author_animations(arm, _std_humanoid_clips())
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Normal", "archetype": "HUMANOID_MOB", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_moss_sentinel(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_moss_sentinel"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.86, metallic=0.10)

    arm = create_armature(sc, "Sentinel", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 11.5)), ("torso", "pelvis", (0, 0, 17.5)),
        ("core_crystal", "torso", (0, -6.5, 23.0)), ("head", "torso", (0, -3.5, 30.0)),
        ("shoulder_l", "torso", (9.6, 0, 28.0)), ("shoulder_r", "torso", (-9.6, 0, 28.0)),
        ("arm_l", "shoulder_l", (11.2, 0, 21.0)), ("arm_r", "shoulder_r", (-11.2, 0, 21.0)),
        ("leg_l", "pelvis", (4.8, 0, 11.5)), ("leg_r", "pelvis", (-4.8, 0, 11.5)),
    ])
    uv_face, uv_st, uv_ms, uv_em = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_br, uv_vine, uv_dk = tile(0, 1), tile(1, 1), tile(2, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_st, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"snt_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Sculpted Medieval Temple Sanctuary Stone Sentinel (3-toe feet, beveled chest, 3 back pillars, draping vines, carved tower shield!)
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 4.8 * sgn
        add(bnm, f"foot_{side}", (cx - 2.8, -4.2, 0.0), (cx + 2.8, 3.4, 3.2), uv_dk)
        for ti, txo in enumerate((-1.8, 0.0, 1.8)):
            add(bnm, f"toe_{side}_{ti}", (cx + txo - 0.75, -5.8, 0.0), (cx + txo + 0.75, -4.0, 2.0), uv_st, rot=(16, 0, -txo * 4), orig=(cx + txo, -4.2, 1.0))
        add(bnm, f"shin_{side}", (cx - 2.3, -2.8, 3.0), (cx + 2.3, 2.8, 11.8), uv_ms, rot=(6, -4 * sgn, 0), orig=(cx, 0, 7.2))
        add(bnm, f"knee_{side}", (cx - 2.5, -3.9, 8.2), (cx + 2.5, -1.6, 12.4), uv_br, rot=(18, 0, 0), orig=(cx, -2.6, 10.3))
    add("pelvis", "pelvis_c", (-5.2, -3.4, 11.2), (5.2, 3.4, 17.2), uv_dk)
    add("pelvis", "loin_slab", (-3.4, -4.4, 9.8), (3.4, -3.0, 16.0), uv_br, rot=(-14, 0, 0), orig=(0, -3.6, 15.8))
    add("torso", "waist_ring", (-4.8, -3.6, 16.8), (4.8, 3.6, 19.2), uv_br)
    add("torso", "chest_c", (-7.6, -5.8, 18.8), (7.6, 4.6, 29.8), uv_ms, {"up": uv_vine}, rot=(8, 0, 0), orig=(0, -0.5, 24.0))
    add("torso", "chest_bevel_l", (2.4, -6.8, 19.8), (8.4, -1.6, 29.4), uv_ms, {"up": uv_vine}, rot=(10, -8, -16), orig=(5.4, -4.2, 24.6))
    add("torso", "chest_bevel_r", (-8.4, -6.8, 19.8), (-2.4, -1.6, 29.4), uv_st, {"up": uv_vine}, rot=(10, 8, 16), orig=(-5.4, -4.2, 24.6))
    # 3 Staggered Ancient Temple Back Pillars + Draping Emerald Vines!
    add("torso", "back_p_c", (-2.6, 3.8, 22.0), (2.6, 7.8, 36.2), uv_st, {"up": uv_vine}, rot=(-20, 4, 0), orig=(0, 5.6, 24.0))
    add("torso", "back_p_l", (2.8, 3.4, 21.4), (7.0, 7.2, 33.4), uv_ms, {"up": uv_vine}, rot=(-16, -22, -10), orig=(4.8, 5.2, 23.0))
    add("torso", "back_p_r", (-7.0, 3.4, 21.4), (-2.8, 7.2, 34.2), uv_st, {"up": uv_vine}, rot=(-22, 24, 10), orig=(-4.8, 5.2, 23.0))
    add("torso", "back_vine", (-1.8, 6.8, 17.6), (1.0, 8.0, 29.4), uv_vine, rot=(-10, 0, 0), orig=(-0.4, 7.4, 29.0))
    add("core_crystal", "em_bezel", (-3.8, -7.2, 19.4), (3.8, -5.8, 27.0), uv_br, rot=(8, 45, 0), orig=(0, -6.5, 23.2))
    add("core_crystal", "em_core", (-2.6, -7.8, 20.6), (2.6, -6.6, 25.8), uv_em, rot=(8, 45, 0), orig=(0, -7.2, 23.2))
    add("head", "head_c", (-3.8, -7.8, 28.6), (3.8, -1.4, 35.2), uv_st, {"north": uv_face, "up": uv_vine}, rot=(8, 0, 0), orig=(0, -4.6, 31.8))
    add("head", "head_brow", (-4.3, -8.4, 33.0), (4.3, -4.8, 35.2), uv_dk, {"up": uv_vine}, rot=(18, 0, 0), orig=(0, -6.6, 34.1))
    add("head", "head_vine", (2.4, -8.2, 28.4), (3.8, -7.2, 33.8), uv_vine, rot=(8, -6, 0), orig=(3.1, -7.7, 33.4))
    add("shoulder_l", "sh_l", (7.8, -4.4, 24.2), (14.6, 3.8, 31.4), uv_ms, {"up": uv_vine}, rot=(6, -18, 0), orig=(9.4, 0, 28.2))
    add("shoulder_l", "sh_l_col", (9.6, -2.6, 30.8), (13.4, 1.4, 35.2), uv_st, {"up": uv_vine}, rot=(6, -22, 0), orig=(11.4, -0.6, 31.4))
    add("shoulder_l", "sh_l_vine", (12.4, -4.6, 18.8), (14.2, -3.4, 28.4), uv_vine, rot=(4, -12, 0), orig=(13.3, -4.0, 28.0))
    add("arm_l", "arm_l_u", (9.2, -3.0, 14.0), (13.6, 2.4, 24.6), uv_dk, rot=(8, -6, 0), orig=(11.4, -0.3, 24.0))
    add("arm_l", "sh_top", (11.8, -7.6, 15.0), (14.4, 3.6, 23.0), uv_st, {"east": uv_ms, "up": uv_br}, rot=(-10, -8, 0), orig=(13.0, -2.0, 19.0))
    add("arm_l", "sh_low", (12.0, -6.2, 8.0), (14.2, 2.2, 15.4), uv_br, rot=(-10, -10, 0), orig=(13.0, -2.0, 11.7))
    add("shoulder_r", "sh_r", (-15.0, -4.6, 24.0), (-7.8, 4.0, 32.0), uv_br, {"up": uv_vine}, rot=(8, 20, 0), orig=(-9.4, 0, 28.2))
    add("shoulder_r", "sh_r_spk", (-14.2, -2.0, 31.0), (-10.0, 2.2, 36.2), uv_st, rot=(-12, 30, 0), orig=(-12.0, 0, 31.6))
    add("arm_r", "arm_r_u", (-13.8, -3.0, 15.0), (-9.2, 2.4, 24.4), uv_dk, rot=(10, 6, 0), orig=(-11.5, -0.3, 24.0))
    add("arm_r", "arm_r_band", (-14.4, -3.6, 14.6), (-8.8, 2.8, 17.2), uv_br, rot=(-10, 4, 0), orig=(-11.6, -0.4, 15.9))
    add("arm_r", "arm_r_f", (-15.0, -5.8, 6.6), (-8.8, 2.8, 15.8), uv_ms, {"up": uv_br}, rot=(-16, 4, 0), orig=(-11.8, -1.5, 15.4))

    anims = author_animations(arm, _std_construct_clips())
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Elite", "archetype": "HEAVY_CONSTRUCT", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_warhound(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_gilded_warhound"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.62, metallic=0.28)

    arm = create_armature(sc, "Warhound", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.5, 13.5)), ("chest", "body", (0, -5.5, 15.5)),
        ("neck", "chest", (0, -10.8, 17.5)), ("head", "neck", (0, -15.0, 19.0)), ("jaw", "head", (0, -17.5, 15.2)),
        ("leg_fl", "chest", (5.2, -7.8, 12.6)), ("leg_fr", "chest", (-5.2, -7.8, 12.6)),
        ("leg_bl", "body", (4.8, 7.6, 12.8)), ("leg_br", "body", (-4.8, 7.6, 12.8)),
        ("tail_base", "body", (0, 11.2, 16.0)), ("tail_tip", "tail_base", (0, 16.6, 17.4)),
    ])
    uv_face, uv_fur, uv_steel, uv_red = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_gold, uv_fang = tile(0, 1), tile(1, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_fur, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"whd_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Sculpted Athletic War-Mastiff Anatomy (tapered waist, muscular haunches, deep chest, curved overlapping iron barding!)
    add("body", "waist", (-4.2, -1.0, 11.4), (4.2, 11.0, 18.8), uv_fur, rot=(-10, 0, 0), orig=(0, 5.0, 15.0))
    add("body", "belly_tuck", (-3.2, -0.4, 9.8), (3.2, 9.4, 12.0), uv_fur, rot=(-16, 0, 0), orig=(0, 4.5, 10.9))
    add("body", "haunch_l", (3.2, 4.6, 10.2), (6.0, 11.4, 17.8), uv_fur, rot=(12, 0, 8), orig=(4.6, 8.0, 14.0))
    add("body", "haunch_r", (-6.0, 4.6, 10.2), (-3.2, 11.4, 17.8), uv_fur, rot=(12, 0, -8), orig=(-4.6, 8.0, 14.0))
    add("body", "barding_rear1", (-5.0, 0.0, 16.4), (5.0, 6.0, 20.0), uv_steel, {"up": uv_gold}, rot=(-12, 0, 0), orig=(0, 3.0, 18.2))
    add("body", "barding_rear2", (-4.6, 5.4, 15.4), (4.6, 10.6, 18.8), uv_steel, rot=(-16, 0, 0), orig=(0, 8.0, 17.1))
    add("body", "flank_skirt_l", (4.4, 0.4, 13.0), (6.2, 9.2, 17.8), uv_red, {"east": uv_red}, rot=(-10, 18, 6), orig=(5.0, 4.8, 17.0))
    add("body", "flank_skirt_r", (-6.2, 0.4, 13.0), (-4.4, 9.2, 17.8), uv_red, {"west": uv_red}, rot=(-10, -18, -6), orig=(-5.0, 4.8, 17.0))

    add("chest", "chest_bulk", (-5.8, -10.2, 10.6), (5.8, 0.0, 20.6), uv_fur, rot=(8, 0, 0), orig=(0, -5.0, 15.6))
    add("chest", "chest_breast", (-4.6, -12.4, 11.6), (4.6, -8.8, 18.8), uv_fur, rot=(24, 0, 0), orig=(0, -10.6, 15.2))
    add("chest", "barding_front1", (-6.4, -9.8, 17.0), (6.4, -4.2, 22.0), uv_steel, {"up": uv_gold}, rot=(10, 0, 0), orig=(0, -7.0, 19.5))
    add("chest", "barding_front2", (-6.0, -4.6, 17.6), (6.0, 0.4, 21.8), uv_steel, rot=(-6, 0, 0), orig=(0, -2.1, 19.7))
    add("chest", "plate_sh_l1", (5.2, -9.8, 14.0), (7.8, -2.4, 20.8), uv_steel, {"up": uv_gold}, rot=(-8, 22, 14), orig=(6.0, -6.0, 17.4))
    add("chest", "plate_sh_l2", (5.8, -8.8, 11.4), (8.0, -3.2, 15.6), uv_red, rot=(0, 28, 12), orig=(6.6, -6.0, 14.8))
    add("chest", "plate_sh_r1", (-7.8, -9.8, 14.0), (-5.2, -2.4, 20.8), uv_steel, {"up": uv_gold}, rot=(-8, -22, -14), orig=(-6.0, -6.0, 17.4))
    add("chest", "plate_sh_r2", (-8.0, -8.8, 11.4), (-5.8, -3.2, 15.6), uv_red, rot=(0, -28, -12), orig=(-6.6, -6.0, 14.8))
    add("chest", "spine_spike1", (-1.4, -7.8, 21.6), (1.4, -3.4, 26.2), uv_steel, rot=(-24, 0, 0), orig=(0, -5.6, 22.2))
    add("chest", "spine_spike2", (-1.2, -2.8, 20.8), (1.2, 1.4, 25.0), uv_steel, rot=(-30, 0, 0), orig=(0, -0.7, 21.4))
    add("body", "spine_spike3", (-1.0, 2.2, 19.4), (1.0, 6.2, 23.2), uv_steel, rot=(-34, 0, 0), orig=(0, 4.2, 20.0))

    # Muscular Angled Neck + Spiked Iron War-Collar (4 angled spikes!) + Hanging Broken Chain
    add("neck", "neck_c", (-4.2, -14.0, 14.6), (4.2, -8.8, 21.6), uv_fur, rot=(22, 0, 0), orig=(0, -11.4, 18.0))
    add("neck", "spiked_collar", (-4.9, -13.2, 15.0), (4.9, -10.6, 22.0), uv_steel, {"up": uv_gold}, rot=(22, 0, 0), orig=(0, -11.9, 18.5))
    add("neck", "collar_spk_l", (4.4, -12.6, 17.4), (6.8, -11.2, 19.4), uv_gold, rot=(14, 26, 14), orig=(5.0, -11.9, 18.4))
    add("neck", "collar_spk_r", (-6.8, -12.6, 17.4), (-4.4, -11.2, 19.4), uv_gold, rot=(14, -26, -14), orig=(-5.0, -11.9, 18.4))
    add("neck", "collar_chain", (-0.9, -13.8, 11.4), (0.9, -12.2, 15.2), uv_steel, rot=(-12, 0, 0), orig=(0, -13.0, 15.0))

    # Sculpted Armored War-Mastiff Head: chanfron, angled brows, cheek jowls, swept cropped ears, snarling 4-fang jaw!
    add("head", "skull", (-4.6, -19.2, 16.0), (4.6, -11.4, 23.8), uv_fur, {"north": uv_face, "up": uv_steel}, rot=(8, 0, 0), orig=(0, -15.3, 19.9))
    add("head", "brow_l", (0.8, -19.8, 22.0), (5.2, -13.2, 24.4), uv_steel, {"up": uv_gold}, rot=(16, 14, -10), orig=(3.0, -16.5, 23.2))
    add("head", "brow_r", (-5.2, -19.8, 22.0), (-0.8, -13.2, 24.4), uv_steel, {"up": uv_gold}, rot=(16, -14, 10), orig=(-3.0, -16.5, 23.2))
    add("head", "jowl_l", (3.8, -18.4, 15.2), (6.2, -12.8, 19.8), uv_fur, rot=(-8, 18, 18), orig=(5.0, -15.6, 17.5))
    add("head", "jowl_r", (-6.2, -18.4, 15.2), (-3.8, -12.8, 19.8), uv_fur, rot=(-8, -18, -18), orig=(-5.0, -15.6, 17.5))
    add("head", "snout_up", (-2.8, -25.4, 16.6), (2.8, -18.8, 20.6), uv_fur, {"up": uv_steel}, rot=(10, 0, 0), orig=(0, -22.1, 18.6))
    add("head", "chanfron_bridge", (-1.8, -25.0, 19.6), (1.8, -18.4, 21.8), uv_steel, {"up": uv_gold}, rot=(16, 0, 0), orig=(0, -21.7, 20.7))
    add("head", "fang_ul", (1.7, -24.6, 14.8), (2.6, -23.6, 16.8), uv_fang, rot=(8, 0, 0), orig=(2.1, -24.1, 16.6))
    add("head", "fang_ur", (-2.6, -24.6, 14.8), (-1.7, -23.6, 16.8), uv_fang, rot=(8, 0, 0), orig=(-2.1, -24.1, 16.6))
    add("jaw", "jaw_low", (-2.4, -24.4, 13.0), (2.4, -18.0, 15.6), uv_fur, {"up": uv_red}, rot=(-16, 0, 0), orig=(0, -18.4, 15.2))
    add("jaw", "fang_ll", (1.4, -23.8, 14.8), (2.2, -23.0, 16.4), uv_fang, rot=(-16, 0, 0), orig=(1.8, -23.4, 15.0))
    add("jaw", "fang_lr", (-2.2, -23.8, 14.8), (-1.4, -23.0, 16.4), uv_fang, rot=(-16, 0, 0), orig=(-1.8, -23.4, 15.0))
    add("head", "ear_l", (2.4, -15.2, 23.0), (5.0, -12.6, 27.8), uv_fur, {"up": uv_steel}, rot=(-18, 22, 10), orig=(3.6, -13.9, 23.6))
    add("head", "ear_r", (-5.0, -15.2, 23.0), (-2.4, -12.6, 27.8), uv_fur, {"up": uv_steel}, rot=(-18, -22, -10), orig=(-3.6, -13.9, 23.6))

    # Digitigrade Muscular Armored Legs + 12 Individual 3D Ivory Claws!
    for side, sgn, bnm in (("l", 1.0, "leg_fl"), ("r", -1.0, "leg_fr")):
        cx = 5.2 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.8, -9.6, 6.4), (cx + 1.8, -5.8, 13.4), uv_fur, rot=(14, 0, 0), orig=(cx, -7.7, 12.8))
        add(bnm, f"elbow_{bnm}", (cx - 1.3, -6.4, 6.2), (cx + 1.3, -4.6, 9.4), uv_steel, rot=(-18, 0, 0), orig=(cx, -5.5, 7.8))
        add(bnm, f"guard_{bnm}", (cx - 1.9, -9.4, 2.6), (cx + 1.9, -6.2, 7.6), uv_steel, rot=(-8, 0, 0), orig=(cx, -7.8, 7.2))
        add(bnm, f"p_{bnm}", (cx - 2.1, -10.8, 0.0), (cx + 2.1, -5.8, 3.0), uv_fur)
        for ci, ox in enumerate((-1.3, 0.0, 1.3)):
            add(bnm, f"cl_{bnm}_{ci}", (cx + ox - 0.4, -12.2, 0.0), (cx + ox + 0.4, -10.5, 1.6), uv_fang, rot=(18, 0, 0), orig=(cx + ox, -10.7, 0.8))

    for side, sgn, bnm in (("l", 1.0, "leg_bl"), ("r", -1.0, "leg_br")):
        cx = 4.8 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.8, 5.2, 7.2), (cx + 1.8, 9.8, 13.8), uv_fur, rot=(-20, 0, 0), orig=(cx, 7.5, 13.0))
        add(bnm, f"hock_{bnm}", (cx - 1.3, 9.4, 6.2), (cx + 1.3, 11.2, 9.2), uv_steel, rot=(28, 0, 0), orig=(cx, 10.3, 7.7))
        add(bnm, f"l_{bnm}", (cx - 1.6, 7.6, 2.4), (cx + 1.6, 10.4, 8.6), uv_steel, rot=(22, 0, 0), orig=(cx, 9.0, 8.0))
        add(bnm, f"p_{bnm}", (cx - 2.0, 5.4, 0.0), (cx + 2.0, 10.0, 3.0), uv_fur)
        for ci, ox in enumerate((-1.2, 0.0, 1.2)):
            add(bnm, f"cl_{bnm}_{ci}", (cx + ox - 0.4, 4.0, 0.0), (cx + ox + 0.4, 5.7, 1.5), uv_fang, rot=(18, 0, 0), orig=(cx + ox, 5.5, 0.75))

    # 4-Segment Arched Armored War-Hound Tail
    add("tail_base", "t1", (-1.8, 10.4, 14.2), (1.8, 16.6, 17.6), uv_fur, rot=(22, 0, 0), orig=(0, 10.8, 15.8))
    add("tail_base", "t_ring", (-2.1, 13.4, 15.6), (2.1, 16.0, 18.6), uv_steel, rot=(22, 0, 0), orig=(0, 10.8, 15.8))
    add("tail_tip", "t2", (-2.0, 16.0, 16.2), (2.0, 22.0, 19.8), uv_fur, rot=(30, 0, 0), orig=(0, 16.4, 17.4))
    add("tail_tip", "t3", (-1.5, 21.2, 18.8), (1.5, 25.8, 21.8), uv_red, rot=(14, 0, 0), orig=(0, 21.6, 20.0))

    anims = author_animations(arm, _std_quad_clips(stride=22))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Mini Boss", "archetype": "QUADRUPED_BEAST", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_fallen_guardian(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_fallen_guardian"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.45)

    arm = create_armature(sc, "FallenGuardian", [
        ("root", None, (0, 0, 0)), ("hip", "root", (0, 0, 16.5)), ("waist", "hip", (0, 0, 21.5)),
        ("chest", "waist", (0, 0, 27.5)), ("head", "chest", (0, 0, 38.0)),
        ("arm_l", "chest", (9.6, 0, 34.5)), ("arm_r", "chest", (-9.6, 0, 34.5)),
        ("offhand_l", "arm_l", (11.6, -2.0, 22.0)), ("weapon_r", "arm_r", (-10.8, -3.0, 20.0)),
        ("leg_l", "hip", (3.8, 0, 16.5)), ("leg_r", "hip", (-3.8, 0, 16.5)), ("cloak", "chest", (0, 4.4, 36.5)),
    ])
    uv_face, uv_steel, uv_gold, uv_cape = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_solar, uv_blade, uv_shield, uv_crim = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_steel, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"grd_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Monumental Royal Paladin-King Armored Legs (cuisses, shin ridges, spiked knee poleyns, spurs!)
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 3.8 * sgn
        add(bnm, f"thigh_{side}", (cx - 2.7, -2.9, 9.6), (cx + 2.7, 2.9, 16.8), uv_steel, rot=(0, -3 * sgn, 0), orig=(cx, 0, 16.5))
        add(bnm, f"cuisse_{side}", (cx - 2.9, -3.4, 11.0), (cx + 2.9, -2.2, 16.2), uv_steel, rot=(-6, -3 * sgn, 0), orig=(cx, -2.8, 13.6))
        add(bnm, f"shin_{side}", (cx - 2.6, -2.8, 3.0), (cx + 2.6, 2.8, 10.2), uv_steel, rot=(4, -2 * sgn, 0), orig=(cx, 0, 9.8))
        add(bnm, f"shin_ridge_{side}", (cx - 0.9, -3.5, 3.6), (cx + 0.9, -2.4, 9.6), uv_gold, rot=(4, -2 * sgn, 0), orig=(cx, -3.0, 6.6))
        add(bnm, f"knee_{side}", (cx - 2.6, -4.3, 8.4), (cx + 2.6, -2.4, 12.8), uv_gold, rot=(18, 0, 0), orig=(cx, -3.2, 10.6))
        add(bnm, f"knee_spk_{side}", (cx - 0.8, -5.2, 9.6), (cx + 0.8, -3.8, 11.6), uv_gold, rot=(28, 0, 0), orig=(cx, -4.4, 10.6))
        add(bnm, f"boot_{side}", (cx - 2.9, -4.4, 0.0), (cx + 2.9, 3.2, 3.4), uv_steel, {"up": uv_gold})
        add(bnm, f"toe_{side}", (cx - 2.2, -5.8, 0.0), (cx + 2.2, -4.0, 2.4), uv_gold, rot=(14, 0, 0), orig=(cx, -4.4, 1.2))
        add(bnm, f"spur_{side}", (cx - 0.6, 3.0, 1.0), (cx + 0.6, 4.8, 2.0), uv_gold, rot=(-10, 0, 0), orig=(cx, 3.2, 1.5))

    # Royal Faulds + 4 Layered Flared Tassets + 3-Panel Embroidered Solar Tabard!
    add("hip", "pelvis", (-5.8, -3.4, 16.2), (5.8, 3.4, 21.6), uv_steel)
    add("hip", "belt", (-6.4, -3.9, 19.2), (6.4, 3.9, 21.8), uv_gold)
    add("hip", "buckle", (-1.8, -4.6, 18.8), (1.8, -3.5, 22.4), uv_solar, rot=(0, 45, 0), orig=(0, -4.0, 20.6))
    add("hip", "tasset_l1", (5.4, -3.6, 12.0), (7.8, 3.6, 19.8), uv_steel, {"east": uv_gold}, rot=(0, 18, 0), orig=(6.0, 0, 19.6))
    add("hip", "tasset_l2", (6.2, -3.0, 9.0), (8.2, 3.0, 13.4), uv_gold, rot=(0, 26, 0), orig=(6.8, 0, 13.0))
    add("hip", "tasset_r1", (-7.8, -3.6, 12.0), (-5.4, 3.6, 19.8), uv_steel, {"west": uv_gold}, rot=(0, -18, 0), orig=(-6.0, 0, 19.6))
    add("hip", "tasset_r2", (-8.2, -3.0, 9.0), (-6.2, 3.0, 13.4), uv_gold, rot=(0, -26, 0), orig=(-6.8, 0, 13.0))
    add("hip", "tabard_1", (-3.6, -4.2, 13.0), (3.6, -3.4, 19.8), uv_cape, rot=(-6, 0, 0), orig=(0, -3.8, 19.6))
    add("hip", "tabard_2", (-3.0, -4.7, 7.6), (3.0, -3.9, 13.4), uv_cape, rot=(-14, 0, 0), orig=(0, -4.2, 13.2))
    add("hip", "tabard_3", (-2.2, -5.4, 4.8), (2.2, -4.6, 8.2), uv_crim, rot=(-22, 0, 0), orig=(0, -4.9, 8.0))

    # V-Tapered Royal Solar-Heart Cuirass + Angled Faulds + Raised Sternum Crest + 2-Piece Gorget!
    add("waist", "waist_c", (-5.8, -3.5, 21.4), (5.8, 3.5, 27.4), uv_steel)
    add("waist", "ab_lame1", (-5.4, -4.3, 22.2), (5.4, -3.0, 24.4), uv_gold, rot=(8, 0, 0), orig=(0, -3.6, 23.3))
    add("waist", "ab_lame2", (-5.7, -4.4, 24.4), (5.7, -3.1, 26.6), uv_steel, rot=(6, 0, 0), orig=(0, -3.7, 25.5))
    add("chest", "cuirass", (-7.6, -4.3, 27.2), (7.6, 4.3, 37.8), uv_steel, {"north": uv_solar})
    add("chest", "breast_l", (0.5, -5.4, 28.2), (7.2, -3.6, 37.0), uv_steel, {"north": uv_solar, "up": uv_gold}, rot=(6, 0, -14), orig=(3.8, -4.4, 32.6))
    add("chest", "breast_r", (-7.2, -5.4, 28.2), (-0.5, -3.6, 37.0), uv_steel, {"north": uv_solar, "up": uv_gold}, rot=(6, 0, 14), orig=(-3.8, -4.4, 32.6))
    add("chest", "sternum", (-1.0, -6.0, 28.0), (1.0, -4.6, 37.2), uv_gold, rot=(8, 0, 0), orig=(0, -5.2, 32.6))
    add("chest", "gorget_f", (-5.6, -5.5, 36.0), (5.6, -3.0, 39.2), uv_gold, rot=(20, 0, 0), orig=(0, -4.2, 37.6))
    add("chest", "gorget_b", (-5.6, 3.0, 36.2), (5.6, 5.6, 39.6), uv_gold, rot=(-20, 0, 0), orig=(0, 4.2, 37.8))

    # Triple-Tiered Winged Royal Paladin Pauldrons + Multi-Feather Golden Wing Crests + Couters!
    for side, sgn, bnm in (("l", 1.0, "arm_l"), ("r", -1.0, "arm_r")):
        ax = 9.8 * sgn
        add(bnm, f"p1_{side}", (7.2 if sgn > 0 else -14.6, -4.8, 34.0), (14.6 if sgn > 0 else -7.2, 4.8, 39.2), uv_steel, {"up": uv_gold}, rot=(0, -18 * sgn, 0), orig=(8.0 * sgn, 0, 37.6))
        add(bnm, f"p2_{side}", (9.0 if sgn > 0 else -15.4, -4.4, 30.4), (15.4 if sgn > 0 else -9.0, 4.4, 35.0), uv_gold, rot=(0, -30 * sgn, 0), orig=(9.6 * sgn, 0, 34.2))
        add(bnm, f"p3_{side}", (10.0 if sgn > 0 else -15.4, -3.8, 27.4), (15.4 if sgn > 0 else -10.0, 3.8, 31.2), uv_steel, rot=(0, -40 * sgn, 0), orig=(10.6 * sgn, 0, 30.4))
        add(bnm, f"wing1_{side}", (11.2 if sgn > 0 else -14.0, -1.2, 38.0), (14.0 if sgn > 0 else -11.2, 2.2, 45.8), uv_gold, rot=(-14, -26 * sgn, 0), orig=(12.4 * sgn, 0.5, 38.6))
        add(bnm, f"wing2_{side}", (12.4 if sgn > 0 else -14.8, 0.8, 36.4), (14.8 if sgn > 0 else -12.4, 3.8, 43.2), uv_gold, rot=(-28, -36 * sgn, 0), orig=(13.4 * sgn, 2.2, 37.0))
        add(bnm, f"arm_u_{side}", (ax - 2.4, -2.8, 25.0), (ax + 2.4, 2.8, 33.6), uv_steel, rot=(0, -6 * sgn, 0), orig=(ax, 0, 33.0))
        add(bnm, f"couter_{side}", (ax + 0.4 * sgn - 1.8, -2.2, 23.6), (ax + 0.4 * sgn + 1.8, 3.4, 27.2), uv_gold, rot=(-12, -22 * sgn, 0), orig=(ax + 0.4 * sgn, 0.6, 25.4))
        add(bnm, f"gaunt_{side}", (ax - 2.6, -3.2, 18.4), (ax + 2.6, 3.2, 25.6), uv_steel, {"up": uv_gold}, rot=(-14, 0, 0), orig=(ax, 0, 25.2))

    # Faceted Royal Greathelm + Cheek Plates + Chin Guard + 7-Spire Broken Sunburst Halo Crown!
    add("head", "helm_c", (-4.8, -4.8, 38.2), (4.8, 4.8, 47.2), uv_steel, {"north": uv_face, "up": uv_gold})
    add("head", "helm_crown", (-4.1, -4.1, 47.0), (4.1, 4.1, 49.0), uv_steel, {"up": uv_gold})
    add("head", "helm_brow", (-5.4, -5.8, 43.6), (5.4, -4.0, 45.8), uv_gold, rot=(14, 0, 0), orig=(0, -4.9, 44.7))
    add("head", "helm_cheek_l", (3.8, -5.4, 37.8), (5.4, -0.8, 44.4), uv_steel, rot=(0, 8, -14), orig=(4.6, -3.1, 41.1))
    add("head", "helm_cheek_r", (-5.4, -5.4, 37.8), (-3.8, -0.8, 44.4), uv_steel, rot=(0, -8, 14), orig=(-4.6, -3.1, 41.1))
    add("head", "helm_chin", (-3.0, -5.5, 37.4), (3.0, -4.0, 40.0), uv_steel, rot=(-12, 0, 0), orig=(0, -4.7, 38.7))
    add("head", "crown_band", (-5.4, -5.4, 46.6), (5.4, 5.4, 48.6), uv_gold)
    add("head", "sun_c", (-1.2, -5.6, 48.4), (1.2, -4.0, 54.6), uv_gold, rot=(-8, 0, 0), orig=(0, -4.8, 48.6))
    add("head", "sun_l1", (2.2, -5.4, 48.4), (4.0, -3.8, 53.2), uv_gold, rot=(-6, -18, 0), orig=(3.1, -4.6, 48.6))
    add("head", "sun_r1", (-4.0, -5.4, 48.4), (-2.2, -3.8, 51.4), uv_gold, rot=(-6, 18, 0), orig=(-3.1, -4.6, 48.6))
    add("head", "sun_l2", (4.4, -2.0, 48.2), (6.0, 0.2, 52.4), uv_gold, rot=(0, -34, 0), orig=(5.0, -0.9, 48.6))
    add("head", "sun_r2", (-6.0, -2.0, 48.2), (-4.4, 0.2, 52.0), uv_gold, rot=(0, 34, 0), orig=(-5.0, -0.9, 48.6))

    # Sculpted 5-Part Beveled Sanctuary Tower Shield (left) + Monumental Solar-Etched Relic Greatsword (right!)
    add("offhand_l", "sh_top", (13.0, -7.8, 22.0), (14.8, 5.8, 33.4), uv_shield, rot=(0, -6, 0), orig=(13.8, -1.0, 27.5))
    add("offhand_l", "sh_rim_t", (13.4, -8.2, 32.8), (15.2, 6.2, 34.4), uv_gold, rot=(0, -6, 0), orig=(14.2, -1.0, 33.6))
    add("offhand_l", "sh_mid", (13.1, -6.8, 12.6), (14.7, 4.8, 22.4), uv_shield, rot=(0, -8, 0), orig=(13.8, -1.0, 17.5))
    add("offhand_l", "sh_tip", (13.2, -4.6, 7.2), (14.6, 2.6, 13.0), uv_gold, rot=(0, -10, 0), orig=(13.8, -1.0, 10.4))
    add("offhand_l", "sh_boss", (14.4, -3.2, 20.6), (15.8, 1.2, 25.0), uv_solar, rot=(45, -6, 0), orig=(15.0, -1.0, 22.8))

    add("weapon_r", "sw_pom", (-11.6, -1.0, 18.6), (-9.2, 1.4, 21.0), uv_gold, rot=(45, 0, 0), orig=(-10.4, 0.2, 19.8))
    add("weapon_r", "sw_grip", (-11.2, -7.8, 19.0), (-9.6, -0.4, 20.6), uv_crim)
    add("weapon_r", "sw_gd_c", (-11.8, -9.8, 18.0), (-9.0, -7.2, 21.6), uv_gold)
    add("weapon_r", "sw_gd_u", (-11.6, -10.2, 21.2), (-9.2, -7.6, 28.4), uv_gold, rot=(-26, 0, 0), orig=(-10.4, -8.2, 21.4))
    add("weapon_r", "sw_gd_d", (-11.6, -10.2, 11.2), (-9.2, -7.6, 18.4), uv_gold, rot=(26, 0, 0), orig=(-10.4, -8.2, 18.2))
    add("weapon_r", "sw_b1", (-11.2, -24.4, 17.8), (-9.6, -8.8, 22.0), uv_blade)
    add("weapon_r", "sw_b2", (-11.0, -36.2, 18.4), (-9.8, -24.0, 21.4), uv_blade)
    add("weapon_r", "sw_tip", (-10.8, -43.4, 19.1), (-10.0, -35.8, 20.7), uv_blade)

    # 6-Panel Sweeping Royal Crimson & Gold Cape!
    add("cloak", "c_mantle", (-8.4, 3.8, 33.4), (8.4, 5.4, 37.8), uv_cape, rot=(6, 0, 0), orig=(0, 4.6, 37.2))
    add("cloak", "c_top", (-7.8, 4.4, 25.4), (7.8, 5.4, 34.0), uv_cape, rot=(9, 0, 0), orig=(0, 4.8, 33.8))
    add("cloak", "c_mid", (-8.6, 5.8, 15.0), (8.6, 6.8, 26.0), uv_cape, rot=(16, 0, 0), orig=(0, 6.2, 25.8))
    add("cloak", "c_hl", (2.8, 7.8, 5.8), (9.2, 8.8, 15.6), uv_cape, rot=(22, -6, 6), orig=(6.0, 8.2, 15.4))
    add("cloak", "c_hc", (-3.2, 8.0, 4.2), (3.2, 9.0, 15.6), uv_cape, rot=(20, 0, 0), orig=(0, 8.4, 15.4))
    add("cloak", "c_hr", (-9.2, 7.8, 5.2), (-2.8, 8.8, 15.6), uv_cape, rot=(24, 6, -6), orig=(-6.0, 8.2, 15.4))

    anims = author_animations(arm, _std_humanoid_clips(arm_r_idle=-12, arm_l_idle=-14, attack_r=-120))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "World Guardian", "archetype": "HUMANOID_MOB", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def main() -> None:
    manifest = []
    for builder in (build_pebble, build_cultist, build_moss_sentinel, build_warhound, build_fallen_guardian):
        sc = clear_scene()
        info = builder(sc)
        manifest.append(info)
        print(f"BUILT_BATCH6 {info['mob_id']}: cuboids={info['cuboids']} bones={info['bones']}", flush=True)
    (MOB_ROOT / "manifests" / "world_01_batch6_manifest.json").write_text(json.dumps({"batch": 6, "mobs": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
