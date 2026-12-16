"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) Zero-Overlap Ornate Normal (#01-#12) & Elite (#13-#18) Builder
100% distinct silhouettes from World 01 — Valthera:
  NEW creature rigs & silhouettes:
    - Orchid Mantis (6 legs + scythe forelimbs + orchid petal hood)
    - Venus Snaptrap Devourer (coiled vine stalk + giant toothed botanical jaws + 4 root tendrils)
    - Canopy Moss Spider (8 arched legs + crystal-encrusted orb abdomen)
    - Elder-Shell Moss Tortoise (domed hexagonal carapace + blooming bonsai tree on back!)
    - Sylvan Briar Wyrmling (coiled S-curve legless serpent + flared leaf-cobra hood!)
    - Emerald Leaf-Wing Fey Drake (4-legged winged forest drake with leafy membrane wings!)
    - Nine-Tail Sylvan Spirit Fox (graceful white-emerald spirit fox with 5 fanned luminous tails!)
    - Plus V4+ ornate Stag, Spore Toad, Floating Dryad, Monarch Moth, Great Owl, Beetle, Druid, Treant, Mycelium Brute, Moon-Glaive Dancer!
"""
from __future__ import annotations

import json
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
from build_valthera_mob_batch5 import _std_quad_clips  # noqa: E402
from build_valthera_mob_batch6 import _std_construct_clips  # noqa: E402
from build_sylvaris_normal_and_elite import (  # noqa: E402
    _avian_clips,
    _finalize,
    _uvs,
    build_sylvaris_avian,
    build_sylvaris_construct,
    build_sylvaris_humanoid,
    build_sylvaris_quad,
)


# 1. EMERALD ORCHID MANTIS (#01) — 6-legged Insectoid Scythe Hunter!
def build_orchid_mantis(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_blossom_mantis"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.55, metallic=0.18)
    u = _uvs()
    arm = create_armature(sc, "OrchidMantis", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 11.0)), ("chest", "body", (0, -3.5, 16.0)),
        ("neck", "chest", (0, -6.5, 22.0)), ("head", "neck", (0, -8.5, 25.5)), ("jaw", "head", (0, -10.5, 23.0)),
        ("leg_fl", "chest", (4.5, -5.5, 20.0)), ("leg_fr", "chest", (-4.5, -5.5, 20.0)),
        ("leg_bl", "body", (4.8, 3.0, 11.0)), ("leg_br", "body", (-4.8, 3.0, 11.0)),
        ("tail_base", "body", (0, 10.0, 12.0)), ("tail_tip", "tail_base", (0, 15.0, 14.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"om_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Swept Orchid-Petal Abdomen + Upright Slender Thorax!
    add("body", "ab_core", (-3.8, 0.0, 8.8), (3.8, 12.2, 14.8), u["p1"], {"up": u["p2"]}, rot=(-12, 0, 0), orig=(0, 6.0, 11.8))
    add("body", "ab_petal_l", (3.2, 1.4, 10.6), (7.6, 11.8, 13.8), u["cap"], rot=(-12, 18, 14), orig=(4.2, 6.6, 12.2))
    add("body", "ab_petal_r", (-7.6, 1.4, 10.6), (-3.2, 11.8, 13.8), u["cap"], rot=(-12, -18, -14), orig=(-4.2, 6.6, 12.2))
    add("tail_base", "ab_tip", (-2.4, 11.4, 12.0), (2.4, 17.6, 15.6), u["broc"], rot=(26, 0, 0), orig=(0, 12.0, 13.4))
    add("chest", "thorax", (-2.6, -6.2, 13.0), (2.6, -0.4, 23.6), u["p1"], {"north": u["gld"]}, rot=(18, 0, 0), orig=(0, -3.2, 18.0))
    add("chest", "mantle_l", (2.2, -5.8, 17.6), (6.4, -0.8, 22.8), u["cap"], rot=(12, 24, 12), orig=(3.2, -3.3, 20.2))
    add("chest", "mantle_r", (-6.4, -5.8, 17.6), (-2.2, -0.8, 22.8), u["cap"], rot=(12, -24, -12), orig=(-3.2, -3.3, 20.2))
    # Triangular Mantis Head + Orchid Crown + Long Antennae!
    add("head", "skull", (-3.4, -11.4, 23.4), (3.4, -6.2, 28.4), u["p1"], {"north": u["face"], "up": u["cap"]}, rot=(14, 0, 0), orig=(0, -8.8, 25.8))
    add("head", "crown", (-2.8, -9.8, 27.8), (2.8, -6.4, 32.2), u["cap"], {"up": u["gld"]}, rot=(-18, 0, 0), orig=(0, -8.1, 28.2))
    for sgn in (-1.0, 1.0):
        add("head", f"eye_pod_{int(sgn)}", (3.4 * sgn - 1.1, -11.8, 25.4), (3.4 * sgn + 1.1, -9.0, 28.0), u["gld"])
        add("head", f"ant_{int(sgn)}", (2.2 * sgn - 0.4, -11.4, 28.0), (2.2 * sgn + 0.4, -9.8, 35.4), u["cry"], rot=(28, 22 * sgn, 0), orig=(2.2 * sgn, -10.6, 28.4))
        # Folded Razor Scythe Forelimbs!
        bnm = "leg_fl" if sgn > 0 else "leg_fr"
        add(bnm, f"sc_u_{int(sgn)}", (4.4 * sgn - 1.2, -11.2, 18.6), (4.4 * sgn + 1.2, -4.6, 21.8), u["p1"], rot=(16, 10 * sgn, 0), orig=(4.4 * sgn, -5.5, 20.0))
        add(bnm, f"sc_pet_{int(sgn)}", (5.2 * sgn - 1.4, -12.6, 15.8), (5.2 * sgn + 1.4, -8.2, 20.2), u["cap"], rot=(-12, 16 * sgn, 0), orig=(5.2 * sgn, -10.4, 18.0))
        add(bnm, f"sc_bld_{int(sgn)}", (4.8 * sgn - 0.6, -16.8, 10.6), (4.8 * sgn + 0.6, -10.4, 18.6), u["cry"], rot=(-28, 8 * sgn, 0), orig=(4.8 * sgn, -11.2, 18.2))
        # 4 Tall Arched Insect Walking Legs (2 per side on leg_bl / leg_br!)
        bb = "leg_bl" if sgn > 0 else "leg_br"
        for li, ly in enumerate((0.2, 6.2)):
            add(bb, f"ikn{li}_{int(sgn)}", (6.2 * sgn - 1.0, ly - 1.0, 9.6), (6.2 * sgn + 1.0, ly + 1.0, 15.4), u["p1"], rot=(0, 42 * sgn, 0), orig=(4.2 * sgn, ly, 11.2))
            add(bb, f"ish{li}_{int(sgn)}", (8.8 * sgn - 0.8, ly - 0.9, 0.0), (8.8 * sgn + 0.8, ly + 0.9, 13.4), u["dk"], rot=(0, -14 * sgn, 0), orig=(8.8 * sgn, ly, 12.8))
            add(bb, f"ift{li}_{int(sgn)}", (8.8 * sgn - 1.2, ly - 1.4, 0.0), (8.8 * sgn + 1.2, ly + 1.4, 1.8), u["gld"])
    return _finalize(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=20))


# 2. VENUS SNAPTRAP DEVOURER (#06) — Carnivorous Toothed Plant Monster!
def build_snaptrap_flora(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_snaptrap_flora"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.68, metallic=0.05)
    u = _uvs()
    arm = create_armature(sc, "SnaptrapFlora", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 6.0)), ("torso", "pelvis", (0, 0, 14.0)),
        ("core_crystal", "torso", (0, -3.0, 18.0)), ("head", "torso", (0, -3.5, 24.0)),
        ("arm_r", "torso", (-6.5, 0, 12.0)), ("arm_l", "torso", (6.5, 0, 12.0)),
        ("leg_r", "pelvis", (-5.0, 0, 6.0)), ("leg_l", "pelvis", (5.0, 0, 6.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"st_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Coiled Root Base + 4 Writhing Ground Tendrils + Giant S-Curved Stem!
    add("pelvis", "bulb", (-6.2, -6.2, 0.0), (6.2, 6.2, 7.6), u["dk"], {"up": u["p1"]})
    for ang_i, (dx, dy) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1))):
        bn = "leg_l" if dx > 0 else "leg_r"
        add(bn, f"tend1_{ang_i}", (dx * 5.2 - 1.6, dy * 5.2 - 1.6, 0.0), (dx * 5.2 + 1.6, dy * 5.2 + 1.6, 5.2), u["p1"], rot=(18 * dy, -18 * dx, 0), orig=(dx * 4.0, dy * 4.0, 3.0))
        add(bn, f"tend2_{ang_i}", (dx * 9.4 - 1.2, dy * 9.4 - 1.2, 0.0), (dx * 9.4 + 1.2, dy * 9.4 + 1.2, 3.0), u["p2"])
    add("torso", "stem1", (-3.2, -3.0, 6.8), (3.2, 3.4, 16.4), u["p1"], rot=(14, 0, 0), orig=(0, 0, 7.2))
    add("torso", "stem2", (-2.8, -5.2, 15.2), (2.8, 0.6, 24.4), u["p1"], rot=(-18, 0, 0), orig=(0, -2.0, 15.8))
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        add(bnm, f"leaf1_{int(sgn)}", (5.8 * sgn - 3.6, -3.2, 11.0), (5.8 * sgn + 3.6, 3.2, 14.4), u["p1"], {"up": u["cap"]}, rot=(0, 26 * sgn, 0), orig=(3.2 * sgn, 0, 12.6))
        add(bnm, f"vine_whip_{int(sgn)}", (9.6 * sgn - 1.4, -7.2, 12.4), (9.6 * sgn + 1.4, 0.6, 15.8), u["p2"], rot=(20, 34 * sgn, 0), orig=(8.2 * sgn, -1.0, 14.0))
    # Colossal Toothed Botanical Flytrap Maw + 6 Flared Crimson Petals!
    add("head", "maw_up", (-6.2, -13.6, 25.0), (6.2, -1.6, 31.8), u["p2"], {"down": u["broc"], "north": u["face"]}, rot=(-24, 0, 0), orig=(0, -2.4, 25.2))
    add("head", "maw_lo", (-5.8, -13.2, 18.8), (5.8, -1.8, 24.4), u["p2"], {"up": u["broc"]}, rot=(22, 0, 0), orig=(0, -2.4, 24.2))
    add("core_crystal", "throat", (-3.2, -8.8, 22.0), (3.2, -3.0, 26.8), u["cry"])
    for ti, tx in enumerate((-4.6, -2.2, 0.0, 2.2, 4.6)):
        add("head", f"t_u_{ti}", (tx - 0.55, -13.4, 23.4), (tx + 0.55, -12.0, 26.2), u["ant"], rot=(-24, 0, 0), orig=(0, -2.4, 25.2))
        add("head", f"t_l_{ti}", (tx - 0.5, -12.8, 22.8), (tx + 0.5, -11.6, 25.4), u["ant"], rot=(22, 0, 0), orig=(0, -2.4, 24.2))
    for sgn in (-1.0, 1.0):
        add("head", f"frill_{int(sgn)}", (7.6 * sgn - 2.4, -7.2, 22.2), (7.6 * sgn + 2.4, -1.4, 29.8), u["cap"], rot=(0, 34 * sgn, 0), orig=(6.2 * sgn, -4.0, 26.0))
    return _finalize(sc, cid, "Normal", "HEAVY_CONSTRUCT", arm, p, tex, _std_construct_clips())


# 3. CANOPY MOSS SPIDER (#07) — 8-Legged Forest Crystal Orb-Weaver!
def build_moss_spider(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_silk_weaver"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.56, metallic=0.22)
    u = _uvs()
    arm = create_armature(sc, "MossSpider", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 9.5)), ("chest", "body", (0, -4.0, 9.5)),
        ("neck", "chest", (0, -7.5, 9.5)), ("head", "neck", (0, -9.5, 9.5)), ("jaw", "head", (0, -11.5, 8.0)),
        ("leg_fl", "chest", (4.5, -5.0, 9.5)), ("leg_fr", "chest", (-4.5, -5.0, 9.5)),
        ("leg_bl", "body", (4.5, 3.0, 9.5)), ("leg_br", "body", (-4.5, 3.0, 9.5)),
        ("tail_base", "body", (0, 11.0, 11.0)), ("tail_tip", "tail_base", (0, 15.0, 11.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"sp_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Huge Sculpted Crystal-Encrusted Orb Abdomen + Cephalothorax + 8 Arched Legs!
    add("body", "abd_core", (-6.2, 0.2, 6.8), (6.2, 13.8, 17.6), u["p1"], {"up": u["broc"]}, rot=(12, 0, 0), orig=(0, 7.0, 12.2))
    add("body", "abd_cap", (-4.8, 1.8, 16.4), (4.8, 12.4, 19.8), u["p2"], {"up": u["cry"]}, rot=(12, 0, 0), orig=(0, 7.0, 18.0))
    for i, yp in enumerate((3.0, 7.0, 11.0)):
        add("body", f"cry_s_{i}", (-1.6, yp - 1.2, 18.2), (1.6, yp + 1.2, 22.8 - i * 0.6), u["cry"], rot=(-16, 0, 0), orig=(0, yp, 18.8))
    add("chest", "ceph", (-4.6, -8.4, 6.6), (4.6, 0.8, 13.2), u["dk"], {"up": u["p2"]})
    add("head", "face", (-3.8, -11.8, 6.8), (3.8, -7.6, 12.6), u["p1"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("jaw", f"fang_{int(sgn)}", (1.8 * sgn - 0.7, -14.4, 5.2), (1.8 * sgn + 0.7, -11.2, 8.6), u["cry"], rot=(18, 12 * sgn, 0), orig=(1.8 * sgn, -11.6, 8.0))
        add("head", f"pedi_{int(sgn)}", (3.8 * sgn - 0.8, -14.6, 6.6), (3.8 * sgn + 0.8, -9.8, 9.2), u["p2"], rot=(10, 20 * sgn, 0), orig=(3.8 * sgn, -10.4, 8.0))
        # 4 Arched Spider Legs per side (8 total!)
        for li, (ly, bn) in enumerate(((-6.5, "leg_fl" if sgn > 0 else "leg_fr"), (-2.5, "leg_fl" if sgn > 0 else "leg_fr"), (1.5, "leg_bl" if sgn > 0 else "leg_br"), (5.5, "leg_bl" if sgn > 0 else "leg_br"))):
            add(bn, f"sp_u{li}_{int(sgn)}", (4.4 * sgn, ly - 0.9, 8.6), (11.6 * sgn, ly + 0.9, 11.2), u["p1"], rot=(0, -34 * sgn, (li - 1.5) * 14 * sgn), orig=(4.4 * sgn, ly, 9.8))
            add(bn, f"sp_l{li}_{int(sgn)}", (10.6 * sgn, ly - 0.8, 0.0), (13.4 * sgn, ly + 0.8, 13.8), u["dk"], {"up": u["gld"]}, rot=(0, 18 * sgn, (li - 1.5) * 14 * sgn), orig=(11.2 * sgn, ly, 13.2))
    return _finalize(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=18))


# 4. ELDER-SHELL MOSS TORTOISE (#08) — Domed Forest Turtle with Blooming Bonsai Tree on Back!
def build_moss_tortoise(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_moss_tortoise"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.74, metallic=0.10)
    u = _uvs()
    arm = create_armature(sc, "MossTortoise", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 8.0)), ("chest", "body", (0, -6.0, 8.0)),
        ("neck", "chest", (0, -10.0, 8.5)), ("head", "neck", (0, -13.5, 9.5)), ("jaw", "head", (0, -15.5, 7.5)),
        ("leg_fl", "chest", (7.0, -6.5, 6.0)), ("leg_fr", "chest", (-7.0, -6.5, 6.0)),
        ("leg_bl", "body", (6.5, 6.5, 6.0)), ("leg_br", "body", (-6.5, 6.5, 6.0)),
        ("tail_base", "body", (0, 10.5, 6.0)), ("tail_tip", "tail_base", (0, 13.5, 5.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"mt_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Multi-Tiered Domed Carved Shell + Plastron + Miniature Blooming Bonsai Tree!
    add("body", "plastron", (-8.0, -8.8, 3.8), (8.0, 8.8, 7.0), u["ant"])
    add("body", "shell_b", (-9.4, -10.2, 6.4), (9.4, 10.2, 12.2), u["p1"], {"up": u["p2"]})
    add("body", "shell_m", (-7.6, -8.4, 11.6), (7.6, 8.4, 15.8), u["p2"], {"up": u["broc"]})
    add("body", "shell_t", (-5.2, -6.0, 15.2), (5.2, 6.0, 18.0), u["gld"])
    # Miniature Twisted Blooming Bonsai Tree growing out of the shell!
    add("body", "bon_tr1", (-1.8, -1.6, 17.4), (1.8, 2.0, 24.4), u["dk"], rot=(12, 14, 0), orig=(0, 0, 17.8))
    add("body", "bon_tr2", (0.8, -0.4, 23.2), (3.4, 2.2, 28.6), u["dk"], rot=(-14, -18, 0), orig=(2.0, 0.8, 23.6))
    add("body", "bon_can1", (-5.8, -5.2, 26.0), (5.8, 5.4, 30.2), u["cap"], {"up": u["cap"]})
    add("body", "bon_can2", (-3.8, -3.4, 29.6), (3.8, 3.6, 32.8), u["p2"], {"up": u["cap"]})
    add("body", "bon_can_s", (3.6, -2.8, 22.8), (8.8, 2.8, 26.2), u["cap"])
    # Armored Tortoise Head + Sturdy Pillar Feet
    add("neck", "neck", (-2.6, -12.4, 6.2), (2.6, -8.6, 10.6), u["p2"])
    add("head", "head", (-3.2, -16.8, 6.4), (3.2, -11.4, 12.0), u["p2"], {"north": u["face"], "up": u["gld"]})
    add("jaw", "jaw", (-2.6, -16.4, 5.2), (2.6, -12.0, 7.2), u["ant"])
    for sgn, bnm, fy in ((1, "leg_fl", -6.5), (-1, "leg_fr", -6.5), (1, "leg_bl", 6.5), (-1, "leg_br", 6.5)):
        cx = 7.2 * sgn
        add(bnm, f"l_{bnm}", (cx - 2.4, fy - 2.4, 0.0), (cx + 2.4, fy + 2.4, 6.8), u["p1"], {"up": u["gld"]})
        for ci, dx in enumerate((-1.4, 0.0, 1.4)):
            add(bnm, f"c{ci}_{bnm}", (cx + dx - 0.4, fy - 3.6, 0.0), (cx + dx + 0.4, fy - 2.0, 1.6), u["ant"])
    add("tail_base", "tail", (-1.6, 9.6, 4.4), (1.6, 14.8, 7.2), u["p2"], rot=(-12, 0, 0), orig=(0, 10.2, 5.8))
    return _finalize(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=16))


# 5. SYLVAN BRIAR WYRMLING (#11) — Coiled S-Curved Forest Cobra-Serpent!
def build_vine_serpent(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_vine_serpent"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.18)
    u = _uvs()
    arm = create_armature(sc, "VineSerpent", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.0, 4.0)), ("chest", "body", (0, -3.5, 11.0)),
        ("neck", "chest", (0, -5.5, 19.0)), ("head", "neck", (0, -9.0, 23.0)), ("jaw", "head", (0, -11.5, 20.5)),
        ("leg_fl", "chest", (4.0, -4.0, 14.0)), ("leg_fr", "chest", (-4.0, -4.0, 14.0)),
        ("leg_bl", "body", (4.0, 4.0, 4.0)), ("leg_br", "body", (-4.0, 4.0, 4.0)),
        ("tail_base", "body", (0, 9.0, 3.0)), ("tail_tip", "tail_base", (0, 16.0, 3.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"vs_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Coiled Ground Loops + Upright Cobra Neck + Flared Leaf-Cobra Hood!
    add("body", "coil1", (-7.4, -4.4, 0.0), (7.4, 8.4, 4.6), u["p1"], {"up": u["broc"]})
    add("body", "coil2", (-5.6, -2.6, 4.0), (5.6, 6.8, 8.2), u["p2"], {"up": u["gld"]})
    add("chest", "upright1", (-3.4, -5.2, 7.6), (3.4, 1.4, 16.8), u["p1"], {"north": u["gld"]}, rot=(14, 0, 0), orig=(0, -2.0, 8.2))
    add("neck", "upright2", (-2.8, -7.8, 15.8), (2.8, -1.8, 24.4), u["p1"], {"north": u["gld"]}, rot=(-12, 0, 0), orig=(0, -4.6, 16.4))
    # Flared Cobra Leaf-Hood Frills!
    for sgn in (-1.0, 1.0):
        add("neck", f"hood1_{int(sgn)}", (5.2 * sgn - 2.6, -6.8, 17.6), (5.2 * sgn + 2.6, -3.4, 25.4), u["cap"], {"north": u["broc"]}, rot=(0, 18 * sgn, 12 * sgn), orig=(3.2 * sgn, -5.0, 21.5))
        add("neck", f"hood2_{int(sgn)}", (8.4 * sgn - 1.8, -5.8, 19.6), (8.4 * sgn + 1.8, -3.2, 26.8), u["gld"], rot=(0, 26 * sgn, 18 * sgn), orig=(7.2 * sgn, -4.5, 23.0))
    add("head", "skull", (-3.2, -14.8, 21.4), (3.2, -6.6, 26.4), u["p1"], {"north": u["face"], "up": u["cry"]}, rot=(10, 0, 0), orig=(0, -10.5, 24.0))
    add("head", "crest", (-1.4, -12.6, 25.8), (1.4, -6.4, 29.8), u["cry"], rot=(-22, 0, 0), orig=(0, -9.5, 26.4))
    add("jaw", "jaw", (-2.4, -14.4, 19.2), (2.4, -7.4, 21.6), u["dk"], rot=(-18, 0, 0), orig=(0, -8.0, 21.2))
    for sgn in (-1.0, 1.0):
        add("head", f"fang_{int(sgn)}", (1.4 * sgn - 0.4, -14.2, 19.2), (1.4 * sgn + 0.4, -13.2, 22.0), u["ant"])
    add("tail_base", "tail1", (-2.4, 7.6, 0.4), (2.4, 15.8, 4.2), u["p1"], rot=(0, 24, 0), orig=(0, 8.2, 2.2))
    add("tail_tip", "tail2", (-1.6, 14.4, 1.0), (1.6, 21.8, 4.0), u["cry"], rot=(12, -28, 0), orig=(0, 15.0, 2.4))
    return _finalize(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=18))


# 6. EMERALD LEAF-WING FEY DRAKE (#17 Elite) — Winged Quadrupedal Forest Drake!
def build_canopy_wyvern(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_canopy_wyvern"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.28)
    u = _uvs()
    arm = create_armature(sc, "CanopyWyvern", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.5, 13.0)), ("chest", "body", (0, -5.0, 15.0)),
        ("neck", "chest", (0, -10.0, 19.5)), ("head", "neck", (0, -15.5, 24.5)), ("jaw", "head", (0, -18.5, 21.5)),
        ("leg_fl", "chest", (5.2, -7.2, 12.5)), ("leg_fr", "chest", (-5.2, -7.2, 12.5)),
        ("leg_bl", "body", (4.8, 7.2, 12.5)), ("leg_br", "body", (-4.8, 7.2, 12.5)),
        ("tail_base", "body", (0, 11.5, 14.5)), ("tail_tip", "tail_base", (0, 20.0, 16.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"cw_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    add("body", "hind", (-4.8, -1.0, 10.6), (4.8, 11.8, 18.6), u["p1"], {"down": u["gld"]}, rot=(-8, 0, 0), orig=(0, 5.4, 14.6))
    add("chest", "chest", (-6.0, -10.2, 10.8), (6.0, 0.6, 20.6), u["p1"], {"down": u["gld"], "up": u["p2"]}, rot=(10, 0, 0), orig=(0, -4.8, 15.6))
    # Giant Swept Layered Leaf-Membrane Dragon Wings on Chest!
    for sgn in (-1.0, 1.0):
        add("chest", f"wg_arm_{int(sgn)}", (5.6 * sgn, -7.2, 18.8), (15.4 * sgn, -4.4, 21.4), u["gld"], rot=(-12, 24 * sgn, 26 * sgn), orig=(5.6 * sgn, -5.8, 19.6))
        add("chest", f"wg_m1_{int(sgn)}", (5.8 * sgn, -5.6, 17.6), (17.2 * sgn, 5.2, 19.4), u["p2"], {"up": u["broc"]}, rot=(-10, 20 * sgn, 24 * sgn), orig=(5.8 * sgn, -5.0, 19.0))
        add("chest", f"wg_m2_{int(sgn)}", (15.6 * sgn, -6.2, 21.8), (27.4 * sgn, 4.4, 23.4), u["cap"], {"up": u["cry"]}, rot=(-14, 12 * sgn, 14 * sgn), orig=(15.6 * sgn, -5.0, 22.4))
        add("chest", f"wg_tip_{int(sgn)}", (25.8 * sgn, -7.2, 23.6), (33.4 * sgn, 0.8, 25.0), u["gld"], rot=(-18, 6 * sgn, 8 * sgn), orig=(26.0 * sgn, -5.0, 24.0))
    # Serpentine Neck + Horned Fey-Dragon Head + Leaf-Blade Tail!
    add("neck", "neck", (-3.0, -14.8, 16.4), (3.0, -7.8, 26.8), u["p1"], {"north": u["gld"]}, rot=(22, 0, 0), orig=(0, -11.3, 21.6))
    add("head", "skull", (-3.8, -21.2, 22.0), (3.8, -12.6, 28.4), u["p1"], {"north": u["face"], "up": u["gld"]}, rot=(8, 0, 0), orig=(0, -16.9, 25.2))
    add("head", "snout", (-2.4, -27.2, 22.6), (2.4, -20.6, 26.6), u["p1"], {"up": u["cry"]}, rot=(8, 0, 0), orig=(0, -23.9, 24.6))
    add("jaw", "jaw", (-2.0, -26.4, 20.0), (2.0, -20.0, 22.6), u["dk"], rot=(-16, 0, 0), orig=(0, -20.4, 22.2))
    for sgn in (-1.0, 1.0):
        add("head", f"horn_{int(sgn)}", (3.4 * sgn - 0.8, -15.4, 27.6), (3.4 * sgn + 0.8, -11.8, 36.2), u["ant"], rot=(-34, 18 * sgn, 0), orig=(3.4 * sgn, -13.6, 28.0))
        add("head", f"frill_{int(sgn)}", (4.2 * sgn - 0.9, -17.6, 22.8), (4.2 * sgn + 0.9, -11.8, 27.4), u["cry"], rot=(-16, 26 * sgn, 0), orig=(4.2 * sgn, -14.7, 25.0))
    for sgn, bnm, fy in ((1, "leg_fl", -7.2), (-1, "leg_fr", -7.2), (1, "leg_bl", 7.2), (-1, "leg_br", 7.2)):
        cx = 5.0 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.8, fy - 2.0, 5.2), (cx + 1.8, fy + 2.0, 13.4), u["p1"])
        add(bnm, f"l_{bnm}", (cx - 1.6, fy - 1.8, 1.6), (cx + 1.6, fy + 1.8, 6.2), u["met"])
        add(bnm, f"p_{bnm}", (cx - 2.0, fy - 3.2, 0.0), (cx + 2.0, fy + 2.0, 2.2), u["hoof"])
    add("tail_base", "t1", (-2.2, 11.0, 13.0), (2.2, 21.4, 16.8), u["p1"], rot=(16, 0, 0), orig=(0, 11.5, 14.5))
    add("tail_tip", "t2", (-1.6, 20.0, 15.2), (1.6, 30.8, 18.4), u["p2"], rot=(22, 0, 0), orig=(0, 20.0, 16.5))
    add("tail_tip", "t_fan", (-4.4, 28.4, 17.6), (4.4, 35.6, 20.4), u["cry"], rot=(26, 0, 0), orig=(0, 28.8, 18.8))
    return _finalize(sc, cid, "Elite", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=22))


# 7. NINE-TAIL SYLVAN SPIRIT FOX (#18 Elite) — Luminous 5-Fanned-Tail Forest Kitsune!
def build_spirit_fox(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_spirit_fox"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.18)
    u = _uvs()
    arm = create_armature(sc, "SpiritFox", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.5, 12.0)), ("chest", "body", (0, -5.0, 13.5)),
        ("neck", "chest", (0, -9.5, 16.0)), ("head", "neck", (0, -13.5, 18.2)), ("jaw", "head", (0, -16.0, 15.8)),
        ("leg_fl", "chest", (4.2, -7.2, 11.5)), ("leg_fr", "chest", (-4.2, -7.2, 11.5)),
        ("leg_bl", "body", (4.0, 7.2, 11.5)), ("leg_br", "body", (-4.0, 7.2, 11.5)),
        ("tail_base", "body", (0, 11.2, 14.2)), ("tail_tip", "tail_base", (0, 17.5, 19.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"sf_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    add("body", "hind", (-4.0, -1.0, 9.6), (4.0, 11.2, 16.8), u["p1"], rot=(-8, 0, 0), orig=(0, 5.0, 13.2))
    add("body", "silk_sash", (-4.6, 1.0, 13.6), (4.6, 9.4, 17.6), u["broc"], {"up": u["gld"]}, rot=(-8, 0, 0), orig=(0, 5.2, 15.6))
    add("chest", "chest", (-4.8, -9.4, 9.8), (4.8, 0.6, 18.2), u["p1"], rot=(10, 0, 0), orig=(0, -4.4, 14.0))
    add("chest", "ruff", (-5.4, -11.4, 11.2), (5.4, -7.2, 18.4), u["p1"], {"north": u["gld"]}, rot=(22, 0, 0), orig=(0, -9.3, 14.8))
    add("neck", "neck", (-3.2, -13.0, 13.4), (3.2, -8.2, 20.0), u["p1"], rot=(18, 0, 0), orig=(0, -10.6, 16.7))
    add("head", "skull", (-3.8, -17.6, 15.4), (3.8, -11.0, 21.8), u["p1"], {"north": u["face"], "up": u["gld"]}, rot=(8, 0, 0), orig=(0, -14.3, 18.6))
    add("head", "snout", (-1.8, -22.4, 16.0), (1.8, -17.2, 19.2), u["p1"], rot=(10, 0, 0), orig=(0, -19.8, 17.6))
    add("jaw", "jaw", (-1.5, -21.6, 14.4), (1.5, -16.8, 16.2), u["dk"], rot=(-12, 0, 0), orig=(0, -17.2, 16.0))
    for sgn in (-1.0, 1.0):
        add("head", f"ear1_{int(sgn)}", (3.2 * sgn - 1.1, -14.0, 21.2), (3.2 * sgn + 1.1, -11.6, 28.6), u["p1"], {"north": u["p2"]}, rot=(-12, 18 * sgn, 0), orig=(3.2 * sgn, -12.8, 21.8))
        add("head", f"ear2_{int(sgn)}", (4.4 * sgn - 0.8, -13.4, 27.6), (4.4 * sgn + 0.8, -11.8, 31.8), u["cry"], rot=(-16, 22 * sgn, 0), orig=(4.4 * sgn, -12.6, 28.0))
    for sgn, bnm, fy in ((1, "leg_fl", -7.2), (-1, "leg_fr", -7.2), (1, "leg_bl", 7.2), (-1, "leg_br", 7.2)):
        cx = 4.2 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.4, fy - 1.6, 5.2), (cx + 1.4, fy + 1.6, 12.2), u["p1"])
        add(bnm, f"l_{bnm}", (cx - 1.3, fy - 1.5, 1.4), (cx + 1.3, fy + 1.5, 6.0), u["p2"])
        add(bnm, f"p_{bnm}", (cx - 1.5, fy - 2.6, 0.0), (cx + 1.5, fy + 1.6, 2.0), u["gld"])
    # 5 Sweeping Fanned Luminous Spirit-Fox Tails!
    for ti, tang in enumerate((-48, -24, 0, 24, 48)):
        add("tail_base", f"tb_{ti}", (-1.6, 10.6, 13.0), (1.6, 20.6, 17.6), u["p1"], rot=(34, 0, tang), orig=(0, 11.2, 14.2))
        add("tail_tip", f"tt_{ti}", (-1.9, 17.2, 18.0), (1.9, 27.6, 23.0), u["cry"] if ti % 2 == 0 else u["p2"], rot=(46, 0, tang), orig=(0, 17.5, 19.5))
    return _finalize(sc, cid, "Elite", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=24))


def main() -> None:
    jobs = [
        ("sylvaris_blossom_mantis", build_orchid_mantis),
        ("sylvaris_spore_crawler", lambda sc: build_sylvaris_quad(sc, "sylvaris_spore_crawler", "Normal", "spore", 0.96)),
        ("sylvaris_wild_stag", lambda sc: build_sylvaris_quad(sc, "sylvaris_wild_stag", "Normal", "stag", 1.05)),
        ("sylvaris_bark_sprite", lambda sc: build_sylvaris_construct(sc, "sylvaris_bark_sprite", "Normal", "treant", 0.76)),
        ("sylvaris_grove_moth", lambda sc: build_sylvaris_avian(sc, "sylvaris_grove_moth", "moth")),
        ("sylvaris_snaptrap_flora", build_snaptrap_flora),
        ("sylvaris_silk_weaver", build_moss_spider),
        ("sylvaris_moss_tortoise", build_moss_tortoise),
        ("sylvaris_canopy_owl", lambda sc: build_sylvaris_avian(sc, "sylvaris_canopy_owl", "owl")),
        ("sylvaris_bloom_weaver", lambda sc: build_sylvaris_humanoid(sc, "sylvaris_bloom_weaver", "Normal", "druid", 1.0)),
        ("sylvaris_vine_serpent", build_vine_serpent),
        ("sylvaris_amber_beetle", lambda sc: build_sylvaris_quad(sc, "sylvaris_amber_beetle", "Normal", "beetle", 0.96)),
        ("sylvaris_grove_sentinel", lambda sc: build_sylvaris_humanoid(sc, "sylvaris_grove_sentinel", "Elite", "glaive", 1.20)),
        ("sylvaris_elder_treant", lambda sc: build_sylvaris_construct(sc, "sylvaris_elder_treant", "Elite", "treant", 1.18)),
        ("sylvaris_antler_alpha", lambda sc: build_sylvaris_quad(sc, "sylvaris_antler_alpha", "Elite", "antler_alpha", 1.22)),
        ("sylvaris_mycelium_brute", lambda sc: build_sylvaris_construct(sc, "sylvaris_mycelium_brute", "Elite", "mycelium", 1.22)),
        ("sylvaris_canopy_wyvern", build_canopy_wyvern),
        ("sylvaris_spirit_fox", build_spirit_fox),
    ]
    manifest = []
    for cid, fn in jobs:
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_W2_UNIQUE {info['mob_id']:28s} tier={info['tier']:6s} cuboids={info['cuboids']}", flush=True)
    (MOB_ROOT / "manifests" / "world_02_normal_elite_manifest.json").write_text(json.dumps({"mobs": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
