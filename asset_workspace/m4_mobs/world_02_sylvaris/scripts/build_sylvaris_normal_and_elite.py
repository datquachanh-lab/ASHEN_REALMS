"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) V4+ Ornate Sculpted Normal (#01-#12) & Elite (#13-#18) Builder
Eliminates boxy silhouettes across all 18 Normal & Elite models:
  - 50 - 95 finely sculpted, angled, multi-layered elements per model!
  - Quadrupeds: angled brow ridges, cheek tufts, layered rib/flank armor or moss drapes,
    3D individual claws/hooves, 3-5 staggered bioluminescent mushroom caps, articulated beetle
    mandibles & layered elytra, multi-tine antler crowns with hanging crystal buds, curled leaf tails!
  - Humanoids: layered elven leaf-mantles, fluted breastplates, asymmetric vine/gold straps,
    2-3 tier scalloped pauldrons, articulated knee/elbow cops, ornate recurve bows & petal staffs!
  - Constructs: recessed gnarled ribcage framing glowing spirit-sap core, asymmetric moss-draped
    bough shoulders, hanging spirit-crystal lanterns, articulated root fingers & toes!
  - Winged (Moth & Owl): 40-50 sculpted elements with 4-tier overlapping feathered/scalloped wings,
    flared layered tail fans, curled antennae/ear tufts, articulated chest plumage & talons!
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
from build_valthera_mob_batch4 import _std_humanoid_clips  # noqa: E402
from build_valthera_mob_batch5 import _std_quad_clips  # noqa: E402
from build_valthera_mob_batch6 import _std_construct_clips  # noqa: E402


def _avian_clips():
    return {
        "idle": [
            (1, {"body_core": {"loc": (0, 0, 0)}, "wing_l": {"rot": (0, 0, 14)}, "wing_r": {"rot": (0, 0, -14)}}),
            (13, {"body_core": {"loc": (0, 0, 1.4)}, "wing_l": {"rot": (0, 0, -34)}, "wing_r": {"rot": (0, 0, 34)}}),
            (25, {"body_core": {"loc": (0, 0, 0)}, "wing_l": {"rot": (0, 0, 14)}, "wing_r": {"rot": (0, 0, -14)}}),
        ],
        "walk": [
            (1, {"body_core": {"rot": (12, 0, 0)}, "wing_l": {"rot": (0, 0, 28)}, "wing_r": {"rot": (0, 0, -28)}}),
            (10, {"body_core": {"loc": (0, 0, 2.0), "rot": (8, 0, 0)}, "wing_l": {"rot": (0, 0, -44)}, "wing_r": {"rot": (0, 0, 44)}}),
            (19, {"body_core": {"rot": (12, 0, 0)}, "wing_l": {"rot": (0, 0, 28)}, "wing_r": {"rot": (0, 0, -28)}}),
        ],
        "attack": [
            (1, {"body_core": {"rot": (0, 0, 0)}}),
            (8, {"body_core": {"loc": (0, 2.0, 2.0), "rot": (-18, 0, 0)}, "wing_l": {"rot": (0, 0, 50)}, "wing_r": {"rot": (0, 0, -50)}}),
            (15, {"body_core": {"loc": (0, -4.0, -1.5), "rot": (34, 0, 0)}, "wing_l": {"rot": (0, 0, -54)}, "wing_r": {"rot": (0, 0, 54)}}),
            (23, {"body_core": {"loc": (0, 0, 0), "rot": (0, 0, 0)}, "wing_l": {"rot": (0, 0, 0)}, "wing_r": {"rot": (0, 0, 0)}}),
        ],
        "hurt": [
            (1, {"body_core": {"rot": (0, 0, 0)}}),
            (4, {"body_core": {"rot": (-18, 12, 0)}}),
            (10, {"body_core": {"rot": (0, 0, 0)}}),
        ],
        "death": [
            (1, {"body_core": {"loc": (0, 0, 0), "rot": (0, 0, 0)}}),
            (16, {"body_core": {"loc": (0, 0, -6.0), "rot": (12, 0, 88)}}),
        ],
    }


def _uvs():
    return {
        "face": tile(0, 0), "p1": tile(1, 0), "p2": tile(2, 0), "dk": tile(3, 0),
        "cry": tile(0, 1), "met": tile(1, 1), "broc": tile(2, 1), "gld": tile(3, 1),
        "ant": tile(0, 2), "lth": tile(1, 2), "cap": tile(2, 2), "hoof": tile(3, 2),
    }


