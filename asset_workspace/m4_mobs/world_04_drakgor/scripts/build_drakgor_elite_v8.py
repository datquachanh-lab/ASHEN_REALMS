"""
ASHEN REALMS: THE ETERNAL TOWER - World 04 (DRAK'GOR — Primal Tribal Fantasy)
Builds ALL 6 V8 MASTERCRAFT Elite Mobs (#13-#18) in Blender 5.3.1:
  #13 drakgor_tribal_berserker  — Twin-Cleaver Tribal Berserker (Skull Pauldrons, Ribcage Harness, Dual Bone-Cleavers)
  #14 drakgor_bone_roc          — Giant Desert Bone-Roc (16-Blade Tattered Prehistoric Wings, Skull Crest, Talons)
  #15 drakgor_mammoth_brute     — Ivory-Tusk Desert Mammoth-Bull (2 Giant Curving Tusks, Trunk, Tribal War-Saddle)
  #16 drakgor_sun_chieftain     — Sun-Totem Tribal Spirit-Caller (Feathered Sun-Disc Crown, Orbiting Skulls, Dual Staff)
  #17 drakgor_sand_basilisk     — Sandstone Spine-Basilisk (6-Legged Apex Reptile, Twin Sandstone Sail-Fins)
  #18 drakgor_sand_golem        — Carved Sandstone Totem-Sentinel (Tribal Sandstone Colossus, Bone Chains, War-Pillar)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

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
from build_drakgor_normal_v8 import _adder, _fin, _u  # noqa: E402


# #13 Twin-Cleaver Tribal Berserker (Elite · ~3.2 blocks)
def build_13_tribal_berserker(sc):
    cid = "drakgor_tribal_berserker"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.56, metallic=0.14)
    u = _u()
    arm = create_armature(sc, "TribalBerserkerV8", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 15.0)), ("torso", "pelvis", (0, 0, 22.0)),
        ("head", "torso", (0, -1.0, 35.5)), ("arm_r", "torso", (-9.6, 0, 32.5)),
        ("weapon_r", "arm_r", (-10.6, -5.0, 20.0)), ("arm_l", "torso", (9.6, 0, 32.5)),
        ("leg_r", "pelvis", (-3.8, 0, 15.0)), ("leg_l", "pelvis", (3.8, 0, 15.0)),
    ])
    p, add = _adder(sc, arm, mat, "tb")
    # Heavy beast-pelt kilt + skull belt buckle + layered bone tassets
    add("pelvis", "blt", (-6.8, -4.4, 14.2), (6.8, 4.4, 18.0), u["lth"])
    add("pelvis", "bkl", (-2.4, -5.2, 14.0), (2.4, -3.6, 18.4), u["ant"])
    add("pelvis", "tab", (-3.2, -5.0, 4.6), (3.2, -3.6, 14.8), u["broc"], rot=(-8, 0, 0), orig=(0, -4.4, 14.6))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"ts1_{int(sgn)}", (5.8 * sgn - 1.8, -4.0, 7.2), (5.8 * sgn + 1.8, 4.0, 15.0), u["lth"], rot=(0, 16 * sgn, 0), orig=(5.8 * sgn, 0, 14.8))
        add("pelvis", f"ts2_{int(sgn)}", (6.6 * sgn - 1.0, -2.6, 9.4), (6.6 * sgn + 1.0, 2.6, 14.4), u["ant"], rot=(0, 20 * sgn, 0), orig=(5.8 * sgn, 0, 14.8))
    # Massive hunched torso + beast-ribcage chest harness + tattered wolf-pelt cape + trophy rack
    add("torso", "ch", (-7.6, -4.8, 17.8), (7.6, 4.8, 35.2), u["p1"], rot=(6, 0, 0), orig=(0, 0, 26.0))
    for ri, rz in enumerate((21.4, 25.0, 28.6)):
        for sgn in (-1.0, 1.0):
            add("torso", f"rb_{ri}_{int(sgn)}", (2.0 * sgn, -5.6, rz), (7.8 * sgn, -3.8, rz + 1.8), u["ant"], rot=(6, -14 * sgn, 8 * sgn), orig=(4.6 * sgn, -4.8, rz + 0.9))
    add("torso", "cp", (-8.0, 4.8, 5.4), (8.0, 6.2, 34.8), u["dk"], rot=(12, 0, 0), orig=(0, 5.4, 34.4))
    for sgn in (-1.0, 1.0):
        add("torso", f"trp_{int(sgn)}", (5.6 * sgn - 0.8, 5.0, 31.0), (5.6 * sgn + 0.8, 6.6, 44.6), u["ant"], rot=(16, 18 * sgn, 0), orig=(5.6 * sgn, 5.8, 32.0))
        add("torso", f"tsk_{int(sgn)}", (7.0 * sgn - 1.8, 5.8, 41.2), (7.0 * sgn + 1.8, 8.8, 45.8), u["ant"])
    # Fierce Tribal Orc/Beast-Warrior Head + Jawbone Crown + 4 Tusks!
    add("head", "hd", (-4.4, -5.0, 35.2), (4.4, 4.2, 43.8), u["p1"], {"north": u["face"]})
    add("head", "hlm", (-4.8, -5.2, 40.4), (4.8, 4.6, 44.8), u["ant"])
    for sgn in (-1.0, 1.0):
        add("head", f"hr_{int(sgn)}", (4.8 * sgn - 1.0, -2.4, 42.0), (4.8 * sgn + 1.0, 1.0, 50.6), u["ant"], rot=(-20, 32 * sgn, 0), orig=(4.8 * sgn, -0.8, 42.6))
        add("head", f"fg_{int(sgn)}", (2.4 * sgn - 0.6, -6.2, 35.0), (2.4 * sgn + 0.6, -4.6, 38.6), u["ant"], rot=(18, 0, 0), orig=(2.4 * sgn, -5.0, 35.6))
    # Giant Horned Beast-Skull Pauldrons + Muscular Arms + Twin Serrated Bone-Cleavers!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 9.8 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 3.6, -4.4, 29.8), (ax + 3.6, 4.4, 36.2), u["ant"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 33.0))
        add(bnm, f"shh_{bnm}", (ax + 2.4 * sgn - 1.0, -2.2, 34.4), (ax + 2.4 * sgn + 1.0, 1.6, 42.4), u["ant"], rot=(-12, 34 * sgn, 0), orig=(ax + 2.4 * sgn, 0, 35.0))
        add(bnm, f"au_{bnm}", (ax - 2.4, -2.6, 23.6), (ax + 2.4, 2.6, 31.2), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 2.2, -5.6, 18.8), (ax + 2.2, 0.2, 24.8), u["lth"], rot=(22, 0, 0), orig=(ax, -1.2, 24.2))
        add(bnm, f"br_{bnm}", (ax - 2.5, -5.8, 19.6), (ax + 2.5, -2.4, 23.2), u["ant"], rot=(22, 0, 0), orig=(ax, -1.2, 24.2))
    # Dual Giant Serrated Jawbone Cleavers (Right on weapon_r, Left on arm_l)
    for bnm, wx, wy, wz in (("weapon_r", -10.6, -5.0, 20.0), ("arm_l", 10.6, -5.0, 20.0)):
        add(bnm, f"cl_h_{bnm}", (wx - 0.9, wy - 0.9, wz - 6.0), (wx + 0.9, wy + 0.9, wz + 16.0), u["dk"], rot=(20, 0, 0), orig=(wx, wy, wz))
        add(bnm, f"cl_b_{bnm}", (wx - 1.2, wy - 7.8, wz + 4.0), (wx + 1.2, wy - 0.4, wz + 22.8), u["ant"], rot=(20, 0, 0), orig=(wx, wy, wz))
        add(bnm, f"cl_e_{bnm}", (wx - 0.8, wy - 9.4, wz + 6.0), (wx + 0.8, wy - 7.0, wz + 20.8), u["p2"], rot=(20, 0, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.8 * sgn
        add(bnm, f"lu_{bnm}", (lx - 2.4, -2.6, 7.2), (lx + 2.4, 2.6, 15.2), u["p1"])
        add(bnm, f"ll_{bnm}", (lx - 2.2, -2.4, 0.0), (lx + 2.2, 2.4, 7.8), u["lth"])
        add(bnm, f"kn_{bnm}", (lx - 2.0, -3.4, 6.2), (lx + 2.0, -1.6, 9.6), u["ant"])
    return _fin(sc, cid, "Elite", "HUMANOID_MOB", arm, p, tex)


# #14 Armored Sandstone-Horned Desert Rhino (Elite · ~3.2 blocks · Double Curved Nose-Horn, Layered Sandstone Hide Plates!) (0% overlap with #03 Vulture!)
def build_14_sand_rhino(sc):
    cid = "drakgor_sand_rhino"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.64, metallic=0.10)
    u = _u()
    arm = create_armature(sc, "SandRhinoV9", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 5.0, 15.5)), ("chest", "body", (0, -6.5, 17.5)),
        ("neck", "chest", (0, -13.5, 17.0)), ("head", "neck", (0, -19.0, 16.5)), ("jaw", "head", (0, -23.0, 13.0)),
        ("leg_fl", "chest", (7.4, -9.5, 13.5)), ("leg_fr", "chest", (-7.4, -9.5, 13.5)),
        ("leg_bl", "body", (7.2, 9.5, 13.0)), ("leg_br", "body", (-7.2, 9.5, 13.0)),
        ("tail_base", "body", (0, 16.0, 15.0)), ("tail_tip", "tail_base", (0, 21.0, 10.5)),
    ])
    p, add = _adder(sc, arm, mat, "sr")
    # Sloped armored rhino barrel torso + overlapping chamfered sandstone plates (zero flat box!)
    add("body", "hind", (-7.6, -1.0, 9.6), (7.6, 15.8, 22.8), u["p1"], {"up": u["p2"]}, rot=(-12, 0, 0), orig=(0, 7.4, 16.2))
    add("chest", "chest", (-9.0, -13.8, 10.4), (9.0, 0.8, 26.8), u["p1"], {"up": u["p2"]}, rot=(10, 0, 0), orig=(0, -6.5, 18.6))
    # Layered chamfered sandstone shoulder & flank armor plates + tribal war-cloth banner
    for sgn in (-1.0, 1.0):
        add("chest", f"sh_pl_{int(sgn)}", (8.8 * sgn - 1.6, -12.6, 12.6), (8.8 * sgn + 1.6, -2.0, 25.2), u["p2"], rot=(8, 0, -14 * sgn), orig=(8.8 * sgn, -7.2, 19.0))
        add("body", f"hp_pl_{int(sgn)}", (7.6 * sgn - 1.4, 2.0, 11.4), (7.6 * sgn + 1.4, 13.4, 21.6), u["p2"], rot=(-10, 0, -14 * sgn), orig=(7.6 * sgn, 7.6, 16.4))
        add("body", f"bn_{int(sgn)}", (8.2 * sgn - 0.8, -1.6, 12.0), (8.2 * sgn + 0.8, 6.4, 22.6), u["broc"])
    for si, sy in enumerate((-10.0, -5.0, 0.0, 5.0, 10.0)):
        add("chest" if si < 2 else "body", f"rd_{si}", (-1.8, sy - 1.6, 25.0 if si < 2 else 21.6), (1.8, sy + 1.6, 30.8 - si * 1.1), u["ant"] if si % 2 == 0 else u["p2"], rot=(-22, 0, 0), orig=(0, sy, 24.0))
    # Massive Low-Slung Armored Rhino Skull + COLOSSAL DOUBLE-TIERED CURVED BONE NOSE-HORN!
    add("neck", "nk", (-6.2, -17.4, 12.0), (6.2, -11.4, 23.6), u["p1"], rot=(14, 0, 0), orig=(0, -14.4, 17.8))
    add("head", "sk", (-5.6, -25.4, 11.4), (5.6, -15.4, 21.6), u["p1"], {"north": u["face"], "up": u["p2"]}, rot=(16, 0, 0), orig=(0, -20.0, 16.5))
    add("head", "sn", (-4.4, -33.4, 10.6), (4.4, -24.4, 18.2), u["p2"], rot=(14, 0, 0), orig=(0, -24.0, 15.0))
    add("jaw", "jw", (-3.8, -31.8, 8.2), (3.8, -19.0, 11.6), u["dk"])
    # Giant Primary Curved Rhino Horn (2 segments!) + Secondary Rear Horn + Bone Ear-Frills!
    add("head", "rh1", (-2.0, -34.2, 16.8), (2.0, -29.2, 27.6), u["ant"], rot=(24, 0, 0), orig=(0, -31.4, 17.6))
    add("head", "rh2", (-1.3, -36.4, 26.0), (1.3, -32.4, 34.4), u["ant"], rot=(6, 0, 0), orig=(0, -34.0, 26.8))
    add("head", "rh3", (-1.5, -27.4, 18.6), (1.5, -23.8, 25.8), u["ant"], rot=(14, 0, 0), orig=(0, -25.6, 19.2))
    for sgn in (-1.0, 1.0):
        add("head", f"er_{int(sgn)}", (5.4 * sgn - 1.2, -19.0, 20.6), (5.4 * sgn + 1.2, -16.0, 26.4), u["p2"], rot=(-18, 26 * sgn, 0), orig=(5.4 * sgn, -17.4, 21.0))
        add("head", f"fr_{int(sgn)}", (6.0 * sgn - 1.0, -21.0, 14.0), (6.0 * sgn + 1.0, -16.6, 20.4), u["ant"], rot=(0, 28 * sgn, 0), orig=(5.8 * sgn, -18.8, 17.2))
    # 4 Bent Muscular Charging Legs with Armored Sandstone Knees & 3-Toed Hooves!
    for sgn, bnm, fy in ((1, "leg_fl", -9.5), (-1, "leg_fr", -9.5), (1, "leg_bl", 9.5), (-1, "leg_br", 9.5)):
        cx = 7.6 * sgn
        add(bnm, f"u_{bnm}", (cx - 2.8, fy - 3.2, 6.8), (cx + 2.8, fy + 3.2, 15.6), u["p1"], rot=(-12 if fy > 0 else 10, 0, 0), orig=(cx, fy, 14.2))
        add(bnm, f"l_{bnm}", (cx - 2.4, fy - 2.6, 0.0), (cx + 2.4, fy + 2.6, 7.6), u["dk"], rot=(12 if fy > 0 else -8, 0, 0), orig=(cx, fy, 7.0))
        add(bnm, f"kn_{bnm}", (cx - 2.6, fy - 3.8, 5.4), (cx + 2.6, fy - 1.8, 9.4), u["p2"])
        for ci, dx in enumerate((-1.6, 0.0, 1.6)):
            add(bnm, f"hv{ci}_{bnm}", (cx + dx - 0.6, fy - 4.2, 0.0), (cx + dx + 0.6, fy - 2.2, 2.2), u["ant"])
    add("tail_base", "tl", (-1.1, 15.4, 9.8), (1.1, 18.8, 16.4), u["dk"], rot=(-18, 0, 0), orig=(0, 16.0, 15.6))
    return _fin(sc, cid, "Elite", "QUADRUPED_BEAST", arm, p, tex)


# #15 Ivory-Tusk Desert Mammoth-Bull (Elite · ~3.4 blocks · Giant Curving Tusks, Trunk & War-Saddle!)
def build_15_mammoth_brute(sc):
    cid = "drakgor_mammoth_brute"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.72, metallic=0.06)
    u = _u()
    arm = create_armature(sc, "MammothBruteV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 5.0, 17.0)), ("chest", "body", (0, -6.5, 20.0)),
        ("neck", "chest", (0, -13.5, 21.5)), ("head", "neck", (0, -18.5, 22.5)), ("jaw", "head", (0, -23.5, 16.0)),
        ("leg_fl", "chest", (7.4, -9.5, 15.0)), ("leg_fr", "chest", (-7.4, -9.5, 15.0)),
        ("leg_bl", "body", (7.0, 9.5, 14.0)), ("leg_br", "body", (-7.0, 9.5, 14.0)),
        ("tail_base", "body", (0, 15.5, 16.5)), ("tail_tip", "tail_base", (0, 19.5, 11.5)),
    ])
    p, add = _adder(sc, arm, mat, "mb")
    # Towering domed woolly mammoth torso + tribal bone-spiked war-saddle!
    add("body", "hind", (-8.0, -1.5, 10.6), (8.0, 15.6, 25.4), u["p1"], {"up": u["dk"]}, rot=(-12, 0, 0), orig=(0, 7.0, 18.0))
    add("chest", "chest", (-9.6, -14.2, 11.6), (9.6, 1.0, 30.2), u["p1"], {"up": u["dk"]}, rot=(8, 0, 0), orig=(0, -6.6, 20.8))
    add("chest", "hump", (-7.4, -12.0, 27.6), (7.4, -1.0, 34.4), u["dk"], rot=(12, 0, 0), orig=(0, -6.5, 30.0))
    # Tribal leather saddle-cloth + bone rib-guards + back trophy spears
    add("body", "sad", (-9.0, -3.0, 21.6), (9.0, 10.6, 28.4), u["broc"], {"up": u["lth"]})
    for sgn in (-1.0, 1.0):
        add("body", f"fl_{int(sgn)}", (9.4 * sgn - 1.0, -2.0, 13.6), (9.4 * sgn + 1.0, 9.6, 23.4), u["broc"])
        for ri, ry in enumerate((-8.0, -3.5, 1.0, 5.5)):
            add("chest" if ri < 2 else "body", f"sp_{int(sgn)}_{ri}", (9.4 * sgn - 0.8, ry - 0.8, 22.0), (9.4 * sgn + 0.8, ry + 0.8, 29.8), u["ant"], rot=(0, 28 * sgn, 0), orig=(9.4 * sgn, ry, 23.0))
    # Huge Domed Mammoth Head + Articulated 3-Segment Trunk + 2 GIANT CURVING IVORY TUSKS!
    add("head", "sk", (-6.8, -24.4, 17.6), (6.8, -13.0, 31.8), u["p1"], {"north": u["face"], "up": u["dk"]})
    add("head", "arm_f", (-6.2, -25.6, 24.4), (6.2, -17.0, 32.8), u["ant"], rot=(14, 0, 0), orig=(0, -21.0, 28.6))
    for sgn in (-1.0, 1.0):
        add("head", f"er_{int(sgn)}", (7.6 * sgn - 1.2, -17.6, 18.6), (7.6 * sgn + 1.2, -12.4, 28.2), u["p1"], rot=(0, 28 * sgn, 0), orig=(7.0 * sgn, -15.0, 23.4))
        # 3-segment sweeping curved giant ivory tusks!
        add("head", f"tk1_{int(sgn)}", (5.4 * sgn - 1.6, -32.0, 14.8), (5.4 * sgn + 1.6, -22.0, 18.6), u["ant"], rot=(18, -16 * sgn, 0), orig=(5.4 * sgn, -22.6, 16.8))
        add("head", f"tk2_{int(sgn)}", (7.6 * sgn - 1.4, -39.2, 16.4), (7.6 * sgn + 1.4, -30.2, 20.0), u["ant"], rot=(-22, -24 * sgn, 0), orig=(7.4 * sgn, -31.0, 18.0))
        add("head", f"tk3_{int(sgn)}", (10.2 * sgn - 1.0, -40.8, 19.6), (10.2 * sgn + 1.0, -35.6, 30.4), u["ant"], rot=(-10, -14 * sgn, 0), orig=(10.0 * sgn, -38.0, 20.4))
    # 3-Segment Muscular Mammoth Trunk!
    add("jaw", "tr1", (-2.6, -28.6, 12.6), (2.6, -22.8, 20.6), u["p1"], rot=(18, 0, 0), orig=(0, -24.0, 19.6))
    add("jaw", "tr2", (-2.1, -30.4, 6.2), (2.1, -25.4, 13.8), u["p2"], rot=(10, 0, 0), orig=(0, -27.4, 13.0))
    add("jaw", "tr3", (-1.7, -33.2, 4.4), (1.7, -27.4, 8.2), u["p1"], rot=(-28, 0, 0), orig=(0, -28.0, 6.4))
    # 4 Massive Stomping Pillar Legs with Bone Bracers & Toenails
    for sgn, bnm, fy in ((1, "leg_fl", -9.5), (-1, "leg_fr", -9.5), (1, "leg_bl", 9.5), (-1, "leg_br", 9.5)):
        cx = 7.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 3.2, fy - 3.4, 7.6), (cx + 3.2, fy + 3.4, 16.6), u["p1"])
        add(bnm, f"l_{bnm}", (cx - 2.8, fy - 3.0, 0.0), (cx + 2.8, fy + 3.0, 8.4), u["dk"])
        add(bnm, f"br_{bnm}", (cx - 3.1, fy - 3.3, 4.2), (cx + 3.1, fy + 3.3, 6.8), u["ant"])
        add(bnm, f"nl_{bnm}", (cx - 2.6, fy - 4.0, 0.0), (cx + 2.6, fy - 2.6, 2.0), u["ant"])
    add("tail_base", "tl", (-1.2, 15.0, 10.6), (1.2, 18.6, 17.6), u["dk"], rot=(-18, 0, 0), orig=(0, 15.6, 17.0))
    return _fin(sc, cid, "Elite", "QUADRUPED_BEAST", arm, p, tex)


# #16 Sun-Totem Tribal Spirit-Caller (Elite · ~3.4 blocks · Giant Feathered Sun-Disc Crown & Orbiting Skulls!)
def build_16_sun_chieftain(sc):
    cid = "drakgor_sun_chieftain"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.20)
    u = _u()
    arm = create_armature(sc, "SunChieftainV8", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, 0, 22.0)),
        ("head", "torso", (0, 0, 35.0)), ("arm_r", "torso", (-8.8, 0, 32.0)),
        ("weapon_r", "arm_r", (-9.6, -4.5, 20.0)), ("arm_l", "torso", (8.8, 0, 32.0)),
        ("leg_r", "pelvis", (-3.2, 0, 14.0)), ("leg_l", "pelvis", (3.2, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "sc")
    # Layered ceremonial tribal hide robes + turquoise spirit-sash + bone belt
    add("pelvis", "blt", (-6.0, -4.0, 13.6), (6.0, 4.0, 16.8), u["gld"])
    add("pelvis", "rb_f", (-3.8, -4.8, 1.4), (3.8, -3.4, 14.2), u["broc"], {"north": u["cry"]}, rot=(-6, 0, 0), orig=(0, -4.0, 14.0))
    add("pelvis", "rb_b", (-5.4, 3.4, 1.4), (5.4, 4.8, 14.2), u["broc"], rot=(8, 0, 0), orig=(0, 4.0, 14.0))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"rb_s_{int(sgn)}", (5.4 * sgn - 1.6, -3.8, 2.2), (5.4 * sgn + 1.6, 3.8, 14.4), u["lth"], rot=(0, 10 * sgn, 0), orig=(5.4 * sgn, 0, 14.2))
    add("torso", "tr", (-6.4, -4.0, 16.4), (6.4, 4.0, 34.4), u["p1"], {"north": u["broc"]})
    add("torso", "ch_c", (-2.4, -5.0, 23.4), (2.4, -3.4, 29.0), u["cry"], rot=(0, 0, 45), orig=(0, -4.2, 26.2))
    # Colossal 9-Ray Feathered Sun-Disc & Bone Totem Halo behind back!
    for ri in range(9):
        ang = -80 + ri * 20
        r = math.radians(ang)
        hx, hz = math.sin(r) * 14.5, 34.0 + math.cos(r) * 14.5
        add("torso", f"sr_{ri}", (hx - 1.2, 4.4, hz - 5.2), (hx + 1.2, 5.8, hz + 5.2), u["broc"] if ri % 2 == 0 else u["ant"], rot=(0, 0, -ang), orig=(hx, 5.0, hz))
    # Horned Skull-Mask Head + Sun-Feather Crest
    add("head", "hd", (-4.2, -4.8, 34.6), (4.2, 4.0, 43.2), u["ant"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("head", f"h_{int(sgn)}", (4.4 * sgn - 0.9, -2.0, 41.2), (4.4 * sgn + 0.9, 1.2, 49.4), u["ant"], rot=(-20, 30 * sgn, 0), orig=(4.4 * sgn, -0.4, 41.8))
    # Arms + Orbiting Spirit Skull (Left) + Twin-Serpent Bone Spirit Staff (Right)!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 8.6 * sgn
        add(bnm, f"sh_{bnm}", (ax - 3.0, -3.6, 29.6), (ax + 3.0, 3.6, 35.0), u["ant"], rot=(0, 16 * sgn, 0), orig=(ax, 0, 32.4))
        add(bnm, f"au_{bnm}", (ax - 2.0, -2.2, 23.4), (ax + 2.0, 2.2, 30.6), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 1.8, -5.0, 18.8), (ax + 1.8, 0.2, 24.4), u["lth"], rot=(22, 0, 0), orig=(ax, -1.0, 23.8))
    add("arm_l", "orb_sk", (10.6, -8.8, 22.8), (14.8, -4.6, 27.4), u["ant"], {"north": u["cry"]})
    wx, wy, wz = -9.6, -4.5, 20.0
    add("weapon_r", "st_p", (wx - 0.9, wy - 0.9, wz - 17.0), (wx + 0.9, wy + 0.9, wz + 28.0), u["dk"], rot=(10, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c", (wx - 2.6, wy - 2.6, wz + 26.0), (wx + 2.6, wy + 2.6, wz + 31.6), u["cry"], rot=(10, 0, 45), orig=(wx, wy, wz))
    for sgn in (-1.0, 1.0):
        add("weapon_r", f"st_w{int(sgn)}", (wx + 3.4 * sgn - 0.8, wy - 1.0, wz + 23.0), (wx + 3.4 * sgn + 0.8, wy + 1.0, wz + 34.4), u["ant"], rot=(10, 24 * sgn, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.2 * sgn
        add(bnm, f"l_{bnm}", (lx - 2.0, -2.2, 0.0), (lx + 2.0, 2.2, 14.2), u["dk"])
    return _fin(sc, cid, "Elite", "HUMANOID_MOB", arm, p, tex)


# #17 Sandstone Spine-Basilisk (Elite · 6-Legged Apex Desert Reptile with Twin Sandstone Sail-Fins!)
def build_17_sand_basilisk(sc):
    cid = "drakgor_sand_basilisk"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.56, metallic=0.10)
    u = _u()
    arm = create_armature(sc, "SandBasiliskV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 9.0)), ("chest", "body", (0, -7.0, 9.5)),
        ("neck", "chest", (0, -13.5, 10.5)), ("head", "neck", (0, -18.5, 11.5)), ("jaw", "head", (0, -22.5, 9.0)),
        ("leg_fl", "chest", (7.5, -8.5, 8.5)), ("leg_fr", "chest", (-7.5, -8.5, 8.5)),
        ("leg_bl", "body", (7.5, 7.5, 8.5)), ("leg_br", "body", (-7.5, 7.5, 8.5)),
        ("tail_base", "body", (0, 15.0, 8.5)), ("tail_tip", "tail_base", (0, 28.0, 8.5)),
    ])
    p, add = _adder(sc, arm, mat, "sb")
    add("body", "bd", (-6.8, -2.5, 5.4), (6.8, 15.4, 13.6), u["p1"], {"up": u["p2"]})
    add("chest", "ch", (-7.6, -13.6, 5.8), (7.6, -1.6, 14.8), u["p1"], {"up": u["p2"]})
    # Twin Towering Sandstone & Bone Sail-Fins along the spine!
    for si, sy in enumerate((-10.5, -6.5, -2.5, 1.5, 5.5, 9.5, 13.0)):
        h = 24.4 - abs(si - 3) * 2.0
        for sgn in (-1.0, 1.0):
            add("chest" if si < 3 else "body", f"sf_{si}_{int(sgn)}", (1.8 * sgn - 0.7, sy - 1.4, 13.4), (1.8 * sgn + 0.7, sy + 1.4, h), u["ant"] if si % 2 == 0 else u["p2"], rot=(-12, 0, -14 * sgn), orig=(1.8 * sgn, sy, 13.8))
        add("chest" if si < 3 else "body", f"sm_{si}", (-1.4, sy - 1.6, 13.4), (1.4, sy + 1.6, h - 2.6), u["broc"])
    # Armored Basilisk Skull + Long Snout + Crown Spikes + Gaping Fanged Jaw!
    add("neck", "nk", (-4.8, -16.8, 7.6), (4.8, -12.0, 14.6), u["p1"])
    add("head", "sk", (-5.4, -24.4, 8.4), (5.4, -15.6, 15.4), u["p1"], {"north": u["face"], "up": u["ant"]})
    add("head", "sn", (-3.8, -31.0, 9.0), (3.8, -23.8, 13.8), u["p2"])
    add("jaw", "jw", (-3.6, -30.2, 6.2), (3.6, -18.0, 9.0), u["dk"], rot=(-14, 0, 0), orig=(0, -18.6, 8.4))
    for sgn in (-1.0, 1.0):
        add("head", f"fg_{int(sgn)}", (2.4 * sgn - 0.6, -29.8, 7.0), (2.4 * sgn + 0.6, -28.6, 10.2), u["ant"])
        add("head", f"hr_{int(sgn)}", (5.0 * sgn - 1.0, -19.0, 14.4), (5.0 * sgn + 1.0, -15.4, 22.4), u["ant"], rot=(-30, 22 * sgn, 0), orig=(5.0 * sgn, -17.2, 14.8))
    # 6 Powerful Sprawler Reptile Legs (front, mid, rear)
    for sgn in (-1.0, 1.0):
        for li, ly in enumerate((-9.0, -0.5, 8.0)):
            bnm = ("leg_fl" if sgn > 0 else "leg_fr") if li < 2 else ("leg_bl" if sgn > 0 else "leg_br")
            add(bnm, f"u_{int(sgn)}_{li}", (7.2 * sgn, ly - 2.0, 5.4), (13.0 * sgn, ly + 2.0, 9.8), u["p1"], rot=(0, 0, -16 * sgn), orig=(7.4 * sgn, ly, 7.6))
            add(bnm, f"l_{int(sgn)}_{li}", (11.2 * sgn, ly - 1.8, 0.0), (14.4 * sgn, ly + 1.8, 7.2), u["dk"])
            add(bnm, f"cl_{int(sgn)}_{li}", (11.0 * sgn, ly - 4.4, 0.0), (14.6 * sgn, ly - 1.4, 2.0), u["ant"])
    # Sweeping Spiked Basilisk Tail!
    add("tail_base", "t1", (-4.4, 14.6, 6.0), (4.4, 28.4, 11.8), u["p1"])
    add("tail_tip", "t2", (-2.8, 27.6, 6.4), (2.8, 41.4, 10.6), u["p2"])
    for ti, ty in enumerate((19.0, 25.0, 31.0, 37.0)):
        add("tail_base" if ti < 2 else "tail_tip", f"tsp_{ti}", (-1.0, ty - 1.2, 10.2), (1.0, ty + 1.2, 15.8 - ti * 0.6), u["ant"], rot=(-24, 0, 0), orig=(0, ty, 10.6))
    return _fin(sc, cid, "Elite", "QUADRUPED_BEAST", arm, p, tex)


# #18 Carved Sandstone Totem-Sentinel (Elite · ~3.6 blocks · Tribal Sandstone Colossus with Bone Chains & Greatclub!)
def build_18_sand_golem(sc):
    cid = "drakgor_sand_golem"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.68, metallic=0.10)
    u = _u()
    arm = create_armature(sc, "SandGolemV8", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, 0, 24.0)),
        ("core_crystal", "torso", (0, -6.5, 28.0)), ("head", "torso", (0, -1.0, 39.0)),
        ("arm_r", "torso", (-12.5, 0, 34.0)), ("arm_l", "torso", (12.5, 0, 34.0)),
        ("leg_r", "pelvis", (-5.4, 0, 14.0)), ("leg_l", "pelvis", (5.4, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "sg")
    # Carved stepped sandstone waist + sun-amber heart core + massive carved boulder torso
    add("pelvis", "plv", (-8.0, -5.6, 13.0), (8.0, 5.6, 19.4), u["p2"])
    add("pelvis", "tab", (-3.8, -6.4, 4.4), (3.8, -4.8, 15.6), u["broc"])
    add("torso", "ch1", (-10.6, -6.8, 19.0), (10.6, 6.8, 38.4), u["p1"], {"north": u["p2"]})
    add("torso", "ch2", (-8.4, -7.8, 22.4), (8.4, 7.8, 35.6), u["p2"])
    add("core_crystal", "core", (-4.0, -9.2, 24.8), (4.0, -6.2, 32.8), u["cry"], rot=(0, 0, 45), orig=(0, -7.6, 28.8))
    # Giant carved sandstone obelisk shoulders + crossed beast-bone tusks on back!
    for sgn in (-1.0, 1.0):
        add("torso", f"bkt_{int(sgn)}", (7.6 * sgn - 1.6, 6.4, 24.0), (7.6 * sgn + 1.6, 10.0, 45.6), u["ant"], rot=(14, 24 * sgn, 0), orig=(7.6 * sgn, 7.6, 26.0))
    # Carved Tribal Tiki-Stone Head + Sandstone Crown!
    add("head", "hd", (-5.6, -6.0, 38.0), (5.6, 5.2, 48.0), u["p1"], {"north": u["face"]})
    for ci, cx in enumerate((-4.4, 0.0, 4.4)):
        add("head", f"cr_{ci}", (cx - 1.4, -4.2, 47.4), (cx + 1.4, 2.8, 55.4 if ci == 1 else 52.4), u["ant"] if ci == 1 else u["p2"])
    # Massive Sandstone & Bone Arms + Giant Carved Totem War-Pillar Club (Right Arm)!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 12.6 * sgn
        add(bnm, f"sh_{bnm}", (ax - 4.4, -5.6, 30.8), (ax + 4.4, 5.6, 40.4), u["p2"], rot=(0, 14 * sgn, 0), orig=(ax, 0, 35.6))
        add(bnm, f"shs_{bnm}", (ax + 2.6 * sgn - 1.2, -1.8, 38.4), (ax + 2.6 * sgn + 1.2, 1.8, 46.8), u["ant"], rot=(0, 26 * sgn, 0), orig=(ax + 2.6 * sgn, 0, 39.0))
        add(bnm, f"au_{bnm}", (ax - 3.2, -3.4, 20.6), (ax + 3.2, 3.4, 31.8), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 3.6, -5.2, 10.6), (ax + 3.6, 3.2, 21.8), u["p2"], {"north": u["cry"]})
    # Giant Carved Sandstone & Bone-Spiked Totem Club in Right Fist!
    add("arm_r", "cl_h", (-14.0, -9.0, 6.0), (-11.4, -6.4, 26.0), u["dk"], rot=(24, 0, 0), orig=(-12.7, -7.7, 14.0))
    add("arm_r", "cl_b", (-16.2, -15.6, 16.0), (-9.2, -8.6, 36.4), u["p2"], {"north": u["cry"]}, rot=(24, 0, 0), orig=(-12.7, -7.7, 14.0))
    for si, sz in enumerate((20.0, 26.0, 32.0)):
        add("arm_r", f"cls_{si}", (-18.4, -13.2, sz), (-7.0, -11.0, sz + 2.2), u["ant"], rot=(24, 0, 0), orig=(-12.7, -7.7, 14.0))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 5.4 * sgn
        add(bnm, f"lu_{bnm}", (lx - 3.4, -3.6, 6.8), (lx + 3.4, 3.6, 15.0), u["p1"])
        add(bnm, f"ll_{bnm}", (lx - 3.8, -4.4, 0.0), (lx + 3.8, 4.0, 7.6), u["p2"])
    return _fin(sc, cid, "Elite", "HEAVY_CONSTRUCT", arm, p, tex)


def main() -> None:
    manifest = []
    for fn in (
        build_13_tribal_berserker,
        build_14_sand_rhino,
        build_15_mammoth_brute,
        build_16_sun_chieftain,
        build_17_sand_basilisk,
        build_18_sand_golem,
    ):
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_W4_E {info['mob_id']:30s} cuboids={info['cuboids']}", flush=True)


if __name__ == "__main__":
    main()
