"""
ASHEN REALMS: THE ETERNAL TOWER - World 05 (NOCTHARIS — Gothic Dark Fantasy)
Builds ALL 11 BRAND-NEW HYPER-ICONIC GOTHIC HORROR SILHOUETTES (0% overlap with Worlds 1-4!):
  #03 noctharis_chime_chandelier    — Cursed Floating Gothic Chandelier (6 Iron Arms, 12 Candles, Trapped Soul Cage)
  #04 noctharis_grimoire_mimic      — Chained Forbidden Grimoire-Beast (Snapping Book Jaws, Eye, Parchment Fangs)
  #06 noctharis_hourglass_phantom   — Shattered Sand-of-Souls Hourglass Revenant (Twin Spectral Scythe-Hands)
  #07 noctharis_crawling_hand       — Giant Severed Ossuary Crawling-Hand (5 Articulated Fingers, Wrist Shackle, Ring)
  #11 noctharis_grave_bell_crawler  — Walking Cracked Funeral-Bell (4 Iron Candelabra Legs, Swinging Skull Clapper)
  #13 noctharis_blood_mirror        — Haunted Gothic Arch-Mirror Phantom (Spectral Claws Reaching Through Glass!)
  #14 noctharis_pendulum_wraith     — Living Clocktower Pendulum-Judge (Clockface Torso, Guillotine Pendulum, Gears)
  #15 noctharis_iron_maiden         — Walking Spiked Iron-Maiden Sarcophagus (Ajar Spiked Doors, Soul Chains)
  #16 noctharis_hearse_wraith       — Blazing Cursed Hearse Bonewheel (Giant Spoked Iron Wheel + Flaming Skulls!)
  #20 noctharis_belfry_leviathan    — Belfagor, The Walking Cathedral Belfry-Tower (V10 Mini Boss · 5.8 blk!)
  #21 noctharis_iron_ophanim        — Vespera, The Iron-Rose Ophanim (V10 Mini Boss · 5.7 blk · 3 Interlocking Rings!)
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
from build_noctharis_bosses_v10 import _scaled_adder, _scaled_arm  # noqa: E402


# #03 Cursed Hanging Chandelier-Wraith (Normal · Floating Wrought-Iron Chandelier w/ 6 Arms & 12 Candles!)
def build_03_chime_chandelier(sc):
    cid = "noctharis_chime_chandelier"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.40, metallic=0.62)
    u = _u()
    arm = create_armature(sc, "ChimeChandelierV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 20.0)), ("head", "body", (0, 0, 26.0)),
        ("wing_l", "body", (10.0, 0, 20.0)), ("wing_r", "body", (-10.0, 0, 20.0)),
        ("tail", "body", (0, 0, 10.0)), ("leg_l", "body", (5.0, 0, 14.0)), ("leg_r", "body", (-5.0, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "cc")
    # Central Wrought-Iron Spire + Trapped Cyan Soul-Cage + Dangling Chains!
    add("body", "sp_t", (-1.4, -1.4, 24.0), (1.4, 1.4, 38.0), u["met"])
    add("head", "crn", (-3.8, -3.8, 35.0), (3.8, 3.8, 39.2), u["gld"])
    add("body", "cage_t", (-4.8, -4.8, 22.8), (4.8, 4.8, 24.8), u["met"])
    add("body", "cage_b", (-4.4, -4.4, 12.6), (4.4, 4.4, 14.6), u["met"])
    add("body", "soul", (-2.8, -2.8, 14.8), (2.8, 2.8, 22.4), u["cry"], {"north": u["face"]}, rot=(0, 0, 45), orig=(0, 0, 18.6))
    for cx in (-4.0, 4.0):
        for cy in (-4.0, 4.0):
            add("body", f"cb_{int(cx)}_{int(cy)}", (cx - 0.5, cy - 0.5, 14.2), (cx + 0.5, cy + 0.5, 23.2), u["dk"])
    # 6 Radial Wrought-Iron Chandelier Arms with Glowing Melting Wax Candles!
    for i in range(6):
        ang = i * 60
        r = math.radians(ang)
        bnm = "wing_l" if math.cos(r) >= 0 else "wing_r"
        ax, ay = math.cos(r) * 12.0, math.sin(r) * 12.0
        add(bnm, f"arm_{i}", (ax * 0.45 - 1.0, ay * 0.45 - 1.0, 17.6), (ax * 0.45 + 1.0, ay * 0.45 + 1.0, 20.0), u["met"], rot=(0, ang, 0), orig=(ax * 0.45, ay * 0.45, 18.8))
        add(bnm, f"arm2_{i}", (ax - 1.4, ay - 1.4, 18.0), (ax + 1.4, ay + 1.4, 20.4), u["gld"])
        add(bnm, f"cnd_{i}", (ax - 0.9, ay - 0.9, 20.2), (ax + 0.9, ay + 0.9, 26.0), u["ant"])
        add(bnm, f"flm_{i}", (ax - 1.0, ay - 1.0, 25.8), (ax + 1.0, ay + 1.0, 28.8), u["cry"] if i % 2 == 0 else u["cap"])
        add(bnm, f"drp_{i}", (ax * 0.85 - 0.5, ay * 0.85 - 0.5, 11.4), (ax * 0.85 + 0.5, ay * 0.85 + 0.5, 18.2), u["met"])
    add("tail", "fnl", (-1.4, -1.4, 5.4), (1.4, 1.4, 13.0), u["gld"])
    add("tail", "fnb", (-2.6, -2.6, 3.6), (2.6, 2.6, 6.8), u["cry"], rot=(0, 0, 45), orig=(0, 0, 5.2))
    return _fin(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex)


# #04 Chained Forbidden Grimoire-Beast (Normal · Floating Snapping Leather Book w/ Eye, Chains & Parchment Fangs!)
def build_04_grimoire_mimic(sc):
    cid = "noctharis_grimoire_mimic"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "GrimoireMimicV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 16.0)), ("head", "body", (0, -2.0, 20.0)),
        ("wing_l", "body", (4.0, 0, 16.0)), ("wing_r", "body", (-4.0, 0, 16.0)),
        ("tail", "body", (0, 6.0, 14.0)), ("leg_l", "body", (4.0, 0, 10.0)), ("leg_r", "body", (-4.0, 0, 10.0)),
    ])
    p, add = _adder(sc, arm, mat, "gm")
    # Heavy Ornate Spine + Glowing All-Seeing Violet Eye + Flapping Leather Book-Covers as Wings/Jaws!
    add("body", "spn", (-3.4, -7.2, 12.6), (3.4, 7.6, 17.4), u["p1"], {"north": u["gld"]})
    add("head", "eye", (-3.2, -3.2, 16.4), (3.2, 3.2, 22.8), u["cry"], {"north": u["face"]}, rot=(0, 0, 45), orig=(0, 0, 19.6))
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        # Thick Ornate Leather Book Covers flapping open at 32 deg + Brass Corner Clasps + Parchment Pages & Fangs!
        add(bnm, f"cv_{bnm}", (2.6 * sgn, -8.8, 13.6), (17.6 * sgn, 8.8, 15.6), u["p1"], {"up": u["broc"]}, rot=(0, 0, 32 * sgn), orig=(3.0 * sgn, 0, 14.6))
        add(bnm, f"pg1_{bnm}", (3.0 * sgn, -7.8, 15.4), (16.4 * sgn, 7.8, 18.2), u["p2"], rot=(0, 0, 36 * sgn), orig=(3.0 * sgn, 0, 15.4))
        add(bnm, f"pg2_{bnm}", (3.0 * sgn, -7.4, 17.6), (15.4 * sgn, 7.4, 19.4), u["ant"], rot=(0, 0, 44 * sgn), orig=(3.0 * sgn, 0, 16.2))
        add(bnm, f"cl1_{bnm}", (15.0 * sgn, -9.2, 13.2), (18.2 * sgn, -5.8, 16.2), u["gld"], rot=(0, 0, 32 * sgn), orig=(3.0 * sgn, 0, 14.6))
        add(bnm, f"cl2_{bnm}", (15.0 * sgn, 5.8, 13.2), (18.2 * sgn, 9.2, 16.2), u["gld"], rot=(0, 0, 32 * sgn), orig=(3.0 * sgn, 0, 14.6))
        # Row of Snapping Bone-Fangs along the Front Book Edge!
        for fi, fx in enumerate((6.0, 9.6, 13.2)):
            add(bnm, f"fg{fi}_{bnm}", (fx * sgn - 0.8, -9.8, 16.6 + fi * 1.6), (fx * sgn + 0.8, -7.6, 20.0 + fi * 1.6), u["ant"])
        # Dangling Broken Iron Binding Chains underneath!
        for ci in range(3):
            add("leg_l" if sgn > 0 else "leg_r", f"ch{ci}_{int(sgn)}", (6.2 * sgn - 0.7, -2.0 + ci * 3.0, 6.2 - ci * 1.2), (6.2 * sgn + 0.7, -0.6 + ci * 3.0, 12.8 - ci * 0.8), u["met"])
    add("tail", "bm", (-1.8, 6.6, 7.2), (1.8, 12.6, 14.2), u["broc"], rot=(28, 0, 0), orig=(0, 7.4, 13.6))
    return _fin(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex)


# #06 Shattered Hourglass-Revenant (Normal · Floating Cracked Soul-Sand Hourglass w/ Twin Spectral Scythe-Hands!)
def build_06_hourglass_phantom(sc):
    cid = "noctharis_hourglass_phantom"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.52)
    u = _u()
    arm = create_armature(sc, "HourglassPhantomV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 12.0)), ("torso", "pelvis", (0, 0, 22.0)),
        ("head", "torso", (0, 0, 34.0)), ("arm_r", "torso", (-9.5, 0, 26.0)),
        ("weapon_r", "arm_r", (-11.0, -6.0, 22.0)), ("arm_l", "torso", (9.5, 0, 26.0)),
        ("leg_r", "pelvis", (-4.0, 0, 8.0)), ("leg_l", "pelvis", (4.0, 0, 8.0)),
    ])
    p, add = _adder(sc, arm, mat, "hp")
    # Ornate Gothic Iron Top & Bottom Plates + 4 Curved Iron Pillars + Tapered Glass Bulbs + Pouring Cyan Soul-Sand!
    add("pelvis", "bt_p", (-7.6, -7.6, 8.0), (7.6, 7.6, 10.6), u["met"], {"up": u["gld"]})
    add("pelvis", "bt_s", (-2.2, -2.2, 3.0), (2.2, 2.2, 8.4), u["gld"])
    add("head", "tp_p", (-7.6, -7.6, 33.4), (7.6, 7.6, 36.0), u["met"], {"down": u["gld"]})
    add("head", "tp_c", (-3.2, -3.2, 35.8), (3.2, 3.2, 41.6), u["gld"], rot=(0, 0, 45), orig=(0, 0, 38.6))
    for cx in (-6.4, 6.4):
        for cy in (-6.4, 6.4):
            add("torso", f"pl_{int(cx)}_{int(cy)}", (cx - 0.9, cy - 0.9, 10.4), (cx + 0.9, cy + 0.9, 33.6), u["met"])
    # Lower & Upper Hourglass Soul-Bulbs + Dripping Spectral Sand Stream!
    add("torso", "b_lo", (-5.4, -5.4, 10.6), (5.4, 5.4, 19.6), u["p2"])
    add("torso", "s_lo", (-4.4, -4.4, 10.8), (4.4, 4.4, 16.4), u["cry"])
    add("torso", "neck", (-2.0, -2.0, 19.2), (2.0, 2.0, 24.8), u["cry"])
    add("torso", "b_hi", (-5.4, -5.4, 24.4), (5.4, 5.4, 33.4), u["p2"], {"north": u["face"]})
    add("torso", "s_hi", (-4.2, -4.2, 24.8), (4.2, 4.2, 30.2), u["cry"])
    # Twin Detached Spectral Claw-Hands wielding Crescent Time-Blades!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 11.2 * sgn
        add(bnm, f"hd_{bnm}", (ax - 1.8, -6.4, 21.0), (ax + 1.8, 0.2, 25.0), u["ant"], rot=(14, 18 * sgn, 0), orig=(ax, -2.0, 23.0))
        add(bnm, f"bl_{bnm}", (ax + 1.0 * sgn - 0.8, -14.6, 19.4), (ax + 1.0 * sgn + 0.8, -4.2, 24.6), u["cry"], rot=(24, 12 * sgn, 0), orig=(ax + 1.0 * sgn, -5.0, 22.0))
        add(bnm, f"sh_{bnm}", (ax - 1.2, -1.6, 15.6), (ax + 1.2, 2.2, 23.4), u["broc"])
    return _fin(sc, cid, "Normal", "HUMANOID_MOB", arm, p, tex)


# #07 Giant Severed Ossuary Crawling-Hand (Normal · 5 Articulated Walking Fingers, Iron Wrist-Shackle & Cursed Ring!)
def build_07_crawling_hand(sc):
    cid = "noctharis_crawling_hand"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.58, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "CrawlingHandV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.0, 10.0)), ("chest", "body", (0, -4.0, 10.5)),
        ("neck", "chest", (0, -7.0, 11.0)), ("head", "neck", (0, -8.0, 12.0)), ("jaw", "head", (0, -10.0, 9.0)),
        ("leg_fl", "chest", (5.0, -7.0, 10.0)), ("leg_fr", "chest", (-5.0, -7.0, 10.0)),
        ("leg_bl", "body", (5.0, 2.0, 10.0)), ("leg_br", "body", (-5.0, 2.0, 10.0)),
        ("tail_base", "body", (0, 8.0, 11.5)), ("tail_tip", "tail_base", (0, 13.0, 13.0)),
    ])
    p, add = _adder(sc, arm, mat, "ch")
    # Arched Stitched-Flesh & Bone Palm + Exposed Severed Wrist Stump + Heavy Rusted Iron Shackle!
    add("body", "plm", (-6.2, -5.4, 8.2), (6.2, 5.6, 13.4), u["p1"], {"up": u["p1"]})
    add("body", "knk", (-6.8, -6.8, 9.0), (6.8, -3.4, 14.0), u["ant"])
    add("head", "eye", (-2.6, -2.6, 12.6), (2.6, 2.6, 15.8), u["cry"], {"up": u["face"]}, rot=(0, 0, 45), orig=(0, 0, 14.2))
    add("tail_base", "wrs", (-4.4, 5.2, 9.2), (4.4, 11.6, 14.6), u["broc"], rot=(16, 0, 0), orig=(0, 8.0, 11.8))
    add("tail_base", "shk", (-5.4, 6.2, 8.4), (5.4, 9.4, 15.6), u["met"], rot=(16, 0, 0), orig=(0, 8.0, 11.8))
    add("tail_tip", "bn1", (-2.2, 10.6, 10.4), (-0.4, 16.4, 13.6), u["ant"], rot=(16, 0, 0), orig=(0, 11.0, 12.0))
    add("tail_tip", "bn2", (0.4, 10.6, 10.4), (2.2, 16.4, 13.6), u["ant"], rot=(16, 0, 0), orig=(0, 11.0, 12.0))
    # 5 TALL ARTICULATED SPIDERY WALKING FINGERS (4 Forward/Side + 1 Opposable Thumb) + Glowing Cursed Ring!
    fingers = [
        ("leg_fr", -5.8, -6.4, -26, 12.0, False),
        ("leg_fr", -2.0, -6.8, -8,  13.6, False),
        ("leg_fl",  2.0, -6.8,  8,  14.2, True),   # Ring finger with glowing cursed violet ring!
        ("leg_fl",  5.8, -6.4,  26, 11.6, False),
    ]
    for fi, (bnm, fx, fy, yaw, flen, has_ring) in enumerate(fingers):
        add(bnm, f"f1_{fi}", (fx - 1.2, fy - flen * 0.65, 9.6), (fx + 1.2, fy + 1.0, 12.4), u["p1"], rot=(-28, yaw, 0), orig=(fx, fy, 11.0))
        add(bnm, f"f2_{fi}", (fx - 1.0, fy - flen, 0.0), (fx + 1.0, fy - flen * 0.55, 11.4), u["ant"], rot=(14, yaw, 0), orig=(fx, fy - flen * 0.65, 10.6))
        add(bnm, f"nl_{fi}", (fx - 0.8, fy - flen - 2.6, 0.0), (fx + 0.8, fy - flen + 0.4, 1.8), u["dk"])
        if has_ring:
            add(bnm, "ring", (fx - 1.6, fy - 4.4, 9.2), (fx + 1.6, fy - 1.8, 12.8), u["gld"])
            add(bnm, "gem",  (fx - 1.2, fy - 3.8, 12.4), (fx + 1.2, fy - 2.2, 14.8), u["cry"])
    # Opposable Thumb on the Right Side!
    add("leg_bl", "th1", (5.8, -1.0, 8.2), (12.6, 2.2, 11.2), u["p1"], rot=(0, 18, 22), orig=(6.0, 0.6, 9.8))
    add("leg_bl", "th2", (11.2, -1.2, 0.0), (13.8, 1.8, 10.6), u["ant"], rot=(0, 18, -14), orig=(12.4, 0.4, 9.8))
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #11 Walking Cracked Funeral-Bell (Normal · 4 Iron Candelabra Legs, Cracked Bell Body & Swinging Skull Clapper!)
def build_11_grave_bell_crawler(sc):
    cid = "noctharis_grave_bell_crawler"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.66)
    u = _u()
    arm = create_armature(sc, "GraveBellCrawlerV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 14.0)), ("chest", "body", (0, 0, 20.0)),
        ("neck", "chest", (0, 0, 26.0)), ("head", "neck", (0, 0, 28.0)), ("jaw", "head", (0, 0, 8.0)),
        ("leg_fl", "body", (7.0, -7.0, 10.0)), ("leg_fr", "body", (-7.0, -7.0, 10.0)),
        ("leg_bl", "body", (7.0, 7.0, 10.0)), ("leg_br", "body", (-7.0, 7.0, 10.0)),
        ("tail_base", "body", (0, 0, 10.0)), ("tail_tip", "tail_base", (0, 0, 5.0)),
    ])
    p, add = _adder(sc, arm, mat, "gb")
    # Tiered Flared Gothic Iron Bell Dome + Cracked Glowing Slit + Top Bell-Yoke + Swinging Glowing Skull Clapper!
    add("body", "rim", (-8.8, -8.8, 9.0), (8.8, 8.8, 13.6), u["p1"], {"north": u["gld"]})
    add("chest", "mid", (-7.2, -7.2, 13.2), (7.2, 7.2, 22.6), u["p1"], {"north": u["face"]})
    add("chest", "top", (-5.2, -5.2, 22.2), (5.2, 5.2, 27.0), u["p2"])
    add("head", "yoke", (-7.6, -2.0, 26.8), (7.6, 2.0, 30.2), u["met"])
    add("head", "rng", (-2.4, -1.2, 29.8), (2.4, 1.2, 34.8), u["gld"])
    add("jaw", "clp_s", (-0.8, -0.8, 5.4), (0.8, 0.8, 12.0), u["met"])
    add("jaw", "clp_sk", (-2.8, -2.8, 2.4), (2.8, 2.8, 7.6), u["ant"], {"north": u["cry"]})
    # 4 Crooked Wrought-Iron Candelabra Legs with Glowing Cyan Candles on the Knees!
    for sgnx, sgny, bnm in ((1, -1, "leg_fl"), (-1, -1, "leg_fr"), (1, 1, "leg_bl"), (-1, 1, "leg_br")):
        lx, ly = 7.4 * sgnx, 7.4 * sgny
        add(bnm, f"u_{bnm}", (lx - 1.4, ly - 1.4, 9.0), (lx + 3.6 * sgnx, ly + 3.6 * sgny, 12.2), u["met"])
        add(bnm, f"l_{bnm}", (lx + 2.2 * sgnx - 1.2, ly + 2.2 * sgny - 1.2, 0.0), (lx + 2.2 * sgnx + 1.2, ly + 2.2 * sgny + 1.2, 11.4), u["dk"])
        add(bnm, f"cd_{bnm}", (lx + 2.2 * sgnx - 0.7, ly + 2.2 * sgny - 0.7, 11.2), (lx + 2.2 * sgnx + 0.7, ly + 2.2 * sgny + 0.7, 15.4), u["ant"])
        add(bnm, f"fl_{bnm}", (lx + 2.2 * sgnx - 0.8, ly + 2.2 * sgny - 0.8, 15.2), (lx + 2.2 * sgnx + 0.8, ly + 2.2 * sgny + 0.8, 17.6), u["cry"])
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #13 Haunted Gothic Arch-Mirror Phantom (Elite · ~3.4 blk · Standing Ornate Mirror w/ Spectral Figure Reaching Out!)
def build_13_blood_mirror(sc):
    cid = "noctharis_blood_mirror"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.28, metallic=0.64)
    u = _u()
    arm = create_armature(sc, "BloodMirrorV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 12.0)), ("torso", "pelvis", (0, 0, 26.0)),
        ("core_crystal", "torso", (0, -3.0, 28.0)), ("head", "torso", (0, -6.0, 34.0)),
        ("arm_r", "torso", (-8.5, -4.0, 28.0)), ("arm_l", "torso", (8.5, -4.0, 28.0)),
        ("leg_r", "pelvis", (-7.5, 0, 6.0)), ("leg_l", "pelvis", (7.5, 0, 6.0)),
    ])
    p, add = _adder(sc, arm, mat, "bm")
    # Ornate Standing Gothic Iron Arch-Mirror Frame + Glowing Shattered Glass + Spectral Torso & Claws Emerging!
    add("pelvis", "base", (-11.0, -4.0, 2.0), (11.0, 4.0, 6.4), u["p1"])
    add("torso", "gls", (-8.4, -1.6, 6.4), (8.4, 2.0, 42.0), u["p2"], {"north": u["cry"]})
    add("torso", "fr_l", (-11.2, -3.2, 6.0), (-8.0, 3.2, 43.0), u["met"])
    add("torso", "fr_r", (8.0, -3.2, 6.0), (11.2, 3.2, 43.0), u["met"])
    add("torso", "fr_t1", (-10.4, -3.4, 41.6), (10.4, 3.4, 45.2), u["gld"])
    add("torso", "fr_t2", (-6.8, -3.2, 44.8), (6.8, 3.2, 49.4), u["met"])
    add("torso", "fr_sp", (-2.0, -2.2, 49.0), (2.0, 2.2, 56.0), u["gld"])
    for sgn in (-1.0, 1.0):
        add("torso", f"rs_{int(sgn)}", (10.8 * sgn - 1.8, -3.8, 38.0), (10.8 * sgn + 1.8, 0.2, 42.4), u["cap"], rot=(0, 0, 45), orig=(10.8 * sgn, -1.8, 40.2))
        add("leg_l" if sgn > 0 else "leg_r", f"ft_{int(sgn)}", (9.0 * sgn - 2.4, -5.6, 0.0), (9.0 * sgn + 2.4, 5.6, 3.4), u["gld"])
    # Haunted Spectral Phantom Bust & Long Clawed Arms Reaching OUT through the Shattered Glass!
    add("core_crystal", "ph_tr", (-5.4, -7.2, 21.0), (5.4, -0.8, 34.4), u["cry"])
    add("head", "ph_hd", (-4.0, -10.8, 31.6), (4.0, -3.6, 39.6), u["ant"], {"north": u["face"]})
    add("head", "ph_cr", (-3.2, -10.0, 39.2), (3.2, -4.4, 44.4), u["cap"])
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 7.4 * sgn
        add(bnm, f"a1_{bnm}", (ax - 1.8, -14.8, 25.0), (ax + 1.8, -1.6, 29.4), u["cry"], rot=(8, 12 * sgn, 0), orig=(ax, -2.0, 27.2))
        for cl, dx in enumerate((-0.9, 0.0, 0.9)):
            add(bnm, f"cl{cl}_{bnm}", (ax + dx - 0.3, -19.8, 24.4), (ax + dx + 0.3, -14.2, 27.2), u["cap"])
    return _fin(sc, cid, "Elite", "HEAVY_CONSTRUCT", arm, p, tex)


# #14 Living Clocktower Pendulum-Judge (Elite · ~3.6 blk · Giant Clockface Torso, Guillotine Pendulum & Iron Gear-Wings!)
def build_14_pendulum_wraith(sc):
    cid = "noctharis_pendulum_wraith"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.66)
    u = _u()
    arm = create_armature(sc, "PendulumWraithV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, 0, 28.0)),
        ("core_crystal", "torso", (0, -5.0, 30.0)), ("head", "torso", (0, 0, 44.0)),
        ("arm_r", "torso", (-12.0, 0, 30.0)), ("arm_l", "torso", (12.0, 0, 30.0)),
        ("leg_r", "pelvis", (-5.0, 0, 10.0)), ("leg_l", "pelvis", (5.0, 0, 10.0)),
    ])
    p, add = _adder(sc, arm, mat, "pw")
    # Giant Octagonal Gothic Clockface Torso + Glowing Cyan Clock-Hands + Swinging Crescent Guillotine Pendulum!
    add("torso", "cf1", (-10.4, -3.6, 20.0), (10.4, 3.6, 40.8), u["p2"], {"north": u["face"]})
    add("torso", "cf2", (-10.4, -3.2, 20.0), (10.4, 3.2, 40.8), u["met"], rot=(0, 0, 45), orig=(0, 0, 30.4))
    add("core_crystal", "h_hr", (-1.0, -5.2, 30.0), (1.0, -3.6, 39.0), u["cry"], rot=(0, 0, 28), orig=(0, -4.4, 30.4))
    add("core_crystal", "h_mn", (-0.8, -5.4, 30.0), (0.8, -3.8, 41.6), u["gld"], rot=(0, 0, -52), orig=(0, -4.6, 30.4))
    add("head", "spire", (-3.8, -3.8, 41.0), (3.8, 3.8, 54.0), u["met"])
    add("head", "fin", (-1.4, -1.4, 53.6), (1.4, 1.4, 60.0), u["gld"])
    # Swinging Giant Crescent Guillotine Pendulum below the Clockface!
    add("pelvis", "pd_r", (-1.1, -1.1, 5.0), (1.1, 1.1, 21.0), u["gld"])
    add("pelvis", "pd_b", (-9.4, -1.4, 2.0), (9.4, 1.4, 9.6), u["met"], {"north": u["cry"]})
    add("pelvis", "pd_e", (-11.0, -0.9, 1.0), (11.0, 0.9, 4.4), u["cry"])
    # Twin Spinning Iron Gear-Wings + Clock-Hand Scythe Arms!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 13.5 * sgn
        add(bnm, f"g1_{bnm}", (ax - 4.4, 1.6, 26.0), (ax + 4.4, 3.6, 34.8), u["gld"], rot=(0, 0, 22), orig=(ax, 2.6, 30.4))
        add(bnm, f"g2_{bnm}", (ax - 4.4, 1.6, 26.0), (ax + 4.4, 3.6, 34.8), u["met"], rot=(0, 0, 67), orig=(ax, 2.6, 30.4))
        add(bnm, f"ar_{bnm}", (ax - 1.6, -12.0, 27.6), (ax + 1.6, 0.0, 31.2), u["cry"], rot=(0, 14 * sgn, 0), orig=(ax, -2.0, 29.4))
    return _fin(sc, cid, "Elite", "HEAVY_CONSTRUCT", arm, p, tex)


# #15 Walking Spiked Iron-Maiden Sarcophagus (Elite · ~3.6 blk · Ajar Spiked Iron Doors, Soul-Chains & Wrecking Censers!)
def build_15_iron_maiden(sc):
    cid = "noctharis_iron_maiden"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.44, metallic=0.68)
    u = _u()
    arm = create_armature(sc, "IronMaidenV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, 0, 26.0)),
        ("core_crystal", "torso", (0, -5.0, 26.0)), ("head", "torso", (0, 0, 42.0)),
        ("arm_r", "torso", (-11.5, 0, 34.0)), ("arm_l", "torso", (11.5, 0, 34.0)),
        ("leg_r", "pelvis", (-5.4, 0, 14.0)), ("leg_l", "pelvis", (5.4, 0, 14.0)),
    ])
    p, add = _adder(sc, arm, mat, "im")
    # Tapered Iron-Maiden Body + Glowing Spectral-Green Interior + Twin Ajar Spiked Iron Doors!
    add("pelvis", "im_b", (-7.6, -5.0, 12.6), (7.6, 5.4, 20.0), u["p1"])
    add("torso", "im_t", (-9.4, -4.6, 19.6), (9.4, 6.0, 41.0), u["p1"])
    add("core_crystal", "soul", (-5.8, -5.6, 15.0), (5.8, -2.0, 39.0), u["cry"])
    # Hinged Spiked Iron Doors swung open 34 deg outward on each side!
    for sgn in (-1.0, 1.0):
        add("torso", f"dr_{int(sgn)}", (0.6 * sgn, -6.2, 14.6), (9.6 * sgn, -4.2, 40.4), u["met"], rot=(0, -34 * sgn, 0), orig=(9.4 * sgn, -5.2, 27.5))
        for si, sz in enumerate((18.0, 24.0, 30.0, 36.0)):
            add("torso", f"sp_{int(sgn)}_{si}", (3.4 * sgn, -7.8, sz), (5.0 * sgn, -4.4, sz + 1.6), u["ant"], rot=(0, -34 * sgn, 0), orig=(9.4 * sgn, -5.2, 27.5))
    # Iron-Maiden Crowned Metal Face-Mask Hood!
    add("head", "hd", (-5.4, -5.8, 40.6), (5.4, 5.4, 51.4), u["p2"], {"north": u["face"]})
    add("head", "cr", (-6.2, -6.0, 49.4), (6.2, 5.8, 54.0), u["gld"])
    # Heavy Chain-Wrecking Arms + Stomping Iron Trestle Legs
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 12.0 * sgn
        add(bnm, f"sh_{bnm}", (ax - 3.0, -3.6, 31.0), (ax + 3.0, 3.6, 37.6), u["met"])
        add(bnm, f"ch_{bnm}", (ax - 1.2, -2.2, 16.0), (ax + 1.2, 1.4, 32.0), u["dk"])
        add(bnm, f"fl_{bnm}", (ax - 3.6, -4.2, 9.4), (ax + 3.6, 3.0, 16.6), u["met"], {"north": u["cry"]}, rot=(0, 0, 45), orig=(ax, -0.6, 13.0))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 5.4 * sgn
        add(bnm, f"l_{bnm}", (lx - 2.8, -3.2, 0.0), (lx + 2.8, 3.2, 13.4), u["met"])
        add(bnm, f"ft_{bnm}", (lx - 3.2, -5.0, 0.0), (lx + 3.2, 3.4, 2.8), u["dk"])
    return _fin(sc, cid, "Elite", "HEAVY_CONSTRUCT", arm, p, tex)


# #16 Blazing Cursed Hearse Bonewheel (Elite · ~3.2 blk · Giant Spoked Iron Carriage Wheel + Flaming Skulls!)
def build_16_hearse_wraith(sc):
    cid = "noctharis_hearse_wraith"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.40, metallic=0.60)
    u = _u()
    arm = create_armature(sc, "HearseWheelV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 22.0)), ("torso", "pelvis", (0, 0, 22.0)),
        ("core_crystal", "torso", (0, 0, 22.0)), ("head", "torso", (0, -6.0, 24.0)),
        ("arm_r", "torso", (-10.0, 0, 22.0)), ("arm_l", "torso", (10.0, 0, 22.0)),
        ("leg_r", "pelvis", (-6.0, 0, 12.0)), ("leg_l", "pelvis", (6.0, 0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "hw")
    # Giant Upright 12-Segment Spoked Gothic Iron Hearse-Wheel (diameter ~3.0 blocks!)
    R = 19.0
    for i in range(12):
        ang = i * 30
        r = math.radians(ang)
        wy, wz = math.sin(r) * R, 22.0 + math.cos(r) * R
        add("torso", f"rm_{i}", (-2.8, wy - 5.6, wz - 2.2), (2.8, wy + 5.6, wz + 2.2), u["p1"] if i % 2 == 0 else u["met"], rot=(ang, 0, 0), orig=(0, wy, wz))
        if i % 2 == 0:
            sy, sz = math.sin(r) * (R * 0.5), 22.0 + math.cos(r) * (R * 0.5)
            add("torso", f"sp_{i}", (-1.4, sy - 1.4, sz - 9.0), (1.4, sy + 1.4, sz + 9.0), u["ant"], rot=(ang, 0, 0), orig=(0, sy, sz))
            fy, fz = math.sin(r) * (R + 3.0), 22.0 + math.cos(r) * (R + 3.0)
            add("torso", f"fl_{i}", (-1.8, fy - 1.8, fz - 1.8), (1.8, fy + 1.8, fz + 1.8), u["cry"], rot=(ang, 0, 45), orig=(0, fy, fz))
    # Central Axle Hub with Trapped Screaming Skull & Twin Spectral Lantern-Arms on Both Sides!
    add("core_crystal", "hub", (-6.8, -5.0, 17.0), (6.8, 5.0, 27.0), u["met"])
    add("head", "sk", (-4.2, -9.8, 17.6), (4.2, -2.0, 26.2), u["ant"], {"north": u["face"]})
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 9.2 * sgn
        add(bnm, f"a_{bnm}", (ax - 2.0, -10.8, 20.0), (ax + 2.0, 2.0, 24.4), u["ant"], rot=(0, 14 * sgn, 0), orig=(ax, 0, 22.2))
        add(bnm, f"bl_{bnm}", (ax - 1.2, -17.6, 19.6), (ax + 1.2, -9.4, 24.8), u["cry"])
    return _fin(sc, cid, "Elite", "HEAVY_CONSTRUCT", arm, p, tex)


# ==============================================================================
# #20 Belfagor, The Walking Cathedral Belfry (V10 Mini Boss · ~5.8 blocks · Animated Gothic Stone Bell-Tower!)
# ==============================================================================
def build_20_belfry_leviathan(sc):
    cid = "noctharis_belfry_leviathan"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.64, metallic=0.40)
    u = _u()
    S = 1.48
    arm = _scaled_arm(sc, "BelfryLeviathanV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 14.0)), ("torso", "pelvis", (0, 0, 32.0)),
        ("core_crystal", "torso", (0, 0, 32.0)), ("head", "torso", (0, 0, 52.0)),
        ("arm_r", "torso", (-14.0, 0, 34.0)), ("arm_l", "torso", (14.0, 0, 34.0)),
        ("leg_r", "pelvis", (-10.0, 0, 14.0)), ("leg_l", "pelvis", (10.0, 0, 14.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "bf10", S)

    # 4 Towering Flying-Buttress Stone Legs + Open Arched Stone Belfry Chamber + GIANT GLOWING FUNERAL BELL INSIDE!
    for sgnx in (-1.0, 1.0):
        lbn = "leg_l" if sgnx > 0 else "leg_r"
        for sgny in (-1.0, 1.0):
            lx, ly = 10.6 * sgnx, 9.6 * sgny
            add(lbn, f"lg_{int(sgnx)}_{int(sgny)}", (lx - 3.4, ly - 3.4, 0.0), (lx + 3.4, ly + 3.4, 18.0), u["p1"])
            add(lbn, f"bt_{int(sgnx)}_{int(sgny)}", (lx - 2.6, ly - 2.6, 14.0), (lx + 2.6, ly + 2.6, 46.0), u["p2"])
            add(lbn, f"fn_{int(sgnx)}_{int(sgny)}", (lx - 1.6, ly - 1.6, 45.0), (lx + 1.6, ly + 1.6, 56.0), u["gld"])
    add("pelvis", "flr", (-12.4, -11.4, 14.0), (12.4, 11.4, 19.6), u["p1"], {"north": u["gld"]})
    add("torso", "arch_t", (-13.6, -12.6, 44.0), (13.6, 12.6, 49.6), u["p1"])
    # Giant Glowing Cursed Funeral Bell Suspended Inside the Open Stone Arch!
    add("core_crystal", "bl_r", (-7.6, -7.6, 22.0), (7.6, 7.6, 27.6), u["met"], {"north": u["cry"]})
    add("core_crystal", "bl_m", (-6.2, -6.2, 27.0), (6.2, 6.2, 37.0), u["p2"], {"north": u["face"]})
    add("core_crystal", "bl_t", (-4.4, -4.4, 36.6), (4.4, 4.4, 43.0), u["gld"])
    add("core_crystal", "clp", (-2.6, -2.6, 17.4), (2.6, 2.6, 23.4), u["cry"], rot=(0, 0, 45), orig=(0, 0, 20.4))
    # Towering Stepped Gothic Cathedral Roof Spire + Iron Cross Finial!
    add("head", "rf1", (-11.0, -10.0, 49.0), (11.0, 10.0, 55.0), u["dk"])
    add("head", "rf2", (-7.8, -7.0, 54.6), (7.8, 7.0, 61.0), u["p1"])
    add("head", "rf3", (-4.2, -4.0, 60.6), (4.2, 4.0, 68.0), u["met"])
    add("head", "crs_v", (-1.0, -1.0, 67.6), (1.0, 1.0, 76.0), u["gld"])
    add("head", "crs_h", (-3.8, -1.0, 71.0), (3.8, 1.0, 73.0), u["gld"])
    # Twin Hanging Iron Wrecking-Chains on Left & Right Sides!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 15.6 * sgn
        add(bnm, f"ch_{bnm}", (ax - 1.4, -1.4, 18.0), (ax + 1.4, 1.4, 45.0), u["met"])
        add(bnm, f"cn_{bnm}", (ax - 4.0, -4.0, 10.0), (ax + 4.0, 4.0, 19.0), u["cry"], rot=(0, 0, 45), orig=(ax, 0, 14.5))
    return _fin(sc, cid, "Mini Boss", "HEAVY_CONSTRUCT", arm, p, tex)


# ==============================================================================
# #21 Vespera, The Iron-Rose Ophanim (V10 Mini Boss · ~5.7 blocks · 3 Interlocking Thorny Iron Rings & 12 Eyes!)
# ==============================================================================
def build_21_iron_ophanim(sc):
    cid = "noctharis_iron_ophanim"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.62)
    u = _u()
    S = 1.48
    arm = _scaled_arm(sc, "IronOphanimV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 32.0)), ("torso", "pelvis", (0, 0, 32.0)),
        ("core_crystal", "torso", (0, 0, 32.0)), ("head", "torso", (0, 0, 32.0)),
        ("arm_r", "torso", (-18.0, 0, 32.0)), ("arm_l", "torso", (18.0, 0, 32.0)),
        ("leg_r", "pelvis", (-10.0, 0, 14.0)), ("leg_l", "pelvis", (10.0, 0, 14.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "io10", S)

    # Central Trapped Weeping Silver-Masked Maiden Core + Crimson Heart!
    add("head", "core", (-5.4, -5.4, 25.0), (5.4, 5.4, 39.0), u["ant"], {"north": u["face"]})
    add("core_crystal", "hrt", (-3.2, -7.2, 27.6), (3.2, -3.6, 35.6), u["cry"], rot=(0, 0, 45), orig=(0, -5.4, 31.6))
    add("head", "crn", (-6.2, -6.2, 38.4), (6.2, 6.2, 43.0), u["gld"])
    # RING 1 (Outer Vertical Ring — 12 Blackened Iron Thorn-Segments + 6 Crimson Eyes!)
    R1 = 24.0
    for i in range(12):
        ang = i * 30
        r = math.radians(ang)
        rx, rz = math.sin(r) * R1, 32.0 + math.cos(r) * R1
        add("torso", f"r1_{i}", (rx - 2.2, -2.4, rz - 6.8), (rx + 2.2, 2.4, rz + 6.8), u["p1"] if i % 2 == 0 else u["met"], rot=(0, 0, -ang), orig=(rx, 0, rz))
        if i % 2 == 0:
            add("torso", f"e1_{i}", (rx - 2.0, -3.6, rz - 2.0), (rx + 2.0, 3.6, rz + 2.0), u["cry"], rot=(0, 0, 45), orig=(rx, 0, rz))
            sx, sz = math.sin(r) * (R1 + 4.4), 32.0 + math.cos(r) * (R1 + 4.4)
            add("torso", f"t1_{i}", (sx - 1.2, -1.2, sz - 3.6), (sx + 1.2, 1.2, sz + 3.6), u["gld"], rot=(0, 0, -ang), orig=(sx, 0, sz))
    # RING 2 (Mid Tilted Diagonal Ring — 8 Iron & Cyan-Soul Segments!)
    R2 = 17.5
    for i in range(8):
        ang = i * 45
        r = math.radians(ang)
        rx, ry, rz = math.sin(r) * R2 * 0.85, math.cos(r) * R2 * 0.65, 32.0 + math.cos(r) * R2 * 0.85
        add("arm_l" if rx >= 0 else "arm_r", f"r2_{i}", (rx - 2.0, ry - 2.0, rz - 6.0), (rx + 2.0, ry + 2.0, rz + 6.0), u["gld"] if i % 2 == 0 else u["cap"], rot=(32, 0, -ang), orig=(rx, ry, rz))
    # RING 3 (Horizontal Lower Halo Ring of 6 Floating Funeral Candles!)
    R3 = 16.0
    for i in range(6):
        ang = i * 60 + 30
        r = math.radians(ang)
        cx, cy = math.cos(r) * R3, math.sin(r) * R3
        bnm = "leg_l" if cx >= 0 else "leg_r"
        add(bnm, f"cd_{i}", (cx - 1.2, cy - 1.2, 8.0), (cx + 1.2, cy + 1.2, 17.0), u["ant"])
        add(bnm, f"fl_{i}", (cx - 1.4, cy - 1.4, 16.6), (cx + 1.4, cy + 1.4, 21.0), u["cry"] if i % 2 == 0 else u["cap"])
    return _fin(sc, cid, "Mini Boss", "HEAVY_CONSTRUCT", arm, p, tex)


def main() -> None:
    for fn in (
        build_03_chime_chandelier,
        build_04_grimoire_mimic,
        build_06_hourglass_phantom,
        build_07_crawling_hand,
        build_11_grave_bell_crawler,
        build_13_blood_mirror,
        build_14_pendulum_wraith,
        build_15_iron_maiden,
        build_16_hearse_wraith,
        build_20_belfry_leviathan,
        build_21_iron_ophanim,
    ):
        sc = clear_scene()
        info = fn(sc)
        print(f"BUILT_W5_GOTHIC {info['mob_id']:30s} cuboids={info['cuboids']}", flush=True)


if __name__ == "__main__":
    main()
