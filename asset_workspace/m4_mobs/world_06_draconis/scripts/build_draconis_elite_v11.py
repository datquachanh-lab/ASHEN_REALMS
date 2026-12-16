"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
Builds ALL 6 V11 ULTRA-DETAIL Elite Mobs (#13-#18) in Blender 5.3.1:
  0% overlap internally & 0% overlap with Worlds 1-5!
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
W1_SCRIPTS = MOB_ROOT.parent / "world_01_valthera" / "scripts"
sys.path.insert(0, str(W1_SCRIPTS))
sys.path.insert(0, str(SCRIPT_DIR))

from build_valthera_mob_pilots import clear_scene, create_armature, make_atlas_material  # noqa: E402
from build_draconis_normal_v11 import _adder, _fin, _u  # noqa: E402


# #13 Caldera Volcanic-Wyvern — Massive 2-Legged Winged Wyvern with Ground-Knuckle Bat-Dragon Wings & Spiked Tail Mace!
def build_13_volcanic_wyvern(sc):
    cid = "draconis_volcanic_wyvern"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.44, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "VolcanicWyvern", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -14.5, 29.0)), ("wing_r", "torso", (-6.5, -5.0, 22.0)),
        ("wing_l", "torso", (6.5, -5.0, 22.0)), ("tail", "torso", (0, 12.0, 15.0)),
        ("leg_r", "root", (-5.4, 3.0, 14.0)), ("leg_l", "root", (5.4, 3.0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "vw")
    # Muscular wyvern chest + glowing magma throat-sac + S-curved neck
    add("torso", "tr", (-5.8, -9.5, 13.5), (5.8, 11.5, 24.0), u["p1"], rot=(-16, 0, 0), orig=(0, 0, 18.5))
    add("torso", "ch", (-4.4, -10.5, 12.0), (4.4, 6.5, 16.5), u["p2"], rot=(-16, 0, 0), orig=(0, 0, 18.5))
    add("torso", "nk", (-3.4, -15.5, 20.0), (3.4, -7.0, 29.5), u["p1"], rot=(32, 0, 0), orig=(0, -10.5, 23.0))
    add("torso", "sac", (-2.6, -15.0, 18.5), (2.6, -9.8, 24.5), u["cry"], rot=(24, 0, 0), orig=(0, -12.0, 21.0))
    # Fierce wyvern skull with swept horns & fanged jaw
    add("head", "hd", (-4.4, -22.5, 27.0), (4.4, -13.0, 34.0), u["p1"], {"north": u["face"]})
    add("head", "sn", (-3.0, -28.0, 27.6), (3.0, -21.8, 31.8), u["p1"])
    add("head", "jw", (-2.6, -27.2, 25.0), (2.6, -19.5, 27.6), u["p2"], rot=(-14, 0, 0), orig=(0, -20.0, 27.0))
    for sgn in (-1.0, 1.0):
        add("head", f"hn_{int(sgn)}", (3.4 * sgn - 0.9, -16.0, 32.8), (3.4 * sgn + 0.9, -6.5, 36.2), u["ant"], rot=(26, 22 * sgn, 0), orig=(3.4 * sgn, -15.0, 33.4))
        # Huge sweeping wyvern bat-wings with knuckle-claw & 3 glowing membrane fingers!
        wb = "wing_l" if sgn > 0 else "wing_r"
        add(wb, f"wa1_{int(sgn)}", (5.8 * sgn, -7.0, 20.5), (18.5 * sgn, -3.4, 24.5), u["dk"], rot=(0, -24 * sgn, 18 * sgn), orig=(6.5 * sgn, -5.0, 22.0))
        add(wb, f"wa2_{int(sgn)}", (16.5 * sgn, -6.0, 24.0), (31.0 * sgn, -2.8, 27.5), u["dk"], rot=(0, -10 * sgn, -14 * sgn), orig=(17.0 * sgn, -4.5, 25.0))
        add(wb, f"wcl_{int(sgn)}", (16.2 * sgn, -9.8, 25.2), (18.8 * sgn, -5.4, 29.8), u["ant"])
        add(wb, f"wm1_{int(sgn)}", (6.2 * sgn, -4.5, 11.5), (19.5 * sgn, 5.5, 23.0), u["broc"], rot=(10, -24 * sgn, 18 * sgn), orig=(6.5 * sgn, -5.0, 22.0))
        add(wb, f"wm2_{int(sgn)}", (17.5 * sgn, -4.0, 12.0), (32.0 * sgn, 7.5, 26.0), u["broc"], rot=(12, -10 * sgn, -14 * sgn), orig=(17.0 * sgn, -4.5, 25.0))
        for fi in range(3):
            add(wb, f"wf_{fi}_{int(sgn)}", ((18.5 + fi * 4.5) * sgn, -3.5, 11.0 + fi * 2.0), ((20.0 + fi * 4.5) * sgn, 8.5, 25.5), u["cry"], rot=(14, -8 * sgn, -16 * sgn), orig=(18.0 * sgn, -3.0, 24.0))
        # Strong hind wyvern legs + 3 talons
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"th_{int(sgn)}", (5.4 * sgn - 2.6, -1.0, 9.0), (5.4 * sgn + 2.6, 6.8, 17.5), u["p1"], rot=(-18, 0, 0), orig=(5.4 * sgn, 3.0, 14.5))
        add(lb, f"sh_{int(sgn)}", (5.4 * sgn - 1.9, 2.2, 2.2), (5.4 * sgn + 1.9, 6.8, 10.6), u["dk"], rot=(24, 0, 0), orig=(5.4 * sgn, 4.5, 9.5))
        add(lb, f"ft_{int(sgn)}", (5.4 * sgn - 2.6, -3.5, 0.0), (5.4 * sgn + 2.6, 5.2, 2.8), u["ant"])
    # Sweeping spiked magma-mace tail
    add("tail", "t1", (-3.2, 10.5, 12.0), (3.2, 21.5, 17.6), u["p1"], rot=(6, 0, 0), orig=(0, 11.5, 15.0))
    add("tail", "t2", (-2.0, 20.5, 13.0), (2.0, 31.5, 17.0), u["dk"], rot=(14, 0, 0), orig=(0, 21.0, 15.0))
    add("tail", "mc", (-4.0, 30.0, 12.5), (4.0, 37.5, 19.5), u["cry"], rot=(45, 45, 0), orig=(0, 33.8, 16.0))
    return _fin(sc, cid, "Elite", "Winged-Wyvern", arm, p, tex)


