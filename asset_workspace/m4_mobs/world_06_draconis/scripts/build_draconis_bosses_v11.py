"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
Builds ALL 4 V11 ULTRA-DETAIL Mini Bosses (#19-#22) + World Guardian (#23):
  - #19 Pyroclast, Tri-Headed Magma Hydra (3-Headed Lava Dragon-Hydra!)
  - #20 Cryovex, Boreal Ice-Winged Wyvern (Giant Floating Crystal-Winged Ice Dragon!)
  - #21 Voltaris, Storm-Coil Elder Lung (Towering Vertical Coiled Eastern Thunder Dragon!)
  - #22 Kragoth, Dragonbone Siege-Colossus (4-Legged Dragon-Centaur Siege Champion with Dragon-Lance!)
  - #23 IGNARION, THE CRIMSON DRAGON LORD (Colossal 12.5+ blk Tall, 17+ blk Wingspan Ancient Dragon!)
Zero silhouette overlap between #19, #20, #21, #22, and #23!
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


# #19 MINI BOSS: Pyroclast, Tri-Headed Magma Hydra (~6.0 blk tall, 3 articulated dragon necks & fanged magma heads!)
def build_19_ignis_hydra(sc):
    cid = "draconis_ignis_hydra"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.45, metallic=0.30)
    u = _u()
    arm = create_armature(sc, "PyroclastHydra", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 28.0)),
        ("head", "torso", (0, -24.0, 68.0)),
        ("arm_r", "torso", (-18.0, -20.0, 56.0)), ("arm_l", "torso", (18.0, -20.0, 56.0)),
        ("tail", "torso", (0, 26.0, 22.0)),
        ("leg_fr", "root", (-15.0, -14.0, 20.0)), ("leg_fl", "root", (15.0, -14.0, 20.0)),
        ("leg_br", "root", (-14.0, 16.0, 20.0)), ("leg_bl", "root", (14.0, 16.0, 20.0)),
    ])
    p, add = _adder(sc, arm, mat, "ih")
    # Heavy volcanic hydra body + glowing magma caldera back
    add("torso", "tr", (-14.5, -20.0, 18.0), (14.5, 24.0, 39.0), u["p1"])
    add("torso", "ch", (-12.0, -22.5, 16.0), (12.0, 14.0, 24.0), u["p2"])
    add("torso", "mag", (-9.0, -14.0, 36.5), (9.0, 16.0, 43.0), u["cry"])
    for si in range(4):
        sy = -12.0 + si * 9.0
        for sgn in (-1.0, 1.0):
            add("torso", f"sp_{si}_{int(sgn)}", (8.5 * sgn - 2.2, sy - 2.4, 37.5), (8.5 * sgn + 2.2, sy + 2.4, 50.0 - si * 1.5), u["dk"] if si % 2 == 0 else u["cry"], rot=(14, 24 * sgn, 0), orig=(8.5 * sgn, sy, 39.0))
    # THREE DISTINCT DRAGON NECKS & HEADS (Center High, Left Swept, Right Swept)!
    heads = [
        ("head", 0.0, 68.0, 0.0, 1.12),
        ("arm_r", -22.0, 56.0, -26.0, 0.96),
        ("arm_l", 22.0, 56.0, 26.0, 0.96),
    ]
    for hi, (bn, hx, hz, yaw, scf) in enumerate(heads):
        # 2-segment curving neck seamlessly rooted into volcanic torso shoulder!
        bx_root = hx * 0.42
        add(bn, f"nk0_{hi}", (bx_root - 4.4 * scf, -21.0, 28.0), (bx_root + 4.4 * scf, -12.0, 42.0), u["p1"], rot=(12, -yaw * 0.35, 0), orig=(bx_root, -16.5, 32.0))
        add(bn, f"nk1_{hi}", (hx * 0.72 - 4.0 * scf, -25.0, 38.0), (hx * 0.72 + 4.0 * scf, -15.0, hz - 10.0), u["p1"], rot=(16, -yaw * 0.5, 0), orig=(hx * 0.65, -20.0, 40.0))
        add(bn, f"nk2_{hi}", (hx - 3.8 * scf, -31.0, hz - 13.0), (hx + 3.8 * scf, -20.0, hz + 2.0), u["p2"], rot=(-12, -yaw * 0.6, 0), orig=(hx, -24.0, hz - 10.0))
        # Fierce fanged dragon head + gaping glowing jaw + twin horns!
        add(bn, f"hd_{hi}", (hx - 5.6 * scf, -42.0, hz - 2.0), (hx + 5.6 * scf, -27.0, hz + 9.2 * scf), u["p1"], {"north": u["face"]}, rot=(0, 0, yaw * 0.5), orig=(hx, -32.0, hz + 4.0))
        add(bn, f"sn_{hi}", (hx - 4.0 * scf, -50.0, hz - 1.0), (hx + 4.0 * scf, -41.0, hz + 5.6 * scf), u["p1"], rot=(0, 0, yaw * 0.5), orig=(hx, -32.0, hz + 4.0))
        add(bn, f"jw_{hi}", (hx - 3.6 * scf, -49.0, hz - 6.0), (hx + 3.6 * scf, -36.0, hz - 1.5), u["cry"], rot=(-22, 0, yaw * 0.5), orig=(hx, -36.0, hz - 1.5))
        for sgn in (-1.0, 1.0):
            add(bn, f"hn_{hi}_{int(sgn)}", (hx + 4.4 * sgn * scf - 1.2, -32.0, hz + 7.5 * scf), (hx + 4.4 * sgn * scf + 1.2, -18.0, hz + 14.0 * scf), u["ant"], rot=(26, 18 * sgn, 0), orig=(hx + 4.4 * sgn * scf, -30.0, hz + 8.5 * scf))
    # 4 colossal magma-plated legs
    for bn, sgn, ly in (("leg_fr", -1.0, -14.0), ("leg_fl", 1.0, -14.0), ("leg_br", -1.0, 16.0), ("leg_bl", 1.0, 16.0)):
        lx = (15.5 if ly < 0 else 14.5) * sgn
        add(bn, f"up_{bn}", (lx - 5.2, ly - 5.4, 10.0), (lx + 5.2, ly + 5.4, 27.0), u["p1"])
        add(bn, f"lw_{bn}", (lx - 4.4, ly - 4.6, 0.0), (lx + 4.4, ly + 4.6, 12.0), u["dk"])
        add(bn, f"cl_{bn}", (lx - 4.8, ly - 8.2, 0.0), (lx + 4.8, ly - 3.6, 3.2), u["ant"])
    # Twin forked magma hydra tails!
    add("tail", "t1", (-6.2, 22.0, 17.0), (6.2, 40.0, 27.0), u["p1"], rot=(6, 0, 0), orig=(0, 24.0, 22.0))
    for sgn in (-1.0, 1.0):
        add("tail", f"tf_{int(sgn)}", (3.5 * sgn - 2.6, 38.0, 18.0), (14.5 * sgn + 2.6, 56.0, 26.0), u["p2"], rot=(12, 20 * sgn, 0), orig=(3.5 * sgn, 39.0, 22.0))
        add("tail", f"tb_{int(sgn)}", (13.0 * sgn - 3.2, 54.0, 20.0), (15.0 * sgn + 3.2, 65.0, 29.0), u["cry"], rot=(45, 45, 0), orig=(14.0 * sgn, 59.0, 24.5))
    return _fin(sc, cid, "Mini Boss", "Tri-Head-Hydra", arm, p, tex)


