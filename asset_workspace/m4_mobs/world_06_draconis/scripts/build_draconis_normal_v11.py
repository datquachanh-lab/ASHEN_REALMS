"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
Builds ALL 12 V11 ULTRA-DETAIL Normal Mobs (#01-#12) in Blender 5.3.1:
  0% overlap internally & 0% overlap with Worlds 1-5!
  Materials: Dragon scales, volcanic obsidian, faceted elemental crystals, draconic gold.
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
    author_animations,
    clear_scene,
    create_armature,
    export_angled_bbmodel,
    make_atlas_material,
    render_4_views,
    setup_studio,
    tile,
)


def _u():
    return {
        "p1": tile(0, 0), "p2": tile(1, 0), "dk": tile(2, 0), "broc": tile(3, 0),
        "gld": tile(0, 1), "met": tile(1, 1), "cry": tile(2, 1), "face": tile(3, 1),
        "cap": tile(0, 2), "ant": tile(1, 2), "lth": tile(2, 2), "hoof": tile(3, 2),
    }


def _fin(sc, cid: str, tier: str, arch: str, arm, parts, tex: Path) -> dict[str, Any]:
    from draconis_v11_detail_pass import apply_v11_draconis_details  # noqa: E402
    mat = parts[0].data.materials[0]
    apply_v11_draconis_details(sc, cid, arm, parts, mat, _u(), add_angled_cuboid)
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


# #01 Ember-Crest Drakeling — Agile 2-Legged Raptor-Drake with Flaring Ember Crest, Wing-Fins & Bladed Tail!
def build_01_ember_drakeling(sc):
    cid = "draconis_ember_drakeling"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.22)
    u = _u()
    arm = create_armature(sc, "EmberDrakeling", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 11.5)),
        ("head", "torso", (0, -9.5, 17.0)), ("wing_r", "torso", (-3.8, -1.0, 14.5)),
        ("wing_l", "torso", (3.8, -1.0, 14.5)), ("tail", "torso", (0, 7.5, 11.5)),
        ("leg_r", "root", (-3.6, 1.5, 10.0)), ("leg_l", "root", (3.6, 1.5, 10.0)),
    ])
    p, add = _adder(sc, arm, mat, "ed")
    # Sleek forward-pitched drake torso + ribbed amber underbelly
    add("torso", "tr", (-3.6, -6.5, 9.2), (3.6, 7.2, 15.6), u["p1"], rot=(-12, 0, 0), orig=(0, 0, 12.4))
    add("torso", "bl", (-2.6, -5.8, 8.2), (2.6, 6.2, 10.0), u["p2"], rot=(-12, 0, 0), orig=(0, 0, 12.4))
    add("torso", "nk", (-2.4, -9.8, 12.2), (2.4, -4.4, 17.2), u["p1"], rot=(28, 0, 0), orig=(0, -6.5, 14.2))
    # Elongated horned dragon head + blazing ember crest
    add("head", "hd", (-3.0, -14.8, 15.4), (3.0, -7.8, 20.4), u["p1"], {"north": u["face"]})
    add("head", "sn", (-2.2, -18.4, 15.8), (2.2, -14.2, 18.8), u["p1"])
    add("head", "jw", (-1.8, -17.6, 14.2), (1.8, -12.8, 15.8), u["p2"], rot=(-10, 0, 0), orig=(0, -13.0, 15.4))
    for i in range(3):
        add("head", f"cr_{i}", (-0.5, -13.2 + i * 2.2, 20.0), (0.5, -11.4 + i * 2.2, 24.4 - i * 0.6), u["cry"], rot=(26 + i * 8, 0, 0), orig=(0, -12.2 + i * 2.2, 20.2))
    for sgn in (-1.0, 1.0):
        add("head", f"hn_{int(sgn)}", (2.4 * sgn - 0.7, -9.8, 19.6), (2.4 * sgn + 0.7, -4.4, 21.8), u["ant"], rot=(24, 18 * sgn, 0), orig=(2.4 * sgn, -9.2, 20.2))
        # Swept raptor mini-wings
        wb = "wing_l" if sgn > 0 else "wing_r"
        add(wb, f"wa_{int(sgn)}", (3.6 * sgn, -2.0, 14.0), (11.2 * sgn, 0.2, 16.2), u["dk"], rot=(0, -18 * sgn, 16 * sgn), orig=(3.8 * sgn, -1.0, 15.0))
        add(wb, f"wm_{int(sgn)}", (3.8 * sgn, -0.4, 11.4), (11.6 * sgn, 4.8, 15.2), u["broc"], rot=(12, -18 * sgn, 16 * sgn), orig=(3.8 * sgn, -1.0, 15.0))
        add(wb, f"wf_{int(sgn)}", (9.6 * sgn, 0.4, 12.2), (13.6 * sgn, 6.4, 14.2), u["cry"], rot=(8, -22 * sgn, 24 * sgn), orig=(10.2 * sgn, 0.8, 13.8))
        # Digitigrade raptor legs + sickle talon
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"th_{int(sgn)}", (3.6 * sgn - 1.8, -0.8, 6.4), (3.6 * sgn + 1.8, 4.2, 12.2), u["p1"], rot=(-16, 0, 0), orig=(3.6 * sgn, 1.5, 10.5))
        add(lb, f"sh_{int(sgn)}", (3.6 * sgn - 1.3, 1.4, 1.8), (3.6 * sgn + 1.3, 4.4, 7.6), u["dk"], rot=(22, 0, 0), orig=(3.6 * sgn, 2.8, 6.8))
        add(lb, f"ft_{int(sgn)}", (3.6 * sgn - 1.6, -2.4, 0.0), (3.6 * sgn + 1.6, 3.6, 2.2), u["ant"])
        add(lb, f"cl_{int(sgn)}", (3.6 * sgn - 0.5, -4.4, 0.2), (3.6 * sgn + 0.5, -1.6, 2.0), u["cry"], rot=(-20, 0, 0), orig=(3.6 * sgn, -2.0, 1.2))
    # Articulated whipping tail with ember blade
    add("tail", "t1", (-2.0, 6.4, 10.0), (2.0, 13.8, 13.6), u["p1"], rot=(8, 0, 0), orig=(0, 7.2, 11.8))
    add("tail", "t2", (-1.3, 13.0, 10.8), (1.3, 20.6, 13.4), u["dk"], rot=(14, 0, 0), orig=(0, 13.5, 12.0))
    add("tail", "tb", (-0.5, 19.4, 11.2), (0.5, 24.8, 15.2), u["cry"], rot=(18, 0, 0), orig=(0, 20.0, 12.6))
    return _fin(sc, cid, "Normal", "Bipedal-Drake", arm, p, tex)


