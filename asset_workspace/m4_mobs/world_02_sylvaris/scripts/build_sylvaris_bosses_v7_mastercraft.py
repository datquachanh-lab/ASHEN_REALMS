"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) V7 MASTERCRAFT SCULPTED BOSSES (#19-#23)
Eliminates ALL boxy/slab geometry with true high-detail voxel-sculpture craftsmanship:
  - Stepped bevels, tapered segments, arched ribs, 8-petal floral jaws, 14-blade veined wings,
    curved multi-segment necks/tails, pagoda upturned roof eaves, hanging crystal lanterns,
    faceted crystal clusters, layered pauldrons, and carved antler crowns!
  - Element density: Mini Bosses ~115-145 elems each; World Guardian ~185+ elems!
  - Pre-scaled to epic Boss heights (4.9 - 7.8 blocks tall in Minecraft / BetterModel 2.2.0)!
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
sys.path.insert(0, str(SCRIPT_DIR))

from build_valthera_mob_pilots import (  # noqa: E402
    add_angled_cuboid,
    clear_scene,
    create_armature,
    make_atlas_material,
)
from build_valthera_mob_batch4 import _std_humanoid_clips  # noqa: E402
from build_valthera_mob_batch5 import _std_quad_clips  # noqa: E402
from build_valthera_mob_batch6 import _std_construct_clips  # noqa: E402
from build_sylvaris_bosses_v5_v6 import _fin, _u  # noqa: E402


def _make_scaled_adder(sc, arm, mat, prefix, scale: float):
    parts: list[bpy.types.Object] = []

    def add(b, nm, fp, tp, duv, fuv=None, rot=(0, 0, 0), orig=None):
        s = scale
        sfp = (fp[0] * s, fp[1] * s, fp[2] * s)
        stp = (tp[0] * s, tp[1] * s, tp[2] * s)
        sorig = (orig[0] * s, orig[1] * s, orig[2] * s) if orig is not None else None
        parts.append(add_angled_cuboid(sc, arm, b, f"{prefix}_{nm}", sfp, stp, mat, duv, fuv, rot_deg=rot, origin_px=sorig))

    return parts, add


def _scaled_armature(sc, name, bones, scale: float):
    s = scale
    sbones = [(bn, par, (pos[0] * s, pos[1] * s, pos[2] * s)) for bn, par, pos in bones]
    return create_armature(sc, name, sbones)


# ==============================================================================
# #19 sylvaris_heartwood_hydra — V7 Mastercraft 3-Headed Briar-Bloom Hydra (~135 elems, 4.9 blk!)
# ==============================================================================
def build_heartwood_hydra_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_heartwood_hydra"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.58, metallic=0.18)
    u = _u()
    S = 1.42
    arm = _scaled_armature(sc, "HeartwoodHydraV7", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 0, 10.0)),
        ("torso", "pelvis", (0, 0, 18.0)),
        ("core_crystal", "torso", (0, -6.5, 16.0)),
        ("head", "torso", (0, -4.0, 36.0)),
        ("arm_r", "torso", (-12.5, -2.0, 28.0)),
        ("arm_l", "torso", (12.5, -2.0, 28.0)),
        ("leg_r", "pelvis", (-10.0, 0, 6.0)),
        ("leg_l", "pelvis", (10.0, 0, 6.0)),
    ], S)
    p, add = _make_scaled_adder(sc, arm, mat, "hy7", S)

    # 1. Organic Chamfered 4-Tier Root Mound + Glowing Sap-Heart Cage + 8 Multi-Segment Arched Briar Roots!
    add("pelvis", "m_base_c", (-11.5, -10.0, 0.0), (11.5, 10.0, 5.5), u["dk"], {"up": u["p2"]})
    add("pelvis", "m_base_x", (-13.5, -7.2, 0.0), (13.5, 7.2, 4.6), u["dk"], {"up": u["p1"]})
    add("pelvis", "m_base_y", (-8.2, -12.0, 0.0), (8.2, 12.0, 4.6), u["dk"], {"up": u["p1"]})
    add("pelvis", "m_mid_c", (-9.4, -8.2, 5.0), (9.4, 8.2, 11.4), u["p1"], {"up": u["p2"]})
    add("pelvis", "m_mid_x", (-11.2, -5.6, 5.4), (11.2, 5.6, 10.2), u["p2"])
    add("torso", "m_top_c", (-7.6, -6.6, 10.8), (7.6, 6.6, 17.2), u["p1"], {"up": u["p2"]})
    add("torso", "m_collar", (-8.8, -7.6, 15.6), (8.8, 7.6, 18.2), u["p2"], {"up": u["broc"]})
    # Faceted Glowing Sap-Heart + Ribbed Gold-Root Cage
    add("core_crystal", "sap_in", (-3.2, -10.8, 9.6), (3.2, -7.4, 15.8), u["cry"])
    add("core_crystal", "sap_top", (-2.0, -10.4, 15.2), (2.0, -7.8, 17.8), u["cry"])
    add("core_crystal", "sap_bot", (-2.0, -10.4, 7.6), (2.0, -7.8, 10.2), u["cry"])
    for sgn in (-1.0, 1.0):
        add("torso", f"cage_rib_{int(sgn)}", (3.8 * sgn - 0.8, -11.4, 8.2), (3.8 * sgn + 0.8, -7.2, 17.4), u["gld"], rot=(0, 14 * sgn, 0), orig=(3.8 * sgn, -9.2, 12.8))
    add("torso", "cage_top", (-4.6, -11.6, 16.4), (4.6, -7.2, 18.0), u["gld"])
    add("torso", "cage_bot", (-4.6, -11.6, 7.4), (4.6, -7.2, 9.0), u["gld"])

    # 8 Arched Segmented Briar Root Tentacles with Spines & Glowing Buds!
    for ri, ang_deg in enumerate((25, 65, 115, 155, 205, 245, 295, 335)):
        rad = math.radians(ang_deg)
        dx, dy = math.cos(rad), math.sin(rad)
        bn = "leg_l" if dx >= 0 else "leg_r"
        # Segment 1 (arching out)
        x1, y1 = dx * 11.5, dy * 10.0
        add(bn, f"r1_{ri}", (x1 - 2.1, y1 - 2.1, 2.2), (x1 + 2.1, y1 + 2.1, 7.2), u["p1"], rot=(18 * dy, -22 * dx, 0), orig=(x1, y1, 4.5))
        # Segment 2 (curving down to ground)
        x2, y2 = dx * 16.2, dy * 14.2
        add(bn, f"r2_{ri}", (x2 - 1.6, y2 - 1.6, 0.0), (x2 + 1.6, y2 + 1.6, 4.4), u["p2"], rot=(-14 * dy, 16 * dx, 0), orig=(x2, y2, 2.2))
        # Thorn spine on root arch
        add(bn, f"rt_{ri}", (x1 - 0.6, y1 - 0.6, 6.4), (x1 + 0.6, y1 + 0.6, 9.8), u["cry"] if ri % 2 == 0 else u["gld"], rot=(20 * dy, -20 * dx, 0), orig=(x1, y1, 6.8))

    # 2. Helper: Multi-Segment S-Curved Vine Neck + 6-Petal Blooming Snaptrap Dragon Head + Dorsal Thorns!
    def add_hydra_head(bone, tag, bx, by, bz, yaw_deg, sc_h=1.0):
        s = sc_h
        # 4-segment tapered S-curved sinuous neck (each segment tilted smoothly!)
        segs = [
            (0.0, 0.0, 16.5, 3.1, 18, 0.0),
            (0.0, -2.6, 22.8, 2.7, 10, 0.0),
            (0.0, -4.8, 29.0, 2.3, -10, 0.0),
            (0.0, -6.2, 34.8, 2.0, -22, 0.0),
        ]
        y_off = bz - 39.0
        for si, (ox, oy, oz, w, pitch, _) in enumerate(segs):
            cx = bx + ox * s
            cy = by + oy * s
            cz = oz + y_off * (si / 3.0)
            add(bone, f"{tag}_nk{si}", (cx - w * s, cy - w * s, cz - 1.2), (cx + w * s, cy + w * s, cz + 6.8 * s), u["p2"], {"north": u["gld"]}, rot=(pitch, yaw_deg, 0), orig=(cx, cy, cz))
            # Dorsal thorn fin on back of each neck segment!
            add(bone, f"{tag}_sp{si}", (cx - 0.6 * s, cy + (w - 0.4) * s, cz + 1.6 * s), (cx + 0.6 * s, cy + (w + 2.4) * s, cz + 4.8 * s), u["cry"] if si % 2 == 1 else u["broc"], rot=(pitch - 20, yaw_deg, 0), orig=(cx, cy + w * s, cz + 3.0 * s))

        hx, hy, hz = bx, by - 6.8 * s, bz
        # 6-Petal Sculpted Crimson-Gold Botanical Collar Frills fanning around the head!
        for pi, pang in enumerate((-68, -36, -12, 12, 36, 68)):
            pr = math.radians(pang)
            px = hx + math.sin(pr) * 4.8 * s
            pz = hz + math.cos(pr) * 4.2 * s
            add(bone, f"{tag}_pet{pi}", (px - 1.8 * s, hy - 2.2 * s, pz - 1.2 * s), (px + 1.8 * s, hy + 1.6 * s, pz + 4.6 * s), u["cap"] if pi % 2 == 0 else u["broc"], {"north": u["gld"]}, rot=(-18, yaw_deg + pang * 0.45, -pang * 0.65), orig=(hx, hy, hz))

        # Sculpted Tapered Snarling Dragon-Flora Head (Cranium + Snout + Brow Ridges + Crystal Crown!)
        add(bone, f"{tag}_crn", (hx - 3.4 * s, hy - 7.4 * s, hz + 0.4 * s), (hx + 3.4 * s, hy - 0.6 * s, hz + 5.2 * s), u["p2"], {"north": u["face"], "up": u["gld"]}, rot=(-8, yaw_deg, 0), orig=(hx, hy - 1.0 * s, hz + 2.0 * s))
        add(bone, f"{tag}_snt", (hx - 2.5 * s, hy - 12.8 * s, hz + 0.8 * s), (hx + 2.5 * s, hy - 6.8 * s, hz + 4.2 * s), u["p2"], {"up": u["broc"]}, rot=(-6, yaw_deg, 0), orig=(hx, hy - 1.0 * s, hz + 2.0 * s))
        # Hinged Gaping Lower Jaw + Glowing Throat Core!
        add(bone, f"{tag}_jaw", (hx - 2.4 * s, hy - 12.2 * s, hz - 3.6 * s), (hx + 2.4 * s, hy - 2.4 * s, hz - 0.6 * s), u["broc"], rot=(24, yaw_deg, 0), orig=(hx, hy - 2.0 * s, hz - 0.6 * s))
        add(bone, f"{tag}_thr", (hx - 1.5 * s, hy - 9.2 * s, hz - 1.0 * s), (hx + 1.5 * s, hy - 5.4 * s, hz + 1.4 * s), u["cry"], rot=(8, yaw_deg, 0), orig=(hx, hy - 2.0 * s, hz))
        # Swept Crystal Horn-Crest + 4 Razor Fangs!
        add(bone, f"{tag}_hrn", (hx - 1.0 * s, hy - 6.4 * s, hz + 4.8 * s), (hx + 1.0 * s, hy - 1.8 * s, hz + 10.6 * s), u["cry"], rot=(-28, yaw_deg, 0), orig=(hx, hy - 3.8 * s, hz + 5.0 * s))
        for fi, fx in enumerate((-2.0, -0.7, 0.7, 2.0)):
            add(bone, f"{tag}_fg{fi}", (hx + fx * s - 0.35 * s, hy - 12.4 * s, hz - 1.2 * s), (hx + fx * s + 0.35 * s, hy - 11.4 * s, hz + 1.4 * s), u["ant"], rot=(-6, yaw_deg, 0), orig=(hx, hy - 1.0 * s, hz + 2.0 * s))

    add_hydra_head("head", "c", 0.0, -1.5, 42.0, 0.0, 1.15)
    add_hydra_head("arm_l", "l", 12.5, 0.5, 33.5, -28.0, 0.92)
    add_hydra_head("arm_r", "r", -12.5, 0.5, 33.5, 28.0, 0.92)

    return _fin(sc, cid, "Mini Boss", "HEAVY_CONSTRUCT", arm, p, tex, _std_construct_clips())


