"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
V11 Organic Texture Atlas Generator (23 bespoke 128x128 pixel-art atlases):
  - Overlapping hexagonal/imbricated Dragon Scales with specular ridge highlights (zero boxy borders!)
  - Cracked Volcanic Obsidian with glowing magma/elemental fissures
  - Faceted Elemental Crystals (Fire / Frost / Storm / Arcane-Void) with luminous cores
  - Ancient Draconic Gold-Bronze filigree & embossed scale trim
  - Leathery Dragon Wing Membrane with glowing elemental veins
  - Fierce Slit-Pupil Draconic / Wyvern / Dragonkin / Elemental Guardian faces
"""
from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
TEX_DIR = MOB_ROOT / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)


def _clamp(v: float) -> int:
    return max(0, min(255, int(round(v))))


def _tint(rgb: tuple[int, int, int], f: float) -> tuple[int, int, int]:
    return (_clamp(rgb[0] * f), _clamp(rgb[1] * f), _clamp(rgb[2] * f))


def _mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        _clamp(a[0] * (1.0 - t) + b[0] * t),
        _clamp(a[1] * (1.0 - t) + b[1] * t),
        _clamp(a[2] * (1.0 - t) + b[2] * t),
    )


def _draw_dragon_scales(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], hi: tuple[int, int, int], seed: int) -> None:
    """Imbricated overlapping dragon scales with central keel ridge and recessed dark seams."""
    rng = random.Random(seed)
    for y in range(32):
        row = y // 6
        ly = y % 6
        x_off = 3 if (row % 2 == 1) else 0
        for x in range(32):
            lx = (x + x_off) % 6
            dx = abs(lx - 2.5)
            # Rounded scale tip silhouette
            edge_dist = dx * 0.75 + (ly * 0.55)
            noise = rng.uniform(-0.04, 0.04)
            col = _tint(base, 0.96 + noise)
            if ly == 5 or edge_dist > 3.6:
                col = _mix(col, dark, 0.62)
            elif dx < 0.8 and ly in (1, 2, 3):
                col = _mix(col, hi, 0.42)
            elif ly in (0, 1):
                col = _mix(col, hi, 0.20)
            img.putpixel((ox + x, oy + y), col)


def _draw_volcanic_obsidian(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], glow: tuple[int, int, int], hi: tuple[int, int, int], seed: int) -> None:
    """Glassy volcanic obsidian rock with jagged luminous magma/elemental fissures."""
    rng = random.Random(seed)
    for y in range(32):
        for x in range(32):
            f1 = math.sin(x * 0.42 + y * 0.25 + seed)
            f2 = math.cos(x * 0.28 - y * 0.47 + seed * 0.7)
            cr = abs(f1 + f2)
            grain = rng.uniform(-0.06, 0.06)
            col = _tint(base, 0.92 + grain + 0.08 * f1)
            if cr < 0.14:
                col = _mix(glow, (255, 245, 220), 0.38)
            elif cr < 0.28:
                col = _mix(col, glow, 0.68)
            elif (x * 5 + y * 9 + seed) % 23 == 0:
                col = _mix(col, hi, 0.35)
            img.putpixel((ox + x, oy + y), col)


def _draw_elemental_crystal(img: Image.Image, ox: int, oy: int, core: tuple[int, int, int], mid: tuple[int, int, int], dark: tuple[int, int, int], seed: int) -> None:
    """Faceted radiant elemental crystal with diagonal refraction planes and bright core."""
    rng = random.Random(seed)
    for y in range(32):
        for x in range(32):
            facet = math.sin((x + y) * 0.34 + seed) * math.cos((x - y) * 0.29 - seed)
            dist = math.hypot(x - 15.5, y - 15.5) / 22.0
            noise = rng.uniform(-0.03, 0.03)
            t = max(0.0, min(1.0, 0.55 + facet * 0.45 - dist * 0.38 + noise))
            if t > 0.74:
                col = _mix(core, (255, 255, 255), (t - 0.74) * 2.2)
            elif t > 0.36:
                col = _mix(mid, core, (t - 0.36) / 0.38)
            else:
                col = _mix(dark, mid, t / 0.36)
            # Crisp crystalline facet edge glint
            if abs((x * 2 + y) % 13 - 6) == 0 and t > 0.45:
                col = _mix(col, (255, 255, 255), 0.30)
            img.putpixel((ox + x, oy + y), col)


def _draw_draconic_gold(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], glow: tuple[int, int, int], seed: int) -> None:
    """Ancient draconic forged gold-bronze with diamond runic inlay and specular sheen."""
    rng = random.Random(seed)
    hi = _tint(base, 1.24)
    for y in range(32):
        for x in range(32):
            sheen = 0.12 * math.sin((x + y) * 0.32 + seed)
            col = _tint(base, 0.94 + sheen + rng.uniform(-0.03, 0.03))
            dm = abs((x % 8) - 4) + abs((y % 8) - 4)
            if dm == 3:
                col = _mix(col, dark, 0.52)
            elif dm <= 1:
                col = _mix(col, glow, 0.55)
            elif (x + y) % 11 == 0:
                col = _mix(col, hi, 0.32)
            img.putpixel((ox + x, oy + y), col)


def _draw_wing_membrane(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], vein: tuple[int, int, int], dark: tuple[int, int, int], seed: int) -> None:
    """Leathery dragon wing membrane with radiating luminous elemental veins."""
    rng = random.Random(seed)
    for y in range(32):
        for x in range(32):
            ripple = 0.08 * math.sin(y * 0.5 + x * 0.15 + seed)
            col = _tint(base, 0.94 + ripple + rng.uniform(-0.04, 0.04))
            # Radiating rib veins
            if (x % 8 == 0) or (abs((y - (x % 8) * 2) % 12) == 0):
                col = _mix(col, vein, 0.62)
            elif y > 26:
                col = _mix(col, dark, 0.45)
            img.putpixel((ox + x, oy + y), col)


def _draw_horn_bone(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], seed: int) -> None:
    """Ridged ancient dragon horn / ivory fang with horizontal growth rings."""
    rng = random.Random(seed)
    hi = _tint(base, 1.18)
    for y in range(32):
        ring = 0.11 * math.sin(y * 1.15 + seed)
        for x in range(32):
            col = _tint(base, 0.94 + ring + rng.uniform(-0.03, 0.03))
            if y % 5 == 0:
                col = _mix(col, dark, 0.48)
            elif x in (13, 14, 15, 16):
                col = _mix(col, hi, 0.28)
            img.putpixel((ox + x, oy + y), col)


def _draw_draconic_face(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], eye: tuple[int, int, int], dark: tuple[int, int, int], seed: int, mode: str = "scale") -> None:
    """Fierce slit-pupil Draconic / Wyvern / Elemental Guardian face."""
    if mode == "obsidian":
        _draw_volcanic_obsidian(img, ox, oy, base, eye, _tint(base, 1.3), seed)
    elif mode == "crystal":
        _draw_elemental_crystal(img, ox, oy, eye, base, dark, seed)
    else:
        _draw_dragon_scales(img, ox, oy, base, dark, _tint(base, 1.28), seed)

    # Brow ridge shadow + angled glowing reptilian slit eyes
    for sx0, sx1, dir_s in ((3, 12, 1), (20, 29, -1)):
        for y in range(8, 17):
            for x in range(sx0, sx1):
                if abs((y - 12) - dir_s * (x - (sx0 + sx1) * 0.5) * 0.35) < 3.0:
                    img.putpixel((ox + x, oy + y), _tint(dark, 0.42))
        for y in range(10, 15):
            for x in range(sx0 + 1, sx1 - 1):
                cx = (sx0 + sx1) // 2
                if abs((y - 12) - dir_s * (x - cx) * 0.35) < 1.8:
                    # Vertical slit pupil in bright eye!
                    if x == cx and y in (11, 12, 13):
                        img.putpixel((ox + x, oy + y), _tint(dark, 0.25))
                    else:
                        col = _mix(eye, (255, 255, 240), 0.55) if abs(x - cx) == 1 else eye
                        img.putpixel((ox + x, oy + y), col)

    # Flared nostrils & fanged draconic maw
    for nx in (11, 12, 19, 20):
        for ny in (19, 20):
            img.putpixel((ox + nx, oy + ny), _tint(dark, 0.35))
    for x in range(5, 27):
        img.putpixel((ox + x, oy + 25), _tint(dark, 0.3))
        img.putpixel((ox + x, oy + 26), _mix(eye, dark, 0.55))
        if x in (7, 11, 15, 20, 24):
            img.putpixel((ox + x, oy + 25), (242, 238, 224))
            img.putpixel((ox + x, oy + 27), (225, 218, 200))


def build_draconis_atlas(pal: dict, idx: int) -> Path:
    img = Image.new("RGB", (128, 128), pal["dk"])
    s = idx * 61 + 29
    kind = pal.get("kind", "scale")

    # Row 0: p1 (primary dragon scale/obsidian/crystal), p2 (belly/secondary scale), dk (deep volcanic obsidian), broc (wing membrane)
    if kind == "obsidian":
        _draw_volcanic_obsidian(img, 0, 0, pal["p1"], pal["cry"], pal["gld"], s + 1)
        _draw_dragon_scales(img, 32, 0, pal["p2"], pal["dk"], pal["gld"], s + 2)
    elif kind == "crystal":
        _draw_elemental_crystal(img, 0, 0, pal["p1"], pal["p2"], pal["dk"], s + 1)
        _draw_dragon_scales(img, 32, 0, pal["p2"], pal["dk"], pal["cry"], s + 2)
    else:
        _draw_dragon_scales(img, 0, 0, pal["p1"], pal["dk"], pal["gld"], s + 1)
        _draw_dragon_scales(img, 32, 0, pal["p2"], pal["dk"], pal["cry"], s + 2)

    _draw_volcanic_obsidian(img, 64, 0, pal["dk"], pal["cry"], pal["met"], s + 3)
    _draw_wing_membrane(img, 96, 0, pal["broc"], pal["cry"], pal["dk"], s + 4)

    # Row 1: gld (draconic gold-bronze), met (forged obsidian-steel), cry (elemental core crystal), face
    _draw_draconic_gold(img, 0, 32, pal["gld"], pal["dk"], pal["cry"], s + 5)
    _draw_volcanic_obsidian(img, 32, 32, pal["met"], pal["cap"], pal["gld"], s + 6)
    _draw_elemental_crystal(img, 64, 32, pal["cry"], pal["cap"], pal["dk"], s + 7)
    _draw_draconic_face(img, 96, 32, pal["face"], pal["eye"], pal["dk"], s + 8, mode=pal.get("fmode", kind))

    # Row 2: cap (secondary elemental energy), ant (dragon horn / ivory fang), lth (dark scale-hide), hoof (claw obsidian)
    _draw_elemental_crystal(img, 0, 64, pal["cap"], pal["broc"], pal["dk"], s + 9)
    _draw_horn_bone(img, 32, 64, pal["ant"], pal["dk"], s + 10)
    _draw_wing_membrane(img, 64, 64, pal["lth"], pal["gld"], pal["dk"], s + 11)
    _draw_volcanic_obsidian(img, 96, 64, _tint(pal["dk"], 0.78), pal["cry"], pal["met"], s + 12)

    # Row 3: extra scale/crystal/gold/obsidian
    _draw_dragon_scales(img, 0, 96, pal["p1"], pal["dk"], pal["cry"], s + 13)
    _draw_elemental_crystal(img, 32, 96, pal["cry"], pal["gld"], pal["dk"], s + 14)
    _draw_draconic_gold(img, 64, 96, pal["gld"], pal["dk"], pal["cap"], s + 15)
    _draw_volcanic_obsidian(img, 96, 96, pal["dk"], pal["cap"], pal["gld"], s + 16)

    out = TEX_DIR / f"{pal['id']}_128.png"
    img.save(out)
    return out


PALETTES: list[dict] = [
    # 12 Normal Mobs (#01-#12)
    {"id": "draconis_ember_drakeling", "kind": "scale", "p1": (162, 42, 30), "p2": (212, 118, 48), "dk": (38, 22, 24), "broc": (132, 34, 24), "gld": (214, 162, 62), "met": (68, 52, 54), "cry": (255, 138, 36), "cap": (255, 82, 28), "face": (172, 48, 32), "eye": (255, 224, 72), "ant": (222, 198, 152), "lth": (92, 36, 28)},
    {"id": "draconis_obsidian_salamander", "kind": "obsidian", "p1": (44, 38, 52), "p2": (134, 52, 28), "dk": (22, 18, 28), "broc": (108, 36, 22), "gld": (196, 132, 52), "met": (58, 50, 68), "cry": (255, 108, 26), "cap": (244, 62, 22), "face": (48, 40, 56), "eye": (255, 184, 48), "ant": (198, 174, 138), "lth": (68, 34, 30)},
    {"id": "draconis_volt_wyrmling", "kind": "scale", "p1": (36, 86, 142), "p2": (122, 182, 218), "dk": (20, 32, 58), "broc": (48, 112, 172), "gld": (242, 204, 72), "met": (58, 76, 108), "cry": (118, 236, 255), "cap": (255, 226, 78), "face": (42, 94, 152), "eye": (255, 242, 112), "ant": (224, 232, 242), "lth": (38, 62, 98)},
    {"id": "draconis_frost_basilisk", "kind": "crystal", "p1": (96, 182, 228), "p2": (56, 104, 152), "dk": (24, 42, 68), "broc": (76, 146, 198), "gld": (184, 214, 236), "met": (62, 86, 114), "cry": (162, 242, 255), "cap": (92, 198, 255), "face": (78, 154, 204), "eye": (212, 255, 255), "ant": (216, 238, 248), "lth": (44, 76, 112)},
    {"id": "draconis_cinder_imp", "kind": "obsidian", "p1": (52, 42, 56), "p2": (176, 62, 34), "dk": (26, 20, 30), "broc": (146, 44, 28), "gld": (218, 156, 58), "met": (74, 58, 78), "cry": (255, 148, 42), "cap": (255, 92, 32), "face": (184, 54, 34), "eye": (255, 236, 84), "ant": (228, 210, 174), "lth": (86, 42, 38)},
    {"id": "draconis_prism_moth", "kind": "crystal", "p1": (152, 76, 204), "p2": (86, 168, 214), "dk": (32, 22, 52), "broc": (132, 82, 198), "gld": (232, 194, 96), "met": (78, 62, 108), "cry": (214, 132, 255), "cap": (108, 232, 255), "face": (138, 72, 188), "eye": (255, 236, 132), "ant": (226, 216, 242), "lth": (68, 42, 96)},
    {"id": "draconis_basalt_tortoise", "kind": "obsidian", "p1": (62, 52, 54), "p2": (122, 68, 46), "dk": (28, 22, 24), "broc": (142, 48, 26), "gld": (198, 138, 56), "met": (78, 66, 68), "cry": (255, 112, 28), "cap": (255, 68, 24), "face": (82, 64, 58), "eye": (255, 196, 52), "ant": (208, 184, 148), "lth": (76, 48, 38)},
    {"id": "draconis_rune_obelisk", "kind": "obsidian", "p1": (42, 36, 58), "p2": (86, 62, 128), "dk": (18, 14, 28), "broc": (98, 54, 152), "gld": (228, 182, 74), "met": (64, 56, 86), "cry": (176, 112, 255), "cap": (255, 132, 46), "face": (48, 42, 68), "eye": (218, 148, 255), "ant": (218, 204, 232), "lth": (52, 40, 74)},
    {"id": "draconis_ash_cobra", "kind": "scale", "p1": (146, 38, 36), "p2": (68, 54, 58), "dk": (28, 18, 22), "broc": (178, 56, 32), "gld": (214, 158, 58), "met": (64, 52, 56), "cry": (255, 126, 38), "cap": (244, 62, 36), "face": (156, 44, 38), "eye": (255, 222, 68), "ant": (224, 206, 168), "lth": (82, 32, 32)},
    {"id": "draconis_crystal_crab", "kind": "crystal", "p1": (128, 54, 178), "p2": (56, 46, 72), "dk": (24, 18, 36), "broc": (112, 52, 158), "gld": (208, 166, 82), "met": (68, 58, 88), "cry": (204, 118, 255), "cap": (255, 98, 48), "face": (82, 48, 114), "eye": (255, 192, 92), "ant": (218, 204, 234), "lth": (58, 38, 76)},
    {"id": "draconis_flame_jelly", "kind": "crystal", "p1": (218, 84, 36), "p2": (162, 42, 48), "dk": (44, 18, 24), "broc": (196, 64, 38), "gld": (246, 192, 72), "met": (98, 48, 46), "cry": (255, 198, 64), "cap": (255, 96, 42), "face": (224, 96, 42), "eye": (255, 248, 168), "ant": (242, 218, 172), "lth": (132, 44, 38)},
    {"id": "draconis_scale_sentinel", "kind": "scale", "p1": (136, 36, 34), "p2": (54, 46, 56), "dk": (24, 18, 26), "broc": (118, 28, 28), "gld": (224, 174, 66), "met": (72, 62, 76), "cry": (255, 128, 38), "cap": (236, 62, 34), "face": (148, 42, 36), "eye": (255, 218, 72), "ant": (224, 204, 166), "lth": (76, 34, 34)},

    # 6 Elite Mobs (#13-#18)
    {"id": "draconis_volcanic_wyvern", "kind": "scale", "p1": (152, 34, 28), "p2": (56, 42, 46), "dk": (24, 16, 20), "broc": (182, 58, 26), "gld": (218, 152, 52), "met": (64, 48, 52), "cry": (255, 134, 32), "cap": (255, 68, 24), "face": (162, 40, 30), "eye": (255, 232, 78), "ant": (226, 202, 162), "lth": (86, 34, 28)},
    {"id": "draconis_frost_drake", "kind": "crystal", "p1": (74, 158, 216), "p2": (44, 78, 126), "dk": (18, 32, 56), "broc": (96, 178, 232), "gld": (194, 224, 244), "met": (58, 84, 118), "cry": (158, 244, 255), "cap": (84, 186, 255), "face": (68, 146, 204), "eye": (226, 255, 255), "ant": (224, 242, 252), "lth": (42, 68, 108)},
    {"id": "draconis_storm_serpent", "kind": "scale", "p1": (32, 118, 136), "p2": (188, 152, 56), "dk": (16, 38, 52), "broc": (46, 148, 168), "gld": (246, 208, 76), "met": (52, 86, 104), "cry": (124, 248, 255), "cap": (255, 228, 72), "face": (38, 128, 148), "eye": (255, 246, 118), "ant": (236, 224, 178), "lth": (34, 72, 88)},
    {"id": "draconis_obsidian_warden", "kind": "obsidian", "p1": (46, 38, 56), "p2": (146, 42, 34), "dk": (18, 14, 24), "broc": (124, 30, 30), "gld": (232, 182, 68), "met": (68, 58, 82), "cry": (255, 118, 36), "cap": (192, 76, 255), "face": (52, 42, 64), "eye": (255, 188, 56), "ant": (228, 208, 172), "lth": (68, 34, 46)},
    {"id": "draconis_elemental_archon", "kind": "crystal", "p1": (108, 52, 168), "p2": (56, 134, 188), "dk": (22, 16, 42), "broc": (152, 48, 58), "gld": (238, 192, 76), "met": (68, 62, 104), "cry": (132, 242, 255), "cap": (255, 126, 42), "face": (96, 48, 152), "eye": (255, 238, 124), "ant": (232, 222, 244), "lth": (58, 36, 86)},
    {"id": "draconis_magma_behemoth", "kind": "obsidian", "p1": (54, 42, 46), "p2": (162, 54, 26), "dk": (22, 16, 20), "broc": (188, 68, 24), "gld": (212, 148, 54), "met": (72, 58, 62), "cry": (255, 138, 28), "cap": (255, 62, 20), "face": (64, 44, 44), "eye": (255, 228, 72), "ant": (216, 192, 152), "lth": (82, 38, 32)},

    # 4 Mini Bosses (#19-#22)
    {"id": "draconis_ignis_hydra", "kind": "scale", "p1": (164, 34, 26), "p2": (68, 34, 32), "dk": (26, 14, 16), "broc": (196, 62, 26), "gld": (232, 168, 56), "met": (72, 48, 48), "cry": (255, 146, 32), "cap": (255, 68, 22), "face": (176, 42, 28), "eye": (255, 236, 82), "ant": (232, 210, 166), "lth": (96, 32, 26)},
    {"id": "draconis_glacius_leviathan", "kind": "crystal", "p1": (68, 156, 224), "p2": (38, 78, 138), "dk": (16, 28, 54), "broc": (108, 198, 244), "gld": (208, 234, 250), "met": (56, 86, 126), "cry": (176, 248, 255), "cap": (92, 188, 255), "face": (62, 142, 208), "eye": (238, 255, 255), "ant": (232, 246, 255), "lth": (38, 66, 112)},
    {"id": "draconis_tempest_sovereign", "kind": "scale", "p1": (36, 128, 146), "p2": (212, 174, 62), "dk": (16, 36, 54), "broc": (52, 162, 184), "gld": (250, 214, 82), "met": (54, 92, 114), "cry": (132, 248, 255), "cap": (255, 232, 78), "face": (42, 138, 158), "eye": (255, 248, 128), "ant": (244, 234, 188), "lth": (36, 76, 98)},
    {"id": "draconis_obsidian_juggernaut", "kind": "obsidian", "p1": (42, 34, 54), "p2": (136, 38, 42), "dk": (16, 12, 22), "broc": (142, 36, 38), "gld": (236, 184, 68), "met": (72, 62, 88), "cry": (255, 112, 36), "cap": (196, 88, 255), "face": (48, 38, 62), "eye": (255, 198, 64), "ant": (234, 214, 178), "lth": (68, 32, 44)},

    # 1 World Guardian (#23) — IGNARION, THE CRIMSON DRAGON LORD!
    {"id": "draconis_crimson_dragon_lord", "kind": "scale", "p1": (158, 24, 24), "p2": (44, 30, 38), "dk": (20, 12, 18), "broc": (198, 52, 24), "gld": (244, 192, 68), "met": (62, 46, 58), "cry": (255, 156, 36), "cap": (255, 72, 24), "face": (172, 28, 26), "eye": (255, 242, 92), "ant": (240, 220, 176), "lth": (92, 24, 26)},
]


def main() -> None:
    for i, pal in enumerate(PALETTES):
        out = build_draconis_atlas(pal, i + 1)
        print(f"TEX OK [{i+1:02d}/23]: {out.name}")


if __name__ == "__main__":
    main()