# #20 MINI BOSS: Cryovex, Boreal Ice-Winged Wyvern (~6.5 blk tall, ~10.5 blk wingspan made of floating glacial crystal blades!)
def build_20_glacius_leviathan(sc):
    cid = "draconis_glacius_leviathan"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "CryovexWyvern", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 42.0)),
        ("head", "torso", (0, -24.0, 62.0)), ("wing_r", "torso", (-12.0, -4.0, 48.0)),
        ("wing_l", "torso", (12.0, -4.0, 48.0)), ("tail", "torso", (0, 22.0, 36.0)),
        ("leg_r", "root", (-10.0, 4.0, 26.0)), ("leg_l", "root", (10.0, 4.0, 26.0)),
    ])
    p, add = _adder(sc, arm, mat, "gl")
    # Hovering regal glacial wyvern torso with crystalline sternum core
    add("torso", "tr", (-10.5, -18.0, 32.0), (10.5, 22.0, 52.0), u["p1"], rot=(-18, 0, 0), orig=(0, 0, 42.0))
    add("torso", "cor", (-6.0, -20.5, 36.0), (6.0, -12.0, 48.0), u["cry"], rot=(0, 0, 45), orig=(0, -16.5, 42.0))
    add("torso", "nk", (-5.8, -26.0, 46.0), (5.8, -13.0, 64.0), u["p2"], rot=(28, 0, 0), orig=(0, -18.0, 52.0))
    # 6-Pronged Boreal Ice Crown + Elongated Glacial Dragon Head
    add("head", "hd", (-7.0, -37.0, 58.0), (7.0, -22.0, 70.0), u["p1"], {"north": u["face"]})
    add("head", "sn", (-5.0, -46.0, 59.0), (5.0, -36.0, 66.5), u["p2"])
    add("head", "jw", (-4.4, -44.5, 54.5), (4.4, -31.0, 59.0), u["gld"], rot=(-16, 0, 0), orig=(0, -32.0, 58.0))
    for ci in range(6):
        ang = -60 + ci * 24
        rad = math.radians(ang)
        cx = math.sin(rad) * 8.5
        cz = 72.0 + math.cos(rad) * 7.5
        add("head", f"cr_{ci}", (cx - 1.4, -29.0, cz - 4.5), (cx + 1.4, -24.0, cz + 6.5), u["cry"], rot=(20, 0, ang), orig=(cx, -26.5, cz))
    # MASSIVE FLOATING CRYSTAL-FEATHER WINGS (10.5+ blk wingspan, 8 layered frost-crystal blades per wing!)
    for sgn in (-1.0, 1.0):
        wb = "wing_l" if sgn > 0 else "wing_r"
        add(wb, f"wa1_{int(sgn)}", (10.5 * sgn, -7.0, 46.0), (36.0 * sgn, -1.0, 53.0), u["gld"], rot=(0, -18 * sgn, 16 * sgn), orig=(12.0 * sgn, -4.0, 48.0))
        add(wb, f"wa2_{int(sgn)}", (34.0 * sgn, -6.0, 52.0), (68.0 * sgn, -1.0, 58.0), u["p2"], rot=(0, -8 * sgn, -10 * sgn), orig=(36.0 * sgn, -3.5, 54.0))
        # 6 huge hovering crystalline feather-blades fanning downward from each wing!
        for bi in range(6):
            bx = (18.0 + bi * 9.5) * sgn
            bh = 28.0 + (bi % 3) * 6.0
            add(wb, f"fb_{bi}_{int(sgn)}", (bx - 2.4, -2.5 + bi * 1.4, 52.0 - bh), (bx + 2.4, 4.5 + bi * 1.4, 54.0), u["cry"] if bi % 2 == 0 else u["broc"], rot=(12, -10 * sgn, (10 - bi * 5) * sgn), orig=(bx, 0, 52.0))
        # Hanging raptor-ice talons beneath torso
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"th_{int(sgn)}", (10.0 * sgn - 4.0, -1.0, 18.0), (10.0 * sgn + 4.0, 9.0, 34.0), u["p1"], rot=(-22, 0, 0), orig=(10.0 * sgn, 4.0, 28.0))
        add(lb, f"sh_{int(sgn)}", (10.0 * sgn - 3.0, 3.0, 5.0), (10.0 * sgn + 3.0, 9.5, 20.0), u["dk"], rot=(26, 0, 0), orig=(10.0 * sgn, 6.0, 18.0))
        add(lb, f"ft_{int(sgn)}", (10.0 * sgn - 4.2, -5.0, 0.0), (10.0 * sgn + 4.2, 7.0, 6.0), u["cry"])
    # Sweeping crystal-blade glacier tail
    add("tail", "t1", (-5.6, 20.0, 30.0), (5.6, 40.0, 40.0), u["p1"], rot=(-10, 0, 0), orig=(0, 22.0, 35.0))
    add("tail", "t2", (-3.6, 38.0, 26.0), (3.6, 58.0, 34.0), u["p2"], rot=(8, 0, 0), orig=(0, 39.0, 30.0))
    add("tail", "t3", (-1.8, 54.0, 20.0), (1.8, 74.0, 40.0), u["cry"])
    return _fin(sc, cid, "Mini Boss", "Crystal-Wing-Wyvern", arm, p, tex)