# #02 Obsidian Magma-Salamander — Low-Slung 4-Legged Volcanic Amphibian-Drake with 6 Back Lava Crystals & Frilled Gills!
def build_02_obsidian_salamander(sc):
    cid = "draconis_obsidian_salamander"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "ObsidianSalamander", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 6.5)),
        ("head", "torso", (0, -10.0, 7.2)), ("tail", "torso", (0, 10.0, 6.2)),
        ("leg_fr", "root", (-5.5, -6.5, 5.5)), ("leg_fl", "root", (5.5, -6.5, 5.5)),
        ("leg_br", "root", (-5.5, 6.5, 5.5)), ("leg_bl", "root", (5.5, 6.5, 5.5)),
    ])
    p, add = _adder(sc, arm, mat, "os")
    add("torso", "tr", (-5.4, -9.6, 4.0), (5.4, 9.8, 9.6), u["p1"])
    add("torso", "cr", (-3.8, -8.2, 8.8), (3.8, 8.4, 10.8), u["cry"])
    # 6 angled volcanic magma-crystals erupting from obsidian back
    for i, cy in enumerate((-6.0, -1.0, 4.0)):
        for sgn in (-1.0, 1.0):
            add("torso", f"mc_{i}_{int(sgn)}", (2.2 * sgn - 1.0, cy - 1.2, 9.0), (2.2 * sgn + 1.0, cy + 1.2, 14.8 - i * 0.6), u["cry"] if i != 1 else u["cap"], rot=(12, 22 * sgn, 0), orig=(2.2 * sgn, cy, 9.4))
    # Broad flat salamander head + 3 pairs of glowing magma gill-fronds!
    add("head", "hd", (-4.8, -16.8, 4.4), (4.8, -9.2, 9.4), u["p1"], {"north": u["face"]})
    add("head", "sn", (-3.6, -20.0, 4.6), (3.6, -16.2, 7.8), u["p2"])
    for gi, gz in enumerate((5.4, 7.2, 9.0)):
        for sgn in (-1.0, 1.0):
            add("head", f"gl_{gi}_{int(sgn)}", (4.6 * sgn, -11.6, gz - 0.5), (9.2 * sgn, -9.6, gz + 0.7), u["cry"], rot=(0, -14 * sgn + gi * 12 * sgn, 18 * sgn), orig=(4.6 * sgn, -10.6, gz))
    # Sprawling 4 lizard legs
    for bn, sgn, ly in (("leg_fr", -1.0, -6.5), ("leg_fl", 1.0, -6.5), ("leg_br", -1.0, 6.5), ("leg_bl", 1.0, 6.5)):
        add(bn, f"up_{bn}", (4.6 * sgn, ly - 1.8, 4.0), (9.2 * sgn, ly + 1.8, 7.2), u["p1"], rot=(0, 14 * sgn, 0), orig=(5.0 * sgn, ly, 5.6))
        add(bn, f"lw_{bn}", (7.8 * sgn - 1.6, ly - 1.6, 0.0), (7.8 * sgn + 1.6, ly + 1.6, 5.2), u["dk"])
        add(bn, f"cl_{bn}", (8.6 * sgn - 1.4, ly - 3.2, 0.0), (8.6 * sgn + 1.4, ly - 0.6, 1.4), u["cry"])
    # Thick paddle tail with glowing magma dorsal ridge
    add("tail", "t1", (-3.4, 9.2, 4.4), (3.4, 17.0, 8.6), u["p1"])
    add("tail", "t2", (-2.0, 16.4, 4.8), (2.0, 23.6, 7.8), u["dk"])
    add("tail", "tf", (-0.6, 10.0, 7.8), (0.6, 23.2, 11.4), u["cry"])
    return _fin(sc, cid, "Normal", "Quadruped-Amphibian", arm, p, tex)


