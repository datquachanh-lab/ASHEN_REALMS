"""
ASHEN REALMS: THE ETERNAL TOWER - World 05 (NOCTHARIS — Gothic Dark Fantasy)
Builds ALL 5 V10 ULTRA-DETAIL BOSSES (#19-#23) in Blender 5.3.1:
  #19 noctharis_dullahan_rider   (V10 Mini Boss · ~5.5 blk · Mounted Headless Dullahan w/ Flaming Skull in Hand & Lance!)
  #20 noctharis_arch_lich        (V10 Mini Boss · ~5.8 blk · Shattered Arch-Lich w/ 8-Spire Iron Halo & 6 Phylacteries!)
  #21 noctharis_bone_hydra       (V10 Mini Boss · ~5.6 blk · Three-Headed Skeletal Ossuary Hydra erupting from Crypt!)
  #22 noctharis_cathedral_reaper (V10 Mini Boss · ~5.8 blk · Winged Bell-Tower Grim-Reaper w/ Colossal Soul-Scythe!)
  #23 noctharis_veiled_prophet   (V10 WORLD GUARDIAN · 12.0+ BLK TALL · LIVING GOTHIC CATHEDRAL-ORGAN SOUL-SOVEREIGN!!)
"""
from __future__ import annotations

import json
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
from build_noctharis_normal_v10 import _fin, _u  # noqa: E402


def _scaled_arm(sc, name, bones, s: float):
    return create_armature(sc, name, [(bn, par, (pos[0] * s, pos[1] * s, pos[2] * s)) for bn, par, pos in bones])


def _scaled_adder(sc, arm, mat, pfx, s: float):
    p: list[bpy.types.Object] = []
    def add(b, nm, fp, tp, duv, fuv=None, rot=(0, 0, 0), orig=None):
        sfp = (fp[0] * s, fp[1] * s, fp[2] * s)
        stp = (tp[0] * s, tp[1] * s, tp[2] * s)
        sorig = (orig[0] * s, orig[1] * s, orig[2] * s) if orig is not None else None
        p.append(add_angled_cuboid(sc, arm, b, f"{pfx}_{nm}", sfp, stp, mat, duv, fuv, rot_deg=rot, origin_px=sorig))
    return p, add