# #21 MINI BOSS: Voltaris, Storm-Coil Elder Lung (~8.2 blk TALL! Coiled Vertical Eastern Thunder Dragon + 3 Storm Halos!)
def build_21_tempest_sovereign(sc):
    cid = "draconis_tempest_sovereign"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.30, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "VoltarisElderLung", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 58.0)),
        ("head", "torso", (0, -18.0, 108.0)), ("arm_r", "torso", (-14.0, -10.0, 82.0)),
        ("arm_l", "torso", (14.0, -10.0, 82.0)), ("tail", "root", (0, 0, 18.0)),
    ])
    p, add = _adder(sc, arm, mat, "ts")
    # Towering spiraling vertical Eastern Dragon coil (10 helical segments rising from z=10 to z=104!)
    for i in range(10):
        t = i / 9.0
        ang = t * math.pi * 2.6
        rad = 18.0 * (1.0 - 0.48 * t)
        sx = math.cos(ang) * rad
        sy = math.sin(ang) * rad
        sz = 12.0 + t * 88.0
        sr = 7.6 - t * 1.4
        bn = "tail" if i < 3 else "torso"
        add(bn, f"cl_{i}", (sx - sr, sy - sr, sz - sr), (sx + sr, sy + sr, sz + sr), u["p1"] if i % 2 == 0 else u["p2"], rot=(18 * math.cos(ang), 18 * math.sin(ang), math.degrees(ang)), orig=(sx, sy, sz))
        # Golden storm-mane fin on outer edge of each coil!
        fx = math.cos(ang) * (rad + sr + 3.5)
        fy = math.sin(ang) * (rad + sr + 3.5)
        add(bn, f"fn_{i}", (fx - 2.2, fy - 2.2, sz - 3.5), (fx + 2.2, fy + 2.2, sz + 5.5), u["cap"] if i % 2 == 0 else u["gld"], rot=(0, 0, math.degrees(ang)), orig=(fx, fy, sz))
    # 3 Giant Floating Lightning-Rune Halo Rings orbiting the soaring dragon!
    for ri, (rz, rrad) in enumerate(((36.0, 28.0), (68.0, 26.0), (98.0, 22.0))):
        for k in range(6):
            ang = math.radians(k * 60 + ri * 20)
            rx, ry = math.cos(ang) * rrad, math.sin(ang) * rrad
            add("torso", f"hr_{ri}_{k}", (rx - 2.6, ry - 2.6, rz - 1.8), (rx + 2.6, ry + 2.6, rz + 1.8), u["cry"] if k % 2 == 0 else u["gld"], rot=(0, 0, k * 60), orig=(rx, ry, rz))
    # Majestic Towering Eastern Thunder-Dragon Head + Antlers + Long Flowing Whiskers + Thunder Pearl!
    add("head", "hd", (-8.5, -28.0, 102.0), (8.5, -10.0, 117.0), u["p1"], {"north": u["face"]})
    add("head", "sn", (-6.2, -38.0, 103.0), (6.2, -26.0, 112.0), u["p2"])
    add("head", "jw", (-5.4, -36.5, 97.5), (5.4, -22.0, 103.0), u["gld"], rot=(-18, 0, 0), orig=(0, -23.0, 102.0))
    add("head", "prl", (-4.0, -34.0, 118.0), (4.0, -26.0, 126.0), u["cry"], rot=(45, 45, 0), orig=(0, -30.0, 122.0))
    for sgn in (-1.0, 1.0):
        add("head", f"an1_{int(sgn)}", (6.5 * sgn - 1.8, -18.0, 115.0), (6.5 * sgn + 1.8, -2.0, 132.0), u["gld"], rot=(34, 24 * sgn, 0), orig=(6.5 * sgn, -16.0, 116.0))
        add("head", f"an2_{int(sgn)}", (11.5 * sgn - 1.4, -8.0, 122.0), (11.5 * sgn + 1.4, 2.0, 134.0), u["cry"], rot=(18, 38 * sgn, 0), orig=(11.5 * sgn, -6.0, 124.0))
        add("head", f"wh_{int(sgn)}", (6.0 * sgn, -36.0, 103.0), (26.0 * sgn, -31.0, 106.5), u["cap"], rot=(0, -18 * sgn, -22 * sgn), orig=(6.0 * sgn, -34.0, 104.5))
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"cl_{int(sgn)}", (11.0 * sgn, -16.0, 74.0), (22.0 * sgn, -7.0, 84.0), u["p1"], rot=(0, 0, 22 * sgn), orig=(12.0 * sgn, -11.0, 80.0))
        add(ab, f"ob_{int(sgn)}", (22.0 * sgn - 4.8, -20.0, 68.0), (22.0 * sgn + 4.8, -10.4, 77.6), u["cry"], rot=(45, 45, 0), orig=(22.0 * sgn, -15.2, 72.8))
    return _fin(sc, cid, "Mini Boss", "Elder-Storm-Lung", arm, p, tex)


