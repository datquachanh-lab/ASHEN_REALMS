"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) V5 Mastercraft Mini-Boss Builder
Upgrades all 4 Floor 1 Mini Bosses (#19-#22) to ultra-detailed V5 Mastercraft Sovereign tier:
  - 1.35x - 1.60x imposing scale vs Normal/Elite mobs
  - ~120 - 150 finely sculpted angled elements per model (layered lames, rivets, chains, hanging tassels,
    gothic arches, hanging bell/censer, beveled multi-plate helms, fluted greataxe, articulated claws & fingers)
  - 100% Pure Medieval High Fantasy (steel, antique gold #D4AF37, royal crimson brocade, mossy stone, fur)
  - Full 5-clip animations (idle, walk, attack, hurt, death) + .blend + .bbmodel 4.10 + 4-view renders
"""
from __future__ import annotations

import json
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
from build_valthera_mob_batch5 import _std_quad_clips  # noqa: E402
from build_valthera_mob_batch6 import _std_construct_clips  # noqa: E402


# ==============================================================================
# #19 valthera_wardstone_colossus — V5 Mastercraft Mossbound Wardstone Colossus
# ~130 sculpted elements: Gothic bell-tower arch with hanging bronze censer,
# 3D iron furnace grate bars, cascading moss vines, riveted bronze brackets,
# articulated stone fingers, chained forearms, & runic cornice obelisk pillar!
# ==============================================================================
def build_wardstone_colossus_v4(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_wardstone_colossus"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.86, metallic=0.16)

    arm = create_armature(sc, "WardstoneColossusV5", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 0, 18.0)),
        ("torso", "pelvis", (0, 0, 26.0)),
        ("core_crystal", "torso", (0, -6.5, 34.0)),
        ("head", "torso", (0, -2.0, 45.0)),
        ("arm_r", "torso", (-15.5, 0, 41.0)),
        ("weapon_r", "arm_r", (-17.5, -10.0, 21.0)),
        ("arm_l", "torso", (15.5, 0, 41.0)),
        ("leg_r", "pelvis", (-7.5, 0, 18.0)),
        ("leg_l", "pelvis", (7.5, 0, 18.0)),
    ])
    uv_face, uv_st, uv_moss, uv_dk = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_braz, uv_vine, uv_brz, uv_chn = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_ob, uv_ban, uv_irn, uv_gld = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_st, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"col_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Pelvis, Riveted Bronze Girdle, Multi-Layered Battlement Tassets & Royal Banner Loincloth
    add("pelvis", "pelvis_core", (-9.0, -5.5, 16.0), (9.0, 5.5, 24.0), uv_dk)
    add("pelvis", "belt_band", (-9.8, -6.2, 21.0), (9.8, 6.2, 24.2), uv_brz)
    add("pelvis", "belt_rim_t", (-10.2, -6.6, 23.6), (10.2, 6.6, 24.8), uv_irn)
    add("pelvis", "belt_buckle", (-3.4, -7.4, 20.0), (3.4, -5.6, 25.4), uv_gld)
    add("pelvis", "belt_gem", (-1.4, -7.8, 21.4), (1.4, -6.6, 24.0), uv_braz)
    add("pelvis", "tasset_f_u", (-4.8, -7.0, 13.5), (4.8, -5.4, 21.2), uv_ban, rot=(-8, 0, 0), orig=(0, -6.2, 21.0))
    add("pelvis", "tasset_f_l", (-4.2, -7.6, 7.8), (4.2, -6.2, 14.2), uv_ban, rot=(-12, 0, 0), orig=(0, -6.9, 14.0))
    add("pelvis", "tasset_f_trim", (-4.6, -7.8, 7.2), (4.6, -6.0, 8.6), uv_gld, rot=(-12, 0, 0), orig=(0, -6.9, 14.0))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"tas_s1_{int(sgn)}", (8.8 * sgn - 1.5, -5.4, 15.0), (8.8 * sgn + 1.5, 5.4, 22.8), uv_st if sgn > 0 else uv_moss, rot=(0, 14 * sgn, 0), orig=(9.0 * sgn, 0, 22.0))
        add("pelvis", f"tas_s2_{int(sgn)}", (9.6 * sgn - 1.3, -4.6, 10.0), (9.6 * sgn + 1.3, 4.6, 15.8), uv_dk, rot=(0, 20 * sgn, 0), orig=(9.6 * sgn, 0, 15.5))
        add("pelvis", f"tas_brz_{int(sgn)}", (9.2 * sgn - 1.7, -5.6, 15.0), (9.2 * sgn + 1.7, 5.6, 16.4), uv_brz, rot=(0, 14 * sgn, 0), orig=(9.0 * sgn, 0, 22.0))
    add("pelvis", "tasset_b", (-6.2, 5.2, 10.5), (6.2, 7.2, 22.0), uv_ban, rot=(12, 0, 0), orig=(0, 6.0, 21.5))

    # Towering Sculpted Torso — Cracked Masonry Ribcage + 3D Wrought-Iron Furnace Brazier + Chains
    add("torso", "torso_main", (-12.0, -6.8, 24.0), (12.0, 7.4, 44.5), uv_st, {"up": uv_moss})
    add("torso", "chest_l", (3.2, -9.0, 28.8), (12.8, -4.4, 43.4), uv_moss, rot=(-6, -8, 12), orig=(8.0, -6.5, 36.0))
    add("torso", "chest_r", (-12.8, -9.0, 28.8), (-3.2, -4.4, 43.4), uv_st, rot=(-6, 8, -12), orig=(-8.0, -6.5, 36.0))
    # Riveted bronze corner brackets on chest slabs
    for sgn in (-1.0, 1.0):
        add("torso", f"ch_brkt_t_{int(sgn)}", (9.8 * sgn - 2.6, -9.6, 40.8), (9.8 * sgn + 2.6, -5.0, 43.6), uv_brz, rot=(-6, -8 * sgn, 12 * sgn), orig=(8.0 * sgn, -6.5, 36.0))
        add("torso", f"ch_brkt_b_{int(sgn)}", (9.2 * sgn - 2.4, -9.4, 28.4), (9.2 * sgn + 2.4, -5.0, 30.6), uv_irn, rot=(-6, -8 * sgn, 12 * sgn), orig=(8.0 * sgn, -6.5, 36.0))
        add("torso", f"rib_side_{int(sgn)}", (11.8 * sgn - 1.4, -5.2, 25.4), (11.8 * sgn + 1.4, 5.2, 34.4), uv_dk)
    # Recessed Iron-Grate Furnace Core with 3D physical grate bars!
    add("torso", "brazier_frame_t", (-5.4, -9.6, 39.2), (5.4, -5.8, 41.8), uv_irn)
    add("torso", "brazier_frame_b", (-5.4, -9.6, 28.0), (5.4, -5.8, 30.8), uv_irn)
    add("torso", "brazier_frame_l", (3.6, -9.6, 30.0), (5.8, -5.8, 40.0), uv_brz)
    add("torso", "brazier_frame_r", (-5.8, -9.6, 30.0), (-3.6, -5.8, 40.0), uv_brz)
    add("torso", "brazier_keystone", (-1.8, -10.2, 39.6), (1.8, -7.2, 43.0), uv_gld)
    for gx in (-2.0, 0.0, 2.0):
        add("torso", f"grate_v_{int(gx + 2)}", (gx - 0.35, -9.5, 30.4), (gx + 0.35, -8.5, 39.6), uv_irn)
    add("torso", "grate_h", (-4.0, -9.5, 34.6), (4.0, -8.5, 35.4), uv_irn)
    add("core_crystal", "brazier_core", (-3.8, -8.5, 30.6), (3.8, -6.0, 39.4), uv_braz)
    # Bronze Chains criss-crossing chest & hanging moss vines
    add("torso", "chain_diag_1", (-11.2, -9.2, 33.8), (11.2, -8.0, 36.2), uv_chn, rot=(0, 24, 0), orig=(0, -8.6, 35.0))
    add("torso", "chain_diag_2", (-11.2, -9.2, 33.8), (11.2, -8.0, 36.2), uv_chn, rot=(0, -24, 0), orig=(0, -8.6, 35.0))
    add("torso", "chest_vine_l", (7.4, -9.6, 27.0), (10.2, -8.2, 42.0), uv_vine, rot=(-8, 0, 6), orig=(8.8, -8.9, 41.0))
    add("torso", "chest_vine_r", (-10.8, -9.4, 33.0), (-8.4, -8.0, 43.0), uv_vine, rot=(-6, 0, -6), orig=(-9.6, -8.7, 42.0))

    # Back Cathedral Ruin Bell-Tower Arch + Battlements + Hanging Bronze Bell/Censer!
    add("torso", "back_hump", (-10.5, 5.8, 28.0), (10.5, 11.4, 46.0), uv_moss, rot=(-12, 0, 0), orig=(0, 8.5, 37.0))
    add("torso", "back_buttress_l", (6.2, 9.8, 28.0), (10.6, 13.4, 44.0), uv_st, rot=(-10, 0, 0), orig=(8.4, 11.6, 36.0))
    add("torso", "back_buttress_r", (-10.6, 9.8, 28.0), (-6.2, 13.4, 44.0), uv_dk, rot=(-10, 0, 0), orig=(-8.4, 11.6, 36.0))
    add("torso", "arch_pillar_l", (7.8, 4.8, 42.0), (12.4, 10.2, 57.5), uv_st, rot=(-8, 12, 0), orig=(10.0, 7.4, 48.0))
    add("torso", "arch_pillar_r", (-12.4, 4.8, 42.0), (-7.8, 10.2, 57.5), uv_moss, rot=(-8, -12, 0), orig=(-10.0, 7.4, 48.0))
    add("torso", "arch_cap_l", (7.2, 4.4, 56.5), (13.0, 10.6, 59.8), uv_brz, rot=(-8, 12, 0), orig=(10.0, 7.4, 48.0))
    add("torso", "arch_cap_r", (-13.0, 4.4, 56.5), (-7.2, 10.6, 59.8), uv_brz, rot=(-8, -12, 0), orig=(-10.0, 7.4, 48.0))
    add("torso", "arch_lintel", (-12.0, 5.2, 55.2), (12.0, 9.8, 59.6), uv_dk, {"up": uv_moss}, rot=(-6, 0, 0), orig=(0, 7.4, 57.4))
    for mx in (-8.0, 0.0, 8.0):
        add("torso", f"merlon_{int(mx + 8)}", (mx - 2.2, 5.4, 59.0), (mx + 2.2, 9.4, 63.8 if mx == 0 else 62.2), uv_gld if mx == 0 else uv_st)
    # Hanging Bronze Bell / Reliquary Censer inside the Cathedral Arch!
    add("torso", "bell_chain", (-0.6, 6.8, 51.0), (0.6, 8.0, 56.0), uv_chn)
    add("torso", "bell_body", (-2.6, 5.0, 46.2), (2.6, 9.8, 51.4), uv_brz)
    add("torso", "bell_rim", (-3.2, 4.4, 45.2), (3.2, 10.4, 46.8), uv_gld)
    add("torso", "vine_back_l", (6.5, 10.2, 26.0), (10.5, 12.0, 52.0), uv_vine, rot=(6, 0, 0), orig=(8.5, 11.0, 48.0))
    add("torso", "vine_back_r", (-10.0, 10.2, 30.0), (-6.2, 12.0, 53.0), uv_vine, rot=(8, 0, 0), orig=(-8.0, 11.0, 50.0))

    # Recessed Crowned Sentinel Head with 5-Point Citadel Crown & Cheek Buttresses
    add("head", "skull", (-5.4, -7.2, 44.2), (5.4, 3.6, 53.8), uv_st, {"north": uv_face, "up": uv_moss})
    add("head", "brow_slab", (-6.4, -8.6, 50.8), (6.4, 4.2, 54.4), uv_dk, {"up": uv_moss}, rot=(8, 0, 0), orig=(0, -2.2, 52.6))
    for sgn in (-1.0, 1.0):
        add("head", f"cheek_but_{int(sgn)}", (5.4 * sgn - 1.2, -7.8, 44.4), (5.4 * sgn + 1.2, -1.6, 51.2), uv_dk, rot=(0, 8 * sgn, 0), orig=(5.4 * sgn, -4.7, 47.8))
        add("head", f"crown_o_{int(sgn)}", (4.8 * sgn - 1.1, -8.0, 53.6), (4.8 * sgn + 1.1, -5.6, 57.6), uv_brz, rot=(0, 18 * sgn, 0), orig=(4.8 * sgn, -6.8, 54.0))
        add("head", f"crown_i_{int(sgn)}", (2.4 * sgn - 0.9, -8.2, 53.8), (2.4 * sgn + 0.9, -5.8, 58.6), uv_gld, rot=(0, 8 * sgn, 0), orig=(2.4 * sgn, -7.0, 54.0))
    add("head", "crown_c", (-1.4, -8.4, 53.8), (1.4, -5.4, 60.4), uv_gld)
    add("head", "crown_gem", (-0.8, -8.8, 55.6), (0.8, -7.8, 57.8), uv_braz)
    add("head", "jaw_guard", (-5.0, -8.4, 43.0), (5.0, -4.6, 46.2), uv_irn, rot=(-10, 0, 0), orig=(0, -6.4, 44.7))

    # Massive 3-Tiered Gothic Ruin Pauldrons + Chained Gauntlet Arms + Articulated Stone Fingers!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 15.8 * sgn
        add(bnm, f"sh_base_{bnm}", (ax - 5.4, -6.4, 37.5), (ax + 5.4, 6.4, 46.2), uv_moss if sgn > 0 else uv_st, rot=(0, 14 * sgn, 0), orig=(ax, 0, 41.8))
        add(bnm, f"sh_cap_{bnm}", (ax - 4.6, -5.4, 45.2), (ax + 4.6, 5.4, 50.4), uv_dk, {"up": uv_moss}, rot=(0, 22 * sgn, 0), orig=(ax, 0, 46.5))
        add(bnm, f"sh_fin_{bnm}", (ax + 1.8 * sgn - 1.2, -2.0, 49.2), (ax + 1.8 * sgn + 1.2, 2.0, 54.2), uv_brz, rot=(0, 26 * sgn, 0), orig=(ax + 1.8 * sgn, 0, 49.6))
        add(bnm, f"sh_trim_{bnm}", (ax - 5.8, -6.8, 38.0), (ax + 5.8, 6.8, 40.4), uv_gld, rot=(0, 14 * sgn, 0), orig=(ax, 0, 41.8))
        add(bnm, f"sh_vine_{bnm}", (ax + 3.4 * sgn - 1.5, -3.5, 27.0), (ax + 3.4 * sgn + 1.5, 3.5, 44.5), uv_vine, rot=(0, 10 * sgn, 0), orig=(ax + 3.4 * sgn, 0, 43.0))
        add(bnm, f"uarm_{bnm}", (ax - 3.8, -3.8, 28.0), (ax + 3.8, 3.8, 38.8), uv_dk)
        add(bnm, f"elbow_{bnm}", (ax - 4.6, -4.8, 26.6), (ax + 4.6, 4.8, 31.0), uv_irn)
        add(bnm, f"elbow_spk_{bnm}", (ax + 3.8 * sgn - 1.4, -1.6, 27.6), (ax + 3.8 * sgn + 1.4, 1.6, 30.8), uv_brz)
        add(bnm, f"farm_{bnm}", (ax - 4.6, -5.4, 15.8), (ax + 4.6, 4.6, 28.0), uv_st if sgn > 0 else uv_moss, rot=(12, 0, 0), orig=(ax, -0.4, 27.5))
        add(bnm, f"knuckle_{bnm}", (ax - 5.2, -8.0, 15.0), (ax + 5.2, -1.8, 19.8), uv_brz, rot=(12, 0, 0), orig=(ax, -4.8, 17.4))
        add(bnm, f"chain_arm1_{bnm}", (ax - 5.1, -5.7, 23.0), (ax + 5.1, 4.9, 25.0), uv_chn, rot=(12, 0, 0), orig=(ax, -0.4, 24.0))
        add(bnm, f"chain_arm2_{bnm}", (ax - 5.1, -5.7, 19.8), (ax + 5.1, 4.9, 21.6), uv_chn, rot=(12, 0, 0), orig=(ax, -0.4, 20.7))
        # Articulated Stone Fingers on Gauntlet Fist!
        for fi, fx in enumerate((-3.2, 0.0, 3.2)):
            add(bnm, f"fng{fi}_{bnm}", (ax + fx - 1.1, -8.4, 12.6), (ax + fx + 1.1, -4.8, 15.6), uv_dk, rot=(22, 0, 0), orig=(ax + fx, -6.6, 15.4))

    # Colossal Monolithic Carved Runic Obelisk War-Pillar with Stepped Cornice, Chains & Lantern Crown!
    wx, wy, wz = -17.5, -10.0, 21.0
    add("weapon_r", "ob_grip", (wx - 2.0, wy - 2.0, wz - 14.0), (wx + 2.0, wy + 2.0, wz + 6.0), uv_irn, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_pommel", (wx - 3.4, wy - 3.4, wz - 18.5), (wx + 3.4, wy + 3.4, wz - 13.5), uv_brz, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_pom_spk", (wx - 1.6, wy - 1.6, wz - 21.5), (wx + 1.6, wy + 1.6, wz - 18.0), uv_gld, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_shaft", (wx - 3.4, wy - 3.4, wz + 5.0), (wx + 3.4, wy + 3.4, wz + 22.0), uv_ob, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_chain", (wx - 4.0, wy - 4.0, wz + 11.0), (wx + 4.0, wy + 4.0, wz + 15.0), uv_chn, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_head", (wx - 5.2, wy - 5.2, wz + 20.0), (wx + 5.2, wy + 5.2, wz + 38.0), uv_ob, {"up": uv_moss}, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_band1", (wx - 5.8, wy - 5.8, wz + 21.8), (wx + 5.8, wy + 5.8, wz + 24.8), uv_gld, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_band2", (wx - 5.8, wy - 5.8, wz + 32.0), (wx + 5.8, wy + 5.8, wz + 35.0), uv_brz, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_cornice", (wx - 6.2, wy - 6.2, wz + 37.0), (wx + 6.2, wy + 6.2, wz + 39.8), uv_irn, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_lantern", (wx - 2.6, wy - 2.6, wz + 39.4), (wx + 2.6, wy + 2.6, wz + 44.2), uv_braz, rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ob_tip", (wx - 3.6, wy - 3.6, wz + 43.8), (wx + 3.6, wy + 3.6, wz + 47.2), uv_gld, rot=(14, 0, 0), orig=(wx, wy, wz))

    # Pillar Legs + Flanged Knee Buttresses + Armored Toe Claws
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 7.6 * sgn
        add(bnm, f"thigh_{bnm}", (lx - 4.4, -4.6, 9.6), (lx + 4.4, 4.6, 18.8), uv_dk)
        add(bnm, f"knee_{bnm}", (lx - 5.0, -6.6, 8.2), (lx + 5.0, -2.0, 13.8), uv_brz, rot=(-12, 0, 0), orig=(lx, -4.1, 10.8))
        add(bnm, f"knee_crest_{bnm}", (lx - 2.0, -7.2, 9.6), (lx + 2.0, -5.2, 14.4), uv_gld, rot=(-12, 0, 0), orig=(lx, -4.1, 10.8))
        add(bnm, f"shin_{bnm}", (lx - 4.8, -5.0, 2.6), (lx + 4.8, 5.0, 10.4), uv_st if sgn < 0 else uv_moss)
        add(bnm, f"ankle_brz_{bnm}", (lx - 5.2, -5.4, 3.0), (lx + 5.2, 5.4, 4.8), uv_irn)
        add(bnm, f"foot_{bnm}", (lx - 5.4, -7.2, 0.0), (lx + 5.4, 5.6, 3.6), uv_dk)
        for ti, tx in enumerate((-3.4, 0.0, 3.4)):
            add(bnm, f"toe{ti}_{bnm}", (lx + tx - 1.1, -8.8, 0.0), (lx + tx + 1.1, -6.6, 2.4), uv_irn if ti != 1 else uv_brz)

    anims = author_animations(arm, _std_construct_clips())
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Mini Boss", "archetype": "HEAVY_CONSTRUCT", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


# ==============================================================================
# #20 valthera_crimson_executioner — V5 Mastercraft Dreadlord Varek (Executioner)
# ~135 sculpted elements: 5-prong Sovereign horned helm, 3-tiered scalloped Gothic
# pauldrons + haute-pieces, fluted cuirass + abdomen lames, twin tasseled war-
# standards, split royal cape, Gothic Heater Shield, & fluted Executioner Greataxe!
# ==============================================================================
def build_crimson_executioner_v4(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_crimson_executioner"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.42, metallic=0.68)

    arm = create_armature(sc, "CrimsonExecutionerV5", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 0, 16.5)),
        ("torso", "pelvis", (0, 0, 21.0)),
        ("head", "torso", (0, 0, 35.5)),
        ("arm_r", "torso", (-10.2, 0, 33.0)),
        ("weapon_r", "arm_r", (-11.2, -5.5, 19.0)),
        ("arm_l", "torso", (10.2, 0, 33.0)),
        ("leg_r", "pelvis", (-4.2, 0, 16.5)),
        ("leg_l", "pelvis", (4.2, 0, 16.5)),
    ])
    uv_face, uv_blk, uv_gplt, uv_gld = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_broc, uv_chn, uv_bld, uv_oak = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_lth, uv_crm, uv_brz, uv_bon = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_blk, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"exe_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Pelvis, Gilded War-Belt, 3-Tier Articulated Gothic Tassets & Royal Heraldic Tabard
    add("pelvis", "waist", (-6.2, -4.0, 16.0), (6.2, 4.0, 21.5), uv_chn)
    add("pelvis", "belt", (-6.8, -4.6, 18.8), (6.8, 4.6, 21.8), uv_lth)
    add("pelvis", "belt_trim", (-7.1, -4.9, 19.8), (7.1, 4.9, 20.8), uv_gld)
    add("pelvis", "buckle", (-2.6, -5.6, 18.0), (2.6, -4.2, 22.8), uv_gld)
    add("pelvis", "buckle_core", (-1.2, -5.9, 19.2), (1.2, -5.0, 21.6), uv_crm)
    add("pelvis", "tabard_f_u", (-3.2, -5.2, 11.2), (3.2, -4.2, 19.2), uv_broc, rot=(-8, 0, 0), orig=(0, -4.7, 19.0))
    add("pelvis", "tabard_f_l", (-2.8, -5.8, 4.8), (2.8, -4.8, 11.8), uv_broc, rot=(-12, 0, 0), orig=(0, -5.3, 11.5))
    add("pelvis", "tabard_tassel", (-3.0, -6.0, 4.0), (3.0, -4.6, 5.2), uv_gld, rot=(-12, 0, 0), orig=(0, -5.3, 11.5))
    add("pelvis", "tabard_b", (-4.4, 4.2, 5.0), (4.4, 5.2, 19.5), uv_broc, rot=(10, 0, 0), orig=(0, 4.7, 19.0))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"tas1_{int(sgn)}", (5.2 * sgn - 2.0, -4.8, 14.4), (5.2 * sgn + 2.0, 4.8, 19.2), uv_gplt, rot=(0, 14 * sgn, 0), orig=(5.8 * sgn, 0, 19.0))
        add("pelvis", f"tas2_{int(sgn)}", (5.8 * sgn - 1.9, -4.4, 10.2), (5.8 * sgn + 1.9, 4.4, 15.0), uv_blk, rot=(0, 18 * sgn, 0), orig=(6.0 * sgn, 0, 14.8))
        add("pelvis", f"tas3_{int(sgn)}", (6.2 * sgn - 1.7, -3.8, 6.8), (6.2 * sgn + 1.7, 3.8, 10.8), uv_gplt, rot=(0, 22 * sgn, 0), orig=(6.2 * sgn, 0, 10.6))
        add("pelvis", f"tas_gld_{int(sgn)}", (5.6 * sgn - 2.2, -5.0, 14.2), (5.6 * sgn + 2.2, 5.0, 15.2), uv_gld, rot=(0, 14 * sgn, 0), orig=(5.8 * sgn, 0, 19.0))

    # Fluted Gothic Cuirass + Articulated Abdomen Lames + Haute-Piece Gorget + Royal Split Cape!
    add("torso", "cuirass", (-7.6, -4.8, 21.0), (7.6, 5.0, 35.5), uv_gplt)
    add("torso", "ab_lame1", (-6.8, -5.6, 21.4), (6.8, 4.4, 24.0), uv_blk)
    add("torso", "ab_lame2", (-7.2, -5.8, 24.2), (7.2, 4.6, 26.8), uv_gplt)
    add("torso", "chest_keel_l", (0.2, -6.4, 26.4), (7.6, -3.6, 34.8), uv_blk, rot=(-6, 0, 14), orig=(3.8, -4.9, 30.6))
    add("torso", "chest_keel_r", (-7.6, -6.4, 26.4), (-0.2, -3.6, 34.8), uv_blk, rot=(-6, 0, -14), orig=(-3.8, -4.9, 30.6))
    add("torso", "chest_ridge", (-0.8, -7.2, 26.8), (0.8, -5.4, 34.8), uv_gld)
    add("torso", "chest_crest", (-2.6, -7.0, 28.6), (2.6, -5.4, 33.4), uv_gld)
    add("torso", "chest_gem", (-1.1, -7.4, 29.8), (1.1, -6.4, 32.2), uv_crm)
    add("torso", "gorget_f", (-5.6, -6.0, 33.8), (5.6, -2.4, 37.2), uv_gld, rot=(-16, 0, 0), orig=(0, -4.1, 35.4))
    add("torso", "gorget_b", (-6.4, 2.2, 34.0), (6.4, 6.4, 39.2), uv_gplt, rot=(18, 0, 0), orig=(0, 4.2, 36.3))
    # Flowing 3-panel Split Royal Crimson Sovereign Cape with Gold Mantle Clasp & Chains!
    add("torso", "mantle_chain", (-8.8, -5.4, 33.2), (8.8, -4.4, 34.6), uv_gld)
    add("torso", "cape_top", (-8.8, 4.8, 24.0), (8.8, 6.2, 35.6), uv_broc, rot=(10, 0, 0), orig=(0, 5.5, 35.0))
    add("torso", "cape_mid_l", (0.6, 6.4, 13.5), (9.6, 7.6, 25.0), uv_broc, rot=(14, 0, 0), orig=(5.0, 7.0, 24.5))
    add("torso", "cape_mid_r", (-9.6, 6.4, 13.5), (-0.6, 7.6, 25.0), uv_broc, rot=(14, 0, 0), orig=(-5.0, 7.0, 24.5))
    add("torso", "cape_low_l", (1.0, 8.8, 3.6), (10.2, 9.8, 14.2), uv_crm, rot=(18, 0, 0), orig=(5.5, 9.3, 14.0))
    add("torso", "cape_low_r", (-10.2, 8.8, 3.6), (-1.0, 9.8, 14.2), uv_crm, rot=(18, 0, 0), orig=(-5.5, 9.3, 14.0))
    # Twin Ornate Back War-Standards with Crossbars, Spear-Finials & Hanging Gold Tassels!
    for sgn in (-1.0, 1.0):
        bx = 6.2 * sgn
        add("torso", f"bstd_pole_{int(sgn)}", (bx - 0.6, 5.4, 31.0), (bx + 0.6, 6.6, 52.5), uv_oak, rot=(10, 12 * sgn, 0), orig=(bx, 6.0, 34.0))
        add("torso", f"bstd_xbar_{int(sgn)}", (bx - 3.2, 5.4, 49.4), (bx + 3.2, 6.6, 50.6), uv_gld, rot=(10, 12 * sgn, 0), orig=(bx, 6.0, 34.0))
        add("torso", f"bstd_fin_{int(sgn)}", (bx - 1.0, 5.0, 51.8), (bx + 1.0, 7.0, 56.0), uv_gld, rot=(10, 12 * sgn, 0), orig=(bx, 6.0, 34.0))
        add("torso", f"bstd_flag_{int(sgn)}", (bx - 2.6, 5.8, 37.8), (bx + 2.6, 6.6, 49.8), uv_broc, rot=(10, 12 * sgn, 0), orig=(bx, 6.0, 34.0))
        add("torso", f"bstd_tas_{int(sgn)}", (bx - 2.8, 5.6, 36.6), (bx + 2.8, 6.8, 38.0), uv_gld, rot=(10, 12 * sgn, 0), orig=(bx, 6.0, 34.0))

    # 5-Prong Crowned Winged Gothic Great-Helm + Multi-Segment Serrated Horns + Layered Plume!
    add("head", "helm_core", (-4.6, -4.8, 35.8), (4.6, 4.8, 45.2), uv_blk, {"north": uv_face, "up": uv_gplt})
    add("head", "helm_visor", (-5.2, -5.8, 38.8), (5.2, -3.6, 43.2), uv_gplt, rot=(8, 0, 0), orig=(0, -4.6, 41.0))
    add("head", "helm_bevor", (-4.8, -5.8, 35.6), (4.8, -3.4, 38.8), uv_blk, rot=(-10, 0, 0), orig=(0, -4.6, 37.2))
    add("head", "helm_nasal", (-0.8, -6.2, 37.2), (0.8, -4.8, 44.2), uv_gld)
    add("head", "crown_band", (-5.2, -5.4, 43.4), (5.2, 5.4, 45.6), uv_gld)
    add("head", "crown_spk_c", (-1.0, -6.0, 45.2), (1.0, -4.2, 50.6), uv_gld)
    for sgn in (-1.0, 1.0):
        add("head", f"crown_spk_m_{int(sgn)}", (2.8 * sgn - 0.7, -5.8, 45.2), (2.8 * sgn + 0.7, -4.4, 49.0), uv_gld, rot=(0, 8 * sgn, 0), orig=(2.8 * sgn, -5.1, 45.4))
        add("head", f"cheek_plt_{int(sgn)}", (4.8 * sgn - 0.8, -5.2, 36.6), (4.8 * sgn + 0.8, 1.2, 43.4), uv_gplt, rot=(0, 10 * sgn, 0), orig=(4.8 * sgn, -2.0, 40.0))
        add("head", f"horn_b_{int(sgn)}", (4.4 * sgn - 1.2, -2.8, 43.4), (4.4 * sgn + 1.2, 0.4, 47.4), uv_gld, rot=(0, 32 * sgn, 0), orig=(4.4 * sgn, -1.2, 44.0))
        add("head", f"horn_ring_{int(sgn)}", (6.0 * sgn - 1.3, -2.4, 45.8), (6.0 * sgn + 1.3, 0.6, 47.4), uv_brz, rot=(0, 26 * sgn, 0), orig=(6.0 * sgn, -0.9, 46.5))
        add("head", f"horn_m_{int(sgn)}", (6.8 * sgn - 1.0, -1.8, 46.6), (6.8 * sgn + 1.0, 0.8, 51.8), uv_bld, rot=(-10, 22 * sgn, 0), orig=(6.8 * sgn, -0.5, 47.2))
        add("head", f"horn_t_{int(sgn)}", (8.0 * sgn - 0.7, -0.6, 50.8), (8.0 * sgn + 0.7, 1.2, 55.2), uv_gld, rot=(-16, 8 * sgn, 0), orig=(8.0 * sgn, 0.3, 51.2))
    add("head", "plume_base", (-1.4, -2.0, 45.0), (1.4, 4.6, 48.4), uv_gld)
    add("head", "plume_mid", (-1.8, 2.0, 43.2), (1.8, 9.8, 49.4), uv_crm, rot=(-24, 0, 0), orig=(0, 4.6, 47.0))
    add("head", "plume_low", (-1.4, 6.8, 37.4), (1.4, 12.2, 44.2), uv_crm, rot=(-42, 0, 0), orig=(0, 8.6, 43.8))

    # 3-Tiered Scalloped Gothic Spiked Pauldrons + Haute-Pieces + Articulated Gauntlets!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 10.6 * sgn
        add(bnm, f"haute_{bnm}", (ax - 3.6 * sgn - 1.0, -3.2, 35.6), (ax - 3.6 * sgn + 1.0, 3.2, 41.2), uv_gld, rot=(0, -10 * sgn, 0), orig=(ax - 3.6 * sgn, 0, 36.0))
        add(bnm, f"sh_t1_{bnm}", (ax - 3.8, -4.8, 29.2), (ax + 3.8, 4.8, 33.4), uv_blk, rot=(0, 14 * sgn, 0), orig=(ax, 0, 32.8))
        add(bnm, f"sh_t2_{bnm}", (ax - 3.6, -4.6, 32.4), (ax + 3.6, 4.6, 36.8), uv_gplt, rot=(0, 20 * sgn, 0), orig=(ax, 0, 35.0))
        add(bnm, f"sh_t3_{bnm}", (ax - 3.2, -4.0, 35.8), (ax + 3.2, 4.0, 39.8), uv_blk, {"up": uv_gld}, rot=(0, 28 * sgn, 0), orig=(ax, 0, 37.2))
        add(bnm, f"sh_spk1_{bnm}", (ax + 2.8 * sgn - 0.8, -1.4, 37.2), (ax + 2.8 * sgn + 0.8, 1.4, 44.0), uv_bld, rot=(0, 36 * sgn, 0), orig=(ax + 2.8 * sgn, 0, 37.8))
        add(bnm, f"sh_spk2_{bnm}", (ax + 1.0 * sgn - 0.8, -1.2, 38.6), (ax + 1.0 * sgn + 0.8, 1.2, 44.6), uv_gld, rot=(0, 16 * sgn, 0), orig=(ax + 1.0 * sgn, 0, 39.0))
        add(bnm, f"uarm_{bnm}", (ax - 2.6, -2.6, 24.4), (ax + 2.6, 2.6, 31.4), uv_chn)
        add(bnm, f"elbow_{bnm}", (ax - 3.2, -3.4, 22.8), (ax + 3.2, 3.4, 26.4), uv_gld)
        add(bnm, f"elbow_fin_{bnm}", (ax + 2.8 * sgn - 0.9, -2.6, 23.4), (ax + 2.8 * sgn + 0.9, 2.6, 26.8), uv_bld, rot=(0, 24 * sgn, 0), orig=(ax + 2.8 * sgn, 0, 25.0))
        add(bnm, f"vambrace_{bnm}", (ax - 3.0, -3.8, 16.2), (ax + 3.0, 2.8, 24.2), uv_gplt, rot=(14, 0, 0), orig=(ax, -0.5, 23.8))
        add(bnm, f"gaunt_{bnm}", (ax - 2.8, -5.8, 15.2), (ax + 2.8, -0.8, 19.6), uv_blk, rot=(14, 0, 0), orig=(ax, -3.3, 17.4))
        add(bnm, f"knuck_spk_{bnm}", (ax - 2.6, -6.6, 15.6), (ax + 2.6, -5.2, 17.4), uv_gld, rot=(14, 0, 0), orig=(ax, -3.3, 17.4))

    # Left Arm Layered Gothic Heater Shield with Beveled Gold Rim & Boss Spike!
    add("arm_l", "shd_body", (13.6, -5.4, 15.6), (15.4, 4.4, 30.2), uv_gplt, {"east": uv_broc}, rot=(10, 8, 0), orig=(14.4, -0.5, 23.0))
    add("arm_l", "shd_rim_t", (13.4, -5.8, 29.0), (15.8, 4.8, 30.8), uv_gld, rot=(10, 8, 0), orig=(14.4, -0.5, 23.0))
    add("arm_l", "shd_rim_b", (13.4, -3.4, 13.6), (15.8, 2.4, 16.2), uv_gld, rot=(10, 8, 0), orig=(14.4, -0.5, 23.0))
    add("arm_l", "shd_boss", (15.0, -2.4, 20.6), (16.8, 1.4, 25.2), uv_gld, rot=(10, 8, 0), orig=(15.4, -0.5, 23.0))
    add("arm_l", "shd_spike", (16.4, -1.2, 22.0), (18.4, 0.2, 23.8), uv_bld, rot=(10, 8, 0), orig=(15.4, -0.5, 23.0))

    # Colossal Fluted Sovereign Executioner's Greataxe in Right Hand!
    wx, wy, wz = -11.2, -5.5, 19.0
    add("weapon_r", "axe_shaft", (wx - 1.0, wy - 1.0, wz - 14.5), (wx + 1.0, wy + 1.0, wz + 31.0), uv_oak, rot=(18, 0, 0), orig=(wx, wy, wz))
    for gy in (-9.0, -3.0, 5.0, 12.0):
        add("weapon_r", f"grip_ring_{int(gy + 10)}", (wx - 1.3, wy - 1.3, wz + gy), (wx + 1.3, wy + 1.3, wz + gy + 1.6), uv_gld if gy > 0 else uv_lth, rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "axe_pommel", (wx - 2.0, wy - 2.0, wz - 17.8), (wx + 2.0, wy + 2.0, wz - 13.4), uv_gld, rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "axe_pom_spk", (wx - 0.9, wy - 0.9, wz - 20.6), (wx + 0.9, wy + 0.9, wz - 17.4), uv_bld, rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "axe_collar", (wx - 1.9, wy - 2.4, wz + 16.5), (wx + 1.9, wy + 2.4, wz + 29.0), uv_gld, rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "axe_spike", (wx - 1.0, wy - 1.6, wz + 28.5), (wx + 1.0, wy + 1.6, wz + 40.5), uv_bld, rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "blade_core", (wx - 1.0, wy - 10.2, wz + 16.2), (wx + 1.0, wy - 1.2, wz + 29.8), uv_blk, rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "blade_edge_u", (wx - 0.6, wy - 14.2, wz + 23.0), (wx + 0.6, wy - 7.5, wz + 33.4), uv_bld, rot=(28, 0, 0), orig=(wx, wy - 7.5, wz + 24.0))
    add("weapon_r", "blade_edge_m", (wx - 0.6, wy - 14.8, wz + 16.6), (wx + 0.6, wy - 8.5, wz + 27.0), uv_bld, rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "blade_edge_l", (wx - 0.6, wy - 13.6, wz + 10.6), (wx + 0.6, wy - 7.2, wz + 20.5), uv_bld, rot=(8, 0, 0), orig=(wx, wy - 7.2, wz + 19.0))
    add("weapon_r", "blade_trim_u", (wx - 1.3, wy - 8.2, wz + 25.0), (wx + 1.3, wy - 2.0, wz + 27.8), uv_gld, rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "blade_trim_l", (wx - 1.3, wy - 8.2, wz + 18.2), (wx + 1.3, wy - 2.0, wz + 21.0), uv_gld, rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "rear_beak", (wx - 0.8, wy + 1.2, wz + 20.5), (wx + 0.8, wy + 10.4, wz + 25.6), uv_bld, rot=(18, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "rear_collar", (wx - 1.3, wy + 1.2, wz + 19.6), (wx + 1.3, wy + 4.4, wz + 26.4), uv_gld, rot=(18, 0, 0), orig=(wx, wy, wz))

    # Articulated Cuisses, Flanged Knee Poleyns, Ribbed Greaves & Spurred Sabatons
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 4.2 * sgn
        add(bnm, f"thigh_{bnm}", (lx - 2.9, -3.2, 8.8), (lx + 2.9, 3.2, 17.2), uv_blk)
        add(bnm, f"knee_{bnm}", (lx - 3.4, -4.6, 7.6), (lx + 3.4, -1.6, 12.2), uv_gld, rot=(-12, 0, 0), orig=(lx, -3.0, 9.7))
        add(bnm, f"knee_wing_{bnm}", (lx + 2.8 * sgn - 0.9, -2.6, 8.2), (lx + 2.8 * sgn + 0.9, 1.4, 11.8), uv_gplt, rot=(0, 18 * sgn, 0), orig=(lx + 2.8 * sgn, -0.6, 10.0))
        add(bnm, f"greave_{bnm}", (lx - 3.1, -3.4, 2.2), (lx + 3.1, 3.4, 9.6), uv_gplt)
        add(bnm, f"greave_ridge_{bnm}", (lx - 0.8, -3.9, 2.6), (lx + 0.8, -3.0, 8.8), uv_gld)
        add(bnm, f"sabaton_{bnm}", (lx - 3.4, -5.8, 0.0), (lx + 3.4, 3.8, 3.0), uv_blk)
        add(bnm, f"sab_toe_{bnm}", (lx - 2.4, -6.8, 0.0), (lx + 2.4, -5.2, 2.0), uv_gld)
        add(bnm, f"heel_spur_{bnm}", (lx - 0.7, 3.4, 1.2), (lx + 0.7, 5.4, 2.4), uv_bld)

    anims = author_animations(arm, _std_humanoid_clips())
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Mini Boss", "archetype": "HUMANOID_MOB", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


# ==============================================================================
# #21 valthera_armored_warbear — V5 Mastercraft Ironclad Siege War-Bear
# ~130 sculpted elements: Articulated horned war-helm + hinged nasal guard,
# layered lamellar flank barding, iron chains, dorsal wooden-and-iron siege
# howdah with corner posts + twin tasseled war-banners, & gilded knee-cops!
# ==============================================================================
def build_armored_warbear_v4(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_armored_warbear"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.55, metallic=0.48)

    arm = create_armature(sc, "ArmoredWarBearV5", [
        ("root", None, (0, 0, 0)),
        ("body", "root", (0, 5.5, 16.0)),
        ("chest", "body", (0, -6.5, 18.5)),
        ("neck", "chest", (0, -13.5, 20.5)),
        ("head", "neck", (0, -18.5, 21.5)),
        ("jaw", "head", (0, -21.0, 17.5)),
        ("leg_fl", "chest", (7.4, -9.5, 14.5)),
        ("leg_fr", "chest", (-7.4, -9.5, 14.5)),
        ("leg_bl", "body", (6.8, 9.2, 14.5)),
        ("leg_br", "body", (-6.8, 9.2, 14.5)),
        ("tail_base", "body", (0, 14.8, 17.5)),
        ("tail_tip", "tail_base", (0, 17.4, 16.5)),
    ])
    uv_face, uv_fur, uv_dk, uv_tan = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_stl, uv_gplt, uv_broc, uv_gld = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_clw, uv_lth, uv_chn, uv_nos = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_fur, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"wbv5_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Colossal Hind Body + Royal Crimson Siege Caparison + Overlapping Lamellar Flank Barding
    add("body", "hind_core", (-7.4, -1.5, 11.8), (7.4, 14.5, 24.0), uv_fur, {"down": uv_tan}, rot=(-8, 0, 0), orig=(0, 6.5, 17.9))
    add("body", "belly_arm", (-5.8, -1.0, 9.8), (5.8, 12.2, 12.8), uv_lth, rot=(-6, 0, 0), orig=(0, 5.6, 11.2))
    add("body", "belly_strap1", (-7.8, 1.8, 10.6), (7.8, 3.6, 22.8), uv_lth, rot=(-8, 0, 0), orig=(0, 2.7, 16.7))
    add("body", "belly_strap2", (-7.8, 7.8, 10.6), (7.8, 9.6, 22.0), uv_lth, rot=(-8, 0, 0), orig=(0, 8.7, 16.3))
    add("body", "haunch_l", (5.4, 5.2, 10.8), (9.8, 15.2, 22.8), uv_fur, rot=(8, 0, 8), orig=(7.6, 10.2, 16.8))
    add("body", "haunch_r", (-9.8, 5.2, 10.8), (-5.4, 15.2, 22.8), uv_fur, rot=(8, 0, -8), orig=(-7.6, 10.2, 16.8))
    add("body", "caparison_top", (-8.4, 0.0, 21.8), (8.4, 12.6, 25.6), uv_broc, {"up": uv_gplt}, rot=(-8, 0, 0), orig=(0, 6.3, 23.6))
    add("body", "howdah_rear", (-7.4, 8.8, 24.4), (7.4, 11.8, 28.4), uv_gplt, {"up": uv_gld}, rot=(-12, 0, 0), orig=(0, 10.3, 26.4))
    for sgn in (-1.0, 1.0):
        add("body", f"cap_side_{int(sgn)}", (8.4 * sgn - 1.2, 0.4, 12.0), (8.4 * sgn + 1.2, 12.4, 23.2), uv_broc, rot=(-6, 14 * sgn, 0), orig=(8.4 * sgn, 6.3, 22.5))
        add("body", f"cap_fringe_{int(sgn)}", (9.2 * sgn - 1.0, 0.4, 11.0), (9.2 * sgn + 1.0, 12.4, 12.4), uv_gld, rot=(-6, 14 * sgn, 0), orig=(8.4 * sgn, 6.3, 22.5))
        add("body", f"lam_u_{int(sgn)}", (8.8 * sgn - 1.1, 1.6, 18.2), (8.8 * sgn + 1.1, 11.0, 22.6), uv_gplt, rot=(-6, 18 * sgn, 0), orig=(8.8 * sgn, 6.4, 21.8))
        add("body", f"lam_l_{int(sgn)}", (9.2 * sgn - 1.0, 2.2, 14.6), (9.2 * sgn + 1.0, 10.4, 18.6), uv_stl, rot=(-6, 20 * sgn, 0), orig=(9.2 * sgn, 6.4, 18.0))
        add("body", f"flank_chn_{int(sgn)}", (9.6 * sgn - 0.7, 0.2, 16.4), (9.6 * sgn + 0.7, 12.6, 18.0), uv_chn, rot=(-8, 12 * sgn, 0), orig=(9.6 * sgn, 6.4, 17.2))
        add("body", f"howdah_post_{int(sgn)}", (7.2 * sgn - 0.9, 9.6, 25.0), (7.2 * sgn + 0.9, 11.4, 30.8), uv_gld)
    add("body", "rump_barding", (-6.4, 12.8, 15.2), (6.4, 16.2, 22.6), uv_gplt, rot=(22, 0, 0), orig=(0, 14.4, 18.8))
    add("body", "rump_crest", (-2.2, 15.6, 17.4), (2.2, 17.0, 21.2), uv_gld, rot=(22, 0, 0), orig=(0, 14.4, 18.8))

    # Massive Siege-Armored Chest, Dorsal Battle-Howdah Frame & Twin Ornate Royal War-Standards!
    add("chest", "chest_bulk", (-9.0, -13.2, 10.8), (9.0, 0.4, 26.2), uv_fur, {"down": uv_tan}, rot=(8, 0, 0), orig=(0, -6.4, 18.5))
    add("chest", "chest_breastplate", (-7.8, -15.6, 12.0), (7.8, -10.8, 23.4), uv_gplt, rot=(22, 0, 0), orig=(0, -13.1, 17.7))
    add("chest", "chest_keel", (-1.2, -16.8, 13.0), (1.2, -14.4, 22.8), uv_gld, rot=(22, 0, 0), orig=(0, -14.9, 18.3))
    add("chest", "chest_crest", (-3.2, -16.6, 15.4), (3.2, -13.6, 21.4), uv_gld, rot=(22, 0, 0), orig=(0, -14.9, 18.3))
    add("chest", "chest_gem", (-1.4, -17.2, 16.8), (1.4, -15.8, 19.8), uv_broc, rot=(22, 0, 0), orig=(0, -14.9, 18.3))
    add("chest", "chest_chain", (-8.4, -15.0, 13.8), (8.4, -13.4, 15.6), uv_chn, rot=(22, 0, 0), orig=(0, -14.2, 14.7))
    add("chest", "sh_hump_barding", (-8.0, -12.0, 24.4), (8.0, -0.2, 30.0), uv_gplt, {"up": uv_gld}, rot=(-10, 0, 0), orig=(0, -6.1, 27.1))
    add("chest", "howdah_front", (-7.6, -9.8, 28.6), (7.6, -6.6, 32.8), uv_gplt, {"up": uv_gld}, rot=(-12, 0, 0), orig=(0, -8.2, 30.6))
    for i, y_pos in enumerate((-10.4, -5.8, -1.2, 3.8, 8.2)):
        add("chest" if i < 3 else "body", f"dorsal_spk_{i}", (-1.4, y_pos - 1.4, 27.8 - i * 1.0), (1.4, y_pos + 1.4, 35.0 - i * 1.1), uv_stl if i % 2 == 0 else uv_gld, rot=(-18, 0, 0), orig=(0, y_pos, 28.4 - i * 1.0))
    for sgn in (-1.0, 1.0):
        bx = 7.2 * sgn
        add("chest", f"sh_plt_u_{int(sgn)}", (8.8 * sgn - 2.4, -12.8, 17.6), (8.8 * sgn + 2.4, -1.8, 26.4), uv_gplt, rot=(6, 18 * sgn, 8 * sgn), orig=(8.8 * sgn, -7.3, 21.0))
        add("chest", f"sh_plt_m_{int(sgn)}", (9.6 * sgn - 1.8, -11.8, 13.0), (9.6 * sgn + 1.8, -2.8, 18.6), uv_stl, rot=(6, 22 * sgn, 0), orig=(9.6 * sgn, -7.3, 18.0))
        add("chest", f"sh_plt_l_{int(sgn)}", (10.0 * sgn - 1.4, -10.8, 9.6), (10.0 * sgn + 1.4, -3.6, 13.8), uv_broc, rot=(6, 26 * sgn, 0), orig=(10.0 * sgn, -7.3, 13.5))
        add("chest", f"sh_spk1_{int(sgn)}", (11.0 * sgn - 1.0, -9.6, 23.6), (11.0 * sgn + 1.0, -7.0, 30.8), uv_gld, rot=(0, 34 * sgn, 0), orig=(11.0 * sgn, -8.3, 24.0))
        add("chest", f"sh_spk2_{int(sgn)}", (10.6 * sgn - 0.9, -5.2, 23.2), (10.6 * sgn + 0.9, -2.8, 29.6), uv_stl, rot=(-10, 32 * sgn, 0), orig=(10.6 * sgn, -4.0, 23.6))
        # Twin Ornate Siege War-Banners with Crossbars, Spear Finials & Gold Fringe!
        add("chest", f"ban_pole_{int(sgn)}", (bx - 0.7, -3.4, 25.0), (bx + 0.7, -2.0, 45.2), uv_lth, rot=(-10, 14 * sgn, 0), orig=(bx, -2.7, 26.0))
        add("chest", f"ban_xbar_{int(sgn)}", (bx - 0.8, -3.4, 42.6), (bx + 0.8, 6.2, 43.8), uv_gld, rot=(-10, 14 * sgn, 0), orig=(bx, -2.7, 26.0))
        add("chest", f"ban_fin_{int(sgn)}", (bx - 1.1, -3.8, 44.4), (bx + 1.1, -1.6, 48.8), uv_gld, rot=(-10, 14 * sgn, 0), orig=(bx, -2.7, 26.0))
        add("chest", f"ban_cloth_{int(sgn)}", (bx - 0.6, -2.2, 31.2), (bx + 0.6, 5.6, 43.0), uv_broc, rot=(-10, 14 * sgn, 0), orig=(bx, -2.7, 26.0))
        add("chest", f"ban_tas_{int(sgn)}", (bx - 0.8, -2.4, 29.8), (bx + 0.8, 5.8, 31.4), uv_gld, rot=(-10, 14 * sgn, 0), orig=(bx, -2.7, 26.0))

    # Chained Neck Ruff + Articulated Horned Siege War-Helm + Snarling 6-Fang Jaw!
    add("neck", "neck_bulk", (-6.8, -17.8, 15.2), (6.8, -11.2, 26.4), uv_fur, rot=(18, 0, 0), orig=(0, -14.5, 20.8))
    add("neck", "collar_plt", (-7.6, -17.4, 14.2), (7.6, -13.4, 27.2), uv_chn, rot=(18, 0, 0), orig=(0, -15.4, 20.6))
    for sgn in (-1.0, 1.0):
        add("neck", f"neck_ruff_{int(sgn)}", (7.2 * sgn - 1.6, -16.8, 16.4), (7.2 * sgn + 1.6, -11.4, 24.6), uv_dk, rot=(12, 16 * sgn, 12 * sgn), orig=(7.2 * sgn, -14.1, 20.5))
    add("head", "skull", (-6.6, -24.4, 16.4), (6.6, -14.6, 27.6), uv_fur, {"north": uv_face, "up": uv_gplt}, rot=(8, 0, 0), orig=(0, -19.5, 22.0))
    add("head", "warhelm_brow", (-7.6, -25.8, 24.0), (7.6, -15.2, 29.0), uv_gplt, {"up": uv_gld}, rot=(12, 0, 0), orig=(0, -20.4, 26.4))
    add("head", "warhelm_crest", (-1.8, -26.6, 27.8), (1.8, -15.6, 33.6), uv_gld, rot=(10, 0, 0), orig=(0, -20.9, 28.5))
    add("head", "nasal_guard", (-1.6, -31.2, 22.4), (1.6, -24.4, 25.4), uv_gld, rot=(14, 0, 0), orig=(0, -27.8, 23.9))
    for sgn in (-1.0, 1.0):
        add("head", f"cheek_plt_{int(sgn)}", (6.8 * sgn - 1.6, -23.8, 15.8), (6.8 * sgn + 1.6, -15.8, 22.8), uv_gplt, rot=(-6, 16 * sgn, 14 * sgn), orig=(6.8 * sgn, -19.8, 19.2))
        add("head", f"ear_arm_{int(sgn)}", (5.4 * sgn - 1.2, -18.0, 26.4), (5.4 * sgn + 1.2, -15.4, 30.6), uv_stl, rot=(-12, 18 * sgn, 0), orig=(5.4 * sgn, -16.7, 27.0))
        add("head", f"helm_horn_b_{int(sgn)}", (6.4 * sgn - 1.4, -21.4, 26.6), (6.4 * sgn + 1.4, -18.2, 31.4), uv_gld, rot=(14, 34 * sgn, 0), orig=(6.4 * sgn, -19.8, 27.0))
        add("head", f"helm_horn_r_{int(sgn)}", (8.0 * sgn - 1.3, -22.8, 29.4), (8.0 * sgn + 1.3, -20.0, 31.2), uv_stl, rot=(20, 26 * sgn, 0), orig=(8.0 * sgn, -21.4, 30.2))
        add("head", f"helm_horn_t_{int(sgn)}", (9.2 * sgn - 1.0, -23.6, 30.4), (9.2 * sgn + 1.0, -21.0, 36.4), uv_clw, rot=(26, 18 * sgn, 0), orig=(9.2 * sgn, -22.3, 31.0))
    add("head", "snout_up", (-3.8, -30.8, 17.6), (3.8, -23.6, 23.4), uv_tan, {"up": uv_gplt}, rot=(10, 0, 0), orig=(0, -27.2, 20.5))
    add("head", "nose_tip", (-2.2, -32.2, 19.8), (2.2, -29.8, 23.0), uv_nos, rot=(10, 0, 0), orig=(0, -30.9, 21.4))
    for sgn in (-1.0, 1.0):
        add("head", f"fang_u1_{int(sgn)}", (2.4 * sgn - 0.55, -30.0, 15.2), (2.4 * sgn + 0.55, -28.6, 18.6), uv_clw)
        add("head", f"fang_u2_{int(sgn)}", (2.8 * sgn - 0.45, -27.4, 16.0), (2.8 * sgn + 0.45, -26.4, 18.2), uv_clw)
        add("jaw", f"fang_l1_{int(sgn)}", (2.0 * sgn - 0.5, -28.8, 15.8), (2.0 * sgn + 0.5, -27.6, 18.4), uv_clw, rot=(-16, 0, 0), orig=(2.0 * sgn, -28.2, 16.2))
    add("jaw", "jaw_low", (-3.4, -29.6, 13.8), (3.4, -22.4, 17.2), uv_tan, {"up": uv_nos}, rot=(-16, 0, 0), orig=(0, -23.0, 16.8))
    add("jaw", "chin_guard", (-3.0, -29.8, 12.8), (3.0, -24.2, 14.6), uv_stl, rot=(-16, 0, 0), orig=(0, -23.0, 16.8))

    # Massive Armored Siege Legs + Gilded Knee-Cops, Greaves & 12 Steel-Tipped War-Claws
    for side, sgn, bnm in (("l", 1.0, "leg_fl"), ("r", -1.0, "leg_fr")):
        cx = 7.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 3.0, -12.4, 6.8), (cx + 3.0, -6.8, 15.6), uv_fur, rot=(10, 0, 0), orig=(cx, -9.6, 14.5))
        add(bnm, f"knee_{bnm}", (cx - 3.6, -13.6, 8.2), (cx + 3.6, -9.2, 12.2), uv_gld, rot=(-8, 0, 0), orig=(cx, -11.4, 10.2))
        add(bnm, f"grv_{bnm}", (cx - 3.4, -12.8, 2.2), (cx + 3.4, -6.6, 10.2), uv_gplt, rot=(-4, 0, 0), orig=(cx, -9.7, 8.8))
        add(bnm, f"paw_{bnm}", (cx - 3.4, -14.4, 0.0), (cx + 3.4, -6.8, 3.6), uv_dk)
        for ci, dx in enumerate((-2.0, 0.0, 2.0)):
            add(bnm, f"clw{ci}_{bnm}", (cx + dx - 0.55, -16.8, 0.0), (cx + dx + 0.55, -14.0, 2.6), uv_clw)
    for side, sgn, bnm in (("l", 1.0, "leg_bl"), ("r", -1.0, "leg_br")):
        cx = 6.8 * sgn
        add(bnm, f"u_{bnm}", (cx - 3.0, 6.0, 6.8), (cx + 3.0, 12.2, 15.4), uv_fur, rot=(-14, 0, 0), orig=(cx, 9.1, 14.5))
        add(bnm, f"hock_{bnm}", (cx - 3.2, 11.0, 7.6), (cx + 3.2, 13.8, 11.4), uv_gld, rot=(14, 0, 0), orig=(cx, 12.4, 9.5))
        add(bnm, f"grv_{bnm}", (cx - 3.2, 6.8, 2.2), (cx + 3.2, 12.8, 9.8), uv_gplt, rot=(10, 0, 0), orig=(cx, 9.8, 8.2))
        add(bnm, f"paw_{bnm}", (cx - 3.2, 5.2, 0.0), (cx + 3.2, 12.8, 3.4), uv_dk)
        for ci, dx in enumerate((-1.8, 0.0, 1.8)):
            add(bnm, f"clw{ci}_{bnm}", (cx + dx - 0.5, 3.4, 0.0), (cx + dx + 0.5, 5.6, 2.4), uv_clw)
    add("tail_base", "tail_stub", (-2.2, 13.8, 15.2), (2.2, 18.4, 19.8), uv_dk, {"up": uv_gplt}, rot=(-28, 0, 0), orig=(0, 14.8, 17.5))

    anims = author_animations(arm, _std_quad_clips(stride=20))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Mini Boss", "archetype": "QUADRUPED_BEAST", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


# ==============================================================================
# #22 valthera_gilded_warhound — V5 Mastercraft Blighted Maw Alpha (Dire War-Mastiff)
# ~130 sculpted elements: Swept winged war-muzzle crown, 8-spike iron collar +
# heavy swinging chain, layered dire-wolf mane tufts, 6 progressive dorsal
# blade-fins, overlapping gothic flank plates + fringed royal saddlecloth,
# spurred leg greaves, & double-edged gilded tail-halberd!
# ==============================================================================
def build_gilded_warhound_v4(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_gilded_warhound"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.58)

    arm = create_armature(sc, "GildedWarhoundV5", [
        ("root", None, (0, 0, 0)),
        ("body", "root", (0, 5.5, 16.5)),
        ("chest", "body", (0, -6.5, 18.5)),
        ("neck", "chest", (0, -13.0, 21.0)),
        ("head", "neck", (0, -18.5, 22.8)),
        ("jaw", "head", (0, -21.0, 18.8)),
        ("leg_fl", "chest", (6.2, -9.2, 15.0)),
        ("leg_fr", "chest", (-6.2, -9.2, 15.0)),
        ("leg_bl", "body", (5.8, 9.5, 15.0)),
        ("leg_br", "body", (-5.8, 9.5, 15.0)),
        ("tail_base", "body", (0, 14.8, 18.8)),
        ("tail_tip", "tail_base", (0, 21.0, 21.5)),
    ])
    uv_face, uv_fur, uv_ruff, uv_dk = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_stl, uv_gplt, uv_broc, uv_gld = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_clw, uv_lth, uv_chn, uv_tng = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_fur, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"whv5_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Lean Muscular Dire-Hound Hindquarters + Fringed Royal Saddlecloth + Layered Hip Barding
    add("body", "hind_core", (-5.8, -1.0, 12.8), (5.8, 14.4, 22.8), uv_fur, {"down": uv_dk}, rot=(-10, 0, 0), orig=(0, 6.7, 17.8))
    add("body", "saddle_cloth", (-6.8, 0.0, 19.6), (6.8, 12.4, 24.2), uv_broc, {"up": uv_gplt}, rot=(-10, 0, 0), orig=(0, 6.2, 21.8))
    add("body", "saddle_cantle", (-5.8, 9.8, 22.4), (5.8, 12.6, 26.2), uv_gld, rot=(-16, 0, 0), orig=(0, 11.2, 24.0))
    add("body", "belly_girth", (-6.4, 2.2, 11.8), (6.4, 4.4, 21.6), uv_lth, rot=(-10, 0, 0), orig=(0, 3.3, 16.7))
    for sgn in (-1.0, 1.0):
        add("body", f"haunch_{int(sgn)}", (5.2 * sgn - 1.8, 5.2, 11.4), (5.2 * sgn + 1.8, 14.8, 21.8), uv_fur, rot=(10, 0, 8 * sgn), orig=(5.2 * sgn, 10.0, 16.6))
        add("body", f"hip_cap_{int(sgn)}", (6.6 * sgn - 1.0, 0.4, 12.4), (6.6 * sgn + 1.0, 12.0, 21.2), uv_broc, rot=(-8, 14 * sgn, 0), orig=(6.6 * sgn, 6.2, 20.6))
        add("body", f"hip_fringe_{int(sgn)}", (7.2 * sgn - 0.9, 0.4, 11.4), (7.2 * sgn + 0.9, 12.0, 12.8), uv_gld, rot=(-8, 14 * sgn, 0), orig=(6.6 * sgn, 6.2, 20.6))
        add("body", f"hip_plt1_{int(sgn)}", (7.0 * sgn - 1.0, 1.8, 17.4), (7.0 * sgn + 1.0, 11.0, 21.6), uv_gplt, rot=(-8, 18 * sgn, 0), orig=(7.0 * sgn, 6.5, 20.8))
        add("body", f"hip_plt2_{int(sgn)}", (7.4 * sgn - 0.9, 2.8, 14.2), (7.4 * sgn + 0.9, 10.4, 17.8), uv_stl, rot=(-8, 22 * sgn, 0), orig=(7.4 * sgn, 6.6, 17.2))
        add("body", f"hip_spk_{int(sgn)}", (7.8 * sgn - 0.8, 6.6, 20.4), (7.8 * sgn + 0.8, 9.6, 25.4), uv_gld, rot=(-20, 28 * sgn, 0), orig=(7.8 * sgn, 8.1, 21.0))

    # Broad Armored Dire-Chest, Layered Silver Ruff, Gilded Shoulder Barding & 6 Progressive Spine Blade-Fins!
    add("chest", "chest_core", (-7.6, -12.6, 11.8), (7.6, 0.6, 25.4), uv_fur, {"down": uv_dk}, rot=(10, 0, 0), orig=(0, -6.0, 18.6))
    add("chest", "chest_ruff", (-7.0, -15.4, 12.8), (7.0, -10.4, 23.0), uv_ruff, rot=(24, 0, 0), orig=(0, -12.8, 17.9))
    add("chest", "chest_plate", (-6.0, -16.0, 13.8), (6.0, -12.0, 22.4), uv_gplt, rot=(24, 0, 0), orig=(0, -13.9, 18.1))
    add("chest", "chest_keel", (-1.0, -16.8, 14.2), (1.0, -14.8, 22.0), uv_gld, rot=(24, 0, 0), orig=(0, -15.3, 18.4))
    add("chest", "chest_emblem", (-2.6, -16.6, 16.0), (2.6, -14.2, 20.8), uv_gld, rot=(24, 0, 0), orig=(0, -15.3, 18.4))
    add("chest", "back_barding", (-7.2, -11.6, 23.6), (7.2, -0.2, 27.8), uv_gplt, {"up": uv_gld}, rot=(-12, 0, 0), orig=(0, -5.8, 25.6))
    for i, y_pos in enumerate((-10.8, -6.8, -2.8, 1.2, 5.2, 9.2)):
        add("chest" if i < 3 else "body", f"spine_fin_{i}", (-1.1, y_pos - 1.5, 26.2 - i * 0.9), (1.1, y_pos + 1.7, 34.0 - i * 1.1), uv_stl if i % 2 == 0 else uv_gld, rot=(-24, 0, 0), orig=(0, y_pos, 26.8 - i * 0.9))
    for sgn in (-1.0, 1.0):
        add("chest", f"sh_barding_u_{int(sgn)}", (7.6 * sgn - 1.9, -12.4, 17.2), (7.6 * sgn + 1.9, -2.0, 25.4), uv_gplt, rot=(8, 18 * sgn, 8 * sgn), orig=(7.6 * sgn, -7.2, 20.2))
        add("chest", f"sh_barding_m_{int(sgn)}", (8.2 * sgn - 1.4, -11.4, 13.4), (8.2 * sgn + 1.4, -3.0, 18.0), uv_stl, rot=(8, 22 * sgn, 0), orig=(8.2 * sgn, -7.2, 17.5))
        add("chest", f"sh_skirt_{int(sgn)}", (8.6 * sgn - 1.2, -10.8, 10.2), (8.6 * sgn + 1.2, -3.6, 14.2), uv_broc, rot=(8, 26 * sgn, 0), orig=(8.6 * sgn, -7.2, 13.8))
        add("chest", f"sh_wing1_{int(sgn)}", (9.2 * sgn - 1.0, -10.0, 23.0), (9.2 * sgn + 1.0, -5.6, 30.6), uv_gld, rot=(-16, 30 * sgn, 0), orig=(9.2 * sgn, -7.8, 23.4))
        add("chest", f"sh_wing2_{int(sgn)}", (8.8 * sgn - 0.9, -5.6, 22.4), (8.8 * sgn + 0.9, -2.2, 28.8), uv_stl, rot=(-22, 28 * sgn, 0), orig=(8.8 * sgn, -3.9, 22.8))

    # Massive 8-Spike Iron Collar + Heavy Hanging Chain + Crowned Winged War-Muzzle Dire Head!
    add("neck", "neck_core", (-5.6, -17.4, 16.4), (5.6, -10.8, 25.8), uv_ruff, rot=(22, 0, 0), orig=(0, -14.1, 21.1))
    add("neck", "spiked_collar", (-6.8, -17.0, 15.2), (6.8, -13.2, 27.0), uv_gplt, rot=(22, 0, 0), orig=(0, -15.0, 21.1))
    add("neck", "collar_ring", (-1.8, -18.2, 14.4), (1.8, -16.0, 17.2), uv_gld, rot=(18, 0, 0), orig=(0, -17.1, 15.8))
    add("neck", "chain_u", (-2.6, -18.4, 11.4), (2.6, -16.4, 15.6), uv_chn, rot=(14, 0, 0), orig=(0, -17.4, 15.2))
    add("neck", "chain_l", (-1.8, -18.8, 8.2), (1.8, -17.0, 12.2), uv_chn, rot=(8, 0, 0), orig=(0, -17.9, 11.8))
    for sgn in (-1.0, 1.0):
        add("neck", f"mane_tuft_{int(sgn)}", (6.2 * sgn - 1.5, -14.4, 18.2), (6.2 * sgn + 1.5, -9.8, 25.2), uv_ruff, rot=(-16, 18 * sgn, 10 * sgn), orig=(6.2 * sgn, -12.1, 21.7))
        add("neck", f"col_spk_u_{int(sgn)}", (5.8 * sgn - 0.9, -16.0, 24.4), (5.8 * sgn + 0.9, -14.0, 30.6), uv_gld, rot=(10, 28 * sgn, 0), orig=(5.8 * sgn, -15.0, 24.8))
        add("neck", f"col_spk_s_{int(sgn)}", (7.0 * sgn - 1.0, -16.2, 19.2), (7.0 * sgn + 1.0, -14.2, 23.8), uv_stl, rot=(0, 62 * sgn, 0), orig=(7.0 * sgn, -15.2, 21.0))
        add("neck", f"col_spk_l_{int(sgn)}", (5.6 * sgn - 0.8, -16.8, 14.6), (5.6 * sgn + 0.8, -14.8, 18.2), uv_gld, rot=(-12, 46 * sgn, 0), orig=(5.6 * sgn, -15.8, 16.4))

    add("head", "skull", (-5.4, -24.4, 18.0), (5.4, -15.0, 27.4), uv_fur, {"north": uv_face, "up": uv_gplt}, rot=(10, 0, 0), orig=(0, -19.7, 22.7))
    add("head", "brow_crown", (-6.4, -25.8, 24.6), (6.4, -15.6, 28.8), uv_gplt, {"up": uv_gld}, rot=(14, 0, 0), orig=(0, -20.6, 26.6))
    add("head", "crown_fin", (-1.4, -26.4, 27.6), (1.4, -16.4, 33.6), uv_gld, rot=(12, 0, 0), orig=(0, -21.2, 28.4))
    for sgn in (-1.0, 1.0):
        add("head", f"brow_wing_{int(sgn)}", (5.6 * sgn - 1.0, -24.8, 25.8), (5.6 * sgn + 1.0, -17.6, 30.6), uv_gld, rot=(-10, 28 * sgn, 0), orig=(5.6 * sgn, -21.2, 26.4))
        add("head", f"cheek_guard_{int(sgn)}", (5.8 * sgn - 1.4, -23.8, 17.4), (5.8 * sgn + 1.4, -16.4, 23.4), uv_gplt, rot=(-8, 16 * sgn, 14 * sgn), orig=(5.8 * sgn, -20.1, 20.4))
        add("head", f"ear_arm_{int(sgn)}", (4.4 * sgn - 1.2, -18.8, 26.6), (4.4 * sgn + 1.2, -16.0, 33.8), uv_gplt, rot=(-16, 20 * sgn, 0), orig=(4.4 * sgn, -17.4, 27.2))
        add("head", f"ear_tip_{int(sgn)}", (5.0 * sgn - 0.8, -17.6, 32.8), (5.0 * sgn + 0.8, -15.6, 36.2), uv_gld, rot=(-18, 20 * sgn, 0), orig=(5.0 * sgn, -16.6, 33.2))
    # Armored War-Muzzle & Snarling 6-Fang Razor Jaw
    add("head", "snout_up", (-3.4, -32.2, 19.6), (3.4, -23.8, 24.4), uv_gplt, {"up": uv_gld}, rot=(10, 0, 0), orig=(0, -28.0, 22.0))
    add("head", "muzzle_band", (-3.8, -29.6, 19.2), (3.8, -27.2, 25.0), uv_gld, rot=(10, 0, 0), orig=(0, -28.4, 22.1))
    add("head", "nose_tip", (-2.0, -33.6, 21.4), (2.0, -31.2, 24.0), uv_dk, rot=(10, 0, 0), orig=(0, -32.3, 22.7))
    for sgn in (-1.0, 1.0):
        add("head", f"fang_u1_{int(sgn)}", (2.2 * sgn - 0.55, -31.6, 16.4), (2.2 * sgn + 0.55, -30.2, 20.2), uv_clw)
        add("head", f"fang_u2_{int(sgn)}", (2.6 * sgn - 0.45, -28.6, 17.4), (2.6 * sgn + 0.45, -27.4, 19.8), uv_clw)
        add("jaw", f"fang_l1_{int(sgn)}", (1.9 * sgn - 0.5, -30.4, 17.2), (1.9 * sgn + 0.5, -29.2, 20.0), uv_clw, rot=(-18, 0, 0), orig=(1.9 * sgn, -29.7, 17.6))
    add("jaw", "jaw_low", (-3.0, -31.2, 15.2), (3.0, -22.6, 18.4), uv_dk, {"up": uv_tng}, rot=(-18, 0, 0), orig=(0, -23.2, 18.0))
    add("jaw", "jaw_plate", (-2.8, -31.0, 14.2), (2.8, -24.8, 15.8), uv_stl, rot=(-18, 0, 0), orig=(0, -23.2, 18.0))
    add("jaw", "tongue", (-1.6, -29.8, 16.8), (1.6, -24.0, 18.2), uv_tng, rot=(-14, 0, 0), orig=(0, -26.9, 17.5))

    # Armored Dire Legs + Spurred Knee/Hock Guards + Gilded Greaves + 12 Razor Claws
    for side, sgn, bnm in (("l", 1.0, "leg_fl"), ("r", -1.0, "leg_fr")):
        cx = 6.2 * sgn
        add(bnm, f"u_{bnm}", (cx - 2.4, -11.6, 7.6), (cx + 2.4, -6.8, 16.0), uv_fur, rot=(12, 0, 0), orig=(cx, -9.2, 15.0))
        add(bnm, f"knee_{bnm}", (cx - 2.9, -12.6, 8.8), (cx + 2.9, -8.8, 12.4), uv_gld, rot=(-8, 0, 0), orig=(cx, -10.7, 10.6))
        add(bnm, f"grv_{bnm}", (cx - 2.7, -12.0, 2.2), (cx + 2.7, -6.6, 10.6), uv_gplt, rot=(-6, 0, 0), orig=(cx, -9.3, 9.0))
        add(bnm, f"paw_{bnm}", (cx - 2.8, -13.8, 0.0), (cx + 2.8, -6.8, 3.4), uv_dk)
        for ci, dx in enumerate((-1.5, 0.0, 1.5)):
            add(bnm, f"clw{ci}_{bnm}", (cx + dx - 0.45, -16.0, 0.0), (cx + dx + 0.45, -13.4, 2.4), uv_clw)
    for side, sgn, bnm in (("l", 1.0, "leg_bl"), ("r", -1.0, "leg_br")):
        cx = 5.8 * sgn
        add(bnm, f"u_{bnm}", (cx - 2.4, 6.8, 7.4), (cx + 2.4, 12.2, 15.8), uv_fur, rot=(-16, 0, 0), orig=(cx, 9.5, 15.0))
        add(bnm, f"hock_{bnm}", (cx - 2.7, 11.4, 8.0), (cx + 2.7, 14.0, 11.6), uv_gld, rot=(16, 0, 0), orig=(cx, 12.7, 9.8))
        add(bnm, f"grv_{bnm}", (cx - 2.6, 7.6, 2.2), (cx + 2.6, 12.8, 10.2), uv_gplt, rot=(12, 0, 0), orig=(cx, 10.2, 8.6))
        add(bnm, f"paw_{bnm}", (cx - 2.7, 5.8, 0.0), (cx + 2.7, 12.8, 3.2), uv_dk)
        for ci, dx in enumerate((-1.4, 0.0, 1.4)):
            add(bnm, f"clw{ci}_{bnm}", (cx + dx - 0.45, 4.0, 0.0), (cx + dx + 0.45, 6.2, 2.2), uv_clw)

    # 3-Segment Armored War-Tail with Double-Edged Gilded Tail-Halberd Finial!
    add("tail_base", "tail_b", (-2.0, 13.8, 17.0), (2.0, 21.8, 20.8), uv_fur, {"up": uv_gplt}, rot=(24, 0, 0), orig=(0, 14.8, 18.8))
    add("tail_base", "tail_ring", (-2.3, 18.2, 18.4), (2.3, 20.4, 21.4), uv_gld, rot=(24, 0, 0), orig=(0, 14.8, 18.8))
    add("tail_tip", "tail_t", (-1.8, 20.6, 19.8), (1.8, 28.6, 23.6), uv_broc, rot=(34, 0, 0), orig=(0, 21.0, 21.5))
    add("tail_tip", "tail_blade_u", (-0.8, 26.8, 23.0), (0.8, 34.4, 28.6), uv_gld, rot=(38, 0, 0), orig=(0, 27.2, 24.4))
    add("tail_tip", "tail_blade_l", (-0.7, 27.6, 20.2), (0.7, 33.0, 24.4), uv_stl, rot=(34, 0, 0), orig=(0, 27.2, 24.4))

    anims = author_animations(arm, _std_quad_clips(stride=20))
    metrics = render_4_views(sc, setup_studio(sc), p, MOB_ROOT / "renders" / cid, cid)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOB_ROOT / "blender" / f"{cid}.blend"))
    bb_doc = export_angled_bbmodel(arm, MOB_ROOT / "bbmodel" / f"{cid}.bbmodel", tex, cid)
    return {"mob_id": cid, "tier": "Mini Boss", "archetype": "QUADRUPED_BEAST", "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims, **metrics}


def main() -> None:
    builders = [
        build_wardstone_colossus_v4,
        build_crimson_executioner_v4,
        build_armored_warbear_v4,
        build_gilded_warhound_v4,
    ]
    manifest = []
    for bfn in builders:
        sc = clear_scene()
        info = bfn(sc)
        manifest.append(info)
        print(f"BUILT_V5_MINIBOSS {info['mob_id']}: cuboids={info['cuboids']} bones={info['bones']}", flush=True)
    (MOB_ROOT / "manifests" / "world_01_miniboss_v4_manifest.json").write_text(json.dumps({"v5_mastercraft_minibosses": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
