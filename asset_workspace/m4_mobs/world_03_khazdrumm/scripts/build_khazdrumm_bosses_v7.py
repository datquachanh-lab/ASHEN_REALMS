"""
ASHEN REALMS: THE ETERNAL TOWER - World 03 (Khaz Drumm — Runic Forge Fantasy)
Builds ALL 5 V7 MASTERCRAFT BOSSES (#19-#23) in Blender 5.3.1:
  #19 khazdrumm_furnace_behemoth    (V7 Mini Boss · 5.1 blk · 4-Legged Mobile Smelter-Forge Spider-Tank!)
  #20 khazdrumm_clockwork_sovereign (V7 Mini Boss · 5.4 blk · 4-Armed Brass Clockwork Emperor + Zodiac Gear-Halo!)
  #21 khazdrumm_crystal_wyrm        (V7 Mini Boss · 5.0 blk · Coiled Amethyst-Obsidian Subterranean Geode Wyrm!)
  #22 khazdrumm_anvil_warden        (V7 Mini Boss · 5.2 blk · Crowned Dwarven Ancestor-King + Twin-Headed Warhammer!)
  #23 khazdrumm_iron_colossus       (V7 WORLD GUARDIAN · 7.8 blk · THE IRON COLOSSUS Runic War-Titan!)
"""
from __future__ import annotations

import json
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

from build_valthera_mob_pilots import (  # noqa: E402
    add_angled_cuboid,
    clear_scene,
    create_armature,
    make_atlas_material,
)
from build_khazdrumm_normal_elite_v7 import _fin, _u  # noqa: E402


def _scaled_arm(sc, name, bones, s: float):
    return create_armature(sc, name, [(bn, par, (pos[0] * s, pos[1] * s, pos[2] * s)) for bn, par, pos in bones])


def _scaled_adder(sc, arm, mat, pfx, s: float):
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv, fuv=None, rot=(0, 0, 0), orig=None):
        sfp = (fp[0] * s, fp[1] * s, fp[2] * s)
        stp = (tp[0] * s, tp[1] * s, tp[2] * s)
        sorig = (orig[0] * s, orig[1] * s, orig[2] * s) if orig is not None else None
        p.append(add_angled_cuboid(sc, arm, b, f"{pfx}_{nm}", sfp, stp, mat, duv, fuv, rot_deg=rot, origin_px=sorig))
    return p, add


