"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Batch 2 3D Mob Builder (V3 High-Detail)
Builds 3 high-detail V3 angled/layered voxel mobs (locking the 4th Rig Archetype FLOATING_SPIRIT):
  1. valthera_wisp_sentinel          (Normal    · FLOATING_SPIRIT · Cinder Wisp)
  2. valthera_cinder_pyromancer      (Elite     · HUMANOID_MOB    · Ashen Pyromancer)
  3. valthera_ashen_wraith_matriarch (Mini Boss · FLOATING_SPIRIT · Veil-Torn Sovereign)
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


def build_wisp(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_wisp_sentinel"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.18)

    arm = create_armature(sc, "Wisp", [
        ("root", None, (0, 0, 0)),
        ("body_core", "root", (0, 0, 14.0)),
        ("head", "body_core", (0, -0.5, 20.0)),
        ("orb_l", "body_core", (8.5, -1.0, 15.0)),
        ("orb_r", "body_core", (-8.5, -1.0, 15.0)),
        ("wing_l", "body_core", (4.5, 2.5, 16.5)),
        ("wing_r", "body_core", (-4.5, 2.5, 16.5)),
        ("tail_wisp", "body_core", (0, 0.5, 10.0)),
    ])

    uv_face, uv_crk, uv_core, uv_flame = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_stone, uv_ring, uv_wing, uv_orb = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_ash, uv_magma, uv_slate, uv_sparks = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_crk, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"wisp_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Multi-layered blazing octahedral ember core + 4 angled obsidian cage ribs + bronze halo
    add("body_core", "core_inner", (-2.6, -2.6, 11.4), (2.6, 2.6, 16.6), uv_core, rot=(45, 45, 0), orig=(0, 0, 14.0))
    add("body_core", "core_outer", (-3.1, -3.1, 10.9), (3.1, 3.1, 17.1), uv_magma, rot=(0, 45, 0), orig=(0, 0, 14.0))
    add("body_core", "cage_rib_fl", (1.6, -4.4, 10.2), (3.4, -2.4, 18.2), uv_crk, rot=(-10, -14, -22), orig=(2.5, -3.4, 14.0))
    add("body_core", "cage_rib_fr", (-3.4, -4.4, 10.2), (-1.6, -2.4, 18.2), uv_crk, rot=(-10, 14, 22), orig=(-2.5, -3.4, 14.0))
    add("body_core", "cage_rib_bl", (1.6, 2.4, 10.2), (3.4, 4.4, 18.2), uv_slate, rot=(10, -14, 22), orig=(2.5, 3.4, 14.0))
    add("body_core", "cage_rib_br", (-3.4, 2.4, 10.2), (-1.6, 4.4, 18.2), uv_slate, rot=(10, 14, -22), orig=(-2.5, 3.4, 14.0))
    add("body_core", "halo_front", (-4.8, -4.8, 13.4), (4.8, -3.6, 14.8), uv_ring, rot=(18, 0, 0), orig=(0, 0, 14.0))
    add("body_core", "halo_back", (-4.8, 3.6, 13.4), (4.8, 4.8, 14.8), uv_ring, rot=(18, 0, 0), orig=(0, 0, 14.0))
    add("body_core", "halo_l", (3.6, -4.2, 13.4), (4.8, 4.2, 14.8), uv_ring, rot=(18, 0, 0), orig=(0, 0, 14.0))
    add("body_core", "halo_r", (-4.8, -4.2, 13.4), (-3.6, 4.2, 14.8), uv_ring, rot=(18, 0, 0), orig=(0, 0, 14.0))
    add("body_core", "collar_shard_l", (2.4, -2.8, 17.6), (4.8, 2.2, 19.8), uv_stone, rot=(0, -24, 0), orig=(3.4, -0.3, 18.6))
    add("body_core", "collar_shard_r", (-4.8, -2.8, 17.6), (-2.4, 2.2, 19.8), uv_stone, rot=(0, 24, 0), orig=(-3.4, -0.3, 18.6))

    # Faceted Obsidian Visage Head + Twin Blazing Eyes + Crown Flame Horns
    add("head", "head_core", (-3.2, -3.6, 19.2), (3.2, 2.6, 24.8), uv_crk, {"north": uv_face, "up": uv_stone}, rot=(6, 0, 0), orig=(0, -0.5, 22.0))
    add("head", "head_brow", (-3.8, -4.3, 23.0), (3.8, -1.8, 24.8), uv_stone, rot=(16, 0, 0), orig=(0, -3.0, 23.9))
    add("head", "head_chin", (-2.2, -4.0, 18.2), (2.2, -1.6, 19.8), uv_ash, rot=(-16, 0, 0), orig=(0, -2.8, 19.0))
    add("head", "crown_horn_c", (-1.1, -1.8, 24.4), (1.1, 1.4, 28.4), uv_flame, rot=(-18, 0, 0), orig=(0, -0.2, 25.0))
    add("head", "crown_horn_l", (2.0, -2.2, 23.6), (3.8, 0.8, 28.0), uv_crk, {"up": uv_core}, rot=(-14, -26, -10), orig=(2.8, -0.7, 24.4))
    add("head", "crown_horn_r", (-3.8, -2.2, 23.6), (-2.0, 0.8, 28.0), uv_crk, {"up": uv_core}, rot=(-14, 26, 10), orig=(-2.8, -0.7, 24.4))
    add("head", "cheek_shard_l", (2.6, -3.2, 19.4), (4.2, 0.4, 23.0), uv_slate, rot=(0, -14, -18), orig=(3.4, -1.4, 21.2))
    add("head", "cheek_shard_r", (-4.2, -3.2, 19.4), (-2.6, 0.4, 23.0), uv_slate, rot=(0, 14, 18), orig=(-3.4, -1.4, 21.2))

    # Flanking Orbiting Cinder Orbs (wrapped in rotated bronze rings + floating shards)
    for side, sgn, bnm in (("l", 1.0, "orb_l"), ("r", -1.0, "orb_r")):
        ox = 8.8 * sgn
        add(bnm, f"orb_core_{side}", (ox - 1.7, -2.7, 13.3), (ox + 1.7, 0.7, 16.7), uv_orb, rot=(45, 45 * sgn, 0), orig=(ox, -1.0, 15.0))
        add(bnm, f"orb_ring_h_{side}", (ox - 2.6, -3.4, 14.4), (ox + 2.6, 1.4, 15.6), uv_ring, rot=(22, -20 * sgn, 0), orig=(ox, -1.0, 15.0))
        add(bnm, f"orb_shard_t_{side}", (ox - 0.9, -1.8, 17.2), (ox + 0.9, 0.0, 19.8), uv_flame, rot=(-12, -16 * sgn, 0), orig=(ox, -0.9, 17.6))
        add(bnm, f"orb_shard_b_{side}", (ox - 0.8, -1.7, 10.6), (ox + 0.8, -0.1, 12.8), uv_crk, rot=(14, 14 * sgn, 0), orig=(ox, -0.9, 12.4))

    # Twin Multi-Feather Sweeping Cinder-Flame Spectral Wings (5 staggered angled blades per wing!)
    for side, sgn, bnm in (("l", 1.0, "wing_l"), ("r", -1.0, "wing_r")):
        add(bnm, f"wing_arm_{side}", (3.4 * sgn if sgn > 0 else -8.2, 1.8, 16.2), (8.2 if sgn > 0 else -3.4, 3.4, 18.6), uv_ring, rot=(0, -18 * sgn, -16 * sgn), orig=(4.2 * sgn, 2.6, 17.4))
        specs = [
            ("f1", 5.0, 20.6, 14.4, 3.8, -28, -22),
            ("f2", 6.2, 17.6, 13.2, 3.4, -18, -26),
            ("f3", 5.6, 14.6, 11.4, 3.0, -8, -24),
            ("f4", 4.6, 11.8, 9.2, 2.5, 4, -20),
            ("f5", 3.6, 9.4, 7.2, 2.0, 16, -16),
        ]
        for fnm, sx0, zc, length, h, roll, yaw in specs:
            x0, x1 = (sx0, sx0 + length) if sgn > 0 else (-sx0 - length, -sx0)
            uv_use = uv_wing if fnm in ("f1", "f2", "f3") else uv_flame
            add(bnm, f"wing_{fnm}_{side}", (x0, 2.2, zc - h * 0.5), (x1, 3.4, zc + h * 0.5), uv_use, {"south": uv_magma}, rot=(0, roll * sgn, yaw * sgn), orig=(sx0 * sgn, 2.8, zc))

    # Cascading 6-Part Tapered Cinder-Flame Tail + Floating Sparks
    add("tail_wisp", "tail_1", (-2.6, -2.0, 7.8), (2.6, 2.8, 11.2), uv_crk, rot=(8, 0, 0), orig=(0, 0.4, 10.0))
    add("tail_wisp", "tail_2", (-2.0, -1.0, 4.8), (2.0, 3.0, 8.6), uv_flame, rot=(18, 0, 0), orig=(0, 0.8, 8.0))
    add("tail_wisp", "tail_3", (-1.3, 0.2, 2.4), (1.3, 3.4, 5.8), uv_flame, rot=(28, 0, 0), orig=(0, 1.6, 5.2))
    add("tail_wisp", "tail_tip", (-0.8, 1.4, 0.8), (0.8, 3.8, 3.4), uv_sparks, rot=(36, 0, 0), orig=(0, 2.4, 2.8))
    add("tail_wisp", "spark_l", (2.6, 0.8, 5.6), (3.8, 2.0, 7.0), uv_core, rot=(24, 45, 0), orig=(3.2, 1.4, 6.3))
    add("tail_wisp", "spark_r", (-3.8, 1.2, 3.8), (-2.6, 2.4, 5.2), uv_core, rot=(-18, 45, 0), orig=(-3.2, 1.8, 4.5))

    clips = {
        "idle": [
            (1, {"body_core": {"loc": (0, 0, 0)}, "orb_l": {"loc": (0, 0, 0.8), "rot": (0, 0, 0)}, "orb_r": {"loc": (0, 0, -0.8), "rot": (0, 0, 0)}, "wing_l": {"rot": (0, 0, -8)}, "wing_r": {"rot": (0, 0, 8)}, "tail_wisp": {"rot": (6, 0, 0)}}),
            (17, {"body_core": {"loc": (0, 0, 1.5)}, "orb_l": {"loc": (0, 0, -0.8), "rot": (0, 0, 35)}, "orb_r": {"loc": (0, 0, 0.8), "rot": (0, 0, -35)}, "wing_l": {"rot": (0, 0, 14)}, "wing_r": {"rot": (0, 0, -14)}, "tail_wisp": {"rot": (-8, 0, 0)}}),
            (33, {"body_core": {"loc": (0, 0, 0)}, "orb_l": {"loc": (0, 0, 0.8), "rot": (0, 0, 0)}, "orb_r": {"loc": (0, 0, -0.8), "rot": (0, 0, 0)}, "wing_l": {"rot": (0, 0, -8)}, "wing_r": {"rot": (0, 0, 8)}, "tail_wisp": {"rot": (6, 0, 0)}}),
        ],
        "walk": [
            (1, {"body_core": {"loc": (0, 0, 0.5), "rot": (16, 0, 0)}, "wing_l": {"rot": (0, 0, -18)}, "wing_r": {"rot": (0, 0, 18)}, "tail_wisp": {"rot": (22, 0, 0)}}),
            (11, {"body_core": {"loc": (0, 0, 1.8), "rot": (22, 0, 0)}, "wing_l": {"rot": (0, 0, 18)}, "wing_r": {"rot": (0, 0, -18)}, "tail_wisp": {"rot": (12, 0, 0)}}),
            (21, {"body_core": {"loc": (0, 0, 0.5), "rot": (16, 0, 0)}, "wing_l": {"rot": (0, 0, -18)}, "wing_r": {"rot": (0, 0, 18)}, "tail_wisp": {"rot": (22, 0, 0)}}),
        ],
        "attack": [
            (1, {"body_core": {"rot": (0, 0, 0)}, "orb_l": {"loc": (0, 0, 0)}, "orb_r": {"loc": (0, 0, 0)}}),
            (8, {"body_core": {"loc": (0, 1.5, 1.2), "rot": (-18, 0, 0)}, "orb_l": {"loc": (-3.0, -3.5, 1.0)}, "orb_r": {"loc": (3.0, -3.5, 1.0)}, "wing_l": {"rot": (0, 0, -32)}, "wing_r": {"rot": (0, 0, 32)}}),
            (14, {"body_core": {"loc": (0, -2.5, 0.5), "rot": (20, 0, 0)}, "orb_l": {"loc": (2.0, -4.5, 0)}, "orb_r": {"loc": (-2.0, -4.5, 0)}, "wing_l": {"rot": (0, 0, 28)}, "wing_r": {"rot": (0, 0, -28)}}),
            (22, {"body_core": {"loc": (0, 0, 0), "rot": (0, 0, 0)}, "orb_l": {"loc": (0, 0, 0)}, "orb_r": {"loc": (0, 0, 0)}, "wing_l": {"rot": (0, 0, -8)}, "wing_r": {"rot": (0, 0, 8)}}),
        ],
        "hurt": [
            (1, {"body_core": {"rot": (0, 0, 0)}}),
            (4, {"body_core": {"loc": (0, 1.8, -1.0), "rot": (-22, 16, 0)}, "head": {"rot": (-18, -16, 0)}}),
            (10, {"body_core": {"loc": (0, 0, 0), "rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
        ],
        "death": [
            (1, {"body_core": {"loc": (0, 0, 0), "rot": (0, 0, 0)}}),
            (10, {"body_core": {"loc": (0, 0, -6.0), "rot": (35, 25, 0)}, "orb_l": {"loc": (3.0, 0, -5.0)}, "orb_r": {"loc": (-3.0, 0, -5.0)}}),
            (18, {"body_core": {"loc": (0, 0, -11.5), "rot": (82, 45, 0)}, "wing_l": {"rot": (0, 0, -55)}, "wing_r": {"rot": (0, 0, 55)}}),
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
        "mob_id": cid, "tier": "Normal", "archetype": "FLOATING_SPIRIT",
        "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims,
        "blend": str(blend_path), "bbmodel": str(bb_path), "texture": str(tex), **metrics,
    }


def build_pyromancer(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_cinder_pyromancer"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.72, metallic=0.22)

    arm = create_armature(sc, "Pyromancer", [
        ("root", None, (0, 0, 0)),
        ("hip", "root", (0, 0, 12.0)),
        ("waist", "hip", (0, 0, 16.0)),
        ("chest", "waist", (0, 0, 20.5)),
        ("head", "chest", (0, 0, 28.0)),
        ("arm_l", "chest", (6.2, 0, 25.5)),
        ("arm_r", "chest", (-6.2, 0, 25.5)),
        ("offhand_l", "arm_l", (7.6, -2.5, 16.5)),
        ("weapon_r", "arm_r", (-7.6, -2.5, 16.0)),
        ("leg_l", "hip", (2.4, 0, 12.0)),
        ("leg_r", "hip", (-2.4, 0, 12.0)),
        ("cloak", "chest", (0, 2.8, 26.8)),
    ])

    uv_face, uv_robe, uv_trim, uv_rust = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_gold, uv_wood, uv_fire, uv_book = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_page, uv_chain, uv_mantle, uv_belt = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_robe, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"pyro_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Boots + Armored Lower Robe Panels (flaring cultist silhouette)
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 2.4 * sgn
        add(bnm, f"leg_{side}", (cx - 1.7, -1.9, 2.2), (cx + 1.7, 1.9, 12.2), uv_robe)
        add(bnm, f"boot_{side}", (cx - 1.9, -2.9, 0.0), (cx + 1.9, 2.1, 2.5), uv_rust, {"up": uv_gold})
        add(bnm, f"boot_toe_{side}", (cx - 1.4, -3.7, 0.0), (cx + 1.4, -2.5, 1.6), uv_gold, rot=(14, 0, 0), orig=(cx, -2.9, 0.8))

    # Split Flaring Charred Robe Skirt + Hanging Chains + Scorched Scroll + Flame-Trimmed Stole
    add("hip", "pelvis_robe", (-4.4, -2.5, 11.4), (4.4, 2.5, 16.0), uv_robe)
    add("hip", "skirt_l", (3.6, -2.8, 3.4), (5.2, 2.8, 13.8), uv_robe, {"east": uv_trim}, rot=(0, 12, 0), orig=(4.2, 0, 13.6))
    add("hip", "skirt_r", (-5.2, -2.8, 3.4), (-3.6, 2.8, 13.8), uv_robe, {"west": uv_trim}, rot=(0, -12, 0), orig=(-4.2, 0, 13.6))
    add("hip", "skirt_back", (-4.8, 2.2, 3.0), (4.8, 3.4, 13.8), uv_trim, rot=(12, 0, 0), orig=(0, 2.6, 13.6))
    add("hip", "stole_top", (-2.2, -3.0, 9.6), (2.2, -2.4, 15.2), uv_trim, rot=(-6, 0, 0), orig=(0, -2.6, 15.0))
    add("hip", "stole_low", (-1.9, -3.5, 3.6), (1.9, -2.9, 10.0), uv_trim, rot=(-12, 0, 0), orig=(0, -3.0, 9.8))
    add("hip", "belt_main", (-4.7, -2.9, 14.4), (4.7, 2.9, 16.2), uv_belt)
    add("hip", "belt_buckle", (-1.4, -3.3, 14.1), (1.4, -2.6, 16.5), uv_gold)
    add("hip", "belt_gem", (-0.55, -3.55, 14.7), (0.55, -3.1, 15.9), uv_fire, rot=(0, 45, 0), orig=(0, -3.3, 15.3))
    add("hip", "censer_chain", (3.2, -3.0, 9.2), (4.2, -2.0, 14.6), uv_chain, rot=(-6, 12, 0), orig=(3.7, -2.5, 14.4))
    add("hip", "censer_pot", (3.1, -3.4, 6.8), (4.7, -1.8, 9.4), uv_gold, {"north": uv_fire}, rot=(0, 12, 0), orig=(3.9, -2.6, 8.1))
    add("hip", "scroll_roll", (-4.8, -3.2, 12.2), (-2.6, -1.8, 14.2), uv_page, {"west": uv_gold, "east": uv_gold}, rot=(0, -18, 12), orig=(-3.7, -2.5, 13.2))

    # Waist & Layered Ember-Trimmed Cultist Torso + High Cinder Collar
    add("waist", "waist_robe", (-4.1, -2.4, 15.8), (4.1, 2.4, 20.2), uv_robe, {"north": uv_trim})
    add("chest", "chest_core", (-4.8, -2.7, 20.0), (4.8, 2.7, 27.6), uv_robe, {"north": uv_trim})
    add("chest", "chest_sash_l", (1.4, -3.3, 20.2), (4.4, -2.4, 27.2), uv_trim, rot=(6, -6, -10), orig=(2.9, -2.8, 23.7))
    add("chest", "chest_sash_r", (-4.4, -3.3, 20.2), (-1.4, -2.4, 27.2), uv_trim, rot=(6, 6, 10), orig=(-2.9, -2.8, 23.7))
    add("chest", "chest_rune_core", (-1.2, -3.5, 22.8), (1.2, -2.7, 25.2), uv_fire, rot=(6, 45, 0), orig=(0, -3.1, 24.0))
    add("chest", "high_collar_b", (-4.8, 1.8, 26.8), (4.8, 3.8, 31.6), uv_mantle, {"north": uv_trim}, rot=(-22, 0, 0), orig=(0, 2.8, 27.2))
    add("chest", "high_collar_l", (3.6, -2.6, 26.6), (5.2, 2.6, 30.8), uv_mantle, rot=(-10, -22, 0), orig=(4.2, 0, 27.0))
    add("chest", "high_collar_r", (-5.2, -2.6, 26.6), (-3.6, 2.6, 30.8), uv_mantle, rot=(-10, 22, 0), orig=(-4.2, 0, 27.0))

    # Spiked Ember Shoulder Mantles + Flaring Bell-Sleeves + Armored Cuffs
    for side, sgn, bnm in (("l", 1.0, "arm_l"), ("r", -1.0, "arm_r")):
        ax = 6.5 * sgn
        add(bnm, f"mantle_top_{side}", (4.2 if sgn > 0 else -9.4, -3.4, 25.4), (9.4 if sgn > 0 else -4.2, 3.4, 28.4), uv_mantle, {"up": uv_gold}, rot=(0, -24 * sgn, 0), orig=(5.0 * sgn, 0, 27.4))
        add(bnm, f"mantle_spike_{side}", (7.6 if sgn > 0 else -9.4, -0.9, 27.4), (9.4 if sgn > 0 else -7.6, 0.9, 31.6), uv_rust, {"up": uv_fire}, rot=(-8, -32 * sgn, 0), orig=(8.4 * sgn, 0, 28.0))
        add(bnm, f"arm_up_{side}", (ax - 1.6, -1.9, 19.4), (ax + 1.6, 1.9, 25.0), uv_robe, rot=(0, -6 * sgn, 0), orig=(ax, 0, 24.4))
        add(bnm, f"bell_sleeve_{side}", (ax - 2.2, -2.8, 14.8), (ax + 2.2, 2.6, 20.0), uv_trim, rot=(-14, -8 * sgn, 0), orig=(ax, -0.2, 19.6))
        add(bnm, f"hand_{side}", (ax - 1.4, -3.4, 13.4), (ax + 1.4, -0.6, 16.0), uv_rust, rot=(-16, 0, 0), orig=(ax, -2.0, 15.0))

    # Deep Shadowed Cultist Hood + Iron Half-Mask + Curved Twin Rusted Iron Horns!
    add("head", "head_core", (-3.8, -3.8, 28.0), (3.8, 3.8, 35.4), uv_robe, {"north": uv_face})
    add("head", "hood_top", (-4.4, -4.6, 34.4), (4.4, 4.4, 36.8), uv_robe, {"north": uv_trim}, rot=(8, 0, 0), orig=(0, 0, 35.6))
    add("head", "hood_tail", (-3.2, 3.4, 31.4), (3.2, 7.6, 35.8), uv_robe, rot=(-36, 0, 0), orig=(0, 4.2, 34.8))
    add("head", "hood_side_l", (3.2, -4.8, 28.0), (4.6, 1.4, 35.0), uv_trim, rot=(0, -6, -12), orig=(3.9, -1.7, 31.5))
    add("head", "hood_side_r", (-4.6, -4.8, 28.0), (-3.2, 1.4, 35.0), uv_trim, rot=(0, 6, 12), orig=(-3.9, -1.7, 31.5))
    add("head", "brow_circlet", (-4.3, -5.0, 33.4), (4.3, -3.6, 34.8), uv_gold, rot=(12, 0, 0), orig=(0, -4.3, 34.1))
    # Twin Curved Rusted Iron Cultist Horns!
    add("head", "horn_l_1", (3.2, -3.4, 34.6), (5.2, -1.4, 38.6), uv_rust, rot=(10, -28, -12), orig=(3.8, -2.4, 35.0))
    add("head", "horn_l_2", (4.8, -3.8, 37.8), (6.4, -2.2, 41.8), uv_rust, {"up": uv_fire}, rot=(24, -14, -8), orig=(5.4, -3.0, 38.2))
    add("head", "horn_r_1", (-5.2, -3.4, 34.6), (-3.2, -1.4, 38.6), uv_rust, rot=(10, 28, 12), orig=(-3.8, -2.4, 35.0))
    add("head", "horn_r_2", (-6.4, -3.8, 37.8), (-4.8, -2.2, 41.8), uv_rust, {"up": uv_fire}, rot=(24, 14, 8), orig=(-5.4, -3.0, 38.2))

    # Left Offhand: Levitating Open Cinder Grimoire + Hovering Fire Rune Shard!
    add("offhand_l", "book_spine", (7.4, -8.2, 16.4), (8.8, -4.0, 17.6), uv_gold, rot=(-18, -16, 14), orig=(8.1, -6.1, 17.0))
    add("offhand_l", "book_cover_l", (8.4, -8.4, 16.6), (11.6, -3.8, 17.6), uv_book, {"up": uv_page}, rot=(-18, -32, 14), orig=(8.5, -6.1, 17.1))
    add("offhand_l", "book_cover_r", (4.6, -8.4, 16.6), (7.8, -3.8, 17.6), uv_book, {"up": uv_page}, rot=(-18, 8, 14), orig=(7.7, -6.1, 17.1))
    add("offhand_l", "book_flame", (7.2, -7.0, 18.8), (9.0, -5.2, 20.6), uv_fire, rot=(45, 45, 0), orig=(8.1, -6.1, 19.7))

    # Right Weapon: Tall Scorched Runic Pyre Staff with Caged Bronze Brazier & Blazing 45° Crystal!
    add("weapon_r", "staff_shaft", (-8.3, -4.4, 2.0), (-6.9, -3.0, 33.0), uv_wood)
    add("weapon_r", "staff_butt", (-8.6, -4.7, 0.4), (-6.6, -2.7, 2.8), uv_gold)
    add("weapon_r", "staff_ring_1", (-8.6, -4.7, 15.6), (-6.6, -2.7, 17.4), uv_gold)
    add("weapon_r", "staff_ring_2", (-8.7, -4.8, 28.0), (-6.5, -2.6, 30.0), uv_gold)
    add("weapon_r", "brazier_base", (-9.6, -5.7, 32.6), (-5.6, -1.7, 34.4), uv_rust, {"up": uv_gold})
    add("weapon_r", "brazier_crystal", (-8.9, -5.0, 35.0), (-6.3, -2.4, 37.6), uv_fire, rot=(45, 45, 0), orig=(-7.6, -3.7, 36.3))
    add("weapon_r", "brazier_prong_l", (-5.8, -4.4, 33.6), (-4.6, -3.0, 39.6), uv_rust, rot=(0, -18, 0), orig=(-5.4, -3.7, 34.0))
    add("weapon_r", "brazier_prong_r", (-10.6, -4.4, 33.6), (-9.4, -3.0, 39.6), uv_rust, rot=(0, 18, 0), orig=(-9.8, -3.7, 34.0))
    add("weapon_r", "brazier_prong_f", (-8.3, -6.6, 33.6), (-6.9, -5.4, 39.2), uv_gold, rot=(-18, 0, 0), orig=(-7.6, -5.8, 34.0))
    add("weapon_r", "brazier_prong_b", (-8.3, -2.0, 33.6), (-6.9, -0.8, 39.2), uv_gold, rot=(18, 0, 0), orig=(-7.6, -1.6, 34.0))

    # Tattered Ember-Trimmed Cultist Back Cloak (5 panels)
    add("cloak", "cloak_top", (-5.2, 2.8, 19.0), (5.2, 3.6, 27.2), uv_robe, rot=(8, 0, 0), orig=(0, 3.1, 27.0))
    add("cloak", "cloak_mid", (-5.8, 3.8, 10.6), (5.8, 4.6, 19.4), uv_robe, rot=(14, 0, 0), orig=(0, 4.1, 19.2))
    add("cloak", "cloak_hem_c", (-2.4, 5.4, 3.4), (2.4, 6.2, 11.2), uv_trim, rot=(20, 0, 0), orig=(0, 5.8, 11.0))
    add("cloak", "cloak_hem_l", (2.2, 5.2, 4.8), (6.2, 6.0, 11.2), uv_robe, rot=(24, -6, 6), orig=(4.2, 5.6, 11.0))
    add("cloak", "cloak_hem_r", (-6.2, 5.2, 4.4), (-2.2, 6.0, 11.2), uv_robe, rot=(18, 6, -6), orig=(-4.2, 5.6, 11.0))

    clips = {
        "idle": [
            (1, {"chest": {"rot": (4, 0, 0)}, "arm_l": {"rot": (-22, 0, 0)}, "arm_r": {"rot": (-10, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
            (17, {"chest": {"rot": (7, 0, 0)}, "arm_l": {"rot": (-16, 0, 0)}, "arm_r": {"rot": (-6, 0, 0)}, "cloak": {"rot": (10, 0, 0)}}),
            (33, {"chest": {"rot": (4, 0, 0)}, "arm_l": {"rot": (-22, 0, 0)}, "arm_r": {"rot": (-10, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
        ],
        "walk": [
            (1, {"leg_l": {"rot": (20, 0, 0)}, "leg_r": {"rot": (-20, 0, 0)}, "arm_r": {"rot": (-16, 0, 0)}, "cloak": {"rot": (14, 0, 0)}}),
            (11, {"leg_l": {"rot": (-20, 0, 0)}, "leg_r": {"rot": (20, 0, 0)}, "arm_r": {"rot": (-6, 0, 0)}, "cloak": {"rot": (20, 0, 0)}}),
            (21, {"leg_l": {"rot": (20, 0, 0)}, "leg_r": {"rot": (-20, 0, 0)}, "arm_r": {"rot": (-16, 0, 0)}, "cloak": {"rot": (14, 0, 0)}}),
        ],
        "attack": [
            (1, {"chest": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-10, 0, 0)}, "arm_l": {"rot": (-22, 0, 0)}}),
            (9, {"chest": {"rot": (-14, 0, 0)}, "arm_r": {"rot": (-110, 0, -10)}, "arm_l": {"rot": (-75, 0, 15)}, "cloak": {"rot": (24, 0, 0)}}),
            (15, {"chest": {"rot": (16, 0, 0)}, "arm_r": {"rot": (-35, 0, 0)}, "arm_l": {"rot": (-45, 0, 0)}, "cloak": {"rot": (30, 0, 0)}}),
            (23, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (-10, 0, 0)}, "arm_l": {"rot": (-22, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
        ],
        "hurt": [
            (1, {"chest": {"rot": (0, 0, 0)}}),
            (4, {"chest": {"rot": (-18, 0, 14)}, "head": {"rot": (-20, 0, -12)}, "arm_r": {"rot": (-30, 0, -15)}}),
            (11, {"chest": {"rot": (4, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-10, 0, 0)}}),
        ],
        "death": [
            (1, {"hip": {"loc": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}}),
            (10, {"hip": {"loc": (0, 1.5, -5.0)}, "chest": {"rot": (32, 0, 10)}, "leg_l": {"rot": (-45, 0, 0)}, "leg_r": {"rot": (-45, 0, 0)}}),
            (20, {"hip": {"loc": (0, 2.5, -10.5)}, "chest": {"rot": (80, 0, 16)}, "arm_r": {"rot": (35, 0, -30)}, "arm_l": {"rot": (40, 0, 25)}}),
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
        "mob_id": cid, "tier": "Elite", "archetype": "HUMANOID_MOB",
        "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims,
        "blend": str(blend_path), "bbmodel": str(bb_path), "texture": str(tex), **metrics,
    }


def build_wraith(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_ashen_wraith_matriarch"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.58, metallic=0.25)

    arm = create_armature(sc, "Wraith", [
        ("root", None, (0, 0, 0)),
        ("body_core", "root", (0, 0, 18.0)),
        ("head", "body_core", (0, -0.5, 31.0)),
        ("orb_l", "body_core", (11.5, -2.5, 25.0)),
        ("orb_r", "body_core", (-11.5, -2.5, 25.0)),
        ("wing_l", "body_core", (5.5, 3.0, 28.0)),
        ("wing_r", "body_core", (-5.5, 3.0, 28.0)),
        ("tail_wisp", "body_core", (0, 0.5, 14.0)),
    ])

    uv_face, uv_robe, uv_trim, uv_gold = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_soul, uv_ribs, uv_wing, uv_claw = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_orb, uv_chain, uv_void, uv_silk = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_robe, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"wraith_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Regal Floating Phantom Torso + Exposed Spectral Ribcage Core + High Scalloped Gold Collar
    add("body_core", "torso_void", (-4.4, -2.5, 19.0), (4.4, 2.5, 29.6), uv_void, {"north": uv_ribs})
    add("body_core", "soul_heart", (-1.8, -3.2, 22.8), (1.8, -2.0, 26.4), uv_soul, rot=(0, 45, 0), orig=(0, -2.6, 24.6))
    add("body_core", "corset_l", (2.2, -3.0, 18.4), (5.0, 2.6, 28.4), uv_trim, rot=(0, -8, -10), orig=(3.6, -0.2, 23.4))
    add("body_core", "corset_r", (-5.0, -3.0, 18.4), (-2.2, 2.6, 28.4), uv_trim, rot=(0, 8, 10), orig=(-3.6, -0.2, 23.4))
    add("body_core", "waist_girdle", (-4.8, -3.0, 16.4), (4.8, 3.0, 19.0), uv_gold)
    add("body_core", "waist_gem", (-1.1, -3.5, 16.8), (1.1, -2.6, 18.8), uv_soul, rot=(0, 45, 0), orig=(0, -3.0, 17.8))
    add("body_core", "collar_back", (-5.8, 2.2, 28.4), (5.8, 3.8, 35.2), uv_trim, {"north": uv_gold}, rot=(-24, 0, 0), orig=(0, 3.0, 29.0))
    add("body_core", "collar_l", (4.0, -2.0, 28.2), (6.0, 3.0, 34.0), uv_gold, rot=(-16, -24, -12), orig=(4.6, 0.5, 29.0))
    add("body_core", "collar_r", (-6.0, -2.0, 28.2), (-4.0, 3.0, 34.0), uv_gold, rot=(-16, 24, 12), orig=(-4.6, 0.5, 29.0))

    # Spectral Bell-Sleeves + Elongated 3-Finger Porcelain Skeletal Claws (posed hovering forward!)
    for side, sgn, bnm in (("l", 1.0, "body_core"), ("r", -1.0, "body_core")):
        add(bnm, f"sh_mantle_{side}", (4.4 if sgn > 0 else -9.6, -3.4, 26.8), (9.6 if sgn > 0 else -4.4, 3.4, 29.8), uv_trim, {"up": uv_gold}, rot=(0, -22 * sgn, 0), orig=(5.0 * sgn, 0, 29.0))
        add(bnm, f"arm_up_{side}", (5.6 if sgn > 0 else -8.4, -2.2, 21.4), (8.4 if sgn > 0 else -5.6, 1.4, 27.6), uv_robe, rot=(-28, -10 * sgn, 0), orig=(7.0 * sgn, -0.4, 27.2))
        add(bnm, f"bell_sleeve_{side}", (5.4 if sgn > 0 else -9.4, -7.2, 17.6), (9.4 if sgn > 0 else -5.4, -1.6, 23.2), uv_silk, {"north": uv_trim}, rot=(-42, -8 * sgn, 0), orig=(7.4 * sgn, -2.2, 22.6))
        add(bnm, f"sleeve_drape_{side}", (6.0 if sgn > 0 else -8.8, -6.2, 11.4), (8.8 if sgn > 0 else -6.0, -3.6, 18.8), uv_trim, rot=(-8, -6 * sgn, 0), orig=(7.4 * sgn, -4.9, 18.4))
        add(bnm, f"wrist_cuff_{side}", (6.2 if sgn > 0 else -8.6, -8.8, 19.6), (8.6 if sgn > 0 else -6.2, -6.4, 22.0), uv_gold, rot=(-36, 0, 0), orig=(7.4 * sgn, -7.6, 20.8))
        for fi, fx in enumerate((-0.75, 0.0, 0.75)):
            add(bnm, f"claw_{side}_{fi}", (7.4 * sgn + fx - 0.28, -11.4, 19.4), (7.4 * sgn + fx + 0.28, -8.2, 20.4), uv_claw, rot=(-16 + fi * 6, 0, fx * 10), orig=(7.4 * sgn + fx, -8.4, 19.9))

    # Cracked Porcelain Visage + Multi-Panel Flowing Veil + Broken 5-Spire Antique Gold Sovereign Crown!
    add("head", "head_mask", (-3.5, -4.0, 30.6), (3.5, 2.8, 37.6), uv_void, {"north": uv_face}, rot=(6, 0, 0), orig=(0, -0.6, 34.0))
    add("head", "veil_top", (-4.2, -3.4, 36.8), (4.2, 3.8, 38.6), uv_silk, {"north": uv_gold}, rot=(-6, 0, 0), orig=(0, 0.2, 37.6))
    add("head", "veil_back_1", (-4.0, 2.8, 29.0), (4.0, 4.4, 37.8), uv_silk, rot=(14, 0, 0), orig=(0, 3.4, 37.4))
    add("head", "veil_back_2", (-4.8, 4.4, 21.0), (4.8, 5.8, 29.8), uv_robe, rot=(22, 0, 0), orig=(0, 5.0, 29.4))
    add("head", "veil_side_l", (3.2, -3.2, 29.6), (4.4, 2.4, 37.4), uv_silk, rot=(6, -10, -8), orig=(3.8, -0.4, 37.0))
    add("head", "veil_side_r", (-4.4, -3.2, 29.6), (-3.2, 2.4, 37.4), uv_silk, rot=(6, 10, 8), orig=(-3.8, -0.4, 37.0))
    # Floating Broken 5-Spire Gold Sovereign Crown!
    add("head", "crown_band", (-4.4, -4.4, 39.0), (4.4, 3.2, 40.6), uv_gold, rot=(-6, 0, 0), orig=(0, -0.6, 39.8))
    add("head", "crown_spire_c", (-1.0, -4.6, 40.4), (1.0, -3.4, 45.4), uv_gold, {"north": uv_soul}, rot=(-8, 0, 0), orig=(0, -4.0, 40.6))
    add("head", "crown_spire_l1", (1.8, -4.4, 40.4), (3.4, -3.2, 44.2), uv_gold, rot=(-6, -14, -8), orig=(2.6, -3.8, 40.6))
    add("head", "crown_spire_r1", (-3.4, -4.4, 40.4), (-1.8, -3.2, 43.0), uv_gold, rot=(-6, 14, 8), orig=(-2.6, -3.8, 40.6))  # Broken shorter!
    add("head", "crown_spire_l2", (3.6, -1.6, 40.2), (4.8, 0.2, 43.4), uv_gold, rot=(-4, -22, 0), orig=(4.2, -0.7, 40.4))
    add("head", "crown_spire_r2", (-4.8, -1.6, 40.2), (-3.6, 0.2, 43.8), uv_gold, rot=(-4, 22, 0), orig=(-4.2, -0.7, 40.4))

    # 2 Orbiting Cursed Ash-Reliquary Orbs (encased in broken rotated gold rings!)
    for side, sgn, bnm in (("l", 1.0, "orb_l"), ("r", -1.0, "orb_r")):
        ox = 12.2 * sgn
        add(bnm, f"orb_core_{side}", (ox - 2.0, -4.5, 23.0), (ox + 2.0, -0.5, 27.0), uv_orb, rot=(45, 45 * sgn, 0), orig=(ox, -2.5, 25.0))
        add(bnm, f"orb_ring_1_{side}", (ox - 3.2, -5.5, 24.4), (ox + 3.2, 0.5, 25.6), uv_gold, rot=(28, -22 * sgn, 0), orig=(ox, -2.5, 25.0))
        add(bnm, f"orb_ring_2_{side}", (ox - 0.6, -5.5, 21.8), (ox + 0.6, 0.5, 28.2), uv_gold, rot=(-20, 26 * sgn, 0), orig=(ox, -2.5, 25.0))
        add(bnm, f"orb_chain_{side}", (ox - 0.6, -3.1, 18.2), (ox + 0.6, -1.9, 22.4), uv_chain, rot=(0, 8 * sgn, 0), orig=(ox, -2.5, 22.0))

    # Twin Sweeping Ethereal Tattered Wing-Veils (4 staggered ribbons per wing!)
    for side, sgn, bnm in (("l", 1.0, "wing_l"), ("r", -1.0, "wing_r")):
        add(bnm, f"wing_spine_{side}", (4.6 if sgn > 0 else -11.4, 2.4, 27.6), (11.4 if sgn > 0 else -4.6, 3.8, 29.8), uv_gold, rot=(0, -20 * sgn, -20 * sgn), orig=(5.0 * sgn, 3.0, 28.6))
        wspecs = [
            ("w1", 5.8, 31.2, 13.6, 4.2, -26, -24),
            ("w2", 6.8, 27.0, 12.2, 3.8, -16, -28),
            ("w3", 6.2, 22.8, 10.4, 3.2, -6, -24),
            ("w4", 5.2, 18.8, 8.2, 2.6, 8, -20),
        ]
        for wnm, sx0, zc, length, h, roll, yaw in wspecs:
            x0, x1 = (sx0, sx0 + length) if sgn > 0 else (-sx0 - length, -sx0)
            add(bnm, f"wing_{wnm}_{side}", (x0, 2.8, zc - h * 0.5), (x1, 3.8, zc + h * 0.5), uv_wing, rot=(0, roll * sgn, yaw * sgn), orig=(sx0 * sgn, 3.3, zc))

    # 7-Panel Floating Battle-Torn Sovereign Gown Train + Hanging Gold Chains (hovering above ground!)
    add("tail_wisp", "gown_core", (-4.8, -2.8, 7.6), (4.8, 3.2, 17.0), uv_void, rot=(8, 0, 0), orig=(0, 0.2, 16.5))
    add("tail_wisp", "gown_front", (-3.2, -3.6, 4.2), (3.2, -2.4, 16.8), uv_trim, rot=(-10, 0, 0), orig=(0, -2.8, 16.5))
    add("tail_wisp", "gown_fl", (2.6, -3.4, 3.6), (6.0, 2.4, 16.6), uv_robe, {"east": uv_trim}, rot=(-6, 16, 0), orig=(4.2, -0.5, 16.2))
    add("tail_wisp", "gown_fr", (-6.0, -3.4, 3.6), (-2.6, 2.4, 16.6), uv_robe, {"west": uv_trim}, rot=(-6, -16, 0), orig=(-4.2, -0.5, 16.2))
    add("tail_wisp", "gown_back_c", (-3.8, 3.2, 2.4), (3.8, 4.6, 16.6), uv_trim, rot=(20, 0, 0), orig=(0, 3.6, 16.2))
    add("tail_wisp", "gown_back_l", (3.2, 2.8, 3.4), (7.2, 4.2, 16.2), uv_robe, rot=(24, -14, 10), orig=(4.8, 3.4, 15.8))
    add("tail_wisp", "gown_back_r", (-7.2, 2.8, 3.0), (-3.2, 4.2, 16.2), uv_robe, rot=(22, 14, -10), orig=(-4.8, 3.4, 15.8))
    add("tail_wisp", "wisp_tail_tip", (-1.8, 4.8, 0.8), (1.8, 7.4, 5.2), uv_soul, rot=(34, 0, 0), orig=(0, 5.4, 4.6))
    add("tail_wisp", "gold_chain_l", (3.6, -3.4, 10.0), (4.6, -2.4, 16.6), uv_chain, rot=(-10, 12, 0), orig=(4.1, -2.9, 16.4))
    add("tail_wisp", "gold_chain_r", (-4.6, -3.4, 10.0), (-3.6, -2.4, 16.6), uv_chain, rot=(-10, -12, 0), orig=(-4.1, -2.9, 16.4))

    clips = {
        "idle": [
            (1, {"body_core": {"loc": (0, 0, 0)}, "orb_l": {"loc": (0, 0, 1.0)}, "orb_r": {"loc": (0, 0, -1.0)}, "wing_l": {"rot": (0, 0, -8)}, "wing_r": {"rot": (0, 0, 8)}, "tail_wisp": {"rot": (6, 0, 0)}}),
            (19, {"body_core": {"loc": (0, 0, 1.8)}, "orb_l": {"loc": (0, 0, -1.0), "rot": (0, 0, 30)}, "orb_r": {"loc": (0, 0, 1.0), "rot": (0, 0, -30)}, "wing_l": {"rot": (0, 0, 12)}, "wing_r": {"rot": (0, 0, -12)}, "tail_wisp": {"rot": (-6, 0, 0)}}),
            (37, {"body_core": {"loc": (0, 0, 0)}, "orb_l": {"loc": (0, 0, 1.0)}, "orb_r": {"loc": (0, 0, -1.0)}, "wing_l": {"rot": (0, 0, -8)}, "wing_r": {"rot": (0, 0, 8)}, "tail_wisp": {"rot": (6, 0, 0)}}),
        ],
        "walk": [
            (1, {"body_core": {"loc": (0, 0, 0.8), "rot": (14, 0, 0)}, "wing_l": {"rot": (0, 0, -16)}, "wing_r": {"rot": (0, 0, 16)}, "tail_wisp": {"rot": (20, 0, 0)}}),
            (13, {"body_core": {"loc": (0, 0, 2.2), "rot": (18, 0, 0)}, "wing_l": {"rot": (0, 0, 14)}, "wing_r": {"rot": (0, 0, -14)}, "tail_wisp": {"rot": (10, 0, 0)}}),
            (25, {"body_core": {"loc": (0, 0, 0.8), "rot": (14, 0, 0)}, "wing_l": {"rot": (0, 0, -16)}, "wing_r": {"rot": (0, 0, 16)}, "tail_wisp": {"rot": (20, 0, 0)}}),
        ],
        "attack": [
            (1, {"body_core": {"rot": (0, 0, 0)}, "orb_l": {"loc": (0, 0, 0)}, "orb_r": {"loc": (0, 0, 0)}}),
            (10, {"body_core": {"loc": (0, 2.0, 2.5), "rot": (-22, 0, 0)}, "head": {"rot": (-24, 0, 0)}, "orb_l": {"loc": (-2.5, -4.0, 2.5)}, "orb_r": {"loc": (2.5, -4.0, 2.5)}, "wing_l": {"rot": (0, 0, -35)}, "wing_r": {"rot": (0, 0, 35)}}),
            (16, {"body_core": {"loc": (0, -3.0, 1.0), "rot": (22, 0, 0)}, "head": {"rot": (14, 0, 0)}, "orb_l": {"loc": (2.0, -5.0, -1.0)}, "orb_r": {"loc": (-2.0, -5.0, -1.0)}, "wing_l": {"rot": (0, 0, 32)}, "wing_r": {"rot": (0, 0, -32)}}),
            (26, {"body_core": {"loc": (0, 0, 0), "rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "orb_l": {"loc": (0, 0, 0)}, "orb_r": {"loc": (0, 0, 0)}, "wing_l": {"rot": (0, 0, -8)}, "wing_r": {"rot": (0, 0, 8)}}),
        ],
        "hurt": [
            (1, {"body_core": {"rot": (0, 0, 0)}}),
            (5, {"body_core": {"loc": (0, 2.0, -1.0), "rot": (-18, 14, 0)}, "head": {"rot": (-22, -16, 0)}}),
            (12, {"body_core": {"loc": (0, 0, 0), "rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
        ],
        "death": [
            (1, {"body_core": {"loc": (0, 0, 0), "rot": (0, 0, 0)}}),
            (12, {"body_core": {"loc": (0, 0, -8.0), "rot": (30, 18, 0)}, "orb_l": {"loc": (4.0, 0, -7.0)}, "orb_r": {"loc": (-4.0, 0, -7.0)}}),
            (24, {"body_core": {"loc": (0, 0, -16.0), "rot": (84, 35, 0)}, "wing_l": {"rot": (0, 0, -55)}, "wing_r": {"rot": (0, 0, 55)}}),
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
        "mob_id": cid, "tier": "Mini Boss", "archetype": "FLOATING_SPIRIT",
        "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims,
        "blend": str(blend_path), "bbmodel": str(bb_path), "texture": str(tex), **metrics,
    }


def main() -> None:
    manifest: list[dict[str, Any]] = []
    for builder in (build_wisp, build_pyromancer, build_wraith):
        sc = clear_scene()
        info = builder(sc)
        manifest.append(info)
        print(f"BUILT_BATCH2_V3 {info['mob_id']}: cuboids={info['cuboids']} bones={info['bones']} px={info['bounds_px']}", flush=True)

    man_path = MOB_ROOT / "manifests" / "world_01_batch2_manifest.json"
    man_path.parent.mkdir(parents=True, exist_ok=True)
    man_path.write_text(json.dumps({"world": "floor_01_valthera", "batch": 2, "revision": "v3_high_detail", "mobs": manifest}, indent=2), encoding="utf-8")
    print(f"WROTE_MANIFEST {man_path}", flush=True)


if __name__ == "__main__":
    main()
