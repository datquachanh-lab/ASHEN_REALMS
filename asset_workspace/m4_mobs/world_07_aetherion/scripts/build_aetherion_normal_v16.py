"""
ASHEN REALMS: THE ETERNAL TOWER - World 07 (AETHERION — Divine Astral Fantasy)
V16 SCULPTED CELESTIAL MODELS — ALL 12 Normal Mobs (#01-#12):
  0% overlap internally & 0% overlap with Worlds 1-6!
  Materials: Ivory marble, white-gold, translucent starlight crystal, seraphic feathers, cosmic nebula cloth.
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
from aetherion_sculpt_kit import (  # noqa: E402
    add_angel_wing,
    add_armillary_halo,
    add_celestial_torso,
    add_crystal_spire,
    add_curved_horn,
    add_digitigrade_leg,
    add_divine_helm,
    add_tapered_chain,
)


def _u():
    return {
        "p1": tile(0, 0), "p2": tile(1, 0), "dk": tile(2, 0), "broc": tile(3, 0),
        "gld": tile(0, 1), "met": tile(1, 1), "cry": tile(2, 1), "face": tile(3, 1),
        "cap": tile(0, 2), "ant": tile(1, 2), "lth": tile(2, 2), "hoof": tile(3, 2),
    }


def _fin_w7(sc, cid: str, tier: str, arch: str, arm, parts, tex: Path) -> dict[str, Any]:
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


# #01 Starlight Cherub-Automaton — Hovering Ivory-Gold Cherub with Wide Feathered Wings & Celestial Trumpet!
def build_01_starlight_cherub(sc):
    cid = "aetherion_starlight_cherub"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.32, metallic=0.42)
    u = _u()
    arm = create_armature(sc, "StarlightCherub", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, 0, 27.0)), ("wing_r", "torso", (-4.5, 3.0, 21.0)),
        ("wing_l", "torso", (4.5, 3.0, 21.0)), ("arm_r", "torso", (-5.5, 0, 22.0)),
        ("arm_l", "torso", (5.5, 0, 22.0)),
    ])
    p, add = _adder(sc, arm, mat, "sc")
    add_celestial_torso(add, "torso", "tr", (0, 0, 19.5), 4.6, 3.4, 5.2, u, cape=True)
    add_crystal_spire(add, "torso", "lo", (0, 0, 14.5), -8.5, 3.0, u["p2"])
    add_divine_helm(add, "head", "hd", (0, 0, 28.0), 0.92, u, rays=3)
    add_armillary_halo(add, "head", "hl", (0, 2.0, 31.5), 5.6, 0.9, u, n_seg=8, tilt_x=18)
    for sgn in (-1.0, 1.0):
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (4.4 * sgn, 3.0, 21.5), sgn, 21.0, u)
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(5.2 * sgn, 0, 22.0, 1.5), (5.6 * sgn, -5.0, 20.5, 1.2)], u, spine_fins=False, tip_style="none")
    # Golden Starlight Trumpet held forward!
    add("arm_r", "tr1", (-6.2, -16.5, 20.0), (-4.6, -4.5, 21.6), u["gld"])
    add("arm_r", "tr2", (-7.6, -20.0, 18.6), (-3.2, -16.0, 23.0), u["cry"])
    return _fin_w7(sc, cid, "Normal", "Cherub-Automaton", arm, p, tex)


# #02 Constellation Astral-Stag — Graceful Starlight Crystal Stag with Golden Solar Antlers & Floating Star!
def build_02_astral_stag(sc):
    cid = "aetherion_astral_stag"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "AstralStag", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 16.0)),
        ("head", "torso", (0, -11.5, 27.0)), ("tail", "torso", (0, 10.5, 16.0)),
        ("leg_fr", "root", (-4.0, -7.0, 14.0)), ("leg_fl", "root", (4.0, -7.0, 14.0)),
        ("leg_br", "root", (-3.8, 7.5, 14.0)), ("leg_bl", "root", (3.8, 7.5, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "as")
    add("torso", "tr", (-4.4, -9.5, 12.5), (4.4, 9.8, 19.5), u["p1"])
    add("torso", "sd", (-4.8, -4.5, 16.5), (4.8, 5.5, 20.6), u["gld"])
    add_tapered_chain(add, "torso", "nk", [(0, -8.5, 17.5, 3.0), (0, -10.5, 22.8, 2.5), (0, -11.8, 26.8, 2.2)], u, spine_fins=False, tip_style="none")
    add("head", "hd", (-2.8, -16.8, 25.0), (2.8, -10.5, 30.2), u["p1"], {"north": u["face"]})
    add("head", "sn", (-1.8, -20.5, 25.2), (1.8, -16.2, 28.4), u["ant"])
    # Radiant Star floating between Majestic Golden Antlers!
    add("head", "str", (-2.2, -13.5, 36.0), (2.2, -9.1, 40.4), u["cap"], rot=(45, 45, 0), orig=(0, -11.3, 38.2))
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"a1_{int(sgn)}", (2.2 * sgn, -12.5, 30.0), sgn, 13.5, 1.2, u["gld"], pitch=48, yaw=28, curl=18)
        add_curved_horn(add, "head", f"a2_{int(sgn)}", (4.8 * sgn, -9.5, 35.5), sgn, 6.5, 0.85, u["cry"], pitch=62, yaw=40, curl=10)
    for bn, sgn, ly, hd in (("leg_fr", -1.0, -7.0, False), ("leg_fl", 1.0, -7.0, False), ("leg_br", -1.0, 7.5, True), ("leg_bl", 1.0, 7.5, True)):
        add_digitigrade_leg(add, bn, bn, ((4.0 if not hd else 3.8) * sgn, ly, 14.2), sgn, 14.2, 1.45, u, hind=hd)
    add_tapered_chain(add, "tail", "tl", [(0, 9.5, 16.5, 1.8), (0, 14.5, 18.0, 1.2)], u, spine_fins=False, tip_style="blade")
    return _fin_w7(sc, cid, "Normal", "Astral-Stag", arm, p, tex)


# #03 Ophanim Sun-Wheel — Biblical Intersecting Golden Celestial Rings with Radiant Solar Core & Seraphic Mini-Wings!
def build_03_eclipse_ophanim(sc):
    cid = "aetherion_eclipse_ophanim"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.60)
    u = _u()
    arm = create_armature(sc, "OphanimSunWheel", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 22.0)),
        ("head", "torso", (0, 0, 22.0)), ("wing_r", "torso", (-11.0, 0, 22.0)),
        ("wing_l", "torso", (11.0, 0, 22.0)),
    ])
    p, add = _adder(sc, arm, mat, "op")
    # Radiant All-Seeing Solar Core Eye + 2 Intersecting Golden Armillary Wheels!
    add("head", "cor", (-5.0, -5.0, 17.0), (5.0, 5.0, 27.0), u["p1"], {"north": u["face"]})
    add("head", "gem", (-3.2, -5.8, 18.8), (3.2, 5.8, 25.2), u["cry"], rot=(45, 45, 0), orig=(0, 0, 22.0))
    add_armillary_halo(add, "torso", "w1", (0, 0, 22.0), 11.5, 1.8, u, n_seg=10, tilt_x=18, tilt_y=12)
    add_armillary_halo(add, "torso", "w2", (0, 0, 22.0), 15.0, 1.6, u, n_seg=12, tilt_x=-28, tilt_y=-24)
    for sgn in (-1.0, 1.0):
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (11.5 * sgn, 0, 23.0), sgn, 18.5, u)
    return _fin_w7(sc, cid, "Normal", "Biblical-Ophanim", arm, p, tex)


# #04 Aetherial Star-Owl — Majestic White-Gold Celestial Owl with Wide Sweeping Feathered Wings & Crescent Crown!
def build_04_celestial_owl(sc):
    cid = "aetherion_celestial_owl"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.35)
    u = _u()
    arm = create_armature(sc, "CelestialOwl", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -3.5, 25.0)), ("wing_r", "torso", (-5.0, 0, 21.0)),
        ("wing_l", "torso", (5.0, 0, 21.0)), ("tail", "torso", (0, 6.0, 14.5)),
    ])
    p, add = _adder(sc, arm, mat, "co")
    add("torso", "tr", (-5.0, -5.2, 13.5), (5.0, 5.8, 24.5), u["p1"], rot=(-16, 0, 0), orig=(0, 0, 19.0))
    add("torso", "ch", (-3.8, -6.0, 15.5), (3.8, -2.0, 23.0), u["gld"], rot=(-16, 0, 0), orig=(0, 0, 19.0))
    add("head", "hd", (-4.6, -7.8, 22.5), (4.6, 0.8, 29.8), u["p1"], {"north": u["face"]})
    add("head", "bk", (-1.4, -10.2, 23.8), (1.4, -7.4, 26.2), u["gld"])
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"et{int(sgn)}", (3.6 * sgn, -4.5, 29.2), sgn, 6.2, 1.1, u["gld"], pitch=32, yaw=32, curl=-12)
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (4.8 * sgn, 0, 21.5), sgn, 26.0, u)
        add("torso", f"tl{int(sgn)}", (2.4 * sgn - 1.2, -2.5, 9.5), (2.4 * sgn + 1.2, 1.5, 14.0), u["gld"])
    for ti in (-1, 0, 1):
        add("tail", f"tf{ti}", (ti * 2.4 - 1.2, 5.2, 10.5), (ti * 2.4 + 1.2, 15.5, 13.5), u["broc"] if ti != 0 else u["cry"], rot=(-18, 0, ti * 14), orig=(0, 5.8, 13.0))
    return _fin_w7(sc, cid, "Normal", "Celestial-Owl", arm, p, tex)


# #05 Ivory Halberd-Virtue — Alabaster Temple Guard with Sunburst Halo, Twin Wings & Radiant Halberd!
def build_05_ivory_sentinel(sc):
    cid = "aetherion_ivory_sentinel"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.48)
    u = _u()
    arm = create_armature(sc, "IvoryVirtue", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, 0, 22.0)),
        ("head", "torso", (0, 0, 31.5)), ("arm_r", "torso", (-7.5, 0, 27.5)),
        ("weapon_r", "arm_r", (-8.5, -5.0, 17.0)), ("arm_l", "torso", (7.5, 0, 27.5)),
        ("wing_r", "torso", (-4.5, 4.0, 26.5)), ("wing_l", "torso", (4.5, 4.0, 26.5)),
        ("leg_r", "pelvis", (-3.5, 0, 14.0)), ("leg_l", "pelvis", (3.5, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "iv")
    add("pelvis", "plv", (-5.0, -3.4, 12.2), (5.0, 3.4, 16.4), u["gld"])
    add("pelvis", "tb", (-3.0, -4.0, 4.5), (3.0, -2.8, 13.5), u["p2"])
    add_celestial_torso(add, "torso", "tr", (0, 0, 23.0), 5.6, 3.8, 6.8, u, cape=True)
    add_divine_helm(add, "head", "hd", (0, 0, 32.8), 0.95, u, rays=5)
    add_armillary_halo(add, "head", "hl", (0, 3.5, 34.0), 7.2, 0.9, u, n_seg=8, tilt_x=12)
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add(ab, f"pld{int(sgn)}", (5.4 * sgn, -4.2, 25.0), (10.4 * sgn, 4.2, 30.2), u["gld"], rot=(0, 22 * sgn, 0), orig=(6.6 * sgn, 0, 27.5))
        add(ab, f"ar{int(sgn)}", (7.6 * sgn - 1.9, -2.0, 16.0), (7.6 * sgn + 1.9, 2.0, 26.2), u["p1"])
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (4.4 * sgn, 4.0, 26.8), sgn, 18.0, u)
        lb = "leg_l" if sgn > 0 else "leg_r"
        add(lb, f"lg{int(sgn)}", (3.5 * sgn - 2.1, -2.4, 0.0), (3.5 * sgn + 2.1, 2.4, 13.8), u["p1"])
        add(lb, f"kn{int(sgn)}", (3.5 * sgn - 2.2, -3.0, 6.2), (3.5 * sgn + 2.2, -1.6, 9.8), u["gld"])
    add("weapon_r", "shf", (-9.4, -5.0, 3.0), (-8.0, -3.6, 38.0), u["gld"], rot=(-12, 0, 0), orig=(-8.7, -4.3, 18.0))
    add_crystal_spire(add, "weapon_r", "bld", (-8.7, -7.0, 36.0), 12.5, 1.8, u["cry"], rot=(-12, 0, 0))
    return _fin_w7(sc, cid, "Normal", "Ivory-Virtue", arm, p, tex)


# #06 Astral Nebula-Manta — Graceful Cosmic Manta-Ray Gliding Through Starlight with Wide Swept Wings & Comet Tail!
def build_06_nebula_manta(sc):
    cid = "aetherion_nebula_manta"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.40)
    u = _u()
    arm = create_armature(sc, "NebulaManta", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -9.0, 18.5)), ("wing_r", "torso", (-5.0, 0, 18.0)),
        ("wing_l", "torso", (5.0, 0, 18.0)), ("tail", "torso", (0, 9.5, 18.0)),
    ])
    p, add = _adder(sc, arm, mat, "nm")
    add("torso", "bd", (-5.5, -8.5, 16.0), (5.5, 9.5, 20.4), u["p1"])
    add("torso", "cr", (-3.2, -6.5, 19.6), (3.2, 6.5, 21.8), u["gld"])
    add("head", "hd", (-4.8, -13.5, 16.4), (4.8, -8.0, 20.0), u["p1"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("head", f"cp{int(sgn)}", (4.4 * sgn - 1.2, -17.5, 16.8), (4.4 * sgn + 1.2, -12.0, 19.2), u["gld"], rot=(0, 0, -14 * sgn), orig=(4.4 * sgn, -12.8, 18.0))
        wb = "wing_l" if sgn > 0 else "wing_r"
        # Graceful 3-tier swept manta-ray pectoral wings!
        add(wb, f"w1_{int(sgn)}", (5.0 * sgn, -7.0, 16.8), (16.0 * sgn, 6.0, 19.4), u["p1"], rot=(0, -8 * sgn, 10 * sgn), orig=(5.0 * sgn, 0, 18.0))
        add(wb, f"w2_{int(sgn)}", (15.0 * sgn, -4.0, 17.8), (26.5 * sgn, 5.5, 19.8), u["p2"], rot=(0, -14 * sgn, 16 * sgn), orig=(15.5 * sgn, 0, 18.8))
        add(wb, f"w3_{int(sgn)}", (24.5 * sgn, -1.0, 19.4), (33.5 * sgn, 4.5, 20.8), u["cry"], rot=(0, -18 * sgn, 22 * sgn), orig=(25.0 * sgn, 1.5, 20.0))
    add_tapered_chain(add, "tail", "tl", [(0, 9.0, 18.0, 2.2), (0, 18.0, 17.2, 1.3), (0, 27.0, 18.4, 0.7), (0, 35.0, 19.8, 0.45)], u, spine_fins=False, tip_style="blade")
    return _fin_w7(sc, cid, "Normal", "Nebula-Manta", arm, p, tex)


# #07 Resonant Star-Harp Spirit — Living Floating Wing-Shaped Celestial Golden Harp with 5 Radiant Light Strings!
def build_07_prism_harp(sc):
    cid = "aetherion_prism_harp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.62)
    u = _u()
    arm = create_armature(sc, "StarHarpSpirit", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, 0, 29.0)), ("wing_r", "torso", (-6.0, 0, 22.0)),
        ("wing_l", "torso", (6.0, 0, 22.0)),
    ])
    p, add = _adder(sc, arm, mat, "ph")
    # Curved Golden Harp Frame + 5 Glowing Starlight Strings + Crowned Soundbox!
    add("torso", "bs", (-5.5, -2.5, 8.0), (5.5, 2.5, 13.0), u["p1"])
    add("torso", "pl_l", (-8.5, -1.8, 12.0), (-5.5, 1.8, 30.5), u["gld"], rot=(0, -10, 0), orig=(-7.0, 0, 12.0))
    add("torso", "pl_r", (5.5, -1.8, 12.0), (8.5, 1.8, 30.5), u["gld"], rot=(0, 10, 0), orig=(7.0, 0, 12.0))
    add("head", "arch", (-9.5, -2.4, 27.5), (9.5, 2.4, 32.5), u["p1"], {"north": u["face"]})
    add_crystal_spire(add, "head", "cr", (0, 0, 32.0), 7.5, 1.8, u["cry"])
    for si in range(5):
        sx = -4.0 + si * 2.0
        add("torso", f"st{si}", (sx - 0.35, -0.35, 12.5), (sx + 0.35, 0.35, 28.0), u["cry"] if si % 2 == 0 else u["cap"])
    for sgn in (-1.0, 1.0):
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (8.5 * sgn, 0, 25.0), sgn, 16.5, u)
    return _fin_w7(sc, cid, "Normal", "Celestial-Harp", arm, p, tex)


# #08 Seraphic Dawn-Moth — Luminous 4-Winged Starlight Silk-Moth with Sun-Moon Wing Patterns!
def build_08_lunar_moth(sc):
    cid = "aetherion_lunar_moth"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.38)
    u = _u()
    arm = create_armature(sc, "SeraphicDawnMoth", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, -6.5, 19.5)), ("wing_r", "torso", (-3.0, 0, 19.5)),
        ("wing_l", "torso", (3.0, 0, 19.5)), ("tail", "torso", (0, 6.0, 17.5)),
    ])
    p, add = _adder(sc, arm, mat, "lm")
    add("torso", "tr", (-3.2, -5.8, 15.5), (3.2, 6.2, 21.2), u["p1"])
    add("head", "hd", (-3.0, -10.5, 16.8), (3.0, -5.2, 21.8), u["p1"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"an{int(sgn)}", (2.0 * sgn, -9.8, 21.2), sgn, 7.2, 0.75, u["gld"], pitch=32, yaw=158, curl=18)
        wb = "wing_l" if sgn > 0 else "wing_r"
        # Broad luminous 4-wing butterfly/moth silhouette!
        add(wb, f"wu1_{int(sgn)}", (2.8 * sgn, -7.5, 19.6), (17.5 * sgn, 1.5, 20.8), u["broc"], rot=(0, -18 * sgn, 16 * sgn), orig=(3.0 * sgn, -2.5, 20.0))
        add(wb, f"wu2_{int(sgn)}", (15.5 * sgn, -6.0, 21.5), (25.0 * sgn, 1.0, 22.6), u["gld"], rot=(0, -12 * sgn, 12 * sgn), orig=(16.0 * sgn, -2.0, 22.0))
        add(wb, f"wl1_{int(sgn)}", (2.8 * sgn, 1.2, 17.8), (15.0 * sgn, 9.5, 19.0), u["cry"], rot=(0, 10 * sgn, -16 * sgn), orig=(3.0 * sgn, 3.5, 18.5))
        add(wb, f"wl2_{int(sgn)}", (11.5 * sgn, 7.5, 15.5), (15.5 * sgn, 16.5, 16.5), u["cap"], rot=(0, 12 * sgn, -20 * sgn), orig=(12.0 * sgn, 8.0, 16.0))
    add_tapered_chain(add, "tail", "tl", [(0, 5.5, 17.6, 2.2), (0, 11.5, 17.0, 1.4)], u, spine_fins=False, tip_style="none")
    return _fin_w7(sc, cid, "Normal", "Dawn-Moth", arm, p, tex)


# #09 Sanctum Winged-Griffin Cub — Marble & Gold Temple Lion-Guardian with Swept Feathered Wings!
def build_09_marble_lion(sc):
    cid = "aetherion_marble_lion"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.35, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "SanctumWingedLion", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 13.0)),
        ("head", "torso", (0, -11.0, 19.0)), ("wing_r", "torso", (-5.0, -2.0, 16.5)),
        ("wing_l", "torso", (5.0, -2.0, 16.5)), ("tail", "torso", (0, 10.5, 13.0)),
        ("leg_fr", "root", (-4.8, -6.5, 11.5)), ("leg_fl", "root", (4.8, -6.5, 11.5)),
        ("leg_br", "root", (-4.4, 7.5, 11.5)), ("leg_bl", "root", (4.4, 7.5, 11.5)),
    ])
    p, add = _adder(sc, arm, mat, "ml")
    add("torso", "tr", (-5.2, -9.0, 9.8), (5.2, 10.0, 17.2), u["p1"])
    add("torso", "mn", (-6.4, -11.5, 12.5), (6.4, -4.0, 22.0), u["gld"])
    add("head", "hd", (-4.2, -16.8, 15.5), (4.2, -9.8, 22.8), u["p1"], {"north": u["face"]})
    add("head", "sn", (-2.6, -19.8, 15.8), (2.6, -16.2, 19.6), u["ant"])
    add_armillary_halo(add, "head", "hl", (0, -9.5, 22.5), 6.2, 0.8, u, n_seg=8, tilt_x=10)
    for sgn in (-1.0, 1.0):
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (5.0 * sgn, -2.0, 16.8), sgn, 21.0, u)
    for bn, sgn, ly, hd in (("leg_fr", -1.0, -6.5, False), ("leg_fl", 1.0, -6.5, False), ("leg_br", -1.0, 7.5, True), ("leg_bl", 1.0, 7.5, True)):
        add_digitigrade_leg(add, bn, bn, ((4.8 if not hd else 4.4) * sgn, ly, 11.5), sgn, 11.5, 1.75, u, hind=hd)
    add_tapered_chain(add, "tail", "tl", [(0, 9.5, 13.5, 1.8), (0, 16.0, 12.0, 1.2), (0, 21.5, 14.5, 1.0)], u, spine_fins=False, tip_style="mace")
    return _fin_w7(sc, cid, "Normal", "Winged-Lion", arm, p, tex)


# #10 Orbital Astrolabe-Construct — 3 Concentric Golden Celestial Rings Orbiting a Glowing Blue Star-Core!
def build_10_astrolabe_wisp(sc):
    cid = "aetherion_astrolabe_wisp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.22, metallic=0.65)
    u = _u()
    arm = create_armature(sc, "OrbitalAstrolabe", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 20.0)),
        ("head", "torso", (0, 0, 20.0)),
    ])
    p, add = _adder(sc, arm, mat, "aw")
    add("head", "cor", (-4.4, -4.4, 15.6), (4.4, 4.4, 24.4), u["cry"], {"north": u["face"]}, rot=(45, 45, 0), orig=(0, 0, 20.0))
    add_armillary_halo(add, "torso", "r1", (0, 0, 20.0), 8.2, 1.3, u, n_seg=8, tilt_x=0, tilt_y=0)
    add_armillary_halo(add, "torso", "r2", (0, 0, 20.0), 11.6, 1.3, u, n_seg=10, tilt_x=52, tilt_y=36)
    add_armillary_halo(add, "torso", "r3", (0, 0, 20.0), 14.8, 1.2, u, n_seg=12, tilt_x=-48, tilt_y=-42)
    add_crystal_spire(add, "torso", "tp", (0, 0, 34.5), 7.5, 1.4, u["gld"])
    add_crystal_spire(add, "torso", "bt", (0, 0, 5.5), -5.0, 1.4, u["gld"])
    return _fin_w7(sc, cid, "Normal", "Orbital-Astrolabe", arm, p, tex)


# #11 Fallen Dawn-Acolyte — Asymmetric Fallen Angel (1 Ivory Wing + 1 Shattered Void-Violet Wing) with Crescent Scythe!
def build_11_fallen_acolyte(sc):
    cid = "aetherion_fallen_acolyte"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.36, metallic=0.42)
    u = _u()
    arm = create_armature(sc, "FallenAcolyte", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 22.0)),
        ("head", "torso", (0, 0, 32.0)), ("arm_r", "torso", (-7.0, 0, 27.5)),
        ("weapon_r", "arm_r", (-8.5, -5.0, 18.0)), ("arm_l", "torso", (7.0, 0, 27.5)),
        ("wing_r", "torso", (-4.5, 3.8, 26.5)), ("wing_l", "torso", (4.5, 3.8, 26.5)),
    ])
    p, add = _adder(sc, arm, mat, "fa")
    add_celestial_torso(add, "torso", "tr", (0, 0, 23.0), 5.2, 3.6, 6.6, u, cape=True)
    add_crystal_spire(add, "torso", "rb", (0, 0, 16.5), -13.5, 4.2, u["p1"])
    add_divine_helm(add, "head", "hd", (0, 0, 33.2), 0.92, u, rays=3)
    # Asymmetric Wings: Left = pure ivory feather wing, Right = darkened void-violet wing!
    add_angel_wing(add, "wing_l", "wl", (4.4, 3.8, 27.0), 1.0, 22.0, u, feather_uv=u["p2"], accent_uv=u["gld"])
    add_angel_wing(add, "wing_r", "wr", (-4.4, 3.8, 27.0), -1.0, 22.0, u, feather_uv=u["broc"], accent_uv=u["dk"])
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(6.6 * sgn, 0, 27.5, 1.8), (8.2 * sgn, -4.5, 19.5, 1.5)], u, spine_fins=False, tip_style="none")
    # Crescent Eclipse Scythe!
    add("weapon_r", "shf", (-9.0, -5.0, 4.0), (-7.6, -3.6, 39.0), u["dk"], rot=(-12, 0, 0), orig=(-8.3, -4.3, 19.0))
    add_curved_horn(add, "weapon_r", "scy", (-8.3, -7.2, 37.5), 1.0, 16.0, 2.2, u["cry"], pitch=-14, yaw=82, curl=-24)
    return _fin_w7(sc, cid, "Normal", "Fallen-Acolyte", arm, p, tex)


# #12 Solarius Sun-Hawk — Radiant Golden-White Celestial Falcon with Blazing Feathered Wings & 3 Ribbon Tails!
def build_12_solar_phoenix(sc):
    cid = "aetherion_solar_phoenix"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.45)
    u = _u()
    arm = create_armature(sc, "SolariusSunHawk", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 19.0)),
        ("head", "torso", (0, -8.5, 23.0)), ("wing_r", "torso", (-4.0, -1.0, 20.5)),
        ("wing_l", "torso", (4.0, -1.0, 20.5)), ("tail", "torso", (0, 7.5, 17.5)),
    ])
    p, add = _adder(sc, arm, mat, "sh")
    add("torso", "tr", (-4.0, -7.2, 16.0), (4.0, 7.5, 22.2), u["p1"], rot=(-12, 0, 0), orig=(0, 0, 19.0))
    add("head", "hd", (-3.0, -13.0, 20.5), (3.0, -7.2, 25.6), u["p1"], {"north": u["face"]})
    add("head", "bk", (-1.4, -16.5, 21.2), (1.4, -12.6, 23.8), u["gld"])
    for ci in range(3):
        add_crystal_spire(add, "head", f"cr{ci}", (0, -9.8 + ci * 1.8, 25.2), 5.6 - ci * 0.6, 0.7, u["cap"], rot=(32 + ci * 8, 0, 0))
    for sgn in (-1.0, 1.0):
        add_angel_wing(add, "wing_l" if sgn > 0 else "wing_r", f"w{int(sgn)}", (3.8 * sgn, -1.0, 20.8), sgn, 28.0, u, feather_uv=u["broc"], accent_uv=u["cap"])
    for ti in (-1, 0, 1):
        add_tapered_chain(add, "tail", f"rb{ti}", [(ti * 2.0, 7.0, 17.5, 1.2), (ti * 4.5, 16.0, 15.5, 0.9), (ti * 6.0, 25.0, 17.5, 0.6)], u, spine_fins=False, tip_style="blade")
    return _fin_w7(sc, cid, "Normal", "Solar-Falcon", arm, p, tex)


def build_all_normal() -> list[dict[str, Any]]:
    builders = [
        build_01_starlight_cherub, build_02_astral_stag, build_03_eclipse_ophanim,
        build_04_celestial_owl, build_05_ivory_sentinel, build_06_nebula_manta,
        build_07_prism_harp, build_08_lunar_moth, build_09_marble_lion,
        build_10_astrolabe_wisp, build_11_fallen_acolyte, build_12_solar_phoenix,
    ]
    res = []
    for fn in builders:
        clear_scene()
        info = fn(bpy.context.scene)
        res.append(info)
        print(f"W7 NORMAL OK: {info['mob_id']} ({info['cuboids']} cuboids)")
    return res