# #03 Tempest Volt-Wyrmling — Floating Limbless S-Curved Lightning Wyrm with Crackling Gold Halo & Forked Bolt Tail!
def build_03_volt_wyrmling(sc):
    cid = "draconis_volt_wyrmling"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.35, metallic=0.42)
    u = _u()
    arm = create_armature(sc, "VoltWyrmling", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -8.5, 22.0)), ("wing_r", "torso", (-3.2, -1.0, 19.5)),
        ("wing_l", "torso", (3.2, -1.0, 19.5)), ("tail", "torso", (0, 7.0, 15.5)),
    ])
    p, add = _adder(sc, arm, mat, "vw")
    # S-curved hovering wyrm body segments
    segs = [(-6.0, 19.5, 3.0, 18), (-1.5, 17.5, 3.4, -12), (3.5, 15.8, 3.0, -18), (8.0, 16.8, 2.4, 15)]
    for i, (sy, sz, sr, rx) in enumerate(segs):
        add("torso", f"sg_{i}", (-sr, sy - 3.2, sz - sr), (sr, sy + 3.2, sz + sr), u["p1"] if i % 2 == 0 else u["p2"], rot=(rx, 0, 0), orig=(0, sy, sz))
        add("torso", f"fn_{i}", (-0.5, sy - 1.2, sz + sr - 0.2), (0.5, sy + 2.4, sz + sr + 3.4), u["cap"], rot=(24, 0, 0), orig=(0, sy, sz + sr))
    # Floating lightning-ring halo around neck!
    for k in range(6):
        ang = math.radians(k * 60)
        hx = math.cos(ang) * 5.8
        hz = 20.5 + math.sin(ang) * 5.8
        add("torso", f"hl_{k}", (hx - 0.8, -5.2, hz - 0.8), (hx + 0.8, -3.6, hz + 0.8), u["cry"] if k % 2 == 0 else u["gld"], rot=(0, k * 60, 0), orig=(hx, -4.4, hz))
    # Horned lightning-dragon head + whisker antennae
    add("head", "hd", (-3.2, -14.2, 19.2), (3.2, -7.4, 24.4), u["p1"], {"north": u["face"]})
    add("head", "sn", (-2.2, -17.8, 19.6), (2.2, -13.6, 22.6), u["p2"])
    for sgn in (-1.0, 1.0):
        add("head", f"wh_{int(sgn)}", (2.4 * sgn, -16.2, 19.4), (7.6 * sgn, -14.8, 20.6), u["cap"], rot=(0, -18 * sgn, -20 * sgn), orig=(2.4 * sgn, -15.4, 20.0))
        add("head", f"hn_{int(sgn)}", (2.2 * sgn - 0.6, -9.0, 23.6), (2.2 * sgn + 0.6, -2.6, 26.2), u["gld"], rot=(28, 18 * sgn, 0), orig=(2.2 * sgn, -8.5, 24.0))
        wb = "wing_l" if sgn > 0 else "wing_r"
        add(wb, f"w1_{int(sgn)}", (3.2 * sgn, -2.2, 18.4), (12.4 * sgn, 2.4, 20.6), u["broc"], rot=(12, -16 * sgn, 14 * sgn), orig=(3.2 * sgn, -1.0, 19.5))
        add(wb, f"w2_{int(sgn)}", (8.8 * sgn, -0.4, 19.6), (15.4 * sgn, 4.8, 21.4), u["cry"], rot=(10, -24 * sgn, 22 * sgn), orig=(9.0 * sgn, 0.5, 20.0))
    # Forked lightning-bolt tail
    add("tail", "t1", (-1.8, 9.8, 15.0), (1.8, 16.8, 18.2), u["p1"], rot=(10, 0, 0), orig=(0, 10.0, 16.5))
    for sgn in (-1.0, 1.0):
        add("tail", f"tf_{int(sgn)}", (0.6 * sgn, 16.0, 15.8), (3.8 * sgn, 22.8, 18.4), u["cap"], rot=(16, 26 * sgn, 0), orig=(0.6 * sgn, 16.4, 17.0))
    return _fin(sc, cid, "Normal", "Floating-Wyrm", arm, p, tex)


# #04 Glacial Scale-Basilisk — 6-Legged Armored Frost-Drake with Flaring Crystal Collar-Fan & Ice Spines!
def build_04_frost_basilisk(sc):
    cid = "draconis_frost_basilisk"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.32, metallic=0.36)
    u = _u()
    arm = create_armature(sc, "FrostBasilisk", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 8.0)),
        ("head", "torso", (0, -11.5, 10.5)), ("tail", "torso", (0, 11.0, 7.5)),
        ("leg_fr", "root", (-5.0, -7.0, 6.5)), ("leg_fl", "root", (5.0, -7.0, 6.5)),
        ("leg_br", "root", (-5.0, 7.0, 6.5)), ("leg_bl", "root", (5.0, 7.0, 6.5)),
    ])
    p, add = _adder(sc, arm, mat, "fb")
    add("torso", "tr", (-4.8, -10.8, 4.8), (4.8, 11.2, 11.2), u["p1"])
    add("torso", "bk", (-3.4, -9.4, 10.6), (3.4, 9.6, 12.6), u["p2"])
    # Flaring crystalline frill-fan behind head (6 radial ice blades!)
    for fi in range(6):
        ang = -75 + fi * 30
        rad = math.radians(ang)
        fx = math.sin(rad) * 7.8
        fz = 11.5 + math.cos(rad) * 6.8
        add("head", f"fr_{fi}", (fx - 1.1, -11.6, fz - 2.6), (fx + 1.1, -9.8, fz + 2.6), u["cry"] if fi % 2 == 0 else u["p1"], rot=(-12, 0, ang), orig=(0, -10.8, 10.5))
    add("head", "hd", (-3.8, -17.6, 7.6), (3.8, -10.8, 13.4), u["p1"], {"north": u["face"]})
    add("head", "sn", (-2.6, -21.2, 7.8), (2.6, -17.0, 11.2), u["cry"])
    # 6 heavy frost-armored legs (front, mid on torso, rear)
    for bn, sgn, ly in (("leg_fr", -1.0, -7.0), ("leg_fl", 1.0, -7.0), ("torso", -1.0, 0.0), ("torso", 1.0, 0.0), ("leg_br", -1.0, 7.0), ("leg_bl", 1.0, 7.0)):
        tag = f"{bn}_{int(sgn)}_{int(ly)}"
        add(bn, f"l1_{tag}", (4.4 * sgn, ly - 1.5, 4.2), (8.6 * sgn, ly + 1.5, 7.8), u["p2"], rot=(0, 16 * sgn, 0), orig=(4.8 * sgn, ly, 6.2))
        add(bn, f"l2_{tag}", (7.2 * sgn - 1.4, ly - 1.4, 0.0), (7.2 * sgn + 1.4, ly + 1.4, 5.4), u["dk"])
        add(bn, f"ic_{tag}", (7.8 * sgn - 0.8, ly - 0.8, 5.0), (7.8 * sgn + 0.8, ly + 0.8, 8.6), u["cry"], rot=(0, 20 * sgn, 0), orig=(7.8 * sgn, ly, 5.4))
    # Armored frost-club tail
    add("tail", "t1", (-2.8, 10.6, 5.6), (2.8, 18.8, 9.8), u["p1"])
    add("tail", "t2", (-3.6, 17.8, 5.2), (3.6, 24.4, 10.8), u["cry"], rot=(0, 45, 0), orig=(0, 21.0, 8.0))
    return _fin(sc, cid, "Normal", "Hexapod-Basilisk", arm, p, tex)


