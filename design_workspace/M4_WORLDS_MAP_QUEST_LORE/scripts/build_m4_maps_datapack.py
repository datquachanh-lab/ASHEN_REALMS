#!/usr/bin/env python3
"""
ASHEN REALMS: M4 Vertical Slice Map Builder V2 (Native Minecraft 1.21.4 Datapack).
Fixes chunk-loading via `forceload` + `schedule ... 5t` chaining so 100% of walls,
towers, roads, buildings, trees, 4 Mini Boss Lairs, Fallen Guardian Sanctum, and
The Nexus Hub place cleanly with zero skipped chunks.
"""
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DP_ROOT = REPO / "design_workspace" / "M4_WORLDS_MAP_QUEST_LORE" / "datapack" / "ashen_m4_world_builder"
FN_DIR = DP_ROOT / "data" / "ashen_maps" / "function"
FN_DIR.mkdir(parents=True, exist_ok=True)


def write_pack_mcmeta():
    meta = {
        "pack": {
            "pack_format": 61,
            "description": "ASHEN REALMS M4 Map Builder V2 (The Nexus & World 01 Valthera)"
        }
    }
    (DP_ROOT / "pack.mcmeta").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def fill(x1, y1, z1, x2, y2, z2, block, mode=""):
    xa, xb = min(int(x1), int(x2)), max(int(x1), int(x2))
    ya, yb = min(int(y1), int(y2)), max(int(y1), int(y2))
    za, zb = min(int(z1), int(z2)), max(int(z1), int(z2))
    cmds = []
    max_vol = 16000
    vol = (xb - xa + 1) * (yb - ya + 1) * (zb - za + 1)
    suffix = f" {mode}" if mode else ""
    if vol <= max_vol:
        cmds.append(f"fill {xa} {ya} {za} {xb} {yb} {zb} {block}{suffix}")
        return cmds
    step_x = max(1, max_vol // max(1, (yb - ya + 1) * (zb - za + 1)))
    cur = xa
    while cur <= xb:
        nxt = min(xb, cur + step_x - 1)
        cmds.append(f"fill {cur} {ya} {za} {nxt} {yb} {zb} {block}{suffix}")
        cur = nxt + 1
    return cmds


def setb(x, y, z, block):
    return f"setblock {int(x)} {int(y)} {int(z)} {block}"


def add_tree(cmds, cx, y, cz, kind="oak"):
    log = "minecraft:spruce_log" if kind == "spruce" else "minecraft:oak_log"
    leaf = "minecraft:spruce_leaves[persistent=true]" if kind == "spruce" else "minecraft:oak_leaves[persistent=true]"
    if kind == "spruce":
        cmds += fill(cx, y, cz, cx, y + 6, cz, log)
        cmds += fill(cx - 2, y + 2, cz - 2, cx + 2, y + 3, cz + 2, leaf)
        cmds += fill(cx - 1, y + 4, cz - 1, cx + 1, y + 5, cz + 1, leaf)
        cmds.append(setb(cx, y + 6, cz, leaf))
        cmds.append(setb(cx, y + 7, cz, leaf))
    else:
        cmds += fill(cx, y, cz, cx, y + 4, cz, log)
        cmds += fill(cx - 2, y + 3, cz - 2, cx + 2, y + 4, cz + 2, leaf)
        cmds += fill(cx - 1, y + 5, cz - 1, cx + 1, y + 5, cz + 1, leaf)


def build_pitched_house(cmds, cx, y, cz, half_w, half_d, wall_h, wall_blk, trim_blk, roof_blk, door_dir="south"):
    x1, x2 = cx - half_w, cx + half_w
    z1, z2 = cz - half_d, cz + half_d
    cmds += fill(x1 - 1, y - 1, z1 - 1, x2 + 1, y - 1, z2 + 1, "minecraft:cobblestone")
    cmds += fill(x1, y, z1, x2, y, z2, "minecraft:spruce_planks")
    cmds += fill(x1, y + 1, z1, x2, y + wall_h + 7, z2, "minecraft:air")
    cmds += fill(x1, y + 1, z1, x2, y + wall_h, z2, wall_blk, "hollow")
    # Timber framing corners + middle beams
    for px in (x1, x2):
        for pz in (z1, z2):
            cmds += fill(px, y + 1, pz, px, y + wall_h + 1, pz, trim_blk)
    cmds += fill(x1, y + 1, z1, x2, y + 1, z1, "minecraft:stone_bricks")
    cmds += fill(x1, y + 1, z2, x2, y + 1, z2, "minecraft:stone_bricks")
    cmds += fill(x1, y + 1, z1, x1, y + 1, z2, "minecraft:stone_bricks")
    cmds += fill(x2, y + 1, z1, x2, y + 1, z2, "minecraft:stone_bricks")
    # Windows
    cmds += fill(x1 + 2, y + 2, z1, x2 - 2, y + 3, z1, "minecraft:glass_pane")
    cmds += fill(x1 + 2, y + 2, z2, x2 - 2, y + 3, z2, "minecraft:glass_pane")
    cmds += fill(x1, y + 2, z1 + 2, x1, y + 3, z2 - 2, "minecraft:glass_pane")
    cmds += fill(x2, y + 2, z1 + 2, x2, y + 3, z2 - 2, "minecraft:glass_pane")
    # Doorway
    if door_dir == "south":
        cmds += fill(cx - 1, y + 1, z2, cx + 1, y + 3, z2, "minecraft:air")
        cmds.append(setb(cx - 2, y + 3, z2 + 1, "minecraft:lantern"))
        cmds.append(setb(cx + 2, y + 3, z2 + 1, "minecraft:lantern"))
    elif door_dir == "north":
        cmds += fill(cx - 1, y + 1, z1, cx + 1, y + 3, z1, "minecraft:air")
        cmds.append(setb(cx - 2, y + 3, z1 - 1, "minecraft:lantern"))
        cmds.append(setb(cx + 2, y + 3, z1 - 1, "minecraft:lantern"))
    elif door_dir == "west":
        cmds += fill(x1, y + 1, cz - 1, x1, y + 3, cz + 1, "minecraft:air")
        cmds.append(setb(x1 - 1, y + 3, cz - 2, "minecraft:lantern"))
        cmds.append(setb(x1 - 1, y + 3, cz + 2, "minecraft:lantern"))
    else:
        cmds += fill(x2, y + 1, cz - 1, x2, y + 3, cz + 1, "minecraft:air")
        cmds.append(setb(x2 + 1, y + 3, cz - 2, "minecraft:lantern"))
        cmds.append(setb(x2 + 1, y + 3, cz + 2, "minecraft:lantern"))
    # Stepped pitched roof
    steps = half_w + 2
    for i in range(steps):
        rx1 = x1 - 1 + i
        rx2 = x2 + 1 - i
        if rx1 > rx2:
            break
        ry = y + wall_h + 1 + i
        cmds += fill(rx1, ry, z1 - 1, rx1, ry, z2 + 1, roof_blk)
        cmds += fill(rx2, ry, z1 - 1, rx2, ry, z2 + 1, roof_blk)
        if rx1 + 1 <= rx2 - 1:
            cmds += fill(rx1 + 1, ry, z1, rx2 - 1, ry, z1, wall_blk)
            cmds += fill(rx1 + 1, ry, z2, rx2 - 1, ry, z2, wall_blk)
    cmds.append(setb(cx, y + wall_h, cz, "minecraft:lantern[hanging=true]"))


def build_tower(cmds, cx, y, cz, radius=6, height=16):
    x1, x2 = cx - radius, cx + radius
    z1, z2 = cz - radius, cz + radius
    cmds += fill(x1, y - 1, z1, x2, y + height, z2, "minecraft:stone_bricks", "hollow")
    cmds += fill(x1, y, z1, x2, y, z2, "minecraft:polished_andesite")
    for px in (x1, x2):
        for pz in (z1, z2):
            cmds += fill(px, y, pz, px, y + height + 1, pz, "minecraft:deepslate_bricks")
    top = y + height
    cmds += fill(x1 - 1, top, z1 - 1, x2 + 1, top, z2 + 1, "minecraft:stone_bricks")
    cmds += fill(x1, top + 1, z1, x2, top + 1, z2, "minecraft:air")
    for i in range(x1 - 1, x2 + 2, 2):
        cmds.append(setb(i, top + 1, z1 - 1, "minecraft:stone_brick_wall"))
        cmds.append(setb(i, top + 1, z2 + 1, "minecraft:stone_brick_wall"))
    for j in range(z1 - 1, z2 + 2, 2):
        cmds.append(setb(x1 - 1, top + 1, j, "minecraft:stone_brick_wall"))
        cmds.append(setb(x2 + 1, top + 1, j, "minecraft:stone_brick_wall"))
    cmds += fill(cx - 1, top + 1, cz - 1, cx + 1, top + 1, cz + 1, "minecraft:netherrack")
    cmds.append(setb(cx, top + 2, cz, "minecraft:campfire[lit=true]"))


def build_nexus_functions():
    y = 100
    entry = [
        "say [AshenMaps] Loading chunks for The Nexus Hub (0, 100, 0)...",
        "forceload add -64 -64 64 64",
        "schedule function ashen_maps:nexus_01_build 5t",
    ]
    cmds = ["say [AshenMaps] Building The Nexus Hub at (0, 100, 0)..."]
    cmds += fill(-58, y - 4, -58, 58, y + 24, 58, "minecraft:air")

    for dz in range(-54, 55):
        span = int(math.sqrt(54 * 54 - dz * dz))
        cmds += fill(-span, y - 2, dz, span, y - 2, dz, "minecraft:deepslate_tiles")
        cmds += fill(-span, y - 1, dz, span, y - 1, dz, "minecraft:smooth_quartz")

    for deg in range(0, 360, 2):
        rad = math.radians(deg)
        ox, oz = round(53 * math.cos(rad)), round(53 * math.sin(rad))
        cmds.append(setb(ox, y - 1, oz, "minecraft:gilded_blackstone"))
        cmds.append(setb(ox, y, oz, "minecraft:quartz_slab"))
        ix, iz = round(26 * math.cos(rad)), round(26 * math.sin(rad))
        cmds.append(setb(ix, y - 1, iz, "minecraft:gold_block"))
        if deg % 10 == 0:
            cmds.append(setb(ix, y - 1, iz, "minecraft:sea_lantern"))

    cmds += fill(-3, y - 1, -50, 3, y - 1, 50, "minecraft:polished_deepslate")
    cmds += fill(-50, y - 1, -3, 50, y - 1, 3, "minecraft:polished_deepslate")
    cmds += fill(0, y - 1, -48, 0, y - 1, 48, "minecraft:gold_block")
    cmds += fill(-48, y - 1, 0, 48, y - 1, 0, "minecraft:gold_block")

    # Central Divine Mark Sanctuary Obelisk
    cmds += fill(-5, y - 1, -5, 5, y - 1, 5, "minecraft:gold_block")
    cmds += fill(-3, y, -3, 3, y, 3, "minecraft:quartz_pillar")
    cmds += fill(-2, y, -2, 2, y, 2, "minecraft:sea_lantern")
    cmds += fill(-1, y + 6, -1, 1, y + 14, 1, "minecraft:gold_block")
    cmds += fill(0, y + 5, 0, 0, y + 16, 0, "minecraft:sea_lantern")
    cmds.append(setb(0, y + 17, 0, "minecraft:beacon"))

    # 7 Floor Portal Arches on Northern Semicircle (r=42)
    portals = [
        (-150, "minecraft:stone_bricks", "minecraft:campfire"),
        (-130, "minecraft:mossy_stone_bricks", "minecraft:shroomlight"),
        (-110, "minecraft:deepslate_bricks", "minecraft:magma_block"),
        (-90, "minecraft:red_sandstone", "minecraft:bone_block"),
        (-70, "minecraft:polished_blackstone_bricks", "minecraft:soul_lantern"),
        (-50, "minecraft:obsidian", "minecraft:gilded_blackstone"),
        (-30, "minecraft:quartz_pillar", "minecraft:gold_block"),
    ]
    for deg, frame_blk, accent_blk in portals:
        rad = math.radians(deg)
        px = round(42 * math.cos(rad))
        pz = round(42 * math.sin(rad))
        cmds += fill(px - 2, y, pz, px - 2, y + 5, pz, frame_blk)
        cmds += fill(px + 2, y, pz, px + 2, y + 5, pz, frame_blk)
        cmds += fill(px - 2, y + 6, pz, px + 2, y + 6, pz, frame_blk)
        cmds += fill(px - 1, y + 1, pz, px + 1, y + 5, pz, "minecraft:purple_stained_glass_pane")
        cmds.append(setb(px, y + 7, pz, accent_blk))
        cmds.append(setb(px - 2, y + 6, pz + 1, "minecraft:lantern"))
        cmds.append(setb(px + 2, y + 6, pz + 1, "minecraft:lantern"))

    # Hub Pavilions
    cmds += fill(18, y, -12, 26, y, -4, "minecraft:polished_blackstone")
    cmds.append(setb(22, y + 1, -11, "minecraft:anvil"))
    cmds.append(setb(24, y + 1, -11, "minecraft:blast_furnace[lit=true]"))
    cmds.append(setb(20, y + 1, -11, "minecraft:grindstone"))
    cmds += fill(-26, y, -12, -18, y, -4, "minecraft:gold_block")
    cmds += fill(-25, y + 4, -11, -19, y + 4, -5, "minecraft:red_wool")
    cmds += fill(-8, y, 20, 8, y, 28, "minecraft:quartz_bricks")
    for fx, banner in [(-6, "white_banner"), (-4, "green_banner"), (-2, "black_banner"),
                       (2, "blue_banner"), (4, "red_banner"), (6, "purple_banner")]:
        cmds.append(setb(fx, y + 1, 27, f"minecraft:{banner}"))

    cmds.append("forceload remove -64 -64 64 64")
    cmds.append("say [AshenMaps] The Nexus Hub built cleanly!")

    (FN_DIR / "build_nexus.mcfunction").write_text("\n".join(entry) + "\n", encoding="utf-8")
    (FN_DIR / "nexus_01_build.mcfunction").write_text("\n".join(cmds) + "\n", encoding="utf-8")
    return len(entry) + len(cmds)


def build_valthera_functions():
    y = 65
    files = {}

    # Master entry: forceload city first, then chain each stage with 10-tick spacing
    files["build_valthera.mcfunction"] = [
        "say [AshenMaps] Starting World 01 - Valthera Vertical Slice build (scheduled chunk-safe)...",
        "forceload add -112 -112 112 112",
        "schedule function ashen_maps:valthera_01_citadel_walls 5t",
    ]

    # PART 1: Dawnwatch Citadel Roads, Curtain Walls, 4 Gatehouses, 4 Corner Towers
    c1 = ["say [AshenMaps] [1/4] Building Dawnwatch Citadel walls, towers & roads..."]
    # Main stone-brick & cobble cross-roads (width 9)
    c1 += fill(-4, y - 1, -108, 4, y - 1, 108, "minecraft:stone_bricks")
    c1 += fill(-3, y - 1, -108, 3, y - 1, 108, "minecraft:cobblestone")
    c1 += fill(-108, y - 1, -4, 108, y - 1, 4, "minecraft:stone_bricks")
    c1 += fill(-108, y - 1, -3, 108, y - 1, 3, "minecraft:cobblestone")
    # Inner ring road around town square (r=46)
    c1 += fill(-48, y - 1, -48, 48, y - 1, -44, "minecraft:cobblestone")
    c1 += fill(-48, y - 1, 44, 48, y - 1, 48, "minecraft:cobblestone")
    c1 += fill(-48, y - 1, -48, -44, y - 1, 48, "minecraft:cobblestone")
    c1 += fill(44, y - 1, -48, 48, y - 1, 48, "minecraft:cobblestone")

    # Street lanterns
    for d in range(16, 106, 18):
        for s in (-1, 1):
            for px, pz in [(s * d, -5), (s * d, 5), (-5, s * d), (5, s * d)]:
                c1 += fill(px, y, pz, px, y + 3, pz, "minecraft:spruce_fence")
                c1.append(setb(px, y + 4, pz, "minecraft:lantern"))

    # Fortress Curtain Wall at +/-102 (height 10, thickness 3; corner towers reach +/-109 inside +/-112)
    W = 102
    for z in (-W, W):
        c1 += fill(-W, y, z - 1, W, y + 9, z + 1, "minecraft:stone_bricks")
        c1 += fill(-W, y + 10, z - 1, W, y + 10, z - 1, "minecraft:stone_brick_wall")
        c1 += fill(-W, y + 10, z + 1, W, y + 10, z + 1, "minecraft:stone_brick_wall")
        c1 += fill(-4, y, z - 2, 4, y + 6, z + 2, "minecraft:air")
        c1 += fill(-4, y + 7, z - 1, 4, y + 7, z + 1, "minecraft:deepslate_bricks")
        c1 += fill(-3, y + 5, z, 3, y + 6, z, "minecraft:iron_bars")
        build_tower(c1, -8, y, z, radius=3, height=13)
        build_tower(c1, 8, y, z, radius=3, height=13)

    for x in (-W, W):
        c1 += fill(x - 1, y, -W, x + 1, y + 9, W, "minecraft:stone_bricks")
        c1 += fill(x - 1, y + 10, -W, x - 1, y + 10, W, "minecraft:stone_brick_wall")
        c1 += fill(x + 1, y + 10, -W, x + 1, y + 10, W, "minecraft:stone_brick_wall")
        c1 += fill(x - 2, y, -4, x + 2, y + 6, 4, "minecraft:air")
        c1 += fill(x - 1, y + 7, -4, x + 1, y + 7, 4, "minecraft:deepslate_bricks")
        c1 += fill(x, y + 5, -3, x, y + 6, 3, "minecraft:iron_bars")
        build_tower(c1, x, y, -8, radius=3, height=13)
        build_tower(c1, x, y, 8, radius=3, height=13)

    for cx in (-W, W):
        for cz in (-W, W):
            build_tower(c1, cx, y, cz, radius=7, height=18)

    c1.append("schedule function ashen_maps:valthera_02_citadel_districts 5t")
    files["valthera_01_citadel_walls.mcfunction"] = c1

    # PART 2: 6 Dawnwatch Districts + 4 Townhouses + Trees & Gardens
    c2 = ["say [AshenMaps] [2/4] Building Dawnwatch Plaza, Blacksmith, Quest Hall, Bazaar, Townhouses & Trees..."]

    # 1) Sanctuary Waystone Plaza (0, 65, 0)
    c2 += fill(-14, y - 1, -14, 14, y - 1, 14, "minecraft:polished_andesite")
    c2 += fill(-12, y - 1, -12, 12, y - 1, 12, "minecraft:stone_bricks")
    c2 += fill(-5, y - 1, -5, 5, y - 1, 5, "minecraft:chiseled_stone_bricks")
    c2 += fill(-2, y - 1, -2, 2, y - 1, 2, "minecraft:gold_block")
    # Waystone monument at (0, 65, -3)
    c2 += fill(-1, y, -4, 1, y, -2, "minecraft:deepslate_bricks")
    c2 += fill(0, y + 1, -3, 0, y + 5, -3, "minecraft:lodestone")
    c2.append(setb(0, y + 6, -3, "minecraft:sea_lantern"))
    for bx, bz in [(-10, -10), (10, -10), (-10, 10), (10, 10)]:
        c2 += fill(bx, y, bz, bx, y + 2, bz, "minecraft:stone_bricks")
        c2.append(setb(bx, y + 3, bz, "minecraft:campfire[lit=true]"))

    # 2) Royal Blacksmith Forge (+32, 65, -18)
    build_pitched_house(c2, 32, y, -18, half_w=9, half_d=7, wall_h=5,
                        wall_blk="minecraft:stone_bricks", trim_blk="minecraft:dark_oak_log",
                        roof_blk="minecraft:deepslate_tile_slab", door_dir="west")
    c2 += fill(38, y + 1, -20, 40, y + 12, -16, "minecraft:deepslate_bricks")
    c2 += fill(38, y + 1, -19, 39, y + 2, -17, "minecraft:air")
    c2.append(setb(39, y, -18, "minecraft:lava"))
    c2.append(setb(38, y + 1, -18, "minecraft:iron_bars"))
    c2.append(setb(34, y + 1, -18, "minecraft:anvil"))
    c2.append(setb(34, y + 1, -16, "minecraft:grindstone"))
    c2.append(setb(34, y + 1, -20, "minecraft:blast_furnace[lit=true]"))

    # 3) Quest & Lore Hall (-32, 65, -18)
    build_pitched_house(c2, -32, y, -18, half_w=9, half_d=7, wall_h=6,
                        wall_blk="minecraft:oak_planks", trim_blk="minecraft:spruce_log",
                        roof_blk="minecraft:spruce_slab", door_dir="east")
    c2 += fill(-35, y + 1, -19, -29, y + 1, -17, "minecraft:dark_oak_slab")
    c2.append(setb(-32, y + 2, -18, "minecraft:cartography_table"))
    c2.append(setb(-34, y + 1, -23, "minecraft:lectern"))

    # 4) Bazaar Quarter (+28, 65, +26)
    for sx, sz, wool in [(20, 24, "red_wool"), (27, 24, "blue_wool"), (34, 24, "yellow_wool"), (27, 32, "green_wool")]:
        c2 += fill(sx - 2, y, sz - 2, sx + 2, y, sz + 2, "minecraft:cobblestone")
        for px in (sx - 2, sx + 2):
            for pz in (sz - 2, sz + 2):
                c2 += fill(px, y + 1, pz, px, y + 3, pz, "minecraft:oak_fence")
        c2 += fill(sx - 2, y + 4, sz - 2, sx + 2, y + 4, sz + 2, f"minecraft:{wool}")
        c2 += fill(sx - 1, y + 1, sz - 1, sx + 1, y + 1, sz - 1, "minecraft:barrel")
        c2.append(setb(sx, y + 3, sz + 2, "minecraft:lantern[hanging=true]"))

    # 5) Guild & Storage Vault (-28, 65, +26)
    build_pitched_house(c2, -28, y, 26, half_w=8, half_d=7, wall_h=5,
                        wall_blk="minecraft:deepslate_bricks", trim_blk="minecraft:spruce_log",
                        roof_blk="minecraft:dark_oak_slab", door_dir="east")
    c2 += fill(-33, y + 1, 22, -33, y + 2, 30, "minecraft:chest")

    # 6) Guardian Gatekeeper Shrine (0, 65, +92)
    c2 += fill(-7, y - 1, 86, 7, y - 1, 98, "minecraft:deepslate_tiles")
    c2 += fill(-6, y, 92, -5, y + 7, 92, "minecraft:stone_bricks")
    c2 += fill(5, y, 92, 6, y + 7, 92, "minecraft:stone_bricks")
    c2 += fill(-6, y + 8, 92, 6, y + 8, 92, "minecraft:deepslate_bricks")
    c2.append(setb(-6, y + 9, 92, "minecraft:campfire[lit=true]"))
    c2.append(setb(6, y + 9, 92, "minecraft:campfire[lit=true]"))

    # 4 Outer Quadrant Medieval Townhouses for lively city skyline
    build_pitched_house(c2, -72, y, -72, half_w=7, half_d=6, wall_h=4,
                        wall_blk="minecraft:spruce_planks", trim_blk="minecraft:oak_log",
                        roof_blk="minecraft:cobblestone_slab", door_dir="south")
    build_pitched_house(c2, 72, y, -72, half_w=7, half_d=6, wall_h=4,
                        wall_blk="minecraft:oak_planks", trim_blk="minecraft:dark_oak_log",
                        roof_blk="minecraft:spruce_slab", door_dir="south")
    build_pitched_house(c2, -72, y, 72, half_w=7, half_d=6, wall_h=4,
                        wall_blk="minecraft:stone_bricks", trim_blk="minecraft:spruce_log",
                        roof_blk="minecraft:dark_oak_slab", door_dir="north")
    build_pitched_house(c2, 72, y, 72, half_w=7, half_d=6, wall_h=4,
                        wall_blk="minecraft:oak_planks", trim_blk="minecraft:spruce_log",
                        roof_blk="minecraft:deepslate_tile_slab", door_dir="north")

    # Courtyard Trees & Greenery
    trees = [
        (-18, -36, "oak"), (18, -36, "spruce"), (-18, 36, "spruce"), (18, 36, "oak"),
        (-56, -24, "spruce"), (56, -24, "oak"), (-56, 24, "oak"), (56, 24, "spruce"),
        (-86, -34, "spruce"), (86, -34, "spruce"), (-86, 34, "oak"), (86, 34, "oak"),
        (-34, -82, "oak"), (34, -82, "spruce"), (-34, 82, "spruce"), (34, 82, "oak"),
    ]
    for tx, tz, kind in trees:
        add_tree(c2, tx, y, tz, kind)

    c2.append("forceload remove -112 -112 112 112")
    c2.append("forceload add 200 -24 240 24")
    c2.append("forceload add -240 -24 -200 24")
    c2.append("forceload add -56 784 56 896")
    c2.append("schedule function ashen_maps:valthera_03_wilds_and_sanctum 10t")
    files["valthera_02_citadel_districts.mcfunction"] = c2

    # PART 3: Wild Landmarks + Fallen Guardian Sanctum (chunks already forceloaded 10t earlier!)
    c3 = ["say [AshenMaps] [3/4] Building Wild Landmarks & Fallen Guardian Sanctum (0, 68, 840, r=45)..."]
    for px, pz, ph in [(212, -10, 7), (220, -10, 5), (228, -10, 8), (212, 10, 6), (228, 10, 4)]:
        c3 += fill(px, y, pz, px + 1, y + ph, pz + 1, "minecraft:mossy_stone_bricks")
    c3 += fill(218, y - 1, -2, 222, y - 1, 2, "minecraft:coarse_dirt")
    c3.append(setb(220, y, 0, "minecraft:campfire[lit=true]"))

    build_tower(c3, -220, y, -8, radius=4, height=9)
    c3 += fill(-228, y, 6, -212, y + 2, 6, "minecraft:spruce_fence")
    c3.append(setb(-220, y, 2, "minecraft:campfire[lit=true]"))

    # Fallen Guardian Boss Sanctum at (0, 68, +840, r=45)
    ax, ay, az, ar = 0, 68, 840, 45
    c3 += fill(ax - ar - 4, ay, az - ar - 4, ax + ar + 4, ay + 20, az + ar + 4, "minecraft:air")
    for dz in range(-ar, ar + 1):
        span = int(math.sqrt(ar * ar - dz * dz))
        c3 += fill(ax - span, ay - 3, az + dz, ax + span, ay - 2, az + dz, "minecraft:deepslate_bricks")
        c3 += fill(ax - span, ay - 1, az + dz, ax + span, ay - 1, az + dz, "minecraft:polished_deepslate")
    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        ox, oz = ax + round((ar - 1) * math.cos(rad)), az + round((ar - 1) * math.sin(rad))
        if not (258 <= deg <= 282):
            c3 += fill(ox, ay, oz, ox, ay + 5, oz, "minecraft:stone_bricks")
            c3.append(setb(ox, ay + 6, oz, "minecraft:stone_brick_wall"))
        ix, iz = ax + round(22 * math.cos(rad)), az + round(22 * math.sin(rad))
        c3.append(setb(ix, ay - 1, iz, "minecraft:gilded_blackstone"))

    for i in range(12):
        deg = i * 30
        if 255 <= deg <= 285:
            continue
        rad = math.radians(deg)
        px = ax + round((ar - 4) * math.cos(rad))
        pz = az + round((ar - 4) * math.sin(rad))
        c3 += fill(px - 1, ay, pz - 1, px + 1, ay + 14, pz + 1, "minecraft:stone_bricks")
        c3 += fill(px - 1, ay + 15, pz - 1, px + 1, ay + 15, pz + 1, "minecraft:deepslate_bricks")
        c3.append(setb(px, ay + 16, pz, "minecraft:campfire[lit=true]"))

    for step in range(4):
        c3 += fill(-6, 65 + step, az - ar - 4 + step, 6, 65 + step, az - ar - 4 + step, "minecraft:stone_brick_stairs[facing=south]")
    c3 += fill(-4, ay - 1, az - 4, 4, ay - 1, az + 4, "minecraft:gold_block")
    c3 += fill(-2, ay, az - 2, 2, ay, az + 2, "minecraft:chiseled_deepslate")
    c3.append(setb(0, ay + 1, az, "minecraft:soul_campfire[lit=true]"))

    c3.append("forceload remove 200 -24 240 24")
    c3.append("forceload remove -240 -24 -200 24")
    c3.append("forceload remove -56 784 56 896")
    # Forceload 4 Mini Boss Lairs for Part 4
    c3.append("forceload add -444 -644 -396 -596")
    c3.append("forceload add 356 -674 404 -626")
    c3.append("forceload add -664 96 -616 144")
    c3.append("forceload add 616 116 664 164")
    c3.append("schedule function ashen_maps:valthera_04_miniboss_lairs 10t")
    files["valthera_03_wilds_and_sanctum.mcfunction"] = c3

    # PART 4: 4 Mini Boss Lairs (exact coords from m4_worlds_regions.yml)
    c4 = ["say [AshenMaps] [4/4] Building 4 Mini Boss Lairs..."]
    lairs = [
        (-420, -620, "minecraft:mossy_cobblestone"),
        (380, -650, "minecraft:blackstone"),
        (-640, 120, "minecraft:stone_bricks"),
        (640, 140, "minecraft:deepslate_bricks"),
    ]
    for lx, lz, ring_blk in lairs:
        c4 += fill(lx - 16, y - 1, lz - 16, lx + 16, y - 1, lz + 16, "minecraft:coarse_dirt")
        c4 += fill(lx - 16, y, lz - 16, lx + 16, y + 10, lz + 16, "minecraft:air")
        for deg in range(0, 360, 10):
            rad = math.radians(deg)
            rx, rz = lx + round(14 * math.cos(rad)), lz + round(14 * math.sin(rad))
            c4 += fill(rx, y, rz, rx, y + 2, rz, ring_blk)
            if deg % 45 == 0:
                c4 += fill(rx, y + 3, rz, rx, y + 4, rz, ring_blk)
                c4.append(setb(rx, y + 5, rz, "minecraft:campfire[lit=true]"))
        c4 += fill(lx - 2, y - 1, lz - 2, lx + 2, y - 1, lz + 2, "minecraft:gilded_blackstone")

    c4.append("forceload remove -444 -644 -396 -596")
    c4.append("forceload remove 356 -674 404 -626")
    c4.append("forceload remove -664 96 -616 144")
    c4.append("forceload remove 616 116 664 164")
    c4.append("say [AshenMaps] World 01 - Valthera Vertical Slice V2 built 100% cleanly!")
    files["valthera_04_miniboss_lairs.mcfunction"] = c4

    # Clean old function files if renamed
    for old in FN_DIR.glob("valthera_*.mcfunction"):
        if old.name not in files:
            old.unlink()

    total = 0
    for fname, lines in files.items():
        (FN_DIR / fname).write_text("\n".join(lines) + "\n", encoding="utf-8")
        total += len(lines)
    return total


if __name__ == "__main__":
    write_pack_mcmeta()
    n_nexus = build_nexus_functions()
    n_val = build_valthera_functions()
    print(f"DATAPACK_V2_OK | nexus_cmds={n_nexus} | valthera_cmds={n_val}")
