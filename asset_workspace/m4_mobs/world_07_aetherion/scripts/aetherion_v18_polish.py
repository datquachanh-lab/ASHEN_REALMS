"""
ASHEN REALMS: THE ETERNAL TOWER - World 07 (AETHERION — Divine Astral Fantasy)
V18 ARTISTIC SELF-AUDIT & ORNATE POLISH PASS:
  1. Rebuilds the 6 sparsest silhouettes (#05, #06, #08, #10, #11, #18) from 13-26 cuboids up to 44-68 ornate cuboids!
  2. Upgrades FINAL BOSS #23 AETHERION, THE CELESTIAL SOVEREIGN to 200+ cuboids with:
     - Dense lush 2-layer gilded feathers across all 6 Seraphim wings (zero thin gaps!)
     - Monumental 9-Ray Divine Crown & 8-Point Star Astral Core Chestplate
     - Ornate Twin-Edge Genesis Greatsword & Sun-Moon Starlight Aegis
  3. Zero floating debris — every crystal, filigree rib & crown detail is flush-anchored!
"""
from __future__ import annotations

import math
import sys
import traceback
from pathlib import Path

import bpy

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
W1_SCRIPTS = MOB_ROOT.parent / "world_01_valthera" / "scripts"
ART_CAT = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f\world_07_catalog")
sys.path.insert(0, str(W1_SCRIPTS))
sys.path.insert(0, str(SCRIPT_DIR))
LOG = MOB_ROOT / "aetherion_v18_polish.log"

from build_valthera_mob_pilots import clear_scene, create_armature, make_atlas_material, render_4_views, setup_studio  # noqa: E402
from build_aetherion_normal_v16 import _adder, _fin_w7, _u  # noqa: E402
from aetherion_sculpt_kit import (  # noqa: E402
    add_armillary_halo,
    add_celestial_torso,
    add_crystal_spire,
    add_curved_horn,
    add_divine_helm,
    add_tapered_chain,
)


def add_lush_seraph_wing(add, bone: str, tag: str, shoulder_xyz: tuple[float, float, float],
                         sgn: float, span: float, u: dict, tilt_z: float = 0.0,
                         feather_uv=None, accent_uv=None) -> None:
    """Lush, dense 9-primary + 7-covert Seraphim wing with overlapping broad gilded feathers (zero thin gaps!)."""
    sx, sy, sz = shoulder_xyz
    f_uv = feather_uv if feather_uv is not None else u["broc"]
    a_uv = accent_uv if accent_uv is not None else u["gld"]
    tz_r = math.radians(tilt_z)
    ex = sx + sgn * span * 0.44
    ey = sy + span * 0.10
    ez = sz + span * (0.48 + math.sin(tz_r) * 0.34)
    tx = sx + sgn * span * 1.04
    ty = sy + span * 0.24
    tz = sz + span * (0.36 + math.sin(tz_r) * 0.48)
    t_b = max(1.0, span * 0.052)

    add_tapered_chain(add, bone, f"{tag}_arch", [(sx, sy, sz, t_b * 1.35), (ex, ey, ez, t_b * 1.05), (tx, ty, tz, t_b * 0.7)], u, spine_fins=False, tip_style="none")
    # 9 overlapping broad primary feathers + 7 rich golden covert feathers!
    n_p = 9
    for i in range(n_p):
        f = i / (n_p - 1)
        if f < 0.35:
            t1 = f / 0.35
            ax, ay, az = sx + (ex - sx) * t1, sy + (ey - sy) * t1, sz + (ez - sz) * t1
        else:
            t2 = (f - 0.35) / 0.65
            ax, ay, az = ex + (tx - ex) * t2, ey + (ty - ey) * t2, ez + (tz - ez) * t2
        flen = span * (0.46 + 0.32 * math.sin(f * math.pi * 0.85))
        bx = ax + sgn * span * (0.04 + f * 0.24)
        by = ay + span * (0.14 - f * 0.03)
        bz = az - flen
        mx, my, mz = (ax + bx) * 0.5, (ay + by) * 0.5, (az + bz) * 0.5
        pitch = math.degrees(math.atan2(bz - az, max(0.01, math.hypot(bx - ax, by - ay))))
        yaw = math.degrees(math.atan2(bx - ax, by - ay))
        fw = span * 0.19  # broad lush feather overlap!
        add(bone, f"{tag}_pf{i}", (mx - fw * 0.5, my - flen * 0.5, mz - 0.9), (mx + fw * 0.5, my + flen * 0.5, mz + 0.9), f_uv if i % 3 != 0 else u["cry"], rot=(pitch, 10 * sgn, -yaw), orig=(mx, my, mz))
        if i < 7:
            clen = flen * 0.60
            cmx, cmy, cmz = ax + (bx - ax) * 0.28, ay - 1.2, az - clen * 0.5
            add(bone, f"{tag}_cf{i}", (cmx - fw * 0.48, cmy - clen * 0.5, cmz - 0.8), (cmx + fw * 0.48, cmy + clen * 0.5, cmz + 0.8), a_uv, rot=(pitch, 10 * sgn, -yaw), orig=(cmx, cmy, cmz))


