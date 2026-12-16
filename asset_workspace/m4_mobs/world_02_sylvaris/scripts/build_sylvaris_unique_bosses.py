"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) Zero-Overlap Ornate Bosses (#19-#23)
100% UNIQUE silhouettes — ZERO repetition of World 01's Stone Golem / Armored Knight / Armored Bear / Hound:
  #19 sylvaris_heartwood_hydra        (V5 Mini Boss · 3-Headed Carnivorous Briar-Bloom Hydra!)
  #20 sylvaris_archdruid_queen        (V5 Mini Boss · Winged High-Elf Butterfly-Petal Archdruid Queen!)
  #21 sylvaris_ancient_shellback      (V5 Mini Boss · Colossal Shrine-Carrying Moss Tortoise Leviathan!)
  #22 sylvaris_verdant_stag_lord      (V5 Mini Boss · Colossal 12-Point Crystal-Antler Sovereign Stag-Lord!)
  #23 sylvaris_ancient_forest_warden  (V6 WORLD GUARDIAN · Colossal 4-Legged CENTAUR-TREANT FOREST DEITY!)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import bpy

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
W1_SCRIPTS = MOB_ROOT.parent / "world_01_valthera" / "scripts"
sys.path.insert(0, str(W1_SCRIPTS))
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
from build_valthera_mob_batch6 import _std_construct_clips  # noqa: E402
from build_sylvaris_bosses_v5_v6 import _fin, _u, build_verdant_stag_lord  # noqa: E402