# #05 Dragonfire Cinder-Egg Hatchling — Walking Cracked Obsidian Dragon-Egg with Hatchling Legs, Mini-Wings & Blazing Eyes!
def build_05_cinder_imp(sc):
    cid = "draconis_cinder_imp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.46, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "CinderEggHatchling", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 12.0)),
        ("head", "torso", (0, -2.5, 19.5)), ("wing_r", "torso", (-6.2, 0.5, 14.0)),
        ("wing_l", "torso", (6.2, 0.5, 14.0)), ("leg_r", "root", (-3.6, 0.5, 7.5)),
        ("leg_l", "root", (3.6, 0.5, 7.5)), ("tail", "torso", (0, 6.2, 9.5)),
    ])
    p, add = _adder(sc, arm, mat, "ce")
    # Faceted cracked obsidian dragon-egg shell (bottom cup + glowing magma interior + cracked top cap!)
    add("torso", "eg1", (-6.0, -6.0, 7.2), (6.0, 6.0, 15.8), u["p1"])
    add("torso", "eg2", (-4.8, -4.8, 5.2), (4.8, 4.8, 8.2), u["dk"])
    add("torso", "eg_core", (-4.8, -4.8, 13.8), (4.8, 4.8, 18.8), u["cry"])
    # Jagged shell shards around the crack!
    for k in range(6):
        ang = math.radians(k * 60 + 15)
        sx, sy = math.cos(ang) * 5.8, math.sin(ang) * 5.8
        add("torso", f"sh_{k}", (sx - 1.4, sy - 1.4, 14.4), (sx + 1.4, sy + 1.4, 19.2), u["p1"], rot=(14 * math.sin(ang), -14 * math.cos(ang), k * 60), orig=(sx, sy, 15.0))
    # Peeking hatchling head wearing the cracked top-shell like a royal helmet!
    add("head", "hd", (-3.6, -6.2, 16.8), (3.6, 1.4, 22.6), u["p2"], {"north": u["face"]})
    add("head", "cap1", (-5.2, -5.2, 21.6), (5.2, 5.2, 26.0), u["p1"], rot=(12, 0, 0), orig=(0, 0, 22.6))
    add("head", "cap2", (-3.4, -3.4, 25.4), (3.4, 3.4, 28.6), u["gld"], rot=(12, 0, 0), orig=(0, 0, 22.6))
    # Tiny fierce dragon wings & clawed legs bursting out of the egg!
    for sgn in (-1.0, 1.0):
        wb = "wing_l" if sgn > 0 else "wing_r"
        add(wb, f"wg_{int(sgn)}", (5.8 * sgn, -1.2, 12.2), (12.6 * sgn, 3.6, 17.8), u["broc"], rot=(0, -18 * sgn, 24 * sgn), orig=(6.0 * sgn, 0.5, 14.0))
        add(wb, f"wc_{int(sgn)}", (10.8 * sgn, -1.8, 16.4), (13.6 * sgn, 0.4, 19.4), u["ant"], rot=(0, -18 * sgn, 24 * sgn), orig=(6.0 * sgn, 0.5, 14.0))
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"lg_{int(sgn)}", (3.6 * sgn - 1.8, -1.6, 1.4), (3.6 * sgn + 1.8, 2.2, 8.2), u["p2"])
        add(lb, f"ft_{int(sgn)}", (3.6 * sgn - 2.2, -3.8, 0.0), (3.6 * sgn + 2.2, 2.4, 2.0), u["ant"])
    add("tail", "tl", (-1.6, 5.6, 8.2), (1.6, 13.4, 11.4), u["p2"], rot=(18, 0, 0), orig=(0, 6.0, 9.6))
    add("tail", "tf", (-1.4, 12.6, 10.0), (1.4, 16.2, 13.6), u["cry"], rot=(26, 0, 0), orig=(0, 13.0, 11.0))
    return _fin(sc, cid, "Normal", "Egg-Hatchling", arm, p, tex)


