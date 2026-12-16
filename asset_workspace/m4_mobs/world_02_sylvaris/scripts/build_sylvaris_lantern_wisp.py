"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) #04 Redesign:
sylvaris_lantern_wisp — Luminous Sylvan Lantern-Wisp (Floating High-Elf Spirit Elemental)
Replaces old #04 sylvaris_bark_sprite to eliminate 100% of overlap with #14 sylvaris_elder_treant!
"""
from __future__ import annotations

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
    author_animations,
    clear_scene,
    create_armature,
    export_angled_bbmodel,
    make_atlas_material,
    render_4_views,
    setup_studio,
)
from build_sylvaris_unique_normal_elite import _finalize, _uvs  # noqa: E402


def build_lantern_wisp(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "sylvaris_lantern_wisp"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.32, metallic=0.58)
    u = _uvs()
    arm = create_armature(sc, "LanternWisp", [
        ("root", None, (0, 0, 0)),
        ("body", "root", (0, 0, 17.0)),
        ("head", "body", (0, 0, 26.0)),
        ("wing_l", "body", (5.5, 0, 18.0)),
        ("wing_r", "body", (-5.5, 0, 18.0)),
        ("tail", "body", (0, 0, 9.0)),
        ("leg_l", "body", (3.0, 0, 10.0)),
        ("leg_r", "body", (-3.0, 0, 10.0)),
    ])
    p: list[bpy.types.Object] = []

    def add(b, nm, fp, tp, duv=u["gld"], fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, b, f"lw_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # 1. Floating Glowing Spirit-Flame Crystal Core (levitating 11px above ground!)
    add("body", "core_in", (-3.2, -3.2, 13.4), (3.2, 3.2, 21.8), u["cry"], {"north": u["face"]})
    add("body", "core_top", (-2.0, -2.0, 21.4), (2.0, 2.0, 24.4), u["cry"])
    add("body", "core_bot", (-2.0, -2.0, 11.2), (2.0, 2.0, 13.8), u["cry"])

    # 2. Ornate High-Elf Antique-Gold Filigree Lantern Cage (4 corner ribs + upper/lower lotus collars!)
    add("body", "ring_bot", (-4.8, -4.8, 11.6), (4.8, 4.8, 13.2), u["gld"])
    add("body", "ring_top", (-5.2, -5.2, 22.0), (5.2, 5.2, 23.8), u["gld"])
    for sx in (-4.4, 4.4):
        for sy in (-4.4, 4.4):
            add("body", f"rib_{int(sx)}_{int(sy)}", (sx - 0.65, sy - 0.65, 12.6), (sx + 0.65, sy + 0.65, 22.6), u["gld"])
    # Decorative Side Arch Finials on Cage
    for sgn in (-1.0, 1.0):
        add("body", f"arch_x_{int(sgn)}", (5.4 * sgn - 0.6, -1.6, 15.6), (5.4 * sgn + 0.6, 1.6, 19.6), u["met"], rot=(0, 16 * sgn, 0), orig=(5.4 * sgn, 0, 17.6))

    # 3. Crowned High-Elf Pagoda Cap + Floating Crescent Moon Finial!
    add("head", "cap_1", (-6.2, -6.2, 23.4), (6.2, 6.2, 25.4), u["broc"], {"up": u["gld"]})
    add("head", "cap_2", (-4.2, -4.2, 25.0), (4.2, 4.2, 27.4), u["p2"], {"up": u["gld"]})
    add("head", "spire", (-1.0, -1.0, 27.0), (1.0, 1.0, 32.4), u["gld"])
    # Crescent Moon Halo atop Spire
    add("head", "moon_b", (-3.8, -0.7, 31.8), (3.8, 0.7, 33.2), u["cry"])
    add("head", "moon_l", (3.2, -0.7, 32.6), (4.6, 0.7, 36.8), u["cry"], rot=(0, 0, -14), orig=(3.8, 0, 32.6))
    add("head", "moon_r", (-4.6, -0.7, 32.6), (-3.2, 0.7, 36.8), u["cry"], rot=(0, 0, 14), orig=(-3.8, 0, 32.6))

    # 4. Four Sweeping Translucent Spirit-Petal Wings (Upper + Lower Pair)
    for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
        add(bnm, f"wu1_{bnm}", (5.6 * sgn, -1.0, 18.6), (14.6 * sgn, 0.8, 25.4), u["cap"], {"north": u["cry"]}, rot=(0, -18 * sgn, 24 * sgn), orig=(5.6 * sgn, 0, 19.6))
        add(bnm, f"wu2_{bnm}", (13.4 * sgn, -0.8, 22.8), (19.6 * sgn, 0.8, 27.8), u["cry"], rot=(0, -24 * sgn, 30 * sgn), orig=(13.6 * sgn, 0, 23.8))
        add(bnm, f"wl1_{bnm}", (5.4 * sgn, -0.8, 12.6), (13.0 * sgn, 0.8, 18.0), u["p2"], {"north": u["gld"]}, rot=(0, -14 * sgn, -18 * sgn), orig=(5.4 * sgn, 0, 16.6))
        # Floating Orbiting Spirit-Rune Shards!
        add(bnm, f"orb_{bnm}", (11.0 * sgn - 1.2, -4.4, 15.6), (11.0 * sgn + 1.2, -2.0, 19.6), u["cry"], rot=(18, 22 * sgn, 0), orig=(11.0 * sgn, -3.2, 17.6))

    # 5. Hanging Lotus Tassel + 3 Flowing Spirit-Ribbon Trails Below!
    add("tail", "lotus_b", (-2.4, -2.4, 9.0), (2.4, 2.4, 11.4), u["gld"])
    add("tail", "rib_c", (-1.1, -1.1, 3.2), (1.1, 1.1, 9.2), u["cry"], rot=(10, 0, 0), orig=(0, 0, 9.2))
    add("leg_l", "rib_l", (2.4, -0.8, 4.6), (4.2, 0.8, 10.6), u["broc"], rot=(14, -12, 0), orig=(3.2, 0, 10.4))
    add("leg_r", "rib_r", (-4.2, -0.8, 4.6), (-2.4, 0.8, 10.6), u["broc"], rot=(14, 12, 0), orig=(-3.2, 0, 10.4))

    return _finalize(sc, cid, "Normal", "AVIAN_FLYER", arm, p, tex, {})


def main() -> None:
    sc = clear_scene()
    info = build_lantern_wisp(sc)
    print(f"BUILT_W2_WISP {info['mob_id']:32s} cuboids={info['cuboids']}", flush=True)


if __name__ == "__main__":
    main()