# #05 Sanctum Obelisk-Warden (V18 Ornate — 48 cuboids: Multi-Tier Temple Spire, 4 Floating Buttresses, Solar Crown & Double Halo!)
def build_05_sanctum_obelisk_v18(sc):
    cid = "aetherion_ivory_sentinel"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.26, metallic=0.58)
    u = _u()
    arm = create_armature(sc, "SanctumObeliskV18", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, 0, 30.0)),
    ])
    p, add = _adder(sc, arm, mat, "so")
    add_crystal_spire(add, "torso", "lo", (0, 0, 12.5), -11.0, 4.2, u["p1"])
    add("torso", "core", (-4.2, -4.2, 13.0), (4.2, 4.2, 23.5), u["cry"], rot=(0, 0, 45), orig=(0, 0, 18.2))
    # 4 Ornate Gilded Marble Buttress Pillars framing the glowing starlight core!
    for k in range(4):
        ang = math.radians(k * 90 + 45)
        bx, by = math.cos(ang) * 6.4, math.sin(ang) * 6.4
        add("torso", f"bt{k}", (bx - 1.8, by - 1.8, 11.5), (bx + 1.8, by + 1.8, 25.0), u["p1"], rot=(0, 0, k * 90 + 45), orig=(bx, by, 18.2))
        add_crystal_spire(add, "torso", f"bs{k}", (bx, by, 24.5), 5.5, 1.3, u["gld"], rot=(14 * math.sin(ang), -14 * math.cos(ang), 0))
    add("head", "hd", (-5.4, -5.4, 25.5), (5.4, 5.4, 34.0), u["p1"], {"north": u["face"]})
    add("head", "eye", (-2.6, -6.5, 27.6), (2.6, -4.5, 32.0), u["cry"], rot=(0, 0, 45), orig=(0, -5.5, 29.8))
    add_crystal_spire(add, "head", "top", (0, 0, 33.5), 11.5, 3.6, u["gld"])
    for ci in range(5):
        ang = -60 + ci * 30
        add_crystal_spire(add, "head", f"ry{ci}", (math.sin(math.radians(ang)) * 4.8, 0, 33.5), 7.5, 0.9, u["cry"] if ci % 2 == 0 else u["gld"], rot=(0, 0, -ang))
    add_armillary_halo(add, "torso", "r1", (0, 0, 22.5), 11.2, 1.2, u, n_seg=10, tilt_x=62, tilt_y=18)
    add_armillary_halo(add, "torso", "r2", (0, 0, 22.5), 14.0, 1.0, u, n_seg=10, tilt_x=-58, tilt_y=-22)
    return _fin_w7(sc, cid, "Normal", "Sanctum-Obelisk", arm, p, tex)