# #06 Elemental Prism-Drakefly — Giant 4-Winged Crystal Dragonfly with Faceted Arcane Abdomen & Floating Orb Tail!
def build_06_prism_moth(sc):
    cid = "draconis_prism_moth"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "PrismDrakefly", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -7.5, 18.8)), ("wing_r", "torso", (-2.8, -1.0, 20.0)),
        ("wing_l", "torso", (2.8, -1.0, 20.0)), ("tail", "torso", (0, 6.0, 17.5)),
    ])
    p, add = _adder(sc, arm, mat, "pm")
    add("torso", "tr", (-3.2, -6.2, 15.4), (3.2, 5.8, 21.2), u["p1"])
    add("torso", "gd", (-3.6, -4.0, 16.4), (3.6, 3.6, 20.0), u["gld"])
    add("head", "hd", (-3.4, -12.6, 16.2), (3.4, -6.2, 21.6), u["p1"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("head", f"an_{int(sgn)}", (1.8 * sgn - 0.5, -16.8, 20.4), (1.8 * sgn + 0.5, -11.6, 22.0), u["cry"], rot=(24, 16 * sgn, 0), orig=(1.8 * sgn, -12.0, 21.0))
        # 4 elongated stained-crystal dragonfly wings (upper & lower pair)!
        wb = "wing_l" if sgn > 0 else "wing_r"
        add(wb, f"wu_{int(sgn)}", (2.8 * sgn, -4.4, 20.2), (18.6 * sgn, -0.4, 21.4), u["cry"], rot=(0, -14 * sgn, 12 * sgn), orig=(2.8 * sgn, -2.0, 20.6))
        add(wb, f"wuf_{int(sgn)}", (2.8 * sgn, -4.8, 20.6), (19.0 * sgn, -3.6, 21.8), u["gld"], rot=(0, -14 * sgn, 12 * sgn), orig=(2.8 * sgn, -2.0, 20.6))
        add(wb, f"wl_{int(sgn)}", (2.8 * sgn, 0.4, 18.6), (15.4 * sgn, 4.2, 19.8), u["cap"], rot=(0, 10 * sgn, -14 * sgn), orig=(2.8 * sgn, 2.0, 19.2))
        add(wb, f"wlf_{int(sgn)}", (2.8 * sgn, 0.0, 19.0), (15.8 * sgn, 1.0, 20.2), u["gld"], rot=(0, 10 * sgn, -14 * sgn), orig=(2.8 * sgn, 2.0, 19.2))
        # Tucked crystal insect-drake legs
        add("torso", f"lg_{int(sgn)}", (2.8 * sgn - 0.8, -4.0, 11.4), (2.8 * sgn + 0.8, 1.8, 16.0), u["dk"], rot=(24, 0, 0), orig=(2.8 * sgn, -1.0, 15.6))
    # Segmented jewel abdomen + floating elemental prism orb at tip!
    for i, (ty, tz, tw) in enumerate(((8.0, 17.2, 2.2), (13.4, 16.4, 1.8), (18.4, 15.8, 1.4))):
        add("tail", f"ab_{i}", (-tw, ty - 2.4, tz - tw), (tw, ty + 2.4, tz + tw), u["p2"] if i % 2 == 0 else u["p1"])
    add("tail", "orb", (-2.4, 21.6, 13.8), (2.4, 26.4, 18.6), u["cry"], rot=(45, 45, 0), orig=(0, 24.0, 16.2))
    return _fin(sc, cid, "Normal", "Crystal-Drakefly", arm, p, tex)


# #07 Volcanic Caldeira-Tortoise — Armored Magma-Turtle with Erupting Volcano-Crater Shell & Horned Dragon-Head!
def build_07_basalt_tortoise(sc):
    cid = "draconis_basalt_tortoise"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.58, metallic=0.25)
    u = _u()
    arm = create_armature(sc, "CaldeiraTortoise", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 10.5)),
        ("head", "torso", (0, -11.5, 9.0)), ("tail", "torso", (0, 11.0, 7.5)),
        ("leg_fr", "root", (-7.5, -6.5, 6.5)), ("leg_fl", "root", (7.5, -6.5, 6.5)),
        ("leg_br", "root", (-7.5, 6.5, 6.5)), ("leg_bl", "root", (7.5, 6.5, 6.5)),
    ])
    p, add = _adder(sc, arm, mat, "bt")
    # Tiered volcanic caldera shell with glowing magma rim & lava plume!
    add("torso", "sh1", (-9.4, -10.2, 5.6), (9.4, 10.2, 11.4), u["p1"])
    add("torso", "sh2", (-7.4, -8.2, 11.0), (7.4, 8.2, 15.8), u["dk"])
    add("torso", "rim", (-5.2, -5.2, 15.2), (5.2, 5.2, 18.8), u["p1"])
    add("torso", "lav", (-3.8, -3.8, 16.6), (3.8, 3.8, 20.6), u["cry"])
    add("torso", "plm", (-1.8, -1.8, 20.0), (1.8, 1.8, 25.4), u["cap"], rot=(0, 0, 45), orig=(0, 0, 22.5))
    # Ring of obsidian basalt spikes around shell rim
    for k in range(6):
        ang = math.radians(k * 60 + 30)
        sx, sy = math.cos(ang) * 8.4, math.sin(ang) * 8.8
        add("torso", f"sp_{k}", (sx - 1.2, sy - 1.2, 10.4), (sx + 1.2, sy + 1.2, 15.4), u["gld"], rot=(18 * math.sin(ang), -18 * math.cos(ang), 0), orig=(sx, sy, 11.0))
    # Armored horned draconic tortoise head
    add("head", "hd", (-4.2, -18.2, 6.2), (4.2, -10.4, 12.6), u["p2"], {"north": u["face"]})
    add("head", "bk", (-3.0, -20.6, 6.4), (3.0, -17.6, 9.8), u["ant"])
    for sgn in (-1.0, 1.0):
        add("head", f"hn_{int(sgn)}", (3.6 * sgn - 0.8, -13.8, 11.6), (3.6 * sgn + 0.8, -8.6, 14.4), u["ant"], rot=(22, 16 * sgn, 0), orig=(3.6 * sgn, -12.6, 12.2))
    # 4 heavy basalt pillar legs
    for bn, sgn, ly in (("leg_fr", -1.0, -6.5), ("leg_fl", 1.0, -6.5), ("leg_br", -1.0, 6.5), ("leg_bl", 1.0, 6.5)):
        add(bn, f"lg_{bn}", (7.5 * sgn - 2.6, ly - 2.6, 0.0), (7.5 * sgn + 2.6, ly + 2.6, 7.6), u["p1"])
        add(bn, f"cl_{bn}", (7.5 * sgn - 2.4, ly - 4.2, 0.0), (7.5 * sgn + 2.4, ly - 1.8, 1.8), u["ant"])
    add("tail", "tl", (-2.2, 10.2, 5.4), (2.2, 16.8, 9.2), u["dk"])
    add("tail", "sp", (-1.4, 15.8, 6.2), (1.4, 19.6, 9.8), u["cry"], rot=(0, 45, 0), orig=(0, 17.6, 8.0))
    return _fin(sc, cid, "Normal", "Volcanic-Tortoise", arm, p, tex)


