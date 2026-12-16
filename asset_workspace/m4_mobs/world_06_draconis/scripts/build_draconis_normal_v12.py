"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
V12 SCULPTED REDESIGN — ALL 12 Normal Mobs (#01-#12):
  - Clean high-fantasy stylized textures (zero grainy checkerboard noise!)
  - Chamfered organic dragon anatomy, 3-segment curved horns, fanned thin wings, digitigrade legs, seamless S-chains
  - Zero floating clutter!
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
from draconis_sculpt_kit import (  # noqa: E402
    add_crystal_spire,
    add_curved_horn,
    add_digitigrade_leg,
    add_dragon_head,
    add_dragon_wing,
    add_sculpted_torso,
    add_tapered_chain,
)


def _u():
    return {
        "p1": tile(0, 0), "p2": tile(1, 0), "dk": tile(2, 0), "broc": tile(3, 0),
        "gld": tile(0, 1), "met": tile(1, 1), "cry": tile(2, 1), "face": tile(3, 1),
        "cap": tile(0, 2), "ant": tile(1, 2), "lth": tile(2, 2), "hoof": tile(3, 2),
    }


def _fin_v12(sc, cid: str, tier: str, arch: str, arm, parts, tex: Path) -> dict[str, Any]:
    from draconis_v15_ornate_pass import apply_v15_ornate_details  # noqa: E402
    mat = parts[0].data.materials[0]
    apply_v15_ornate_details(sc, cid, arm, parts, mat, _u(), add_angled_cuboid)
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


# #01 Ember-Crest Drakeling — Sleek Sculpted 2-Legged Raptor-Drake with Swept Bat-Wings & Articulated Tail!
def build_01_ember_drakeling(sc):
    cid = "draconis_ember_drakeling"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.45, metallic=0.22)
    u = _u()
    arm = create_armature(sc, "EmberDrakelingV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 12.0)),
        ("head", "torso", (0, -11.0, 18.0)), ("wing_r", "torso", (-3.8, -1.5, 14.5)),
        ("wing_l", "torso", (3.8, -1.5, 14.5)), ("tail", "torso", (0, 7.5, 11.5)),
        ("leg_r", "root", (-3.8, 1.0, 10.5)), ("leg_l", "root", (3.8, 1.0, 10.5)),
    ])
    p, add = _adder(sc, arm, mat, "ed")
    add_sculpted_torso(add, "torso", "tr", (0, 0, 12.2), 3.8, 7.0, 3.2, u, pitch=-14, n_spines=4)
    add_tapered_chain(add, "torso", "nk", [(0, -5.8, 13.6, 2.5), (0, -9.2, 16.2, 2.1), (0, -11.5, 17.8, 1.9)], u, spine_fins=True, tip_style="none")
    add_dragon_head(add, "head", "hd", (0, -11.8, 18.2), 0.72, u, jaw_open=14, horn_style="twin", crest=True)
    for sgn in (-1.0, 1.0):
        add_dragon_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (3.6 * sgn, -1.5, 14.4), sgn, 21.0, u, style="membrane")
        add_digitigrade_leg(add, "leg_l" if sgn > 0 else "leg_r", f"l{int(sgn)}", (3.8 * sgn, 1.0, 10.8), sgn, 10.8, 1.6, u, hind=True)
    add_tapered_chain(add, "tail", "tl", [(0, 6.2, 11.2, 2.3), (0, 12.0, 11.4, 1.7), (0, 18.2, 12.6, 1.2), (0, 24.0, 14.2, 0.8)], u, spine_fins=True, tip_style="spade")
    return _fin_v12(sc, cid, "Normal", "Bipedal-Drake", arm, p, tex)


