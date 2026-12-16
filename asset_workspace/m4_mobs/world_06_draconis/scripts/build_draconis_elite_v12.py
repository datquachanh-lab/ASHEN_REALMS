"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
V12 SCULPTED REDESIGN — ALL 6 Elite Mobs (#13-#18):
  - True high-fantasy dragon anatomy, fanned razor-thin bat-wings, seamless curved spines, zero boxy slabs!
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
from build_draconis_normal_v12 import _adder, _fin_v12, _u  # noqa: E402
from draconis_sculpt_kit import (  # noqa: E402
    add_crystal_spire,
    add_curved_horn,
    add_digitigrade_leg,
    add_dragon_head,
    add_dragon_wing,
    add_sculpted_torso,
    add_tapered_chain,
)


# #13 Caldera Volcanic-Wyvern — True Sculpted Winged Wyvern with Soaring Fanned Bat-Wings & S-Neck!
def build_13_volcanic_wyvern(sc):
    cid = "draconis_volcanic_wyvern"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "VolcanicWyvernV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -16.0, 29.0)), ("wing_r", "torso", (-6.0, -4.0, 22.0)),
        ("wing_l", "torso", (6.0, -4.0, 22.0)), ("tail", "torso", (0, 11.0, 15.5)),
        ("leg_r", "root", (-5.5, 2.5, 14.5)), ("leg_l", "root", (5.5, 2.5, 14.5)),
    ])
    p, add = _adder(sc, arm, mat, "vw")
    add_sculpted_torso(add, "torso", "tr", (0, 0, 18.5), 5.6, 10.5, 5.2, u, pitch=-18, n_spines=5, heart_glow=True)
    add_tapered_chain(add, "torso", "nk", [(0, -8.5, 21.0, 3.8), (0, -12.5, 25.2, 3.2), (0, -15.8, 28.8, 2.8)], u, spine_fins=True, tip_style="none")
    add_dragon_head(add, "head", "hd", (0, -16.2, 29.4), 1.15, u, jaw_open=20, horn_style="crown", crest=True)
    for sgn in (-1.0, 1.0):
        add_dragon_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (5.8 * sgn, -4.0, 21.8), sgn, 46.0, u, style="membrane")
        add_digitigrade_leg(add, "leg_l" if sgn > 0 else "leg_r", f"l{int(sgn)}", (5.5 * sgn, 2.5, 14.8), sgn, 14.8, 2.2, u, hind=True)
    add_tapered_chain(add, "tail", "tl", [(0, 9.8, 16.0, 3.4), (0, 17.5, 14.8, 2.5), (0, 25.5, 16.2, 1.8), (0, 33.5, 18.5, 1.2)], u, spine_fins=True, tip_style="spade")
    return _fin_v12(sc, cid, "Elite", "Winged-Wyvern", arm, p, tex)


# #14 Permafrost Crystal-Drake — Muscular 4-Legged Glacial Drake with Sculpted 8-Spire Ice Mane & Axe Tail!
def build_14_frost_drake(sc):
    cid = "draconis_frost_drake"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.38)
    u = _u()
    arm = create_armature(sc, "FrostCrystalDrakeV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 16.0)),
        ("head", "torso", (0, -16.5, 20.5)), ("tail", "torso", (0, 14.0, 15.0)),
        ("leg_fr", "root", (-7.6, -8.5, 13.5)), ("leg_fl", "root", (7.6, -8.5, 13.5)),
        ("leg_br", "root", (-7.0, 9.5, 13.5)), ("leg_bl", "root", (7.0, 9.5, 13.5)),
    ])
    p, add = _adder(sc, arm, mat, "fd")
    add_sculpted_torso(add, "torso", "tr", (0, 0, 16.5), 7.2, 13.5, 5.8, u, pitch=-6, n_spines=6)
    # Sculpted 8-point crystalline lion-mane collar!
    for k in range(8):
        ang = math.radians(k * 45)
        add_crystal_spire(add, "torso", f"mn{k}", (math.cos(ang) * 7.6, -12.0, 19.5 + math.sin(ang) * 6.8), 8.2, 1.4, u["cry"] if k % 2 == 0 else u["gld"], rot=(26, 0, k * 45 - 90))
    add_dragon_head(add, "head", "hd", (0, -16.2, 20.6), 1.25, u, jaw_open=16, horn_style="crown", crest=True)
    for bn, sgn, ly, hd in (("leg_fr", -1.0, -8.5, False), ("leg_fl", 1.0, -8.5, False), ("leg_br", -1.0, 9.5, True), ("leg_bl", 1.0, 9.5, True)):
        add_digitigrade_leg(add, bn, bn, ((7.6 if not hd else 7.0) * sgn, ly, 13.8), sgn, 13.8, 2.5, u, hind=hd)
    add_tapered_chain(add, "tail", "tl", [(0, 12.8, 15.2, 3.8), (0, 21.5, 14.2, 2.8), (0, 30.0, 15.5, 2.0), (0, 37.5, 17.5, 1.4)], u, spine_fins=True, tip_style="blade")
    return _fin_v12(sc, cid, "Elite", "Crystal-Drake", arm, p, tex)