# ==============================================================================
# #19 Vaelor, The Headless Dullahan (V10 Mini Boss · ~5.5 blocks · Mounted Cavalry Boss!)
# ==============================================================================
def build_19_dullahan_rider(sc):
    cid = "noctharis_dullahan_rider"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.60)
    u = _u()
    S = 1.45
    arm = _scaled_arm(sc, "DullahanRiderV10", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 20.0)), ("chest", "body", (0, -7.0, 22.0)),
        ("neck", "chest", (0, -14.0, 28.0)), ("head", "neck", (0, -18.5, 36.0)), ("jaw", "head", (0, -23.0, 32.0)),
        ("leg_fl", "chest", (6.4, -10.5, 19.0)), ("leg_fr", "chest", (-6.4, -10.5, 19.0)),
        ("leg_bl", "body", (6.4, 10.5, 19.0)), ("leg_br", "body", (-6.4, 10.5, 19.0)),
        ("tail_base", "body", (0, 16.5, 22.0)), ("tail_tip", "tail_base", (0, 24.0, 12.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "dr10", S)

    # 1. ARMORED NIGHTMARE STEED LOWER HALF (Gothic Barding + Flaming Cyan Mane + Skull Chanfron!)
    add("body", "h_bd", (-7.0, -2.5, 14.6), (7.0, 16.6, 26.6), u["p1"], {"up": u["broc"]})
    add("chest", "h_ch", (-8.0, -15.4, 15.0), (8.0, -1.0, 28.2), u["p1"], {"north": u["met"]})
    add("chest", "h_brd", (-8.6, -16.6, 15.4), (8.6, -9.2, 26.2), u["met"], {"north": u["cry"]})
    for sgn in (-1.0, 1.0):
        add("body", f"h_cp_{int(sgn)}", (7.6 * sgn - 1.2, -3.0, 10.0), (7.6 * sgn + 1.2, 16.0, 25.2), u["broc"])
    add("neck", "h_nk", (-4.2, -18.6, 22.0), (4.2, -10.4, 37.0), u["p1"], rot=(24, 0, 0), orig=(0, -14.5, 29.5))
    for mi, mz in enumerate((25.0, 29.5, 34.0, 38.5)):
        add("neck", f"h_mn_{mi}", (-1.5, -12.4 - mi * 1.5, mz), (1.5, -6.8 - mi * 1.5, mz + 5.2), u["cry"] if mi % 2 == 0 else u["cap"], rot=(-28, 0, 0), orig=(0, -10.0 - mi * 1.5, mz + 1.0))
    add("head", "h_sk", (-4.2, -26.8, 32.8), (4.2, -16.0, 40.4), u["ant"], {"north": u["face"], "up": u["met"]}, rot=(18, 0, 0), orig=(0, -19.0, 36.6))
    add("head", "h_sn", (-2.8, -32.6, 31.0), (2.8, -26.0, 37.0), u["met"], rot=(20, 0, 0), orig=(0, -19.0, 36.6))
    add("head", "h_hr", (-1.1, -28.0, 39.8), (1.1, -24.0, 48.0), u["gld"], rot=(22, 0, 0), orig=(0, -26.0, 40.2))
    for sgn, bnm, fy in ((1, "leg_fl", -10.5), (-1, "leg_fr", -10.5), (1, "leg_bl", 10.5), (-1, "leg_br", 10.5)):
        cx = 6.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 2.3, fy - 2.5, 9.6), (cx + 2.3, fy + 2.5, 19.6), u["p1"], rot=(-12 if fy > 0 else 8, 0, 0), orig=(cx, fy, 18.6))
        add(bnm, f"l_{bnm}", (cx - 1.8, fy - 1.9, 2.6), (cx + 1.8, fy + 1.9, 10.6), u["ant"])
        add(bnm, f"hv_{bnm}", (cx - 2.3, fy - 2.8, 0.0), (cx + 2.3, fy + 2.4, 3.6), u["cry"])
    add("tail_base", "tl1", (-2.2, 16.0, 13.6), (2.2, 21.6, 24.4), u["cry"], rot=(-22, 0, 0), orig=(0, 16.6, 23.4))
    add("tail_tip", "tl2", (-2.8, 19.2, 6.4), (2.8, 25.4, 16.4), u["cap"], rot=(-14, 0, 0), orig=(0, 21.0, 14.6))

    # 2. HEADLESS DULLAHAN KNIGHT ASTRIDE THE STEED (Flaming Soul-Neck + Holding Own Skull in Left Hand + Colossal Lance!)
    add("body", "r_tr", (-6.2, -3.6, 26.4), (6.2, 4.4, 43.4), u["p1"], {"north": u["gld"]})
    add("body", "r_cp", (-7.6, 4.6, 15.0), (7.6, 6.2, 43.2), u["broc"], rot=(18, 0, 0), orig=(0, 5.2, 42.6))
    # Flaming Cyan Soul-Vortex where the Knight's Head should be!
    add("body", "nk_fl1", (-2.6, -2.6, 43.0), (2.6, 2.6, 49.4), u["cry"], rot=(0, 0, 45), orig=(0, 0, 46.2))
    add("body", "nk_fl2", (-1.6, -1.6, 48.0), (1.6, 1.6, 54.4), u["cap"], rot=(0, 0, 45), orig=(0, 0, 51.2))
    for sgn in (-1.0, 1.0):
        ax = 8.4 * sgn
        add("body", f"r_sh_{int(sgn)}", (ax - 3.2, -3.8, 38.4), (ax + 3.2, 4.2, 44.6), u["met"], rot=(0, 18 * sgn, 0), orig=(ax, 0.2, 41.4))
        add("body", f"r_shs_{int(sgn)}", (ax + 2.2 * sgn - 0.9, -1.2, 43.6), (ax + 2.2 * sgn + 0.9, 1.8, 51.2), u["gld"], rot=(0, 32 * sgn, 0), orig=(ax + 2.2 * sgn, 0.2, 44.0))
        add("body", f"r_ar_{int(sgn)}", (ax - 2.0, -7.8, 30.0), (ax + 2.0, 1.8, 39.6), u["p1"], rot=(24, 0, 0), orig=(ax, 0, 39.0))
    # Left Hand holds the Dullahan's OWN BLAZING SEVERED SKULL HEAD!
    add("body", "d_sk", (7.4, -12.8, 33.4), (13.8, -6.2, 40.6), u["ant"], {"north": u["face"]})
    add("body", "d_fl", (8.8, -11.4, 40.0), (12.4, -7.6, 45.6), u["cry"], rot=(0, 0, 45), orig=(10.6, -9.5, 42.8))
    # Right Hand wields a COLOSSAL 54px GOTHIC BONE-AND-IRON JOUSTING LANCE!
    add("body", "ln_g", (-12.4, -12.6, 27.6), (-7.0, -7.2, 33.0), u["gld"], rot=(0, 0, 45), orig=(-9.7, -9.9, 30.3))
    add("body", "ln_s", (-11.0, -48.0, 29.0), (-8.4, 8.0, 31.6), u["met"])
    add("body", "ln_t", (-10.6, -58.0, 29.4), (-8.8, -47.0, 31.2), u["cry"])
    return _fin(sc, cid, "Mini Boss", "QUADRUPED_BEAST", arm, p, tex)