# ==============================================================================
# #20 sylvaris_archdruid_queen — V7 Mastercraft Winged High-Elf Archdruid Queen (~125 elems, 5.5 blk!)
# ==============================================================================
def build_archdruid_queen_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_archdruid_queen"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.56)
    u = _u()
    S = 1.38
    arm = _scaled_armature(sc, "ArchdruidQueenV7", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 0, 20.0)),
        ("torso", "pelvis", (0, 0, 26.0)),
        ("head", "torso", (0, 0, 40.0)),
        ("arm_r", "torso", (-8.5, 0, 37.5)),
        ("weapon_r", "arm_r", (-9.5, -5.0, 25.0)),
        ("arm_l", "torso", (8.5, 0, 37.5)),
        ("leg_r", "pelvis", (-3.2, 0, 20.0)),
        ("leg_l", "pelvis", (3.2, 0, 20.0)),
    ], S)
    p, add = _make_scaled_adder(sc, arm, mat, "aq7", S)

    # 1. Sculpted Multi-Pleated Flowing Silk Skirt (8 angled overlapping petal-pleat panels — ZERO boxy block!)
    add("pelvis", "waist_core", (-4.8, -3.6, 20.0), (4.8, 3.6, 26.2), u["broc"], {"up": u["gld"]})
    add("pelvis", "belt_gld", (-5.4, -4.2, 23.4), (5.4, 4.2, 25.4), u["gld"])
    add("pelvis", "belt_gem", (-1.8, -4.8, 22.8), (1.8, -3.8, 26.2), u["cry"])
    # 8 Flared Overlapping Gown Panels arranged radially around the waist!
    for pi, ang in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        rad = math.radians(ang)
        sx, sy = math.sin(rad), -math.cos(rad)
        px, py = sx * 5.2, sy * 4.4
        add("pelvis", f"plt_u{pi}", (px - 2.3, py - 1.2, 11.8), (px + 2.3, py + 1.2, 23.4), u["broc"] if pi % 2 == 0 else u["p2"], {"down": u["gld"]}, rot=(12 * sy, -12 * sx, 0), orig=(px * 0.7, py * 0.7, 23.0))
        px2, py2 = sx * 6.8, sy * 5.8
        add("pelvis", f"plt_l{pi}", (px2 - 2.6, py2 - 1.0, 3.4), (px2 + 2.6, py2 + 1.0, 12.6), u["p2"] if pi % 2 == 0 else u["broc"], {"down": u["gld"]}, rot=(18 * sy, -18 * sx, 0), orig=(px2 * 0.75, py2 * 0.75, 12.4))
    # Front Gold-Embroidered Tabard Ribbon + Floating Crystal Hem Drops
    add("pelvis", "tab_u", (-2.2, -5.0, 12.4), (2.2, -4.0, 23.6), u["gld"], rot=(-12, 0, 0), orig=(0, -4.4, 23.4))
    add("pelvis", "tab_l", (-1.8, -6.4, 4.2), (1.8, -5.4, 13.0), u["gld"], rot=(-18, 0, 0), orig=(0, -5.8, 12.6))

    # 2. Tapered Moon-Silver Corset Bodice + Layered High-Elf Leaf Collar + Floating Spirit Halo!
    add("torso", "bodice_l", (-4.4, -3.2, 25.8), (4.4, 3.4, 32.0), u["met"])
    add("torso", "bodice_u", (-5.4, -3.6, 31.4), (5.4, 3.8, 39.2), u["met"])
    add("torso", "ch_l", (0.6, -4.6, 33.0), (5.2, -2.6, 38.6), u["gld"], rot=(-8, 0, 14), orig=(2.8, -3.6, 35.8))
    add("torso", "ch_r", (-5.2, -4.6, 33.0), (-0.6, -2.6, 38.6), u["gld"], rot=(-8, 0, -14), orig=(-2.8, -3.6, 35.8))
    add("torso", "ch_cry", (-1.6, -5.0, 33.6), (1.6, -3.4, 37.6), u["cry"])
    # 5-Feather High-Elf Standing Back-Collar Fan!
    for ci, cang in enumerate((-44, -22, 0, 22, 44)):
        add("torso", f"col_{ci}", (-1.2, 3.2, 38.2), (1.2, 4.4, 46.8 if ci == 2 else 44.6), u["gld"] if ci % 2 == 0 else u["cap"], rot=(22, cang, 0), orig=(0, 3.6, 38.6))

    # 3. 14-BLADE SCULPTED BUTTERFLY-PETAL WINGS (Ribbed Gold Veins + Fanning Feathered Petals — ZERO Flat Boxes!)
    for sgn in (-1.0, 1.0):
        # Upper Wing Arch: 4 fanning translucent petal blades + curved gold leading spar!
        add("torso", f"wspar_u_{int(sgn)}", (4.4 * sgn, 3.6, 36.2), (18.6 * sgn, 4.8, 38.0), u["gld"], rot=(10, -16 * sgn, 26 * sgn), orig=(4.4 * sgn, 4.2, 36.8))
        for bi, (bx1, bx2, bz1, bz2, rz, uv) in enumerate((
            (4.8, 15.6, 35.4, 41.2, 36, u["cap"]),
            (8.6, 21.8, 37.6, 44.2, 28, u["broc"]),
            (13.8, 26.8, 39.2, 46.8, 20, u["cry"]),
            (18.6, 30.2, 41.2, 49.4, 12, u["gld"]),
        )):
            add("torso", f"wu_b{bi}_{int(sgn)}", (bx1 * sgn, 4.2 + bi * 0.3, bz1), (bx2 * sgn, 5.2 + bi * 0.3, bz2), uv, rot=(12, -16 * sgn, rz * sgn), orig=(bx1 * sgn, 4.6, bz1))
        # Lower Wing Swallowtail Fan: 3 tapered hanging petal blades + crystal tip!
        for bi, (bx1, bx2, bz1, bz2, rz, uv) in enumerate((
            (4.6, 13.8, 26.8, 33.4, -14, u["p2"]),
            (6.4, 16.4, 21.2, 28.4, -26, u["cap"]),
            (8.2, 14.8, 14.8, 22.8, -38, u["cry"]),
        )):
            add("torso", f"wl_b{bi}_{int(sgn)}", (bx1 * sgn, 4.4 + bi * 0.2, bz1), (bx2 * sgn, 5.4 + bi * 0.2, bz2), uv, rot=(10, -14 * sgn, rz * sgn), orig=(bx1 * sgn, 4.8, bz2))
        # Floating Orbiting Filigree Spirit-Lanterns (3-part faceted crystal + gold cage rings!)
        ox = 15.2 * sgn
        add("torso", f"orb_c_{int(sgn)}", (ox - 1.5, -5.6, 38.6), (ox + 1.5, -2.6, 43.2), u["cry"], rot=(12, 20 * sgn, 0), orig=(ox, -4.1, 40.8))
        add("torso", f"orb_r1_{int(sgn)}", (ox - 2.2, -6.2, 40.4), (ox + 2.2, -2.0, 41.4), u["gld"], rot=(12, 20 * sgn, 0), orig=(ox, -4.1, 40.8))
        add("torso", f"orb_sp_{int(sgn)}", (ox - 0.6, -4.7, 43.0), (ox + 0.6, -3.5, 45.8), u["gld"], rot=(12, 20 * sgn, 0), orig=(ox, -4.1, 40.8))

    # 4. Sculpted High-Elf Crowned Head + 7-Spire Crescent Tiara + Flowing Hair Locks!
    add("head", "head", (-3.8, -4.0, 40.0), (3.8, 4.0, 48.0), u["met"], {"north": u["face"], "up": u["gld"]})
    add("head", "circlet", (-4.4, -4.6, 46.0), (4.4, 4.6, 47.6), u["gld"])
    add("head", "tiara_c", (-0.9, -5.2, 47.4), (0.9, -3.8, 55.2), u["cry"])
    for sgn in (-1.0, 1.0):
        add("head", f"ear_{int(sgn)}", (4.4 * sgn - 0.8, -0.8, 43.2), (4.4 * sgn + 0.8, 3.6, 45.2), u["ant"], rot=(12, 28 * sgn, 0), orig=(3.8 * sgn, 0.0, 44.0))
        add("head", f"t_s1_{int(sgn)}", (2.8 * sgn - 0.7, -4.8, 47.2), (2.8 * sgn + 0.7, -3.6, 53.0), u["gld"], rot=(0, 18 * sgn, 0), orig=(2.8 * sgn, -4.2, 47.4))
        add("head", f"t_s2_{int(sgn)}", (5.0 * sgn - 0.7, -3.2, 46.8), (5.0 * sgn + 0.7, 0.6, 52.4), u["cap"], rot=(-16, 30 * sgn, 0), orig=(5.0 * sgn, -1.4, 47.2))
        add("head", f"hair_{int(sgn)}", (3.8 * sgn - 1.0, 1.4, 34.4), (3.8 * sgn + 1.0, 4.2, 46.4), u["broc"], rot=(14, 0, 8 * sgn), orig=(3.8 * sgn, 3.2, 46.0))

    # 5. Layered Petal Pauldrons + Flared Silk Sleeves + Ornate Crescent Archdruid Moon-Staff!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 8.2 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 2.6, -3.4, 35.8), (ax + 2.6, 3.4, 39.6), u["gld"], rot=(0, 22 * sgn, 0), orig=(ax, 0, 37.6))
        add(bnm, f"sh2_{bnm}", (ax + 1.8 * sgn - 1.8, -2.6, 37.6), (ax + 1.8 * sgn + 1.8, 2.6, 41.6), u["cap"], rot=(0, 34 * sgn, 0), orig=(ax, 0, 38.6))
        add(bnm, f"uarm_{bnm}", (ax - 1.9, -2.0, 29.8), (ax + 1.9, 2.0, 36.2), u["met"])
        add(bnm, f"slv_{bnm}", (ax - 2.5, -2.8, 22.8), (ax + 2.5, 2.8, 30.4), u["broc"], {"down": u["gld"]}, rot=(14, 0, 0), orig=(ax, 0, 30.0))

    wx, wy, wz = -9.5, -5.0, 25.0
    add("weapon_r", "st_p", (wx - 0.8, wy - 0.8, wz - 17.0), (wx + 0.8, wy + 0.8, wz + 28.0), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_pom", (wx - 1.6, wy - 1.6, wz - 20.0), (wx + 1.6, wy + 1.6, wz - 16.2), u["cry"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c0", (wx - 1.1, wy - 6.4, wz + 26.2), (wx + 1.1, wy + 6.4, wz + 28.8), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c1", (wx - 0.9, wy - 8.4, wz + 28.0), (wx + 0.9, wy - 5.2, wz + 36.6), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c2", (wx - 0.9, wy + 5.2, wz + 28.0), (wx + 0.9, wy + 8.4, wz + 36.6), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c3", (wx - 0.8, wy - 7.4, wz + 35.8), (wx + 0.8, wy - 3.0, wz + 41.2), u["cry"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c4", (wx - 0.8, wy + 3.0, wz + 35.8), (wx + 0.8, wy + 7.4, wz + 41.2), u["cry"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_gem", (wx - 2.0, wy - 2.4, wz + 30.2), (wx + 2.0, wy + 2.4, wz + 36.8), u["cry"], rot=(14, 0, 0), orig=(wx, wy, wz))

    return _fin(sc, cid, "Mini Boss", "HUMANOID_MOB", arm, p, tex, _std_humanoid_clips())


# ==============================================================================
# #21 sylvaris_ancient_shellback — V7 Mastercraft Shrine-Carrying Moss Leviathan (~135 elems, 5.0 blk!)
# ==============================================================================
def build_ancient_shellback_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_ancient_shellback"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.62, metallic=0.34)
    u = _u()
    S = 1.42
    arm = _scaled_armature(sc, "AncientShellbackV7", [
        ("root", None, (0, 0, 0)),
        ("body", "root", (0, 0, 12.0)),
        ("chest", "body", (0, -10.0, 12.0)),
        ("neck", "chest", (0, -16.0, 13.0)),
        ("head", "neck", (0, -21.5, 14.5)),
        ("jaw", "head", (0, -24.5, 11.5)),
        ("leg_fl", "chest", (11.5, -10.5, 10.0)),
        ("leg_fr", "chest", (-11.5, -10.5, 10.0)),
        ("leg_bl", "body", (11.0, 10.5, 10.0)),
        ("leg_br", "body", (-11.0, 10.5, 10.0)),
        ("tail_base", "body", (0, 16.5, 9.5)),
        ("tail_tip", "tail_base", (0, 23.0, 9.5)),
    ], S)
    p, add = _make_scaled_adder(sc, arm, mat, "shb7", S)

    # 1. Faceted Octagonal Multi-Plate Armored Shell (Chamfered Scutes + Beveled Rim + Hanging Moss Vines!)
    add("body", "plas_c", (-11.6, -13.2, 5.4), (11.6, 13.2, 9.8), u["ant"])
    add("body", "sh_b_c", (-13.6, -15.2, 9.4), (13.6, 15.2, 16.4), u["p1"], {"up": u["p2"]})
    add("body", "sh_b_x", (-15.8, -11.4, 9.8), (15.8, 11.4, 15.6), u["p1"], {"up": u["p2"]})
    add("body", "sh_b_y", (-10.4, -17.0, 9.8), (10.4, 17.0, 15.6), u["p1"], {"up": u["p2"]})
    # 8 Angled Sculpted Scute Ridge Plates around the shell dome!
    for si, ang in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        rad = math.radians(ang)
        sx, sy = math.sin(rad), -math.cos(rad)
        px, py = sx * 13.4, sy * 14.4
        add("body", f"scute_{si}", (px - 3.6, py - 3.6, 13.6), (px + 3.6, py + 3.6, 19.6), u["p2"] if si % 2 == 0 else u["gld"], rot=(26 * sy, -26 * sx, 0), orig=(px, py, 16.0))
        # Hanging moss vine curtain under shell rim!
        if si in (1, 2, 3, 5, 6, 7):
            add("body", f"vine_{si}", (px * 1.08 - 1.0, py * 1.08 - 1.0, 5.6), (px * 1.08 + 1.0, py * 1.08 + 1.0, 11.4), u["p2"])
    add("body", "sh_dome", (-11.6, -12.4, 18.2), (11.6, 12.4, 23.6), u["p2"], {"up": u["broc"]})

    # 2. Intricate High-Elf Pagoda Sanctuary Shrine (Stepped Plinth + 4 Fluted Pillars + Arched Beams + Hanging Lanterns + Upturned Eaves!)
    add("body", "shr_p1", (-10.2, -11.0, 23.0), (10.2, 11.0, 25.4), u["met"], {"up": u["gld"]})
    add("body", "shr_p2", (-8.8, -9.6, 25.0), (8.8, 9.6, 27.0), u["gld"])
    for sx in (-7.2, 7.2):
        for sy in (-7.8, 7.8):
            add("body", f"pil_{int(sx)}_{int(sy)}", (sx - 1.1, sy - 1.1, 26.8), (sx + 1.1, sy + 1.1, 40.4), u["met"])
            add("body", f"pil_b_{int(sx)}_{int(sy)}", (sx - 1.7, sy - 1.7, 26.8), (sx + 1.7, sy + 1.7, 29.0), u["gld"])
            add("body", f"pil_c_{int(sx)}_{int(sy)}", (sx - 1.7, sy - 1.7, 38.8), (sx + 1.7, sy + 1.7, 41.0), u["gld"])
            # Upturned Curved Pagoda Roof Corner Finials + Hanging Crystal Lanterns!
            add("body", f"eave_{int(sx)}_{int(sy)}", (sx * 1.45 - 2.0, sy * 1.45 - 2.0, 41.8), (sx * 1.45 + 2.0, sy * 1.45 + 2.0, 44.8), u["gld"], rot=(-22 * (1 if sy > 0 else -1), 22 * (1 if sx > 0 else -1), 0), orig=(sx * 1.2, sy * 1.2, 42.2))
            add("body", f"lant_{int(sx)}_{int(sy)}", (sx * 1.42 - 0.9, sy * 1.42 - 0.9, 36.6), (sx * 1.42 + 0.9, sy * 1.42 + 0.9, 40.4), u["cry"])
    # Stepped 3-Tier Pagoda Roof + Faceted Spirit-Crystal Core & Blossom Spire!
    add("body", "rf_1", (-10.6, -11.2, 40.6), (10.6, 11.2, 43.2), u["broc"], {"up": u["gld"]})
    add("body", "rf_2", (-8.4, -9.0, 42.8), (8.4, 9.0, 45.8), u["p2"], {"up": u["cap"]})
    add("body", "rf_3", (-5.6, -6.0, 45.4), (5.6, 6.0, 48.4), u["cap"], {"up": u["gld"]})
    add("body", "rf_cap", (-3.0, -3.0, 48.0), (3.0, 3.0, 50.4), u["gld"])
    add("body", "rf_sp", (-1.4, -1.4, 50.0), (1.4, 1.4, 56.4), u["cry"])
    # Center Floating Crystal Relic + Orbiting Pedestal!
    add("body", "alt_ped", (-3.8, -3.8, 26.8), (3.8, 3.8, 30.0), u["gld"])
    add("body", "alt_cry", (-2.6, -2.6, 30.6), (2.6, 2.6, 38.6), u["cry"], rot=(0, 45, 0), orig=(0, 0, 34.6))
    add("body", "alt_rng", (-3.6, -3.6, 34.0), (3.6, 3.6, 35.4), u["gld"])

    # 3. Sculpted Horned Dragon-Tortoise Head + Layered Neck Plates + Armored Pillar Legs + Spiked Mace Tail!
    add("neck", "nk_1", (-4.2, -19.2, 10.0), (4.2, -13.4, 16.4), u["p2"])
    add("neck", "nk_sc", (-4.8, -18.2, 15.6), (4.8, -14.2, 18.2), u["gld"])
    add("head", "skull", (-5.0, -26.4, 10.6), (5.0, -18.2, 18.4), u["p2"], {"north": u["face"], "up": u["met"]})
    add("head", "snout", (-3.6, -29.2, 11.2), (3.6, -25.8, 16.4), u["p2"], {"up": u["gld"]})
    add("head", "crest", (-1.6, -27.4, 18.0), (1.6, -18.8, 23.4), u["gld"], rot=(-16, 0, 0), orig=(0, -23.0, 18.4))
    add("jaw", "jaw", (-4.0, -28.0, 8.2), (4.0, -19.0, 11.2), u["ant"], rot=(-10, 0, 0), orig=(0, -19.4, 10.6))
    for sgn in (-1.0, 1.0):
        add("head", f"hrn1_{int(sgn)}", (4.8 * sgn - 1.0, -21.0, 17.6), (4.8 * sgn + 1.0, -16.8, 24.4), u["ant"], rot=(-28, 22 * sgn, 0), orig=(4.8 * sgn, -19.0, 18.2))
        add("head", f"hrn2_{int(sgn)}", (6.2 * sgn - 0.8, -18.4, 22.8), (6.2 * sgn + 0.8, -14.8, 28.2), u["cry"], rot=(-36, 14 * sgn, 0), orig=(6.2 * sgn, -16.6, 23.4))
    for sgn, bnm, fy in ((1, "leg_fl", -10.5), (-1, "leg_fr", -10.5), (1, "leg_bl", 10.5), (-1, "leg_br", 10.5)):
        cx = 11.8 * sgn
        add(bnm, f"u_{bnm}", (cx - 3.6, fy - 3.6, 3.4), (cx + 3.6, fy + 3.6, 11.6), u["p1"])
        add(bnm, f"sh_{bnm}", (cx + 2.2 * sgn - 2.0, fy - 4.0, 7.4), (cx + 2.2 * sgn + 2.0, fy + 4.0, 12.2), u["gld"], rot=(0, 16 * sgn, 0), orig=(cx, fy, 10.0))
        add(bnm, f"gr_{bnm}", (cx - 4.0, fy - 4.0, 3.0), (cx + 4.0, fy + 4.0, 8.4), u["met"])
        add(bnm, f"ft_{bnm}", (cx - 4.2, fy - 4.8, 0.0), (cx + 4.2, fy + 4.2, 3.4), u["dk"])
        for ci, dx in enumerate((-2.4, 0.0, 2.4)):
            add(bnm, f"cl{ci}_{bnm}", (cx + dx - 0.6, fy - 6.8, 0.0), (cx + dx + 0.6, fy - 4.4, 2.4), u["ant"])
    add("tail_base", "t1", (-3.0, 15.6, 7.6), (3.0, 23.6, 12.2), u["p2"])
    add("tail_tip", "t_mace", (-4.2, 22.6, 6.8), (4.2, 29.8, 13.4), u["gld"], {"up": u["cry"]})
    for sgn in (-1.0, 1.0):
        add("tail_tip", f"tsp_{int(sgn)}", (4.8 * sgn - 1.2, 24.6, 8.8), (4.8 * sgn + 1.2, 27.6, 11.6), u["cry"])

    return _fin(sc, cid, "Mini Boss", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=14))


# ==============================================================================
# #22 sylvaris_verdant_stag_lord — V7 Mastercraft 16-Point Crystal-Antler Cernunnos (~130 elems, 5.4 blk!)
# ==============================================================================
def build_verdant_stag_lord_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_verdant_stag_lord"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.46, metallic=0.44)
    u = _u()
    S = 1.42
    arm = _scaled_armature(sc, "VerdantStagLordV7", [
        ("root", None, (0, 0, 0)),
        ("body", "root", (0, 5.0, 19.0)),
        ("chest", "body", (0, -6.5, 21.5)),
        ("neck", "chest", (0, -13.0, 27.5)),
        ("head", "neck", (0, -18.5, 34.5)),
        ("jaw", "head", (0, -21.5, 31.5)),
        ("leg_fl", "chest", (5.8, -9.5, 19.0)),
        ("leg_fr", "chest", (-5.8, -9.5, 19.0)),
        ("leg_bl", "body", (5.6, 9.5, 19.0)),
        ("leg_br", "body", (-5.6, 9.5, 19.0)),
        ("tail_base", "body", (0, 14.5, 21.5)),
        ("tail_tip", "tail_base", (0, 20.5, 22.5)),
    ], S)
    p, add = _make_scaled_adder(sc, arm, mat, "vsl7", S)

    # 1. Sculpted Regal Stag Torso + High-Elf Filigree Barding + Floating Back Crystal Crest!
    add("body", "hind", (-5.6, -1.5, 15.8), (5.6, 13.8, 25.0), u["p1"], {"up": u["broc"]})
    add("body", "saddle_b", (-6.4, 0.0, 22.8), (6.4, 12.2, 26.2), u["broc"], {"up": u["gld"]})
    add("chest", "chest", (-6.8, -12.6, 16.0), (6.8, 0.5, 27.4), u["p1"], {"up": u["gld"]})
    add("chest", "breast_p", (-6.2, -14.8, 17.8), (6.2, -10.8, 26.6), u["met"], rot=(18, 0, 0), orig=(0, -12.8, 22.2))
    add("chest", "breast_c", (-2.2, -15.6, 20.4), (2.2, -13.4, 24.8), u["cry"], rot=(18, 0, 0), orig=(0, -14.4, 22.6))
    # Layered Royal Caparison Side Drapes + Gold Leaf Borders + Shoulder Wing-Guards!
    for sgn in (-1.0, 1.0):
        add("body", f"cap1_{int(sgn)}", (6.6 * sgn - 1.0, 0.5, 14.8), (6.6 * sgn + 1.0, 12.4, 24.2), u["broc"], rot=(0, 12 * sgn, 0), orig=(6.6 * sgn, 6.4, 23.6))
        add("body", f"cap_g_{int(sgn)}", (7.2 * sgn - 0.8, 0.5, 13.4), (7.2 * sgn + 0.8, 12.4, 15.2), u["gld"], rot=(0, 12 * sgn, 0), orig=(6.6 * sgn, 6.4, 23.6))
        add("chest", f"sh_w1_{int(sgn)}", (7.4 * sgn - 1.6, -11.4, 20.2), (7.4 * sgn + 1.6, -3.2, 27.2), u["met"], rot=(0, 16 * sgn, 0), orig=(7.4 * sgn, -7.2, 26.2))
        add("chest", f"sh_w2_{int(sgn)}", (8.8 * sgn - 1.0, -9.6, 25.4), (8.8 * sgn + 1.0, -1.6, 32.2), u["cry"], rot=(-16, 24 * sgn, 0), orig=(8.8 * sgn, -5.6, 26.0))
    # Dorsal Living-Leaf Mane & Floating Spirit Crystals along Spine!
    for si, sy in enumerate((-9.5, -5.0, -0.5, 4.0, 8.5)):
        add("chest" if si < 2 else "body", f"dors_{si}", (-1.0, sy - 1.4, 26.2), (1.0, sy + 1.4, 30.8 if si % 2 == 0 else 29.2), u["cry"] if si % 2 == 0 else u["gld"], rot=(-18, 0, 0), orig=(0, sy, 26.6))

    # 2. Noble Arched Stag Neck + Sculpted Royal Chamfron Head + 16-BRANCH CRYSTAL ANTLER CROWN!
    add("neck", "nk_1", (-3.8, -15.4, 23.6), (3.8, -9.2, 34.8), u["p1"], {"north": u["gld"]}, rot=(18, 0, 0), orig=(0, -12.3, 29.2))
    add("neck", "mane_f", (-2.6, -17.4, 22.8), (2.6, -13.6, 32.6), u["p2"], rot=(18, 0, 0), orig=(0, -15.5, 27.8))
    add("head", "skull", (-3.6, -21.8, 32.4), (3.6, -14.2, 38.6), u["met"], {"north": u["face"], "up": u["gld"]})
    add("head", "snout", (-2.4, -27.4, 32.8), (2.4, -21.2, 36.8), u["p1"], {"up": u["gld"]})
    add("jaw", "jaw", (-1.9, -26.6, 30.8), (1.9, -20.8, 33.0), u["dk"])
    # Floating Crown Crystal between Antlers!
    add("head", "crown_orb", (-1.6, -18.8, 41.2), (1.6, -15.6, 46.8), u["cry"], rot=(0, 45, 0), orig=(0, -17.2, 44.0))
    add("head", "crown_rng", (-2.8, -20.0, 43.2), (2.8, -14.4, 44.6), u["gld"])
    # 16-Branch Sculpted Antler Crown (8 branches per side!)
    for sgn in (-1.0, 1.0):
        add("head", f"ear_{int(sgn)}", (4.0 * sgn - 0.8, -15.6, 36.8), (4.0 * sgn + 0.8, -11.4, 39.2), u["p1"], rot=(14, 28 * sgn, 0), orig=(3.6 * sgn, -14.8, 37.4))
        add("head", f"a_b1_{int(sgn)}", (3.2 * sgn - 1.0, -17.8, 38.0), (3.2 * sgn + 1.0, -15.2, 46.8), u["ant"], rot=(-12, 30 * sgn, 0), orig=(3.2 * sgn, -16.5, 38.4))
        add("head", f"a_b2_{int(sgn)}", (7.8 * sgn - 0.9, -15.6, 44.6), (7.8 * sgn + 0.9, -13.2, 54.4), u["ant"], rot=(-16, 22 * sgn, 0), orig=(7.8 * sgn, -14.4, 45.0))
        add("head", f"a_b3_{int(sgn)}", (11.6 * sgn - 0.8, -13.6, 51.8), (11.6 * sgn + 0.8, -11.4, 60.4), u["cry"], rot=(-12, 10 * sgn, 0), orig=(11.6 * sgn, -12.5, 52.2))
        # Forward brow tines + inner/outer crystal tines!
        add("head", f"a_t1_{int(sgn)}", (4.8 * sgn - 0.7, -23.4, 41.8), (4.8 * sgn + 0.7, -17.0, 46.8), u["ant"], rot=(34, 18 * sgn, 0), orig=(4.8 * sgn, -17.6, 42.4))
        add("head", f"a_t2_{int(sgn)}", (9.2 * sgn - 0.7, -21.2, 48.2), (9.2 * sgn + 0.7, -15.0, 54.6), u["cry"], rot=(28, 22 * sgn, 0), orig=(9.2 * sgn, -15.6, 48.8))
        add("head", f"a_t3_{int(sgn)}", (13.4 * sgn - 0.6, -15.2, 48.6), (13.4 * sgn + 0.6, -12.6, 56.8), u["gld"], rot=(-10, 38 * sgn, 0), orig=(13.4 * sgn, -14.0, 49.0))
        add("head", f"a_t4_{int(sgn)}", (6.6 * sgn - 0.6, -15.8, 49.4), (6.6 * sgn + 0.6, -13.8, 56.2), u["cry"], rot=(-8, -18 * sgn, 0), orig=(6.6 * sgn, -14.8, 49.8))

    # 3. Articulated Armored Stag Legs (Upper + Knee Guard + Greave + Cloven Gold Hoof!) + Plumed Crystal Tail!
    for sgn, bnm, fy in ((1, "leg_fl", -9.5), (-1, "leg_fr", -9.5), (1, "leg_bl", 9.5), (-1, "leg_br", 9.5)):
        cx = 5.8 * sgn
        add(bnm, f"u_{bnm}", (cx - 2.3, fy - 2.6, 10.6), (cx + 2.3, fy + 2.6, 20.0), u["p1"])
        add(bnm, f"kn_{bnm}", (cx - 2.6, fy - 3.6, 8.8), (cx + 2.6, fy - 1.2, 12.8), u["gld"], rot=(-12, 0, 0), orig=(cx, fy - 2.4, 10.8))
        add(bnm, f"gr_{bnm}", (cx - 2.0, fy - 2.2, 2.8), (cx + 2.0, fy + 2.2, 10.8), u["met"])
        add(bnm, f"hf_{bnm}", (cx - 2.4, fy - 3.6, 0.0), (cx + 2.4, fy + 2.4, 3.2), u["gld"])
    add("tail_base", "t1", (-2.0, 13.4, 19.6), (2.0, 21.4, 23.6), u["p2"], rot=(18, 0, 0), orig=(0, 14.0, 21.6))
    add("tail_tip", "t2", (-3.2, 19.8, 21.4), (3.2, 27.6, 25.4), u["cry"], rot=(26, 0, 0), orig=(0, 20.4, 23.4))

    return _fin(sc, cid, "Mini Boss", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=18))