# #06 Astral Nebula-Manta (V18 Ornate — 44 cuboids: Layered Starlight Fin-Ribs, Golden Spine Crest, Crown Horns & Star-Comet Tail!)
def build_06_nebula_manta_v18(sc):
    cid = "aetherion_nebula_manta"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.24, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "NebulaMantaV18", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -9.5, 18.5)), ("wing_r", "torso", (-5.0, 0, 18.0)),
        ("wing_l", "torso", (5.0, 0, 18.0)), ("tail", "torso", (0, 9.5, 18.0)),
    ])
    p, add = _adder(sc, arm, mat, "nm")
    add("torso", "bd", (-6.2, -9.0, 15.6), (6.2, 9.8, 20.6), u["p1"])
    add("torso", "bl", (-4.8, -7.8, 14.4), (4.8, 8.2, 16.2), u["p2"])
    add("torso", "cr", (-3.4, -7.0, 20.2), (3.4, 7.2, 22.4), u["gld"])
    for si in range(4):
        add_crystal_spire(add, "torso", f"sp{si}", (0, -5.0 + si * 4.2, 21.8), 4.6 - si * 0.4, 0.85, u["cry"] if si % 2 == 0 else u["gld"], rot=(24, 0, 0))
    add("head", "hd", (-5.0, -14.2, 16.2), (5.0, -8.2, 20.4), u["p1"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"cp{int(sgn)}", (4.4 * sgn, -13.2, 18.2), -sgn, 8.2, 1.35, u["gld"], pitch=4, yaw=162, curl=-16)
        wb = "wing_l" if sgn > 0 else "wing_r"
        add(wb, f"w1_{int(sgn)}", (5.0 * sgn, -7.8, 16.6), (17.5 * sgn, 6.5, 19.6), u["p1"], rot=(0, -8 * sgn, 10 * sgn), orig=(5.0 * sgn, 0, 18.0))
        add(wb, f"w2_{int(sgn)}", (16.2 * sgn, -4.5, 18.0), (28.5 * sgn, 5.8, 20.2), u["p2"], rot=(0, -14 * sgn, 16 * sgn), orig=(16.5 * sgn, 0, 19.0))
        add(wb, f"w3_{int(sgn)}", (26.5 * sgn, -1.5, 19.8), (36.5 * sgn, 4.8, 21.4), u["cry"], rot=(0, -18 * sgn, 22 * sgn), orig=(27.0 * sgn, 1.5, 20.4))
        # Glowing gilded starlight fin-ribs along each wing!
        for ri in range(3):
            rx = (10.5 + ri * 8.2) * sgn
            add(wb, f"rb{ri}_{int(sgn)}", (rx - 0.8, -5.2 + ri * 1.4, 18.2 + ri * 0.8), (rx + 0.8, 6.2, 20.4 + ri * 0.8), u["gld"] if ri != 1 else u["cry"], rot=(0, (-10 - ri * 4) * sgn, (10 + ri * 5) * sgn), orig=(rx, 0, 19.2 + ri * 0.8))
    add_tapered_chain(add, "tail", "tl", [(0, 9.0, 18.0, 2.4), (0, 18.5, 17.2, 1.5), (0, 28.0, 18.6, 0.9), (0, 36.5, 20.4, 0.55)], u, spine_fins=True, tip_style="spade")
    return _fin_w7(sc, cid, "Normal", "Nebula-Manta", arm, p, tex)


# #08 Seraphic Dawn-Moth (V18 Ornate — 42 cuboids: Sculpted 3-Tier Sun-Moon Wings, Golden Filigree Trim & Starry Halo!)
def build_08_lunar_moth_v18(sc):
    cid = "aetherion_lunar_moth"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "SeraphicDawnMothV18", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -6.5, 19.5)), ("wing_r", "torso", (-3.0, 0, 19.5)),
        ("wing_l", "torso", (3.0, 0, 19.5)), ("tail", "torso", (0, 6.0, 17.5)),
    ])
    p, add = _adder(sc, arm, mat, "lm")
    add("torso", "tr", (-3.6, -6.2, 15.2), (3.6, 6.5, 21.6), u["p1"])
    add("torso", "cl", (-4.2, -5.2, 17.5), (4.2, -1.5, 22.8), u["gld"])
    add("head", "hd", (-3.2, -10.8, 16.8), (3.2, -5.2, 22.0), u["p1"], {"north": u["face"]})
    add_armillary_halo(add, "head", "hl", (0, -6.0, 23.5), 5.4, 0.75, u, n_seg=8, tilt_x=18)
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"an{int(sgn)}", (2.0 * sgn, -10.0, 21.4), sgn, 8.2, 0.85, u["gld"], pitch=32, yaw=156, curl=18)
        wb = "wing_l" if sgn > 0 else "wing_r"
        # Lush multi-layered stained-crystal moth wings with golden leading edge & starlight eyespots!
        add(wb, f"wu1_{int(sgn)}", (2.8 * sgn, -8.0, 19.6), (18.5 * sgn, 1.8, 20.8), u["broc"], rot=(0, -18 * sgn, 16 * sgn), orig=(3.0 * sgn, -2.5, 20.0))
        add(wb, f"wuf_{int(sgn)}", (2.8 * sgn, -8.8, 20.0), (26.0 * sgn, -6.6, 21.8), u["gld"], rot=(0, -18 * sgn, 16 * sgn), orig=(3.0 * sgn, -2.5, 20.0))
        add(wb, f"wu2_{int(sgn)}", (16.5 * sgn, -6.2, 21.8), (27.0 * sgn, 1.2, 22.8), u["cry"], rot=(0, -12 * sgn, 12 * sgn), orig=(17.0 * sgn, -2.0, 22.2))
        add(wb, f"wsp_{int(sgn)}", (13.0 * sgn - 2.4, -4.5, 21.4), (13.0 * sgn + 2.4, 0.3, 22.8), u["cap"], rot=(0, -16 * sgn, 45), orig=(13.0 * sgn, -2.1, 22.0))
        add(wb, f"wl1_{int(sgn)}", (2.8 * sgn, 1.2, 17.8), (16.0 * sgn, 10.2, 19.0), u["p2"], rot=(0, 10 * sgn, -16 * sgn), orig=(3.0 * sgn, 3.5, 18.5))
        add(wb, f"wl2_{int(sgn)}", (11.5 * sgn, 7.5, 15.2), (16.0 * sgn, 18.5, 16.4), u["gld"], rot=(0, 12 * sgn, -20 * sgn), orig=(12.0 * sgn, 8.0, 16.0))
    add_tapered_chain(add, "tail", "tl", [(0, 5.5, 17.6, 2.4), (0, 11.5, 17.0, 1.6), (0, 16.8, 17.4, 1.0)], u, spine_fins=True, tip_style="blade")
    return _fin_w7(sc, cid, "Normal", "Dawn-Moth", arm, p, tex)