# #15 Fulmination Cloud-Serpent — Seamless S-Undulating Eastern Thunder Dragon with Antlers & Whiskers!
def build_15_storm_serpent(sc):
    cid = "draconis_storm_serpent"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.32, metallic=0.42)
    u = _u()
    arm = create_armature(sc, "StormCloudSerpentV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 24.0)),
        ("head", "torso", (0, -16.0, 34.0)), ("arm_r", "torso", (-5.5, -7.0, 24.0)),
        ("arm_l", "torso", (5.5, -7.0, 24.0)), ("tail", "torso", (0, 14.0, 22.0)),
    ])
    p, add = _adder(sc, arm, mat, "st")
    # Seamless 8-point undulating aerial dragon body!
    add_tapered_chain(add, "torso", "bd", [
        (0, -15.5, 33.5, 3.4), (0, -10.0, 29.0, 4.2), (0, -3.5, 24.5, 4.5),
        (0, 3.5, 21.5, 4.3), (0, 10.5, 22.0, 3.8), (0, 16.5, 25.0, 3.2)
    ], u, spine_fins=True, tip_style="none")
    add_dragon_head(add, "head", "hd", (0, -16.2, 34.0), 1.18, u, jaw_open=18, horn_style="antler", crest=True)
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"wh{int(sgn)}", (2.8 * sgn, -25.0, 33.2), sgn, 11.5, 0.75, u["cap"], pitch=-12, yaw=68, curl=22)
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"cl{int(sgn)}", [(4.2 * sgn, -7.0, 24.0, 1.8), (8.2 * sgn, -9.5, 20.0, 1.4), (9.5 * sgn, -12.0, 18.0, 1.1)], u, spine_fins=False, tip_style="none")
        add("torso" if False else ab, f"orb{int(sgn)}", (9.5 * sgn - 2.4, -14.4, 15.6), (9.5 * sgn + 2.4, -9.6, 20.4), u["cry"], rot=(45, 45, 0), orig=(9.5 * sgn, -12.0, 18.0))
    add_tapered_chain(add, "tail", "tl", [(0, 15.8, 25.0, 3.1), (0, 23.0, 28.0, 2.4), (0, 30.5, 26.8, 1.7), (0, 37.5, 28.5, 1.1)], u, spine_fins=True, tip_style="spade")
    return _fin_v12(sc, cid, "Elite", "Cloud-Serpent", arm, p, tex)