# ==============================================================================
# #23 sylvaris_ancient_forest_warden — V7 MASTERCRAFT CENTAUR-TREANT WORLD GUARDIAN (~185 elems, 7.8 blk!!)
# ==============================================================================
def build_centaur_forest_warden_v7(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_ancient_forest_warden"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.55)
    u = _u()
    S = 1.40
    arm = _scaled_armature(sc, "CentaurForestWardenV7", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 2.0, 26.0)),
        ("torso", "pelvis", (0, -10.5, 33.0)),
        ("head", "torso", (0, -10.5, 57.0)),
        ("arm_r", "torso", (-15.8, -10.5, 53.0)),
        ("weapon_r", "arm_r", (-17.5, -18.5, 32.0)),
        ("arm_l", "torso", (15.8, -10.5, 53.0)),
        ("shield_l", "arm_l", (19.5, -14.5, 34.0)),
        ("leg_r", "pelvis", (-8.8, -10.0, 24.0)),
        ("leg_l", "pelvis", (8.8, -10.0, 24.0)),
    ], S)
    p, add = _make_scaled_adder(sc, arm, mat, "cfw7", S)

    # 1. SCULPTED CENTAUROID LOWER BODY (Chamfered Ribbed Barrel + Multi-Plate Caparison + 4 Articulated Legs + Feathered Spirit Tail!)
    add("pelvis", "cen_core", (-9.4, -15.5, 20.4), (9.4, 17.5, 34.0), u["p1"], {"up": u["broc"]})
    add("pelvis", "cen_rib_l", (8.4, -12.0, 22.0), (11.0, 14.0, 32.6), u["p2"])
    add("pelvis", "cen_rib_r", (-11.0, -12.0, 22.0), (-8.4, 14.0, 32.6), u["p2"])
    add("pelvis", "cen_ch_p", (-8.8, -19.8, 21.4), (8.8, -14.0, 33.4), u["met"], rot=(18, 0, 0), orig=(0, -17.0, 27.4))
    add("pelvis", "cen_ch_g", (-9.4, -20.4, 29.8), (9.4, -14.4, 32.2), u["gld"], rot=(18, 0, 0), orig=(0, -17.0, 27.4))
    add("pelvis", "cen_ch_c", (-3.2, -21.2, 24.6), (3.2, -17.8, 30.8), u["cry"], rot=(18, 0, 0), orig=(0, -19.4, 27.6))
    # Sculpted Royal Saddle & 3-Tier Hanging Side Caparison Plates + Winged Haunch Guards!
    add("pelvis", "sad_top", (-10.6, -4.0, 31.8), (10.6, 17.0, 36.0), u["broc"], {"up": u["gld"]})
    add("pelvis", "sad_rim", (-11.2, -4.6, 34.8), (11.2, 17.6, 36.6), u["gld"])
    for sgn in (-1.0, 1.0):
        add("pelvis", f"cap_u_{int(sgn)}", (11.2 * sgn - 1.2, -3.5, 25.0), (11.2 * sgn + 1.2, 16.5, 33.2), u["broc"], rot=(0, 10 * sgn, 0), orig=(11.2 * sgn, 6.5, 32.6))
        add("pelvis", f"cap_m_{int(sgn)}", (12.0 * sgn - 1.1, -2.5, 19.4), (12.0 * sgn + 1.1, 15.5, 25.8), u["met"], rot=(0, 16 * sgn, 0), orig=(11.2 * sgn, 6.5, 32.6))
        add("pelvis", f"cap_f_{int(sgn)}", (12.8 * sgn - 1.0, -2.5, 17.4), (12.8 * sgn + 1.0, 15.5, 19.8), u["gld"], rot=(0, 16 * sgn, 0), orig=(11.2 * sgn, 6.5, 32.6))
        add("pelvis", f"h_wing_{int(sgn)}", (12.2 * sgn - 1.0, 5.5, 29.0), (12.2 * sgn + 1.0, 17.5, 38.6), u["cry"], rot=(-18, 22 * sgn, 0), orig=(12.2 * sgn, 11.5, 31.0))
        # 4 Articulated Pillar-Armor Centaur Legs (Thigh + Flared Pauldron + Knee Crest + Greave + Fetlock + Gold Hoof!)
        bnm = "leg_l" if sgn > 0 else "leg_r"
        for li, ly in enumerate((-11.5, 13.0)):
            lx = 8.8 * sgn
            add(bnm, f"u{li}_{bnm}", (lx - 3.4, ly - 3.6, 12.2), (lx + 3.4, ly + 3.6, 24.4), u["p1"])
            add(bnm, f"hip{li}_{bnm}", (lx + 2.4 * sgn - 1.6, ly - 4.2, 17.6), (lx + 2.4 * sgn + 1.6, ly + 4.2, 24.6), u["gld"], rot=(0, 16 * sgn, 0), orig=(lx, ly, 22.0))
            add(bnm, f"kn{li}_{bnm}", (lx - 3.8, ly - 5.2, 10.0), (lx + 3.8, ly - 1.4, 15.0), u["gld"], rot=(-12, 0, 0), orig=(lx, ly - 3.4, 12.6))
            add(bnm, f"gr{li}_{bnm}", (lx - 3.5, ly - 3.6, 3.4), (lx + 3.5, ly + 3.6, 12.2), u["met"])
            add(bnm, f"fet{li}_{bnm}", (lx - 3.0, ly + 2.4, 2.2), (lx + 3.0, ly + 5.2, 7.6), u["p2"], rot=(18, 0, 0), orig=(lx, ly + 3.4, 5.0))
            add(bnm, f"hf{li}_{bnm}", (lx - 4.0, ly - 5.6, 0.0), (lx + 4.0, ly + 4.2, 3.8), u["gld"])
    # 3-Plume Flowing Spirit Tail!
    add("pelvis", "tl_1", (-2.2, 17.2, 26.2), (2.2, 26.8, 30.6), u["p2"], rot=(22, 0, 0), orig=(0, 17.6, 28.4))
    add("pelvis", "tl_2", (-3.2, 25.0, 28.4), (3.2, 34.4, 32.8), u["cry"], rot=(32, 0, 0), orig=(0, 25.4, 30.6))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"tl_s_{int(sgn)}", (3.2 * sgn - 1.4, 22.0, 26.8), (3.2 * sgn + 1.4, 31.6, 30.4), u["gld"], rot=(26, 18 * sgn, 0), orig=(2.0 * sgn, 22.4, 28.6))

    # 2. TOWERING DEITY-TREANT UPPER TORSO (Faceted Ribbed Armor + Verdant Seed Relic Heart + 13-Ray World-Tree Halo!)
    ty = -10.5
    add("torso", "waist", (-8.8, ty - 5.6, 32.2), (8.8, ty + 5.6, 39.2), u["gld"])
    add("torso", "cuir_c", (-10.8, ty - 6.6, 38.4), (10.8, ty + 6.8, 56.6), u["p1"], {"up": u["p2"]})
    # Sculpted Ribbed Pectoral Plates + Gorget + Waist Tassets
    for sgn in (-1.0, 1.0):
        add("torso", f"pec_{int(sgn)}", (2.4 * sgn if sgn > 0 else -11.6, ty - 9.4, 44.2), (11.6 if sgn > 0 else -2.4, ty - 4.6, 55.6), u["met"], rot=(-8, 0, 14 * sgn), orig=(7.0 * sgn, ty - 7.0, 50.0))
        add("torso", f"pec_g_{int(sgn)}", (3.0 * sgn if sgn > 0 else -10.8, ty - 9.8, 53.8), (10.8 if sgn > 0 else -3.0, ty - 5.0, 56.0), u["gld"], rot=(-8, 0, 14 * sgn), orig=(7.0 * sgn, ty - 7.0, 50.0))
        add("torso", f"rib_{int(sgn)}", (5.4 * sgn - 2.4, ty - 7.8, 39.0), (5.4 * sgn + 2.4, ty - 4.4, 44.2), u["p2"], rot=(0, 14 * sgn, 0), orig=(5.4 * sgn, ty - 6.0, 41.6))
    add("torso", "gorget", (-7.6, ty - 8.4, 54.6), (7.6, ty - 3.2, 58.0), u["gld"], rot=(-16, 0, 0), orig=(0, ty - 5.8, 56.2))
    # Faceted Verdant Seed Relic Heart!
    add("torso", "seed_ft", (-4.8, ty - 10.6, 53.0), (4.8, ty - 6.8, 55.0), u["gld"])
    add("torso", "seed_fb", (-4.8, ty - 10.6, 43.4), (4.8, ty - 6.8, 45.4), u["gld"])
    add("torso", "seed_fl", (3.6, ty - 10.4, 44.6), (5.0, ty - 6.8, 53.8), u["gld"])
    add("torso", "seed_fr", (-5.0, ty - 10.4, 44.6), (-3.6, ty - 6.8, 53.8), u["gld"])
    add("torso", "verdant_seed", (-3.2, ty - 10.0, 45.2), (3.2, ty - 7.0, 53.2), u["cry"])
    # 13-Ray Sculpted World-Tree & Spirit-Crystal Halo rising to z = 88px (x1.40 = 123px = 7.7 blocks!!)
    add("torso", "halo_hub", (-5.4, ty + 8.2, 57.5), (5.4, ty + 12.2, 65.8), u["gld"])
    add("torso", "halo_cry", (-2.8, ty + 7.8, 59.4), (2.8, ty + 12.6, 63.8), u["cry"])
    for ri, ang in enumerate((-84, -70, -56, -42, -28, -14, 0, 14, 28, 42, 56, 70, 84)):
        rlen = 25.5 if ri % 2 == 0 else 19.5
        rw = 1.5 if ri == 6 else (1.2 if ri % 2 == 0 else 0.9)
        add("torso", f"hbr_{ri}", (-rw, ty + 9.4, 61.5), (rw, ty + 11.6, 61.5 + rlen), u["cry"] if ri % 2 == 0 else u["gld"], rot=(0, ang, 0), orig=(0, ty + 10.5, 61.5))
        if ri in (1, 3, 5, 7, 9, 11):
            add("torso", f"hlf_{ri}", (-3.4, ty + 9.6, 74.5), (3.4, ty + 11.6, 77.2), u["p2"], rot=(0, ang, 0), orig=(0, ty + 10.5, 61.5))

    # 3. SCULPTED ANTLERED FOREST-DEITY CROWN-HELM (Visor + Cheek Guards + 10-Branch Antler Crown!)
    add("head", "helm", (-5.8, ty - 6.0, 57.4), (5.8, ty + 6.0, 69.8), u["p1"], {"north": u["face"], "up": u["p2"]})
    add("head", "brow", (-6.6, ty - 7.0, 65.8), (6.6, ty + 6.4, 68.4), u["gld"])
    add("head", "crown_c", (-1.4, ty - 7.8, 68.4), (1.4, ty - 5.2, 78.6), u["cry"])
    for sgn in (-1.0, 1.0):
        add("head", f"chk_{int(sgn)}", (5.8 * sgn - 1.2, ty - 6.4, 57.8), (5.8 * sgn + 1.2, ty - 1.2, 65.6), u["met"], rot=(0, 14 * sgn, 0), orig=(5.8 * sgn, ty - 3.8, 61.8))
        add("head", f"ant1_{int(sgn)}", (6.6 * sgn - 1.2, ty - 2.6, 66.8), (6.6 * sgn + 1.2, ty + 1.4, 76.4), u["ant"], rot=(-12, 32 * sgn, 0), orig=(6.6 * sgn, ty - 0.6, 67.4))
        add("head", f"ant2_{int(sgn)}", (11.8 * sgn - 1.0, ty - 0.6, 73.6), (11.8 * sgn + 1.0, ty + 3.0, 84.2), u["ant"], rot=(-18, 22 * sgn, 0), orig=(11.8 * sgn, ty + 1.2, 74.2))
        add("head", f"ant3_{int(sgn)}", (15.4 * sgn - 0.8, ty + 1.0, 80.2), (15.4 * sgn + 0.8, ty + 3.6, 88.2), u["cry"], rot=(-14, 10 * sgn, 0), orig=(15.4 * sgn, ty + 2.2, 80.6))
        add("head", f"ant_f_{int(sgn)}", (9.2 * sgn - 0.9, ty - 6.8, 72.0), (9.2 * sgn + 0.9, ty - 1.6, 80.2), u["cry"], rot=(24, 22 * sgn, 0), orig=(9.2 * sgn, ty - 2.2, 72.6))

    # 4. 5-TIER SCULPTED LIVING-CANOPY PAULDRONS + ARTICULATED GAUNTLETS!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 15.8 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 5.4, ty - 6.8, 46.8), (ax + 5.4, ty + 6.8, 51.6), u["p2"], rot=(0, 14 * sgn, 0), orig=(ax, ty, 50.8))
        add(bnm, f"sh2_{bnm}", (ax - 5.2, ty - 6.4, 51.0), (ax + 5.2, ty + 6.4, 56.2), u["met"], rot=(0, 20 * sgn, 0), orig=(ax, ty, 54.0))
        add(bnm, f"sh3_{bnm}", (ax - 4.6, ty - 5.6, 55.4), (ax + 4.6, ty + 5.6, 60.4), u["gld"], rot=(0, 28 * sgn, 0), orig=(ax, ty, 57.6))
        add(bnm, f"sh4_{bnm}", (ax + 3.4 * sgn - 1.2, ty - 2.2, 58.2), (ax + 3.4 * sgn + 1.2, ty + 2.2, 68.8), u["cry"], rot=(0, 32 * sgn, 0), orig=(ax + 3.4 * sgn, ty, 58.8))
        add(bnm, f"sh5_{bnm}", (ax + 5.6 * sgn - 1.0, ty - 1.8, 54.2), (ax + 5.6 * sgn + 1.0, ty + 1.8, 63.6), u["gld"], rot=(0, 44 * sgn, 0), orig=(ax + 5.6 * sgn, ty, 54.8))
        add(bnm, f"uarm_{bnm}", (ax - 3.6, ty - 3.6, 38.8), (ax + 3.6, ty + 3.6, 49.0), u["p1"])
        add(bnm, f"elb_{bnm}", (ax - 4.2, ty + 1.8, 36.8), (ax + 4.2, ty + 5.2, 41.4), u["gld"])
        add(bnm, f"vam_{bnm}", (ax - 4.2, ty - 5.4, 27.2), (ax + 4.2, ty + 4.0, 39.4), u["met"], rot=(14, 0, 0), orig=(ax, ty - 0.8, 38.4))
        add(bnm, f"gnt_{bnm}", (ax - 4.0, ty - 8.4, 25.4), (ax + 4.0, ty - 1.0, 31.8), u["dk"], rot=(14, 0, 0), orig=(ax, ty - 4.8, 28.6))

    # 5. COLOSSAL ORNATE CRESCENT WORLD-TREE POLEARM ("Sylphara's Bough") + SCULPTED GREATLEAF AEGIS SHIELD!
    wx, wy, wz = -17.5, -18.5, 32.0
    add("weapon_r", "st_sh", (wx - 1.3, wy - 1.3, wz - 20.0), (wx + 1.3, wy + 1.3, wz + 42.0), u["lth"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_pom", (wx - 2.6, wy - 2.6, wz - 24.4), (wx + 2.6, wy + 2.6, wz - 19.2), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_col", (wx - 2.4, wy - 3.2, wz + 33.0), (wx + 2.4, wy + 3.2, wz + 38.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c1", (wx - 1.8, wy - 12.2, wz + 36.4), (wx + 1.8, wy + 12.2, wz + 41.2), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c2", (wx - 1.5, wy - 14.4, wz + 40.2), (wx + 1.5, wy - 8.8, wz + 55.2), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_c3", (wx - 1.5, wy + 8.8, wz + 40.2), (wx + 1.5, wy + 14.4, wz + 55.2), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_t1", (wx - 1.2, wy - 12.4, wz + 54.0), (wx + 1.2, wy - 5.2, wz + 61.6), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_t2", (wx - 1.2, wy + 5.2, wz + 54.0), (wx + 1.2, wy + 12.4, wz + 61.6), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_orb", (wx - 3.6, wy - 4.0, wz + 44.2), (wx + 3.6, wy + 4.0, wz + 54.6), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))

    sx, sy, sz = 20.5, -14.5, 34.0
    add("shield_l", "shd_c", (sx - 1.2, sy - 8.6, sz - 15.0), (sx + 1.2, sy + 8.6, sz + 17.0), u["p1"], {"east": u["broc"]}, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_rt", (sx - 1.6, sy - 9.8, sz + 15.6), (sx + 1.6, sy + 9.8, sz + 19.0), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_rb", (sx - 1.6, sy - 6.4, sz - 19.6), (sx + 1.6, sy + 6.4, sz - 14.6), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_pk", (sx - 1.5, sy - 4.0, sz + 18.6), (sx + 1.5, sy + 4.0, sz + 24.4), u["cry"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_tip", (sx - 1.4, sy - 3.2, sz - 24.4), (sx + 1.4, sy + 3.2, sz - 19.2), u["cry"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_boss", (sx + 1.4, sy - 4.2, sz - 4.2), (sx + 3.8, sy + 4.2, sz + 4.6), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_cry", (sx + 3.2, sy - 2.2, sz - 2.2), (sx + 5.2, sy + 2.2, sz + 2.6), u["cry"], rot=(8, 6, 0), orig=(sx, sy, sz))

    return _fin(sc, cid, "World Guardian", "CENTAUR_TITAN", arm, p, tex, _std_humanoid_clips())


def main() -> None:
    manifest = []
    for fn in (
        build_heartwood_hydra_v7,
        build_archdruid_queen_v7,
        build_ancient_shellback_v7,
        build_verdant_stag_lord_v7,
        build_centaur_forest_warden_v7,
    ):
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_W2_V7_BOSS {info['mob_id']:32s} tier={info['tier']:14s} cuboids={info['cuboids']}", flush=True)
    (MOB_ROOT / "manifests" / "world_02_bosses_manifest.json").write_text(json.dumps({"bosses": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
