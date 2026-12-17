#!/usr/bin/env python3
"""
ASHEN REALMS: World 01 (Valthera) AAA Gothic-Medieval Overlay V3 (1.21.4 Datapack).
Non-destructively upgrades `Fantasy Medieval City (1.21.4)` with:
  1) Ornate Dawnwatch City Landmarks + 6 New NPC Stalls (Bounty Board, Alchemist Tent,
     Combat Training Yard, Scout Post, Gatherer Depot, Lore Library) inside Safe City.
  2) Safe City Perimeter Wall (r=120 around 95, 66, 175) with 12 watchtower bastions &
     4 cardinal gates marking the exact No-Spawn / No-PvP boundary.
  3) Textured Medieval Dirt Roads (dirt_path + coarse_dirt + gravel + lantern signposts)
     connecting Safe City Gates to Zone 1A, Zone 1B, Mini Boss Lairs, and Boss Sanctum.
  4) AAA Gothic Fallen Guardian Sanctum V2 (480, 74, 480, r=45) + 4 Mini Boss Lairs.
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


def build_dirt_road(cmds, x1, z1, x2, z2, road_y=66, width=4, rng=None, label=""):
    """Build a terrain-hugging medieval dirt road using native 1.21.4 `positioned over motion_blocking_no_leaves`."""
    dist = math.hypot(x2 - x1, z2 - z1)
    steps = max(1, int(dist / 2))
    for i in range(steps + 1):
        t = i / steps
        wobble = math.sin(t * math.pi * 2.0) * 5.0 * math.sin(t * math.pi)
        dx = (x2 - x1) / max(dist, 1.0)
        dz = (z2 - z1) / max(dist, 1.0)
        px = round(x1 + (x2 - x1) * t - dz * wobble)
        pz = round(z1 + (z2 - z1) * t + dx * wobble)
        surf = "minecraft:dirt_path"
        if rng:
            r = rng.random()
            if r < 0.28:
                surf = "minecraft:coarse_dirt"
            elif r < 0.45:
                surf = "minecraft:gravel"
        # Snap to exact ground surface (ignoring tree leaves!) and paint road + clear low brush
        pre = f"execute positioned {px} 160 {pz} positioned over motion_blocking_no_leaves run"
        cmds.append(f"{pre} fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 {surf} replace minecraft:grass_block")
        cmds.append(f"{pre} fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 {surf} replace minecraft:dirt")
        cmds.append(f"{pre} fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 {surf} replace minecraft:podzol")
        cmds.append(f"{pre} fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 minecraft:oak_planks replace minecraft:water")
        cmds.append(f"{pre} fill ~-2 ~ ~-2 ~2 ~3 ~2 minecraft:air replace #minecraft:logs")
        cmds.append(f"{pre} fill ~-2 ~ ~-2 ~2 ~3 ~2 minecraft:air replace #minecraft:leaves")
        # Roadside wooden lantern signposts every ~24 blocks
        if i > 3 and i < steps - 3 and i % 12 == 0:
            lx = round(px - dz * 3)
            lz = round(pz + dx * 3)
            lpre = f"execute positioned {lx} 160 {lz} positioned over motion_blocking_no_leaves run"
            cmds.append(f"{lpre} fill ~ ~ ~ ~ ~3 ~ minecraft:spruce_fence")
            cmds.append(f"{lpre} setblock ~ ~4 ~ minecraft:lantern")


def build_safe_city_wall_and_roads():
    """Build terrain-hugging Safe City Perimeter Wall (r=120 around 95, 175) & radiating dirt roads."""
    rng = random.Random(101)
    cx, cz, cr = 95, 175, 120

    # Phase 4A (North Half: z <= 175) & 4B (South Half: z > 175)
    # Clean, continuous, 3-block-thick fortified stone curtain wall at fixed crown y=76
    # with solid masonry foundation down to y=56 (zero gaps, zero floating roofs, bridges water cleanly!)
    w1_n = ["say [AshenW01] [4A/5] Building Solid Continuous Safe City Fortress Wall North Half (r=120, No-Spawn / No-PvP)..."]
    w1_s = ["say [AshenW01] [4B/5] Building Solid Continuous Safe City Fortress Wall South Half (r=120, No-Spawn / No-PvP)..."]
    wall_top = 76
    # Step every 0.5 degree (720 points) with 3x3 column stamps => 100% solid, zero gaps!
    for step in range(720):
        deg = step * 0.5
        if any(abs(((deg - g + 180) % 360) - 180) <= 3.5 for g in (0, 90, 180, 270)):
            continue
        rad = math.radians(deg)
        wx = cx + round(cr * math.cos(rad))
        wz = cz + round(cr * math.sin(rad))
        target_w = w1_n if wz <= cz else w1_s
        # Clear any old floating spikes above the wall
        target_w += fill(wx - 1, wall_top + 2, wz - 1, wx + 1, wall_top + 18, wz + 1, "minecraft:air")
        # Solid 3-block-thick stone brick fortress wall from seabed/valley (y=56) up to wall_top
        target_w += fill(wx - 1, 56, wz - 1, wx + 1, wall_top, wz + 1, "minecraft:stone_bricks")
        # Battlement walkway cap in polished deepslate
        target_w += fill(wx - 1, wall_top + 1, wz - 1, wx + 1, wall_top + 1, wz + 1, "minecraft:deepslate_tile_slab")
        if step % 6 == 0:
            target_w.append(setb(wx, wall_top + 1, wz, "minecraft:stone_brick_wall"))
        if step % 24 == 0:
            target_w.append(setb(wx, wall_top + 2, wz, "minecraft:lantern"))

    # 12 Solid Grounded Watchtower Bastions & 4 Fortified Cardinal Gatehouses (anchored to y=56)
    for i in range(12):
        deg = i * 30
        rad = math.radians(deg)
        gx = cx + round(cr * math.cos(rad))
        gz = cz + round(cr * math.sin(rad))
        target_w = w1_n if gz <= cz else w1_s
        if deg in (0, 90, 180, 270):
            tx, tz = -round(math.sin(rad)), round(math.cos(rad))
            for side in (-5, 5):
                px, pz = gx + tx * side, gz + tz * side
                target_w += fill(px - 3, wall_top + 7, pz - 3, px + 3, wall_top + 22, pz + 3, "minecraft:air")
                target_w += fill(px - 2, 56, pz - 2, px + 2, wall_top + 5, pz + 2, "minecraft:stone_bricks")
                target_w += fill(px - 3, wall_top + 6, pz - 3, px + 3, wall_top + 6, pz + 3, "minecraft:deepslate_bricks")
                target_w.append(setb(px, wall_top + 7, pz, "minecraft:campfire[lit=true]"))
            # Fortified Gatehouse Arch Bridge + clear archway
            target_w += fill(gx - abs(tx) * 4 - 2, wall_top - 2, gz - abs(tz) * 4 - 2,
                             gx + abs(tx) * 4 + 2, wall_top + 1, gz + abs(tz) * 4 + 2, "minecraft:deepslate_bricks")
            target_w += fill(gx - abs(tx) * 3 - 1, 64, gz - abs(tz) * 3 - 1,
                             gx + abs(tx) * 3 + 1, wall_top - 3, gz + abs(tz) * 3 + 1, "minecraft:air")
            target_w.append(setb(gx, wall_top, gz, "minecraft:gold_block"))
        else:
            target_w += fill(gx - 3, wall_top + 6, gz - 3, gx + 3, wall_top + 22, gz + 3, "minecraft:air")
            target_w += fill(gx - 2, 56, gz - 2, gx + 2, wall_top + 4, gz + 2, "minecraft:stone_bricks")
            target_w += fill(gx - 3, wall_top + 5, gz - 3, gx + 3, wall_top + 5, gz + 3, "minecraft:deepslate_bricks")
            target_w.append(setb(gx, wall_top + 6, gz, "minecraft:campfire[lit=true]"))

    w1_n.append("forceload remove -32 48 224 176")
    w1_n.append("forceload add -32 176 224 304")
    w1_n.append("schedule function ashen_w01:04_safe_city_wall_south 10t")

    w1_s.append("forceload remove -32 176 224 304")
    w1_s.append("forceload add 48 272 224 448")
    w1_s.append("forceload add 224 272 480 448")
    w1_s.append("schedule function ashen_w01:05_zone_dirt_roads 10t")

    # Phase 5: Terrain-Hugging Medieval Dirt Roads leading to Wild Zones & Boss Sanctum
    w2 = ["say [AshenW01] [5/5] Building Terrain-Hugging Dirt Roads from Safe City Gates to Wild Zones & Boss Sanctum..."]
    build_dirt_road(w2, 95, 295, 260, 320, width=4, rng=rng)
    build_dirt_road(w2, 260, 320, 480, 425, width=4, rng=rng)
    build_dirt_road(w2, 215, 175, 320, 175, width=3, rng=rng)
    build_dirt_road(w2, -25, 175, -110, 175, width=3, rng=rng)
    build_dirt_road(w2, 95, 55, 95, -20, width=3, rng=rng)

    w2.append("forceload remove 48 272 224 448")
    w2.append("forceload remove 224 272 480 448")
    w2.append("say [AshenW01] World 01 Valthera V3.1 (Terrain-Hugging Safe Wall + Dirt Roads + 12 NPCs + Gothic Sanctum) applied 100% cleanly!")
    return w1_n, w1_s, w2


def build_gothic_pillar(cmds, px, ay, pz, height=16, rng=None):
    cmds += fill(px - 2, ay, pz - 1, px + 2, ay + 1, pz + 1, "minecraft:deepslate_bricks")
    cmds += fill(px - 1, ay, pz - 2, px + 1, ay + 1, pz + 2, "minecraft:deepslate_bricks")
    cmds += fill(px - 1, ay + 2, pz - 1, px + 1, ay + 2, pz + 1, "minecraft:polished_deepslate")
    cmds += fill(px - 1, ay + 3, pz - 1, px + 1, ay + height - 2, pz + 1, "minecraft:stone_bricks")
    for dx in (-1, 1):
        for dz in (-1, 1):
            cmds += fill(px + dx, ay + 4, pz + dz, px + dx, ay + height - 4, pz + dz, "minecraft:deepslate_brick_wall")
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
    top = ay + height - 1
    cmds += fill(px - 1, top - 1, pz - 1, px + 1, top, pz + 1, "minecraft:deepslate_bricks")
    cmds += fill(px - 2, top, pz - 1, px + 2, top, pz + 1, "minecraft:deepslate_tile_slab[type=top]")
    cmds += fill(px - 1, top, pz - 2, px + 1, top, pz + 2, "minecraft:deepslate_tile_slab[type=top]")
    cmds.append(setb(px, top + 1, pz, "minecraft:netherrack"))
    cmds.append(setb(px, top + 2, pz, "minecraft:campfire[lit=true]"))
    for dx, dz in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        cmds.append(setb(px + dx, top + 1, pz + dz, "minecraft:iron_bars"))
        cmds.append(setb(px + dx, top - 2, pz + dz, "minecraft:lantern[hanging=true]"))
    cmds.append(setb(px, ay + 7, pz - 2, "minecraft:red_wall_banner[facing=north]"))
    cmds.append(setb(px, ay + 7, pz + 2, "minecraft:red_wall_banner[facing=south]"))


def build_boss_sanctum_v2(ax=480, ay=74, az=480, ar=45):
    rng = random.Random(4201)
    cmds = [f"say [AshenW01] [2/5] Building AAA Gothic Fallen Guardian Sanctum V2 at ({ax}, {ay}, {az}, r={ar})..."]
    cmds += fill(ax - ar - 6, ay, az - ar - 14, ax + ar + 6, ay + 30, az + ar + 12, "minecraft:air")
    for dz in range(-ar, ar + 1):
        span = int(math.sqrt(ar * ar - dz * dz))
        cmds += fill(ax - span, 56, az + dz, ax + span, ay - 2, az + dz, "minecraft:stone_bricks")
        cmds += fill(ax - span, ay - 1, az + dz, ax + span, ay - 1, az + dz, "minecraft:deepslate_tiles")
    for r in range(6, ar - 3):
        for dx, dz in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            cmds.append(setb(ax + dx * r, ay - 1, az + dz * r, "minecraft:polished_deepslate"))
            if r % 2 == 0:
                cmds.append(setb(ax + dx * r, ay - 1, az + dz * r, "minecraft:gilded_blackstone"))
            sx, sz = -dz, dx
            cmds.append(setb(ax + dx * r + sx, ay - 1, az + dz * r + sz, "minecraft:stone_bricks"))
            cmds.append(setb(ax + dx * r - sx, ay - 1, az + dz * r - sz, "minecraft:stone_bricks"))
        if r <= ar - 6:
            d = int(r * 0.7071)
            for dx, dz in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                cmds.append(setb(ax + dx * d, ay - 1, az + dz * d, "minecraft:chiseled_deepslate"))
    for ring_r, blk in [(14, "minecraft:gold_block"), (24, "minecraft:gilded_blackstone"), (36, "minecraft:polished_andesite")]:
        for deg in range(0, 360, 2):
            rad = math.radians(deg)
            rx, rz = ax + round(ring_r * math.cos(rad)), az + round(ring_r * math.sin(rad))
            cmds.append(setb(rx, ay - 1, rz, blk))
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
                "minecraft:cracked_deepslate_tiles", "minecraft:polished_deepslate",
                "minecraft:cobbled_deepslate", "minecraft:deepslate_bricks",
            ])))
    for deg in range(0, 360, 2):
        if 256 <= deg <= 284:
            continue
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
            arch_lift = round(5.0 * (1.0 - abs(2.0 * t - 1.0) ** 1.35))
            by = ay + 11 + arch_lift
            cmds += fill(bx, by, bz, bx, by + 1, bz, "minecraft:stone_bricks")
            cmds.append(setb(bx, by + 2, bz, "minecraft:deepslate_tile_slab"))
            if s == steps // 2:
                cmds += fill(bx, by - 3, bz, bx, by - 1, bz, "minecraft:chain")
                cmds.append(setb(bx, by - 4, bz, "minecraft:lantern[hanging=true]"))
    tz = az + 34
    cmds += fill(ax - 12, ay, tz - 5, ax + 12, ay, tz + 6, "minecraft:deepslate_bricks")
    cmds += fill(ax - 9, ay + 1, tz - 3, ax + 9, ay + 1, tz + 5, "minecraft:polished_deepslate")
    cmds += fill(ax - 6, ay + 2, tz - 1, ax + 6, ay + 2, tz + 4, "minecraft:gilded_blackstone")
    cmds += fill(ax - 5, ay, tz - 6, ax + 5, ay, tz - 6, "minecraft:deepslate_brick_stairs[facing=south]")
    cmds += fill(ax - 4, ay + 1, tz - 4, ax + 4, ay + 1, tz - 4, "minecraft:deepslate_brick_stairs[facing=south]")
    cmds += fill(ax - 11, ay + 2, tz + 5, ax + 11, ay + 21, tz + 6, "minecraft:stone_bricks")
    for wx in (ax - 7, ax, ax + 7):
        wh = 18 if wx == ax else 13
        cmds += fill(wx - 1, ay + 5, tz + 5, wx + 1, ay + wh, tz + 6, "minecraft:red_stained_glass_pane")
        cmds.append(setb(wx, ay + wh + 1, tz + 5, "minecraft:gold_block"))
    for g in range(10):
        cmds += fill(ax - 10 + g, ay + 21 + g // 2, tz + 5, ax + 10 - g, ay + 21 + g // 2, tz + 6, "minecraft:deepslate_bricks")
    cmds += fill(ax - 1, ay + 22, tz + 5, ax + 1, ay + 27, tz + 6, "minecraft:stone_bricks")
    cmds.append(setb(ax, ay + 28, tz + 5, "minecraft:gold_block"))
    cmds += fill(ax - 2, ay + 3, tz + 2, ax + 2, ay + 8, tz + 3, "minecraft:deepslate_bricks")
    cmds += fill(ax - 1, ay + 3, tz + 1, ax + 1, ay + 3, tz + 2, "minecraft:red_wool")
    for sx in (ax - 6, ax + 6):
        cmds += fill(sx - 1, ay + 2, tz - 1, sx + 1, ay + 4, tz + 1, "minecraft:deepslate_bricks")
        cmds.append(setb(sx, ay + 5, tz, "minecraft:soul_campfire[lit=true]"))
    gz = az - ar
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
    cmds += fill(ax - 6, ay + 11, gz - 3, ax + 6, ay + 14, gz + 2, "minecraft:stone_bricks")
    cmds += fill(ax - 5, ay + 8, gz, ax + 5, ay + 10, gz, "minecraft:iron_bars")
    cmds.append(setb(ax, ay + 12, gz - 4, "minecraft:gold_block"))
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
    cmds += fill(ax - 5, ay - 1, az - 5, ax + 5, ay - 1, az + 5, "minecraft:gold_block")
    cmds += fill(ax - 3, ay, az - 3, ax + 3, ay, az + 3, "minecraft:chiseled_deepslate")
    cmds += fill(ax - 1, ay, az - 1, ax + 1, ay, az + 1, "minecraft:gold_block")
    cmds.append(setb(ax, ay + 1, az, "minecraft:beacon"))
    cmds.append(setb(ax, ay + 2, az, "minecraft:yellow_stained_glass"))
    for bx, bz in [(-4, -4), (4, -4), (-4, 4), (4, 4)]:
        cmds += fill(ax + bx, ay, az + bz, ax + bx, ay + 2, az + bz, "minecraft:deepslate_brick_wall")
        cmds.append(setb(ax + bx, ay + 3, az + bz, "minecraft:soul_lantern"))
    for rx, rz in [(ax - 22, az - 14), (ax + 24, az - 10), (ax - 20, az + 16), (ax + 21, az + 18)]:
        cmds += fill(rx - 1, ay, rz - 1, rx + 1, ay + 4, rz + 1, "minecraft:mossy_stone_bricks")
        cmds += fill(rx, ay + 5, rz, rx, ay + 6, rz, "minecraft:cracked_stone_bricks")
    cmds.append("forceload remove 424 424 536 536")
    cmds.append("forceload add -304 -344 -256 -296")
    cmds.append("forceload add 316 -304 364 -256")
    cmds.append("forceload add -364 236 -316 284")
    cmds.append("forceload add 236 296 284 344")
    cmds.append("schedule function ashen_w01:03_miniboss_lairs 10t")
    return cmds


def build_overlay_v3():
    meta = {
        "pack": {
            "pack_format": 61,
            "description": "ASHEN REALMS World 01 Valthera AAA Overlay V3 (Safe Wall, Dirt Roads, 12 NPCs, Gothic Sanctum)"
        }
    }
    (DP_ROOT / "pack.mcmeta").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    master = [
        "say [AshenW01] Applying ASHEN REALMS Valthera V3 (Safe Wall + Dirt Roads + 12 NPC Stalls + Gothic Sanctum)...",
        "forceload add 48 128 160 240",
        "schedule function ashen_w01:01_city_landmarks 5t",
    ]
    (FN_DIR / "apply_all.mcfunction").write_text("\n".join(master) + "\n", encoding="utf-8")

    # 1. City Landmarks + 6 New Quest/Bounty/Alchemist/Trainer NPC Stalls inside Dawnwatch (95, 66, 175)
    c1 = ["say [AshenW01] [1/5] Building Dawnwatch Waystone, Forge & 6 New Quest/Bounty/Alchemist/Trainer Stalls..."]
    y = 66
    # Waystone Canopy (95, 66, 175)
    c1 += fill(91, y - 2, 171, 99, y - 1, 179, "minecraft:stone_bricks")
    c1 += fill(92, y - 1, 172, 98, y - 1, 178, "minecraft:polished_andesite")
    c1 += fill(94, y - 1, 174, 96, y - 1, 176, "minecraft:gold_block")
    for px in (91, 99):
        for pz in (171, 179):
            c1 += fill(px, y, pz, px, y + 5, pz, "minecraft:deepslate_bricks")
            c1.append(setb(px, y + 6, pz, "minecraft:lantern"))
    c1 += fill(91, y + 6, 171, 99, y + 6, 179, "minecraft:deepslate_tile_slab")
    c1 += fill(95, y, 173, 95, y + 4, 173, "minecraft:lodestone")
    c1.append(setb(95, y + 5, 173, "minecraft:sea_lantern"))

    # Royal Blacksmith Forge (115, 66, 172)
    bx, bz = 115, 172
    c1 += fill(bx - 4, y - 2, bz - 4, bx + 4, y - 1, bz + 4, "minecraft:deepslate_bricks")
    c1 += fill(bx - 4, y, bz - 4, bx + 4, y + 7, bz + 4, "minecraft:air")
    for px in (bx - 4, bx + 4):
        for pz in (bz - 4, bz + 4):
            c1 += fill(px, y, pz, px, y + 4, pz, "minecraft:dark_oak_log")
    for i in range(5):
        c1 += fill(bx - 5 + i, y + 4 + i // 2, bz - 5, bx - 5 + i, y + 4 + i // 2, bz + 5, "minecraft:deepslate_tile_slab")
        c1 += fill(bx + 5 - i, y + 4 + i // 2, bz - 5, bx + 5 - i, y + 4 + i // 2, bz + 5, "minecraft:deepslate_tile_slab")
    c1 += fill(bx + 2, y, bz - 2, bx + 4, y + 9, bz + 2, "minecraft:stone_bricks")
    c1.append(setb(bx, y, bz, "minecraft:anvil"))
    c1.append(setb(bx - 2, y, bz - 2, "minecraft:grindstone"))
    c1.append(setb(bx, y, bz - 3, "minecraft:blast_furnace[lit=true]"))

    # 6 New NPC Functional Stalls (Bounty Board, Gatherer, Alchemist, Scout, Combat Trainer, Lorekeeper)
    stalls = [
        (82, 160, "red_wool", "minecraft:smithing_table"),      # Bounty Master Torvald (Monster Hunting Quests)
        (108, 160, "yellow_wool", "minecraft:barrel"),          # Quartermaster Lyra (Gathering Quests)
        (118, 186, "purple_wool", "minecraft:brewing_stand"),   # Alchemist Vespera (Alchemy & Potions)
        (72, 186, "green_wool", "minecraft:cartography_table"), # Scout Captain Rowan (Exploration Quests)
        (95, 204, "orange_wool", "minecraft:target"),           # Combat Instructor Kaelen (Combat Drills)
        (82, 204, "blue_wool", "minecraft:lectern"),            # Chronicler Evelyn (Lore & Racial Quests)
    ]
    for sx, sz, canopy, prop in stalls:
        c1 += fill(sx - 2, y - 2, sz - 2, sx + 2, y - 1, sz + 2, "minecraft:cobblestone")
        c1 += fill(sx - 2, y, sz - 2, sx + 2, y + 4, sz + 2, "minecraft:air")
        for px in (sx - 2, sx + 2):
            for pz in (sz - 2, sz + 2):
                c1 += fill(px, y, pz, px, y + 3, pz, "minecraft:spruce_fence")
        c1 += fill(sx - 2, y + 4, sz - 2, sx + 2, y + 4, sz + 2, f"minecraft:{canopy}")
        c1.append(setb(sx, y, sz - 1, prop))
        c1.append(setb(sx, y + 3, sz + 1, "minecraft:lantern[hanging=true]"))

    c1.append("forceload remove 48 128 160 240")
    c1.append("forceload add 424 424 536 536")
    c1.append("schedule function ashen_w01:02_boss_sanctum 10t")
    (FN_DIR / "01_city_landmarks.mcfunction").write_text("\n".join(c1) + "\n", encoding="utf-8")

    # 2. AAA Gothic Boss Sanctum V2
    c2 = build_boss_sanctum_v2(480, 74, 480, 45)
    (FN_DIR / "02_boss_sanctum.mcfunction").write_text("\n".join(c2) + "\n", encoding="utf-8")

    # 3. 4 Mini Boss Lairs -> chains into 04_safe_city_wall
    c3 = ["say [AshenW01] [3/5] Building 4 Ruined Mini Boss Lairs..."]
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
    c3.append("forceload add -32 48 224 176")
    c3.append("schedule function ashen_w01:04_safe_city_wall_north 10t")
    (FN_DIR / "03_miniboss_lairs.mcfunction").write_text("\n".join(c3) + "\n", encoding="utf-8")

    # 4 & 5. Safe City Perimeter Wall (split into North & South 144-chunk bands <= 256 limit!) + Dirt Roads
    w1_n, w1_s, w2 = build_safe_city_wall_and_roads()
    (FN_DIR / "04_safe_city_wall_north.mcfunction").write_text("\n".join(w1_n) + "\n", encoding="utf-8")
    (FN_DIR / "04_safe_city_wall_south.mcfunction").write_text("\n".join(w1_s) + "\n", encoding="utf-8")
    (FN_DIR / "05_zone_dirt_roads.mcfunction").write_text("\n".join(w2) + "\n", encoding="utf-8")
    old_w = FN_DIR / "04_safe_city_wall.mcfunction"
    if old_w.exists():
        old_w.unlink()

    print(f"W01_OVERLAY_V3_1_OK | city={len(c1)} | sanctum={len(c2)} | lairs={len(c3)} | wall_n={len(w1_n)} | wall_s={len(w1_s)} | roads={len(w2)}")


if __name__ == "__main__":
    build_overlay_v3()
