"""
ASHEN REALMS: THE ETERNAL TOWER - World 04 (DRAK'GOR — Primal Tribal Fantasy)
Builds ALL 12 V8 MASTERCRAFT Normal Mobs (#01-#12) in Blender 5.3.1:
  Materials: Sun-bleached beastbone, curving tusks/fangs, coarse beast hide/fur,
             weathered desert sandstone, scorpion chitin, ochre tribal war-paint!
  Detail Target: 42-65 sculpted cuboids per mob (articulated legs, layered crests,
                 fangs, claws, bone-trophies, tattered hides, carved sandstone).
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
    from drakgor_v10_detail_pass import apply_v10_details  # noqa: E402
    mat = parts[0].data.materials[0]
    apply_v10_details(sc, cid, arm, parts, mat, _u(), add_angled_cuboid)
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


# #01 Bone-Mask Dune Hyena — Hunched Desert Predator with Cracked Beast-Skull Mask & Bristled Mane!
def build_01_dune_hyena(sc):
    cid = "drakgor_dune_hyena"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.68, metallic=0.06)
    u = _u()
    arm = create_armature(sc, "DuneHyenaV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 3.5, 11.5)), ("chest", "body", (0, -4.5, 14.0)),
        ("neck", "chest", (0, -9.5, 16.0)), ("head", "neck", (0, -14.0, 17.5)), ("jaw", "head", (0, -17.0, 14.5)),
        ("leg_fl", "chest", (4.4, -6.5, 12.5)), ("leg_fr", "chest", (-4.4, -6.5, 12.5)),
        ("leg_bl", "body", (4.0, 6.5, 10.5)), ("leg_br", "body", (-4.0, 6.5, 10.5)),
        ("tail_base", "body", (0, 10.0, 10.8)), ("tail_tip", "tail_base", (0, 16.5, 8.8)),
    ])
    p, add = _adder(sc, arm, mat, "dh")
    # Sloped hyena torso + layered ribcage straps + bristled dorsal mane
    add("body", "pelv", (-3.8, -0.5, 8.2), (3.8, 10.2, 14.4), u["p1"], {"up": u["dk"]}, rot=(-14, 0, 0), orig=(0, 4.8, 11.4))
    add("chest", "chest", (-4.8, -9.2, 9.6), (4.8, 0.4, 17.8), u["p1"], {"up": u["dk"], "north": u["lth"]}, rot=(10, 0, 0), orig=(0, -4.4, 13.6))
    add("chest", "har1", (-5.1, -6.4, 10.4), (5.1, -4.0, 17.2), u["broc"], rot=(10, 0, 0), orig=(0, -4.4, 13.6))
    for i, sy in enumerate((-8.2, -5.0, -1.8, 1.4, 4.6, 7.6)):
        h = 22.4 - i * 1.1
        add("chest" if i < 3 else "body", f"mn_{i}", (-1.1, sy - 1.2, 16.0 - i * 0.7), (1.1, sy + 1.2, h), u["dk"] if i % 2 == 0 else u["ant"], rot=(-26, 0, 0), orig=(0, sy, 16.0 - i * 0.7))
    # Rib-bone trophy guards on flanks
    for sgn in (-1.0, 1.0):
        for ri, ry in enumerate((-6.2, -3.2, -0.2)):
            add("chest", f"rb_{int(sgn)}_{ri}", (4.6 * sgn - 0.6, ry - 0.8, 11.2), (4.6 * sgn + 0.6, ry + 0.8, 16.4), u["ant"], rot=(0, 18 * sgn, 0), orig=(4.6 * sgn, ry, 13.8))
    # Muscular neck + bleached skull mask + jaws + 4 curved fangs + notched ears + bone horns
    add("neck", "nk", (-3.2, -13.0, 13.0), (3.2, -7.8, 18.8), u["p1"], rot=(18, 0, 0), orig=(0, -10.4, 15.8))
    add("head", "sk", (-3.6, -18.8, 14.6), (3.6, -11.4, 20.6), u["ant"], {"north": u["face"], "up": u["ant"]})
    add("head", "sn", (-2.4, -23.4, 15.0), (2.4, -18.4, 18.4), u["ant"])
    add("head", "brw", (-3.9, -19.2, 19.2), (3.9, -14.8, 21.2), u["p2"], rot=(10, 0, 0), orig=(0, -17.0, 20.0))
    add("jaw", "jw", (-2.1, -22.6, 12.6), (2.1, -16.0, 15.0), u["dk"], rot=(-18, 0, 0), orig=(0, -16.4, 14.4))
    for sgn in (-1.0, 1.0):
        add("head", f"fg_{int(sgn)}", (1.6 * sgn - 0.4, -22.8, 13.4), (1.6 * sgn + 0.4, -21.8, 15.6), u["ant"])
        add("head", f"er_{int(sgn)}", (3.2 * sgn - 0.8, -14.0, 19.8), (3.2 * sgn + 0.8, -11.6, 25.2), u["dk"], rot=(-20, 20 * sgn, 0), orig=(3.2 * sgn, -12.8, 20.2))
        add("head", f"hr_{int(sgn)}", (2.4 * sgn - 0.6, -15.6, 20.0), (2.4 * sgn + 0.6, -13.8, 24.4), u["ant"], rot=(-34, 16 * sgn, 0), orig=(2.4 * sgn, -14.6, 20.4))
    # 4 Articulated digitigrade predator legs (thigh + shin + paw + claws)
    for sgn, bnm, fy, top_z in ((1, "leg_fl", -6.5, 13.4), (-1, "leg_fr", -6.5, 13.4), (1, "leg_bl", 6.5, 11.4), (-1, "leg_br", 6.5, 11.4)):
        cx = 4.4 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.6, fy - 1.8, 6.0), (cx + 1.6, fy + 1.8, top_z), u["p1"], rot=(-14 if fy > 0 else 10, 0, 0), orig=(cx, fy, top_z - 1.0))
        add(bnm, f"l_{bnm}", (cx - 1.2, fy - 1.2, 1.0), (cx + 1.2, fy + 1.4, 6.8), u["dk"], rot=(16 if fy > 0 else -8, 0, 0), orig=(cx, fy, 6.2))
        add(bnm, f"pw_{bnm}", (cx - 1.5, fy - 2.8, 0.0), (cx + 1.5, fy + 1.4, 1.6), u["hoof"])
        add(bnm, f"cl_{bnm}", (cx - 1.2, fy - 3.8, 0.0), (cx + 1.2, fy - 2.4, 1.1), u["ant"])
    add("tail_base", "t1", (-1.4, 9.6, 9.2), (1.4, 16.8, 12.2), u["p1"], rot=(-22, 0, 0), orig=(0, 10.0, 10.8))
    add("tail_tip", "t2", (-1.8, 15.8, 6.6), (1.8, 22.8, 10.2), u["dk"], rot=(-12, 0, 0), orig=(0, 16.4, 8.8))
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #02 Sand-Blade Desert Mantis — Tall Slender Praying-Mantis Predator with Twin Bone-Scythe Forearms! (0% overlap with #19 Scorpion!)
def build_02_dune_mantis(sc):
    cid = "drakgor_dune_mantis"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.14)
    u = _u()
    arm = create_armature(sc, "DuneMantisV9", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 12.0)), ("chest", "body", (0, -3.5, 18.0)),
        ("neck", "chest", (0, -6.5, 24.5)), ("head", "neck", (0, -9.0, 29.0)), ("jaw", "head", (0, -11.0, 26.5)),
        ("leg_fl", "chest", (4.5, -6.0, 21.0)), ("leg_fr", "chest", (-4.5, -6.0, 21.0)),
        ("leg_bl", "body", (5.5, 3.0, 12.0)), ("leg_br", "body", (-5.5, 3.0, 12.0)),
        ("tail_base", "body", (0, 10.0, 12.5)), ("tail_tip", "tail_base", (0, 18.0, 15.0)),
    ])
    p, add = _adder(sc, arm, mat, "dm")
    # Tapered 3-segment curved mantis abdomen + folded angled leaf-wing cases (zero flat box!)
    add("body", "ab1", (-3.2, -1.0, 9.8), (3.2, 6.4, 14.6), u["p1"], {"up": u["p2"]}, rot=(-12, 0, 0), orig=(0, 2.8, 12.2))
    add("tail_base", "ab2", (-4.0, 5.4, 10.6), (4.0, 13.6, 15.8), u["p2"], {"up": u["gld"]}, rot=(14, 0, 0), orig=(0, 9.5, 13.2))
    add("tail_tip", "ab3", (-2.6, 12.6, 12.6), (2.6, 20.4, 16.8), u["p1"], rot=(24, 0, 0), orig=(0, 16.5, 14.6))
    for sgn in (-1.0, 1.0):
        add("body", f"wg_{int(sgn)}", (1.4 * sgn, 0.0, 13.8), (5.0 * sgn, 16.4, 16.0), u["broc"], rot=(12, 10 * sgn, -16 * sgn), orig=(2.0 * sgn, 2.0, 14.8))
        add("tail_tip", f"cer_{int(sgn)}", (1.8 * sgn - 0.5, 19.8, 15.0), (1.8 * sgn + 0.5, 25.0, 17.4), u["ant"], rot=(28, 18 * sgn, 0), orig=(1.8 * sgn, 20.0, 16.0))
    # Tall slender angled mantis prothorax + dorsal bone-spine crest!
    add("chest", "th1", (-2.2, -5.8, 13.4), (2.2, 0.4, 21.6), u["p1"], {"north": u["gld"]}, rot=(24, 0, 0), orig=(0, -2.8, 17.4))
    add("neck", "th2", (-1.8, -9.0, 20.6), (1.8, -4.0, 28.6), u["p2"], rot=(18, 0, 0), orig=(0, -6.5, 24.6))
    for si, sz in enumerate((16.5, 20.5, 24.5)):
        add("chest" if si < 2 else "neck", f"sp_{si}", (-0.6, -1.6 - si * 2.0, sz), (0.6, 1.4 - si * 2.0, sz + 3.0), u["ant"], rot=(-28, 0, 0), orig=(0, -0.5 - si * 2.0, sz + 1.0))
    # Sculpted Triangular Mantis Head + Bulging Compound Eyes + Long Sweeping Antennae!
    add("head", "hd", (-3.4, -12.6, 27.6), (3.4, -7.2, 32.0), u["p1"], {"north": u["face"]}, rot=(12, 0, 0), orig=(0, -9.8, 29.8))
    add("jaw", "mn", (-2.0, -13.0, 24.8), (2.0, -8.4, 28.0), u["ant"], rot=(-12, 0, 0), orig=(0, -10.4, 27.0))
    for sgn in (-1.0, 1.0):
        add("head", f"ey_{int(sgn)}", (3.6 * sgn - 1.2, -12.4, 29.2), (3.6 * sgn + 1.2, -8.8, 32.4), u["cry"], rot=(0, 16 * sgn, 14 * sgn), orig=(3.4 * sgn, -10.6, 30.8))
        add("head", f"an1_{int(sgn)}", (2.0 * sgn - 0.4, -12.8, 31.8), (2.0 * sgn + 0.4, -10.4, 41.2), u["ant"], rot=(-22, 20 * sgn, 0), orig=(2.0 * sgn, -11.4, 32.0))
    # TWIN GIANT ARTICULATED BONE-SCYTHE RAPTORIAL FOREARMS (raised in praying-mantis strike pose!)
    for sgn, bnm in ((1.0, "leg_fl"), (-1.0, "leg_fr")):
        ax = 3.8 * sgn
        add(bnm, f"r1_{bnm}", (ax - 1.0, -11.6, 19.4), (ax + 1.0, -5.0, 22.8), u["p1"], rot=(-18, -16 * sgn, 0), orig=(ax, -5.6, 21.0))
        add(bnm, f"r2_{bnm}", (ax + 1.6 * sgn - 1.1, -18.8, 21.6), (ax + 1.6 * sgn + 1.1, -10.6, 25.0), u["p2"], rot=(28, 12 * sgn, 0), orig=(ax + 1.4 * sgn, -11.2, 22.6))
        add(bnm, f"sc_{bnm}", (ax + 1.8 * sgn - 0.7, -23.6, 13.6), (ax + 1.8 * sgn + 0.7, -17.6, 24.8), u["ant"], rot=(-26, 8 * sgn, 0), orig=(ax + 1.8 * sgn, -18.4, 23.8))
        for ti, tz in enumerate((15.4, 18.2, 21.0)):
            add(bnm, f"st{ti}_{bnm}", (ax + 1.8 * sgn - 0.5, -18.2, tz), (ax + 1.8 * sgn + 0.5, -15.4, tz + 1.2), u["dk"])
    # 4 Tall Multi-Jointed Angled Leaping Mantis Legs!
    for sgn in (-1.0, 1.0):
        for li, (ly, bnm) in enumerate(((0.5, "leg_bl" if sgn > 0 else "leg_br"), (7.0, "leg_bl" if sgn > 0 else "leg_br"))):
            add(bnm, f"fm_{int(sgn)}_{li}", (3.4 * sgn, ly - 0.9, 10.6), (11.6 * sgn, ly + 0.9, 13.0), u["p1"], rot=(0, -14 * sgn if li == 0 else 16 * sgn, 34 * sgn), orig=(3.6 * sgn, ly, 11.8))
            add(bnm, f"tb_{int(sgn)}_{li}", (10.4 * sgn, ly - 0.8, 0.0), (12.6 * sgn, ly + 0.8, 15.6), u["dk"], rot=(0, 0, -16 * sgn), orig=(11.4 * sgn, ly, 15.0))
            add(bnm, f"ft_{int(sgn)}_{li}", (11.0 * sgn, ly - 2.4, 0.0), (14.4 * sgn, ly + 1.0, 1.4), u["ant"])
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #03 Carrion Bone-Crest Vulture — 14-Feather Tattered Desert Scavenger Bird with Skull Collar!
def build_03_bone_vulture(sc):
    cid = "drakgor_bone_vulture"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.62, metallic=0.06)
    u = _u()
    arm = create_armature(sc, "BoneVultureV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 16.0)), ("head", "body", (0, -8.0, 18.5)),
        ("wing_l", "body", (4.0, -1.5, 17.5)), ("wing_r", "body", (-4.0, -1.5, 17.5)),
        ("tail", "body", (0, 8.0, 15.0)), ("leg_l", "body", (2.4, 0.5, 10.5)), ("leg_r", "body", (-2.4, 0.5, 10.5)),
    ])
    p, add = _adder(sc, arm, mat, "bv")
    add("body", "bd", (-4.0, -5.6, 12.2), (4.0, 7.2, 19.2), u["p1"], {"up": u["p2"]}, rot=(-14, 0, 0), orig=(0, 0.8, 15.6))
    # Bleached rib-bone & feather collar ruff
    for i, ang in enumerate((-50, -25, 0, 25, 50)):
        r = math.radians(ang)
        add("body", f"rf_{i}", (math.sin(r) * 4.4 - 1.1, -6.8, 14.8), (math.sin(r) * 4.4 + 1.1, -3.4, 21.2), u["ant"] if i % 2 == 0 else u["p2"], rot=(24, ang, 0), orig=(math.sin(r) * 4.4, -5.2, 16.8))
    add("head", "nk", (-2.0, -9.8, 16.2), (2.0, -5.6, 20.6), u["dk"], rot=(26, 0, 0), orig=(0, -7.6, 18.4))
    add("head", "sk", (-2.8, -14.2, 16.6), (2.8, -8.4, 21.8), u["ant"], {"north": u["face"]})
    add("head", "bk1", (-1.2, -18.2, 17.6), (1.2, -13.8, 20.2), u["gld"], rot=(12, 0, 0), orig=(0, -14.0, 18.8))
    add("head", "bk2", (-0.9, -19.4, 15.4), (0.9, -17.2, 18.4), u["dk"], rot=(42, 0, 0), orig=(0, -17.8, 18.0))
    for sgn in (-1.0, 1.0):
        add("head", f"cr_{int(sgn)}", (2.2 * sgn - 0.6, -11.4, 21.4), (2.2 * sgn + 0.6, -9.0, 25.4), u["ant"], rot=(-28, 18 * sgn, 0), orig=(2.2 * sgn, -10.2, 21.8))
    # 14-Blade Sculpted Tattered Wings (bone wing-spar + 6 stepped feathers per side!)
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"sp1_{bnm}", (4.0 * sgn, -4.6, 17.4), (15.4 * sgn, -2.6, 19.4), u["ant"], rot=(0, -10 * sgn, 16 * sgn), orig=(4.0 * sgn, -3.6, 18.4))
        add(bnm, f"sp2_{bnm}", (14.4 * sgn, -5.4, 19.8), (24.8 * sgn, -3.6, 21.4), u["ant"], rot=(0, -4 * sgn, -8 * sgn), orig=(14.6 * sgn, -4.4, 20.6))
        for fi, (x1, x2, y1, y2, z1, rz, uv) in enumerate((
            (4.4, 12.6, -3.8, 4.6, 17.0, 18, u["p1"]),
            (9.4, 18.2, -4.4, 4.0, 18.4, 10, u["p2"]),
            (14.8, 23.6, -5.0, 2.2, 19.6, -2, u["p1"]),
            (19.6, 28.4, -5.4, -0.4, 19.2, -12, u["dk"]),
            (6.0, 14.8, 3.6, 8.8, 15.8, 12, u["broc"]),
            (12.2, 21.2, 2.8, 7.6, 16.8, 2, u["p2"]),
        )):
            add(bnm, f"f{fi}_{bnm}", (x1 * sgn, y1, z1), (x2 * sgn, y2, z1 + 1.2), uv, rot=(0, -8 * sgn, rz * sgn), orig=(x1 * sgn, -1.0, z1 + 0.6))
    for ti, tang in enumerate((-26, -13, 0, 13, 26)):
        add("tail", f"tl_{ti}", (-1.2, 7.2, 13.6), (1.2, 18.8 if ti == 2 else 15.8, 15.0), u["p1"] if ti % 2 == 0 else u["p2"], rot=(-16, tang, 0), orig=(0, 7.6, 14.4))
    for sgn, bnm in ((1.0, "leg_l"), (-1.0, "leg_r")):
        add(bnm, f"lg_{bnm}", (2.4 * sgn - 0.9, -0.8, 6.2), (2.4 * sgn + 0.9, 1.4, 13.4), u["gld"])
        for ci, dx in enumerate((-0.8, 0.0, 0.8)):
            add(bnm, f"cl{ci}_{bnm}", (2.4 * sgn + dx - 0.3, -2.6, 5.2), (2.4 * sgn + dx + 0.3, -0.4, 6.8), u["ant"], rot=(26, 0, 0), orig=(2.4 * sgn + dx, -0.6, 6.4))
    return _fin(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex)


# #04 Skull-Mask Tribal Witch-Doctor — Horned Beast-Skull Headdress, Bone Fetishes & Totem Staff!
def build_04_tribal_shaman(sc):
    cid = "drakgor_tribal_shaman"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.64, metallic=0.10)
    u = _u()
    arm = create_armature(sc, "TribalShamanV8", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 12.0)), ("torso", "pelvis", (0, 0, 18.0)),
        ("head", "torso", (0, -1.0, 29.0)), ("arm_r", "torso", (-7.0, 0, 26.5)),
        ("weapon_r", "arm_r", (-7.6, -3.5, 16.5)), ("arm_l", "torso", (7.0, 0, 26.5)),
        ("leg_r", "pelvis", (-2.8, 0, 12.0)), ("leg_l", "pelvis", (2.8, 0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "ts")
    # Layered tattered hide loincloth + bone-fetish belt + hunched torso + ribcage collar
    add("pelvis", "blt", (-5.0, -3.4, 11.4), (5.0, 3.4, 14.4), u["lth"])
    add("pelvis", "tab_f", (-2.6, -4.0, 3.2), (2.6, -2.8, 12.2), u["broc"], rot=(-8, 0, 0), orig=(0, -3.4, 12.0))
    add("pelvis", "tab_b", (-3.2, 2.8, 3.0), (3.2, 4.0, 12.2), u["broc"], rot=(10, 0, 0), orig=(0, 3.4, 12.0))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"skt_{int(sgn)}", (4.4 * sgn - 1.4, -3.0, 5.2), (4.4 * sgn + 1.4, 3.0, 12.4), u["p2"], rot=(0, 14 * sgn, 0), orig=(4.4 * sgn, 0, 12.0))
        add("pelvis", f"fsk_{int(sgn)}", (5.2 * sgn - 1.0, -2.4, 9.2), (5.2 * sgn + 1.0, -0.4, 11.8), u["ant"])
    add("torso", "tr", (-5.2, -3.4, 14.2), (5.2, 3.4, 28.4), u["p1"], {"north": u["lth"]}, rot=(8, 0, 0), orig=(0, 0, 21.0))
    # Bone-fang necklace + hunchback feather-totem rack!
    for fi, fx in enumerate((-3.2, -1.6, 0.0, 1.6, 3.2)):
        add("torso", f"nk_{fi}", (fx - 0.5, -4.4, 24.0 - abs(fx) * 0.4), (fx + 0.5, -3.2, 26.8), u["ant"])
    for bi, ang in enumerate((-36, -18, 0, 18, 36)):
        add("torso", f"bp_{bi}", (-0.8, 3.6, 25.0), (0.8, 5.2, 41.0 if bi == 2 else 37.0), u["ant"] if bi % 2 == 0 else u["broc"], rot=(14, ang, 0), orig=(0, 4.4, 26.0))
    # Giant Horned Beast-Skull Headdress Mask!
    add("head", "hd", (-4.0, -5.2, 28.6), (4.0, 3.4, 36.2), u["ant"], {"north": u["face"], "up": u["p2"]})
    add("head", "sn", (-2.2, -7.8, 29.0), (2.2, -4.8, 32.8), u["ant"])
    for sgn in (-1.0, 1.0):
        add("head", f"h1_{int(sgn)}", (4.2 * sgn - 1.0, -3.4, 34.4), (4.2 * sgn + 1.0, -0.6, 42.6), u["ant"], rot=(-22, 32 * sgn, 0), orig=(4.2 * sgn, -2.0, 34.8))
        add("head", f"h2_{int(sgn)}", (6.4 * sgn - 0.8, -2.2, 39.8), (6.4 * sgn + 0.8, 0.4, 46.2), u["dk"], rot=(-8, -14 * sgn, 0), orig=(6.4 * sgn, -1.0, 40.4))
    # Bone-pauldron arms + Carved Bone-Skull Spirit Staff!
    for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
        ax = 6.8 * sgn
        add(bnm, f"sh_{bnm}", (ax - 2.4, -2.8, 24.4), (ax + 2.4, 2.8, 28.4), u["ant"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 26.4))
        add(bnm, f"au_{bnm}", (ax - 1.6, -1.8, 19.6), (ax + 1.6, 1.8, 25.4), u["p1"])
        add(bnm, f"al_{bnm}", (ax - 1.5, -4.2, 15.6), (ax + 1.5, 0.2, 20.6), u["lth"], rot=(24, 0, 0), orig=(ax, -1.0, 20.0))
    wx, wy, wz = -7.6, -3.5, 16.5
    add("weapon_r", "st_p", (wx - 0.8, wy - 0.8, wz - 14.0), (wx + 0.8, wy + 0.8, wz + 22.0), u["dk"], rot=(10, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_sk", (wx - 2.2, wy - 2.2, wz + 20.0), (wx + 2.2, wy + 2.2, wz + 25.0), u["ant"], rot=(10, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "st_orb", (wx - 1.8, wy - 1.8, wz + 25.0), (wx + 1.8, wy + 1.8, wz + 29.0), u["cry"], rot=(10, 0, 45), orig=(wx, wy, wz))
    for sgn in (-1.0, 1.0):
        add("weapon_r", f"st_h{int(sgn)}", (wx + 2.4 * sgn - 0.6, wy - 0.8, wz + 22.8), (wx + 2.4 * sgn + 0.6, wy + 0.8, wz + 29.6), u["ant"], rot=(10, 26 * sgn, 0), orig=(wx, wy, wz))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 2.8 * sgn
        add(bnm, f"lu_{bnm}", (lx - 1.7, -1.9, 5.4), (lx + 1.7, 1.9, 12.2), u["p1"])
        add(bnm, f"ll_{bnm}", (lx - 1.5, -1.7, 0.0), (lx + 1.5, 1.7, 5.8), u["lth"])
        add(bnm, f"ft_{bnm}", (lx - 1.7, -3.0, 0.0), (lx + 1.7, 1.6, 1.8), u["hoof"])
    return _fin(sc, cid, "Normal", "HUMANOID_MOB", arm, p, tex)


# #05 Sun-Carapace Dune Scarab — Armored Sandstone & Turquoise Desert Rhinoceros-Beetle!
def build_05_dune_scarab(sc):
    cid = "drakgor_dune_scarab"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.44, metallic=0.26)
    u = _u()
    arm = create_armature(sc, "DuneScarabV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.0, 7.5)), ("chest", "body", (0, -6.5, 7.5)),
        ("neck", "chest", (0, -9.5, 7.0)), ("head", "neck", (0, -12.0, 7.0)), ("jaw", "head", (0, -15.0, 6.0)),
        ("leg_fl", "chest", (7.5, -5.5, 6.5)), ("leg_fr", "chest", (-7.5, -5.5, 6.5)),
        ("leg_bl", "body", (7.5, 5.5, 6.5)), ("leg_br", "body", (-7.5, 5.5, 6.5)),
        ("tail_base", "body", (0, 11.0, 6.5)), ("tail_tip", "tail_base", (0, 14.0, 5.5)),
    ])
    p, add = _adder(sc, arm, mat, "ds")
    # Layered dome shell with split wing-cases, sandstone trim & glowing turquoise sun-disc!
    add("body", "ab", (-6.8, -3.5, 4.4), (6.8, 11.0, 11.2), u["dk"])
    for sgn in (-1.0, 1.0):
        add("body", f"el1_{int(sgn)}", (0.6 * sgn, -3.6, 9.8), (7.6 * sgn, 11.4, 13.8), u["p1"], {"up": u["p2"]}, rot=(-6, 0, -14 * sgn), orig=(0.6 * sgn, 3.8, 12.6))
        add("body", f"el2_{int(sgn)}", (1.4 * sgn, -1.6, 12.4), (6.2 * sgn, 9.4, 15.2), u["gld"], rot=(-6, 0, -10 * sgn), orig=(1.4 * sgn, 3.8, 13.8))
    add("body", "sun_c", (-2.6, 0.8, 13.6), (2.6, 6.0, 16.4), u["cry"], rot=(0, 0, 45), orig=(0, 3.4, 15.0))
    add("chest", "pron", (-6.2, -10.0, 5.0), (6.2, -2.6, 12.2), u["p2"], {"up": u["gld"]}, rot=(12, 0, 0), orig=(0, -6.2, 8.6))
    add("head", "hd", (-4.2, -15.4, 4.8), (4.2, -9.4, 9.8), u["p1"], {"north": u["face"]})
    # Massive curving rhinoceros-beetle bone horn + twin serrated mandibles!
    add("head", "rh1", (-1.4, -20.2, 8.0), (1.4, -14.2, 11.2), u["ant"], rot=(28, 0, 0), orig=(0, -14.6, 9.2))
    add("head", "rh2", (-1.0, -22.2, 10.6), (1.0, -18.8, 16.8), u["ant"], rot=(12, 0, 0), orig=(0, -20.0, 11.0))
    for sgn in (-1.0, 1.0):
        add("jaw", f"md_{int(sgn)}", (3.2 * sgn - 1.0, -20.0, 4.4), (3.2 * sgn + 1.0, -14.4, 7.2), u["ant"], rot=(0, 26 * sgn, 0), orig=(3.2 * sgn, -14.8, 5.8))
    # 6 Spiked Articulated Scarab Legs
    for sgn in (-1.0, 1.0):
        for li, ly in enumerate((-6.0, 0.5, 7.0)):
            bnm = ("leg_fl" if sgn > 0 else "leg_fr") if li == 0 else ("leg_bl" if sgn > 0 else "leg_br")
            add(bnm, f"lf_{int(sgn)}_{li}", (6.8 * sgn, ly - 1.2, 5.2), (12.4 * sgn, ly + 1.2, 7.8), u["p1"], rot=(0, 0, 22 * sgn), orig=(7.0 * sgn, ly, 6.4))
            add(bnm, f"lt_{int(sgn)}_{li}", (11.4 * sgn, ly - 1.0, 0.0), (14.0 * sgn, ly + 1.0, 8.0), u["dk"], rot=(0, 0, -16 * sgn), orig=(12.6 * sgn, ly, 7.4))
            add(bnm, f"ls_{int(sgn)}_{li}", (13.4 * sgn, ly - 0.6, 2.2), (15.6 * sgn, ly + 0.6, 4.2), u["ant"])
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #06 Cursed Bone-Totem Spirit — Carved Floating Sandstone Tiki-Skull Mask with Orbiting Bone-Fetishes!
def build_06_totem_wisp(sc):
    cid = "drakgor_totem_wisp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.14)
    u = _u()
    arm = create_armature(sc, "TotemWispV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 0, 20.0)), ("head", "body", (0, 0, 26.0)),
        ("wing_l", "body", (8.5, 0, 22.0)), ("wing_r", "body", (-8.5, 0, 22.0)),
        ("tail", "body", (0, 0, 12.0)), ("leg_l", "body", (3.5, 0, 10.0)), ("leg_r", "body", (-3.5, 0, 10.0)),
    ])
    p, add = _adder(sc, arm, mat, "tw")
    # Sculpted layered carved sandstone tiki mask (not a flat box!)
    add("head", "m_core", (-4.8, -3.4, 18.0), (4.8, 3.4, 30.8), u["p1"], {"north": u["face"]})
    add("head", "m_brw", (-6.2, -4.4, 27.6), (6.2, -1.8, 30.8), u["p2"], rot=(8, 0, 0), orig=(0, -3.2, 29.2))
    add("head", "m_jaw", (-3.8, -4.4, 15.8), (3.8, -1.6, 19.2), u["ant"], rot=(-12, 0, 0), orig=(0, -3.0, 18.2))
    add("body", "heart", (-2.6, -2.6, 13.0), (2.6, 2.6, 18.2), u["cry"], rot=(0, 0, 45), orig=(0, 0, 15.6))
    # Sun-feathered bone crest crown + twin curved buffalo horns!
    for ci, ang in enumerate((-40, -20, 0, 20, 40)):
        add("head", f"cr_{ci}", (-1.1, -1.2, 30.4), (1.1, 1.2, 41.2 if ci == 2 else 37.8), u["broc"] if ci % 2 == 0 else u["ant"], rot=(-10, 0, ang), orig=(0, 0, 30.6))
    for sgn in (-1.0, 1.0):
        add("head", f"h1_{int(sgn)}", (5.4 * sgn - 1.2, -2.0, 27.6), (5.4 * sgn + 1.2, 1.2, 35.8), u["ant"], rot=(-14, 0, -34 * sgn), orig=(5.4 * sgn, 0, 28.0))
        add("head", f"h2_{int(sgn)}", (8.8 * sgn - 0.9, -1.4, 33.4), (8.8 * sgn + 0.9, 1.0, 40.4), u["ant"], rot=(-18, 0, -10 * sgn), orig=(8.8 * sgn, 0, 34.0))
    # 4 Orbiting Carved Bone-Totem Pillars & Hanging Tattered War-Ribbons!
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"ot1_{bnm}", (9.6 * sgn - 1.8, -2.2, 17.6), (9.6 * sgn + 1.8, 2.2, 26.4), u["p2"], {"north": u["cry"]}, rot=(0, 22 * sgn, 12 * sgn), orig=(9.6 * sgn, 0, 22.0))
        add(bnm, f"ot2_{bnm}", (9.6 * sgn - 0.9, -1.0, 26.2), (9.6 * sgn + 0.9, 1.0, 30.4), u["ant"], rot=(0, 22 * sgn, 12 * sgn), orig=(9.6 * sgn, 0, 22.0))
        add(bnm, f"rib_{bnm}", (7.6 * sgn - 1.2, 1.4, 9.6), (7.6 * sgn + 1.2, 2.4, 21.4), u["broc"], rot=(14, 0, -10 * sgn), orig=(7.6 * sgn, 1.8, 21.0))
    for ti, tx in enumerate((-3.2, 0.0, 3.2)):
        add("tail", f"drp_{ti}", (tx - 1.1, -1.0, 4.2 if ti == 1 else 6.4), (tx + 1.1, 1.0, 15.8), u["broc"] if ti != 1 else u["ant"], rot=(10, 0, 0), orig=(tx, 0, 15.6))
    return _fin(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex)


# #07 Spiny Sandstone Horned-Lizard — Wide Armored Desert Reptile with 14 Dorsal Spikes & Club Tail!
def build_07_horned_lizard(sc):
    cid = "drakgor_horned_lizard"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.60, metallic=0.08)
    u = _u()
    arm = create_armature(sc, "HornedLizardV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.0, 6.0)), ("chest", "body", (0, -5.0, 6.5)),
        ("neck", "chest", (0, -9.5, 7.0)), ("head", "neck", (0, -13.0, 7.5)), ("jaw", "head", (0, -15.5, 5.5)),
        ("leg_fl", "chest", (6.5, -5.5, 5.5)), ("leg_fr", "chest", (-6.5, -5.5, 5.5)),
        ("leg_bl", "body", (6.5, 5.5, 5.5)), ("leg_br", "body", (-6.5, 5.5, 5.5)),
        ("tail_base", "body", (0, 10.0, 5.8)), ("tail_tip", "tail_base", (0, 19.0, 5.8)),
    ])
    p, add = _adder(sc, arm, mat, "hl")
    add("body", "bd", (-6.4, -2.0, 3.6), (6.4, 10.4, 9.6), u["p1"], {"up": u["p2"]})
    add("chest", "ch", (-6.8, -9.6, 3.8), (6.8, -1.2, 10.4), u["p1"], {"up": u["p2"]})
    # 3 Rows of Jagged Sandstone & Bone Dorsal Spikes!
    for si, sy in enumerate((-7.8, -4.2, -0.6, 3.0, 6.6, 9.4)):
        add("chest" if si < 2 else "body", f"sc_{si}", (-1.0, sy - 1.0, 9.4), (1.0, sy + 1.0, 14.6 - abs(si - 2) * 0.5), u["ant"], rot=(-22, 0, 0), orig=(0, sy, 9.6))
        for sgn in (-1.0, 1.0):
            add("chest" if si < 2 else "body", f"ss_{si}_{int(sgn)}", (5.8 * sgn - 0.8, sy - 0.8, 7.8), (5.8 * sgn + 0.8, sy + 0.8, 12.2), u["p2"], rot=(-12, 0, -34 * sgn), orig=(5.8 * sgn, sy, 8.2))
    # Armored Horned Frill-Collar + Reptile Head!
    add("head", "hd", (-4.4, -17.6, 4.8), (4.4, -9.4, 10.2), u["p1"], {"north": u["face"]})
    add("jaw", "jw", (-3.4, -17.0, 3.2), (3.4, -11.0, 5.2), u["dk"], rot=(-10, 0, 0), orig=(0, -11.4, 4.8))
    for fi, ang in enumerate((-52, -26, 0, 26, 52)):
        r = math.radians(ang)
        add("head", f"fr_{fi}", (math.sin(r) * 5.2 - 0.9, -11.2, 9.0), (math.sin(r) * 5.2 + 0.9, -9.2, 14.8), u["ant"], rot=(-26, ang, 0), orig=(math.sin(r) * 5.2, -10.2, 9.4))
    # 4 Flared Sprawler Reptile Legs with Bone Claws
    for sgn, bnm, fy in ((1, "leg_fl", -5.5), (-1, "leg_fr", -5.5), (1, "leg_bl", 5.5), (-1, "leg_br", 5.5)):
        add(bnm, f"u_{bnm}", (6.2 * sgn, fy - 1.8, 3.8), (11.2 * sgn, fy + 1.8, 7.2), u["p1"], rot=(0, 0, -14 * sgn), orig=(6.4 * sgn, fy, 5.5))
        add(bnm, f"l_{bnm}", (9.6 * sgn, fy - 1.6, 0.0), (12.4 * sgn, fy + 1.6, 5.4), u["dk"])
        add(bnm, f"cl_{bnm}", (9.4 * sgn, fy - 3.6, 0.0), (12.6 * sgn, fy - 1.2, 1.4), u["ant"])
    # Segmented Tail + Spiked Bone Club!
    add("tail_base", "t1", (-3.8, 9.6, 4.2), (3.8, 19.6, 8.4), u["p1"])
    add("tail_tip", "t2", (-2.4, 18.8, 4.4), (2.4, 27.6, 7.6), u["p2"])
    add("tail_tip", "clb", (-4.2, 25.8, 3.8), (4.2, 31.4, 8.8), u["ant"])
    for sgn in (-1.0, 1.0):
        add("tail_tip", f"cs_{int(sgn)}", (4.4 * sgn - 1.0, 27.6, 5.2), (4.4 * sgn + 1.0, 29.6, 7.4), u["gld"])
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #08 Feather-Crest Sand-Runner — Bipedal Desert Raptor with War-Paint Hide & Sickle Claws!
def build_08_desert_raptor(sc):
    cid = "drakgor_desert_raptor"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.58, metallic=0.06)
    u = _u()
    arm = create_armature(sc, "DesertRaptorV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 2.0, 13.0)), ("chest", "body", (0, -4.5, 15.0)),
        ("neck", "chest", (0, -9.5, 19.0)), ("head", "neck", (0, -13.5, 22.5)), ("jaw", "head", (0, -16.5, 20.0)),
        ("leg_fl", "chest", (3.8, -6.5, 13.5)), ("leg_fr", "chest", (-3.8, -6.5, 13.5)),
        ("leg_bl", "body", (4.2, 2.5, 12.5)), ("leg_br", "body", (-4.2, 2.5, 12.5)),
        ("tail_base", "body", (0, 9.0, 13.8)), ("tail_tip", "tail_base", (0, 19.5, 15.2)),
    ])
    p, add = _adder(sc, arm, mat, "dr")
    add("body", "tr", (-3.8, -4.4, 10.2), (3.8, 9.2, 17.2), u["p1"], {"up": u["broc"]}, rot=(-12, 0, 0), orig=(0, 2.4, 13.8))
    add("chest", "ch", (-3.4, -10.2, 12.2), (3.4, -2.6, 18.6), u["p1"], {"north": u["p2"]}, rot=(14, 0, 0), orig=(0, -6.4, 15.4))
    for i, sy in enumerate((-6.8, -3.0, 0.8, 4.6, 8.0)):
        add("chest" if i < 2 else "body", f"ds_{i}", (-0.8, sy - 1.0, 16.4), (0.8, sy + 1.0, 21.0 - i * 0.4), u["ant"] if i % 2 == 0 else u["broc"], rot=(-28, 0, 0), orig=(0, sy, 16.6))
    add("neck", "nk", (-2.2, -13.8, 16.6), (2.2, -8.4, 23.8), u["p1"], rot=(24, 0, 0), orig=(0, -11.0, 20.2))
    add("head", "sk", (-2.8, -19.8, 20.4), (2.8, -11.8, 25.8), u["p1"], {"north": u["face"], "up": u["ant"]})
    add("head", "sn", (-1.9, -24.6, 20.8), (1.9, -19.2, 24.2), u["p1"])
    add("jaw", "jw", (-1.7, -23.8, 18.6), (1.7, -16.0, 21.0), u["dk"], rot=(-18, 0, 0), orig=(0, -16.4, 20.4))
    for i, z in enumerate((25.2, 24.0, 22.8, 21.6)):
        add("head", f"pl_{i}", (-0.7, -15.4 + i * 2.2, z), (0.7, -11.6 + i * 2.2, z + 5.8), u["broc"] if i % 2 == 0 else u["ant"], rot=(-36, 0, 0), orig=(0, -13.4 + i * 2.2, z))
    for sgn, bnm in ((1.0, "leg_fl"), (-1.0, "leg_fr")):
        ax = 4.0 * sgn
        add(bnm, f"a1_{bnm}", (ax - 0.9, -10.4, 10.2), (ax + 0.9, -5.6, 14.4), u["p2"], rot=(28, 0, 0), orig=(ax, -6.4, 13.6))
        add(bnm, f"a2_{bnm}", (ax - 0.7, -12.6, 7.6), (ax + 0.7, -7.8, 11.2), u["broc"])
        add(bnm, f"ac_{bnm}", (ax - 0.5, -14.2, 6.6), (ax + 0.5, -11.8, 9.2), u["ant"], rot=(32, 0, 0), orig=(ax, -12.2, 8.6))
    for sgn, bnm in ((1.0, "leg_bl"), (-1.0, "leg_br")):
        lx = 4.4 * sgn
        add(bnm, f"th_{bnm}", (lx - 1.9, -0.6, 6.8), (lx + 1.9, 5.6, 14.2), u["p1"], rot=(-18, 0, 0), orig=(lx, 2.5, 12.2))
        add(bnm, f"sh_{bnm}", (lx - 1.3, 1.0, 1.0), (lx + 1.3, 4.2, 8.2), u["dk"], rot=(22, 0, 0), orig=(lx, 2.6, 7.2))
        add(bnm, f"ft_{bnm}", (lx - 1.7, -3.4, 0.0), (lx + 1.7, 2.6, 1.8), u["hoof"])
        add(bnm, f"sk_{bnm}", (lx - 0.5, -5.8, 0.2), (lx + 0.5, -1.8, 4.2), u["ant"], rot=(-30, 0, 0), orig=(lx, -2.2, 1.8))
    add("tail_base", "t1", (-2.2, 8.6, 12.2), (2.2, 19.8, 16.2), u["p1"], rot=(6, 0, 0), orig=(0, 9.2, 14.2))
    add("tail_tip", "t2", (-1.5, 19.0, 13.4), (1.5, 30.2, 16.6), u["p2"], rot=(10, 0, 0), orig=(0, 19.6, 15.0))
    for ti, tx in enumerate((-2.8, 0.0, 2.8)):
        add("tail_tip", f"tf_{ti}", (tx - 1.0, 25.6, 14.4), (tx + 1.0, 33.4, 16.2), u["broc"] if ti != 1 else u["ant"], rot=(10, tx * 4, 0), orig=(0, 26.0, 15.2))
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #09 Bone-Hooded Desert Cobra — Coiled Sandstone Viper with Flared Tribal Hood, Fangs & Rattle Tail!
def build_09_sand_cobra(sc):
    cid = "drakgor_sand_cobra"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.52, metallic=0.10)
    u = _u()
    arm = create_armature(sc, "SandCobraV8", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 2.0, 4.0)), ("torso", "pelvis", (0, -2.0, 14.0)),
        ("core_crystal", "torso", (0, -4.0, 18.0)), ("head", "torso", (0, -6.0, 25.0)),
        ("arm_r", "torso", (-6.0, -3.0, 19.0)), ("arm_l", "torso", (6.0, -3.0, 19.0)),
        ("leg_r", "pelvis", (-5.0, 2.0, 2.0)), ("leg_l", "pelvis", (5.0, 2.0, 2.0)),
    ])
    p, add = _adder(sc, arm, mat, "sc")
    # Heavy Coiled Desert Serpent Base + Rattle-Bone Tail!
    add("pelvis", "c1", (-7.4, -4.6, 0.0), (7.4, 7.6, 4.4), u["p1"], {"up": u["p2"]})
    add("pelvis", "c2", (-5.8, -3.4, 3.8), (5.8, 6.4, 7.8), u["p2"], rot=(0, 18, 0), orig=(0, 1.5, 5.8))
    add("pelvis", "c3", (-4.2, -2.6, 7.2), (4.2, 4.4, 11.4), u["p1"], rot=(-8, -14, 0), orig=(0, 1.0, 9.2))
    for ri in range(4):
        add("leg_l", f"rt_{ri}", (6.8 + ri * 1.4, 4.2 + ri * 1.6, 1.0 + ri * 1.8), (9.2 + ri * 1.4, 6.6 + ri * 1.6, 3.4 + ri * 1.8), u["ant"] if ri % 2 == 0 else u["gld"])
    # Rising Cobra Body + Wide Flared Rib-Bone Tribal Hood!
    add("torso", "bd1", (-3.4, -4.4, 10.6), (3.4, 2.2, 18.4), u["p1"], {"north": u["gld"]}, rot=(14, 0, 0), orig=(0, -1.0, 14.4))
    add("torso", "bd2", (-3.0, -6.2, 17.6), (3.0, 0.4, 25.4), u["p1"], {"north": u["gld"]}, rot=(-10, 0, 0), orig=(0, -3.0, 21.4))
    for sgn, bnm in ((1.0, "arm_l"), (-1.0, "arm_r")):
        add(bnm, f"hd1_{bnm}", (2.6 * sgn, -5.2, 15.6), (9.6 * sgn, -2.6, 24.4), u["broc"], {"north": u["gld"]}, rot=(0, -24 * sgn, 12 * sgn), orig=(2.8 * sgn, -3.8, 20.0))
        for ri, rz in enumerate((17.0, 20.0, 23.0)):
            add(bnm, f"hr_{ri}_{bnm}", (3.2 * sgn, -5.6, rz), (10.6 * sgn, -4.4, rz + 1.4), u["ant"], rot=(0, -24 * sgn, 12 * sgn), orig=(2.8 * sgn, -3.8, 20.0))
    # Sculpted Cobra Head + Twin Long Ivory Venom Fangs + Forked Tongue!
    add("head", "hd", (-3.6, -12.6, 23.4), (3.6, -4.8, 28.4), u["p1"], {"north": u["face"], "up": u["ant"]})
    add("head", "sn", (-2.6, -16.0, 24.0), (2.6, -12.2, 27.2), u["p2"])
    add("head", "jw", (-2.4, -15.4, 21.0), (2.4, -8.4, 23.4), u["dk"], rot=(-22, 0, 0), orig=(0, -9.0, 22.8))
    add("head", "tng", (-0.5, -19.8, 22.2), (0.5, -14.8, 23.0), u["broc"])
    for sgn in (-1.0, 1.0):
        add("head", f"fg_{int(sgn)}", (1.6 * sgn - 0.4, -15.6, 21.4), (1.6 * sgn + 0.4, -14.6, 24.4), u["ant"])
        add("head", f"cr_{int(sgn)}", (3.0 * sgn - 0.7, -8.8, 27.6), (3.0 * sgn + 0.7, -5.4, 32.0), u["ant"], rot=(-30, 18 * sgn, 0), orig=(3.0 * sgn, -7.2, 28.0))
    return _fin(sc, cid, "Normal", "HEAVY_CONSTRUCT", arm, p, tex)


# #10 Bone-Fang Tribal Skirmisher — Desert Warrior with Boar-Skull Pauldron, Hide Shield & Bone Spear!
def build_10_tribal_spearman(sc):
    cid = "drakgor_tribal_spearman"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.60, metallic=0.14)
    u = _u()
    arm = create_armature(sc, "TribalSpearmanV8", [
        ("root", None, (0, 0, 0)), ("pelvis", "root", (0, 0, 12.0)), ("torso", "pelvis", (0, 0, 18.0)),
        ("head", "torso", (0, 0, 29.0)), ("arm_r", "torso", (-6.8, 0, 27.0)),
        ("weapon_r", "arm_r", (-7.6, -4.0, 17.5)), ("arm_l", "torso", (6.8, 0, 27.0)),
        ("leg_r", "pelvis", (-2.6, 0, 12.0)), ("leg_l", "pelvis", (2.6, 0, 12.0)),
    ])
    p, add = _adder(sc, arm, mat, "sp")
    # Fur loincloth + bone belt + scarred chest + leather bandolier + bone trophy collar
    add("pelvis", "blt", (-4.8, -3.2, 11.4), (4.8, 3.2, 14.2), u["lth"])
    add("pelvis", "tab", (-2.4, -3.8, 4.4), (2.4, -2.6, 12.0), u["broc"])
    for sgn in (-1.0, 1.0):
        add("pelvis", f"tas_{int(sgn)}", (4.2 * sgn - 1.2, -2.8, 6.2), (4.2 * sgn + 1.2, 2.8, 12.2), u["lth"], rot=(0, 14 * sgn, 0), orig=(4.2 * sgn, 0, 12.0))
    add("torso", "ch", (-5.0, -3.2, 14.0), (5.0, 3.2, 28.6), u["p1"], {"north": u["p1"]})
    add("torso", "bnd", (-5.2, -3.8, 15.0), (5.2, 3.8, 17.6), u["lth"], rot=(0, 0, 38), orig=(0, 0, 21.0))
    add("torso", "pck", (-3.8, 3.2, 17.4), (3.8, 6.2, 26.8), u["lth"])
    add("torso", "bk_t", (-0.8, 4.2, 26.2), (0.8, 6.0, 36.4), u["ant"], rot=(14, 0, 0), orig=(0, 5.0, 26.8))
    # Fierce Tribal Warrior Head + Jawbone War-Helm + Mohawk Plume!
    add("head", "hd", (-3.8, -4.0, 28.8), (3.8, 3.8, 36.4), u["p1"], {"north": u["face"]})
    add("head", "hlm", (-4.2, -4.2, 33.4), (4.2, 4.2, 37.4), u["ant"])
    for mi, my in enumerate((-3.0, -0.8, 1.4, 3.4)):
        add("head", f"mh_{mi}", (-0.8, my - 0.9, 36.8), (0.8, my + 0.9, 42.2 - mi * 0.6), u["broc"], rot=(-16, 0, 0), orig=(0, my, 37.0))
    for sgn in (-1.0, 1.0):
        add("head", f"hr_{int(sgn)}", (4.0 * sgn - 0.7, -1.6, 35.4), (4.0 * sgn + 0.7, 0.8, 41.0), u["ant"], rot=(-18, 28 * sgn, 0), orig=(4.0 * sgn, -0.4, 35.8))
    # Right Arm + Boar-Skull Pauldron + Jagged Dragonbone Spear!
    add("arm_r", "sh_r", (-9.4, -3.2, 24.4), (-4.4, 3.2, 29.4), u["ant"], rot=(0, -18, 0), orig=(-6.8, 0, 27.0))
    add("arm_r", "tusk_r", (-9.8, -4.6, 26.0), (-8.2, -2.4, 31.2), u["ant"], rot=(24, -18, 0), orig=(-9.0, -3.4, 26.6))
    add("arm_r", "au_r", (-8.4, -2.0, 19.6), (-5.2, 2.0, 25.4), u["p1"])
    add("arm_r", "al_r", (-8.4, -4.4, 16.0), (-5.4, 0.2, 20.6), u["lth"], rot=(22, 0, 0), orig=(-6.8, -1.0, 20.0))
    wx, wy, wz = -7.6, -4.0, 17.5
    add("weapon_r", "sp_s", (wx - 0.7, wy - 0.7, wz - 14.0), (wx + 0.7, wy + 0.7, wz + 26.0), u["dk"], rot=(12, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sp_b", (wx - 1.4, wy - 2.6, wz + 22.0), (wx + 1.4, wy + 2.6, wz + 33.4), u["ant"], rot=(12, 0, 0), orig=(wx, wy, wz))
    add("weapon_r", "sp_f", (wx - 0.6, wy + 1.0, wz + 16.0), (wx + 0.6, wy + 4.4, wz + 22.4), u["broc"], rot=(12, 0, 0), orig=(wx, wy, wz))
    # Left Arm + Round Hide-and-Bone Tribal War-Shield!
    add("arm_l", "sh_l", (4.6, -2.6, 25.0), (8.8, 2.6, 28.6), u["lth"])
    add("arm_l", "au_l", (5.2, -2.0, 19.6), (8.4, 2.0, 25.6), u["p1"])
    add("arm_l", "al_l", (5.4, -4.2, 16.0), (8.4, 0.2, 20.6), u["lth"], rot=(20, 0, 0), orig=(6.8, -1.0, 20.0))
    add("arm_l", "shd", (8.2, -8.8, 12.6), (10.0, 1.2, 23.8), u["broc"], {"east": u["ant"]}, rot=(0, 14, 0), orig=(9.0, -3.8, 18.2))
    add("arm_l", "shb", (9.6, -5.6, 16.4), (11.2, -2.0, 20.0), u["ant"], rot=(0, 14, 45), orig=(10.2, -3.8, 18.2))
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 2.6 * sgn
        add(bnm, f"lu_{bnm}", (lx - 1.7, -1.9, 5.4), (lx + 1.7, 1.9, 12.2), u["p1"])
        add(bnm, f"ll_{bnm}", (lx - 1.6, -1.8, 0.0), (lx + 1.6, 1.8, 5.8), u["lth"])
        add(bnm, f"kn_{bnm}", (lx - 1.4, -2.5, 4.6), (lx + 1.4, -1.2, 7.0), u["ant"])
    return _fin(sc, cid, "Normal", "HUMANOID_MOB", arm, p, tex)


# #11 Tusk-Armored War-Boar — Heavy Desert Warthog with 4 Curving Giant Tusks & Tribal Harness!
def build_11_razor_boar(sc):
    cid = "drakgor_razor_boar"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.68, metallic=0.06)
    u = _u()
    arm = create_armature(sc, "RazorBoarV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 3.0, 10.5)), ("chest", "body", (0, -4.5, 11.5)),
        ("neck", "chest", (0, -9.0, 12.0)), ("head", "neck", (0, -13.0, 12.0)), ("jaw", "head", (0, -16.0, 9.5)),
        ("leg_fl", "chest", (5.0, -6.0, 9.5)), ("leg_fr", "chest", (-5.0, -6.0, 9.5)),
        ("leg_bl", "body", (4.8, 6.0, 9.5)), ("leg_br", "body", (-4.8, 6.0, 9.5)),
        ("tail_base", "body", (0, 10.5, 10.5)), ("tail_tip", "tail_base", (0, 15.0, 8.5)),
    ])
    p, add = _adder(sc, arm, mat, "rb")
    add("body", "bd", (-5.4, -1.0, 6.6), (5.4, 10.8, 15.8), u["p1"], {"up": u["dk"]})
    add("chest", "ch", (-6.2, -9.8, 6.8), (6.2, 0.2, 17.6), u["p1"], {"up": u["dk"]})
    # Tribal leather war-harness + bone flank plates + bristled razor spine!
    add("chest", "har", (-6.6, -7.2, 7.6), (6.6, -3.6, 17.2), u["broc"])
    for sgn in (-1.0, 1.0):
        add("body", f"fp_{int(sgn)}", (5.4 * sgn - 0.8, 1.2, 8.4), (5.4 * sgn + 0.8, 7.6, 14.4), u["p2"])
    for i, sy in enumerate((-8.4, -5.0, -1.6, 1.8, 5.2, 8.6)):
        add("chest" if i < 3 else "body", f"br_{i}", (-1.2, sy - 1.2, 15.6 if i >= 3 else 17.0), (1.2, sy + 1.2, 22.8 - i * 0.9), u["dk"] if i % 2 == 0 else u["ant"], rot=(-22, 0, 0), orig=(0, sy, 16.4))
    # Heavy Boar Skull + Snout + 4 HUGE CURVING IVORY TUSKS!
    add("head", "hd", (-4.8, -17.6, 8.4), (4.8, -9.6, 16.2), u["p1"], {"north": u["face"], "up": u["ant"]})
    add("head", "sn", (-3.4, -22.4, 8.6), (3.4, -17.0, 13.4), u["p2"])
    add("jaw", "jw", (-3.0, -21.4, 6.8), (3.0, -15.4, 9.2), u["dk"])
    for sgn in (-1.0, 1.0):
        # Lower giant curving war-tusks + upper cheek-tusks + notched ears!
        add("head", f"t1_{int(sgn)}", (3.8 * sgn - 0.9, -21.8, 8.8), (3.8 * sgn + 0.9, -19.2, 18.2), u["ant"], rot=(28, 22 * sgn, 0), orig=(3.8 * sgn, -20.2, 9.2))
        add("head", f"t2_{int(sgn)}", (4.8 * sgn - 0.7, -18.8, 9.6), (4.8 * sgn + 0.7, -16.8, 15.4), u["ant"], rot=(18, 36 * sgn, 0), orig=(4.8 * sgn, -17.8, 10.0))
        add("head", f"er_{int(sgn)}", (4.4 * sgn - 1.0, -12.8, 14.8), (4.4 * sgn + 1.0, -10.4, 19.4), u["dk"], rot=(-16, 24 * sgn, 0), orig=(4.4 * sgn, -11.6, 15.2))
    for sgn, bnm, fy in ((1, "leg_fl", -6.0), (-1, "leg_fr", -6.0), (1, "leg_bl", 6.0), (-1, "leg_br", 6.0)):
        cx = 5.2 * sgn
        add(bnm, f"u_{bnm}", (cx - 1.9, fy - 2.0, 4.4), (cx + 1.9, fy + 2.0, 10.4), u["p1"])
        add(bnm, f"l_{bnm}", (cx - 1.5, fy - 1.6, 0.0), (cx + 1.5, fy + 1.6, 5.0), u["hoof"])
    add("tail_base", "tl", (-1.0, 10.4, 9.2), (1.0, 15.8, 11.4), u["dk"], rot=(-28, 0, 0), orig=(0, 10.6, 10.4))
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


# #12 Fossil Dune-Centipede — 7 Articulated Bleached-Bone & Sandstone Segments, 14 Legs & Giant Mandibles!
def build_12_fossil_centipede(sc):
    cid = "drakgor_fossil_centipede"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.58, metallic=0.10)
    u = _u()
    arm = create_armature(sc, "FossilCentipedeV8", [
        ("root", None, (0, 0, 0)), ("body", "root", (0, 4.0, 5.5)), ("chest", "body", (0, -8.0, 6.0)),
        ("neck", "chest", (0, -13.5, 6.5)), ("head", "neck", (0, -17.0, 6.8)), ("jaw", "head", (0, -21.0, 5.5)),
        ("leg_fl", "chest", (5.5, -8.0, 4.5)), ("leg_fr", "chest", (-5.5, -8.0, 4.5)),
        ("leg_bl", "body", (5.5, 6.0, 4.5)), ("leg_br", "body", (-5.5, 6.0, 4.5)),
        ("tail_base", "body", (0, 16.0, 5.5)), ("tail_tip", "tail_base", (0, 24.0, 5.5)),
    ])
    p, add = _adder(sc, arm, mat, "fc")
    seg_ys = (-10.5, -5.0, 0.5, 6.0, 11.5, 17.0, 22.0)
    for si, sy in enumerate(seg_ys):
        bn = "chest" if si < 2 else ("body" if si < 5 else "tail_base")
        w = 4.6 - abs(si - 2.5) * 0.35
        h = 8.4 - abs(si - 2.5) * 0.3
        add(bn, f"sg_{si}", (-w, sy - 2.6, 3.0), (w, sy + 2.6, h), u["ant"] if si % 2 == 0 else u["p2"], {"up": u["gld"]})
        add(bn, f"sp_{si}", (-0.8, sy - 0.8, h - 0.4), (0.8, sy + 0.8, h + 2.6), u["ant"], rot=(-22, 0, 0), orig=(0, sy, h))
        for sgn in (-1.0, 1.0):
            lbn = ("leg_fl" if sgn > 0 else "leg_fr") if si < 3 else ("leg_bl" if sgn > 0 else "leg_br")
            add(lbn, f"lg_{si}_{int(sgn)}", (w * sgn, sy - 0.7, 0.0), ((w + 4.4) * sgn, sy + 0.7, 4.6), u["dk"], rot=(0, 0, -24 * sgn), orig=(w * sgn, sy, 4.2))
    # Fossil Skull Head + Twin Giant Curving Bone Mandibles + Antennae!
    add("head", "hd", (-4.2, -20.2, 3.6), (4.2, -13.2, 9.2), u["ant"], {"north": u["face"]})
    for sgn in (-1.0, 1.0):
        add("jaw", f"md_{int(sgn)}", (3.0 * sgn - 1.0, -26.4, 3.8), (3.0 * sgn + 1.0, -19.6, 6.6), u["ant"], rot=(0, 26 * sgn, 0), orig=(3.0 * sgn, -20.0, 5.2))
        add("head", f"an_{int(sgn)}", (3.2 * sgn - 0.5, -24.0, 8.6), (3.2 * sgn + 0.5, -18.2, 10.6), u["p2"], rot=(18, -22 * sgn, 0), orig=(3.2 * sgn, -19.0, 9.2))
        add("tail_tip", f"tc_{int(sgn)}", (2.4 * sgn - 0.7, 23.6, 4.0), (2.4 * sgn + 0.7, 29.8, 6.2), u["ant"], rot=(0, -18 * sgn, 0), orig=(2.4 * sgn, 24.0, 5.0))
    return _fin(sc, cid, "Normal", "QUADRUPED_BEAST", arm, p, tex)


def main() -> None:
    manifest = []
    for fn in (
        build_01_dune_hyena,
        build_02_dune_mantis,
        build_03_bone_vulture,
        build_04_tribal_shaman,
        build_05_dune_scarab,
        build_06_totem_wisp,
        build_07_horned_lizard,
        build_08_desert_raptor,
        build_09_sand_cobra,
        build_10_tribal_spearman,
        build_11_razor_boar,
        build_12_fossil_centipede,
    ):
        sc = clear_scene()
        info = fn(sc)
        manifest.append(info)
        print(f"BUILT_W4_N {info['mob_id']:30s} cuboids={info['cuboids']}", flush=True)


if __name__ == "__main__":
    main()