# #10 Celestial Hourglass-Wraith (V18 Ornate — 48 cuboids: Octagonal Crowned Time-Relic, Astral Ring & Crystal Time-Wings!)
def build_10_celestial_hourglass_v18(sc):
    cid = "aetherion_astrolabe_wisp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.22, metallic=0.66)
    u = _u()
    arm = create_armature(sc, "CelestialHourglassV18", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 20.0)),
        ("head", "torso", (0, 0, 32.0)), ("wing_r", "torso", (-8.5, 0, 20.0)),
        ("wing_l", "torso", (8.5, 0, 20.0)),
    ])
    p, add = _adder(sc, arm, mat, "hg")
    # Crowned Octagonal Golden Caps (top & bottom) + 4 Fluted Pillars with Crystal Capitals!
    for nm, z0, z1 in (("bt1", 4.5, 7.6), ("tp1", 32.4, 35.5)):
        add("torso" if nm.startswith("b") else "head", nm, (-8.8, -8.8, z0), (8.8, 8.8, z1), u["gld"], {"north": u["face"]} if nm.startswith("t") else None)
        add("torso" if nm.startswith("b") else "head", nm + "o", (-8.8, -8.8, z0 + 0.4), (8.8, 8.8, z1 - 0.4), u["p1"], rot=(0, 0, 45), orig=(0, 0, (z0 + z1) * 0.5))
    add_crystal_spire(add, "head", "f_top", (0, 0, 35.0), 8.5, 2.4, u["cry"])
    add_crystal_spire(add, "torso", "f_bot", (0, 0, 4.8), -4.5, 2.2, u["gld"])
    for sx in (-6.8, 6.8):
        for sy in (-6.8, 6.8):
            add("torso", f"pl_{int(sx)}_{int(sy)}", (sx - 1.1, sy - 1.1, 7.4), (sx + 1.1, sy + 1.1, 32.6), u["p1"])
            add("torso", f"rg_{int(sx)}_{int(sy)}", (sx - 1.6, sy - 1.6, 18.8), (sx + 1.6, sy + 1.6, 21.2), u["gld"])
    # Upper & Lower Faceted Crystal Time-Bulbs + Flowing Star-Sand + Orbital Time Ring!
    add_crystal_spire(add, "torso", "bu", (0, 0, 32.4), -12.0, 5.6, u["cry"])
    add_crystal_spire(add, "torso", "bl", (0, 0, 7.6), 12.0, 5.6, u["cap"])
    add("torso", "snd", (-1.2, -1.2, 13.5), (1.2, 1.2, 26.5), u["cry"])
    add_armillary_halo(add, "torso", "eq", (0, 0, 20.0), 12.8, 1.1, u, n_seg=10, tilt_x=74, tilt_y=16)
    for sgn in (-1.0, 1.0):
        wb = "wing_l" if sgn > 0 else "wing_r"
        add_crystal_spire(add, wb, f"cw1_{int(sgn)}", (9.2 * sgn, 0, 22.0), 12.5, 1.4, u["cry"], rot=(0, 52 * sgn, 0))
        add_crystal_spire(add, wb, f"cw2_{int(sgn)}", (9.2 * sgn, 0, 18.0), -10.5, 1.2, u["gld"], rot=(0, -48 * sgn, 0))
    return _fin_w7(sc, cid, "Normal", "Celestial-Hourglass", arm, p, tex)


