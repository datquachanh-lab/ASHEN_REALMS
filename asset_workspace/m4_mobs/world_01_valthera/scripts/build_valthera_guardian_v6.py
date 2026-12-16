"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) V6 World Guardian Builder
Upgrades #23 valthera_fallen_guardian (The Fallen Guardian - Floor 1 Final Boss) to
TRUE WORLD GUARDIAN TITAN SCALE (~4.4 blocks tall, ~160 finely sculpted elements):
  - Towers visibly over ALL 4 V5 Mastercraft Mini Bosses!
  - Colossal Cathedral Iron-and-Gold Sun-Halo (9 gilded rays + gothic arch) behind shoulders
  - 7-point Sovereign Sun-Crown + Winged Great-Helm + 3-tier Crimson Horsehair Crest
  - Recessed Solar Heart Chest Reliquary + Fluted Cuirass + 3 Abdomen Lames + 4-Tier Cathedral Pauldrons
  - Colossal ~4.0-block Relic Greatsword ("Solaris Oathbreaker") in Right Hand
  - Colossal ~2.6-block Valthera Cathedral Tower Greatshield ("Aegis of Valthera") in Left Hand
  - 100% Pure Medieval High Fantasy · Full 5-clip animations · .blend + .bbmodel 4.10 + 4-view renders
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
from build_valthera_mob_batch4 import _std_humanoid_clips  # noqa: E402