# #14 Permafrost Crystal-Drake — Heavy Wingless 4-Legged Glacial Drake with Lion-Like Ice-Crystal Mane & Axe-Blade Tail!
def build_14_frost_drake(sc):
    cid = "draconis_frost_drake"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.30, metallic=0.38)
    u = _u()
    arm = create_armature(sc, "FrostCrystalDrake", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 16.0)),
        ("head", "torso", (0, -15.5, 20.0)), ("tail", "torso", (0, 14.5, 15.0)),
        ("leg_fr", "root", (-7.8, -8.5, 13.0)), ("leg_fl", "root", (7.8, -8.5, 13.0)),
        ("leg_br", "root", (-7.2, 9.5, 13.0)), ("leg_bl", "root", (7.2, 9.5, 13.0)),
    ])
    p, add = _adder(sc, arm, mat, "fd")
    add("torso", "tr", (-7.2, -13.0, 10.5), (7.2, 14.0, 22.5), u["p1"])
    add("torso", "ch", (-8.4, -14.0, 12.0), (8.4, -3.0, 24.5), u["p2"])
    # Dramatic radial Lion-like Glacial Crystal Mane (8 jagged ice shards around neck!)
    for k in range(8):
        ang = math.radians(k * 45)
        mx = math.cos(ang) * 9.5
        mz = 20.5 + math.sin(ang) * 8.5
        add("torso", f"mn_{k}", (mx - 1.6, -14.8, mz - 3.6), (mx + 1.6, -10.4, mz + 3.6), u["cry"] if k % 2 == 0 else u["gld"], rot=(22, 0, k * 45), orig=(mx, -12.6, mz))
    # Broad armored glacial drake head
    add("head", "hd", (-5.2, -23.5, 16.5), (5.2, -14.5, 24.5), u["p1"], {"north": u["face"]})
    add("head", "sn", (-3.8, -28.5, 16.8), (3.8, -22.8, 21.8), u["p2"])
    for sgn in (-1.0, 1.0):
        add("head", f"hn_{int(sgn)}", (4.0 * sgn - 1.0, -18.0, 23.8), (4.0 * sgn + 1.0, -9.0, 27.6), u["cry"], rot=(20, 18 * sgn, 0), orig=(4.0 * sgn, -16.5, 24.5))
    # 4 massive frost-armored pillar legs with ice knee-blades
    for bn, sgn, ly in (("leg_fr", -1.0, -8.5), ("leg_fl", 1.0, -8.5), ("leg_br", -1.0, 9.5), ("leg_bl", 1.0, 9.5)):
        lx = (7.8 if ly < 0 else 7.2) * sgn
        add(bn, f"up_{bn}", (lx - 3.0, ly - 3.2, 6.5), (lx + 3.0, ly + 3.2, 16.5), u["p1"])
        add(bn, f"lw_{bn}", (lx - 2.4, ly - 2.6, 0.0), (lx + 2.4, ly + 2.6, 7.6), u["dk"])
        add(bn, f"sp_{bn}", (lx + 2.2 * sgn - 1.0, ly - 1.4, 8.5), (lx + 2.2 * sgn + 1.0, ly + 1.4, 14.5), u["cry"], rot=(0, 22 * sgn, 0), orig=(lx + 2.0 * sgn, ly, 10.0))
    # Sweeping Glacial Axe-Blade Tail!
    add("tail", "t1", (-3.8, 13.5, 12.2), (3.8, 24.5, 18.0), u["p1"])
    add("tail", "t2", (-2.2, 23.5, 13.0), (2.2, 34.0, 17.4), u["p2"])
    add("tail", "ax", (-1.0, 30.5, 9.5), (1.0, 40.5, 21.8), u["cry"])
    return _fin(sc, cid, "Elite", "Crystal-Drake", arm, p, tex)


