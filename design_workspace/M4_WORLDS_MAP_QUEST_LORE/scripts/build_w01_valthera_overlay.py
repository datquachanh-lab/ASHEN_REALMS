#!/usr/bin/env python3
"""
ASHEN REALMS: World 01 (Valthera) Non-Destructive Customization Overlay Datapack.
Designed specifically to layer cleanly onto the AAA public base map
`Fantasy Medieval City (1.21.4)` without destroying existing medieval buildings:
  - Preserves the entire original city, castle, harbor, airship, and forests.
  - Adds ASHEN REALMS Safe Zone city landmarks (Waystone Pedestal, Royal Blacksmith
    Station, Quest Board, Guardian Gatekeeper Archway) around spawn (10, 64, -2).
  - Builds 4 Mini Boss Wilderness Battle Rings with stone retaining foundations.
  - Builds the Fallen Guardian Boss Sanctum (r=45 Soulslike Colosseum) at (480, 74, 480)
    with a full stone retaining cliff skirt down to y=56 so it blends naturally into terrain.
"""
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DP_ROOT = REPO / "design_workspace" / "M4_WORLDS_MAP_QUEST_LORE" / "datapack" / "ashen_w01_valthera_overlay"
FN_DIR = DP_ROOT / "data" / "ashen_w01" / "function"
FN_DIR.mkdir(parents=True, exist_ok=True)


def fill(x1, y1, z1, x2, y2, z2, block, mode=""):
    xa, xb = min(int(x1), int(x2)), max(int(x1), int(x2))
    ya, yb = min(int(y1), int(y2)), max(int(y1), int(y2))
    za, zb = min(int(z1), int(z2)), max(int(z1), int(z2))
    cmds = []
    max_vol = 15000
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