# ==============================================================================
# #20 Malakor, The Shattered Arch-Lich (V10 Mini Boss · ~5.8 blocks · Floating Phylactery Sovereign!)
# ==============================================================================
def build_20_arch_lich(sc):
    cid = "noctharis_arch_lich"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.44)
    u = _u()
    S = 1.48
    arm = _scaled_arm(sc, "ArchLichV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 18.0)), ("torso", "pelvis", (0, 0, 27.0)),
        ("head", "torso", (0, 0, 42.0)), ("arm_r", "torso", (-11.0, 0, 38.0)),
        ("weapon_r", "arm_r", (-13.0, -6.0, 26.0)), ("arm_l", "torso", (11.0, 0, 38.0)),
        ("leg_r", "pelvis", (-4.0, 0, 10.0)), ("leg_l", "pelvis", (4.0, 0, 10.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "al10", S)

    # Hovering Tapered Spectral Robe-Ribbons (floating 5px off ground!)
    for gi, ang in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        r = math.radians(ang)
        gx, gy = math.cos(r) * 6.0, math.sin(r) * 5.0
        add("pelvis", f"rb_{gi}", (gx - 2.2, gy - 1.8, 5.2 + (gi % 2) * 2.4), (gx + 2.2, gy + 1.8, 25.0), u["p1"] if gi % 2 == 0 else u["broc"], rot=(12 * math.sin(r), -12 * math.cos(r), 0), orig=(gx, gy, 24.4))
    add("pelvis", "s_col", (-3.4, -3.4, 12.0), (3.4, 3.4, 26.0), u["cry"])
    # Exposed Skeletal Ribcage Torso housing a Floating Cyan Phylactery Heart!
    add("torso", "spn", (-2.2, -2.0, 23.0), (2.2, 2.4, 41.6), u["ant"])
    add("torso", "phy", (-3.8, -4.4, 28.0), (3.8, 1.8, 36.8), u["cry"], rot=(0, 0, 45), orig=(0, -1.2, 32.4))
    for ri, rz in enumerate((26.6, 30.6, 34.6, 38.6)):
        for sgn in (-1.0, 1.0):
            add("torso", f"rib_{ri}_{int(sgn)}", (2.4 * sgn, -5.0, rz), (7.8 * sgn, 2.6, rz + 1.6), u["ant"])
    # COLOSSAL 8-SPIRE SHATTERED GOTHIC IRON HALO + 6 ORBITING SOUL-PHYLACTERIES!
    for hi in range(8):
        ang = hi * 45
        r = math.radians(ang)
        hx, hz = math.sin(r) * 16.5, 42.0 + math.cos(r) * 16.5
        add("torso", f"hl_{hi}", (hx - 1.4, 5.6, hz - 5.2), (hx + 1.4, 7.6, hz + 5.2), u["gld"] if hi % 2 == 0 else u["cry"], rot=(0, 0, -ang), orig=(hx, 6.6, hz))
    for pi in range(6):
        ang = pi * 60 + 30
        r = math.radians(ang)
        px, py = math.cos(r) * 15.0, math.sin(r) * 13.0
        add("torso", f"op_{pi}", (px - 1.6, py - 1.6, 26.0 + (pi % 3) * 5.0), (px + 1.6, py + 1.6, 31.2 + (pi % 3) * 5.0), u["cry"] if pi % 2 == 0 else u["cap"], rot=(0, ang, 45), orig=(px, py, 28.6 + (pi % 3) * 5.0))
    # Crowned Ancient Lich Skull + 5-Spire Iron Lich Crown!
    add("head", "sk", (-4.4, -5.0, 41.6), (4.4, 4.4, 51.0), u["ant"], {"north": u["face"]})
    for ci, ang in enumerate((-48, -24, 0, 24, 48)):
        r = math.radians(ang)
        add("head", f"cr_{ci}", (math.sin(r) * 4.8 - 0.8, -5.2 + abs(ci - 2) * 1.4, 50.2), (math.sin(r) * 4.8 + 0.8, -3.6 + abs(ci - 2) * 1.4, 61.4 if ci == 2 else 57.6), u["gld"] if ci % 2 == 0 else u["cry"], rot=(-12, 0, -ang * 0.4), orig=(math.sin(r) * 4.8, -4.4, 50.6))
    # Skeletal Robed Arms + Floating Twin Grimoires (Left) + Colossal Soul-Scepter (Right)!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 11.2 * sgn
        add(bnm, f"sh_{bnm}", (ax - 4.0, -4.6, 35.6), (ax + 4.0, 4.6, 42.0), u["met"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 38.8))
        add(bnm, f"au_{bnm}", (ax - 1.8, -2.0, 28.0), (ax + 1.8, 2.0, 36.6), u["ant"])
        add(bnm, f"sl_{bnm}", (ax - 2.2, -7.0, 23.0), (ax + 2.2, 1.4, 30.0), u["broc"], rot=(24, 0, 0), orig=(ax, -1.0, 29.0))
    add("arm_l", "gr1", (11.6, -12.0, 28.0), (17.2, -6.4, 30.0), u["broc"], {"up": u["cry"]}, rot=(22, 0, 20), orig=(14.4, -9.2, 29.0))
    add("arm_l", "gr2", (15.6, -12.0, 28.0), (21.2, -6.4, 30.0), u["broc"], {"up": u["cry"]}, rot=(22, 0, -20), orig=(18.4, -9.2, 29.0))
    wx, wy, wz = -13.0, -6.0, 26.0
    add("weapon_r", "st_p", (wx - 1.0, wy - 1.0, wz - 22.0), (wx + 1.0, wy + 1.0, wz + 30.0), u["gld"], rot=(12, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_o", (wx - 3.6, wy - 3.6, wz + 28.0), (wx + 3.6, wy + 3.6, wz + 35.6), u["cry"], rot=(12, 0, 45), orig=(wx, wy, wz))
    for sgn in (-1.0, 1.0):
        add("weapon_r", f"st_w{int(sgn)}", (wx + 4.8 * sgn - 1.0, wy - 1.2, wz + 24.0), (wx + 4.8 * sgn + 1.0, wy + 1.2, wz + 39.0), u["met"], rot=(12, 24 * sgn, 0), orig=(wx, wy, wz))
    return _fin(sc, cid, "Mini Boss", "HUMANOID_MOB", arm, p, tex)


# ==============================================================================
# #21 Morvath, Three-Headed Ossuary Hydra (V10 Mini Boss · ~5.6 blocks · 3 Skeletal Serpent Necks!)
# ==============================================================================
def build_21_bone_hydra(sc):
    cid = "noctharis_bone_hydra"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.50, metallic=0.34)
    u = _u()
    S = 1.48
    arm = _scaled_arm(sc, "BoneHydraV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 10.0)), ("torso", "pelvis", (0, -2.0, 22.0)),
        ("core_crystal", "torso", (0, -6.0, 18.0)), ("head", "torso", (0, -10.0, 42.0)),
        ("arm_r", "torso", (-12.0, -6.0, 32.0)), ("arm_l", "torso", (12.0, -6.0, 32.0)),
        ("leg_r", "pelvis", (-11.0, 0, 6.0)), ("leg_l", "pelvis", (11.0, 0, 6.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "bh10", S)

    # Cursed Iron-Fence & Ossuary Crypt-Crater Base (8 Iron Gravestone Spikes!)
    for i, ang in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        r = math.radians(ang)
        px, py = math.cos(r) * 13.4, math.sin(r) * 12.0
        bn = "leg_l" if px >= 0 else "leg_r"
        add(bn, f"bs_{i}", (px - 3.8, py - 3.8, 0.0), (px + 3.8, py + 3.8, 7.0), u["p2"], rot=(0, ang, 0), orig=(px, py, 3.5))
        add(bn, f"fn_{i}", (px * 1.1 - 1.2, py * 1.1 - 1.2, 5.0), (px * 1.1 + 1.2, py * 1.1 + 1.2, 18.6), u["met"] if i % 2 == 0 else u["ant"], rot=(24 * math.sin(r), -24 * math.cos(r), 0), orig=(px * 1.1, py * 1.1, 5.6))
    add("pelvis", "hub", (-10.0, -8.0, 4.0), (10.0, 8.0, 17.0), u["p2"], {"up": u["cry"]})
    add("core_crystal", "soul_p", (-5.4, -5.4, 14.0), (5.4, 5.4, 23.0), u["cry"], rot=(0, 0, 45), orig=(0, 0, 18.5))

    # THREE TOWERING SERPENTINE SKELETAL HYDRA NECKS + CROWNED IRON-SPIKED SKULLS!
    def add_hydra_neck(tag, bn, x_off, z_top, yaw, sc_h=1.0):
        for si in range(4):
            t = (si + 1) / 4.0
            nx = x_off * t
            ny = -2.0 - si * 3.0
            nz = 14.0 + (z_top - 14.0) * t
            w = (4.8 - si * 0.5) * sc_h
            add(bn, f"{tag}_v{si}", (nx - w, ny - w, nz - 4.4), (nx + w, ny + w, nz + 3.6), u["ant"], {"north": u["cry"]}, rot=(14 - si * 8, yaw, 0), orig=(nx, ny, nz))
            add(bn, f"{tag}_s{si}", (nx - 1.0, ny + w * 0.7, nz - 2.0), (nx + 1.0, ny + w + 4.4, nz + 2.4), u["met"], rot=(-22, yaw, 0), orig=(nx, ny + w, nz))
        # Hydra Dragon-Serpent Skull + Glowing Violet Maw + Iron Crown Spikes!
        hx, hy, hz = x_off, -14.0, z_top
        add(bn, f"{tag}_sk", (hx - 4.8 * sc_h, hy - 10.0 * sc_h, hz - 1.0), (hx + 4.8 * sc_h, hy + 2.0 * sc_h, hz + 7.2 * sc_h), u["ant"], {"north": u["face"]}, rot=(8, yaw, 0), orig=(hx, hy, hz + 3.0))
        add(bn, f"{tag}_sn", (hx - 3.2 * sc_h, hy - 16.4 * sc_h, hz - 0.2), (hx + 3.2 * sc_h, hy - 9.4 * sc_h, hz + 4.8 * sc_h), u["ant"], rot=(8, yaw, 0), orig=(hx, hy, hz + 3.0))
        add(bn, f"{tag}_jw", (hx - 3.4 * sc_h, hy - 15.2 * sc_h, hz - 5.4), (hx + 3.4 * sc_h, hy - 2.0 * sc_h, hz - 1.0), u["cry"], rot=(26, yaw, 0), orig=(hx, hy - 2.0, hz - 1.6))
        for sgn in (-1.0, 1.0):
            add(bn, f"{tag}_h{int(sgn)}", (hx + 4.4 * sc_h * sgn - 1.0, hy - 4.0, hz + 6.4 * sc_h), (hx + 4.4 * sc_h * sgn + 1.0, hy + 1.0, hz + 15.6 * sc_h), u["met"], rot=(-30, yaw + 22 * sgn, 0), orig=(hx + 4.4 * sc_h * sgn, hy - 1.5, hz + 6.8 * sc_h))

    add_hydra_neck("c", "head",  0.0, 44.0,   0.0, 1.12)
    add_hydra_neck("l", "arm_l", 13.0, 36.0, -24.0, 0.90)
    add_hydra_neck("r", "arm_r",-13.0, 36.0,  24.0, 0.90)
    return _fin(sc, cid, "Mini Boss", "HEAVY_CONSTRUCT", arm, p, tex)


# ==============================================================================
# #22 Nyxara, The Bell-Tower Reaper (V10 Mini Boss · ~5.8 blocks · Winged Grim-Reaper & Soul-Scythe!)
# ==============================================================================
def build_22_cathedral_reaper(sc):
    cid = "noctharis_cathedral_reaper"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.40, metallic=0.44)
    u = _u()
    S = 1.48
    arm = _scaled_arm(sc, "CathedralReaperV10", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 18.0)), ("torso", "pelvis", (0, 0, 26.0)),
        ("head", "torso", (0, -1.0, 41.0)), ("arm_r", "torso", (-11.6, 0, 38.0)),
        ("weapon_r", "arm_r", (-13.0, -6.0, 24.0)), ("arm_l", "torso", (11.6, 0, 38.0)),
        ("leg_r", "pelvis", (-4.2, 0, 14.0)), ("leg_l", "pelvis", (4.2, 0, 14.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "cr10", S)

    # Tattered Shroud Lower Cloak + Cracked Hanging Funeral-Bell Chest Core!
    for gi, ang in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        r = math.radians(ang)
        gx, gy = math.cos(r) * 5.8, math.sin(r) * 4.8
        add("pelvis", f"sk_{gi}", (gx - 2.2, gy - 1.6, 4.0 + (gi % 2) * 2.2), (gx + 2.2, gy + 1.6, 25.4), u["p1"] if gi % 2 == 0 else u["dk"], rot=(10 * math.sin(r), -10 * math.cos(r), 0), orig=(gx, gy, 24.8))
    add("torso", "tr", (-8.0, -5.0, 24.0), (8.0, 5.0, 40.6), u["p1"])
    add("torso", "bell", (-4.2, -7.2, 27.0), (4.2, -3.2, 36.2), u["p2"], {"north": u["cry"]})
    # 14-BLADE SKELETAL RAVEN-REAPER WINGS fanning behind back!
    for sgn in (-1.0, 1.0):
        add("torso", f"wsp_{int(sgn)}", (8.0 * sgn, 4.6, 36.0), (26.0 * sgn, 7.6, 41.0), u["ant"], rot=(-12, 18 * sgn, 26 * sgn), orig=(8.0 * sgn, 6.0, 38.0))
        for fi, (x1, x2, z1, rz, uv) in enumerate((
            (9.0, 21.0, 34.0, 24, u["p1"]),
            (16.0, 29.0, 38.0, 16, u["broc"]),
            (23.0, 37.0, 41.0, 6, u["p1"]),
            (29.0, 43.0, 42.0, -6, u["cry"]),
            (12.0, 25.0, 26.0, 14, u["dk"]),
        )):
            add("torso", f"wf{fi}_{int(sgn)}", (x1 * sgn, 5.6, z1 - 8.0), (x2 * sgn, 7.2, z1 + 1.8), uv, rot=(-12, 16 * sgn, rz * sgn), orig=(x1 * sgn, 6.4, z1))
    # Deep Pointed Grim-Reaper Hood + Glowing Skull Face + Iron Spire Crown!
    add("head", "sk", (-4.2, -5.6, 40.8), (4.2, 3.6, 49.6), u["ant"], {"north": u["face"]})
    add("head", "hd_t", (-5.6, -6.8, 47.4), (5.6, 5.6, 52.6), u["p1"], rot=(-12, 0, 0), orig=(0, 0, 50.0))
    add("head", "hd_p", (-3.4, 2.2, 46.0), (3.4, 12.6, 53.6), u["broc"], rot=(-28, 0, 0), orig=(0, 3.4, 49.8))
    for sgn in (-1.0, 1.0):
        add("head", f"hd_s_{int(sgn)}", (5.0 * sgn - 1.2, -6.4, 40.4), (5.0 * sgn + 1.2, 4.6, 49.8), u["p1"])
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 11.6 * sgn
        add(bnm, f"sh_{bnm}", (ax - 4.2, -4.8, 34.4), (ax + 4.2, 4.8, 41.2), u["met"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 37.8))
        add(bnm, f"au_{bnm}", (ax - 2.2, -2.4, 26.0), (ax + 2.2, 2.4, 35.4), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 2.2, -6.4, 21.0), (ax + 2.2, 0.4, 27.6), u["broc"], rot=(22, 0, 0), orig=(ax, -1.2, 27.0))
    # COLOSSAL CRESCENT SOUL-SCYTHE in Right Hand!
    wx, wy, wz = -13.0, -6.0, 24.0
    add("weapon_r", "sc_s", (wx - 1.1, wy - 1.1, wz - 20.0), (wx + 1.1, wy + 1.1, wz + 38.0), u["dk"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sc_h", (wx - 2.0, wy - 3.6, wz + 34.0), (wx + 2.0, wy + 3.6, wz + 41.0), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sc_b1", (wx - 1.2, wy - 18.0, wz + 34.0), (wx + 1.2, wy - 1.0, wz + 40.6), u["met"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sc_b2", (wx - 1.0, wy - 28.0, wz + 25.0), (wx + 1.0, wy - 15.0, wz + 37.0), u["cry"], rot=(40, 0, 0), orig=(wx, wy - 16.0, wz + 36.0))
    return _fin(sc, cid, "Mini Boss", "HUMANOID_MOB", arm, p, tex)


# ==============================================================================
# #23 THE VEILED PROPHET OF NOCTHARIS — V10 WORLD GUARDIAN (~12.0+ BLOCKS TALL · ~14.5 BLOCKS WIDE · 130+ CUBOIDS!!)
# COLOSSAL LIVING GOTHIC CATHEDRAL-ORGAN & 4-ARMED SOUL-SOVEREIGN (0% OVERLAP WITH #19-#22!):
#   - Lower Base: Shattered Floating Gothic Cathedral Nave & 6 Towering Soul-Pipe Organ Pillars!
#   - Upper Body: Towering 4-Armed Veiled Prophet draped in Cathedral Tapestry Wings!
#   - Back: Giant Fractured 12-Spoke Gothic Stained-Glass Rose-Window Halo!
#   - Weapons: Twin Swinging Giant Cathedral Censers (Lower Arms) + Colossal Radiant Eclipse-Staff (Upper Right)!
# ==============================================================================
def build_23_veiled_prophet(sc):
    cid = "noctharis_veiled_prophet"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.34, metallic=0.46)
    u = _u()
    # MASSIVE WORLD GUARDIAN SCALE: S = 1.98 -> ~196px = ~12.25 BLOCKS TALL, ~14.5 BLOCKS WIDE!!
    S = 1.98
    arm = _scaled_arm(sc, "VeiledProphetV10", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 0, 20.0)),
        ("torso", "pelvis", (0, 0, 44.0)),
        ("core_crystal", "torso", (0, -10.0, 50.0)),
        ("head", "torso", (0, -2.0, 68.0)),
        ("arm_r", "torso", (-18.0, -2.0, 60.0)),
        ("arm_l", "torso", (18.0, -2.0, 60.0)),
        ("leg_r", "pelvis", (-14.0, 0, 14.0)),
        ("leg_l", "pelvis", (14.0, 0, 14.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "vp10", S)

    # 1. SHATTERED FLOATING GOTHIC CATHEDRAL BASE & 6 TOWERING SOUL-PIPE ORGAN PILLARS!
    add("pelvis", "nave_b", (-16.0, -12.0, 4.0), (16.0, 12.0, 14.0), u["p2"], {"up": u["cry"]})
    add("pelvis", "nave_m", (-13.0, -10.0, 13.0), (13.0, 10.0, 34.0), u["p1"], {"north": u["broc"]})
    add("pelvis", "nave_c", (-7.0, -11.4, 15.0), (7.0, -8.4, 33.0), u["cry"])
    # 6 Massive Gothic Soul-Pipe Organ Pillars flanking the Cathedral Base!
    for sgn in (-1.0, 1.0):
        lbn = "leg_l" if sgn > 0 else "leg_r"
        for pi, (ox, oy, h) in enumerate(((15.0, -6.0, 44.0), (19.0, 1.0, 52.0), (16.0, 8.0, 40.0))):
            px = ox * sgn
            add(lbn, f"org_{int(sgn)}_{pi}", (px - 2.6, oy - 2.6, 6.0), (px + 2.6, oy + 2.6, h), u["met"] if pi != 1 else u["gld"])
            add(lbn, f"org_c_{int(sgn)}_{pi}", (px - 2.0, oy - 2.0, h - 1.0), (px + 2.0, oy + 2.0, h + 6.4), u["cry"] if pi % 2 == 0 else u["cap"], rot=(0, 0, 45), orig=(px, oy, h + 2.6))
            add(lbn, f"org_b_{int(sgn)}_{pi}", (px - 3.2, oy - 3.2, 12.0), (px + 3.2, oy + 3.2, 16.0), u["gld"])
    # Floating Gothic Buttress Arches around Lower Base!
    for bi, ang in enumerate((0, 60, 120, 180, 240, 300)):
        r = math.radians(ang)
        bx, by = math.cos(r) * 14.0, math.sin(r) * 12.0
        add("pelvis", f"bt_{bi}", (bx - 2.2, by - 2.2, 1.0), (bx + 2.2, by + 2.2, 18.0), u["p2"], rot=(16 * math.sin(r), -16 * math.cos(r), 0), orig=(bx, by, 9.0))

    # 2. COLOSSAL VEILED PROPHET TORSO, RIBCAGE RELIQUARY & GIANT 12-SPOKE STAINED-GLASS ROSE-WINDOW HALO!
    add("torso", "tr", (-13.0, -8.4, 33.0), (13.0, 8.4, 65.0), u["p1"], {"north": u["broc"]})
    add("torso", "stole", (-5.0, -9.8, 12.0), (5.0, -7.4, 64.0), u["broc"], {"north": u["gld"]})
    add("core_crystal", "relq", (-5.6, -12.0, 44.0), (5.6, -7.2, 56.0), u["cry"], rot=(0, 0, 45), orig=(0, -9.6, 50.0))
    for ri, rz in enumerate((43.0, 49.0, 55.0)):
        for sgn in (-1.0, 1.0):
            add("torso", f"rib_{ri}_{int(sgn)}", (4.4 * sgn, -11.4, rz), (13.6 * sgn, -7.2, rz + 2.4), u["gld"], rot=(0, -16 * sgn, 8 * sgn), orig=(9.0 * sgn, -9.2, rz + 1.2))
    # GIANT 12-SPOKE FRACTURED GOTHIC ROSE-WINDOW HALO behind the Prophet (~12 blocks wide!)
    for hi in range(12):
        ang = hi * 30
        r = math.radians(ang)
        hx, hz = math.sin(r) * 28.0, 68.0 + math.cos(r) * 28.0
        add("torso", f"rw_{hi}", (hx - 2.0, 10.0, hz - 7.6), (hx + 2.0, 12.6, hz + 7.6), u["gld"] if hi % 2 == 0 else u["cry"], rot=(0, 0, -ang), orig=(hx, 11.3, hz))
        rx, rz = math.sin(r) * 18.0, 68.0 + math.cos(r) * 18.0
        add("torso", f"rs_{hi}", (rx - 1.2, 10.4, rz - 9.0), (rx + 1.2, 12.2, rz + 9.0), u["met"] if hi % 2 == 0 else u["cap"], rot=(0, 0, -ang), orig=(rx, 11.3, rz))
    # Tattered Cathedral Tapestry Wings billowing behind!
    for sgn in (-1.0, 1.0):
        for wi, (x1, x2, z1, rz, uv) in enumerate((
            (13.0, 30.0, 56.0, 22, u["p1"]),
            (24.0, 42.0, 62.0, 10, u["broc"]),
            (34.0, 50.0, 64.0, -4, u["cry"]),
        )):
            add("torso", f"tp{wi}_{int(sgn)}", (x1 * sgn, 8.0, z1 - 18.0), (x2 * sgn, 10.0, z1 + 2.0), uv, rot=(14, 16 * sgn, rz * sgn), orig=(x1 * sgn, 9.0, z1))

    # 3. TOWERING VEILED PROPHET HOOD, SHATTERED ECLIPSE CROWN & GLOWING VOID FACE!
    add("head", "face", (-6.2, -9.6, 65.0), (6.2, 4.0, 79.0), u["dk"], {"north": u["face"]})
    add("head", "veil", (-7.0, -10.8, 63.0), (7.0, -8.8, 73.0), u["broc"], {"north": u["gld"]})
    add("head", "hd_t", (-8.8, -11.4, 76.0), (8.8, 9.4, 83.0), u["p1"], rot=(-12, 0, 0), orig=(0, -1.0, 79.5))
    add("head", "hd_sp", (-4.8, -4.0, 81.0), (4.8, 6.0, 96.0), u["gld"], rot=(-10, 0, 0), orig=(0, 1.0, 82.0))
    for sgn in (-1.0, 1.0):
        add("head", f"hd_s_{int(sgn)}", (8.0 * sgn - 1.8, -10.6, 64.0), (8.0 * sgn + 1.8, 8.0, 79.0), u["p1"])
        add("head", f"cr_{int(sgn)}", (8.4 * sgn - 1.4, -7.0, 80.0), (8.4 * sgn + 1.4, -2.0, 94.0), u["cry"], rot=(-18, 22 * sgn, 0), orig=(8.4 * sgn, -4.5, 81.0))

    # 4. FOUR SPECTRAL-IRON ARMS: UPPER ARMS (ECLIPSE-STAFF + SOUL ORB) & LOWER ARMS (TWIN GIANT CATHEDRAL CENSERS)!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 19.0 * sgn
        # Upper Arm + Cathedral Spire Pauldron!
        add(bnm, f"sh_{bnm}", (ax - 6.0, -7.0, 56.0), (ax + 6.0, 7.0, 66.0), u["met"], rot=(0, 16 * sgn, 0), orig=(ax, 0, 61.0))
        add(bnm, f"sh_sp_{bnm}", (ax + 3.4 * sgn - 1.6, -2.0, 64.0), (ax + 3.4 * sgn + 1.6, 2.0, 78.0), u["gld"], rot=(0, 26 * sgn, 0), orig=(ax + 3.4 * sgn, 0, 65.0))
        add(bnm, f"ua1_{bnm}", (ax - 3.6, -4.0, 44.0), (ax + 3.6, 4.0, 58.0), u["p1"])
        add(bnm, f"ua2_{bnm}", (ax - 3.4, -12.0, 38.0), (ax + 3.4, 1.0, 46.0), u["broc"], rot=(22, 0, 0), orig=(ax, -2.0, 45.0))
        # Lower Spectral Arm holding a Giant Swinging Cathedral Soul-Censer!
        lx = 16.0 * sgn
        add(bnm, f"la_{bnm}", (lx - 2.6, -13.0, 30.0), (lx + 2.6, -1.0, 37.0), u["ant"], rot=(14, 18 * sgn, 0), orig=(lx, -2.0, 34.0))
        add(bnm, f"cn_ch_{bnm}", (lx + 2.0 * sgn - 0.8, -15.0, 18.0), (lx + 2.0 * sgn + 0.8, -13.0, 31.0), u["gld"])
        add(bnm, f"cn_b_{bnm}", (lx + 2.0 * sgn - 4.0, -18.0, 10.0), (lx + 2.0 * sgn + 4.0, -10.0, 19.0), u["met"], {"north": u["cry"]}, rot=(0, 0, 45), orig=(lx + 2.0 * sgn, -14.0, 14.5))
    # Giant Floating Eclipse-Orb above Upper Left Hand + Colossal 76px Radiant Eclipse-Staff in Upper Right!
    add("arm_l", "e_orb", (18.0, -18.0, 44.0), (26.0, -10.0, 52.0), u["cry"], rot=(0, 0, 45), orig=(22.0, -14.0, 48.0))
    add("arm_l", "e_rng", (16.0, -20.0, 46.8), (28.0, -8.0, 49.2), u["gld"], rot=(18, 0, 0), orig=(22.0, -14.0, 48.0))
    wx, wy, wz = -22.0, -11.0, 40.0
    add("arm_r", "es_p", (wx - 1.6, wy - 1.6, wz - 32.0), (wx + 1.6, wy + 1.6, wz + 44.0), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))
    add("arm_r", "es_c", (wx - 5.0, wy - 5.0, wz + 42.0), (wx + 5.0, wy + 5.0, wz + 52.0), u["cry"], rot=(14, 0, 45), orig=(wx, wy, wz))
    add("arm_r", "es_r", (wx - 8.4, wy - 2.2, wz + 40.0), (wx + 8.4, wy + 2.2, wz + 54.0), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))

    return _fin(sc, cid, "World Guardian", "CATHEDRAL_SOUL_SOVEREIGN", arm, p, tex)


def main() -> None:
    manifest = []
    for fn in (
        build_19_dullahan_rider,
        build_20_arch_lich,
        build_21_bone_hydra,
        build_22_cathedral_reaper,
        build_23_veiled_prophet,
    ):
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_W5_BOSS {info['mob_id']:30s} cuboids={info['cuboids']}", flush=True)
    (MOB_ROOT / "manifests").mkdir(parents=True, exist_ok=True)
    (MOB_ROOT / "manifests" / "world_05_bosses_manifest.json").write_text(json.dumps({"bosses": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