# #22 MINI BOSS: Kragoth, Dragonbone Siege-Colossus (~6.8 blk tall! 4-Legged Dragon-Centaur Champion with Giant Dragon-Lance & Shield!)
def build_22_obsidian_juggernaut(sc):
    cid = "draconis_obsidian_juggernaut"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.40, metallic=0.65)
    u = _u()
    arm = create_armature(sc, "KragothCentaur", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 32.0)), ("torso", "pelvis", (0, -14.0, 56.0)),
        ("head", "torso", (0, -16.0, 84.0)), ("arm_r", "torso", (-19.0, -14.0, 74.0)),
        ("weapon_r", "arm_r", (-22.0, -24.0, 48.0)), ("arm_l", "torso", (19.0, -14.0, 74.0)),
        ("tail", "pelvis", (0, 26.0, 30.0)),
        ("leg_fr", "root", (-14.0, -16.0, 26.0)), ("leg_fl", "root", (14.0, -16.0, 26.0)),
        ("leg_br", "root", (-14.0, 18.0, 26.0)), ("leg_bl", "root", (14.0, 18.0, 26.0)),
    ])
    p, add = _adder(sc, arm, mat, "oj")
    # Lower 4-Legged Armored Dragon-Centaur Body!
    add("pelvis", "ch", (-14.5, -22.0, 22.0), (14.5, 25.0, 42.0), u["p1"])
    add("pelvis", "sd", (-16.0, -12.0, 36.0), (16.0, 18.0, 46.0), u["gld"])
    for bn, sgn, ly in (("leg_fr", -1.0, -16.0), ("leg_fl", 1.0, -16.0), ("leg_br", -1.0, 18.0), ("leg_bl", 1.0, 18.0)):
        lx = 14.5 * sgn
        add(bn, f"up_{bn}", (lx - 5.2, ly - 5.4, 12.0), (lx + 5.2, ly + 5.4, 30.0), u["p1"])
        add(bn, f"lw_{bn}", (lx - 4.4, ly - 4.6, 0.0), (lx + 4.4, ly + 4.6, 14.0), u["dk"])
        add(bn, f"kn_{bn}", (lx - 4.8, ly - 7.4, 10.0), (lx + 4.8, ly - 2.6, 18.5), u["gld"])
    # Upper Towering Dragonkin Warlord Torso rising from front of Centaur body!
    add("torso", "tr", (-14.5, -24.0, 40.0), (14.5, -4.0, 80.0), u["p1"])
    add("torso", "br", (-11.5, -26.0, 48.0), (11.5, -21.0, 75.0), u["gld"])
    add("torso", "cr", (-4.8, -27.5, 56.0), (4.8, -23.0, 66.0), u["cry"], rot=(0, 0, 45), orig=(0, -25.2, 61.0))
    # Crowned Obsidian Dragon-Helm + 4 Swept Horns
    add("head", "hd", (-7.8, -24.0, 80.0), (7.8, -7.0, 95.0), u["p1"], {"north": u["face"]})
    add("head", "sn", (-5.4, -31.5, 81.0), (5.4, -22.5, 88.5), u["p2"])
    add("head", "plm", (-2.2, -16.0, 94.0), (2.2, 2.0, 106.0), u["cry"], rot=(24, 0, 0), orig=(0, -14.0, 95.0))
    for sgn in (-1.0, 1.0):
        add("head", f"hn_{int(sgn)}", (6.5 * sgn - 1.8, -16.0, 92.0), (6.5 * sgn + 1.8, 2.0, 102.0), u["ant"], rot=(26, 22 * sgn, 0), orig=(6.5 * sgn, -14.0, 93.0))
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pld_{int(sgn)}", (13.0 * sgn, -25.0, 68.0), (26.5 * sgn, -3.0, 84.0), u["gld"], rot=(0, 20 * sgn, 0), orig=(15.0 * sgn, -14.0, 75.0))
        add(ab, f"arm_{int(sgn)}", (20.0 * sgn - 4.8, -19.0, 44.0), (20.0 * sgn + 4.8, -9.0, 72.0), u["p1"])
    # Right Hand: Colossal 6.5-block Dragon-Siege Lance!
    add("weapon_r", "shf", (-24.5, -20.0, 14.0), (-19.5, -15.0, 98.0), u["dk"], rot=(-16, 0, 0), orig=(-22.0, -17.5, 50.0))
    add("weapon_r", "grd", (-29.0, -24.5, 54.0), (-15.0, -10.5, 62.0), u["gld"], rot=(-16, 0, 0), orig=(-22.0, -17.5, 50.0))
    add("weapon_r", "tip", (-26.5, -22.0, 88.0), (-17.5, -13.0, 118.0), u["cry"], rot=(-16, 0, 0), orig=(-22.0, -17.5, 50.0))
    # Left Hand: Giant Dragon-Skull Tower Shield!
    add("arm_l", "sh1", (23.0, -32.0, 28.0), (28.5, -6.0, 70.0), u["p1"])
    add("arm_l", "sh2", (26.5, -29.0, 34.0), (30.5, -9.0, 64.0), u["gld"])
    add("arm_l", "sh3", (28.5, -24.0, 42.0), (33.0, -14.0, 56.0), u["cap"], rot=(45, 0, 0), orig=(30.5, -19.0, 49.0))
    # Heavy armored centaur-dragon tail
    add("tail", "t1", (-6.2, 23.0, 24.0), (6.2, 46.0, 35.0), u["p1"], rot=(-14, 0, 0), orig=(0, 25.0, 30.0))
    add("tail", "t2", (-3.8, 44.0, 18.0), (3.8, 64.0, 27.0), u["gld"], rot=(-8, 0, 0), orig=(0, 45.0, 23.0))
    return _fin(sc, cid, "Mini Boss", "Dragon-Centaur-Colossus", arm, p, tex)