# #11 Eclipse Crescent-Chalice (V18 Ornate — 48 cuboids: Octagonal Filigree Chalice, Eclipse Ring & Sculpted 5-Finger Spectral Hands!)
def build_11_eclipse_chalice_v18(sc):
    cid = "aetherion_fallen_acolyte"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.26, metallic=0.62)
    u = _u()
    arm = create_armature(sc, "EclipseChaliceV18", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 16.0)),
        ("head", "torso", (0, 0, 28.0)), ("arm_r", "torso", (-8.0, 0, 25.0)),
        ("arm_l", "torso", (8.0, 0, 25.0)),
    ])
    p, add = _adder(sc, arm, mat, "ec")
    # Ornate Octagonal Golden Foot -> Knopped Stem -> Flared Filigree Goblet!
    add("torso", "ft1", (-6.6, -6.6, 3.0), (6.6, 6.6, 6.2), u["gld"])
    add("torso", "ft2", (-6.6, -6.6, 3.4), (6.6, 6.6, 5.8), u["p1"], rot=(0, 0, 45), orig=(0, 0, 4.6))
    add("torso", "st", (-2.2, -2.2, 6.0), (2.2, 2.2, 16.5), u["p1"])
    add("torso", "knp", (-3.8, -3.8, 9.8), (3.8, 3.8, 13.0), u["gld"], rot=(0, 0, 45), orig=(0, 0, 11.4))
    add("torso", "cp1", (-6.0, -6.0, 15.8), (6.0, 6.0, 20.6), u["gld"])
    add("torso", "cp2", (-8.4, -8.4, 20.2), (8.4, 8.4, 26.8), u["p1"], {"north": u["face"]})
    add("torso", "cp3", (-8.4, -8.4, 20.6), (8.4, 8.4, 26.2), u["gld"], rot=(0, 0, 45), orig=(0, 0, 23.4))
    # Radiant Eclipse Moon + Tilted Halo behind Goblet + Sculpted Reaching Void-Hands!
    add("head", "mn", (-5.0, -5.0, 26.5), (5.0, 5.0, 36.5), u["cry"], rot=(45, 45, 0), orig=(0, 0, 31.5))
    add_armillary_halo(add, "head", "eh", (0, 4.5, 31.5), 11.5, 1.1, u, n_seg=10, tilt_x=18)
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(7.2 * sgn, 0, 24.5, 2.2), (13.2 * sgn, -3.5, 28.5, 1.9), (16.2 * sgn, -9.5, 28.0, 2.4)], u, spine_fins=False, tip_style="none")
        for fi in (-2, -1, 0, 1, 2):
            add(ab, f"fg{fi}_{int(sgn)}", (16.2 * sgn + fi * 1.1 - 0.4, -16.8 + abs(fi) * 0.8, 27.0 + (2 - abs(fi)) * 0.4), (16.2 * sgn + fi * 1.1 + 0.4, -9.5, 28.6 + (2 - abs(fi)) * 0.4), u["cry"] if fi % 2 == 0 else u["gld"])
    return _fin_w7(sc, cid, "Normal", "Eclipse-Chalice", arm, p, tex)


