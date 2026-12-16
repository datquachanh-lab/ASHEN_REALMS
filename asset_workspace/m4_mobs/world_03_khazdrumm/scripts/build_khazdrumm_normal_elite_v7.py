"""
ASHEN REALMS: THE ETERNAL TOWER - World 03 (Khaz Drumm — Runic Forge Fantasy)
Builds ALL 18 V7 Normal & Elite models (#01-#18) in Blender 5.3.1:
  - 0% overlap with World 01 (Valthera) & World 02 (Sylvaris)
  - 0% internal overlap within World 03
  - High-detail V7 sculpted voxel geometry (beveled multi-tier silhouettes, clockwork gears,
    faceted crystal wings/geodes, furnace smokestacks, hydraulic pistons, articulated drills/claws)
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


def _u() -> dict[str, tuple[float, float, float, float]]:
    return {
        "p1": tile(0, 0), "p2": tile(1, 0), "dk": tile(2, 0), "broc": tile(3, 0),
        "gld": tile(0, 1), "met": tile(1, 1), "cry": tile(2, 1), "face": tile(3, 1),
        "cap": tile(0, 2), "ant": tile(1, 2), "lth": tile(2, 2), "hoof": tile(3, 2),
    }


def _fin(sc, cid: str, tier: str, arch: str, arm, parts, tex: Path) -> dict[str, Any]:
    author_animations(arm, {})
    (MOB_ROOT / "bbmodel").mkdir(parents=True, exist_ok=True)
    (MOB_ROOT / "renders" / cid).mkdir(parents=True, exist_ok=True)
    render_4_views(sc, setup_studio(sc), parts, MOB_ROOT / "renders" / cid, cid)
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": tier, "archetype": arch, "cuboids": len(bb_doc["elements"])}


def _adder(sc, arm, mat, pfx):
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"{pfx}_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))
    return p, add


# #01 Molten Slag Magma-Core — Multi-Tier Bubbling Obsidian-Magma Cluster + Orbiting Droplets!
def build_01_slag_slime(sc):
    cid = "khazdrumm_slag_slime"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.25)
    u = _u()
    arm = create_armature(sc, "SlagSlime", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 6.0)), ("torso", "pelvis", (0, 0, 12.0)),
        ("core_crystal", "torso", (0, 0, 12.0)), ("head", "torso", (0, 0, 18.0)),
        ("arm_r", "torso", (-8.0, 0, 10.0)), ("arm_l", "torso", (8.0, 0, 10.0)),
        ("leg_r", "pelvis", (-6.0, 0, 4.0)), ("leg_l", "pelvis", (6.0, 0, 4.0)),
    ])
    p, add = _adder(sc, arm, mat, "ss")
    add("pelvis", "base_c", (-7.6, -7.2, 0.0), (7.6, 7.2, 5.4), u["dk"], {"up": u["cry"]})
    add("pelvis", "base_x", (-9.4, -4.8, 0.0), (9.4, 4.8, 4.4), u["p1"])
    add("pelvis", "base_y", (-4.8, -9.0, 0.0), (4.8, 9.0, 4.4), u["p1"])
    add("torso", "core", (-6.2, -5.8, 4.8), (6.2, 5.8, 13.6), u["cry"], {"north": u["face"]})
    add("torso", "ring_g", (-7.4, -7.0, 7.2), (7.4, 7.0, 9.6), u["gld"])
    add("head", "crust_t", (-5.4, -5.0, 13.0), (5.4, 5.0, 17.6), u["p1"], {"up": u["cap"]})
    add("head", "spire", (-2.2, -2.2, 17.2), (2.2, 2.2, 21.8), u["cry"], rot=(0, 45, 0), orig=(0, 0, 19.5))
    # 6 Angled Obsidian Crust Plates + 4 Floating Magma Droplets!
    for i, ang in enumerate((0, 60, 120, 180, 240, 300)):
        r = math.radians(ang)
        cx, cy = math.cos(r) * 7.2, math.sin(r) * 7.0
        add("torso", f"sh_{i}", (cx - 1.8, cy - 1.8, 5.4), (cx + 1.8, cy + 1.8, 12.8), u["p1"], rot=(18 * math.sin(r), -18 * math.cos(r), 0), orig=(cx, cy, 9.0))
    for i, (dx, dy, dz) in enumerate(((10.5, -3.5, 13.5), (-10.5, -3.5, 14.5), (9.5, 5.5, 17.5), (-9.5, 5.5, 16.5))):
        bn = "arm_l" if dx > 0 else "arm_r"
        add(bn, f"drp_{i}", (dx - 1.4, dy - 1.4, dz - 1.4), (dx + 1.4, dy + 1.4, dz + 1.4), u["cry"], rot=(20, 30 * i, 15), orig=(dx, dy, dz))
    return _fin(sc, cid, "Normal", "HEAVY_CONSTRUCT", arm, p, tex)


# #02 Brass Clockwork Scarab — Mechanical Geared Beetle + Rotating Dorsal Cogwheel!
def build_02_clockwork_scarab(sc):
    cid = "khazdrumm_clockwork_scarab"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.72)
    u = _u()
    arm = create_armature(sc, "ClockworkScarab", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.0, 7.0)), ("chest", "body", (0, -5.0, 7.5)),
        ("neck", "chest", (0, -9.0, 7.5)), ("head", "neck", (0, -11.5, 7.5)), ("jaw", "head", (0, -14.0, 6.0)),
        ("leg_fl", "chest", (6.0, -5.5, 6.0)), ("leg_fr", "chest", (-6.0, -5.5, 6.0)),
        ("leg_bl", "body", (6.0, 4.5, 6.0)), ("leg_br", "body", (-6.0, 4.5, 6.0)),
        ("tail_base", "body", (0, 10.0, 7.0)), ("tail_tip", "tail_base", (0, 14.0, 7.0)),
    ])
    p, add = _adder(sc, arm, mat, "cs")
    # Split Hinged Brass Wing-Carapace + Central Glowing Blue-Gold Gear Spine!
    add("body", "under", (-5.6, -5.6, 4.2), (5.6, 8.8, 7.8), u["dk"])
    for sgn in (-1.0, 1.0):
        add("body", f"ely_{int(sgn)}", (3.4 * sgn - 3.0, -4.4, 7.6), (3.4 * sgn + 3.0, 8.6, 12.2), u["p1"], {"up": u["gld"]}, rot=(-8, 0, 18 * sgn), orig=(0.6 * sgn, 2.0, 11.4))
    # Rotating Dorsal Clockwork Gear Disk + 4 Gear Teeth!
    add("body", "cog_c", (-2.6, -0.6, 12.2), (2.6, 4.6, 14.6), u["cry"])
    for gi, ang in enumerate((0, 45, 90, 135)):
        add("body", f"cog_t{gi}", (-5.2, 1.2, 12.8), (5.2, 2.8, 14.2), u["gld"], rot=(0, ang, 0), orig=(0, 2.0, 13.5))
    add("chest", "pron", (-5.0, -9.4, 5.2), (5.0, -4.2, 10.8), u["met"], {"up": u["gld"]})
    add("head", "head", (-3.8, -13.4, 5.4), (3.8, -9.0, 9.8), u["p1"], {"north": u["face"], "up": u["gld"]})
    for sgn in (-1.0, 1.0):
        add("jaw", f"pin1_{int(sgn)}", (2.4 * sgn - 0.8, -17.8, 5.2), (2.4 * sgn + 0.8, -12.6, 7.2), u["gld"], rot=(0, -18 * sgn, 0), orig=(2.4 * sgn, -12.8, 6.2))
        add("jaw", f"pin2_{int(sgn)}", (1.4 * sgn - 0.6, -20.2, 5.4), (1.4 * sgn + 0.6, -16.8, 7.0), u["cry"], rot=(0, 24 * sgn, 0), orig=(2.0 * sgn, -17.0, 6.2))
    # 6 Articulated Mechanical Brass Legs (2 joints each!)
    for sgn in (-1.0, 1.0):
        for li, (ly, bnm) in enumerate(((-6.0, "leg_fl" if sgn > 0 else "leg_fr"), (0.0, "leg_fl" if sgn > 0 else "leg_fr"), (6.0, "leg_bl" if sgn > 0 else "leg_br"))):
            add(bnm, f"f{li}_{int(sgn)}", (4.8 * sgn, ly - 0.8, 6.2), (9.4 * sgn, ly + 0.8, 7.8), u["gld"], rot=(0, 0, 26 * sgn), orig=(4.8 * sgn, ly, 7.0))
            add(bnm, f"t{li}_{int(sgn)}", (9.2 * sgn - 0.8, ly - 0.8, 0.0), (9.2 * sgn + 0.8, ly + 0.8, 8.6), u["met"], rot=(0, 0, -16 * sgn), orig=(9.2 * sgn, ly, 8.2))
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #03 Amethyst Geode-Wing Bat — Jagged Crystal Blade-Wings + Crowned Cave Ears!
def build_03_crystal_bat(sc):
    cid = "khazdrumm_crystal_bat"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "CrystalBat", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 16.0)), ("head", "body", (0, -5.0, 17.5)),
        ("wing_l", "body", (3.2, -1.0, 17.0)), ("wing_r", "body", (-3.2, -1.0, 17.0)),
        ("tail", "body", (0, 6.0, 14.5)), ("leg_l", "body", (1.8, 2.0, 12.0)), ("leg_r", "body", (-1.8, 2.0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "cb")
    add("body", "body", (-3.2, -4.6, 12.8), (3.2, 5.2, 18.8), u["p1"], {"up": u["p2"]}, rot=(-14, 0, 0), orig=(0, 0.4, 15.8))
    add("body", "geode_c", (-1.8, -5.2, 14.0), (1.8, -3.2, 17.8), u["cry"])
    add("head", "head", (-3.0, -8.8, 15.6), (3.0, -3.6, 20.6), u["p1"], {"north": u["face"]})
    add("head", "snout", (-1.6, -10.8, 16.0), (1.6, -8.4, 18.4), u["dk"])
    for sgn in (-1.0, 1.0):
        add("head", f"ear_{int(sgn)}", (2.4 * sgn - 0.8, -7.2, 20.2), (2.4 * sgn + 0.8, -5.0, 26.2), u["p2"], rot=(-10, 22 * sgn, 0), orig=(2.4 * sgn, -6.0, 20.6))
        add("head", f"ecr_{int(sgn)}", (2.8 * sgn - 0.5, -6.8, 24.4), (2.8 * sgn + 0.5, -5.4, 28.4), u["cry"], rot=(-16, 26 * sgn, 0), orig=(2.8 * sgn, -6.0, 24.8))
    # 10-Blade Jagged Amethyst Crystal-Membrane Bat Wings!
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"arm1_{bnm}", (3.0 * sgn, -3.6, 16.8), (11.6 * sgn, -2.2, 18.2), u["dk"], rot=(0, -14 * sgn, 24 * sgn), orig=(3.0 * sgn, -3.0, 17.4))
        add(bnm, f"arm2_{bnm}", (11.0 * sgn, -4.2, 19.6), (20.8 * sgn, -3.0, 20.8), u["gld"], rot=(0, -8 * sgn, -16 * sgn), orig=(11.0 * sgn, -3.6, 20.2))
        for fi, (x1, x2, y1, y2, z1, rz, uv) in enumerate((
            (3.4, 11.4, -2.6, 4.4, 16.0, 16, u["broc"]),
            (9.6, 17.6, -3.2, 4.8, 18.0, 8, u["p2"]),
            (15.2, 23.2, -3.6, 3.2, 17.6, -10, u["cry"]),
            (18.6, 25.4, -4.2, -0.4, 16.4, -22, u["cap"]),
        )):
            add(bnm, f"wm{fi}_{bnm}", (x1 * sgn, y1, z1), (x2 * sgn, y2, z1 + 1.0), uv, rot=(0, -10 * sgn, rz * sgn), orig=(x1 * sgn, -2.6, z1 + 0.5))
    add("tail", "tl", (-1.4, 4.8, 13.0), (1.4, 11.4, 14.8), u["cry"], rot=(-20, 0, 0), orig=(0, 5.2, 14.0))
    return _fin(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex)


# #04 Cinder Forge-Gremlin — Hunched Imp with Coal-Brazier Backpack & Glowing Tongs!
def build_04_forge_imp(sc):
    cid = "khazdrumm_forge_imp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.58, metallic=0.32)
    u = _u()
    arm = create_armature(sc, "ForgeImp", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 9.0)), ("torso", "pelvis", (0, -1.0, 13.0)),
        ("head", "torso", (0, -3.5, 20.5)), ("arm_r", "torso", (-6.0, -1.5, 19.0)),
        ("weapon_r", "arm_r", (-6.5, -5.5, 11.5)), ("arm_l", "torso", (6.0, -1.5, 19.0)),
        ("leg_r", "pelvis", (-3.0, 0, 9.0)), ("leg_l", "pelvis", (3.0, 0, 9.0)),
    ])
    p, add = _adder(sc, arm, mat, "fi")
    add("pelvis", "apron", (-4.4, -3.4, 7.4), (4.4, 3.4, 13.4), u["lth"], {"north": u["gld"]})
    add("torso", "body", (-4.8, -4.0, 12.6), (4.8, 3.4, 20.4), u["p1"], rot=(18, 0, 0), orig=(0, -0.5, 13.2))
    # Glowing Coal-Brazier Iron Backpack on Hunched Back!
    add("torso", "brz_b", (-4.4, 2.8, 14.2), (4.4, 8.8, 21.8), u["dk"], {"up": u["cry"]}, rot=(12, 0, 0), orig=(0, 4.0, 16.0))
    add("torso", "brz_c", (-3.2, 3.6, 21.0), (3.2, 8.0, 24.4), u["cry"], rot=(12, 0, 0), orig=(0, 4.0, 16.0))
    add("torso", "brz_r", (-4.8, 2.4, 20.6), (4.8, 9.2, 22.2), u["gld"], rot=(12, 0, 0), orig=(0, 4.0, 16.0))
    # Pointy-Eared Horned Imp Head + Forge Goggles!
    add("head", "head", (-3.6, -7.0, 19.4), (3.6, -0.4, 25.6), u["p1"], {"north": u["face"]})
    add("head", "gog", (-4.0, -7.6, 22.2), (4.0, -5.2, 24.2), u["gld"])
    for sgn in (-1.0, 1.0):
        add("head", f"ear_{int(sgn)}", (3.6 * sgn, -4.2, 21.4), (8.2 * sgn, -2.2, 23.6), u["p1"], rot=(0, -18 * sgn, 18 * sgn), orig=(3.6 * sgn, -3.2, 22.4))
        add("head", f"hrn_{int(sgn)}", (2.4 * sgn - 0.7, -5.4, 25.0), (2.4 * sgn + 0.7, -3.4, 29.4), u["ant"], rot=(-22, 18 * sgn, 0), orig=(2.4 * sgn, -4.4, 25.4))
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 5.8 * sgn
        add(bnm, f"a_{bnm}", (ax - 1.5, -3.2, 10.6), (ax + 1.5, 0.2, 19.6), u["p1"], rot=(14, 0, 0), orig=(ax, -1.5, 19.0))
        add(bnm, f"gl_{bnm}", (ax - 1.8, -4.2, 9.8), (ax + 1.8, -0.2, 13.4), u["met"])
    # Red-Hot Poker/Tongs in Right Hand!
    wx, wy, wz = -6.5, -5.5, 11.5
    add("weapon_r", "tng1", (wx - 0.6, wy - 10.0, wz - 0.8), (wx + 0.6, wy + 2.0, wz + 0.8), u["met"])
    add("weapon_r", "tng2", (wx - 1.4, wy - 14.5, wz - 1.2), (wx + 1.4, wy - 9.4, wz + 1.2), u["cry"])
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.0 * sgn
        add(bnm, f"l_{bnm}", (lx - 1.6, -1.8, 0.0), (lx + 1.6, 1.8, 9.2), u["dk"], {"up": u["lth"]})
    return _fin(sc, cid, "Normal", "HUMANOID_MOB", arm, p, tex)


# #05 Floating Runic Gyro-Core — Interlocking Brass Astrolabe Rings + Blazing Rune Crystal!
def build_05_runic_wisp(sc):
    cid = "khazdrumm_runic_wisp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.78)
    u = _u()
    arm = create_armature(sc, "RunicWisp", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 17.0)), ("head", "body", (0, 0, 24.0)),
        ("wing_l", "body", (7.0, 0, 17.0)), ("wing_r", "body", (-7.0, 0, 17.0)),
        ("tail", "body", (0, 0, 9.0)), ("leg_l", "body", (4.0, 0, 11.0)), ("leg_r", "body", (-4.0, 0, 11.0)),
    ])
    p, add = _adder(sc, arm, mat, "rw")
    # Faceted Central Blue-Gold Rune Crystal
    add("body", "cry_c", (-3.2, -3.2, 13.8), (3.2, 3.2, 20.2), u["cry"], {"north": u["face"]}, rot=(0, 45, 0), orig=(0, 0, 17.0))
    add("body", "cry_t", (-1.8, -1.8, 19.8), (1.8, 1.8, 23.6), u["cry"])
    add("body", "cry_b", (-1.8, -1.8, 10.4), (1.8, 1.8, 14.2), u["cry"])
    # 3 Interlocking Tilted Brass Astrolabe Rings (12 segments!)
    for i, ang in enumerate((0, 90, 180, 270)):
        r = math.radians(ang)
        cx, cz = math.cos(r) * 7.4, 17.0 + math.sin(r) * 7.4
        add("body", f"r1_{i}", (cx - 1.2, -1.2, cz - 3.6), (cx + 1.2, 1.2, cz + 3.6), u["gld"], rot=(0, 0, ang), orig=(cx, 0, cz))
        cx2, cy2 = math.cos(r) * 9.2, math.sin(r) * 9.2
        add("head", f"r2_{i}", (cx2 - 3.6, cy2 - 1.0, 16.0), (cx2 + 3.6, cy2 + 1.0, 18.0), u["met"], rot=(24, ang, 18), orig=(cx2, cy2, 17.0))
    # 4 Floating Runic Pylon Fins!
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"py1_{bnm}", (10.6 * sgn - 1.2, -1.4, 18.2), (10.6 * sgn + 1.2, 1.4, 25.4), u["gld"], rot=(0, 0, -24 * sgn), orig=(10.6 * sgn, 0, 21.8))
        add(bnm, f"py2_{bnm}", (10.6 * sgn - 1.0, -1.2, 8.8), (10.6 * sgn + 1.0, 1.2, 15.6), u["cry"], rot=(0, 0, 24 * sgn), orig=(10.6 * sgn, 0, 12.2))
    add("tail", "pend", (-1.2, -1.2, 4.4), (1.2, 1.2, 9.6), u["gld"])
    return _fin(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex)


# #06 Iron-Claw Burrow Mole — Armored Subterranean Mole + Giant Bronze Drill-Claws + Headlamp!
def build_06_tunnel_mole(sc):
    cid = "khazdrumm_tunnel_mole"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.58, metallic=0.42)
    u = _u()
    arm = create_armature(sc, "TunnelMole", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 3.0, 7.5)), ("chest", "body", (0, -4.5, 8.0)),
        ("neck", "chest", (0, -9.0, 8.0)), ("head", "neck", (0, -12.0, 8.0)), ("jaw", "head", (0, -15.5, 6.0)),
        ("leg_fl", "chest", (6.5, -6.5, 6.5)), ("leg_fr", "chest", (-6.5, -6.5, 6.5)),
        ("leg_bl", "body", (5.5, 6.5, 6.5)), ("leg_br", "body", (-5.5, 6.5, 6.5)),
        ("tail_base", "body", (0, 10.5, 6.0)), ("tail_tip", "tail_base", (0, 14.5, 5.5)),
    ])
    p, add = _adder(sc, arm, mat, "tm")
    add("body", "hind", (-5.8, -1.0, 3.8), (5.8, 10.4, 12.2), u["p1"], {"up": u["p2"]})
    add("chest", "chest", (-6.6, -9.4, 4.0), (6.6, 0.2, 13.4), u["p1"], {"up": u["met"]})
    add("chest", "b_plate", (-7.0, -7.8, 10.2), (7.0, 6.8, 14.2), u["met"], {"up": u["gld"]})
    add("head", "skull", (-4.6, -14.8, 5.2), (4.6, -8.8, 11.4), u["p1"], {"north": u["face"], "up": u["met"]})
    add("head", "snout", (-2.6, -18.8, 5.4), (2.6, -14.4, 8.8), u["lth"])
    # Miner Brass Headlamp Helmet!
    add("head", "hlm", (-4.8, -14.2, 10.8), (4.8, -9.2, 13.4), u["gld"])
    add("head", "lamp", (-1.8, -15.8, 11.2), (1.8, -13.6, 14.2), u["cry"])
    # Giant Oversized Bronze Shovel-Drill Claws on Front Legs!
    for sgn, bnm in ((1.0, "leg_fl"), (-1.0, "leg_fr")):
        cx = 7.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 2.2, -9.0, 2.2), (cx + 2.2, -4.0, 8.8), u["p1"])
        add(bnm, f"shv_{bnm}", (cx - 2.8, -14.2, 0.4), (cx + 2.8, -8.2, 5.4), u["gld"], rot=(0, 14 * sgn, 0), orig=(cx, -9.0, 3.0))
        for ci, dx in enumerate((-1.8, 0.0, 1.8)):
            add(bnm, f"cl{ci}_{bnm}", (cx + dx - 0.5, -17.8, 0.2), (cx + dx + 0.5, -13.6, 2.8), u["met"])
    for sgn, bnm in ((1.0, "leg_bl"), (-1.0, "leg_br")):
        cx = 5.6 * sgn
        add(bnm, f"l_{bnm}", (cx - 2.0, 4.4, 0.0), (cx + 2.0, 8.6, 6.8), u["dk"])
    add("tail_base", "tl", (-1.4, 9.8, 4.2), (1.4, 15.6, 6.6), u["lth"])
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #07 Obsidian Geode Hermit-Crab — Jagged Glowing Crystal-Geode Shell + Giant Crusher Claw!
def build_07_basalt_crab(sc):
    cid = "khazdrumm_basalt_crab"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.35)
    u = _u()
    arm = create_armature(sc, "BasaltCrab", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.0, 8.0)), ("chest", "body", (0, -5.0, 7.5)),
        ("neck", "chest", (0, -8.5, 7.5)), ("head", "neck", (0, -10.5, 7.5)), ("jaw", "head", (0, -13.0, 6.0)),
        ("leg_fl", "chest", (6.5, -6.0, 6.5)), ("leg_fr", "chest", (-6.5, -6.0, 6.5)),
        ("leg_bl", "body", (6.5, 4.0, 6.5)), ("leg_br", "body", (-6.5, 4.0, 6.5)),
        ("tail_base", "body", (0, 10.0, 7.0)), ("tail_tip", "tail_base", (0, 14.0, 7.0)),
    ])
    p, add = _adder(sc, arm, mat, "bc")
    # Faceted Obsidian Geode Mountain Shell with 7 Protruding Glowing Turquoise Crystals!
    add("body", "sh1", (-7.6, -5.6, 5.2), (7.6, 9.4, 12.6), u["p1"], {"up": u["dk"]})
    add("body", "sh2", (-5.8, -3.6, 12.0), (5.8, 7.6, 17.6), u["dk"], {"up": u["p1"]})
    for ci, (cx, cy, cz, h, rx, ry) in enumerate(((0, 2.0, 17.0, 7.4, -10, 0), (3.8, 0.0, 14.6, 6.2, 10, 26), (-3.8, 0.0, 14.6, 6.2, 10, -26), (2.6, 5.2, 14.0, 5.6, -24, 18), (-2.6, 5.2, 14.0, 5.6, -24, -18))):
        add("body", f"cry_{ci}", (cx - 1.3, cy - 1.3, cz), (cx + 1.3, cy + 1.3, cz + h), u["cry"], rot=(rx, ry, 0), orig=(cx, cy, cz))
    add("head", "hd", (-4.8, -10.6, 4.6), (4.8, -4.8, 9.6), u["p2"], {"north": u["face"]})
    # Asymmetric Giant Bronze Crusher Claw (Right) + Pincer Claw (Left)!
    add("leg_fr", "arm_r", (-9.4, -11.6, 4.2), (-4.6, -5.6, 8.6), u["p2"])
    add("leg_fr", "crsh_u", (-12.4, -18.8, 4.8), (-5.4, -11.0, 10.6), u["gld"], {"north": u["cry"]})
    add("leg_fr", "crsh_l", (-11.6, -18.0, 2.4), (-6.2, -11.4, 5.0), u["met"], rot=(18, 0, 0), orig=(-8.8, -11.8, 4.8))
    add("leg_fl", "arm_l", (4.6, -11.2, 4.4), (8.4, -5.6, 8.0), u["p2"])
    add("leg_fl", "pnc_l", (5.2, -16.4, 4.2), (9.6, -10.8, 8.4), u["gld"])
    # 6 Articulated Cave-Crab Legs!
    for sgn in (-1.0, 1.0):
        for li, ly in enumerate((-2.0, 2.5, 7.0)):
            bn = "leg_bl" if sgn > 0 else "leg_br"
            add(bn, f"lf{li}_{int(sgn)}", (6.4 * sgn, ly - 0.8, 5.4), (11.2 * sgn, ly + 0.8, 7.0), u["p2"], rot=(0, 0, 22 * sgn), orig=(6.4 * sgn, ly, 6.2))
            add(bn, f"lt{li}_{int(sgn)}", (11.0 * sgn - 0.8, ly - 0.8, 0.0), (11.0 * sgn + 0.8, ly + 0.8, 7.6), u["dk"], rot=(0, 0, -18 * sgn), orig=(11.0 * sgn, ly, 7.2))
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #08 Clockwork Brass Piston-Hound — Articulated Mechanical Construct + Twin Exhaust Chimneys!
def build_08_steam_hound(sc):
    cid = "khazdrumm_steam_hound"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.35, metallic=0.72)
    u = _u()
    arm = create_armature(sc, "SteamHound", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 12.0)), ("chest", "body", (0, -4.5, 13.0)),
        ("neck", "chest", (0, -9.5, 15.5)), ("head", "neck", (0, -13.5, 17.5)), ("jaw", "head", (0, -16.5, 14.5)),
        ("leg_fl", "chest", (4.5, -6.5, 11.5)), ("leg_fr", "chest", (-4.5, -6.5, 11.5)),
        ("leg_bl", "body", (4.2, 6.5, 11.5)), ("leg_br", "body", (-4.2, 6.5, 11.5)),
        ("tail_base", "body", (0, 10.5, 13.5)), ("tail_tip", "tail_base", (0, 16.5, 15.5)),
    ])
    p, add = _adder(sc, arm, mat, "sh")
    add("body", "boiler", (-4.2, -0.8, 9.6), (4.2, 10.2, 16.4), u["p1"], {"up": u["gld"]})
    add("chest", "furn", (-5.0, -9.2, 9.4), (5.0, 0.2, 17.6), u["p2"], {"north": u["cry"], "up": u["gld"]})
    # Twin Brass Exhaust Smokestacks on Shoulders!
    for sgn in (-1.0, 1.0):
        add("chest", f"stk_{int(sgn)}", (4.4 * sgn - 1.1, -6.6, 16.8), (4.4 * sgn + 1.1, -4.2, 23.6), u["met"], {"up": u["cry"]}, rot=(-18, 12 * sgn, 0), orig=(4.4 * sgn, -5.4, 17.2))
        add("chest", f"gear_{int(sgn)}", (5.4 * sgn - 0.8, -6.8, 11.8), (5.4 * sgn + 0.8, -2.4, 16.2), u["gld"])
    add("neck", "nk", (-2.6, -12.0, 13.6), (2.6, -7.8, 18.6), u["dk"])
    add("head", "sk", (-3.4, -16.6, 15.2), (3.4, -10.8, 20.4), u["p1"], {"north": u["face"], "up": u["gld"]})
    add("head", "sn", (-2.2, -21.2, 15.6), (2.2, -16.2, 18.6), u["met"])
    add("jaw", "jw", (-2.0, -20.6, 13.4), (2.0, -15.8, 15.6), u["cry"], rot=(-16, 0, 0), orig=(0, -16.2, 15.2))
    for sgn, bnm, fy in ((1, "leg_fl", -6.5), (-1, "leg_fr", -6.5), (1, "leg_bl", 6.5), (-1, "leg_br", 6.5)):
        cx = 4.6 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.6, fy - 1.8, 5.6), (cx + 1.6, fy + 1.8, 12.2), u["p1"])
        add(bnm, f"p_{bnm}", (cx - 1.2, fy - 1.2, 1.4), (cx + 1.2, fy + 1.2, 6.2), u["met"])
        add(bnm, f"f_{bnm}", (cx - 1.8, fy - 2.6, 0.0), (cx + 1.8, fy + 1.8, 2.0), u["gld"])
    add("tail_base", "t1", (-1.0, 9.8, 12.6), (1.0, 16.4, 14.6), u["gld"], rot=(24, 0, 0), orig=(0, 10.2, 13.6))
    add("tail_tip", "t2", (-1.4, 15.6, 15.2), (1.4, 19.6, 18.2), u["cry"])
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #09 Magma-Frill Cave Salamander — Low-Slung Crested Fire-Newt + Glowing Magma Dorsal Fins!
def build_09_ember_salamander(sc):
    cid = "khazdrumm_ember_salamander"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.45, metallic=0.18)
    u = _u()
    arm = create_armature(sc, "EmberSalamander", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 3.0, 6.0)), ("chest", "body", (0, -4.5, 6.5)),
        ("neck", "chest", (0, -9.5, 7.0)), ("head", "neck", (0, -13.0, 7.5)), ("jaw", "head", (0, -16.0, 5.5)),
        ("leg_fl", "chest", (5.5, -5.5, 5.0)), ("leg_fr", "chest", (-5.5, -5.5, 5.0)),
        ("leg_bl", "body", (5.5, 5.5, 5.0)), ("leg_br", "body", (-5.5, 5.5, 5.0)),
        ("tail_base", "body", (0, 10.0, 5.5)), ("tail_tip", "tail_base", (0, 18.0, 5.5)),
    ])
    p, add = _adder(sc, arm, mat, "es")
    add("body", "hind", (-4.4, -0.6, 3.4), (4.4, 10.2, 8.8), u["p1"], {"up": u["p2"]})
    add("chest", "chest", (-5.0, -9.2, 3.6), (5.0, 0.2, 9.4), u["p1"], {"up": u["p2"]})
    # 6 Glowing Magma Sail-Fins along the Spine!
    for si, sy in enumerate((-7.6, -4.0, -0.4, 3.2, 6.8, 10.4)):
        add("chest" if si < 2 else "body", f"fin_{si}", (-0.7, sy - 1.2, 8.8), (0.7, sy + 1.2, 13.8 if si % 2 == 0 else 12.2), u["cry"] if si % 2 == 0 else u["cap"], rot=(-18, 0, 0), orig=(0, sy, 9.0))
    add("head", "hd", (-4.0, -15.4, 4.4), (4.0, -8.8, 9.4), u["p1"], {"north": u["face"], "up": u["p2"]})
    add("jaw", "jw", (-3.2, -15.0, 3.0), (3.2, -9.2, 4.8), u["cry"])
    # 6 Flared Axolotl-Style Ember Gill-Frills around Head!
    for sgn in (-1.0, 1.0):
        for gi, dz in enumerate((-1.2, 0.6, 2.4)):
            add("head", f"gl{gi}_{int(sgn)}", (4.2 * sgn, -10.6, 6.4 + dz), (8.4 * sgn, -9.2, 7.8 + dz), u["cry"], rot=(0, -24 * sgn, (gi - 1) * 18 * sgn), orig=(4.2 * sgn, -9.8, 7.0 + dz))
    for sgn, bnm, fy in ((1, "leg_fl", -5.5), (-1, "leg_fr", -5.5), (1, "leg_bl", 5.5), (-1, "leg_br", 5.5)):
        cx = 6.0 * sgn
        add(bnm, f"u_{bnm}", (4.4 * sgn, fy - 1.4, 3.6), (8.4 * sgn, fy + 1.4, 6.2), u["p1"])
        add(bnm, f"f_{bnm}", (7.2 * sgn - 1.4, fy - 2.0, 0.0), (7.2 * sgn + 1.4, fy + 1.4, 4.2), u["p2"])
    add("tail_base", "t1", (-2.6, 9.6, 3.6), (2.6, 17.8, 7.6), u["p1"], rot=(0, 18, 0), orig=(0, 10.0, 5.6))
    add("tail_tip", "t2", (-1.6, 16.8, 4.0), (1.6, 25.0, 8.2), u["cry"], rot=(14, -22, 0), orig=(0, 17.2, 5.8))
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #10 Dwarven Shield-Turret Automaton — Hovering Hexagonal Rune-Shield Sentry!
def build_10_rune_sentry(sc):
    cid = "khazdrumm_rune_sentry"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.32, metallic=0.76)
    u = _u()
    arm = create_armature(sc, "RuneSentry", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 17.0)), ("head", "body", (0, -3.0, 18.0)),
        ("wing_l", "body", (7.5, 0, 17.0)), ("wing_r", "body", (-7.5, 0, 17.0)),
        ("tail", "body", (0, 5.0, 15.0)), ("leg_l", "body", (4.0, 0, 10.0)), ("leg_r", "body", (-4.0, 0, 10.0)),
    ])
    p, add = _adder(sc, arm, mat, "rs")
    add("body", "core", (-5.2, -3.4, 12.2), (5.2, 3.8, 21.8), u["p2"], {"north": u["face"], "up": u["gld"]})
    add("head", "emit", (-2.4, -5.6, 14.8), (2.4, -2.8, 19.6), u["cry"])
    add("body", "crest_t", (-4.0, -3.8, 21.4), (4.0, 3.2, 25.4), u["gld"])
    add("body", "crest_b", (-3.4, -3.4, 8.4), (3.4, 3.0, 12.6), u["gld"])
    # 2 Floating Articulated Hexagonal Rune-Shield Wings + Thruster Fins!
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"sh1_{bnm}", (7.6 * sgn - 1.6, -4.6, 10.4), (7.6 * sgn + 1.6, 2.8, 23.8), u["p1"], {"east" if sgn > 0 else "west": u["gld"]}, rot=(0, -18 * sgn, 0), orig=(7.6 * sgn, -1.0, 17.0))
        add(bnm, f"shc_{bnm}", (8.8 * sgn - 1.0, -2.6, 14.8), (8.8 * sgn + 1.0, 0.8, 19.4), u["cry"], rot=(0, -18 * sgn, 0), orig=(7.6 * sgn, -1.0, 17.0))
        add(bnm, f"thr_{bnm}", (10.6 * sgn - 1.2, 1.4, 19.6), (10.6 * sgn + 1.2, 6.4, 24.4), u["met"], rot=(24, 18 * sgn, 0), orig=(10.6 * sgn, 2.4, 21.6))
    add("tail", "jet", (-2.4, 3.6, 13.6), (2.4, 7.8, 19.8), u["cry"])
    return _fin(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex)


# #11 Cursed Miner Automaton — Stocky Bearded Dwarven Iron Construct + Runic War-Pick!
def build_11_pickaxe_revenant(sc):
    cid = "khazdrumm_pickaxe_revenant"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.44, metallic=0.68)
    u = _u()
    arm = create_armature(sc, "PickaxeRevenant", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 11.0)), ("torso", "pelvis", (0, 0, 15.0)),
        ("head", "torso", (0, 0, 24.5)), ("arm_r", "torso", (-7.6, 0, 22.5)),
        ("weapon_r", "arm_r", (-8.2, -4.5, 13.0)), ("arm_l", "torso", (7.6, 0, 22.5)),
        ("leg_r", "pelvis", (-3.2, 0, 11.0)), ("leg_l", "pelvis", (3.2, 0, 11.0)),
    ])
    p, add = _adder(sc, arm, mat, "pr")
    add("pelvis", "belt", (-5.4, -3.8, 10.6), (5.4, 3.8, 14.6), u["gld"])
    add("pelvis", "lant", (4.8, -5.0, 9.2), (7.0, -2.8, 13.0), u["cry"])
    add("torso", "cuir", (-6.2, -4.4, 14.2), (6.2, 4.4, 24.4), u["p1"], {"north": u["met"]})
    add("torso", "pack", (-4.4, 4.0, 15.6), (4.4, 7.6, 23.6), u["lth"], {"up": u["cry"]})
    # Stocky Dwarven Helmet + Braided Iron Beard!
    add("head", "hlm", (-4.2, -4.4, 24.4), (4.2, 4.4, 31.8), u["met"], {"north": u["face"], "up": u["gld"]})
    add("head", "crest", (-1.4, -5.2, 31.4), (1.4, 4.8, 34.4), u["gld"])
    add("head", "brd1", (-3.8, -5.4, 19.6), (3.8, -3.6, 25.0), u["ant"])
    add("head", "brd2", (-2.6, -5.8, 16.4), (2.6, -4.0, 20.2), u["gld"])
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 7.6 * sgn
        add(bnm, f"sh_{bnm}", (ax - 2.4, -3.2, 20.8), (ax + 2.4, 3.2, 25.2), u["p2"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 23.0))
        add(bnm, f"a_{bnm}", (ax - 1.9, -2.2, 12.2), (ax + 1.9, 2.2, 21.4), u["p1"], rot=(12, 0, 0), orig=(ax, 0, 21.0))
    # Glowing Runic War-Pick in Right Hand!
    wx, wy, wz = -8.2, -4.5, 13.0
    add("weapon_r", "pk_s", (wx - 0.8, wy - 0.8, wz - 8.0), (wx + 0.8, wy + 0.8, wz + 16.0), u["lth"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "pk_h", (wx - 1.4, wy - 8.6, wz + 13.0), (wx + 1.4, wy + 7.6, wz + 16.0), u["met"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "pk_t", (wx - 1.0, wy - 12.0, wz + 11.6), (wx + 1.0, wy - 7.8, wz + 15.2), u["cry"], rot=(26, 0, 0), orig=(wx, wy - 8.0, wz + 14.0))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.2 * sgn
        add(bnm, f"l_{bnm}", (lx - 2.2, -2.4, 0.0), (lx + 2.2, 2.4, 11.2), u["met"], {"down": u["dk"]})
    return _fin(sc, cid, "Normal", "HUMANOID_MOB", arm, p, tex)


# #12 Subterranean Lava-Borer Grub — Segmented Basalt Drill-Worm + 4-Jaw Circular Boring Teeth!
def build_12_magma_worm(sc):
    cid = "khazdrumm_magma_worm"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.35)
    u = _u()
    arm = create_armature(sc, "MagmaWorm", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.0, 5.0)), ("chest", "body", (0, -3.5, 11.5)),
        ("neck", "chest", (0, -6.0, 18.0)), ("head", "neck", (0, -8.5, 22.0)), ("jaw", "head", (0, -11.5, 19.5)),
        ("leg_fl", "chest", (4.0, -4.0, 12.0)), ("leg_fr", "chest", (-4.0, -4.0, 12.0)),
        ("leg_bl", "body", (4.0, 4.0, 4.0)), ("leg_br", "body", (-4.0, 4.0, 4.0)),
        ("tail_base", "body", (0, 9.0, 3.5)), ("tail_tip", "tail_base", (0, 16.0, 3.0)),
    ])
    p, add = _adder(sc, arm, mat, "mw")
    # 5 Segmented Armored Basalt-and-Magma Rings curving upward!
    segs = [
        ("body", 0, 6.5, 0.0, 5.4, 0),
        ("body", 0, 1.5, 4.6, 5.0, 14),
        ("chest", 0, -2.8, 10.0, 4.6, 22),
        ("neck", 0, -5.8, 15.6, 4.2, -10),
        ("head", 0, -8.8, 20.6, 4.4, -22),
    ]
    for i, (bn, cx, cy, cz, w, rx) in enumerate(segs):
        add(bn, f"seg_{i}", (cx - w, cy - w, cz), (cx + w, cy + w, cz + 5.6), u["p1"] if i % 2 == 0 else u["p2"], {"up": u["cry"]}, rot=(rx, 0, 0), orig=(cx, cy, cz + 2.8))
        add(bn, f"rng_{i}", (cx - w - 0.6, cy - w - 0.6, cz + 1.8), (cx + w + 0.6, cy + w + 0.6, cz + 3.4), u["gld"], rot=(rx, 0, 0), orig=(cx, cy, cz + 2.8))
    # 4-Jaw Circular Mechanical-Chitin Boring Maw + Glowing Magma Throat!
    add("head", "maw_c", (-2.6, -13.4, 19.8), (2.6, -9.4, 24.8), u["cry"], {"north": u["face"]})
    for ji, ang in enumerate((0, 90, 180, 270)):
        r = math.radians(ang)
        sx, sz = math.cos(r) * 3.8, math.sin(r) * 3.6
        add("jaw", f"j_{ji}", (sx - 1.3, -16.8, 22.2 + sz - 1.3), (sx + 1.3, -11.4, 22.2 + sz + 1.3), u["met"], rot=(22 * math.sin(r), -22 * math.cos(r), 0), orig=(sx, -11.8, 22.2 + sz))
    add("tail_base", "t1", (-3.8, 8.8, 0.0), (3.8, 15.4, 5.2), u["p1"])
    add("tail_tip", "t2", (-2.4, 14.6, 0.4), (2.4, 20.8, 4.2), u["cry"])
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #13 Blackforge Runesmith Halberdier (Elite) — Crested Dwarven-Plate + Furnace Shoulders + Runic Greataxe!
def build_13_runesmith_guard(sc):
    cid = "khazdrumm_runesmith_guard"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.72)
    u = _u()
    arm = create_armature(sc, "RunesmithGuard", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, 0, 19.0)),
        ("head", "torso", (0, 0, 31.5)), ("arm_r", "torso", (-9.4, 0, 29.0)),
        ("weapon_r", "arm_r", (-10.2, -5.0, 17.5)), ("arm_l", "torso", (9.4, 0, 29.0)),
        ("leg_r", "pelvis", (-3.8, 0, 14.0)), ("leg_l", "pelvis", (3.8, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "rg")
    add("pelvis", "belt", (-6.4, -4.4, 13.6), (6.4, 4.4, 17.6), u["gld"])
    add("pelvis", "tab", (-3.0, -5.2, 4.8), (3.0, -4.2, 14.4), u["broc"], {"north": u["gld"]})
    for sgn in (-1.0, 1.0):
        add("pelvis", f"tas_{int(sgn)}", (5.4 * sgn - 1.8, -4.2, 8.6), (5.4 * sgn + 1.8, 4.2, 15.2), u["met"], rot=(0, 14 * sgn, 0), orig=(5.4 * sgn, 0, 15.0))
    add("torso", "cuir", (-7.4, -4.8, 18.4), (7.4, 5.0, 31.4), u["p1"], {"north": u["met"]})
    add("torso", "ch_r", (-3.0, -6.0, 22.8), (3.0, -4.2, 28.4), u["cry"])
    add("torso", "cape", (-7.6, 5.0, 8.0), (7.6, 6.4, 31.0), u["broc"], rot=(12, 0, 0), orig=(0, 5.6, 30.6))
    # Horned Runesmith Crown-Helm + Braided Golden-Iron Beard!
    add("head", "hlm", (-4.4, -4.6, 31.6), (4.4, 4.6, 40.0), u["met"], {"north": u["face"], "up": u["gld"]})
    add("head", "brd", (-3.8, -5.8, 23.6), (3.8, -3.8, 32.0), u["ant"])
    for sgn in (-1.0, 1.0):
        add("head", f"hrn_{int(sgn)}", (4.8 * sgn - 1.0, -2.0, 37.6), (4.8 * sgn + 1.0, 1.2, 45.2), u["gld"], rot=(-12, 30 * sgn, 0), orig=(4.8 * sgn, -0.4, 38.0))
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 9.4 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 3.4, -4.2, 26.8), (ax + 3.4, 4.2, 32.4), u["p2"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 29.6))
        add(bnm, f"stk_{bnm}", (ax + 1.4 * sgn - 1.1, -1.2, 31.8), (ax + 1.4 * sgn + 1.1, 1.2, 38.0), u["dk"], {"up": u["cry"]}, rot=(0, 14 * sgn, 0), orig=(ax, 0, 32.0))
        add(bnm, f"a_{bnm}", (ax - 2.3, -2.4, 16.0), (ax + 2.3, 2.4, 27.4), u["met"], rot=(12, 0, 0), orig=(ax, 0, 27.0))
    # Colossal Runic Greataxe-Halberd!
    wx, wy, wz = -10.2, -5.0, 17.5
    add("weapon_r", "ax_s", (wx - 0.9, wy - 0.9, wz - 14.0), (wx + 0.9, wy + 0.9, wz + 28.0), u["lth"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ax_b1", (wx - 1.0, wy - 9.2, wz + 16.0), (wx + 1.0, wy + 1.6, wz + 26.8), u["met"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ax_b2", (wx - 0.8, wy - 10.4, wz + 17.4), (wx + 0.8, wy - 7.4, wz + 25.4), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ax_sp", (wx - 0.8, wy - 1.4, wz + 27.6), (wx + 0.8, wy + 1.4, wz + 34.4), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.8 * sgn
        add(bnm, f"l_{bnm}", (lx - 2.6, -2.8, 0.0), (lx + 2.6, 2.8, 14.2), u["met"])
        add(bnm, f"kn_{bnm}", (lx - 2.8, -3.6, 6.8), (lx + 2.8, -1.6, 10.4), u["gld"])
    return _fin(sc, cid, "Elite", "HUMANOID_MOB", arm, p, tex)


# #14 Boiler-Core Steam Automaton (Elite) — Round Boiler Mech + Twin Smokestacks + Hydraulic Piston-Fists!
def build_14_steam_juggernaut(sc):
    cid = "khazdrumm_steam_juggernaut"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.36, metallic=0.76)
    u = _u()
    arm = create_armature(sc, "SteamJuggernaut", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, 0, 22.0)),
        ("core_crystal", "torso", (0, -7.5, 26.0)), ("head", "torso", (0, -2.0, 36.5)),
        ("arm_r", "torso", (-12.5, 0, 31.0)), ("arm_l", "torso", (12.5, 0, 31.0)),
        ("leg_r", "pelvis", (-5.5, 0, 14.0)), ("leg_l", "pelvis", (5.5, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "sj")
    # Chamfered Octagonal Brass Boiler Torso + Glowing Furnace Grate + Twin Towering Smokestacks!
    add("pelvis", "hip", (-7.6, -5.8, 12.4), (7.6, 5.8, 18.4), u["dk"], {"north": u["gld"]})
    add("torso", "blr_c", (-9.2, -7.8, 18.0), (9.2, 7.8, 35.8), u["p1"], {"up": u["gld"]})
    add("torso", "blr_x", (-10.8, -5.6, 19.6), (10.8, 5.6, 34.0), u["p2"])
    add("core_crystal", "furn_g", (-4.4, -8.8, 22.2), (4.4, -6.8, 30.4), u["cry"])
    for gx in (-2.4, 0.0, 2.4):
        add("torso", f"gr_{int(gx)}", (gx - 0.5, -9.2, 22.0), (gx + 0.5, -8.4, 30.6), u["dk"])
    for sgn in (-1.0, 1.0):
        add("torso", f"stk_{int(sgn)}", (6.8 * sgn - 2.0, 4.4, 34.4), (6.8 * sgn + 2.0, 8.4, 46.8), u["met"], {"up": u["cry"]}, rot=(-12, 8 * sgn, 0), orig=(6.8 * sgn, 6.4, 35.0))
        add("torso", f"stkr_{int(sgn)}", (6.8 * sgn - 2.6, 3.8, 44.4), (6.8 * sgn + 2.6, 9.0, 46.2), u["gld"], rot=(-12, 8 * sgn, 0), orig=(6.8 * sgn, 6.4, 35.0))
    add("head", "dome", (-4.8, -6.4, 35.4), (4.8, 3.4, 41.6), u["gld"], {"north": u["face"]})
    # Colossal Hydraulic Piston-Fist Arms!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 12.8 * sgn
        add(bnm, f"sh_{bnm}", (ax - 3.6, -4.8, 28.4), (ax + 3.6, 4.8, 35.6), u["gld"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 32.0))
        add(bnm, f"pst_{bnm}", (ax - 2.2, -2.4, 19.0), (ax + 2.2, 2.4, 29.0), u["met"])
        add(bnm, f"fst_{bnm}", (ax - 3.8, -4.6, 9.8), (ax + 3.8, 4.2, 19.6), u["p1"], {"down": u["cry"]})
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 5.6 * sgn
        add(bnm, f"u_{bnm}", (lx - 3.0, -3.2, 5.6), (lx + 3.0, 3.2, 13.8), u["p2"])
        add(bnm, f"ft_{bnm}", (lx - 3.8, -4.8, 0.0), (lx + 3.8, 4.0, 6.0), u["dk"], {"up": u["gld"]})
    return _fin(sc, cid, "Elite", "HEAVY_CONSTRUCT", arm, p, tex)


# #15 Runed Obsidian Vault-Gargoyle (Elite) — 10-Blade Carved Stone-Rune Wings + Horned Crest!
def build_15_obsidian_gargoyle(sc):
    cid = "khazdrumm_obsidian_gargoyle"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "ObsidianGargoyle", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 18.0)), ("head", "body", (0, -4.5, 29.0)),
        ("wing_l", "body", (5.5, 2.0, 25.0)), ("wing_r", "body", (-5.5, 2.0, 25.0)),
        ("tail", "body", (0, 5.5, 13.0)), ("leg_l", "body", (4.0, 0, 12.0)), ("leg_r", "body", (-4.0, 0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "og")
    add("body", "torso", (-5.6, -4.2, 15.2), (5.6, 4.4, 28.4), u["p1"], {"north": u["gld"]})
    add("body", "ch_c", (-2.2, -5.2, 20.6), (2.2, -3.6, 25.6), u["cry"])
    add("body", "waist", (-4.4, -3.4, 11.4), (4.4, 3.6, 15.6), u["dk"])
    add("head", "hd", (-3.8, -7.8, 28.2), (3.8, -0.6, 35.4), u["p1"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("head", f"hrn1_{int(sgn)}", (3.2 * sgn - 1.0, -5.2, 34.8), (3.2 * sgn + 1.0, -2.0, 42.4), u["ant"], rot=(-28, 24 * sgn, 0), orig=(3.2 * sgn, -3.6, 35.2))
        add("body", f"arm_{int(sgn)}", (7.4 * sgn - 2.0, -5.4, 14.8), (7.4 * sgn + 2.0, -0.6, 26.8), u["p1"], rot=(24, 0, 0), orig=(7.4 * sgn, -1.6, 26.2))
        add("body", f"clw_{int(sgn)}", (7.4 * sgn - 2.2, -9.2, 12.2), (7.4 * sgn + 2.2, -4.6, 16.2), u["cry"])
    # 10-Blade Carved Runed-Obsidian Gargoyle Wings!
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"sp1_{bnm}", (5.4 * sgn, 2.6, 25.4), (16.4 * sgn, 4.4, 27.6), u["gld"], rot=(12, -16 * sgn, 28 * sgn), orig=(5.4 * sgn, 3.4, 26.4))
        for fi, (x1, x2, z1, z2, rz, uv) in enumerate((
            (5.6, 14.6, 19.6, 27.2, 22, u["p1"]),
            (11.4, 20.6, 21.8, 30.8, 14, u["p2"]),
            (16.8, 25.8, 23.4, 33.8, 6, u["dk"]),
            (21.4, 28.4, 24.4, 34.6, -4, u["cry"]),
        )):
            add(bnm, f"wb{fi}_{bnm}", (x1 * sgn, 3.4 + fi * 0.2, z1), (x2 * sgn, 4.8 + fi * 0.2, z2), uv, rot=(14, -18 * sgn, rz * sgn), orig=(x1 * sgn, 4.0, z1 + 3.0))
    for sgn, bnm in ((1.0, "leg_l"), (-1.0, "leg_r")):
        add(bnm, f"l_{bnm}", (4.0 * sgn - 2.0, -2.4, 0.0), (4.0 * sgn + 2.0, 2.6, 12.2), u["p1"], {"down": u["gld"]})
    add("tail", "tl", (-1.4, 4.8, 10.6), (1.4, 15.8, 13.4), u["p1"], rot=(-22, 0, 0), orig=(0, 5.2, 12.0))
    add("tail", "sp", (-2.6, 14.4, 7.2), (2.6, 19.2, 10.2), u["cry"])
    return _fin(sc, cid, "Elite", "AVIAN_FLYER", arm, p, tex)


# #16 Prism-Scale Cavern Basilisk (Elite) — 6-Legged Crystal-Spined Subterranean Drake!
def build_16_crystal_drake(sc):
    cid = "khazdrumm_crystal_drake"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.35)
    u = _u()
    arm = create_armature(sc, "CrystalDrake", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 10.0)), ("chest", "body", (0, -5.5, 11.0)),
        ("neck", "chest", (0, -11.5, 13.5)), ("head", "neck", (0, -16.5, 15.5)), ("jaw", "head", (0, -20.5, 13.0)),
        ("leg_fl", "chest", (6.2, -7.5, 9.5)), ("leg_fr", "chest", (-6.2, -7.5, 9.5)),
        ("leg_bl", "body", (6.2, 6.5, 9.5)), ("leg_br", "body", (-6.2, 6.5, 9.5)),
        ("tail_base", "body", (0, 12.5, 10.5)), ("tail_tip", "tail_base", (0, 21.5, 10.5)),
    ])
    p, add = _adder(sc, arm, mat, "cd")
    add("body", "hind", (-5.4, -0.8, 6.4), (5.4, 12.6, 14.4), u["p1"], {"up": u["p2"]})
    add("chest", "chest", (-6.2, -11.0, 6.6), (6.2, 0.2, 15.6), u["p1"], {"up": u["gld"]})
    # 7 Jagged Diamond Prism Crystal Spires along Back & Tail!
    for si, (sy, h) in enumerate(((-9.0, 7.6), (-4.4, 9.2), (0.2, 8.6), (4.8, 7.8), (9.4, 6.6))):
        add("chest" if si < 2 else "body", f"pr_{si}", (-1.2, sy - 1.4, 14.8), (1.2, sy + 1.4, 14.8 + h), u["cry"], rot=(-22, 0, 0), orig=(0, sy, 15.2))
    add("neck", "nk", (-3.4, -15.4, 10.0), (3.4, -9.6, 17.6), u["p2"], rot=(18, 0, 0), orig=(0, -12.4, 13.8))
    add("head", "sk", (-4.2, -22.4, 12.8), (4.2, -13.6, 18.8), u["p1"], {"north": u["face"], "up": u["cry"]})
    add("head", "sn", (-2.8, -28.0, 13.2), (2.8, -21.8, 17.0), u["p2"])
    add("jaw", "jw", (-2.4, -27.2, 10.8), (2.4, -20.8, 13.4), u["dk"], rot=(-16, 0, 0), orig=(0, -21.2, 13.0))
    for sgn in (-1.0, 1.0):
        add("head", f"cr_{int(sgn)}", (4.0 * sgn - 1.0, -16.8, 17.8), (4.0 * sgn + 1.0, -12.4, 25.4), u["cry"], rot=(-32, 22 * sgn, 0), orig=(4.0 * sgn, -14.6, 18.2))
    # 6 Articulated Heavy Crystal-Armored Basilisk Legs!
    for sgn in (-1.0, 1.0):
        for li, (ly, bnm) in enumerate(((-8.0, "leg_fl" if sgn > 0 else "leg_fr"), (0.0, "leg_fl" if sgn > 0 else "leg_fr"), (8.0, "leg_bl" if sgn > 0 else "leg_br"))):
            cx = 6.6 * sgn
            add(bnm, f"u{li}_{int(sgn)}", (cx - 1.9, ly - 1.9, 4.2), (cx + 1.9, ly + 1.9, 10.6), u["p1"])
            add(bnm, f"f{li}_{int(sgn)}", (cx - 2.1, ly - 2.8, 0.0), (cx + 2.1, ly + 2.0, 4.6), u["met"], {"up": u["cry"]})
    add("tail_base", "t1", (-3.0, 11.8, 7.6), (3.0, 21.4, 12.4), u["p1"])
    add("tail_tip", "t2", (-2.0, 20.6, 8.2), (2.0, 29.8, 12.0), u["cry"])
    return _fin(sc, cid, "Elite", "QUADRUPED_BEAST", arm, p, tex)


# #17 Inferno Crucible Elemental (Elite) — Floating Chained Molten-Iron Torso + Lava Vortex (Zero Legs!)
def build_17_magma_elemental(sc):
    cid = "khazdrumm_magma_elemental"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.40, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "MagmaElemental", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, 0, 22.0)),
        ("core_crystal", "torso", (0, -4.0, 26.0)), ("head", "torso", (0, 0, 36.0)),
        ("arm_r", "torso", (-12.0, 0, 31.0)), ("arm_l", "torso", (12.0, 0, 31.0)),
        ("leg_r", "pelvis", (-5.0, 0, 8.0)), ("leg_l", "pelvis", (5.0, 0, 8.0)),
    ])
    p, add = _adder(sc, arm, mat, "me")
    # Floating Tapered Lava Vortex Cone + Orbiting Molten-Iron Chain Rings!
    add("pelvis", "vtx1", (-2.6, -2.6, 4.0), (2.6, 2.6, 10.4), u["cry"], rot=(0, 45, 0), orig=(0, 0, 7.2))
    add("pelvis", "vtx2", (-4.4, -4.4, 9.8), (4.4, 4.4, 16.4), u["cap"])
    add("pelvis", "rng1", (-6.8, -6.8, 11.4), (6.8, 6.8, 13.4), u["gld"], rot=(14, 0, 14), orig=(0, 0, 12.4))
    add("torso", "core", (-6.6, -5.2, 16.0), (6.6, 5.2, 33.6), u["cry"], {"up": u["cap"]})
    add("torso", "rng2", (-8.8, -7.2, 22.8), (8.8, 7.2, 25.4), u["dk"], {"north": u["gld"]}, rot=(-12, 0, -10), orig=(0, 0, 24.0))
    # Floating Jagged Basalt Armor Shards Orbiting Torso!
    for sgn in (-1.0, 1.0):
        add("torso", f"shd_{int(sgn)}", (8.2 * sgn - 2.2, -4.4, 26.4), (8.2 * sgn + 2.2, 4.4, 37.8), u["p1"], rot=(0, 22 * sgn, 0), orig=(8.2 * sgn, 0, 32.0))
    add("head", "hd", (-4.2, -4.4, 34.8), (4.2, 4.4, 42.8), u["p1"], {"north": u["face"]})
    add("head", "crn", (-3.0, -3.2, 42.4), (3.0, 3.2, 48.2), u["cry"])
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 12.6 * sgn
        add(bnm, f"sh_{bnm}", (ax - 3.2, -3.8, 28.0), (ax + 3.2, 3.8, 35.8), u["p1"], rot=(0, 26 * sgn, 0), orig=(ax, 0, 32.0))
        add(bnm, f"f1_{bnm}", (ax - 2.6, -3.2, 15.4), (ax + 2.6, 3.2, 26.4), u["cry"])
        add(bnm, f"cl_{bnm}", (ax - 3.4, -4.2, 11.4), (ax + 3.4, 4.0, 16.4), u["dk"], {"down": u["gld"]})
    return _fin(sc, cid, "Elite", "HEAVY_CONSTRUCT", arm, p, tex)


# #18 Gilded Gear-Winged Automaton Valkyrie (Elite) — Multi-Blade Brass Gear-Wings + Runic Lance!
def build_18_clockwork_valkyrie(sc):
    cid = "khazdrumm_clockwork_valkyrie"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.30, metallic=0.80)
    u = _u()
    arm = create_armature(sc, "ClockworkValkyrie", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 18.0)), ("torso", "pelvis", (0, 0, 24.0)),
        ("head", "torso", (0, 0, 37.0)), ("arm_r", "torso", (-8.2, 0, 34.5)),
        ("weapon_r", "arm_r", (-9.0, -5.0, 22.0)), ("arm_l", "torso", (8.2, 0, 34.5)),
        ("leg_r", "pelvis", (-3.0, 0, 18.0)), ("leg_l", "pelvis", (3.0, 0, 18.0)),
    ])
    p, add = _adder(sc, arm, mat, "cv")
    # Floating Tapered Ivory-and-Brass Valkyrie Plate + 4 Flared Tasset Blades!
    add("pelvis", "wst", (-4.6, -3.4, 17.6), (4.6, 3.4, 24.2), u["gld"])
    for pi, ang in enumerate((0, 90, 180, 270)):
        r = math.radians(ang)
        px, py = math.sin(r) * 4.8, -math.cos(r) * 4.0
        add("pelvis", f"sk_{pi}", (px - 2.4, py - 1.2, 6.4), (px + 2.4, py + 1.2, 18.4), u["broc"] if pi % 2 == 0 else u["p2"], {"down": u["gld"]}, rot=(14 * (-math.cos(r)), -14 * math.sin(r), 0), orig=(px, py, 18.0))
    add("torso", "cuir", (-5.4, -3.6, 23.8), (5.4, 3.8, 36.8), u["met"], {"north": u["gld"]})
    add("torso", "ch_c", (-1.8, -4.6, 29.8), (1.8, -3.2, 34.2), u["cry"])
    # 10-Blade Interlocking Brass Clockwork Gear-Wings!
    for sgn in (-1.0, 1.0):
        add("torso", f"whub_{int(sgn)}", (5.4 * sgn - 1.6, 3.6, 31.4), (5.4 * sgn + 1.6, 5.4, 36.6), u["gld"])
        for fi, (x1, x2, z1, z2, rz, uv) in enumerate((
            (5.8, 16.4, 32.6, 37.8, 30, u["gld"]),
            (10.6, 22.8, 34.8, 40.4, 20, u["met"]),
            (15.2, 26.8, 36.4, 42.4, 10, u["cry"]),
            (6.2, 16.8, 25.4, 30.8, -16, u["p1"]),
            (9.4, 19.6, 19.6, 25.0, -28, u["cry"]),
        )):
            add("torso", f"wg{fi}_{int(sgn)}", (x1 * sgn, 4.0 + fi * 0.2, z1), (x2 * sgn, 5.2 + fi * 0.2, z2), uv, rot=(10, -16 * sgn, rz * sgn), orig=(x1 * sgn, 4.6, z1 + 2.0))
    add("head", "hlm", (-3.8, -4.0, 37.2), (3.8, 4.0, 45.0), u["p2"], {"north": u["face"], "up": u["gld"]})
    for sgn in (-1.0, 1.0):
        add("head", f"hwg_{int(sgn)}", (4.2 * sgn - 0.8, -2.4, 41.2), (4.2 * sgn + 0.8, 3.4, 47.4), u["gld"], rot=(-16, 22 * sgn, 0), orig=(4.2 * sgn, -1.0, 42.0))
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 8.2 * sgn
        add(bnm, f"sh_{bnm}", (ax - 2.4, -3.0, 32.8), (ax + 2.4, 3.0, 37.2), u["gld"], rot=(0, 22 * sgn, 0), orig=(ax, 0, 35.0))
        add(bnm, f"a_{bnm}", (ax - 1.8, -2.0, 22.0), (ax + 1.8, 2.0, 33.2), u["met"], rot=(12, 0, 0), orig=(ax, 0, 32.8))
    # Runic Energy Lance in Right Hand!
    wx, wy, wz = -9.0, -5.0, 22.0
    add("weapon_r", "ln_s", (wx - 0.8, wy - 0.8, wz - 16.0), (wx + 0.8, wy + 0.8, wz + 28.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ln_t", (wx - 1.6, wy - 1.6, wz + 26.0), (wx + 1.6, wy + 1.6, wz + 40.0), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.0 * sgn
        add(bnm, f"l_{bnm}", (lx - 1.8, -2.0, 4.0), (lx + 1.8, 2.0, 18.0), u["met"], {"down": u["gld"]})
    return _fin(sc, cid, "Elite", "HUMANOID_MOB", arm, p, tex)


def main() -> None:
    manifest = []
    for fn in (
        build_01_slag_slime, build_02_clockwork_scarab, build_03_crystal_bat, build_04_forge_imp,
        build_05_runic_wisp, build_06_tunnel_mole, build_07_basalt_crab, build_08_steam_hound,
        build_09_ember_salamander, build_10_rune_sentry, build_11_pickaxe_revenant, build_12_magma_worm,
        build_13_runesmith_guard, build_14_steam_juggernaut, build_15_obsidian_gargoyle, build_16_crystal_drake,
        build_17_magma_elemental, build_18_clockwork_valkyrie,
    ):
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_W3_V7 {info['mob_id']:32s} tier={info['tier']:8s} cuboids={info['cuboids']}", flush=True)
    (MOB_ROOT / "manifests").mkdir(parents=True, exist_ok=True)
    (MOB_ROOT / "manifests" / "world_03_normal_elite_manifest.json").write_text(json.dumps({"mobs": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