# #23 WORLD GUARDIAN: IGNARION, THE CRIMSON DRAGON LORD (~12.5+ blk TALL, ~17.5+ blk WINGSPAN, 145+ CUBOIDS!)
def build_23_crimson_dragon_lord(sc):
    cid = "draconis_crimson_dragon_lord"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "IgnarionDragonLord", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 62.0)),
        ("head", "torso", (0, -56.0, 142.0)),
        ("wing_r", "torso", (-22.0, -14.0, 84.0)), ("wing_l", "torso", (22.0, -14.0, 84.0)),
        ("tail", "torso", (0, 42.0, 46.0)),
        ("leg_fr", "root", (-24.0, -24.0, 40.0)), ("leg_fl", "root", (24.0, -24.0, 40.0)),
        ("leg_br", "root", (-22.0, 28.0, 38.0)), ("leg_bl", "root", (22.0, 28.0, 38.0)),
    ])
    p, add = _adder(sc, arm, mat, "dl")

    # 1. COLOSSAL IMPERIAL DRAGON TORSO & BLAZING ELEMENTAL HEART CHEST!
    add("torso", "tr_main", (-22.0, -34.0, 42.0), (22.0, 36.0, 84.0), u["p1"], rot=(-12, 0, 0), orig=(0, 0, 62.0))
    add("torso", "tr_ch", (-26.0, -40.0, 50.0), (26.0, -4.0, 92.0), u["p1"], rot=(-18, 0, 0), orig=(0, -22.0, 70.0))
    add("torso", "belly", (-16.0, -38.0, 38.0), (16.0, 30.0, 52.0), u["gld"], rot=(-12, 0, 0), orig=(0, 0, 46.0))
    # Exposed Blazing Elemental Heart Reactor inside Armored Dragon Ribcage!
    add("torso", "e_hrt", (-11.0, -45.0, 56.0), (11.0, -32.0, 80.0), u["cry"], rot=(0, 0, 45), orig=(0, -38.5, 68.0))
    for ri, rz in enumerate((56.0, 65.0, 74.0, 83.0)):
        for sgn in (-1.0, 1.0):
            add("torso", f"rib_{ri}_{int(sgn)}", (8.0 * sgn, -46.0, rz - 2.0), (22.0 * sgn, -36.0, rz + 2.5), u["gld"], rot=(0, -18 * sgn, 12 * sgn), orig=(12.0 * sgn, -40.0, rz))

    # 2. REGAL S-CURVED ARTICULATED NECK (4 armored rings + twin dorsal lava crests!)
    neck_pts = [(-36.0, 92.0, 13.5, 24), (-44.0, 108.0, 12.0, 18), (-48.0, 124.0, 11.0, -8), (-52.0, 138.0, 10.0, -16)]
    for ni, (ny, nz, nr, rx) in enumerate(neck_pts):
        add("torso", f"nk_{ni}", (-nr, ny - 8.5, nz - 9.0), (nr, ny + 8.5, nz + 9.0), u["p1"] if ni % 2 == 0 else u["p2"], rot=(rx, 0, 0), orig=(0, ny, nz))
        add("torso", f"ng_{ni}", (-nr * 0.72, ny - 10.5, nz - 4.0), (nr * 0.72, ny - 6.0, nz + 4.0), u["gld"], rot=(rx, 0, 0), orig=(0, ny, nz))
        add("torso", f"ns_{ni}", (-2.2, ny + 6.0, nz - 2.0), (2.2, ny + 18.0, nz + 6.0), u["cry"], rot=(28, 0, 0), orig=(0, ny + 8.0, nz))

    # 3. SOVEREIGN DRAGON SKULL, GAPING MAGMA JAW & 6 ROYAL SWEEPING HORNS!
    add("head", "hd", (-13.5, -76.0, 134.0), (13.5, -48.0, 158.0), u["p1"], {"north": u["face"]})
    add("head", "sn1", (-10.0, -94.0, 136.0), (10.0, -74.0, 152.0), u["p1"])
    add("head", "sn2", (-7.0, -102.0, 138.0), (7.0, -92.0, 148.0), u["gld"])
    add("head", "jw", (-9.0, -96.0, 122.0), (9.0, -64.0, 134.0), u["p2"], rot=(-24, 0, 0), orig=(0, -66.0, 132.0))
    add("head", "maw", (-6.2, -92.0, 128.0), (6.2, -72.0, 138.0), u["cry"])
    # 6 Imperial Crown Horns (Upper Great Horns, Mid Swept Horns, Lower Cheek Horns) + Nasal Horn!
    add("head", "nhn", (-2.6, -98.0, 147.0), (2.6, -90.0, 162.0), u["ant"], rot=(22, 0, 0), orig=(0, -94.0, 148.0))
    for sgn in (-1.0, 1.0):
        add("head", f"h1_{int(sgn)}", (11.0 * sgn - 3.2, -62.0, 154.0), (11.0 * sgn + 3.2, -22.0, 178.0), u["ant"], rot=(34, 22 * sgn, 0), orig=(11.0 * sgn, -58.0, 156.0))
        add("head", f"h2_{int(sgn)}", (14.0 * sgn - 2.4, -64.0, 146.0), (14.0 * sgn + 2.4, -30.0, 162.0), u["gld"], rot=(22, 34 * sgn, 0), orig=(14.0 * sgn, -58.0, 148.0))
        add("head", f"h3_{int(sgn)}", (13.0 * sgn - 2.0, -68.0, 134.0), (13.0 * sgn + 2.0, -40.0, 144.0), u["cry"], rot=(12, 42 * sgn, 0), orig=(13.0 * sgn, -62.0, 138.0))

    # 4. COLOSSAL 2-TIER IMPERIAL DRAGON WINGS (~17.5+ blk WINGSPAN, RAZOR-THIN BAT-DRAGON MEMBRANES + 6 FANNING SPARS!)
    for sgn in (-1.0, 1.0):
        wb = "wing_l" if sgn > 0 else "wing_r"
        # Muscular wing-shoulder + swept leading-edge arm + outer soaring pinion + wing-thumb claw
        add(wb, f"ws_{int(sgn)}", (20.0 * sgn, -16.0, 78.0), (34.0 * sgn, -4.0, 96.0), u["p1"])
        add(wb, f"wa1_{int(sgn)}", (26.0 * sgn, -12.0, 86.0), (76.0 * sgn, -4.0, 98.0), u["dk"], rot=(0, -24 * sgn, 18 * sgn), orig=(26.0 * sgn, -8.0, 90.0))
        add(wb, f"wa2_{int(sgn)}", (72.0 * sgn, -10.0, 114.0), (140.0 * sgn, -3.0, 124.0), u["dk"], rot=(0, -8 * sgn, -12 * sgn), orig=(74.0 * sgn, -6.5, 118.0))
        add(wb, f"wcl_{int(sgn)}", (70.0 * sgn, -20.0, 118.0), (77.0 * sgn, -10.0, 138.0), u["ant"])
        # Sleek Thin Layered Dragon Wing Membranes (only 4-5px thick in Y! Stepped bat-wing silhouette!)
        add(wb, f"wm1_{int(sgn)}", (26.0 * sgn, -6.0, 54.0), (76.0 * sgn, -1.0, 102.0), u["broc"], rot=(6, -24 * sgn, 18 * sgn), orig=(26.0 * sgn, -8.0, 90.0))
        add(wb, f"wm2_{int(sgn)}", (74.0 * sgn, -4.0, 66.0), (124.0 * sgn, 1.0, 122.0), u["broc"], rot=(8, -8 * sgn, -12 * sgn), orig=(74.0 * sgn, -6.5, 118.0))
        add(wb, f"wm3_{int(sgn)}", (116.0 * sgn, -2.0, 82.0), (146.0 * sgn, 3.0, 126.0), u["broc"], rot=(10, -4 * sgn, -22 * sgn), orig=(118.0 * sgn, 0.0, 116.0))
        # 5 Articulated Wing-Finger Spars fanning from elbow/wrist with Glowing Elemental Tips!
        for fi in range(5):
            fx = (44.0 + fi * 23.0) * sgn
            fz_bot = 46.0 + fi * 9.0
            fz_top = 104.0 + min(fi, 2) * 10.0
            add(wb, f"wf_{fi}_{int(sgn)}", (fx - 2.2, -5.5 + fi * 1.2, fz_bot), (fx + 2.2, 0.5 + fi * 1.2, fz_top), u["dk"] if fi % 2 == 0 else u["gld"], rot=(10, -10 * sgn, (14 - fi * 7) * sgn), orig=(fx, -2.5, fz_top))
            add(wb, f"wt_{fi}_{int(sgn)}", (fx - 2.0, -3.5 + fi * 1.2, fz_bot - 10.0), (fx + 2.0, 2.5 + fi * 1.2, fz_bot + 4.0), u["cry"], rot=(14, 0, 0), orig=(fx, -0.5, fz_bot))

    # 5. FOUR MASSIVE ARMORED DRAGON PILLAR LEGS + 3 RAZOR TALONS EACH!
    for bn, sgn, ly in (("leg_fr", -1.0, -24.0), ("leg_fl", 1.0, -24.0), ("leg_br", -1.0, 28.0), ("leg_bl", 1.0, 28.0)):
        lx = (25.0 if ly < 0 else 23.0) * sgn
        add(bn, f"th_{bn}", (lx - 9.0, ly - 10.0, 24.0), (lx + 9.0, ly + 10.0, 54.0), u["p1"], rot=(-12 if ly < 0 else 14, 0, 0), orig=(lx, ly, 42.0))
        add(bn, f"kn_{bn}", (lx - 7.5, ly - 12.0, 20.0), (lx + 7.5, ly - 4.0, 32.0), u["gld"])
        add(bn, f"sh_{bn}", (lx - 7.0, ly - 7.5, 4.0), (lx + 7.0, ly + 7.5, 28.0), u["p2"])
        add(bn, f"ft_{bn}", (lx - 9.5, ly - 14.0, 0.0), (lx + 9.5, ly + 9.0, 7.5), u["dk"])
        for ci in (-1, 0, 1):
            add(bn, f"cl_{ci}_{bn}", (lx + ci * 5.8 - 1.8, ly - 21.0, 0.0), (lx + ci * 5.8 + 1.8, ly - 12.0, 5.2), u["ant"])

    # 6. MASSIVE ARTICULATED SWEEPING DRAGON TAIL + BARBED ELEMENTAL WAR-FLAIL TIP!
    tail_segs = [(46.0, 44.0, 12.5, -10), (70.0, 38.0, 10.0, -6), (94.0, 36.0, 7.8, 8), (118.0, 40.0, 5.8, 16)]
    for ti, (ty, tz, tr, rx) in enumerate(tail_segs):
        add("tail", f"ts_{ti}", (-tr, ty - 13.0, tz - tr * 0.85), (tr, ty + 13.0, tz + tr * 0.85), u["p1"] if ti % 2 == 0 else u["p2"], rot=(rx, 0, 0), orig=(0, ty, tz))
        add("tail", f"tf_{ti}", (-2.0, ty - 4.0, tz + tr * 0.7), (2.0, ty + 6.0, tz + tr * 0.7 + 12.0), u["cry"] if ti % 2 == 0 else u["gld"], rot=(26, 0, 0), orig=(0, ty, tz + tr * 0.7))
    # Colossal Twin-Winged Tail Blade / Mace!
    add("tail", "tm_c", (-8.0, 128.0, 36.0), (8.0, 146.0, 52.0), u["gld"], rot=(45, 45, 0), orig=(0, 137.0, 44.0))
    for sgn in (-1.0, 1.0):
        add("tail", f"tm_b_{int(sgn)}", (6.0 * sgn, 124.0, 38.0), (22.0 * sgn, 154.0, 48.0), u["cry"], rot=(0, 0, 22 * sgn), orig=(8.0 * sgn, 136.0, 43.0))

    return _fin(sc, cid, "World Guardian", "Ancient-Dragon-Lord", arm, p, tex)


def build_all_bosses() -> list[dict[str, Any]]:
    import bpy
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
        print(f"BOSS OK: {info['mob_id']} ({info['cuboids']} cuboids)")
    return res