# #18 Astral Star-Whale (V18 Ornate — 60 cuboids: Crowned Cosmic Leviathan with Golden Armor Ribs, Whiskers & Dual Swept Star-Fins!)
def build_18_star_leviathan_v18(sc):
    cid = "aetherion_star_leviathan"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.22, metallic=0.46)
    u = _u()
    arm = create_armature(sc, "AstralStarWhaleV18", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 26.0)),
        ("head", "torso", (0, -16.0, 26.5)), ("wing_r", "torso", (-8.5, -4.0, 24.0)),
        ("wing_l", "torso", (8.5, -4.0, 24.0)), ("tail", "torso", (0, 16.0, 25.5)),
    ])
    p, add = _adder(sc, arm, mat, "sw")
    add_tapered_chain(add, "torso", "bd", [
        (0, -18.5, 26.5, 8.6), (0, -8.5, 27.2, 9.8), (0, 3.5, 26.5, 8.2), (0, 15.0, 25.5, 5.8)
    ], u, spine_fins=True, tip_style="none")
    # Golden Constellation Armor Ribs hugging whale flanks!
    for ri, ry in enumerate((-12.0, -3.0, 6.0)):
        for sgn in (-1.0, 1.0):
            add("torso", f"rb{ri}_{int(sgn)}", (8.2 * sgn - 1.4, ry - 1.8, 22.0), (8.2 * sgn + 1.4, ry + 1.8, 31.8), u["gld"], rot=(0, 18 * sgn, 0), orig=(8.2 * sgn, ry, 26.8))
    add("head", "hd", (-8.2, -27.5, 20.5), (8.2, -15.0, 33.2), u["p1"], {"north": u["face"]})
    add("head", "jw", (-6.8, -26.8, 17.5), (6.8, -15.5, 21.0), u["gld"], rot=(-10, 0, 0), orig=(0, -16.0, 20.5))
    add("head", "cr", (-6.6, -26.0, 32.5), (6.6, -13.0, 36.2), u["gld"])
    add_crystal_spire(add, "head", "uh", (0, -24.0, 35.5), 11.0, 1.8, u["cry"], rot=(-28, 0, 0))
    add_armillary_halo(add, "torso", "hl1", (0, -4.0, 26.8), 16.5, 1.4, u, n_seg=12, tilt_x=90)
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"wh{int(sgn)}", (7.6 * sgn, -25.0, 22.0), sgn, 14.0, 1.0, u["cry"], pitch=-10, yaw=55, curl=20)
        wb = "wing_l" if sgn > 0 else "wing_r"
        add(wb, f"f1_{int(sgn)}", (8.5 * sgn, -11.0, 22.0), (26.0 * sgn, -0.5, 25.2), u["p2"], rot=(0, 14 * sgn, -16 * sgn), orig=(8.5 * sgn, -4.0, 24.0))
        add(wb, f"f2_{int(sgn)}", (24.0 * sgn, -6.5, 19.8), (38.0 * sgn, 1.5, 22.6), u["cry"], rot=(0, 18 * sgn, -22 * sgn), orig=(24.5 * sgn, -2.5, 21.2))
        add(wb, f"f3_{int(sgn)}", (8.5 * sgn, -11.8, 22.8), (36.0 * sgn, -9.2, 24.4), u["gld"], rot=(0, 16 * sgn, -18 * sgn), orig=(8.5 * sgn, -4.0, 24.0))
    add_tapered_chain(add, "tail", "tl", [(0, 14.0, 25.5, 5.4), (0, 25.0, 25.0, 3.6), (0, 35.0, 26.2, 2.2)], u, spine_fins=True, tip_style="spade")
    return _fin_w7(sc, cid, "Elite", "Astral-Whale", arm, p, tex)