# #16 Obsidian Dragonkin-Cataphract — V13 Heroic V-Tapered Dragonkin Blademaster with Forward Twin Greatswords, Layered Armor & Soaring Wings!
def build_16_obsidian_warden(sc):
    cid = "draconis_obsidian_warden"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.35, metallic=0.62)
    u = _u()
    arm = create_armature(sc, "ObsidianCataphractV13", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 18.0)), ("torso", "pelvis", (0, 0, 28.0)),
        ("head", "torso", (0, -3.0, 41.5)), ("arm_r", "torso", (-10.5, -1.0, 36.0)),
        ("weapon_r", "arm_r", (-12.5, -11.0, 24.0)), ("arm_l", "torso", (10.5, -1.0, 36.0)),
        ("wing_r", "torso", (-6.0, 4.5, 34.5)), ("wing_l", "torso", (6.0, 4.5, 34.5)),
        ("leg_r", "pelvis", (-5.2, 0, 18.0)), ("leg_l", "pelvis", (5.2, 0, 18.0)),
        ("tail", "pelvis", (0, 5.5, 16.0)),
    ])
    p, add = _adder(sc, arm, mat, "ow")
    # Armored waist + split crimson-gold battle tassets!
    add("pelvis", "plv", (-6.4, -4.4, 15.8), (6.4, 4.4, 21.6), u["gld"])
    add("pelvis", "ts_f", (-3.8, -5.4, 7.5), (3.8, -3.6, 17.5), u["broc"], rot=(-10, 0, 0), orig=(0, -4.5, 17.0))
    add("pelvis", "ts_b", (-5.4, 3.8, 6.0), (5.4, 5.4, 18.0), u["broc"], rot=(14, 0, 0), orig=(0, 4.6, 17.5))
    # Heroic V-Tapered Layered Dragon-Scale Cuirass (narrow waist -> broad sculpted armored chest -> glowing core!)
    add("torso", "wst", (-6.0, -4.2, 20.8), (6.0, 4.2, 27.2), u["p2"])
    add("torso", "ch1", (-9.4, -5.8, 26.2), (9.4, 5.4, 38.8), u["p1"], rot=(6, 0, 0), orig=(0, 0, 32.0))
    add("torso", "ch2", (-7.6, -6.8, 28.0), (7.6, -4.6, 37.6), u["gld"], rot=(6, 0, 0), orig=(0, 0, 32.0))
    add("torso", "cor", (-2.6, -7.8, 30.2), (2.6, -5.6, 35.4), u["cry"], rot=(0, 0, 45), orig=(0, -6.7, 32.8))
    add("torso", "gor", (-6.2, -5.2, 37.5), (6.2, 4.8, 41.2), u["gld"])
    # Fierce Crowned Dragonkin Head with Swept Neck!
    add_dragon_head(add, "head", "hd", (0, -2.5, 43.2), 1.18, u, jaw_open=14, horn_style="crown", crest=True)
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        # Layered tiered dragon-wing pauldrons!
        add(ab, f"pl1_{int(sgn)}", (8.2 * sgn, -5.8, 33.8), (15.6 * sgn, 5.4, 41.0), u["gld"], rot=(0, 26 * sgn, 0), orig=(9.5 * sgn, 0, 37.0))
        add(ab, f"pl2_{int(sgn)}", (10.5 * sgn, -4.6, 31.0), (17.2 * sgn, 4.2, 35.8), u["p2"], rot=(0, 34 * sgn, 0), orig=(11.5 * sgn, 0, 33.4))
        # Dynamic combat-stance arms reaching FORWARD!
        add_tapered_chain(add, ab, f"ua_{int(sgn)}", [(11.2 * sgn, -1.0, 35.5, 2.7), (12.8 * sgn, -5.5, 28.0, 2.3), (12.4 * sgn, -12.5, 24.5, 2.1)], u, spine_fins=False, tip_style="none")
        # Soaring wide Bat-Dragon Wings behind back!
        add_dragon_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (6.0 * sgn, 4.5, 35.0), sgn, 38.0, u, style="membrane")
        # Muscular digitigrade dragon legs with golden knee-plates
        lb = "leg_l" if sgn > 0 else "leg_r"
        add_digitigrade_leg(add, lb, f"lg{int(sgn)}", (5.4 * sgn, 0, 17.8), sgn, 17.8, 2.6, u, hind=True)
        add(lb, f"kn{int(sgn)}", (5.4 * sgn - 2.4, -3.4, 9.2), (5.4 * sgn + 2.4, -0.4, 14.0), u["gld"])
    # FORWARD-POINTING TWIN BLAZING DRAGON-GREATSWORD BLADES (dynamic crossed combat silhouette!)
    for sgn, bn, uv_b in ((-1.0, "weapon_r", u["cry"]), (1.0, "arm_l", u["cap"])):
        bx = 12.6 * sgn
        add(bn, f"gd_{int(sgn)}", (bx - 2.8, -14.5, 22.0), (bx + 2.8, -12.0, 27.2), u["gld"])
        add(bn, f"b1_{int(sgn)}", (bx - 1.2, -32.0, 23.0), (bx + 1.2, -13.5, 27.0), uv_b, rot=(-12, 0, 8 * sgn), orig=(bx, -14.0, 24.5))
        add(bn, f"b2_{int(sgn)}", (bx - 0.8, -42.0, 25.0), (bx + 0.8, -31.0, 28.2), u["gld"], rot=(-12, 0, 8 * sgn), orig=(bx, -14.0, 24.5))
    add_tapered_chain(add, "tail", "tl", [(0, 5.2, 15.8, 3.2), (0, 14.5, 11.0, 2.3), (0, 24.5, 10.5, 1.5)], u, spine_fins=True, tip_style="spade")
    return _fin_v12(sc, cid, "Elite", "Dragonkin-Blademaster", arm, p, tex)