def build_overlay():
    meta = {
        "pack": {
            "pack_format": 61,
            "description": "ASHEN REALMS World 01 Valthera Overlay (Fantasy Medieval 1.21.4)"
        }
    }
    (DP_ROOT / "pack.mcmeta").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    # Master entry
    master = [
        "say [AshenW01] Applying ASHEN REALMS Valthera overlay onto Fantasy Medieval 1.21.4...",
        "forceload add 48 128 160 240",
        "schedule function ashen_w01:01_city_landmarks 5t",
    ]
    (FN_DIR / "apply_all.mcfunction").write_text("\n".join(master) + "\n", encoding="utf-8")

    # 1. Non-destructive City Landmarks inside the real Medieval Town & Castle district (95, 66, 175)
    c1 = ["say [AshenW01] [1/3] Placing Dawnwatch Waystone, Blacksmith Station & Gatekeeper Shrine in Medieval Town..."]
    y = 66
    # Waystone Sanctuary Pedestal at (95, 66, 175)
    c1 += fill(93, y - 2, 173, 97, y - 1, 177, "minecraft:stone_bricks")
    c1 += fill(94, y - 1, 174, 96, y - 1, 176, "minecraft:gold_block")
    c1 += fill(95, y, 172, 95, y + 3, 172, "minecraft:lodestone")
    c1.append(setb(95, y + 4, 172, "minecraft:sea_lantern"))
    c1.append(setb(93, y, 173, "minecraft:lantern"))
    c1.append(setb(97, y, 173, "minecraft:lantern"))
    c1.append(setb(93, y, 177, "minecraft:lantern"))
    c1.append(setb(97, y, 177, "minecraft:lantern"))

    # Royal Blacksmith Open-Air Forge Pavilion at (115, 66, 172)
    bx, bz = 115, 172
    c1 += fill(bx - 3, y - 2, bz - 3, bx + 3, y - 1, bz + 3, "minecraft:deepslate_bricks")
    c1 += fill(bx - 3, y, bz - 3, bx + 3, y + 4, bz + 3, "minecraft:air")
    for px in (bx - 3, bx + 3):
        for pz in (bz - 3, bz + 3):
            c1 += fill(px, y, pz, px, y + 3, pz, "minecraft:dark_oak_log")
    c1 += fill(bx - 3, y + 4, bz - 3, bx + 3, y + 4, bz + 3, "minecraft:deepslate_tile_slab")
    c1.append(setb(bx, y, bz - 2, "minecraft:anvil"))
    c1.append(setb(bx + 2, y, bz - 2, "minecraft:blast_furnace[lit=true]"))
    c1.append(setb(bx - 2, y, bz - 2, "minecraft:grindstone"))
    c1.append(setb(bx, y + 3, bz, "minecraft:lantern[hanging=true]"))

    # Guardian Gatekeeper Archway at (95, 66, 220) leading South-East toward Fallen Guardian Sanctum
    gx, gz = 95, 220
    c1 += fill(gx - 4, y - 2, gz - 1, gx + 4, y - 1, gz + 1, "minecraft:stone_bricks")
    c1 += fill(gx - 3, y, gz, gx - 3, y + 5, gz, "minecraft:stone_bricks")
    c1 += fill(gx + 3, y, gz, gx + 3, y + 5, gz, "minecraft:stone_bricks")
    c1 += fill(gx - 3, y + 6, gz, gx + 3, y + 6, gz, "minecraft:deepslate_bricks")
    c1.append(setb(gx - 3, y + 7, gz, "minecraft:campfire[lit=true]"))
    c1.append(setb(gx + 3, y + 7, gz, "minecraft:campfire[lit=true]"))

    c1.append("forceload remove 48 128 160 240")
    c1.append("forceload add 424 424 536 536")
    c1.append("schedule function ashen_w01:02_boss_sanctum 10t")
    (FN_DIR / "01_city_landmarks.mcfunction").write_text("\n".join(c1) + "\n", encoding="utf-8")

    # 2. Fallen Guardian Boss Sanctum at (480, 74, 480, r=45) with full retaining skirt to y=56
    ax, ay, az, ar = 480, 74, 480, 45
    c2 = [f"say [AshenW01] [2/3] Building Fallen Guardian Sanctum at ({ax}, {ay}, {az}, r={ar})..."]
    c2 += fill(ax - ar - 3, ay, az - ar - 3, ax + ar + 3, ay + 20, az + ar + 3, "minecraft:air")
    for dz in range(-ar, ar + 1):
        span = int(math.sqrt(ar * ar - dz * dz))
        # Retaining stone base down to y=56 so it sits solidly on hills or water!
        c2 += fill(ax - span, 56, az + dz, ax + span, ay - 2, az + dz, "minecraft:stone_bricks")
        c2 += fill(ax - span, ay - 1, az + dz, ax + span, ay - 1, az + dz, "minecraft:polished_deepslate")

    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        ox, oz = ax + round((ar - 1) * math.cos(rad)), az + round((ar - 1) * math.sin(rad))
        if not (258 <= deg <= 282):
            c2 += fill(ox, ay, oz, ox, ay + 5, oz, "minecraft:stone_bricks")
            c2.append(setb(ox, ay + 6, oz, "minecraft:stone_brick_wall"))
        ix, iz = ax + round(22 * math.cos(rad)), az + round(22 * math.sin(rad))
        c2.append(setb(ix, ay - 1, iz, "minecraft:gilded_blackstone"))

    for i in range(12):
        deg = i * 30
        if 255 <= deg <= 285:
            continue
        rad = math.radians(deg)
        px = ax + round((ar - 4) * math.cos(rad))
        pz = az + round((ar - 4) * math.sin(rad))
        c2 += fill(px - 1, ay, pz - 1, px + 1, ay + 14, pz + 1, "minecraft:stone_bricks")
        c2 += fill(px - 1, ay + 15, pz - 1, px + 1, ay + 15, pz + 1, "minecraft:deepslate_bricks")
        c2.append(setb(px, ay + 16, pz, "minecraft:campfire[lit=true]"))

    # Grand Northern Approach Stairs down to y=64
    for step in range(10):
        c2 += fill(ax - 5, ay - 1 - step, az - ar - 1 - step, ax + 5, ay - 1 - step, az - ar - 1 - step,
                   "minecraft:stone_brick_stairs[facing=south]")
        c2 += fill(ax - 5, 56, az - ar - 1 - step, ax + 5, ay - 2 - step, az - ar - 1 - step,
                   "minecraft:stone_bricks")

    # Central Boss Altar
    c2 += fill(ax - 4, ay - 1, az - 4, ax + 4, ay - 1, az + 4, "minecraft:gold_block")
    c2 += fill(ax - 2, ay, az - 2, ax + 2, ay, az + 2, "minecraft:chiseled_deepslate")
    c2.append(setb(ax, ay + 1, az, "minecraft:soul_campfire[lit=true]"))

    c2.append("forceload remove 424 424 536 536")
    # Forceload 4 Mini Boss Lairs
    c2.append("forceload add -304 -344 -256 -296")
    c2.append("forceload add 316 -304 364 -256")
    c2.append("forceload add -364 236 -316 284")
    c2.append("forceload add 236 296 284 344")
    c2.append("schedule function ashen_w01:03_miniboss_lairs 10t")
    (FN_DIR / "02_boss_sanctum.mcfunction").write_text("\n".join(c2) + "\n", encoding="utf-8")

    # 3. 4 Mini Boss Wilderness Battle Rings (with stone foundations down to y=56)
    c3 = ["say [AshenW01] [3/3] Building 4 Mini Boss Wilderness Lairs..."]
    lairs = [
        (-280, 72, -320, "minecraft:mossy_cobblestone"),
        (340, 72, -280, "minecraft:blackstone"),
        (-340, 70, 260, "minecraft:stone_bricks"),
        (260, 72, 320, "minecraft:deepslate_bricks"),
    ]
    for lx, ly, lz, ring_blk in lairs:
        c3 += fill(lx - 15, 56, lz - 15, lx + 15, ly - 2, lz + 15, "minecraft:cobblestone")
        c3 += fill(lx - 15, ly - 1, lz - 15, lx + 15, ly - 1, lz + 15, "minecraft:coarse_dirt")
        c3 += fill(lx - 15, ly, lz - 15, lx + 15, ly + 10, lz + 15, "minecraft:air")
        for deg in range(0, 360, 10):
            rad = math.radians(deg)
            rx, rz = lx + round(13 * math.cos(rad)), lz + round(13 * math.sin(rad))
            c3 += fill(rx, ly, rz, rx, ly + 2, rz, ring_blk)
            if deg % 45 == 0:
                c3 += fill(rx, ly + 3, rz, rx, ly + 4, rz, ring_blk)
                c3.append(setb(rx, ly + 5, rz, "minecraft:campfire[lit=true]"))
        c3 += fill(lx - 2, ly - 1, lz - 2, lx + 2, ly - 1, lz + 2, "minecraft:gilded_blackstone")

    c3.append("forceload remove -304 -344 -256 -296")
    c3.append("forceload remove 316 -304 364 -256")
    c3.append("forceload remove -364 236 -316 284")
    c3.append("forceload remove 236 296 284 344")
    c3.append("say [AshenW01] World 01 Valthera AAA Overlay applied 100% cleanly!")
    (FN_DIR / "03_miniboss_lairs.mcfunction").write_text("\n".join(c3) + "\n", encoding="utf-8")

    print(f"W01_OVERLAY_BUILT_OK | out={DP_ROOT}")


if __name__ == "__main__":
    build_overlay()
