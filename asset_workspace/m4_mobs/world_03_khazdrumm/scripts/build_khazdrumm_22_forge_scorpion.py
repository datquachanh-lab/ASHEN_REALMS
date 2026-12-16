"""
ASHEN REALMS: THE ETERNAL TOWER - World 03 (Khaz Drumm) #22 Redesign:
khazdrumm_forge_scorpion — Skorgrimm, Blackforge Siege-Scorpion (V7 Mini Boss · ~5.2 blocks tall!)
Replaces old #22 khazdrumm_anvil_warden so #22 and #23 (The Iron Colossus) have 0% silhouette overlap!
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
W1_SCRIPTS = MOB_ROOT.parent / "world_01_valthera" / "scripts"
sys.path.insert(0, str(W1_SCRIPTS))
sys.path.insert(0, str(SCRIPT_DIR))

from build_valthera_mob_pilots import clear_scene, make_atlas_material  # noqa: E402
from build_khazdrumm_normal_elite_v7 import _fin, _u  # noqa: E402
from build_khazdrumm_bosses_v7 import _scaled_adder, _scaled_arm  # noqa: E402


def build_22_forge_scorpion(sc: bpy.types.Scene):
    cid = "khazdrumm_forge_scorpion"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.40, metallic=0.72)
    u = _u()
    S = 1.40
    arm = _scaled_arm(sc, "ForgeScorpionV7", [
        ("root", None, (0, 0, 0)),
        ("body", "root", (0, 2.0, 12.0)),
        ("chest", "body", (0, -8.0, 12.0)),
        ("neck", "chest", (0, -14.0, 12.0)),
        ("head", "neck", (0, -17.0, 12.0)),
        ("jaw", "head", (0, -20.0, 9.5)),
        ("leg_fl", "chest", (10.0, -9.0, 10.5)),
        ("leg_fr", "chest", (-10.0, -9.0, 10.5)),
        ("leg_bl", "body", (10.0, 8.0, 10.5)),
        ("leg_br", "body", (-10.0, 8.0, 10.5)),
        ("tail_base", "body", (0, 15.0, 14.0)),
        ("tail_tip", "tail_base", (0, 10.0, 44.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "fs7", S)

    # 1. Segmented Ribbed Obsidian-and-Bronze Armored Scorpion Carapace + Glowing Furnace Spine!
    add("chest", "car_f", (-9.4, -14.2, 8.2), (9.4, -2.0, 17.6), u["p1"], {"up": u["gld"]})
    add("body", "car_m", (-10.4, -2.8, 8.4), (10.4, 9.2, 18.8), u["p1"], {"up": u["p2"]})
    add("body", "car_b", (-8.6, 8.4, 9.2), (8.6, 16.4, 17.6), u["dk"], {"up": u["gld"]})
    # 4 Layered Beveled Dorsal Armor Plates + Glowing Magma Furnace Vents!
    for di, dy in enumerate((-10.5, -4.5, 1.5, 7.5)):
        bn = "chest" if di < 2 else "body"
        add(bn, f"plt_{di}", (-11.0 + di * 0.4, dy - 2.4, 15.8), (11.0 - di * 0.4, dy + 2.4, 20.2), u["p2"] if di % 2 == 0 else u["met"], {"up": u["gld"]}, rot=(-12, 0, 0), orig=(0, dy, 17.8))
        add(bn, f"sp_{di}", (-1.4, dy - 1.2, 19.6), (1.4, dy + 1.2, 23.6), u["cry"], rot=(-18, 0, 0), orig=(0, dy, 20.0))
    # Twin Angled Brass Steam-Exhaust Stacks on Carapace Shoulders!
    for sgn in (-1.0, 1.0):
        add("chest", f"exh_{int(sgn)}", (9.2 * sgn - 1.8, -6.2, 17.4), (9.2 * sgn + 1.8, -2.6, 26.8), u["met"], {"up": u["cry"]}, rot=(-18, 22 * sgn, 0), orig=(9.2 * sgn, -4.4, 18.0))
        add("chest", f"exr_{int(sgn)}", (9.2 * sgn - 2.3, -6.7, 24.4), (9.2 * sgn + 2.3, -2.1, 26.4), u["gld"], rot=(-18, 22 * sgn, 0), orig=(9.2 * sgn, -4.4, 18.0))

    # 2. Armored Visor-Head + Twin Glowing Chelicerae Mandibles!
    add("head", "hd", (-6.2, -20.8, 8.8), (6.2, -13.6, 16.4), u["p1"], {"north": u["face"], "up": u["gld"]})
    add("head", "crest", (-2.6, -21.4, 15.6), (2.6, -14.4, 19.8), u["cry"], rot=(-16, 0, 0), orig=(0, -17.8, 16.0))
    for sgn in (-1.0, 1.0):
        add("jaw", f"mnd_{int(sgn)}", (3.2 * sgn - 1.4, -24.8, 7.6), (3.2 * sgn + 1.4, -19.2, 11.8), u["gld"], rot=(10, -14 * sgn, 0), orig=(3.2 * sgn, -19.6, 9.8))

    # 3. TWO COLOSSAL ARTICULATED HYDRAULIC SIEGE-PINCER CLAWS PROJECTING FORWARD!
    for sgn, bnm in ((1.0, "leg_fl"), (-1.0, "leg_fr")):
        # Upper Pedipalp Arm sweeping out and forward
        add(bnm, f"pa1_{bnm}", (8.8 * sgn, -15.4, 9.2), (17.2 * sgn, -9.6, 14.8), u["p2"], rot=(0, -24 * sgn, 0), orig=(9.2 * sgn, -12.0, 12.0))
        add(bnm, f"pa2_{bnm}", (15.4 * sgn - 3.0, -23.6, 8.6), (15.4 * sgn + 3.0, -13.6, 15.6), u["met"], {"up": u["gld"]}, rot=(0, 16 * sgn, 0), orig=(15.4 * sgn, -14.4, 12.0))
        # Colossal Outer + Inner Molten-Edge Siege Pincer Blades!
        add(bnm, f"po_{bnm}", (17.6 * sgn - 2.6, -34.6, 8.2), (17.6 * sgn + 2.6, -22.2, 16.2), u["p1"], {"up": u["gld"]}, rot=(0, -14 * sgn, 0), orig=(16.6 * sgn, -22.8, 12.2))
        add(bnm, f"poe_{bnm}", (15.0 * sgn - 1.0, -35.2, 9.4), (15.0 * sgn + 1.0, -23.6, 14.8), u["cry"], rot=(0, -14 * sgn, 0), orig=(16.6 * sgn, -22.8, 12.2))
        add(bnm, f"pi_{bnm}", (11.2 * sgn - 1.8, -32.4, 8.6), (11.2 * sgn + 1.8, -22.4, 14.8), u["gld"], rot=(0, 22 * sgn, 0), orig=(13.6 * sgn, -22.8, 11.8))

    # 4. SIX ARTICULATED 2-JOINTED MECHANICAL PISTON-LEGS!
    for sgn in (-1.0, 1.0):
        for li, (ly, yaw, bnm) in enumerate(((-5.0, -18, "leg_fl" if sgn > 0 else "leg_fr"), (2.5, 0, "leg_bl" if sgn > 0 else "leg_br"), (10.0, 18, "leg_bl" if sgn > 0 else "leg_br"))):
            add(bnm, f"f{li}_{int(sgn)}", (9.4 * sgn, ly - 1.6, 10.2), (18.4 * sgn, ly + 1.6, 13.6), u["p1"], rot=(0, yaw * sgn, 26 * sgn), orig=(9.4 * sgn, ly, 11.8))
            add(bnm, f"k{li}_{int(sgn)}", (17.6 * sgn - 2.0, ly - 2.0, 12.4), (17.6 * sgn + 2.0, ly + 2.0, 16.8), u["gld"])
            add(bnm, f"t{li}_{int(sgn)}", (18.0 * sgn - 1.6, ly - 1.6, 0.0), (18.0 * sgn + 1.6, ly + 1.6, 14.0), u["met"], rot=(0, yaw * sgn, -16 * sgn), orig=(18.0 * sgn, ly, 13.6))

    # 5. DRAMATIC 7-SEGMENT ARCHED ARMORED SCORPION TAIL CURVING OVER BACK + BLAZING MAGMA SIEGE STINGER (~5.2 BLK!)
    tail_segs = [
        ("tail_base", 0.0, 18.0, 15.0, 5.2, 32),
        ("tail_base", 0.0, 22.8, 22.2, 4.6, 14),
        ("tail_base", 0.0, 24.4, 30.8, 4.2, -12),
        ("tail_base", 0.0, 21.8, 39.2, 3.8, -38),
        ("tail_tip",  0.0, 15.2, 46.2, 3.6, -68),
        ("tail_tip",  0.0,  6.4, 50.4, 3.4, -92),
    ]
    for si, (bn, cx, cy, cz, w, rx) in enumerate(tail_segs):
        add(bn, f"ts_{si}", (cx - w, cy - w, cz - 3.8), (cx + w, cy + w, cz + 4.4), u["p1"] if si % 2 == 0 else u["p2"], {"up": u["gld"]}, rot=(rx, 0, 0), orig=(cx, cy, cz))
        add(bn, f"tr_{si}", (cx - w - 0.6, cy - w - 0.6, cz - 0.8), (cx + w + 0.6, cy + w + 0.6, cz + 1.2), u["gld"], rot=(rx, 0, 0), orig=(cx, cy, cz))
    # Colossal Blazing Molten-Crystal Siege Stinger Bulb + Curved Spear Tip!
    add("tail_tip", "st_bulb", (-4.8, -5.2, 46.2), (4.8, 4.4, 54.4), u["gld"], {"north": u["cry"]})
    add("tail_tip", "st_core", (-3.4, -4.0, 47.4), (3.4, 3.2, 53.2), u["cry"])
    add("tail_tip", "st_tip1", (-2.2, -14.8, 46.4), (2.2, -4.6, 51.6), u["cry"], rot=(24, 0, 0), orig=(0, -5.0, 49.0))
    add("tail_tip", "st_tip2", (-1.3, -20.8, 42.4), (1.3, -12.6, 47.2), u["cap"], rot=(46, 0, 0), orig=(0, -13.0, 45.6))

    return _fin(sc, cid, "Mini Boss", "QUADRUPED_BEAST", arm, p, tex)


def main() -> None:
    sc = clear_scene()
    info = build_22_forge_scorpion(sc)
    print(f"BUILT_W3_22_SCORPION {info['mob_id']} cuboids={info['cuboids']}", flush=True)


if __name__ == "__main__":
    main()