# #08 Draconic Leyline-Pylon — Floating 3-Tier Obsidian Obelisk Orbiting a Blazing Elemental Heart + 4 Crystal Fins!
def build_08_rune_obelisk(sc):
    cid = "draconis_rune_obelisk"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.35, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "LeylinePylon", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, 0, 29.0)), ("arm_r", "torso", (-8.0, 0, 18.0)),
        ("arm_l", "torso", (8.0, 0, 18.0)),
    ])
    p, add = _adder(sc, arm, mat, "ro")
    # Floating core Elemental Heart diamond + lower pointed spire + upper runic crown!
    add("torso", "hrt", (-3.8, -3.8, 14.2), (3.8, 3.8, 21.8), u["cry"], rot=(45, 45, 0), orig=(0, 0, 18.0))
    add("torso", "lo1", (-4.2, -4.2, 6.2), (4.2, 4.2, 12.0), u["p1"])
    add("torso", "lo2", (-2.2, -2.2, 1.6), (2.2, 2.2, 6.6), u["gld"])
    add("head", "hi1", (-4.6, -4.6, 24.4), (4.6, 4.6, 31.8), u["p1"], {"north": u["face"]})
    add("head", "hi2", (-2.6, -2.6, 31.4), (2.6, 2.6, 37.2), u["gld"])
    add("head", "hi3", (-1.4, -1.4, 36.8), (1.4, 1.4, 41.4), u["cry"])
    # 4 floating draconic obsidian wing-pillars orbiting the core
    for k, (bn, dx, dy) in enumerate((("arm_r", -8.8, -3.2), ("arm_r", -8.8, 3.2), ("arm_l", 8.8, -3.2), ("arm_l", 8.8, 3.2))):
        add(bn, f"py_{k}", (dx - 1.6, dy - 1.6, 11.4), (dx + 1.6, dy + 1.6, 24.8), u["p1"], rot=(0, 12 if dx > 0 else -12, 0), orig=(dx, dy, 18.0))
        add(bn, f"pc_{k}", (dx - 1.0, dy - 1.0, 24.4), (dx + 1.0, dy + 1.0, 29.2), u["cap"] if k % 2 == 0 else u["cry"], rot=(0, 12 if dx > 0 else -12, 0), orig=(dx, dy, 18.0))
    return _fin(sc, cid, "Normal", "Floating-Obelisk", arm, p, tex)


# #09 Brimstone Hooded-Wyrm — Coiled Draconic King-Cobra with Wide Crimson Scale-Hood, Twin Dragon Horns & Lava Rattle!
def build_09_ash_cobra(sc):
    cid = "draconis_ash_cobra"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.45, metallic=0.25)
    u = _u()
    arm = create_armature(sc, "BrimstoneWyrm", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 12.0)),
        ("head", "torso", (0, -5.0, 24.0)), ("tail", "root", (0, 7.5, 4.0)),
    ])
    p, add = _adder(sc, arm, mat, "ac")
    # Heavy coiled base rings
    add("root", "c1", (-7.6, -6.4, 0.0), (7.6, 7.6, 4.2), u["p1"])
    add("root", "c2", (-5.8, -4.8, 3.8), (5.8, 6.2, 7.6), u["dk"])
    # Sweeping upright neck + wide flaring draconic cobra hood!
    add("torso", "n1", (-3.4, -3.2, 7.2), (3.4, 3.2, 16.0), u["p1"], rot=(-12, 0, 0), orig=(0, 0, 11.0))
    add("torso", "n2", (-3.0, -5.4, 15.2), (3.0, 1.0, 23.6), u["p2"], rot=(10, 0, 0), orig=(0, -2.0, 19.0))
    for sgn in (-1.0, 1.0):
        add("torso", f"hd1_{int(sgn)}", (2.4 * sgn, -4.0, 14.8), (8.6 * sgn, -0.4, 24.4), u["broc"], rot=(0, -14 * sgn, 12 * sgn), orig=(2.8 * sgn, -2.2, 19.6))
        add("torso", f"hd2_{int(sgn)}", (7.2 * sgn, -3.2, 16.4), (10.2 * sgn, -0.8, 22.8), u["gld"], rot=(0, -22 * sgn, 16 * sgn), orig=(7.2 * sgn, -2.0, 19.6))
        add("torso", f"hr_{int(sgn)}", (4.8 * sgn - 1.0, -4.4, 18.0), (4.8 * sgn + 1.0, -3.4, 21.6), u["cry"])
    # Fierce fanged draconic cobra head + curved horns
    add("head", "hd", (-3.6, -11.4, 21.8), (3.6, -3.8, 27.2), u["p1"], {"north": u["face"]})
    add("head", "jw", (-2.6, -11.0, 20.0), (2.6, -5.4, 22.0), u["ant"], rot=(-16, 0, 0), orig=(0, -6.0, 21.6))
    for sgn in (-1.0, 1.0):
        add("head", f"hn_{int(sgn)}", (2.8 * sgn - 0.7, -6.8, 26.4), (2.8 * sgn + 0.7, -0.6, 29.0), u["ant"], rot=(26, 20 * sgn, 0), orig=(2.8 * sgn, -5.8, 27.0))
    # Glowing molten crystal rattle tail
    add("tail", "t1", (-2.4, 6.8, 1.8), (2.4, 14.4, 5.8), u["p1"])
    for ri, ry in enumerate((14.2, 17.4, 20.4)):
        add("tail", f"rt_{ri}", (-1.8 + ri * 0.3, ry, 2.8 + ri * 1.4), (1.8 - ri * 0.3, ry + 3.0, 6.2 + ri * 1.4), u["cry"] if ri % 2 == 0 else u["gld"], rot=(20, 0, 0), orig=(0, ry + 1.5, 4.4 + ri * 1.4))
    return _fin(sc, cid, "Normal", "Hooded-Wyrm", arm, p, tex)


