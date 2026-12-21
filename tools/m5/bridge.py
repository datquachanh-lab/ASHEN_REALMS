"""Valthera south crossing. All coordinates are absolute block positions."""
from math import hypot, sqrt


def build(put):
    """Emit the six-span bridge onto a cleared site via put(x, y, z, block)."""
    length = hypot(40, 59)
    span = length / 6
    for x in range(-75, -18):
        for z in range(385, 461):
            dx, dz = x + 27, z - 393
            s = (-40 * dx + 59 * dz) / length
            side = (59 * dx + 40 * dz) / length
            w = abs(side)
            if not 0 <= s <= length + 1e-9 or w > 8.45:
                continue

            def set_at(y, block):
                put(x, y, z, block)

            pier = round(s / span)
            d = abs(s - pier * span)
            grain = (37 * x + 53 * z + 7 * x * z) % 101
            # Pointed cutwaters step back above the dark tidal courses.
            if d <= 1.55 - max(0, w - 5) * .58:
                for y in range(49, 60):
                    if w > 7.25 - max(0, y - 55) * .41:
                        break
                    if y in (50, 55, 59):
                        block = "polished_tuff"
                    elif y < 55:
                        block = "tuff_bricks"
                    else:
                        block = "mossy_stone_bricks" if (grain + y) % 9 == 0 else "stone_bricks"
                    set_at(y, block)
            if w > 8.15:
                continue

            # Elliptical soffit with a projecting ring and pale keystone.
            radius = span / 2 - 1.55
            u = min(1, (span / 2 - d) / radius)
            low = 56 + int(6.1 * sqrt(1 - u * u))
            for y in range(max(60 if d <= 1.55 else 56, low), 64):
                if w > 5 and y > low + 1 and d > 1.55:
                    continue
                if w > 4 and d > span / 2 - .73:
                    block = "polished_diorite"
                elif y == low:
                    block = "polished_andesite"
                else:
                    block = "cracked_stone_bricks" if (grain + y) % 13 == 0 else "stone_bricks"
                set_at(y, block)
            set_at(64, "dark_oak_log[axis=x]" if d < .68 else "spruce_log[axis=z]")
            if w > 4.15:
                deck = "stripped_dark_oak_log[axis=z]"
            elif d < .56:
                deck = "stripped_spruce_log[axis=x]"
            elif 2.55 < w < 3.55:
                deck = "spruce_planks"
            else:
                deck = "oak_planks"
            set_at(65, deck)
            if w <= 6.65 or min(s, length - s) <= 8 or (side > 0 and length-s < 22):
                continue

            # Solid rails stay connected through the diagonal stair steps.
            if d < 1.15:
                set_at(66, "stone_bricks")
                set_at(67, "waxed_weathered_cut_copper")
            else:
                set_at(66, "stripped_spruce_log[axis=z]")
                set_at(67, "dark_oak_slab[type=bottom]")

    # One standard per pier face. Snap to a single voxel on each cap.
    for pier in range(1, 6, 2):
        for sign in (-1, 1):
            x = round(-27 - 40 * pier / 6 + sign * 7.36 * 59 / length)
            z = round(393 + 59 * pier / 6 + sign * 7.36 * 40 / length)
            if sign>0 and pier==5:continue
            for y in range(68, 71):
                put(x, y, z, "spruce_log" if y != 69 else "dark_oak_fence")
            put(x, 71, z, "waxed_weathered_cut_copper")
            put(x, 72, z, "lantern")
            facing = "east" if sign > 0 else "west"
            put(x + sign, 70, z, f"cyan_wall_banner[facing={facing}]")

