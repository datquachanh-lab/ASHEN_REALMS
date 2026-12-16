"""
ASHEN REALMS: THE ETERNAL TOWER - World 04 (DRAK'GOR — Primal Tribal Fantasy)
V8 MASTERCRAFT Organic Texture Atlas Generator (23 bespoke 128x128 pixel-art atlases):
  - Coarse desert beast-fur & scarred primal hide (zero boxy borders!)
  - Carved weathered desert sandstone with wind-eroded striations & tribal glyphs
  - Sun-bleached ancient beastbone & curving ivory tusks with organic cracks
  - Armored desert scorpion/beetle chitin & reptile scales
  - Tattered tribal war-cloth / leather with ochre & crimson war-paint chevrons
  - Glowing sun-amber Primal Essence core & fierce beast/skull faces with fangs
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


def _draw_beast_fur(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], hi: tuple[int, int, int], dark: tuple[int, int, int], seed: int) -> None:
    """Layered coarse beast fur / desert pelt with directional tuft streaks."""
    rng = random.Random(seed)
    for y in range(32):
        for x in range(32):
            tuft = math.sin(x * 1.35 + (y // 5) * 1.1 + seed)
            streak = ((x * 3 + y) % 7 == 0)
            noise = rng.uniform(-0.08, 0.08)
            col = _tint(base, 0.94 + tuft * 0.14 + noise)
            if streak:
                col = _mix(col, hi, 0.34)
            elif (x + y * 2) % 11 == 0:
                col = _mix(col, dark, 0.36)
            img.putpixel((ox + x, oy + y), col)


def _draw_desert_sandstone(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], accent: tuple[int, int, int], seed: int) -> None:
    """Wind-eroded stratified desert sandstone with weathered fissures and carved tribal relief."""
    rng = random.Random(seed)
    for y in range(32):
        strata = 0.92 + 0.12 * math.sin(y * 0.52 + seed * 0.4)
        for x in range(32):
            grain = rng.uniform(-0.07, 0.07)
            col = _tint(base, strata + grain)
            # Horizontal wind-erosion crevices
            if y in (6, 15, 24) and (x + seed) % 5 != 0:
                col = _mix(col, dark, 0.42)
            # Subtle carved tribal chevron groove
            if y == 16 + abs((x % 8) - 4) - 2:
                col = _mix(col, accent, 0.32)
            elif (x * 7 + y * 5 + seed) % 41 == 0:
                col = _mix(col, dark, 0.50)
            img.putpixel((ox + x, oy + y), col)


def _draw_weathered_bone(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], seed: int) -> None:
    """Sun-bleached ancient beastbone / ivory tusk with fine vertical grain, carved tribal runes & cracks."""
    rng = random.Random(seed)
    hi = _tint(base, 1.12)
    for y in range(32):
        band = 0.96 + 0.08 * math.sin(y * 0.34 + seed)
        for x in range(32):
            fiber = 0.06 * math.sin(x * 1.45 + (y // 4) * 0.45)
            noise = rng.uniform(-0.04, 0.04)
            col = _tint(base, band + fiber + noise)
            # Subtle specular ivory highlight ridge along bone center
            if x in (14, 15, 16) and y % 3 != 0:
                col = _mix(col, hi, 0.35)
            # Carved tribal notch rings & weathered fractures
            if y in (6, 25) and (x % 4 in (1, 2)):
                col = _mix(col, dark, 0.48)
            elif ((x * 5 + y * 3 + seed) % 31 == 0) or ((x * 2 - y * 7 + seed) % 47 == 0):
                col = _mix(col, dark, 0.56)
            if y in (0, 31):
                col = _mix(col, dark, 0.28)
            img.putpixel((ox + x, oy + y), col)


def _draw_chitin_scales(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], hi: tuple[int, int, int], dark: tuple[int, int, int], seed: int) -> None:
    """Overlapping desert scorpion chitin / sand-reptile scales."""
    rng = random.Random(seed)
    for y in range(32):
        row = y // 6
        ry = y % 6
        for x in range(32):
            sx = (x + (row % 2) * 4) % 8
            dx = (sx - 3.5) / 3.8
            dy = (ry - 2.0) / 4.2
            d = dx * dx + dy * dy
            noise = rng.uniform(-0.06, 0.06)
            if d > 0.92:
                col = dark
            elif ry == 0 or d < 0.26:
                col = _mix(_tint(base, 1.22 + noise), hi, 0.22)
            elif d > 0.68:
                col = _tint(base, 0.84 + noise)
            else:
                col = _tint(base, 1.0 + noise)
            img.putpixel((ox + x, oy + y), col)


def _draw_desert_feathers(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], tip: tuple[int, int, int], bone: tuple[int, int, int], seed: int) -> None:
    """Tattered desert vulture / prehistoric roc feathers with bone-colored quill shafts."""
    rng = random.Random(seed)
    for y in range(32):
        t = y / 31.0
        for x in range(32):
            fx = (x + (y // 8) * 3) % 6
            noise = rng.uniform(-0.06, 0.06)
            col = _mix(base, tip, t * 0.72)
            if fx == 3:
                col = _mix(col, bone, 0.42)
            elif fx in (0, 5):
                col = _tint(col, 0.72)
            img.putpixel((ox + x, oy + y), _tint(col, 1.0 + noise))


def _draw_tribal_warcloth(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], paint: tuple[int, int, int], bone: tuple[int, int, int], seed: int) -> None:
    """Woven desert leather / tribal war-banner with stitched seams, ochre-and-bone war-paint chevrons & diamond glyphs."""
    rng = random.Random(seed)
    dark = _tint(base, 0.58)
    for y in range(32):
        for x in range(32):
            weave = 0.06 if (x + y) % 2 == 0 else -0.05
            noise = rng.uniform(-0.05, 0.05)
            col = _tint(base, 0.96 + weave + noise)
            chev = abs((x % 8) - 4)
            # Leather cross-stitching along upper/lower bands
            if y in (3, 28) and (x % 3 == 0):
                col = _mix(col, bone, 0.72)
            elif y in (4, 27):
                col = _mix(col, dark, 0.45)
            elif y in (9 + chev, 10 + chev) or y in (23 - chev, 24 - chev):
                col = _mix(col, paint, 0.86)
            elif abs(y - 16) + abs((x % 8) - 4) <= 2:
                col = _mix(col, bone, 0.88 if (y == 16 and (x % 8) == 4) else 0.55)
            img.putpixel((ox + x, oy + y), col)


def _draw_primal_amber(img: Image.Image, ox: int, oy: int, glow: tuple[int, int, int], warm: tuple[int, int, int], dark: tuple[int, int, int], seed: int) -> None:
    """Glowing Sun-Amber / Primal Spirit Essence crystal with warm golden core."""
    rng = random.Random(seed)
    for y in range(32):
        for x in range(32):
            dx = (x - 15.5) / 15.5
            dy = (y - 15.5) / 15.5
            dist = math.sqrt(dx * dx + dy * dy)
            swirl = 0.14 * math.sin(x * 0.45 + y * 0.38 + seed)
            val = max(0.0, 1.0 - dist * 0.90 + swirl + rng.uniform(-0.05, 0.05))
            if val > 0.72:
                col = _mix(glow, (255, 252, 218), (val - 0.72) / 0.28)
            elif val > 0.34:
                col = _mix(warm, glow, (val - 0.34) / 0.38)
            else:
                col = _mix(dark, warm, val / 0.34)
            img.putpixel((ox + x, oy + y), col)


def _draw_primal_face(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], eye: tuple[int, int, int], dark: tuple[int, int, int], paint: tuple[int, int, int], seed: int, mode: str = "beast") -> None:
    """Fierce Primal Beast / Tribal Warrior / Skull face with war-paint stripes, fierce brow, glowing eyes & fangs."""
    if mode == "skull":
        _draw_weathered_bone(img, ox, oy, base, dark, seed)
    elif mode == "stone":
        _draw_desert_sandstone(img, ox, oy, base, dark, paint, seed)
    elif mode == "chitin":
        _draw_chitin_scales(img, ox, oy, base, paint, dark, seed)
    else:
        _draw_beast_fur(img, ox, oy, base, paint, dark, seed)

    # Tribal war-paint cheek streaks for warriors & totems
    if mode in ("tribal", "stone"):
        for y in (19, 20, 22, 23):
            for x in range(2, 9):
                img.putpixel((ox + x, oy + y), _mix(base, paint, 0.80))
            for x in range(23, 30):
                img.putpixel((ox + x, oy + y), _mix(base, paint, 0.80))

    # Fierce slanted brow ridges
    for x in range(3, 13):
        by = 8 + (x - 3) // 3
        img.putpixel((ox + x, oy + by), dark)
        img.putpixel((ox + x, oy + by + 1), dark)
    for x in range(19, 29):
        by = 8 + (28 - x) // 3
        img.putpixel((ox + x, oy + by), dark)
        img.putpixel((ox + x, oy + by + 1), dark)

    # Deep eye sockets + fierce glowing eyes
    for sx0, sx1 in ((4, 12), (20, 28)):
        for y in range(11, 18):
            for x in range(sx0, sx1):
                img.putpixel((ox + x, oy + y), _tint(dark, 0.60))
        for y in range(12, 17):
            for x in range(sx0 + 1, sx1 - 1):
                cx = (sx0 + sx1) // 2
                if x == cx and y in (13, 14, 15):
                    col = (255, 255, 238) if mode in ("skull", "stone") else dark
                elif abs(x - cx) <= 1 and y in (13, 14, 15):
                    col = _mix(eye, (255, 252, 220), 0.55)
                else:
                    col = eye
                img.putpixel((ox + x, oy + y), col)

    # Nostrils + snarling fanged mouth
    for nx in (11, 12, 19, 20):
        for ny in (21, 22):
            img.putpixel((ox + nx, oy + ny), dark)
    for x in range(6, 26):
        img.putpixel((ox + x, oy + 26), dark)
        img.putpixel((ox + x, oy + 27), _tint(dark, 0.85))
    for fx in (8, 12, 19, 23):
        img.putpixel((ox + fx, oy + 26), (248, 240, 218))
        img.putpixel((ox + fx, oy + 27), (248, 240, 218))
        img.putpixel((ox + fx, oy + 28), (228, 216, 190))


def build_drakgor_atlas(pal: dict, idx: int) -> Path:
    img = Image.new("RGB", (128, 128), pal["dk"])
    s = idx * 47 + 31
    kind = pal.get("kind", "beast")

    # Row 0: p1 (primary hide/chitin/sandstone/feathers), p2 (secondary hide/sandstone), dk (dark stone/charred hide), broc (tribal war-cloth)
    if kind == "bird":
        _draw_desert_feathers(img, 0, 0, pal["p1"], pal["p2"], pal["ant"], s + 1)
        _draw_desert_feathers(img, 32, 0, pal["p2"], pal["gld"], pal["ant"], s + 2)
    elif kind == "chitin":
        _draw_chitin_scales(img, 0, 0, pal["p1"], pal["gld"], pal["dk"], s + 1)
        _draw_desert_sandstone(img, 32, 0, pal["p2"], pal["dk"], pal["gld"], s + 2)
    elif kind == "stone":
        _draw_desert_sandstone(img, 0, 0, pal["p1"], pal["dk"], pal["gld"], s + 1)
        _draw_desert_sandstone(img, 32, 0, pal["p2"], pal["dk"], pal["cry"], s + 2)
    elif kind == "skull":
        _draw_weathered_bone(img, 0, 0, pal["p1"], pal["dk"], s + 1)
        _draw_desert_sandstone(img, 32, 0, pal["p2"], pal["dk"], pal["gld"], s + 2)
    else:
        _draw_beast_fur(img, 0, 0, pal["p1"], pal["gld"], pal["dk"], s + 1)
        _draw_desert_sandstone(img, 32, 0, pal["p2"], pal["dk"], pal["gld"], s + 2)

    _draw_desert_sandstone(img, 64, 0, pal["dk"], _tint(pal["dk"], 0.65), pal["gld"], s + 3)
    _draw_tribal_warcloth(img, 96, 0, pal["broc"], pal["gld"], pal["ant"], s + 4)

    # Row 1: gld (ochre sandstone / bronze), met (weathered bronze/stone), cry (Primal Sun-Amber Essence), face
    _draw_desert_sandstone(img, 0, 32, pal["gld"], pal["dk"], pal["ant"], s + 5)
    _draw_desert_sandstone(img, 32, 32, pal["met"], pal["dk"], pal["gld"], s + 6)
    _draw_primal_amber(img, 64, 32, pal["cry"], pal["cap"], pal["dk"], s + 7)
    _draw_primal_face(img, 96, 32, pal["face"], pal["eye"], pal["dk"], pal["broc"], s + 8, mode=pal.get("fmode", kind))

    # Row 2: cap (amber/ochre war-paint), ant (sun-bleached beastbone & tusks), lth (tanned beast hide), hoof (dark cracked hide/stone)
    _draw_primal_amber(img, 0, 64, pal["cap"], pal["broc"], pal["dk"], s + 9)
    _draw_weathered_bone(img, 32, 64, pal["ant"], pal["dk"], s + 10)
    _draw_tribal_warcloth(img, 64, 64, pal.get("lth", (118, 76, 44)), pal["ant"], pal["gld"], s + 11)
    _draw_beast_fur(img, 96, 64, _tint(pal["dk"], 0.90), pal["p2"], _tint(pal["dk"], 0.55), s + 12)

    # Row 3: extra bone / hide / sandstone tiles
    _draw_beast_fur(img, 0, 96, pal["p1"], pal["ant"], pal["dk"], s + 13)
    _draw_weathered_bone(img, 32, 96, pal["ant"], pal["dk"], s + 14)
    _draw_desert_sandstone(img, 64, 96, pal["p2"], pal["dk"], pal["gld"], s + 15)
    _draw_chitin_scales(img, 96, 96, pal["dk"], pal["gld"], _tint(pal["dk"], 0.55), s + 16)

    out = TEX_DIR / f"{pal['id']}_128.png"
    img.save(out)
    return out


DRAKGOR_23_PALETTES: list[dict] = [
    # 12 Normal Mobs — Primal Tribal Fantasy (Bone, Tusks, Beast Hide, Desert Sandstone)
    {"id": "drakgor_dune_hyena", "kind": "beast", "fmode": "skull", "face": (228, 214, 184), "eye": (255, 182, 42), "p1": (132, 96, 62), "p2": (184, 152, 106), "dk": (56, 40, 28), "cry": (255, 192, 52), "met": (176, 146, 102), "broc": (162, 62, 34), "gld": (212, 166, 92), "ant": (242, 232, 206), "cap": (232, 138, 44)},
    {"id": "drakgor_dune_mantis", "kind": "chitin", "fmode": "chitin", "face": (176, 134, 72), "eye": (255, 224, 58), "p1": (166, 124, 64), "p2": (214, 186, 128), "dk": (64, 46, 26), "cry": (252, 198, 48), "met": (196, 162, 102), "broc": (162, 64, 30), "gld": (228, 184, 88), "ant": (246, 236, 208), "cap": (244, 156, 42)},
    {"id": "drakgor_bone_vulture", "kind": "bird", "fmode": "skull", "face": (226, 214, 184), "eye": (255, 188, 46), "p1": (92, 68, 50), "p2": (164, 128, 86), "dk": (44, 32, 26), "cry": (248, 182, 48), "met": (178, 154, 118), "broc": (156, 58, 32), "gld": (208, 164, 96), "ant": (242, 232, 204), "cap": (228, 128, 42)},
    {"id": "drakgor_tribal_shaman", "kind": "beast", "fmode": "skull", "face": (232, 220, 192), "eye": (118, 242, 196), "p1": (122, 82, 52), "p2": (192, 158, 108), "dk": (48, 34, 24), "cry": (98, 228, 182), "met": (184, 156, 114), "broc": (168, 58, 34), "gld": (218, 172, 88), "ant": (246, 236, 212), "cap": (242, 164, 48)},
    {"id": "drakgor_dune_scarab", "kind": "chitin", "fmode": "chitin", "face": (178, 142, 82), "eye": (96, 236, 192), "p1": (172, 136, 78), "p2": (212, 186, 134), "dk": (68, 50, 32), "cry": (88, 224, 184), "met": (198, 168, 108), "broc": (156, 72, 34), "gld": (228, 188, 92), "ant": (244, 234, 204), "cap": (236, 162, 52)},
    {"id": "drakgor_totem_wisp", "kind": "stone", "fmode": "stone", "face": (188, 152, 98), "eye": (255, 204, 54), "p1": (182, 146, 94), "p2": (132, 96, 62), "dk": (58, 42, 28), "cry": (255, 186, 44), "met": (196, 164, 112), "broc": (166, 56, 32), "gld": (222, 178, 92), "ant": (244, 234, 208), "cap": (244, 138, 38)},
    {"id": "drakgor_horned_lizard", "kind": "chitin", "fmode": "chitin", "face": (162, 116, 66), "eye": (255, 206, 54), "p1": (154, 108, 62), "p2": (198, 158, 102), "dk": (62, 42, 28), "cry": (248, 178, 44), "met": (186, 152, 104), "broc": (162, 64, 32), "gld": (218, 172, 92), "ant": (242, 232, 202), "cap": (236, 138, 42)},
    {"id": "drakgor_desert_raptor", "kind": "beast", "fmode": "beast", "face": (154, 96, 54), "eye": (255, 214, 56), "p1": (146, 88, 48), "p2": (198, 154, 96), "dk": (56, 36, 24), "cry": (252, 184, 46), "met": (182, 148, 102), "broc": (172, 56, 32), "gld": (222, 176, 88), "ant": (244, 234, 206), "cap": (242, 142, 40)},
    {"id": "drakgor_sand_cobra", "kind": "chitin", "fmode": "chitin", "face": (168, 132, 78), "eye": (255, 198, 48), "p1": (158, 122, 72), "p2": (208, 182, 132), "dk": (58, 44, 28), "cry": (252, 186, 46), "met": (188, 162, 116), "broc": (164, 58, 32), "gld": (224, 182, 94), "ant": (244, 234, 206), "cap": (238, 136, 38)},
    {"id": "drakgor_tribal_spearman", "kind": "beast", "fmode": "tribal", "face": (136, 94, 58), "eye": (255, 204, 54), "p1": (128, 86, 52), "p2": (194, 158, 108), "dk": (52, 36, 26), "cry": (252, 182, 46), "met": (184, 154, 112), "broc": (168, 54, 30), "gld": (218, 174, 88), "ant": (244, 234, 208), "cap": (238, 142, 42)},
    {"id": "drakgor_razor_boar", "kind": "beast", "fmode": "beast", "face": (108, 72, 46), "eye": (255, 192, 48), "p1": (102, 68, 44), "p2": (168, 126, 82), "dk": (46, 30, 22), "cry": (248, 174, 44), "met": (172, 142, 102), "broc": (158, 56, 30), "gld": (212, 166, 88), "ant": (246, 238, 214), "cap": (234, 134, 38)},
    {"id": "drakgor_fossil_centipede", "kind": "skull", "fmode": "skull", "face": (222, 208, 176), "eye": (255, 184, 46), "p1": (212, 196, 164), "p2": (168, 126, 78), "dk": (58, 42, 28), "cry": (252, 182, 46), "met": (194, 168, 124), "broc": (156, 62, 32), "gld": (222, 180, 96), "ant": (246, 236, 212), "cap": (242, 146, 42)},
    # 6 Elite Mobs
    {"id": "drakgor_tribal_berserker", "kind": "beast", "fmode": "tribal", "face": (132, 86, 52), "eye": (255, 212, 54), "p1": (124, 78, 46), "p2": (198, 164, 114), "dk": (48, 32, 24), "cry": (255, 186, 46), "met": (188, 158, 116), "broc": (176, 52, 28), "gld": (224, 178, 88), "ant": (246, 238, 212), "cap": (244, 142, 38)},
    {"id": "drakgor_sand_rhino", "kind": "stone", "fmode": "beast", "face": (142, 104, 68), "eye": (255, 196, 48), "p1": (136, 98, 62), "p2": (198, 164, 114), "dk": (54, 38, 26), "cry": (255, 188, 46), "met": (188, 158, 112), "broc": (168, 54, 28), "gld": (222, 178, 92), "ant": (248, 240, 214), "cap": (244, 146, 38)},
    {"id": "drakgor_mammoth_brute", "kind": "beast", "fmode": "beast", "face": (112, 74, 46), "eye": (255, 196, 48), "p1": (106, 68, 42), "p2": (186, 148, 98), "dk": (46, 30, 22), "cry": (252, 186, 46), "met": (182, 152, 112), "broc": (164, 54, 30), "gld": (218, 174, 88), "ant": (248, 240, 218), "cap": (242, 144, 40)},
    {"id": "drakgor_sun_chieftain", "kind": "beast", "fmode": "skull", "face": (234, 222, 194), "eye": (104, 246, 202), "p1": (134, 86, 52), "p2": (208, 174, 116), "dk": (48, 34, 24), "cry": (92, 236, 192), "met": (196, 168, 118), "broc": (176, 56, 30), "gld": (232, 188, 88), "ant": (248, 238, 214), "cap": (248, 174, 48)},
    {"id": "drakgor_sand_basilisk", "kind": "chitin", "fmode": "chitin", "face": (168, 126, 72), "eye": (255, 204, 50), "p1": (158, 118, 66), "p2": (208, 176, 122), "dk": (56, 40, 26), "cry": (255, 188, 46), "met": (192, 160, 112), "broc": (166, 62, 30), "gld": (228, 184, 92), "ant": (246, 236, 208), "cap": (244, 146, 40)},
    {"id": "drakgor_sand_golem", "kind": "stone", "fmode": "stone", "face": (194, 158, 102), "eye": (255, 206, 52), "p1": (188, 152, 96), "p2": (146, 108, 66), "dk": (62, 44, 28), "cry": (255, 196, 48), "met": (204, 174, 122), "broc": (168, 58, 30), "gld": (232, 188, 94), "ant": (246, 236, 210), "cap": (246, 152, 42)},
    # 4 Mini Bosses (V8 Mastercraft · 5.2-5.6 blocks)
    {"id": "drakgor_dread_scorpion", "kind": "chitin", "fmode": "chitin", "face": (132, 78, 38), "eye": (255, 214, 54), "p1": (124, 72, 36), "p2": (196, 158, 98), "dk": (48, 30, 20), "cry": (255, 192, 42), "met": (188, 154, 104), "broc": (172, 52, 26), "gld": (228, 182, 86), "ant": (246, 238, 212), "cap": (250, 148, 36)},
    {"id": "drakgor_sabretooth_alpha", "kind": "beast", "fmode": "beast", "face": (152, 106, 58), "eye": (255, 218, 56), "p1": (144, 98, 52), "p2": (206, 168, 112), "dk": (52, 34, 22), "cry": (255, 194, 48), "met": (188, 158, 112), "broc": (176, 52, 28), "gld": (232, 186, 92), "ant": (248, 240, 218), "cap": (248, 148, 38)},
    {"id": "drakgor_bone_leviathan", "kind": "skull", "fmode": "skull", "face": (232, 220, 192), "eye": (96, 246, 198), "p1": (222, 208, 178), "p2": (184, 148, 96), "dk": (52, 38, 26), "cry": (88, 236, 188), "met": (202, 184, 148), "broc": (168, 56, 30), "gld": (228, 186, 96), "ant": (250, 242, 220), "cap": (246, 168, 48)},
    {"id": "drakgor_warlord_chieftain", "kind": "beast", "fmode": "tribal", "face": (126, 82, 48), "eye": (255, 222, 56), "p1": (118, 74, 44), "p2": (202, 168, 114), "dk": (44, 28, 20), "cry": (255, 192, 46), "met": (192, 162, 116), "broc": (182, 48, 26), "gld": (234, 188, 88), "ant": (248, 240, 216), "cap": (248, 146, 38)},
    # World Guardian (#23 — KHOR-VAKH, THE PRIMAL TITAN-BEHEMOTH · 10.5+ BLOCKS TALL!)
    {"id": "drakgor_primal_behemoth", "kind": "beast", "fmode": "beast", "face": (116, 74, 46), "eye": (255, 232, 68), "p1": (108, 68, 42), "p2": (194, 158, 102), "dk": (44, 30, 22), "cry": (255, 202, 48), "met": (196, 166, 116), "broc": (184, 48, 26), "gld": (236, 192, 92), "ant": (250, 242, 220), "cap": (252, 156, 40)},
]


def main() -> None:
    for i, pal in enumerate(DRAKGOR_23_PALETTES):
        out = build_drakgor_atlas(pal, i)
        print(f"TEX_W4_DRAKGOR {i+1:02d} {out.name}")


if __name__ == "__main__":
    main()
