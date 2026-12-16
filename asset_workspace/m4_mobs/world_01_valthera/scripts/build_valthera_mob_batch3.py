"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Batch 3 Pure Medieval Mob Builder (V3 High-Detail)
Strictly grounded Medieval High Fantasy (steel, leather, coarse fur, wood, cloth, ivory, iron):
  1. valthera_starving_brigand   (Normal    · HUMANOID_MOB    · Ashen Road Brigand)
  2. valthera_ash_boar           (Normal    · QUADRUPED_BEAST · Iron-Tusk Boar)
  3. valthera_crimson_executioner(Mini Boss · HUMANOID_MOB    · Dreadlord Varek Executioner)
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


def build_brigand(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_starving_brigand"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.82, metallic=0.14)

    arm = create_armature(sc, "Brigand", [
        ("root", None, (0, 0, 0)),
        ("hip", "root", (0, 0, 12.0)),
        ("waist", "hip", (0, 0, 15.5)),
        ("chest", "waist", (0, 0, 19.5)),
        ("head", "chest", (0, 0, 26.5)),
        ("arm_l", "chest", (5.8, 0, 24.5)),
        ("arm_r", "chest", (-5.8, 0, 24.5)),
        ("offhand_l", "arm_l", (6.8, -2.5, 15.0)),
        ("weapon_r", "arm_r", (-6.8, -2.5, 15.0)),
        ("leg_l", "hip", (2.3, 0, 12.0)),
        ("leg_r", "hip", (-2.3, 0, 12.0)),
        ("cloak", "chest", (0, 2.5, 25.5)),
    ])

    uv_face, uv_lth, uv_scarf, uv_linen = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_stud, uv_blade, uv_belt, uv_boot = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_wood, uv_iron = tile(0, 2), tile(1, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_lth, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"brig_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Agile Bandit Legs + Rolled-Cuff Muddy Boots + Shin Wraps
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 2.3 * sgn
        add(bnm, f"thigh_{side}", (cx - 1.75, -1.9, 6.8), (cx + 1.75, 1.9, 12.2), uv_linen, rot=(0, -2 * sgn, 0), orig=(cx, 0, 12.0))
        add(bnm, f"shin_{side}", (cx - 1.65, -1.8, 2.4), (cx + 1.65, 1.8, 7.2), uv_boot, rot=(4, -2 * sgn, 0), orig=(cx, 0, 7.0))
        add(bnm, f"boot_cuff_{side}", (cx - 1.9, -2.1, 5.4), (cx + 1.9, 2.1, 7.4), uv_lth, rot=(6, 0, 0), orig=(cx, 0, 6.4))
        add(bnm, f"boot_{side}", (cx - 1.85, -2.9, 0.0), (cx + 1.85, 2.1, 2.6), uv_boot)
        add(bnm, f"boot_toe_{side}", (cx - 1.4, -3.7, 0.0), (cx + 1.4, -2.6, 1.6), uv_boot, rot=(14, 0, 0), orig=(cx, -2.9, 0.8))

    # Utility Belt + Coin Pouch + Dagger Sheath + Tattered Leather Coat Tails
    add("hip", "pelvis", (-4.0, -2.2, 11.6), (4.0, 2.2, 15.6), uv_lth)
    add("hip", "belt", (-4.4, -2.6, 13.8), (4.4, 2.6, 15.6), uv_belt)
    add("hip", "pouch_l", (3.6, -1.8, 10.6), (5.3, 1.4, 14.2), uv_lth, {"east": uv_belt}, rot=(0, 12, 0), orig=(4.2, -0.2, 14.0))
    add("hip", "sheath_r", (-5.2, -1.4, 9.6), (-3.7, 1.8, 14.2), uv_boot, rot=(18, -14, 0), orig=(-4.2, 0.2, 14.0))
    add("hip", "tunic_flap_f", (-2.6, -2.7, 8.2), (2.6, -2.1, 13.8), uv_lth, rot=(-10, 0, 0), orig=(0, -2.4, 13.6))
    add("hip", "tunic_flap_b", (-3.8, 2.1, 7.6), (3.8, 2.8, 13.8), uv_lth, rot=(14, 0, 0), orig=(0, 2.4, 13.6))

    # Laced Leather Jerkin + Cross-Bandolier + Ragged Crimson Neck Scarf
    add("waist", "waist_core", (-3.8, -2.2, 15.4), (3.8, 2.2, 19.6), uv_linen, {"north": uv_lth})
    add("chest", "jerkin_core", (-4.5, -2.5, 19.4), (4.5, 2.5, 26.4), uv_lth)
    add("chest", "bandolier", (-4.6, -2.9, 20.6), (4.6, 2.8, 22.4), uv_boot, rot=(0, 28, 0), orig=(0, 0, 22.5))
    add("chest", "scarf_wrap", (-4.8, -3.2, 24.4), (4.8, 3.2, 27.2), uv_scarf, rot=(8, 0, 0), orig=(0, 0, 25.8))
    add("chest", "scarf_front", (-2.4, -3.6, 20.4), (2.0, -2.7, 25.0), uv_scarf, rot=(-10, 0, 8), orig=(-0.2, -3.1, 24.8))

    # Asymmetric Brigand Arms (Right: Studded Leather Pauldron; Left: Rolled Linen + Leather Bracer)
    add("arm_r", "pad_r_top", (-8.6, -2.8, 23.4), (-4.2, 2.8, 26.8), uv_stud, rot=(0, 24, 0), orig=(-4.8, 0, 25.8))
    add("arm_r", "pad_r_low", (-9.0, -2.4, 21.0), (-5.4, 2.4, 24.0), uv_lth, rot=(0, 34, 0), orig=(-6.0, 0, 23.4))
    add("arm_r", "arm_r_up", (-7.6, -1.8, 18.4), (-4.6, 1.8, 24.0), uv_linen, rot=(0, 6, 0), orig=(-5.8, 0, 23.8))
    add("arm_r", "bracer_r", (-7.9, -2.1, 14.0), (-4.7, 2.0, 18.8), uv_boot, {"west": uv_stud}, rot=(-14, 4, 0), orig=(-6.2, 0, 18.6))

    add("arm_l", "arm_l_up", (4.6, -1.8, 18.4), (7.6, 1.8, 24.4), uv_linen, rot=(0, -6, 0), orig=(5.8, 0, 23.8))
    add("arm_l", "cuff_l", (4.4, -2.1, 18.4), (7.8, 2.1, 20.0), uv_scarf, rot=(0, -6, 0), orig=(5.8, 0, 23.8))
    add("arm_l", "bracer_l", (4.7, -2.1, 14.0), (7.9, 2.0, 18.8), uv_boot, {"east": uv_stud}, rot=(-14, -4, 0), orig=(6.2, 0, 18.6))

    # Low-Pulled Weathered Hood + Crimson Bandana Mask
    add("head", "head_core", (-3.7, -3.7, 26.8), (3.7, 3.7, 34.0), uv_lth, {"north": uv_face})
    add("head", "hood_top", (-4.2, -4.5, 33.0), (4.2, 4.2, 35.2), uv_lth, rot=(10, 0, 0), orig=(0, 0, 34.1))
    add("head", "hood_back", (-3.2, 3.2, 29.8), (3.2, 6.8, 34.0), uv_lth, rot=(-34, 0, 0), orig=(0, 3.8, 33.2))
    add("head", "hood_l", (3.1, -4.4, 27.2), (4.4, 1.8, 33.6), uv_lth, rot=(0, -6, -10), orig=(3.7, -1.3, 30.4))
    add("head", "hood_r", (-4.4, -4.4, 27.2), (-3.1, 1.8, 33.6), uv_lth, rot=(0, 6, 10), orig=(-3.7, -1.3, 30.4))

    # Dual Rusted Steel Bandit Daggers (Right: forward stab; Left: reverse-grip parrying knife!)
    add("weapon_r", "dag_r_pommel", (-7.1, -0.6, 14.3), (-5.9, 0.6, 15.5), uv_iron)
    add("weapon_r", "dag_r_grip", (-7.0, -3.8, 14.4), (-6.0, -0.4, 15.4), uv_wood)
    add("weapon_r", "dag_r_guard", (-7.2, -4.6, 13.4), (-5.8, -3.6, 16.4), uv_iron)
    add("weapon_r", "dag_r_blade1", (-6.9, -11.4, 14.1), (-6.1, -4.4, 15.8), uv_blade)
    add("weapon_r", "dag_r_tip", (-6.8, -14.2, 14.5), (-6.2, -11.2, 15.4), uv_blade)

    add("offhand_l", "dag_l_grip", (6.0, -3.6, 14.4), (7.0, -0.6, 15.4), uv_wood)
    add("offhand_l", "dag_l_guard", (5.8, -0.8, 13.6), (7.2, 0.2, 16.2), uv_iron)
    add("offhand_l", "dag_l_blade1", (6.1, 0.0, 14.2), (6.9, 6.2, 15.6), uv_blade)
    add("offhand_l", "dag_l_tip", (6.2, 6.0, 14.6), (6.8, 8.6, 15.2), uv_blade)

    # Ragged Crimson Scarf Tail & Tattered Shoulder Capelet
    add("cloak", "scarf_tail_1", (-2.6, 2.6, 16.8), (2.6, 3.6, 25.4), uv_scarf, rot=(14, 0, 0), orig=(0, 3.0, 25.2))
    add("cloak", "scarf_tail_2", (-2.2, 4.4, 10.6), (1.8, 5.2, 17.4), uv_scarf, rot=(22, -6, 6), orig=(0, 4.8, 17.2))

    clips = {
        "idle": [
            (1, {"chest": {"rot": (8, 0, 0)}, "arm_r": {"rot": (-18, 0, 0)}, "arm_l": {"rot": (-22, 0, 0)}, "cloak": {"rot": (6, 0, 0)}}),
            (17, {"chest": {"rot": (12, 0, 0)}, "arm_r": {"rot": (-14, 0, 0)}, "arm_l": {"rot": (-16, 0, 0)}, "cloak": {"rot": (12, 0, 0)}}),
            (33, {"chest": {"rot": (8, 0, 0)}, "arm_r": {"rot": (-18, 0, 0)}, "arm_l": {"rot": (-22, 0, 0)}, "cloak": {"rot": (6, 0, 0)}}),
        ],
        "walk": [
            (1, {"leg_l": {"rot": (26, 0, 0)}, "leg_r": {"rot": (-26, 0, 0)}, "arm_r": {"rot": (-28, 0, 0)}, "arm_l": {"rot": (12, 0, 0)}, "cloak": {"rot": (16, 0, 0)}}),
            (9, {"leg_l": {"rot": (-26, 0, 0)}, "leg_r": {"rot": (26, 0, 0)}, "arm_r": {"rot": (10, 0, 0)}, "arm_l": {"rot": (-28, 0, 0)}, "cloak": {"rot": (24, 0, 0)}}),
            (17, {"leg_l": {"rot": (26, 0, 0)}, "leg_r": {"rot": (-26, 0, 0)}, "arm_r": {"rot": (-28, 0, 0)}, "arm_l": {"rot": (12, 0, 0)}, "cloak": {"rot": (16, 0, 0)}}),
        ],
        "attack": [
            (1, {"chest": {"rot": (8, 0, 0)}, "arm_r": {"rot": (-18, 0, 0)}}),
            (5, {"chest": {"rot": (-6, 0, -24)}, "arm_r": {"rot": (-85, 0, -18)}, "arm_l": {"rot": (-35, 0, 16)}}),
            (10, {"chest": {"rot": (20, 0, 28)}, "arm_r": {"rot": (25, 0, 28)}, "arm_l": {"rot": (-10, 0, -14)}}),
            (16, {"chest": {"rot": (8, 0, 0)}, "arm_r": {"rot": (-18, 0, 0)}, "arm_l": {"rot": (-22, 0, 0)}}),
        ],
        "hurt": [
            (1, {"chest": {"rot": (8, 0, 0)}}),
            (4, {"chest": {"rot": (-16, 0, 12)}, "head": {"rot": (-18, 0, -12)}}),
            (10, {"chest": {"rot": (8, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
        ],
        "death": [
            (1, {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (8, 0, 0)}}),
            (9, {"hip": {"loc": (0, 2.0, -5.0)}, "chest": {"rot": (35, 0, 12)}}),
            (18, {"hip": {"loc": (0, 3.0, -10.0)}, "chest": {"rot": (82, 0, 16)}, "leg_l": {"rot": (-80, 0, 0)}, "leg_r": {"rot": (-76, 0, 0)}}),
        ],
    }
    anims = author_animations(arm, clips)
    cam = setup_studio(sc)
    metrics = render_4_views(sc, cam, p, MOB_ROOT / "renders" / cid, cid)

    blend_path = MOB_ROOT / "blender" / f"{cid}.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
    bb_doc = export_angled_bbmodel(arm, bb_path, tex, cid)
    return {
        "mob_id": cid, "tier": "Normal", "archetype": "HUMANOID_MOB",
        "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims,
        "blend": str(blend_path), "bbmodel": str(bb_path), "texture": str(tex), **metrics,
    }


def build_boar(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_ash_boar"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.90, metallic=0.0)

    arm = create_armature(sc, "Boar", [
        ("root", None, (0, 0, 0)),
        ("body", "root", (0, 2.5, 9.0)),
        ("chest", "body", (0, -3.5, 10.5)),
        ("neck", "chest", (0, -7.2, 11.2)),
        ("head", "neck", (0, -10.0, 11.2)),
        ("jaw", "head", (0, -11.5, 8.8)),
        ("leg_fl", "chest", (3.8, -5.0, 7.2)),
        ("leg_fr", "chest", (-3.8, -5.0, 7.2)),
        ("leg_bl", "body", (3.4, 5.2, 7.4)),
        ("leg_br", "body", (-3.4, 5.2, 7.4)),
        ("tail_base", "body", (0, 8.0, 10.2)),
        ("tail_tip", "tail_base", (0, 10.6, 9.2)),
    ])

    uv_face, uv_hide, uv_bris, uv_belly = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_snout, uv_tusk, uv_scar, uv_hoof = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_ear = tile(0, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_hide, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"boar_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Muscular Hunched Wild Boar Body (high shoulder hump tapering to sturdy rear haunches)
    add("body", "hind_core", (-4.0, -0.5, 6.2), (4.0, 8.0, 13.8), uv_hide, {"down": uv_belly}, rot=(-10, 0, 0), orig=(0, 3.8, 10.0))
    add("body", "belly_low", (-3.2, -1.0, 5.2), (3.2, 6.8, 6.8), uv_belly, rot=(-8, 0, 0), orig=(0, 3.0, 6.0))
    add("body", "flank_scar_l", (3.5, 0.2, 7.6), (4.6, 5.2, 12.2), uv_scar, rot=(-6, 10, 4), orig=(4.0, 2.7, 9.9))
    add("body", "flank_scar_r", (-4.6, 0.2, 7.6), (-3.5, 5.2, 12.2), uv_scar, rot=(-6, -10, -4), orig=(-4.0, 2.7, 9.9))
    add("body", "haunch_l", (2.8, 3.2, 5.8), (4.8, 8.2, 12.6), uv_hide, rot=(10, 0, 6), orig=(3.8, 5.7, 9.2))
    add("body", "haunch_r", (-4.8, 3.2, 5.8), (-2.8, 8.2, 12.6), uv_hide, rot=(10, 0, -6), orig=(-3.8, 5.7, 9.2))

    # Broad Charging Shoulders + 6 Jagged Dorsal Bristle-Mane Crests!
    add("chest", "shoulder_core", (-5.0, -7.2, 5.8), (5.0, 0.2, 15.2), uv_hide, {"down": uv_belly}, rot=(8, 0, 0), orig=(0, -3.5, 10.5))
    add("chest", "chest_hump", (-4.2, -6.6, 13.8), (4.2, -0.6, 16.8), uv_bris, rot=(-12, 0, 0), orig=(0, -3.6, 15.0))
    add("chest", "chest_plate_l", (4.2, -6.8, 7.6), (5.8, -1.6, 14.2), uv_scar, rot=(6, 14, 8), orig=(5.0, -4.2, 10.9))
    add("chest", "chest_plate_r", (-5.8, -6.8, 7.6), (-4.2, -1.6, 14.2), uv_scar, rot=(6, -14, -8), orig=(-5.0, -4.2, 10.9))
    # 5 Staggered Dorsal Bristle Spikes along neck/back!
    for bi, (by, bz, rot_x) in enumerate(((-6.8, 15.8, -16), (-3.8, 16.4, -22), (-0.8, 15.6, -26), (2.2, 14.4, -28), (5.0, 13.2, -30))):
        bn = "chest" if bi < 3 else "body"
        add(bn, f"bristle_{bi}", (-1.1, by - 1.6, bz - 0.8), (1.1, by + 1.8, bz + 2.2), uv_bris, rot=(rot_x, 0, 0), orig=(0, by, bz))

    # Heavy Lowered Boar Head + Flat Snout + Massive Curved Ivory Tusks!
    add("neck", "neck_bulk", (-4.0, -9.8, 7.2), (4.0, -6.0, 14.8), uv_hide, rot=(16, 0, 0), orig=(0, -7.9, 11.0))
    add("head", "skull", (-3.8, -14.2, 7.6), (3.8, -8.2, 14.6), uv_hide, {"north": uv_face, "up": uv_bris}, rot=(12, 0, 0), orig=(0, -11.2, 11.1))
    add("head", "brow_l", (0.8, -14.6, 13.0), (4.2, -9.8, 15.0), uv_bris, rot=(16, 14, -8), orig=(2.5, -12.2, 14.0))
    add("head", "brow_r", (-4.2, -14.6, 13.0), (-0.8, -9.8, 15.0), uv_bris, rot=(16, -14, 8), orig=(-2.5, -12.2, 14.0))
    add("head", "cheek_l", (3.0, -13.6, 7.2), (4.8, -9.2, 11.2), uv_hide, rot=(0, 16, 18), orig=(3.9, -11.4, 9.2))
    add("head", "cheek_r", (-4.8, -13.6, 7.2), (-3.0, -9.2, 11.2), uv_hide, rot=(0, -16, -18), orig=(-3.9, -11.4, 9.2))
    add("head", "snout_bridge", (-2.4, -17.8, 8.6), (2.4, -13.6, 12.6), uv_hide, rot=(14, 0, 0), orig=(0, -15.7, 10.6))
    add("head", "snout_disc", (-2.6, -18.8, 8.0), (2.6, -17.2, 12.0), uv_snout, rot=(12, 0, 0), orig=(0, -18.0, 10.0))
    add("jaw", "lower_jaw", (-2.2, -17.2, 6.4), (2.2, -12.8, 8.4), uv_hide, rot=(-8, 0, 0), orig=(0, -13.2, 7.8))
    # Massive 2-Segment Curved Ivory Tusks + Lower Side Tusks!
    for side, sgn in (("l", 1.0), ("r", -1.0)):
        add("head", f"tusk_base_{side}", (2.4 * sgn if sgn > 0 else -4.6, -17.8, 7.2), (4.6 if sgn > 0 else -2.4, -15.4, 9.6), uv_tusk, rot=(20, -28 * sgn, 24 * sgn), orig=(3.0 * sgn, -16.6, 8.2))
        add("head", f"tusk_tip_{side}", (3.8 * sgn if sgn > 0 else -5.4, -19.2, 9.0), (5.4 if sgn > 0 else -3.8, -17.0, 13.4), uv_tusk, rot=(32, -14 * sgn, 16 * sgn), orig=(4.4 * sgn, -17.6, 9.6))
        add("jaw", f"tusk_low_{side}", (2.2 * sgn if sgn > 0 else -3.4, -16.6, 7.6), (3.4 if sgn > 0 else -2.2, -15.2, 10.0), uv_tusk, rot=(12, -22 * sgn, 14 * sgn), orig=(2.7 * sgn, -15.9, 8.0))
        add("head", f"ear_{side}", (2.6 * sgn if sgn > 0 else -4.6, -10.8, 13.6), (4.6 if sgn > 0 else -2.6, -8.8, 17.0), uv_ear, rot=(-16, 26 * sgn, 12 * sgn), orig=(3.4 * sgn, -9.8, 14.2))

    # Sturdy Cloven-Hoofed Boar Legs
    for side, sgn, bnm in (("l", 1.0, "leg_fl"), ("r", -1.0, "leg_fr")):
        cx = 3.8 * sgn
        add(bnm, f"f{side}_up", (cx - 1.4, -6.4, 3.6), (cx + 1.4, -3.6, 7.8), uv_hide, rot=(10, 0, 0), orig=(cx, -5.0, 7.2))
        add(bnm, f"f{side}_low", (cx - 1.15, -6.0, 1.4), (cx + 1.15, -3.8, 4.2), uv_hide, rot=(-6, 0, 0), orig=(cx, -4.9, 3.8))
        add(bnm, f"hoof_f{side}", (cx - 1.3, -6.5, 0.0), (cx + 1.3, -3.9, 1.8), uv_hoof)

    for side, sgn, bnm in (("l", 1.0, "leg_bl"), ("r", -1.0, "leg_br")):
        cx = 3.4 * sgn
        add(bnm, f"b{side}_up", (cx - 1.4, 3.8, 3.8), (cx + 1.4, 6.8, 8.0), uv_hide, rot=(-14, 0, 0), orig=(cx, 5.3, 7.4))
        add(bnm, f"b{side}_low", (cx - 1.15, 5.0, 1.4), (cx + 1.15, 7.2, 4.4), uv_hide, rot=(16, 0, 0), orig=(cx, 6.1, 4.0))
        add(bnm, f"hoof_b{side}", (cx - 1.3, 4.0, 0.0), (cx + 1.3, 6.6, 1.8), uv_hoof)

    # Curled Tufted Boar Tail
    add("tail_base", "tail_1", (-0.8, 7.6, 9.2), (0.8, 10.6, 10.8), uv_hide, rot=(-22, 0, 0), orig=(0, 8.0, 10.2))
    add("tail_tip", "tail_tuft", (-1.1, 10.0, 7.2), (1.1, 12.2, 9.6), uv_bris, rot=(-36, 0, 0), orig=(0, 10.6, 9.2))

    clips = {
        "idle": [
            (1, {"chest": {"loc": (0, 0, 0)}, "head": {"rot": (6, 0, 0)}, "tail_base": {"rot": (0, 0, -10)}}),
            (17, {"chest": {"loc": (0, 0, -0.4)}, "head": {"rot": (12, 0, 5)}, "tail_base": {"rot": (0, 0, 10)}}),
            (33, {"chest": {"loc": (0, 0, 0)}, "head": {"rot": (6, 0, 0)}, "tail_base": {"rot": (0, 0, -10)}}),
        ],
        "walk": [
            (1, {"leg_fl": {"rot": (24, 0, 0)}, "leg_br": {"rot": (24, 0, 0)}, "leg_fr": {"rot": (-24, 0, 0)}, "leg_bl": {"rot": (-24, 0, 0)}}),
            (9, {"body": {"loc": (0, 0, 0.6)}, "leg_fl": {"rot": (-24, 0, 0)}, "leg_br": {"rot": (-24, 0, 0)}, "leg_fr": {"rot": (24, 0, 0)}, "leg_bl": {"rot": (24, 0, 0)}}),
            (17, {"body": {"loc": (0, 0, 0)}, "leg_fl": {"rot": (24, 0, 0)}, "leg_br": {"rot": (24, 0, 0)}, "leg_fr": {"rot": (-24, 0, 0)}, "leg_bl": {"rot": (-24, 0, 0)}}),
        ],
        "attack": [
            (1, {"head": {"rot": (0, 0, 0)}, "body": {"loc": (0, 0, 0)}}),
            (6, {"body": {"loc": (0, 1.5, -1.0)}, "head": {"rot": (28, 0, 0)}, "leg_fl": {"rot": (-25, 0, 0)}, "leg_fr": {"rot": (-25, 0, 0)}}),
            (11, {"body": {"loc": (0, -3.5, 0.5)}, "head": {"rot": (-26, 0, 0)}, "leg_fl": {"rot": (35, 0, 0)}, "leg_fr": {"rot": (35, 0, 0)}}),
            (18, {"body": {"loc": (0, 0, 0)}, "head": {"rot": (6, 0, 0)}, "leg_fl": {"rot": (0, 0, 0)}, "leg_fr": {"rot": (0, 0, 0)}}),
        ],
        "hurt": [
            (1, {"body": {"rot": (0, 0, 0)}}),
            (4, {"body": {"loc": (0, 1.4, -0.5), "rot": (-14, 0, 10)}, "head": {"rot": (-18, 0, -12)}}),
            (10, {"body": {"loc": (0, 0, 0), "rot": (0, 0, 0)}, "head": {"rot": (6, 0, 0)}}),
        ],
        "death": [
            (1, {"root": {"loc": (0, 0, 0)}, "body": {"rot": (0, 0, 0)}}),
            (8, {"root": {"loc": (0, 0, -2.5)}, "body": {"rot": (0, 40, 0)}}),
            (16, {"root": {"loc": (0, 0, -5.5)}, "body": {"rot": (0, 86, 0)}}),
        ],
    }
    anims = author_animations(arm, clips)
    cam = setup_studio(sc)
    metrics = render_4_views(sc, cam, p, MOB_ROOT / "renders" / cid, cid)

    blend_path = MOB_ROOT / "blender" / f"{cid}.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
    bb_doc = export_angled_bbmodel(arm, bb_path, tex, cid)
    return {
        "mob_id": cid, "tier": "Normal", "archetype": "QUADRUPED_BEAST",
        "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims,
        "blend": str(blend_path), "bbmodel": str(bb_path), "texture": str(tex), **metrics,
    }


def build_executioner(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_crimson_executioner"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.36)

    arm = create_armature(sc, "Executioner", [
        ("root", None, (0, 0, 0)),
        ("hip", "root", (0, 0, 14.0)),
        ("waist", "hip", (0, 0, 18.0)),
        ("chest", "waist", (0, 0, 23.0)),
        ("head", "chest", (0, 0, 32.0)),
        ("arm_l", "chest", (8.2, 0, 29.0)),
        ("arm_r", "chest", (-8.2, 0, 29.0)),
        ("offhand_l", "arm_l", (9.2, -2.0, 17.5)),
        ("weapon_r", "arm_r", (-9.2, -2.5, 17.0)),
        ("leg_l", "hip", (3.2, 0, 14.0)),
        ("leg_r", "hip", (-3.2, 0, 14.0)),
        ("cloak", "chest", (0, 3.6, 30.5)),
    ])

    uv_helm, uv_iron, uv_apron, uv_cloth = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_axe, uv_chain, uv_bronze, uv_oak = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_brig, uv_spike = tile(0, 2), tile(1, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_iron, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"exec_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Heavy Iron-Shod Executioner Legs + Spiked Knee Guards + Thick Sabatons
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 3.2 * sgn
        add(bnm, f"thigh_{side}", (cx - 2.4, -2.5, 8.0), (cx + 2.4, 2.5, 14.2), uv_brig, rot=(0, -3 * sgn, 0), orig=(cx, 0, 14.0))
        add(bnm, f"shin_{side}", (cx - 2.3, -2.4, 2.6), (cx + 2.3, 2.4, 8.6), uv_iron, rot=(4, -2 * sgn, 0), orig=(cx, 0, 8.2))
        add(bnm, f"knee_{side}", (cx - 2.2, -3.5, 7.2), (cx + 2.2, -2.1, 10.6), uv_iron, {"up": uv_bronze}, rot=(16, 0, 0), orig=(cx, -2.6, 8.9))
        add(bnm, f"knee_spike_{side}", (cx - 0.65, -4.4, 8.2), (cx + 0.65, -3.2, 9.6), uv_spike, rot=(28, 0, 0), orig=(cx, -3.6, 8.9))
        add(bnm, f"boot_{side}", (cx - 2.5, -3.8, 0.0), (cx + 2.5, 2.8, 2.8), uv_iron, {"up": uv_bronze})
        add(bnm, f"boot_toe_{side}", (cx - 1.9, -4.9, 0.0), (cx + 1.9, -3.4, 2.0), uv_bronze, rot=(14, 0, 0), orig=(cx, -3.8, 1.0))

    # Heavy Butcher Leather Apron + Iron Belt + Hanging Iron Executioner Hook & Shackles!
    add("hip", "pelvis", (-5.2, -2.9, 13.6), (5.2, 2.9, 18.0), uv_brig)
    add("hip", "belt", (-5.7, -3.4, 16.0), (5.7, 3.4, 18.2), uv_apron)
    add("hip", "buckle", (-1.8, -3.9, 15.6), (1.8, -3.1, 18.6), uv_bronze)
    add("hip", "apron_front_1", (-3.8, -3.6, 9.4), (3.8, -2.8, 16.4), uv_apron, rot=(-8, 0, 0), orig=(0, -3.2, 16.2))
    add("hip", "apron_front_2", (-3.4, -4.1, 4.4), (3.4, -3.3, 9.8), uv_apron, rot=(-14, 0, 0), orig=(0, -3.6, 9.6))
    add("hip", "tasset_l", (4.8, -3.0, 9.8), (6.6, 3.0, 16.4), uv_iron, {"east": uv_bronze}, rot=(0, 18, 0), orig=(5.2, 0, 16.2))
    add("hip", "tasset_r", (-6.6, -3.0, 9.8), (-4.8, 3.0, 16.4), uv_iron, {"west": uv_bronze}, rot=(0, -18, 0), orig=(-5.2, 0, 16.2))
    # Hanging Iron Butcher Hook & Chain on left hip!
    add("hip", "hook_chain", (5.2, -2.8, 10.6), (6.4, -1.6, 16.2), uv_chain, rot=(-6, 14, 0), orig=(5.8, -2.2, 16.0))
    add("hip", "hook_curve", (5.2, -3.6, 8.2), (6.6, -1.4, 10.8), uv_spike, rot=(-24, 14, 0), orig=(5.9, -2.4, 10.4))

    # Broad Towering Riveted Brigandine Torso + Draped Iron Chest Chains + Spiked Collar
    add("waist", "waist_core", (-5.4, -3.1, 17.8), (5.4, 3.1, 22.8), uv_brig)
    add("chest", "torso_core", (-6.6, -3.6, 22.6), (6.6, 3.6, 31.6), uv_brig)
    add("chest", "chest_plate_l", (0.6, -4.4, 23.6), (6.2, -3.0, 30.8), uv_iron, rot=(6, 0, -10), orig=(3.4, -3.7, 27.2))
    add("chest", "chest_plate_r", (-6.2, -4.4, 23.6), (-0.6, -3.0, 30.8), uv_iron, rot=(6, 0, 10), orig=(-3.4, -3.7, 27.2))
    add("chest", "chest_chain_1", (-6.4, -4.7, 25.0), (6.4, -3.6, 26.8), uv_chain, rot=(6, 22, 0), orig=(0, -4.1, 25.9))
    add("chest", "chest_chain_2", (-6.4, -4.7, 25.6), (6.4, -3.6, 27.4), uv_chain, rot=(6, -20, 0), orig=(0, -4.1, 26.5))
    add("chest", "iron_collar_f", (-4.8, -4.6, 30.2), (4.8, -2.4, 32.6), uv_iron, {"up": uv_bronze}, rot=(18, 0, 0), orig=(0, -3.5, 31.4))
    add("chest", "iron_collar_b", (-4.8, 2.4, 30.4), (4.8, 4.6, 32.8), uv_iron, {"up": uv_bronze}, rot=(-18, 0, 0), orig=(0, 3.5, 31.6))

    # Massive Asymmetric Iron-Spiked Heavy Pauldrons + Brutal Armored Gauntlets!
    for side, sgn, bnm in (("l", 1.0, "arm_l"), ("r", -1.0, "arm_r")):
        ax = 8.4 * sgn
        add(bnm, f"pauldron_top_{side}", (6.0 if sgn > 0 else -12.4, -4.2, 28.4), (12.4 if sgn > 0 else -6.0, 4.2, 32.8), uv_iron, {"up": uv_bronze}, rot=(0, -20 * sgn, 0), orig=(6.8 * sgn, 0, 31.6))
        add(bnm, f"pauldron_mid_{side}", (7.6 if sgn > 0 else -13.2, -3.8, 25.4), (13.2 if sgn > 0 else -7.6, 3.8, 29.4), uv_brig, {"east": uv_bronze, "west": uv_bronze}, rot=(0, -32 * sgn, 0), orig=(8.2 * sgn, 0, 28.8))
        add(bnm, f"spike_1_{side}", (9.8 if sgn > 0 else -11.8, -1.0, 31.6), (11.8 if sgn > 0 else -9.8, 1.0, 37.0), uv_spike, rot=(0, -28 * sgn, 0), orig=(10.6 * sgn, 0, 32.2))
        add(bnm, f"spike_2_{side}", (7.6 if sgn > 0 else -9.4, -1.0, 32.0), (9.4 if sgn > 0 else -7.6, 1.0, 36.2), uv_spike, rot=(-16, -14 * sgn, 0), orig=(8.4 * sgn, 0, 32.4))
        add(bnm, f"arm_up_{side}", (ax - 2.2, -2.5, 21.0), (ax + 2.2, 2.5, 28.0), uv_apron, rot=(0, -6 * sgn, 0), orig=(ax, 0, 27.6))
        add(bnm, f"gauntlet_{side}", (ax - 2.4, -2.8, 15.2), (ax + 2.4, 2.8, 21.6), uv_iron, {"up": uv_bronze}, rot=(-14, -4 * sgn, 0), orig=(ax, 0, 21.2))
        add(bnm, f"knuckle_{side}", (ax - 2.2, -3.4, 14.4), (ax + 2.2, -1.6, 16.4), uv_spike, rot=(-14, -4 * sgn, 0), orig=(ax, -2.4, 15.4))

    # Left Offhand: Heavy Spiked Iron Forearm Buckler / Chain Shackle
    add("offhand_l", "shackle_cuff", (6.8, -3.4, 16.0), (11.2, 1.8, 18.2), uv_bronze, rot=(-14, 0, 0), orig=(9.0, -0.8, 17.1))
    add("offhand_l", "shackle_chain", (9.6, -2.6, 9.8), (11.0, -1.2, 16.6), uv_chain, rot=(-6, 12, 0), orig=(10.3, -1.9, 16.2))

    # Heavy Domed Iron Executioner Cage-Helm + Riveted Crown Straps + Crimson Coif
    add("head", "helm_core", (-4.4, -4.4, 32.0), (4.4, 4.4, 40.2), uv_iron, {"north": uv_helm, "up": uv_bronze})
    add("head", "helm_dome", (-3.8, -3.8, 40.0), (3.8, 3.8, 41.8), uv_iron, {"up": uv_bronze})
    add("head", "helm_strap", (-1.1, -4.8, 32.4), (1.1, 4.8, 42.4), uv_bronze)
    add("head", "helm_brow", (-4.8, -5.2, 36.8), (4.8, -3.6, 38.8), uv_iron, rot=(14, 0, 0), orig=(0, -4.4, 37.8))
    add("head", "coif_back", (-4.4, 3.6, 29.0), (4.4, 5.2, 38.6), uv_cloth, rot=(14, 0, 0), orig=(0, 4.2, 38.0))

    # Colossal Double-Bladed Executioner Greataxe (36px long, twin crescent notched blades + top spike!)
    add("weapon_r", "axe_pommel", (-10.0, -0.4, 15.8), (-8.0, 1.8, 18.0), uv_bronze, rot=(45, 0, 0), orig=(-9.0, 0.7, 16.9))
    add("weapon_r", "axe_haft", (-9.8, -26.0, 16.1), (-8.2, 0.6, 17.7), uv_oak)
    add("weapon_r", "axe_grip_wrap", (-10.0, -8.0, 15.9), (-8.0, -1.2, 17.9), uv_apron)
    add("weapon_r", "axe_collar", (-10.3, -24.4, 15.4), (-7.7, -18.2, 18.4), uv_bronze)
    add("weapon_r", "axe_top_spike", (-9.6, -32.0, 16.2), (-8.4, -24.2, 17.6), uv_spike)
    # Upper & Lower Sweeping Crescent Axe Blades (6 sculpted segments!)
    add("weapon_r", "axe_blade_u1", (-9.6, -24.8, 18.0), (-8.4, -18.4, 24.0), uv_axe, rot=(-10, 0, 0), orig=(-9.0, -21.6, 18.2))
    add("weapon_r", "axe_blade_u2", (-9.5, -26.8, 22.4), (-8.5, -16.8, 26.8), uv_axe, rot=(-6, 0, 0), orig=(-9.0, -21.8, 24.4))
    add("weapon_r", "axe_blade_u3", (-9.4, -27.8, 25.4), (-8.6, -15.8, 27.6), uv_spike, rot=(0, 0, 0), orig=(-9.0, -21.8, 26.5))
    add("weapon_r", "axe_blade_d1", (-9.6, -24.8, 9.8), (-8.4, -18.4, 15.8), uv_axe, rot=(10, 0, 0), orig=(-9.0, -21.6, 15.6))
    add("weapon_r", "axe_blade_d2", (-9.5, -26.8, 7.0), (-8.5, -16.8, 11.4), uv_axe, rot=(6, 0, 0), orig=(-9.0, -21.8, 9.4))
    add("weapon_r", "axe_blade_d3", (-9.4, -27.8, 6.2), (-8.6, -15.8, 8.4), uv_spike, rot=(0, 0, 0), orig=(-9.0, -21.8, 7.3))

    # Tattered Dark Crimson Executioner Back Cloak (4 panels)
    add("cloak", "cloak_top", (-6.6, 3.6, 21.6), (6.6, 4.5, 31.2), uv_cloth, rot=(8, 0, 0), orig=(0, 4.0, 31.0))
    add("cloak", "cloak_mid", (-7.2, 4.8, 12.6), (7.2, 5.7, 22.0), uv_cloth, rot=(14, 0, 0), orig=(0, 5.2, 21.8))
    add("cloak", "cloak_hem_l", (0.2, 6.4, 5.2), (7.6, 7.3, 13.0), uv_cloth, rot=(20, -6, 6), orig=(3.8, 6.8, 12.8))
    add("cloak", "cloak_hem_r", (-7.6, 6.4, 4.4), (-0.2, 7.3, 13.0), uv_cloth, rot=(22, 6, -6), orig=(-3.8, 6.8, 12.8))

    clips = {
        "idle": [
            (1, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (-14, 0, 0)}, "arm_l": {"rot": (-10, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
            (19, {"chest": {"rot": (8, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "arm_l": {"rot": (-6, 0, 0)}, "cloak": {"rot": (10, 0, 0)}}),
            (37, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (-14, 0, 0)}, "arm_l": {"rot": (-10, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
        ],
        "walk": [
            (1, {"leg_l": {"rot": (20, 0, 0)}, "leg_r": {"rot": (-20, 0, 0)}, "arm_r": {"rot": (-20, 0, 0)}, "arm_l": {"rot": (14, 0, 0)}, "cloak": {"rot": (12, 0, 0)}}),
            (13, {"hip": {"loc": (0, 0, 0.7)}, "leg_l": {"rot": (-20, 0, 0)}, "leg_r": {"rot": (20, 0, 0)}, "arm_r": {"rot": (8, 0, 0)}, "arm_l": {"rot": (-18, 0, 0)}, "cloak": {"rot": (20, 0, 0)}}),
            (25, {"hip": {"loc": (0, 0, 0)}, "leg_l": {"rot": (20, 0, 0)}, "leg_r": {"rot": (-20, 0, 0)}, "arm_r": {"rot": (-20, 0, 0)}, "arm_l": {"rot": (14, 0, 0)}, "cloak": {"rot": (12, 0, 0)}}),
        ],
        "attack": [
            (1, {"chest": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-14, 0, 0)}}),
            (9, {"chest": {"rot": (-16, 0, -34)}, "arm_r": {"rot": (-120, 0, -24)}, "arm_l": {"rot": (-40, 0, 18)}, "cloak": {"rot": (22, 0, -16)}}),
            (15, {"chest": {"rot": (22, 0, 38)}, "arm_r": {"rot": (30, 0, 34)}, "arm_l": {"rot": (18, 0, -14)}, "cloak": {"rot": (34, 0, 22)}}),
            (25, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (-14, 0, 0)}, "arm_l": {"rot": (-10, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
        ],
        "hurt": [
            (1, {"chest": {"rot": (0, 0, 0)}}),
            (5, {"chest": {"rot": (-16, 0, 12)}, "head": {"rot": (-18, 0, -10)}}),
            (12, {"chest": {"rot": (4, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
        ],
        "death": [
            (1, {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}}),
            (12, {"hip": {"loc": (0, 2.0, -6.0)}, "chest": {"rot": (34, 0, 10)}, "leg_l": {"rot": (-52, 0, 0)}, "leg_r": {"rot": (-52, 0, 0)}}),
            (24, {"hip": {"loc": (0, 3.0, -12.0)}, "chest": {"rot": (80, 0, 14)}, "arm_r": {"rot": (38, 0, -32)}, "arm_l": {"rot": (42, 0, 28)}}),
        ],
    }
    anims = author_animations(arm, clips)
    cam = setup_studio(sc)
    metrics = render_4_views(sc, cam, p, MOB_ROOT / "renders" / cid, cid)

    blend_path = MOB_ROOT / "blender" / f"{cid}.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
    bb_doc = export_angled_bbmodel(arm, bb_path, tex, cid)
    return {
        "mob_id": cid, "tier": "Mini Boss", "archetype": "HUMANOID_MOB",
        "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims,
        "blend": str(blend_path), "bbmodel": str(bb_path), "texture": str(tex), **metrics,
    }


def main() -> None:
    manifest: list[dict[str, Any]] = []
    for builder in (build_brigand, build_boar, build_executioner):
        sc = clear_scene()
        info = builder(sc)
        manifest.append(info)
        print(f"BUILT_BATCH3_MEDIEVAL {info['mob_id']}: cuboids={info['cuboids']} bones={info['bones']} px={info['bounds_px']}", flush=True)

    man_path = MOB_ROOT / "manifests" / "world_01_batch3_manifest.json"
    man_path.parent.mkdir(parents=True, exist_ok=True)
    man_path.write_text(json.dumps({"world": "floor_01_valthera", "batch": 3, "theme": "medieval_high_fantasy", "revision": "v3_high_detail", "mobs": manifest}, indent=2), encoding="utf-8")
    print(f"WROTE_MANIFEST {man_path}", flush=True)


if __name__ == "__main__":
    main()