# #02 Obsidian Magma-Salamander — Low-Slung Sculpted Volcanic Drake with Tapered Magma Spires & Frilled Gills!
def build_02_obsidian_salamander(sc):
    cid = "draconis_obsidian_salamander"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "ObsidianSalamanderV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 6.5)),
        ("head", "torso", (0, -10.5, 7.2)), ("tail", "torso", (0, 10.0, 6.0)),
        ("leg_fr", "root", (-5.2, -6.0, 5.8)), ("leg_fl", "root", (5.2, -6.0, 5.8)),
        ("leg_br", "root", (-5.0, 6.5, 5.8)), ("leg_bl", "root", (5.0, 6.5, 5.8)),
    ])
    p, add = _adder(sc, arm, mat, "os")
    add_sculpted_torso(add, "torso", "tr", (0, 0, 6.5), 4.8, 9.4, 3.0, u, pitch=0, n_spines=5)
    for i, cy in enumerate((-5.2, 0.0, 5.0)):
        for sgn in (-1.0, 1.0):
            add_crystal_spire(add, "torso", f"cr{i}_{int(sgn)}", (2.4 * sgn, cy, 8.8), 5.6 - i * 0.5, 1.0, u["cry"] if i != 1 else u["cap"], rot=(10, 24 * sgn, 0))
    add_dragon_head(add, "head", "hd", (0, -10.4, 7.4), 0.85, u, jaw_open=10, horn_style="twin", crest=False)
    for gi, gz in enumerate((6.0, 7.6, 9.2)):
        for sgn in (-1.0, 1.0):
            add_crystal_spire(add, "head", f"gl{gi}_{int(sgn)}", (3.6 * sgn, -10.5, gz), 4.6, 0.55, u["cry"], rot=(0, (68 - gi * 14) * sgn, 18 * sgn))
    for bn, sgn, ly, hd in (("leg_fr", -1.0, -6.0, False), ("leg_fl", 1.0, -6.0, False), ("leg_br", -1.0, 6.5, True), ("leg_bl", 1.0, 6.5, True)):
        add_digitigrade_leg(add, bn, bn, (5.4 * sgn, ly, 6.0), sgn, 6.0, 1.4, u, hind=hd)
    add_tapered_chain(add, "tail", "tl", [(0, 8.8, 6.2, 2.8), (0, 14.8, 5.6, 2.0), (0, 21.0, 6.2, 1.3), (0, 26.8, 7.6, 0.8)], u, spine_fins=True, tip_style="blade")
    return _fin_v12(sc, cid, "Normal", "Quadruped-Amphibian", arm, p, tex)


# #03 Tempest Volt-Wyrmling — Seamless S-Curved Flying Lightning-Wyrm with Swept Fin-Wings & Forked Bolt Tail!
def build_03_volt_wyrmling(sc):
    cid = "draconis_volt_wyrmling"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.35, metallic=0.40)
    u = _u()
    arm = create_armature(sc, "VoltWyrmlingV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -10.5, 22.0)), ("wing_r", "torso", (-3.2, -1.5, 19.0)),
        ("wing_l", "torso", (3.2, -1.5, 19.0)), ("tail", "torso", (0, 7.0, 16.5)),
    ])
    p, add = _adder(sc, arm, mat, "vw")
    add_tapered_chain(add, "torso", "bd", [
        (0, -10.2, 21.6, 2.4), (0, -5.8, 19.5, 3.0), (0, -0.5, 17.5, 3.2), (0, 4.8, 16.2, 2.8), (0, 9.2, 16.8, 2.3)
    ], u, spine_fins=True, tip_style="none")
    add_dragon_head(add, "head", "hd", (0, -10.8, 22.0), 0.78, u, jaw_open=16, horn_style="antler", crest=True)
    for sgn in (-1.0, 1.0):
        add_dragon_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (2.8 * sgn, -2.0, 18.8), sgn, 23.0, u, style="crystal")
    add_tapered_chain(add, "tail", "tl", [(0, 8.6, 16.8, 2.2), (0, 14.5, 18.2, 1.6), (0, 20.5, 17.2, 1.1), (0, 26.0, 18.8, 0.7)], u, spine_fins=True, tip_style="spade")
    return _fin_v12(sc, cid, "Normal", "Floating-Wyrm", arm, p, tex)