# ==============================================================================
# #19 Vulcan, Molten Furnace Behemoth — 4-Legged Mobile Smelter-Forge Spider-Tank (~5.1 blk!)
# ==============================================================================
def build_19_furnace_behemoth(sc):
    cid = "khazdrumm_furnace_behemoth"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.44, metallic=0.68)
    u = _u()
    S = 1.42
    arm = _scaled_arm(sc, "FurnaceBehemothV7", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 14.0)), ("chest", "body", (0, -10.0, 14.0)),
        ("neck", "chest", (0, -15.0, 15.0)), ("head", "neck", (0, -20.0, 16.0)), ("jaw", "head", (0, -23.0, 12.5)),
        ("leg_fl", "chest", (12.5, -10.5, 13.0)), ("leg_fr", "chest", (-12.5, -10.5, 13.0)),
        ("leg_bl", "body", (12.5, 10.5, 13.0)), ("leg_br", "body", (-12.5, 10.5, 13.0)),
        ("tail_base", "body", (0, 15.0, 13.0)), ("tail_tip", "tail_base", (0, 21.0, 14.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "fb7", S)

    # Colossal Chamfered Octagonal Cauldron Furnace Chassis + Glowing Molten Crucible Pool!
    add("body", "ch_c", (-12.4, -13.6, 10.2), (12.4, 13.6, 22.8), u["p1"], {"up": u["cry"]})
    add("body", "ch_x", (-14.8, -9.8, 11.2), (14.8, 9.8, 21.8), u["p2"])
    add("body", "ch_y", (-9.8, -15.6, 11.2), (9.8, 15.6, 21.8), u["p2"])
    # Open-Top Molten Slag Crucible Rim + 8 Armored Ribbed Buttresses!
    add("body", "rim_t", (-13.6, -14.6, 22.2), (13.6, 14.6, 25.4), u["gld"])
    add("body", "lava_p", (-10.6, -11.6, 23.0), (10.6, 11.6, 26.8), u["cry"])
    add("body", "lava_sp", (-4.8, -4.8, 26.4), (4.8, 4.8, 32.8), u["cap"], rot=(0, 45, 0), orig=(0, 0, 29.6))
    for i, ang in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        r = math.radians(ang)
        px, py = math.sin(r) * 14.0, -math.cos(r) * 14.4
        add("body", f"rib_{i}", (px - 2.0, py - 2.0, 12.6), (px + 2.0, py + 2.0, 26.8), u["met"] if i % 2 == 0 else u["gld"], rot=(14 * (-math.cos(r)), -14 * math.sin(r), 0), orig=(px, py, 19.6))
    # 4 Towering Cathedral Forge Smokestacks on Corners!
    for sx in (-10.4, 10.4):
        for sy in (-8.4, 8.4):
            h = 49.0 if sy > 0 else 43.0
            add("body", f"st_{int(sx)}_{int(sy)}", (sx - 2.2, sy - 2.2, 24.4), (sx + 2.2, sy + 2.2, h), u["dk"], {"up": u["cry"]}, rot=(-10 if sy > 0 else 8, 10 if sx > 0 else -10, 0), orig=(sx, sy, 25.0))
            add("body", f"str_{int(sx)}_{int(sy)}", (sx - 2.9, sy - 2.9, h - 2.6), (sx + 2.9, sy + 2.9, h - 0.2), u["gld"], rot=(-10 if sy > 0 else 8, 10 if sx > 0 else -10, 0), orig=(sx, sy, 25.0))
    # Molten Slag Cannon Maw Head!
    add("head", "maw_u", (-6.2, -25.4, 13.6), (6.2, -14.8, 21.8), u["p1"], {"north": u["face"], "up": u["gld"]})
    add("head", "maw_c", (-3.8, -26.8, 14.4), (3.8, -22.2, 19.6), u["cry"])
    add("jaw", "jaw", (-5.4, -25.0, 10.4), (5.4, -15.4, 14.0), u["met"], rot=(-16, 0, 0), orig=(0, -16.0, 13.4))
    for sgn in (-1.0, 1.0):
        add("head", f"tusk_{int(sgn)}", (5.4 * sgn - 1.1, -27.8, 12.6), (5.4 * sgn + 1.1, -20.8, 16.4), u["gld"], rot=(12, 16 * sgn, 0), orig=(5.4 * sgn, -21.2, 14.6))
    # 4 Colossal Articulated 2-Jointed Spider-Tank Iron Legs!
    for sgn, bnm, fy in ((1, "leg_fl", -10.5), (-1, "leg_fr", -10.5), (1, "leg_bl", 10.5), (-1, "leg_br", 10.5)):
        add(bnm, f"sh_{bnm}", (12.8 * sgn - 2.6, fy - 3.0, 12.2), (12.8 * sgn + 2.6, fy + 3.0, 18.6), u["gld"])
        add(bnm, f"fm_{bnm}", (13.4 * sgn, fy - 2.2, 13.6), (22.4 * sgn, fy + 2.2, 17.6), u["p1"], rot=(0, 0, 22 * sgn), orig=(13.4 * sgn, fy, 15.6))
        add(bnm, f"kn_{bnm}", (21.6 * sgn - 2.8, fy - 2.8, 14.6), (21.6 * sgn + 2.8, fy + 2.8, 20.4), u["cry"])
        add(bnm, f"tb_{bnm}", (21.6 * sgn - 2.4, fy - 2.4, 2.6), (21.6 * sgn + 2.4, fy + 2.4, 16.2), u["met"], rot=(0, 0, -14 * sgn), orig=(21.6 * sgn, fy, 15.8))
        add(bnm, f"ft_{bnm}", (20.4 * sgn - 3.6, fy - 3.8, 0.0), (20.4 * sgn + 3.6, fy + 3.8, 3.4), u["dk"], {"up": u["gld"]})
    add("tail_base", "exh", (-4.4, 14.6, 12.6), (4.4, 21.8, 19.4), u["dk"], {"south": u["cry"]})
    return _fin(sc, cid, "Mini Boss", "QUADRUPED_BEAST", arm, p, tex)


# ==============================================================================
# #20 Aurelius, Clockwork Gear-Sovereign — 4-Armed Brass Emperor + Rotating Zodiac Gear-Halo (~5.4 blk!)
# ==============================================================================
def build_20_clockwork_sovereign(sc):
    cid = "khazdrumm_clockwork_sovereign"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.82)
    u = _u()
    S = 1.40
    arm = _scaled_arm(sc, "ClockworkSovereignV7", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 18.0)), ("torso", "pelvis", (0, 0, 25.0)),
        ("head", "torso", (0, 0, 41.0)), ("arm_r", "torso", (-11.0, 0, 38.0)),
        ("weapon_r", "arm_r", (-12.0, -6.0, 24.0)), ("arm_l", "torso", (11.0, 0, 38.0)),
        ("leg_r", "pelvis", (-4.2, 0, 18.0)), ("leg_l", "pelvis", (4.2, 0, 18.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "cs7", S)

    # Sculpted Emperor Plate + 6 Angled Brass Tasset Blades!
    add("pelvis", "belt", (-7.0, -4.8, 17.6), (7.0, 4.8, 22.0), u["gld"])
    add("pelvis", "tab", (-2.8, -5.6, 5.4), (2.8, -4.4, 18.4), u["broc"], {"north": u["gld"]})
    for i, ang in enumerate((30, 90, 150, 210, 270, 330)):
        r = math.radians(ang)
        px, py = math.sin(r) * 6.4, -math.cos(r) * 4.8
        add("pelvis", f"tas_{i}", (px - 2.4, py - 1.2, 9.6), (px + 2.4, py + 1.2, 18.8), u["met"] if i % 2 == 0 else u["p1"], {"down": u["gld"]}, rot=(14 * (-math.cos(r)), -14 * math.sin(r), 0), orig=(px, py, 18.4))
    add("torso", "cuir", (-8.2, -5.2, 24.6), (8.2, 5.4, 40.6), u["p2"], {"north": u["gld"]})
    add("torso", "core", (-3.2, -6.4, 29.8), (3.2, -4.6, 36.2), u["cry"])
    # COLOSSAL 12-TOOTH ROTATING ZODIAC CLOCKWORK GEAR-HALO BEHIND BACK!
    add("torso", "ghub", (-4.8, 6.2, 34.0), (4.8, 9.2, 43.6), u["gld"])
    add("torso", "gcry", (-2.6, 5.8, 36.2), (2.6, 9.6, 41.4), u["cry"])
    for gi in range(12):
        ang = gi * 30
        r = math.radians(ang)
        gx, gz = math.sin(r) * 14.5, 38.8 + math.cos(r) * 14.5
        add("torso", f"gt_{gi}", (gx - 1.6, 6.6, gz - 3.6), (gx + 1.6, 8.6, gz + 3.6), u["gld"] if gi % 2 == 0 else u["cry"], rot=(0, 0, -ang), orig=(gx, 7.6, gz))
        if gi % 2 == 0:
            add("torso", f"gsp_{gi}", (-1.0, 7.0, 38.8), (1.0, 8.4, 53.0), u["met"], rot=(0, 0, -ang), orig=(0, 7.6, 38.8))
    # Sun-Gear Imperial Crown-Helm!
    add("head", "hlm", (-4.4, -4.6, 41.0), (4.4, 4.6, 49.8), u["p1"], {"north": u["face"], "up": u["gld"]})
    for ci, ang in enumerate((-40, -20, 0, 20, 40)):
        add("head", f"crn_{ci}", (-0.8, -5.2, 49.4), (0.8, -3.6, 57.6 if ci == 2 else 54.8), u["cry"] if ci == 2 else u["gld"], rot=(0, ang, 0), orig=(0, -4.4, 49.6))
    # 4 ARTICULATED ARMS (2 Upper Piston-Blade Arms + 2 Lower Runic-Scimitar Arms!)
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 11.2 * sgn
        # Upper Primary Arm
        add(bnm, f"sh1_{bnm}", (ax - 3.6, -4.6, 35.4), (ax + 3.6, 4.6, 41.8), u["gld"], rot=(0, 22 * sgn, 0), orig=(ax, 0, 38.4))
        add(bnm, f"ua_{bnm}", (ax - 2.4, -2.6, 24.4), (ax + 2.4, 2.6, 36.2), u["met"], rot=(14, 0, 0), orig=(ax, 0, 35.8))
        # Lower Secondary Clockwork Arm!
        add(bnm, f"sh2_{bnm}", (ax + 1.8 * sgn - 2.6, -3.2, 26.8), (ax + 1.8 * sgn + 2.6, 3.2, 31.4), u["p1"], rot=(0, 32 * sgn, 0), orig=(ax, 0, 29.0))
        add(bnm, f"la_{bnm}", (ax + 3.8 * sgn - 1.8, -6.2, 18.4), (ax + 3.8 * sgn + 1.8, -1.6, 28.4), u["gld"], rot=(26, 0, 14 * sgn), orig=(ax + 2.4 * sgn, -2.0, 28.0))
        add(bnm, f"lb_{bnm}", (ax + 4.4 * sgn - 0.9, -15.8, 17.8), (ax + 4.4 * sgn + 0.9, -5.4, 21.8), u["cry"], rot=(26, 0, 14 * sgn), orig=(ax + 2.4 * sgn, -2.0, 28.0))
    # Giant Gear-Edge Runic Greatsword in Upper Right Hand!
    wx, wy, wz = -12.0, -6.0, 24.0
    add("weapon_r", "sw_h", (wx - 1.0, wy - 1.0, wz - 12.0), (wx + 1.0, wy + 1.0, wz + 6.0), u["gld"], rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_g", (wx - 1.6, wy - 6.8, wz + 4.8), (wx + 1.6, wy + 6.8, wz + 7.6), u["gld"], rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_b", (wx - 1.0, wy - 3.6, wz + 7.2), (wx + 1.0, wy + 3.6, wz + 36.8), u["met"], rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_c", (wx - 1.2, wy - 1.4, wz + 8.6), (wx + 1.2, wy + 1.4, wz + 33.4), u["cry"], rot=(18, 0, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 4.2 * sgn
        add(bnm, f"u_{bnm}", (lx - 2.8, -3.0, 9.2), (lx + 2.8, 3.0, 18.2), u["p2"])
        add(bnm, f"kn_{bnm}", (lx - 3.2, -4.0, 7.8), (lx + 3.2, -1.6, 12.2), u["gld"])
        add(bnm, f"gr_{bnm}", (lx - 2.8, -3.2, 0.0), (lx + 2.8, 3.2, 9.6), u["met"])
    return _fin(sc, cid, "Mini Boss", "HUMANOID_MOB", arm, p, tex)


# ==============================================================================
# #21 Krystallos, Subterranean Geode Wyrm — Coiled Amethyst-Obsidian Cave Wyrm (~5.0 blk!)
# ==============================================================================
def build_21_crystal_wyrm(sc):
    cid = "khazdrumm_crystal_wyrm"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.34)
    u = _u()
    S = 1.42
    arm = _scaled_arm(sc, "CrystalWyrmV7", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 10.0)), ("torso", "pelvis", (0, -3.0, 22.0)),
        ("core_crystal", "torso", (0, -8.5, 22.0)), ("head", "torso", (0, -10.0, 42.0)),
        ("arm_r", "torso", (-11.0, -4.0, 24.0)), ("arm_l", "torso", (11.0, -4.0, 24.0)),
        ("leg_r", "pelvis", (-10.0, 0, 6.0)), ("leg_l", "pelvis", (10.0, 0, 6.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "cw7", S)

    # 8-Segment Fractured Geode Chasm Base + Ring of Giant Amethyst Crystal Spires!
    for i, ang in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        r = math.radians(ang)
        px, py = math.cos(r) * 11.5, math.sin(r) * 10.5
        bn = "leg_l" if px >= 0 else "leg_r"
        add(bn, f"cr_{i}", (px - 3.6, py - 3.6, 0.0), (px + 3.6, py + 3.6, 7.6), u["p1"], rot=(0, ang, 0), orig=(px, py, 3.8))
        add(bn, f"sp_{i}", (px * 1.2 - 1.6, py * 1.2 - 1.6, 5.4), (px * 1.2 + 1.6, py * 1.2 + 1.6, 15.8 if i % 2 == 0 else 12.2), u["cry"] if i % 2 == 0 else u["cap"], rot=(24 * math.sin(r), -24 * math.cos(r), 0), orig=(px * 1.2, py * 1.2, 6.4))
    # Towering 6-Segment S-Curved Armored Obsidian Wyrm Body + 12 Dorsal Amethyst Spires!
    segs = [
        ("pelvis", 0.0, 2.0, 6.4, 7.4, 10),
        ("pelvis", 0.0, -1.5, 13.6, 6.6, 18),
        ("torso",  0.0, -5.2, 20.8, 5.8, 12),
        ("torso",  0.0, -8.0, 28.0, 5.2, -8),
        ("torso",  0.0, -9.2, 35.0, 4.6, -18),
        ("head",   0.0, -10.8, 41.2, 4.8, -10),
    ]
    for si, (bn, cx, cy, cz, w, rx) in enumerate(segs):
        add(bn, f"b_{si}", (cx - w, cy - w, cz), (cx + w, cy + w, cz + 7.6), u["p1"] if si % 2 == 0 else u["dk"], {"north": u["gld"]}, rot=(rx, 0, 0), orig=(cx, cy, cz + 3.8))
        add(bn, f"dsp_{si}", (cx - 1.3, cy + w - 0.6, cz + 1.8), (cx + 1.3, cy + w + 5.6, cz + 6.4), u["cry"], rot=(rx - 24, 0, 0), orig=(cx, cy + w, cz + 4.0))
        for sgn in (-1.0, 1.0):
            if si in (2, 3, 4):
                add(bn, f"rib_{si}_{int(sgn)}", (cx + (w + 1.4) * sgn - 1.2, cy - 2.2, cz + 1.4), (cx + (w + 1.4) * sgn + 1.2, cy + 2.2, cz + 5.4), u["gld"], rot=(0, 22 * sgn, 0), orig=(cx + w * sgn, cy, cz + 3.4))
    add("core_crystal", "heart", (-3.4, -12.6, 22.0), (3.4, -8.8, 29.8), u["cry"])
    # Floating Amethyst Orbital Crystal Shards flanking the Wyrm!
    for sgn, bnm in ((1.0, "arm_l"), (-1.0, "arm_r")):
        add(bnm, f"orb1_{bnm}", (13.4 * sgn - 2.0, -6.0, 22.0), (13.4 * sgn + 2.0, -2.0, 32.8), u["cry"], rot=(12, 24 * sgn, 16 * sgn), orig=(13.4 * sgn, -4.0, 27.4))
        add(bnm, f"orb2_{bnm}", (16.8 * sgn - 1.4, -4.0, 31.0), (16.8 * sgn + 1.4, -1.2, 39.4), u["cap"], rot=(-12, 18 * sgn, -14 * sgn), orig=(16.8 * sgn, -2.6, 35.2))
    # Colossal Crowned Crystal-Jaw Wyrm Head!
    add("head", "sk", (-5.4, -22.8, 42.4), (5.4, -10.8, 49.8), u["p1"], {"north": u["face"], "up": u["gld"]}, rot=(8, 0, 0), orig=(0, -14.0, 46.0))
    add("head", "sn", (-3.8, -29.2, 43.2), (3.8, -22.2, 48.0), u["p2"], {"up": u["cry"]}, rot=(8, 0, 0), orig=(0, -14.0, 46.0))
    add("head", "jaw", (-4.2, -28.0, 37.6), (4.2, -13.0, 41.8), u["dk"], rot=(26, 0, 0), orig=(0, -14.0, 41.2))
    add("head", "crn_c", (-1.6, -21.0, 49.4), (1.6, -13.4, 57.6), u["cry"], rot=(-22, 0, 0), orig=(0, -17.0, 49.8))
    for sgn in (-1.0, 1.0):
        add("head", f"hrn_{int(sgn)}", (5.6 * sgn - 1.4, -17.4, 48.2), (5.6 * sgn + 1.4, -11.8, 58.4), u["cry"], rot=(-32, 26 * sgn, 0), orig=(5.6 * sgn, -14.6, 48.8))
        add("head", f"fg_{int(sgn)}", (2.4 * sgn - 0.6, -28.6, 40.2), (2.4 * sgn + 0.6, -27.2, 44.2), u["ant"])
    return _fin(sc, cid, "Mini Boss", "HEAVY_CONSTRUCT", arm, p, tex)


# ==============================================================================
# #22 Thane Brokk, Runic Anvil-Lord — Crowned Dwarven Ancestor-King + Twin-Headed Warhammer (~5.2 blk!)
# ==============================================================================
def build_22_anvil_warden(sc):
    cid = "khazdrumm_anvil_warden"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.36, metallic=0.76)
    u = _u()
    S = 1.42
    arm = _scaled_arm(sc, "AnvilWardenV7", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 16.0)), ("torso", "pelvis", (0, 0, 22.0)),
        ("head", "torso", (0, 0, 36.5)), ("arm_r", "torso", (-11.8, 0, 34.0)),
        ("weapon_r", "arm_r", (-13.0, -6.5, 20.0)), ("arm_l", "torso", (11.8, 0, 34.0)),
        ("leg_r", "pelvis", (-4.8, 0, 16.0)), ("leg_l", "pelvis", (4.8, 0, 16.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "aw7", S)

    # Stocky Royal Dwarven Ancestor-King Plate + Runic Anvil Belt + Braided Golden-Iron Beard!
    add("pelvis", "belt", (-8.2, -5.6, 15.6), (8.2, 5.6, 20.4), u["gld"])
    add("pelvis", "bkl", (-3.2, -6.6, 15.0), (3.2, -5.0, 21.0), u["cry"])
    add("pelvis", "tab", (-3.8, -6.4, 4.6), (3.8, -5.2, 16.2), u["broc"], {"north": u["gld"]})
    for sgn in (-1.0, 1.0):
        add("pelvis", f"tas1_{int(sgn)}", (6.8 * sgn - 2.4, -5.4, 9.6), (6.8 * sgn + 2.4, 5.4, 16.8), u["met"], rot=(0, 16 * sgn, 0), orig=(6.8 * sgn, 0, 16.6))
        add("pelvis", f"tas2_{int(sgn)}", (7.6 * sgn - 2.0, -4.6, 5.4), (7.6 * sgn + 2.0, 4.6, 10.4), u["gld"], rot=(0, 22 * sgn, 0), orig=(7.2 * sgn, 0, 10.2))
    add("torso", "cuir", (-9.4, -6.0, 21.6), (9.4, 6.2, 36.6), u["p1"], {"north": u["met"]})
    add("torso", "ch_c", (-3.4, -7.2, 26.8), (3.4, -5.4, 33.0), u["cry"])
    # Royal Forged Mantle + Twin Back Forge-Standards!
    add("torso", "cape", (-9.8, 6.2, 5.4), (9.8, 7.8, 35.8), u["broc"], rot=(12, 0, 0), orig=(0, 7.0, 35.2))
    for sgn in (-1.0, 1.0):
        bx = 7.6 * sgn
        add("torso", f"st_p_{int(sgn)}", (bx - 0.8, 6.4, 32.0), (bx + 0.8, 8.0, 52.0), u["gld"], rot=(10, 12 * sgn, 0), orig=(bx, 7.2, 34.0))
        add("torso", f"st_a_{int(sgn)}", (bx - 3.6, 6.0, 46.8), (bx + 3.6, 8.4, 51.6), u["cry"], rot=(10, 12 * sgn, 0), orig=(bx, 7.2, 34.0))
    # Crowned Dwarven King Helm + 3-Braid Ornate Golden-Iron Beard!
    add("head", "hlm", (-5.0, -5.2, 36.6), (5.0, 5.2, 46.2), u["met"], {"north": u["face"], "up": u["gld"]})
    add("head", "crn", (-5.6, -5.8, 44.2), (5.6, 5.8, 47.4), u["gld"])
    add("head", "crn_c", (-1.4, -6.6, 47.0), (1.4, -4.6, 53.2), u["cry"])
    add("head", "brd_c", (-2.2, -7.2, 23.6), (2.2, -5.0, 37.2), u["ant"])
    add("head", "brd_g", (-2.6, -7.6, 26.4), (2.6, -4.8, 28.4), u["gld"])
    for sgn in (-1.0, 1.0):
        add("head", f"brd_s_{int(sgn)}", (3.6 * sgn - 1.4, -6.8, 26.8), (3.6 * sgn + 1.4, -4.8, 37.2), u["ant"], rot=(0, 0, 10 * sgn), orig=(3.6 * sgn, -5.8, 36.8))
        add("head", f"hrn_{int(sgn)}", (5.6 * sgn - 1.1, -2.4, 43.8), (5.6 * sgn + 1.1, 1.4, 52.2), u["gld"], rot=(-12, 32 * sgn, 0), orig=(5.6 * sgn, -0.5, 44.2))
    # 3-Tier Anvil-Shrine Pauldrons + Articulated Gauntlets + COLOSSAL TWIN-HEADED MOLTEN WARHAMMER!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 12.2 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 4.4, -5.4, 30.8), (ax + 4.4, 5.4, 35.8), u["p2"], rot=(0, 16 * sgn, 0), orig=(ax, 0, 34.0))
        add(bnm, f"sh2_{bnm}", (ax - 3.8, -4.8, 35.0), (ax + 3.8, 4.8, 39.8), u["gld"], rot=(0, 24 * sgn, 0), orig=(ax, 0, 36.8))
        add(bnm, f"shc_{bnm}", (ax + 2.4 * sgn - 1.4, -2.2, 38.4), (ax + 2.4 * sgn + 1.4, 2.2, 44.8), u["cry"], rot=(0, 28 * sgn, 0), orig=(ax + 2.4 * sgn, 0, 39.0))
        add(bnm, f"ua_{bnm}", (ax - 3.0, -3.2, 18.6), (ax + 3.0, 3.2, 31.6), u["met"], rot=(14, 0, 0), orig=(ax, 0, 31.2))
    wx, wy, wz = -13.0, -6.5, 20.0
    add("weapon_r", "hm_s", (wx - 1.2, wy - 1.2, wz - 16.0), (wx + 1.2, wy + 1.2, wz + 28.0), u["lth"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hm_h", (wx - 4.8, wy - 10.6, wz + 20.0), (wx + 4.8, wy + 10.6, wz + 29.6), u["met"], {"up": u["gld"]}, rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hm_f1", (wx - 5.4, wy - 12.2, wz + 19.2), (wx + 5.4, wy - 9.4, wz + 30.4), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hm_f2", (wx - 5.4, wy + 9.4, wz + 19.2), (wx + 5.4, wy + 12.2, wz + 30.4), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hm_sp", (wx - 2.0, wy - 2.4, wz + 29.2), (wx + 2.0, wy + 2.4, wz + 36.2), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    # Rune-Anvil Greatshield on Left Forearm!
    add("arm_l", "shd", (15.2, -7.2, 14.0), (17.6, 5.4, 30.6), u["p1"], {"east": u["gld"]}, rot=(10, 8, 0), orig=(16.2, -1.0, 22.0))
    add("arm_l", "shdc", (17.2, -3.2, 19.4), (19.6, 1.8, 25.4), u["cry"], rot=(10, 8, 0), orig=(16.2, -1.0, 22.0))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 4.8 * sgn
        add(bnm, f"u_{bnm}", (lx - 3.2, -3.4, 8.2), (lx + 3.2, 3.4, 16.4), u["p1"])
        add(bnm, f"kn_{bnm}", (lx - 3.6, -4.6, 6.8), (lx + 3.6, -1.8, 11.4), u["gld"])
        add(bnm, f"gr_{bnm}", (lx - 3.4, -3.8, 0.0), (lx + 3.4, 3.6, 8.8), u["met"])
    return _fin(sc, cid, "Mini Boss", "HUMANOID_MOB", arm, p, tex)


# ==============================================================================
# #23 THE IRON COLOSSUS — V7 MASTERCRAFT WORLD GUARDIAN OF KHAZ DRUMM (~7.8 BLOCKS TALL!!)
# ==============================================================================
def build_23_iron_colossus(sc):
    cid = "khazdrumm_iron_colossus"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.80)
    u = _u()
    S = 1.42
    arm = _scaled_arm(sc, "IronColossusV7", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 0, 26.0)),
        ("torso", "pelvis", (0, 0, 36.0)),
        ("head", "torso", (0, -2.0, 62.0)),
        ("arm_r", "torso", (-18.5, 0, 56.0)),
        ("weapon_r", "arm_r", (-20.0, -8.0, 32.0)),
        ("arm_l", "torso", (18.5, 0, 56.0)),
        ("shield_l", "arm_l", (22.0, -6.0, 34.0)),
        ("leg_r", "pelvis", (-8.0, 0, 26.0)),
        ("leg_l", "pelvis", (8.0, 0, 26.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "ic7", S)

    # 1. COLOSSAL ARTICULATED HYDRAULIC PILLAR LEGS + BEVELED KNEE BASTIONS + TOE CLAWS!
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 8.4 * sgn
        add(bnm, f"th_{bnm}", (lx - 4.8, -5.2, 14.8), (lx + 4.8, 5.2, 27.6), u["p1"])
        add(bnm, f"hip_{bnm}", (lx + 3.2 * sgn - 2.4, -5.8, 20.4), (lx + 3.2 * sgn + 2.4, 5.8, 28.4), u["gld"], rot=(0, 18 * sgn, 0), orig=(lx, 0, 24.4))
        add(bnm, f"kn_{bnm}", (lx - 5.4, -7.2, 11.4), (lx + 5.4, -2.0, 18.2), u["gld"], rot=(-12, 0, 0), orig=(lx, -4.6, 14.8))
        add(bnm, f"knc_{bnm}", (lx - 2.4, -8.2, 13.0), (lx + 2.4, -5.8, 16.8), u["cry"], rot=(-12, 0, 0), orig=(lx, -4.6, 14.8))
        add(bnm, f"gr_{bnm}", (lx - 5.2, -5.4, 3.6), (lx + 5.2, 5.4, 15.2), u["met"])
        add(bnm, f"ft_{bnm}", (lx - 6.0, -8.4, 0.0), (lx + 6.0, 6.2, 4.6), u["dk"], {"up": u["gld"]})
        for ti, tx in enumerate((-3.8, 0.0, 3.8)):
            add(bnm, f"toe{ti}_{bnm}", (lx + tx - 1.0, -10.8, 0.0), (lx + tx + 1.0, -7.6, 3.2), u["gld"])

    # 2. HEAVY RUNED PELVIS + 6 ARTICULATED SKIRT ARMOR PLATES + ROYAL FORGE TABARD!
    add("pelvis", "pelv", (-12.2, -7.8, 25.0), (12.2, 7.8, 35.6), u["dk"], {"north": u["gld"]})
    add("pelvis", "bkl", (-4.4, -9.2, 26.6), (4.4, -6.8, 34.4), u["cry"])
    add("pelvis", "tab_u", (-4.8, -8.8, 16.0), (4.8, -7.2, 26.6), u["broc"], {"north": u["gld"]}, rot=(-8, 0, 0), orig=(0, -8.0, 26.2))
    add("pelvis", "tab_l", (-4.2, -9.6, 7.6), (4.2, -8.0, 16.8), u["broc"], {"down": u["gld"]}, rot=(-14, 0, 0), orig=(0, -8.8, 16.4))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"sk1_{int(sgn)}", (11.2 * sgn - 3.0, -7.4, 18.6), (11.2 * sgn + 3.0, 7.4, 28.4), u["met"], rot=(0, 16 * sgn, 0), orig=(11.2 * sgn, 0, 28.0))
        add("pelvis", f"sk2_{int(sgn)}", (12.4 * sgn - 2.6, -6.4, 11.4), (12.4 * sgn + 2.6, 6.4, 19.6), u["gld"], rot=(0, 24 * sgn, 0), orig=(11.8 * sgn, 0, 19.2))

    # 3. TOWERING CATHEDRAL-FORGE TORSO + BLAZING TIDAL-CROWN REACTOR + TWIN SMOKESTACKS + 12-TOOTH RUNIC GEAR HALO!
    add("torso", "core_c", (-14.2, -9.2, 35.0), (14.2, 9.6, 61.6), u["p1"], {"up": u["gld"]})
    for sgn in (-1.0, 1.0):
        add("torso", f"pec_{int(sgn)}", (3.4 * sgn if sgn > 0 else -14.8, -12.4, 44.2), (14.8 if sgn > 0 else -3.4, -6.2, 60.2), u["met"], rot=(-8, 0, 14 * sgn), orig=(9.0 * sgn, -9.2, 52.2))
        add("torso", f"pecg_{int(sgn)}", (4.0 * sgn if sgn > 0 else -13.8, -12.8, 58.0), (13.8 if sgn > 0 else -4.0, -6.6, 60.8), u["gld"], rot=(-8, 0, 14 * sgn), orig=(9.0 * sgn, -9.2, 52.2))
        add("torso", f"rib_{int(sgn)}", (7.2 * sgn - 3.2, -10.6, 36.8), (7.2 * sgn + 3.2, -6.4, 44.0), u["p2"], rot=(0, 14 * sgn, 0), orig=(7.2 * sgn, -8.4, 40.4))
    # Blazing Heart-of-the-Mountain / Tidal-Crown Chest Reactor!
    add("torso", "rct_ft", (-6.2, -13.4, 55.2), (6.2, -8.6, 57.6), u["gld"])
    add("torso", "rct_fb", (-6.2, -13.4, 43.2), (6.2, -8.6, 45.6), u["gld"])
    add("torso", "rct_fl", (4.6, -13.2, 44.8), (6.6, -8.6, 56.0), u["gld"])
    add("torso", "rct_fr", (-6.6, -13.2, 44.8), (-4.6, -8.6, 56.0), u["gld"])
    add("torso", "reactor", (-4.4, -12.8, 45.4), (4.4, -8.8, 55.4), u["cry"])
    add("torso", "gorg", (-9.4, -10.8, 59.4), (9.4, -4.4, 63.6), u["gld"], rot=(-14, 0, 0), orig=(0, -7.6, 61.4))
    # Twin Towering Cathedral Forge Smokestacks on Back (rising to z = 86px * 1.42 = 7.6 blocks!)
    for sgn in (-1.0, 1.0):
        sx = 10.6 * sgn
        add("torso", f"stk_{int(sgn)}", (sx - 3.2, 7.6, 56.0), (sx + 3.2, 14.0, 84.0), u["dk"], {"up": u["cap"]}, rot=(-14, 10 * sgn, 0), orig=(sx, 10.8, 58.0))
        add("torso", f"stkr1_{int(sgn)}", (sx - 4.0, 6.8, 70.0), (sx + 4.0, 14.8, 73.2), u["gld"], rot=(-14, 10 * sgn, 0), orig=(sx, 10.8, 58.0))
        add("torso", f"stkr2_{int(sgn)}", (sx - 4.2, 6.6, 81.2), (sx + 4.2, 15.0, 84.4), u["gld"], rot=(-14, 10 * sgn, 0), orig=(sx, 10.8, 58.0))
        add("torso", f"stkf_{int(sgn)}", (sx - 2.0, 8.8, 83.6), (sx + 2.0, 12.8, 89.2), u["cap"], rot=(-14, 10 * sgn, 0), orig=(sx, 10.8, 58.0))
    # Giant Floating Interlocking Runic Gear-Halo behind Shoulders!
    add("torso", "hhub", (-6.2, 10.4, 60.0), (6.2, 14.2, 70.4), u["gld"])
    add("torso", "hcry", (-3.2, 10.0, 62.6), (3.2, 14.6, 67.8), u["cry"])
    for ri, ang in enumerate((-75, -50, -25, 0, 25, 50, 75)):
        rlen = 24.5 if ri % 2 == 0 else 19.0
        add("torso", f"hray_{ri}", (-1.6, 11.4, 65.2), (1.6, 13.6, 65.2 + rlen), u["cry"] if ri % 2 == 0 else u["gld"], rot=(0, ang, 0), orig=(0, 12.5, 65.2))

    # 4. CROWNED DWARVEN WAR-TITAN HEAD (Visor + Iron Beard-Plate + Horned Forge Crown!)
    add("head", "hlm", (-6.8, -8.4, 62.0), (6.8, 4.4, 75.4), u["met"], {"north": u["face"], "up": u["gld"]})
    add("head", "brd", (-5.4, -9.8, 55.6), (5.4, -6.2, 64.2), u["gld"])
    add("head", "crn", (-7.6, -9.2, 72.8), (7.6, 5.2, 76.2), u["gld"])
    add("head", "crn_c", (-1.8, -10.0, 75.8), (1.8, -6.8, 84.6), u["cry"])
    for sgn in (-1.0, 1.0):
        add("head", f"hrn1_{int(sgn)}", (7.6 * sgn - 1.5, -4.6, 72.0), (7.6 * sgn + 1.5, -0.4, 82.8), u["gld"], rot=(-10, 32 * sgn, 0), orig=(7.6 * sgn, -2.5, 72.6))
        add("head", f"hrn2_{int(sgn)}", (13.4 * sgn - 1.2, -2.6, 79.4), (13.4 * sgn + 1.2, 1.0, 88.2), u["cry"], rot=(-16, 16 * sgn, 0), orig=(13.4 * sgn, -0.8, 80.0))

    # 5. 5-TIER FORTRESS SHOULDER BASTIONS + HYDRAULIC ARMS + SEISMIC PILE-DRIVER HAMMER + SIEGE SHIELD-CANNON!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 18.8 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 6.6, -8.0, 50.4), (ax + 6.6, 8.0, 56.0), u["p2"], rot=(0, 14 * sgn, 0), orig=(ax, 0, 54.4))
        add(bnm, f"sh2_{bnm}", (ax - 6.2, -7.4, 55.2), (ax + 6.2, 7.4, 61.2), u["met"], rot=(0, 22 * sgn, 0), orig=(ax, 0, 58.2))
        add(bnm, f"sh3_{bnm}", (ax - 5.4, -6.4, 60.2), (ax + 5.4, 6.4, 65.8), u["gld"], rot=(0, 30 * sgn, 0), orig=(ax, 0, 62.6))
        add(bnm, f"shc_{bnm}", (ax + 4.4 * sgn - 1.6, -2.8, 63.4), (ax + 4.4 * sgn + 1.6, 2.8, 74.2), u["cry"], rot=(0, 34 * sgn, 0), orig=(ax + 4.4 * sgn, 0, 64.0))
        add(bnm, f"ua_{bnm}", (ax - 4.4, -4.4, 41.2), (ax + 4.4, 4.4, 52.0), u["p1"])
        add(bnm, f"vam_{bnm}", (ax - 5.0, -6.2, 27.4), (ax + 5.0, 4.8, 41.8), u["met"], rot=(14, 0, 0), orig=(ax, -0.8, 40.8))
        add(bnm, f"gnt_{bnm}", (ax - 4.8, -9.6, 25.8), (ax + 4.8, -1.2, 33.2), u["dk"], rot=(14, 0, 0), orig=(ax, -5.4, 29.5))

    # Colossal Seismic Runic Pile-Driver Warhammer ("Mountainbreaker") in Right Hand!
    wx, wy, wz = -20.0, -8.0, 32.0
    add("weapon_r", "mh_s", (wx - 1.8, wy - 1.8, wz - 24.0), (wx + 1.8, wy + 1.8, wz + 42.0), u["lth"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "mh_p", (wx - 3.4, wy - 3.4, wz - 28.6), (wx + 3.4, wy + 3.4, wz - 23.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "mh_hd", (wx - 7.4, wy - 14.8, wz + 30.0), (wx + 7.4, wy + 14.8, wz + 44.6), u["met"], {"up": u["gld"]}, rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "mh_f1", (wx - 8.2, wy - 17.2, wz + 28.8), (wx + 8.2, wy - 13.4, wz + 45.8), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "mh_f2", (wx - 8.2, wy + 13.4, wz + 28.8), (wx + 8.2, wy + 17.2, wz + 45.8), u["cap"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "mh_sp", (wx - 3.0, wy - 3.4, wz + 44.0), (wx + 3.0, wy + 3.4, wz + 54.4), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))

    # Colossal Crucible Siege-Aegis Shield on Left Arm!
    sx, sy, sz = 23.5, -6.0, 34.0
    add("shield_l", "shd_c", (sx - 1.8, sy - 10.6, sz - 18.0), (sx + 1.8, sy + 10.6, sz + 20.0), u["p1"], {"east": u["gld"]}, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_t", (sx - 2.2, sy - 11.6, sz + 18.2), (sx + 2.2, sy + 11.6, sz + 22.0), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_b", (sx - 2.2, sy - 8.0, sz - 22.6), (sx + 2.2, sy + 8.0, sz - 17.2), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_cn", (sx + 1.8, sy - 5.2, sz - 5.2), (sx + 6.4, sy + 5.2, sz + 5.6), u["dk"], {"east": u["cry"]}, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_cr", (sx + 5.4, sy - 2.8, sz - 2.8), (sx + 8.0, sy + 2.8, sz + 3.2), u["cry"], rot=(8, 6, 0), orig=(sx, sy, sz))

    return _fin(sc, cid, "World Guardian", "COLOSSAL_TITAN", arm, p, tex)


def main() -> None:
    manifest = []
    for fn in (
        build_19_furnace_behemoth,
        build_20_clockwork_sovereign,
        build_21_crystal_wyrm,
        build_22_anvil_warden,
        build_23_iron_colossus,
    ):
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_W3_V7_BOSS {info['mob_id']:32s} tier={info['tier']:14s} cuboids={info['cuboids']}", flush=True)
    (MOB_ROOT / "manifests").mkdir(parents=True, exist_ok=True)
    (MOB_ROOT / "manifests" / "world_03_bosses_manifest.json").write_text(json.dumps({"bosses": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
