"""
ASHEN REALMS: THE ETERNAL TOWER - World 03 (Khaz Drumm) #23 WORLD GUARDIAN REDESIGN:
khazdrumm_iron_colossus — THE GEMSTONE & ORE MOUNTAIN COLOSSUS (~10.5 BLOCKS TALL!!)
A colossal living mountain titan forged from craggy Deepslate, Raw Gold/Iron Ore veins,
and 5 shimmering precious gemstones (Ruby, Sapphire, Emerald, Amethyst, Topaz-Gold) —
ZERO knight armor/shield/hammer overlap with any Mini Boss!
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


def build_23_gem_ore_colossus(sc: bpy.types.Scene):
    cid = "khazdrumm_iron_colossus"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.38, metallic=0.48)
    u = _u()
    # Tile mapping in our dedicated 5-Gemstone & Ore Atlas:
    # p1   = Deepslate Rock laced with Raw Iron & Gold Ore veins
    # p2   = Raw Gold & Copper Ore-rich Basalt
    # dk   = Deep Obsidian Crag Rock
    # broc = BLAZING RUBY RED GEMSTONE
    # gld  = MOLTEN TOPAZ-GOLD GEMSTONE & RAW GOLD ORE
    # met  = RAW IRON / MITHRIL ORE VEIN STONE
    # cry  = RADIANT SAPPHIRE CYAN-BLUE GEMSTONE
    # face = Craggy Geode Titan Face (Glowing Multi-Gem Eyes)
    # cap  = ROYAL AMETHYST VIOLET GEMSTONE
    # ant  = LUMINOUS EMERALD GREEN GEMSTONE
    # lth  = Cracked Magma-Ore Vein Rock

    # HUGE SCALE: S = 1.88 -> total height ~92px * 1.88 = ~173px (~10.8 BLOCKS TALL!!)
    S = 1.88
    arm = _scaled_arm(sc, "GemOreColossusV8", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 0, 26.0)),
        ("torso", "pelvis", (0, 0, 38.0)),
        ("head", "torso", (0, -3.0, 64.0)),
        ("arm_r", "torso", (-20.0, 0, 56.0)),
        ("weapon_r", "arm_r", (-23.0, -5.0, 30.0)),
        ("arm_l", "torso", (20.0, 0, 56.0)),
        ("shield_l", "arm_l", (23.0, -5.0, 30.0)),
        ("leg_r", "pelvis", (-9.5, 0, 26.0)),
        ("leg_l", "pelvis", (9.5, 0, 26.0)),
    ], S)
    p, add = _scaled_adder(sc, arm, mat, "goc", S)

    # 1. COLOSSAL CRAGGY MOUNTAIN-BOULDER LEGS ENCRUSTED WITH EMERALD, RUBY & RAW GOLD ORE!
    for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
        lx = 9.8 * sgn
        # Massive tapered rock-boulder thigh & shin
        add(bnm, f"th_{bnm}", (lx - 5.4, -5.8, 15.0), (lx + 5.4, 5.8, 28.4), u["p1"], {"up": u["p2"]})
        add(bnm, f"crg_{bnm}", (lx + 3.6 * sgn - 2.6, -4.6, 17.6), (lx + 3.6 * sgn + 2.6, 4.6, 27.0), u["p2"], rot=(0, 18 * sgn, 0), orig=(lx, 0, 22.0))
        # Protruding Emerald & Ruby Knee Crystal Clusters!
        add(bnm, f"kn1_{bnm}", (lx - 4.2, -7.8, 12.2), (lx + 4.2, -2.4, 18.8), u["ant"] if sgn > 0 else u["broc"], rot=(-16, 10 * sgn, 0), orig=(lx, -5.0, 15.4))
        add(bnm, f"kn2_{bnm}", (lx + 2.6 * sgn - 1.8, -7.2, 15.6), (lx + 2.6 * sgn + 1.8, -3.2, 22.4), u["gld"], rot=(-22, 24 * sgn, 0), orig=(lx + 2.6 * sgn, -5.2, 16.0))
        add(bnm, f"sh_{bnm}", (lx - 5.8, -6.0, 3.8), (lx + 5.8, 6.0, 15.6), u["dk"], {"north": u["p2"]})
        add(bnm, f"ft_{bnm}", (lx - 6.8, -9.2, 0.0), (lx + 6.8, 6.8, 4.8), u["p1"], {"up": u["gld"]})
        # Jagged Ore-Claw Toes + Ankle Gem Shards
        for ti, (tx, uv) in enumerate(((-4.2, u["cry"]), (0.0, u["gld"]), (4.2, u["cap"]))):
            add(bnm, f"toe{ti}_{bnm}", (lx + tx - 1.3, -11.4, 0.0), (lx + tx + 1.3, -7.8, 3.6), uv)

    # 2. FRACTURED ORE-VEIN PELVIS & WAIST BOULDERS
    add("pelvis", "plv_c", (-12.8, -8.4, 24.4), (12.8, 8.4, 36.2), u["dk"], {"north": u["p2"]})
    add("pelvis", "plv_g", (-5.4, -9.8, 26.8), (5.4, -7.0, 34.8), u["gld"], rot=(0, 0, 45), orig=(0, -8.4, 30.8))
    for sgn in (-1.0, 1.0):
        add("pelvis", f"hip_o_{int(sgn)}", (12.4 * sgn - 3.2, -6.8, 22.0), (12.4 * sgn + 3.2, 6.8, 33.4), u["p2"], rot=(0, 18 * sgn, 0), orig=(12.4 * sgn, 0, 28.0))
        add("pelvis", f"hip_g_{int(sgn)}", (14.4 * sgn - 1.8, -3.4, 26.8), (14.4 * sgn + 1.8, 3.4, 37.8), u["ant"] if sgn > 0 else u["cap"], rot=(-12, 26 * sgn, 0), orig=(14.4 * sgn, 0, 27.6))

    # 3. CAVERNOUS LIVING-MOUNTAIN GEODE TORSO + BLAZING MULTI-GEMSTONE HEART CAVERN!
    add("torso", "back_rk", (-15.4, -4.0, 35.0), (15.4, 11.4, 62.6), u["p1"], {"up": u["p2"]})
    # Asymmetric Craggy Chest Boulders framing a Hollow Glowing Multi-Gem Cavern!
    for sgn in (-1.0, 1.0):
        add("torso", f"ch_rk_{int(sgn)}", (4.8 * sgn if sgn > 0 else -16.2, -12.6, 39.0), (16.2 if sgn > 0 else -4.8, -3.4, 61.4), u["p1"], {"north": u["p2"]}, rot=(-6, 0, 12 * sgn), orig=(10.4 * sgn, -8.0, 50.0))
        add("torso", f"ch_or_{int(sgn)}", (6.2 * sgn if sgn > 0 else -14.8, -13.8, 46.0), (14.8 if sgn > 0 else -6.2, -9.8, 57.6), u["gld"] if sgn > 0 else u["met"], rot=(-8, 0, 14 * sgn), orig=(10.4 * sgn, -11.8, 51.8))
    # Multi-Gemstone Heart-of-the-Mountain Core (Sapphire Center + Ruby, Emerald, Amethyst, Topaz facets!)
    add("torso", "hrt_sap", (-4.4, -12.4, 44.6), (4.4, -7.2, 55.4), u["cry"], rot=(0, 0, 45), orig=(0, -9.8, 50.0))
    add("torso", "hrt_rub", (-6.4, -11.6, 51.6), (-1.8, -7.6, 58.6), u["broc"], rot=(12, -16, -24), orig=(-4.0, -9.6, 55.0))
    add("torso", "hrt_eme", (1.8, -11.6, 51.6), (6.4, -7.6, 58.6), u["ant"], rot=(12, 16, 24), orig=(4.0, -9.6, 55.0))
    add("torso", "hrt_ame", (-5.6, -11.4, 40.4), (-1.2, -7.6, 46.8), u["cap"], rot=(-12, -18, 22), orig=(-3.4, -9.5, 43.6))
    add("torso", "hrt_top", (1.2, -11.4, 40.4), (5.6, -7.6, 46.8), u["gld"], rot=(-12, 18, -22), orig=(3.4, -9.5, 43.6))

    # TOWERING BACK MOUNTAIN-PEAK CRYSTAL SPIRES (9 Giant Jagged Multi-Gem Spires erupting from Back to z = 91px!!)
    back_spires = [
        (0.0,  11.0, 58.0, 3.2, 33.0, -14,   0, u["cry"]),   # Giant Central Sapphire Peak!
        (-7.5, 10.6, 56.0, 2.8, 29.0, -18, -22, u["broc"]),  # Giant Ruby Spire!
        (7.5,  10.6, 56.0, 2.8, 29.0, -18,  22, u["cap"]),   # Giant Amethyst Spire!
        (-13.5, 9.4, 53.0, 2.6, 25.0, -22, -38, u["gld"]),   # Giant Topaz-Gold Spire!
        (13.5,  9.4, 53.0, 2.6, 25.0, -22,  38, u["ant"]),   # Giant Emerald Spire!
        (-4.5, 13.0, 46.0, 2.4, 21.0, -34, -14, u["cap"]),
        (4.5,  13.0, 46.0, 2.4, 21.0, -34,  14, u["broc"]),
        (-11.0,12.2, 42.0, 2.2, 18.0, -38, -30, u["cry"]),
        (11.0, 12.2, 42.0, 2.2, 18.0, -38,  30, u["gld"]),
    ]
    for si, (sx, sy, sz, w, h, rx, ry, uv) in enumerate(back_spires):
        add("torso", f"bsp_{si}", (sx - w, sy - w, sz), (sx + w, sy + w, sz + h), uv, rot=(rx, ry, 0), orig=(sx, sy, sz))

    # 4. CRAGGY GEODE-CROWNED MOUNTAIN HEAD (Jagged Crystal Crown + Glowing Multi-Gem Eyes!)
    add("head", "hd_rk", (-6.8, -9.4, 62.6), (6.8, 3.8, 75.8), u["p1"], {"north": u["face"], "up": u["p2"]})
    add("head", "hd_jw", (-5.8, -10.4, 59.6), (5.8, -2.6, 64.2), u["dk"], {"north": u["gld"]})
    # 7-Spire Jagged Gemstone Mountain Crown!
    crown_spires = [
        (0.0, -6.2, 74.8, 2.0, 13.5, -10,   0, u["cry"]),
        (-3.6, -5.6, 74.2, 1.7, 11.0, -12, -22, u["broc"]),
        (3.6,  -5.6, 74.2, 1.7, 11.0, -12,  22, u["ant"]),
        (-6.6, -3.4, 72.8, 1.6, 10.5, -16, -38, u["gld"]),
        (6.6,  -3.4, 72.8, 1.6, 10.5, -16,  38, u["cap"]),
    ]
    for ci, (cx, cy, cz, w, h, rx, ry, uv) in enumerate(crown_spires):
        add("head", f"hcr_{ci}", (cx - w, cy - w, cz), (cx + w, cy + w, cz + h), uv, rot=(rx, ry, 0), orig=(cx, cy, cz))

    # 5. COLOSSAL ASYMMETRIC GEM-ENCRUSTED BOULDER SHOULDERS & CRUSHER ARMS (NO KNIGHT HAMMER/SHIELD!)
    for sgn, bnm, wbn in ((-1.0, "arm_r", "weapon_r"), (1.0, "arm_l", "shield_l")):
        ax = 20.6 * sgn
        # Massive jagged rock-boulder shoulder mountain!
        add(bnm, f"sh_rk1_{bnm}", (ax - 7.4, -8.8, 49.0), (ax + 7.4, 8.8, 62.4), u["p1"], {"up": u["p2"]}, rot=(0, 16 * sgn, 0), orig=(ax, 0, 56.0))
        add(bnm, f"sh_rk2_{bnm}", (ax + 3.2 * sgn - 5.2, -6.4, 56.8), (ax + 3.2 * sgn + 5.2, 6.4, 67.2), u["dk"], rot=(0, 24 * sgn, 0), orig=(ax, 0, 60.0))
        # 3 Giant Gem Spires erupting from each shoulder!
        gem_set = (u["broc"], u["gld"], u["ant"]) if sgn < 0 else (u["cry"], u["cap"], u["ant"])
        for gi, (gx, gy, h, rx, ry) in enumerate(((2.0, -2.5, 16.5, 14, 24), (5.2, 2.2, 14.0, -16, 38), (-1.5, 3.6, 12.5, -24, 12))):
            sx = ax + gx * sgn
            add(bnm, f"shg{gi}_{bnm}", (sx - 2.2, gy - 2.2, 62.0), (sx + 2.2, gy + 2.2, 62.0 + h), gem_set[gi], rot=(rx, ry * sgn, 0), orig=(sx, gy, 62.4))
        # Floating Orbiting Ore-Gem Boulder around each shoulder!
        ox = (ax + 11.0 * sgn)
        add(bnm, f"orb_{bnm}", (ox - 2.6, -2.6, 66.0), (ox + 2.6, 2.6, 71.2), gem_set[0], rot=(25, 35 * sgn, 20), orig=(ox, 0, 68.6))
        # Upper Arm Boulder + Glowing Ore Elbow
        add(bnm, f"ua_{bnm}", (ax - 5.2, -5.2, 37.6), (ax + 5.2, 5.2, 50.4), u["p2"])
        add(bnm, f"elb_{bnm}", (ax + 2.8 * sgn - 2.6, 2.6, 37.4), (ax + 2.8 * sgn + 2.6, 7.6, 44.4), gem_set[1], rot=(-20, 18 * sgn, 0), orig=(ax + 2.8 * sgn, 4.0, 40.0))
        # COLOSSAL CRAGGY GEM-CRUSHER FOREARM & TITAN FIST (attached to weapon_r / shield_l for massive impact swings!)
        fx = 23.0 * sgn
        add(wbn, f"fa_{wbn}", (fx - 6.4, -8.4, 22.8), (fx + 6.4, 5.6, 39.2), u["p1"], {"north": u["p2"]}, rot=(14, 0, 0), orig=(fx, -2.0, 38.0))
        add(wbn, f"fst_{wbn}", (fx - 7.8, -11.6, 14.2), (fx + 7.8, 3.8, 25.4), u["dk"], {"north": gem_set[0], "down": u["gld"]}, rot=(14, 0, 0), orig=(fx, -4.0, 22.0))
        # 4 Giant Knuckle Gemstone Spikes on each Titan Fist!
        for ki, (kx, ky, kz, uv) in enumerate((
            (5.4 * sgn, -10.8, 18.6, gem_set[0]),
            (1.6 * sgn, -12.6, 17.4, u["gld"]),
            (-2.4 * sgn, -12.4, 17.8, gem_set[1]),
            (6.4 * sgn, -5.2, 26.8, gem_set[2]),
        )):
            add(wbn, f"knk{ki}_{wbn}", (fx + kx - 2.0, ky - 2.0, kz - 2.0), (fx + kx + 2.0, ky + 2.0, kz + 5.6), uv, rot=(36, 18 * sgn, 0), orig=(fx + kx, ky, kz))

    return _fin(sc, cid, "World Guardian", "COLOSSAL_GEM_ORE_TITAN", arm, p, tex)


def main() -> None:
    sc = clear_scene()
    info = build_23_gem_ore_colossus(sc)
    print(f"BUILT_W3_23_GEM_COLOSSUS {info['mob_id']} cuboids={info['cuboids']}", flush=True)


if __name__ == "__main__":
    main()
