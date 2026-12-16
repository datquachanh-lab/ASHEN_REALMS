"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) V4 Sovereign Mini-Boss Textures (128x128)
Upgrades all 4 Floor 1 Mini Bosses (#19-#22) to Sovereign Medieval High Fantasy pixel art:
  #19 valthera_wardstone_colossus  (Sovereign Ruin Titan · Hand-chiseled stone, moss, bronze chains, warm iron brazier)
  #20 valthera_crimson_executioner (Dreadlord Varek · Blackened gothic steel, chased gold, royal crimson brocade)
  #21 valthera_armored_warbear     (Ironclad War-Bear · Dark grizzly fur, Valthera siege barding, royal war-standards)
  #22 valthera_gilded_warhound     (Blighted Maw Alpha · Dire black-grey fur, gilded gothic barding, spiked collar)
"""
from __future__ import annotations

import random
from pathlib import Path
from PIL import Image, ImageDraw

MOB_ROOT = Path(__file__).resolve().parent.parent
TEX_DIR = MOB_ROOT / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)
T = 32


def _clamp(v: int) -> int:
    return max(0, min(255, int(v)))


def _jitter(c: tuple[int, int, int], rng: random.Random, amt: int = 10) -> tuple[int, int, int, int]:
    d = rng.randint(-amt, amt)
    return (_clamp(c[0] + d), _clamp(c[1] + d), _clamp(c[2] + d), 255)


def fill_stone(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int, cracks: bool = True, moss: bool = False) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            c = _jitter(base, rng, 13)
            if (x + y * 3) % 11 == 0:
                c = (_clamp(c[0] - 12), _clamp(c[1] - 12), _clamp(c[2] - 10), 255)
            px[x0 + x, y0 + y] = c
    if cracks:
        # Chiseled masonry block mortar + subtle cracks
        for x in range(T):
            px[x0 + x, y0 + 15] = (_clamp(base[0] - 28), _clamp(base[1] - 28), _clamp(base[2] - 26), 255)
            px[x0 + x, y0 + 16] = (_clamp(base[0] + 14), _clamp(base[1] + 14), _clamp(base[2] + 12), 255)
        for y in range(15):
            px[x0 + 15, y0 + y] = (_clamp(base[0] - 26), _clamp(base[1] - 26), _clamp(base[2] - 24), 255)
        for y in range(16, T):
            px[x0 + 27, y0 + y] = (_clamp(base[0] - 26), _clamp(base[1] - 26), _clamp(base[2] - 24), 255)
    if moss:
        for y in range(T):
            for x in range(T):
                if (y < 9 and rng.random() < 0.72) or (y < 16 and rng.random() < 0.25):
                    px[x0 + x, y0 + y] = _jitter((68, 98, 48), rng, 14)


def fill_steel(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int, rivets: bool = True, gold_trim: bool = False) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            # Subtle brushed sheen diagonal
            sheen = 10 if ((x + y) % 16 < 3) else (-6 if (x + y) % 16 > 12 else 0)
            d = rng.randint(-9, 9) + sheen
            px[x0 + x, y0 + y] = (_clamp(base[0] + d), _clamp(base[1] + d), _clamp(base[2] + d + 2), 255)
    if gold_trim:
        for i in range(T):
            for b in (0, 1, 2, T - 3, T - 2, T - 1):
                px[x0 + i, y0 + b] = _jitter((196, 158, 56), rng, 12)
                px[x0 + b, y0 + i] = _jitter((188, 150, 50), rng, 12)
    else:
        for i in range(T):
            px[x0 + i, y0] = (_clamp(base[0] + 24), _clamp(base[1] + 24), _clamp(base[2] + 28), 255)
            px[x0 + i, y0 + T - 1] = (_clamp(base[0] - 26), _clamp(base[1] - 26), _clamp(base[2] - 24), 255)
    if rivets:
        for rx in (4, T - 5):
            for ry in (4, T - 5):
                px[x0 + rx, y0 + ry] = (212, 178, 76, 255) if gold_trim else (_clamp(base[0] + 35), _clamp(base[1] + 35), _clamp(base[2] + 38), 255)
                px[x0 + rx + 1, y0 + ry + 1] = (_clamp(base[0] - 32), _clamp(base[1] - 32), _clamp(base[2] - 30), 255)


def fill_gold(im: Image.Image, tx: int, ty: int, seed: int, dark: bool = False) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    base = (156, 122, 44) if dark else (206, 168, 58)
    for y in range(T):
        for x in range(T):
            sheen = 18 if (x + y) % 14 in (0, 1) else 0
            d = rng.randint(-10, 10) + sheen
            px[x0 + x, y0 + y] = (_clamp(base[0] + d), _clamp(base[1] + d - 2), _clamp(base[2] + d - 6), 255)
    # Chased filigree border
    for i in range(2, T - 2, 4):
        px[x0 + i, y0 + 2] = (118, 88, 28, 255)
        px[x0 + i, y0 + T - 3] = (118, 88, 28, 255)


def fill_crimson_brocade(im: Image.Image, tx: int, ty: int, seed: int, emblem: bool = True) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            weave = 8 if (x % 4 == 0 or y % 4 == 0) else 0
            c = _jitter((112 + weave, 24, 28), rng, 8)
            px[x0 + x, y0 + y] = c
    # Antique gold border & Valthera royal diamond heraldry
    for i in range(T):
        for b in (0, 1, 2, T - 3, T - 2, T - 1):
            px[x0 + i, y0 + b] = _jitter((202, 164, 54), rng, 10)
            px[x0 + b, y0 + i] = _jitter((194, 156, 48), rng, 10)
    if emblem:
        cx, cy = 15, 15
        for y in range(6, 26):
            for x in range(6, 26):
                dist = abs(x - cx) + abs(y - cy)
                if dist in (7, 8):
                    px[x0 + x, y0 + y] = (214, 178, 64, 255)
                elif dist <= 3:
                    px[x0 + x, y0 + y] = (224, 190, 74, 255)


def fill_fur(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int, scar: bool = False) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            streak = -12 if ((x * 3 + y // 3) % 5 == 0) else (9 if (x * 5 + y // 2) % 7 == 0 else 0)
            d = rng.randint(-8, 8) + streak
            px[x0 + x, y0 + y] = (_clamp(base[0] + d), _clamp(base[1] + d), _clamp(base[2] + d), 255)
    if scar:
        for i in range(6, 26):
            px[x0 + i, y0 + (i // 2 + 6)] = (128, 72, 68, 255)
            px[x0 + i, y0 + (i // 2 + 7)] = (92, 48, 46, 255)


def fill_chain(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            ring = ((x % 6 in (1, 4)) and (y % 6 in (1, 2, 3, 4))) or ((y % 6 in (1, 4)) and (x % 6 in (1, 2, 3, 4)))
            c = _jitter(base, rng, 10) if ring else _jitter((28, 30, 36), rng, 6)
            px[x0 + x, y0 + y] = c


def fill_wood_leather(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        grain = rng.randint(-6, 6)
        for x in range(T):
            d = grain + rng.randint(-5, 5)
            px[x0 + x, y0 + y] = (_clamp(base[0] + d), _clamp(base[1] + d), _clamp(base[2] + d), 255)


def fill_brazier_grate(im: Image.Image, tx: int, ty: int, seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    # Warm medieval torchlight ember behind dark wrought-iron grate bars (NOT neon)
    for y in range(T):
        for x in range(T):
            dx, dy = abs(x - 15.5) / 15.5, abs(y - 15.5) / 15.5
            glow = max(0.0, 1.0 - (dx * dx + dy * dy))
            r = _clamp(75 + glow * 155 + rng.randint(-8, 8))
            g = _clamp(34 + glow * 102 + rng.randint(-6, 6))
            b = _clamp(14 + glow * 34 + rng.randint(-4, 4))
            px[x0 + x, y0 + y] = (r, g, b, 255)
    # Wrought-iron vertical & horizontal cage bars
    for y in range(T):
        for x in (0, 1, 2, 9, 10, 21, 22, 29, 30, 31):
            px[x0 + x, y0 + y] = _jitter((42, 44, 48), rng, 6)
    for x in range(T):
        for y in (0, 1, 2, 15, 16, 29, 30, 31):
            px[x0 + x, y0 + y] = _jitter((42, 44, 48), rng, 6)


def make_wardstone_colossus() -> Path:
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    # Row 0: (0,0) carved sentinel face, (1,0) ruin stone, (2,0) mossy stone, (3,0) dark granite
    fill_stone(im, 0, 0, (98, 102, 106), 1901, cracks=False, moss=True)
    # Recessed gothic visor eyes (warm amber torchlight)
    d = ImageDraw.Draw(im)
    d.rectangle([4, 12, 27, 20], fill=(32, 34, 38, 255))
    d.rectangle([7, 14, 12, 18], fill=(224, 156, 56, 255))
    d.rectangle([19, 14, 24, 18], fill=(224, 156, 56, 255))
    d.rectangle([14, 12, 17, 25], fill=(74, 78, 82, 255))
    fill_stone(im, 1, 0, (108, 112, 114), 1902, cracks=True, moss=False)
    fill_stone(im, 2, 0, (92, 104, 86), 1903, cracks=True, moss=True)
    fill_stone(im, 3, 0, (66, 70, 74), 1904, cracks=True, moss=False)
    # Row 1: (0,1) wrought-iron brazier core, (1,1) deep moss vine, (2,1) antique bronze rune plate, (3,1) bronze chain
    fill_brazier_grate(im, 0, 1, 1905)
    fill_fur(im, 1, 1, (62, 92, 44), 1906)
    fill_gold(im, 2, 1, 1907, dark=True)
    fill_chain(im, 3, 1, (132, 104, 52), 1908)
    # Row 2: (0,2) chiseled obelisk pillar, (1,2) royal tattered banner, (2,2) dark wrought iron, (3,2) gold trim
    fill_stone(im, 0, 2, (84, 88, 94), 1909, cracks=True, moss=True)
    fill_crimson_brocade(im, 1, 2, 1910, emblem=True)
    fill_steel(im, 2, 2, (58, 62, 68), 1911, rivets=True, gold_trim=False)
    fill_gold(im, 3, 2, 1912, dark=False)
    out = TEX_DIR / "valthera_wardstone_colossus_128.png"
    im.save(out)
    return out


def make_crimson_executioner() -> Path:
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    # Row 0: (0,0) Dreadlord horned helm face, (1,0) blackened gothic plate, (2,0) gilded steel plate, (3,0) antique gold
    fill_steel(im, 0, 0, (54, 58, 66), 2001, rivets=False, gold_trim=True)
    d = ImageDraw.Draw(im)
    d.rectangle([5, 11, 26, 17], fill=(16, 16, 20, 255))
    d.rectangle([8, 13, 12, 15], fill=(228, 150, 44, 255))
    d.rectangle([19, 13, 23, 15], fill=(228, 150, 44, 255))
    d.rectangle([14, 9, 17, 27], fill=(198, 162, 56, 255))
    for gy in (20, 23, 26):
        d.rectangle([7, gy, 12, gy + 1], fill=(22, 24, 28, 255))
        d.rectangle([19, gy, 24, gy + 1], fill=(22, 24, 28, 255))
    fill_steel(im, 1, 0, (58, 62, 70), 2002, rivets=True, gold_trim=False)
    fill_steel(im, 2, 0, (64, 68, 78), 2003, rivets=True, gold_trim=True)
    fill_gold(im, 3, 0, 2004, dark=False)
    # Row 1: (0,1) crimson brocade heraldry, (1,1) dark chainmail, (2,1) honed axe blade steel, (3,1) dark oak shaft
    fill_crimson_brocade(im, 0, 1, 2005, emblem=True)
    fill_chain(im, 1, 1, (78, 82, 90), 2006)
    fill_steel(im, 2, 1, (148, 154, 164), 2007, rivets=False, gold_trim=False)
    fill_wood_leather(im, 3, 1, (72, 46, 28), 2008)
    # Row 2: (0,2) dark leather straps, (1,2) royal crimson plume/cloth, (2,2) dark bronze, (3,2) ivory/bone trophy
    fill_wood_leather(im, 0, 2, (52, 34, 24), 2009)
    fill_fur(im, 1, 2, (124, 26, 30), 2010)
    fill_gold(im, 2, 2, 2011, dark=True)
    fill_wood_leather(im, 3, 2, (206, 198, 178), 2012)
    out = TEX_DIR / "valthera_crimson_executioner_128.png"
    im.save(out)
    return out


def make_armored_warbear() -> Path:
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    # Row 0: (0,0) armored bear face, (1,0) deep timber bear fur, (2,0) dark fur, (3,0) tan snout fur
    fill_fur(im, 0, 0, (64, 44, 30), 2101)
    d = ImageDraw.Draw(im)
    # Iron brow guard + fierce amber eyes
    d.rectangle([0, 0, 31, 9], fill=(72, 78, 88, 255))
    d.rectangle([0, 8, 31, 10], fill=(196, 158, 54, 255))
    d.rectangle([5, 13, 10, 17], fill=(22, 16, 12, 255))
    d.rectangle([6, 14, 9, 16], fill=(232, 162, 48, 255))
    d.rectangle([21, 13, 26, 17], fill=(22, 16, 12, 255))
    d.rectangle([22, 14, 25, 16], fill=(232, 162, 48, 255))
    fill_fur(im, 1, 0, (66, 44, 28), 2102, scar=True)
    fill_fur(im, 2, 0, (44, 30, 20), 2103)
    fill_fur(im, 3, 0, (108, 80, 56), 2104)
    # Row 1: (0,1) heavy siege steel plate, (1,1) gilded siege barding, (2,1) royal crimson caparison, (3,1) antique gold
    fill_steel(im, 0, 1, (70, 76, 86), 2105, rivets=True, gold_trim=False)
    fill_steel(im, 1, 1, (72, 78, 90), 2106, rivets=True, gold_trim=True)
    fill_crimson_brocade(im, 2, 1, 2107, emblem=True)
    fill_gold(im, 3, 1, 2108, dark=False)
    # Row 2: (0,2) ivory fangs/claws, (1,2) leather harness, (2,2) iron chains, (3,2) dark nose/mouth
    fill_wood_leather(im, 0, 2, (214, 204, 182), 2109)
    fill_wood_leather(im, 1, 2, (58, 36, 22), 2110)
    fill_chain(im, 2, 2, (92, 96, 104), 2111)
    fill_wood_leather(im, 3, 2, (34, 22, 22), 2112)
    out = TEX_DIR / "valthera_armored_warbear_128.png"
    im.save(out)
    return out


def make_gilded_warhound() -> Path:
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    # Row 0: (0,0) armored dire-hound face, (1,0) charcoal wolf fur, (2,0) silver-grey ruff fur, (3,0) dark obsidian fur
    fill_fur(im, 0, 0, (42, 44, 50), 2201)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 31, 8], fill=(64, 70, 82, 255))
    d.rectangle([0, 7, 31, 9], fill=(204, 168, 58, 255))
    d.rectangle([5, 13, 11, 17], fill=(20, 14, 14, 255))
    d.rectangle([6, 14, 10, 16], fill=(236, 152, 42, 255))
    d.rectangle([20, 13, 26, 17], fill=(20, 14, 14, 255))
    d.rectangle([21, 14, 25, 16], fill=(236, 152, 42, 255))
    fill_fur(im, 1, 0, (46, 48, 56), 2202, scar=True)
    fill_fur(im, 2, 0, (82, 86, 94), 2203)
    fill_fur(im, 3, 0, (28, 30, 36), 2204)
    # Row 1: (0,1) gothic steel barding, (1,1) gilded war-barding, (2,1) royal crimson saddlecloth, (3,1) chased antique gold
    fill_steel(im, 0, 1, (66, 72, 84), 2205, rivets=True, gold_trim=False)
    fill_steel(im, 1, 1, (68, 74, 86), 2206, rivets=True, gold_trim=True)
    fill_crimson_brocade(im, 2, 1, 2207, emblem=True)
    fill_gold(im, 3, 1, 2208, dark=False)
    # Row 2: (0,2) razor fangs/claws, (1,2) leather barding straps, (2,2) heavy iron collar chains, (3,2) crimson tongue/jaw
    fill_wood_leather(im, 0, 2, (220, 212, 192), 2209)
    fill_wood_leather(im, 1, 2, (54, 34, 24), 2210)
    fill_chain(im, 2, 2, (112, 116, 126), 2211)
    fill_wood_leather(im, 3, 2, (118, 34, 36), 2212)
    out = TEX_DIR / "valthera_gilded_warhound_128.png"
    im.save(out)
    return out


def main() -> None:
    for fn in (make_wardstone_colossus, make_crimson_executioner, make_armored_warbear, make_gilded_warhound):
        p = fn()
        print(f"GENERATED_V4_TEX {p.name} bytes={p.stat().st_size}")


if __name__ == "__main__":
    main()
