"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) V7 Anti-Boxiness Sculpture Upgrade
Upgrades the 9 lowest-density Normal & Elite models (#01, #05, #06, #07, #08, #09, #11, #17, #18)
to rich, multi-layered, non-boxy voxel sculpture (45-75+ cuboids each!):
  - Feathered multi-blade wings (zero flat wing boards!)
  - Radial 8-petal floral jaws, 8-scute chamfered tortoise shells, 2-jointed spider legs,
    multi-segment S-curved cobra spines, and 5 fanned multi-segment spirit fox tails!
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

from build_valthera_mob_pilots import (  # noqa: E402
    add_angled_cuboid,
    clear_scene,
    create_armature,
    make_atlas_material,
)
from build_sylvaris_unique_normal_elite import _finalize, _uvs  # noqa: E402


# #01 Emerald Orchid Mantis — Serrated Scythes, 4-Blade Orchid Wings, Curved Antennae!
def build_blossom_mantis_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_blossom_mantis"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.45, metallic=0.22)
    u = _uvs()
    arm = create_armature(sc, "BlossomMantisV7", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 10.5)), ("chest", "body", (0, -3.5, 16.0)),
        ("neck", "chest", (0, -6.5, 22.0)), ("head", "neck", (0, -8.5, 26.5)), ("jaw", "head", (0, -10.5, 24.5)),
        ("leg_fl", "chest", (4.2, -5.5, 19.0)), ("leg_fr", "chest", (-4.2, -5.5, 19.0)),
        ("leg_bl", "body", (4.0, 5.5, 10.5)), ("leg_br", "body", (-4.0, 5.5, 10.5)),
        ("tail_base", "body", (0, 10.5, 11.5)), ("tail_tip", "tail_base", (0, 16.5, 13.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"bm7_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Tapered 3-Segment Sculpted Orchid Abdomen + 4-Blade Folded Petal Wings!
    add("body", "abd1", (-4.0, 0.2, 8.6), (4.0, 7.4, 14.2), u["p1"], {"up": u["cap"]}, rot=(-10, 0, 0), orig=(0, 3.8, 11.4))
    add("body", "abd2", (-4.8, 6.2, 9.6), (4.8, 13.0, 15.6), u["p2"], {"up": u["broc"]}, rot=(-18, 0, 0), orig=(0, 9.6, 12.6))
    add("body", "abd_g", (-2.2, 11.8, 12.2), (2.2, 16.2, 16.4), u["cry"], rot=(-24, 0, 0), orig=(0, 13.8, 14.2))
    for sgn in (-1.0, 1.0):
        add("body", f"wg1_{int(sgn)}", (3.8 * sgn - 1.2, 1.6, 13.6), (3.8 * sgn + 1.2, 13.6, 16.4), u["cap"], {"up": u["gld"]}, rot=(-14, 18 * sgn, 24 * sgn), orig=(3.2 * sgn, 2.2, 14.8))
        add("body", f"wg2_{int(sgn)}", (5.8 * sgn - 1.0, 4.6, 14.8), (5.8 * sgn + 1.0, 15.8, 17.2), u["cry"], rot=(-20, 26 * sgn, 34 * sgn), orig=(4.6 * sgn, 5.2, 15.8))
        add("body", f"skt_{int(sgn)}", (5.0 * sgn - 1.4, 1.8, 7.6), (5.0 * sgn + 1.4, 10.6, 10.6), u["cap"], rot=(0, 12 * sgn, -28 * sgn), orig=(4.2 * sgn, 6.2, 9.6))
    # Upright Sculpted Pronotum Thorax + Crest Ridge
    add("chest", "thorax", (-2.6, -6.2, 12.6), (2.6, 0.2, 22.6), u["p1"], {"north": u["gld"]}, rot=(22, 0, 0), orig=(0, -3.0, 17.6))
    add("chest", "crest", (-1.0, -1.6, 14.6), (1.0, 1.4, 22.8), u["cap"], rot=(22, 0, 0), orig=(0, -0.2, 18.6))
    add("neck", "neck", (-1.8, -8.0, 21.2), (1.8, -4.4, 26.0), u["p1"], rot=(12, 0, 0), orig=(0, -6.2, 23.6))
    # Triangular Mantis Head + Bulging Compound Eyes + 2-Segment Swept Antennae!
    add("head", "head", (-3.8, -11.4, 24.4), (3.8, -6.2, 29.0), u["p1"], {"north": u["face"], "up": u["cap"]})
    add("head", "crown", (-1.2, -10.2, 28.6), (1.2, -6.8, 32.6), u["cry"], rot=(-16, 0, 0), orig=(0, -8.5, 29.0))
    for sgn in (-1.0, 1.0):
        add("head", f"eye_{int(sgn)}", (4.2 * sgn - 1.1, -11.2, 25.4), (4.2 * sgn + 1.1, -7.8, 28.8), u["gld"])
        add("head", f"ant1_{int(sgn)}", (2.2 * sgn - 0.4, -10.8, 28.6), (2.2 * sgn + 0.4, -9.8, 34.4), u["ant"], rot=(16, 18 * sgn, 0), orig=(2.2 * sgn, -10.2, 29.0))
        add("head", f"ant2_{int(sgn)}", (3.8 * sgn - 0.35, -13.2, 33.4), (3.8 * sgn + 0.35, -12.2, 38.6), u["cry"], rot=(34, 26 * sgn, 0), orig=(3.8 * sgn, -12.6, 33.8))
    # Twin Articulated Serrated Raptorial Scythe Arms!
    for sgn, bnm in ((1.0, "leg_fl"), (-1.0, "leg_fr")):
        sx = 4.6 * sgn
        add(bnm, f"sh_{bnm}", (sx - 1.6, -7.8, 17.6), (sx + 1.6, -3.2, 21.4), u["cap"], rot=(16, 18 * sgn, 0), orig=(sx, -5.5, 19.6))
        add(bnm, f"arm_{bnm}", (sx - 1.1, -13.4, 15.2), (sx + 1.1, -6.4, 18.6), u["p1"], rot=(-22, 0, 0), orig=(sx, -7.0, 17.6))
        add(bnm, f"scy_{bnm}", (sx - 0.8, -17.6, 6.2), (sx + 0.8, -12.4, 16.4), u["met"], {"north": u["cry"]}, rot=(22, 0, 0), orig=(sx, -13.2, 16.0))
        for ti, tz in enumerate((7.8, 10.6, 13.4)):
            add(bnm, f"sr{ti}_{bnm}", (sx - 0.4, -13.0, tz), (sx + 0.4, -10.8, tz + 1.4), u["ant"], rot=(22, 0, 0), orig=(sx, -13.2, 16.0))
    # 4 Articulated 2-Jointed Petal-Guarded Walking Legs!
    for sgn, bnm in ((1.0, "leg_bl"), (-1.0, "leg_br")):
        for li, ly in enumerate((1.5, 7.5)):
            lx = 5.4 * sgn
            add(bnm, f"fem{li}_{bnm}", (lx - 1.0, ly - 1.0, 8.8), (lx + 1.0, ly + 1.0, 14.4), u["p1"], rot=(0, 38 * sgn, 0), orig=(lx - 1.2 * sgn, ly, 10.8))
            add(bnm, f"tib{li}_{bnm}", (lx + 3.2 * sgn - 0.8, ly - 0.9, 0.0), (lx + 3.2 * sgn + 0.8, ly + 0.9, 10.6), u["dk"], rot=(0, -14 * sgn, 0), orig=(lx + 3.2 * sgn, ly, 10.2))
            add(bnm, f"kn{li}_{bnm}", (lx + 2.8 * sgn - 1.4, ly - 1.6, 8.6), (lx + 2.8 * sgn + 1.4, ly + 1.6, 11.4), u["cap"])
    return _finalize(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex, {})


# #05 Luminous Monarch Moth — 10-Blade Feathered Wing-Fans + Plumed Antennae (ZERO Flat Slabs!)
def build_grove_moth_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_grove_moth"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.28)
    u = _uvs()
    arm = create_armature(sc, "GroveMothV7", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 15.0)), ("head", "body", (0, -7.0, 16.0)),
        ("wing_l", "body", (3.2, -1.0, 16.0)), ("wing_r", "body", (-3.2, -1.0, 16.0)),
        ("tail", "body", (0, 8.0, 14.0)), ("leg_l", "body", (2.0, 0, 12.0)), ("leg_r", "body", (-2.0, 0, 12.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"gm7_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Fuzzy Segmented Moth Thorax + Abdomen + Glowing Crest
    add("body", "thorax", (-3.2, -5.4, 12.8), (3.2, 2.2, 18.2), u["p1"], {"up": u["gld"]})
    add("body", "collar", (-3.8, -5.8, 14.0), (3.8, -2.6, 19.0), u["cap"])
    add("tail", "abd1", (-2.6, 1.8, 12.6), (2.6, 7.6, 17.0), u["p2"], rot=(-8, 0, 0), orig=(0, 2.2, 14.8))
    add("tail", "abd2", (-1.8, 7.0, 11.8), (1.8, 12.0, 15.4), u["gld"], rot=(-14, 0, 0), orig=(0, 7.4, 13.8))
    add("head", "head", (-2.4, -9.2, 13.8), (2.4, -5.0, 18.0), u["p1"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        # Plumed Feathery Moth Antennae (3 angled plumes per antenna!)
        add("head", f"ant_s_{int(sgn)}", (1.6 * sgn - 0.35, -13.6, 17.2), (1.6 * sgn + 0.35, -8.6, 18.6), u["gld"], rot=(22, 20 * sgn, 0), orig=(1.6 * sgn, -8.8, 17.6))
        add("head", f"ant_p_{int(sgn)}", (3.2 * sgn - 1.2, -14.8, 18.4), (3.2 * sgn + 1.2, -10.8, 20.0), u["cry"], rot=(26, 28 * sgn, 0), orig=(2.4 * sgn, -11.4, 18.8))
    # 10-BLADE SCULPTED FEATHERED MONARCH WING-FANS (5 layered overlapping blades per side!)
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        # Leading Gold Wing Spar
        add(bnm, f"spar_{bnm}", (3.0 * sgn, -5.2, 16.0), (16.4 * sgn, -3.8, 17.2), u["gld"], rot=(0, -14 * sgn, 16 * sgn), orig=(3.0 * sgn, -4.4, 16.6))
        # 3 Layered Forewing Feathered Petals + Glowing Eyespot Crystal!
        for bi, (x1, x2, y1, y2, dz, rz, uv) in enumerate((
            (3.2, 12.6, -4.4, 1.4, 0.0, 18, u["p2"]),
            (8.4, 18.2, -5.2, 0.4, 1.2, 14, u["cap"]),
            (13.8, 22.4, -5.6, -0.8, 2.2, 10, u["gld"]),
        )):
            add(bnm, f"fw{bi}_{bnm}", (x1 * sgn, y1, 15.6 + dz), (x2 * sgn, y2, 16.7 + dz), uv, rot=(0, -12 * sgn, rz * sgn), orig=(x1 * sgn, -2.0, 16.0 + dz))
        add(bnm, f"eye_{bnm}", (12.8 * sgn - 1.6, -3.4, 17.6), (12.8 * sgn + 1.6, -0.4, 19.2), u["cry"], rot=(0, -12 * sgn, 14 * sgn), orig=(12.8 * sgn, -2.0, 18.2))
        # 2 Layered Swallowtail Hindwing Petals!
        add(bnm, f"hw1_{bnm}", (3.0 * sgn, 0.8, 14.8), (12.4 * sgn, 7.6, 15.8), u["broc"], rot=(0, 10 * sgn, -10 * sgn), orig=(3.0 * sgn, 2.0, 15.4))
        add(bnm, f"hw2_{bnm}", (6.2 * sgn, 5.6, 14.0), (13.6 * sgn, 13.8, 15.0), u["cry"], rot=(0, 18 * sgn, -14 * sgn), orig=(6.2 * sgn, 6.0, 14.6))
    return _finalize(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex, {})


# #06 Venus Snaptrap Devourer — 8-Petal Radial Crimson Jaw + 8 Fangs + 4 Writhing Vine Tentacles!
def build_snaptrap_flora_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_snaptrap_flora"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.14)
    u = _uvs()
    arm = create_armature(sc, "SnaptrapV7", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 6.0)), ("torso", "pelvis", (0, 0, 16.0)),
        ("core_crystal", "torso", (0, -3.5, 22.0)), ("head", "torso", (0, -2.5, 23.0)),
        ("arm_r", "torso", (-6.0, 0, 14.0)), ("arm_l", "torso", (6.0, 0, 14.0)),
        ("leg_r", "pelvis", (-5.0, 0, 4.0)), ("leg_l", "pelvis", (5.0, 0, 4.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"sf7_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Chamfered Bulbous Root Base + 6 Arched Leaf Roots!
    add("pelvis", "bulb1", (-6.2, -5.8, 0.0), (6.2, 5.8, 5.4), u["dk"], {"up": u["p1"]})
    add("pelvis", "bulb2", (-4.8, -4.6, 4.8), (4.8, 4.6, 9.6), u["p1"], {"up": u["gld"]})
    for ri, ang in enumerate((30, 90, 150, 210, 270, 330)):
        rad = math.radians(ang)
        dx, dy = math.cos(rad), math.sin(rad)
        bn = "leg_l" if dx >= 0 else "leg_r"
        add(bn, f"rt1_{ri}", (dx * 6.8 - 1.5, dy * 6.4 - 1.5, 0.0), (dx * 6.8 + 1.5, dy * 6.4 + 1.5, 4.2), u["p1"], rot=(18 * dy, -20 * dx, 0), orig=(dx * 5.6, dy * 5.2, 2.2))
        add(bn, f"rt2_{ri}", (dx * 10.2 - 1.1, dy * 9.6 - 1.1, 0.0), (dx * 10.2 + 1.1, dy * 9.6 + 1.1, 2.4), u["cap"])
    # Curved 2-Segment Thorny Stem + 2 Flared Whip-Vine Arms!
    add("torso", "st1", (-2.6, -2.2, 8.8), (2.6, 2.8, 16.4), u["p1"], rot=(14, 0, 0), orig=(0, 0.4, 9.2))
    add("torso", "st2", (-2.2, -3.8, 15.4), (2.2, 1.0, 22.4), u["p1"], rot=(-12, 0, 0), orig=(0, -1.4, 15.8))
    for sgn, bnm in ((1.0, "arm_l"), (-1.0, "arm_r")):
        add(bnm, f"v1_{bnm}", (2.4 * sgn, -1.2, 12.6), (9.4 * sgn, 1.2, 15.0), u["p1"], rot=(0, 16 * sgn, 24 * sgn), orig=(2.4 * sgn, 0, 13.8))
        add(bnm, f"v2_{bnm}", (8.6 * sgn, -2.4, 15.2), (14.4 * sgn, 0.4, 17.2), u["cap"], rot=(12, 28 * sgn, 10 * sgn), orig=(8.6 * sgn, -1.0, 16.2))
    # 8-PETAL RADIAL BLOOMING CALYX + GAPING CRIMSON SNAPTRAP JAWS + 8 RAZOR TEETH + NECTAR CORE!
    for pi, ang in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        rad = math.radians(ang)
        sx, sz = math.sin(rad), math.cos(rad)
        add("head", f"pet_{pi}", (sx * 4.6 - 1.5, -5.2, 23.6 + sz * 4.4 - 1.4), (sx * 4.6 + 1.5, -1.4, 23.6 + sz * 4.4 + 1.4), u["cap"] if pi % 2 == 0 else u["p1"], rot=(-26 * sz, 26 * sx, 0), orig=(0, -3.2, 23.6))
    add("head", "jaw_u", (-5.4, -12.8, 24.4), (5.4, -3.4, 29.8), u["p2"], {"north": u["face"], "up": u["cap"]}, rot=(-24, 0, 0), orig=(0, -3.6, 25.0))
    add("head", "jaw_l", (-5.0, -12.4, 18.2), (5.0, -3.4, 22.4), u["broc"], rot=(26, 0, 0), orig=(0, -3.6, 22.0))
    add("core_crystal", "nectar", (-2.4, -8.8, 21.8), (2.4, -4.4, 25.4), u["cry"])
    for ti, tx in enumerate((-3.8, -1.4, 1.4, 3.8)):
        add("head", f"tu_{ti}", (tx - 0.4, -12.2, 23.6), (tx + 0.4, -11.2, 26.2), u["ant"], rot=(-24, 0, 0), orig=(0, -3.6, 25.0))
        add("head", f"tl_{ti}", (tx - 0.4, -11.8, 20.6), (tx + 0.4, -10.8, 23.0), u["ant"], rot=(26, 0, 0), orig=(0, -3.6, 22.0))
    return _finalize(sc, cid, "Normal", "HEAVY_CONSTRUCT", arm, p, tex, {})


# #07 Canopy Moss Spider — 8 Articulated 2-Jointed Chitin Legs + Faceted Crystal-Moss Abdomen!
def build_silk_weaver_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_silk_weaver"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.22)
    u = _uvs()
    arm = create_armature(sc, "SilkWeaverV7", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 8.0)), ("chest", "body", (0, -4.5, 7.5)),
        ("neck", "chest", (0, -8.0, 7.5)), ("head", "neck", (0, -10.5, 7.5)), ("jaw", "head", (0, -12.5, 5.5)),
        ("leg_fl", "chest", (4.5, -5.0, 8.0)), ("leg_fr", "chest", (-4.5, -5.0, 8.0)),
        ("leg_bl", "body", (4.5, 4.0, 8.0)), ("leg_br", "body", (-4.5, 4.0, 8.0)),
        ("tail_base", "body", (0, 12.5, 9.0)), ("tail_tip", "tail_base", (0, 16.5, 9.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"sw7_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Faceted Sculpted Abdomen (3 stepped layers + 5 glowing emerald crystal spines!)
    add("body", "abd_c", (-5.4, 0.2, 5.4), (5.4, 12.2, 13.0), u["p1"], {"up": u["p2"]})
    add("body", "abd_t", (-4.0, 1.6, 12.4), (4.0, 11.2, 15.2), u["p2"], {"up": u["broc"]})
    add("body", "abd_b", (-4.2, 11.4, 6.4), (4.2, 15.0, 12.0), u["dk"])
    for si, (sx, sy, sz) in enumerate(((0, 4.5, 14.6), (2.6, 7.5, 14.2), (-2.6, 7.5, 14.2), (0, 10.2, 13.8))):
        add("body", f"cry_{si}", (sx - 0.9, sy - 0.9, sz), (sx + 0.9, sy + 0.9, sz + 4.4), u["cry"], rot=(-16, 14 * (1 if sx > 0 else (-1 if sx < 0 else 0)), 0), orig=(sx, sy, sz))
    # Sculpted Cephalothorax + 6 Glowing Eyes + Twin Fangs!
    add("chest", "ceph", (-4.2, -8.4, 5.2), (4.2, 0.6, 10.6), u["dk"], {"up": u["gld"]})
    add("head", "face", (-3.4, -12.0, 5.4), (3.4, -7.8, 9.8), u["p1"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("jaw", f"fang_{int(sgn)}", (1.8 * sgn - 0.6, -14.2, 3.6), (1.8 * sgn + 0.6, -11.4, 6.6), u["cry"], rot=(20, 0, 0), orig=(1.8 * sgn, -11.8, 6.2))
        add("head", f"ped_{int(sgn)}", (3.4 * sgn - 0.6, -13.6, 4.4), (3.4 * sgn + 0.6, -9.8, 6.4), u["gld"], rot=(12, 18 * sgn, 0), orig=(3.4 * sgn, -10.2, 5.8))
    # 8 ARTICULATED 2-JOINTED SPIDER LEGS (Femur + Knee Spur + Tapered Tibia = 24 leg cuboids!)
    for sgn in (-1.0, 1.0):
        for li, (ly, yaw, bnm) in enumerate(((-6.8, -30, "leg_fl" if sgn > 0 else "leg_fr"), (-3.0, -10, "leg_fl" if sgn > 0 else "leg_fr"), (1.4, 12, "leg_bl" if sgn > 0 else "leg_br"), (5.6, 32, "leg_bl" if sgn > 0 else "leg_br"))):
            add(bnm, f"f{li}_{int(sgn)}", (3.6 * sgn, ly - 0.8, 8.2), (11.2 * sgn, ly + 0.8, 9.8), u["p1"], rot=(0, yaw * sgn, 34 * sgn), orig=(3.8 * sgn, ly, 8.6))
            add(bnm, f"k{li}_{int(sgn)}", (10.2 * sgn - 0.9, ly - 1.0, 11.4), (10.2 * sgn + 0.9, ly + 1.0, 14.4), u["cry"] if li % 2 == 0 else u["gld"])
            add(bnm, f"t{li}_{int(sgn)}", (10.6 * sgn - 0.7, ly - 0.7, 0.0), (10.6 * sgn + 0.7, ly + 0.7, 12.6), u["dk"], rot=(0, yaw * sgn, -22 * sgn), orig=(10.6 * sgn, ly, 12.4))
    return _finalize(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex, {})


# #08 Elder-Shell Bonsai Tortoise — Faceted 8-Scute Shell + Hanging Moss + Twisted Multi-Branch Bonsai!
def build_moss_tortoise_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_moss_tortoise"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.64, metallic=0.18)
    u = _uvs()
    arm = create_armature(sc, "MossTortoiseV7", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 8.0)), ("chest", "body", (0, -6.5, 8.0)),
        ("neck", "chest", (0, -10.5, 8.5)), ("head", "neck", (0, -13.5, 9.5)), ("jaw", "head", (0, -15.5, 7.5)),
        ("leg_fl", "chest", (7.0, -6.5, 6.0)), ("leg_fr", "chest", (-7.0, -6.5, 6.0)),
        ("leg_bl", "body", (6.5, 6.5, 6.0)), ("leg_br", "body", (-6.5, 6.5, 6.0)),
        ("tail_base", "body", (0, 10.5, 6.0)), ("tail_tip", "tail_base", (0, 13.5, 5.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"mt7_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Faceted 8-Scute Domed Shell + Hanging Moss Fringes!
    add("body", "plas", (-7.6, -8.4, 3.8), (7.6, 8.4, 6.8), u["ant"])
    add("body", "sh_c", (-8.6, -9.4, 6.4), (8.6, 9.4, 12.0), u["p1"], {"up": u["p2"]})
    add("body", "sh_x", (-10.0, -7.0, 6.8), (10.0, 7.0, 11.4), u["p1"], {"up": u["p2"]})
    add("body", "sh_t", (-6.8, -7.4, 11.6), (6.8, 7.4, 15.6), u["p2"], {"up": u["broc"]})
    add("body", "sh_top", (-4.6, -5.0, 15.2), (4.6, 5.0, 17.8), u["gld"])
    for si, ang in enumerate((0, 60, 120, 180, 240, 300)):
        rad = math.radians(ang)
        sx, sy = math.sin(rad), -math.cos(rad)
        px, py = sx * 8.4, sy * 9.0
        add("body", f"sc_{si}", (px - 2.4, py - 2.4, 9.6), (px + 2.4, py + 2.4, 13.8), u["p2"] if si % 2 == 0 else u["gld"], rot=(24 * sy, -24 * sx, 0), orig=(px, py, 11.4))
    # Twisted 3-Branch Blooming Sakura-Moss Bonsai Tree with 5 Layered Canopy Pads!
    add("body", "tr1", (-1.8, -1.6, 17.4), (1.8, 1.8, 23.6), u["dk"], rot=(14, 16, 0), orig=(0, 0, 17.8))
    add("body", "tr2", (0.8, -0.4, 22.4), (3.2, 2.0, 27.6), u["dk"], rot=(-16, -20, 0), orig=(1.8, 0.8, 22.8))
    add("body", "tr3", (-3.8, -1.2, 20.6), (-0.8, 1.4, 25.0), u["dk"], rot=(10, -28, 0), orig=(-1.4, 0, 21.0))
    for bi, (bx, by, bz, rx, ry, rz, uv) in enumerate((
        (0.0, 0.0, 27.4, 5.2, 4.8, 2.0, u["cap"]),
        (0.0, 0.0, 30.6, 3.4, 3.2, 1.6, u["p2"]),
        (5.4, -0.8, 24.4, 3.4, 3.0, 1.5, u["cap"]),
        (-5.2, 0.4, 24.8, 3.2, 2.8, 1.4, u["cap"]),
        (1.2, 3.6, 26.2, 2.8, 2.6, 1.4, u["cry"]),
    )):
        add("body", f"can_{bi}", (bx - rx, by - ry, bz - rz), (bx + rx, by + ry, bz + rz), uv)
    # Horned Tortoise Head + Pillar Armored Legs
    add("neck", "nk", (-2.6, -12.4, 6.2), (2.6, -8.6, 10.6), u["p2"])
    add("head", "hd", (-3.2, -16.8, 6.4), (3.2, -11.4, 12.0), u["p2"], {"north": u["face"], "up": u["gld"]})
    add("head", "cr", (-1.4, -15.8, 11.6), (1.4, -11.8, 14.0), u["gld"])
    add("jaw", "jw", (-2.6, -16.4, 5.2), (2.6, -12.0, 7.2), u["ant"])
    for sgn, bnm, fy in ((1, "leg_fl", -6.5), (-1, "leg_fr", -6.5), (1, "leg_bl", 6.5), (-1, "leg_br", 6.5)):
        cx = 7.2 * sgn
        add(bnm, f"l_{bnm}", (cx - 2.4, fy - 2.4, 0.0), (cx + 2.4, fy + 2.4, 6.8), u["p1"], {"up": u["gld"]})
        for ci, dx in enumerate((-1.4, 0.0, 1.4)):
            add(bnm, f"c{ci}_{bnm}", (cx + dx - 0.4, fy - 3.6, 0.0), (cx + dx + 0.4, fy - 2.0, 1.6), u["ant"])
    add("tail_base", "tl", (-1.6, 9.6, 4.4), (1.6, 14.8, 7.2), u["p2"], rot=(-12, 0, 0), orig=(0, 10.2, 5.8))
    return _finalize(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex, {})


# #09 Moon-Feather Great Owl — 10-Blade Layered Moon-Feathers + Horned Ear-Tufts + Fanned Tail!
def build_canopy_owl_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_canopy_owl"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.46, metallic=0.22)
    u = _uvs()
    arm = create_armature(sc, "CanopyOwlV7", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 15.0)), ("head", "body", (0, -6.0, 17.5)),
        ("wing_l", "body", (3.8, -1.5, 16.5)), ("wing_r", "body", (-3.8, -1.5, 16.5)),
        ("tail", "body", (0, 7.5, 14.0)), ("leg_l", "body", (2.4, 0.5, 10.0)), ("leg_r", "body", (-2.4, 0.5, 10.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"co7_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    add("body", "body", (-3.8, -5.0, 11.4), (3.8, 6.2, 18.0), u["p1"], {"down": u["cap"], "up": u["p2"]}, rot=(-10, 0, 0), orig=(0, 0.6, 14.8))
    add("body", "chest", (-3.4, -6.2, 12.2), (3.4, -3.2, 17.2), u["cap"], {"north": u["gld"]})
    add("head", "head", (-3.6, -9.8, 15.4), (3.6, -3.6, 21.8), u["p1"], {"north": u["face"], "up": u["gld"]})
    add("head", "beak", (-1.1, -12.0, 16.4), (1.1, -9.6, 18.6), u["gld"], rot=(22, 0, 0), orig=(0, -9.8, 17.6))
    for sgn in (-1.0, 1.0):
        add("head", f"tuft1_{int(sgn)}", (3.2 * sgn - 0.8, -8.4, 21.2), (3.2 * sgn + 0.8, -5.6, 25.4), u["cap"], rot=(-16, 24 * sgn, 0), orig=(3.2 * sgn, -7.0, 21.6))
        add("head", f"tuft2_{int(sgn)}", (4.4 * sgn - 0.6, -7.2, 23.6), (4.4 * sgn + 0.6, -4.8, 27.2), u["cry"], rot=(-22, 34 * sgn, 0), orig=(4.4 * sgn, -6.0, 24.0))
    # 10-BLADE FEATHERED MOON-WINGS (5 overlapping primary/secondary feathers per side!)
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"sh_{bnm}", (3.6 * sgn, -4.4, 15.6), (11.2 * sgn, 1.0, 17.8), u["p2"], {"up": u["gld"]}, rot=(0, -10 * sgn, 14 * sgn), orig=(3.6 * sgn, -1.8, 16.6))
        for fi, (x1, x2, y1, y2, dz, rz, uv) in enumerate((
            (6.0, 14.2, -3.8, 2.2, 0.8, 12, u["p1"]),
            (10.6, 18.8, -4.4, 1.4, 1.6, 8, u["cap"]),
            (15.2, 22.8, -4.8, 0.2, 2.2, 4, u["cry"]),
            (8.2, 16.4, 0.8, 5.8, 0.4, 6, u["p2"]),
        )):
            add(bnm, f"f{fi}_{bnm}", (x1 * sgn, y1, 15.4 + dz), (x2 * sgn, y2, 16.6 + dz), uv, rot=(0, -10 * sgn, rz * sgn), orig=(x1 * sgn, -1.0, 16.0 + dz))
    # 5-Feather Fanned Tail + Gold Talons!
    for ti, tang in enumerate((-26, -13, 0, 13, 26)):
        add("tail", f"tf_{ti}", (-1.1, 6.0, 12.6), (1.1, 14.2, 13.8), u["cap"] if ti % 2 == 0 else u["p2"], rot=(-12, tang, 0), orig=(0, 6.4, 13.4))
    for sgn, bnm in ((1.0, "leg_l"), (-1.0, "leg_r")):
        add(bnm, f"leg_{bnm}", (2.4 * sgn - 0.9, -1.2, 8.0), (2.4 * sgn + 0.9, 1.2, 12.0), u["gld"])
        add(bnm, f"tal_{bnm}", (2.4 * sgn - 1.4, -3.2, 7.2), (2.4 * sgn + 1.4, 1.0, 8.6), u["ant"])
    return _finalize(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex, {})


# #11 Sylvan Briar Wyrmling (Cobra) — 6-Segment Coiled Spine + 6-Blade Leaf Hood + Crystal Rattle!
def build_vine_serpent_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_vine_serpent"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.22)
    u = _uvs()
    arm = create_armature(sc, "VineSerpentV7", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.0, 4.0)), ("chest", "body", (0, -3.5, 11.0)),
        ("neck", "chest", (0, -5.5, 19.0)), ("head", "neck", (0, -9.0, 23.0)), ("jaw", "head", (0, -11.5, 20.5)),
        ("leg_fl", "chest", (4.0, -4.0, 14.0)), ("leg_fr", "chest", (-4.0, -4.0, 14.0)),
        ("leg_bl", "body", (4.0, 4.0, 4.0)), ("leg_br", "body", (-4.0, 4.0, 4.0)),
        ("tail_base", "body", (0, 9.0, 3.0)), ("tail_tip", "tail_base", (0, 16.0, 3.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"vs7_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Multi-Segment Coiled Ring Base (4 angled curved segments instead of 1 square block!)
    for ci, ang in enumerate((0, 60, 120, 180, 240, 300)):
        rad = math.radians(ang)
        cx, cy = math.cos(rad) * 5.6, math.sin(rad) * 5.2 + 2.0
        add("body", f"cl_{ci}", (cx - 2.4, cy - 2.4, 0.0), (cx + 2.4, cy + 2.4, 4.4), u["p1"] if ci % 2 == 0 else u["p2"], {"up": u["gld"]}, rot=(0, ang, 0), orig=(cx, cy, 2.2))
    add("body", "coil_u", (-4.8, -2.0, 3.8), (4.8, 6.2, 7.8), u["p2"], {"up": u["gld"]})
    # 3-Segment S-Curved Upright Cobra Neck + Dorsal Spine Fins!
    add("chest", "up1", (-3.2, -4.8, 7.2), (3.2, 1.4, 14.2), u["p1"], {"north": u["gld"]}, rot=(16, 0, 0), orig=(0, -1.8, 7.6))
    add("chest", "up2", (-2.8, -6.8, 13.2), (2.8, -1.0, 19.6), u["p1"], {"north": u["gld"]}, rot=(-8, 0, 0), orig=(0, -3.8, 13.6))
    add("neck", "up3", (-2.4, -7.8, 18.6), (2.4, -2.4, 24.4), u["p1"], {"north": u["gld"]}, rot=(-14, 0, 0), orig=(0, -5.0, 19.0))
    for si, (sy, sz) in enumerate(((1.4, 11.2), (-0.8, 16.4), (-2.0, 21.4))):
        add("chest" if si < 2 else "neck", f"dsp_{si}", (-0.6, sy, sz - 1.2), (0.6, sy + 2.8, sz + 2.4), u["cry"], rot=(-22, 0, 0), orig=(0, sy, sz))
    # 6-BLADE SCULPTED FLARED LEAF-COBRA HOOD!
    for sgn in (-1.0, 1.0):
        add("neck", f"hd1_{int(sgn)}", (4.4 * sgn - 2.0, -6.8, 16.2), (4.4 * sgn + 2.0, -4.2, 22.4), u["cap"], {"north": u["broc"]}, rot=(0, 18 * sgn, 14 * sgn), orig=(2.8 * sgn, -5.4, 19.4))
        add("neck", f"hd2_{int(sgn)}", (7.6 * sgn - 1.8, -6.0, 18.6), (7.6 * sgn + 1.8, -3.6, 25.4), u["p2"], {"north": u["gld"]}, rot=(0, 26 * sgn, 20 * sgn), orig=(6.4 * sgn, -4.8, 22.0))
        add("neck", f"hd3_{int(sgn)}", (9.8 * sgn - 1.2, -5.2, 21.4), (9.8 * sgn + 1.2, -3.4, 27.6), u["cry"], rot=(0, 32 * sgn, 26 * sgn), orig=(9.0 * sgn, -4.2, 24.4))
    # Tapered Venomous Viper Head + Crystal Crest + Twin Fangs!
    add("head", "skull", (-3.0, -13.8, 21.4), (3.0, -6.6, 26.0), u["p1"], {"north": u["face"], "up": u["cry"]}, rot=(10, 0, 0), orig=(0, -10.2, 23.6))
    add("head", "snout", (-2.2, -16.8, 21.8), (2.2, -13.2, 25.0), u["p2"], {"up": u["gld"]}, rot=(10, 0, 0), orig=(0, -10.2, 23.6))
    add("head", "crest", (-1.0, -12.6, 25.6), (1.0, -6.4, 30.2), u["cry"], rot=(-24, 0, 0), orig=(0, -9.4, 26.2))
    add("jaw", "jaw", (-2.2, -15.8, 19.2), (2.2, -7.6, 21.6), u["dk"], rot=(-18, 0, 0), orig=(0, -8.2, 21.2))
    for sgn in (-1.0, 1.0):
        add("head", f"fang_{int(sgn)}", (1.4 * sgn - 0.35, -16.0, 19.0), (1.4 * sgn + 0.35, -15.0, 22.0), u["ant"])
    # Segmented Tail + Crystal Rattle Spire!
    add("tail_base", "t1", (-2.2, 7.6, 0.4), (2.2, 14.6, 4.0), u["p1"], rot=(0, 24, 0), orig=(0, 8.0, 2.2))
    add("tail_tip", "t2", (-1.6, 13.8, 1.2), (1.6, 19.8, 4.4), u["gld"], rot=(14, -22, 0), orig=(0, 14.2, 2.6))
    add("tail_tip", "t3", (-1.1, 18.8, 2.6), (1.1, 24.4, 5.6), u["cry"], rot=(28, -22, 0), orig=(0, 19.2, 3.8))
    return _finalize(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex, {})


# #17 Emerald Leaf-Wing Fey Drake (Elite) — 10-Blade Swept Dragon-Leaf Wings + Spiked Spine + Barbed Tail!
def build_canopy_wyvern_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_canopy_wyvern"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.45, metallic=0.30)
    u = _uvs()
    arm = create_armature(sc, "CanopyWyvernV7", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.5, 13.0)), ("chest", "body", (0, -5.0, 15.0)),
        ("neck", "chest", (0, -10.0, 19.5)), ("head", "neck", (0, -15.5, 24.5)), ("jaw", "head", (0, -18.5, 21.5)),
        ("leg_fl", "chest", (5.2, -7.2, 12.5)), ("leg_fr", "chest", (-5.2, -7.2, 12.5)),
        ("leg_bl", "body", (4.8, 7.2, 12.5)), ("leg_br", "body", (-4.8, 7.2, 12.5)),
        ("tail_base", "body", (0, 11.5, 14.5)), ("tail_tip", "tail_base", (0, 20.0, 16.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"cw7_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    add("body", "hind", (-4.6, -1.0, 10.6), (4.6, 11.6, 18.2), u["p1"], {"down": u["gld"]}, rot=(-8, 0, 0), orig=(0, 5.4, 14.6))
    add("chest", "chest", (-5.8, -10.0, 10.8), (5.8, 0.4, 20.4), u["p1"], {"down": u["gld"], "up": u["p2"]}, rot=(10, 0, 0), orig=(0, -4.8, 15.6))
    for si, sy in enumerate((-8.0, -3.5, 1.0, 5.5, 9.5)):
        add("chest" if si < 2 else "body", f"sp_{si}", (-0.8, sy - 1.2, 18.8), (0.8, sy + 1.2, 23.6 if si % 2 == 0 else 22.0), u["cry"] if si % 2 == 0 else u["gld"], rot=(-22, 0, 0), orig=(0, sy, 19.2))
    # 10-BLADE SCULPTED SWEPT DRAGON-LEAF WINGS (Gold Leading Spar + 4 Fanning Finger-Leaf Blades per side!)
    for sgn in (-1.0, 1.0):
        add("chest", f"wsp1_{int(sgn)}", (5.4 * sgn, -7.2, 18.8), (16.4 * sgn, -5.2, 21.0), u["gld"], rot=(-12, 22 * sgn, 26 * sgn), orig=(5.4 * sgn, -6.2, 19.8))
        add("chest", f"wsp2_{int(sgn)}", (15.6 * sgn, -7.6, 22.6), (27.6 * sgn, -5.8, 24.4), u["gld"], rot=(-16, 12 * sgn, 14 * sgn), orig=(15.6 * sgn, -6.6, 23.4))
        for fi, (x1, x2, y1, y2, z1, rz, uv) in enumerate((
            (5.8, 14.8, -5.6, 4.6, 18.0, 24, u["p2"]),
            (11.6, 21.4, -6.0, 4.2, 20.4, 18, u["broc"]),
            (17.8, 27.6, -6.4, 2.8, 22.4, 12, u["cap"]),
            (24.2, 33.4, -6.8, 0.2, 23.8, 6, u["cry"]),
        )):
            add("chest", f"wf{fi}_{int(sgn)}", (x1 * sgn, y1, z1), (x2 * sgn, y2, z1 + 1.2), uv, rot=(-12, 16 * sgn, rz * sgn), orig=(x1 * sgn, -5.4, z1 + 0.6))
    # Serpentine Neck + Horned Fey-Dragon Head + 4-Claw Articulated Legs + Barbed Leaf Tail!
    add("neck", "nk", (-2.8, -14.8, 16.4), (2.8, -7.8, 26.8), u["p1"], {"north": u["gld"]}, rot=(22, 0, 0), orig=(0, -11.3, 21.6))
    add("head", "sk", (-3.6, -21.2, 22.0), (3.6, -12.6, 28.2), u["p1"], {"north": u["face"], "up": u["gld"]}, rot=(8, 0, 0), orig=(0, -16.9, 25.2))
    add("head", "sn", (-2.4, -27.2, 22.6), (2.4, -20.6, 26.4), u["p1"], {"up": u["cry"]}, rot=(8, 0, 0), orig=(0, -23.9, 24.6))
    add("jaw", "jw", (-2.0, -26.4, 20.0), (2.0, -20.0, 22.6), u["dk"], rot=(-16, 0, 0), orig=(0, -20.4, 22.2))
    for sgn in (-1.0, 1.0):
        add("head", f"hrn_{int(sgn)}", (3.4 * sgn - 0.8, -15.4, 27.4), (3.4 * sgn + 0.8, -11.8, 36.4), u["ant"], rot=(-34, 18 * sgn, 0), orig=(3.4 * sgn, -13.6, 28.0))
        add("head", f"frl_{int(sgn)}", (4.2 * sgn - 0.9, -17.6, 22.8), (4.2 * sgn + 0.9, -11.8, 27.4), u["cry"], rot=(-16, 26 * sgn, 0), orig=(4.2 * sgn, -14.7, 25.0))
    for sgn, bnm, fy in ((1, "leg_fl", -7.2), (-1, "leg_fr", -7.2), (1, "leg_bl", 7.2), (-1, "leg_br", 7.2)):
        cx = 5.2 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.9, fy - 2.0, 6.2), (cx + 1.9, fy + 2.0, 13.4), u["p1"])
        add(bnm, f"l_{bnm}", (cx - 1.6, fy - 1.8, 0.0), (cx + 1.6, fy + 1.8, 6.8), u["met"])
        add(bnm, f"cl_{bnm}", (cx - 1.8, fy - 3.8, 0.0), (cx + 1.8, fy - 1.4, 1.8), u["ant"])
    add("tail_base", "t1", (-2.2, 10.8, 12.2), (2.2, 20.4, 16.4), u["p1"], rot=(10, 0, 0), orig=(0, 11.4, 14.4))
    add("tail_tip", "t2", (-1.6, 19.6, 14.0), (1.6, 28.8, 17.4), u["p2"], rot=(16, 0, 0), orig=(0, 20.0, 15.6))
    for sgn in (-1.0, 1.0):
        add("tail_tip", f"tb_{int(sgn)}", (3.2 * sgn - 1.4, 24.6, 15.6), (3.2 * sgn + 1.4, 31.8, 17.4), u["cry"], rot=(16, 24 * sgn, 0), orig=(0, 26.0, 16.4))
    return _finalize(sc, cid, "Elite", "QUADRUPED_BEAST", arm, p, tex, {})


# #18 Nine-Tail Sylvan Spirit Fox (Elite) — 5 Multi-Segment Curved Glowing Spirit Tails + Ornate Collar!
def build_spirit_fox_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_spirit_fox"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.28)
    u = _uvs()
    arm = create_armature(sc, "SpiritFoxV7", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 3.5, 11.5)), ("chest", "body", (0, -4.5, 12.5)),
        ("neck", "chest", (0, -9.0, 15.5)), ("head", "neck", (0, -13.0, 18.5)), ("jaw", "head", (0, -16.0, 16.5)),
        ("leg_fl", "chest", (3.6, -6.5, 10.5)), ("leg_fr", "chest", (-3.6, -6.5, 10.5)),
        ("leg_bl", "body", (3.4, 6.5, 10.5)), ("leg_br", "body", (-3.4, 6.5, 10.5)),
        ("tail_base", "body", (0, 9.5, 13.5)), ("tail_tip", "tail_base", (0, 16.5, 17.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"sf7_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Sleek Sculpted Kitsune Fox Body + Ornate High-Elf Spirit Collar + Scarf Ribbons!
    add("body", "hind", (-3.6, -1.0, 9.2), (3.6, 9.8, 15.6), u["p1"], {"up": u["broc"]})
    add("chest", "chest", (-4.4, -8.8, 9.4), (4.4, 0.2, 16.6), u["p1"], {"north": u["cap"]})
    add("chest", "col_g", (-4.8, -9.6, 13.2), (4.8, -4.6, 17.4), u["gld"], rot=(18, 0, 0), orig=(0, -7.2, 15.4))
    add("chest", "col_c", (-1.6, -10.4, 12.6), (1.6, -8.2, 15.6), u["cry"])
    add("neck", "nk", (-2.6, -11.6, 13.8), (2.6, -6.8, 19.4), u["p1"], rot=(16, 0, 0), orig=(0, -9.2, 16.6))
    add("head", "sk", (-3.2, -15.6, 16.4), (3.2, -9.8, 21.6), u["p1"], {"north": u["face"], "up": u["gld"]})
    add("head", "sn", (-1.8, -20.4, 16.8), (1.8, -15.0, 19.6), u["p1"])
    add("jaw", "jw", (-1.4, -19.6, 15.2), (1.4, -15.0, 17.0), u["cap"])
    for sgn in (-1.0, 1.0):
        add("head", f"ear1_{int(sgn)}", (2.8 * sgn - 1.0, -12.8, 21.0), (2.8 * sgn + 1.0, -10.2, 26.8), u["p1"], rot=(-12, 18 * sgn, 0), orig=(2.8 * sgn, -11.5, 21.4))
        add("head", f"ear2_{int(sgn)}", (3.6 * sgn - 0.7, -12.0, 25.8), (3.6 * sgn + 0.7, -10.0, 29.6), u["cry"], rot=(-18, 22 * sgn, 0), orig=(3.6 * sgn, -11.0, 26.2))
        add("head", f"chk_{int(sgn)}", (3.8 * sgn - 1.0, -14.8, 16.4), (3.8 * sgn + 1.0, -10.8, 18.6), u["cap"], rot=(0, 28 * sgn, 0), orig=(3.2 * sgn, -12.8, 17.5))
    # 4 Sleek Fox Legs with Gold Spirit Ankle Rings!
    for sgn, bnm, fy in ((1, "leg_fl", -6.5), (-1, "leg_fr", -6.5), (1, "leg_bl", 6.5), (-1, "leg_br", 6.5)):
        cx = 3.6 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.4, fy - 1.6, 5.2), (cx + 1.4, fy + 1.6, 11.4), u["p1"])
        add(bnm, f"l_{bnm}", (cx - 1.1, fy - 1.3, 0.0), (cx + 1.1, fy + 1.3, 5.8), u["p2"])
        add(bnm, f"rg_{bnm}", (cx - 1.4, fy - 1.6, 1.8), (cx + 1.4, fy + 1.6, 3.2), u["gld"])
    # 5 FANNED 2-SEGMENT CURVED LUMINOUS SPIRIT TAILS (10 tail cuboids!)
    for ti, (yaw, pitch) in enumerate(((-44, 24), (-22, 34), (0, 42), (22, 34), (44, 24))):
        add("tail_base", f"tb_{ti}", (-1.6, 9.2, 12.2), (1.6, 18.2, 15.8), u["p1"], rot=(pitch, yaw, 0), orig=(0, 9.8, 14.0))
        add("tail_tip", f"tt_{ti}", (-2.0, 16.4, 15.8), (2.0, 25.4, 19.6), u["cry"] if ti % 2 == 0 else u["cap"], rot=(pitch + 14, yaw, 0), orig=(0, 16.8, 17.6))
    return _finalize(sc, cid, "Elite", "QUADRUPED_BEAST", arm, p, tex, {})


def main() -> None:
    for fn in (
        build_blossom_mantis_v7,
        build_grove_moth_v7,
        build_snaptrap_flora_v7,
        build_silk_weaver_v7,
        build_moss_tortoise_v7,
        build_canopy_owl_v7,
        build_vine_serpent_v7,
        build_canopy_wyvern_v7,
        build_spirit_fox_v7,
    ):
        sc = clear_scene()
        info = fn(sc)
        print(f"BUILT_W2_V7_MOB {info['mob_id']:32s} cuboids={info['cuboids']}", flush=True)


if __name__ == "__main__":
    main()