# #23 WORLD GUARDIAN (FINAL BOSS): AETHERION, THE CELESTIAL SOVEREIGN — V18 MASTERPIECE (200+ CUBOIDS, LUSH 6-WING SERAPHIM!)
def build_23_celestial_sentinel_v18(sc):
    cid = "aetherion_celestial_sentinel"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.20, metallic=0.68)
    u = _u()
    S = 1.65
    arm = create_armature(sc, "AetherionSovereignV18", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 62.0 * S)), ("torso", "pelvis", (0, 0, 102.0 * S)),
        ("head", "torso", (0, 0, 148.0 * S)), ("arm_r", "torso", (-32.0 * S, 0, 130.0 * S)),
        ("weapon_r", "arm_r", (-38.0 * S, -24.0 * S, 92.0 * S)), ("arm_l", "torso", (32.0 * S, 0, 130.0 * S)),
        ("wing_r", "torso", (-18.0 * S, 14.0 * S, 126.0 * S)), ("wing_l", "torso", (18.0 * S, 14.0 * S, 126.0 * S)),
        ("leg_r", "pelvis", (-15.0 * S, 0, 62.0 * S)), ("leg_l", "pelvis", (15.0 * S, 0, 62.0 * S)),
    ])
    p, add = _adder(sc, arm, mat, "ae")

    # 1. IMPERIAL SERAPHIM ARMOR TORSO + 8-POINT STAR ASTRAL CORE + GOLDEN WAIST TASSETS!
    add("pelvis", "plv", (-23.0 * S, -14.5 * S, 54.0 * S), (23.0 * S, 14.5 * S, 73.0 * S), u["gld"])
    add("pelvis", "tb_f", (-15.0 * S, -17.5 * S, 14.0 * S), (15.0 * S, -12.0 * S, 58.0 * S), u["p2"], rot=(-8, 0, 0), orig=(0, -14.5 * S, 56.0 * S))
    add("pelvis", "tb_g", (-11.0 * S, -18.5 * S, 18.0 * S), (11.0 * S, -15.0 * S, 54.0 * S), u["gld"], rot=(-8, 0, 0), orig=(0, -14.5 * S, 56.0 * S))
    add_celestial_torso(add, "torso", "tr", (0, 0, 108.0 * S), 27.5 * S, 17.5 * S, 31.0 * S, u, cape=True)
    # 8-Point Radiant Star Framing the Astral Core on Chest!
    add("torso", "st_v", (-4.5 * S, -22.5 * S, 96.0 * S), (4.5 * S, -16.5 * S, 136.0 * S), u["gld"])
    add("torso", "st_h", (-20.0 * S, -22.5 * S, 111.5 * S), (20.0 * S, -16.5 * S, 120.5 * S), u["gld"])

    # 2. SOVEREIGN 9-RAY DIVINE CROWN & SERENE CELESTIAL MASK (enlarged +25% for regal presence!)
    add_divine_helm(add, "head", "hd", (0, 0, 158.0 * S), 4.4 * S, u, rays=9)

    # 3. MONUMENTAL 2-RING GREAT ARMILLARY HALO BEHIND BACK!
    add_armillary_halo(add, "torso", "ah1", (0, 20.0 * S, 144.0 * S), 50.0 * S, 4.2 * S, u, n_seg=14, tilt_x=10, tilt_y=0)
    add_armillary_halo(add, "torso", "ah2", (0, 24.0 * S, 144.0 * S), 66.0 * S, 3.6 * S, u, n_seg=16, tilt_x=22, tilt_y=16)

    # 4. SIX LUSH DENSE SERAPHIM WINGS (9 Primary + 7 Covert Feathers EACH -> ZERO GAPS, ~50 blk SPAN!)
    for sgn in (-1.0, 1.0):
        wb = "wing_l" if sgn > 0 else "wing_r"
        add_lush_seraph_wing(add, wb, f"wu_{int(sgn)}", (18.0 * sgn * S, 14.0 * S, 138.0 * S), sgn, 182.0 * S, u, tilt_z=20, feather_uv=u["broc"], accent_uv=u["gld"])
        add_lush_seraph_wing(add, wb, f"wm_{int(sgn)}", (18.0 * sgn * S, 16.0 * S, 114.0 * S), sgn, 154.0 * S, u, tilt_z=0, feather_uv=u["cry"], accent_uv=u["gld"])
        add_lush_seraph_wing(add, wb, f"wl_{int(sgn)}", (16.0 * sgn * S, 18.0 * S, 90.0 * S), sgn, 122.0 * S, u, tilt_z=-22, feather_uv=u["broc"], accent_uv=u["cap"])

    # 5. MASSIVE LAYERED SERAPHIM PAULDRONS, ARMS & ARMORED GREAVES!
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pl1_{int(sgn)}", (24.0 * sgn * S, -18.0 * S, 118.0 * S), (48.0 * sgn * S, 18.0 * S, 144.0 * S), u["gld"], rot=(0, 24 * sgn, 0), orig=(28.0 * sgn * S, 0, 130.0 * S))
        add(ab, f"pl2_{int(sgn)}", (30.0 * sgn * S, -15.0 * S, 102.0 * S), (52.0 * sgn * S, 15.0 * S, 120.0 * S), u["p1"], rot=(0, 32 * sgn, 0), orig=(34.0 * sgn * S, 0, 110.0 * S))
        add_tapered_chain(add, ab, f"ar_{int(sgn)}", [(34.0 * sgn * S, 0, 128.0 * S, 8.6 * S), (39.0 * sgn * S, -12.0 * S, 106.0 * S, 7.4 * S), (39.0 * sgn * S, -24.0 * S, 92.0 * S, 6.6 * S)], u, spine_fins=False, tip_style="none")
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"lg_{int(sgn)}", (16.0 * sgn * S - 9.5 * S, -10.5 * S, 0.0), (16.0 * sgn * S + 9.5 * S, 10.5 * S, 60.0 * S), u["p1"])
        add(lb, f"kn_{int(sgn)}", (16.0 * sgn * S - 10.5 * S, -13.5 * S, 26.0 * S), (16.0 * sgn * S + 10.5 * S, -5.5 * S, 44.0 * S), u["gld"])
        add(lb, f"ft_{int(sgn)}", (16.0 * sgn * S - 11.0 * S, -17.0 * S, 0.0), (16.0 * sgn * S + 11.0 * S, 11.5 * S, 10.5 * S), u["gld"])

    # 6. RIGHT HAND: ORNATE TWIN-EDGE GENESIS GREATSWORD!
    add("weapon_r", "sw_h", (-43.0 * S, -34.0 * S, 88.0 * S), (-35.0 * S, -12.0 * S, 96.0 * S), u["gld"])
    add("weapon_r", "sw_g", (-58.0 * S, -38.0 * S, 78.0 * S), (-20.0 * S, -28.0 * S, 106.0 * S), u["gld"])
    add_crystal_spire(add, "weapon_r", "sw_b", (-39.0 * S, -36.0 * S, 92.0 * S), 156.0 * S, 10.5 * S, u["cry"], rot=(-82, 0, 0))
    add_crystal_spire(add, "weapon_r", "sw_c", (-39.0 * S, -36.0 * S, 92.0 * S), 120.0 * S, 5.2 * S, u["gld"], rot=(-82, 0, 0))

    # 7. LEFT HAND: SUN-MOON CELESTIAL AEGIS WITH STARLIGHT HALO!
    add("arm_l", "sh1", (41.0 * S, -54.0 * S, 52.0 * S), (49.0 * S, -4.0 * S, 134.0 * S), u["p1"])
    add("arm_l", "sh2", (46.0 * S, -48.0 * S, 60.0 * S), (53.0 * S, -10.0 * S, 126.0 * S), u["gld"])
    add("arm_l", "sh3", (49.0 * S, -39.0 * S, 76.0 * S), (57.0 * S, -19.0 * S, 108.0 * S), u["cry"], rot=(45, 0, 0), orig=(53.0 * S, -29.0 * S, 92.0 * S))
    add_armillary_halo(add, "arm_l", "sh_r", (55.0 * S, -29.0 * S, 92.0 * S), 22.0 * S, 2.2 * S, u, n_seg=10, tilt_y=90)

    return _fin_w7(sc, cid, "World Guardian", "Celestial-Sovereign", arm, p, tex)


