"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Batch 5 Medieval Wilderness Beasts (V3 High-Detail)
  1. valthera_moss_crawler   (Normal · QUADRUPED_BEAST · Mossback Crawler)
  2. valthera_scavenger_crow (Normal · FLOATING_SPIRIT · Iron-Beak Raven)
  3. valthera_rotting_hound  (Normal · QUADRUPED_BEAST · Crypt Stray Hound)
  4. valthera_rusted_rat     (Normal · QUADRUPED_BEAST · Trench Mire Rat)
  5. valthera_briar_stalker  (Elite  · QUADRUPED_BEAST · Briarfang Alpha)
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


def _std_quad_clips(stride=24):
    return {
        "idle": [
            (1, {"chest": {"loc": (0, 0, 0)}, "head": {"rot": (4, 0, 0)}, "tail_base": {"rot": (-6, 0, -6)}}),
            (17, {"chest": {"loc": (0, 0, -0.4)}, "head": {"rot": (8, 0, 4)}, "tail_base": {"rot": (-4, 0, 6)}}),
            (33, {"chest": {"loc": (0, 0, 0)}, "head": {"rot": (4, 0, 0)}, "tail_base": {"rot": (-6, 0, -6)}}),
        ],
        "walk": [
            (1, {"leg_fl": {"rot": (stride, 0, 0)}, "leg_br": {"rot": (stride, 0, 0)}, "leg_fr": {"rot": (-stride, 0, 0)}, "leg_bl": {"rot": (-stride, 0, 0)}}),
            (9, {"body": {"loc": (0, 0, 0.5)}, "leg_fl": {"rot": (-stride, 0, 0)}, "leg_br": {"rot": (-stride, 0, 0)}, "leg_fr": {"rot": (stride, 0, 0)}, "leg_bl": {"rot": (stride, 0, 0)}}),
            (17, {"body": {"loc": (0, 0, 0)}, "leg_fl": {"rot": (stride, 0, 0)}, "leg_br": {"rot": (stride, 0, 0)}, "leg_fr": {"rot": (-stride, 0, 0)}, "leg_bl": {"rot": (-stride, 0, 0)}}),
        ],
        "attack": [
            (1, {"body": {"loc": (0, 0, 0)}, "jaw": {"rot": (0, 0, 0)}}),
            (6, {"body": {"loc": (0, 1.4, -1.0), "rot": (-10, 0, 0)}, "head": {"rot": (14, 0, 0)}, "jaw": {"rot": (28, 0, 0)}}),
            (11, {"body": {"loc": (0, -3.0, 1.2), "rot": (14, 0, 0)}, "head": {"rot": (-8, 0, 0)}, "jaw": {"rot": (38, 0, 0)}}),
            (18, {"body": {"loc": (0, 0, 0), "rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}}),
        ],
        "hurt": [
            (1, {"body": {"rot": (0, 0, 0)}}),
            (4, {"body": {"loc": (0, 1.2, -0.5), "rot": (-14, 0, 10)}}),
            (10, {"body": {"loc": (0, 0, 0), "rot": (0, 0, 0)}}),
        ],
        "death": [
            (1, {"root": {"loc": (0, 0, 0)}, "body": {"rot": (0, 0, 0)}}),
            (8, {"root": {"loc": (0, 0, -2.0)}, "body": {"rot": (0, 42, 0)}}),
            (16, {"root": {"loc": (0, 0, -5.0)}, "body": {"rot": (0, 86, 0)}}),
        ],
    }


def build_crawler(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_moss_crawler"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.88, metallic=0.05)

    arm = create_armature(sc, "Crawler", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.0, 6.0)), ("chest", "body", (0, -4.0, 6.5)),
        ("neck", "chest", (0, -7.5, 6.0)), ("head", "neck", (0, -9.5, 5.5)), ("jaw", "head", (0, -11.5, 4.5)),
        ("leg_fl", "chest", (5.5, -4.5, 5.0)), ("leg_fr", "chest", (-5.5, -4.5, 5.0)),
        ("leg_bl", "body", (5.5, 4.5, 5.0)), ("leg_br", "body", (-5.5, 4.5, 5.0)),
        ("tail_base", "body", (0, 8.0, 5.5)), ("tail_tip", "tail_base", (0, 10.5, 4.5)),
    ])
    uv_face, uv_shell, uv_moss, uv_chitin = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_stone, uv_mand = tile(0, 1), tile(1, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_shell, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"crw_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Multi-Faceted Dome Moss-Stone Carapace (beveled side skirts + mossy boulders + hooked pincers + 3-segment legs!)
    add("body", "abdomen", (-5.4, -1.0, 3.8), (5.4, 8.6, 8.2), uv_chitin)
    add("body", "shell_rear", (-6.2, 0.2, 7.6), (6.2, 9.2, 11.4), uv_shell, {"up": uv_moss}, rot=(-14, 0, 0), orig=(0, 4.5, 9.5))
    add("body", "shell_r_skirt_l", (5.2, 0.4, 5.2), (7.6, 8.2, 9.4), uv_stone, rot=(-10, -28, -8), orig=(6.2, 4.3, 8.8))
    add("body", "shell_r_skirt_r", (-7.6, 0.4, 5.2), (-5.2, 8.2, 9.4), uv_stone, rot=(-10, 28, 8), orig=(-6.2, 4.3, 8.8))
    add("body", "moss_rock1", (-3.8, 1.8, 10.6), (3.8, 7.2, 13.8), uv_moss, rot=(-18, 8, 0), orig=(0, 4.5, 11.8))
    add("body", "moss_spike_c", (-1.6, 3.2, 12.6), (1.6, 7.8, 15.8), uv_stone, {"up": uv_moss}, rot=(-28, 0, 0), orig=(0, 5.5, 13.4))
    add("chest", "thorax", (-5.8, -7.8, 3.6), (5.8, -0.4, 8.6), uv_chitin)
    add("chest", "shell_front", (-6.8, -8.4, 7.8), (6.8, 0.8, 12.4), uv_shell, {"up": uv_moss}, rot=(12, 0, 0), orig=(0, -3.8, 10.0))
    add("chest", "shell_f_skirt_l", (5.8, -7.6, 5.4), (8.2, 0.2, 9.8), uv_shell, rot=(8, -28, 8), orig=(6.8, -3.7, 9.2))
    add("chest", "shell_f_skirt_r", (-8.2, -7.6, 5.4), (-5.8, 0.2, 9.8), uv_shell, rot=(8, 28, -8), orig=(-6.8, -3.7, 9.2))
    add("chest", "shell_crest_l", (3.2, -6.2, 11.0), (6.8, -1.2, 14.4), uv_stone, {"up": uv_moss}, rot=(6, -22, 0), orig=(5.0, -3.7, 12.2))
    add("chest", "shell_crest_r", (-6.8, -6.2, 11.0), (-3.2, -1.2, 14.4), uv_stone, {"up": uv_moss}, rot=(6, 22, 0), orig=(-5.0, -3.7, 12.2))
    add("chest", "shell_crest_c", (-2.2, -5.8, 11.8), (2.2, -0.4, 15.0), uv_moss, rot=(-10, 0, 0), orig=(0, -3.1, 12.8))

    add("head", "head_c", (-4.0, -12.2, 3.8), (4.0, -7.6, 8.4), uv_chitin, {"north": uv_face, "up": uv_shell}, rot=(8, 0, 0), orig=(0, -9.9, 6.1))
    add("head", "head_brow", (-4.6, -12.8, 7.2), (4.6, -8.8, 9.2), uv_moss, rot=(18, 0, 0), orig=(0, -10.8, 8.2))
    add("jaw", "mand_l1", (1.8, -15.4, 3.4), (3.6, -11.8, 5.4), uv_mand, rot=(0, 0, -20), orig=(2.7, -12.0, 4.4))
    add("jaw", "mand_l2", (0.6, -17.4, 3.5), (2.6, -14.8, 5.1), uv_mand, rot=(0, 0, 22), orig=(2.0, -15.0, 4.3))
    add("jaw", "mand_r1", (-3.6, -15.4, 3.4), (-1.8, -11.8, 5.4), uv_mand, rot=(0, 0, 20), orig=(-2.7, -12.0, 4.4))
    add("jaw", "mand_r2", (-2.6, -17.4, 3.5), (-0.6, -14.8, 5.1), uv_mand, rot=(0, 0, -22), orig=(-2.0, -15.0, 4.3))

    for side, sgn, bnm, fy in (("l", 1.0, "leg_fl", -4.5), ("r", -1.0, "leg_fr", -4.5), ("l", 1.0, "leg_bl", 4.5), ("r", -1.0, "leg_br", 4.5)):
        add(bnm, f"femur_{bnm}", (5.2 if sgn > 0 else -10.4, fy - 1.4, 4.4), (10.4 if sgn > 0 else -5.2, fy + 1.4, 7.0), uv_chitin, rot=(0, -26 * sgn, 0), orig=(5.8 * sgn, fy, 5.7))
        add(bnm, f"knee_{bnm}", (8.6 if sgn > 0 else -11.4, fy - 1.6, 5.0), (11.4 if sgn > 0 else -8.6, fy + 1.6, 7.6), uv_moss, rot=(0, -10 * sgn, 0), orig=(10.0 * sgn, fy, 6.3))
        add(bnm, f"tibia_{bnm}", (8.8 if sgn > 0 else -11.2, fy - 1.1, 0.8), (11.2 if sgn > 0 else -8.8, fy + 1.1, 5.8), uv_stone, rot=(0, 14 * sgn, 0), orig=(10.0 * sgn, fy, 5.4))
        add(bnm, f"claw_{bnm}", (9.6 if sgn > 0 else -12.4, fy - 1.2, 0.0), (12.4 if sgn > 0 else -9.6, fy + 1.2, 1.4), uv_mand)
    add("tail_base", "rear_p1", (-3.4, 8.4, 4.4), (3.4, 11.4, 7.6), uv_stone, rot=(-22, 0, 0), orig=(0, 8.6, 6.0))
    add("tail_tip", "rear_p2", (-2.0, 10.6, 3.0), (2.0, 13.4, 5.6), uv_moss, rot=(-34, 0, 0), orig=(0, 11.0, 4.6))

    anims = author_animations(arm, _std_quad_clips(stride=18))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Normal", "archetype": "QUADRUPED_BEAST", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_raven(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_scavenger_crow"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.76, metallic=0.16)

    arm = create_armature(sc, "Raven", [
        ("root", None, (0, 0, 0)), ("body_core", "root", (0, 0, 12.0)), ("head", "body_core", (0, -5.0, 15.0)),
        ("orb_l", "body_core", (2.4, -1.0, 8.0)), ("orb_r", "body_core", (-2.4, -1.0, 8.0)),
        ("wing_l", "body_core", (3.6, -1.0, 13.5)), ("wing_r", "body_core", (-3.6, -1.0, 13.5)),
        ("tail_wisp", "body_core", (0, 6.0, 11.5)),
    ])
    uv_face, uv_feath, uv_body, uv_beak = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_body, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"rav_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    add("body_core", "torso", (-3.4, -5.2, 9.4), (3.4, 6.0, 15.4), uv_body, rot=(14, 0, 0), orig=(0, 0, 12.4))
    add("body_core", "breast", (-2.8, -6.6, 10.0), (2.8, -3.6, 14.4), uv_feath, rot=(28, 0, 0), orig=(0, -5.0, 12.2))
    add("head", "head_c", (-2.6, -9.2, 13.8), (2.6, -4.4, 18.4), uv_body, {"north": uv_face}, rot=(8, 0, 0), orig=(0, -6.8, 16.0))
    add("head", "crest", (-1.4, -7.8, 17.8), (1.4, -3.6, 19.6), uv_feath, rot=(-16, 0, 0), orig=(0, -5.8, 18.4))
    # Sharp Steel-Gray Curved Raven Beak!
    add("head", "beak_top", (-1.2, -13.2, 15.0), (1.2, -9.0, 17.2), uv_beak, rot=(10, 0, 0), orig=(0, -9.2, 16.2))
    add("head", "beak_hook", (-0.9, -14.8, 14.2), (0.9, -12.6, 16.2), uv_beak, rot=(28, 0, 0), orig=(0, -13.0, 15.8))
    add("head", "beak_low", (-0.9, -12.4, 14.0), (0.9, -9.0, 15.2), uv_beak, rot=(-6, 0, 0), orig=(0, -9.2, 14.6))

    # Spread Layered Feathered Battlefield Raven Wings (4 primaries + wing arm each side!)
    for side, sgn, bnm in (("l", 1.0, "wing_l"), ("r", -1.0, "wing_r")):
        add(bnm, f"wing_arm_{side}", (3.0 if sgn > 0 else -11.0, -3.2, 13.0), (11.0 if sgn > 0 else -3.0, 1.4, 15.0), uv_body, rot=(0, -14 * sgn, -10 * sgn), orig=(3.4 * sgn, -1.0, 14.0))
        for fi, (x0, l, y0, roll) in enumerate(((4.2, 12.6, 0.2, -20), (5.4, 11.4, 2.2, -12), (4.6, 9.6, 4.0, -4), (3.6, 7.6, 5.4, 6))):
            ax0, ax1 = (x0, x0 + l) if sgn > 0 else (-x0 - l, -x0)
            add(bnm, f"prim_{fi}_{side}", (ax0, y0, 13.2), (ax1, y0 + 2.8, 14.4), uv_feath, rot=(0, roll * sgn, -16 * sgn), orig=(x0 * sgn, y0 + 1.4, 13.8))
        # Steel Talons tucked below body
        ob = f"orb_{side}"
        add(ob, f"leg_{side}", (1.6 * sgn if sgn > 0 else -3.0, -1.6, 6.2), (3.0 if sgn > 0 else -1.6, -0.2, 9.8), uv_beak, rot=(-18, 0, 0), orig=(2.3 * sgn, -0.9, 9.4))
        add(ob, f"talon_{side}", (1.4 * sgn if sgn > 0 else -3.2, -3.4, 5.2), (3.2 if sgn > 0 else -1.4, -0.8, 6.6), uv_beak, rot=(14, 0, 0), orig=(2.3 * sgn, -1.4, 6.0))

    # Feathered Fan Tail (3 overlapping tail blades!)
    add("tail_wisp", "tail_c", (-2.0, 5.6, 10.6), (2.0, 13.6, 12.0), uv_feath, rot=(-10, 0, 0), orig=(0, 6.0, 11.3))
    add("tail_wisp", "tail_l", (1.2, 5.4, 10.4), (4.2, 12.4, 11.8), uv_feath, rot=(-10, 0, -18), orig=(2.0, 6.0, 11.1))
    add("tail_wisp", "tail_r", (-4.2, 5.4, 10.4), (-1.2, 12.4, 11.8), uv_feath, rot=(-10, 0, 18), orig=(-2.0, 6.0, 11.1))

    clips = {
        "idle": [
            (1, {"body_core": {"loc": (0, 0, 0)}, "wing_l": {"rot": (0, -18, 0)}, "wing_r": {"rot": (0, 18, 0)}}),
            (11, {"body_core": {"loc": (0, 0, 1.4)}, "wing_l": {"rot": (0, 26, 0)}, "wing_r": {"rot": (0, -26, 0)}}),
            (21, {"body_core": {"loc": (0, 0, 0)}, "wing_l": {"rot": (0, -18, 0)}, "wing_r": {"rot": (0, 18, 0)}}),
        ],
        "walk": [
            (1, {"body_core": {"loc": (0, 0, 0.4), "rot": (16, 0, 0)}, "wing_l": {"rot": (0, -28, 0)}, "wing_r": {"rot": (0, 28, 0)}}),
            (9, {"body_core": {"loc": (0, 0, 1.8), "rot": (20, 0, 0)}, "wing_l": {"rot": (0, 32, 0)}, "wing_r": {"rot": (0, -32, 0)}}),
            (17, {"body_core": {"loc": (0, 0, 0.4), "rot": (16, 0, 0)}, "wing_l": {"rot": (0, -28, 0)}, "wing_r": {"rot": (0, 28, 0)}}),
        ],
        "attack": [
            (1, {"body_core": {"rot": (0, 0, 0)}}),
            (6, {"body_core": {"loc": (0, 1.5, 2.5), "rot": (-20, 0, 0)}, "wing_l": {"rot": (0, -40, 0)}, "wing_r": {"rot": (0, 40, 0)}}),
            (12, {"body_core": {"loc": (0, -3.5, -2.0), "rot": (35, 0, 0)}, "wing_l": {"rot": (0, 35, 0)}, "wing_r": {"rot": (0, -35, 0)}}),
            (18, {"body_core": {"loc": (0, 0, 0), "rot": (0, 0, 0)}}),
        ],
        "hurt": [(1, {"body_core": {"rot": (0, 0, 0)}}), (4, {"body_core": {"rot": (-22, 18, 0)}}), (10, {"body_core": {"rot": (0, 0, 0)}})],
        "death": [(1, {"body_core": {"loc": (0, 0, 0)}}), (14, {"body_core": {"loc": (0, 0, -9.5), "rot": (85, 30, 0)}})],
    }
    anims = author_animations(arm, clips)
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Normal", "archetype": "FLOATING_SPIRIT", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_hound(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_rotting_hound"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.88, metallic=0.04)

    arm = create_armature(sc, "Hound", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.5, 8.5)), ("chest", "body", (0, -3.5, 9.5)),
        ("neck", "chest", (0, -6.8, 11.0)), ("head", "neck", (0, -9.2, 12.0)), ("jaw", "head", (0, -11.0, 9.8)),
        ("leg_fl", "chest", (2.6, -4.8, 7.8)), ("leg_fr", "chest", (-2.6, -4.8, 7.8)),
        ("leg_bl", "body", (2.4, 4.8, 8.0)), ("leg_br", "body", (-2.4, 4.8, 8.0)),
        ("tail_base", "body", (0, 6.8, 9.8)), ("tail_tip", "tail_base", (0, 10.2, 9.2)),
    ])
    uv_face, uv_skin, uv_ribs, uv_bone = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_lth = tile(0, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_skin, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"hnd_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Sculpted Gaunt Crypt Stray Hound (exposed rib arches, snapped leather harness, 4 3D fangs, 12 claws!)
    add("body", "waist", (-2.0, -0.4, 7.6), (2.0, 6.8, 11.2), uv_ribs, rot=(-10, 0, 0), orig=(0, 3.2, 9.4))
    add("body", "haunch_l", (1.6, 2.8, 6.6), (3.2, 7.0, 11.2), uv_skin, rot=(10, 0, 6), orig=(2.4, 4.9, 8.9))
    add("body", "haunch_r", (-3.2, 2.8, 6.6), (-1.6, 7.0, 11.2), uv_skin, rot=(10, 0, -6), orig=(-2.4, 4.9, 8.9))
    add("body", "spine_b1", (-0.7, -0.4, 11.0), (0.7, 3.0, 12.6), uv_bone, rot=(-16, 0, 0), orig=(0, 1.3, 11.6))
    add("body", "spine_b2", (-0.6, 2.8, 10.2), (0.6, 6.4, 11.8), uv_bone, rot=(-22, 0, 0), orig=(0, 4.6, 10.8))
    add("chest", "ribcage", (-2.8, -6.2, 6.8), (2.8, -0.2, 12.6), uv_ribs, rot=(8, 0, 0), orig=(0, -3.2, 9.7))
    add("chest", "rib_arch_l", (2.4, -5.6, 7.6), (3.5, -1.0, 11.8), uv_bone, rot=(6, 12, 8), orig=(2.9, -3.3, 9.7))
    add("chest", "rib_arch_r", (-3.5, -5.6, 7.6), (-2.4, -1.0, 11.8), uv_bone, rot=(6, -12, -8), orig=(-2.9, -3.3, 9.7))
    add("chest", "harness", (-3.2, -5.0, 6.6), (3.2, -3.2, 12.8), uv_lth, rot=(8, 0, 0), orig=(0, -4.1, 9.7))
    add("chest", "strap_hang", (2.6, -4.6, 4.2), (3.5, -3.4, 7.6), uv_lth, rot=(-10, 14, 0), orig=(3.0, -4.0, 7.4))
    add("neck", "neck_c", (-2.0, -8.8, 9.4), (2.0, -5.6, 13.4), uv_skin, rot=(22, 0, 0), orig=(0, -7.2, 11.4))
    add("head", "skull", (-2.6, -12.4, 10.0), (2.6, -7.4, 15.0), uv_skin, {"north": uv_face}, rot=(6, 0, 0), orig=(0, -9.9, 12.5))
    add("head", "brow_l", (0.5, -12.8, 14.0), (3.0, -8.8, 15.4), uv_bone, rot=(14, 14, -8), orig=(1.7, -10.8, 14.7))
    add("head", "brow_r", (-3.0, -12.8, 14.0), (-0.5, -8.8, 15.4), uv_bone, rot=(14, -14, 8), orig=(-1.7, -10.8, 14.7))
    add("head", "snout", (-1.5, -16.4, 10.4), (1.5, -12.0, 12.8), uv_skin, rot=(8, 0, 0), orig=(0, -14.2, 11.6))
    add("head", "fang_ul", (0.9, -15.8, 9.4), (1.4, -15.2, 10.6), uv_bone)
    add("head", "fang_ur", (-1.4, -15.8, 9.4), (-0.9, -15.2, 10.6), uv_bone)
    add("jaw", "jaw_low", (-1.3, -15.8, 8.4), (1.3, -11.6, 9.8), uv_bone, rot=(-16, 0, 0), orig=(0, -12.0, 9.6))
    add("head", "ear_l", (1.4, -9.8, 14.6), (2.8, -8.2, 17.8), uv_skin, rot=(-16, 22, 8), orig=(2.1, -9.0, 15.0))
    add("head", "ear_r", (-2.8, -9.8, 14.6), (-1.4, -8.2, 17.8), uv_skin, rot=(-16, -22, -8), orig=(-2.1, -9.0, 15.0))

    for side, sgn, bnm in (("l", 1.0, "leg_fl"), ("r", -1.0, "leg_fr")):
        cx = 2.6 * sgn
        add(bnm, f"u_{bnm}", (cx - 0.9, -5.8, 3.8), (cx + 0.9, -3.8, 8.2), uv_skin, rot=(12, 0, 0), orig=(cx, -4.8, 7.8))
        add(bnm, f"l_{bnm}", (cx - 0.8, -5.4, 1.4), (cx + 0.8, -3.8, 4.4), uv_bone, rot=(-8, 0, 0), orig=(cx, -4.6, 4.0))
        add(bnm, f"p_{bnm}", (cx - 1.0, -6.2, 0.0), (cx + 1.0, -3.8, 1.6), uv_skin)
        add(bnm, f"cl_{bnm}", (cx - 0.8, -7.0, 0.0), (cx + 0.8, -6.0, 0.9), uv_bone)
    for side, sgn, bnm in (("l", 1.0, "leg_bl"), ("r", -1.0, "leg_br")):
        cx = 2.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 0.9, 3.6, 4.2), (cx + 0.9, 6.0, 8.4), uv_skin, rot=(-18, 0, 0), orig=(cx, 4.8, 8.0))
        add(bnm, f"l_{bnm}", (cx - 0.8, 4.8, 1.4), (cx + 0.8, 6.4, 4.8), uv_bone, rot=(20, 0, 0), orig=(cx, 5.6, 4.4))
        add(bnm, f"p_{bnm}", (cx - 1.0, 3.8, 0.0), (cx + 1.0, 6.2, 1.6), uv_skin)
        add(bnm, f"cl_{bnm}", (cx - 0.8, 3.0, 0.0), (cx + 0.8, 4.0, 0.9), uv_bone)
    add("tail_base", "t1", (-0.6, 6.6, 9.0), (0.6, 10.6, 10.4), uv_skin, rot=(-16, 0, 0), orig=(0, 6.8, 9.8))
    add("tail_tip", "t2", (-0.5, 10.0, 7.6), (0.5, 13.6, 9.2), uv_bone, rot=(-28, 0, 0), orig=(0, 10.4, 9.0))

    anims = author_animations(arm, _std_quad_clips(stride=26))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Normal", "archetype": "QUADRUPED_BEAST", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_rat(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_rusted_rat"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.90, metallic=0.0)

    arm = create_armature(sc, "Rat", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 1.5, 4.5)), ("chest", "body", (0, -2.5, 4.5)),
        ("neck", "chest", (0, -5.0, 4.8)), ("head", "neck", (0, -6.5, 4.8)), ("jaw", "head", (0, -8.5, 3.5)),
        ("leg_fl", "chest", (2.4, -3.5, 3.2)), ("leg_fr", "chest", (-2.4, -3.5, 3.2)),
        ("leg_bl", "body", (2.6, 3.5, 3.5)), ("leg_br", "body", (-2.6, 3.5, 3.5)),
        ("tail_base", "body", (0, 6.2, 4.0)), ("tail_tip", "tail_base", (0, 11.2, 2.5)),
    ])
    uv_face, uv_fur, uv_tail, uv_tooth = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_fur, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"rat_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    add("body", "rump", (-3.2, -1.0, 2.4), (3.2, 6.4, 8.2), uv_fur, rot=(-10, 0, 0), orig=(0, 2.8, 5.2))
    add("chest", "chest_c", (-2.8, -5.4, 2.2), (2.8, -0.4, 7.6), uv_fur, rot=(8, 0, 0), orig=(0, -2.8, 5.0))
    add("head", "head_c", (-2.2, -9.2, 2.6), (2.2, -4.8, 6.8), uv_fur, {"north": uv_face}, rot=(10, 0, 0), orig=(0, -7.0, 4.7))
    add("head", "snout", (-1.3, -12.0, 2.8), (1.3, -8.8, 5.2), uv_fur, {"north": uv_tail}, rot=(14, 0, 0), orig=(0, -10.4, 4.0))
    add("head", "ear_l", (1.4, -6.4, 5.8), (3.4, -5.2, 8.4), uv_tail, rot=(-10, 22, 12), orig=(2.2, -5.8, 6.2))
    add("head", "ear_r", (-3.4, -6.4, 5.8), (-1.4, -5.2, 8.4), uv_tail, rot=(-10, -22, -12), orig=(-2.2, -5.8, 6.2))
    add("jaw", "buck_teeth", (-0.8, -11.4, 1.6), (0.8, -10.4, 3.2), uv_tooth, rot=(10, 0, 0), orig=(0, -10.9, 2.8))

    for side, sgn, bnm, fy in (("l", 1.0, "leg_fl", -3.5), ("r", -1.0, "leg_fr", -3.5), ("l", 1.0, "leg_bl", 3.5), ("r", -1.0, "leg_br", 3.5)):
        cx = 2.5 * sgn
        add(bnm, f"leg_{bnm}", (cx - 0.9, fy - 1.0, 0.8), (cx + 0.9, fy + 1.0, 3.8), uv_fur)
        add(bnm, f"paw_{bnm}", (cx - 1.0, fy - 2.0, 0.0), (cx + 1.0, fy + 0.8, 1.2), uv_tail)
    add("tail_base", "t1", (-0.8, 6.0, 3.0), (0.8, 11.4, 4.6), uv_tail, rot=(-16, 0, 8), orig=(0, 6.2, 3.8))
    add("tail_tip", "t2", (-0.6, 11.0, 1.4), (0.6, 16.6, 2.8), uv_tail, rot=(-8, 0, -14), orig=(0, 11.2, 2.2))

    anims = author_animations(arm, _std_quad_clips(stride=24))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Normal", "archetype": "QUADRUPED_BEAST", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def build_briar_alpha(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_briar_stalker"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.86, metallic=0.0)

    arm = create_armature(sc, "BriarAlpha", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 3.5, 11.5)), ("chest", "body", (0, -4.5, 13.0)),
        ("neck", "chest", (0, -8.8, 15.0)), ("head", "neck", (0, -12.2, 16.4)), ("jaw", "head", (0, -14.4, 13.4)),
        ("leg_fl", "chest", (4.0, -6.4, 10.6)), ("leg_fr", "chest", (-4.0, -6.4, 10.6)),
        ("leg_bl", "body", (3.6, 6.2, 10.8)), ("leg_br", "body", (-3.6, 6.2, 10.8)),
        ("tail_base", "body", (0, 9.2, 13.6)), ("tail_tip", "tail_base", (0, 14.0, 15.2)),
    ])
    uv_face, uv_fur, uv_moss, uv_silver = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_thorn, uv_fang = tile(0, 1), tile(1, 1)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_fur, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"brf_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Full V3+ Sculpted Alpha Dire Wolf (Briarfang Alpha): athletic waist, 8 jagged moss-thorn ridges, 4 fangs, 12 3D claws!
    add("body", "waist", (-3.2, -0.6, 10.0), (3.2, 9.0, 15.6), uv_fur, {"down": uv_silver}, rot=(-10, 0, 0), orig=(0, 4.2, 12.8))
    add("body", "belly_tuck", (-2.4, -0.2, 8.8), (2.4, 7.6, 10.6), uv_silver, rot=(-16, 0, 0), orig=(0, 3.6, 9.7))
    add("body", "haunch_l", (2.6, 3.8, 9.0), (4.8, 9.4, 15.2), uv_fur, rot=(10, 0, 6), orig=(3.7, 6.6, 12.1))
    add("body", "haunch_r", (-4.8, 3.8, 9.0), (-2.6, 9.4, 15.2), uv_fur, rot=(10, 0, -6), orig=(-3.7, 6.6, 12.1))
    add("body", "spine_thorn1", (-1.5, -0.2, 15.2), (1.5, 4.0, 18.8), uv_moss, rot=(-22, 0, 0), orig=(0, 1.9, 16.2))
    add("body", "spine_thorn2", (-1.3, 3.4, 14.4), (1.3, 7.2, 17.8), uv_thorn, rot=(-28, 0, 0), orig=(0, 5.3, 15.4))
    add("body", "spine_thorn3", (-1.0, 6.4, 13.4), (1.0, 9.2, 16.4), uv_moss, rot=(-34, 0, 0), orig=(0, 7.8, 14.2))

    add("chest", "chest_bulk", (-4.6, -8.2, 9.0), (4.6, -0.2, 17.2), uv_fur, {"down": uv_silver}, rot=(8, 0, 0), orig=(0, -4.2, 13.1))
    add("chest", "chest_breast", (-3.6, -9.8, 9.8), (3.6, -6.8, 15.6), uv_silver, rot=(22, 0, 0), orig=(0, -8.3, 12.7))
    add("chest", "moss_mane_c1", (-2.2, -7.6, 16.6), (2.2, -2.0, 20.8), uv_moss, rot=(-20, 0, 0), orig=(0, -4.8, 17.6))
    add("chest", "moss_mane_c2", (-1.6, -3.2, 16.0), (1.6, 1.4, 19.6), uv_thorn, rot=(-28, 0, 0), orig=(0, -0.9, 16.8))
    add("chest", "thorn_sh_l1", (3.8, -8.0, 12.4), (6.8, -2.0, 19.4), uv_moss, {"up": uv_thorn}, rot=(-14, 24, 16), orig=(4.6, -5.0, 14.8))
    add("chest", "thorn_sh_l2", (4.4, -5.4, 14.8), (7.2, -0.6, 20.2), uv_thorn, rot=(-26, 34, 18), orig=(5.4, -3.0, 16.4))
    add("chest", "thorn_sh_r1", (-6.8, -8.0, 12.4), (-3.8, -2.0, 19.4), uv_moss, {"up": uv_thorn}, rot=(-14, -24, -16), orig=(-4.6, -5.0, 14.8))
    add("chest", "thorn_sh_r2", (-7.2, -5.4, 14.8), (-4.4, -0.6, 20.2), uv_thorn, rot=(-26, -34, -18), orig=(-5.4, -3.0, 16.4))

    add("neck", "neck_c", (-3.2, -11.4, 12.4), (3.2, -7.2, 18.2), uv_fur, rot=(22, 0, 0), orig=(0, -9.3, 15.2))
    add("head", "skull", (-3.9, -15.8, 13.6), (3.9, -9.2, 20.4), uv_fur, {"north": uv_face, "up": uv_moss}, rot=(6, 0, 0), orig=(0, -12.5, 17.0))
    add("head", "brow_l", (0.6, -16.4, 19.0), (4.4, -10.8, 21.0), uv_moss, rot=(14, 14, -8), orig=(2.5, -13.6, 20.0))
    add("head", "brow_r", (-4.4, -16.4, 19.0), (-0.6, -10.8, 21.0), uv_moss, rot=(14, -14, 8), orig=(-2.5, -13.6, 20.0))
    add("head", "cheek_l", (3.2, -14.8, 13.0), (5.4, -10.0, 17.0), uv_silver, rot=(-8, 18, 18), orig=(4.3, -12.4, 15.0))
    add("head", "cheek_r", (-5.4, -14.8, 13.0), (-3.2, -10.0, 17.0), uv_silver, rot=(-8, -18, -18), orig=(-4.3, -12.4, 15.0))
    add("head", "snout", (-2.2, -21.0, 14.0), (2.2, -15.4, 17.2), uv_fur, rot=(8, 0, 0), orig=(0, -18.2, 15.6))
    add("head", "snout_bridge", (-1.5, -20.6, 16.6), (1.5, -15.0, 18.2), uv_moss, rot=(14, 0, 0), orig=(0, -17.8, 17.4))
    add("head", "fang_ul", (1.3, -20.2, 12.6), (2.0, -19.4, 14.4), uv_fang, rot=(8, 0, 0), orig=(1.6, -19.8, 14.2))
    add("head", "fang_ur", (-2.0, -20.2, 12.6), (-1.3, -19.4, 14.4), uv_fang, rot=(8, 0, 0), orig=(-1.6, -19.8, 14.2))
    add("jaw", "jaw_low", (-1.9, -20.2, 11.4), (1.9, -14.8, 13.4), uv_fur, rot=(-16, 0, 0), orig=(0, -15.2, 13.2))
    add("jaw", "fang_ll", (1.1, -19.6, 12.8), (1.7, -19.0, 14.2), uv_fang, rot=(-16, 0, 0), orig=(1.4, -19.3, 13.0))
    add("jaw", "fang_lr", (-1.7, -19.6, 12.8), (-1.1, -19.0, 14.2), uv_fang, rot=(-16, 0, 0), orig=(-1.4, -19.3, 13.0))
    add("head", "ear_l1", (2.0, -12.4, 19.8), (4.2, -10.2, 24.4), uv_fur, {"up": uv_moss}, rot=(-18, 20, 8), orig=(3.0, -11.3, 20.2))
    add("head", "ear_l2", (2.5, -11.6, 23.6), (4.0, -10.0, 26.2), uv_thorn, rot=(-26, 22, 8), orig=(3.2, -10.8, 23.8))
    add("head", "ear_r1", (-4.2, -12.4, 19.8), (-2.0, -10.2, 24.4), uv_fur, {"up": uv_moss}, rot=(-18, -20, -8), orig=(-3.0, -11.3, 20.2))
    add("head", "ear_r2", (-4.0, -11.6, 23.6), (-2.5, -10.0, 26.2), uv_thorn, rot=(-26, -22, -8), orig=(-3.2, -10.8, 23.8))

    for side, sgn, bnm in (("l", 1.0, "leg_fl"), ("r", -1.0, "leg_fr")):
        cx = 4.0 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.4, -7.8, 5.4), (cx + 1.4, -4.8, 11.2), uv_fur, rot=(12, 0, 0), orig=(cx, -6.3, 10.6))
        add(bnm, f"tuft_{bnm}", (cx - 1.0, -5.2, 5.4), (cx + 1.0, -3.8, 8.0), uv_moss, rot=(-18, 0, 0), orig=(cx, -4.5, 6.7))
        add(bnm, f"l_{bnm}", (cx - 1.2, -7.4, 2.0), (cx + 1.2, -5.0, 6.0), uv_fur, rot=(-8, 0, 0), orig=(cx, -6.2, 5.8))
        add(bnm, f"p_{bnm}", (cx - 1.5, -8.6, 0.0), (cx + 1.5, -4.8, 2.4), uv_fur)
        for ci, ox in enumerate((-0.95, 0.0, 0.95)):
            add(bnm, f"cl_{bnm}_{ci}", (cx + ox - 0.3, -9.8, 0.0), (cx + ox + 0.3, -8.4, 1.3), uv_fang, rot=(18, 0, 0), orig=(cx + ox, -8.5, 0.65))
    for side, sgn, bnm in (("l", 1.0, "leg_bl"), ("r", -1.0, "leg_br")):
        cx = 3.6 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.4, 4.4, 6.0), (cx + 1.4, 8.0, 11.4), uv_fur, rot=(-18, 0, 0), orig=(cx, 6.2, 10.8))
        add(bnm, f"hk_{bnm}", (cx - 1.0, 7.8, 5.2), (cx + 1.0, 9.2, 7.6), uv_moss, rot=(28, 0, 0), orig=(cx, 8.5, 6.4))
        add(bnm, f"l_{bnm}", (cx - 1.2, 6.4, 2.0), (cx + 1.2, 8.6, 7.2), uv_fur, rot=(20, 0, 0), orig=(cx, 7.5, 6.6))
        add(bnm, f"p_{bnm}", (cx - 1.4, 4.6, 0.0), (cx + 1.4, 8.2, 2.4), uv_fur)
        for ci, ox in enumerate((-0.9, 0.0, 0.9)):
            add(bnm, f"cl_{bnm}_{ci}", (cx + ox - 0.3, 3.4, 0.0), (cx + ox + 0.3, 4.8, 1.2), uv_fang, rot=(18, 0, 0), orig=(cx + ox, 4.6, 0.6))
    add("tail_base", "t1", (-1.5, 8.8, 12.2), (1.5, 14.0, 15.0), uv_fur, rot=(22, 0, 0), orig=(0, 9.2, 13.6))
    add("tail_tip", "t2", (-1.8, 13.4, 14.2), (1.8, 19.6, 17.6), uv_moss, rot=(30, 0, 0), orig=(0, 14.0, 15.2))
    add("tail_tip", "t3", (-1.3, 18.8, 16.6), (1.3, 23.0, 19.4), uv_thorn, rot=(14, 0, 0), orig=(0, 19.2, 17.8))

    anims = author_animations(arm, _std_quad_clips(stride=24))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Elite", "archetype": "QUADRUPED_BEAST", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def main() -> None:
    manifest = []
    for builder in (build_crawler, build_raven, build_hound, build_rat, build_briar_alpha):
        sc = clear_scene()
        info = builder(sc)
        manifest.append(info)
        print(f"BUILT_BATCH5 {info['mob_id']}: cuboids={info['cuboids']} bones={info['bones']}", flush=True)
    (MOB_ROOT / "manifests" / "world_01_batch5_manifest.json").write_text(json.dumps({"batch": 5, "mobs": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
