"""
ASHEN REALMS: THE ETERNAL TOWER - World 05 (NOCTHARIS — Gothic Dark Fantasy)
Builds ALL 6 V10 ULTRA-DETAIL Elite Mobs (#13-#18) in Blender 5.3.1:
  #13 noctharis_death_knight       — Rusted Dread-Knight (Spiked Gothic Plate, Horned Greathelm, Runic Greatsword)
  #14 noctharis_necromancer        — Ossuary Soul-Necromancer (4 Orbiting Soul-Skulls, Floating Grimoire, Rib Staff)
  #15 noctharis_flesh_abomination  — Stitched Crypt Abomination (Exposed Soul-Furnace Belly, Iron Cage Shoulder, Cleaver)
  #16 noctharis_phantom_steed      — Headless Nightmare Charger (Armored Undead Warhorse, Flaming Violet Mane & Hooves)
  #17 noctharis_iron_executioner   — Gibbet Cage-Warden (Hanging Iron Corpse-Cage on Back, Iron Mask, Hooked Halberd)
  #18 noctharis_crypt_vampire      — Crimson Nosferatu Lord (Flared Bat-Collar, Floating Blood-Chalice, Shadow Cloak)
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
from build_noctharis_normal_v10 import _adder, _fin, _u  # noqa: E402


# #13 Rusted Dread-Knight (Elite · ~3.4 blocks · Spiked Gothic Armor, Horned Greathelm & Runic Greatsword!)
def build_13_death_knight(sc):
    cid = "noctharis_death_knight"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.68)
    u = _u()
    arm = create_armature(sc, "DeathKnightV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 15.0)), ("torso", "pelvis", (0, 0, 23.0)),
        ("head", "torso", (0, 0, 36.0)), ("arm_r", "torso", (-9.4, 0, 33.5)),
        ("weapon_r", "arm_r", (-10.4, -5.5, 21.0)), ("arm_l", "torso", (9.4, 0, 33.5)),
        ("leg_r", "pelvis", (-3.8, 0, 15.0)), ("leg_l", "pelvis", (3.8, 0, 15.0)),
    ])
    p, add = _adder(sc, arm, mat, "dk")
    add("pelvis", "blt", (-6.6, -4.4, 14.4), (6.6, 4.4, 18.0), u["gld"])
    add("pelvis", "bkl", (-2.2, -5.2, 14.0), (2.2, -3.6, 18.4), u["cry"], rot=(0, 0, 45), orig=(0, -4.4, 16.2))
    add("pelvis", "tab", (-3.2, -5.0, 3.6), (3.2, -3.6, 15.0), u["broc"], rot=(-6, 0, 0), orig=(0, -4.4, 14.8))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"ts1_{int(sgn)}", (5.8 * sgn - 1.8, -4.0, 6.4), (5.8 * sgn + 1.8, 4.0, 15.2), u["p1"], rot=(0, 16 * sgn, 0), orig=(5.8 * sgn, 0, 15.0))
        add("pelvis", f"ts2_{int(sgn)}", (6.6 * sgn - 1.0, -2.6, 8.6), (6.6 * sgn + 1.0, 2.6, 14.4), u["gld"], rot=(0, 20 * sgn, 0), orig=(5.8 * sgn, 0, 15.0))
    # Fluted Gothic Plate Cuirass + Glowing Soul-Ribs + Tattered Crimson-Black Cloak + Spiked Gorget!
    add("torso", "cr", (-7.4, -4.8, 17.8), (7.4, 4.8, 35.4), u["p1"], {"north": u["p2"]})
    add("torso", "grg", (-6.2, -5.4, 33.0), (6.2, 5.2, 36.6), u["met"])
    add("torso", "core", (-2.4, -5.8, 24.4), (2.4, -4.0, 30.8), u["cry"], rot=(0, 0, 45), orig=(0, -4.8, 27.6))
    for ri, rz in enumerate((21.6, 25.4, 29.2)):
        for sgn in (-1.0, 1.0):
            add("torso", f"rb_{ri}_{int(sgn)}", (2.2 * sgn, -5.6, rz), (7.4 * sgn, -4.0, rz + 1.4), u["gld"], rot=(0, -14 * sgn, 6 * sgn), orig=(4.8 * sgn, -4.8, rz + 0.7))
    add("torso", "cp", (-8.2, 4.8, 3.6), (8.2, 6.2, 35.0), u["broc"], rot=(12, 0, 0), orig=(0, 5.4, 34.4))
    # Horned Gothic Greathelm with Glowing Visor Slit & Crown Spikes!
    add("head", "hlm", (-4.4, -4.8, 35.6), (4.4, 4.6, 44.6), u["p1"], {"north": u["face"]})
    add("head", "cr_c", (-1.0, -5.4, 44.0), (1.0, 4.8, 49.0), u["gld"], rot=(-12, 0, 0), orig=(0, 0, 44.4))
    for sgn in (-1.0, 1.0):
        add("head", f"h1_{int(sgn)}", (4.8 * sgn - 1.0, -2.4, 42.6), (4.8 * sgn + 1.0, 1.0, 52.4), u["ant"], rot=(-18, 28 * sgn, 0), orig=(4.8 * sgn, -0.6, 43.2))
        add("head", f"h2_{int(sgn)}", (7.6 * sgn - 0.8, -1.6, 49.4), (7.6 * sgn + 0.8, 0.8, 56.4), u["cry"], rot=(-6, -12 * sgn, 0), orig=(7.6 * sgn, -0.4, 50.0))
    # Spiked Gothic Pauldrons + Gauntleted Arms + Colossal Runic Soul-Greatsword!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 9.4 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 3.6, -4.4, 30.2), (ax + 3.6, 4.4, 36.6), u["p2"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 33.4))
        add(bnm, f"sh_s_{bnm}", (ax + 2.4 * sgn - 0.9, -1.6, 35.2), (ax + 2.4 * sgn + 0.9, 1.6, 43.2), u["gld"], rot=(0, 32 * sgn, 0), orig=(ax + 2.4 * sgn, 0, 35.8))
        add(bnm, f"au_{bnm}", (ax - 2.3, -2.4, 24.0), (ax + 2.3, 2.4, 31.4), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 2.4, -5.6, 19.0), (ax + 2.4, 0.4, 25.0), u["met"], rot=(20, 0, 0), orig=(ax, -1.2, 24.4))
    wx, wy, wz = -10.4, -5.5, 21.0
    add("weapon_r", "sw_h", (wx - 0.9, wy - 0.9, wz - 8.0), (wx + 0.9, wy + 0.9, wz + 2.0), u["dk"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_g", (wx - 1.4, wy - 6.8, wz + 1.0), (wx + 1.4, wy + 6.8, wz + 3.6), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_b", (wx - 1.1, wy - 3.0, wz + 3.2), (wx + 1.1, wy + 3.0, wz + 33.0), u["met"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_r", (wx - 1.3, wy - 1.0, wz + 5.0), (wx + 1.3, wy + 1.0, wz + 29.0), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.8 * sgn
        add(bnm, f"lu_{bnm}", (lx - 2.4, -2.6, 7.2), (lx + 2.4, 2.6, 15.2), u["p1"])
        add(bnm, f"ll_{bnm}", (lx - 2.4, -2.6, 0.0), (lx + 2.4, 2.6, 7.8), u["met"])
        add(bnm, f"kn_{bnm}", (lx - 2.2, -3.8, 6.2), (lx + 2.2, -1.6, 10.0), u["gld"])
    return _fin(sc, cid, "Elite", "HUMANOID_MOB", arm, p, tex)


# #14 Ossuary Soul-Necromancer (Elite · ~3.4 blocks · 4 Orbiting Soul-Skulls, Floating Grimoire & Rib-Staff!)
def build_14_necromancer(sc):
    cid = "noctharis_necromancer"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.44, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "NecromancerV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, 0, 22.0)),
        ("head", "torso", (0, 0, 35.0)), ("arm_r", "torso", (-8.6, 0, 32.0)),
        ("weapon_r", "arm_r", (-9.6, -4.5, 20.0)), ("arm_l", "torso", (8.6, 0, 32.0)),
        ("leg_r", "pelvis", (-3.0, 0, 14.0)), ("leg_l", "pelvis", (3.0, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "nc")
    add("pelvis", "rb", (-6.0, -4.2, 1.4), (6.0, 4.2, 16.4), u["p1"])
    add("pelvis", "st", (-3.2, -5.0, 1.2), (3.2, -3.4, 16.6), u["broc"], {"north": u["cry"]})
    add("torso", "tr", (-6.2, -3.8, 16.0), (6.2, 3.8, 34.4), u["p1"], {"north": u["broc"]})
    add("torso", "core", (-2.4, -4.8, 23.0), (2.4, -3.2, 29.0), u["cry"], rot=(0, 0, 45), orig=(0, -4.0, 26.0))
    # Towering Jagged Gothic Rib-Collar Arch & 4 Orbiting Flaming Soul-Skulls!
    for ci, ang in enumerate((-60, -30, 0, 30, 60)):
        r = math.radians(ang)
        add("torso", f"rc_{ci}", (math.sin(r) * 8.4 - 1.1, 3.4, 31.0), (math.sin(r) * 8.4 + 1.1, 5.2, 46.6 if ci == 2 else 43.4), u["ant"] if ci % 2 == 0 else u["met"], rot=(-16, ang, 0), orig=(math.sin(r) * 8.4, 4.2, 32.0))
    for si, ang in enumerate((30, 120, 210, 300)):
        r = math.radians(ang)
        sx, sy = math.cos(r) * 12.0, math.sin(r) * 10.0
        add("torso", f"osk_{si}", (sx - 1.8, sy - 1.8, 28.0 + (si % 2) * 5.0), (sx + 1.8, sy + 1.8, 32.2 + (si % 2) * 5.0), u["ant"], {"north": u["cry"]})
    # Skull-Crowned Hooded Head
    add("head", "sk", (-3.8, -4.4, 34.6), (3.8, 3.8, 42.8), u["ant"], {"north": u["face"]})
    add("head", "hd", (-4.8, -5.4, 39.6), (4.8, 5.2, 44.4), u["p1"], rot=(-10, 0, 0), orig=(0, 0, 42.0))
    add("head", "cr", (-1.4, -5.0, 44.0), (1.4, 1.0, 49.4), u["gld"])
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 8.4 * sgn
        add(bnm, f"sh_{bnm}", (ax - 3.0, -3.6, 29.6), (ax + 3.0, 3.6, 35.0), u["ant"], rot=(0, 16 * sgn, 0), orig=(ax, 0, 32.4))
        add(bnm, f"au_{bnm}", (ax - 1.9, -2.0, 23.4), (ax + 1.9, 2.0, 30.6), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 1.8, -5.2, 18.8), (ax + 1.8, 0.2, 24.4), u["broc"], rot=(22, 0, 0), orig=(ax, -1.0, 23.8))
    # Floating Open Soul-Grimoire above Left Hand + Giant Bone-Rib Necromancer Staff in Right!
    add("arm_l", "gr_l", (8.8, -9.8, 24.0), (13.2, -5.2, 25.4), u["broc"], rot=(18, 0, 22), orig=(11.0, -7.5, 24.6))
    add("arm_l", "gr_r", (12.8, -9.8, 24.0), (17.2, -5.2, 25.4), u["broc"], rot=(18, 0, -22), orig=(15.0, -7.5, 24.6))
    add("arm_l", "gr_c", (11.6, -8.8, 26.0), (14.4, -6.2, 29.2), u["cry"], rot=(0, 0, 45), orig=(13.0, -7.5, 27.6))
    wx, wy, wz = -9.6, -4.5, 20.0
    add("weapon_r", "st_p", (wx - 0.9, wy - 0.9, wz - 17.0), (wx + 0.9, wy + 0.9, wz + 28.0), u["dk"], rot=(10, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_o", (wx - 2.6, wy - 2.6, wz + 26.0), (wx + 2.6, wy + 2.6, wz + 31.8), u["cry"], rot=(10, 0, 45), orig=(wx, wy, wz))
    for sgn in (-1.0, 1.0):
        add("weapon_r", f"st_r{int(sgn)}", (wx + 3.4 * sgn - 0.8, wy - 1.0, wz + 22.0), (wx + 3.4 * sgn + 0.8, wy + 1.0, wz + 35.0), u["ant"], rot=(10, 24 * sgn, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.0 * sgn
        add(bnm, f"l_{bnm}", (lx - 1.8, -2.0, 0.0), (lx + 1.8, 2.0, 14.2), u["dk"])
    return _fin(sc, cid, "Elite", "HUMANOID_MOB", arm, p, tex)


# #15 Stitched Crypt Abomination (Elite · ~3.6 blocks · Asymmetrical Hulking Undead, Soul-Furnace Belly & Iron Cage Shoulder!)
def build_15_flesh_abomination(sc):
    cid = "noctharis_flesh_abomination"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.64, metallic=0.34)
    u = _u()
    arm = create_armature(sc, "FleshAbominationV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, -1.0, 24.0)),
        ("core_crystal", "torso", (0, -7.0, 24.0)), ("head", "torso", (-1.5, -4.0, 38.0)),
        ("arm_r", "torso", (-13.0, 0, 34.0)), ("arm_l", "torso", (12.5, 0, 33.0)),
        ("leg_r", "pelvis", (-5.6, 0, 14.0)), ("leg_l", "pelvis", (5.6, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "fa")
    add("pelvis", "plv", (-8.8, -6.0, 12.6), (8.8, 6.0, 19.6), u["broc"])
    add("torso", "tr", (-11.0, -7.2, 18.8), (11.0, 7.2, 37.8), u["p1"], rot=(8, 0, 0), orig=(0, 0, 28.0))
    # Glowing Exposed Plague-Soul Belly Cage with 4 Iron Bars!
    add("core_crystal", "bl", (-6.0, -8.8, 19.8), (6.0, -5.2, 29.8), u["cry"])
    for bx in (-4.4, -1.5, 1.5, 4.4):
        add("core_crystal", f"br_{int(bx*10)}", (bx - 0.6, -9.6, 19.2), (bx + 0.6, -7.8, 30.6), u["met"])
    # Asymmetrical Iron Corpse-Cage bolted onto Left Shoulder + Iron Hook Spikes on Back!
    add("torso", "cg_b", (4.0, -5.6, 37.0), (13.6, 4.0, 39.2), u["met"])
    add("torso", "cg_t", (4.4, -5.2, 46.8), (13.2, 3.6, 48.8), u["met"])
    add("torso", "cg_sk", (6.8, -2.8, 39.0), (10.8, 1.2, 44.0), u["ant"], {"north": u["cry"]})
    for cx in (4.8, 12.8):
        for cy in (-4.8, 3.2):
            add("torso", f"cb_{int(cx)}_{int(cy)}", (cx - 0.5, cy - 0.5, 38.8), (cx + 0.5, cy + 0.5, 47.4), u["dk"])
    # Sunken Stitched Head with Iron Bolts
    add("head", "hd", (-5.2, -8.0, 36.8), (2.8, 0.2, 44.6), u["p1"], {"north": u["face"]})
    add("head", "blt", (-6.8, -4.6, 40.0), (4.4, -3.2, 41.6), u["met"])
    # Asymmetrical Arms: Giant Rusted Meat-Cleaver grafted onto Right Arm + Massive Hooked Chain Fist on Left!
    add("arm_r", "au_r", (-16.2, -3.6, 21.0), (-9.8, 3.6, 35.4), u["p1"])
    add("arm_r", "al_r", (-16.8, -5.6, 11.4), (-9.6, 3.4, 22.4), u["met"])
    add("arm_r", "clv", (-14.8, -16.6, 6.0), (-11.6, -4.0, 26.4), u["met"], {"north": u["gld"]}, rot=(18, 0, 0), orig=(-13.2, -5.0, 16.0))
    add("arm_l", "au_l", (9.6, -3.4, 20.6), (15.6, 3.4, 34.4), u["p1"])
    add("arm_l", "al_l", (9.2, -5.8, 10.6), (16.4, 3.2, 21.8), u["p2"])
    add("arm_l", "hk", (11.6, -12.8, 9.6), (14.2, -5.0, 16.8), u["gld"], rot=(26, 0, 0), orig=(12.8, -5.6, 14.0))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 5.6 * sgn
        add(bnm, f"lu_{bnm}", (lx - 3.6, -3.8, 6.8), (lx + 3.6, 3.8, 15.0), u["p1"])
        add(bnm, f"ll_{bnm}", (lx - 3.8, -4.4, 0.0), (lx + 3.8, 4.2, 7.6), u["met"])
    return _fin(sc, cid, "Elite", "HEAVY_CONSTRUCT", arm, p, tex)


# #16 Headless Nightmare Charger (Elite · ~3.0 blocks · Armored Skeletal Undead Warhorse with Flaming Violet Mane!)
def build_16_phantom_steed(sc):
    cid = "noctharis_phantom_steed"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.40, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "PhantomSteedV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.5, 19.0)), ("chest", "body", (0, -6.5, 20.5)),
        ("neck", "chest", (0, -13.0, 26.0)), ("head", "neck", (0, -17.0, 34.0)), ("jaw", "head", (0, -21.0, 30.0)),
        ("leg_fl", "chest", (5.4, -9.5, 18.0)), ("leg_fr", "chest", (-5.4, -9.5, 18.0)),
        ("leg_bl", "body", (5.4, 9.5, 18.0)), ("leg_br", "body", (-5.4, 9.5, 18.0)),
        ("tail_base", "body", (0, 15.0, 21.0)), ("tail_tip", "tail_base", (0, 22.0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "ps")
    # Armored Gothic Barding Horse Body + Exposed Rib-Core + Torn War-Caparison!
    add("body", "bd", (-6.2, -2.0, 14.0), (6.2, 15.2, 25.0), u["p1"], {"up": u["broc"]})
    add("chest", "ch", (-7.0, -13.8, 14.6), (7.0, -0.8, 26.4), u["p1"], {"north": u["met"]})
    add("chest", "brd_f", (-7.4, -14.8, 14.8), (7.4, -8.4, 24.4), u["met"], {"north": u["cry"]})
    for sgn in (-1.0, 1.0):
        add("body", f"cap_{int(sgn)}", (6.6 * sgn - 1.0, -2.0, 10.6), (6.6 * sgn + 1.0, 14.4, 23.6), u["broc"])
    # High Arched Horse Neck + Blazing Violet Spectral Mane + Armored Horse-Skull Chanfron!
    add("neck", "nk", (-3.8, -16.8, 21.0), (3.8, -9.4, 34.8), u["p1"], rot=(24, 0, 0), orig=(0, -13.0, 27.8))
    for mi, mz in enumerate((24.0, 28.0, 32.0, 36.0)):
        add("neck", f"mn_{mi}", (-1.4, -11.4 - mi * 1.4, mz), (1.4, -6.2 - mi * 1.4, mz + 4.8), u["cry"] if mi % 2 == 0 else u["cap"], rot=(-28, 0, 0), orig=(0, -9.4 - mi * 1.4, mz + 1.0))
    add("head", "sk", (-3.8, -24.4, 31.0), (3.8, -14.4, 38.0), u["ant"], {"north": u["face"], "up": u["met"]}, rot=(18, 0, 0), orig=(0, -17.4, 34.6))
    add("head", "sn", (-2.6, -29.8, 29.4), (2.6, -23.6, 35.0), u["met"], rot=(20, 0, 0), orig=(0, -17.4, 34.6))
    add("head", "hr", (-1.0, -25.4, 37.6), (1.0, -21.8, 44.8), u["gld"], rot=(22, 0, 0), orig=(0, -23.6, 38.0))
    # 4 Slender Armored Steed Legs with Blazing Spectral Violet Hooves!
    for sgn, bnm, fy in ((1, "leg_fl", -9.5), (-1, "leg_fr", -9.5), (1, "leg_bl", 9.5), (-1, "leg_br", 9.5)):
        cx = 5.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 2.0, fy - 2.2, 9.2), (cx + 2.0, fy + 2.2, 18.6), u["p1"], rot=(-12 if fy > 0 else 8, 0, 0), orig=(cx, fy, 17.6))
        add(bnm, f"l_{bnm}", (cx - 1.5, fy - 1.6, 2.4), (cx + 1.5, fy + 1.6, 10.0), u["ant"])
        add(bnm, f"hv_{bnm}", (cx - 2.0, fy - 2.4, 0.0), (cx + 2.0, fy + 2.2, 3.2), u["cry"])
    add("tail_base", "tl1", (-2.0, 14.4, 13.0), (2.0, 19.6, 23.0), u["cry"], rot=(-22, 0, 0), orig=(0, 15.2, 22.0))
    add("tail_tip", "tl2", (-2.6, 17.4, 6.4), (2.6, 23.2, 15.6), u["cap"], rot=(-14, 0, 0), orig=(0, 19.0, 14.0))
    return _fin(sc, cid, "Elite", "QUADRUPED_BEAST", arm, p, tex)


# #17 Gibbet Cage-Warden (Elite · ~3.5 blocks · Tall Gothic Jailer with Hanging Iron Corpse-Cage & Hooked Halberd!)
def build_17_iron_executioner(sc):
    cid = "noctharis_iron_executioner"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.44, metallic=0.62)
    u = _u()
    arm = create_armature(sc, "IronExecutionerV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 15.0)), ("torso", "pelvis", (0, 0, 23.0)),
        ("head", "torso", (0, 0, 36.5)), ("arm_r", "torso", (-9.0, 0, 33.5)),
        ("weapon_r", "arm_r", (-10.0, -5.0, 20.5)), ("arm_l", "torso", (9.0, 0, 33.5)),
        ("leg_r", "pelvis", (-3.6, 0, 15.0)), ("leg_l", "pelvis", (3.6, 0, 15.0)),
    ])
    p, add = _adder(sc, arm, mat, "ie")
    add("pelvis", "apr", (-5.8, -4.6, 2.0), (5.8, 4.4, 16.4), u["lth"])
    add("torso", "tr", (-7.2, -4.6, 16.0), (7.2, 4.6, 35.8), u["p1"], {"north": u["lth"]})
    # Giant Hanging Iron Gibbet-Post & Corpse-Cage rising over back!
    add("torso", "gb_p", (-1.4, 4.8, 22.0), (1.4, 7.6, 53.0), u["met"])
    add("torso", "gb_a", (-1.2, 4.8, 50.6), (1.2, 16.6, 53.2), u["met"])
    add("torso", "cg_t", (-4.2, 10.6, 44.6), (4.2, 18.6, 46.6), u["met"])
    add("torso", "cg_b", (-4.2, 10.6, 33.4), (4.2, 18.6, 35.4), u["met"])
    add("torso", "cg_s", (-2.0, 12.6, 36.0), (2.0, 16.6, 42.4), u["cry"])
    for cx in (-3.6, 3.6):
        for cy in (11.2, 18.0):
            add("torso", f"cb_{int(cx)}_{int(cy)}", (cx - 0.5, cy - 0.5, 35.0), (cx + 0.5, cy + 0.5, 45.0), u["dk"])
    # Tall Pointed Iron Torturer's Mask + Crimson Eyes!
    add("head", "hd", (-4.2, -4.6, 36.2), (4.2, 4.2, 45.2), u["p2"], {"north": u["face"]})
    add("head", "pk", (-2.6, -2.6, 44.8), (2.6, 2.6, 51.6), u["met"], rot=(-10, 0, 0), orig=(0, 0, 45.2))
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 9.0 * sgn
        add(bnm, f"sh_{bnm}", (ax - 3.2, -3.8, 30.4), (ax + 3.2, 3.8, 36.2), u["met"], rot=(0, 16 * sgn, 0), orig=(ax, 0, 33.4))
        add(bnm, f"au_{bnm}", (ax - 2.2, -2.4, 24.0), (ax + 2.2, 2.4, 31.4), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 2.2, -5.4, 19.0), (ax + 2.2, 0.2, 25.0), u["lth"], rot=(20, 0, 0), orig=(ax, -1.0, 24.4))
    # Colossal Hooked Executioner's Polearm in Right Hand!
    wx, wy, wz = -10.0, -5.0, 20.5
    add("weapon_r", "hb_s", (wx - 1.0, wy - 1.0, wz - 17.0), (wx + 1.0, wy + 1.0, wz + 32.0), u["dk"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hb_b", (wx - 1.2, wy - 10.8, wz + 16.0), (wx + 1.2, wy - 0.6, wz + 31.0), u["met"], {"north": u["cry"]}, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hb_h", (wx - 1.0, wy + 0.6, wz + 22.0), (wx + 1.0, wy + 8.4, wz + 28.0), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.6 * sgn
        add(bnm, f"l_{bnm}", (lx - 2.3, -2.5, 0.0), (lx + 2.3, 2.5, 15.2), u["dk"])
    return _fin(sc, cid, "Elite", "HUMANOID_MOB", arm, p, tex)


# #18 Crimson Nosferatu Lord (Elite · ~3.4 blocks · High Flared Bat-Collar, Floating Blood-Chalice & Shadow Cape!)
def build_18_crypt_vampire(sc):
    cid = "noctharis_crypt_vampire"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.30)
    u = _u()
    arm = create_armature(sc, "CryptVampireV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 15.0)), ("torso", "pelvis", (0, 0, 23.0)),
        ("head", "torso", (0, 0, 35.5)), ("arm_r", "torso", (-8.0, 0, 32.5)),
        ("weapon_r", "arm_r", (-9.0, -5.0, 21.0)), ("arm_l", "torso", (8.0, 0, 32.5)),
        ("leg_r", "pelvis", (-3.0, 0, 15.0)), ("leg_l", "pelvis", (3.0, 0, 15.0)),
    ])
    p, add = _adder(sc, arm, mat, "cv")
    add("pelvis", "ct_f", (-5.4, -3.8, 3.6), (5.4, 3.8, 16.4), u["p1"])
    add("pelvis", "sash", (-5.8, -4.4, 13.8), (5.8, 4.4, 17.0), u["broc"])
    add("torso", "ct", (-6.0, -3.6, 16.4), (6.0, 3.6, 34.8), u["p1"], {"north": u["broc"]})
    add("torso", "gem", (-1.8, -4.4, 29.0), (1.8, -3.0, 33.0), u["cry"], rot=(0, 0, 45), orig=(0, -3.6, 31.0))
    # Towering Flared Gothic Vampire Bat-Collar & Wide Wing-Shaped Crimson-Black Cape!
    for sgn in (-1.0, 1.0):
        add("torso", f"col_{int(sgn)}", (4.8 * sgn - 1.6, 1.4, 33.4), (4.8 * sgn + 1.6, 4.6, 46.6), u["broc"], rot=(-16, 28 * sgn, -18 * sgn), orig=(4.4 * sgn, 3.0, 34.0))
        add("torso", f"cw_{int(sgn)}", (6.2 * sgn - 4.4, 4.2, 4.6), (6.2 * sgn + 4.4, 5.8, 34.6), u["p1"], {"north": u["broc"]}, rot=(14, 16 * sgn, -10 * sgn), orig=(5.0 * sgn, 4.8, 34.0))
    add("head", "hd", (-3.8, -4.2, 35.2), (3.8, 3.6, 43.2), u["ant"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("head", f"er_{int(sgn)}", (4.0 * sgn - 0.6, -1.6, 38.6), (4.0 * sgn + 0.6, 1.6, 43.4), u["ant"], rot=(-22, 28 * sgn, 0), orig=(4.0 * sgn, 0, 39.0))
    add("head", "cr", (-2.8, -4.6, 42.4), (2.8, 3.8, 45.6), u["gld"])
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 8.0 * sgn
        add(bnm, f"sh_{bnm}", (ax - 2.8, -3.4, 30.0), (ax + 2.8, 3.4, 35.4), u["broc"], rot=(0, 16 * sgn, 0), orig=(ax, 0, 32.8))
        add(bnm, f"au_{bnm}", (ax - 1.8, -2.0, 23.6), (ax + 1.8, 2.0, 30.8), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 1.6, -5.8, 19.6), (ax + 1.6, 0.2, 24.6), u["p1"], rot=(22, 0, 0), orig=(ax, -1.0, 24.0))
        for cl, dx in enumerate((-0.7, 0.0, 0.7)):
            add(bnm, f"cl{cl}_{bnm}", (ax + dx - 0.25, -8.8, 18.8), (ax + dx + 0.25, -5.4, 21.0), u["cry"])
    # Floating Crimson Blood-Chalice over Left Hand + Rapier of Sanguine in Right!
    add("arm_l", "ch_s", (8.8, -9.0, 22.8), (10.2, -7.6, 26.2), u["gld"])
    add("arm_l", "ch_c", (7.4, -10.4, 26.0), (11.6, -6.2, 29.4), u["gld"], {"up": u["cry"]})
    add("arm_l", "ch_b", (8.2, -9.6, 29.2), (10.8, -7.0, 32.8), u["cry"], rot=(0, 0, 45), orig=(9.5, -8.3, 31.0))
    wx, wy, wz = -9.0, -5.0, 21.0
    add("weapon_r", "rp_g", (wx - 2.4, wy - 2.4, wz - 0.6), (wx + 2.4, wy + 2.4, wz + 2.2), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "rp_b", (wx - 0.6, wy - 1.0, wz + 2.0), (wx + 0.6, wy + 1.0, wz + 30.0), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.0 * sgn
        add(bnm, f"l_{bnm}", (lx - 1.8, -2.0, 0.0), (lx + 1.8, 2.0, 15.2), u["dk"])
    return _fin(sc, cid, "Elite", "HUMANOID_MOB", arm, p, tex)


def main() -> None:
    for fn in (
        build_13_death_knight,
        build_14_necromancer,
        build_15_flesh_abomination,
        build_16_phantom_steed,
        build_17_iron_executioner,
        build_18_crypt_vampire,
    ):
        sc = clear_scene()
        info = fn(sc)
        print(f"BUILT_W5_E {info['mob_id']:30s} cuboids={info['cuboids']}", flush=True)


if __name__ == "__main__":
    main()