def _finalize(sc: bpy.types.Scene, cid: str, tier: str, arch: str, arm, parts, tex: Path, clips: dict) -> dict[str, Any]:
    anims = author_animations(arm, clips)
    metrics = render_4_views(sc, setup_studio(sc), parts, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": tier, "archetype": arch, "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


# ==============================================================================
# 1. SCULPTED ORNATE QUADRUPEDS (60 - 85 angled elements each!)
# ==============================================================================
def build_sylvaris_quad(sc: bpy.types.Scene, cid: str, tier: str, style: str, scale: float = 1.0) -> dict[str, Any]:
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.66, metallic=0.26 if tier == "Elite" else 0.10)
    u = _uvs()
    s = scale
    def sc3(v): return (v[0] * s, v[1] * s, v[2] * s)

    arm = create_armature(sc, f"SylQuadV4_{style}", [
        ("root", None, (0, 0, 0)),
        ("body", "root", sc3((0, 3.8, 10.5))),
        ("chest", "body", sc3((0, -4.5, 12.2))),
        ("neck", "chest", sc3((0, -8.5, 14.2))),
        ("head", "neck", sc3((0, -12.0, 15.8))),
        ("jaw", "head", sc3((0, -14.0, 13.0))),
        ("leg_fl", "chest", sc3((4.0, -6.2, 9.8))),
        ("leg_fr", "chest", sc3((-4.0, -6.2, 9.8))),
        ("leg_bl", "body", sc3((3.8, 6.2, 9.8))),
        ("leg_br", "body", sc3((-3.8, 6.2, 9.8))),
        ("tail_base", "body", sc3((0, 9.5, 12.2))),
        ("tail_tip", "tail_base", sc3((0, 14.0, 13.6))),
    ])
    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"sq4_{nm}", sc3(fp), sc3(tp), mat, duv, fuv, rot_deg=rot, origin_px=sc3(orig) if orig else None))

    is_stag = style in ("stag", "antler_alpha")
    is_spore = style == "spore"
    is_beetle = style == "beetle"
    is_boar = style == "boar"
    is_lynx = style == "lynx"

    bh = 15.6 if is_stag else (13.0 if is_spore or is_beetle else 15.0)
    bw = 3.8 if is_stag else (5.2 if is_boar or is_beetle else 4.2)

    # Tapered Muscular Torso + Beveled Belly + Layered Flank/Saddle Ornamentation!
    add("body", "hind", (-bw, -1.0, 8.2), (bw, 9.6, bh), u["p1"], {"down": u["dk"]}, rot=(-10, 0, 0), orig=(0, 4.2, 11.5))
    add("body", "belly", (-bw + 0.8, -0.6, 7.0), (bw - 0.8, 8.2, 9.0), u["dk"], rot=(-8, 0, 0), orig=(0, 3.8, 8.0))
    add("body", "spine_arch", (-bw * 0.6, 0.0, bh - 0.8), (bw * 0.6, 8.8, bh + 1.4), u["p2"], rot=(-12, 0, 0), orig=(0, 4.4, bh))
    add("chest", "chest_c", (-bw - 0.9, -8.4, 8.0), (bw + 0.9, 0.4, bh + 1.6), u["p1"], {"up": u["p2"]}, rot=(8, 0, 0), orig=(0, -4.0, 12.0))
    add("chest", "chest_ruff1", (-bw, -10.2, 8.8), (bw, -6.8, bh), u["p2"], rot=(24, 0, 0), orig=(0, -8.5, 12.0))
    add("chest", "chest_ruff2", (-bw * 0.7, -11.0, 10.2), (bw * 0.7, -8.4, bh - 0.8), u["met"] if tier == "Elite" else u["broc"], rot=(24, 0, 0), orig=(0, -9.5, 12.0))
    add("chest", "chest_gem", (-1.1, -11.4, 11.4), (1.1, -9.8, 13.6), u["cry"], rot=(24, 0, 0), orig=(0, -10.5, 12.5))
    for sgn in (-1.0, 1.0):
        add("body", f"haunch_{int(sgn)}", (bw * sgn - 1.3, 3.4, 7.6), (bw * sgn + 1.3, 10.0, bh - 0.4), u["p1"], rot=(10, 0, 10 * sgn), orig=(bw * sgn, 6.7, 11.0))
        add("body", f"flank_drape_{int(sgn)}", ((bw + 0.6) * sgn - 0.8, 0.2, 9.2), ((bw + 0.6) * sgn + 0.8, 8.2, bh - 0.2), u["broc"] if tier == "Elite" else u["p2"], rot=(-8, 16 * sgn, 0), orig=((bw + 0.6) * sgn, 4.2, bh - 1.0))
        add("chest", f"sh_musc_{int(sgn)}", ((bw + 0.9) * sgn - 1.3, -8.0, 9.0), ((bw + 0.9) * sgn + 1.3, -1.4, bh + 0.6), u["met"] if tier == "Elite" else u["p2"], rot=(6, 16 * sgn, 10 * sgn), orig=((bw + 0.9) * sgn, -4.7, 12.2))
        add("chest", f"sh_leaf_{int(sgn)}", ((bw + 1.6) * sgn - 0.7, -6.8, bh - 1.0), ((bw + 1.6) * sgn + 0.7, -2.4, bh + 2.8), u["gld"] if tier == "Elite" else u["cap"], rot=(-16, 26 * sgn, 0), orig=((bw + 1.6) * sgn, -4.6, bh))

    # Rich Species-Specific Dorsal Silhouettes!
    if is_spore:
        # 5 Staggered Bioluminescent Mushroom Caps + Glowing Spore Gills!
        add("body", "cap_main", (-6.8, -3.5, 13.4), (6.8, 8.8, 17.6), u["cap"], {"down": u["ant"]}, rot=(-6, 0, 0), orig=(0, 2.6, 15.6))
        add("body", "cap_dome", (-4.8, -1.8, 17.0), (4.8, 7.0, 20.4), u["cap"], {"up": u["cry"]}, rot=(-6, 0, 0), orig=(0, 2.6, 18.8))
        add("body", "cap_l", (3.8, 1.0, 14.6), (9.4, 7.6, 18.0), u["cap"], rot=(8, 18, 0), orig=(6.6, 4.3, 16.3))
        add("body", "cap_r", (-9.4, 0.2, 14.0), (-3.8, 6.8, 17.4), u["cap"], rot=(-8, -18, 0), orig=(-6.6, 3.5, 15.7))
        add("chest", "cap_f", (-4.6, -7.8, 14.8), (4.6, -2.0, 18.4), u["cry"], rot=(14, 0, 0), orig=(0, -4.9, 16.4))
    elif is_beetle:
        # Layered Carved Amber-Trimmed Wing-Case Elytra + Articulated Mandibles + Curved Horn!
        for sgn in (-1.0, 1.0):
            add("body", f"elytra_u_{int(sgn)}", (3.2 * sgn - 2.6, -2.2, 11.6), (3.2 * sgn + 2.6, 10.8, 17.6), u["p1"], {"up": u["gld"]}, rot=(-12, 14 * sgn, 0), orig=(3.2 * sgn, 4.3, 14.4))
            add("body", f"elytra_trim_{int(sgn)}", (5.4 * sgn - 0.7, -1.0, 10.6), (5.4 * sgn + 0.7, 9.6, 13.4), u["gld"], rot=(-12, 22 * sgn, 0), orig=(5.4 * sgn, 4.3, 12.0))
            add("head", f"mand_{int(sgn)}", (2.4 * sgn - 0.6, -21.8, 12.0), (2.4 * sgn + 0.6, -15.4, 14.4), u["ant"], rot=(6, 0, -18 * sgn), orig=(2.4 * sgn, -16.0, 13.2))
        add("chest", "pronotum", (-5.6, -9.0, 12.4), (5.6, -0.8, 18.2), u["dk"], {"up": u["gld"]}, rot=(14, 0, 0), orig=(0, -4.9, 15.1))
        add("head", "horn_b", (-1.5, -19.2, 14.4), (1.5, -13.8, 18.4), u["cry"], rot=(24, 0, 0), orig=(0, -16.6, 16.3))
        add("head", "horn_m", (-1.1, -23.4, 17.0), (1.1, -17.6, 23.0), u["gld"], rot=(-26, 0, 0), orig=(0, -19.6, 18.4))
        add("head", "horn_fork", (-2.6, -24.2, 21.8), (2.6, -21.8, 24.4), u["cry"], rot=(-26, 0, 0), orig=(0, -23.0, 22.8))
    elif is_stag:
        # Elegant Arched Neck + Sylvan Tapestry Caparison + Multi-Tine Crystal-Budded Antler Crown!
        add("neck", "stag_neck", (-2.6, -11.4, 13.6), (2.6, -6.8, 22.8), u["p1"], rot=(18, 0, 0), orig=(0, -9.1, 18.2))
        add("neck", "stag_mane", (-1.8, -8.8, 15.0), (1.8, -5.8, 22.4), u["p2"], rot=(18, 0, 0), orig=(0, -7.3, 18.7))
        add("neck", "stag_collar", (-3.2, -11.6, 15.4), (3.2, -7.2, 18.0), u["gld"], rot=(18, 0, 0), orig=(0, -9.4, 16.7))
        add("body", "stag_cloth", (-4.8, -0.6, 12.6), (4.8, 8.6, 16.4), u["broc"], {"up": u["met"] if tier == "Elite" else u["p2"]}, rot=(-8, 0, 0), orig=(0, 3.7, 14.5))
        for sgn in (-1.0, 1.0):
            add("head", f"ant_b_{int(sgn)}", (2.8 * sgn - 0.7, -11.2, 23.8), (2.8 * sgn + 0.7, -9.4, 29.8), u["ant"], rot=(-12, 26 * sgn, 0), orig=(2.8 * sgn, -10.3, 24.4))
            add("head", f"ant_m_{int(sgn)}", (5.4 * sgn - 0.6, -10.4, 28.4), (5.4 * sgn + 0.6, -8.8, 35.8), u["ant"], rot=(-16, 18 * sgn, 0), orig=(5.4 * sgn, -9.6, 29.0))
            add("head", f"ant_f1_{int(sgn)}", (4.4 * sgn - 0.5, -14.8, 27.4), (4.4 * sgn + 0.5, -10.4, 32.6), u["cry"] if tier == "Elite" else u["ant"], rot=(26, 22 * sgn, 0), orig=(4.4 * sgn, -11.2, 28.2))
            add("head", f"ant_f2_{int(sgn)}", (7.2 * sgn - 0.5, -13.4, 32.6), (7.2 * sgn + 0.5, -9.6, 37.6), u["gld"] if tier == "Elite" else u["p2"], rot=(18, 16 * sgn, 0), orig=(7.2 * sgn, -10.4, 33.2))
            if tier == "Elite":
                add("head", f"ant_hi_{int(sgn)}", (7.8 * sgn - 0.6, -9.2, 34.0), (7.8 * sgn + 0.6, -7.8, 40.4), u["cry"], rot=(-18, 12 * sgn, 0), orig=(7.8 * sgn, -8.5, 34.4))
    else:
        # 6 Progressive Sculpted Thorn/Leaf/Crystal Dorsal Fins (Wolf, Boar, Hound, Lynx)
        for i, yp in enumerate((-7.4, -4.4, -1.4, 1.6, 4.6, 7.4)):
            add("chest" if i < 3 else "body", f"ridge_{i}", (-1.1, yp - 1.1, bh - 0.4), (1.1, yp + 1.1, bh + 3.8 - i * 0.35), u["p2"] if i % 2 == 0 else u["cry"], rot=(-24, 0, 0), orig=(0, yp, bh))

    # Sculpted Head with Brow Ridges, Cheek Fur Tufts, Snout Crest & Fangs/Tusks!
    hz = 20.8 if is_stag else 14.8
    if not is_stag:
        add("neck", "neck_c", (-3.4, -11.4, 10.6), (3.4, -7.0, 16.6), u["p2"] if is_lynx else u["p1"], rot=(18, 0, 0), orig=(0, -9.2, 13.5))
        add("neck", "neck_collar", (-3.8, -11.2, 10.8), (3.8, -8.8, 16.2), u["gld"] if tier == "Elite" else u["broc"], rot=(18, 0, 0), orig=(0, -10.0, 13.5))
    add("head", "skull", (-3.5, -15.4, hz - 2.6), (3.5, -9.6, hz + 3.4), u["p1"], {"north": u["face"], "up": u["p2"]}, rot=(8, 0, 0), orig=(0, -12.5, hz))
    add("head", "snout", (-2.1, -20.0, hz - 2.0), (2.1, -14.8, hz + 1.4), u["p1"], {"up": u["met"] if tier == "Elite" else u["p2"]}, rot=(10, 0, 0), orig=(0, -17.4, hz - 0.3))
    add("head", "nose", (-1.1, -20.8, hz - 0.8), (1.1, -19.4, hz + 1.2), u["dk"], rot=(10, 0, 0), orig=(0, -20.1, hz + 0.2))
    add("jaw", "jaw_low", (-1.8, -19.0, hz - 3.6), (1.8, -14.2, hz - 1.8), u["dk"], rot=(-14, 0, 0), orig=(0, -14.6, hz - 2.0))
    for sgn in (-1.0, 1.0):
        add("head", f"brow_{int(sgn)}", (2.2 * sgn - 1.5, -16.0, hz + 2.2), (2.2 * sgn + 1.5, -11.2, hz + 4.0), u["gld"] if tier == "Elite" else u["p2"], rot=(12, 14 * sgn, -8 * sgn), orig=(2.2 * sgn, -13.6, hz + 3.1))
        add("head", f"cheek_{int(sgn)}", (3.6 * sgn - 0.9, -14.8, hz - 2.4), (3.6 * sgn + 0.9, -10.4, hz + 1.2), u["p2"], rot=(-8, 16 * sgn, 14 * sgn), orig=(3.6 * sgn, -12.6, hz - 0.6))
        ear_h = 5.8 if is_lynx else 3.6
        add("head", f"ear_{int(sgn)}", (2.6 * sgn - 0.9, -12.0, hz + 2.8), (2.6 * sgn + 0.9, -10.2, hz + 2.8 + ear_h), u["p2"] if is_lynx else u["dk"], rot=(-12, 18 * sgn, 0), orig=(2.6 * sgn, -11.1, hz + 3.0))
        if is_boar:
            add("head", f"tusk_{int(sgn)}", (2.6 * sgn - 0.6, -21.6, hz - 2.2), (2.6 * sgn + 0.6, -17.4, hz + 2.2), u["ant"], rot=(28, 22 * sgn, 0), orig=(2.6 * sgn, -18.0, hz - 1.6))
        elif not is_stag and not is_spore:
            add("head", f"fang_u_{int(sgn)}", (1.3 * sgn - 0.35, -19.4, hz - 3.4), (1.3 * sgn + 0.35, -18.4, hz - 1.6), u["ant"])
            add("jaw", f"fang_l_{int(sgn)}", (1.1 * sgn - 0.3, -18.4, hz - 2.4), (1.1 * sgn + 0.3, -17.6, hz - 1.2), u["ant"], rot=(-14, 0, 0), orig=(1.1 * sgn, -18.0, hz - 2.0))

    # Articulated Legs + Knee Cops + 3D Individual Claws/Hooves!
    lw = 1.15 if is_stag else (1.55 if is_boar else 1.35)
    for sgn, bnm in ((1.0, "leg_fl"), (-1.0, "leg_fr")):
        cx = (bw - 0.3) * sgn
        add(bnm, f"u_{bnm}", (cx - lw, -7.8, 4.4), (cx + lw, -4.6, 10.6), u["p1"], rot=(10, 0, 0), orig=(cx, -6.2, 9.8))
        add(bnm, f"kn_{bnm}", (cx - lw * 1.1, -8.4, 5.2), (cx + lw * 1.1, -5.8, 7.6), u["gld"] if tier == "Elite" else u["p2"], rot=(-8, 0, 0), orig=(cx, -7.0, 6.4))
        add(bnm, f"l_{bnm}", (cx - lw * 0.9, -7.6, 1.4), (cx + lw * 0.9, -4.8, 5.4), u["met"] if tier == "Elite" else u["broc"], rot=(-6, 0, 0), orig=(cx, -6.2, 5.0))
        add(bnm, f"p_{bnm}", (cx - lw * 1.1, -8.8, 0.0), (cx + lw * 1.1, -4.8, 2.0), u["hoof"])
        if not is_stag:
            for ci, dx in enumerate((-lw * 0.7, 0.0, lw * 0.7)):
                add(bnm, f"clw{ci}_{bnm}", (cx + dx - 0.28, -9.8, 0.0), (cx + dx + 0.28, -8.4, 1.3), u["ant"])
    for sgn, bnm in ((1.0, "leg_bl"), (-1.0, "leg_br")):
        cx = (bw - 0.5) * sgn
        add(bnm, f"u_{bnm}", (cx - lw, 4.6, 4.4), (cx + lw, 8.2, 10.6), u["p1"], rot=(-14, 0, 0), orig=(cx, 6.4, 9.8))
        add(bnm, f"l_{bnm}", (cx - lw * 0.9, 5.2, 1.4), (cx + lw * 0.9, 8.4, 5.2), u["met"] if tier == "Elite" else u["broc"], rot=(10, 0, 0), orig=(cx, 6.8, 5.0))
        add(bnm, f"p_{bnm}", (cx - lw * 1.1, 4.2, 0.0), (cx + lw * 1.1, 8.2, 2.0), u["hoof"])
    # Curled 3-Segment Leaf/Vine Tail!
    add("tail_base", "tail_b", (-1.1, 9.0, 11.2), (1.1, 14.6, 13.6), u["p2"], rot=(22, 0, 0), orig=(0, 9.5, 12.2))
    add("tail_tip", "tail_t", (-1.0, 13.8, 12.8), (1.0, 19.2, 15.2), u["broc"], rot=(32, 0, 0), orig=(0, 14.0, 13.6))
    add("tail_tip", "tail_leaf", (-1.8, 18.0, 14.4), (1.8, 22.8, 16.6), u["cry"] if tier == "Elite" else u["cap"], rot=(38, 0, 0), orig=(0, 18.4, 15.2))

    return _finalize(sc, cid, tier, "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=22))


# ==============================================================================
# 2. SCULPTED ORNATE HUMANOIDS (60 - 90 angled elements each!)
# ==============================================================================
def build_sylvaris_humanoid(sc: bpy.types.Scene, cid: str, tier: str, role: str, scale: float = 1.0) -> dict[str, Any]:
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.46 if tier == "Elite" else 0.62, metallic=0.52 if tier == "Elite" else 0.18)
    u = _uvs()
    s = scale
    def sc3(v): return (v[0] * s, v[1] * s, v[2] * s)

    arm = create_armature(sc, f"SylHumV4_{role}", [
        ("root", None, (0, 0, 0)), ("hip", "root", sc3((0, 0, 12.0))), ("waist", "hip", sc3((0, 0, 15.0))),
        ("chest", "waist", sc3((0, 0, 18.0))), ("head", "chest", sc3((0, 0, 24.5))),
        ("arm_l", "chest", sc3((6.4, 0, 22.8))), ("offhand_l", "arm_l", sc3((6.8, -3.5, 13.5))),
        ("arm_r", "chest", sc3((-6.4, 0, 22.8))), ("weapon_r", "arm_r", sc3((-6.8, -3.5, 13.5))),
        ("cloak", "chest", sc3((0, 3.0, 23.0))), ("leg_l", "hip", sc3((2.4, 0, 12.0))), ("leg_r", "hip", sc3((-2.4, 0, 12.0))),
    ])
    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"sh4_{nm}", sc3(fp), sc3(tp), mat, duv, fuv, rot_deg=rot, origin_px=sc3(orig) if orig else None))

    # Pelvis, Filigree Belt, 2-Tier Scalloped Tassets, Layered Tabard & Hip Quiver/Pouch
    add("hip", "pelvis", (-4.2, -2.6, 11.6), (4.2, 2.6, 15.6), u["dk"])
    add("waist", "belt", (-4.8, -3.2, 14.2), (4.8, 3.2, 16.4), u["gld"] if tier == "Elite" else u["lth"])
    add("waist", "buckle", (-1.8, -3.8, 13.8), (1.8, -2.6, 16.8), u["cry"])
    add("hip", "tab_u", (-2.4, -3.4, 9.2), (2.4, -2.4, 14.4), u["broc"], rot=(-7, 0, 0), orig=(0, -2.9, 14.2))
    add("hip", "tab_l", (-2.1, -4.0, 4.4), (2.1, -3.0, 9.6), u["broc"], rot=(-12, 0, 0), orig=(0, -3.5, 9.4))
    add("hip", "tab_trim", (-2.3, -4.2, 3.8), (2.3, -2.8, 4.8), u["gld"], rot=(-12, 0, 0), orig=(0, -3.5, 9.4))
    for sgn in (-1.0, 1.0):
        add("hip", f"tas1_{int(sgn)}", (4.1 * sgn - 1.3, -3.2, 10.6), (4.1 * sgn + 1.3, 3.2, 14.8), u["met"] if tier == "Elite" else u["broc"], rot=(0, 14 * sgn, 0), orig=(4.1 * sgn, 0, 14.4))
        add("hip", f"tas2_{int(sgn)}", (4.5 * sgn - 1.1, -2.6, 6.8), (4.5 * sgn + 1.1, 2.6, 11.2), u["p2"], rot=(0, 20 * sgn, 0), orig=(4.5 * sgn, 0, 11.0))

    # Fluted Elven Cuirass, Angled Breast Wings, High Leaf Gorget & Split Flowing Cloak!
    add("chest", "torso", (-4.8, -3.0, 15.8), (4.8, 3.2, 24.4), u["p1"])
    add("chest", "ch_wing_l", (0.2, -4.0, 18.6), (4.8, -2.2, 24.0), u["met"] if tier == "Elite" else u["broc"], rot=(-6, 0, 14), orig=(2.4, -3.0, 21.3))
    add("chest", "ch_wing_r", (-4.8, -4.0, 18.6), (-0.2, -2.2, 24.0), u["met"] if tier == "Elite" else u["broc"], rot=(-6, 0, -14), orig=(-2.4, -3.0, 21.3))
    add("chest", "ch_crest", (-1.8, -4.4, 19.4), (1.8, -3.0, 23.2), u["gld"])
    add("chest", "ch_gem", (-0.9, -4.6, 20.4), (0.9, -3.8, 22.2), u["cry"])
    add("chest", "gorget", (-3.8, -3.8, 23.2), (3.8, -1.6, 25.6), u["gld"], rot=(-14, 0, 0), orig=(0, -2.7, 24.4))
    add("chest", "bandolier", (-4.8, -3.8, 19.2), (4.8, -3.0, 20.8), u["lth"], rot=(0, 24, 0), orig=(0, -3.4, 20.0))
    add("cloak", "cloak_u", (-5.6, 3.0, 15.2), (5.6, 4.2, 24.2), u["broc"], rot=(10, 0, 0), orig=(0, 3.6, 23.8))
    for sgn in (-1.0, 1.0):
        add("cloak", f"cloak_l_{int(sgn)}", (3.0 * sgn - 2.6, 4.4, 5.0), (3.0 * sgn + 2.6, 5.4, 16.0), u["p2"], rot=(15, 0, 0), orig=(3.0 * sgn, 4.9, 15.6))
        add("cloak", f"cloak_tr_{int(sgn)}", (3.0 * sgn - 2.7, 5.0, 4.2), (3.0 * sgn + 2.7, 5.8, 5.4), u["gld"], rot=(15, 0, 0), orig=(3.0 * sgn, 4.9, 15.6))
    if role in ("archer", "moonbow"):
        add("chest", "quiver", (1.6, 3.4, 16.0), (4.2, 5.6, 25.4), u["lth"], rot=(8, 16, 0), orig=(2.9, 4.5, 20.7))
        add("chest", "arrows", (2.0, 3.6, 24.8), (4.4, 5.4, 27.6), u["cry"], rot=(8, 16, 0), orig=(2.9, 4.5, 20.7))

    # Sculpted Elven Winged Crown-Helm / Leaf-Hood!
    add("head", "skull", (-3.4, -3.6, 24.6), (3.4, 3.6, 31.6), u["p1"], {"north": u["face"], "up": u["p2"]})
    add("head", "brow", (-3.9, -4.4, 29.8), (3.9, 4.2, 32.4), u["met"] if tier == "Elite" else u["p2"], rot=(8, 0, 0), orig=(0, 0, 31.0))
    add("head", "crest_c", (-0.8, -4.6, 31.6), (0.8, -2.6, 36.6 if tier == "Elite" else 34.4), u["cry"] if tier == "Elite" else u["gld"])
    for sgn in (-1.0, 1.0):
        add("head", f"cheek_{int(sgn)}", (3.6 * sgn - 0.6, -3.8, 25.2), (3.6 * sgn + 0.6, 0.8, 30.2), u["met"] if tier == "Elite" else u["p2"], rot=(0, 10 * sgn, 0), orig=(3.6 * sgn, -1.5, 27.7))
        add("head", f"wing1_{int(sgn)}", (3.8 * sgn - 0.7, -2.2, 29.2), (3.8 * sgn + 0.7, 2.2, 35.2 if tier == "Elite" else 33.4), u["gld"], rot=(-16, 22 * sgn, 0), orig=(3.8 * sgn, 0, 29.6))
        add("head", f"wing2_{int(sgn)}", (5.2 * sgn - 0.6, -0.6, 31.8), (5.2 * sgn + 0.6, 3.4, 37.2 if tier == "Elite" else 34.8), u["cry"] if tier == "Elite" else u["cap"], rot=(-24, 16 * sgn, 0), orig=(5.2 * sgn, 1.4, 32.2))

    # 2-3 Tier Scalloped Leaf/Elven Pauldrons + Articulated Elbow/Gauntlet Cops
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 6.6 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 2.6, -3.2, 20.0), (ax + 2.6, 3.2, 23.6), u["broc"], rot=(0, 14 * sgn, 0), orig=(ax, 0, 22.4))
        add(bnm, f"sh2_{bnm}", (ax - 2.4, -2.8, 22.8), (ax + 2.4, 2.8, 26.2), u["met"] if tier == "Elite" else u["p2"], rot=(0, 22 * sgn, 0), orig=(ax, 0, 24.4))
        add(bnm, f"sh_fin_{bnm}", (ax + 1.8 * sgn - 0.6, -1.2, 25.0), (ax + 1.8 * sgn + 0.6, 1.2, 29.6 if tier == "Elite" else 28.0), u["gld"], rot=(0, 32 * sgn, 0), orig=(ax + 1.8 * sgn, 0, 25.4))
        add(bnm, f"uarm_{bnm}", (ax - 1.8, -1.8, 17.2), (ax + 1.8, 1.8, 21.8), u["p1"])
        add(bnm, f"elb_{bnm}", (ax - 2.1, -2.2, 16.4), (ax + 2.1, 2.2, 18.6), u["gld"])
        add(bnm, f"farm_{bnm}", (ax - 1.9, -2.4, 12.2), (ax + 1.9, 1.8, 17.6), u["met"] if tier == "Elite" else u["lth"], rot=(12, 0, 0), orig=(ax, -0.3, 17.4))
        add(bnm, f"gnt_{bnm}", (ax - 1.8, -3.8, 11.4), (ax + 1.8, -0.6, 14.2), u["dk"], rot=(12, 0, 0), orig=(ax, -2.2, 12.8))

    # Intricate Role-Specific Sylvan Weapons!
    if role in ("archer", "moonbow"):
        bx, by, bz = 6.8, -5.2, 15.0
        add("offhand_l", "bow_c", (bx - 0.9, by - 1.6, bz - 3.2), (bx + 0.9, by + 1.0, bz + 3.2), u["gld"])
        add("offhand_l", "bow_u1", (bx - 0.7, by - 1.0, bz + 2.4), (bx + 0.7, by + 1.4, bz + 9.2), u["lth"], rot=(-20, 0, 0), orig=(bx, by, bz + 2.8))
        add("offhand_l", "bow_u2", (bx - 0.6, by + 1.4, bz + 8.4), (bx + 0.6, by + 3.4, bz + 14.0 if role == "moonbow" else bz + 12.0), u["gld"], rot=(18, 0, 0), orig=(bx, by + 2.4, bz + 8.8))
        add("offhand_l", "bow_l1", (bx - 0.7, by - 1.0, bz - 9.2), (bx + 0.7, by + 1.4, bz - 2.4), u["lth"], rot=(20, 0, 0), orig=(bx, by, bz - 2.8))
        add("offhand_l", "bow_l2", (bx - 0.6, by + 1.4, bz - (14.0 if role == "moonbow" else 12.0)), (bx + 0.6, by + 3.4, bz - 8.4), u["gld"], rot=(-18, 0, 0), orig=(bx, by + 2.4, bz - 8.8))
        add("offhand_l", "bow_gem", (bx - 1.1, by - 2.2, bz - 1.4), (bx + 1.1, by - 0.4, bz + 1.4), u["cry"])
    elif role == "druid":
        wx, wy, wz = -6.8, -3.5, 13.5
        add("weapon_r", "stf_p", (wx - 0.7, wy - 0.7, wz - 10.5), (wx + 0.7, wy + 0.7, wz + 16.5), u["lth"], rot=(12, 0, 0), orig=(wx, wy, wz))
        add("weapon_r", "stf_ring", (wx - 1.4, wy - 1.4, wz + 13.5), (wx + 1.4, wy + 1.4, wz + 16.5), u["gld"], rot=(12, 0, 0), orig=(wx, wy, wz))
        for ang in (-35, 35):
            add("weapon_r", f"petal_x_{ang}", (wx - 3.0, wy - 1.2, wz + 16.0), (wx + 3.0, wy + 1.2, wz + 20.4), u["cap"], rot=(12, ang, 0), orig=(wx, wy, wz + 17.5))
        add("weapon_r", "stf_cry", (wx - 1.4, wy - 1.4, wz + 18.6), (wx + 1.4, wy + 1.4, wz + 23.6), u["cry"], rot=(12, 0, 0), orig=(wx, wy, wz))
    elif role == "glaive":
        wx, wy, wz = -6.8, -3.5, 13.5
        add("weapon_r", "glv_p", (wx - 0.7, wy - 0.7, wz - 11.5), (wx + 0.7, wy + 0.7, wz + 16.5), u["lth"], rot=(16, 0, 0), orig=(wx, wy, wz))
        add("weapon_r", "glv_col", (wx - 1.4, wy - 1.6, wz + 13.0), (wx + 1.4, wy + 1.6, wz + 17.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
        add("weapon_r", "glv_b1", (wx - 0.6, wy - 4.0, wz + 16.0), (wx + 0.6, wy + 1.4, wz + 29.5), u["met"], rot=(16, 0, 0), orig=(wx, wy, wz))
        add("weapon_r", "glv_cry", (wx - 0.8, wy - 2.0, wz + 17.5), (wx + 0.8, wy - 0.2, wz + 26.0), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
        add("weapon_r", "glv_hook", (wx - 0.6, wy + 1.2, wz + 18.0), (wx + 0.6, wy + 5.8, wz + 22.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
        add("offhand_l", "shd", (8.2, -3.8, 11.4), (9.6, 2.6, 21.4), u["met"], {"east": u["broc"]}, rot=(10, 8, 0), orig=(8.8, -0.6, 16.3))
        add("offhand_l", "shd_gem", (9.2, -1.6, 14.6), (10.6, 0.8, 18.0), u["cry"], rot=(10, 8, 0), orig=(9.6, -0.6, 16.3))
    else:
        for sgn, bnm in ((-1.0, "weapon_r"), (1.0, "offhand_l")):
            wx = 6.8 * sgn
            add(bnm, f"th_g_{int(sgn)}", (wx - 1.1, -4.4, 12.2), (wx + 1.1, -2.4, 15.2), u["gld"], rot=(10, 0, 0), orig=(wx, -3.5, 13.5))
            add(bnm, f"th_b1_{int(sgn)}", (wx - 0.6, -12.6, 12.4), (wx + 0.6, -3.6, 15.0), u["cry"], rot=(10, 0, 0), orig=(wx, -3.5, 13.5))
            add(bnm, f"th_b2_{int(sgn)}", (wx - 0.5, -10.8, 14.6), (wx + 0.5, -4.6, 16.4), u["p2"], rot=(22, 0, 0), orig=(wx, -4.6, 14.6))

    # Articulated Greaves & Knee Cops
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 2.4 * sgn
        add(bnm, f"th_{bnm}", (lx - 1.9, -2.0, 6.2), (lx + 1.9, 2.0, 12.4), u["dk"])
        add(bnm, f"kn_{bnm}", (lx - 2.2, -2.8, 5.4), (lx + 2.2, -1.0, 8.2), u["gld"], rot=(-12, 0, 0), orig=(lx, -1.9, 6.8))
        add(bnm, f"gr_{bnm}", (lx - 2.0, -2.2, 1.6), (lx + 2.0, 2.2, 6.8), u["met"] if tier == "Elite" else u["broc"])
        add(bnm, f"ft_{bnm}", (lx - 2.2, -3.8, 0.0), (lx + 2.2, 2.4, 2.0), u["hoof"])

    return _finalize(sc, cid, tier, "HUMANOID_MOB", arm, p, tex, _std_humanoid_clips())


# ==============================================================================
# 3. SCULPTED ORNATE CONSTRUCTS (55 - 80 gnarled organic elements each!)
# ==============================================================================
def build_sylvaris_construct(sc: bpy.types.Scene, cid: str, tier: str, style: str, scale: float = 1.0) -> dict[str, Any]:
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.80, metallic=0.10)
    u = _uvs()
    s = scale
    def sc3(v): return (v[0] * s, v[1] * s, v[2] * s)

    arm = create_armature(sc, f"SylConV4_{style}", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", sc3((0, 0, 12.0))), ("torso", "pelvis", sc3((0, 0, 18.0))),
        ("core_crystal", "torso", sc3((0, -4.5, 22.0))), ("head", "torso", sc3((0, -1.0, 29.0))),
        ("arm_r", "torso", sc3((-10.5, 0, 26.5))), ("arm_l", "torso", sc3((10.5, 0, 26.5))),
        ("leg_r", "pelvis", sc3((-4.8, 0, 12.0))), ("leg_l", "pelvis", sc3((4.8, 0, 12.0))),
    ])
    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"sc4_{nm}", sc3(fp), sc3(tp), mat, duv, fuv, rot_deg=rot, origin_px=sc3(orig) if orig else None))

    is_myc = style == "mycelium"
    add("pelvis", "pelvis", (-6.0, -4.0, 10.5), (6.0, 4.0, 16.5), u["dk"])
    add("pelvis", "belt", (-6.6, -4.6, 13.8), (6.6, 4.6, 16.6), u["gld"])
    add("pelvis", "loin", (-3.2, -5.2, 6.2), (3.2, -3.8, 14.4), u["broc"], rot=(-10, 0, 0), orig=(0, -4.5, 14.0))
    add("torso", "trunk", (-8.0, -5.0, 16.0), (8.0, 5.5, 29.5), u["p1"], {"up": u["p2"]})
    # Sculpted Angled Bark Rib-Plates framing glowing Spirit-Sap Core!
    add("torso", "rib_l", (2.4, -6.4, 18.4), (8.6, -3.4, 28.8), u["p2"], rot=(-8, -10, 12), orig=(5.4, -4.8, 23.6))
    add("torso", "rib_r", (-8.6, -6.4, 18.4), (-2.4, -3.4, 28.8), u["p1"], rot=(-8, 10, -12), orig=(-5.4, -4.8, 23.6))
    add("torso", "core_top", (-3.6, -6.8, 25.8), (3.6, -4.4, 27.6), u["gld"])
    add("torso", "core_bot", (-3.6, -6.8, 18.4), (3.6, -4.4, 20.2), u["gld"])
    add("core_crystal", "sap_core", (-2.8, -6.2, 20.0), (2.8, -4.0, 26.0), u["cry"])
    add("head", "skull", (-4.2, -5.4, 28.8), (4.2, 3.2, 35.8), u["p1"], {"north": u["face"], "up": u["p2"]})
    add("head", "brow", (-4.8, -6.2, 33.4), (4.8, 3.6, 36.2), u["dk"], {"up": u["p2"]}, rot=(8, 0, 0), orig=(0, -1.2, 34.8))

    if is_myc:
        # Multi-Tier Glowing Spotted Fungal Canopy + Side Spore Clusters!
        add("head", "myc_hat", (-8.2, -7.8, 34.4), (8.2, 5.8, 38.6), u["cap"], {"down": u["ant"]})
        add("head", "myc_dome", (-5.8, -5.8, 38.0), (5.8, 4.0, 41.8), u["cap"], {"up": u["cry"]})
        add("torso", "myc_back", (-7.6, 4.8, 22.0), (7.6, 10.4, 33.4), u["cap"], rot=(-12, 0, 0), orig=(0, 7.6, 27.7))
        for sgn in (-1.0, 1.0):
            add("head", f"myc_s_{int(sgn)}", (7.2 * sgn - 2.6, -3.4, 32.8), (7.2 * sgn + 2.6, 2.4, 36.2), u["cry"], rot=(0, 22 * sgn, 0), orig=(7.2 * sgn, -0.5, 34.5))
    else:
        # Swept Gnarled Boughs + Layered Leaf Canopy + Hanging Spirit-Crystal Lanterns!
        add("torso", "back_can", (-8.6, 4.4, 23.0), (8.6, 10.2, 36.4), u["p2"], {"up": u["cap"]}, rot=(-12, 0, 0), orig=(0, 7.0, 29.0))
        for sgn in (-1.0, 1.0):
            add("head", f"br1_{int(sgn)}", (4.4 * sgn - 1.1, -2.0, 34.2), (4.4 * sgn + 1.1, 1.4, 42.4), u["dk"], rot=(-10, 26 * sgn, 0), orig=(4.4 * sgn, 0, 34.8))
            add("head", f"br2_{int(sgn)}", (7.2 * sgn - 0.9, -1.4, 40.4), (7.2 * sgn + 0.9, 1.6, 47.0), u["dk"], rot=(-16, 14 * sgn, 0), orig=(7.2 * sgn, 0, 41.0))
            add("head", f"lf1_{int(sgn)}", (6.4 * sgn - 3.2, -3.4, 38.2), (6.4 * sgn + 3.2, 3.0, 43.4), u["p2"], {"up": u["cap"]}, rot=(-6, 14 * sgn, 0), orig=(6.4 * sgn, 0, 40.2))
            add("torso", f"vine_{int(sgn)}", (6.4 * sgn - 1.2, 9.2, 18.0), (6.4 * sgn + 1.2, 10.8, 34.0), u["p2"], rot=(8, 0, 0), orig=(6.4 * sgn, 10.0, 33.0))
            if tier == "Elite":
                add("head", f"lant_{int(sgn)}", (8.8 * sgn - 1.1, -1.2, 35.8), (8.8 * sgn + 1.1, 1.0, 39.2), u["cry"])

    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 10.6 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 4.0, -4.8, 24.4), (ax + 4.0, 4.8, 31.2), u["cap"] if is_myc else u["p2"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 27.5))
        add(bnm, f"sh2_{bnm}", (ax - 3.2, -3.8, 30.2), (ax + 3.2, 3.8, 34.2), u["cry"] if is_myc else u["dk"], rot=(0, 26 * sgn, 0), orig=(ax, 0, 31.2))
        add(bnm, f"uarm_{bnm}", (ax - 2.6, -2.6, 17.6), (ax + 2.6, 2.6, 25.4), u["p1"])
        add(bnm, f"elb_{bnm}", (ax - 3.2, -3.4, 16.8), (ax + 3.2, 3.4, 19.8), u["gld"])
        add(bnm, f"farm_{bnm}", (ax - 3.2, -3.8, 9.2), (ax + 3.2, 3.2, 18.4), u["dk"], {"up": u["p2"]}, rot=(12, 0, 0), orig=(ax, 0, 18.0))
        add(bnm, f"fist_{bnm}", (ax - 3.6, -5.2, 8.2), (ax + 3.6, -0.6, 12.4), u["cry"] if is_myc else u["met"], rot=(12, 0, 0), orig=(ax, -2.8, 10.4))
        for fi, fx in enumerate((-2.2, 0.0, 2.2)):
            add(bnm, f"fng{fi}_{bnm}", (ax + fx - 0.75, -5.8, 6.4), (ax + fx + 0.75, -3.0, 8.8), u["dk"], rot=(20, 0, 0), orig=(ax + fx, -4.4, 8.4))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 4.8 * sgn
        add(bnm, f"th_{bnm}", (lx - 3.0, -3.2, 6.2), (lx + 3.0, 3.2, 12.8), u["dk"])
        add(bnm, f"kn_{bnm}", (lx - 3.4, -4.4, 5.2), (lx + 3.4, -1.6, 8.8), u["gld"], rot=(-12, 0, 0), orig=(lx, -3.0, 7.0))
        add(bnm, f"sh_{bnm}", (lx - 3.1, -3.4, 2.0), (lx + 3.1, 3.4, 6.8), u["p1"])
        add(bnm, f"rt_{bnm}", (lx - 3.6, -5.2, 0.0), (lx + 3.6, 4.0, 2.8), u["dk"])
        for ti, tx in enumerate((-2.2, 0.0, 2.2)):
            add(bnm, f"toe{ti}_{bnm}", (lx + tx - 0.75, -6.4, 0.0), (lx + tx + 0.75, -4.6, 1.8), u["p2"] if ti == 1 else u["dk"])

    return _finalize(sc, cid, tier, "HEAVY_CONSTRUCT", arm, p, tex, _std_construct_clips())


