"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) 4 V5 Mastercraft Mini Bosses + V6 World Guardian
Builds the 5 Sovereign Boss-tier models of World 02 — Sylvaris (Ancient Nature High Fantasy):
  #19 sylvaris_heartwood_colossus   (V5 Mini Boss · ~120 elems · Living Canopy Arch + Spirit-Crystal Heart + Rune Monolith)
  #20 sylvaris_thorn_sovereign      (V5 Mini Boss · ~120 elems · Antlered Moon-Silver High Elf Lord + Twin Leaf Standards + Greatspear)
  #21 sylvaris_mossback_bear_king   (V5 Mini Boss · ~110 elems · Colossal Elderwood-Armored Forest Bear-King + Antler Helm + Shrine Banners)
  #22 sylvaris_verdant_stag_lord    (V5 Mini Boss · ~115 elems · Mythical 12-Point Crystal-Antler Stag Sovereign + Elven Silk Caparison)
  #23 sylvaris_ancient_forest_warden(V6 WORLD GUARDIAN TITAN · ~165 elems · ~4.5-5.2 blocks tall · 9-Branch Spirit-Crystal Halo · Verdant Seed Heart · Relic Halberd + Greatleaf Shield!)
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


def _u():
    return {
        "face": tile(0, 0), "p1": tile(1, 0), "p2": tile(2, 0), "dk": tile(3, 0),
        "cry": tile(0, 1), "met": tile(1, 1), "broc": tile(2, 1), "gld": tile(3, 1),
        "ant": tile(0, 2), "lth": tile(1, 2), "cap": tile(2, 2), "hoof": tile(3, 2),
    }