# ==============================================================================
# #19 sylvaris_heartwood_hydra — 3-Headed Thorn-Bloom Briar Hydra (V5 Mini Boss)
# ==============================================================================
def build_heartwood_hydra(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_heartwood_hydra"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.62, metallic=0.14)
    u = _u()
    arm = create_armature(sc, "HeartwoodHydraV5", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 10.0)), ("torso", "pelvis", (0, 0, 18.0)),
        ("core_crystal", "torso", (0, -6.5, 18.0)), ("head", "torso", (0, -6.0, 38.0)),
        ("arm_r", "torso", (-12.5, -2.0, 30.0)), ("arm_l", "torso", (12.5, -2.0, 30.0)),
        ("leg_r", "pelvis", (-10.0, 0, 8.0)), ("leg_l", "pelvis", (10.0, 0, 8.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"hy_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Massive Coiled Root-Mound Base + 6 Writhing Briar Root Tentacles + Glowing Sap Heart
    add("pelvis", "mound1", (-13.5, -11.5, 0.0), (13.5, 11.5, 10.0), u["dk"], {"up": u["p2"]})
    add("pelvis", "mound2", (-10.5, -9.0, 9.2), (10.5, 9.0, 18.0), u["p1"], {"up": u["p2"]})
    add("core_crystal", "sap_heart", (-4.2, -10.4, 10.4), (4.2, -6.8, 17.6), u["cry"])
    add("torso", "core_ring", (-5.2, -10.8, 9.4), (5.2, -7.2, 18.6), u["gld"])
    for ri, (dx, dy) in enumerate(((1, -1), (-1, -1), (1, 0), (-1, 0), (1, 1), (-1, 1))):
        bn = "leg_l" if dx > 0 else "leg_r"
        add(bn, f"root_{ri}", (dx * 12.2 - 2.6, dy * 9.5 - 2.6, 0.0), (dx * 12.2 + 2.6, dy * 9.5 + 2.6, 7.2), u["p1"], rot=(14 * dy, -20 * dx, 0), orig=(dx * 10.0, dy * 8.0, 4.0))
        add(bn, f"rtip_{ri}", (dx * 17.2 - 1.8, dy * 13.0 - 1.8, 0.0), (dx * 17.2 + 1.8, dy * 13.0 + 1.8, 4.0), u["p2"])

    # Helper to build 1 Serpent-Blossom Hydra Head (Central Crowned + Left & Right Flanking Heads!)
    def add_hydra_head(bone, tag, cx, cy, cz, yaw, scale=1.0):
        s = scale
        # S-curved vine neck
        add(bone, f"{tag}_n1", (cx - 3.0 * s, cy - 2.6 * s, 16.0), (cx + 3.0 * s, cy + 3.0 * s, cz - 7.0), u["p2"], {"north": u["gld"]}, rot=(14, yaw, 0), orig=(cx, cy, 17.0))
        add(bone, f"{tag}_n2", (cx - 2.6 * s, cy - 5.2 * s, cz - 8.5), (cx + 2.6 * s, cy + 0.6 * s, cz + 2.5), u["p2"], {"north": u["gld"]}, rot=(-12, yaw, 0), orig=(cx, cy - 2.0, cz - 8.0))
        # Flared Crimson-Gold Botanical Collar Frills
        for sgn in (-1.0, 1.0):
            add(bone, f"{tag}_fr{int(sgn)}", (cx + 5.2 * s * sgn - 2.2 * s, cy - 7.8 * s, cz - 3.0 * s), (cx + 5.2 * s * sgn + 2.2 * s, cy - 2.8 * s, cz + 5.8 * s), u["cap"], {"north": u["broc"]}, rot=(0, yaw + 24 * sgn, 16 * sgn), orig=(cx + 3.0 * s * sgn, cy - 5.0 * s, cz))
        # Snarling Dragon-Flora Head + Toothed Jaws + Crystal Crown!
        add(bone, f"{tag}_up", (cx - 4.2 * s, cy - 15.6 * s, cz + 0.4 * s), (cx + 4.2 * s, cy - 5.0 * s, cz + 6.4 * s), u["p2"], {"north": u["face"], "up": u["gld"]}, rot=(-10, yaw, 0), orig=(cx, cy - 6.0 * s, cz + 2.0 * s))
        add(bone, f"{tag}_lo", (cx - 3.6 * s, cy - 14.8 * s, cz - 3.6 * s), (cx + 3.6 * s, cy - 5.4 * s, cz - 0.2 * s), u["broc"], rot=(18, yaw, 0), orig=(cx, cy - 6.0 * s, cz - 1.0 * s))
        add(bone, f"{tag}_crn", (cx - 1.6 * s, cy - 12.2 * s, cz + 6.0 * s), (cx + 1.6 * s, cy - 6.2 * s, cz + 11.4 * s), u["cry"], rot=(-20, yaw, 0), orig=(cx, cy - 9.0 * s, cz + 6.4 * s))
        for ti, tx in enumerate((-2.8, 0.0, 2.8)):
            add(bone, f"{tag}_t{ti}", (cx + tx * s - 0.45 * s, cy - 15.0 * s, cz - 1.6 * s), (cx + tx * s + 0.45 * s, cy - 13.8 * s, cz + 1.2 * s), u["ant"], rot=(-10, yaw, 0), orig=(cx, cy - 6.0 * s, cz + 2.0 * s))

    add_hydra_head("head", "c", 0.0, -2.0, 41.0, 0.0, 1.15)
    add_hydra_head("arm_l", "l", 13.5, 0.0, 32.0, -24.0, 0.92)
    add_hydra_head("arm_r", "r", -13.5, 0.0, 32.0, 24.0, 0.92)

    return _fin(sc, cid, "Mini Boss", "HEAVY_CONSTRUCT", arm, p, tex, _std_construct_clips())


# ==============================================================================
# #20 sylvaris_archdruid_queen — Queen Sylvara, Winged High-Elf Archdruid (V5 Mini Boss)
# ==============================================================================
def build_archdruid_queen(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_archdruid_queen"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "ArchdruidQueenV5", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 20.0)), ("torso", "pelvis", (0, 0, 26.0)),
        ("head", "torso", (0, 0, 40.0)), ("arm_r", "torso", (-9.0, 0, 37.5)), ("weapon_r", "arm_r", (-10.0, -5.0, 25.0)),
        ("arm_l", "torso", (9.0, 0, 37.5)), ("leg_r", "pelvis", (-3.4, 0, 20.0)), ("leg_l", "pelvis", (3.4, 0, 20.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["broc"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"aq_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Flowing Layered High-Elf Archdruid Silk Gown (Levitating 4px above ground!)
    add("pelvis", "gown_u", (-6.2, -4.4, 15.0), (6.2, 4.4, 26.0), u["broc"], {"up": u["gld"]})
    add("pelvis", "gown_m", (-7.6, -5.4, 8.0), (7.6, 5.4, 16.0), u["broc"], rot=(4, 0, 0), orig=(0, 0, 15.5))
    add("pelvis", "gown_l", (-9.0, -6.2, 3.2), (9.0, 6.4, 9.0), u["p2"], {"down": u["gld"]}, rot=(6, 0, 0), orig=(0, 0, 8.5))
    add("pelvis", "sash_f", (-3.0, -5.8, 5.2), (3.0, -4.4, 24.4), u["gld"], {"north": u["broc"]}, rot=(-10, 0, 0), orig=(0, -5.0, 24.0))
    add("pelvis", "belt_gem", (-2.2, -6.2, 22.8), (2.2, -4.6, 26.6), u["cry"])
    # Sculpted Moon-Silver Corset Cuirass + 6-PANEL LUMINOUS BUTTERFLY-PETAL WINGS!
    add("torso", "bodice", (-5.8, -3.8, 25.6), (5.8, 4.0, 39.6), u["met"])
    add("torso", "chest_cry", (-2.2, -5.0, 32.0), (2.2, -3.4, 36.8), u["cry"])
    add("torso", "collar_hi", (-6.8, 1.8, 37.6), (6.8, 6.2, 46.8), u["gld"], {"north": u["cap"]}, rot=(18, 0, 0), orig=(0, 4.0, 39.0))
    for sgn in (-1.0, 1.0):
        # Colossal 3-Tier Luminous Butterfly-Petal Wings!
        add("torso", f"wg_u1_{int(sgn)}", (5.4 * sgn, 4.2, 33.0), (19.6 * sgn, 6.0, 46.8), u["cap"], {"north": u["broc"]}, rot=(12, -16 * sgn, 18 * sgn), orig=(5.4 * sgn, 5.0, 36.0))
        add("torso", f"wg_u2_{int(sgn)}", (17.8 * sgn, 5.6, 40.0), (28.6 * sgn, 7.2, 52.8), u["cry"], rot=(14, -22 * sgn, 24 * sgn), orig=(18.0 * sgn, 6.2, 42.0))
        add("torso", f"wg_lo_{int(sgn)}", (5.2 * sgn, 4.6, 17.6), (17.4 * sgn, 6.2, 33.4), u["p2"], {"north": u["gld"]}, rot=(10, -14 * sgn, -16 * sgn), orig=(5.2 * sgn, 5.2, 31.0))
        # Floating Orbiting Spirit-Crystal Lanterns!
        add("torso", f"orb_{int(sgn)}", (15.0 * sgn - 2.0, -5.0, 38.0), (15.0 * sgn + 2.0, -1.0, 43.2), u["cry"])
        add("torso", f"orb_r_{int(sgn)}", (15.0 * sgn - 2.4, -5.4, 40.0), (15.0 * sgn + 2.4, -0.6, 41.2), u["gld"])
    # 7-Point Moon-Silver Tiara + Blossom Crest
    add("head", "head", (-4.2, -4.4, 40.2), (4.2, 4.4, 48.8), u["met"], {"north": u["face"], "up": u["gld"]})
    add("head", "tiara_c", (-1.2, -5.6, 48.4), (1.2, -3.8, 56.4), u["cry"])
    for sgn in (-1.0, 1.0):
        add("head", f"tiara_s_{int(sgn)}", (3.6 * sgn - 0.9, -5.0, 48.0), (3.6 * sgn + 0.9, -3.2, 54.0), u["gld"], rot=(0, 18 * sgn, 0), orig=(3.6 * sgn, -4.1, 48.4))
        add("head", f"tiara_w_{int(sgn)}", (6.0 * sgn - 0.8, -3.4, 47.6), (6.0 * sgn + 0.8, 0.8, 53.6), u["cap"], rot=(-16, 28 * sgn, 0), orig=(6.0 * sgn, -1.4, 48.0))
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 9.0 * sgn
        add(bnm, f"sh_{bnm}", (ax - 3.0, -3.8, 35.0), (ax + 3.0, 3.8, 40.4), u["gld"], rot=(0, 22 * sgn, 0), orig=(ax, 0, 37.6))
        add(bnm, f"slv_{bnm}", (ax - 2.4, -2.8, 24.4), (ax + 2.4, 2.8, 36.0), u["broc"], rot=(12, 0, 0), orig=(ax, 0, 35.0))
    # Blooming Crescent Archdruid Moon-Staff in Right Hand!
    wx, wy, wz = -10.0, -5.0, 25.0
    add("weapon_r", "stf_p", (wx - 0.9, wy - 0.9, wz - 16.0), (wx + 0.9, wy + 0.9, wz + 28.0), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "stf_c1", (wx - 1.2, wy - 6.8, wz + 26.0), (wx + 1.2, wy + 6.8, wz + 29.2), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "stf_c2", (wx - 1.0, wy - 8.2, wz + 28.0), (wx + 1.0, wy - 4.8, wz + 38.0), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "stf_c3", (wx - 1.0, wy + 4.8, wz + 28.0), (wx + 1.0, wy + 8.2, wz + 38.0), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "stf_gem", (wx - 2.2, wy - 2.6, wz + 30.0), (wx + 2.2, wy + 2.6, wz + 37.0), u["cry"], rot=(14, 0, 0), orig=(wx, wy, wz))

    return _fin(sc, cid, "Mini Boss", "HUMANOID_MOB", arm, p, tex, _std_humanoid_clips())


# ==============================================================================
# #21 sylvaris_ancient_shellback — World-Shell Moss Leviathan (Shrine Tortoise V5 Mini Boss!)
# ==============================================================================
def build_ancient_shellback(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_ancient_shellback"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.66, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "AncientShellbackV5", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 12.0)), ("chest", "body", (0, -10.0, 12.0)),
        ("neck", "chest", (0, -16.0, 13.0)), ("head", "neck", (0, -21.5, 14.5)), ("jaw", "head", (0, -24.5, 11.5)),
        ("leg_fl", "chest", (11.5, -10.5, 10.0)), ("leg_fr", "chest", (-11.5, -10.5, 10.0)),
        ("leg_bl", "body", (11.0, 10.5, 10.0)), ("leg_br", "body", (-11.0, 10.5, 10.0)),
        ("tail_base", "body", (0, 16.5, 9.5)), ("tail_tip", "tail_base", (0, 23.0, 9.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"shb_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Colossal Multi-Tiered Armored Shell + Carved ELVEN SANCTUARY SHRINE & BLOOMING SPIRIT-TREE!
    add("body", "plastron", (-13.0, -14.5, 5.2), (13.0, 14.5, 10.4), u["ant"])
    add("body", "shell1", (-15.5, -16.8, 9.8), (15.5, 16.8, 18.6), u["p1"], {"up": u["p2"]})
    add("body", "shell_rim", (-16.4, -17.6, 10.4), (16.4, 17.6, 13.2), u["gld"])
    add("body", "shell2", (-13.0, -14.2, 18.0), (13.0, 14.2, 24.4), u["p2"], {"up": u["broc"]})
    add("body", "shrine_base", (-9.4, -10.4, 24.0), (9.4, 10.4, 27.2), u["met"], {"up": u["gld"]})
    # 4 Carved Moon-Silver Sanctuary Shrine Pillars + Glowing Spirit-Tree Centerpiece + Roof!
    for sx in (-7.4, 7.4):
        for sy in (-7.8, 7.8):
            add("body", f"pil_{int(sx)}_{int(sy)}", (sx - 1.3, sy - 1.3, 26.8), (sx + 1.3, sy + 1.3, 41.0), u["met"])
            add("body", f"pil_c_{int(sx)}_{int(sy)}", (sx - 1.7, sy - 1.7, 39.6), (sx + 1.7, sy + 1.7, 42.0), u["gld"])
    add("body", "shrine_roof1", (-10.8, -11.2, 41.2), (10.8, 11.2, 44.6), u["broc"], {"up": u["gld"]})
    add("body", "shrine_roof2", (-7.6, -8.0, 44.2), (7.6, 8.0, 48.2), u["p2"], {"up": u["cap"]})
    add("body", "shrine_spire", (-2.2, -2.2, 47.6), (2.2, 2.2, 55.4), u["cry"])
    add("body", "altar_cry", (-3.4, -3.4, 28.0), (3.4, 3.4, 39.2), u["cry"])
    # Horned Dragon-Tortoise Head + Gilded Armored Pillar Legs + Spiked Club Tail!
    add("neck", "neck", (-4.4, -19.8, 9.6), (4.4, -13.6, 16.8), u["p2"])
    add("head", "skull", (-5.4, -27.2, 10.0), (5.4, -18.4, 18.8), u["p2"], {"north": u["face"], "up": u["met"]})
    add("head", "helm_cr", (-2.0, -28.0, 18.2), (2.0, -19.2, 23.0), u["gld"])
    add("jaw", "jaw", (-4.4, -26.4, 7.8), (4.4, -19.2, 10.8), u["ant"], rot=(-12, 0, 0), orig=(0, -19.6, 10.4))
    for sgn in (-1.0, 1.0):
        add("head", f"horn_{int(sgn)}", (5.0 * sgn - 1.1, -21.2, 17.8), (5.0 * sgn + 1.1, -16.8, 24.4), u["ant"], rot=(-28, 22 * sgn, 0), orig=(5.0 * sgn, -19.0, 18.4))
    for sgn, bnm, fy in ((1, "leg_fl", -10.5), (-1, "leg_fr", -10.5), (1, "leg_bl", 10.5), (-1, "leg_br", 10.5)):
        cx = 11.8 * sgn
        add(bnm, f"u_{bnm}", (cx - 3.8, fy - 3.8, 2.8), (cx + 3.8, fy + 3.8, 11.4), u["p1"])
        add(bnm, f"gr_{bnm}", (cx - 4.2, fy - 4.2, 3.2), (cx + 4.2, fy + 4.2, 8.8), u["met"])
        add(bnm, f"ft_{bnm}", (cx - 4.2, fy - 4.8, 0.0), (cx + 4.2, fy + 4.2, 3.4), u["dk"])
        for ci, dx in enumerate((-2.4, 0.0, 2.4)):
            add(bnm, f"cl{ci}_{bnm}", (cx + dx - 0.6, fy - 6.6, 0.0), (cx + dx + 0.6, fy - 4.4, 2.4), u["ant"])
    add("tail_base", "t1", (-3.0, 15.8, 7.4), (3.0, 24.4, 12.2), u["p2"])
    add("tail_tip", "t_club", (-4.6, 23.2, 6.8), (4.6, 30.8, 13.4), u["gld"], {"up": u["cry"]})
    return _fin(sc, cid, "Mini Boss", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=14))


# ==============================================================================
# #23 sylvaris_ancient_forest_warden — V6 CENTAUR-TREANT WORLD GUARDIAN TITAN!
# 100% UNIQUE 4-LEGGED CENTAUROID FOREST DEITY (~4.8 - 5.4 blocks tall, ~150+ elems!)
# ==============================================================================
def build_centaur_forest_warden_v6(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_ancient_forest_warden"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.45, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "CentaurForestWardenV6", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 2.0, 26.0)),       # Centaur Quadruped Lower Body!
        ("torso", "pelvis", (0, -10.5, 33.0)),    # Towering Deity Upper Torso!
        ("head", "torso", (0, -10.5, 57.0)),
        ("arm_r", "torso", (-15.8, -10.5, 53.0)),
        ("weapon_r", "arm_r", (-17.5, -18.5, 32.0)),
        ("arm_l", "torso", (15.8, -10.5, 53.0)),
        ("shield_l", "arm_l", (19.5, -14.5, 34.0)),
        ("leg_r", "pelvis", (-8.8, -10.0, 24.0)), # Front-Right & Back-Right Centaur Legs
        ("leg_l", "pelvis", (8.8, -10.0, 24.0)),  # Front-Left & Back-Left Centaur Legs
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"cfw_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # 1. COLOSSAL CENTAUROID STAG-ELDERWOOD LOWER BODY + ROYAL SYLVAN CAPARISON + 4 PILLAR LEGS!
    add("pelvis", "cen_body", (-10.2, -16.5, 20.0), (10.2, 18.5, 34.5), u["p1"], {"up": u["broc"]})
    add("pelvis", "cen_chest_f", (-9.4, -20.0, 21.0), (9.4, -14.0, 33.5), u["met"], rot=(18, 0, 0), orig=(0, -17.0, 27.2))
    add("pelvis", "cen_crest_f", (-3.4, -21.2, 24.5), (3.4, -17.6, 30.8), u["cry"], rot=(18, 0, 0), orig=(0, -19.4, 27.6))
    add("pelvis", "cen_cap_top", (-11.4, -4.0, 31.5), (11.4, 17.5, 36.2), u["broc"], {"up": u["gld"]})
    add("pelvis", "cen_tail1", (-2.6, 17.5, 26.0), (2.6, 28.0, 31.0), u["p2"], rot=(24, 0, 0), orig=(0, 18.0, 28.5))
    add("pelvis", "cen_tail2", (-3.8, 25.5, 28.5), (3.8, 36.0, 33.5), u["cry"], rot=(34, 0, 0), orig=(0, 26.0, 31.0))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"cap_s_{int(sgn)}", (11.4 * sgn - 1.4, -3.5, 19.5), (11.4 * sgn + 1.4, 16.5, 33.0), u["broc"], rot=(0, 12 * sgn, 0), orig=(11.4 * sgn, 6.5, 32.0))
        add("pelvis", f"cap_f_{int(sgn)}", (12.2 * sgn - 1.2, -3.5, 17.8), (12.2 * sgn + 1.2, 16.5, 19.8), u["gld"], rot=(0, 12 * sgn, 0), orig=(11.4 * sgn, 6.5, 32.0))
        add("pelvis", f"flank_m_{int(sgn)}", (11.8 * sgn - 1.2, -1.0, 25.0), (11.8 * sgn + 1.2, 14.0, 32.0), u["met"], rot=(0, 16 * sgn, 0), orig=(11.8 * sgn, 6.5, 31.0))
        # 2 Colossal Legs per side (Front + Hind Centaur Legs = 4 Legs Total!)
        bnm = "leg_l" if sgn > 0 else "leg_r"
        for li, ly in enumerate((-11.5, 13.0)):
            lx = 8.8 * sgn
            add(bnm, f"u{li}_{bnm}", (lx - 3.6, ly - 3.8, 11.2), (lx + 3.6, ly + 3.8, 24.5), u["p1"])
            add(bnm, f"kn{li}_{bnm}", (lx - 4.0, ly - 5.2, 10.0), (lx + 4.0, ly - 1.4, 15.2), u["gld"], rot=(-10, 0, 0), orig=(lx, ly - 3.4, 12.6))
            add(bnm, f"gr{li}_{bnm}", (lx - 3.8, ly - 4.0, 3.0), (lx + 3.8, ly + 4.0, 12.2), u["met"])
            add(bnm, f"hf{li}_{bnm}", (lx - 4.2, ly - 5.8, 0.0), (lx + 4.2, ly + 4.4, 3.8), u["gld"])

    # 2. TOWERING DEITY-TREANT UPPER TORSO + VERDANT SEED RELIC HEART + 12-BRANCH LIVING HALO!
    ty = -10.5
    add("torso", "waist", (-9.4, ty - 6.0, 32.0), (9.4, ty + 6.0, 39.0), u["gld"])
    add("torso", "cuirass", (-11.8, ty - 7.2, 38.0), (11.8, ty + 7.6, 57.0), u["p1"], {"up": u["p2"]})
    add("torso", "ch_l", (2.6, ty - 9.8, 44.0), (12.2, ty - 4.8, 56.0), u["met"], rot=(-6, 0, 14), orig=(7.4, ty - 7.2, 50.0))
    add("torso", "ch_r", (-12.2, ty - 9.8, 44.0), (-2.6, ty - 4.8, 56.0), u["met"], rot=(-6, 0, -14), orig=(-7.4, ty - 7.2, 50.0))
    add("torso", "seed_ft", (-4.8, ty - 10.6, 53.0), (4.8, ty - 6.8, 55.0), u["gld"])
    add("torso", "seed_fb", (-4.8, ty - 10.6, 43.4), (4.8, ty - 6.8, 45.4), u["gld"])
    add("torso", "verdant_seed", (-3.4, ty - 9.8, 45.0), (3.4, ty - 7.0, 53.4), u["cry"])
    # 9-Branch Living World-Tree & Spirit-Crystal Halo rising to z = 86px (~5.4 blocks!)
    add("torso", "halo_hub", (-5.4, ty + 8.4, 57.5), (5.4, ty + 12.4, 66.0), u["gld"])
    add("torso", "halo_cry", (-2.8, ty + 8.0, 59.5), (2.8, ty + 12.8, 63.8), u["cry"])
    for ri, ang in enumerate((-72, -54, -36, -18, 0, 18, 36, 54, 72)):
        rlen = 24.0 if ri % 2 == 0 else 18.0
        rw = 1.6 if ri == 4 else (1.3 if ri % 2 == 0 else 1.0)
        add("torso", f"hbr_{ri}", (-rw, ty + 9.4, 61.5), (rw, ty + 11.8, 61.5 + rlen), u["cry"] if ri % 2 == 0 else u["gld"], rot=(0, ang, 0), orig=(0, ty + 10.6, 61.5))
        if ri in (1, 3, 5, 7):
            add("torso", f"hlf_{ri}", (-4.0, ty + 9.6, 73.5), (4.0, ty + 11.8, 76.4), u["p2"], rot=(0, ang, 0), orig=(0, ty + 10.6, 61.5))

    # 3. ANTLERED FOREST-DEITY CROWN-HELM!
    add("head", "helm", (-6.4, ty - 6.6, 57.2), (6.4, ty + 6.6, 70.4), u["p1"], {"north": u["face"], "up": u["p2"]})
    add("head", "crown", (-7.2, ty - 7.4, 67.6), (7.2, ty + 7.4, 70.8), u["gld"])
    add("head", "crown_c", (-1.5, ty - 8.2, 70.2), (1.5, ty - 5.6, 79.4), u["cry"])
    for sgn in (-1.0, 1.0):
        add("head", f"ant1_{int(sgn)}", (7.0 * sgn - 1.3, ty - 2.6, 67.0), (7.0 * sgn + 1.3, ty + 1.6, 76.8), u["ant"], rot=(-12, 32 * sgn, 0), orig=(7.0 * sgn, ty - 0.5, 67.6))
        add("head", f"ant2_{int(sgn)}", (12.4 * sgn - 1.0, ty - 0.6, 74.0), (12.4 * sgn + 1.0, ty + 3.2, 84.4), u["ant"], rot=(-18, 20 * sgn, 0), orig=(12.4 * sgn, ty + 1.3, 74.6))
        add("head", f"ant_cry_{int(sgn)}", (9.8 * sgn - 0.9, ty - 6.6, 72.4), (9.8 * sgn + 0.9, ty - 1.6, 80.4), u["cry"], rot=(22, 22 * sgn, 0), orig=(9.8 * sgn, ty - 2.2, 73.0))

    # 4. 4-TIER LIVING-CANOPY PAULDRONS + ARMS + COLOSSAL LIVING-ROOT CRESCENT STAFF & GREATLEAF SHIELD!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 16.0 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 5.6, ty - 7.0, 47.0), (ax + 5.6, ty + 7.0, 52.4), u["p2"], rot=(0, 14 * sgn, 0), orig=(ax, ty, 51.2))
        add(bnm, f"sh2_{bnm}", (ax - 5.4, ty - 6.6, 51.2), (ax + 5.4, ty + 6.6, 57.0), u["met"], rot=(0, 20 * sgn, 0), orig=(ax, ty, 54.4))
        add(bnm, f"sh3_{bnm}", (ax - 4.8, ty - 5.8, 55.8), (ax + 4.8, ty + 5.8, 61.2), u["gld"], rot=(0, 28 * sgn, 0), orig=(ax, ty, 58.0))
        add(bnm, f"sh_c_{bnm}", (ax + 3.6 * sgn - 1.2, ty - 2.0, 58.6), (ax + 3.6 * sgn + 1.2, ty + 2.0, 69.2), u["cry"], rot=(0, 32 * sgn, 0), orig=(ax + 3.6 * sgn, ty, 59.2))
        add(bnm, f"uarm_{bnm}", (ax - 3.8, ty - 3.8, 39.0), (ax + 3.8, ty + 3.8, 49.4), u["p1"])
        add(bnm, f"vam_{bnm}", (ax - 4.4, ty - 5.6, 27.0), (ax + 4.4, ty + 4.2, 39.6), u["met"], rot=(14, 0, 0), orig=(ax, ty - 0.8, 38.6))
        add(bnm, f"gnt_{bnm}", (ax - 4.2, ty - 8.6, 25.6), (ax + 4.2, ty - 1.0, 32.0), u["dk"], rot=(14, 0, 0), orig=(ax, ty - 4.8, 28.8))

    # Colossal Sylvan World-Tree Crescent Staff ("Sylphara's Bough") in Right Hand
    wx, wy, wz = -17.5, -18.5, 32.0
    add("weapon_r", "st_sh", (wx - 1.4, wy - 1.4, wz - 20.0), (wx + 1.4, wy + 1.4, wz + 42.0), u["lth"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_pom", (wx - 2.8, wy - 2.8, wz - 24.0), (wx + 2.8, wy + 2.8, wz - 19.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c1", (wx - 2.0, wy - 12.0, wz + 36.0), (wx + 2.0, wy + 12.0, wz + 41.5), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c2", (wx - 1.6, wy - 14.2, wz + 40.0), (wx + 1.6, wy - 8.4, wz + 56.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c3", (wx - 1.6, wy + 8.4, wz + 40.0), (wx + 1.6, wy + 14.2, wz + 56.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_orb", (wx - 3.8, wy - 4.2, wz + 44.0), (wx + 3.8, wy + 4.2, wz + 55.0), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))

    # Colossal Living-Leaf Sanctuary Shield in Left Hand
    sx, sy, sz = 20.5, -14.5, 34.0
    add("shield_l", "shd_c", (sx - 1.4, sy - 9.4, sz - 17.0), (sx + 1.4, sy + 9.4, sz + 19.0), u["p1"], {"east": u["broc"]}, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_rt", (sx - 1.8, sy - 10.4, sz + 17.4), (sx + 1.8, sy + 10.4, sz + 21.0), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_pk", (sx - 1.6, sy - 4.2, sz + 20.4), (sx + 1.6, sy + 4.2, sz + 25.4), u["cry"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_boss", (sx + 1.6, sy - 4.4, sz - 4.4), (sx + 4.2, sy + 4.4, sz + 4.8), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_cry", (sx + 3.4, sy - 2.4, sz - 2.4), (sx + 5.4, sy + 2.4, sz + 2.8), u["cry"], rot=(8, 6, 0), orig=(sx, sy, sz))

    return _fin(sc, cid, "World Guardian", "CENTAUR_TITAN", arm, p, tex, _std_humanoid_clips())


def main() -> None:
    manifest = []
    for fn in (
        build_heartwood_hydra,
        build_archdruid_queen,
        build_ancient_shellback,
        build_verdant_stag_lord,
        build_centaur_forest_warden_v6,
    ):
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_W2_UNIQUE_BOSS {info['mob_id']:32s} tier={info['tier']:14s} cuboids={info['cuboids']}", flush=True)
    (MOB_ROOT / "manifests" / "world_02_bosses_manifest.json").write_text(json.dumps({"bosses": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
