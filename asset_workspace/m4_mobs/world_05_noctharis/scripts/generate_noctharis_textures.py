"""
ASHEN REALMS: THE ETERNAL TOWER - World 05 (NOCTHARIS — Gothic Dark Fantasy)
V10 Organic Texture Atlas Generator (23 bespoke 128x128 pixel-art atlases):
  - Corroded blackened gothic iron & pitted rusted steel (zero boxy borders!)
  - Weathered ossuary bone & cracked tomb skulls with specular ridge shading
  - Tattered gothic burial shrouds & stitched dark velvet with silver-filigree motifs
  - Mossy dark cathedral limestone & iron grating
  - Blazing spectral soul-fire (cyan-ectoplasm / cursed violet / blood-crimson)
  - Haunting glowing hollow-socket skull / wraith / vampire / gargoyle faces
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


def _draw_corroded_iron(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], rust: tuple[int, int, int], hi: tuple[int, int, int], seed: int) -> None:
    """Pitted blackened gothic armor iron with organic rust streaks and scratched edge highlights."""
    rng = random.Random(seed)
    for y in range(32):
        for x in range(32):
            v = math.sin(x * 0.42 + seed) * math.cos(y * 0.38 - seed * 0.5)
            grain = rng.uniform(-0.08, 0.08) + v * 0.10
            col = _tint(base, 0.94 + grain)
            # Organic rust patches & corrosion pits
            if v > 0.52 and (x + y) % 3 != 0:
                col = _mix(col, rust, 0.52)
            elif (x * 7 + y * 11 + seed) % 29 == 0:
                col = _tint(base, 0.55)
            # Scratched metallic sheen
            elif (x + y * 2 + seed) % 19 == 0:
                col = _mix(col, hi, 0.36)
            img.putpixel((ox + x, oy + y), col)


def _draw_ossuary_bone(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], seed: int) -> None:
    """Aged crypt bone with fine vertical striations, cracks & mossy grime at joints."""
    rng = random.Random(seed)
    hi = _tint(base, 1.14)
    for y in range(32):
        band = 0.94 + 0.08 * math.sin(y * 0.36 + seed)
        for x in range(32):
            fiber = 0.06 * math.sin(x * 1.4 + (y // 4) * 0.5)
            noise = rng.uniform(-0.04, 0.04)
            col = _tint(base, band + fiber + noise)
            if x in (14, 15, 16) and y % 3 != 0:
                col = _mix(col, hi, 0.32)
            if ((x * 5 + y * 3 + seed) % 31 == 0) or ((x * 2 - y * 7 + seed) % 43 == 0):
                col = _mix(col, dark, 0.58)
            if y in (0, 1, 30, 31):
                col = _mix(col, dark, 0.34)
            img.putpixel((ox + x, oy + y), col)


def _draw_tattered_shroud(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], trim: tuple[int, int, int], soul: tuple[int, int, int], seed: int) -> None:
    """Torn gothic burial cloth & dark cathedral velvet with silver-filigree arches & frayed stitches."""
    rng = random.Random(seed)
    dark = _tint(base, 0.52)
    for y in range(32):
        for x in range(32):
            fold = 0.10 * math.sin(x * 0.55 + seed)
            weave = 0.04 if (x + y) % 2 == 0 else -0.04
            noise = rng.uniform(-0.05, 0.05)
            col = _tint(base, 0.95 + fold + weave + noise)
            # Gothic pointed-arch filigree band
            arch = abs((x % 8) - 4)
            if y in (6 + arch, 7 + arch) or y in (26 - arch, 27 - arch):
                col = _mix(col, trim, 0.72)
            elif y == 16 and (x % 8) == 4:
                col = _mix(col, soul, 0.78)
            elif (x * 3 + y * 5 + seed) % 37 == 0:
                col = _mix(col, dark, 0.62)
            img.putpixel((ox + x, oy + y), col)


def _draw_gothic_stone(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], accent: tuple[int, int, int], seed: int) -> None:
    """Weathered dark cathedral limestone with carved cracks & faint spectral moss."""
    rng = random.Random(seed)
    for y in range(32):
        for x in range(32):
            v = math.sin(x * 0.35 + y * 0.25 + seed)
            noise = rng.uniform(-0.08, 0.08) + v * 0.08
            col = _tint(base, 0.94 + noise)
            if (y % 10 == 0 and (x + seed) % 4 != 0) or ((x * 5 - y * 3 + seed) % 41 == 0):
                col = _mix(col, dark, 0.55)
            elif (x + y * 3 + seed) % 29 == 0:
                col = _mix(col, accent, 0.32)
            img.putpixel((ox + x, oy + y), col)


def _draw_soul_fire(img: Image.Image, ox: int, oy: int, soul: tuple[int, int, int], mid: tuple[int, int, int], dark: tuple[int, int, int], seed: int) -> None:
    """Swirling spectral ectoplasm / ghostly soul-fire core with bright ethereal center."""
    rng = random.Random(seed)
    for y in range(32):
        for x in range(32):
            dx = (x - 15.5) / 15.5
            dy = (y - 15.5) / 15.5
            dist = math.sqrt(dx * dx + dy * dy)
            swirl = 0.16 * math.sin(x * 0.48 - y * 0.42 + seed)
            val = max(0.0, 1.0 - dist * 0.88 + swirl + rng.uniform(-0.06, 0.06))
            if val > 0.72:
                col = _mix(soul, (235, 255, 255), (val - 0.72) / 0.28)
            elif val > 0.34:
                col = _mix(mid, soul, (val - 0.34) / 0.38)
            else:
                col = _mix(dark, mid, val / 0.34)
            img.putpixel((ox + x, oy + y), col)


def _draw_dark_feathers(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], tip: tuple[int, int, int], soul: tuple[int, int, int], seed: int) -> None:
    """Tattered raven / spectral moth wings with glowing ethereal veins."""
    rng = random.Random(seed)
    for y in range(32):
        t = y / 31.0
        for x in range(32):
            fx = (x + (y // 8) * 3) % 6
            noise = rng.uniform(-0.06, 0.06)
            col = _mix(base, tip, t * 0.75)
            if fx == 3:
                col = _mix(col, soul, 0.44)
            elif fx in (0, 5):
                col = _tint(col, 0.68)
            img.putpixel((ox + x, oy + y), _tint(col, 1.0 + noise))


def _draw_gothic_face(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], eye: tuple[int, int, int], dark: tuple[int, int, int], seed: int, mode: str = "skull") -> None:
    """Haunting Gothic Skull / Hollow Wraith / Corroded Knight / Gargoyle face."""
    if mode == "skull":
        _draw_ossuary_bone(img, ox, oy, base, dark, seed)
    elif mode == "iron":
        _draw_corroded_iron(img, ox, oy, base, _tint(dark, 1.2), eye, seed)
    elif mode == "stone":
        _draw_gothic_stone(img, ox, oy, base, dark, eye, seed)
    else:
        _draw_tattered_shroud(img, ox, oy, base, _tint(base, 1.3), eye, seed)

    # Hollow dark hood/socket shading
    for sx0, sx1 in ((4, 12), (20, 28)):
        for y in range(10, 18):
            for x in range(sx0, sx1):
                img.putpixel((ox + x, oy + y), _tint(dark, 0.45))
        for y in range(12, 16):
            for x in range(sx0 + 2, sx1 - 2):
                cx = (sx0 + sx1) // 2
                col = _mix(eye, (240, 255, 255), 0.65) if abs(x - cx) <= 1 and y in (13, 14) else eye
                img.putpixel((ox + x, oy + y), col)

    # Skull nasal cavity & grinning teeth OR visor slit
    if mode == "iron":
        for y in range(13, 16):
            for x in range(5, 27):
                if x in (15, 16):
                    img.putpixel((ox + x, oy + y), dark)
        for y in range(18, 28):
            img.putpixel((ox + 15, oy + y), dark)
            img.putpixel((ox + 16, oy + y), dark)
    else:
        for y in (20, 21, 22):
            for x in (14, 15, 16, 17):
                img.putpixel((ox + x, oy + y), _tint(dark, 0.5))
        for x in range(7, 25):
            img.putpixel((ox + x, oy + 26), dark)
            if x % 3 == 0:
                img.putpixel((ox + x, oy + 25), (232, 230, 220))
                img.putpixel((ox + x, oy + 27), (218, 216, 206))


def build_noctharis_atlas(pal: dict, idx: int) -> Path:
    img = Image.new("RGB", (128, 128), pal["dk"])
    s = idx * 53 + 17
    kind = pal.get("kind", "iron")

    # Row 0: p1 (primary armor/cloth/bone/stone), p2 (secondary stone/iron/cloth), dk (deep shadow/corroded iron), broc (tattered gothic shroud)
    if kind == "bird":
        _draw_dark_feathers(img, 0, 0, pal["p1"], pal["p2"], pal["cry"], s + 1)
        _draw_dark_feathers(img, 32, 0, pal["p2"], pal["cry"], (220, 248, 255), s + 2)
    elif kind == "skull":
        _draw_ossuary_bone(img, 0, 0, pal["p1"], pal["dk"], s + 1)
        _draw_corroded_iron(img, 32, 0, pal["p2"], pal["lth"], pal["gld"], s + 2)
    elif kind == "stone":
        _draw_gothic_stone(img, 0, 0, pal["p1"], pal["dk"], pal["cry"], s + 1)
        _draw_corroded_iron(img, 32, 0, pal["p2"], pal["lth"], pal["gld"], s + 2)
    elif kind == "shroud":
        _draw_tattered_shroud(img, 0, 0, pal["p1"], pal["gld"], pal["cry"], s + 1)
        _draw_corroded_iron(img, 32, 0, pal["p2"], pal["lth"], pal["gld"], s + 2)
    else:
        _draw_corroded_iron(img, 0, 0, pal["p1"], pal["lth"], pal["gld"], s + 1)
        _draw_gothic_stone(img, 32, 0, pal["p2"], pal["dk"], pal["cry"], s + 2)

    _draw_corroded_iron(img, 64, 0, pal["dk"], _tint(pal["lth"], 0.7), pal["met"], s + 3)
    _draw_tattered_shroud(img, 96, 0, pal["broc"], pal["gld"], pal["cry"], s + 4)

    # Row 1: gld (tarnished silver/gothic pewter), met (pitted iron), cry (spectral soul-fire), face
    _draw_corroded_iron(img, 0, 32, pal["gld"], pal["met"], (235, 240, 248), s + 5)
    _draw_corroded_iron(img, 32, 32, pal["met"], pal["lth"], pal["gld"], s + 6)
    _draw_soul_fire(img, 64, 32, pal["cry"], pal["cap"], pal["dk"], s + 7)
    _draw_gothic_face(img, 96, 32, pal["face"], pal["eye"], pal["dk"], s + 8, mode=pal.get("fmode", kind))

    # Row 2: cap (cursed violet/crimson glow), ant (weathered ossuary bone), lth (rusted bronze/rot leather), hoof (blackened iron)
    _draw_soul_fire(img, 0, 64, pal["cap"], pal["broc"], pal["dk"], s + 9)
    _draw_ossuary_bone(img, 32, 64, pal["ant"], pal["dk"], s + 10)
    _draw_tattered_shroud(img, 64, 64, pal["lth"], pal["gld"], pal["cry"], s + 11)
    _draw_corroded_iron(img, 96, 64, _tint(pal["dk"], 0.8), pal["lth"], pal["met"], s + 12)

    # Row 3: extra bone / shroud / iron / soul tiles
    _draw_tattered_shroud(img, 0, 96, pal["p1"], pal["gld"], pal["cry"], s + 13)
    _draw_ossuary_bone(img, 32, 96, pal["ant"], pal["dk"], s + 14)
    _draw_gothic_stone(img, 64, 96, pal["p2"], pal["dk"], pal["cry"], s + 15)
    _draw_soul_fire(img, 96, 96, pal["cry"], pal["cap"], pal["dk"], s + 16)

    out = TEX_DIR / f"{pal['id']}_128.png"
    img.save(out)
    return out


NOCTHARIS_23_PALETTES: list[dict] = [
    # 12 Normal Mobs — Gothic Dark Fantasy (Corroded Metal, Bone, Tattered Cloth, Spectral Soul)
    {"id": "noctharis_crypt_ghoul", "kind": "skull", "fmode": "skull", "face": (146, 152, 138), "eye": (98, 252, 224), "p1": (122, 128, 116), "p2": (64, 62, 72), "dk": (28, 26, 34), "cry": (86, 242, 226), "met": (96, 98, 108), "broc": (76, 44, 58), "gld": (164, 168, 178), "ant": (222, 218, 202), "cap": (152, 78, 232), "lth": (84, 58, 48)},
    {"id": "noctharis_lantern_wraith", "kind": "shroud", "fmode": "shroud", "face": (30, 32, 46), "eye": (88, 252, 242), "p1": (42, 44, 64), "p2": (68, 66, 82), "dk": (20, 20, 30), "cry": (76, 246, 236), "met": (104, 106, 118), "broc": (56, 38, 78), "gld": (172, 178, 192), "ant": (218, 222, 214), "cap": (146, 86, 244), "lth": (74, 52, 56)},
    {"id": "noctharis_chime_chandelier", "kind": "iron", "fmode": "iron", "face": (76, 74, 88), "eye": (92, 255, 244), "p1": (48, 46, 62), "p2": (86, 82, 98), "dk": (20, 18, 28), "cry": (86, 252, 244), "met": (124, 122, 138), "broc": (92, 32, 62), "gld": (196, 182, 146), "ant": (236, 230, 214), "cap": (176, 86, 252), "lth": (82, 56, 48)},
    {"id": "noctharis_grimoire_mimic", "kind": "shroud", "fmode": "skull", "face": (74, 34, 52), "eye": (196, 92, 255), "p1": (78, 32, 48), "p2": (214, 204, 178), "dk": (24, 16, 26), "cry": (182, 86, 255), "met": (122, 118, 134), "broc": (108, 28, 52), "gld": (204, 182, 132), "ant": (236, 228, 206), "cap": (88, 248, 238), "lth": (88, 44, 42)},
    {"id": "noctharis_coffin_mimic", "kind": "iron", "fmode": "skull", "face": (76, 54, 48), "eye": (186, 92, 255), "p1": (74, 52, 46), "p2": (58, 58, 70), "dk": (26, 22, 28), "cry": (174, 86, 252), "met": (112, 108, 118), "broc": (104, 34, 54), "gld": (176, 166, 148), "ant": (232, 226, 208), "cap": (96, 242, 228), "lth": (92, 58, 44)},
    {"id": "noctharis_hourglass_phantom", "kind": "iron", "fmode": "shroud", "face": (36, 38, 56), "eye": (88, 255, 246), "p1": (56, 54, 72), "p2": (132, 188, 202), "dk": (20, 20, 32), "cry": (84, 252, 246), "met": (128, 130, 148), "broc": (76, 36, 78), "gld": (198, 188, 154), "ant": (232, 230, 218), "cap": (176, 86, 252), "lth": (78, 56, 54)},
    {"id": "noctharis_crawling_hand", "kind": "skull", "fmode": "skull", "face": (162, 166, 152), "eye": (192, 92, 255), "p1": (146, 150, 138), "p2": (68, 66, 78), "dk": (26, 24, 34), "cry": (182, 86, 255), "met": (118, 116, 130), "broc": (102, 32, 52), "gld": (194, 178, 136), "ant": (232, 228, 212), "cap": (88, 248, 236), "lth": (92, 56, 48)},
    {"id": "noctharis_bell_acolyte", "kind": "iron", "fmode": "iron", "face": (84, 82, 92), "eye": (96, 252, 232), "p1": (48, 44, 62), "p2": (88, 84, 96), "dk": (22, 20, 30), "cry": (88, 246, 228), "met": (118, 114, 126), "broc": (92, 36, 56), "gld": (178, 168, 146), "ant": (224, 220, 204), "cap": (158, 82, 240), "lth": (88, 60, 48)},
    {"id": "noctharis_gargoyle_imp", "kind": "stone", "fmode": "stone", "face": (96, 98, 108), "eye": (106, 252, 228), "p1": (86, 88, 98), "p2": (58, 58, 68), "dk": (30, 30, 38), "cry": (92, 244, 224), "met": (116, 118, 128), "broc": (72, 42, 64), "gld": (166, 172, 184), "ant": (218, 216, 206), "cap": (156, 84, 238), "lth": (80, 58, 52)},
    {"id": "noctharis_soul_leech", "kind": "bird", "fmode": "skull", "face": (224, 224, 216), "eye": (86, 255, 244), "p1": (54, 48, 82), "p2": (86, 176, 192), "dk": (24, 22, 36), "cry": (82, 248, 242), "met": (118, 124, 142), "broc": (78, 42, 96), "gld": (182, 192, 208), "ant": (232, 232, 222), "cap": (172, 92, 252), "lth": (72, 52, 68)},
    {"id": "noctharis_grave_bell_crawler", "kind": "iron", "fmode": "iron", "face": (88, 86, 98), "eye": (92, 255, 242), "p1": (74, 72, 84), "p2": (106, 102, 116), "dk": (24, 22, 32), "cry": (86, 250, 238), "met": (126, 124, 138), "broc": (92, 34, 58), "gld": (186, 174, 144), "ant": (228, 224, 208), "cap": (168, 82, 246), "lth": (88, 60, 48)},
    {"id": "noctharis_weeping_banshee", "kind": "shroud", "fmode": "shroud", "face": (188, 204, 212), "eye": (88, 255, 246), "p1": (62, 74, 96), "p2": (134, 152, 168), "dk": (26, 30, 44), "cry": (86, 252, 244), "met": (146, 158, 174), "broc": (74, 52, 102), "gld": (196, 208, 222), "ant": (232, 236, 234), "cap": (168, 96, 252), "lth": (76, 62, 82)},
    # 6 Elite Mobs
    {"id": "noctharis_blood_mirror", "kind": "iron", "fmode": "shroud", "face": (164, 198, 216), "eye": (255, 74, 102), "p1": (44, 42, 58), "p2": (126, 168, 194), "dk": (20, 18, 30), "cry": (92, 248, 244), "met": (134, 136, 152), "broc": (122, 28, 48), "gld": (196, 192, 206), "ant": (234, 232, 224), "cap": (246, 62, 88), "lth": (84, 50, 56)},
    {"id": "noctharis_pendulum_wraith", "kind": "iron", "fmode": "iron", "face": (198, 192, 174), "eye": (88, 255, 246), "p1": (48, 46, 60), "p2": (192, 184, 164), "dk": (20, 18, 28), "cry": (84, 250, 242), "met": (126, 124, 138), "broc": (96, 34, 58), "gld": (204, 184, 132), "ant": (234, 230, 214), "cap": (176, 86, 252), "lth": (88, 58, 46)},
    {"id": "noctharis_iron_maiden", "kind": "iron", "fmode": "iron", "face": (76, 74, 86), "eye": (118, 255, 162), "p1": (54, 52, 64), "p2": (88, 84, 96), "dk": (22, 20, 28), "cry": (106, 252, 158), "met": (124, 122, 134), "broc": (108, 30, 44), "gld": (184, 174, 154), "ant": (228, 224, 210), "cap": (172, 84, 248), "lth": (96, 58, 44)},
    {"id": "noctharis_hearse_wraith", "kind": "iron", "fmode": "skull", "face": (226, 222, 208), "eye": (188, 92, 255), "p1": (42, 38, 52), "p2": (78, 72, 88), "dk": (18, 16, 26), "cry": (182, 84, 255), "met": (122, 118, 134), "broc": (104, 30, 56), "gld": (188, 182, 168), "ant": (236, 232, 216), "cap": (88, 248, 238), "lth": (88, 56, 46)},
    {"id": "noctharis_iron_executioner", "kind": "iron", "fmode": "iron", "face": (68, 66, 76), "eye": (255, 88, 96), "p1": (54, 52, 62), "p2": (88, 82, 92), "dk": (22, 20, 26), "cry": (248, 78, 92), "met": (122, 116, 124), "broc": (104, 30, 42), "gld": (176, 168, 158), "ant": (228, 224, 208), "cap": (92, 242, 232), "lth": (96, 58, 44)},
    {"id": "noctharis_crypt_vampire", "kind": "shroud", "fmode": "skull", "face": (208, 206, 214), "eye": (255, 62, 82), "p1": (38, 28, 44), "p2": (118, 26, 42), "dk": (18, 14, 24), "cry": (252, 56, 78), "met": (132, 128, 144), "broc": (128, 24, 42), "gld": (196, 188, 198), "ant": (236, 234, 228), "cap": (176, 74, 244), "lth": (78, 42, 48)},
    # 4 Mini Bosses (V10 Ultra-Detail)
    {"id": "noctharis_dullahan_rider", "kind": "iron", "fmode": "skull", "face": (226, 224, 214), "eye": (92, 255, 244), "p1": (38, 36, 50), "p2": (76, 74, 92), "dk": (18, 16, 26), "cry": (82, 250, 242), "met": (122, 124, 138), "broc": (112, 28, 52), "gld": (186, 190, 206), "ant": (236, 232, 218), "cap": (172, 82, 248), "lth": (88, 56, 46)},
    {"id": "noctharis_belfry_leviathan", "kind": "stone", "fmode": "iron", "face": (88, 88, 102), "eye": (92, 255, 246), "p1": (74, 76, 90), "p2": (108, 104, 118), "dk": (24, 24, 34), "cry": (84, 252, 244), "met": (132, 134, 148), "broc": (104, 30, 56), "gld": (196, 186, 152), "ant": (234, 230, 216), "cap": (178, 86, 252), "lth": (86, 58, 48)},
    {"id": "noctharis_iron_ophanim", "kind": "iron", "fmode": "shroud", "face": (198, 206, 218), "eye": (255, 72, 98), "p1": (44, 40, 58), "p2": (86, 82, 102), "dk": (18, 16, 28), "cry": (252, 68, 96), "met": (136, 138, 154), "broc": (118, 26, 52), "gld": (204, 196, 178), "ant": (238, 234, 224), "cap": (92, 252, 244), "lth": (84, 52, 56)},
    {"id": "noctharis_cathedral_reaper", "kind": "shroud", "fmode": "skull", "face": (224, 222, 212), "eye": (86, 255, 238), "p1": (34, 34, 46), "p2": (78, 76, 92), "dk": (16, 16, 24), "cry": (82, 248, 236), "met": (124, 126, 142), "broc": (88, 30, 62), "gld": (188, 192, 208), "ant": (236, 232, 218), "cap": (176, 84, 252), "lth": (84, 54, 52)},
    # World Guardian (#23 — THE VEILED PROPHET OF NOCTHARIS · 12+ BLOCKS TALL CATHEDRAL-ORGAN SOUL-SOVEREIGN!!)
    {"id": "noctharis_veiled_prophet", "kind": "shroud", "fmode": "shroud", "face": (26, 24, 42), "eye": (96, 255, 248), "p1": (38, 32, 62), "p2": (78, 76, 96), "dk": (18, 16, 28), "cry": (88, 252, 246), "met": (132, 134, 152), "broc": (108, 28, 72), "gld": (202, 198, 214), "ant": (238, 234, 222), "cap": (186, 86, 255), "lth": (88, 56, 62)},
]


def main() -> None:
    for i, pal in enumerate(NOCTHARIS_23_PALETTES):
        out = build_noctharis_atlas(pal, i)
        print(f"TEX_W5_NOCTHARIS {i+1:02d} {out.name}")


if __name__ == "__main__":
    main()
