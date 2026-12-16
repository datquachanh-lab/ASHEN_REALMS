"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
V12 SCULPTED REDESIGN — ALL 4 Mini Bosses (#19-#22) + World Guardian (#23):
  - Zero boxy slabs, zero disconnected cubes, zero floating debris!
  - True articulated bat-dragon wings, seamless S-curved spines/coils, 3-joint digitigrade legs, 3-segment curved horns!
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


# #19 MINI BOSS: Pyroclast, Tri-Headed Magma Hydra — Sculpted 3-Headed Volcanic Dragon-Hydra with Seamless Necks!
def build_19_ignis_hydra(sc):
    cid = "draconis_ignis_hydra"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "PyroclastHydraV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 28.0)),
        ("head", "torso", (0, -28.0, 66.0)),
        ("arm_r", "torso", (-22.0, -24.0, 56.0)), ("arm_l", "torso", (22.0, -24.0, 56.0)),
        ("tail", "torso", (0, 22.0, 24.0)),
        ("leg_fr", "root", (-14.5, -14.0, 22.0)), ("leg_fl", "root", (14.5, -14.0, 22.0)),
        ("leg_br", "root", (-13.5, 16.0, 22.0)), ("leg_bl", "root", (13.5, 16.0, 22.0)),
    ])
    p, add = _adder(sc, arm, mat, "ih")
    add_sculpted_torso(add, "torso", "tr", (0, 0, 29.0), 14.0, 21.0, 11.5, u, pitch=-10, n_spines=5, heart_glow=True)
    # 3 Seamless S-Curved Articulated Dragon Necks & Sculpted Heads!
    add_tapered_chain(add, "head", "nk_c", [(0, -16.0, 34.0, 5.6), (0, -21.0, 46.0, 4.8), (0, -24.0, 58.0, 4.2), (0, -28.0, 66.0, 3.8)], u, spine_fins=True, tip_style="none")
    add_dragon_head(add, "head", "hd_c", (0, -28.5, 66.5), 1.55, u, jaw_open=22, horn_style="crown", crest=True)
    for sgn, bn in ((-1.0, "arm_r"), (1.0, "arm_l")):
        add_tapered_chain(add, bn, f"nk_{int(sgn)}", [
            (7.5 * sgn, -16.0, 32.0, 4.8), (15.0 * sgn, -20.0, 42.0, 4.2),
            (21.0 * sgn, -24.0, 51.0, 3.6), (23.0 * sgn, -28.0, 56.5, 3.3)
        ], u, spine_fins=True, tip_style="none")
        add_dragon_head(add, bn, f"hd_{int(sgn)}", (23.0 * sgn, -28.5, 57.0), 1.32, u, jaw_open=18, horn_style="twin", crest=True)
    for bn, sgn, ly, hd in (("leg_fr", -1.0, -14.0, False), ("leg_fl", 1.0, -14.0, False), ("leg_br", -1.0, 16.0, True), ("leg_bl", 1.0, 16.0, True)):
        add_digitigrade_leg(add, bn, bn, ((14.5 if not hd else 13.5) * sgn, ly, 23.0), sgn, 23.0, 4.4, u, hind=hd)
    # Twin forked sweeping magma tails
    add_tapered_chain(add, "tail", "tl0", [(0, 19.5, 25.5, 6.2), (0, 32.0, 23.0, 4.8)], u, spine_fins=True, tip_style="none")
    for sgn in (-1.0, 1.0):
        add_tapered_chain(add, "tail", f"tl_{int(sgn)}", [(1.5 * sgn, 31.0, 23.0, 4.2), (10.0 * sgn, 44.0, 24.0, 3.0), (16.0 * sgn, 56.0, 27.5, 2.0)], u, spine_fins=True, tip_style="spade")
    return _fin_v12(sc, cid, "Mini Boss", "Tri-Head-Hydra", arm, p, tex)