# #04 Glacial Scale-Basilisk — Armored 6-Legged Frost-Drake with Flaring Ice-Crystal Collar Fan & Sculpted Head!
def build_04_frost_basilisk(sc):
    cid = "draconis_frost_basilisk"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.30, metallic=0.36)
    u = _u()
    arm = create_armature(sc, "FrostBasiliskV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 8.2)),
        ("head", "torso", (0, -11.5, 10.8)), ("tail", "torso", (0, 11.0, 7.6)),
        ("leg_fr", "root", (-5.0, -7.0, 6.8)), ("leg_fl", "root", (5.0, -7.0, 6.8)),
        ("leg_br", "root", (-5.0, 7.0, 6.8)), ("leg_bl", "root", (5.0, 7.0, 6.8)),
    ])
    p, add = _adder(sc, arm, mat, "fb")
    add_sculpted_torso(add, "torso", "tr", (0, 0, 8.2), 4.6, 10.4, 3.4, u, pitch=-4, n_spines=5)
    # Flaring 7-blade Ice-Crystal Collar Fan behind head!
    for fi in range(7):
        ang = -78 + fi * 26
        add_crystal_spire(add, "head", f"fn{fi}", (0, -10.8, 10.6), 9.6, 0.95, u["cry"] if fi % 2 == 0 else u["p1"], rot=(-12, 0, ang))
    add_dragon_head(add, "head", "hd", (0, -11.8, 10.8), 0.82, u, jaw_open=14, horn_style="twin", crest=True)
    for bn, sgn, ly in (("leg_fr", -1.0, -7.0), ("leg_fl", 1.0, -7.0), ("torso", -1.0, 0.0), ("torso", 1.0, 0.0), ("leg_br", -1.0, 7.0), ("leg_bl", 1.0, 7.0)):
        add_digitigrade_leg(add, bn, f"l_{bn}_{int(sgn)}_{int(ly)}", (5.0 * sgn, ly, 6.8), sgn, 6.8, 1.35, u, hind=(ly > 0))
    add_tapered_chain(add, "tail", "tl", [(0, 9.8, 7.8, 2.8), (0, 16.2, 7.4, 2.0), (0, 22.8, 8.2, 1.3)], u, spine_fins=True, tip_style="mace")
    return _fin_v12(sc, cid, "Normal", "Hexapod-Basilisk", arm, p, tex)


# #05 Dragonfire Cinder-Egg Hatchling — Sculpted Faceted Dragon-Egg with Hatchling Head, Cute Bat-Wings & Clawed Feet!
def build_05_cinder_imp(sc):
    cid = "draconis_cinder_imp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.45, metallic=0.25)
    u = _u()
    arm = create_armature(sc, "CinderEggHatchlingV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 12.0)),
        ("head", "torso", (0, -2.5, 19.5)), ("wing_r", "torso", (-6.2, 0.5, 14.0)),
        ("wing_l", "torso", (6.2, 0.5, 14.0)), ("leg_r", "root", (-3.8, 0.5, 7.2)),
        ("leg_l", "root", (3.8, 0.5, 7.2)), ("tail", "torso", (0, 6.0, 9.5)),
    ])
    p, add = _adder(sc, arm, mat, "ce")
    # Smoothly tapered 3-tier rounded obsidian dragon-egg shell!
    add("torso", "eg0", (-4.2, -4.2, 5.2), (4.2, 4.2, 8.2), u["dk"])
    add("torso", "eg1", (-5.8, -5.8, 7.4), (5.8, 5.8, 14.6), u["p1"])
    add("torso", "eg2", (-5.0, -5.0, 13.8), (5.0, 5.0, 17.6), u["cry"])
    for k in range(6):
        ang = math.radians(k * 60)
        sx, sy = math.cos(ang) * 5.2, math.sin(ang) * 5.2
        add_crystal_spire(add, "torso", f"sh{k}", (sx, sy, 13.6), 5.6, 1.35, u["p1"], rot=(16 * math.sin(ang), -16 * math.cos(ang), k * 60))
    add_dragon_head(add, "head", "hd", (0, -1.6, 19.6), 0.74, u, jaw_open=12, horn_style="twin", crest=False)
    # Tapered broken top-shell hat resting jauntily on head
    add("head", "cap1", (-4.8, -4.4, 22.0), (4.8, 4.8, 25.4), u["p1"], rot=(14, 0, 0), orig=(0, 0, 22.8))
    add("head", "cap2", (-3.2, -2.8, 24.8), (3.2, 3.2, 27.6), u["gld"], rot=(14, 0, 0), orig=(0, 0, 22.8))
    for sgn in (-1.0, 1.0):
        add_dragon_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (5.5 * sgn, 0.5, 13.8), sgn, 14.5, u, style="membrane")
        add_digitigrade_leg(add, "leg_l" if sgn > 0 else "leg_r", f"l{int(sgn)}", (3.8 * sgn, 0.5, 7.2), sgn, 7.2, 1.45, u, hind=True)
    add_tapered_chain(add, "tail", "tl", [(0, 5.2, 9.2, 1.8), (0, 10.5, 10.2, 1.3), (0, 15.2, 12.0, 0.8)], u, spine_fins=False, tip_style="spade")
    return _fin_v12(sc, cid, "Normal", "Egg-Hatchling", arm, p, tex)