def build_fallen_guardian_v6(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_fallen_guardian"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.72)

    # Colossal World Guardian Skeleton (~4.4 blocks tall = ~70px head+crown, ~80px cathedral halo!)
    arm = create_armature(sc, "FallenGuardianV6", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 0, 26.0)),
        ("torso", "pelvis", (0, 0, 33.0)),
        ("head", "torso", (0, 0, 56.5)),
        ("arm_r", "torso", (-16.8, 0, 52.5)),
        ("weapon_r", "arm_r", (-18.5, -8.5, 30.0)),
        ("arm_l", "torso", (16.8, 0, 52.5)),
        ("shield_l", "arm_l", (20.5, -4.5, 33.0)),
        ("leg_r", "pelvis", (-6.8, 0, 26.0)),
        ("leg_l", "pelvis", (6.8, 0, 26.0)),
    ])
    uv_face, uv_blk, uv_gplt, uv_gld = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_broc, uv_chn, uv_bld, uv_sol = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_brz, uv_crm, uv_lth, uv_slv = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_blk, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"fgv6_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # 1. PELVIS, SOVEREIGN GIRDLE, 4-TIER GOTHIC TASSETS & SPLIT ROYAL TABARD
    add("pelvis", "waist_core", (-9.6, -6.2, 25.0), (9.6, 6.2, 33.5), uv_chn)
    add("pelvis", "belt_main", (-10.6, -7.0, 29.5), (10.6, 7.0, 33.8), uv_lth)
    add("pelvis", "belt_rim_t", (-11.0, -7.4, 33.0), (11.0, 7.4, 34.4), uv_gld)
    add("pelvis", "belt_rim_b", (-11.0, -7.4, 29.0), (11.0, 7.4, 30.2), uv_gld)
    add("pelvis", "buckle_frame", (-4.2, -8.4, 28.4), (4.2, -6.4, 35.4), uv_gld)
    add("pelvis", "buckle_solar", (-2.0, -8.8, 30.0), (2.0, -7.4, 33.8), uv_sol)
    # 3-Tier Layered Front Heraldic Tabard with Gold Fringe
    add("pelvis", "tab_f1", (-5.0, -8.0, 19.0), (5.0, -6.4, 29.8), uv_broc, rot=(-7, 0, 0), orig=(0, -7.2, 29.5))
    add("pelvis", "tab_f2", (-4.4, -8.8, 10.0), (4.4, -7.4, 19.8), uv_broc, rot=(-11, 0, 0), orig=(0, -8.1, 19.5))
    add("pelvis", "tab_f_fringe", (-4.8, -9.2, 8.6), (4.8, -7.2, 10.6), uv_gld, rot=(-11, 0, 0), orig=(0, -8.1, 19.5))
    add("pelvis", "tab_b", (-6.8, 6.4, 9.0), (6.8, 8.0, 30.0), uv_broc, rot=(10, 0, 0), orig=(0, 7.2, 29.5))
    for sgn in (-1.0, 1.0):
        # 4-Tier Scalloped Sovereign Hip Tassets + Gilded Waist Faulds
        add("pelvis", f"tas1_{int(sgn)}", (8.2 * sgn - 3.0, -7.2, 23.4), (8.2 * sgn + 3.0, 7.2, 30.2), uv_gplt, rot=(0, 12 * sgn, 0), orig=(9.0 * sgn, 0, 30.0))
        add("pelvis", f"tas2_{int(sgn)}", (9.0 * sgn - 2.8, -6.6, 17.6), (9.0 * sgn + 2.8, 6.6, 24.2), uv_blk, rot=(0, 16 * sgn, 0), orig=(9.2 * sgn, 0, 24.0))
        add("pelvis", f"tas3_{int(sgn)}", (9.6 * sgn - 2.6, -6.0, 12.2), (9.6 * sgn + 2.6, 6.0, 18.4), uv_gplt, rot=(0, 20 * sgn, 0), orig=(9.6 * sgn, 0, 18.2))
        add("pelvis", f"tas4_{int(sgn)}", (10.2 * sgn - 2.2, -5.0, 8.2), (10.2 * sgn + 2.2, 5.0, 13.0), uv_gld, rot=(0, 24 * sgn, 0), orig=(10.2 * sgn, 0, 12.8))
        add("pelvis", f"hip_chn_{int(sgn)}", (10.4 * sgn - 1.2, -7.4, 21.0), (10.4 * sgn + 1.2, 7.4, 23.0), uv_chn, rot=(0, 14 * sgn, 0), orig=(9.0 * sgn, 0, 30.0))

    # 2. COLOSSAL FLUTED SOVEREIGN CUIRASS + SOLAR HEART RELIQUARY + CATHEDRAL BACK-HALO!
    add("torso", "cuirass_core", (-12.2, -7.4, 33.0), (12.2, 8.0, 56.5), uv_gplt)
    # 3 Articulated Abdomen Lames
    for li, lz in enumerate((33.4, 36.8, 40.2)):
        w = 10.6 + li * 0.6
        add("torso", f"ab_lame_{li}", (-w, -8.4 - li * 0.2, lz), (w, 7.2, lz + 3.2), uv_blk if li % 2 == 0 else uv_gplt)
    # Sculpted Angled Breastplate Wings + Recessed Solar Heart Reliquary Chamber
    add("torso", "chest_wing_l", (2.8, -10.2, 43.2), (12.6, -5.2, 55.6), uv_blk, rot=(-6, 0, 14), orig=(7.8, -7.7, 49.4))
    add("torso", "chest_wing_r", (-12.6, -10.2, 43.2), (-2.8, -5.2, 55.6), uv_blk, rot=(-6, 0, -14), orig=(-7.8, -7.7, 49.4))
    add("torso", "chest_trim_l", (3.2, -10.6, 53.6), (12.8, -5.6, 55.8), uv_gld, rot=(-6, 0, 14), orig=(7.8, -7.7, 49.4))
    add("torso", "chest_trim_r", (-12.8, -10.6, 53.6), (-3.2, -5.6, 55.8), uv_gld, rot=(-6, 0, -14), orig=(-7.8, -7.7, 49.4))
    # Recessed Solar Heart Core + Gold Reliquary Crossbars
    add("torso", "relic_frame_t", (-4.8, -10.8, 52.8), (4.8, -7.0, 54.8), uv_gld)
    add("torso", "relic_frame_b", (-4.8, -10.8, 43.2), (4.8, -7.0, 45.2), uv_gld)
    add("torso", "relic_frame_l", (3.0, -10.8, 44.8), (4.8, -7.0, 53.2), uv_gld)
    add("torso", "relic_frame_r", (-4.8, -10.8, 44.8), (-3.0, -7.0, 53.2), uv_gld)
    add("torso", "relic_bar_v", (-0.6, -11.0, 44.8), (0.6, -9.6, 53.2), uv_gld)
    add("torso", "relic_bar_h", (-3.4, -11.0, 48.4), (3.4, -9.6, 49.6), uv_gld)
    add("torso", "solar_heart", (-3.2, -9.8, 45.0), (3.2, -7.4, 53.0), uv_sol)
    # High Cathedral Gorget + Mantle Clasp Chains
    add("torso", "gorget_f", (-8.8, -9.2, 54.0), (8.8, -3.6, 59.0), uv_gld, rot=(-16, 0, 0), orig=(0, -6.4, 56.5))
    add("torso", "gorget_b", (-10.0, 3.2, 54.2), (10.0, 9.6, 61.8), uv_gplt, rot=(18, 0, 0), orig=(0, 6.4, 58.0))
    add("torso", "mantle_chn", (-13.6, -8.4, 52.8), (13.6, -6.8, 54.8), uv_gld)

    # COLOSSAL CATHEDRAL IRON-AND-GOLD SUN-HALO / SOVEREIGN BACK-CREST (9 Radiant Spires!)
    add("torso", "halo_spine", (-3.4, 7.6, 42.0), (3.4, 11.8, 63.0), uv_blk)
    add("torso", "halo_hub", (-5.4, 8.8, 57.0), (5.4, 12.6, 65.5), uv_gld)
    add("torso", "halo_core", (-2.6, 8.4, 59.2), (2.6, 13.0, 63.4), uv_sol)
    # 9-Ray Radiant Gothic Sun-Halo framing the Boss's head up to z = 82px (~5.1 blocks visual crown!)
    for ri, ang_deg in enumerate((-72, -54, -36, -18, 0, 18, 36, 54, 72)):
        ray_len = 22.0 if ri % 2 == 0 else 16.5
        ray_w = 1.6 if ri == 4 else (1.3 if ri % 2 == 0 else 1.0)
        add("torso", f"halo_ray_{ri}", (-ray_w, 9.6, 61.0), (ray_w, 12.0, 61.0 + ray_len), uv_gld if ri % 2 == 0 else uv_slv, rot=(0, ang_deg, 0), orig=(0, 10.8, 61.0))
        if ri in (1, 3, 5, 7):
            add("torso", f"halo_arc_{ri}", (-3.6, 9.8, 72.5), (3.6, 11.8, 74.8), uv_blk, rot=(0, ang_deg, 0), orig=(0, 10.8, 61.0))

    # Flowing 3-Tier Split Royal Sovereign Cape with Gold Brocade Trim
    add("torso", "cape_top", (-13.8, 7.8, 38.0), (13.8, 9.8, 56.2), uv_broc, rot=(10, 0, 0), orig=(0, 8.8, 55.5))
    add("torso", "cape_mid_l", (1.0, 10.2, 21.0), (14.8, 12.0, 39.2), uv_broc, rot=(14, 0, 0), orig=(8.0, 11.1, 38.5))
    add("torso", "cape_mid_r", (-14.8, 10.2, 21.0), (-1.0, 12.0, 39.2), uv_broc, rot=(14, 0, 0), orig=(-8.0, 11.1, 38.5))
    add("torso", "cape_low_l", (1.6, 13.8, 6.0), (15.6, 15.2, 22.2), uv_crm, rot=(18, 0, 0), orig=(8.5, 14.5, 21.5))
    add("torso", "cape_low_r", (-15.6, 13.8, 6.0), (-1.6, 15.2, 22.2), uv_crm, rot=(18, 0, 0), orig=(-8.5, 14.5, 21.5))
    add("torso", "cape_fringe_l", (1.4, 14.4, 4.6), (15.8, 15.8, 6.4), uv_gld, rot=(18, 0, 0), orig=(8.5, 14.5, 21.5))
    add("torso", "cape_fringe_r", (-15.8, 14.4, 4.6), (-1.4, 15.8, 6.4), uv_gld, rot=(18, 0, 0), orig=(-8.5, 14.5, 21.5))

    # 3. 7-POINT CROWNED WINGED SOVEREIGN GREAT-HELM + 3-TIER CRIMSON PLUME
    add("head", "helm_core", (-6.6, -6.8, 56.8), (6.6, 6.8, 70.2), uv_blk, {"north": uv_face, "up": uv_gplt})
    add("head", "helm_visor", (-7.4, -8.2, 61.2), (7.4, -5.0, 67.2), uv_gplt, rot=(8, 0, 0), orig=(0, -6.6, 64.2))
    add("head", "helm_bevor", (-7.0, -8.2, 56.4), (7.0, -4.8, 61.2), uv_blk, rot=(-10, 0, 0), orig=(0, -6.5, 58.8))
    add("head", "helm_nasal", (-1.2, -8.8, 58.8), (1.2, -6.6, 69.0), uv_gld)
    add("head", "crown_band", (-7.4, -7.6, 67.6), (7.4, 7.6, 70.6), uv_gld)
    add("head", "crown_spire_c", (-1.4, -8.4, 70.0), (1.4, -5.8, 78.6), uv_gld)
    add("head", "crown_gem", (-0.9, -8.8, 71.8), (0.9, -7.6, 74.2), uv_sol)
    for sgn in (-1.0, 1.0):
        add("head", f"crown_s1_{int(sgn)}", (3.6 * sgn - 1.0, -8.2, 70.0), (3.6 * sgn + 1.0, -6.0, 76.2), uv_gld, rot=(0, 8 * sgn, 0), orig=(3.6 * sgn, -7.1, 70.4))
        add("head", f"crown_s2_{int(sgn)}", (6.6 * sgn - 1.0, -7.6, 69.8), (6.6 * sgn + 1.0, -5.4, 74.8), uv_gld, rot=(0, 18 * sgn, 0), orig=(6.6 * sgn, -6.5, 70.2))
        add("head", f"cheek_plt_{int(sgn)}", (7.0 * sgn - 1.1, -7.4, 57.6), (7.0 * sgn + 1.1, 1.8, 67.8), uv_gplt, rot=(0, 10 * sgn, 0), orig=(7.0 * sgn, -2.8, 62.7))
        # Swept Gothic Helm Wings!
        add("head", f"hwing1_{int(sgn)}", (7.6 * sgn - 1.1, -2.8, 65.8), (7.6 * sgn + 1.1, 4.4, 72.4), uv_gld, rot=(-16, 28 * sgn, 0), orig=(7.6 * sgn, 0.8, 66.5))
        add("head", f"hwing2_{int(sgn)}", (10.4 * sgn - 0.9, -0.6, 69.8), (10.4 * sgn + 0.9, 6.2, 76.8), uv_slv, rot=(-24, 22 * sgn, 0), orig=(10.4 * sgn, 2.8, 70.5))
    add("head", "plume_base", (-2.0, -3.0, 69.8), (2.0, 6.8, 74.6), uv_gld)
    add("head", "plume_mid", (-2.4, 2.8, 67.0), (2.4, 14.0, 75.8), uv_crm, rot=(-22, 0, 0), orig=(0, 6.8, 72.8))
    add("head", "plume_low", (-2.0, 10.0, 58.6), (2.0, 17.8, 68.4), uv_crm, rot=(-40, 0, 0), orig=(0, 12.6, 67.8))

    # 4. 4-TIERED CATHEDRAL PAULDRONS + HAUTE-PIECES + ARTICULATED GAUNTLET FINGERS!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 17.0 * sgn
        add(bnm, f"haute_{bnm}", (ax - 5.4 * sgn - 1.4, -4.8, 56.2), (ax - 5.4 * sgn + 1.4, 4.8, 65.2), uv_gld, rot=(0, -10 * sgn, 0), orig=(ax - 5.4 * sgn, 0, 56.8))
        add(bnm, f"sh_t1_{bnm}", (ax - 5.8, -7.2, 46.2), (ax + 5.8, 7.2, 51.8), uv_blk, rot=(0, 14 * sgn, 0), orig=(ax, 0, 50.8))
        add(bnm, f"sh_t2_{bnm}", (ax - 5.6, -6.8, 50.6), (ax + 5.6, 6.8, 56.4), uv_gplt, rot=(0, 20 * sgn, 0), orig=(ax, 0, 54.0))
        add(bnm, f"sh_t3_{bnm}", (ax - 5.0, -6.0, 55.2), (ax + 5.0, 6.0, 60.8), uv_blk, {"up": uv_gld}, rot=(0, 26 * sgn, 0), orig=(ax, 0, 57.6))
        add(bnm, f"sh_t4_{bnm}", (ax - 3.6, -4.4, 59.6), (ax + 3.6, 4.4, 63.4), uv_gld, rot=(0, 32 * sgn, 0), orig=(ax, 0, 60.4))
        add(bnm, f"sh_spk1_{bnm}", (ax + 4.4 * sgn - 1.1, -2.0, 57.8), (ax + 4.4 * sgn + 1.1, 2.0, 67.6), uv_slv, rot=(0, 36 * sgn, 0), orig=(ax + 4.4 * sgn, 0, 58.6))
        add(bnm, f"sh_spk2_{bnm}", (ax + 1.8 * sgn - 1.1, -1.8, 60.2), (ax + 1.8 * sgn + 1.1, 1.8, 69.2), uv_gld, rot=(0, 18 * sgn, 0), orig=(ax + 1.8 * sgn, 0, 60.8))
        add(bnm, f"sh_chn_{bnm}", (ax + 4.8 * sgn - 0.9, -4.4, 41.0), (ax + 4.8 * sgn + 0.9, 4.4, 48.0), uv_chn, rot=(0, 12 * sgn, 0), orig=(ax + 4.8 * sgn, 0, 47.4))
        add(bnm, f"uarm_{bnm}", (ax - 4.0, -4.0, 38.0), (ax + 4.0, 4.0, 49.0), uv_chn)
        add(bnm, f"elbow_{bnm}", (ax - 4.8, -5.0, 35.6), (ax + 4.8, 5.0, 40.8), uv_gld)
        add(bnm, f"elbow_fin_{bnm}", (ax + 4.4 * sgn - 1.2, -3.8, 36.4), (ax + 4.4 * sgn + 1.2, 3.8, 41.6), uv_slv, rot=(0, 24 * sgn, 0), orig=(ax + 4.4 * sgn, 0, 38.8))
        add(bnm, f"vambrace_{bnm}", (ax - 4.6, -5.8, 25.0), (ax + 4.6, 4.4, 37.6), uv_gplt, rot=(14, 0, 0), orig=(ax, -0.8, 37.0))
        add(bnm, f"gaunt_{bnm}", (ax - 4.4, -8.8, 23.6), (ax + 4.4, -1.2, 30.2), uv_blk, rot=(14, 0, 0), orig=(ax, -5.0, 27.0))
        add(bnm, f"knuck_gld_{bnm}", (ax - 4.2, -9.8, 24.4), (ax + 4.2, -7.8, 27.2), uv_gld, rot=(14, 0, 0), orig=(ax, -5.0, 27.0))
        for fi, fx in enumerate((-2.8, 0.0, 2.8)):
            add(bnm, f"fng{fi}_{bnm}", (ax + fx - 0.9, -9.8, 20.6), (ax + fx + 0.9, -6.2, 24.2), uv_gplt, rot=(22, 0, 0), orig=(ax + fx, -8.0, 23.8))

    # 5. COLOSSAL RELIC GREATSWORD ("SOLARIS OATHBREAKER" — ~4.0 BLOCKS LONG!) IN RIGHT HAND
    wx, wy, wz = -18.5, -8.5, 30.0
    add("weapon_r", "sw_grip", (wx - 1.4, wy - 1.4, wz - 14.5), (wx + 1.4, wy + 1.4, wz + 6.0), uv_lth, rot=(16, 0, 0), orig=(wx, wy, wz))
    for gy in (-11.0, -5.5, 0.0):
        add("weapon_r", f"sw_gring_{int(gy + 12)}", (wx - 1.7, wy - 1.7, wz + gy), (wx + 1.7, wy + 1.7, wz + gy + 1.6), uv_gld, rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_pommel", (wx - 2.8, wy - 2.8, wz - 19.0), (wx + 2.8, wy + 2.8, wz - 13.8), uv_gld, rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_pom_gem", (wx - 1.4, wy - 3.2, wz - 17.6), (wx + 1.4, wy + 3.2, wz - 15.2), uv_sol, rot=(16, 0, 0), orig=(wx, wy, wz))
    # Winged Sovereign Sun-Crossguard + Solar Heart Ricasso Gem
    add("weapon_r", "sw_guard_c", (wx - 2.6, wy - 8.8, wz + 5.2), (wx + 2.6, wy + 8.8, wz + 9.4), uv_gld, rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_guard_f", (wx - 1.8, wy - 13.2, wz + 7.2), (wx + 1.8, wy - 7.8, wz + 11.4), uv_gld, rot=(28, 0, 0), orig=(wx, wy - 8.2, wz + 8.0))
    add("weapon_r", "sw_guard_b", (wx - 1.8, wy + 7.8, wz + 7.2), (wx + 1.8, wy + 13.2, wz + 11.4), uv_gld, rot=(4, 0, 0), orig=(wx, wy + 8.2, wz + 8.0))
    add("weapon_r", "sw_ricasso_gem", (wx - 3.0, wy - 2.6, wz + 6.0), (wx + 3.0, wy + 2.6, wz + 10.6), uv_sol, rot=(16, 0, 0), orig=(wx, wy, wz))
    # Colossal Double-Beveled Fluted Greatsword Blade with Gold Filigree Ribs & Serrated Ricasso!
    add("weapon_r", "sw_blade_base", (wx - 1.3, wy - 4.6, wz + 9.0), (wx + 1.3, wy + 4.6, wz + 22.0), uv_blk, rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_blade_mid", (wx - 1.1, wy - 4.0, wz + 21.0), (wx + 1.1, wy + 4.0, wz + 42.0), uv_bld, rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_blade_up", (wx - 0.9, wy - 3.2, wz + 41.0), (wx + 0.9, wy + 3.2, wz + 55.0), uv_bld, rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_blade_tip", (wx - 0.7, wy - 1.8, wz + 54.0), (wx + 0.7, wy + 1.8, wz + 63.0), uv_slv, rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_fuller_gld", (wx - 1.5, wy - 1.2, wz + 10.0), (wx + 1.5, wy + 1.2, wz + 46.0), uv_gld, rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sw_fuller_sol", (wx - 1.6, wy - 0.6, wz + 14.0), (wx + 1.6, wy + 0.6, wz + 36.0), uv_sol, rot=(16, 0, 0), orig=(wx, wy, wz))
    for si, sz in enumerate((15.0, 21.0, 27.0)):
        add("weapon_r", f"sw_tooth_f_{si}", (wx - 0.9, wy - 6.4, wz + sz), (wx + 0.9, wy - 3.8, wz + sz + 3.0), uv_gld, rot=(16, 0, 0), orig=(wx, wy, wz))
        add("weapon_r", f"sw_tooth_b_{si}", (wx - 0.9, wy + 3.8, wz + sz), (wx + 0.9, wy + 6.4, wz + sz + 3.0), uv_gld, rot=(16, 0, 0), orig=(wx, wy, wz))

    # 6. COLOSSAL VALTHERA CATHEDRAL TOWER GREATSHIELD ("AEGIS OF VALTHERA") IN LEFT HAND!
    sx, sy, sz = 21.6, -4.5, 33.0
    add("shield_l", "shd_core", (sx - 1.4, sy - 9.8, sz - 18.0), (sx + 1.4, sy + 9.8, sz + 20.0), uv_gplt, {"east": uv_broc}, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_crown_t", (sx - 1.8, sy - 10.8, sz + 18.4), (sx + 1.8, sy + 10.8, sz + 22.0), uv_gld, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_crown_pk", (sx - 1.6, sy - 4.4, sz + 21.4), (sx + 1.6, sy + 4.4, sz + 25.8), uv_gld, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_rim_f", (sx - 1.8, sy - 11.2, sz - 18.0), (sx + 1.8, sy - 9.0, sz + 19.0), uv_gld, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_rim_b", (sx - 1.8, sy + 9.0, sz - 18.0), (sx + 1.8, sy + 11.2, sz + 19.0), uv_gld, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_rim_bot", (sx - 1.8, sy - 8.4, sz - 21.2), (sx + 1.8, sy + 8.4, sz - 17.2), uv_gld, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_ram_pike", (sx - 1.2, sy - 2.6, sz - 26.8), (sx + 1.2, sy + 2.6, sz - 20.6), uv_slv, rot=(8, 6, 0), orig=(sx, sy, sz))
    # Embossed Gold Cross + Central Solar Boss & Spike on Shield Face
    add("shield_l", "shd_cross_v", (sx + 1.0, sy - 2.2, sz - 16.0), (sx + 2.4, sy + 2.2, sz + 17.5), uv_gld, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_cross_h", (sx + 1.0, sy - 8.8, sz - 1.8), (sx + 2.4, sy + 8.8, sz + 2.4), uv_gld, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_boss", (sx + 1.6, sy - 4.4, sz - 4.4), (sx + 3.8, sy + 4.4, sz + 4.8), uv_gld, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_boss_sol", (sx + 3.2, sy - 2.4, sz - 2.4), (sx + 4.4, sy + 2.4, sz + 2.8), uv_sol, rot=(8, 6, 0), orig=(sx, sy, sz))
    add("shield_l", "shd_boss_spk", (sx + 4.0, sy - 1.1, sz - 1.1), (sx + 7.2, sy + 1.1, sz + 1.4), uv_slv, rot=(8, 6, 0), orig=(sx, sy, sz))

    # 7. COLOSSAL PILLAR LEGS, WINGED KNEE POLEYNS, RIBBED GREAVES & SPURRED SABATONS
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 6.8 * sgn
        add(bnm, f"thigh_{bnm}", (lx - 4.6, -5.0, 14.0), (lx + 4.6, 5.0, 27.0), uv_blk)
        add(bnm, f"cuisse_gld_{bnm}", (lx - 4.8, -5.6, 17.6), (lx + 4.8, -4.0, 22.8), uv_gplt)
        add(bnm, f"knee_{bnm}", (lx - 5.4, -7.2, 12.0), (lx + 5.4, -2.4, 19.2), uv_gld, rot=(-12, 0, 0), orig=(lx, -4.8, 15.6))
        add(bnm, f"knee_sol_{bnm}", (lx - 2.0, -7.8, 13.8), (lx + 2.0, -6.2, 17.4), uv_sol, rot=(-12, 0, 0), orig=(lx, -4.8, 15.6))
        add(bnm, f"knee_wing_{bnm}", (lx + 4.6 * sgn - 1.3, -4.0, 13.0), (lx + 4.6 * sgn + 1.3, 2.2, 18.8), uv_gplt, rot=(0, 20 * sgn, 0), orig=(lx + 4.6 * sgn, -0.9, 15.8))
        add(bnm, f"greave_{bnm}", (lx - 4.9, -5.4, 3.4), (lx + 4.9, 5.4, 14.8), uv_gplt)
        add(bnm, f"greave_ridge_{bnm}", (lx - 1.2, -6.2, 4.0), (lx + 1.2, -4.6, 13.6), uv_gld)
        add(bnm, f"sabaton_{bnm}", (lx - 5.4, -9.2, 0.0), (lx + 5.4, 6.0, 4.6), uv_blk)
        add(bnm, f"sab_toe_{bnm}", (lx - 3.6, -10.8, 0.0), (lx + 3.6, -8.4, 3.2), uv_gld)
        add(bnm, f"heel_spur_{bnm}", (lx - 1.1, 5.4, 1.8), (lx + 1.1, 8.6, 3.6), uv_slv)

    anims = author_animations(arm, _std_humanoid_clips())
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "World Guardian", "archetype": "HUMANOID_MOB", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def main() -> None:
    sc = clear_scene()
    info = build_fallen_guardian_v6(sc)
    print(f"BUILT_V6_WORLD_GUARDIAN {info['mob_id']}: cuboids={info['cuboids']} bones={info['bones']}", flush=True)
    (MOB_ROOT / "manifests" / "world_01_guardian_v6_manifest.json").write_text(json.dumps(info, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
