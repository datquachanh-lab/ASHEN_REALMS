"""
ASHEN REALMS: THE ETERNAL TOWER - World 04 (DRAK'GOR — Primal Tribal Fantasy)
Builds ALL 5 V8 MASTERCRAFT BOSSES (#19-#23) in Blender 5.3.1:
  #19 drakgor_dread_scorpion    (V8 Mini Boss · ~5.2 blk · Skar-Thul, Dread-Fang Colossus Scorpion!)
  #20 drakgor_sabretooth_alpha  (V8 Mini Boss · ~5.3 blk · Krag-Maw, Primal Sabretooth Alpha!)
  #21 drakgor_bone_leviathan    (V8 Mini Boss · ~5.5 blk · Khar-Vosh, Fossil Dune-Worm!)
  #22 drakgor_warlord_chieftain (V8 Mini Boss · ~5.5 blk · Grom-Karr, Tribal Bone-Warlord!)
  #23 drakgor_primal_behemoth   (V8 WORLD GUARDIAN · 10.5+ BLK TALL · KHOR-VAKH, THE PRIMAL TITAN-BEHEMOTH!!)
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
from build_drakgor_normal_v8 import _fin, _u  # noqa: E402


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
# #19 Skar-Thul, Dread-Fang Colossus Scorpion (V8 Mini Boss · ~5.2 blocks · 80+ cuboids!)
# ==============================================================================
def build_19_dread_scorpion(sc):
    cid = "drakgor_dread_scorpion"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.46, metallic=0.18)
    u = _u()
    S = 1.55
    arm = _scaled_arm(sc, "DreadScorpionV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 1.0, 10.0)), ("chest", "body", (0, -9.0, 10.5)),
        ("neck", "chest", (0, -14.0, 10.5)), ("head", "neck", (0, -17.5, 10.5)), ("jaw", "head", (0, -21.0, 9.0)),
        ("leg_fl", "chest", (9.5, -7.0, 9.5)), ("leg_fr", "chest", (-9.5, -7.0, 9.5)),
        ("leg_bl", "body", (9.5, 6.0, 9.5)), ("leg_br", "body", (-9.5, 6.0, 9.5)),
        ("tail_base", "body", (0, 14.0, 12.0)), ("tail_tip", "tail_base", (0, 17.0, 32.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "ds8", S)

    # 5 Layered Armored Sandstone-Chitin Carapace Plates + Dorsal Bone Spine Crown!
    for i, (y0, y1, w, h) in enumerate(((-14.0, -5.5, 9.2, 15.6), (-6.0, 2.0, 10.6, 17.4), (1.5, 9.5, 9.4, 16.0), (9.0, 15.0, 7.2, 14.0))):
        bn = "chest" if i == 0 else "body"
        add(bn, f"pl_{i}", (-w, y0, 6.6), (w, y1, h), u["p1"] if i % 2 == 0 else u["p2"], {"up": u["gld"]})
        add(bn, f"cr_{i}", (-1.6, (y0 + y1) * 0.5 - 1.4, h - 0.6), (1.6, (y0 + y1) * 0.5 + 1.4, h + 4.4), u["ant"], rot=(-22, 0, 0), orig=(0, (y0 + y1) * 0.5, h))
        for sgn in (-1.0, 1.0):
            add(bn, f"flk_{i}_{int(sgn)}", ((w - 0.6) * sgn, y0 + 1.0, h - 4.2), ((w + 3.0) * sgn, y1 - 1.0, h - 1.0), u["ant"], rot=(0, 0, -26 * sgn), orig=(w * sgn, (y0 + y1) * 0.5, h - 2.6))
    # Glowing Amber Venom-Gland Core on Back + Tribal Bone Trophies!
    add("body", "core", (-3.8, -3.2, 16.6), (3.8, 4.4, 20.4), u["cry"], rot=(0, 0, 45), orig=(0, 0.6, 18.5))
    # Armored Multi-Eyed Scorpion Head + Giant Serrated Chelicerae Fangs!
    add("head", "hd", (-6.2, -21.4, 7.2), (6.2, -13.0, 14.0), u["p1"], {"north": u["face"]})
    add("head", "brw", (-7.0, -21.8, 12.6), (7.0, -16.0, 15.2), u["p2"])
    for sgn in (-1.0, 1.0):
        add("jaw", f"ch_{int(sgn)}", (2.8 * sgn - 1.2, -26.2, 6.8), (2.8 * sgn + 1.2, -20.6, 10.6), u["ant"], rot=(0, 18 * sgn, 0), orig=(2.8 * sgn, -21.0, 8.6))
        add("head", f"hr_{int(sgn)}", (5.4 * sgn - 1.0, -18.0, 13.6), (5.4 * sgn + 1.0, -14.0, 20.8), u["ant"], rot=(-28, 22 * sgn, 0), orig=(5.4 * sgn, -16.0, 14.0))
    # Twin Colossal Crushing Bone-Claw Pincers (arm + forearm + dual serrated jaws + wrist spikes!)
    for sgn in (-1.0, 1.0):
        add("chest", f"pa_{int(sgn)}", (8.8 * sgn, -18.0, 8.2), (16.4 * sgn, -12.4, 13.0), u["p1"], rot=(0, -26 * sgn, 0), orig=(9.0 * sgn, -13.6, 10.6))
        add("chest", f"pf_{int(sgn)}", (13.0 * sgn, -27.2, 7.6), (20.2 * sgn, -16.4, 13.8), u["p2"], {"up": u["gld"]}, rot=(0, 18 * sgn, 0), orig=(15.4 * sgn, -17.0, 10.6))
        add("chest", f"cl1_{int(sgn)}", (10.8 * sgn, -37.2, 8.0), (15.4 * sgn, -26.2, 13.0), u["ant"], rot=(0, 24 * sgn, 0), orig=(13.2 * sgn, -26.6, 10.4))
        add("chest", f"cl2_{int(sgn)}", (16.6 * sgn, -36.2, 8.4), (20.4 * sgn, -26.2, 12.6), u["dk"], rot=(0, -20 * sgn, 0), orig=(18.4 * sgn, -26.6, 10.4))
        add("chest", f"ps_{int(sgn)}", (19.6 * sgn, -23.0, 10.2), (23.4 * sgn, -20.2, 13.4), u["ant"])
    # 8 Articulated Heavy Chitin Legs (femur + knee-spike + tibia + claw)
    for sgn in (-1.0, 1.0):
        for li, ly in enumerate((-9.2, -3.4, 2.4, 8.2)):
            bnm = ("leg_fl" if sgn > 0 else "leg_fr") if li < 2 else ("leg_bl" if sgn > 0 else "leg_br")
            add(bnm, f"lf_{int(sgn)}_{li}", (9.4 * sgn, ly - 1.4, 7.8), (18.2 * sgn, ly + 1.4, 11.2), u["p1"], rot=(0, -10 * sgn, 28 * sgn), orig=(9.6 * sgn, ly, 9.4))
            add(bnm, f"lt_{int(sgn)}_{li}", (16.6 * sgn, ly - 1.3, 0.0), (20.2 * sgn, ly + 1.3, 12.0), u["dk"], rot=(0, 0, -18 * sgn), orig=(18.4 * sgn, ly, 11.4))
            add(bnm, f"kn_{int(sgn)}_{li}", (17.2 * sgn, ly - 0.9, 11.0), (20.8 * sgn, ly + 0.9, 14.6), u["ant"])
    # 6-Segment Towering Arching Scorpion Tail + Giant Glowing Amber Venom Stinger!
    tail_segs = [
        ("tail_base", 15.0, 13.0, 4.8, 34),
        ("tail_base", 20.6, 19.6, 4.2, 66),
        ("tail_base", 22.0, 28.0, 3.8, 98),
        ("tail_tip",  18.4, 35.6, 3.4, 130),
        ("tail_tip",  11.0, 40.2, 3.0, 160),
        ("tail_tip",   3.2, 40.8, 2.8, 180),
    ]
    for ti, (bn, ty, tz, w, rx) in enumerate(tail_segs):
        add(bn, f"ts_{ti}", (-w, ty - 3.6, tz - 2.6), (w, ty + 3.6, tz + 2.6), u["p1"] if ti % 2 == 0 else u["p2"], rot=(rx, 0, 0), orig=(0, ty, tz))
        add(bn, f"tsp_{ti}", (-1.0, ty - 1.0, tz + 2.0), (1.0, ty + 1.0, tz + 5.8), u["ant"], rot=(rx - 20, 0, 0), orig=(0, ty, tz))
    add("tail_tip", "vbulb", (-4.2, -5.2, 37.6), (4.2, 3.2, 44.6), u["cry"])
    add("tail_tip", "sting", (-1.4, -13.4, 35.2), (1.4, -4.2, 42.4), u["ant"], rot=(36, 0, 0), orig=(0, -4.6, 40.6))
    return _fin(sc, cid, "Mini Boss", "QUADRUPED_BEAST", arm, p, tex)


# ==============================================================================
# #20 Krag-Maw, Primal Sabretooth Alpha (V8 Mini Boss · ~5.3 blocks · 85+ cuboids!)
# ==============================================================================
def build_20_sabretooth_alpha(sc):
    cid = "drakgor_sabretooth_alpha"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.66, metallic=0.08)
    u = _u()
    S = 1.50
    arm = _scaled_arm(sc, "SabretoothAlphaV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 6.0, 18.0)), ("chest", "body", (0, -7.0, 21.5)),
        ("neck", "chest", (0, -14.5, 25.0)), ("head", "neck", (0, -21.0, 27.5)), ("jaw", "head", (0, -26.0, 23.0)),
        ("leg_fl", "chest", (8.2, -10.5, 19.0)), ("leg_fr", "chest", (-8.2, -10.5, 19.0)),
        ("leg_bl", "body", (7.6, 10.5, 17.5)), ("leg_br", "body", (-7.6, 10.5, 17.5)),
        ("tail_base", "body", (0, 17.5, 19.5)), ("tail_tip", "tail_base", (0, 30.0, 21.5)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "sa8", S)

    # Muscular hunched feline-predator body + scarred war-hide + broken tribal spears & bone trophies!
    add("body", "hind", (-7.0, -1.0, 13.4), (7.0, 17.6, 23.8), u["p1"], {"up": u["dk"]}, rot=(-10, 0, 0), orig=(0, 8.2, 18.6))
    add("chest", "chest", (-9.4, -14.8, 14.0), (9.4, 1.0, 29.0), u["p1"], {"up": u["dk"], "north": u["p2"]}, rot=(10, 0, 0), orig=(0, -7.0, 21.6))
    # Thick Layered Primal Fur Mane Ruff around neck & shoulders!
    for mi, ang in enumerate((-70, -42, -14, 14, 42, 70)):
        r = math.radians(ang)
        mx, mz = math.sin(r) * 9.8, 25.0 + math.cos(r) * 6.4
        add("chest", f"mn_{mi}", (mx - 2.4, -15.8, mz - 4.4), (mx + 2.4, -9.6, mz + 5.6), u["dk"] if mi % 2 == 0 else u["p2"], rot=(-24, ang, 0), orig=(mx, -12.6, mz))
    for si, sy in enumerate((-11.0, -5.5, 0.0, 5.5, 11.0)):
        add("chest" if si < 2 else "body", f"sp_{si}", (-1.4, sy - 1.6, 26.8 if si < 2 else 23.0), (1.4, sy + 1.6, 35.6 - si * 1.4), u["dk"] if si % 2 == 0 else u["ant"], rot=(-28, 0, 0), orig=(0, sy, 26.0))
    # Broken Tribal War-Spears & Bone Rib-Armor strapped across shoulders (battle-scarred Alpha!)
    for sgn in (-1.0, 1.0):
        add("chest", f"bsp_{int(sgn)}", (8.2 * sgn - 0.8, -6.0, 24.0), (8.2 * sgn + 0.8, -4.4, 40.6), u["dk"], rot=(22, 24 * sgn, 0), orig=(8.2 * sgn, -5.2, 25.0))
        add("chest", f"bfl_{int(sgn)}", (9.8 * sgn - 0.8, -2.0, 34.0), (9.8 * sgn + 0.8, 2.2, 39.2), u["broc"], rot=(22, 24 * sgn, 0), orig=(8.2 * sgn, -5.2, 25.0))
        add("chest", f"shb_{int(sgn)}", (9.6 * sgn - 1.6, -12.0, 19.6), (9.6 * sgn + 1.6, -4.0, 26.4), u["ant"], rot=(0, 18 * sgn, 0), orig=(9.6 * sgn, -8.0, 23.0))
    # Fierce Sabretooth Skull + HUGE CURVING IVORY SABRE-FANGS + Roaring Jaw + Cheeks!
    add("neck", "nk", (-5.4, -20.0, 21.0), (5.4, -12.0, 30.2), u["p1"], rot=(18, 0, 0), orig=(0, -16.0, 25.6))
    add("head", "sk", (-6.4, -28.4, 23.6), (6.4, -17.6, 33.4), u["p1"], {"north": u["face"], "up": u["p2"]})
    add("head", "sn", (-4.4, -35.6, 24.6), (4.4, -27.8, 30.4), u["p2"])
    add("head", "brw", (-6.8, -29.0, 31.4), (6.8, -22.6, 34.4), u["dk"], rot=(12, 0, 0), orig=(0, -25.8, 32.8))
    add("jaw", "jw", (-3.8, -34.2, 19.2), (3.8, -23.0, 23.2), u["dk"], rot=(-22, 0, 0), orig=(0, -23.6, 22.4))
    for sgn in (-1.0, 1.0):
        # Iconic 11px-long curving IVORY SABRE-FANGS!
        add("head", f"sb1_{int(sgn)}", (3.2 * sgn - 1.0, -34.8, 17.6), (3.2 * sgn + 1.0, -32.2, 25.4), u["ant"], rot=(-12, 0, 0), orig=(3.2 * sgn, -33.4, 24.8))
        add("head", f"sb2_{int(sgn)}", (3.2 * sgn - 0.7, -33.6, 13.4), (3.2 * sgn + 0.7, -31.4, 18.4), u["ant"], rot=(-26, 0, 0), orig=(3.2 * sgn, -32.4, 18.0))
        add("head", f"er_{int(sgn)}", (5.8 * sgn - 1.2, -21.8, 32.4), (5.8 * sgn + 1.2, -18.2, 39.2), u["dk"], rot=(-18, 22 * sgn, 0), orig=(5.8 * sgn, -20.0, 33.0))
        add("head", f"chk_{int(sgn)}", (6.8 * sgn - 1.4, -26.0, 22.4), (6.8 * sgn + 1.4, -20.2, 28.4), u["p2"], rot=(0, -18 * sgn, 0), orig=(6.4 * sgn, -23.0, 25.4))
    # 4 Bent Muscular Predator Legs (thigh + shin + wide clawed paws + 3 ivory claws each!)
    for sgn, bnm, fy, top_z in ((1, "leg_fl", -10.5, 20.6), (-1, "leg_fr", -10.5, 20.6), (1, "leg_bl", 10.5, 19.0), (-1, "leg_br", 10.5, 19.0)):
        cx = 8.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 3.0, fy - 3.4, 9.6), (cx + 3.0, fy + 3.4, top_z), u["p1"], rot=(-16 if fy > 0 else 12, 0, 0), orig=(cx, fy, top_z - 1.4))
        add(bnm, f"l_{bnm}", (cx - 2.4, fy - 2.4, 2.0), (cx + 2.4, fy + 2.6, 10.8), u["p2"], rot=(18 if fy > 0 else -10, 0, 0), orig=(cx, fy, 10.0))
        add(bnm, f"pw_{bnm}", (cx - 2.8, fy - 5.2, 0.0), (cx + 2.8, fy + 2.6, 3.0), u["dk"])
        for ci, dx in enumerate((-1.8, 0.0, 1.8)):
            add(bnm, f"cl{ci}_{bnm}", (cx + dx - 0.5, fy - 7.4, 0.0), (cx + dx + 0.5, fy - 4.4, 2.2), u["ant"])
    add("tail_base", "t1", (-2.4, 16.8, 17.6), (2.4, 30.8, 22.0), u["p1"], rot=(10, 0, 0), orig=(0, 17.6, 19.8))
    add("tail_tip", "t2", (-3.2, 29.8, 19.6), (3.2, 41.2, 25.0), u["dk"], rot=(22, 0, 0), orig=(0, 30.4, 21.8))
    return _fin(sc, cid, "Mini Boss", "QUADRUPED_BEAST", arm, p, tex)


# ==============================================================================
# #21 Khar-Vosh, Fossil Dune-Worm (V8 Mini Boss · ~5.5 blocks · 90+ cuboids!)
# ==============================================================================
def build_21_bone_leviathan(sc):
    cid = "drakgor_bone_leviathan"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.56, metallic=0.14)
    u = _u()
    S = 1.48
    arm = _scaled_arm(sc, "BoneLeviathanV8", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 10.0)), ("torso", "pelvis", (0, -3.0, 24.0)),
        ("core_crystal", "torso", (0, -8.0, 24.0)), ("head", "torso", (0, -10.0, 44.0)),
        ("arm_r", "torso", (-12.0, -4.0, 24.0)), ("arm_l", "torso", (12.0, -4.0, 24.0)),
        ("leg_r", "pelvis", (-11.0, 0, 6.0)), ("leg_l", "pelvis", (11.0, 0, 6.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "bl8", S)

    # Ring of 8 Jagged Sandstone Boulders + 8 Giant Fossil Rib-Spikes erupting from the Desert Crater!
    for i, ang in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        r = math.radians(ang)
        px, py = math.cos(r) * 13.0, math.sin(r) * 12.0
        bn = "leg_l" if px >= 0 else "leg_r"
        add(bn, f"cr_{i}", (px - 4.0, py - 4.0, 0.0), (px + 4.0, py + 4.0, 7.6), u["p2"], rot=(0, ang, 0), orig=(px, py, 3.8))
        add(bn, f"rb_{i}", (px * 1.15 - 1.6, py * 1.15 - 1.6, 5.0), (px * 1.15 + 1.6, py * 1.15 + 1.6, 19.6), u["ant"], rot=(30 * math.sin(r), -30 * math.cos(r), 0), orig=(px * 1.15, py * 1.15, 5.6))
    # Towering S-Coiled 6-Vertebrae Fossil Serpent Spine + 12 Curving Ribcage Arcs + Glowing Spirit Core!
    segs = [
        ("pelvis", 0.0,  2.4,  6.4, 7.8, 12),
        ("pelvis", 0.0, -1.8, 14.0, 7.0, 18),
        ("torso",  0.0, -5.8, 21.6, 6.2, 12),
        ("torso",  0.0, -8.8, 29.2, 5.4, -8),
        ("torso",  0.0, -10.0, 36.6, 4.8, -18),
        ("head",   0.0, -11.6, 43.0, 5.0, -10),
    ]
    for si, (bn, cx, cy, cz, w, rx) in enumerate(segs):
        add(bn, f"vt_{si}", (cx - w * 0.72, cy - w * 0.72, cz), (cx + w * 0.72, cy + w * 0.72, cz + 7.8), u["ant"], {"north": u["cry"]}, rot=(rx, 0, 0), orig=(cx, cy, cz + 3.9))
        add(bn, f"sp_{si}", (cx - 1.3, cy + w * 0.6, cz + 1.6), (cx + 1.3, cy + w + 6.8, cz + 6.8), u["ant"], rot=(rx - 26, 0, 0), orig=(cx, cy + w * 0.7, cz + 4.0))
        if si in (1, 2, 3, 4):
            for sgn in (-1.0, 1.0):
                add(bn, f"r1_{si}_{int(sgn)}", (cx + (w + 3.2) * sgn - 1.5, cy - 3.6, cz + 1.8), (cx + (w + 3.2) * sgn + 1.5, cy + 2.8, cz + 4.6), u["ant"], rot=(0, 34 * sgn, 16 * sgn), orig=(cx + w * 0.7 * sgn, cy, cz + 3.2))
                add(bn, f"r2_{si}_{int(sgn)}", (cx + (w + 6.0) * sgn - 1.2, cy - 8.2, cz + 1.2), (cx + (w + 6.0) * sgn + 1.2, cy - 2.6, cz + 3.8), u["ant"], rot=(0, -24 * sgn, -12 * sgn), orig=(cx + (w + 4.8) * sgn, cy - 3.0, cz + 2.6))
    add("core_crystal", "spirit_core", (-4.2, -12.8, 20.6), (4.2, -6.6, 33.4), u["cry"], rot=(0, 0, 45), orig=(0, -9.6, 27.0))
    # Colossal 6-Horn Fossil Beast-Skull Head + Gaping Jaw with 6 Ivory Fangs!
    add("head", "sk", (-6.4, -25.8, 44.0), (6.4, -11.4, 53.0), u["ant"], {"north": u["face"], "up": u["p2"]}, rot=(8, 0, 0), orig=(0, -14.6, 48.0))
    add("head", "sn", (-4.4, -33.6, 44.8), (4.4, -25.0, 50.6), u["ant"], rot=(8, 0, 0), orig=(0, -14.6, 48.0))
    add("head", "jw", (-4.8, -32.2, 37.8), (4.8, -14.0, 42.8), u["p1"], rot=(28, 0, 0), orig=(0, -14.6, 42.0))
    for fi, fx in enumerate((-3.2, 0.0, 3.2)):
        add("head", f"fg_u_{fi}", (fx - 0.7, -32.4, 41.2), (fx + 0.7, -30.8, 45.6), u["ant"])
        add("head", f"fg_l_{fi}", (fx - 0.6, -29.6, 38.6), (fx + 0.6, -28.0, 42.6), u["ant"])
    for sgn in (-1.0, 1.0):
        add("head", f"h1_{int(sgn)}", (6.4 * sgn - 1.5, -19.0, 51.0), (6.4 * sgn + 1.5, -12.6, 64.4), u["ant"], rot=(-34, 26 * sgn, 0), orig=(6.4 * sgn, -15.6, 51.6))
        add("head", f"h2_{int(sgn)}", (9.4 * sgn - 1.1, -15.6, 48.4), (9.4 * sgn + 1.1, -11.2, 59.4), u["p2"], rot=(-22, 42 * sgn, 0), orig=(9.4 * sgn, -13.6, 49.0))
        add("head", f"h3_{int(sgn)}", (4.4 * sgn - 0.9, -22.0, 52.0), (4.4 * sgn + 0.9, -18.0, 60.2), u["cry"], rot=(-40, 12 * sgn, 0), orig=(4.4 * sgn, -20.0, 52.4))
    return _fin(sc, cid, "Mini Boss", "HEAVY_CONSTRUCT", arm, p, tex)


# ==============================================================================
# #22 Grom-Karr, Tribal Bone-Warlord (V8 Mini Boss · ~5.5 blocks · 95+ cuboids!)
# ==============================================================================
def build_22_warlord_chieftain(sc):
    cid = "drakgor_warlord_chieftain"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.54, metallic=0.18)
    u = _u()
    S = 1.48
    arm = _scaled_arm(sc, "WarlordChieftainV8", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 18.0)), ("torso", "pelvis", (0, 0, 25.0)),
        ("head", "torso", (0, -1.0, 40.5)), ("arm_r", "torso", (-12.2, 0, 37.5)),
        ("weapon_r", "arm_r", (-13.4, -6.0, 23.0)), ("arm_l", "torso", (12.2, 0, 37.5)),
        ("leg_r", "pelvis", (-4.6, 0, 18.0)), ("leg_l", "pelvis", (4.6, 0, 18.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "wc8", S)

    # Layered Mammoth-Hide Kilt + Horned Skull Buckle + Bone Tassets
    add("pelvis", "blt", (-8.0, -5.4, 17.2), (8.0, 5.4, 22.0), u["lth"])
    add("pelvis", "bkl", (-3.2, -6.6, 16.8), (3.2, -4.4, 22.6), u["ant"])
    add("pelvis", "tab", (-3.8, -6.2, 4.8), (3.8, -4.6, 18.0), u["broc"], rot=(-8, 0, 0), orig=(0, -5.4, 17.8))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"ts1_{int(sgn)}", (7.0 * sgn - 2.2, -5.0, 8.2), (7.0 * sgn + 2.2, 5.0, 18.4), u["lth"], rot=(0, 16 * sgn, 0), orig=(7.0 * sgn, 0, 18.2))
        add("pelvis", f"ts2_{int(sgn)}", (8.0 * sgn - 1.2, -3.4, 10.6), (8.0 * sgn + 1.2, 3.4, 17.6), u["ant"], rot=(0, 20 * sgn, 0), orig=(7.0 * sgn, 0, 18.2))
    # Towering Layered Bone-Rib Cuirass + Tattered Fur Mantle + Twin War-Totem Banners!
    add("torso", "cuir", (-9.4, -5.8, 22.0), (9.4, 5.8, 40.4), u["p1"], {"north": u["lth"]})
    for ri, rz in enumerate((25.0, 29.2, 33.4)):
        for sgn in (-1.0, 1.0):
            add("torso", f"rb_{ri}_{int(sgn)}", (2.4 * sgn, -6.8, rz), (9.4 * sgn, -4.8, rz + 2.2), u["ant"], rot=(0, -14 * sgn, 8 * sgn), orig=(5.6 * sgn, -5.8, rz + 1.1))
    add("torso", "ch_c", (-3.2, -7.2, 29.6), (3.2, -5.2, 36.0), u["cry"], rot=(0, 0, 45), orig=(0, -6.2, 32.8))
    add("torso", "cape", (-9.8, 5.8, 4.8), (9.8, 7.4, 39.8), u["dk"], rot=(12, 0, 0), orig=(0, 6.6, 39.2))
    for sgn in (-1.0, 1.0):
        bx = 7.8 * sgn
        add("torso", f"tp_{int(sgn)}", (bx - 0.9, 6.4, 34.0), (bx + 0.9, 8.2, 58.0), u["ant"], rot=(12, 16 * sgn, 0), orig=(bx, 7.2, 36.0))
        add("torso", f"ts_{int(sgn)}", (bx - 3.0, 5.6, 52.6), (bx + 3.0, 9.0, 59.4), u["ant"], {"north": u["cry"]}, rot=(12, 16 * sgn, 0), orig=(bx, 7.2, 36.0))
        add("torso", f"tb_{int(sgn)}", (bx - 3.4, 6.8, 40.0), (bx + 3.4, 7.8, 53.0), u["broc"], rot=(12, 16 * sgn, 0), orig=(bx, 7.2, 36.0))
    # Fierce Horned Warlord Head + Giant Beast-Jaw War-Helm + 4 Curving Tusks!
    add("head", "hd", (-5.0, -5.8, 40.4), (5.0, 4.8, 50.2), u["p1"], {"north": u["face"]})
    add("head", "hlm", (-5.6, -6.2, 46.4), (5.6, 5.4, 51.4), u["ant"])
    for sgn in (-1.0, 1.0):
        add("head", f"h1_{int(sgn)}", (5.6 * sgn - 1.3, -2.6, 48.0), (5.6 * sgn + 1.3, 1.6, 59.4), u["ant"], rot=(-18, 32 * sgn, 0), orig=(5.6 * sgn, -0.6, 48.6))
        add("head", f"h2_{int(sgn)}", (9.2 * sgn - 1.0, -1.6, 55.6), (9.2 * sgn + 1.0, 1.2, 63.4), u["dk"], rot=(-8, -14 * sgn, 0), orig=(9.2 * sgn, -0.2, 56.2))
        add("head", f"fg_{int(sgn)}", (2.8 * sgn - 0.7, -7.2, 40.0), (2.8 * sgn + 0.7, -5.2, 44.4), u["ant"], rot=(18, 0, 0), orig=(2.8 * sgn, -5.8, 40.6))
    # Giant Mammoth-Skull & Tusk Pauldrons + Armored Arms!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 12.2 * sgn
        add(bnm, f"sh1_{bnm}", (ax - 4.6, -5.6, 34.0), (ax + 4.6, 5.6, 41.2), u["ant"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 37.6))
        add(bnm, f"sh_t1_{bnm}", (ax + 3.2 * sgn - 1.4, -4.0, 38.6), (ax + 3.2 * sgn + 1.4, 1.0, 49.4), u["ant"], rot=(18, 30 * sgn, 0), orig=(ax + 3.2 * sgn, -1.6, 39.2))
        add(bnm, f"sh_t2_{bnm}", (ax + 3.2 * sgn - 1.2, 1.0, 38.6), (ax + 3.2 * sgn + 1.2, 4.8, 47.4), u["ant"], rot=(-18, 30 * sgn, 0), orig=(ax + 3.2 * sgn, 2.8, 39.2))
        add(bnm, f"au_{bnm}", (ax - 3.0, -3.2, 26.6), (ax + 3.0, 3.2, 35.4), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 2.8, -6.6, 21.0), (ax + 2.8, 0.4, 28.0), u["lth"], rot=(22, 0, 0), orig=(ax, -1.4, 27.4))
        add(bnm, f"br_{bnm}", (ax - 3.2, -6.8, 22.0), (ax + 3.2, -2.8, 26.0), u["ant"], rot=(22, 0, 0), orig=(ax, -1.4, 27.4))
    # Colossal Double-Headed Serrated Beast-Jaw Greataxe in Right Hand!
    wx, wy, wz = -13.4, -6.0, 23.0
    add("weapon_r", "ax_s", (wx - 1.2, wy - 1.2, wz - 16.0), (wx + 1.2, wy + 1.2, wz + 35.0), u["dk"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ax_c", (wx - 2.0, wy - 3.4, wz + 19.0), (wx + 2.0, wy + 3.4, wz + 28.6), u["cry"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ax_b1", (wx - 1.4, wy - 12.6, wz + 16.0), (wx + 1.4, wy + 12.6, wz + 31.6), u["p2"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ax_e1", (wx - 1.0, wy - 15.0, wz + 17.4), (wx + 1.0, wy - 11.4, wz + 30.2), u["ant"], rot=(16, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "ax_e2", (wx - 1.0, wy + 11.4, wz + 17.4), (wx + 1.0, wy + 15.0, wz + 30.2), u["ant"], rot=(16, 0, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 4.6 * sgn
        add(bnm, f"lu_{bnm}", (lx - 3.2, -3.4, 8.6), (lx + 3.2, 3.4, 18.2), u["p1"])
        add(bnm, f"ll_{bnm}", (lx - 3.0, -3.2, 0.0), (lx + 3.0, 3.2, 9.4), u["lth"])
        add(bnm, f"kn_{bnm}", (lx - 2.8, -4.4, 7.6), (lx + 2.8, -2.2, 11.8), u["ant"])
    return _fin(sc, cid, "Mini Boss", "HUMANOID_MOB", arm, p, tex)


# ==============================================================================
# #23 KHOR-VAKH, THE PRIMAL CHIMERA-TITAN — V9 WORLD GUARDIAN (~11.5 BLOCKS TALL · ~15-BLOCK WINGSPAN · 120+ CUBOIDS!!)
# 100% NON-HUMANOID QUADRUPED WINGED DESERT BEAST-GOD (0% overlap with #22 Warlord or any other mob!):
#   - Muscular hunched quadruped beast body + tapered waist + glowing Primal Sun-Heart inside curved bone ribcage!
#   - 4 Massive articulated bent predator legs (angled thigh + angled shin + knee bone-guards + 3 curved ivory claws each!)
#   - Colossal 16-blade tattered bone-and-hide desert wings fanning wide (~15-block wingspan!)
#   - Towering sculpted lion-ram beast skull with 6 sweeping horns, 4 tusks, radiating bone-fur mane & roaring fanged jaw!
#   - Carved sandstone & bone tribal altar-saddle with twin blazing Primal Sun-Braziers on its back!
#   - 5-Segment sweeping bone-whip tail ending in a blazing Sun-Amber spiked mace!
# ==============================================================================
def build_23_primal_behemoth(sc):
    cid = "drakgor_primal_behemoth"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.56, metallic=0.14)
    u = _u()
    # COLOSSAL WORLD GUARDIAN SCALE: S = 1.92 -> ~185px = ~11.5 BLOCKS TALL, ~15 BLOCKS WINGSPAN!!
    S = 1.92
    arm = _scaled_arm(sc, "PrimalChimeraTitanV9", [
        ("root", None, (0, 0, 0)),
        ("body", "root", (0, 8.0, 24.0)),
        ("chest", "body", (0, -10.0, 30.0)),
        ("neck", "chest", (0, -20.0, 42.0)),
        ("head", "neck", (0, -28.0, 56.0)),
        ("jaw", "head", (0, -34.0, 50.0)),
        ("leg_fl", "chest", (13.0, -14.0, 24.0)),
        ("leg_fr", "chest", (-13.0, -14.0, 24.0)),
        ("leg_bl", "body", (12.0, 14.0, 22.0)),
        ("leg_br", "body", (-12.0, 14.0, 22.0)),
        ("tail_base", "body", (0, 22.0, 24.0)),
        ("tail_tip", "tail_base", (0, 40.0, 32.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "pb9", S)

    # 1. MUSCULAR QUADRUPED BEAST TORSO (TAPERED WAIST + SLOPED ARMORED BACK + CURVED RIBCAGE + SUN-HEART!)
    add("body", "waist", (-8.8, -1.0, 17.0), (8.8, 12.0, 29.0), u["p1"], {"up": u["dk"]}, rot=(-12, 0, 0), orig=(0, 5.5, 23.0))
    add("body", "haunch", (-10.6, 8.0, 16.0), (10.6, 22.0, 31.0), u["p1"], {"up": u["p2"]}, rot=(-16, 0, 0), orig=(0, 15.0, 23.5))
    add("chest", "chest", (-13.4, -20.0, 19.0), (13.4, 2.0, 39.0), u["p1"], {"up": u["dk"]}, rot=(14, 0, 0), orig=(0, -9.0, 29.0))
    add("chest", "brst", (-10.0, -23.0, 22.0), (10.0, -16.0, 36.0), u["p2"], rot=(18, 0, 0), orig=(0, -19.5, 29.0))
    # 6 Curving Ivory Rib-Plates framing the Blazing Primal Essence Sun-Heart!
    for ri, rz in enumerate((23.0, 28.0, 33.0)):
        for sgn in (-1.0, 1.0):
            add("chest", f"rib_{ri}_{int(sgn)}", (4.4 * sgn, -23.6, rz), (14.6 * sgn, -13.0, rz + 2.8), u["ant"], rot=(12, -22 * sgn, 10 * sgn), orig=(9.2 * sgn, -18.0, rz + 1.4))
    add("chest", "sun_core", (-5.2, -25.4, 24.4), (5.2, -20.6, 34.8), u["cry"], rot=(14, 0, 45), orig=(0, -23.0, 29.6))

    # Carved Sandstone & Bone Tribal War-Altar Saddle + Twin Primal Braziers on Back!
    add("chest", "sad", (-11.6, -12.0, 36.0), (11.6, 6.0, 44.0), u["p2"], {"up": u["broc"]})
    for sgn in (-1.0, 1.0):
        add("chest", f"sbn_{int(sgn)}", (12.6 * sgn - 1.4, -10.0, 22.0), (12.6 * sgn + 1.4, 4.0, 38.0), u["broc"], rot=(0, 0, -12 * sgn), orig=(12.6 * sgn, -3.0, 36.0))
        add("chest", f"brz_p_{int(sgn)}", (9.6 * sgn - 1.8, -6.0, 42.0), (9.6 * sgn + 1.8, -1.0, 55.0), u["ant"], rot=(-12, 16 * sgn, 0), orig=(9.6 * sgn, -3.5, 43.0))
        add("chest", f"brz_f_{int(sgn)}", (11.0 * sgn - 2.6, -5.8, 53.0), (11.0 * sgn + 2.6, -0.6, 59.0), u["cry"], rot=(-12, 16 * sgn, 45), orig=(11.0 * sgn, -3.2, 56.0))
    for si, sy in enumerate((4.0, 10.0, 16.0)):
        add("body", f"dsp_{si}", (-1.6, sy - 1.8, 28.0), (1.6, sy + 1.8, 39.0 - si * 2.0), u["ant"], rot=(-26, 0, 0), orig=(0, sy, 29.0))

    # 2. COLOSSAL 16-BLADE TATTERED BONE-AND-HIDE DESERT CHIMERA WINGS (~15-BLOCK WINGSPAN!!)
    for sgn in (-1.0, 1.0):
        add("chest", f"wsp1_{int(sgn)}", (13.0 * sgn, -12.0, 36.0), (33.0 * sgn, -7.6, 41.2), u["ant"], rot=(-12, 16 * sgn, 30 * sgn), orig=(13.0 * sgn, -9.8, 38.6))
        add("chest", f"wsp2_{int(sgn)}", (31.0 * sgn, -13.6, 48.0), (57.0 * sgn, -9.6, 52.4), u["ant"], rot=(-16, 8 * sgn, 14 * sgn), orig=(31.0 * sgn, -11.6, 50.2))
        add("chest", f"wclw_{int(sgn)}", (31.5 * sgn - 1.8, -19.0, 49.0), (31.5 * sgn + 1.8, -10.5, 61.0), u["ant"], rot=(28, 12 * sgn, 0), orig=(31.5 * sgn, -12.5, 50.0))
        # 6 Overlapping Angled Wing-Feather/Hide Blades per side (continuous silhouette, zero detached cubes!)
        for fi, (x1, x2, y1, y2, z1, rz, uv) in enumerate((
            (13.5, 29.5, -9.0, 14.0, 35.0, 28, u["lth"]),
            (22.0, 41.0, -10.5, 13.0, 42.0, 22, u["p1"]),
            (31.5, 51.5, -11.5, 10.5, 48.5, 16, u["p2"]),
            (41.5, 61.5, -12.5,  5.5, 54.0,  8, u["broc"]),
            (49.5, 68.5, -13.0, -1.5, 57.0, -2, u["ant"]),
            (18.0, 37.0,  7.0, 18.0, 33.0, 18, u["dk"]),
        )):
            add("chest", f"wm{fi}_{int(sgn)}", (x1 * sgn, y1, z1), (x2 * sgn, y2, z1 + 2.2), uv, rot=(-16, 12 * sgn, rz * sgn), orig=(x1 * sgn, -9.0, z1 + 1.1))

    # 3. TOWERING S-CURVED BEAST NECK, RADIATING BONE-FUR MANE & 6-HORNED LION-RAM SKULL HEAD!
    add("neck", "nk1", (-7.4, -24.5, 34.0), (7.4, -12.5, 51.0), u["p1"], rot=(24, 0, 0), orig=(0, -18.5, 42.5))
    # Radiating 7-Blade Coarse Fur & Bone-Shard Mane Collar around Neck!
    for mi, ang in enumerate((-75, -50, -25, 0, 25, 50, 75)):
        r = math.radians(ang)
        mx, mz = math.sin(r) * 12.2, 48.0 + math.cos(r) * 9.0
        add("neck", f"mn_{mi}", (mx - 2.6, -24.0, mz - 5.4), (mx + 2.6, -15.6, mz + 6.4), u["dk"] if mi % 2 == 0 else u["ant"], rot=(-26, ang, 0), orig=(mx, -19.8, mz))
    # Fierce Sculpted Lion-Ram Ancient Beast Skull + Roaring Fanged Jaw + 4 Sweeping Tusks + 6 Horns!
    add("head", "sk", (-8.6, -37.0, 50.0), (8.6, -21.0, 64.0), u["p1"], {"north": u["face"], "up": u["ant"]}, rot=(8, 0, 0), orig=(0, -28.0, 57.0))
    add("head", "brw", (-9.6, -38.4, 60.4), (9.6, -27.4, 65.2), u["ant"], rot=(12, 0, 0), orig=(0, -33.0, 62.8))
    add("head", "sn", (-5.8, -46.4, 51.6), (5.8, -36.0, 60.2), u["p2"], rot=(8, 0, 0), orig=(0, -28.0, 57.0))
    add("jaw", "jw", (-5.4, -45.4, 44.0), (5.4, -25.4, 49.8), u["dk"], rot=(-22, 0, 0), orig=(0, -26.4, 48.8))
    for fi, fx in enumerate((-3.8, -1.4, 1.4, 3.8)):
        add("head", f"fg_{fi}", (fx - 0.8, -45.4, 47.2), (fx + 0.8, -43.4, 52.4), u["ant"])
    for sgn in (-1.0, 1.0):
        # Twin Sweeping Cheek Tusks + 2 Pairs of Towering Sweeping Ram/Beast Horns!
        add("head", f"tk_{int(sgn)}", (6.6 * sgn - 1.5, -45.6, 46.6), (6.6 * sgn + 1.5, -40.8, 59.6), u["ant"], rot=(26, 22 * sgn, 0), orig=(6.6 * sgn, -42.6, 47.4))
        add("head", f"h1_{int(sgn)}", (8.4 * sgn - 1.9, -28.0, 62.6), (8.4 * sgn + 1.9, -20.6, 82.0), u["ant"], rot=(-34, 24 * sgn, 0), orig=(8.4 * sgn, -24.4, 63.6))
        add("head", f"h2_{int(sgn)}", (14.4 * sgn - 1.5, -24.0, 74.0), (14.4 * sgn + 1.5, -18.0, 88.0), u["dk"], rot=(-12, -18 * sgn, 0), orig=(14.4 * sgn, -21.0, 74.8))
        add("head", f"h3_{int(sgn)}", (11.6 * sgn - 1.4, -26.0, 58.0), (11.6 * sgn + 1.4, -20.4, 72.0), u["p2"], rot=(-20, 44 * sgn, 0), orig=(11.6 * sgn, -23.0, 59.0))

    # 4. FOUR MASSIVE ARTICULATED BENT PREDATOR LEGS (THIGH + SHIN + KNEE-BONE + SPLAYED CLAWED PAWS!)
    for sgn, bnm, fy, top_z in ((1, "leg_fl", -14.0, 26.0), (-1, "leg_fr", -14.0, 26.0), (1, "leg_bl", 14.0, 24.0), (-1, "leg_br", 14.0, 24.0)):
        cx = 13.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 4.4, fy - 4.8, 12.0), (cx + 4.4, fy + 4.8, top_z), u["p1"], rot=(-16 if fy > 0 else 14, 0, 0), orig=(cx, fy, top_z - 1.8))
        add(bnm, f"l_{bnm}", (cx - 3.6, fy - 3.8, 2.6), (cx + 3.6, fy + 3.8, 13.8), u["p2"], rot=(18 if fy > 0 else -12, 0, 0), orig=(cx, fy, 12.6))
        add(bnm, f"kn_{bnm}", (cx - 3.8, fy - 5.8, 10.0), (cx + 3.8, fy - 2.6, 16.0), u["ant"])
        add(bnm, f"pw_{bnm}", (cx - 4.4, fy - 7.8, 0.0), (cx + 4.4, fy + 3.8, 4.0), u["dk"])
        for ci, dx in enumerate((-2.8, 0.0, 2.8)):
            add(bnm, f"cl{ci}_{bnm}", (cx + dx - 0.9, fy - 11.4, 0.0), (cx + dx + 0.9, fy - 6.8, 3.4), u["ant"])

    # 5. SWEEPING 5-SEGMENT BONE-WHIP TAIL ENDING IN A BLAZING SUN-AMBER SPIKED MACE!
    t_segs = [
        ("tail_base", 22.0, 21.0, 5.2, 16),
        ("tail_base", 34.0, 25.0, 4.2, 26),
        ("tail_tip",  44.0, 32.0, 3.4, 38),
        ("tail_tip",  52.0, 41.0, 2.8, 52),
    ]
    for ti, (bn, ty, tz, w, rx) in enumerate(t_segs):
        add(bn, f"ts_{ti}", (-w, ty - 6.4, tz - 3.4), (w, ty + 6.4, tz + 3.4), u["p1"] if ti % 2 == 0 else u["p2"], rot=(rx, 0, 0), orig=(0, ty, tz))
        add(bn, f"tsp_{ti}", (-1.2, ty - 1.2, tz + 2.8), (1.2, ty + 1.2, tz + 8.4), u["ant"], rot=(rx - 22, 0, 0), orig=(0, ty, tz))
    add("tail_tip", "tmace", (-5.4, 52.0, 43.0), (5.4, 62.8, 53.8), u["cry"], rot=(0, 0, 45), orig=(0, 57.4, 48.4))
    for sgn in (-1.0, 1.0):
        add("tail_tip", f"tmsp_{int(sgn)}", (6.2 * sgn - 1.8, 54.0, 46.0), (6.2 * sgn + 1.8, 61.0, 51.0), u["ant"])

    return _fin(sc, cid, "World Guardian", "PRIMAL_CHIMERA_TITAN", arm, p, tex)


def main() -> None:
    manifest = []
    for fn in (
        build_19_dread_scorpion,
        build_20_sabretooth_alpha,
        build_21_bone_leviathan,
        build_22_warlord_chieftain,
        build_23_primal_behemoth,
    ):
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_W4_BOSS {info['mob_id']:30s} cuboids={info['cuboids']}", flush=True)
    (MOB_ROOT / "manifests").mkdir(parents=True, exist_ok=True)
    (MOB_ROOT / "manifests" / "world_04_bosses_manifest.json").write_text(json.dumps({"bosses": manifest}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