# #15 Fulmination Cloud-Serpent — Floating Eastern Storm-Dragon in S-Coil with Whiskers, Cloud-Mane & 2 Held Lightning Orbs!
def build_15_storm_serpent(sc):
    cid = "draconis_storm_serpent"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "StormCloudSerpent", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 24.0)),
        ("head", "torso", (0, -14.0, 34.0)), ("arm_r", "torso", (-6.0, -7.0, 24.0)),
        ("arm_l", "torso", (6.0, -7.0, 24.0)), ("tail", "torso", (0, 12.0, 20.0)),
    ])
    p, add = _adder(sc, arm, mat, "st")
    # Undulating 6-segment aerial Eastern Dragon spine!
    pts = [(-11.0, 31.0, 4.0, 26), (-5.5, 26.5, 4.6, 16), (0.5, 22.5, 4.6, -14), (6.5, 20.5, 4.2, -18), (12.0, 23.5, 3.6, 20)]
    for i, (sy, sz, sr, rx) in enumerate(pts):
        add("torso", f"sg_{i}", (-sr, sy - 4.0, sz - sr), (sr, sy + 4.0, sz + sr), u["p1"] if i % 2 == 0 else u["p2"], rot=(rx, 0, 0), orig=(0, sy, sz))
        add("torso", f"mn_{i}", (-1.0, sy - 2.0, sz + sr - 0.5), (1.0, sy + 3.0, sz + sr + 5.2), u["cap"] if i % 2 == 0 else u["gld"], rot=(26, 0, 0), orig=(0, sy, sz + sr))
    # Noble Eastern Dragon Head with Antler Horns, Flowing Whiskers & Crown Pearl!
    add("head", "hd", (-4.4, -21.5, 31.0), (4.4, -12.5, 38.2), u["p1"], {"north": u["face"]})
    add("head", "sn", (-3.2, -26.8, 31.4), (3.2, -20.8, 35.6), u["p2"])
    add("head", "prl", (-1.8, -24.0, 38.8), (1.8, -20.4, 42.4), u["cry"], rot=(45, 45, 0), orig=(0, -22.2, 40.6))
    for sgn in (-1.0, 1.0):
        add("head", f"an1_{int(sgn)}", (3.2 * sgn - 0.8, -15.5, 37.5), (3.2 * sgn + 0.8, -6.5, 43.0), u["gld"], rot=(32, 22 * sgn, 0), orig=(3.2 * sgn, -14.5, 38.0))
        add("head", f"wh_{int(sgn)}", (3.2 * sgn, -25.0, 31.5), (12.5 * sgn, -22.5, 33.2), u["cap"], rot=(0, -18 * sgn, -22 * sgn), orig=(3.2 * sgn, -24.0, 32.2))
        # Short dragon claws clutching floating crackling Lightning Orbs!
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"cl_{int(sgn)}", (4.4 * sgn, -9.5, 19.5), (9.6 * sgn, -5.0, 24.5), u["p1"], rot=(0, 0, 24 * sgn), orig=(5.0 * sgn, -7.0, 22.0))
        add(ab, f"orb_{int(sgn)}", (9.2 * sgn - 2.6, -12.0, 16.5), (9.2 * sgn + 2.6, -6.8, 21.7), u["cry"], rot=(45, 45, 0), orig=(9.2 * sgn, -9.4, 19.1))
    # Swirling tempest cloud-fan tail
    add("tail", "t1", (-3.0, 15.0, 22.0), (3.0, 24.0, 28.0), u["p1"], rot=(22, 0, 0), orig=(0, 15.5, 24.0))
    add("tail", "t2", (-2.0, 23.0, 25.0), (2.0, 32.0, 29.5), u["gld"], rot=(12, 0, 0), orig=(0, 23.5, 27.0))
    add("tail", "fn", (-4.8, 30.0, 24.5), (4.8, 38.5, 31.5), u["cry"], rot=(0, 0, 25), orig=(0, 34.0, 28.0))
    return _fin(sc, cid, "Elite", "Cloud-Serpent", arm, p, tex)


