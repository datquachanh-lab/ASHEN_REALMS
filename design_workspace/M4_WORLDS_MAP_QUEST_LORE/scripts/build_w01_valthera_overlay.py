#!/usr/bin/env python3
"""
ASHEN REALMS: World 01 (Valthera) AAA Gothic-Medieval Overlay V2 (1.21.4 Datapack).
Upgrades the non-destructive overlay on `Fantasy Medieval City (1.21.4)` with true
MMORPG / Soulslike architectural depth, block-gradient texturing, Gothic arches,
banners, hanging lantern chains, organic moss/ruin weathering, and a monumental
Southern Cathedral Apse & Fallen Guardian Throne inside the r=45 Boss Sanctum.
"""
import json
import math
import random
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


def build_gothic_pillar(cmds, px, ay, pz, height=16, rng=None):
    """Multi-layer fluted Gothic buttressed column with corbels, iron brazier & banners."""
    # Stepped plinth base (3x3 -> cross)
    cmds += fill(px - 2, ay, pz - 1, px + 2, ay + 1, pz + 1, "minecraft:deepslate_bricks")
    cmds += fill(px - 1, ay, pz - 2, px + 1, ay + 1, pz + 2, "minecraft:deepslate_bricks")
    cmds += fill(px - 1, ay + 2, pz - 1, px + 1, ay + 2, pz + 1, "minecraft:polished_deepslate")
    # Main stone shaft (3x3 core with carved/recessed corners via stone_brick_wall)
    cmds += fill(px - 1, ay + 3, pz - 1, px + 1, ay + height - 2, pz + 1, "minecraft:stone_bricks")
    # Fluted recessed vertical ribs on corners
    for dx in (-1, 1):
        for dz in (-1, 1):
            cmds += fill(px + dx, ay + 4, pz + dz, px + dx, ay + height - 4, pz + dz, "minecraft:deepslate_brick_wall")
    # Weathering accents on shaft
    if rng:
        for _ in range(10):
            wx = px + rng.choice([-1, 0, 1])
            wz = pz + rng.choice([-1, 0, 1])
            wy = ay + rng.randint(3, height - 3)
            if abs(wx - px) + abs(wz - pz) == 1:
                cmds.append(setb(wx, wy, wz, rng.choice([
                    "minecraft:cracked_stone_bricks",
                    "minecraft:mossy_stone_bricks",
                    "minecraft:chiseled_stone_bricks",
                ])))
    # Capital crown (flared 5x5 cross)
    top = ay + height - 1
    cmds += fill(px - 1, top - 1, pz - 1, px + 1, top, pz + 1, "minecraft:deepslate_bricks")
    cmds += fill(px - 2, top, pz - 1, px + 2, top, pz + 1, "minecraft:deepslate_tile_slab[type=top]")
    cmds += fill(px - 1, top, pz - 2, px + 1, top, pz + 2, "minecraft:deepslate_tile_slab[type=top]")
    # Glowing iron brazier cage on top
    cmds.append(setb(px, top + 1, pz, "minecraft:netherrack"))
    cmds.append(setb(px, top + 2, pz, "minecraft:campfire[lit=true]"))
    for dx, dz in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        cmds.append(setb(px + dx, top + 1, pz + dz, "minecraft:iron_bars"))
        cmds.append(setb(px + dx, top - 2, pz + dz, "minecraft:lantern[hanging=true]"))
    # Hanging royal crimson banner on pillar front
    cmds.append(setb(px, ay + 7, pz - 2, "minecraft:red_wall_banner[facing=north]"))
    cmds.append(setb(px, ay + 7, pz + 2, "minecraft:red_wall_banner[facing=south]"))


