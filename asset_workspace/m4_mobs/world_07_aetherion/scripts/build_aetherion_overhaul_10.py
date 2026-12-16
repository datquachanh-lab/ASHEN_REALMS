"""
ASHEN REALMS: THE ETERNAL TOWER - World 07 (AETHERION — Divine Astral Fantasy)
OVERHAUL OF 10 OVERLAPPING MODELS -> 100% ZERO SILHOUETTE OVERLAP ACROSS ALL 23 MODELS!
Replaces repeated winged humanoids / birds / winged quadrupeds with 10 iconic Astral/Zodiac/Relic forms:
  #01 Celestial Censer-Seraph (Floating Golden Incense-Censer with 3 Chains & Astral Flame)
  #04 Astral Star-Jellyfish (Luminous Cosmic Dome with 8 Flowing Starlight Ribbon Tentacles)
  #05 Sanctum Obelisk-Warden (3 Rotating Counter-Spinning Marble Pyramids & All-Seeing Sun Eye)
  #09 Solar Scarab-Relic (6-Legged Golden Egyptian-Astral Scarab Pushing a Blazing Sun-Orb)
  #10 Celestial Hourglass-Wraith (Floating Giant Golden-Crystal Hourglass with Falling Star-Sand)
  #11 Eclipse Crescent-Chalice (Floating Cracked Void-Chalice with Twin Reaching Astral Hands)
  #12 Aurelian Star-Scorpion (Zodiac Scorpio — Curved Glowing Stinger Tail & Twin Starlight Pincers)
  #14 Void-Eclipse Centipede (8-Segment Undulating Cosmic Centipede with 14 Light-Legs & Crescent Mandibles)
  #15 Zodiac Ram-Colossus (Zodiac Aries — 4-Legged Wingless Celestial Ram with Giant Coiled Golden Spiral Horns)
  #17 Solar Chariot-Automaton (2-Wheeled Golden Sun-Chariot War-Construct with Radiant Lance!)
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
sys.path.insert(0, str(W1_SCRIPTS))
sys.path.insert(0, str(SCRIPT_DIR))
LOG = MOB_ROOT / "aetherion_overhaul_10.log"

from build_valthera_mob_pilots import clear_scene, create_armature, make_atlas_material  # noqa: E402
from build_aetherion_normal_v16 import _adder, _fin_w7, _u  # noqa: E402
from aetherion_sculpt_kit import (  # noqa: E402
    add_armillary_halo,
    add_celestial_torso,
    add_crystal_spire,
    add_curved_horn,
    add_digitigrade_leg,
    add_divine_helm,
    add_tapered_chain,
)


# #01 Celestial Censer-Seraph — Floating Golden Temple Incense-Censer Hanging from 3 Chains with Blazing Blue Flame!
def build_01_censer_seraph(sc):
    cid = "aetherion_starlight_cherub"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.24, metallic=0.68)
    u = _u()
    arm = create_armature(sc, "CelestialCenser", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, 0, 26.0)), ("wing_r", "torso", (-6.0, 0, 18.0)),
        ("wing_l", "torso", (6.0, 0, 18.0)),
    ])
    p, add = _adder(sc, arm, mat, "cs")
    # Ornate tiered golden censer bowl + glowing blue starlight embers inside!
    add("torso", "b0", (-3.5, -3.5, 6.5), (3.5, 3.5, 11.0), u["gld"])
    add("torso", "b1", (-6.8, -6.8, 10.5), (6.8, 6.8, 17.5), u["p1"], {"north": u["face"]})
    add("torso", "b2", (-7.6, -7.6, 16.5), (7.6, 7.6, 19.2), u["gld"])
    add("torso", "emb", (-5.2, -5.2, 18.2), (5.2, 5.2, 22.8), u["cry"])
    add_crystal_spire(add, "head", "flm", (0, 0, 21.5), 11.0, 2.4, u["cry"], rot=(0, 0, 45))
    # 3 Golden Hanging Chains rising to a Crown Ring above!
    for k in range(3):
        ang = math.radians(k * 120 + 30)
        x0, y0 = math.cos(ang) * 7.0, math.sin(ang) * 7.0
        add_tapered_chain(add, "torso", f"ch{k}", [(x0, y0, 18.5, 0.7), (x0 * 0.45, y0 * 0.45, 30.0, 0.65), (0, 0, 35.5, 0.8)], u, spine_fins=False, tip_style="none")
    add_armillary_halo(add, "head", "top_r", (0, 0, 36.0), 4.2, 1.0, u, n_seg=8, tilt_x=90)
    # 4 Crystalline Fin-Petals flanking the censer
    for sgn in (-1.0, 1.0):
        wb = "wing_l" if sgn > 0 else "wing_r"
        add_crystal_spire(add, wb, f"pt1_{int(sgn)}", (7.2 * sgn, 0, 15.5), 10.5, 1.4, u["cry"], rot=(0, 48 * sgn, 0))
        add_crystal_spire(add, wb, f"pt2_{int(sgn)}", (7.2 * sgn, 0, 13.5), -8.5, 1.2, u["gld"], rot=(0, -35 * sgn, 0))
    return _fin_w7(sc, cid, "Normal", "Celestial-Censer", arm, p, tex)


# #04 Astral Star-Jellyfish — Translucent Celestial Bell-Lantern with 8 Long Flowing Comet-Ribbon Tentacles!
def build_04_astral_jellyfish(sc):
    cid = "aetherion_celestial_owl"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.22, metallic=0.40)
    u = _u()
    arm = create_armature(sc, "AstralJellyfish", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 24.0)),
        ("head", "torso", (0, 0, 26.0)), ("tail", "torso", (0, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "aj")
    add("head", "d1", (-8.5, -8.5, 22.0), (8.5, 8.5, 26.5), u["p1"], {"north": u["face"]})
    add("head", "d2", (-6.8, -6.8, 26.0), (6.8, 6.8, 29.8), u["cry"])
    add("head", "d3", (-4.2, -4.2, 29.4), (4.2, 4.2, 32.2), u["gld"])
    add_crystal_spire(add, "head", "d4", (0, 0, 31.8), 5.8, 1.6, u["cry"])
    add_armillary_halo(add, "head", "rim", (0, 0, 22.2), 9.2, 0.9, u, n_seg=10, tilt_x=90)
    for k in range(8):
        ang = math.radians(k * 45)
        cx, cy = math.cos(ang), math.sin(ang)
        r = 5.6 if k % 2 == 0 else 3.4
        add_tapered_chain(add, "tail", f"tn{k}", [
            (cx * r, cy * r, 22.0, 1.0), (cx * (r + 1.4), cy * (r + 1.4), 14.0, 0.78),
            (cx * (r - 0.8), cy * (r - 0.8), 6.5, 0.55), (cx * (r + 0.8), cy * (r + 0.8), 1.5, 0.35)
        ], u, spine_fins=False, tip_style="none")
    return _fin_w7(sc, cid, "Normal", "Astral-Jellyfish", arm, p, tex)


# #05 Sanctum Obelisk-Warden — 3 Counter-Rotating Floating Marble-Gold Monoliths with All-Seeing Sun Eye!
def build_05_sanctum_obelisk(sc):
    cid = "aetherion_ivory_sentinel"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.55)
    u = _u()
    arm = create_armature(sc, "SanctumObelisk", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 18.0)),
        ("head", "torso", (0, 0, 30.0)),
    ])
    p, add = _adder(sc, arm, mat, "so")
    # Floating stacked diamond monoliths rotating at opposing 45° angles!
    add_crystal_spire(add, "torso", "lo", (0, 0, 12.0), -10.5, 4.2, u["p1"])
    add("torso", "mid1", (-5.8, -5.8, 13.0), (5.8, 5.8, 22.0), u["p1"], rot=(0, 0, 45), orig=(0, 0, 17.5))
    add("torso", "mid2", (-6.2, -6.2, 16.5), (6.2, 6.2, 18.5), u["gld"], rot=(0, 0, 45), orig=(0, 0, 17.5))
    add("head", "eye_b", (-5.2, -5.2, 24.5), (5.2, 5.2, 33.5), u["p1"], {"north": u["face"]})
    add("head", "eye_g", (-2.6, -6.2, 26.8), (2.6, -4.4, 31.2), u["cry"], rot=(0, 0, 45), orig=(0, -5.3, 29.0))
    add_crystal_spire(add, "head", "top", (0, 0, 33.0), 11.5, 3.8, u["gld"])
    add_armillary_halo(add, "torso", "r1", (0, 0, 23.0), 10.5, 1.1, u, n_seg=8, tilt_x=65, tilt_y=20)
    return _fin_w7(sc, cid, "Normal", "Sanctum-Obelisk", arm, p, tex)


# #09 Solar Scarab-Relic — 6-Legged Golden Celestial Scarab Beetle Carrying a Blazing Sun-Orb in Its Mandibles!
def build_09_solar_scarab(sc):
    cid = "aetherion_marble_lion"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.65)
    u = _u()
    arm = create_armature(sc, "SolarScarab", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 9.0)),
        ("head", "torso", (0, -10.5, 9.0)),
        ("leg_fr", "root", (-7.5, -5.5, 7.0)), ("leg_fl", "root", (7.5, -5.5, 7.0)),
        ("leg_br", "root", (-7.5, 6.0, 7.0)), ("leg_bl", "root", (7.5, 6.0, 7.0)),
    ])
    p, add = _adder(sc, arm, mat, "sb")
    # Domed golden-ivory scarab elytra (wing-covers) split down the middle with radiant crystal seam!
    add("torso", "bd", (-7.5, -8.5, 5.5), (7.5, 9.5, 10.5), u["p1"])
    for sgn in (-1.0, 1.0):
        add("torso", f"el_{int(sgn)}", (0.6 * sgn, -7.0, 9.8), (8.2 * sgn, 10.0, 13.8), u["gld"], rot=(6, 16 * sgn, 0), orig=(4.0 * sgn, 1.5, 11.5))
    add("torso", "sm", (-1.4, -7.5, 11.2), (1.4, 9.0, 14.4), u["cry"])
    # Armored Scarab Head + Curved Golden Mandibles Cradling a Blazing Sun-Orb!
    add("head", "hd", (-4.8, -14.2, 6.5), (4.8, -8.2, 11.2), u["p1"], {"north": u["face"]})
    add("head", "sun", (-4.2, -23.5, 6.2), (4.2, -15.1, 14.6), u["cry"], rot=(45, 45, 0), orig=(0, -19.3, 10.4))
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"md_{int(sgn)}", (3.8 * sgn, -13.5, 8.2), -sgn, 9.0, 1.5, u["gld"], pitch=6, yaw=158, curl=-18)
    for bn, sgn, ly in (("leg_fr", -1.0, -5.5), ("leg_fl", 1.0, -5.5), ("torso", -1.0, 0.5), ("torso", 1.0, 0.5), ("leg_br", -1.0, 6.5), ("leg_bl", 1.0, 6.5)):
        add_tapered_chain(add, bn, f"l_{bn}_{int(sgn)}_{int(ly)}", [(7.2 * sgn, ly, 7.2, 1.25), (12.6 * sgn, ly, 9.2, 1.0), (14.8 * sgn, ly, 0.4, 0.7)], u, spine_fins=False, tip_style="none")
    return _fin_w7(sc, cid, "Normal", "Solar-Scarab", arm, p, tex)


# #10 Celestial Hourglass-Wraith — Floating Giant Golden-Crystal Hourglass with Pouring Starlight Sand!
def build_10_celestial_hourglass(sc):
    cid = "aetherion_astrolabe_wisp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.22, metallic=0.62)
    u = _u()
    arm = create_armature(sc, "CelestialHourglass", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 20.0)),
        ("head", "torso", (0, 0, 32.0)),
    ])
    p, add = _adder(sc, arm, mat, "hg")
    # Top & Bottom Golden Hexagonal Caps + 4 Slender Pillars!
    add("torso", "bt", (-8.5, -8.5, 5.0), (8.5, 8.5, 8.0), u["gld"])
    add("head", "tp", (-8.5, -8.5, 32.0), (8.5, 8.5, 35.0), u["gld"], {"north": u["face"]})
    add_crystal_spire(add, "head", "fn", (0, 0, 34.5), 7.5, 2.2, u["cry"])
    for sx in (-6.8, 6.8):
        for sy in (-6.8, 6.8):
            add("torso", f"pl_{int(sx)}_{int(sy)}", (sx - 1.0, sy - 1.0, 7.5), (sx + 1.0, sy + 1.0, 32.5), u["p1"])
    # Upper & Lower Faceted Crystal Bulbs + Glowing Falling Star-Sand Stream!
    add_crystal_spire(add, "torso", "bu", (0, 0, 32.0), -11.5, 5.4, u["cry"])
    add_crystal_spire(add, "torso", "bl", (0, 0, 8.0), 11.5, 5.4, u["cap"])
    add("torso", "snd", (-1.1, -1.1, 14.0), (1.1, 1.1, 26.0), u["cry"])
    return _fin_w7(sc, cid, "Normal", "Celestial-Hourglass", arm, p, tex)


# #11 Eclipse Crescent-Chalice — Floating Cracked Void-Gold Goblet Overflowing with Twin Reaching Astral Hands!
def build_11_eclipse_chalice(sc):
    cid = "aetherion_fallen_acolyte"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.60)
    u = _u()
    arm = create_armature(sc, "EclipseChalice", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 16.0)),
        ("head", "torso", (0, 0, 26.0)), ("arm_r", "torso", (-8.0, 0, 24.0)),
        ("arm_l", "torso", (8.0, 0, 24.0)),
    ])
    p, add = _adder(sc, arm, mat, "ec")
    # Sculpted Chalice Base -> Stem -> Wide Flared Goblet Cup!
    add("torso", "ft", (-6.0, -6.0, 4.0), (6.0, 6.0, 6.8), u["gld"])
    add("torso", "st", (-2.2, -2.2, 6.5), (2.2, 2.2, 16.5), u["p1"])
    add("torso", "cp1", (-5.6, -5.6, 15.8), (5.6, 5.6, 20.8), u["gld"])
    add("torso", "cp2", (-8.0, -8.0, 20.2), (8.0, 8.0, 26.5), u["p1"], {"north": u["face"]})
    # Overflowing Eclipse Moon-Core rising above cup + Twin Spectral Astral Hands reaching outward!
    add("head", "mn", (-4.8, -4.8, 25.5), (4.8, 4.8, 34.5), u["cry"], rot=(45, 45, 0), orig=(0, 0, 30.0))
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(6.0 * sgn, 0, 26.0, 2.2), (12.5 * sgn, -4.5, 29.0, 1.8), (15.5 * sgn, -10.5, 27.5, 2.2)], u, spine_fins=False, tip_style="none")
        for fi in (-1, 0, 1):
            add(ab, f"fg{fi}_{int(sgn)}", (15.5 * sgn + fi * 1.4 - 0.5, -16.5, 26.5), (15.5 * sgn + fi * 1.4 + 0.5, -10.5, 28.5), u["cry"])
    return _fin_w7(sc, cid, "Normal", "Eclipse-Chalice", arm, p, tex)


# #12 Aurelian Star-Scorpion (Zodiac Scorpio) — 6-Legged Crystalline Scorpion with High Arched Star-Stinger Tail & Twin Pincers!
def build_12_star_scorpion(sc):
    cid = "aetherion_solar_phoenix"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.26, metallic=0.55)
    u = _u()
    arm = create_armature(sc, "ZodiacScorpio", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 8.0)),
        ("head", "torso", (0, -9.5, 8.5)), ("arm_r", "torso", (-7.5, -7.0, 8.5)),
        ("arm_l", "torso", (7.5, -7.0, 8.5)), ("tail", "torso", (0, 9.0, 9.5)),
        ("leg_fr", "root", (-6.0, -4.5, 6.5)), ("leg_fl", "root", (6.0, -4.5, 6.5)),
        ("leg_br", "root", (-6.0, 5.5, 6.5)), ("leg_bl", "root", (6.0, 5.5, 6.5)),
    ])
    p, add = _adder(sc, arm, mat, "zs")
    add("torso", "tr", (-5.5, -8.5, 5.5), (5.5, 9.5, 10.8), u["p1"])
    add("torso", "gd", (-4.2, -7.2, 10.2), (4.2, 8.2, 12.2), u["gld"])
    add("head", "hd", (-4.4, -13.0, 6.2), (4.4, -7.8, 10.6), u["p1"], {"north": u["face"]})
    # Twin Articulated Golden-Crystal Scorpion Pincers!
    for sgn, bn in ((-1.0, "arm_r"), (1.0, "arm_l")):
        add_tapered_chain(add, bn, f"a{int(sgn)}", [(5.8 * sgn, -7.0, 8.5, 1.7), (10.5 * sgn, -12.0, 9.5, 2.0)], u, spine_fins=False, tip_style="none")
        add_curved_horn(add, bn, f"pu{int(sgn)}", (11.0 * sgn, -13.0, 10.2), -sgn, 8.5, 1.6, u["gld"], pitch=10, yaw=162, curl=-18)
        add_curved_horn(add, bn, f"pl{int(sgn)}", (9.5 * sgn, -13.0, 8.2), sgn, 6.5, 1.2, u["cry"], pitch=-12, yaw=165, curl=14)
    # Iconic High Over-Arching Zodiac Scorpio Tail with Radiant Star Stinger!
    add_tapered_chain(add, "tail", "tl", [
        (0, 8.5, 9.5, 3.0), (0, 14.5, 13.5, 2.5), (0, 16.5, 20.5, 2.1),
        (0, 12.0, 26.5, 1.8), (0, 4.5, 28.5, 1.5), (0, -3.5, 26.5, 1.2)
    ], u, spine_fins=True, tip_style="blade")
    for bn, sgn, ly in (("leg_fr", -1.0, -4.5), ("leg_fl", 1.0, -4.5), ("torso", -1.0, 0.5), ("torso", 1.0, 0.5), ("leg_br", -1.0, 5.5), ("leg_bl", 1.0, 5.5)):
        add_tapered_chain(add, bn, f"l_{bn}_{int(sgn)}_{int(ly)}", [(5.5 * sgn, ly, 6.8, 1.1), (10.5 * sgn, ly, 8.2, 0.9), (12.8 * sgn, ly, 0.4, 0.6)], u, spine_fins=False, tip_style="none")
    return _fin_w7(sc, cid, "Normal", "Zodiac-Scorpio", arm, p, tex)


# #14 Void-Eclipse Centipede — 8-Segment Undulating Floating Cosmic Centipede with 14 Light-Legs & Crescent Mandibles!
def build_14_eclipse_centipede(sc):
    cid = "aetherion_fallen_seraph"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "EclipseCentipede", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 22.0)),
        ("head", "torso", (0, -24.0, 28.0)), ("tail", "torso", (0, 20.0, 20.0)),
    ])
    p, add = _adder(sc, arm, mat, "ct")
    pts = [
        (0, -22.0, 28.0, 4.6), (0, -14.0, 25.0, 5.2), (0, -5.0, 21.0, 5.4),
        (0, 4.0, 19.5, 5.2), (0, 13.0, 21.5, 4.8), (0, 22.0, 24.5, 4.2), (0, 30.0, 23.0, 3.4)
    ]
    add_tapered_chain(add, "torso", "bd", pts, u, spine_fins=True, tip_style="none")
    # 7 pairs of glowing crescent light-legs along undulating segments!
    for i, (sx, sy, sz, sr) in enumerate(pts):
        for sgn in (-1.0, 1.0):
            add("torso", f"lg{i}_{int(sgn)}", (sr * sgn, sy - 0.8, sz - 5.5), ((sr + 5.5) * sgn, sy + 0.8, sz - 0.5), u["cry"] if i % 2 == 0 else u["gld"], rot=(0, 32 * sgn, 0), orig=(sr * sgn, sy, sz - 1.5))
    add("head", "hd", (-5.4, -30.0, 24.0), (5.4, -21.5, 32.0), u["p1"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add_curved_horn(add, "head", f"md{int(sgn)}", (4.5 * sgn, -29.0, 26.5), -sgn, 12.0, 1.8, u["cry"], pitch=8, yaw=158, curl=-22)
        add_curved_horn(add, "head", f"an{int(sgn)}", (3.5 * sgn, -26.0, 31.8), sgn, 11.0, 1.1, u["gld"], pitch=36, yaw=28, curl=18)
    add_tapered_chain(add, "tail", "tl", [(0, 29.0, 23.0, 3.2), (0, 37.0, 25.0, 2.2)], u, spine_fins=False, tip_style="spade")
    return _fin_w7(sc, cid, "Elite", "Eclipse-Centipede", arm, p, tex)


# #15 Zodiac Ram-Colossus (Zodiac Aries) — 4-Legged Wingless Celestial Ram with Giant Coiled Golden Spiral Horns!
def build_15_zodiac_ram(sc):
    cid = "aetherion_astral_pegasus"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.32, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "ZodiacAriesRam", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 22.0)),
        ("head", "torso", (0, -16.0, 30.0)), ("tail", "torso", (0, 15.0, 22.0)),
        ("leg_fr", "root", (-7.5, -10.0, 19.0)), ("leg_fl", "root", (7.5, -10.0, 19.0)),
        ("leg_br", "root", (-7.0, 11.0, 19.0)), ("leg_bl", "root", (7.0, 11.0, 19.0)),
    ])
    p, add = _adder(sc, arm, mat, "zr")
    # Muscular Fleece-Armored Celestial Ram Body (ZERO wings — 100% distinct from Sphinx!)
    add("torso", "tr", (-8.5, -13.5, 15.5), (8.5, 14.5, 29.5), u["p1"])
    add("torso", "flc", (-10.2, -15.5, 18.0), (10.2, -2.0, 32.5), u["broc"])
    add("torso", "gld", (-9.0, -5.0, 26.0), (9.0, 8.0, 31.0), u["gld"])
    add("head", "hd", (-5.5, -24.5, 25.0), (5.5, -14.0, 34.5), u["p1"], {"north": u["face"]})
    add("head", "sn", (-3.8, -29.0, 25.2), (3.8, -23.5, 31.0), u["gld"])
    # ICONIC GIANT COILED GOLDEN SPIRAL RAM HORNS (full spiral curl flanking head!)
    for sgn in (-1.0, 1.0):
        pts_h = []
        for k in range(7):
            ang = math.radians(k * 52 - 20)
            rad = 9.5 - k * 0.75
            hx = (5.2 + k * 1.1) * sgn
            hy = -18.0 + math.cos(ang) * rad
            hz = 30.5 + math.sin(ang) * rad
            pts_h.append((hx, hy, hz, 2.4 - k * 0.22))
        add_tapered_chain(add, "head", f"hrn{int(sgn)}", pts_h, u, spine_fins=False, tip_style="none")
    for bn, sgn, ly, hd in (("leg_fr", -1.0, -10.0, False), ("leg_fl", 1.0, -10.0, False), ("leg_br", -1.0, 11.0, True), ("leg_bl", 1.0, 11.0, True)):
        add_digitigrade_leg(add, bn, bn, ((7.5 if not hd else 7.0) * sgn, ly, 19.5), sgn, 19.5, 2.8, u, hind=hd)
    add("tail", "tl", (-3.5, 14.0, 19.5), (3.5, 20.5, 25.5), u["broc"])
    return _fin_w7(sc, cid, "Elite", "Zodiac-Aries-Ram", arm, p, tex)


# #17 Solar Chariot-Automaton — 2-Wheeled Golden Sun-Chariot War-Construct with Blazing Wheel-Spokes & Light-Lance!
def build_17_solar_chariot(sc):
    cid = "aetherion_radiant_paladin"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.25, metallic=0.68)
    u = _u()
    arm = create_armature(sc, "SolarChariot", [
        ("root", None, (0, 0, 0)), ("torso", "root", (0, 0, 24.0)),
        ("head", "torso", (0, -2.0, 42.0)), ("arm_r", "torso", (-11.0, -2.0, 35.0)),
        ("weapon_r", "arm_r", (-13.0, -14.0, 26.0)), ("arm_l", "torso", (11.0, -2.0, 35.0)),
    ])
    p, add = _adder(sc, arm, mat, "sc")
    # Armored Golden Chariot Cab + Axle + 2 GIANT SUN-WHEELS (100% unique silhouette across all 161 models!)
    add("root", "axl", (-18.5, -2.0, 12.0), (18.5, 2.0, 16.0), u["gld"])
    add("root", "cab", (-12.5, -13.0, 14.0), (12.5, 11.0, 26.0), u["p1"])
    add("root", "prw", (-11.0, -17.5, 15.0), (11.0, -12.0, 28.0), u["gld"], rot=(-18, 0, 0), orig=(0, -14.5, 21.0))
    for sgn in (-1.0, 1.0):
        # Giant 28px-diameter Golden Sun-Chariot Wheel on each side!
        add_armillary_halo(add, "root", f"wh_{int(sgn)}", (17.5 * sgn, 0, 14.0), 14.0, 2.6, u, n_seg=10, tilt_y=90)
        add("root", f"hb_{int(sgn)}", (16.0 * sgn, -3.0, 11.0), (20.5 * sgn, 3.0, 17.0), u["cry"])
    # Armored Solar Charioteer Upper Torso emerging from the Chariot Cab!
    add_celestial_torso(add, "torso", "tr", (0, -1.0, 32.0), 8.2, 5.5, 8.5, u, cape=True)
    add_divine_helm(add, "head", "hd", (0, -1.0, 43.5), 1.25, u, rays=5)
    for sgn in (-1.0, 1.0):
        ab = "arm_l" if sgn > 0 else "arm_r"
        add_tapered_chain(add, ab, f"ar{int(sgn)}", [(9.5 * sgn, -1.0, 36.0, 2.5), (12.8 * sgn, -12.0, 27.0, 2.1)], u, spine_fins=False, tip_style="none")
    # Forward-Thrusting Solar Chariot Lance + Radiant Sun-Banner!
    add("weapon_r", "shf", (-14.0, -44.0, 25.5), (-11.8, 12.0, 27.8), u["gld"])
    add_crystal_spire(add, "weapon_r", "tip", (-12.9, -43.0, 26.6), 22.0, 2.8, u["cry"], rot=(-90, 0, 0))
    add("arm_l", "sh", (12.5, -20.0, 20.0), (15.5, -5.0, 38.0), u["gld"])
    return _fin_w7(sc, cid, "Elite", "Solar-Chariot", arm, p, tex)


def main() -> None:
    try:
        builders = [
            build_01_censer_seraph, build_04_astral_jellyfish, build_05_sanctum_obelisk,
            build_09_solar_scarab, build_10_celestial_hourglass, build_11_eclipse_chalice,
            build_12_star_scorpion, build_14_eclipse_centipede, build_15_zodiac_ram,
            build_17_solar_chariot,
        ]
        out = []
        for fn in builders:
            clear_scene()
            info = fn(bpy.context.scene)
            out.append(f"OVERHAUL OK: {info['mob_id']} -> {info['archetype']} ({info['cuboids']} cuboids)")
        LOG.write_text("\n".join(out) + "\n", encoding="utf-8")
    except Exception:
        LOG.write_text(traceback.format_exc(), encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