def _fin(sc, cid, tier, arch, arm, parts, tex, clips) -> dict[str, Any]:
    anims = author_animations(arm, clips)
    metrics = render_4_views(sc, setup_studio(sc), parts, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": tier, "archetype": arch, "cuboids": len(bb["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


# ==============================================================================
# #19 sylvaris_heartwood_colossus — V5 Mastercraft Heartwood Spirit Colossus
# ==============================================================================
def build_heartwood_colossus(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_heartwood_colossus"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.78, metallic=0.14)
    u = _u()
    arm = create_armature(sc, "HeartwoodColossusV5", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 18.0)), ("torso", "pelvis", (0, 0, 26.0)),
        ("core_crystal", "torso", (0, -6.5, 34.0)), ("head", "torso", (0, -2.0, 45.0)),
        ("arm_r", "torso", (-15.5, 0, 41.0)), ("weapon_r", "arm_r", (-17.5, -10.0, 21.0)),
        ("arm_l", "torso", (15.5, 0, 41.0)), ("leg_r", "pelvis", (-7.5, 0, 18.0)), ("leg_l", "pelvis", (7.5, 0, 18.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"hc_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Pelvis & Sylvan Root-Brocade Skirt
    add("pelvis", "pelvis", (-9.0, -5.5, 16.0), (9.0, 5.5, 24.0), u["dk"])
    add("pelvis", "belt", (-9.8, -6.2, 21.0), (9.8, 6.2, 24.4), u["gld"])
    add("pelvis", "buckle", (-3.4, -7.4, 20.0), (3.4, -5.6, 25.4), u["met"])
    add("pelvis", "buckle_cry", (-1.5, -7.8, 21.4), (1.5, -6.6, 24.0), u["cry"])
    add("pelvis", "tab_u", (-4.8, -7.0, 13.5), (4.8, -5.4, 21.2), u["broc"], rot=(-8, 0, 0), orig=(0, -6.2, 21.0))
    add("pelvis", "tab_l", (-4.2, -7.6, 7.8), (4.2, -6.2, 14.2), u["broc"], rot=(-12, 0, 0), orig=(0, -6.9, 14.0))
    add("pelvis", "tab_trim", (-4.6, -7.8, 7.0), (4.6, -6.0, 8.4), u["gld"], rot=(-12, 0, 0), orig=(0, -6.9, 14.0))
    add("pelvis", "tab_b", (-6.2, 5.2, 10.5), (6.2, 7.2, 22.0), u["broc"], rot=(12, 0, 0), orig=(0, 6.0, 21.5))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"tas1_{int(sgn)}", (8.8 * sgn - 1.5, -5.4, 15.0), (8.8 * sgn + 1.5, 5.4, 22.8), u["p1"], {"up": u["p2"]}, rot=(0, 14 * sgn, 0), orig=(9.0 * sgn, 0, 22.0))
        add("pelvis", f"tas2_{int(sgn)}", (9.6 * sgn - 1.3, -4.6, 10.0), (9.6 * sgn + 1.3, 4.6, 15.8), u["dk"], rot=(0, 20 * sgn, 0), orig=(9.6 * sgn, 0, 15.5))

    # Ancient Elderwood Trunk Torso + 3D Living-Root Cage around Teal Spirit-Crystal Heart!
    add("torso", "trunk", (-12.0, -6.8, 24.0), (12.0, 7.4, 44.5), u["p1"], {"up": u["p2"]})
    add("torso", "chest_l", (3.2, -9.0, 28.8), (12.8, -4.4, 43.4), u["p2"], rot=(-6, -8, 12), orig=(8.0, -6.5, 36.0))
    add("torso", "chest_r", (-12.8, -9.0, 28.8), (-3.2, -4.4, 43.4), u["p1"], rot=(-6, 8, -12), orig=(-8.0, -6.5, 36.0))
    add("torso", "cage_t", (-5.4, -9.6, 39.2), (5.4, -5.8, 41.8), u["gld"])
    add("torso", "cage_b", (-5.4, -9.6, 28.0), (5.4, -5.8, 30.8), u["gld"])
    add("torso", "cage_l", (3.6, -9.6, 30.0), (5.8, -5.8, 40.0), u["met"])
    add("torso", "cage_r", (-5.8, -9.6, 30.0), (-3.6, -5.8, 40.0), u["met"])
    for rx in (-2.0, 0.0, 2.0):
        add("torso", f"rootbar_{int(rx + 2)}", (rx - 0.35, -9.5, 30.4), (rx + 0.35, -8.5, 39.6), u["dk"])
    add("core_crystal", "spirit_heart", (-3.8, -8.5, 30.6), (3.8, -6.0, 39.4), u["cry"])
    # Living Back Canopy Arch + Hanging Spirit-Crystal Lantern!
    add("torso", "back_canopy", (-11.0, 5.8, 28.0), (11.0, 11.4, 46.5), u["p2"], rot=(-12, 0, 0), orig=(0, 8.5, 37.0))
    for sgn in (-1.0, 1.0):
        add("torso", f"bough_{int(sgn)}", (9.8 * sgn - 2.2, 4.8, 42.0), (9.8 * sgn + 2.2, 10.2, 58.0), u["dk"], rot=(-8, 14 * sgn, 0), orig=(10.0 * sgn, 7.4, 48.0))
        add("torso", f"canopy_side_{int(sgn)}", (10.8 * sgn - 3.6, 4.0, 54.0), (10.8 * sgn + 3.6, 11.2, 60.5), u["p2"], {"up": u["cap"]}, rot=(-8, 12 * sgn, 0), orig=(10.0 * sgn, 7.4, 56.0))
        add("torso", f"vine_{int(sgn)}", (8.2 * sgn - 1.5, 10.2, 26.0), (8.2 * sgn + 1.5, 12.0, 52.0), u["p2"], rot=(6, 0, 0), orig=(8.2 * sgn, 11.0, 48.0))
    add("torso", "arch_top", (-12.4, 5.0, 56.0), (12.4, 10.4, 60.8), u["p2"], {"up": u["cap"]}, rot=(-6, 0, 0), orig=(0, 7.4, 58.0))
    add("torso", "lantern_chn", (-0.6, 6.8, 51.0), (0.6, 8.0, 56.5), u["gld"])
    add("torso", "lantern_cry", (-2.6, 5.0, 46.2), (2.6, 9.8, 51.4), u["cry"])
    add("torso", "lantern_rim", (-3.2, 4.4, 45.2), (3.2, 10.4, 46.8), u["gld"])

    # Antlered Bark Head
    add("head", "skull", (-5.4, -7.2, 44.2), (5.4, 3.6, 53.8), u["p1"], {"north": u["face"], "up": u["p2"]})
    add("head", "brow", (-6.4, -8.6, 50.8), (6.4, 4.2, 54.4), u["dk"], {"up": u["p2"]}, rot=(8, 0, 0), orig=(0, -2.2, 52.6))
    for sgn in (-1.0, 1.0):
        add("head", f"ant1_{int(sgn)}", (4.8 * sgn - 1.1, -6.2, 53.6), (4.8 * sgn + 1.1, -3.6, 61.2), u["ant"], rot=(-10, 26 * sgn, 0), orig=(4.8 * sgn, -4.9, 54.0))
        add("head", f"ant2_{int(sgn)}", (7.6 * sgn - 0.9, -5.2, 59.6), (7.6 * sgn + 0.9, -3.0, 66.4), u["cry"], rot=(-16, 14 * sgn, 0), orig=(7.6 * sgn, -4.1, 60.2))
    add("head", "crown_c", (-1.6, -8.4, 53.8), (1.6, -5.4, 60.4), u["gld"])

    # Massive Living-Bark Pauldrons + Articulated Root Fingers + Monolithic Sylvan Rune-Pillar!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 15.8 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 5.4, -6.4, 37.5), (ax + 5.4, 6.4, 46.2), u["p2"], rot=(0, 14 * sgn, 0), orig=(ax, 0, 41.8))
        add(bnm, f"sh2_{bnm}", (ax - 4.6, -5.4, 45.2), (ax + 4.6, 5.4, 50.6), u["dk"], {"up": u["cap"]}, rot=(0, 22 * sgn, 0), orig=(ax, 0, 46.5))
        add(bnm, f"sh_cry_{bnm}", (ax + 2.0 * sgn - 1.2, -2.0, 49.4), (ax + 2.0 * sgn + 1.2, 2.0, 55.0), u["cry"], rot=(0, 26 * sgn, 0), orig=(ax + 2.0 * sgn, 0, 49.8))
        add(bnm, f"uarm_{bnm}", (ax - 3.8, -3.8, 28.0), (ax + 3.8, 3.8, 38.8), u["p1"])
        add(bnm, f"elbow_{bnm}", (ax - 4.6, -4.8, 26.6), (ax + 4.6, 4.8, 31.0), u["gld"])
        add(bnm, f"farm_{bnm}", (ax - 4.6, -5.4, 15.8), (ax + 4.6, 4.6, 28.0), u["p1"], {"up": u["p2"]}, rot=(12, 0, 0), orig=(ax, -0.4, 27.5))
        add(bnm, f"knuck_{bnm}", (ax - 5.2, -8.0, 15.0), (ax + 5.2, -1.8, 19.8), u["met"], rot=(12, 0, 0), orig=(ax, -4.8, 17.4))
        for fi, fx in enumerate((-3.2, 0.0, 3.2)):
            add(bnm, f"fng{fi}_{bnm}", (ax + fx - 1.1, -8.4, 12.6), (ax + fx + 1.1, -4.8, 15.6), u["dk"], rot=(22, 0, 0), orig=(ax + fx, -6.6, 15.4))

    # Carved Elderwood & Spirit-Crystal Monolith Staff in Right Hand!
    wx, wy, wz = -17.5, -10.0, 21.0
    add("weapon_r", "ob_grip", (wx - 2.0, wy - 2.0, wz - 14.0), (wx + 2.0, wy + 2.0, wz + 6.0), u["dk"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_pom", (wx - 3.4, wy - 3.4, wz - 18.5), (wx + 3.4, wy + 3.4, wz - 13.5), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_shaft", (wx - 3.4, wy - 3.4, wz + 5.0), (wx + 3.4, wy + 3.4, wz + 22.0), u["p1"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_head", (wx - 5.2, wy - 5.2, wz + 20.0), (wx + 5.2, wy + 5.2, wz + 38.0), u["met"], {"up": u["p2"]}, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_band1", (wx - 5.8, wy - 5.8, wz + 21.8), (wx + 5.8, wy + 5.8, wz + 24.8), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_band2", (wx - 5.8, wy - 5.8, wz + 32.0), (wx + 5.8, wy + 5.8, wz + 35.0), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_cry", (wx - 2.8, wy - 2.8, wz + 37.5), (wx + 2.8, wy + 2.8, wz + 45.5), u["cry"], rot=(14, 0, 0), orig=(wx, wy, wz))

    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 7.6 * sgn
        add(bnm, f"th_{bnm}", (lx - 4.4, -4.6, 9.6), (lx + 4.4, 4.6, 18.8), u["dk"])
        add(bnm, f"kn_{bnm}", (lx - 5.0, -6.6, 8.2), (lx + 5.0, -2.0, 13.8), u["gld"], rot=(-12, 0, 0), orig=(lx, -4.1, 10.8))
        add(bnm, f"sh_{bnm}", (lx - 4.8, -5.0, 2.6), (lx + 4.8, 5.0, 10.4), u["p1"])
        add(bnm, f"ft_{bnm}", (lx - 5.4, -7.2, 0.0), (lx + 5.4, 5.6, 3.6), u["dk"])
        for ti, tx in enumerate((-3.4, 0.0, 3.4)):
            add(bnm, f"toe{ti}_{bnm}", (lx + tx - 1.1, -8.8, 0.0), (lx + tx + 1.1, -6.6, 2.4), u["p2"] if ti == 1 else u["dk"])

    return _fin(sc, cid, "Mini Boss", "HEAVY_CONSTRUCT", arm, p, tex, _std_construct_clips())


# ==============================================================================
# #20 sylvaris_thorn_sovereign — V5 Mastercraft Lord Sylvane, The Thorn Sovereign
# ==============================================================================
def build_thorn_sovereign(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_thorn_sovereign"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.40, metallic=0.68)
    u = _u()
    arm = create_armature(sc, "ThornSovereignV5", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 16.5)), ("torso", "pelvis", (0, 0, 21.0)),
        ("head", "torso", (0, 0, 35.5)), ("arm_r", "torso", (-10.2, 0, 33.0)), ("weapon_r", "arm_r", (-11.2, -5.5, 19.0)),
        ("arm_l", "torso", (10.2, 0, 33.0)), ("leg_r", "pelvis", (-4.2, 0, 16.5)), ("leg_l", "pelvis", (4.2, 0, 16.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["met"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"ts_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    add("pelvis", "waist", (-6.2, -4.0, 16.0), (6.2, 4.0, 21.5), u["dk"])
    add("pelvis", "belt", (-6.8, -4.6, 18.8), (6.8, 4.6, 21.8), u["gld"])
    add("pelvis", "buckle", (-2.6, -5.6, 18.0), (2.6, -4.2, 22.8), u["cry"])
    add("pelvis", "tab_u", (-3.2, -5.2, 11.2), (3.2, -4.2, 19.2), u["broc"], rot=(-8, 0, 0), orig=(0, -4.7, 19.0))
    add("pelvis", "tab_l", (-2.8, -5.8, 4.8), (2.8, -4.8, 11.8), u["broc"], rot=(-12, 0, 0), orig=(0, -5.3, 11.5))
    add("pelvis", "tab_tr", (-3.0, -6.0, 4.0), (3.0, -4.6, 5.2), u["gld"], rot=(-12, 0, 0), orig=(0, -5.3, 11.5))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"tas1_{int(sgn)}", (5.2 * sgn - 2.0, -4.8, 14.4), (5.2 * sgn + 2.0, 4.8, 19.2), u["met"], rot=(0, 14 * sgn, 0), orig=(5.8 * sgn, 0, 19.0))
        add("pelvis", f"tas2_{int(sgn)}", (5.8 * sgn - 1.9, -4.4, 10.2), (5.8 * sgn + 1.9, 4.4, 15.0), u["broc"], rot=(0, 18 * sgn, 0), orig=(6.0 * sgn, 0, 14.8))
        add("pelvis", f"tas3_{int(sgn)}", (6.2 * sgn - 1.7, -3.8, 6.8), (6.2 * sgn + 1.7, 3.8, 10.8), u["gld"], rot=(0, 22 * sgn, 0), orig=(6.2 * sgn, 0, 10.6))

    add("torso", "cuirass", (-7.6, -4.8, 21.0), (7.6, 5.0, 35.5), u["met"])
    add("torso", "chest_l", (0.2, -6.4, 26.4), (7.6, -3.6, 34.8), u["p1"], rot=(-6, 0, 14), orig=(3.8, -4.9, 30.6))
    add("torso", "chest_r", (-7.6, -6.4, 26.4), (-0.2, -3.6, 34.8), u["p1"], rot=(-6, 0, -14), orig=(-3.8, -4.9, 30.6))
    add("torso", "chest_gem", (-2.4, -7.2, 28.6), (2.4, -5.4, 33.4), u["cry"])
    add("torso", "gorget", (-5.6, -6.0, 33.8), (5.6, -2.4, 37.2), u["gld"], rot=(-16, 0, 0), orig=(0, -4.1, 35.4))
    # Split Royal Emerald Cape + Twin Sylvan Leaf War-Standards!
    add("torso", "cape_t", (-8.8, 4.8, 24.0), (8.8, 6.2, 35.6), u["broc"], rot=(10, 0, 0), orig=(0, 5.5, 35.0))
    for sgn in (-1.0, 1.0):
        bx = 6.2 * sgn
        add("torso", f"cape_m_{int(sgn)}", (5.0 * sgn - 4.4, 6.4, 13.5), (5.0 * sgn + 4.4, 7.6, 25.0), u["broc"], rot=(14, 0, 0), orig=(5.0 * sgn, 7.0, 24.5))
        add("torso", f"cape_l_{int(sgn)}", (5.4 * sgn - 4.6, 8.8, 3.6), (5.4 * sgn + 4.6, 9.8, 14.2), u["p2"], rot=(18, 0, 0), orig=(5.4 * sgn, 9.3, 14.0))
        add("torso", f"std_p_{int(sgn)}", (bx - 0.6, 5.4, 31.0), (bx + 0.6, 6.6, 53.0), u["lth"], rot=(10, 12 * sgn, 0), orig=(bx, 6.0, 34.0))
        add("torso", f"std_x_{int(sgn)}", (bx - 3.2, 5.4, 49.6), (bx + 3.2, 6.6, 50.8), u["gld"], rot=(10, 12 * sgn, 0), orig=(bx, 6.0, 34.0))
        add("torso", f"std_fin_{int(sgn)}", (bx - 1.0, 5.0, 52.0), (bx + 1.0, 7.0, 56.4), u["cry"], rot=(10, 12 * sgn, 0), orig=(bx, 6.0, 34.0))
        add("torso", f"std_f_{int(sgn)}", (bx - 2.6, 5.8, 37.8), (bx + 2.6, 6.6, 49.8), u["broc"], rot=(10, 12 * sgn, 0), orig=(bx, 6.0, 34.0))

    # Antlered Moon-Silver High Elf Sovereign Crown-Helm!
    add("head", "helm", (-4.6, -4.8, 35.8), (4.6, 4.8, 45.2), u["met"], {"north": u["face"], "up": u["gld"]})
    add("head", "crown", (-5.2, -5.4, 43.4), (5.2, 5.4, 45.6), u["gld"])
    add("head", "crown_c", (-1.1, -6.0, 45.2), (1.1, -4.2, 51.2), u["cry"])
    for sgn in (-1.0, 1.0):
        add("head", f"ant_b_{int(sgn)}", (4.4 * sgn - 1.1, -2.6, 43.6), (4.4 * sgn + 1.1, 0.2, 48.8), u["ant"], rot=(0, 32 * sgn, 0), orig=(4.4 * sgn, -1.2, 44.0))
        add("head", f"ant_m_{int(sgn)}", (7.2 * sgn - 0.9, -1.6, 47.6), (7.2 * sgn + 0.9, 0.6, 54.4), u["ant"], rot=(-12, 20 * sgn, 0), orig=(7.2 * sgn, -0.5, 48.2))
        add("head", f"ant_t_{int(sgn)}", (9.0 * sgn - 0.7, -0.6, 53.0), (9.0 * sgn + 0.7, 1.0, 57.6), u["cry"], rot=(-16, 8 * sgn, 0), orig=(9.0 * sgn, 0.2, 53.4))

    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 10.6 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 3.8, -4.8, 29.2), (ax + 3.8, 4.8, 33.4), u["p2"], rot=(0, 14 * sgn, 0), orig=(ax, 0, 32.8))
        add(bnm, f"sh2_{bnm}", (ax - 3.6, -4.6, 32.4), (ax + 3.6, 4.6, 36.8), u["met"], rot=(0, 20 * sgn, 0), orig=(ax, 0, 35.0))
        add(bnm, f"sh3_{bnm}", (ax - 3.2, -4.0, 35.8), (ax + 3.2, 4.0, 39.8), u["gld"], rot=(0, 28 * sgn, 0), orig=(ax, 0, 37.2))
        add(bnm, f"sh_wng_{bnm}", (ax + 2.8 * sgn - 0.8, -1.6, 37.2), (ax + 2.8 * sgn + 0.8, 1.6, 45.2), u["cry"], rot=(0, 34 * sgn, 0), orig=(ax + 2.8 * sgn, 0, 37.8))
        add(bnm, f"uarm_{bnm}", (ax - 2.6, -2.6, 24.4), (ax + 2.6, 2.6, 31.4), u["dk"])
        add(bnm, f"vam_{bnm}", (ax - 3.0, -3.8, 16.2), (ax + 3.0, 2.8, 24.2), u["met"], rot=(14, 0, 0), orig=(ax, -0.5, 23.8))
        add(bnm, f"gnt_{bnm}", (ax - 2.8, -5.8, 15.2), (ax + 2.8, -0.8, 19.6), u["gld"], rot=(14, 0, 0), orig=(ax, -3.3, 17.4))
    # Crescent Living-Leaf Shield on Left Forearm
    add("arm_l", "shd", (13.6, -5.4, 15.6), (15.4, 4.4, 30.4), u["met"], {"east": u["broc"]}, rot=(10, 8, 0), orig=(14.4, -0.5, 23.0))
    add("arm_l", "shd_cry", (15.0, -2.4, 20.6), (17.0, 1.4, 25.4), u["cry"], rot=(10, 8, 0), orig=(15.4, -0.5, 23.0))

    # Colossal Moon-Silver Sylvan Crescent Greatspear in Right Hand!
    wx, wy, wz = -11.2, -5.5, 19.0
    add("weapon_r", "sp_shaft", (wx - 1.0, wy - 1.0, wz - 15.0), (wx + 1.0, wy + 1.0, wz + 28.0), u["lth"], rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sp_pom", (wx - 1.9, wy - 1.9, wz - 18.5), (wx + 1.9, wy + 1.9, wz - 14.0), u["gld"], rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sp_col", (wx - 2.0, wy - 2.6, wz + 22.0), (wx + 2.0, wy + 2.6, wz + 28.5), u["gld"], rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sp_bld", (wx - 0.8, wy - 3.6, wz + 28.0), (wx + 0.8, wy + 3.6, wz + 46.5), u["met"], rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sp_cry", (wx - 1.1, wy - 1.2, wz + 29.0), (wx + 1.1, wy + 1.2, wz + 41.5), u["cry"], rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sp_wing1", (wx - 0.7, wy - 9.8, wz + 24.0), (wx + 0.7, wy - 2.0, wz + 33.0), u["gld"], rot=(26, 0, 0), orig=(wx, wy - 2.0, wz + 27.0))
    add("weapon_r", "sp_wing2", (wx - 0.7, wy + 2.0, wz + 24.0), (wx + 0.7, wy + 9.8, wz + 33.0), u["gld"], rot=(10, 0, 0), orig=(wx, wy + 2.0, wz + 27.0))

    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 4.2 * sgn
        add(bnm, f"th_{bnm}", (lx - 2.9, -3.2, 8.8), (lx + 2.9, 3.2, 17.2), u["dk"])
        add(bnm, f"kn_{bnm}", (lx - 3.4, -4.6, 7.6), (lx + 3.4, -1.6, 12.2), u["gld"], rot=(-12, 0, 0), orig=(lx, -3.0, 9.7))
        add(bnm, f"gr_{bnm}", (lx - 3.1, -3.4, 2.2), (lx + 3.1, 3.4, 9.6), u["met"])
        add(bnm, f"sb_{bnm}", (lx - 3.4, -5.8, 0.0), (lx + 3.4, 3.8, 3.0), u["hoof"])

    return _fin(sc, cid, "Mini Boss", "HUMANOID_MOB", arm, p, tex, _std_humanoid_clips())


# ==============================================================================
# #21 sylvaris_mossback_bear_king — V5 Mastercraft Elder Mossback Bear-King
# ==============================================================================
def build_mossback_bear_king(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_mossback_bear_king"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.62, metallic=0.35)
    u = _u()
    arm = create_armature(sc, "MossbackBearKingV5", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 5.5, 16.0)), ("chest", "body", (0, -6.5, 18.5)),
        ("neck", "chest", (0, -13.5, 20.5)), ("head", "neck", (0, -18.5, 21.5)), ("jaw", "head", (0, -21.0, 17.5)),
        ("leg_fl", "chest", (7.4, -9.5, 14.5)), ("leg_fr", "chest", (-7.4, -9.5, 14.5)),
        ("leg_bl", "body", (6.8, 9.2, 14.5)), ("leg_br", "body", (-6.8, 9.2, 14.5)),
        ("tail_base", "body", (0, 14.8, 17.5)), ("tail_tip", "tail_base", (0, 17.4, 16.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"bk_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    add("body", "hind", (-7.4, -1.5, 11.8), (7.4, 14.5, 24.0), u["p1"], {"up": u["p2"]}, rot=(-8, 0, 0), orig=(0, 6.5, 17.9))
    add("body", "cap_top", (-8.4, 0.0, 21.8), (8.4, 12.6, 25.6), u["broc"], {"up": u["p2"]}, rot=(-8, 0, 0), orig=(0, 6.3, 23.6))
    for sgn in (-1.0, 1.0):
        add("body", f"haunch_{int(sgn)}", (7.6 * sgn - 2.2, 5.2, 10.8), (7.6 * sgn + 2.2, 15.2, 22.8), u["p1"], rot=(8, 0, 8 * sgn), orig=(7.6 * sgn, 10.2, 16.8))
        add("body", f"cap_s_{int(sgn)}", (8.4 * sgn - 1.2, 0.4, 12.0), (8.4 * sgn + 1.2, 12.4, 23.2), u["broc"], rot=(-6, 14 * sgn, 0), orig=(8.4 * sgn, 6.3, 22.5))
        add("body", f"lam_{int(sgn)}", (8.8 * sgn - 1.1, 1.6, 17.8), (8.8 * sgn + 1.1, 11.0, 22.6), u["met"], rot=(-6, 18 * sgn, 0), orig=(8.8 * sgn, 6.4, 21.8))
    add("chest", "chest", (-9.0, -13.2, 10.8), (9.0, 0.4, 26.2), u["p1"], {"up": u["p2"]}, rot=(8, 0, 0), orig=(0, -6.4, 18.5))
    add("chest", "breast", (-7.8, -15.6, 12.0), (7.8, -10.8, 23.4), u["met"], rot=(22, 0, 0), orig=(0, -13.1, 17.7))
    add("chest", "chest_cry", (-2.6, -16.8, 15.4), (2.6, -13.8, 21.2), u["cry"], rot=(22, 0, 0), orig=(0, -14.9, 18.3))
    add("chest", "moss_hump", (-8.0, -12.0, 24.4), (8.0, -0.2, 30.4), u["p2"], {"up": u["cap"]}, rot=(-10, 0, 0), orig=(0, -6.1, 27.1))
    for i, yp in enumerate((-10.2, -5.4, -0.6, 4.4)):
        add("chest" if i < 3 else "body", f"cry_spk_{i}", (-1.4, yp - 1.4, 27.8 - i * 1.0), (1.4, yp + 1.4, 35.2 - i * 1.1), u["cry"] if i % 2 == 0 else u["gld"], rot=(-18, 0, 0), orig=(0, yp, 28.4 - i * 1.0))
    for sgn in (-1.0, 1.0):
        bx = 7.2 * sgn
        add("chest", f"sh_u_{int(sgn)}", (8.8 * sgn - 2.4, -12.8, 17.6), (8.8 * sgn + 2.4, -1.8, 26.4), u["met"], rot=(6, 18 * sgn, 8 * sgn), orig=(8.8 * sgn, -7.3, 21.0))
        add("chest", f"sh_l_{int(sgn)}", (9.6 * sgn - 1.6, -11.4, 11.4), (9.6 * sgn + 1.6, -3.2, 18.2), u["broc"], rot=(6, 22 * sgn, 0), orig=(9.6 * sgn, -7.3, 17.5))
        add("chest", f"ban_p_{int(sgn)}", (bx - 0.7, -3.4, 25.0), (bx + 0.7, -2.0, 45.2), u["lth"], rot=(-10, 14 * sgn, 0), orig=(bx, -2.7, 26.0))
        add("chest", f"ban_f_{int(sgn)}", (bx - 1.1, -3.8, 44.4), (bx + 1.1, -1.6, 48.8), u["cry"], rot=(-10, 14 * sgn, 0), orig=(bx, -2.7, 26.0))
        add("chest", f"ban_c_{int(sgn)}", (bx - 0.6, -2.2, 31.2), (bx + 0.6, 5.6, 43.0), u["broc"], rot=(-10, 14 * sgn, 0), orig=(bx, -2.7, 26.0))

    add("neck", "neck", (-6.8, -17.8, 15.2), (6.8, -11.2, 26.4), u["p2"], rot=(18, 0, 0), orig=(0, -14.5, 20.8))
    add("head", "skull", (-6.6, -24.4, 16.4), (6.6, -14.6, 27.6), u["p1"], {"north": u["face"], "up": u["met"]}, rot=(8, 0, 0), orig=(0, -19.5, 22.0))
    add("head", "helm_b", (-7.6, -25.8, 24.0), (7.6, -15.2, 29.0), u["met"], {"up": u["gld"]}, rot=(12, 0, 0), orig=(0, -20.4, 26.4))
    add("head", "crest", (-1.8, -26.6, 27.8), (1.8, -15.6, 33.6), u["cry"], rot=(10, 0, 0), orig=(0, -20.9, 28.5))
    for sgn in (-1.0, 1.0):
        add("head", f"ant1_{int(sgn)}", (6.4 * sgn - 1.3, -21.4, 26.6), (6.4 * sgn + 1.3, -18.2, 32.8), u["ant"], rot=(14, 34 * sgn, 0), orig=(6.4 * sgn, -19.8, 27.0))
        add("head", f"ant2_{int(sgn)}", (9.6 * sgn - 1.0, -23.6, 31.0), (9.6 * sgn + 1.0, -21.0, 38.0), u["cry"], rot=(24, 18 * sgn, 0), orig=(9.6 * sgn, -22.3, 31.6))
    add("head", "snout", (-3.8, -30.8, 17.6), (3.8, -23.6, 23.4), u["p1"], {"up": u["met"]}, rot=(10, 0, 0), orig=(0, -27.2, 20.5))
    add("jaw", "jaw", (-3.4, -29.6, 13.8), (3.4, -22.4, 17.2), u["dk"], rot=(-16, 0, 0), orig=(0, -23.0, 16.8))
    for sgn in (-1.0, 1.0):
        add("head", f"fang_{int(sgn)}", (2.4 * sgn - 0.55, -30.0, 15.2), (2.4 * sgn + 0.55, -28.6, 18.6), u["ant"])

    for sgn, bnm in ((1.0, "leg_fl"), (-1.0, "leg_fr")):
        cx = 7.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 3.0, -12.4, 6.8), (cx + 3.0, -6.8, 15.6), u["p1"], rot=(10, 0, 0), orig=(cx, -9.6, 14.5))
        add(bnm, f"gr_{bnm}", (cx - 3.4, -12.8, 2.2), (cx + 3.4, -6.6, 10.6), u["met"], {"up": u["gld"]}, rot=(-4, 0, 0), orig=(cx, -9.7, 8.8))
        add(bnm, f"pw_{bnm}", (cx - 3.4, -14.4, 0.0), (cx + 3.4, -6.8, 3.6), u["hoof"])
        for ci, dx in enumerate((-2.0, 0.0, 2.0)):
            add(bnm, f"clw{ci}_{bnm}", (cx + dx - 0.55, -16.8, 0.0), (cx + dx + 0.55, -14.0, 2.6), u["ant"])
    for sgn, bnm in ((1.0, "leg_bl"), (-1.0, "leg_br")):
        cx = 6.8 * sgn
        add(bnm, f"u_{bnm}", (cx - 3.0, 6.0, 6.8), (cx + 3.0, 12.2, 15.4), u["p1"], rot=(-14, 0, 0), orig=(cx, 9.1, 14.5))
        add(bnm, f"gr_{bnm}", (cx - 3.2, 6.8, 2.2), (cx + 3.2, 12.8, 9.8), u["met"], rot=(10, 0, 0), orig=(cx, 9.8, 8.2))
        add(bnm, f"pw_{bnm}", (cx - 3.2, 5.2, 0.0), (cx + 3.2, 12.8, 3.4), u["hoof"])
    add("tail_base", "tail", (-2.2, 13.8, 15.2), (2.2, 18.4, 19.8), u["p2"], rot=(-28, 0, 0), orig=(0, 14.8, 17.5))

    return _fin(sc, cid, "Mini Boss", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=20))


# ==============================================================================
# #22 sylvaris_verdant_stag_lord — V5 Mastercraft Cernunnos, The Verdant Stag-Lord
# ==============================================================================
def build_verdant_stag_lord(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_verdant_stag_lord"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.48)
    u = _u()
    arm = create_armature(sc, "VerdantStagLordV5", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 5.5, 19.0)), ("chest", "body", (0, -6.5, 21.0)),
        ("neck", "chest", (0, -12.5, 25.0)), ("head", "neck", (0, -17.5, 32.0)), ("jaw", "head", (0, -20.5, 28.5)),
        ("leg_fl", "chest", (5.8, -9.0, 18.0)), ("leg_fr", "chest", (-5.8, -9.0, 18.0)),
        ("leg_bl", "body", (5.4, 9.2, 18.0)), ("leg_br", "body", (-5.4, 9.2, 18.0)),
        ("tail_base", "body", (0, 14.5, 21.0)), ("tail_tip", "tail_base", (0, 19.5, 22.5)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"sl_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    add("body", "hind", (-5.6, -1.0, 15.6), (5.6, 14.2, 25.4), u["p1"], rot=(-8, 0, 0), orig=(0, 6.6, 20.5))
    add("body", "caparison", (-6.8, -0.4, 21.8), (6.8, 12.8, 26.8), u["broc"], {"up": u["met"]}, rot=(-8, 0, 0), orig=(0, 6.2, 24.3))
    for sgn in (-1.0, 1.0):
        add("body", f"cap_s_{int(sgn)}", (6.8 * sgn - 1.0, 0.2, 13.6), (6.8 * sgn + 1.0, 12.2, 23.6), u["broc"], rot=(-6, 14 * sgn, 0), orig=(6.8 * sgn, 6.2, 23.0))
        add("body", f"cap_f_{int(sgn)}", (7.4 * sgn - 0.9, 0.2, 12.4), (7.4 * sgn + 0.9, 12.2, 14.0), u["gld"], rot=(-6, 14 * sgn, 0), orig=(6.8 * sgn, 6.2, 23.0))
        add("body", f"hip_plt_{int(sgn)}", (7.2 * sgn - 0.9, 2.0, 18.2), (7.2 * sgn + 0.9, 10.8, 23.2), u["met"], rot=(-6, 18 * sgn, 0), orig=(7.2 * sgn, 6.4, 22.4))
    add("chest", "chest", (-7.2, -12.4, 14.8), (7.2, 0.6, 27.6), u["p1"], rot=(10, 0, 0), orig=(0, -6.0, 21.2))
    add("chest", "pectoral", (-6.2, -15.4, 16.0), (6.2, -11.0, 25.6), u["met"], rot=(24, 0, 0), orig=(0, -13.2, 20.8))
    add("chest", "pect_cry", (-2.4, -16.4, 18.4), (2.4, -13.6, 23.6), u["cry"], rot=(24, 0, 0), orig=(0, -15.0, 21.0))
    for sgn in (-1.0, 1.0):
        add("chest", f"sh_plt_{int(sgn)}", (7.4 * sgn - 1.8, -11.8, 18.2), (7.4 * sgn + 1.8, -2.0, 27.4), u["met"], rot=(8, 18 * sgn, 8 * sgn), orig=(7.4 * sgn, -6.9, 22.8))
        add("chest", f"sh_wing_{int(sgn)}", (8.6 * sgn - 0.9, -9.2, 25.0), (8.6 * sgn + 0.9, -4.4, 32.8), u["gld"], rot=(-18, 28 * sgn, 0), orig=(8.6 * sgn, -6.8, 25.4))

    # Regally Arched Stag Neck + Colossal 12-Point Crystal-and-Gold Antler Crown!
    add("neck", "neck_c", (-4.4, -17.4, 21.0), (4.4, -9.8, 34.4), u["p1"], rot=(18, 0, 0), orig=(0, -13.6, 27.7))
    add("neck", "neck_mane", (-2.8, -13.4, 22.8), (2.8, -8.4, 34.8), u["p2"], rot=(18, 0, 0), orig=(0, -10.9, 28.8))
    add("neck", "neck_collar", (-5.2, -17.2, 22.8), (5.2, -11.4, 26.4), u["gld"], rot=(18, 0, 0), orig=(0, -14.3, 24.6))
    add("head", "skull", (-4.6, -23.0, 29.0), (4.6, -14.6, 36.8), u["p1"], {"north": u["face"], "up": u["met"]}, rot=(8, 0, 0), orig=(0, -18.8, 32.9))
    add("head", "chanfron", (-3.8, -28.8, 31.6), (3.8, -21.8, 35.8), u["met"], {"up": u["gld"]}, rot=(14, 0, 0), orig=(0, -25.3, 33.7))
    add("head", "crown_gem", (-1.6, -24.4, 35.8), (1.6, -21.4, 40.4), u["cry"])
    add("head", "snout", (-2.8, -30.2, 29.4), (2.8, -22.6, 33.8), u["p1"], rot=(10, 0, 0), orig=(0, -26.4, 31.6))
    add("jaw", "jaw", (-2.4, -29.2, 27.2), (2.4, -21.8, 29.8), u["dk"], rot=(-12, 0, 0), orig=(0, -22.4, 29.4))
    # Sweeping 12-Point Mythical Antler Rack with Suspended Spirit-Crystals!
    for sgn in (-1.0, 1.0):
        add("head", f"ant_b_{int(sgn)}", (4.2 * sgn - 1.1, -18.4, 35.8), (4.2 * sgn + 1.1, -15.8, 44.6), u["ant"], rot=(-14, 32 * sgn, 0), orig=(4.2 * sgn, -17.1, 36.4))
        add("head", f"ant_m_{int(sgn)}", (9.2 * sgn - 1.0, -16.8, 42.2), (9.2 * sgn + 1.0, -14.4, 52.8), u["ant"], rot=(-18, 24 * sgn, 0), orig=(9.2 * sgn, -15.6, 42.8))
        add("head", f"ant_hi_{int(sgn)}", (13.4 * sgn - 0.8, -14.6, 50.2), (13.4 * sgn + 0.8, -12.6, 59.4), u["gld"], rot=(-22, 12 * sgn, 0), orig=(13.4 * sgn, -13.6, 50.8))
        add("head", f"ant_f1_{int(sgn)}", (6.8 * sgn - 0.8, -23.6, 41.0), (6.8 * sgn + 0.8, -17.6, 48.2), u["ant"], rot=(28, 22 * sgn, 0), orig=(6.8 * sgn, -18.4, 41.8))
        add("head", f"ant_f2_{int(sgn)}", (11.2 * sgn - 0.8, -22.0, 47.4), (11.2 * sgn + 0.8, -16.6, 54.6), u["cry"], rot=(24, 18 * sgn, 0), orig=(11.2 * sgn, -17.4, 48.0))
        add("head", f"ant_cry_{int(sgn)}", (10.4 * sgn - 1.0, -16.4, 45.2), (10.4 * sgn + 1.0, -14.2, 49.4), u["cry"])

    for sgn, bnm in ((1.0, "leg_fl"), (-1.0, "leg_fr")):
        cx = 5.8 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.9, -10.8, 9.2), (cx + 1.9, -7.2, 19.0), u["p1"], rot=(10, 0, 0), orig=(cx, -9.0, 18.0))
        add(bnm, f"gr_{bnm}", (cx - 2.1, -11.0, 2.4), (cx + 2.1, -7.0, 11.4), u["met"], {"up": u["gld"]}, rot=(-6, 0, 0), orig=(cx, -9.0, 9.8))
        add(bnm, f"hf_{bnm}", (cx - 2.3, -12.4, 0.0), (cx + 2.3, -7.2, 3.0), u["gld"])
    for sgn, bnm in ((1.0, "leg_bl"), (-1.0, "leg_br")):
        cx = 5.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.9, 7.2, 9.2), (cx + 1.9, 11.4, 19.0), u["p1"], rot=(-14, 0, 0), orig=(cx, 9.2, 18.0))
        add(bnm, f"gr_{bnm}", (cx - 2.0, 7.8, 2.4), (cx + 2.0, 11.8, 11.2), u["met"], rot=(10, 0, 0), orig=(cx, 9.8, 9.6))
        add(bnm, f"hf_{bnm}", (cx - 2.2, 6.4, 0.0), (cx + 2.2, 11.8, 3.0), u["gld"])
    add("tail_base", "tail_b", (-1.8, 13.8, 19.4), (1.8, 20.4, 22.8), u["p2"], rot=(24, 0, 0), orig=(0, 14.5, 21.0))
    add("tail_tip", "tail_t", (-1.4, 19.2, 21.4), (1.4, 26.2, 24.4), u["cry"], rot=(34, 0, 0), orig=(0, 19.5, 22.5))

    return _fin(sc, cid, "Mini Boss", "QUADRUPED_BEAST", arm, p, tex, _std_quad_clips(stride=22))


# ==============================================================================
# #23 sylvaris_ancient_forest_warden — V6 WORLD GUARDIAN TITAN (Floor 2 Final Boss!)
# ~4.5 - 5.2 blocks tall, ~160+ sculpted elements:
#   - 9-Branch Living Elderwood & Spirit-Crystal Cathedral Halo behind shoulders
#   - 7-Point Antlered Sylvan Deity Crown + Moon-Silver Visor + Emerald Plume
#   - Recessed Verdant Seed Relic Heart in Chest + 4-Tier Living-Leaf/Silver Pauldrons
#   - Colossal ~4.2-block Relic Sylvan Halberd ("Sylphara's Bough") in Right Hand
#   - Colossal ~2.7-block Greatleaf Sanctuary Shield ("Aegis of Sylvaris") in Left Hand!
# ==============================================================================
def build_ancient_forest_warden_v6(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_ancient_forest_warden"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.45, metallic=0.58)
    u = _u()
    arm = create_armature(sc, "AncientForestWardenV6", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 26.0)), ("torso", "pelvis", (0, 0, 33.0)),
        ("head", "torso", (0, 0, 56.5)), ("arm_r", "torso", (-16.8, 0, 52.5)), ("weapon_r", "arm_r", (-18.5, -8.5, 30.0)),
        ("arm_l", "torso", (16.8, 0, 52.5)), ("shield_l", "arm_l", (20.5, -4.5, 33.0)),
        ("leg_r", "pelvis", (-6.8, 0, 26.0)), ("leg_l", "pelvis", (6.8, 0, 26.0)),
    ])
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv=u["p1"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"afw_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # 1. Pelvis, Gilded Root-Belt, 4-Tier Leaf-and-Silver Tassets & Verdant Tabard
    add("pelvis", "waist", (-9.6, -6.2, 25.0), (9.6, 6.2, 33.5), u["dk"])
    add("pelvis", "belt", (-10.6, -7.0, 29.5), (10.6, 7.0, 33.8), u["gld"])
    add("pelvis", "buckle", (-4.2, -8.4, 28.4), (4.2, -6.4, 35.4), u["met"])
    add("pelvis", "buckle_cry", (-2.0, -8.8, 30.0), (2.0, -7.4, 33.8), u["cry"])
    add("pelvis", "tab1", (-5.0, -8.0, 19.0), (5.0, -6.4, 29.8), u["broc"], rot=(-7, 0, 0), orig=(0, -7.2, 29.5))
    add("pelvis", "tab2", (-4.4, -8.8, 10.0), (4.4, -7.4, 19.8), u["broc"], rot=(-11, 0, 0), orig=(0, -8.1, 19.5))
    add("pelvis", "tab_fr", (-4.8, -9.2, 8.6), (4.8, -7.2, 10.6), u["gld"], rot=(-11, 0, 0), orig=(0, -8.1, 19.5))
    add("pelvis", "tab_b", (-6.8, 6.4, 9.0), (6.8, 8.0, 30.0), u["broc"], rot=(10, 0, 0), orig=(0, 7.2, 29.5))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"tas1_{int(sgn)}", (8.2 * sgn - 3.0, -7.2, 23.4), (8.2 * sgn + 3.0, 7.2, 30.2), u["met"], rot=(0, 12 * sgn, 0), orig=(9.0 * sgn, 0, 30.0))
        add("pelvis", f"tas2_{int(sgn)}", (9.0 * sgn - 2.8, -6.6, 17.6), (9.0 * sgn + 2.8, 6.6, 24.2), u["p2"], rot=(0, 16 * sgn, 0), orig=(9.2 * sgn, 0, 24.0))
        add("pelvis", f"tas3_{int(sgn)}", (9.6 * sgn - 2.6, -6.0, 12.2), (9.6 * sgn + 2.6, 6.0, 18.4), u["met"], rot=(0, 20 * sgn, 0), orig=(9.6 * sgn, 0, 18.2))
        add("pelvis", f"tas4_{int(sgn)}", (10.2 * sgn - 2.2, -5.0, 8.2), (10.2 * sgn + 2.2, 5.0, 13.0), u["gld"], rot=(0, 24 * sgn, 0), orig=(10.2 * sgn, 0, 12.8))

    # 2. Elderwood & Moon-Silver Cuirass + Recessed VERDANT SEED Relic Heart + 9-Branch Living Halo!
    add("torso", "cuirass", (-12.2, -7.4, 33.0), (12.2, 8.0, 56.5), u["p1"], {"up": u["p2"]})
    for li, lz in enumerate((33.4, 36.8, 40.2)):
        w = 10.6 + li * 0.6
        add("torso", f"lame_{li}", (-w, -8.4 - li * 0.2, lz), (w, 7.2, lz + 3.2), u["met"] if li % 2 == 0 else u["dk"])
    add("torso", "wing_l", (2.8, -10.2, 43.2), (12.6, -5.2, 55.6), u["met"], rot=(-6, 0, 14), orig=(7.8, -7.7, 49.4))
    add("torso", "wing_r", (-12.6, -10.2, 43.2), (-2.8, -5.2, 55.6), u["met"], rot=(-6, 0, -14), orig=(-7.8, -7.7, 49.4))
    add("torso", "seed_ft", (-4.8, -10.8, 52.8), (4.8, -7.0, 54.8), u["gld"])
    add("torso", "seed_fb", (-4.8, -10.8, 43.2), (4.8, -7.0, 45.2), u["gld"])
    add("torso", "seed_fl", (3.0, -10.8, 44.8), (4.8, -7.0, 53.2), u["gld"])
    add("torso", "seed_fr", (-4.8, -10.8, 44.8), (-3.0, -7.0, 53.2), u["gld"])
    add("torso", "verdant_seed", (-3.2, -9.8, 45.0), (3.2, -7.4, 53.0), u["cry"])
    add("torso", "gorget_f", (-8.8, -9.2, 54.0), (8.8, -3.6, 59.0), u["gld"], rot=(-16, 0, 0), orig=(0, -6.4, 56.5))
    add("torso", "gorget_b", (-10.0, 3.2, 54.2), (10.0, 9.6, 61.8), u["p2"], rot=(18, 0, 0), orig=(0, 6.4, 58.0))
    # 9-Branch Living Elderwood & Spirit-Crystal Cathedral Halo (up to z = 83px ~ 5.2 blocks!)
    add("torso", "halo_spine", (-3.4, 7.6, 42.0), (3.4, 11.8, 63.0), u["dk"])
    add("torso", "halo_hub", (-5.4, 8.8, 57.0), (5.4, 12.6, 65.5), u["gld"])
    add("torso", "halo_core", (-2.6, 8.4, 59.2), (2.6, 13.0, 63.4), u["cry"])
    for ri, ang in enumerate((-72, -54, -36, -18, 0, 18, 36, 54, 72)):
        rlen = 22.5 if ri % 2 == 0 else 17.0
        rw = 1.6 if ri == 4 else (1.3 if ri % 2 == 0 else 1.0)
        add("torso", f"halo_br_{ri}", (-rw, 9.6, 61.0), (rw, 12.0, 61.0 + rlen), u["cry"] if ri % 2 == 0 else u["gld"], rot=(0, ang, 0), orig=(0, 10.8, 61.0))
        if ri in (1, 3, 5, 7):
            add("torso", f"halo_lf_{ri}", (-3.8, 9.8, 72.5), (3.8, 11.8, 75.2), u["p2"], rot=(0, ang, 0), orig=(0, 10.8, 61.0))
    # Split Royal Emerald & Living-Leaf Sovereign Cape
    add("torso", "cape_t", (-13.8, 7.8, 38.0), (13.8, 9.8, 56.2), u["broc"], rot=(10, 0, 0), orig=(0, 8.8, 55.5))
    for sgn in (-1.0, 1.0):
        add("torso", f"cape_m_{int(sgn)}", (8.0 * sgn - 6.8, 10.2, 21.0), (8.0 * sgn + 6.8, 12.0, 39.2), u["broc"], rot=(14, 0, 0), orig=(8.0 * sgn, 11.1, 38.5))
        add("torso", f"cape_l_{int(sgn)}", (8.5 * sgn - 7.0, 13.8, 6.0), (8.5 * sgn + 7.0, 15.2, 22.2), u["p2"], rot=(18, 0, 0), orig=(8.5 * sgn, 14.5, 21.5))
        add("torso", f"cape_f_{int(sgn)}", (8.5 * sgn - 7.2, 14.4, 4.6), (8.5 * sgn + 7.2, 15.8, 6.4), u["gld"], rot=(18, 0, 0), orig=(8.5 * sgn, 14.5, 21.5))

    # 3. Antlered Sovereign Forest-Deity Crown-Helm!
    add("head", "helm", (-6.6, -6.8, 56.8), (6.6, 6.8, 70.2), u["p1"], {"north": u["face"], "up": u["p2"]})
    add("head", "visor", (-7.4, -8.2, 61.2), (7.4, -5.0, 67.2), u["met"], rot=(8, 0, 0), orig=(0, -6.6, 64.2))
    add("head", "crown", (-7.4, -7.6, 67.6), (7.4, 7.6, 70.6), u["gld"])
    add("head", "crown_c", (-1.5, -8.4, 70.0), (1.5, -5.8, 79.0), u["cry"])
    for sgn in (-1.0, 1.0):
        add("head", f"ant1_{int(sgn)}", (7.2 * sgn - 1.3, -2.8, 66.8), (7.2 * sgn + 1.3, 1.6, 76.2), u["ant"], rot=(-12, 32 * sgn, 0), orig=(7.2 * sgn, -0.6, 67.4))
        add("head", f"ant2_{int(sgn)}", (12.2 * sgn - 1.0, -0.6, 73.6), (12.2 * sgn + 1.0, 3.2, 83.4), u["ant"], rot=(-18, 20 * sgn, 0), orig=(12.2 * sgn, 1.3, 74.2))
        add("head", f"ant_f_{int(sgn)}", (9.6 * sgn - 0.9, -6.8, 72.2), (9.6 * sgn + 0.9, -1.8, 79.8), u["cry"], rot=(22, 22 * sgn, 0), orig=(9.6 * sgn, -2.4, 72.8))

    # 4. 4-Tier Living-Canopy & Moon-Silver Pauldrons + Articulated Gauntlets
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 17.0 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 5.8, -7.2, 46.2), (ax + 5.8, 7.2, 51.8), u["p2"], rot=(0, 14 * sgn, 0), orig=(ax, 0, 50.8))
        add(bnm, f"sh2_{bnm}", (ax - 5.6, -6.8, 50.6), (ax + 5.6, 6.8, 56.4), u["met"], rot=(0, 20 * sgn, 0), orig=(ax, 0, 54.0))
        add(bnm, f"sh3_{bnm}", (ax - 5.0, -6.0, 55.2), (ax + 5.0, 6.0, 60.8), u["p2"], {"up": u["gld"]}, rot=(0, 26 * sgn, 0), orig=(ax, 0, 57.6))
        add(bnm, f"sh_cry_{bnm}", (ax + 3.8 * sgn - 1.2, -2.0, 58.0), (ax + 3.8 * sgn + 1.2, 2.0, 68.6), u["cry"], rot=(0, 32 * sgn, 0), orig=(ax + 3.8 * sgn, 0, 58.8))
        add(bnm, f"uarm_{bnm}", (ax - 4.0, -4.0, 38.0), (ax + 4.0, 4.0, 49.0), u["p1"])
        add(bnm, f"elbow_{bnm}", (ax - 4.8, -5.0, 35.6), (ax + 4.8, 5.0, 40.8), u["gld"])
        add(bnm, f"vam_{bnm}", (ax - 4.6, -5.8, 25.0), (ax + 4.6, 4.4, 37.6), u["met"], rot=(14, 0, 0), orig=(ax, -0.8, 37.0))
        add(bnm, f"gnt_{bnm}", (ax - 4.4, -8.8, 23.6), (ax + 4.4, -1.2, 30.2), u["dk"], rot=(14, 0, 0), orig=(ax, -5.0, 27.0))
        for fi, fx in enumerate((-2.8, 0.0, 2.8)):
            add(bnm, f"fng{fi}_{bnm}", (ax + fx - 0.9, -9.8, 20.6), (ax + fx + 0.9, -6.2, 24.2), u["met"], rot=(22, 0, 0), orig=(ax + fx, -8.0, 23.8))

    # 5. Colossal Sylvan Relic Halberd ("Sylphara's Bough" — ~4.2 blocks long!) in Right Hand
    wx, wy, wz = -18.5, -8.5, 30.0
    add("weapon_r", "hb_shaft", (wx - 1.4, wy - 1.4, wz - 18.0), (wx + 1.4, wy + 1.4, wz + 42.0), u["lth"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hb_pom", (wx - 2.8, wy - 2.8, wz - 22.0), (wx + 2.8, wy + 2.8, wz - 17.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hb_col", (wx - 2.8, wy - 3.6, wz + 30.0), (wx + 2.8, wy + 3.6, wz + 44.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hb_spear", (wx - 1.2, wy - 2.6, wz + 43.0), (wx + 1.2, wy + 2.6, wz + 62.0), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hb_axe_u", (wx - 0.9, wy - 15.8, wz + 34.0), (wx + 0.9, wy - 2.0, wz + 47.0), u["met"], rot=(24, 0, 0), orig=(wx, wy - 2.0, wz + 38.0))
    add("weapon_r", "hb_axe_l", (wx - 0.9, wy - 14.4, wz + 22.0), (wx + 0.9, wy - 2.0, wz + 35.0), u["met"], rot=(8, 0, 0), orig=(wx, wy - 2.0, wz + 32.0))
    add("weapon_r", "hb_axe_cry", (wx - 1.2, wy - 11.4, wz + 29.0), (wx + 1.2, wy - 3.2, wz + 41.0), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "hb_hook", (wx - 1.0, wy + 2.0, wz + 33.0), (wx + 1.0, wy + 13.0, wz + 40.0), u["gld"], rot=(16, 0, 0), orig=(wx, wy, wz))

    # 6. Colossal Greatleaf Sanctuary Shield ("Aegis of Sylvaris") in Left Hand!
    sx, sy, sz = 21.6, -4.5, 33.0
    add("shield_l", "shd_c", (sx - 1.4, sy - 9.8, sz - 18.0), (sx + 1.4, sy + 9.8, sz + 20.0), u["p1"], {"east": u["broc"]}, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_rt", (sx - 1.8, sy - 10.8, sz + 18.4), (sx + 1.8, sy + 10.8, sz + 22.0), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_pk", (sx - 1.6, sy - 4.4, sz + 21.4), (sx + 1.6, sy + 4.4, sz + 26.2), u["cry"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_rf", (sx - 1.8, sy - 11.2, sz - 18.0), (sx + 1.8, sy - 9.0, sz + 19.0), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_rb", (sx - 1.8, sy + 9.0, sz - 18.0), (sx + 1.8, sy + 11.2, sz + 19.0), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_bot", (sx - 1.8, sy - 8.4, sz - 21.2), (sx + 1.8, sy + 8.4, sz - 17.2), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_boss", (sx + 1.6, sy - 4.6, sz - 4.6), (sx + 4.0, sy + 4.6, sz + 5.0), u["gld"], rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_cry", (sx + 3.4, sy - 2.6, sz - 2.6), (sx + 5.2, sy + 2.6, sz + 3.0), u["cry"], rot=(8, 6, 0), orig=(sx, sy, sz))

    # 7. Colossal Elderwood & Moon-Silver Legs
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 6.8 * sgn
        add(bnm, f"th_{bnm}", (lx - 4.6, -5.0, 14.0), (lx + 4.6, 5.0, 27.0), u["dk"])
        add(bnm, f"kn_{bnm}", (lx - 5.4, -7.2, 12.0), (lx + 5.4, -2.4, 19.2), u["gld"], rot=(-12, 0, 0), orig=(lx, -4.8, 15.6))
        add(bnm, f"kn_cry_{bnm}", (lx - 2.0, -7.8, 13.8), (lx + 2.0, -6.2, 17.4), u["cry"], rot=(-12, 0, 0), orig=(lx, -4.8, 15.6))
        add(bnm, f"gr_{bnm}", (lx - 4.9, -5.4, 3.4), (lx + 4.9, 5.4, 14.8), u["met"])
        add(bnm, f"sb_{bnm}", (lx - 5.4, -9.2, 0.0), (lx + 5.4, 6.0, 4.6), u["dk"])
        add(bnm, f"toe_{bnm}", (lx - 3.6, -10.8, 0.0), (lx + 3.6, -8.4, 3.2), u["gld"])

    return _fin(sc, cid, "World Guardian", "HUMANOID_MOB", arm, p, tex, _std_humanoid_clips())


def main() -> None:
    manifest = []
    for fn in (
        build_heartwood_colossus,
        build_thorn_sovereign,
        build_mossback_bear_king,
        build_verdant_stag_lord,
        build_ancient_forest_warden_v6,
    ):
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_SYLVARIS_BOSS {info['mob_id']:32s} tier={info['tier']:14s} cuboids={info['cuboids']}", flush=True)
    (MOB_ROOT / "manifests" / "world_02_bosses_manifest.json").write_text(json.dumps({"bosses": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