# #06 Elemental Prism-Drakefly — Sleek 4-Winged Crystal Dragonfly with Swept Diamond Wings & Sculpted Dragon-Maw!
def build_06_prism_moth(sc):
    cid = "draconis_prism_moth"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "PrismDrakeflyV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -7.2, 18.8)), ("wing_r", "torso", (-2.6, -1.0, 19.6)),
        ("wing_l", "torso", (2.6, -1.0, 19.6)), ("tail", "torso", (0, 5.5, 17.5)),
    ])
    p, add = _adder(sc, arm, mat, "pm")
    add_sculpted_torso(add, "torso", "tr", (0, 0, 18.0), 2.8, 5.8, 2.6, u, pitch=-4, n_spines=3)
    add_dragon_head(add, "head", "hd", (0, -6.5, 18.8), 0.65, u, jaw_open=8, horn_style="antler", crest=False)
    for sgn in (-1.0, 1.0):
        wb = "wing_l" if sgn > 0 else "wing_r"
        # Swept tapered upper & lower crystalline wings (clean thin blades!)
        add(wb, f"wu1_{int(sgn)}", (2.4 * sgn, -4.4, 19.6), (12.8 * sgn, -0.6, 20.4), u["cry"], rot=(0, -14 * sgn, 14 * sgn), orig=(2.6 * sgn, -2.0, 20.0))
        add(wb, f"wu2_{int(sgn)}", (11.6 * sgn, -3.6, 20.4), (20.4 * sgn, -0.8, 21.0), u["gld"], rot=(0, -10 * sgn, 6 * sgn), orig=(12.0 * sgn, -2.0, 20.6))
        add(wb, f"wl1_{int(sgn)}", (2.4 * sgn, 0.2, 18.4), (11.2 * sgn, 3.6, 19.2), u["cap"], rot=(0, 8 * sgn, -16 * sgn), orig=(2.6 * sgn, 1.8, 18.8))
        add(wb, f"wl2_{int(sgn)}", (10.2 * sgn, 1.0, 17.6), (17.2 * sgn, 3.4, 18.2), u["cry"], rot=(0, 12 * sgn, -22 * sgn), orig=(10.5 * sgn, 2.0, 17.8))
    add_tapered_chain(add, "tail", "tl", [(0, 5.2, 17.6, 2.2), (0, 11.2, 16.8, 1.6), (0, 17.2, 16.4, 1.1), (0, 23.0, 17.4, 0.8)], u, spine_fins=True, tip_style="spade")
    return _fin_v12(sc, cid, "Normal", "Crystal-Drakefly", arm, p, tex)