def main() -> None:
    try:
        builders = [
            build_05_sanctum_obelisk_v18, build_06_nebula_manta_v18,
            build_08_lunar_moth_v18, build_10_celestial_hourglass_v18,
            build_11_eclipse_chalice_v18, build_18_star_leviathan_v18,
            build_23_celestial_sentinel_v18,
        ]
        out = []
        for fn in builders:
            clear_scene()
            info = fn(bpy.context.scene)
            out.append(f"V18 POLISH OK: {info['mob_id']} ({info['cuboids']} cuboids)")

        # Re-render 1:1 Player (1.88 blk) scale proof with new V18 #23 AETHERION!
        sc = bpy.context.scene
        mat_pl = bpy.data.materials.new("PlayerScaleRef")
        mat_pl.use_nodes = True
        bsdf = mat_pl.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.15, 0.95, 1.0, 1.0)
        bsdf.inputs["Emission Color"].default_value = (0.15, 0.95, 1.0, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 1.6

        def _box(nm, x0, y0, z0, x1, y1, z1):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5))
            ob = bpy.context.active_object
            ob.name = nm
            ob.scale = (x1 - x0, y1 - y0, z1 - z0)
            ob.data.materials.append(mat_pl)

        py = -8.0
        _box("pl_legs", -0.25, py - 0.14, 0.0, 0.25, py + 0.14, 0.75)
        _box("pl_body", -0.26, py - 0.14, 0.75, 0.26, py + 0.14, 1.38)
        _box("pl_arms", -0.50, py - 0.13, 0.76, 0.50, py + 0.13, 1.38)
        _box("pl_head", -0.25, py - 0.25, 1.38, 0.25, py + 0.25, 1.88)
        all_objs = [o for o in sc.objects if o.type == "MESH"]
        out_dir = MOB_ROOT / "renders" / "scale_proof"
        out_dir.mkdir(parents=True, exist_ok=True)
        render_4_views(sc, setup_studio(sc), all_objs, out_dir, "aetherion_v18_vs_player")
        import shutil
        shutil.copy2(out_dir / "aetherion_v18_vs_player_three_quarter.png", ART_CAT / "aetherion_23_vs_player_scale_v2.png")

        LOG.write_text("\n".join(out) + "\n", encoding="utf-8")
    except Exception:
        LOG.write_text(traceback.format_exc(), encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
