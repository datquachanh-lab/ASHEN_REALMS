"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) All 23 Ancient Nature Pixel-Art Textures (128x128)
100% Pure Ancient Nature High Fantasy (High Elf Sylvan Realm):
  - Elderwood bark, silver birch, emerald moss, glowing teal-jade spirit crystals,
    elven moon-silver, antique bronze/gold, forest fur, bioluminescent mushroom caps, autumn/emerald leaves.
  - Zero fire/lava/undead leaks.
"""
from __future__ import annotations

import random
from pathlib import Path
from PIL import Image, ImageDraw

MOB_ROOT = Path(__file__).resolve().parent.parent
TEX_DIR = MOB_ROOT / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)
T = 32


def _c(v: int) -> int:
    return max(0, min(255, int(v)))


def _j(rgb: tuple[int, int, int], rng: random.Random, amt: int = 10) -> tuple[int, int, int, int]:
    d = rng.randint(-amt, amt)
    return (_c(rgb[0] + d), _c(rgb[1] + d), _c(rgb[2] + d), 255)


def fill_bark(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int, moss_top: bool = False) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for x in range(T):
        ridge = 14 if x % 5 == 0 else (-12 if x % 5 == 2 else 0)
        for y in range(T):
            d = rng.randint(-8, 8) + ridge
            px[x0 + x, y0 + y] = (_c(base[0] + d), _c(base[1] + d), _c(base[2] + d), 255)
    if moss_top:
        for y in range(T):
            for x in range(T):
                if (y < 8 and rng.random() < 0.78) or (y < 14 and rng.random() < 0.25):
                    px[x0 + x, y0 + y] = _j((54, 128, 62), rng, 14)


def fill_leaves(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int, flowers: tuple[int, int, int] | None = None) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            vein = 14 if ((x + y) % 6 == 0) else (-10 if (x - y) % 7 == 0 else 0)
            d = rng.randint(-10, 10) + vein
            px[x0 + x, y0 + y] = (_c(base[0] + d), _c(base[1] + d), _c(base[2] + d), 255)
    if flowers:
        for _ in range(14):
            fx, fy = rng.randint(2, T - 3), rng.randint(2, T - 3)
            for dx, dy in ((0, 0), (1, 0), (0, 1)):
                px[x0 + fx + dx, y0 + fy + dy] = _j(flowers, rng, 8)


def fill_fur(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            streak = -11 if ((x * 3 + y // 3) % 5 == 0) else (8 if (x * 5 + y // 2) % 7 == 0 else 0)
            d = rng.randint(-8, 8) + streak
            px[x0 + x, y0 + y] = (_c(base[0] + d), _c(base[1] + d), _c(base[2] + d), 255)


def fill_crystal(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            dx, dy = abs(x - 15.5) / 15.5, abs(y - 15.5) / 15.5
            glow = max(0.0, 1.0 - (dx * dx + dy * dy) * 0.85)
            r = _c(base[0] * 0.5 + glow * (255 - base[0] * 0.5) * 0.75 + rng.randint(-6, 6))
            g = _c(base[1] * 0.5 + glow * (255 - base[1] * 0.5) * 0.85 + rng.randint(-6, 6))
            b = _c(base[2] * 0.5 + glow * (255 - base[2] * 0.5) * 0.85 + rng.randint(-6, 6))
            px[x0 + x, y0 + y] = (r, g, b, 255)
    for i in range(T):
        px[x0 + i, y0] = (46, 98, 72, 255)
        px[x0 + i, y0 + T - 1] = (46, 98, 72, 255)
        px[x0, y0 + i] = (46, 98, 72, 255)
        px[x0 + T - 1, y0 + i] = (46, 98, 72, 255)


def fill_elven_metal(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], trim: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            sheen = 14 if (x + y) % 12 < 2 else (-6 if (x + y) % 12 > 9 else 0)
            d = rng.randint(-7, 7) + sheen
            px[x0 + x, y0 + y] = (_c(base[0] + d), _c(base[1] + d), _c(base[2] + d), 255)
    for i in range(T):
        for b in (0, 1, 2, T - 3, T - 2, T - 1):
            px[x0 + i, y0 + b] = _j(trim, rng, 8)
            px[x0 + b, y0 + i] = _j(trim, rng, 8)


def fill_sylvan_brocade(im: Image.Image, tx: int, ty: int, cloth: tuple[int, int, int], trim: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            w = 8 if (x % 4 == 0 or y % 4 == 0) else 0
            px[x0 + x, y0 + y] = _j((_c(cloth[0] + w), _c(cloth[1] + w), _c(cloth[2] + w)), rng, 7)
    for i in range(T):
        for b in (0, 1, 2, T - 3, T - 2, T - 1):
            px[x0 + i, y0 + b] = _j(trim, rng, 8)
            px[x0 + b, y0 + i] = _j(trim, rng, 8)
    # Leaf-diamond elven heraldry
    cx, cy = 15, 15
    for y in range(6, 26):
        for x in range(6, 26):
            dist = abs(x - cx) + abs(y - cy)
            if dist in (7, 8):
                px[x0 + x, y0 + y] = (trim[0], trim[1], trim[2], 255)
            elif dist <= 3:
                px[x0 + x, y0 + y] = (128, 242, 206, 255)


def draw_face(im: Image.Image, bg: tuple[int, int, int], eye: tuple[int, int, int], seed: int, helm: bool = False, trim: tuple[int, int, int] = (206, 178, 78)) -> None:
    if helm:
        fill_elven_metal(im, 0, 0, bg, trim, seed)
        d = ImageDraw.Draw(im)
        d.rectangle([5, 11, 26, 17], fill=(16, 24, 22, 255))
        d.rectangle([8, 13, 12, 15], fill=(*eye, 255))
        d.rectangle([19, 13, 23, 15], fill=(*eye, 255))
        d.rectangle([14, 8, 17, 26], fill=(*trim, 255))
    else:
        fill_fur(im, 0, 0, bg, seed)
        d = ImageDraw.Draw(im)
        d.rectangle([5, 12, 11, 17], fill=(16, 22, 18, 255))
        d.rectangle([6, 13, 10, 16], fill=(*eye, 255))
        d.rectangle([20, 12, 26, 17], fill=(16, 22, 18, 255))
        d.rectangle([21, 13, 25, 16], fill=(*eye, 255))


# 23 World 02 Sylvaris palette specs:
# Tiles layout standardized across all 23 Sylvaris mobs:
# (0,0) face, (1,0) primary body/bark/fur, (2,0) secondary moss/leaf/cloth, (3,0) dark shadow/wood
# (0,1) spirit crystal/glow, (1,1) elven metal/moon-silver, (2,1) royal sylvan brocade/caparison, (3,1) antique gold/amber
# (0,2) ivory/antler/claw, (1,2) leather/vine, (2,2) bloom/mushroom cap, (3,2) deep bark/hoof
PALETTES: list[dict] = [
    # 12 Normal
    {"id": "sylvaris_thorn_wolf", "face": (58, 76, 56), "eye": (118, 244, 188), "helm": False, "p1": (62, 74, 58), "p2": (46, 116, 54), "dk": (38, 46, 36), "cry": (92, 236, 186), "met": (152, 168, 162), "broc": (36, 92, 54), "gld": (196, 168, 76), "ant": (212, 206, 186), "cap": (84, 146, 68)},
    {"id": "sylvaris_spore_crawler", "face": (76, 64, 54), "eye": (132, 252, 212), "helm": False, "p1": (92, 82, 68), "p2": (52, 122, 64), "dk": (52, 46, 38), "cry": (98, 244, 210), "met": (144, 164, 152), "broc": (58, 128, 96), "gld": (192, 176, 86), "ant": (220, 214, 194), "cap": (52, 168, 142)},
    {"id": "sylvaris_wild_stag", "face": (116, 86, 60), "eye": (168, 244, 198), "helm": False, "p1": (124, 92, 64), "p2": (64, 124, 58), "dk": (68, 48, 34), "cry": (112, 242, 202), "met": (184, 194, 196), "broc": (44, 102, 64), "gld": (204, 176, 78), "ant": (222, 218, 204), "cap": (96, 164, 82)},
    {"id": "sylvaris_bark_sprite", "face": (78, 56, 38), "eye": (124, 252, 176), "helm": False, "p1": (84, 62, 42), "p2": (54, 134, 58), "dk": (50, 36, 24), "cry": (88, 244, 168), "met": (148, 164, 150), "broc": (42, 108, 56), "gld": (196, 164, 68), "ant": (194, 182, 148), "cap": (112, 178, 72)},
    {"id": "sylvaris_grove_moth", "face": (68, 94, 72), "eye": (244, 218, 108), "helm": False, "p1": (74, 104, 78), "p2": (86, 168, 118), "dk": (42, 58, 46), "cry": (146, 248, 204), "met": (186, 204, 192), "broc": (56, 144, 112), "gld": (222, 188, 78), "ant": (226, 222, 204), "cap": (198, 224, 124)},
    {"id": "sylvaris_thorn_archer", "face": (44, 84, 52), "eye": (146, 252, 192), "helm": True, "p1": (48, 96, 56), "p2": (76, 56, 38), "dk": (32, 52, 36), "cry": (104, 244, 194), "met": (162, 178, 172), "broc": (36, 98, 58), "gld": (204, 176, 74), "ant": (214, 208, 188), "cap": (78, 146, 68)},
    {"id": "sylvaris_vine_stalker", "face": (52, 74, 48), "eye": (184, 252, 124), "helm": False, "p1": (64, 54, 40), "p2": (44, 118, 48), "dk": (34, 42, 30), "cry": (132, 246, 142), "met": (136, 152, 140), "broc": (38, 86, 44), "gld": (186, 158, 66), "ant": (206, 198, 172), "cap": (96, 162, 62)},
    {"id": "sylvaris_moss_boar", "face": (76, 60, 46), "eye": (228, 198, 88), "helm": False, "p1": (82, 64, 48), "p2": (52, 122, 54), "dk": (48, 36, 28), "cry": (102, 232, 176), "met": (142, 154, 146), "broc": (46, 96, 52), "gld": (192, 162, 68), "ant": (224, 216, 194), "cap": (82, 142, 64)},
    {"id": "sylvaris_canopy_owl", "face": (148, 152, 146), "eye": (244, 204, 84), "helm": False, "p1": (118, 124, 118), "p2": (76, 108, 82), "dk": (56, 62, 58), "cry": (142, 236, 224), "met": (192, 204, 208), "broc": (48, 92, 78), "gld": (212, 182, 78), "ant": (232, 228, 214), "cap": (162, 178, 168)},
    {"id": "sylvaris_bloom_weaver", "face": (56, 98, 72), "eye": (246, 212, 128), "helm": True, "p1": (48, 108, 68), "p2": (168, 92, 134), "dk": (34, 62, 46), "cry": (122, 248, 212), "met": (184, 198, 194), "broc": (44, 112, 78), "gld": (216, 184, 78), "ant": (226, 218, 198), "cap": (204, 118, 158)},
    {"id": "sylvaris_root_hound", "face": (68, 56, 42), "eye": (124, 248, 172), "helm": False, "p1": (74, 60, 44), "p2": (50, 124, 56), "dk": (42, 34, 26), "cry": (96, 238, 176), "met": (148, 162, 154), "broc": (40, 96, 54), "gld": (194, 166, 70), "ant": (216, 208, 186), "cap": (88, 152, 68)},
    {"id": "sylvaris_amber_beetle", "face": (74, 54, 34), "eye": (248, 196, 76), "helm": False, "p1": (82, 62, 38), "p2": (54, 114, 54), "dk": (46, 34, 22), "cry": (236, 178, 58), "met": (164, 146, 96), "broc": (64, 102, 52), "gld": (218, 174, 58), "ant": (236, 198, 112), "cap": (196, 144, 48)},
    # 6 Elite
    {"id": "sylvaris_grove_sentinel", "face": (158, 174, 172), "eye": (118, 252, 204), "helm": True, "p1": (162, 178, 176), "p2": (38, 108, 62), "dk": (44, 62, 56), "cry": (108, 248, 212), "met": (182, 198, 196), "broc": (32, 104, 62), "gld": (216, 182, 72), "ant": (228, 224, 208), "cap": (64, 148, 86)},
    {"id": "sylvaris_elder_treant", "face": (72, 52, 36), "eye": (116, 254, 198), "helm": False, "p1": (78, 56, 38), "p2": (46, 124, 54), "dk": (44, 32, 22), "cry": (92, 248, 204), "met": (154, 168, 158), "broc": (36, 98, 56), "gld": (202, 170, 68), "ant": (204, 192, 158), "cap": (72, 148, 66)},
    {"id": "sylvaris_antler_alpha", "face": (96, 74, 52), "eye": (132, 252, 218), "helm": False, "p1": (104, 80, 56), "p2": (48, 118, 64), "dk": (56, 42, 30), "cry": (112, 248, 218), "met": (186, 200, 202), "broc": (34, 102, 66), "gld": (214, 184, 74), "ant": (232, 228, 214), "cap": (78, 154, 92)},
    {"id": "sylvaris_mycelium_brute", "face": (84, 72, 60), "eye": (122, 254, 224), "helm": False, "p1": (92, 80, 66), "p2": (48, 148, 124), "dk": (52, 44, 38), "cry": (104, 252, 222), "met": (156, 176, 172), "broc": (44, 118, 98), "gld": (198, 178, 86), "ant": (222, 216, 198), "cap": (44, 162, 138)},
    {"id": "sylvaris_moonbow_hunter", "face": (148, 164, 164), "eye": (138, 252, 212), "helm": True, "p1": (42, 98, 62), "p2": (154, 172, 172), "dk": (32, 54, 44), "cry": (118, 248, 218), "met": (184, 198, 200), "broc": (34, 96, 62), "gld": (216, 186, 76), "ant": (226, 222, 206), "cap": (72, 148, 92)},
    {"id": "sylvaris_thornback_lynx", "face": (86, 94, 76), "eye": (158, 252, 148), "helm": False, "p1": (94, 102, 82), "p2": (46, 122, 58), "dk": (48, 54, 42), "cry": (124, 248, 176), "met": (168, 182, 176), "broc": (38, 102, 58), "gld": (208, 178, 72), "ant": (224, 218, 198), "cap": (84, 156, 74)},
    # 4 Mini Bosses (V5 Mastercraft)
    {"id": "sylvaris_heartwood_colossus", "face": (68, 48, 34), "eye": (118, 254, 212), "helm": False, "p1": (74, 52, 36), "p2": (44, 128, 56), "dk": (42, 30, 20), "cry": (98, 252, 218), "met": (176, 192, 188), "broc": (30, 104, 62), "gld": (218, 184, 68), "ant": (224, 216, 192), "cap": (62, 152, 74)},
    {"id": "sylvaris_thorn_sovereign", "face": (154, 170, 170), "eye": (128, 254, 214), "helm": True, "p1": (158, 176, 176), "p2": (34, 106, 62), "dk": (38, 56, 52), "cry": (108, 252, 218), "met": (188, 204, 204), "broc": (28, 102, 62), "gld": (222, 186, 68), "ant": (232, 226, 208), "cap": (58, 148, 86)},
    {"id": "sylvaris_mossback_bear_king", "face": (72, 52, 36), "eye": (132, 254, 198), "helm": False, "p1": (76, 54, 38), "p2": (46, 124, 54), "dk": (44, 32, 22), "cry": (104, 250, 208), "met": (178, 194, 192), "broc": (32, 106, 62), "gld": (218, 184, 68), "ant": (228, 222, 202), "cap": (68, 148, 72)},
    {"id": "sylvaris_verdant_stag_lord", "face": (118, 92, 66), "eye": (136, 254, 222), "helm": False, "p1": (126, 98, 70), "p2": (44, 122, 66), "dk": (62, 46, 34), "cry": (116, 252, 224), "met": (192, 206, 208), "broc": (28, 104, 66), "gld": (224, 188, 70), "ant": (236, 232, 218), "cap": (74, 158, 92)},
    # World Guardian (#23 — V6 Titan)
    {"id": "sylvaris_ancient_forest_warden", "face": (64, 46, 32), "eye": (124, 255, 218), "helm": True, "p1": (72, 52, 36), "p2": (42, 132, 58), "dk": (38, 28, 20), "cry": (106, 255, 218), "met": (192, 208, 208), "broc": (26, 106, 64), "gld": (228, 192, 70), "ant": (236, 230, 212), "cap": (64, 162, 82)},
]


def build_atlas(spec: dict, idx: int) -> Path:
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    s = 2000 + idx * 31
    draw_face(im, spec["face"], spec["eye"], s + 1, helm=spec["helm"], trim=spec["gld"])
    is_wood = any(k in spec["id"] for k in ("bark", "treant", "colossus", "warden", "mycelium", "beetle"))
    if is_wood:
        fill_bark(im, 1, 0, spec["p1"], s + 2, moss_top=True)
    elif spec["helm"]:
        fill_elven_metal(im, 1, 0, spec["p1"], spec["gld"], s + 2)
    else:
        fill_fur(im, 1, 0, spec["p1"], s + 2)
    fill_leaves(im, 2, 0, spec["p2"], s + 3, flowers=spec["cap"] if "bloom" in spec["id"] or "warden" in spec["id"] else None)
    fill_bark(im, 3, 0, spec["dk"], s + 4, moss_top=False)

    fill_crystal(im, 0, 1, spec["cry"], s + 5)
    fill_elven_metal(im, 1, 1, spec["met"], spec["gld"], s + 6)
    fill_sylvan_brocade(im, 2, 1, spec["broc"], spec["gld"], s + 7)
    fill_elven_metal(im, 3, 1, spec["gld"], (146, 114, 38), s + 8)

    fill_fur(im, 0, 2, spec["ant"], s + 9)
    fill_bark(im, 1, 2, (74, 52, 34), s + 10, moss_top=False)
    fill_leaves(im, 2, 2, spec["cap"], s + 11, flowers=(236, 248, 224) if "spore" in spec["id"] or "mycelium" in spec["id"] else None)
    fill_bark(im, 3, 2, spec["dk"], s + 12, moss_top=False)

    out = TEX_DIR / f"{spec['id']}_128.png"
    im.save(out)
    return out


def main() -> None:
    for i, sp in enumerate(PALETTES):
        p = build_atlas(sp, i)
        print(f"SYLVARIS_TEX {i+1:02d}/23 {p.name} bytes={p.stat().st_size}")


if __name__ == "__main__":
    main()