# #07 Volcanic Caldeira-Tortoise — Sculpted Stepped Volcano-Shell Dragon-Turtle with Horned Head & Pillar Legs!
def build_07_basalt_tortoise(sc):
    cid = "draconis_basalt_tortoise"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.25)
    u = _u()
    arm = create_armature(sc, "CaldeiraTortoiseV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 10.0)),
        ("head", "torso", (0, -11.5, 9.2)), ("tail", "torso", (0, 10.5, 7.2)),
        ("leg_fr", "root", (-7.6, -6.5, 6.8)), ("leg_fl", "root", (7.6, -6.5, 6.8)),
        ("leg_br", "root", (-7.6, 6.5, 6.8)), ("leg_bl", "root", (7.6, 6.5, 6.8)),
    ])
    p, add = _adder(sc, arm, mat, "bt")
    # Tapered 4-tier volcanic caldera dome shell (pyramid/cone feel, not a flat box!)
    add("torso", "sh0", (-8.8, -9.4, 5.2), (8.8, 9.4, 9.2), u["p2"])
    add("torso", "sh1", (-9.4, -10.2, 8.2), (9.4, 10.2, 12.0), u["p1"])
    add("torso", "sh2", (-7.2, -7.8, 11.4), (7.2, 7.8, 15.2), u["dk"])
    add("torso", "sh3", (-5.0, -5.2, 14.6), (5.0, 5.2, 17.8), u["p1"])
    add_crystal_spire(add, "torso", "plm", (0, 0, 16.4), 9.6, 2.8, u["cry"], rot=(0, 0, 45))
    for k in range(6):
        ang = math.radians(k * 60 + 30)
        add_crystal_spire(add, "torso", f"sp{k}", (math.cos(ang) * 7.8, math.sin(ang) * 8.4, 11.2), 5.6, 1.1, u["gld"], rot=(24 * math.sin(ang), -24 * math.cos(ang), 0))
    add_dragon_head(add, "head", "hd", (0, -11.2, 9.2), 0.86, u, jaw_open=10, horn_style="twin", crest=False)
    for bn, sgn, ly in (("leg_fr", -1.0, -6.5), ("leg_fl", 1.0, -6.5), ("leg_br", -1.0, 6.5), ("leg_bl", 1.0, 6.5)):
        add_digitigrade_leg(add, bn, bn, (7.6 * sgn, ly, 7.0), sgn, 7.0, 2.2, u, hind=(ly > 0))
    add_tapered_chain(add, "tail", "tl", [(0, 9.6, 7.2, 2.4), (0, 15.6, 6.8, 1.6), (0, 20.5, 7.6, 1.0)], u, spine_fins=True, tip_style="mace")
    return _fin_v12(sc, cid, "Normal", "Volcanic-Tortoise", arm, p, tex)


# #08 Draconic Leyline-Pylon — Sculpted Tapered Double-Pointed Crystal Obelisk + 4 Curved Golden Dragon-Wing Fins!
def build_08_rune_obelisk(sc):
    cid = "draconis_rune_obelisk"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.30, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "LeylinePylonV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, 0, 28.0)), ("arm_r", "torso", (-7.5, 0, 18.0)),
        ("arm_l", "torso", (7.5, 0, 18.0)),
    ])
    p, add = _adder(sc, arm, mat, "ro")
    # Tapered diamond Elemental Heart core + pointed lower spire + crown upper spire
    add("torso", "hrt", (-3.8, -3.8, 14.2), (3.8, 3.8, 21.8), u["cry"], rot=(45, 45, 0), orig=(0, 0, 18.0))
    add_crystal_spire(add, "torso", "lo", (0, 0, 12.6), -11.0, 3.4, u["p1"])
    add("head", "hd", (-4.2, -4.2, 24.0), (4.2, 4.2, 30.8), u["p1"], {"north": u["face"]})
    add_crystal_spire(add, "head", "hi", (0, 0, 30.2), 11.8, 3.2, u["gld"])
    for sgn in (-1.0, 1.0):
        bn = "arm_l" if sgn > 0 else "arm_r"
        add_dragon_wing(add, bn, f"fw{int(sgn)}", (4.8 * sgn, 0, 19.5), sgn, 11.0, u, style="crystal")
    return _fin_v12(sc, cid, "Normal", "Floating-Obelisk", arm, p, tex)