# #17 Tri-Elemental Breath-Weaver — Sculpted Floating Elemental Archon with 2 Flanking Dragon Heads & Crystal Halo!
def build_17_elemental_archon(sc):
    cid = "draconis_elemental_archon"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.50)
    u = _u()
    arm = create_armature(sc, "TriElementalArchonV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 26.0)),
        ("head", "torso", (0, 0, 39.0)), ("arm_r", "torso", (-11.0, -1.0, 32.0)),
        ("arm_l", "torso", (11.0, -1.0, 32.0)), ("tail", "torso", (0, 0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "ea")
    add_sculpted_torso(add, "torso", "tr", (0, 0, 29.0), 5.8, 4.4, 7.6, u, pitch=0, n_spines=3, heart_glow=True)
    add_crystal_spire(add, "tail", "vx", (0, 0, 21.5), -17.5, 4.2, u["p2"])
    add_dragon_head(add, "head", "hd", (0, 0, 40.5), 0.95, u, jaw_open=8, horn_style="antler", crest=True)
    for sgn, bn in ((-1.0, "arm_r"), (1.0, "arm_l")):
        add_tapered_chain(add, bn, f"nk{int(sgn)}", [(5.5 * sgn, 0, 30.0, 2.4), (11.5 * sgn, -2.5, 33.0, 2.2), (14.5 * sgn, -5.5, 34.5, 2.0)], u, spine_fins=False, tip_style="none")
        add_dragon_head(add, bn, f"dh{int(sgn)}", (14.5 * sgn, -6.2, 34.8), 0.72, u, jaw_open=18, horn_style="twin", crest=False)
    for k in range(8):
        ang = math.radians(k * 45)
        add_crystal_spire(add, "torso", f"hl{k}", (math.cos(ang) * 14.5, 5.5, 32.0 + math.sin(ang) * 14.5), 5.5, 1.2, u["cry"] if k % 2 == 0 else u["cap"], rot=(0, 0, k * 45 - 90))
    return _fin_v12(sc, cid, "Elite", "Tri-Elemental-Archon", arm, p, tex)


# #18 Slag-Furnace Dracogolem — Sculpted Hulking Volcanic Dragon-Golem with Swept Magma Chimneys & Massive Clawed Arms!
def build_18_magma_behemoth(sc):
    cid = "draconis_magma_behemoth"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.38)
    u = _u()
    arm = create_armature(sc, "MagmaDracogolemV12", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 17.0)), ("torso", "pelvis", (0, 0, 28.0)),
        ("head", "torso", (0, -9.5, 38.0)), ("arm_r", "torso", (-14.5, -1.0, 35.0)),
        ("arm_l", "torso", (14.5, -1.0, 35.0)),
        ("leg_r", "pelvis", (-7.5, 0, 17.0)), ("leg_l", "pelvis", (7.5, 0, 17.0)),
    ])
    p, add = _adder(sc, arm, mat, "mb")
    add("pelvis", "plv", (-9.0, -6.2, 13.5), (9.0, 6.2, 21.0), u["dk"])
    add_sculpted_torso(add, "torso", "tr", (0, 0, 31.0), 11.8, 8.2, 10.5, u, pitch=12, n_spines=4, heart_glow=True)
    add_dragon_head(add, "head", "hd", (0, -9.2, 38.0), 1.25, u, jaw_open=22, horn_style="crown", crest=False)
    for sgn in (-1.0, 1.0):
        add_crystal_spire(add, "torso", f"ch{int(sgn)}", (9.2 * sgn, 1.5, 39.0), 14.5, 3.2, u["p1"], rot=(16, 18 * sgn, 0))
        add_crystal_spire(add, "torso", f"fl{int(sgn)}", (11.5 * sgn, 3.2, 50.0), 7.5, 2.0, u["cry"], rot=(18, 20 * sgn, 45))
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(12.5 * sgn, -1.0, 35.5, 5.2), (16.8 * sgn, -2.5, 21.0, 4.4), (16.2 * sgn, -5.0, 7.5, 4.8)], u, spine_fins=False, tip_style="none")
        for ci in (-1, 0, 1):
            add_crystal_spire(add, ab, f"cl{ci}_{int(sgn)}", (16.2 * sgn + ci * 2.8, -6.8, 7.5), -6.8, 1.0, u["cry"], rot=(-18, 0, 0))
        add_digitigrade_leg(add, "leg_l" if sgn > 0 else "leg_r", f"lg{int(sgn)}", (7.6 * sgn, 0, 17.0), sgn, 17.0, 3.6, u, hind=True)
    return _fin_v12(sc, cid, "Elite", "Furnace-Dracogolem", arm, p, tex)


def build_all_elite() -> list[dict[str, Any]]:
    builders = [
        build_13_volcanic_wyvern, build_14_frost_drake, build_15_storm_serpent,
        build_16_obsidian_warden, build_17_elemental_archon, build_18_magma_behemoth,
    ]
    res = []
    for fn in builders:
        clear_scene()
        info = fn(bpy.context.scene)
        res.append(info)
        print(f"V12 ELITE OK: {info['mob_id']} ({info['cuboids']} cuboids)")
    return res
