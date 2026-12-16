"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Pure Medieval Replacements (V3+ Sculpted)
Replaces the 3 off-theme models (#06, #16, #21) with 100% grounded Medieval High Fantasy V3+ models:
  #06 valthera_timber_bear          (Normal    · QUADRUPED_BEAST · Valthera Timber Bear)
  #16 valthera_mercenary_halberdier (Elite     · HUMANOID_MOB    · Ironbound Mercenary Halberdier)
  #21 valthera_armored_warbear      (Mini Boss · QUADRUPED_BEAST · Ironclad War-Bear)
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


def build_timber_bear(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_timber_bear"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.90, metallic=0.0)

    arm = create_armature(sc, "TimberBear", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 3.5, 11.0)), ("chest", "body", (0, -4.5, 13.0)),
        ("neck", "chest", (0, -9.0, 14.5)), ("head", "neck", (0, -12.5, 15.2)), ("jaw", "head", (0, -14.5, 12.2)),
        ("leg_fl", "chest", (4.8, -6.5, 9.8)), ("leg_fr", "chest", (-4.8, -6.5, 9.8)),
        ("leg_bl", "body", (4.4, 6.2, 10.0)), ("leg_br", "body", (-4.4, 6.2, 10.0)),
        ("tail_base", "body", (0, 9.8, 12.4)), ("tail_tip", "tail_base", (0, 11.4, 11.8)),
    ])
    uv_face, uv_fur, uv_tan, uv_scar = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_nose, uv_claw, uv_tng, uv_dk = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_fur, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"bear_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Hunched Muscular Woodland Grizzly Body (massive shoulder hump + tapering sturdy haunches!)
    add("body", "hind_core", (-4.8, -1.0, 8.2), (4.8, 9.8, 16.4), uv_fur, {"down": uv_tan}, rot=(-10, 0, 0), orig=(0, 4.4, 12.2))
    add("body", "belly_low", (-3.8, -0.6, 6.8), (3.8, 8.2, 8.8), uv_tan, rot=(-8, 0, 0), orig=(0, 3.8, 7.8))
    add("body", "haunch_l", (3.6, 3.6, 7.6), (6.4, 10.2, 15.6), uv_fur, rot=(10, 0, 8), orig=(5.0, 6.9, 11.6))
    add("body", "haunch_r", (-6.4, 3.6, 7.6), (-3.6, 10.2, 15.6), uv_fur, rot=(10, 0, -8), orig=(-5.0, 6.9, 11.6))
    add("body", "flank_scar_l", (4.4, 0.0, 9.6), (5.8, 5.4, 14.4), uv_scar, rot=(-6, 10, 6), orig=(5.0, 2.7, 12.0))
    add("body", "spine_hump_b", (-3.0, 0.2, 15.2), (3.0, 8.4, 17.6), uv_dk, rot=(-16, 0, 0), orig=(0, 4.3, 16.4))

    add("chest", "chest_bulk", (-6.0, -8.8, 7.6), (6.0, 0.2, 18.0), uv_fur, {"down": uv_tan}, rot=(8, 0, 0), orig=(0, -4.3, 12.8))
    add("chest", "shoulder_hump", (-4.8, -7.8, 16.4), (4.8, -0.6, 20.2), uv_dk, rot=(-10, 0, 0), orig=(0, -4.2, 18.0))
    add("chest", "chest_bib", (-4.4, -10.4, 8.6), (4.4, -7.4, 15.6), uv_tan, rot=(22, 0, 0), orig=(0, -8.9, 12.1))
    add("chest", "sh_musc_l", (4.8, -8.2, 9.6), (7.4, -1.8, 17.2), uv_fur, rot=(6, 14, 10), orig=(6.0, -5.0, 13.4))
    add("chest", "sh_musc_r", (-7.4, -8.2, 9.6), (-4.8, -1.8, 17.2), uv_scar, rot=(6, -14, -10), orig=(-6.0, -5.0, 13.4))

    # Heavy Bear Neck + Sculpted Grizzly Head + Rounded Ears + Snarling 4-Fang Jaw!
    add("neck", "neck_bulk", (-4.4, -11.8, 10.6), (4.4, -7.4, 18.0), uv_fur, rot=(18, 0, 0), orig=(0, -9.6, 14.3))
    add("head", "skull", (-4.4, -16.2, 11.4), (4.4, -9.8, 18.8), uv_fur, {"north": uv_face, "up": uv_dk}, rot=(8, 0, 0), orig=(0, -13.0, 15.1))
    add("head", "brow_l", (0.6, -16.8, 17.0), (4.8, -11.6, 19.2), uv_dk, rot=(14, 12, -8), orig=(2.7, -14.2, 18.1))
    add("head", "brow_r", (-4.8, -16.8, 17.0), (-0.6, -11.6, 19.2), uv_dk, rot=(14, -12, 8), orig=(-2.7, -14.2, 18.1))
    add("head", "cheek_l", (3.6, -15.4, 10.8), (5.8, -10.8, 15.2), uv_fur, rot=(-6, 16, 16), orig=(4.7, -13.1, 13.0))
    add("head", "cheek_r", (-5.8, -15.4, 10.8), (-3.6, -10.8, 15.2), uv_fur, rot=(-6, -16, -16), orig=(-4.7, -13.1, 13.0))
    add("head", "snout_up", (-2.6, -20.6, 12.2), (2.6, -15.8, 16.0), uv_tan, {"up": uv_fur}, rot=(10, 0, 0), orig=(0, -18.2, 14.1))
    add("head", "nose_tip", (-1.6, -21.4, 13.6), (1.6, -20.0, 15.8), uv_nose, rot=(10, 0, 0), orig=(0, -20.7, 14.7))
    add("head", "fang_ul", (1.4, -19.8, 11.0), (2.1, -19.0, 12.6), uv_claw)
    add("head", "fang_ur", (-2.1, -19.8, 11.0), (-1.4, -19.0, 12.6), uv_claw)
    add("jaw", "jaw_low", (-2.2, -19.8, 9.6), (2.2, -15.0, 11.8), uv_tan, {"up": uv_tng}, rot=(-14, 0, 0), orig=(0, -15.4, 11.6))
    add("jaw", "tongue", (-1.2, -19.0, 10.8), (1.2, -15.8, 11.8), uv_tng, rot=(-10, 0, 0), orig=(0, -17.4, 11.3))
    add("jaw", "fang_ll", (1.2, -19.2, 11.0), (1.8, -18.6, 12.4), uv_claw, rot=(-14, 0, 0), orig=(1.5, -18.9, 11.2))
    add("jaw", "fang_lr", (-1.8, -19.2, 11.0), (-1.2, -18.6, 12.4), uv_claw, rot=(-14, 0, 0), orig=(-1.5, -18.9, 11.2))
    add("head", "ear_l", (2.6, -12.6, 18.2), (5.0, -10.8, 21.0), uv_dk, rot=(-10, 20, 8), orig=(3.8, -11.7, 18.6))
    add("head", "ear_r", (-5.0, -12.6, 18.2), (-2.6, -10.8, 21.0), uv_dk, rot=(-10, -20, -8), orig=(-3.8, -11.7, 18.6))

    # Thick Furred Bear Legs + 12 Individual 3D Ivory Bear Claws!
    for side, sgn, bnm in (("l", 1.0, "leg_fl"), ("r", -1.0, "leg_fr")):
        cx = 4.8 * sgn
        add(bnm, f"u_{bnm}", (cx - 2.0, -8.2, 4.6), (cx + 2.0, -4.6, 10.4), uv_fur, rot=(10, 0, 0), orig=(cx, -6.4, 9.8))
        add(bnm, f"l_{bnm}", (cx - 1.8, -7.8, 1.8), (cx + 1.8, -4.8, 5.4), uv_dk, rot=(-6, 0, 0), orig=(cx, -6.3, 5.0))
        add(bnm, f"p_{bnm}", (cx - 2.1, -9.0, 0.0), (cx + 2.1, -4.6, 2.4), uv_dk)
        for ci, ox in enumerate((-1.3, 0.0, 1.3)):
            add(bnm, f"cl_{bnm}_{ci}", (cx + ox - 0.35, -10.4, 0.0), (cx + ox + 0.35, -8.8, 1.4), uv_claw, rot=(18, 0, 0), orig=(cx + ox, -9.0, 0.7))
    for side, sgn, bnm in (("l", 1.0, "leg_bl"), ("r", -1.0, "leg_br")):
        cx = 4.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.9, 4.4, 5.0), (cx + 1.9, 8.4, 10.6), uv_fur, rot=(-14, 0, 0), orig=(cx, 6.4, 10.0))
        add(bnm, f"l_{bnm}", (cx - 1.7, 5.8, 1.8), (cx + 1.7, 8.6, 6.0), uv_dk, rot=(16, 0, 0), orig=(cx, 7.2, 5.4))
        add(bnm, f"p_{bnm}", (cx - 2.0, 4.4, 0.0), (cx + 2.0, 8.4, 2.4), uv_dk)
        for ci, ox in enumerate((-1.2, 0.0, 1.2)):
            add(bnm, f"cl_{bnm}_{ci}", (cx + ox - 0.35, 3.0, 0.0), (cx + ox + 0.35, 4.6, 1.3), uv_claw, rot=(18, 0, 0), orig=(cx + ox, 4.4, 0.65))
    add("tail_base", "tail_stub", (-1.5, 9.4, 11.2), (1.5, 12.2, 13.8), uv_dk, rot=(-24, 0, 0), orig=(0, 9.8, 12.4))

    anims = author_animations(arm, _std_quad_clips(stride=22))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Normal", "archetype": "QUADRUPED_BEAST", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_halberdier(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_mercenary_halberdier"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.56, metallic=0.32)

    arm = create_armature(sc, "Halberdier", [
        ("root", None, (0, 0, 0)), ("hip", "root", (0, 0, 12.4)), ("waist", "hip", (0, 0, 16.0)),
        ("chest", "waist", (0, 0, 20.2)), ("head", "chest", (0, 0, 27.8)),
        ("arm_l", "chest", (6.4, 0, 25.4)), ("arm_r", "chest", (-6.4, 0, 25.4)),
        ("offhand_l", "arm_l", (7.4, -3.5, 17.0)), ("weapon_r", "arm_r", (-7.4, -3.5, 16.5)),
        ("leg_l", "hip", (2.6, 0, 12.4)), ("leg_r", "hip", (-2.6, 0, 12.4)), ("cloak", "chest", (0, 2.8, 26.8)),
    ])
    uv_face, uv_steel, uv_lth, uv_cloak = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_bronze, uv_blade, uv_oak, uv_plume = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_steel, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"hlb_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Veteran Sellsword Articulated Greaves + Spiked Knees + Armored Sabatons
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 2.6 * sgn
        add(bnm, f"thigh_{side}", (cx - 1.9, -2.0, 7.2), (cx + 1.9, 2.0, 12.6), uv_lth, rot=(0, -3 * sgn, 0), orig=(cx, 0, 12.4))
        add(bnm, f"cuisse_{side}", (cx - 2.0, -2.4, 8.2), (cx + 2.0, -1.6, 12.0), uv_steel, rot=(-6, -3 * sgn, 0), orig=(cx, -2.0, 10.1))
        add(bnm, f"shin_{side}", (cx - 1.85, -2.0, 2.2), (cx + 1.85, 2.0, 7.6), uv_steel, rot=(4, -2 * sgn, 0), orig=(cx, 0, 7.4))
        add(bnm, f"shin_r_{side}", (cx - 0.55, -2.5, 2.6), (cx + 0.55, -1.7, 7.0), uv_bronze, rot=(4, -2 * sgn, 0), orig=(cx, -2.1, 4.8))
        add(bnm, f"knee_{side}", (cx - 1.75, -3.0, 6.2), (cx + 1.75, -1.8, 9.2), uv_steel, {"up": uv_bronze}, rot=(18, 0, 0), orig=(cx, -2.2, 7.7))
        add(bnm, f"boot_{side}", (cx - 2.05, -3.2, 0.0), (cx + 2.05, 2.3, 2.5), uv_lth, {"up": uv_steel})
        add(bnm, f"toe_{side}", (cx - 1.5, -4.2, 0.0), (cx + 1.5, -2.8, 1.7), uv_steel, rot=(14, 0, 0), orig=(cx, -3.2, 0.8))

    # Mercenary Belt + Side Sword Scabbard + Coin Pouch + 4 Layered Tassets + Olive Tabard
    add("hip", "pelvis", (-4.2, -2.3, 12.0), (4.2, 2.3, 16.0), uv_lth)
    add("hip", "belt", (-4.6, -2.7, 14.2), (4.6, 2.7, 15.8), uv_lth, {"north": uv_bronze})
    add("hip", "buckle", (-1.3, -3.1, 14.0), (1.3, -2.4, 16.2), uv_bronze)
    add("hip", "pouch_r", (-5.4, -1.6, 10.6), (-3.8, 1.6, 14.2), uv_lth, rot=(0, -14, 0), orig=(-4.4, 0, 14.0))
    add("hip", "scabbard_l", (3.8, -1.2, 6.2), (5.4, 2.4, 14.6), uv_oak, {"up": uv_bronze}, rot=(24, 14, 0), orig=(4.4, 0.6, 14.2))
    add("hip", "tasset_l1", (3.7, -2.5, 9.2), (5.3, 2.5, 14.8), uv_steel, {"east": uv_bronze}, rot=(0, 18, 0), orig=(4.1, 0, 14.6))
    add("hip", "tasset_r1", (-5.3, -2.5, 9.2), (-3.7, 2.5, 14.8), uv_steel, {"west": uv_bronze}, rot=(0, -18, 0), orig=(-4.1, 0, 14.6))
    add("hip", "tabard_1", (-2.4, -2.9, 9.8), (2.4, -2.3, 14.6), uv_cloak, rot=(-6, 0, 0), orig=(0, -2.6, 14.4))
    add("hip", "tabard_2", (-2.0, -3.3, 6.2), (2.0, -2.7, 10.2), uv_cloak, rot=(-14, 0, 0), orig=(0, -2.9, 10.0))

    # V-Tapered Mercenary Brigandine & Beveled Steel Cuirass + Cross-Strap + 2-Piece Gorget
    add("waist", "waist_c", (-4.1, -2.4, 15.8), (4.1, 2.4, 20.0), uv_lth)
    add("waist", "ab_lame", (-3.8, -3.0, 16.6), (3.8, -2.1, 18.8), uv_steel, rot=(8, 0, 0), orig=(0, -2.5, 17.7))
    add("chest", "cuirass", (-5.0, -2.8, 19.8), (5.0, 2.8, 27.4), uv_lth)
    add("chest", "breast_l", (0.3, -3.6, 20.6), (4.8, -2.3, 26.8), uv_steel, {"up": uv_bronze}, rot=(6, 0, -13), orig=(2.5, -2.9, 23.7))
    add("chest", "breast_r", (-4.8, -3.6, 20.6), (-0.3, -2.3, 26.8), uv_steel, {"up": uv_bronze}, rot=(6, 0, 13), orig=(-2.5, -2.9, 23.7))
    add("chest", "strap", (-4.9, -3.9, 22.0), (4.9, -3.0, 23.6), uv_lth, rot=(6, 26, 0), orig=(0, -3.4, 22.8))
    add("chest", "gorget_f", (-4.0, -3.8, 26.2), (4.0, -2.0, 28.2), uv_steel, {"up": uv_bronze}, rot=(18, 0, 0), orig=(0, -2.9, 27.2))
    add("chest", "gorget_b", (-4.0, 2.0, 26.4), (4.0, 3.6, 28.2), uv_steel, rot=(-16, 0, 0), orig=(0, 2.8, 27.3))

    # Asymmetric Veteran Shoulders (Triple Steel Pauldron Left + Leather-Steel Right) + Couters!
    add("arm_l", "p_l1", (4.6, -3.4, 25.0), (9.8, 3.4, 28.4), uv_steel, {"up": uv_bronze}, rot=(0, -20, 0), orig=(5.2, 0, 27.2))
    add("arm_l", "p_l2", (5.8, -3.0, 22.4), (10.4, 3.0, 25.6), uv_steel, rot=(0, -32, 0), orig=(6.4, 0, 25.0))
    add("arm_l", "p_l3", (6.6, -2.5, 20.2), (10.2, 2.5, 23.0), uv_bronze, rot=(0, -40, 0), orig=(7.2, 0, 22.4))
    add("arm_l", "arm_l_u", (5.0, -2.0, 19.0), (8.2, 2.0, 24.6), uv_lth)
    add("arm_l", "couter_l", (6.4, -1.6, 17.8), (9.0, 2.2, 20.2), uv_steel, rot=(-12, -20, 0), orig=(7.7, 0.3, 19.0))
    add("arm_l", "gaunt_l", (5.2, -3.6, 15.0), (8.4, 1.4, 19.6), uv_steel, rot=(-22, 0, 0), orig=(6.8, -0.6, 19.0))

    add("arm_r", "p_r1", (-9.4, -3.2, 24.8), (-4.6, 3.2, 28.0), uv_lth, {"up": uv_bronze}, rot=(0, 22, 0), orig=(-5.2, 0, 27.0))
    add("arm_r", "p_r2", (-9.8, -2.7, 22.2), (-5.8, 2.7, 25.2), uv_steel, rot=(0, 34, 0), orig=(-6.4, 0, 24.8))
    add("arm_r", "arm_r_u", (-8.2, -2.0, 19.0), (-5.0, 2.0, 24.6), uv_lth)
    add("arm_r", "couter_r", (-9.0, -1.6, 17.8), (-6.4, 2.2, 20.2), uv_steel, rot=(-12, 20, 0), orig=(-7.7, 0.3, 19.0))
    add("arm_r", "gaunt_r", (-8.4, -4.0, 14.8), (-5.2, 1.2, 19.6), uv_steel, rot=(-24, 0, 0), orig=(-6.8, -0.8, 19.0))

    # Sculpted Medieval Burgonet Open-Visor Helm + Swept Crest Comb + Flowing Plume!
    add("head", "helm_c", (-3.9, -3.9, 28.0), (3.9, 3.9, 35.2), uv_steel, {"north": uv_face, "up": uv_bronze})
    add("head", "helm_dome", (-3.3, -3.3, 35.0), (3.3, 3.3, 36.6), uv_steel)
    add("head", "helm_comb", (-0.8, -4.4, 35.6), (0.8, 4.4, 38.4), uv_steel, {"up": uv_bronze})
    add("head", "helm_peak", (-4.4, -5.4, 33.0), (4.4, -3.4, 34.6), uv_steel, {"up": uv_bronze}, rot=(18, 0, 0), orig=(0, -4.2, 33.8))
    add("head", "cheek_l", (3.2, -4.5, 28.0), (4.4, -0.6, 33.0), uv_steel, rot=(0, 8, -14), orig=(3.8, -2.5, 30.5))
    add("head", "cheek_r", (-4.4, -4.5, 28.0), (-3.2, -0.6, 33.0), uv_steel, rot=(0, -8, 14), orig=(-3.8, -2.5, 30.5))
    add("head", "plume_1", (-0.9, 2.0, 35.2), (0.9, 6.2, 38.6), uv_plume, rot=(-32, 0, 0), orig=(0, 3.0, 37.6))
    add("head", "plume_2", (-0.75, 4.8, 31.8), (0.75, 8.4, 35.8), uv_plume, rot=(-54, 0, 0), orig=(0, 5.8, 35.0))

    # Colossal Sculpted Medieval Steel Halberd (44px tall: oak shaft, crescent axe blade, rear beak hook, top pike!)
    add("weapon_r", "hlb_shaft", (-8.1, -5.0, 1.0), (-6.9, -3.8, 36.0), uv_oak)
    add("weapon_r", "hlb_butt", (-8.3, -5.2, 0.0), (-6.7, -3.6, 2.2), uv_bronze)
    add("weapon_r", "hlb_collar", (-8.5, -5.4, 30.8), (-6.5, -3.4, 36.8), uv_bronze)
    add("weapon_r", "hlb_pike1", (-8.1, -5.0, 36.6), (-6.9, -3.8, 43.2), uv_blade)
    add("weapon_r", "hlb_pike2", (-7.9, -4.8, 43.0), (-7.1, -4.0, 46.8), uv_blade)
    # Forward Crescent Halberd Axe Blade (3 angled segments)
    add("weapon_r", "hlb_axe_c", (-7.9, -11.4, 31.6), (-7.1, -5.0, 36.6), uv_blade)
    add("weapon_r", "hlb_axe_u", (-7.8, -12.6, 35.6), (-7.2, -6.2, 39.2), uv_blade, rot=(-22, 0, 0), orig=(-7.5, -6.6, 36.4))
    add("weapon_r", "hlb_axe_d", (-7.8, -12.6, 29.0), (-7.2, -6.2, 32.6), uv_blade, rot=(22, 0, 0), orig=(-7.5, -6.6, 31.8))
    # Rear Armor-Piercing Halberd Beak Hook!
    add("weapon_r", "hlb_beak1", (-7.9, -3.6, 33.0), (-7.1, 0.8, 35.2), uv_steel, rot=(14, 0, 0), orig=(-7.5, -3.4, 34.1))
    add("weapon_r", "hlb_beak2", (-7.8, 0.2, 30.6), (-7.2, 2.6, 33.8), uv_blade, rot=(40, 0, 0), orig=(-7.5, 0.6, 33.2))

    # 5-Panel Tattered Olive Mercenary Cloak
    add("cloak", "c_1", (-5.2, 2.8, 18.6), (5.2, 3.6, 26.8), uv_cloak, rot=(10, 0, 0), orig=(0, 3.1, 26.6))
    add("cloak", "c_2", (-5.6, 3.8, 11.2), (5.6, 4.6, 19.0), uv_cloak, rot=(16, 0, 0), orig=(0, 4.2, 18.8))
    add("cloak", "c_hc", (-2.2, 5.4, 5.0), (2.2, 6.2, 11.6), uv_cloak, rot=(22, 0, 0), orig=(0, 5.8, 11.4))
    add("cloak", "c_hl", (2.0, 5.2, 6.2), (6.0, 6.0, 11.6), uv_cloak, rot=(26, -6, 6), orig=(4.0, 5.6, 11.4))
    add("cloak", "c_hr", (-6.0, 5.2, 5.8), (-2.0, 6.0, 11.6), uv_cloak, rot=(20, 6, -6), orig=(-4.0, 5.6, 11.4))

    anims = author_animations(arm, _std_humanoid_clips())
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Elite", "archetype": "HUMANOID_MOB", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_armored_warbear(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_armored_warbear"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.64, metallic=0.30)

    arm = create_armature(sc, "WarBear", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.5, 13.5)), ("chest", "body", (0, -5.5, 16.0)),
        ("neck", "chest", (0, -11.0, 17.5)), ("head", "neck", (0, -15.5, 18.5)), ("jaw", "head", (0, -18.0, 14.8)),
        ("leg_fl", "chest", (6.0, -8.0, 12.2)), ("leg_fr", "chest", (-6.0, -8.0, 12.2)),
        ("leg_bl", "body", (5.4, 7.6, 12.4)), ("leg_br", "body", (-5.4, 7.6, 12.4)),
        ("tail_base", "body", (0, 12.0, 15.2)), ("tail_tip", "tail_base", (0, 14.0, 14.6)),
    ])
    uv_face, uv_fur, uv_steel, uv_cloth = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_gold, uv_claw, uv_lth, uv_tng = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_fur, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"wbear_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Colossal Iron-Barded Medieval War-Bear (Mini Boss · 80+ sculpted cuboids!)
    add("body", "hind_core", (-5.8, -1.2, 10.2), (5.8, 12.0, 20.0), uv_fur, rot=(-10, 0, 0), orig=(0, 5.4, 15.0))
    add("body", "belly_low", (-4.6, -0.6, 8.6), (4.6, 10.2, 11.0), uv_lth, rot=(-8, 0, 0), orig=(0, 4.8, 9.8))
    add("body", "haunch_l", (4.4, 4.4, 9.6), (7.8, 12.4, 19.2), uv_fur, rot=(10, 0, 8), orig=(6.1, 8.4, 14.4))
    add("body", "haunch_r", (-7.8, 4.4, 9.6), (-4.4, 12.4, 19.2), uv_fur, rot=(10, 0, -8), orig=(-6.1, 8.4, 14.4))
    # Overlapping Steel Back Saddle Barding + Crimson War-Cloth Skirts!
    add("body", "bard_b1", (-6.6, -0.2, 17.6), (6.6, 6.2, 21.6), uv_steel, {"up": uv_gold}, rot=(-10, 0, 0), orig=(0, 3.0, 19.6))
    add("body", "bard_b2", (-6.0, 5.6, 16.4), (6.0, 11.6, 20.2), uv_steel, rot=(-16, 0, 0), orig=(0, 8.6, 18.3))
    add("body", "skirt_l", (5.8, 0.2, 12.4), (7.8, 10.4, 18.8), uv_cloth, rot=(-10, 18, 6), orig=(6.4, 5.3, 18.0))
    add("body", "skirt_r", (-7.8, 0.2, 12.4), (-5.8, 10.4, 18.8), uv_cloth, rot=(-10, -18, -6), orig=(-6.4, 5.3, 18.0))

    add("chest", "chest_bulk", (-7.4, -10.8, 9.6), (7.4, 0.2, 22.2), uv_fur, rot=(8, 0, 0), orig=(0, -5.3, 15.9))
    add("chest", "chest_breast", (-5.8, -12.8, 11.0), (5.8, -9.2, 19.4), uv_lth, {"north": uv_steel}, rot=(24, 0, 0), orig=(0, -11.0, 15.2))
    add("chest", "bard_f1", (-7.8, -10.2, 19.2), (7.8, -4.0, 24.4), uv_steel, {"up": uv_gold}, rot=(8, 0, 0), orig=(0, -7.1, 21.8))
    add("chest", "bard_f2", (-7.2, -4.6, 19.8), (7.2, 0.6, 24.0), uv_steel, rot=(-6, 0, 0), orig=(0, -2.0, 21.9))
    add("chest", "spike_c1", (-1.5, -8.2, 23.8), (1.5, -4.0, 28.4), uv_steel, rot=(-22, 0, 0), orig=(0, -6.1, 24.4))
    add("chest", "spike_c2", (-1.3, -3.2, 23.0), (1.3, 1.0, 27.2), uv_steel, rot=(-28, 0, 0), orig=(0, -1.1, 23.6))
    # Massive Riveted Steel Shoulder Plates!
    add("chest", "sh_plate_l1", (6.4, -10.4, 14.8), (9.8, -2.0, 22.8), uv_steel, {"up": uv_gold}, rot=(-8, 22, 14), orig=(7.4, -6.2, 18.8))
    add("chest", "sh_plate_l2", (7.2, -9.2, 11.4), (10.0, -3.2, 16.4), uv_cloth, rot=(0, 28, 12), orig=(8.2, -6.2, 15.4))
    add("chest", "sh_plate_r1", (-9.8, -10.4, 14.8), (-6.4, -2.0, 22.8), uv_steel, {"up": uv_gold}, rot=(-8, -22, -14), orig=(-7.4, -6.2, 18.8))
    add("chest", "sh_plate_r2", (-10.0, -9.2, 11.4), (-7.2, -3.2, 16.4), uv_cloth, rot=(0, -28, -12), orig=(-8.2, -6.2, 15.4))

    # Armored Neck Collar + Sculpted War-Bear Head with Riveted Iron Chanfron & Roaring 4-Fang Jaw!
    add("neck", "neck_bulk", (-5.4, -14.6, 13.0), (5.4, -9.2, 22.0), uv_fur, rot=(18, 0, 0), orig=(0, -11.9, 17.5))
    add("neck", "iron_collar", (-6.0, -13.8, 13.4), (6.0, -11.0, 22.6), uv_steel, {"up": uv_gold}, rot=(18, 0, 0), orig=(0, -12.4, 18.0))
    add("head", "skull", (-5.4, -19.8, 14.2), (5.4, -12.0, 23.0), uv_fur, {"north": uv_face, "up": uv_steel}, rot=(8, 0, 0), orig=(0, -15.9, 18.6))
    add("head", "chanfron_l", (0.8, -20.6, 20.8), (6.0, -13.8, 23.8), uv_steel, {"up": uv_gold}, rot=(16, 14, -8), orig=(3.4, -17.2, 22.3))
    add("head", "chanfron_r", (-6.0, -20.6, 20.8), (-0.8, -13.8, 23.8), uv_steel, {"up": uv_gold}, rot=(16, -14, 8), orig=(-3.4, -17.2, 22.3))
    add("head", "cheek_l", (4.4, -18.8, 13.4), (7.0, -13.2, 18.8), uv_fur, rot=(-6, 16, 16), orig=(5.7, -16.0, 16.1))
    add("head", "cheek_r", (-7.0, -18.8, 13.4), (-4.4, -13.2, 18.8), uv_fur, rot=(-6, -16, -16), orig=(-5.7, -16.0, 16.1))
    add("head", "snout_up", (-3.2, -25.4, 15.0), (3.2, -19.4, 19.6), uv_fur, {"up": uv_steel}, rot=(10, 0, 0), orig=(0, -22.4, 17.3))
    add("head", "snout_plate", (-2.2, -25.0, 18.4), (2.2, -19.0, 20.6), uv_steel, {"up": uv_gold}, rot=(16, 0, 0), orig=(0, -22.0, 19.5))
    add("head", "fang_ul", (1.8, -24.6, 13.6), (2.7, -23.6, 15.6), uv_claw)
    add("head", "fang_ur", (-2.7, -24.6, 13.6), (-1.8, -23.6, 15.6), uv_claw)
    add("jaw", "jaw_low", (-2.8, -24.4, 11.8), (2.8, -18.4, 14.6), uv_fur, {"up": uv_tng}, rot=(-16, 0, 0), orig=(0, -18.8, 14.2))
    add("jaw", "fang_ll", (1.5, -23.8, 13.6), (2.3, -23.0, 15.2), uv_claw, rot=(-16, 0, 0), orig=(1.9, -23.4, 13.8))
    add("jaw", "fang_lr", (-2.3, -23.8, 13.6), (-1.5, -23.0, 15.2), uv_claw, rot=(-16, 0, 0), orig=(-1.9, -23.4, 13.8))
    add("head", "ear_l", (3.2, -15.4, 22.2), (6.0, -13.2, 25.6), uv_fur, {"up": uv_steel}, rot=(-10, 20, 8), orig=(4.6, -14.3, 22.8))
    add("head", "ear_r", (-6.0, -15.4, 22.2), (-3.2, -13.2, 25.6), uv_fur, {"up": uv_steel}, rot=(-10, -20, -8), orig=(-4.6, -14.3, 22.8))

    # Armored Pillar War-Bear Legs + 12 Huge 3D Steel-Tipped Bear Claws!
    for side, sgn, bnm in (("l", 1.0, "leg_fl"), ("r", -1.0, "leg_fr")):
        cx = 6.0 * sgn
        add(bnm, f"u_{bnm}", (cx - 2.4, -10.0, 5.8), (cx + 2.4, -5.8, 13.0), uv_fur, rot=(10, 0, 0), orig=(cx, -7.9, 12.2))
        add(bnm, f"gr_{bnm}", (cx - 2.5, -9.8, 2.4), (cx + 2.5, -6.0, 7.6), uv_steel, {"up": uv_gold}, rot=(-6, 0, 0), orig=(cx, -7.9, 7.0))
        add(bnm, f"p_{bnm}", (cx - 2.6, -11.2, 0.0), (cx + 2.6, -5.8, 3.0), uv_fur)
        for ci, ox in enumerate((-1.6, 0.0, 1.6)):
            add(bnm, f"cl_{bnm}_{ci}", (cx + ox - 0.45, -12.8, 0.0), (cx + ox + 0.45, -11.0, 1.8), uv_claw, rot=(18, 0, 0), orig=(cx + ox, -11.2, 0.9))
    for side, sgn, bnm in (("l", 1.0, "leg_bl"), ("r", -1.0, "leg_br")):
        cx = 5.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 2.3, 5.4, 6.2), (cx + 2.3, 10.2, 13.2), uv_fur, rot=(-14, 0, 0), orig=(cx, 7.8, 12.4))
        add(bnm, f"gr_{bnm}", (cx - 2.2, 7.0, 2.4), (cx + 2.2, 10.4, 7.8), uv_steel, rot=(16, 0, 0), orig=(cx, 8.7, 7.0))
        add(bnm, f"p_{bnm}", (cx - 2.5, 5.4, 0.0), (cx + 2.5, 10.2, 3.0), uv_fur)
        for ci, ox in enumerate((-1.5, 0.0, 1.5)):
            add(bnm, f"cl_{bnm}_{ci}", (cx + ox - 0.45, 3.8, 0.0), (cx + ox + 0.45, 5.6, 1.7), uv_claw, rot=(18, 0, 0), orig=(cx + ox, 5.4, 0.85))
    add("tail_base", "tail_stub", (-1.8, 11.4, 14.0), (1.8, 14.8, 17.0), uv_fur, rot=(-24, 0, 0), orig=(0, 12.0, 15.2))

    anims = author_animations(arm, _std_quad_clips(stride=20))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Mini Boss", "archetype": "QUADRUPED_BEAST", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def main() -> None:
    manifest = []
    for builder in (build_timber_bear, build_halberdier, build_armored_warbear):
        sc = clear_scene()
        info = builder(sc)
        manifest.append(info)
        print(f"BUILT_REPLACEMENT {info['mob_id']}: cuboids={info['cuboids']} bones={info['bones']}", flush=True)
    (MOB_ROOT / "manifests" / "world_01_replacements_manifest.json").write_text(json.dumps({"replacements": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