# #09 Brimstone Hooded-Wyrm — Sleek S-Coiled Draconic Cobra with Sculpted Flaring Scale-Hood & Fanged Dragon Head!
def build_09_ash_cobra(sc):
    cid = "draconis_ash_cobra"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.25)
    u = _u()
    arm = create_armature(sc, "BrimstoneWyrmV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 13.0)),
        ("head", "torso", (0, -5.0, 25.0)), ("tail", "root", (0, 7.0, 3.5)),
    ])
    p, add = _adder(sc, arm, mat, "ac")
    # Smoothly coiled circular serpent base (6 overlapping angled segments!)
    coil = []
    for k in range(7):
        ang = math.radians(k * 58)
        coil.append((math.cos(ang) * 6.4, math.sin(ang) * 6.4, 2.6 + k * 0.45, 2.8 - k * 0.12))
    add_tapered_chain(add, "root", "cl", coil, u, spine_fins=False, tip_style="none")
    # Sweeping upright neck
    add_tapered_chain(add, "torso", "nk", [(0, 1.0, 5.5, 3.0), (0, -1.2, 13.0, 2.8), (0, -3.2, 20.0, 2.5), (0, -4.6, 25.0, 2.2)], u, spine_fins=True, tip_style="none")
    # Sculpted curved cobra hood ribs fanning smoothly!
    for sgn in (-1.0, 1.0):
        for hi in range(3):
            add("torso", f"hd{hi}_{int(sgn)}", ((2.2 + hi * 2.2) * sgn, -4.2 + hi * 0.6, 15.0 + hi * 1.4), ((5.0 + hi * 2.2) * sgn, -1.8 + hi * 0.6, 24.4 - hi * 1.6), u["broc"] if hi < 2 else u["gld"], rot=(0, -18 * sgn, (14 + hi * 10) * sgn), orig=(3.0 * sgn, -3.0, 19.5))
    add_dragon_head(add, "head", "hd", (0, -5.0, 25.4), 0.85, u, jaw_open=20, horn_style="twin", crest=True)
    add_tapered_chain(add, "tail", "tl", [(0, 6.2, 2.6, 2.3), (0, 12.6, 3.8, 1.7), (0, 18.2, 6.8, 1.2)], u, spine_fins=False, tip_style="mace")
    return _fin_v12(sc, cid, "Normal", "Hooded-Wyrm", arm, p, tex)