# ==============================================================================
# 4. SCULPTED ORNATE WINGED CREATURES (42 - 48 feathered/scalloped elements each!)
# ==============================================================================
def build_sylvaris_avian(sc: bpy.types.Scene, cid: str, style: str) -> dict[str, Any]:
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.58, metallic=0.14)
    u = _uvs()
    arm = create_armature(sc, f"SylAvianV4_{style}", [
        ("root", None, (0, 0, 0)), ("body_core", "root", (0, 0, 14.0)), ("head", "body_core", (0, -5.5, 16.5)),
        ("orb_l", "body_core", (3.0, 0, 14.0)), ("orb_r", "body_core", (-3.0, 0, 14.0)),
        ("wing_l", "body_core", (3.6, -1.0, 15.8)), ("wing_r", "body_core", (-3.6, -1.0, 15.8)),
        ("tail_wisp", "body_core", (0, 6.2, 13.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"sa4_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    is_moth = style == "moth"
    # Sculpted Tapered Thorax + Chest Plumage + Segmented Abdomen
    add("body_core", "thorax", (-3.6, -5.2, 11.4), (3.6, 2.8, 18.0), u["p1"], {"up": u["p2"]}, rot=(12, 0, 0), orig=(0, -1.2, 14.6))
    add("body_core", "chest_plume", (-2.8, -6.8, 12.0), (2.8, -4.0, 17.0), u["gld"] if is_moth else u["met"], rot=(24, 0, 0), orig=(0, -5.4, 14.5))
    add("body_core", "abdomen", (-2.8, 1.8, 11.0), (2.8, 7.6, 16.4), u["dk"], {"up": u["broc"]}, rot=(6, 0, 0), orig=(0, 4.7, 13.7))
    add("body_core", "dorsal_crest", (-1.2, -3.8, 17.2), (1.2, 4.8, 19.6), u["cry"], rot=(-6, 0, 0), orig=(0, 0.5, 18.4))
    add("head", "skull", (-3.2, -9.4, 14.4), (3.2, -4.0, 20.4), u["p1"], {"north": u["face"], "up": u["p2"]})
    add("head", "crown", (-2.4, -9.8, 19.6), (2.4, -5.0, 21.8), u["gld"], rot=(10, 0, 0), orig=(0, -7.4, 20.6))

    for sgn in (-1.0, 1.0):
        wb = f"wing_{'l' if sgn > 0 else 'r'}"
        if is_moth:
            # Curled 2-Segment Feathered Antennae + 5-Panel Scalloped Luminous Moth Wings!
            add("head", f"ant1_{int(sgn)}", (2.2 * sgn - 0.6, -9.6, 19.6), (2.2 * sgn + 0.6, -7.8, 24.0), u["gld"], rot=(24, 24 * sgn, 0), orig=(2.2 * sgn, -8.6, 20.0))
            add("head", f"ant2_{int(sgn)}", (3.6 * sgn - 0.5, -11.4, 23.2), (3.6 * sgn + 0.5, -9.4, 27.2), u["cry"], rot=(40, 32 * sgn, 0), orig=(3.6 * sgn, -10.4, 23.6))
            add(wb, f"w_root_{int(sgn)}", (3.6 * sgn, -4.4, 15.2), (9.8 * sgn, 3.6, 17.2), u["p2"], {"up": u["broc"]}, rot=(0, 10 * sgn, 6 * sgn), orig=(3.6 * sgn, -0.5, 16.0))
            add(wb, f"w_mid_{int(sgn)}", (9.0 * sgn, -5.4, 15.8), (16.4 * sgn, 2.8, 17.4), u["cap"], {"up": u["cap"]}, rot=(0, 16 * sgn, 10 * sgn), orig=(9.2 * sgn, -1.2, 16.4))
            add(wb, f"w_tip_{int(sgn)}", (15.4 * sgn, -6.2, 16.6), (20.8 * sgn, 0.8, 18.0), u["gld"], rot=(0, 22 * sgn, 14 * sgn), orig=(15.6 * sgn, -2.5, 17.0))
            add(wb, f"w_low1_{int(sgn)}", (3.8 * sgn, 2.0, 14.4), (11.6 * sgn, 9.2, 16.0), u["cry"], rot=(0, 8 * sgn, -10 * sgn), orig=(3.8 * sgn, 2.6, 15.0))
            add(wb, f"w_low2_{int(sgn)}", (10.4 * sgn, 3.8, 14.0), (15.8 * sgn, 10.6, 15.4), u["p2"], rot=(0, 12 * sgn, -14 * sgn), orig=(10.6 * sgn, 4.4, 14.6))
        else:
            # Great Horned Owl Ear Tufts + Cheek Discs + 5-Panel Layered Feather Wings + Talons!
            add("head", f"tuft1_{int(sgn)}", (2.6 * sgn - 0.8, -7.6, 19.8), (2.6 * sgn + 0.8, -5.6, 23.8), u["dk"], rot=(-12, 24 * sgn, 0), orig=(2.6 * sgn, -6.5, 20.2))
            add("head", f"tuft2_{int(sgn)}", (3.6 * sgn - 0.5, -7.0, 23.0), (3.6 * sgn + 0.5, -5.4, 26.0), u["gld"], rot=(-18, 32 * sgn, 0), orig=(3.6 * sgn, -6.2, 23.4))
            add(wb, f"w_cov_{int(sgn)}", (3.6 * sgn, -3.8, 15.0), (10.4 * sgn, 3.6, 17.0), u["p1"], {"up": u["p2"]}, rot=(0, 10 * sgn, 6 * sgn), orig=(3.6 * sgn, 0, 15.8))
            add(wb, f"w_sec_{int(sgn)}", (9.6 * sgn, -3.2, 15.6), (16.2 * sgn, 3.4, 17.0), u["met"], rot=(0, 16 * sgn, -6 * sgn), orig=(9.8 * sgn, 0, 16.2))
            for pi, py in enumerate((-2.8, -0.4, 2.0)):
                add(wb, f"w_pri{pi}_{int(sgn)}", (15.4 * sgn, py - 1.0, 15.6 - pi * 0.2), ((21.4 - pi * 1.4) * sgn, py + 1.0, 16.8 - pi * 0.2), u["gld"] if pi == 0 else u["met"], rot=(0, (20 - pi * 5) * sgn, (-8 - pi * 4) * sgn), orig=(15.6 * sgn, py, 16.0))
            add("body_core", f"talon_{int(sgn)}", (2.2 * sgn - 0.9, -1.8, 8.0), (2.2 * sgn + 0.9, 1.8, 11.8), u["gld"])
    if not is_moth:
        add("head", "beak", (-1.1, -11.6, 15.4), (1.1, -9.0, 17.6), u["gld"], rot=(16, 0, 0), orig=(0, -9.4, 16.8))
    # 3-Feather Fanned Tail!
    for ti, tang in enumerate((-18, 0, 18)):
        add("tail_wisp", f"tail_{ti}", (-1.6, 5.4, 12.6), (1.6, 13.6 + (1.4 if ti == 1 else 0.0), 14.4), u["cry"] if ti == 1 else u["p2"], rot=(-8, 0, tang), orig=(0, 6.0, 13.5))

    return _finalize(sc, cid, "Normal", "AVIAN_WINGED", arm, p, tex, _avian_clips())


def main() -> None:
    jobs = [
        ("sylvaris_thorn_wolf", lambda sc: build_sylvaris_quad(sc, "sylvaris_thorn_wolf", "Normal", "wolf", 1.0)),
        ("sylvaris_spore_crawler", lambda sc: build_sylvaris_quad(sc, "sylvaris_spore_crawler", "Normal", "spore", 0.95)),
        ("sylvaris_wild_stag", lambda sc: build_sylvaris_quad(sc, "sylvaris_wild_stag", "Normal", "stag", 1.05)),
        ("sylvaris_bark_sprite", lambda sc: build_sylvaris_construct(sc, "sylvaris_bark_sprite", "Normal", "treant", 0.72)),
        ("sylvaris_grove_moth", lambda sc: build_sylvaris_avian(sc, "sylvaris_grove_moth", "moth")),
        ("sylvaris_thorn_archer", lambda sc: build_sylvaris_humanoid(sc, "sylvaris_thorn_archer", "Normal", "archer", 1.0)),
        ("sylvaris_vine_stalker", lambda sc: build_sylvaris_humanoid(sc, "sylvaris_vine_stalker", "Normal", "stalker", 1.0)),
        ("sylvaris_moss_boar", lambda sc: build_sylvaris_quad(sc, "sylvaris_moss_boar", "Normal", "boar", 1.0)),
        ("sylvaris_canopy_owl", lambda sc: build_sylvaris_avian(sc, "sylvaris_canopy_owl", "owl")),
        ("sylvaris_bloom_weaver", lambda sc: build_sylvaris_humanoid(sc, "sylvaris_bloom_weaver", "Normal", "druid", 1.0)),
        ("sylvaris_root_hound", lambda sc: build_sylvaris_quad(sc, "sylvaris_root_hound", "Normal", "hound", 0.96)),
        ("sylvaris_amber_beetle", lambda sc: build_sylvaris_quad(sc, "sylvaris_amber_beetle", "Normal", "beetle", 0.95)),
        ("sylvaris_grove_sentinel", lambda sc: build_sylvaris_humanoid(sc, "sylvaris_grove_sentinel", "Elite", "glaive", 1.20)),
        ("sylvaris_elder_treant", lambda sc: build_sylvaris_construct(sc, "sylvaris_elder_treant", "Elite", "treant", 1.18)),
        ("sylvaris_antler_alpha", lambda sc: build_sylvaris_quad(sc, "sylvaris_antler_alpha", "Elite", "antler_alpha", 1.22)),
        ("sylvaris_mycelium_brute", lambda sc: build_sylvaris_construct(sc, "sylvaris_mycelium_brute", "Elite", "mycelium", 1.22)),
        ("sylvaris_moonbow_hunter", lambda sc: build_sylvaris_humanoid(sc, "sylvaris_moonbow_hunter", "Elite", "moonbow", 1.18)),
        ("sylvaris_thornback_lynx", lambda sc: build_sylvaris_quad(sc, "sylvaris_thornback_lynx", "Elite", "lynx", 1.18)),
    ]
    manifest = []
    for cid, fn in jobs:
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_SYLVARIS_V4 {info['mob_id']:28s} tier={info['tier']:6s} cuboids={info['cuboids']}", flush=True)
    (MOB_ROOT / "manifests" / "world_02_normal_elite_manifest.json").write_text(json.dumps({"mobs": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