# #10 Geode-Claw Dracocrab — Asymmetric Crystal-Armored Crab with Giant Amethyst Cleaver-Claw & Magma Hammer-Claw!
def build_10_crystal_crab(sc):
    cid = "draconis_crystal_crab"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.38)
    u = _u()
    arm = create_armature(sc, "GeodeDracocrab", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 8.0)),
        ("head", "torso", (0, -6.5, 9.0)), ("arm_r", "torso", (-8.5, -5.5, 8.0)),
        ("arm_l", "torso", (8.5, -5.5, 8.0)),
        ("leg_fr", "root", (-7.5, -2.0, 6.5)), ("leg_fl", "root", (7.5, -2.0, 6.5)),
        ("leg_br", "root", (-7.5, 4.0, 6.5)), ("leg_bl", "root", (7.5, 4.0, 6.5)),
    ])
    p, add = _adder(sc, arm, mat, "cc")
    # Wide geode carapace + erupting amethyst crystal cluster on back!
    add("torso", "sh", (-9.0, -6.8, 5.2), (9.0, 6.8, 11.4), u["p2"])
    add("torso", "top", (-7.2, -5.2, 10.8), (7.2, 5.2, 13.8), u["p1"])
    for ci, (cx, cy, ch, rx, ry) in enumerate(((-3.2, 0.8, 7.4, 14, -18), (0.4, -0.6, 9.2, 8, 6), (3.8, 1.2, 6.8, -12, 22), (-0.8, 3.2, 6.2, 24, -8))):
        add("torso", f"ge_{ci}", (cx - 1.6, cy - 1.6, 12.6), (cx + 1.6, cy + 1.6, 12.6 + ch), u["cry"] if ci % 2 == 0 else u["cap"], rot=(rx, ry, ci * 28), orig=(cx, cy, 13.0))
    add("head", "hd", (-4.4, -9.2, 6.4), (4.4, -5.6, 10.6), u["p1"], {"north": u["face"]})
    # Asymmetric giant claws: Right = sharp Crystal Cleaver, Left = heavy Obsidian Geode-Hammer!
    add("arm_r", "ar1", (-12.8, -11.4, 6.2), (-7.6, -4.4, 10.2), u["p2"], rot=(0, 0, -18), orig=(-8.5, -5.5, 8.0))
    add("arm_r", "cl_r", (-15.2, -19.6, 5.4), (-8.8, -10.4, 12.4), u["cry"], rot=(0, 0, -14), orig=(-11.5, -11.0, 8.5))
    add("arm_r", "cl_rb", (-12.8, -22.8, 6.6), (-10.4, -17.6, 11.2), u["gld"])
    add("arm_l", "al1", (7.6, -10.8, 6.2), (12.8, -4.4, 10.2), u["p2"], rot=(0, 0, 18), orig=(8.5, -5.5, 8.0))
    add("arm_l", "cl_l", (8.8, -18.2, 4.2), (16.4, -9.6, 13.2), u["dk"], rot=(0, 0, 12), orig=(11.5, -10.5, 8.5))
    add("arm_l", "cl_lg", (10.4, -19.2, 6.0), (14.8, -16.8, 11.4), u["cap"])
    # 6 spiky crab legs
    for bn, sgn, ly in (("leg_fr", -1.0, -2.5), ("leg_fl", 1.0, -2.5), ("torso", -1.0, 1.0), ("torso", 1.0, 1.0), ("leg_br", -1.0, 4.5), ("leg_bl", 1.0, 4.5)):
        tag = f"{bn}_{int(sgn)}_{int(ly)}"
        add(bn, f"l1_{tag}", (7.6 * sgn, ly - 1.2, 5.4), (13.4 * sgn, ly + 1.2, 7.8), u["p1"], rot=(0, 22 * sgn, 0), orig=(8.0 * sgn, ly, 6.6))
        add(bn, f"l2_{tag}", (12.2 * sgn - 1.1, ly - 1.1, 0.0), (12.2 * sgn + 1.1, ly + 1.1, 6.2), u["dk"], rot=(0, -14 * sgn, 0), orig=(12.2 * sgn, ly, 5.8))
    return _fin(sc, cid, "Normal", "Crystal-Crustacean", arm, p, tex)