# #10 Geode-Claw Dracocrab — V13 Sculpted Armored Geode-Crab with Articulated V-Pincer Claws, Hex Shell & 6 M-Bent Legs!
def build_10_crystal_crab(sc):
    cid = "draconis_crystal_crab"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.40)
    u = _u()
    arm = create_armature(sc, "GeodeDracocrabV13", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 8.2)),
        ("head", "torso", (0, -6.5, 9.0)), ("arm_r", "torso", (-8.5, -5.5, 8.2)),
        ("arm_l", "torso", (8.5, -5.5, 8.2)),
        ("leg_fr", "root", (-7.2, -2.5, 6.8)), ("leg_fl", "root", (7.2, -2.5, 6.8)),
        ("leg_br", "root", (-7.2, 4.0, 6.8)), ("leg_bl", "root", (7.2, 4.0, 6.8)),
    ])
    p, add = _adder(sc, arm, mat, "cc")
    # Tiered beveled hexagonal draconic crab carapace + gilded rim + amethyst geode crown!
    add("torso", "sh0", (-8.8, -6.4, 5.4), (8.8, 6.6, 8.8), u["p2"])
    add("torso", "sh1", (-7.4, -5.6, 8.4), (7.4, 5.8, 11.4), u["p1"])
    add("torso", "sh2", (-5.2, -4.0, 11.0), (5.2, 4.2, 13.0), u["gld"])
    for ci, (cx, cy, ch, rx, ry) in enumerate(((-3.0, 0.6, 7.0, 16, -22), (0.0, -0.4, 9.2, 6, 4), (3.2, 0.8, 6.8, -12, 24), (-0.4, 2.8, 5.8, 26, -6))):
        add_crystal_spire(add, "torso", f"ge{ci}", (cx, cy, 12.2), ch, 1.35, u["cry"] if ci % 2 == 0 else u["cap"], rot=(rx, ry, ci * 28))
    # Armored face plate + twin eye-stalks & mandibles!
    add("head", "hd", (-4.4, -8.8, 6.6), (4.4, -5.2, 10.2), u["p1"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("head", f"md_{int(sgn)}", (2.2 * sgn - 0.7, -10.8, 6.0), (2.2 * sgn + 0.7, -8.2, 7.6), u["ant"], rot=(0, 0, -18 * sgn), orig=(2.2 * sgn, -8.6, 6.8))
    # TRUE ARTICULATED CRAB PINCER CLAWS (Right = sleek slicing crystal pincer, Left = heavy serrated crusher pincer — ZERO giant cube!)
    for sgn, bn, sc_c, uv_c in ((-1.0, "arm_r", 0.92, u["cry"]), (1.0, "arm_l", 1.18, u["cap"])):
        # Upper arm -> forearm -> palm -> split upper & lower curved pincer jaws!
        add_tapered_chain(add, bn, f"a_{int(sgn)}", [(7.8 * sgn, -4.8, 7.8, 1.8 * sc_c), (12.2 * sgn, -8.6, 8.0, 2.1 * sc_c), (12.8 * sgn, -13.2, 8.4, 2.4 * sc_c)], u, spine_fins=False, tip_style="none")
        # Outer main pincer blade (curved inward!)
        add_curved_horn(add, bn, f"pu_{int(sgn)}", (13.4 * sgn, -14.2, 9.4), -sgn, 8.6 * sc_c, 2.0 * sc_c, uv_c, pitch=12, yaw=158, curl=-18)
        # Inner opposable thumb pincer (creating crisp V-pincer silhouette!)
        add_curved_horn(add, bn, f"pl_{int(sgn)}", (11.2 * sgn, -14.0, 7.2), sgn, 6.4 * sc_c, 1.45 * sc_c, u["gld"], pitch=-16, yaw=165, curl=14)
    # 6 wide M-bent armored crab legs with crystal knee spurs
    for bn, sgn, ly in (("leg_fr", -1.0, -2.8), ("leg_fl", 1.0, -2.8), ("torso", -1.0, 0.8), ("torso", 1.0, 0.8), ("leg_br", -1.0, 4.4), ("leg_bl", 1.0, 4.4)):
        tag = f"l_{bn}_{int(sgn)}_{int(ly)}"
        add_tapered_chain(add, bn, tag, [(7.2 * sgn, ly, 6.8, 1.25), (12.6 * sgn, ly, 9.4, 1.05), (15.4 * sgn, ly, 0.4, 0.65)], u, spine_fins=False, tip_style="none")
        add_crystal_spire(add, bn, f"k_{tag}", (12.6 * sgn, ly, 9.2), 2.8, 0.6, u["cry"], rot=(0, 22 * sgn, 0))
    return _fin_v12(sc, cid, "Normal", "Crystal-Crustacean", arm, p, tex)


# #11 Solar-Core Aether-Jelly — Graceful Tapered Solar-Dragon Bell Dome with 6 Flowing Tapered Flame Tentacles!
def build_11_flame_jelly(sc):
    cid = "draconis_flame_jelly"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.40)
    u = _u()
    arm = create_armature(sc, "SolarAetherJellyV12", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 22.0)),
        ("head", "torso", (0, 0, 25.0)), ("tail", "torso", (0, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "fj")
    # Graceful domed bell (4 stepped tapered tiers)
    add("head", "dm1", (-7.6, -7.6, 21.0), (7.6, 7.6, 25.2), u["p1"], {"north": u["face"]})
    add("head", "dm2", (-6.0, -6.0, 24.8), (6.0, 6.0, 28.4), u["gld"])
    add("head", "dm3", (-3.8, -3.8, 28.0), (3.8, 3.8, 30.8), u["cry"])
    add_crystal_spire(add, "head", "dm4", (0, 0, 30.2), 5.2, 1.5, u["cry"])
    for k in range(6):
        ang = math.radians(k * 60)
        cx, cy = math.cos(ang), math.sin(ang)
        add_crystal_spire(add, "head", f"pt{k}", (cx * 7.2, cy * 7.2, 22.0), -6.5, 1.2, u["gld"], rot=(26 * cy, -26 * cx, k * 60))
        add_tapered_chain(add, "tail", f"tn{k}", [
            (cx * 4.5, cy * 4.5, 20.5, 1.15), (cx * 5.6, cy * 5.6, 13.0, 0.9), (cx * 4.2, cy * 4.2, 6.0, 0.65), (cx * 5.2, cy * 5.2, 1.2, 0.4)
        ], u, spine_fins=False, tip_style="none")
    return _fin_v12(sc, cid, "Normal", "Elemental-Jellyfish", arm, p, tex)


# #12 Dragonkin Scale-Hoplite — Noble Reptilian Dragonkin Guard with Sculpted Dragon Head, Curved Horns, Wing-Shield & Spear!
def build_12_scale_sentinel(sc):
    cid = "draconis_scale_sentinel"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.40, metallic=0.46)
    u = _u()
    arm = create_armature(sc, "ScaleHopliteV12", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 13.0)), ("torso", "pelvis", (0, 0, 21.0)),
        ("head", "torso", (0, -1.5, 30.0)), ("arm_r", "torso", (-7.2, 0, 26.5)),
        ("weapon_r", "arm_r", (-8.5, -5.0, 16.0)), ("arm_l", "torso", (7.2, 0, 26.5)),
        ("leg_r", "pelvis", (-3.4, 0, 13.0)), ("leg_l", "pelvis", (3.4, 0, 13.0)),
        ("tail", "pelvis", (0, 4.0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "ss")
    add("pelvis", "plv", (-4.8, -3.2, 11.4), (4.8, 3.2, 15.6), u["dk"])
    add("pelvis", "tas", (-2.8, -3.8, 5.4), (2.8, -2.6, 12.6), u["broc"])
    add_sculpted_torso(add, "torso", "tr", (0, 0, 22.0), 5.2, 3.8, 6.4, u, pitch=0, n_spines=3, heart_glow=True)
    add_dragon_head(add, "head", "hd", (0, -1.2, 31.2), 0.76, u, jaw_open=10, horn_style="twin", crest=True)
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pld{int(sgn)}", (5.2 * sgn, -4.0, 24.4), (9.8 * sgn, 4.0, 29.4), u["gld"], rot=(0, 20 * sgn, 0), orig=(6.4 * sgn, 0, 26.8))
        add(ab, f"arm{int(sgn)}", (7.4 * sgn - 1.8, -2.0, 15.2), (7.4 * sgn + 1.8, 2.0, 25.4), u["p1"])
        add_digitigrade_leg(add, "leg_l" if sgn > 0 else "leg_r", f"lg{int(sgn)}", (3.6 * sgn, 0, 12.6), sgn, 12.6, 1.75, u, hind=True)
    # Tapered Dragon-Halberd & Wing-Shield
    add("weapon_r", "shf", (-9.0, -4.4, 3.5), (-7.8, -3.2, 35.0), u["dk"], rot=(-12, 0, 0), orig=(-8.4, -3.8, 17.0))
    add_crystal_spire(add, "weapon_r", "bld", (-8.4, -6.2, 33.5), 11.5, 1.6, u["cry"], rot=(-12, 0, 0))
    add("arm_l", "sh1", (9.2, -5.8, 11.0), (10.8, 4.2, 26.0), u["p1"])
    add_crystal_spire(add, "arm_l", "sh2", (10.8, -0.8, 14.0), 10.0, 1.8, u["gld"], rot=(0, 12, 0))
    add_tapered_chain(add, "tail", "tl", [(0, 3.8, 11.5, 2.2), (0, 10.5, 8.6, 1.6), (0, 17.5, 7.6, 1.0)], u, spine_fins=True, tip_style="blade")
    return _fin_v12(sc, cid, "Normal", "Dragonkin-Hoplite", arm, p, tex)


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
        print(f"V12 NORMAL OK: {info['mob_id']} ({info['cuboids']} cuboids)")
    return res