# #20 MINI BOSS: Cryovex, Boreal Ice-Winged Wyvern — Regal Soaring Glacial Dragon with Fanned Crystal Wings!
def build_20_glacius_leviathan(sc):
    cid = "draconis_glacius_leviathan"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "CryovexWyvernV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 38.0)),
        ("head", "torso", (0, -26.0, 60.0)), ("wing_r", "torso", (-10.0, -5.0, 44.0)),
        ("wing_l", "torso", (10.0, -5.0, 44.0)), ("tail", "torso", (0, 20.0, 34.0)),
        ("leg_r", "root", (-9.5, 3.0, 28.0)), ("leg_l", "root", (9.5, 3.0, 28.0)),
    ])
    p, add = _adder(sc, arm, mat, "gl")
    add_sculpted_torso(add, "torso", "tr", (0, 0, 39.0), 10.0, 19.0, 9.2, u, pitch=-20, n_spines=6, heart_glow=True)
    add_tapered_chain(add, "torso", "nk", [(0, -14.5, 44.0, 5.8), (0, -20.5, 52.0, 4.8), (0, -25.8, 59.5, 4.2)], u, spine_fins=True, tip_style="none")
    add_dragon_head(add, "head", "hd", (0, -26.5, 60.2), 1.65, u, jaw_open=18, horn_style="crown", crest=True)
    for sgn in (-1.0, 1.0):
        add_dragon_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (9.5 * sgn, -5.0, 44.0), sgn, 96.0, u, style="crystal")
        add_digitigrade_leg(add, "leg_l" if sgn > 0 else "leg_r", f"l{int(sgn)}", (9.5 * sgn, 3.0, 28.5), sgn, 28.5, 3.6, u, hind=True)
    add_tapered_chain(add, "tail", "tl", [(0, 17.5, 34.0, 5.4), (0, 32.0, 29.0, 4.0), (0, 48.0, 30.0, 2.8), (0, 64.0, 34.5, 1.8)], u, spine_fins=True, tip_style="blade")
    return _fin_v12(sc, cid, "Mini Boss", "Crystal-Wing-Wyvern", arm, p, tex)


# #21 MINI BOSS: Voltaris, Storm-Coil Elder Lung — Seamless 18-Segment Helical Eastern Thunder Dragon (ZERO GAPS!)
def build_21_tempest_sovereign(sc):
    cid = "draconis_tempest_sovereign"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.50)
    u = _u()
    arm = create_armature(sc, "VoltarisElderLungV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 56.0)),
        ("head", "torso", (0, -18.0, 106.0)), ("arm_r", "torso", (-12.0, -10.0, 78.0)),
        ("arm_l", "torso", (12.0, -10.0, 78.0)), ("tail", "root", (0, 0, 18.0)),
    ])
    p, add = _adder(sc, arm, mat, "ts")
    # 18-point seamless helical rising Eastern Dragon body (zero disconnected floating cubes!)
    tail_pts, body_pts = [], []
    for i in range(18):
        t = i / 17.0
        ang = t * math.pi * 2.4 + math.pi * 0.5
        rad = 18.0 * (1.0 - 0.55 * t)
        sx = math.cos(ang) * rad * (1.0 - max(0.0, (t - 0.8) * 5.0))
        sy = math.sin(ang) * rad - (max(0.0, (t - 0.78) * 60.0))
        sz = 8.0 + t * 98.0
        sr = 3.2 + 4.4 * math.sin(t * math.pi * 0.85)
        if i <= 5:
            tail_pts.append((sx, sy, sz, sr))
        if i >= 5:
            body_pts.append((sx, sy, sz, sr))
    add_tapered_chain(add, "tail", "tl", tail_pts, u, spine_fins=True, tip_style="none")
    add_tapered_chain(add, "torso", "bd", body_pts, u, spine_fins=True, tip_style="none")
    # Majestic Eastern Dragon Head + Antlers + Long Flowing Whiskers + Thunder Pearl!
    hx, hy, hz, _ = body_pts[-1]
    add_dragon_head(add, "head", "hd", (hx, hy - 2.0, hz + 1.0), 1.85, u, jaw_open=20, horn_style="antler", crest=True)
    add("head", "prl", (hx - 3.6, hy - 14.0, hz + 13.0), (hx + 3.6, hy - 6.8, hz + 20.2), u["cry"], rot=(45, 45, 0), orig=(hx, hy - 10.4, hz + 16.6))
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"wh{int(sgn)}", (hx + 5.2 * sgn, hy - 18.0, hz - 1.0), sgn, 24.0, 1.2, u["cap"], pitch=-14, yaw=72, curl=24)
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"cl{int(sgn)}", [(8.0 * sgn, -6.0, 78.0, 3.0), (16.5 * sgn, -12.0, 72.0, 2.4), (20.0 * sgn, -17.0, 68.0, 2.0)], u, spine_fins=False, tip_style="none")
        add(ab, f"orb{int(sgn)}", (20.0 * sgn - 4.2, -21.2, 63.8), (20.0 * sgn + 4.2, -12.8, 72.2), u["cry"], rot=(45, 45, 0), orig=(20.0 * sgn, -17.0, 68.0))
    return _fin_v12(sc, cid, "Mini Boss", "Elder-Storm-Lung", arm, p, tex)