# #11 Solar-Core Aether-Jelly — Floating Solar-Draconic Elemental Jellyfish with Golden Scale-Dome & 6 Blazing Tentacles!
def build_11_flame_jelly(sc):
    cid = "draconis_flame_jelly"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.30, metallic=0.40)
    u = _u()
    arm = create_armature(sc, "SolarAetherJelly", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 22.0)),
        ("head", "torso", (0, 0, 25.0)), ("tail", "torso", (0, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "fj")
    # Tiered scalloped draconic solar-dome bell
    add("head", "dm1", (-8.2, -8.2, 20.6), (8.2, 8.2, 26.2), u["p1"], {"north": u["face"]})
    add("head", "dm2", (-6.4, -6.4, 25.8), (6.4, 6.4, 30.2), u["gld"])
    add("head", "dm3", (-3.6, -3.6, 29.8), (3.6, 3.6, 33.4), u["cry"])
    add("torso", "cor", (-3.8, -3.8, 16.4), (3.8, 3.8, 22.2), u["cry"], rot=(0, 45, 0), orig=(0, 0, 19.2))
    # 6 radial golden scale-petals around bell rim + 6 undulating flame tentacles!
    for k in range(6):
        ang = math.radians(k * 60)
        px, py = math.cos(ang) * 8.4, math.sin(ang) * 8.4
        add("head", f"pt_{k}", (px - 1.8, py - 1.8, 18.2), (px + 1.8, py + 1.8, 22.6), u["gld"], rot=(20 * math.sin(ang), -20 * math.cos(ang), k * 60), orig=(px, py, 21.0))
        tx, ty = math.cos(ang) * 5.2, math.sin(ang) * 5.2
        add("tail", f"tn1_{k}", (tx - 1.0, ty - 1.0, 9.2), (tx + 1.0, ty + 1.0, 18.8), u["broc"], rot=(12 * math.sin(ang), -12 * math.cos(ang), 0), orig=(tx, ty, 18.4))
        add("tail", f"tn2_{k}", (tx * 1.15 - 0.8, ty * 1.15 - 0.8, 2.4), (tx * 1.15 + 0.8, ty * 1.15 + 0.8, 10.2), u["cry"] if k % 2 == 0 else u["cap"], rot=(-14 * math.sin(ang), 14 * math.cos(ang), 0), orig=(tx, ty, 9.8))
    return _fin(sc, cid, "Normal", "Elemental-Jellyfish", arm, p, tex)


# #12 Dragonkin Scale-Hoplite — Reptilian Dragonkin Guard with Snouted Horned Head, Thick Tail, Wing-Shield & Magma Spear!
def build_12_scale_sentinel(sc):
    cid = "draconis_scale_sentinel"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.48)
    u = _u()
    arm = create_armature(sc, "ScaleHoplite", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 13.0)), ("torso", "pelvis", (0, 0, 21.0)),
        ("head", "torso", (0, -1.5, 29.5)), ("arm_r", "torso", (-7.5, 0, 26.5)),
        ("weapon_r", "arm_r", (-8.5, -5.0, 16.0)), ("arm_l", "torso", (7.5, 0, 26.5)),
        ("leg_r", "pelvis", (-3.4, 0, 13.0)), ("leg_l", "pelvis", (3.4, 0, 13.0)),
        ("tail", "pelvis", (0, 4.2, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "ss")
    add("pelvis", "plv", (-5.2, -3.4, 11.4), (5.2, 3.4, 15.8), u["dk"])
    add("pelvis", "tas", (-3.2, -4.0, 5.2), (3.2, -2.6, 12.6), u["broc"])
    add("torso", "tr", (-5.6, -4.2, 15.4), (5.6, 4.2, 28.4), u["p1"])
    add("torso", "ch", (-4.4, -4.8, 19.2), (4.4, -3.4, 27.0), u["gld"])
    add("torso", "gm", (-1.6, -5.2, 21.6), (1.6, -4.0, 24.8), u["cry"], rot=(0, 0, 45), orig=(0, -4.6, 23.2))
    # Snouted Dragonkin head with sweeping golden crest & dual horns
    add("head", "hd", (-3.6, -5.0, 28.4), (3.6, 2.8, 34.4), u["p1"], {"north": u["face"]})
    add("head", "sn", (-2.4, -8.8, 28.6), (2.4, -4.6, 31.8), u["p1"])
    for sgn in (-1.0, 1.0):
        add("head", f"hn_{int(sgn)}", (2.8 * sgn - 0.7, -2.0, 33.4), (2.8 * sgn + 0.7, 5.6, 36.2), u["ant"], rot=(26, 18 * sgn, 0), orig=(2.8 * sgn, -1.0, 34.0))
        # Layered dragon-scale pauldrons
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pld_{int(sgn)}", (5.4 * sgn, -4.4, 24.4), (10.4 * sgn, 4.4, 29.8), u["gld"], rot=(0, 18 * sgn, 0), orig=(6.4 * sgn, 0, 27.0))
        add(ab, f"arm_{int(sgn)}", (7.6 * sgn - 2.0, -2.2, 15.2), (7.6 * sgn + 2.0, 2.2, 25.6), u["p1"])
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"lg_{int(sgn)}", (3.4 * sgn - 2.1, -2.4, 1.8), (3.4 * sgn + 2.1, 2.4, 12.8), u["p1"])
        add(lb, f"ft_{int(sgn)}", (3.4 * sgn - 2.2, -4.2, 0.0), (3.4 * sgn + 2.2, 2.6, 2.2), u["ant"])
    # Right hand: Long Draconic Magma-Halberd; Left hand: Great Wing-Shaped Dragon-Scale Shield!
    add("weapon_r", "shf", (-9.4, -4.6, 4.0), (-7.8, -3.0, 36.0), u["dk"], rot=(-12, 0, 0), orig=(-8.6, -3.8, 17.0))
    add("weapon_r", "bld", (-9.8, -6.4, 33.2), (-7.4, -1.2, 44.2), u["cry"], rot=(-12, 0, 0), orig=(-8.6, -3.8, 17.0))
    add("arm_l", "sh1", (9.2, -6.4, 10.0), (11.4, 4.8, 26.8), u["p1"])
    add("arm_l", "sh2", (10.8, -5.2, 12.4), (12.2, 3.6, 24.4), u["gld"])
    add("arm_l", "sh3", (11.4, -2.2, 16.4), (12.8, 1.0, 20.4), u["cry"], rot=(45, 0, 0), orig=(12.0, -0.6, 18.4))
    # Thick dragonkin tail for silhouette balance
    add("tail", "t1", (-2.2, 3.6, 9.2), (2.2, 12.4, 13.4), u["p1"], rot=(-16, 0, 0), orig=(0, 4.0, 11.4))
    add("tail", "t2", (-1.4, 11.6, 6.4), (1.4, 19.2, 9.6), u["dk"], rot=(-8, 0, 0), orig=(0, 12.0, 8.2))
    return _fin(sc, cid, "Normal", "Dragonkin-Hoplite", arm, p, tex)


def build_all_normal() -> list[dict[str, Any]]:
    builders = [
        build_01_ember_drakeling, build_02_obsidian_salamander, build_03_volt_wyrmling,
        build_04_frost_basilisk, build_05_cinder_imp, build_06_prism_moth,
        build_07_basalt_tortoise, build_08_rune_obelisk, build_09_ash_cobra,
        build_10_crystal_crab, build_11_flame_jelly, build_12_scale_sentinel,
    ]
    res = []
    for fn in builders:
        clear_scene()
        info = fn(bpy.context.scene)
        res.append(info)
        print(f"NORMAL OK: {info['mob_id']} ({info['cuboids']} cuboids)")
    return res
