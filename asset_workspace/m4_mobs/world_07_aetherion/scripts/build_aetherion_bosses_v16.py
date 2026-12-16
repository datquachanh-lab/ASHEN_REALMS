"""
ASHEN REALMS: THE ETERNAL TOWER - World 07 (AETHERION — Divine Astral Fantasy)
V16 SCULPTED CELESTIAL BOSSES — ALL 4 Mini Bosses (#19-#22) + FINAL WORLD GUARDIAN (#23):
  - #19 SOLARIS, ETERNAL SUN-PHOENIX (16+ blk Wingspan Sun-Phoenix with 5 Flowing Ribbon Tails!)
  - #20 LUCIFERION, THE SHATTERED ARCHANGEL (6-Winged Asymmetric Fallen Archangel with Twin Eclipse Greatswords!)
  - #21 CHRONOS, THE CELESTIAL ORRERY-TITAN (Colossal Astral Deity Nested Inside 3 Giant Armillary Spheres!)
  - #22 AURELIA, WINGED ASTRAL-SPHINX (Monumental 4-Legged Marble-Gold Winged Sphinx Guardian!)
  - #23 AETHERION, THE CELESTIAL SOVEREIGN (Colossal 21+ blk Tall, 42+ blk 6-Winged Seraphim Final Boss!)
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


# #19 MINI BOSS: SOLARIS, ETERNAL SUN-PHOENIX (~16+ blk Wingspan Majestic Solar Phoenix with 5 Flowing Tails!)
def build_19_solaris_phoenix(sc):
    cid = "aetherion_solaris_phoenix"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.48)
    u = _u()
    arm = create_armature(sc, "SolarisPhoenix", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 44.0)),
        ("head", "torso", (0, -24.0, 62.0)), ("wing_r", "torso", (-10.0, -4.0, 48.0)),
        ("wing_l", "torso", (10.0, -4.0, 48.0)), ("tail", "torso", (0, 20.0, 38.0)),
        ("leg_r", "root", (-7.5, 2.0, 26.0)), ("leg_l", "root", (7.5, 2.0, 26.0)),
    ])
    p, add = _adder(sc, arm, mat, "sp")
    add("torso", "tr", (-10.5, -17.0, 34.0), (10.5, 19.0, 52.0), u["p1"], rot=(-16, 0, 0), orig=(0, 0, 43.0))
    add("torso", "ch", (-8.5, -19.5, 36.0), (8.5, -4.0, 49.0), u["gld"], rot=(-16, 0, 0), orig=(0, 0, 43.0))
    add_tapered_chain(add, "torso", "nk", [(0, -14.0, 48.0, 5.6), (0, -19.5, 55.0, 4.8), (0, -24.0, 61.5, 4.2)], u, spine_fins=True, tip_style="none")
    add("head", "hd", (-5.5, -33.0, 57.5), (5.5, -22.5, 67.5), u["p1"], {"north": u["face"]})
    add("head", "bk", (-2.6, -40.5, 58.8), (2.6, -32.0, 63.8), u["gld"])
    for ci in range(5):
        ang = -32 + ci * 16
        add_crystal_spire(add, "head", f"cr{ci}", (0, -28.0 + ci * 2.2, 66.5), 14.5 - abs(ci - 2) * 1.8, 1.4, u["cap"] if ci % 2 == 0 else u["cry"], rot=(24 + ci * 8, 0, ang * 0.4))
    add_armillary_halo(add, "torso", "hl", (0, -12.0, 62.0), 15.0, 1.5, u, n_seg=10, tilt_x=18)
    for sgn in (-1.0, 1.0):
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (9.5 * sgn, -4.0, 48.5), sgn, 108.0, u, feather_uv=u["broc"], accent_uv=u["cap"])
        add_digitigrade_leg(add, "leg_l" if sgn > 0 else "leg_r", f"l{int(sgn)}", (7.5 * sgn, 2.0, 26.0), sgn, 26.0, 3.0, u, hind=True)
    # 5 Flowing Phoenix Ribbon-Plumes sweeping gracefully behind!
    for ti in (-2, -1, 0, 1, 2):
        add_tapered_chain(add, "tail", f"pl{ti}", [
            (ti * 4.5, 18.0, 38.0, 2.4), (ti * 10.5, 38.0, 33.0 + abs(ti) * 2.5, 1.8),
            (ti * 15.0, 60.0, 38.0 - abs(ti) * 3.0, 1.3), (ti * 18.5, 80.0, 46.0, 0.9)
        ], u, spine_fins=False, tip_style="spade")
    return _fin_w7(sc, cid, "Mini Boss", "Sun-Phoenix", arm, p, tex)


# #20 MINI BOSS: LUCIFERION, THE SHATTERED ARCHANGEL — 6-Winged Asymmetric Fallen Archangel with Twin Eclipse Greatswords!
def build_20_fallen_archangel(sc):
    cid = "aetherion_fallen_archangel"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.30, metallic=0.55)
    u = _u()
    arm = create_armature(sc, "LuciferionArchangel", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 32.0)), ("torso", "pelvis", (0, 0, 52.0)),
        ("head", "torso", (0, 0, 74.0)), ("arm_r", "torso", (-16.0, 0, 65.0)),
        ("weapon_r", "arm_r", (-19.0, -14.0, 46.0)), ("arm_l", "torso", (16.0, 0, 65.0)),
        ("wing_r", "torso", (-9.0, 7.5, 62.0)), ("wing_l", "torso", (9.0, 7.5, 62.0)),
        ("leg_r", "pelvis", (-7.5, 0, 32.0)), ("leg_l", "pelvis", (7.5, 0, 32.0)),
    ])
    p, add = _adder(sc, arm, mat, "la")
    add("pelvis", "plv", (-11.0, -7.2, 28.0), (11.0, 7.2, 37.0), u["gld"])
    add_celestial_torso(add, "torso", "tr", (0, 0, 54.0), 13.0, 8.2, 14.5, u, cape=True)
    add_divine_helm(add, "head", "hd", (0, 0, 76.5), 1.85, u, rays=6)
    add_armillary_halo(add, "head", "hl", (0, 7.5, 81.0), 17.5, 1.8, u, n_seg=8, tilt_x=18, tilt_y=20)
    # SIX ASYMMETRIC SERAPHIM WINGS (3 Pure White-Gold Left + 3 Shattered Void-Violet Right!)
    for tier_i, (dz, tz, sp) in enumerate(((12.0, 22.0, 88.0), (0.0, 0.0, 76.0), (-12.0, -24.0, 62.0))):
        add_angel_wing(add, "wing_l", f"wl{tier_i}", (9.5, 7.5, 60.0 + dz), 1.0, sp, u, tilt_z=tz, feather_uv=u["p2"], accent_uv=u["gld"])
        add_angel_wing(add, "wing_r", f"wr{tier_i}", (-9.5, 7.5, 60.0 + dz), -1.0, sp, u, tilt_z=tz, feather_uv=u["broc"], accent_uv=u["dk"])
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pld{int(sgn)}", (12.0 * sgn, -8.5, 58.0), (23.0 * sgn, 8.5, 70.0), u["gld"], rot=(0, 24 * sgn, 0), orig=(14.0 * sgn, 0, 64.0))
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(16.5 * sgn, 0, 64.0, 4.0), (19.5 * sgn, -14.0, 46.0, 3.2)], u, spine_fins=False, tip_style="none")
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"lg{int(sgn)}", (7.6 * sgn - 4.4, -4.8, 0.0), (7.6 * sgn + 4.4, 4.8, 31.0), u["p1"])
        add(lb, f"kn{int(sgn)}", (7.6 * sgn - 4.6, -5.8, 13.0), (7.6 * sgn + 4.6, -2.8, 20.5), u["gld"])
    # Twin Colossal Eclipse & Lunar Greatswords thrusting forward!
    add_crystal_spire(add, "weapon_r", "swr", (-19.5, -14.5, 46.0), 54.0, 3.6, u["cry"], rot=(-82, 0, 0))
    add_crystal_spire(add, "arm_l", "swl", (19.5, -14.5, 46.0), 54.0, 3.6, u["cap"], rot=(-82, 0, 0))
    return _fin_w7(sc, cid, "Mini Boss", "Fallen-Archangel", arm, p, tex)


# #21 MINI BOSS: CHRONOS, THE CELESTIAL ORRERY-TITAN — Cosmic Deity Suspended Inside 3 Giant Tilted Armillary Spheres!
def build_21_cosmic_orrery(sc):
    cid = "aetherion_cosmic_orrery"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.22, metallic=0.68)
    u = _u()
    arm = create_armature(sc, "ChronosOrreryTitan", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 56.0)),
        ("head", "torso", (0, 0, 82.0)), ("arm_r", "torso", (-18.0, 0, 68.0)),
        ("weapon_r", "arm_r", (-22.0, -14.0, 52.0)), ("arm_l", "torso", (18.0, 0, 68.0)),
    ])
    p, add = _adder(sc, arm, mat, "co")
    # Towering Celestial Torso floating inside 3 Monumental Armillary Rings!
    add_celestial_torso(add, "torso", "tr", (0, 0, 60.0), 14.5, 9.5, 16.5, u, cape=False)
    add_crystal_spire(add, "torso", "lo", (0, 0, 44.0), -36.0, 10.5, u["p2"])
    add_divine_helm(add, "head", "hd", (0, 0, 84.5), 2.1, u, rays=7)
    # 3 Colossal Intersecting Golden Armillary Spheres (~7.5 blk diameter!)
    add_armillary_halo(add, "torso", "ar1", (0, 0, 58.0), 34.0, 3.0, u, n_seg=14, tilt_x=18, tilt_y=12)
    add_armillary_halo(add, "torso", "ar2", (0, 0, 58.0), 44.0, 2.8, u, n_seg=16, tilt_x=-38, tilt_y=42)
    add_armillary_halo(add, "torso", "ar3", (0, 0, 58.0), 54.0, 2.6, u, n_seg=18, tilt_x=64, tilt_y=-32)
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(15.5 * sgn, 0, 70.0, 4.4), (22.0 * sgn, -12.0, 54.0, 3.6)], u, spine_fins=False, tip_style="none")
    # Giant Chronos Astrolabe Staff in Right Hand + Floating Sun-Orb in Left Hand!
    add("weapon_r", "shf", (-24.5, -14.5, 14.0), (-20.0, -10.0, 102.0), u["gld"])
    add_armillary_halo(add, "weapon_r", "st_r", (-22.2, -12.2, 106.0), 11.0, 1.8, u, n_seg=10, tilt_x=0, tilt_y=0)
    add("arm_l", "sun", (22.0 - 6.5, -18.5, 52.0), (22.0 + 6.5, -5.5, 65.0), u["cap"], rot=(45, 45, 0), orig=(22.0, -12.0, 58.5))
    return _fin_w7(sc, cid, "Mini Boss", "Orrery-Titan", arm, p, tex)


# #22 MINI BOSS: AURELIA, WINGED ASTRAL-SPHINX — Colossal 4-Legged Marble-Gold Winged Sphinx with Sun-Crown!
def build_22_astral_sphinx(sc):
    cid = "aetherion_astral_sphinx"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.30, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "AureliaSphinx", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 32.0)),
        ("head", "torso", (0, -26.0, 54.0)), ("wing_r", "torso", (-14.0, -6.0, 42.0)),
        ("wing_l", "torso", (14.0, -6.0, 42.0)), ("tail", "torso", (0, 26.0, 30.0)),
        ("leg_fr", "root", (-14.0, -16.0, 26.0)), ("leg_fl", "root", (14.0, -16.0, 26.0)),
        ("leg_br", "root", (-13.0, 18.0, 26.0)), ("leg_bl", "root", (13.0, 18.0, 26.0)),
    ])
    p, add = _adder(sc, arm, mat, "sx")
    add("torso", "tr", (-14.5, -22.0, 22.0), (14.5, 25.0, 43.0), u["p1"])
    add("torso", "ch", (-16.0, -25.0, 26.0), (16.0, -6.0, 47.0), u["gld"])
    add("torso", "mn", (-17.5, -28.0, 36.0), (17.5, -14.0, 58.0), u["p2"])
    add_divine_helm(add, "head", "hd", (0, -26.5, 57.5), 2.35, u, rays=7)
    add_armillary_halo(add, "head", "hl", (0, -18.0, 62.0), 19.5, 1.8, u, n_seg=10, tilt_x=14)
    for sgn in (-1.0, 1.0):
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (14.0 * sgn, -6.0, 43.0), sgn, 102.0, u)
    for bn, sgn, ly, hd in (("leg_fr", -1.0, -16.0, False), ("leg_fl", 1.0, -16.0, False), ("leg_br", -1.0, 18.0, True), ("leg_bl", 1.0, 18.0, True)):
        add_digitigrade_leg(add, bn, bn, ((14.0 if not hd else 13.0) * sgn, ly, 26.5), sgn, 26.5, 4.6, u, hind=hd)
    add_tapered_chain(add, "tail", "tl", [(0, 24.0, 30.0, 4.5), (0, 42.0, 26.0, 3.2), (0, 58.0, 34.0, 2.2)], u, spine_fins=False, tip_style="spade")
    return _fin_w7(sc, cid, "Mini Boss", "Astral-Sphinx", arm, p, tex)


# #23 WORLD GUARDIAN (FINAL BOSS): AETHERION, THE CELESTIAL SOVEREIGN — COLOSSAL 6-WINGED SERAPHIM DEITY (~21 blk TALL, ~44 blk WINGSPAN!)
def build_23_celestial_sentinel(sc):
    cid = "aetherion_celestial_sentinel"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.22, metallic=0.65)
    u = _u()
    S = 1.65  # Colossal Final Boss scale (~21 blk tall, ~44 blk 6-wing span, 11x Player height!)
    arm = create_armature(sc, "AetherionSovereignV16", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 62.0 * S)), ("torso", "pelvis", (0, 0, 102.0 * S)),
        ("head", "torso", (0, 0, 148.0 * S)), ("arm_r", "torso", (-32.0 * S, 0, 130.0 * S)),
        ("weapon_r", "arm_r", (-38.0 * S, -24.0 * S, 92.0 * S)), ("arm_l", "torso", (32.0 * S, 0, 130.0 * S)),
        ("wing_r", "torso", (-18.0 * S, 14.0 * S, 126.0 * S)), ("wing_l", "torso", (18.0 * S, 14.0 * S, 126.0 * S)),
        ("leg_r", "pelvis", (-15.0 * S, 0, 62.0 * S)), ("leg_l", "pelvis", (15.0 * S, 0, 62.0 * S)),
    ])
    p, add = _adder(sc, arm, mat, "ae")

    # 1. COLOSSAL IMPERIAL SERAPHIM ARMOR TORSO + BLAZING ASTRAL CORE + FLOWING NEBULA CAPE!
    add("pelvis", "plv", (-22.0 * S, -14.0 * S, 54.0 * S), (22.0 * S, 14.0 * S, 72.0 * S), u["gld"])
    add("pelvis", "tb_f", (-14.0 * S, -17.0 * S, 14.0 * S), (14.0 * S, -12.0 * S, 58.0 * S), u["p2"], rot=(-8, 0, 0), orig=(0, -14.5 * S, 56.0 * S))
    add_celestial_torso(add, "torso", "tr", (0, 0, 108.0 * S), 26.0 * S, 16.5 * S, 30.0 * S, u, cape=True)

    # 2. SOVEREIGN 7-RAY DIVINE CROWN & SERENE CELESTIAL MASK!
    add_divine_helm(add, "head", "hd", (0, 0, 154.0 * S), 3.6 * S, u, rays=7)

    # 3. MONUMENTAL 3-RING GREAT ARMILLARY HALO BEHIND BACK!
    add_armillary_halo(add, "torso", "ah1", (0, 18.0 * S, 136.0 * S), 46.0 * S, 3.6 * S, u, n_seg=14, tilt_x=12, tilt_y=0)
    add_armillary_halo(add, "torso", "ah2", (0, 22.0 * S, 136.0 * S), 60.0 * S, 3.2 * S, u, n_seg=16, tilt_x=24, tilt_y=18)

    # 4. SIX TITANIC SERAPHIM WINGS (3 TIERS PER SIDE -> ~44+ blk MAJESTIC WINGSPAN!)
    for sgn in (-1.0, 1.0):
        wb = "wing_l" if sgn > 0 else "wing_r"
        add_angel_wing(add, wb, f"wu_{int(sgn)}", (18.0 * sgn * S, 14.0 * S, 136.0 * S), sgn, 178.0 * S, u, tilt_z=20, feather_uv=u["broc"], accent_uv=u["gld"])
        add_angel_wing(add, wb, f"wm_{int(sgn)}", (18.0 * sgn * S, 16.0 * S, 114.0 * S), sgn, 150.0 * S, u, tilt_z=0, feather_uv=u["cry"], accent_uv=u["gld"])
        add_angel_wing(add, wb, f"wl_{int(sgn)}", (16.0 * sgn * S, 18.0 * S, 92.0 * S), sgn, 118.0 * S, u, tilt_z=-22, feather_uv=u["broc"], accent_uv=u["cap"])

    # 5. MASSIVE LAYERED SERAPHIM PAULDRONS, ARMS & ARMORED GREAVES!
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pl1_{int(sgn)}", (24.0 * sgn * S, -17.0 * S, 116.0 * S), (46.0 * sgn * S, 17.0 * S, 140.0 * S), u["gld"], rot=(0, 24 * sgn, 0), orig=(28.0 * sgn * S, 0, 128.0 * S))
        add(ab, f"pl2_{int(sgn)}", (30.0 * sgn * S, -14.0 * S, 102.0 * S), (50.0 * sgn * S, 14.0 * S, 118.0 * S), u["p1"], rot=(0, 32 * sgn, 0), orig=(34.0 * sgn * S, 0, 110.0 * S))
        add_tapered_chain(add, ab, f"ar_{int(sgn)}", [(33.0 * sgn * S, 0, 128.0 * S, 8.2 * S), (38.0 * sgn * S, -12.0 * S, 106.0 * S, 7.0 * S), (38.0 * sgn * S, -24.0 * S, 92.0 * S, 6.2 * S)], u, spine_fins=False, tip_style="none")
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"lg_{int(sgn)}", (15.5 * sgn * S - 9.0 * S, -10.0 * S, 0.0), (15.5 * sgn * S + 9.0 * S, 10.0 * S, 60.0 * S), u["p1"])
        add(lb, f"kn_{int(sgn)}", (15.5 * sgn * S - 9.8 * S, -12.5 * S, 26.0 * S), (15.5 * sgn * S + 9.8 * S, -5.5 * S, 42.0 * S), u["gld"])
        add(lb, f"ft_{int(sgn)}", (15.5 * sgn * S - 10.5 * S, -16.0 * S, 0.0), (15.5 * sgn * S + 10.5 * S, 11.0 * S, 10.0 * S), u["gld"])

    # 6. RIGHT HAND: GENESIS GREATSWORD (18-Block Radiant Celestial Blade thrusting forward!)
    add("weapon_r", "sw_h", (-42.0 * S, -32.0 * S, 88.0 * S), (-34.0 * S, -12.0 * S, 96.0 * S), u["gld"])
    add("weapon_r", "sw_g", (-54.0 * S, -36.0 * S, 80.0 * S), (-22.0 * S, -28.0 * S, 104.0 * S), u["gld"])
    add_crystal_spire(add, "weapon_r", "sw_b", (-38.0 * S, -35.0 * S, 92.0 * S), 148.0 * S, 9.5 * S, u["cry"], rot=(-82, 0, 0))

    # 7. LEFT HAND: SUN-MOON CELESTIAL AEGIS SHIELD!
    add("arm_l", "sh1", (40.0 * S, -52.0 * S, 54.0 * S), (48.0 * S, -6.0 * S, 130.0 * S), u["p1"])
    add("arm_l", "sh2", (45.0 * S, -46.0 * S, 62.0 * S), (52.0 * S, -12.0 * S, 122.0 * S), u["gld"])
    add("arm_l", "sh3", (48.0 * S, -38.0 * S, 78.0 * S), (56.0 * S, -20.0 * S, 106.0 * S), u["cry"], rot=(45, 0, 0), orig=(52.0 * S, -29.0 * S, 92.0 * S))

    return _fin_w7(sc, cid, "World Guardian", "Celestial-Sovereign", arm, p, tex)


def build_all_bosses() -> list[dict[str, Any]]:
    builders = [
        build_19_solaris_phoenix, build_20_fallen_archangel,
        build_21_cosmic_orrery, build_22_astral_sphinx,
        build_23_celestial_sentinel,
    ]
    res = []
    for fn in builders:
        clear_scene()
        info = fn(bpy.context.scene)
        res.append(info)
        print(f"W7 BOSS OK: {info['mob_id']} ({info['cuboids']} cuboids)")
    return res