# #22 MINI BOSS: Kragoth, Dragonbone Siege-Colossus — V13 Heroic Armored Dragon-Centaur Warlord with Runic Wing-Mantle, Couched Dragon-Lance & Sculpted Dragon-Skull Shield!
def build_22_obsidian_juggernaut(sc):
    cid = "draconis_obsidian_juggernaut"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.35, metallic=0.64)
    u = _u()
    arm = create_armature(sc, "KragothCentaurV13", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 30.0)), ("torso", "pelvis", (0, -14.0, 56.0)),
        ("head", "torso", (0, -18.0, 82.0)), ("arm_r", "torso", (-18.5, -14.0, 72.0)),
        ("weapon_r", "arm_r", (-22.0, -28.0, 52.0)), ("arm_l", "torso", (18.5, -14.0, 72.0)),
        ("wing_r", "torso", (-10.0, -4.0, 70.0)), ("wing_l", "torso", (10.0, -4.0, 70.0)),
        ("tail", "pelvis", (0, 24.0, 28.0)),
        ("leg_fr", "root", (-14.0, -16.0, 26.0)), ("leg_fl", "root", (14.0, -16.0, 26.0)),
        ("leg_br", "root", (-13.5, 18.0, 26.0)), ("leg_bl", "root", (13.5, 18.0, 26.0)),
    ])
    p, add = _adder(sc, arm, mat, "oj")
    # 1. Sculpted Armored Dragon-Centaur Lower Body + Crimson-Gold Caparison Barding!
    add_sculpted_torso(add, "pelvis", "lo", (0, 2.0, 31.0), 13.8, 22.0, 10.5, u, pitch=-4, n_spines=5)
    add("pelvis", "brd_l", (12.8, -16.0, 20.0), (15.4, 20.0, 36.0), u["broc"], rot=(0, 8, 0), orig=(14.0, 2.0, 34.0))
    add("pelvis", "brd_r", (-15.4, -16.0, 20.0), (-12.8, 20.0, 36.0), u["broc"], rot=(0, -8, 0), orig=(-14.0, 2.0, 34.0))
    add("pelvis", "ch_f", (-11.5, -24.0, 24.0), (11.5, -18.5, 40.0), u["gld"], rot=(-14, 0, 0), orig=(0, -21.0, 32.0))
    for bn, sgn, ly, hd in (("leg_fr", -1.0, -16.0, False), ("leg_fl", 1.0, -16.0, False), ("leg_br", -1.0, 18.0, True), ("leg_bl", 1.0, 18.0, True)):
        lx = (14.0 if not hd else 13.5) * sgn
        add_digitigrade_leg(add, bn, bn, (lx, ly, 26.5), sgn, 26.5, 4.4, u, hind=hd)
        add(bn, f"kn_{bn}", (lx - 4.2, ly - 6.8, 12.0), (lx + 4.2, ly - 1.8, 19.5), u["gld"])
    # 2. V-Tapered Heroic Dragonkin Warlord Torso (angled forward charging stance — ZERO vertical pillar!)
    add("torso", "wst", (-9.5, -21.0, 38.0), (9.5, -7.0, 50.0), u["p2"], rot=(12, 0, 0), orig=(0, -14.0, 44.0))
    add("torso", "ch1", (-15.2, -25.0, 49.0), (15.2, -6.0, 76.0), u["p1"], rot=(12, 0, 0), orig=(0, -15.0, 62.0))
    add("torso", "ch2", (-12.0, -27.2, 53.0), (12.0, -21.5, 73.5), u["gld"], rot=(12, 0, 0), orig=(0, -15.0, 62.0))
    add("torso", "cor", (-4.8, -29.0, 58.0), (4.8, -23.5, 67.6), u["cry"], rot=(0, 0, 45), orig=(0, -26.2, 62.8))
    add("torso", "gor", (-10.0, -24.5, 74.0), (10.0, -8.0, 80.5), u["gld"], rot=(12, 0, 0), orig=(0, -16.0, 77.0))
    # 3. Imperial Horned Dragon-Warlord Head!
    add_dragon_head(add, "head", "hd", (0, -18.5, 83.5), 1.80, u, jaw_open=18, horn_style="crown", crest=True)
    # 4. Runic Crystal Wing-Mantle on Back + Layered Shoulder Pauldrons & Dynamic Arms!
    for sgn in (-1.0, 1.0):
        add_dragon_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (11.0 * sgn, -5.0, 71.0), sgn, 52.0, u, style="crystal")
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pl1_{int(sgn)}", (13.0 * sgn, -25.0, 66.0), (26.5 * sgn, -5.0, 81.0), u["gld"], rot=(0, 24 * sgn, 0), orig=(15.5 * sgn, -15.0, 73.0))
        add(ab, f"pl2_{int(sgn)}", (16.5 * sgn, -23.0, 60.0), (28.5 * sgn, -7.0, 69.0), u["broc"], rot=(0, 32 * sgn, 0), orig=(18.5 * sgn, -15.0, 64.5))
        add_tapered_chain(add, ab, f"ar_{int(sgn)}", [(19.5 * sgn, -15.0, 70.0, 4.5), (22.5 * sgn, -21.0, 58.0, 3.8), (22.0 * sgn, -30.0, 52.0, 3.4)], u, spine_fins=False, tip_style="none")
    # 5. COUCHED FORWARD-THRUSTING 6.8-BLOCK DRAGON-SIEGE LANCE (dynamic jousting angle!)
    add("weapon_r", "shf", (-24.0, -70.0, 48.0), (-20.0, 12.0, 53.0), u["dk"], rot=(12, 0, 0), orig=(-22.0, -28.0, 51.0))
    add("weapon_r", "grd", (-29.0, -48.0, 42.0), (-15.0, -40.0, 60.0), u["gld"], rot=(12, 0, 0), orig=(-22.0, -28.0, 51.0))
    add_crystal_spire(add, "weapon_r", "tip", (-22.0, -68.0, 58.0), 38.0, 4.6, u["cry"], rot=(-78, 0, 0))
    for sgn_f in (-1.0, 1.0):
        add_crystal_spire(add, "weapon_r", f"fl_{int(sgn_f)}", (-22.0 + sgn_f * 5.0, -64.0, 56.0), 18.0, 2.2, u["cap"], rot=(-78, 22 * sgn_f, 0))
    # 6. SCULPTED HEXAGONAL DRAGON-CREST TOWER SHIELD (chamfered gold rim + glowing gem + twin horns!)
    add("arm_l", "sh1", (23.0, -42.0, 34.0), (26.5, -18.0, 70.0), u["p1"])
    add("arm_l", "sh2", (25.5, -39.0, 38.0), (28.5, -21.0, 66.0), u["gld"])
    add("arm_l", "sh3", (26.5, -35.0, 45.0), (30.5, -25.0, 59.0), u["cry"], rot=(45, 0, 0), orig=(28.5, -30.0, 52.0))
    for sgn_s in (-1.0, 1.0):
        add_curved_horn(add, "arm_l", f"shh_{int(sgn_s)}", (27.5, -30.0 + sgn_s * 9.0, 64.0), sgn_s, 14.0, 2.2, u["ant"], pitch=32, yaw=75, curl=14)
    add_tapered_chain(add, "tail", "tl", [(0, 22.0, 28.5, 5.2), (0, 38.0, 22.0, 3.8), (0, 54.0, 20.5, 2.4)], u, spine_fins=True, tip_style="spade")
    return _fin_v12(sc, cid, "Mini Boss", "Dragon-Centaur-Warlord", arm, p, tex)


