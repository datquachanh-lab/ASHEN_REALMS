"""
ASHEN REALMS: THE ETERNAL TOWER - World 05 (NOCTHARIS — Gothic Dark Fantasy)
Builds ALL 12 V10 ULTRA-DETAIL Normal Mobs (#01-#12) in Blender 5.3.1:
  0% overlap internally & 0% overlap with Worlds 1-4!
  Materials: Corroded gothic iron, weathered bone, tattered burial cloth, spectral soul-fire.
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
    from noctharis_v11_detail_pass import apply_v11_gothic_details  # noqa: E402
    mat = parts[0].data.materials[0]
    apply_v11_gothic_details(sc, cid, arm, parts, mat, _u(), add_angled_cuboid)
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


# #01 Chained Crypt Ghoul — Hunched Feral Undead with Broken Iron Shackles, Exposed Ribs & Long Claws!
def build_01_crypt_ghoul(sc):
    cid = "noctharis_crypt_ghoul"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.62, metallic=0.28)
    u = _u()
    arm = create_armature(sc, "CryptGhoulV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 2.0, 11.0)), ("torso", "pelvis", (0, -2.0, 17.5)),
        ("head", "torso", (0, -6.5, 25.0)), ("arm_r", "torso", (-6.2, -3.5, 23.0)),
        ("weapon_r", "arm_r", (-6.8, -8.0, 10.0)), ("arm_l", "torso", (6.2, -3.5, 23.0)),
        ("leg_r", "pelvis", (-3.2, 2.0, 11.0)), ("leg_l", "pelvis", (3.2, 2.0, 11.0)),
    ])
    p, add = _adder(sc, arm, mat, "cg")
    # Torn burial loincloth + iron waist chain + gaunt hunched torso + exposed ribcage & spine!
    add("pelvis", "plv", (-4.4, -1.0, 9.6), (4.4, 4.6, 13.8), u["p1"])
    add("pelvis", "rag_f", (-2.6, -2.0, 3.6), (2.6, -0.6, 10.6), u["broc"], rot=(-12, 0, 0), orig=(0, -1.2, 10.4))
    add("pelvis", "rag_b", (-3.2, 4.2, 3.0), (3.2, 5.4, 11.4), u["broc"], rot=(14, 0, 0), orig=(0, 4.8, 11.0))
    add("torso", "tr", (-4.8, -5.6, 13.4), (4.8, 1.8, 25.4), u["p1"], rot=(26, 0, 0), orig=(0, -1.8, 19.4))
    add("torso", "soul", (-2.0, -5.0, 16.0), (2.0, -1.4, 22.0), u["cry"], rot=(26, 0, 0), orig=(0, -1.8, 19.4))
    for ri, rz in enumerate((15.8, 18.8, 21.8)):
        add("torso", f"sp_{ri}", (-0.8, 1.4 - ri * 0.8, rz), (0.8, 4.4 - ri * 0.8, rz + 1.8), u["ant"], rot=(12, 0, 0), orig=(0, 2.4 - ri * 0.8, rz + 0.8))
        for sgn in (-1.0, 1.0):
            add("torso", f"rb_{ri}_{int(sgn)}", (1.4 * sgn, -6.2, rz), (5.0 * sgn, -3.6, rz + 1.1), u["ant"], rot=(26, -16 * sgn, 8 * sgn), orig=(3.2 * sgn, -4.8, rz + 0.5))
    # Iron Pillory Collar around Neck + Snarling Ghoul Skull!
    add("torso", "col", (-4.8, -7.8, 23.6), (4.8, -2.4, 25.6), u["met"], rot=(18, 0, 0), orig=(0, -5.0, 24.6))
    add("head", "hd", (-3.4, -10.8, 24.4), (3.4, -3.6, 30.8), u["p1"], {"north": u["face"]})
    add("head", "jw", (-2.6, -10.4, 22.2), (2.6, -5.8, 24.6), u["ant"], rot=(-16, 0, 0), orig=(0, -6.4, 24.0))
    for sgn in (-1.0, 1.0):
        add("head", f"er_{int(sgn)}", (3.4 * sgn - 0.6, -7.4, 27.6), (3.4 * sgn + 0.6, -4.4, 32.0), u["p1"], rot=(-22, 24 * sgn, 0), orig=(3.4 * sgn, -5.8, 28.0))
    # Long Ape-like Arms with Broken Rusted Shackles, Dangling Chains & 3 Long Bone Claws each!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 6.4 * sgn
        add(bnm, f"sh_{bnm}", (ax - 2.0, -5.4, 21.4), (ax + 2.0, -1.2, 25.0), u["p2"])
        add(bnm, f"au_{bnm}", (ax - 1.5, -5.4, 15.0), (ax + 1.5, -2.2, 22.2), u["p1"], rot=(16, 0, 0), orig=(ax, -3.8, 21.6))
        add(bnm, f"al_{bnm}", (ax - 1.4, -8.8, 8.2), (ax + 1.4, -4.4, 16.0), u["p1"], rot=(-18, 0, 0), orig=(ax, -5.4, 15.2))
        add(bnm, f"shk_{bnm}", (ax - 2.0, -9.2, 10.0), (ax + 2.0, -4.8, 12.6), u["met"])
        for ci in range(3):
            add(bnm, f"ch{ci}_{bnm}", (ax + 1.2 * sgn - 0.5, -7.6, 5.2 + ci * 1.8), (ax + 1.2 * sgn + 0.5, -6.2, 7.2 + ci * 1.8), u["met"], rot=(0, 45 * (ci % 2), 0), orig=(ax + 1.2 * sgn, -6.9, 6.2 + ci * 1.8))
        for cl, dx in enumerate((-0.9, 0.0, 0.9)):
            add(bnm, f"cl{cl}_{bnm}", (ax + dx - 0.35, -10.8, 5.4), (ax + dx + 0.35, -7.0, 8.8), u["ant"], rot=(28, 0, 0), orig=(ax + dx, -7.6, 8.4))
    # Bent Digitigrade Ghoul Legs
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 3.2 * sgn
        add(bnm, f"lu_{bnm}", (lx - 1.7, -0.4, 5.2), (lx + 1.7, 3.8, 11.4), u["p1"], rot=(-16, 0, 0), orig=(lx, 1.8, 10.6))
        add(bnm, f"ll_{bnm}", (lx - 1.4, 0.4, 0.6), (lx + 1.4, 3.4, 6.2), u["dk"], rot=(18, 0, 0), orig=(lx, 1.8, 5.6))
        add(bnm, f"ft_{bnm}", (lx - 1.7, -2.6, 0.0), (lx + 1.7, 2.6, 1.6), u["ant"])
    return _fin(sc, cid, "Normal", "HUMANOID_MOB", arm, p, tex)


# #02 Grave-Lantern Wraith — Floating Hooded Specter with Swinging Iron Soul-Lantern & Ethereal Tail!
def build_02_lantern_wraith(sc):
    cid = "noctharis_lantern_wraith"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.46, metallic=0.22)
    u = _u()
    arm = create_armature(sc, "LanternWraithV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 15.0)), ("torso", "pelvis", (0, 0, 22.0)),
        ("head", "torso", (0, -1.5, 33.5)), ("arm_r", "torso", (-7.5, 0, 30.5)),
        ("weapon_r", "arm_r", (-9.0, -7.0, 22.0)), ("arm_l", "torso", (7.5, 0, 30.5)),
        ("leg_r", "pelvis", (-3.0, 0, 12.0)), ("leg_l", "pelvis", (3.0, 0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "lw")
    # Swirling Tapered Spectral Shroud Tail (floating 4px off ground!)
    add("pelvis", "tl1", (-5.0, -3.8, 13.0), (5.0, 3.8, 22.4), u["p1"], rot=(8, 0, 0), orig=(0, 0, 18.0))
    add("pelvis", "tl2", (-3.6, -2.4, 7.6), (3.6, 4.6, 14.4), u["broc"], rot=(18, 0, 0), orig=(0, 1.0, 11.0))
    add("pelvis", "tl3", (-2.0, 0.8, 4.2), (2.0, 7.4, 9.6), u["cry"], rot=(28, 0, 0), orig=(0, 3.6, 7.0))
    for ti, ang in enumerate((-55, -22, 22, 55)):
        r = math.radians(ang)
        add("pelvis", f"rb_{ti}", (math.sin(r) * 5.2 - 1.1, math.cos(r) * 3.8 - 1.0, 6.2), (math.sin(r) * 5.2 + 1.1, math.cos(r) * 3.8 + 1.0, 19.6), u["p1"] if ti % 2 == 0 else u["broc"], rot=(12, ang, 0), orig=(math.sin(r) * 5.2, math.cos(r) * 3.8, 19.0))
    # Layered Gothic Mantle + Glowing Rib-Void + Deep Pointed Executioner Hood!
    add("torso", "tr", (-5.6, -3.6, 21.0), (5.6, 3.6, 33.4), u["p1"])
    add("torso", "core", (-2.2, -4.4, 24.4), (2.2, -2.4, 30.2), u["cry"], rot=(0, 0, 45), orig=(0, -3.4, 27.3))
    add("torso", "mnt", (-7.6, -4.4, 28.4), (7.6, 4.6, 33.8), u["broc"], rot=(8, 0, 0), orig=(0, 0, 31.0))
    add("head", "hd_in", (-3.4, -4.8, 33.4), (3.4, 2.2, 40.2), u["dk"], {"north": u["face"]})
    add("head", "hd_t", (-4.4, -5.8, 38.6), (4.4, 4.0, 42.6), u["p1"], rot=(-12, 0, 0), orig=(0, -1.0, 40.6))
    add("head", "hd_p", (-2.8, 1.0, 38.0), (2.8, 8.8, 43.4), u["broc"], rot=(-28, 0, 0), orig=(0, 2.0, 40.6))
    for sgn in (-1.0, 1.0):
        add("head", f"hd_s_{int(sgn)}", (4.0 * sgn - 1.0, -5.6, 32.8), (4.0 * sgn + 1.0, 3.4, 40.6), u["p1"])
    # Flowing Sleeve Arms + Swinging Cursed Gothic Iron Soul-Lantern on Right Arm!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 7.4 * sgn
        add(bnm, f"sh_{bnm}", (ax - 2.6, -3.2, 28.2), (ax + 2.6, 3.2, 33.4), u["met"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 30.8))
        add(bnm, f"sl_{bnm}", (ax - 1.8, -6.4, 22.0), (ax + 1.8, 1.4, 29.4), u["p1"], rot=(26, 0, 0), orig=(ax, -1.0, 28.8))
        add(bnm, f"drp_{bnm}", (ax - 1.4, -4.4, 13.6), (ax + 1.4, 0.2, 24.4), u["broc"], rot=(12, 0, 0), orig=(ax, -2.0, 24.0))
        add(bnm, f"cl_{bnm}", (ax - 1.0, -9.8, 20.6), (ax + 1.0, -5.8, 23.4), u["ant"])
    # Swinging Cursed Gothic Lantern (hook + iron roof + glowing cyan soul-flame + 4 corner bars + bottom spike!)
    wx, wy, wz = -9.0, -8.8, 21.0
    add("weapon_r", "ln_hk", (wx - 0.5, wy - 0.5, wz - 3.6), (wx + 0.5, wy + 0.5, wz + 1.4), u["met"])
    add("weapon_r", "ln_tp", (wx - 2.8, wy - 2.8, wz - 5.2), (wx + 2.8, wy + 2.8, wz - 3.2), u["met"])
    add("weapon_r", "ln_cr", (wx - 2.0, wy - 2.0, wz - 11.0), (wx + 2.0, wy + 2.0, wz - 5.0), u["cry"])
    add("weapon_r", "ln_bt", (wx - 2.6, wy - 2.6, wz - 12.4), (wx + 2.6, wy + 2.6, wz - 10.8), u["met"])
    add("weapon_r", "ln_sp", (wx - 0.8, wy - 0.8, wz - 15.6), (wx + 0.8, wy + 0.8, wz - 12.0), u["gld"])
    for cx in (-2.2, 2.2):
        for cy in (-2.2, 2.2):
            add("weapon_r", f"lb_{int(cx)}_{int(cy)}", (wx + cx - 0.4, wy + cy - 0.4, wz - 11.2), (wx + cx + 0.4, wy + cy + 0.4, wz - 4.8), u["dk"])
    return _fin(sc, cid, "Normal", "HUMANOID_MOB", arm, p, tex)


# #03 Cursed Plague-Crow — Gothic Raven wearing Cracked Iron Plague-Doctor Beak-Mask & Soul-Censer!
def build_03_plague_raven(sc):
    cid = "noctharis_plague_raven"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.22)
    u = _u()
    arm = create_armature(sc, "PlagueRavenV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 16.0)), ("head", "body", (0, -8.0, 18.5)),
        ("wing_l", "body", (4.0, -1.5, 17.5)), ("wing_r", "body", (-4.0, -1.5, 17.5)),
        ("tail", "body", (0, 8.0, 15.0)), ("leg_l", "body", (2.2, 0.5, 10.5)), ("leg_r", "body", (-2.2, 0.5, 10.5)),
    ])
    p, add = _adder(sc, arm, mat, "pr")
    add("body", "bd", (-3.8, -5.6, 12.4), (3.8, 7.0, 19.0), u["p1"], {"up": u["p2"]}, rot=(-14, 0, 0), orig=(0, 0.7, 15.6))
    # Tattered plague-cloak shoulder cape + iron chest cross-band + swinging soul-censer under chest!
    add("body", "cp", (-4.8, -6.2, 16.0), (4.8, 3.0, 20.4), u["broc"], rot=(-10, 0, 0), orig=(0, -1.6, 18.2))
    add("body", "cn_c", (-1.4, -5.0, 6.2), (1.4, -2.2, 10.2), u["cry"], rot=(0, 0, 45), orig=(0, -3.6, 8.2))
    add("body", "cn_t", (-1.8, -5.4, 9.6), (1.8, -1.8, 11.4), u["met"])
    # Cracked Bone-Iron Plague-Doctor Beak Mask + Wide-Brimmed Tattered Hat!
    add("head", "hd", (-2.8, -13.4, 16.6), (2.8, -7.4, 21.8), u["ant"], {"north": u["face"]})
    add("head", "bk1", (-1.5, -18.8, 17.0), (1.5, -13.0, 20.2), u["ant"], rot=(10, 0, 0), orig=(0, -13.2, 18.6))
    add("head", "bk2", (-0.9, -22.2, 15.6), (0.9, -18.2, 18.4), u["met"], rot=(26, 0, 0), orig=(0, -18.4, 17.6))
    add("head", "hat_b", (-4.8, -14.6, 21.0), (4.8, -6.2, 22.4), u["dk"])
    add("head", "hat_t", (-2.6, -12.6, 22.0), (2.6, -8.2, 26.2), u["p1"], rot=(-12, 0, 0), orig=(0, -10.4, 24.0))
    # 16-Blade Tattered Gothic Raven Wings!
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"sp1_{bnm}", (4.0 * sgn, -4.6, 17.4), (15.4 * sgn, -2.6, 19.6), u["met"], rot=(0, -10 * sgn, 18 * sgn), orig=(4.0 * sgn, -3.6, 18.4))
        add(bnm, f"sp2_{bnm}", (14.4 * sgn, -5.4, 20.0), (25.6 * sgn, -3.6, 21.6), u["ant"], rot=(0, -4 * sgn, -8 * sgn), orig=(14.6 * sgn, -4.4, 20.8))
        for fi, (x1, x2, y1, y2, z1, rz, uv) in enumerate((
            (4.4, 13.0, -3.8, 4.8, 17.0, 18, u["p1"]),
            (9.6, 18.6, -4.4, 4.2, 18.6, 10, u["p2"]),
            (15.2, 24.6, -5.0, 2.2, 19.8, -2, u["p1"]),
            (20.6, 30.0, -5.4, -0.6, 19.4, -14, u["cry"]),
            (6.2, 15.2, 3.6, 9.2, 15.8, 12, u["broc"]),
            (12.6, 21.8, 2.6, 8.0, 17.0, 2, u["dk"]),
        )):
            add(bnm, f"f{fi}_{bnm}", (x1 * sgn, y1, z1), (x2 * sgn, y2, z1 + 1.1), uv, rot=(0, -8 * sgn, rz * sgn), orig=(x1 * sgn, -1.0, z1 + 0.5))
    for ti, tang in enumerate((-28, -14, 0, 14, 28)):
        add("tail", f"tl_{ti}", (-1.2, 7.0, 13.6), (1.2, 19.4 if ti == 2 else 16.0, 15.0), u["p1"] if ti % 2 == 0 else u["p2"], rot=(-16, tang, 0), orig=(0, 7.4, 14.4))
    for sgn, bnm in ((1.0, "leg_l"), (-1.0, "leg_r")):
        add(bnm, f"lg_{bnm}", (2.2 * sgn - 0.8, -0.8, 6.2), (2.2 * sgn + 0.8, 1.2, 13.2), u["met"])
        for ci, dx in enumerate((-0.7, 0.0, 0.7)):
            add(bnm, f"cl{ci}_{bnm}", (2.2 * sgn + dx - 0.3, -2.8, 5.2), (2.2 * sgn + dx + 0.3, -0.4, 6.6), u["ant"], rot=(26, 0, 0), orig=(2.2 * sgn + dx, -0.6, 6.2))
    return _fin(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex)


# #04 Skeletal Barghest Hound — Gaunt Undead Hellhound with Glowing Soul-Ribcage & Spiked Iron Collar!
def build_04_grave_hound(sc):
    cid = "noctharis_grave_hound"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.34)
    u = _u()
    arm = create_armature(sc, "GraveHoundV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 12.0)), ("chest", "body", (0, -4.5, 14.0)),
        ("neck", "chest", (0, -9.5, 16.0)), ("head", "neck", (0, -14.0, 17.5)), ("jaw", "head", (0, -17.5, 14.5)),
        ("leg_fl", "chest", (4.4, -6.5, 13.0)), ("leg_fr", "chest", (-4.4, -6.5, 13.0)),
        ("leg_bl", "body", (4.0, 6.5, 11.5)), ("leg_br", "body", (-4.0, 6.5, 11.5)),
        ("tail_base", "body", (0, 10.5, 11.5)), ("tail_tip", "tail_base", (0, 18.0, 10.5)),
    ])
    p, add = _adder(sc, arm, mat, "gh")
    # Skeletal exposed spine + glowing cyan soul-ribcage + tattered shadow-cape + rusted spiked iron collar!
    add("body", "pelv", (-3.4, 0.5, 9.0), (3.4, 10.4, 14.2), u["p1"], rot=(-12, 0, 0), orig=(0, 5.4, 11.6))
    add("chest", "soul", (-3.2, -8.6, 10.4), (3.2, 0.6, 16.6), u["cry"])
    add("chest", "spn", (-1.6, -9.2, 15.6), (1.6, 10.0, 18.0), u["ant"])
    for ri, ry in enumerate((-7.4, -4.4, -1.4, 1.6)):
        for sgn in (-1.0, 1.0):
            add("chest", f"rb_{ri}_{int(sgn)}", (3.8 * sgn - 0.8, ry - 0.7, 9.8), (3.8 * sgn + 0.8, ry + 0.7, 16.6), u["ant"], rot=(0, 12 * sgn, 14 * sgn), orig=(3.4 * sgn, ry, 13.2))
        add("chest", f"dsp_{ri}", (-0.7, ry - 0.8, 17.6), (0.7, ry + 0.8, 22.0 - ri * 0.6), u["met"] if ri % 2 == 0 else u["cry"], rot=(-24, 0, 0), orig=(0, ry, 17.8))
    # Heavy Rusted Spiked Iron Collar around Neck!
    add("neck", "nk", (-2.6, -12.8, 13.0), (2.6, -7.8, 18.4), u["p1"])
    add("neck", "col", (-3.8, -11.4, 12.2), (3.8, -8.6, 19.6), u["met"])
    for ci, ang in enumerate((-60, -20, 20, 60)):
        r = math.radians(ang)
        add("neck", f"csp_{ci}", (math.sin(r) * 4.4 - 0.6, -10.6, 16.0 + math.cos(r) * 4.0 - 0.6), (math.sin(r) * 4.4 + 0.6, -9.4, 16.0 + math.cos(r) * 4.0 + 2.4), u["gld"], rot=(0, 0, -ang), orig=(math.sin(r) * 4.4, -10.0, 16.0 + math.cos(r) * 4.0))
    # Bleached Hound Skull + Snarling Fanged Jaw + Glowing Spectral Ears!
    add("head", "sk", (-3.4, -18.8, 14.8), (3.4, -11.6, 20.6), u["ant"], {"north": u["face"]})
    add("head", "sn", (-2.2, -23.6, 15.2), (2.2, -18.4, 18.4), u["ant"])
    add("jaw", "jw", (-2.0, -22.8, 12.6), (2.0, -16.0, 14.8), u["dk"], rot=(-18, 0, 0), orig=(0, -16.6, 14.2))
    for sgn in (-1.0, 1.0):
        add("head", f"fg_{int(sgn)}", (1.5 * sgn - 0.35, -23.0, 13.4), (1.5 * sgn + 0.35, -22.0, 15.8), u["ant"])
        add("head", f"er_{int(sgn)}", (3.0 * sgn - 0.7, -14.2, 19.8), (3.0 * sgn + 0.7, -11.8, 25.4), u["cry"], rot=(-22, 18 * sgn, 0), orig=(3.0 * sgn, -13.0, 20.2))
    for sgn, bnm, fy, top_z in ((1, "leg_fl", -6.5, 14.0), (-1, "leg_fr", -6.5, 14.0), (1, "leg_bl", 6.5, 12.4), (-1, "leg_br", 6.5, 12.4)):
        cx = 4.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.5, fy - 1.6, 6.2), (cx + 1.5, fy + 1.6, top_z), u["ant"], rot=(-14 if fy > 0 else 10, 0, 0), orig=(cx, fy, top_z - 1.0))
        add(bnm, f"l_{bnm}", (cx - 1.2, fy - 1.2, 1.0), (cx + 1.2, fy + 1.2, 7.0), u["met"], rot=(16 if fy > 0 else -8, 0, 0), orig=(cx, fy, 6.4))
        add(bnm, f"pw_{bnm}", (cx - 1.5, fy - 3.0, 0.0), (cx + 1.5, fy + 1.4, 1.6), u["cry"])
    add("tail_base", "t1", (-1.1, 10.0, 10.2), (1.1, 18.2, 12.6), u["ant"], rot=(-10, 0, 0), orig=(0, 10.4, 11.4))
    add("tail_tip", "t2", (-1.4, 17.4, 9.6), (1.4, 24.4, 12.2), u["cry"], rot=(14, 0, 0), orig=(0, 18.0, 10.8))
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #05 Cursed Iron-Maiden Coffin Mimic — Lumbering Gothic Coffin with Gaping Bone-Teeth Lid & Spectral Arms!
def build_05_coffin_mimic(sc):
    cid = "noctharis_coffin_mimic"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.40)
    u = _u()
    arm = create_armature(sc, "CoffinMimicV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 9.0)), ("torso", "pelvis", (0, 0, 18.0)),
        ("core_crystal", "torso", (0, -4.5, 19.0)), ("head", "torso", (0, 4.0, 26.0)),
        ("arm_r", "torso", (-8.5, -2.0, 20.0)), ("arm_l", "torso", (8.5, -2.0, 20.0)),
        ("leg_r", "pelvis", (-4.8, 0, 8.0)), ("leg_l", "pelvis", (4.8, 0, 8.0)),
    ])
    p, add = _adder(sc, arm, mat, "cm")
    # Hexagonal tapered gothic coffin body + rusted iron corner-bands + gaping hinged lid + bone fangs + violet soul-tongue!
    add("pelvis", "cf_b", (-6.2, -4.4, 7.6), (6.2, 4.4, 14.6), u["p1"])
    add("torso", "cf_m", (-7.8, -4.8, 14.2), (7.8, 4.8, 25.4), u["p1"])
    add("torso", "cf_t", (-5.8, -4.4, 25.0), (5.8, 4.4, 31.4), u["p1"])
    add("torso", "ir1", (-8.2, -5.2, 14.4), (8.2, 5.2, 16.4), u["met"])
    add("torso", "ir2", (-8.2, -5.2, 23.8), (8.2, 5.2, 25.8), u["met"])
    add("core_crystal", "maw", (-5.4, -5.4, 14.6), (5.4, -2.2, 25.0), u["cry"])
    # Swirling Spectral Violet Tongue lashing out!
    add("core_crystal", "tg1", (-2.0, -10.8, 17.6), (2.0, -4.4, 20.2), u["cry"], rot=(-16, 0, 0), orig=(0, -4.8, 19.0))
    add("core_crystal", "tg2", (-1.4, -15.4, 19.4), (1.4, -10.0, 21.8), u["cap"], rot=(20, 0, 0), orig=(0, -10.4, 20.2))
    # Hinged Gaping Coffin Lid angled open at 36 deg with Cross Emblem & 8 Iron-Bone Spikes!
    add("head", "lid", (-7.4, -7.8, 15.0), (7.4, -5.0, 31.0), u["p2"], {"north": u["face"]}, rot=(-38, 0, 0), orig=(0, -5.2, 29.0))
    add("head", "crs_v", (-1.2, -8.6, 17.6), (1.2, -7.2, 29.4), u["gld"], rot=(-38, 0, 0), orig=(0, -5.2, 29.0))
    add("head", "crs_h", (-4.4, -8.6, 23.6), (4.4, -7.2, 25.8), u["gld"], rot=(-38, 0, 0), orig=(0, -5.2, 29.0))
    for ti, tx in enumerate((-4.4, -1.6, 1.6, 4.4)):
        add("torso", f"th_b_{ti}", (tx - 0.6, -5.8, 13.8), (tx + 0.6, -4.2, 17.2), u["ant"])
        add("head", f"th_t_{ti}", (tx - 0.6, -7.2, 22.8), (tx + 0.6, -5.6, 26.2), u["ant"], rot=(-38, 0, 0), orig=(0, -5.2, 29.0))
    # Twin Spectral Grasping Skeletal Arms bursting out of the coffin sides!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 8.4 * sgn
        add(bnm, f"a1_{bnm}", (ax - 1.4, -4.8, 18.0), (ax + 1.4, 0.8, 21.4), u["ant"], rot=(0, -24 * sgn, 14 * sgn), orig=(ax, -1.6, 19.6))
        add(bnm, f"a2_{bnm}", (ax + 2.4 * sgn - 1.2, -11.4, 17.2), (ax + 2.4 * sgn + 1.2, -4.2, 20.4), u["cry"], rot=(12, 18 * sgn, 0), orig=(ax + 2.2 * sgn, -4.8, 18.8))
        for cl, dx in enumerate((-0.9, 0.0, 0.9)):
            add(bnm, f"cl{cl}_{bnm}", (ax + 2.4 * sgn + dx - 0.3, -14.8, 16.4), (ax + 2.4 * sgn + dx + 0.3, -10.8, 19.4), u["ant"])
    # 2 Heavy Stumpy Iron-Clawed Coffin Legs
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 4.8 * sgn
        add(bnm, f"l1_{bnm}", (lx - 2.2, -2.4, 0.0), (lx + 2.2, 2.4, 8.6), u["met"])
        add(bnm, f"ft_{bnm}", (lx - 2.4, -4.2, 0.0), (lx + 2.4, 2.2, 2.0), u["ant"])
    return _fin(sc, cid, "Normal", "HEAVY_CONSTRUCT", arm, p, tex)


# #06 Sepulcher Bone-Crossbowman — Hooded Undead Marksman with Rib-Armor, Gothic Crossbow & Soul-Quiver!
def build_06_bone_archer(sc):
    cid = "noctharis_bone_archer"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.34)
    u = _u()
    arm = create_armature(sc, "BoneArcherV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 12.0)), ("torso", "pelvis", (0, 0, 18.0)),
        ("head", "torso", (0, 0, 29.0)), ("arm_r", "torso", (-6.6, 0, 27.0)),
        ("weapon_r", "arm_r", (-5.0, -7.0, 21.0)), ("arm_l", "torso", (6.6, 0, 27.0)),
        ("leg_r", "pelvis", (-2.6, 0, 12.0)), ("leg_l", "pelvis", (2.6, 0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "ba")
    add("pelvis", "blt", (-4.8, -3.2, 11.4), (4.8, 3.2, 14.2), u["met"])
    add("pelvis", "tab", (-2.6, -3.8, 3.6), (2.6, -2.6, 12.0), u["broc"])
    for sgn in (-1.0, 1.0):
        add("pelvis", f"ts_{int(sgn)}", (4.2 * sgn - 1.3, -2.8, 5.4), (4.2 * sgn + 1.3, 2.8, 12.2), u["p2"], rot=(0, 14 * sgn, 0), orig=(4.2 * sgn, 0, 12.0))
    add("torso", "spn", (-1.6, -1.6, 14.0), (1.6, 1.8, 28.6), u["ant"])
    add("torso", "soul", (-2.4, -2.8, 18.0), (2.4, 1.2, 25.4), u["cry"])
    for ri, rz in enumerate((17.6, 20.6, 23.6, 26.4)):
        for sgn in (-1.0, 1.0):
            add("torso", f"rb_{ri}_{int(sgn)}", (1.4 * sgn, -3.6, rz), (4.8 * sgn, 2.0, rz + 1.1), u["ant"])
    # Back Gothic Soul-Quiver with 3 Glowing Bolts + Tattered Cloak!
    add("torso", "qvr", (1.2, 2.6, 15.0), (5.4, 6.2, 27.6), u["met"], rot=(0, 0, -18), orig=(3.2, 4.4, 21.0))
    for bi, bx in enumerate((2.0, 3.2, 4.4)):
        add("torso", f"blt_{bi}", (bx - 0.4, 3.8, 26.8), (bx + 0.4, 4.8, 32.6), u["cry"], rot=(0, 0, -18), orig=(3.2, 4.4, 21.0))
    add("torso", "cp", (-5.6, 3.2, 3.2), (5.6, 4.4, 28.4), u["broc"], rot=(10, 0, 0), orig=(0, 3.8, 28.0))
    # Hooded Skull + Cracked Iron Ranger Visor!
    add("head", "sk", (-3.6, -4.0, 28.8), (3.6, 3.6, 36.2), u["ant"], {"north": u["face"]})
    add("head", "hd_t", (-4.2, -4.6, 34.4), (4.2, 4.6, 38.2), u["p2"], rot=(-10, 0, 0), orig=(0, 0, 36.2))
    add("head", "hd_b", (-3.4, 2.2, 30.0), (3.4, 6.4, 37.4), u["broc"], rot=(-20, 0, 0), orig=(0, 3.6, 34.0))
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 6.4 * sgn
        add(bnm, f"sh_{bnm}", (ax - 2.2, -2.8, 25.0), (ax + 2.2, 2.8, 28.8), u["met"], rot=(0, 16 * sgn, 0), orig=(ax, 0, 27.0))
        add(bnm, f"au_{bnm}", (ax - 1.3, -1.6, 20.0), (ax + 1.3, 1.6, 25.6), u["ant"])
        add(bnm, f"al_{bnm}", (ax - 1.3, -7.8, 19.4), (ax + 1.3, -0.4, 22.4), u["met"], rot=(0, 14 * sgn, 0), orig=(ax, -1.0, 21.0))
    # Ornate Gothic Bone-and-Iron Heavy Crossbow with Glowing Soul-Bolt!
    wx, wy, wz = -3.4, -8.8, 21.0
    add("weapon_r", "xb_st", (wx - 1.0, wy - 7.4, wz - 1.2), (wx + 1.0, wy + 3.4, wz + 1.2), u["met"])
    add("weapon_r", "xb_l1", (wx - 7.6, wy - 6.8, wz - 0.8), (wx + 7.6, wy - 4.8, wz + 0.8), u["ant"])
    add("weapon_r", "xb_bt", (wx - 0.5, wy - 10.6, wz + 0.6), (wx + 0.5, wy - 1.0, wz + 1.8), u["cry"])
    for sgn in (-1.0, 1.0):
        add("weapon_r", f"xb_t_{int(sgn)}", (wx + 7.6 * sgn - 1.0, wy - 5.2, wz - 1.0), (wx + 7.6 * sgn + 1.0, wy - 1.4, wz + 1.0), u["gld"], rot=(0, 24 * sgn, 0), orig=(wx + 7.6 * sgn, wy - 5.0, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 2.6 * sgn
        add(bnm, f"lu_{bnm}", (lx - 1.3, -1.4, 5.4), (lx + 1.3, 1.4, 12.2), u["ant"])
        add(bnm, f"ll_{bnm}", (lx - 1.6, -1.8, 0.0), (lx + 1.6, 1.8, 5.8), u["met"])
    return _fin(sc, cid, "Normal", "HUMANOID_MOB", arm, p, tex)


# #07 Ossuary Bone-Weaver — 8-Legged Skull-Abdomen Crypt Spider with Iron Leg-Splints & Soul-Spinneret!
def build_07_tomb_spider(sc):
    cid = "noctharis_tomb_spider"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.46, metallic=0.32)
    u = _u()
    arm = create_armature(sc, "TombSpiderV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 9.0)), ("chest", "body", (0, -5.0, 8.5)),
        ("neck", "chest", (0, -8.5, 8.0)), ("head", "neck", (0, -11.5, 8.0)), ("jaw", "head", (0, -14.5, 6.5)),
        ("leg_fl", "chest", (6.5, -5.0, 8.0)), ("leg_fr", "chest", (-6.5, -5.0, 8.0)),
        ("leg_bl", "body", (6.5, 4.0, 8.0)), ("leg_br", "body", (-6.5, 4.0, 8.0)),
        ("tail_base", "body", (0, 12.0, 9.5)), ("tail_tip", "tail_base", (0, 16.0, 9.5)),
    ])
    p, add = _adder(sc, arm, mat, "ts")
    # Giant Ossuary Rib-Cage & Skull Abdomen housing Glowing Violet Soul-Sack!
    add("body", "ab_s", (-5.6, -0.5, 5.6), (5.6, 12.4, 13.8), u["cry"])
    add("body", "ab_t", (-6.4, 0.5, 11.4), (6.4, 11.6, 15.6), u["ant"], {"up": u["p2"]})
    for ri, ry in enumerate((1.6, 5.2, 8.8)):
        for sgn in (-1.0, 1.0):
            add("body", f"rb_{ri}_{int(sgn)}", (6.2 * sgn - 1.0, ry - 0.9, 6.2), (6.2 * sgn + 1.0, ry + 0.9, 14.4), u["ant"], rot=(0, 0, -14 * sgn), orig=(6.2 * sgn, ry, 10.2))
    add("tail_base", "spn", (-2.6, 11.8, 7.6), (2.6, 15.8, 12.0), u["met"], {"south": u["cry"]})
    # Armored Thorax + Multi-Eyed Skull Head + Twin Serrated Iron-Fang Chelicerae!
    add("chest", "th", (-5.0, -9.2, 5.6), (5.0, 0.2, 11.4), u["p1"], {"up": u["met"]})
    add("head", "hd", (-4.0, -14.2, 5.6), (4.0, -8.6, 10.6), u["ant"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("jaw", f"fg_{int(sgn)}", (2.0 * sgn - 0.9, -18.2, 4.8), (2.0 * sgn + 0.9, -13.6, 8.2), u["ant"], rot=(18, 16 * sgn, 0), orig=(2.0 * sgn, -14.0, 7.2))
        add("head", f"pd_{int(sgn)}", (4.4 * sgn - 0.9, -16.8, 5.4), (4.4 * sgn + 0.9, -11.0, 8.0), u["met"], rot=(0, -18 * sgn, 0), orig=(4.4 * sgn, -11.6, 6.6))
    # 8 Tall Arched Bone-and-Iron Spider Legs (4 per side: femur angled high + iron knee-spike + tapered tibia!)
    for sgn in (-1.0, 1.0):
        for li, (ly, yaw) in enumerate(((-7.0, -28), (-3.0, -10), (1.0, 10), (5.0, 28))):
            bnm = ("leg_fl" if sgn > 0 else "leg_fr") if li < 2 else ("leg_bl" if sgn > 0 else "leg_br")
            add(bnm, f"lf_{int(sgn)}_{li}", (5.0 * sgn, ly - 0.9, 7.2), (14.4 * sgn, ly + 0.9, 9.4), u["ant"], rot=(0, yaw * sgn, 34 * sgn), orig=(5.2 * sgn, ly, 8.2))
            add(bnm, f"lt_{int(sgn)}_{li}", (12.8 * sgn, ly - 0.8, 0.0), (15.0 * sgn, ly + 0.8, 14.2), u["met"], rot=(0, yaw * sgn, -16 * sgn), orig=(13.8 * sgn, ly, 13.6))
            add(bnm, f"kn_{int(sgn)}_{li}", (13.0 * sgn, ly - 0.7, 13.0), (15.4 * sgn, ly + 0.7, 16.0), u["cry"])
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #08 Hollow Bell-Acolyte — Gothic Cultist wearing a Giant Cracked Funeral-Bell Helm & Iron Censer-Flail!
def build_08_bell_acolyte(sc):
    cid = "noctharis_bell_acolyte"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.46, metallic=0.46)
    u = _u()
    arm = create_armature(sc, "BellAcolyteV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 12.0)), ("torso", "pelvis", (0, 0, 19.0)),
        ("head", "torso", (0, 0, 30.0)), ("arm_r", "torso", (-7.2, 0, 27.5)),
        ("weapon_r", "arm_r", (-8.0, -4.0, 17.5)), ("arm_l", "torso", (7.2, 0, 27.5)),
        ("leg_r", "pelvis", (-2.8, 0, 12.0)), ("leg_l", "pelvis", (2.8, 0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "bc")
    # Layered Gothic Vestments + Hanging Iron Seal Chains + Shoulder Candelabras!
    add("pelvis", "rb", (-5.4, -4.0, 1.4), (5.4, 4.0, 14.6), u["p1"])
    add("pelvis", "st_f", (-2.6, -4.8, 1.0), (2.6, -3.4, 15.0), u["broc"], {"north": u["gld"]})
    add("torso", "tr", (-5.6, -3.8, 14.4), (5.6, 3.8, 29.6), u["p1"], {"north": u["broc"]})
    add("torso", "cl", (-7.4, -4.4, 26.2), (7.4, 4.4, 30.4), u["met"])
    for sgn in (-1.0, 1.0):
        add("torso", f"cd_{int(sgn)}", (6.2 * sgn - 0.8, 2.2, 29.8), (6.2 * sgn + 0.8, 3.8, 36.8), u["ant"])
        add("torso", f"fl_{int(sgn)}", (6.2 * sgn - 0.9, 2.1, 36.6), (6.2 * sgn + 0.9, 3.9, 39.2), u["cry"])
    # ICONIC GIANT CRACKED IRON FUNERAL-BELL HELM with Top Ring & Glowing Slit!
    add("head", "bl_b", (-5.2, -5.2, 29.4), (5.2, 5.2, 33.4), u["p2"])
    add("head", "bl_m", (-4.4, -4.4, 33.0), (4.4, 4.4, 39.2), u["p2"], {"north": u["face"]})
    add("head", "bl_t", (-3.2, -3.2, 38.8), (3.2, 3.2, 42.0), u["met"])
    add("head", "bl_r", (-1.8, -1.0, 41.8), (1.8, 1.0, 45.4), u["gld"])
    # Arms + Heavy Iron Censer-Flail (Right) & Cursed Iron Bell-Book (Left)
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 7.2 * sgn
        add(bnm, f"sh_{bnm}", (ax - 2.4, -3.0, 25.0), (ax + 2.4, 3.0, 29.4), u["met"], rot=(0, 16 * sgn, 0), orig=(ax, 0, 27.2))
        add(bnm, f"au_{bnm}", (ax - 1.7, -2.0, 19.6), (ax + 1.7, 2.0, 25.8), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 1.6, -4.8, 16.0), (ax + 1.6, 0.2, 20.6), u["broc"], rot=(22, 0, 0), orig=(ax, -1.0, 20.0))
    add("arm_l", "bk", (7.4, -7.8, 15.0), (10.6, -2.2, 21.8), u["broc"], {"north": u["cry"]})
    wx, wy, wz = -8.0, -4.0, 17.5
    add("weapon_r", "fl_h", (wx - 0.8, wy - 0.8, wz - 6.0), (wx + 0.8, wy + 0.8, wz + 14.0), u["dk"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "fl_c", (wx - 0.6, wy - 5.4, wz + 6.0), (wx + 0.6, wy - 3.8, wz + 14.0), u["met"])
    add("weapon_r", "fl_b", (wx - 2.8, wy - 7.4, wz + 1.0), (wx + 2.8, wy - 1.8, wz + 6.6), u["met"], {"north": u["cry"]}, rot=(0, 0, 45), orig=(wx, wy - 4.6, wz + 3.8))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 2.8 * sgn
        add(bnm, f"l_{bnm}", (lx - 1.7, -1.8, 0.0), (lx + 1.7, 1.8, 5.0), u["dk"])
    return _fin(sc, cid, "Normal", "HUMANOID_MOB", arm, p, tex)


# #09 Spire Stone-Gargoyle — Crouched Winged Cathedral Gargoyle with Horned Crest & Jagged Bat-Wings!
def build_09_gargoyle_imp(sc):
    cid = "noctharis_gargoyle_imp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.70, metallic=0.14)
    u = _u()
    arm = create_armature(sc, "GargoyleImpV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 15.0)), ("head", "body", (0, -5.5, 22.0)),
        ("wing_l", "body", (5.0, 2.0, 20.0)), ("wing_r", "body", (-5.0, 2.0, 20.0)),
        ("tail", "body", (0, 5.5, 11.0)), ("leg_l", "body", (3.6, 0, 10.0)), ("leg_r", "body", (-3.6, 0, 10.0)),
    ])
    p, add = _adder(sc, arm, mat, "gi")
    # Crouched muscular gothic stone torso + broken iron collar-chain + horned demon-gargoyle head!
    add("body", "tr", (-5.0, -4.0, 11.6), (5.0, 4.0, 22.4), u["p1"], {"north": u["p2"]}, rot=(18, 0, 0), orig=(0, 0, 17.0))
    add("body", "plv", (-4.2, -3.0, 8.2), (4.2, 3.6, 13.0), u["p1"])
    add("body", "cr", (-2.0, -4.8, 15.0), (2.0, -2.6, 19.6), u["cry"], rot=(18, 0, 45), orig=(0, -3.6, 17.4))
    add("head", "hd", (-3.6, -9.8, 20.6), (3.6, -2.6, 27.2), u["p1"], {"north": u["face"]})
    add("head", "jw", (-2.6, -9.6, 18.4), (2.6, -5.0, 20.8), u["dk"], rot=(-16, 0, 0), orig=(0, -5.6, 20.0))
    for sgn in (-1.0, 1.0):
        add("head", f"h1_{int(sgn)}", (3.6 * sgn - 0.9, -6.4, 26.2), (3.6 * sgn + 0.9, -3.2, 34.4), u["p2"], rot=(-28, 24 * sgn, 0), orig=(3.6 * sgn, -4.8, 26.8))
        add("head", f"er_{int(sgn)}", (4.2 * sgn - 0.7, -5.6, 23.0), (4.2 * sgn + 0.7, -2.2, 27.6), u["p1"], rot=(-18, 36 * sgn, 0), orig=(4.2 * sgn, -4.0, 23.4))
        # Clawed stone arms!
        add("body", f"a1_{int(sgn)}", (6.2 * sgn - 1.6, -5.0, 14.0), (6.2 * sgn + 1.6, -1.0, 21.4), u["p1"], rot=(18, 0, -10 * sgn), orig=(6.2 * sgn, -3.0, 20.0))
        add("body", f"a2_{int(sgn)}", (6.8 * sgn - 1.5, -9.4, 10.6), (6.8 * sgn + 1.5, -4.0, 15.6), u["p2"])
        add("body", f"cl_{int(sgn)}", (6.8 * sgn - 1.4, -12.0, 9.6), (6.8 * sgn + 1.4, -8.8, 12.2), u["ant"])
    # 12-Blade Jagged Stone Bat-Wings!
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"sp1_{bnm}", (4.8 * sgn, 1.0, 19.6), (14.8 * sgn, 3.4, 22.0), u["p2"], rot=(-12, 16 * sgn, 28 * sgn), orig=(4.8 * sgn, 2.2, 20.8))
        add(bnm, f"sp2_{bnm}", (13.6 * sgn, 2.6, 25.4), (24.4 * sgn, 4.6, 27.4), u["p2"], rot=(-14, 10 * sgn, -10 * sgn), orig=(13.8 * sgn, 3.6, 26.4))
        add(bnm, f"wc_{bnm}", (13.8 * sgn - 0.9, 0.2, 26.0), (13.8 * sgn + 0.9, 3.6, 30.8), u["ant"], rot=(20, 12 * sgn, 0), orig=(13.8 * sgn, 2.6, 26.4))
        for fi, (x1, x2, z1, rz, uv) in enumerate(((5.2, 13.6, 17.6, 24, u["p1"]), (11.0, 20.2, 21.8, 10, u["dk"]), (17.2, 26.4, 23.0, -8, u["p1"]))):
            add(bnm, f"wm{fi}_{bnm}", (x1 * sgn, 2.2, z1 - 6.0), (x2 * sgn, 4.0, z1 + 1.6), uv, rot=(-12, 14 * sgn, rz * sgn), orig=(x1 * sgn, 3.0, z1))
    # Stone Tail with Arrow-Tip + Clawed Gargoyle Legs
    add("tail", "tl1", (-1.4, 4.4, 9.6), (1.4, 14.4, 12.4), u["p1"], rot=(14, 0, 0), orig=(0, 5.0, 11.0))
    add("tail", "tl2", (-2.6, 13.2, 11.4), (2.6, 18.4, 14.2), u["cry"], rot=(14, 0, 45), orig=(0, 15.8, 12.8))
    for sgn, bnm in ((1.0, "leg_l"), (-1.0, "leg_r")):
        lx = 3.8 * sgn
        add(bnm, f"lu_{bnm}", (lx - 1.8, -2.0, 4.6), (lx + 1.8, 2.4, 10.6), u["p1"], rot=(-16, 0, 0), orig=(lx, 0, 9.8))
        add(bnm, f"ll_{bnm}", (lx - 1.5, -1.2, 0.4), (lx + 1.5, 2.0, 5.8), u["p2"], rot=(18, 0, 0), orig=(lx, 0.4, 5.0))
        add(bnm, f"ft_{bnm}", (lx - 1.8, -3.6, 0.0), (lx + 1.8, 2.0, 1.8), u["ant"])
    return _fin(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex)


# #10 Spectral Death's-Head Soul-Moth — Eerie Giant Gothic Moth with 8 Glowing Wings & Dangling Soul-Tendrils!
def build_10_soul_leech(sc):
    cid = "noctharis_soul_leech"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.16)
    u = _u()
    arm = create_armature(sc, "SoulMothV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 18.0)), ("head", "body", (0, -7.0, 20.5)),
        ("wing_l", "body", (3.6, -1.0, 20.0)), ("wing_r", "body", (-3.6, -1.0, 20.0)),
        ("tail", "body", (0, 7.5, 16.0)), ("leg_l", "body", (2.4, -1.0, 13.0)), ("leg_r", "body", (-2.4, -1.0, 13.0)),
    ])
    p, add = _adder(sc, arm, mat, "sm")
    # Velvet thorax bearing a Death's-Head Skull Crest + segmented glowing abdomen + feathered antennae!
    add("body", "th", (-3.8, -6.0, 15.2), (3.8, 2.4, 22.6), u["p1"], {"up": u["ant"]}, rot=(-12, 0, 0), orig=(0, -1.8, 18.8))
    add("body", "ab1", (-3.0, 1.8, 14.0), (3.0, 8.6, 19.6), u["broc"], rot=(-16, 0, 0), orig=(0, 5.2, 16.8))
    add("tail", "ab2", (-2.2, 7.8, 12.2), (2.2, 14.4, 17.0), u["cry"], rot=(-22, 0, 0), orig=(0, 11.0, 14.6))
    add("head", "hd", (-2.8, -10.8, 17.6), (2.8, -5.6, 22.4), u["ant"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("head", f"an1_{int(sgn)}", (2.4 * sgn - 0.6, -14.6, 21.8), (2.4 * sgn + 0.6, -9.2, 24.4), u["cry"], rot=(24, -28 * sgn, 0), orig=(2.4 * sgn, -9.6, 22.4))
        add("head", f"an2_{int(sgn)}", (4.8 * sgn - 0.9, -17.4, 23.6), (4.8 * sgn + 0.9, -13.0, 25.4), u["ant"], rot=(24, -28 * sgn, 0), orig=(2.4 * sgn, -9.6, 22.4))
    # 8 Giant Layered Spectral Death's-Head Moth Wings (Upper Forewings + Lower Swallowtail Hindwings + Glowing Eye-Spots!)
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"fw1_{bnm}", (3.6 * sgn, -7.2, 19.6), (16.4 * sgn, 3.2, 21.0), u["p1"], {"up": u["p2"]}, rot=(0, -10 * sgn, 24 * sgn), orig=(3.6 * sgn, -2.0, 20.2))
        add(bnm, f"fw2_{bnm}", (13.4 * sgn, -8.4, 23.6), (26.6 * sgn, 1.4, 24.8), u["p2"], rot=(0, -6 * sgn, 14 * sgn), orig=(13.6 * sgn, -3.5, 24.2))
        add(bnm, f"fe_{bnm}", (16.4 * sgn - 2.4, -5.2, 24.4), (16.4 * sgn + 2.4, -0.4, 25.8), u["cry"], rot=(0, -6 * sgn, 14 * sgn), orig=(13.6 * sgn, -3.5, 24.2))
        add(bnm, f"hw1_{bnm}", (3.6 * sgn, 1.8, 17.2), (16.8 * sgn, 11.4, 18.4), u["broc"], rot=(0, 8 * sgn, -12 * sgn), orig=(3.6 * sgn, 4.0, 17.8))
        add(bnm, f"hw2_{bnm}", (11.2 * sgn, 9.6, 14.4), (15.0 * sgn, 21.4, 15.8), u["cry"], rot=(-14, 12 * sgn, -16 * sgn), orig=(12.6 * sgn, 10.0, 15.2))
    # 6 Dangling Ethereal Soul-Tendrils underneath!
    for sgn, bnm in ((1.0, "leg_l"), (-1.0, "leg_r")):
        for ti, ty in enumerate((-3.4, 0.4, 4.2)):
            add(bnm, f"td{ti}_{bnm}", (2.4 * sgn - 0.5, ty - 0.5, 7.6 + ti * 1.2), (2.4 * sgn + 0.5, ty + 0.5, 15.4), u["cry"] if ti % 2 == 0 else u["p2"], rot=(12, 0, 0), orig=(2.4 * sgn, ty, 15.0))
    return _fin(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex)


# #11 Blighted Ossuary Rat — Hunched Plague Dire-Rat with Rusted Iron Back-Spikes & Barbed Bone-Tail!
def build_11_crypt_rat(sc):
    cid = "noctharis_crypt_rat"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.66, metallic=0.18)
    u = _u()
    arm = create_armature(sc, "CryptRatV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 3.0, 8.0)), ("chest", "body", (0, -4.5, 8.5)),
        ("neck", "chest", (0, -8.5, 8.5)), ("head", "neck", (0, -12.0, 8.5)), ("jaw", "head", (0, -15.5, 6.5)),
        ("leg_fl", "chest", (4.2, -5.5, 7.0)), ("leg_fr", "chest", (-4.2, -5.5, 7.0)),
        ("leg_bl", "body", (4.4, 5.5, 7.5)), ("leg_br", "body", (-4.4, 5.5, 7.5)),
        ("tail_base", "body", (0, 10.5, 7.0)), ("tail_tip", "tail_base", (0, 21.0, 6.0)),
    ])
    p, add = _adder(sc, arm, mat, "cr")
    add("body", "bd", (-4.8, -1.0, 4.4), (4.8, 10.4, 12.6), u["p1"], {"up": u["dk"]}, rot=(-10, 0, 0), orig=(0, 4.6, 8.4))
    add("chest", "ch", (-4.2, -9.2, 4.6), (4.2, 0.2, 11.8), u["p1"], rot=(10, 0, 0), orig=(0, -4.5, 8.2))
    # Glowing Blight Pustules + Broken Rusted Iron Fence-Spikes impaled in its hunched back!
    for si, sy in enumerate((-6.0, -2.0, 2.0, 6.0)):
        add("chest" if si < 2 else "body", f"sp_{si}", (-0.8, sy - 0.8, 11.0), (0.8, sy + 0.8, 17.6 - si * 0.6), u["met"] if si % 2 == 0 else u["ant"], rot=(-22, 0, 0), orig=(0, sy, 11.4))
    for sgn in (-1.0, 1.0):
        add("body", f"bl_{int(sgn)}", (4.8 * sgn - 1.2, 2.0, 7.6), (4.8 * sgn + 1.2, 6.8, 11.4), u["cry"])
    # Pointed Rat Skull + Giant Yellowed Buck-Teeth + Notched Ears!
    add("head", "hd", (-3.2, -16.4, 5.4), (3.2, -8.8, 10.8), u["p2"], {"north": u["face"]})
    add("head", "sn", (-2.0, -21.4, 5.6), (2.0, -16.0, 9.0), u["p2"])
    add("jaw", "jw", (-1.8, -20.4, 3.8), (1.8, -14.0, 5.8), u["dk"], rot=(-14, 0, 0), orig=(0, -14.6, 5.4))
    for sgn in (-1.0, 1.0):
        add("head", f"bt_{int(sgn)}", (0.8 * sgn - 0.4, -21.6, 3.6), (0.8 * sgn + 0.4, -20.4, 6.6), u["ant"])
        add("head", f"er_{int(sgn)}", (3.2 * sgn - 1.2, -11.4, 9.8), (3.2 * sgn + 1.2, -9.2, 14.4), u["broc"], rot=(-12, 24 * sgn, 0), orig=(3.2 * sgn, -10.2, 10.2))
    for sgn, bnm, fy in ((1, "leg_fl", -5.5), (-1, "leg_fr", -5.5), (1, "leg_bl", 5.5), (-1, "leg_br", 5.5)):
        cx = 4.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.6, fy - 1.8, 3.2), (cx + 1.6, fy + 1.8, 8.2), u["p1"])
        add(bnm, f"l_{bnm}", (cx - 1.3, fy - 1.4, 0.0), (cx + 1.3, fy + 1.4, 3.8), u["dk"])
        add(bnm, f"cl_{bnm}", (cx - 1.4, fy - 3.4, 0.0), (cx + 1.4, fy - 1.0, 1.2), u["ant"])
    # Long Segmented Barbed Bone-Tail!
    add("tail_base", "t1", (-1.2, 10.0, 5.6), (1.2, 21.4, 8.0), u["ant"], rot=(-6, 0, 0), orig=(0, 10.4, 6.8))
    add("tail_tip", "t2", (-0.8, 20.6, 4.6), (0.8, 31.4, 6.6), u["p2"], rot=(8, 0, 0), orig=(0, 21.0, 5.6))
    for ti, ty in enumerate((15.0, 20.0, 25.0, 29.0)):
        add("tail_base" if ti < 2 else "tail_tip", f"ts_{ti}", (-0.5, ty - 0.6, 6.2), (0.5, ty + 0.6, 9.4), u["ant"], rot=(-28, 0, 0), orig=(0, ty, 6.4))
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #12 Shrouded Weeping Banshee — Floating Ghostly Noblewoman with Lace Veil, Shattered Crown & Floating Candles!
def build_12_weeping_banshee(sc):
    cid = "noctharis_weeping_banshee"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.20)
    u = _u()
    arm = create_armature(sc, "WeepingBansheeV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 15.0)), ("torso", "pelvis", (0, 0, 23.0)),
        ("head", "torso", (0, 0, 34.0)), ("arm_r", "torso", (-6.8, 0, 31.0)),
        ("weapon_r", "arm_r", (-7.8, -7.0, 26.0)), ("arm_l", "torso", (6.8, 0, 31.0)),
        ("leg_r", "pelvis", (-3.0, 0, 10.0)), ("leg_l", "pelvis", (3.0, 0, 10.0)),
    ])
    p, add = _adder(sc, arm, mat, "wb")
    # Flowing multi-layered tattered ghost-gown (8 sculpted ribbons fanning outward — zero solid box!)
    for gi, ang in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        r = math.radians(ang)
        gx, gy = math.cos(r) * 4.4, math.sin(r) * 3.8
        add("pelvis", f"gw_{gi}", (gx - 1.8, gy - 1.4, 3.6 + (gi % 2) * 2.2), (gx + 1.8, gy + 1.4, 21.6), u["p1"] if gi % 2 == 0 else u["p2"], rot=(12 * math.sin(r), -12 * math.cos(r), 0), orig=(gx, gy, 21.0))
    add("pelvis", "core_s", (-2.6, -2.6, 10.0), (2.6, 2.6, 22.0), u["cry"])
    add("torso", "bd", (-4.6, -3.0, 21.4), (4.6, 3.0, 33.6), u["p1"], {"north": u["gld"]})
    add("torso", "col", (-6.2, -3.8, 30.8), (6.2, 4.2, 36.8), u["p2"], rot=(-16, 0, 0), orig=(0, 2.0, 33.4))
    # Pale Screaming Face + Shattered Silver Crown + Long Flowing Spectral Veil!
    add("head", "hd", (-3.6, -4.0, 33.6), (3.6, 3.4, 41.0), u["p2"], {"north": u["face"]})
    add("head", "vl", (-4.8, 2.6, 16.0), (4.8, 4.4, 41.6), u["p1"], rot=(16, 0, 0), orig=(0, 3.4, 41.0))
    for ci, ang in enumerate((-36, -12, 12, 36)):
        r = math.radians(ang)
        add("head", f"cr_{ci}", (math.sin(r) * 3.6 - 0.6, -4.0 + abs(ci - 1.5) * 1.2, 40.6), (math.sin(r) * 3.6 + 0.6, -2.8 + abs(ci - 1.5) * 1.2, 46.2 if ci in (1, 2) else 44.0), u["gld"], rot=(0, 0, -ang * 0.5), orig=(math.sin(r) * 3.6, -3.4, 40.8))
    # Outstretched Spectral Clawed Arms + 4 Orbiting Floating Grave-Candles!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 6.6 * sgn
        add(bnm, f"a1_{bnm}", (ax - 1.4, -7.8, 28.0), (ax + 1.4, 1.0, 31.4), u["p2"], rot=(10, 12 * sgn, 0), orig=(ax, 0, 30.6))
        add(bnm, f"sl_{bnm}", (ax - 1.1, -6.4, 20.6), (ax + 1.1, -0.4, 29.0), u["p1"])
        for cl, dx in enumerate((-0.7, 0.0, 0.7)):
            add(bnm, f"cl{cl}_{bnm}", (ax + dx - 0.25, -11.8, 27.6), (ax + dx + 0.25, -7.4, 29.8), u["cry"])
        # 2 Floating Grave-Candles per side!
        for fi, (ox, oy, oz) in enumerate(((10.4, -3.0, 26.0), (11.6, 2.4, 34.0))):
            add(bnm, f"cd{fi}_{bnm}", (ox * sgn - 0.7, oy - 0.7, oz), (ox * sgn + 0.7, oy + 0.7, oz + 4.4), u["ant"])
            add(bnm, f"fl{fi}_{bnm}", (ox * sgn - 0.8, oy - 0.8, oz + 4.2), (ox * sgn + 0.8, oy + 0.8, oz + 6.8), u["cry"])
    return _fin(sc, cid, "Normal", "HUMANOID_MOB", arm, p, tex)


def main() -> None:
    for fn in (
        build_01_crypt_ghoul,
        build_02_lantern_wraith,
        build_03_plague_raven,
        build_04_grave_hound,
        build_05_coffin_mimic,
        build_06_bone_archer,
        build_07_tomb_spider,
        build_08_bell_acolyte,
        build_09_gargoyle_imp,
        build_10_soul_leech,
        build_11_crypt_rat,
        build_12_weeping_banshee,
    ):
        sc = clear_scene()
        info = fn(sc)
        print(f"BUILT_W5_N {info['mob_id']:30s} cuboids={info['cuboids']}", flush=True)


if __name__ == "__main__":
    main()