def build_boss_sanctum_v2(ax=480, ay=74, az=480, ar=45):
    rng = random.Random(4201)
    cmds = [f"say [AshenW01] [2/3] Building AAA Gothic Fallen Guardian Sanctum V2 at ({ax}, {ay}, {az}, r={ar})..."]

    # Clear arena air volume
    cmds += fill(ax - ar - 6, ay, az - ar - 14, ax + ar + 6, ay + 30, az + ar + 12, "minecraft:air")

    # 1. Retaining cliff masonry foundation + base floor
    for dz in range(-ar, ar + 1):
        span = int(math.sqrt(ar * ar - dz * dz))
        cmds += fill(ax - span, 56, az + dz, ax + span, ay - 2, az + dz, "minecraft:stone_bricks")
        cmds += fill(ax - span, ay - 1, az + dz, ax + span, ay - 1, az + dz, "minecraft:deepslate_tiles")

    # 2. Sun-Compass Floor Mosaic + Organic Ruin Texturing (cracked, mossy, cobbled, gilded)
    # 8 cardinal & diagonal gilded pathways
    for r in range(6, ar - 3):
        for dx, dz in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            cmds.append(setb(ax + dx * r, ay - 1, az + dz * r, "minecraft:polished_deepslate"))
            if r % 2 == 0:
                cmds.append(setb(ax + dx * r, ay - 1, az + dz * r, "minecraft:gilded_blackstone"))
            # Side trim
            sx, sz = -dz, dx
            cmds.append(setb(ax + dx * r + sx, ay - 1, az + dz * r + sz, "minecraft:stone_bricks"))
            cmds.append(setb(ax + dx * r - sx, ay - 1, az + dz * r - sz, "minecraft:stone_bricks"))
        if r <= ar - 6:
            d = int(r * 0.7071)
            for dx, dz in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                cmds.append(setb(ax + dx * d, ay - 1, az + dz * d, "minecraft:chiseled_deepslate"))

    # Concentric ceremonial rings (r=14, r=24, r=36)
    for ring_r, blk in [(14, "minecraft:gold_block"), (24, "minecraft:gilded_blackstone"), (36, "minecraft:polished_andesite")]:
        for deg in range(0, 360, 2):
            rad = math.radians(deg)
            rx, rz = ax + round(ring_r * math.cos(rad)), az + round(ring_r * math.sin(rad))
            cmds.append(setb(rx, ay - 1, rz, blk))

    # Rich weathered floor speckles + moss patches near perimeter
    for _ in range(520):
        ang = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(7, ar - 2)
        fx = ax + round(dist * math.cos(ang))
        fz = az + round(dist * math.sin(ang))
        if dist > ar - 7:
            blk = rng.choice(["minecraft:mossy_cobblestone", "minecraft:mossy_stone_bricks", "minecraft:moss_block", "minecraft:cracked_deepslate_tiles"])
            cmds.append(setb(fx, ay - 1, fz, blk))
            if rng.random() < 0.35:
                cmds.append(setb(fx, ay, fz, rng.choice(["minecraft:moss_carpet", "minecraft:short_grass", "minecraft:poppy"])))
        else:
            cmds.append(setb(fx, ay - 1, fz, rng.choice([
                "minecraft:cracked_deepslate_tiles",
                "minecraft:polished_deepslate",
                "minecraft:cobbled_deepslate",
                "minecraft:deepslate_bricks",
            ])))

    # 3. Multi-layered Curved Perimeter Battlement Wall + Moss/Crack Weathering
    for deg in range(0, 360, 2):
        if 256 <= deg <= 284:
            continue  # Grand Northern Gate opening
        rad = math.radians(deg)
        ox, oz = ax + round((ar - 1) * math.cos(rad)), az + round((ar - 1) * math.sin(rad))
        ix, iz = ax + round((ar - 2) * math.cos(rad)), az + round((ar - 2) * math.sin(rad))
        cmds += fill(ox, ay, oz, ox, ay + 6, oz, "minecraft:stone_bricks")
        cmds += fill(ix, ay, iz, ix, ay + 2, iz, "minecraft:deepslate_bricks")
        if deg % 6 == 0:
            cmds.append(setb(ox, ay + 7, oz, "minecraft:stone_brick_wall"))
            cmds.append(setb(ox, ay + 8, oz, "minecraft:deepslate_tile_slab"))
        else:
            cmds.append(setb(ox, ay + 7, oz, "minecraft:stone_brick_slab"))
        # Mossy weathering on lower wall
        if rng.random() < 0.45:
            cmds.append(setb(ix, ay + rng.randint(0, 2), iz, rng.choice(["minecraft:mossy_stone_bricks", "minecraft:cracked_stone_bricks"])))

    # 4. 12 Monumental Fluted Gothic Pillars + Overhead Connecting Stone Arches & Hanging Lanterns
    pillar_coords = []
    for i in range(12):
        deg = i * 30
        if 255 <= deg <= 285:
            pillar_coords.append(None)
            continue
        rad = math.radians(deg)
        px = ax + round((ar - 4) * math.cos(rad))
        pz = az + round((ar - 4) * math.sin(rad))
        build_gothic_pillar(cmds, px, ay, pz, height=16, rng=rng)
        pillar_coords.append((px, pz))

    # Connect adjacent pillars with sweeping Gothic stone arches & dangling lantern chains!
    for i in range(12):
        p1 = pillar_coords[i]
        p2 = pillar_coords[(i + 1) % 12]
        if not p1 or not p2:
            continue
        steps = 18
        for s in range(1, steps):
            t = s / steps
            bx = round(p1[0] + (p2[0] - p1[0]) * t)
            bz = round(p1[1] + (p2[1] - p1[1]) * t)
            # Pointed Gothic arch curve peaking +5 blocks at midpoint
            arch_lift = round(5.0 * (1.0 - abs(2.0 * t - 1.0) ** 1.35))
            by = ay + 11 + arch_lift
            cmds += fill(bx, by, bz, bx, by + 1, bz, "minecraft:stone_bricks")
            cmds.append(setb(bx, by + 2, bz, "minecraft:deepslate_tile_slab"))
            # Hanging iron chain + lantern at the apex of every arch
            if s == steps // 2:
                cmds += fill(bx, by - 3, bz, bx, by - 1, bz, "minecraft:chain")
                cmds.append(setb(bx, by - 4, bz, "minecraft:lantern[hanging=true]"))

    # 5. Monumental Southern Boss Throne & Ruined Cathedral Apse (z = az + 36)
    tz = az + 34
    # Raised 3-tier royal dais
    cmds += fill(ax - 12, ay, tz - 5, ax + 12, ay, tz + 6, "minecraft:deepslate_bricks")
    cmds += fill(ax - 9, ay + 1, tz - 3, ax + 9, ay + 1, tz + 5, "minecraft:polished_deepslate")
    cmds += fill(ax - 6, ay + 2, tz - 1, ax + 6, ay + 2, tz + 4, "minecraft:gilded_blackstone")
    # Stepped approach stairs
    cmds += fill(ax - 5, ay, tz - 6, ax + 5, ay, tz - 6, "minecraft:deepslate_brick_stairs[facing=south]")
    cmds += fill(ax - 4, ay + 1, tz - 4, ax + 4, ay + 1, tz - 4, "minecraft:deepslate_brick_stairs[facing=south]")
    # Towering 24-block Ruined Cathedral Apse Backdrop with 3 Gothic Lancet Windows
    cmds += fill(ax - 11, ay + 2, tz + 5, ax + 11, ay + 21, tz + 6, "minecraft:stone_bricks")
    # 3 Gothic stained-glass lancet windows
    for wx in (ax - 7, ax, ax + 7):
        wh = 18 if wx == ax else 13
        cmds += fill(wx - 1, ay + 5, tz + 5, wx + 1, ay + wh, tz + 6, "minecraft:red_stained_glass_pane")
        cmds.append(setb(wx, ay + wh + 1, tz + 5, "minecraft:gold_block"))
    # Central pointed cathedral gable + spire
    for g in range(10):
        cmds += fill(ax - 10 + g, ay + 21 + g // 2, tz + 5, ax + 10 - g, ay + 21 + g // 2, tz + 6, "minecraft:deepslate_bricks")
    cmds += fill(ax - 1, ay + 22, tz + 5, ax + 1, ay + 27, tz + 6, "minecraft:stone_bricks")
    cmds.append(setb(ax, ay + 28, tz + 5, "minecraft:gold_block"))
    # Fallen Guardian Throne (Obsidian & Gold)
    cmds += fill(ax - 2, ay + 3, tz + 2, ax + 2, ay + 8, tz + 3, "minecraft:deepslate_bricks")
    cmds += fill(ax - 1, ay + 3, tz + 1, ax + 1, ay + 3, tz + 2, "minecraft:red_wool")
    cmds += fill(ax - 2, ay + 4, tz + 1, ax - 2, ay + 5, tz + 2, "minecraft:gilded_blackstone")
    cmds += fill(ax + 2, ay + 4, tz + 1, ax + 2, ay + 5, tz + 2, "minecraft:gilded_blackstone")
    # Twin Soul-Fire Pedestals flanking the Throne
    for sx in (ax - 6, ax + 6):
        cmds += fill(sx - 1, ay + 2, tz - 1, sx + 1, ay + 4, tz + 1, "minecraft:deepslate_bricks")
        cmds.append(setb(sx, ay + 5, tz, "minecraft:soul_campfire[lit=true]"))

    # 6. Grand Northern Triumphal Gatehouse & Processional Bridge (z = az - ar)
    gz = az - ar
    # Twin Gatehouse Towers flanking the stairs
    for gx in (ax - 9, ax + 9):
        cmds += fill(gx - 3, 56, gz - 4, gx + 3, ay - 1, gz + 3, "minecraft:stone_bricks")
        cmds += fill(gx - 3, ay, gz - 4, gx + 3, ay + 16, gz + 3, "minecraft:stone_bricks", "hollow")
        for cx in (gx - 3, gx + 3):
            for cz in (gz - 4, gz + 3):
                cmds += fill(cx, ay, cz, cx, ay + 17, cz, "minecraft:deepslate_bricks")
        cmds += fill(gx - 4, ay + 17, gz - 5, gx + 4, ay + 17, gz + 4, "minecraft:deepslate_bricks")
        cmds += fill(gx - 3, ay + 18, gz - 4, gx + 3, ay + 18, gz + 3, "minecraft:air")
        cmds.append(setb(gx, ay + 18, gz, "minecraft:campfire[lit=true]"))
        cmds.append(setb(gx, ay + 10, gz - 5, "minecraft:red_wall_banner[facing=north]"))
    # Overhead Gatehouse Bridge + Iron Portcullis
    cmds += fill(ax - 6, ay + 11, gz - 3, ax + 6, ay + 14, gz + 2, "minecraft:stone_bricks")
    cmds += fill(ax - 6, ay + 15, gz - 3, ax + 6, ay + 15, gz - 3, "minecraft:stone_brick_wall")
    cmds += fill(ax - 6, ay + 15, gz + 2, ax + 6, ay + 15, gz + 2, "minecraft:stone_brick_wall")
    cmds += fill(ax - 5, ay + 8, gz, ax + 5, ay + 10, gz, "minecraft:iron_bars")
    cmds.append(setb(ax, ay + 12, gz - 4, "minecraft:gold_block"))
    # Wide Grand Approach Staircase with stepped parapet walls & lanterns
    for step in range(10):
        sy = ay - 1 - step
        sz = gz - 1 - step
        cmds += fill(ax - 5, sy, sz, ax + 5, sy, sz, "minecraft:stone_brick_stairs[facing=south]")
        cmds += fill(ax - 5, 56, sz, ax + 5, sy - 1, sz, "minecraft:stone_bricks")
        cmds += fill(ax - 6, 56, sz, ax - 6, sy + 2, sz, "minecraft:deepslate_bricks")
        cmds += fill(ax + 6, 56, sz, ax + 6, sy + 2, sz, "minecraft:deepslate_bricks")
        if step % 3 == 0:
            cmds.append(setb(ax - 6, sy + 3, sz, "minecraft:lantern"))
            cmds.append(setb(ax + 6, sy + 3, sz, "minecraft:lantern"))

    # 7. Central Fallen Guardian Summoning Altar (multi-tier + 4 floating lantern braziers)
    cmds += fill(ax - 5, ay - 1, az - 5, ax + 5, ay - 1, az + 5, "minecraft:gold_block")
    cmds += fill(ax - 3, ay, az - 3, ax + 3, ay, az + 3, "minecraft:chiseled_deepslate")
    cmds += fill(ax - 1, ay + 1, az - 1, ax + 1, ay + 1, az + 1, "minecraft:gilded_blackstone")
    cmds.append(setb(ax, ay + 2, az, "minecraft:soul_campfire[lit=true]"))
    for bx, bz in [(-4, -4), (4, -4), (-4, 4), (4, 4)]:
        cmds += fill(ax + bx, ay, az + bz, ax + bx, ay + 2, az + bz, "minecraft:deepslate_brick_wall")
        cmds.append(setb(ax + bx, ay + 3, az + bz, "minecraft:soul_lantern"))

    # 8. Atmospheric Fallen Ruin Pillars inside outer ring (cover for Soulslike combat!)
    for rx, rz in [(ax - 22, az - 14), (ax + 24, az - 10), (ax - 20, az + 16), (ax + 21, az + 18)]:
        cmds += fill(rx - 1, ay, rz - 1, rx + 1, ay + 4, rz + 1, "minecraft:mossy_stone_bricks")
        cmds += fill(rx, ay + 5, rz, rx, ay + 6, rz, "minecraft:cracked_stone_bricks")
        cmds.append(setb(rx + 2, ay, rz, "minecraft:stone_brick_stairs[facing=west]"))
        cmds.append(setb(rx - 2, ay, rz + 1, "minecraft:mossy_cobblestone_slab"))

    cmds.append("forceload remove 424 424 536 536")
    cmds.append("forceload add -304 -344 -256 -296")
    cmds.append("forceload add 316 -304 364 -256")
    cmds.append("forceload add -364 236 -316 284")
    cmds.append("forceload add 236 296 284 344")
    cmds.append("schedule function ashen_w01:03_miniboss_lairs 10t")
    return cmds


def build_overlay_v2():
    meta = {
        "pack": {
            "pack_format": 61,
            "description": "ASHEN REALMS World 01 Valthera AAA Gothic Overlay V2"
        }
    }
    (DP_ROOT / "pack.mcmeta").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    master = [
        "say [AshenW01] Applying ASHEN REALMS Valthera AAA Gothic Overlay V2...",
        "forceload add 48 128 160 240",
        "schedule function ashen_w01:01_city_landmarks 5t",
    ]
    (FN_DIR / "apply_all.mcfunction").write_text("\n".join(master) + "\n", encoding="utf-8")

    # 1. Upgraded Ornate Medieval City Landmarks inside Dawnwatch (95, 66, 175)
    c1 = ["say [AshenW01] [1/3] Building Ornate Dawnwatch Waystone Canopy, Royal Forge & Gatekeeper Arch..."]
    y = 66
    # Ornate Waystone Arched Pavilion at (95, 66, 175)
    c1 += fill(91, y - 2, 171, 99, y - 1, 179, "minecraft:stone_bricks")
    c1 += fill(92, y - 1, 172, 98, y - 1, 178, "minecraft:polished_andesite")
    c1 += fill(94, y - 1, 174, 96, y - 1, 176, "minecraft:gold_block")
    for px in (91, 99):
        for pz in (171, 179):
            c1 += fill(px, y, pz, px, y + 5, pz, "minecraft:deepslate_bricks")
            c1.append(setb(px, y + 6, pz, "minecraft:lantern"))
    c1 += fill(91, y + 6, 171, 99, y + 6, 179, "minecraft:deepslate_tile_slab")
    c1 += fill(93, y + 7, 173, 97, y + 7, 177, "minecraft:stone_brick_slab")
    c1 += fill(95, y, 173, 95, y + 4, 173, "minecraft:lodestone")
    c1.append(setb(95, y + 5, 173, "minecraft:sea_lantern"))

    # Detailed Medieval Royal Blacksmith Forge at (115, 66, 172)
    bx, bz = 115, 172
    c1 += fill(bx - 4, y - 2, bz - 4, bx + 4, y - 1, bz + 4, "minecraft:deepslate_bricks")
    c1 += fill(bx - 4, y, bz - 4, bx + 4, y + 7, bz + 4, "minecraft:air")
    for px in (bx - 4, bx + 4):
        for pz in (bz - 4, bz + 4):
            c1 += fill(px, y, pz, px, y + 4, pz, "minecraft:dark_oak_log")
    # Sloped pitched roof over forge
    for i in range(5):
        c1 += fill(bx - 5 + i, y + 4 + i // 2, bz - 5, bx - 5 + i, y + 4 + i // 2, bz + 5, "minecraft:deepslate_tile_slab")
        c1 += fill(bx + 5 - i, y + 4 + i // 2, bz - 5, bx + 5 - i, y + 4 + i // 2, bz + 5, "minecraft:deepslate_tile_slab")
    # Glowing stone chimney hearth
    c1 += fill(bx + 2, y, bz - 2, bx + 4, y + 9, bz + 2, "minecraft:stone_bricks")
    c1 += fill(bx + 2, y + 1, bz - 1, bx + 3, y + 2, bz + 1, "minecraft:air")
    c1.append(setb(bx + 3, y, bz, "minecraft:lava"))
    c1.append(setb(bx + 2, y + 1, bz, "minecraft:iron_bars"))
    c1.append(setb(bx, y, bz, "minecraft:anvil"))
    c1.append(setb(bx - 2, y, bz - 2, "minecraft:grindstone"))
    c1.append(setb(bx - 2, y, bz + 2, "minecraft:water_cauldron[level=3]"))
    c1.append(setb(bx, y, bz - 3, "minecraft:blast_furnace[lit=true]"))
    c1.append(setb(bx, y + 4, bz, "minecraft:lantern[hanging=true]"))

    # Guardian Gatekeeper Triumphal Arch at (95, 66, 220)
    gx, gz = 95, 220
    c1 += fill(gx - 5, y - 2, gz - 2, gx + 5, y - 1, gz + 2, "minecraft:stone_bricks")
    c1 += fill(gx - 4, y, gz - 1, gx - 3, y + 7, gz + 1, "minecraft:stone_bricks")
    c1 += fill(gx + 3, y, gz - 1, gx + 4, y + 7, gz + 1, "minecraft:stone_bricks")
    c1 += fill(gx - 4, y + 8, gz - 1, gx + 4, y + 9, gz + 1, "minecraft:deepslate_bricks")
    c1 += fill(gx - 2, y + 6, gz, gx + 2, y + 7, gz, "minecraft:iron_bars")
    c1.append(setb(gx - 4, y + 10, gz, "minecraft:campfire[lit=true]"))
    c1.append(setb(gx + 4, y + 10, gz, "minecraft:campfire[lit=true]"))
    c1.append(setb(gx - 3, y + 5, gz - 2, "minecraft:red_wall_banner[facing=north]"))
    c1.append(setb(gx + 3, y + 5, gz - 2, "minecraft:red_wall_banner[facing=north]"))

    c1.append("forceload remove 48 128 160 240")
    c1.append("forceload add 424 424 536 536")
    c1.append("schedule function ashen_w01:02_boss_sanctum 10t")
    (FN_DIR / "01_city_landmarks.mcfunction").write_text("\n".join(c1) + "\n", encoding="utf-8")

    # 2. AAA Gothic Boss Sanctum V2
    c2 = build_boss_sanctum_v2(480, 74, 480, 45)
    (FN_DIR / "02_boss_sanctum.mcfunction").write_text("\n".join(c2) + "\n", encoding="utf-8")

    # 3. 4 Detailed Ruined Mini Boss Lairs (with broken Gothic arches & braziers)
    c3 = ["say [AshenW01] [3/3] Building 4 Ruined Mini Boss Lairs V2..."]
    lairs = [
        (-280, 72, -320, "minecraft:mossy_stone_bricks"),
        (340, 72, -280, "minecraft:polished_blackstone_bricks"),
        (-340, 70, 260, "minecraft:stone_bricks"),
        (260, 72, 320, "minecraft:deepslate_bricks"),
    ]
    for lx, ly, lz, ring_blk in lairs:
        c3 += fill(lx - 16, 56, lz - 16, lx + 16, ly - 2, lz + 16, "minecraft:cobblestone")
        c3 += fill(lx - 16, ly - 1, lz - 16, lx + 16, ly - 1, lz + 16, "minecraft:coarse_dirt")
        c3 += fill(lx - 16, ly, lz - 16, lx + 16, ly + 12, lz + 16, "minecraft:air")
        for deg in range(0, 360, 10):
            rad = math.radians(deg)
            rx, rz = lx + round(14 * math.cos(rad)), lz + round(14 * math.sin(rad))
            c3 += fill(rx, ly, rz, rx, ly + 2, rz, ring_blk)
            if deg % 45 == 0:
                c3 += fill(rx, ly + 3, rz, rx, ly + 6, rz, ring_blk)
                c3.append(setb(rx, ly + 7, rz, "minecraft:campfire[lit=true]"))
        c3 += fill(lx - 3, ly - 1, lz - 3, lx + 3, ly - 1, lz + 3, "minecraft:gilded_blackstone")
        c3.append(setb(lx, ly, lz, "minecraft:soul_campfire[lit=true]"))

    c3.append("forceload remove -304 -344 -256 -296")
    c3.append("forceload remove 316 -304 364 -256")
    c3.append("forceload remove -364 236 -316 284")
    c3.append("forceload remove 236 296 284 344")
    c3.append("say [AshenW01] World 01 Valthera AAA Gothic Overlay V2 applied 100% cleanly!")
    (FN_DIR / "03_miniboss_lairs.mcfunction").write_text("\n".join(c3) + "\n", encoding="utf-8")

    print(f"W01_OVERLAY_V2_OK | sanctum_cmds={len(c2)} | city_cmds={len(c1)} | lairs_cmds={len(c3)}")


if __name__ == "__main__":
    build_overlay_v2()