# #23 WORLD GUARDIAN: IGNARION, THE CRIMSON DRAGON LORD — COLOSSAL BULK TITAN (~21 blk TALL, ~38 blk SOARING WINGSPAN, 11x PLAYER HEIGHT!)
def build_23_crimson_dragon_lord(sc):
    cid = "draconis_crimson_dragon_lord"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.48)
    u = _u()
    S = 1.65  # Colossal World Guardian scale!
    arm = create_armature(sc, "IgnarionDragonLordV16", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 64.0 * S)),
        ("head", "torso", (0, -68.0 * S, 152.0 * S)),
        ("wing_r", "torso", (-28.0 * S, -14.0 * S, 88.0 * S)), ("wing_l", "torso", (28.0 * S, -14.0 * S, 88.0 * S)),
        ("tail", "torso", (0, 40.0 * S, 50.0 * S)),
        ("leg_fr", "root", (-28.0 * S, -26.0 * S, 50.0 * S)), ("leg_fl", "root", (28.0 * S, -26.0 * S, 50.0 * S)),
        ("leg_br", "root", (-25.0 * S, 28.0 * S, 48.0 * S)), ("leg_bl", "root", (25.0 * S, 28.0 * S, 48.0 * S)),
    ])
    p, add = _adder(sc, arm, mat, "dl")

    # 1. MASSIVE BULKY IMPERIAL DRAGON TORSO (+45% chest/belly volume) + BLAZING ELEMENTAL HEART!
    add_sculpted_torso(add, "torso", "tr", (0, 0, 68.0 * S), 30.0 * S, 42.0 * S, 27.0 * S, u, pitch=-14, n_spines=8, heart_glow=True)
    # 5 Pairs of Thick Royal Gilded Dragon-Ribs framing the blazing Elemental Heart!
    for ri, rz in enumerate((52.0, 60.0, 68.0, 76.0, 84.0)):
        for sgn in (-1.0, 1.0):
            add("torso", f"rb{ri}_{int(sgn)}",
                (10.0 * sgn * S, -47.0 * S, (rz - 2.6) * S),
                (28.0 * sgn * S, -35.0 * S, (rz + 2.6) * S),
                u["gld"] if ri % 2 == 0 else u["cry"],
                rot=(0, -18 * sgn, 14 * sgn), orig=(16.0 * sgn * S, -41.0 * S, rz * S))
    # Heavy Imperial Shoulder Armor Mantles!
    for sgn in (-1.0, 1.0):
        add("torso", f"sh_m_{int(sgn)}",
            (22.0 * sgn * S, -36.0 * S, 76.0 * S),
            (38.0 * sgn * S, -6.0 * S, 98.0 * S),
            u["gld"], rot=(0, 22 * sgn, 0), orig=(28.0 * sgn * S, -20.0 * S, 86.0 * S))

    # 2. THICK MUSCULAR S-CURVED 6-SEGMENT DRAGON NECK!
    neck_pts = [
        (0, -34.0 * S, 84.0 * S, 18.5 * S), (0, -43.0 * S, 102.0 * S, 16.5 * S),
        (0, -51.0 * S, 120.0 * S, 15.0 * S), (0, -58.0 * S, 136.0 * S, 13.8 * S),
        (0, -64.0 * S, 148.0 * S, 12.8 * S), (0, -68.0 * S, 154.0 * S, 12.2 * S),
    ]
    add_tapered_chain(add, "torso", "nk", neck_pts, u, spine_fins=True, tip_style="none")

    # 3. COLOSSAL SOVEREIGN DRAGON SKULL, GAPING MAGMA JAW & 8 IMPERIAL CROWN HORNS!
    add_dragon_head(add, "head", "hd", (0, -68.0 * S, 154.0 * S), 4.35 * S, u, jaw_open=28, horn_style="crown", crest=True)
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"hC_{int(sgn)}", (14.5 * sgn * S, -70.0 * S, 148.0 * S), sgn, 34.0 * S, 4.4 * S, u["cry"], pitch=10, yaw=46, curl=14)

    # 4. TOWERING SOARING BAT-DRAGON WINGS (proportional ~38 blk majestic span, thick muscular wing-arms!)
    for sgn in (-1.0, 1.0):
        add_dragon_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (27.0 * sgn * S, -14.0 * S, 86.0 * S), sgn, 158.0 * S, u, style="membrane")

    # 5. FOUR MASSIVE PILLAR-THICK 3-JOINT DIGITIGRADE DRAGON LEGS (+50% thickness!)
    for bn, sgn, ly, hd in (("leg_fr", -1.0, -26.0, False), ("leg_fl", 1.0, -26.0, False), ("leg_br", -1.0, 28.0, True), ("leg_bl", 1.0, 28.0, True)):
        add_digitigrade_leg(add, bn, bn, ((29.0 if not hd else 26.5) * sgn * S, ly * S, 52.0 * S), sgn, 52.0 * S, 11.8 * S, u, hind=hd)

    # 6. HEAVY SWEEPING 6-SEGMENT TITANIC DRAGON TAIL WITH TWIN CRESCENT BLADE TIP!
    add_tapered_chain(add, "tail", "tl", [
        (0, 36.0 * S, 54.0 * S, 16.5 * S), (0, 60.0 * S, 45.0 * S, 13.5 * S),
        (0, 86.0 * S, 40.0 * S, 10.8 * S), (0, 112.0 * S, 43.0 * S, 8.2 * S),
        (0, 138.0 * S, 52.0 * S, 6.2 * S), (0, 162.0 * S, 64.0 * S, 4.4 * S)
    ], u, spine_fins=True, tip_style="spade")

    return _fin_v12(sc, cid, "World Guardian", "Ancient-Dragon-Lord", arm, p, tex)


def build_all_bosses() -> list[dict[str, Any]]:
    builders = [
        build_19_ignis_hydra, build_20_glacius_leviathan,
        build_21_tempest_sovereign, build_22_obsidian_juggernaut,
        build_23_crimson_dragon_lord,
    ]
    res = []
    for fn in builders:
        clear_scene()
        info = fn(bpy.context.scene)
        res.append(info)
        print(f"V12 BOSS OK: {info['mob_id']} ({info['cuboids']} cuboids)")
    return res