# #16 Obsidian Dragonkin-Cataphract — Towering 4-Armed Dragonkin Champion with Twin Magma-Glaives & Metal Wing-Blades!
def build_16_obsidian_warden(sc):
    cid = "draconis_obsidian_warden"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.62)
    u = _u()
    arm = create_armature(sc, "ObsidianCataphract", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 18.0)), ("torso", "pelvis", (0, 0, 28.0)),
        ("head", "torso", (0, -2.0, 41.0)), ("arm_r", "torso", (-10.5, 0, 36.0)),
        ("weapon_r", "arm_r", (-12.0, -7.0, 22.0)), ("arm_l", "torso", (10.5, 0, 36.0)),
        ("wing_r", "torso", (-6.0, 5.5, 34.0)), ("wing_l", "torso", (6.0, 5.5, 34.0)),
        ("leg_r", "pelvis", (-5.0, 0, 18.0)), ("leg_l", "pelvis", (5.0, 0, 18.0)),
        ("tail", "pelvis", (0, 6.0, 16.0)),
    ])
    p, add = _adder(sc, arm, mat, "ow")
    add("pelvis", "plv", (-7.6, -4.8, 15.5), (7.6, 4.8, 21.5), u["dk"])
    add("torso", "tr", (-8.4, -5.8, 21.0), (8.4, 5.8, 39.5), u["p1"])
    add("torso", "ch", (-6.6, -6.8, 25.0), (6.6, -4.6, 37.5), u["gld"])
    add("torso", "cor", (-2.6, -7.4, 29.0), (2.6, -5.6, 34.2), u["cry"], rot=(0, 0, 45), orig=(0, -6.5, 31.6))
    # 4-Horned Royal Dragonkin Helm
    add("head", "hd", (-4.8, -6.5, 39.5), (4.8, 3.8, 47.5), u["p1"], {"north": u["face"]})
    add("head", "sn", (-3.2, -11.2, 40.0), (3.2, -5.8, 44.2), u["p2"])
    for sgn in (-1.0, 1.0):
        add("head", f"h1_{int(sgn)}", (3.8 * sgn - 1.0, -2.0, 46.2), (3.8 * sgn + 1.0, 7.5, 51.0), u["gld"], rot=(28, 22 * sgn, 0), orig=(3.8 * sgn, -1.0, 47.0))
        add("head", f"h2_{int(sgn)}", (5.0 * sgn - 0.8, -3.5, 43.2), (5.0 * sgn + 0.8, 4.5, 46.2), u["ant"], rot=(14, 34 * sgn, 0), orig=(5.0 * sgn, -2.5, 44.2))
        # Upper Arms + Lower Secondary Arms (4-ARMED!)
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pld_{int(sgn)}", (7.8 * sgn, -5.8, 33.5), (14.8 * sgn, 5.8, 41.5), u["gld"], rot=(0, 22 * sgn, 0), orig=(9.0 * sgn, 0, 37.0))
        add(ab, f"ua_{int(sgn)}", (11.2 * sgn - 2.6, -2.8, 21.0), (11.2 * sgn + 2.6, 2.8, 35.5), u["p1"])
        add(ab, f"la_{int(sgn)}", (9.6 * sgn - 2.0, -7.2, 22.0), (9.6 * sgn + 2.0, -1.2, 28.5), u["p2"], rot=(-28, 0, 18 * sgn), orig=(9.6 * sgn, -2.0, 26.5))
        # Forged Metallic Obsidian Wing-Blades on back
        wb = "wing_l" if sgn > 0 else "wing_r"
        for wi in range(3):
            add(wb, f"wb_{wi}_{int(sgn)}", ((6.0 + wi * 5.2) * sgn, 4.5 + wi * 1.4, 24.0 + wi * 3.5), ((10.2 + wi * 5.2) * sgn, 7.2 + wi * 1.4, 44.0 + wi * 4.0), u["p1"] if wi != 1 else u["cry"], rot=(12, -16 * sgn, (16 + wi * 12) * sgn), orig=(6.0 * sgn, 5.5, 34.0))
        # Heavy greaves
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"lg_{int(sgn)}", (5.0 * sgn - 3.0, -3.4, 2.4), (5.0 * sgn + 3.0, 3.4, 18.0), u["p1"])
        add(lb, f"ft_{int(sgn)}", (5.0 * sgn - 3.4, -5.8, 0.0), (5.0 * sgn + 3.4, 3.8, 3.0), u["gld"])
    # Twin Blazing Magma Greatswords!
    add("weapon_r", "sw_r", (-13.0, -24.0, 19.5), (-9.8, -4.0, 24.5), u["cry"], rot=(0, 0, -8), orig=(-11.4, -6.0, 22.0))
    add("arm_l", "sw_l", (9.8, -24.0, 19.5), (13.0, -4.0, 24.5), u["cap"], rot=(0, 0, 8), orig=(11.4, -6.0, 22.0))
    add("tail", "tl", (-3.2, 5.5, 11.0), (3.2, 22.0, 17.0), u["p1"], rot=(-16, 0, 0), orig=(0, 6.0, 15.0))
    return _fin(sc, cid, "Elite", "Quad-Arm-Dragonkin", arm, p, tex)


