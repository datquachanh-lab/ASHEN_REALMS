"""
ASHEN REALMS: THE ETERNAL TOWER - World 07 (AETHERION — Divine Astral Fantasy)
V16 SCULPTED CELESTIAL MODELS — ALL 6 Elite Mobs (#13-#18):
  - #13 Valkyrie Dawn-Justicar (Wide Feathered Wings, Light-Lance & Sun-Shield)
  - #14 Shattered Eclipse-Seraph (4 Asymmetric Wings — 2 Ivory + 2 Void-Violet & Eclipse Greatsword)
  - #15 Celestial Star-Pegasus (Winged Astral Unicorn-Pegasus with Giant Feathered Wings)
  - #16 Zodiac Scale-Arbiter (4-Armed Floating Cosmic Judge Holding Giant Golden Scales of Light)
  - #17 Aurelian Sun-Templar (Heavy Ivory-Gold Armored Paladin with 4 Wing-Blades & Solar Greathammer)
  - #18 Astral Star-Whale Hatchling (Majestic Floating Cosmic Whale with Golden Crown & Swept Fins)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import bpy

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
W1_SCRIPTS = MOB_ROOT.parent / "world_01_valthera" / "scripts"
sys.path.insert(0, str(W1_SCRIPTS))
sys.path.insert(0, str(SCRIPT_DIR))

from build_valthera_mob_pilots import clear_scene, create_armature, make_atlas_material  # noqa: E402
from build_aetherion_normal_v16 import _adder, _fin_w7, _u  # noqa: E402
from aetherion_sculpt_kit import (  # noqa: E402
    add_angel_wing,
    add_armillary_halo,
    add_celestial_torso,
    add_crystal_spire,
    add_curved_horn,
    add_digitigrade_leg,
    add_divine_helm,
    add_tapered_chain,
)


# #13 Valkyrie Dawn-Justicar — Winged Celestial Valkyrie with Giant Feathered Wings, Radiant Lance & Sun-Shield!
def build_13_valkyrie_justicar(sc):
    cid = "aetherion_valkyrie_justicar"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.30, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "ValkyrieJusticar", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 18.0)), ("torso", "pelvis", (0, 0, 28.0)),
        ("head", "torso", (0, 0, 40.0)), ("arm_r", "torso", (-9.0, 0, 35.0)),
        ("weapon_r", "arm_r", (-11.0, -7.0, 23.0)), ("arm_l", "torso", (9.0, 0, 35.0)),
        ("wing_r", "torso", (-5.5, 4.5, 34.0)), ("wing_l", "torso", (5.5, 4.5, 34.0)),
        ("leg_r", "pelvis", (-4.2, 0, 18.0)), ("leg_l", "pelvis", (4.2, 0, 18.0)),
    ])
    p, add = _adder(sc, arm, mat, "vj")
    add("pelvis", "plv", (-6.2, -4.2, 15.8), (6.2, 4.2, 21.0), u["gld"])
    add("pelvis", "sk", (-5.4, -4.8, 5.5), (5.4, -3.4, 17.0), u["p2"])
    add_celestial_torso(add, "torso", "tr", (0, 0, 29.5), 7.2, 4.6, 8.6, u, cape=True)
    add_divine_helm(add, "head", "hd", (0, 0, 41.5), 1.15, u, rays=5)
    add_armillary_halo(add, "head", "hl", (0, 4.5, 43.0), 9.5, 1.1, u, n_seg=8, tilt_x=12)
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pld{int(sgn)}", (6.8 * sgn, -5.0, 32.5), (13.2 * sgn, 5.0, 39.2), u["gld"], rot=(0, 24 * sgn, 0), orig=(8.2 * sgn, 0, 35.5))
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(9.6 * sgn, 0, 34.5, 2.2), (11.2 * sgn, -7.0, 24.5, 1.8)], u, spine_fins=False, tip_style="none")
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (5.5 * sgn, 4.5, 34.5), sgn, 38.0, u)
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"lg{int(sgn)}", (4.4 * sgn - 2.5, -2.8, 0.0), (4.4 * sgn + 2.5, 2.8, 17.5), u["p1"])
        add(lb, f"kn{int(sgn)}", (4.4 * sgn - 2.6, -3.4, 8.0), (4.4 * sgn + 2.6, -1.8, 12.2), u["gld"])
    # Couched Radiant Valkyrie Lance + Round Sunburst Shield!
    add("weapon_r", "shf", (-12.0, -34.0, 22.5), (-10.2, 8.0, 24.5), u["gld"])
    add_crystal_spire(add, "weapon_r", "tip", (-11.1, -33.5, 23.5), 18.0, 2.2, u["cry"], rot=(-90, 0, 0))
    add("arm_l", "sh1", (11.5, -14.5, 16.0), (13.8, -1.5, 32.0), u["p1"])
    add_armillary_halo(add, "arm_l", "sh2", (14.2, -8.0, 24.0), 7.5, 1.0, u, n_seg=8, tilt_y=90)
    return _fin_w7(sc, cid, "Elite", "Valkyrie-Justicar", arm, p, tex)


# #14 Shattered Eclipse-Seraph — 4-Winged Fallen Seraph (2 Ivory + 2 Void-Violet) with Broken Halo & Eclipse Greatsword!
def build_14_fallen_seraph(sc):
    cid = "aetherion_fallen_seraph"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.48)
    u = _u()
    arm = create_armature(sc, "EclipseSeraph", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 28.0)),
        ("head", "torso", (0, 0, 41.0)), ("arm_r", "torso", (-9.5, 0, 35.5)),
        ("weapon_r", "arm_r", (-11.5, -8.0, 24.0)), ("arm_l", "torso", (9.5, 0, 35.5)),
        ("wing_r", "torso", (-5.5, 4.5, 35.0)), ("wing_l", "torso", (5.5, 4.5, 35.0)),
    ])
    p, add = _adder(sc, arm, mat, "fs")
    add_celestial_torso(add, "torso", "tr", (0, 0, 29.5), 7.4, 4.8, 8.8, u, cape=True)
    add_crystal_spire(add, "torso", "rb", (0, 0, 20.5), -17.5, 5.2, u["p1"])
    add_divine_helm(add, "head", "hd", (0, 0, 42.0), 1.15, u, rays=4)
    add_armillary_halo(add, "head", "hl", (0, 4.0, 44.5), 10.5, 1.2, u, n_seg=6, tilt_x=22, tilt_y=15)
    # 4 GRAND ASYMMETRIC WINGS (Upper Pair + Lower Pair!)
    add_angel_wing(add, "wing_l", "wlu", (5.5, 4.5, 36.5), 1.0, 38.0, u, tilt_z=18, feather_uv=u["p2"], accent_uv=u["gld"])
    add_angel_wing(add, "wing_l", "wll", (5.2, 5.5, 29.5), 1.0, 30.0, u, tilt_z=-18, feather_uv=u["broc"], accent_uv=u["cry"])
    add_angel_wing(add, "wing_r", "wru", (-5.5, 4.5, 36.5), -1.0, 38.0, u, tilt_z=18, feather_uv=u["broc"], accent_uv=u["dk"])
    add_angel_wing(add, "wing_r", "wrl", (-5.2, 5.5, 29.5), -1.0, 30.0, u, tilt_z=-18, feather_uv=u["p2"], accent_uv=u["gld"])
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(9.2 * sgn, 0, 35.0, 2.3), (11.5 * sgn, -8.5, 24.5, 1.9)], u, spine_fins=False, tip_style="none")
    add_crystal_spire(add, "weapon_r", "sw", (-11.5, -9.0, 24.5), 32.0, 2.4, u["cry"], rot=(-78, 0, 0))
    return _fin_w7(sc, cid, "Elite", "Fallen-Seraph", arm, p, tex)


# #15 Celestial Star-Pegasus — Winged Astral Unicorn-Steed with Giant Feathered Wings & Crystalline Mane!
def build_15_astral_pegasus(sc):
    cid = "aetherion_astral_pegasus"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "AstralPegasus", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 22.0)),
        ("head", "torso", (0, -16.0, 36.0)), ("wing_r", "torso", (-7.0, -3.0, 26.0)),
        ("wing_l", "torso", (7.0, -3.0, 26.0)), ("tail", "torso", (0, 14.5, 22.0)),
        ("leg_fr", "root", (-5.8, -10.0, 19.0)), ("leg_fl", "root", (5.8, -10.0, 19.0)),
        ("leg_br", "root", (-5.4, 11.0, 19.0)), ("leg_bl", "root", (5.4, 11.0, 19.0)),
    ])
    p, add = _adder(sc, arm, mat, "ap")
    add("torso", "tr", (-6.8, -13.5, 17.0), (6.8, 14.5, 27.2), u["p1"])
    add("torso", "ch", (-7.4, -14.5, 18.5), (7.4, -4.0, 28.5), u["gld"])
    add_tapered_chain(add, "torso", "nk", [(0, -12.0, 25.0, 4.4), (0, -14.5, 31.0, 3.8), (0, -16.5, 36.0, 3.4)], u, spine_fins=True, tip_style="none")
    add("head", "hd", (-3.8, -23.5, 33.5), (3.8, -15.0, 40.5), u["p1"], {"north": u["face"]})
    add("head", "sn", (-2.6, -28.5, 34.0), (2.6, -22.8, 38.2), u["p1"])
    # Radiant Unicorn Starlight Horn!
    add_crystal_spire(add, "head", "uh", (0, -24.5, 39.5), 14.0, 1.35, u["cry"], rot=(-42, 0, 0))
    for sgn in (-1.0, 1.0):
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (7.0 * sgn, -3.0, 26.5), sgn, 44.0, u)
    for bn, sgn, ly, hd in (("leg_fr", -1.0, -10.0, False), ("leg_fl", 1.0, -10.0, False), ("leg_br", -1.0, 11.0, True), ("leg_bl", 1.0, 11.0, True)):
        add_digitigrade_leg(add, bn, bn, ((5.8 if not hd else 5.4) * sgn, ly, 19.5), sgn, 19.5, 2.2, u, hind=hd)
    add_tapered_chain(add, "tail", "tl", [(0, 14.0, 23.0, 2.8), (0, 22.0, 19.0, 2.2), (0, 30.0, 18.5, 1.5)], u, spine_fins=False, tip_style="blade")
    return _fin_w7(sc, cid, "Elite", "Star-Pegasus", arm, p, tex)


# #16 Zodiac Scale-Arbiter — Floating 4-Armed Cosmic Judge Holding Giant Golden Scales of Starlight!
def build_16_zodiac_arbiter(sc):
    cid = "aetherion_zodiac_arbiter"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.58)
    u = _u()
    arm = create_armature(sc, "ZodiacArbiter", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 28.0)),
        ("head", "torso", (0, 0, 41.0)), ("arm_r", "torso", (-10.0, 0, 34.0)),
        ("arm_l", "torso", (10.0, 0, 34.0)),
    ])
    p, add = _adder(sc, arm, mat, "za")
    add_celestial_torso(add, "torso", "tr", (0, 0, 29.5), 7.2, 4.8, 8.8, u, cape=True)
    add_crystal_spire(add, "torso", "lo", (0, 0, 20.5), -18.0, 5.2, u["p2"])
    add_divine_helm(add, "head", "hd", (0, 0, 42.0), 1.18, u, rays=7)
    # Giant Double Zodiac Ring Halo behind back!
    add_armillary_halo(add, "torso", "z1", (0, 6.5, 34.0), 18.0, 1.6, u, n_seg=12, tilt_x=0, tilt_y=0)
    add_armillary_halo(add, "torso", "z2", (0, 8.5, 34.0), 23.5, 1.3, u, n_seg=12, tilt_x=16, tilt_y=0)
    # Crossbeam & Twin Giant Hanging Celestial Scales held by 2 arms!
    add("torso", "bm", (-24.0, -9.5, 31.5), (24.0, -7.5, 33.5), u["gld"])
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(8.5 * sgn, 0, 35.0, 2.2), (16.5 * sgn, -8.0, 32.5, 1.8)], u, spine_fins=False, tip_style="none")
        # Hanging scale dish + radiant starlight orb!
        add(ab, f"ch{int(sgn)}", (23.2 * sgn - 0.6, -9.0, 19.5), (23.2 * sgn + 0.6, -8.0, 32.5), u["gld"])
        add(ab, f"ds{int(sgn)}", (23.2 * sgn - 5.5, -14.0, 17.5), (23.2 * sgn + 5.5, -3.0, 19.8), u["gld"])
        add(ab, f"ob{int(sgn)}", (23.2 * sgn - 3.2, -11.7, 20.0), (23.2 * sgn + 3.2, -5.3, 26.4), u["cry"] if sgn > 0 else u["cap"], rot=(45, 45, 0), orig=(23.2 * sgn, -8.5, 23.2))
    return _fin_w7(sc, cid, "Elite", "Zodiac-Arbiter", arm, p, tex)


# #17 Aurelian Sun-Templar — Colossal Ivory-Gold Paladin with 4 Wing-Blades & 2-Handed Solar Greathammer!
def build_17_radiant_paladin(sc):
    cid = "aetherion_radiant_paladin"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.30, metallic=0.60)
    u = _u()
    arm = create_armature(sc, "SunTemplar", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 20.0)), ("torso", "pelvis", (0, 0, 32.0)),
        ("head", "torso", (0, 0, 46.0)), ("arm_r", "torso", (-12.0, 0, 40.0)),
        ("weapon_r", "arm_r", (-13.5, -8.0, 25.0)), ("arm_l", "torso", (12.0, 0, 40.0)),
        ("wing_r", "torso", (-7.0, 5.5, 38.0)), ("wing_l", "torso", (7.0, 5.5, 38.0)),
        ("leg_r", "pelvis", (-5.5, 0, 20.0)), ("leg_l", "pelvis", (5.5, 0, 20.0)),
    ])
    p, add = _adder(sc, arm, mat, "rp")
    add("pelvis", "plv", (-8.2, -5.4, 17.5), (8.2, 5.4, 24.0), u["gld"])
    add_celestial_torso(add, "torso", "tr", (0, 0, 34.0), 9.8, 6.2, 10.6, u, cape=True)
    add_divine_helm(add, "head", "hd", (0, 0, 47.5), 1.30, u, rays=5)
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pld{int(sgn)}", (9.2 * sgn, -6.5, 36.5), (17.5 * sgn, 6.5, 45.0), u["gld"], rot=(0, 24 * sgn, 0), orig=(10.8 * sgn, 0, 40.5))
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(12.8 * sgn, 0, 39.0, 3.0), (14.2 * sgn, -8.0, 25.5, 2.6)], u, spine_fins=False, tip_style="none")
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (7.0 * sgn, 5.5, 39.0), sgn, 34.0, u, feather_uv=u["cry"], accent_uv=u["gld"])
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"lg{int(sgn)}", (5.6 * sgn - 3.4, -3.8, 0.0), (5.6 * sgn + 3.4, 3.8, 19.5), u["p1"])
        add(lb, f"kn{int(sgn)}", (5.6 * sgn - 3.6, -4.6, 8.5), (5.6 * sgn + 3.6, -2.4, 14.5), u["gld"])
    # Giant Solar War-Maul held forward!
    add("weapon_r", "shf", (-15.0, -9.5, 6.0), (-12.8, -7.3, 52.0), u["gld"], rot=(-16, 0, 0), orig=(-13.9, -8.4, 26.0))
    add("weapon_r", "hm1", (-19.5, -19.5, 46.0), (-8.5, -3.5, 58.0), u["p1"], rot=(-16, 0, 0), orig=(-13.9, -8.4, 26.0))
    add("weapon_r", "hm2", (-17.5, -21.5, 48.0), (-10.5, -1.5, 56.0), u["cry"], rot=(-16, 0, 0), orig=(-13.9, -8.4, 26.0))
    return _fin_w7(sc, cid, "Elite", "Sun-Templar", arm, p, tex)


# #18 Astral Star-Whale Hatchling — Graceful Floating Cosmic Whale with Golden Crown-Armor & Swept Starlight Fins!
def build_18_star_leviathan(sc):
    cid = "aetherion_star_leviathan"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.42)
    u = _u()
    arm = create_armature(sc, "AstralStarWhale", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 26.0)),
        ("head", "torso", (0, -16.0, 26.5)), ("wing_r", "torso", (-8.5, -4.0, 24.0)),
        ("wing_l", "torso", (8.5, -4.0, 24.0)), ("tail", "torso", (0, 16.0, 25.5)),
    ])
    p, add = _adder(sc, arm, mat, "sw")
    # Smoothly tapered cosmic whale body + golden crest crown!
    add_tapered_chain(add, "torso", "bd", [
        (0, -18.0, 26.5, 8.2), (0, -8.0, 26.8, 9.2), (0, 4.0, 26.2, 7.6), (0, 15.0, 25.5, 5.4)
    ], u, spine_fins=True, tip_style="none")
    add("head", "hd", (-7.6, -26.0, 20.5), (7.6, -15.0, 32.5), u["p1"], {"north": u["face"]})
    add("head", "cr", (-6.2, -25.0, 31.8), (6.2, -13.0, 35.0), u["gld"])
    add_armillary_halo(add, "torso", "hl", (0, -4.0, 26.5), 14.5, 1.3, u, n_seg=10, tilt_x=90)
    for sgn in (-1.0, 1.0):
        wb = "wing_l" if sgn > 0 else "wing_r"
        add(wb, f"f1_{int(sgn)}", (8.0 * sgn, -10.0, 22.5), (24.0 * sgn, -1.0, 25.0), u["p2"], rot=(0, 14 * sgn, -16 * sgn), orig=(8.5 * sgn, -4.0, 24.0))
        add(wb, f"f2_{int(sgn)}", (22.0 * sgn, -6.0, 20.5), (34.0 * sgn, 1.0, 22.8), u["cry"], rot=(0, 18 * sgn, -22 * sgn), orig=(22.5 * sgn, -2.5, 21.5))
    add_tapered_chain(add, "tail", "tl", [(0, 14.0, 25.5, 5.0), (0, 24.5, 25.0, 3.4), (0, 34.0, 26.0, 2.0)], u, spine_fins=False, tip_style="spade")
    return _fin_w7(sc, cid, "Elite", "Astral-Whale", arm, p, tex)


def build_all_elite() -> list[dict[str, Any]]:
    builders = [
        build_13_valkyrie_justicar, build_14_fallen_seraph, build_15_astral_pegasus,
        build_16_zodiac_arbiter, build_17_radiant_paladin, build_18_star_leviathan,
    ]
    res = []
    for fn in builders:
        clear_scene()
        info = fn(bpy.context.scene)
        res.append(info)
        print(f"W7 ELITE OK: {info['mob_id']} ({info['cuboids']} cuboids)")
    return res
