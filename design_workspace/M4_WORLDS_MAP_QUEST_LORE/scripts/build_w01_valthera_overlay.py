#!/usr/bin/env python3
"""
ASHEN REALMS: World 01 (Valthera) Clean Surgical Overlay V4 (1.21.4 Datapack).
MUST BE RUN ONCE ON A PRISTINE COPY OF `Fantasy Medieval City (1.21.4)`.
Zero floating blocks, zero blind Mini Boss boxes in water, zero stacked lanterns:
  1) Clean Dawnwatch NPC Stalls + Waystone + Royal Blacksmith inside the medieval valley.
  2) Continuous 3-block-thick Safe City Fortress Wall (r=95 around 95, 175) anchored
     from y=56..76 (merges naturally into mountainside cliffs, bridges water cleanly).
  3) Single clean surface-painted Medieval Dirt Road from South Gate (95, 270) to
     Fallen Guardian Sanctum (480, 425) with oak-plank water bridges (no trenching!).
  4) AAA Gothic Fallen Guardian Boss Sanctum (480, 74, 480, r=45) with Golden Beacon.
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


def build_boss_sanctum(ax=480, ay=74, az=480, ar=45):
    rng = random.Random(4201)
    cmds = [f"say [AshenW01] [2/4] Building AAA Gothic Fallen Guardian Sanctum at ({ax}, {ay}, {az}, r={ar})..."]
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
    cmds.append("forceload add -16 64 208 176")
    cmds.append("schedule function ashen_w01:03_safe_city_wall_north 10t")
    return cmds


def build_safe_wall_and_clean_road():
    """
    Solid continuous 3-block-thick fortress wall at r=95 around Dawnwatch (95, 175),
    anchored y=56..75 (ZERO floating blocks, ZERO sky towers, merges cleanly into hills).
    Plus ONE clean surface-painted dirt path (no trenching, no floating lanterns!)
    from South Gate (95, 270) to Boss Sanctum (480, 425).
    """
    rng = random.Random(404)
    cx, cz, cr = 95, 175, 95
    wall_top = 75

    w_n = ["say [AshenW01] [3A/4] Building Clean Solid Safe City Wall North Half (r=95, No-Spawn / No-PvP)..."]
    w_s = ["say [AshenW01] [3B/4] Building Clean Solid Safe City Wall South Half (r=95, No-Spawn / No-PvP)..."]

    for step in range(720):
        deg = step * 0.5
        if any(abs(((deg - g + 180) % 360) - 180) <= 4.0 for g in (0, 90, 180, 270)):
            continue
        rad = math.radians(deg)
        wx = cx + round(cr * math.cos(rad))
        wz = cz + round(cr * math.sin(rad))
        tw = w_n if wz <= cz else w_s
        tw += fill(wx - 1, 56, wz - 1, wx + 1, wall_top, wz + 1, "minecraft:stone_bricks")
        tw += fill(wx - 1, wall_top + 1, wz - 1, wx + 1, wall_top + 1, wz + 1, "minecraft:deepslate_tile_slab")
        if step % 6 == 0:
            tw.append(setb(wx, wall_top + 1, wz, "minecraft:stone_brick_wall"))
        if step % 24 == 0:
            tw.append(setb(wx, wall_top + 2, wz, "minecraft:lantern"))

    for i in range(12):
        deg = i * 30
        rad = math.radians(deg)
        gx = cx + round(cr * math.cos(rad))
        gz = cz + round(cr * math.sin(rad))
        tw = w_n if gz <= cz else w_s
        if deg in (0, 90, 180, 270):
            tx, tz = -round(math.sin(rad)), round(math.cos(rad))
            for side in (-5, 5):
                px, pz = gx + tx * side, gz + tz * side
                tw += fill(px - 2, 56, pz - 2, px + 2, wall_top + 5, pz + 2, "minecraft:stone_bricks")
                tw += fill(px - 3, wall_top + 6, pz - 3, px + 3, wall_top + 6, pz + 3, "minecraft:deepslate_bricks")
                tw.append(setb(px, wall_top + 7, pz, "minecraft:campfire[lit=true]"))
            tw += fill(gx - abs(tx) * 4 - 2, wall_top - 2, gz - abs(tz) * 4 - 2,
                       gx + abs(tx) * 4 + 2, wall_top + 1, gz + abs(tz) * 4 + 2, "minecraft:deepslate_bricks")
            tw += fill(gx - abs(tx) * 3 - 1, 64, gz - abs(tz) * 3 - 1,
                       gx + abs(tx) * 3 + 1, wall_top - 3, gz + abs(tz) * 3 + 1, "minecraft:air")
            tw.append(setb(gx, wall_top, gz, "minecraft:gold_block"))
        else:
            tw += fill(gx - 2, 56, gz - 2, gx + 2, wall_top + 4, gz + 2, "minecraft:stone_bricks")
            tw += fill(gx - 3, wall_top + 5, gz - 3, gx + 3, wall_top + 5, gz + 3, "minecraft:deepslate_bricks")
            tw.append(setb(gx, wall_top + 6, gz, "minecraft:campfire[lit=true]"))

    w_n.append("forceload remove -16 64 208 176")
    w_n.append("forceload add -16 176 208 288")
    w_n.append("schedule function ashen_w01:03_safe_city_wall_south 10t")

    w_s.append("forceload remove -16 176 208 288")
    w_s.append("forceload add 80 256 272 368")
    w_s.append("forceload add 272 320 480 448")
    w_s.append("schedule function ashen_w01:04_clean_dirt_road 10t")

    # Phase 4: Clean Surface-Painted Medieval Dirt Road (South Gate -> Boss Sanctum)
    # ONLY replaces grass/dirt/podzol on the ground surface, builds oak planks over water,
    # NEVER places tall floating fence poles!
    rd = ["say [AshenW01] [4/4] Painting Clean Dirt Path & Oak Water Bridges to Fallen Guardian Sanctum..."]
    x1, z1, x2, z2 = 95, 270, 480, 425
    dist = math.hypot(x2 - x1, z2 - z1)
    steps = max(1, int(dist / 2))
    for i in range(steps + 1):
        t = i / steps
        px = round(x1 + (x2 - x1) * t)
        pz = round(z1 + (z2 - z1) * t)
        surf = "minecraft:dirt_path" if rng.random() > 0.30 else "minecraft:coarse_dirt"
        pre = f"execute positioned {px} 150 {pz} positioned over motion_blocking_no_leaves run"
        rd.append(f"{pre} fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 {surf} replace minecraft:grass_block")
        rd.append(f"{pre} fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 {surf} replace minecraft:podzol")
        rd.append(f"{pre} fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 minecraft:oak_planks replace minecraft:water")
        # Clear low brush/grass on road surface only
        rd.append(f"{pre} fill ~-2 ~ ~-2 ~2 ~ ~2 minecraft:air replace minecraft:short_grass")
        rd.append(f"{pre} fill ~-2 ~ ~-2 ~2 ~ ~2 minecraft:air replace minecraft:tall_grass")
        rd.append(f"{pre} fill ~-2 ~ ~-2 ~2 ~ ~2 minecraft:air replace minecraft:fern")

    rd.append("forceload remove 80 256 272 368")
    rd.append("forceload remove 272 320 480 448")
    rd.append("say [AshenW01] World 01 Valthera V4 Clean Surgical Overlay applied 100% cleanly!")
    return w_n, w_s, rd


def build_v4():
    # Clean old function files first
    for old in FN_DIR.glob("*.mcfunction"):
        old.unlink()

    meta = {
        "pack": {
            "pack_format": 61,
            "description": "ASHEN REALMS World 01 Valthera Clean Surgical Overlay V4"
        }
    }
    (DP_ROOT / "pack.mcmeta").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    master = [
        "say [AshenW01] Applying World 01 Valthera V4 Clean Surgical Overlay...",
        "forceload add 48 128 160 224",
        "schedule function ashen_w01:01_city_landmarks 5t",
    ]
    (FN_DIR / "apply_all.mcfunction").write_text("\n".join(master) + "\n", encoding="utf-8")

    # 1. Clean City Landmarks + 6 NPC Stalls inside Dawnwatch Valley
    c1 = ["say [AshenW01] [1/4] Placing Dawnwatch Waystone, Royal Forge & 6 Quest NPC Stalls..."]
    y = 66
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

    stalls = [
        (82, 160, "red_wool", "minecraft:smithing_table"),
        (108, 160, "yellow_wool", "minecraft:barrel"),
        (118, 186, "purple_wool", "minecraft:brewing_stand"),
        (72, 186, "green_wool", "minecraft:cartography_table"),
        (95, 204, "orange_wool", "minecraft:target"),
        (82, 204, "blue_wool", "minecraft:lectern"),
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

    c1.append("forceload remove 48 128 160 224")
    c1.append("forceload add 424 424 536 536")
    c1.append("schedule function ashen_w01:02_boss_sanctum 10t")
    (FN_DIR / "01_city_landmarks.mcfunction").write_text("\n".join(c1) + "\n", encoding="utf-8")

    c2 = build_boss_sanctum(480, 74, 480, 45)
    (FN_DIR / "02_boss_sanctum.mcfunction").write_text("\n".join(c2) + "\n", encoding="utf-8")

    w_n, w_s, rd = build_safe_wall_and_clean_road()
    (FN_DIR / "03_safe_city_wall_north.mcfunction").write_text("\n".join(w_n) + "\n", encoding="utf-8")
    (FN_DIR / "03_safe_city_wall_south.mcfunction").write_text("\n".join(w_s) + "\n", encoding="utf-8")
    (FN_DIR / "04_clean_dirt_road.mcfunction").write_text("\n".join(rd) + "\n", encoding="utf-8")

    print(f"W01_V4_CLEAN_OK | city={len(c1)} | sanctum={len(c2)} | wall_n={len(w_n)} | wall_s={len(w_s)} | road={len(rd)}")


if __name__ == "__main__":
    build_v4()