# #17 Tri-Elemental Breath-Weaver — Floating Elemental Dragon-Archon with 3 Spinning Elemental Rings & 2 Shoulder Dragon Heads!
def build_17_elemental_archon(sc):
    cid = "draconis_elemental_archon"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "TriElementalArchon", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 26.0)),
        ("head", "torso", (0, 0, 39.0)), ("arm_r", "torso", (-11.0, -1.0, 32.0)),
        ("arm_l", "torso", (11.0, -1.0, 32.0)), ("tail", "torso", (0, 0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "ea")
    # Floating crystal-robed elemental archon torso + trailing energy vortex tail
    add("torso", "tr", (-6.2, -4.8, 21.0), (6.2, 4.8, 36.5), u["p1"])
    add("torso", "cr", (-3.6, -5.6, 25.5), (3.6, 5.6, 33.0), u["cry"], rot=(0, 0, 45), orig=(0, 0, 29.2))
    add("tail", "v1", (-4.8, -4.2, 13.0), (4.8, 4.2, 21.5), u["p2"])
    add("tail", "v2", (-2.6, -2.4, 5.5), (2.6, 2.4, 13.5), u["cap"])
    # Crowned Elemental Archon Mask-Head
    add("head", "hd", (-4.4, -4.6, 37.5), (4.4, 4.6, 45.5), u["p1"], {"north": u["face"]})
    add("head", "hal", (-7.5, -1.0, 44.0), (7.5, 1.5, 49.0), u["gld"])
    # TWO MINIATURE ELEMENTAL DRAGON HEADS flanking shoulders (Fire Left, Frost Right)!
    for sgn, uv_k, bn in ((-1.0, "cry", "arm_r"), (1.0, "cap", "arm_l")):
        add(bn, f"nk_{int(sgn)}", (6.5 * sgn, -2.0, 30.0), (14.0 * sgn, 2.5, 36.5), u["p2"], rot=(0, -20 * sgn, 0), orig=(7.0 * sgn, 0, 32.0))
        add(bn, f"dh_{int(sgn)}", (13.5 * sgn - 3.0, -9.5, 31.5), (13.5 * sgn + 3.0, -1.0, 37.8), u[uv_k], {"north": u["face"]})
        add(bn, f"dj_{int(sgn)}", (13.5 * sgn - 2.2, -9.0, 29.2), (13.5 * sgn + 2.2, -3.2, 31.6), u["gld"], rot=(-18, 0, 0), orig=(13.5 * sgn, -3.5, 31.2))
    # Giant Tri-Elemental Runic Ring behind back (9 faceted gems orbiting!)
    for k in range(9):
        ang = math.radians(k * 40)
        rx = math.cos(ang) * 14.5
        rz = 31.0 + math.sin(ang) * 14.5
        uv_c = u["cry"] if k % 3 == 0 else (u["cap"] if k % 3 == 1 else u["gld"])
        add("torso", f"rg_{k}", (rx - 1.8, 5.2, rz - 1.8), (rx + 1.8, 8.2, rz + 1.8), uv_c, rot=(0, k * 40, 0), orig=(rx, 6.7, rz))
    return _fin(sc, cid, "Elite", "Tri-Elemental-Archon", arm, p, tex)


# #18 Slag-Furnace Dracogolem — Massive Volcanic Furnace-Beast with Twin Smokestack Shoulders, Open Magma Heart & Clawed Arms!
def build_18_magma_behemoth(sc):
    cid = "draconis_magma_behemoth"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.38)
    u = _u()
    arm = create_armature(sc, "MagmaDracogolem", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 17.0)), ("torso", "pelvis", (0, 0, 28.0)),
        ("head", "torso", (0, -7.5, 39.0)), ("arm_r", "torso", (-15.0, -1.0, 35.0)),
        ("arm_l", "torso", (15.0, -1.0, 35.0)),
        ("leg_r", "pelvis", (-7.5, 0, 17.0)), ("leg_l", "pelvis", (7.5, 0, 17.0)),
    ])
    p, add = _adder(sc, arm, mat, "mb")
    add("pelvis", "plv", (-9.8, -6.6, 13.5), (9.8, 6.6, 21.5), u["dk"])
    # Cavernous furnace torso with open glowing magma rib-cage!
    add("torso", "tr", (-12.5, -8.5, 20.5), (12.5, 8.8, 41.5), u["p1"])
    add("torso", "hrt", (-5.8, -9.8, 24.5), (5.8, -5.0, 36.5), u["cry"])
    for ri, rz in enumerate((26.5, 30.5, 34.5)):
        add("torso", f"gr_{ri}", (-7.2, -10.6, rz - 0.8), (7.2, -8.8, rz + 0.8), u["dk"])
    # Twin erupting volcanic furnace smokestacks on massive shoulders!
    for sgn in (-1.0, 1.0):
        add("torso", f"sm_{int(sgn)}", (9.5 * sgn - 3.6, -2.5, 40.5), (9.5 * sgn + 3.6, 4.8, 52.5), u["p1"], rot=(12, 16 * sgn, 0), orig=(9.5 * sgn, 1.0, 41.0))
        add("torso", f"fl_{int(sgn)}", (11.2 * sgn - 2.4, -1.0, 51.0), (11.2 * sgn + 2.4, 3.6, 58.0), u["cap"], rot=(14, 18 * sgn, 45), orig=(11.2 * sgn, 1.3, 52.0))
        # Huge gorilla-like obsidian dragon-claw arms reaching near the ground!
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"sh_{int(sgn)}", (11.5 * sgn, -7.2, 30.0), (20.5 * sgn, 7.2, 41.5), u["p2"])
        add(ab, f"fa_{int(sgn)}", (16.5 * sgn - 4.4, -6.5, 6.0), (16.5 * sgn + 4.4, 4.5, 31.0), u["p1"])
        for ci in (-1, 0, 1):
            add(ab, f"cl_{ci}_{int(sgn)}", ((16.5 * sgn) + ci * 2.6 - 0.9, -9.5, 2.0), ((16.5 * sgn) + ci * 2.6 + 0.9, -4.5, 8.5), u["cry"], rot=(-22, 0, 0), orig=((16.5 * sgn) + ci * 2.6, -6.0, 6.5))
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"lg_{int(sgn)}", (7.5 * sgn - 4.2, -4.6, 0.0), (7.5 * sgn + 4.2, 4.6, 17.5), u["p1"])
    # Low-set armored dragon-jaw furnace head
    add("head", "hd", (-5.4, -14.0, 35.5), (5.4, -6.0, 43.0), u["p2"], {"north": u["face"]})
    add("head", "jw", (-4.4, -15.2, 32.8), (4.4, -8.0, 36.2), u["cry"])
    return _fin(sc, cid, "Elite", "Furnace-Dracogolem", arm, p, tex)


def build_all_elite() -> list[dict[str, Any]]:
    import bpy
    builders = [
        build_13_volcanic_wyvern, build_14_frost_drake, build_15_storm_serpent,
        build_16_obsidian_warden, build_17_elemental_archon, build_18_magma_behemoth,
    ]
    res = []
    for fn in builders:
        clear_scene()
        info = fn(bpy.context.scene)
        res.append(info)
        print(f"ELITE OK: {info['mob_id']} ({info['cuboids']} cuboids)")
    return res
