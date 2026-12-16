"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) V6 World Guardian Texture (128x128)
Upgrades #23 valthera_fallen_guardian (The Fallen Guardian - Floor 1 Final Boss) with
museum-grade Sovereign Medieval pixel art: blackened royal steel, chased antique gold (#D4AF37),
royal crimson brocade, gilded chainmail, warm Solar Heart relic glow, and honed greatsword steel.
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


def _jitter(c: tuple[int, int, int], rng: random.Random, amt: int = 9) -> tuple[int, int, int, int]:
    d = rng.randint(-amt, amt)
    return (_clamp(c[0] + d), _clamp(c[1] + d), _clamp(c[2] + d), 255)


def fill_steel(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int, gold_trim: bool = False, rivets: bool = True) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            sheen = 12 if ((x + y) % 14 < 3) else (-6 if (x + y) % 14 > 10 else 0)
            d = rng.randint(-8, 8) + sheen
            px[x0 + x, y0 + y] = (_clamp(base[0] + d), _clamp(base[1] + d), _clamp(base[2] + d + 3), 255)
    if gold_trim:
        for i in range(T):
            for b in (0, 1, 2, T - 3, T - 2, T - 1):
                px[x0 + i, y0 + b] = _jitter((210, 172, 58), rng, 10)
                px[x0 + b, y0 + i] = _jitter((198, 160, 52), rng, 10)
    else:
        for i in range(T):
            px[x0 + i, y0] = (_clamp(base[0] + 26), _clamp(base[1] + 26), _clamp(base[2] + 30), 255)
            px[x0 + i, y0 + T - 1] = (_clamp(base[0] - 24), _clamp(base[1] - 24), _clamp(base[2] - 22), 255)
    if rivets:
        for rx in (4, T - 5):
            for ry in (4, T - 5):
                px[x0 + rx, y0 + ry] = (224, 188, 76, 255) if gold_trim else (_clamp(base[0] + 38), _clamp(base[1] + 38), _clamp(base[2] + 42), 255)
                px[x0 + rx + 1, y0 + ry + 1] = (_clamp(base[0] - 30), _clamp(base[1] - 30), _clamp(base[2] - 28), 255)


def fill_gold(im: Image.Image, tx: int, ty: int, seed: int, dark: bool = False) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    base = (164, 128, 44) if dark else (216, 178, 62)
    for y in range(T):
        for x in range(T):
            sheen = 20 if (x + y) % 12 in (0, 1) else 0
            d = rng.randint(-9, 9) + sheen
            px[x0 + x, y0 + y] = (_clamp(base[0] + d), _clamp(base[1] + d - 2), _clamp(base[2] + d - 6), 255)
    for i in range(2, T - 2, 4):
        px[x0 + i, y0 + 2] = (124, 92, 28, 255)
        px[x0 + i, y0 + T - 3] = (124, 92, 28, 255)


def fill_royal_brocade(im: Image.Image, tx: int, ty: int, seed: int, solar: bool = True) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            weave = 9 if (x % 4 == 0 or y % 4 == 0) else 0
            px[x0 + x, y0 + y] = _jitter((118 + weave, 22, 28), rng, 8)
    for i in range(T):
        for b in (0, 1, 2, T - 3, T - 2, T - 1):
            px[x0 + i, y0 + b] = _jitter((214, 176, 58), rng, 10)
            px[x0 + b, y0 + i] = _jitter((204, 166, 52), rng, 10)
    if solar:
        cx, cy = 15, 15
        for y in range(5, 27):
            for x in range(5, 27):
                dist = abs(x - cx) + abs(y - cy)
                if dist in (8, 9) or (abs(x - cx) <= 1 and abs(y - cy) <= 10) or (abs(y - cy) <= 1 and abs(x - cx) <= 10):
                    px[x0 + x, y0 + y] = (224, 188, 68, 255)
                elif dist <= 3:
                    px[x0 + x, y0 + y] = (244, 210, 96, 255)


def fill_solar_heart(im: Image.Image, tx: int, ty: int, seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            dx, dy = abs(x - 15.5) / 15.5, abs(y - 15.5) / 15.5
            glow = max(0.0, 1.0 - (dx * dx + dy * dy) * 0.9)
            r = _clamp(110 + glow * 145 + rng.randint(-6, 6))
            g = _clamp(58 + glow * 148 + rng.randint(-6, 6))
            b = _clamp(16 + glow * 72 + rng.randint(-4, 4))
            px[x0 + x, y0 + y] = (r, g, b, 255)
    # Filigree antique gold crossbars framing the Solar Heart relic
    for i in range(T):
        for b in (0, 1, 2, T - 3, T - 2, T - 1):
            px[x0 + i, y0 + b] = (188, 148, 48, 255)
            px[x0 + b, y0 + i] = (188, 148, 48, 255)


def fill_chain(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            ring = ((x % 6 in (1, 4)) and (y % 6 in (1, 2, 3, 4))) or ((y % 6 in (1, 4)) and (x % 6 in (1, 2, 3, 4)))
            px[x0 + x, y0 + y] = _jitter(base, rng, 9) if ring else _jitter((24, 26, 32), rng, 5)


def fill_leather(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        g = rng.randint(-6, 6)
        for x in range(T):
            d = g + rng.randint(-5, 5)
            px[x0 + x, y0 + y] = (_clamp(base[0] + d), _clamp(base[1] + d), _clamp(base[2] + d), 255)


def main() -> None:
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    # Row 0: (0,0) Sovereign Great-Helm Face, (1,0) Blackened Royal Steel, (2,0) Gilded Royal Plate, (3,0) Chased Antique Gold
    fill_steel(im, 0, 0, (46, 50, 60), 2301, gold_trim=True, rivets=False)
    d = ImageDraw.Draw(im)
    d.rectangle([4, 11, 27, 17], fill=(14, 14, 18, 255))
    d.rectangle([7, 13, 12, 15], fill=(246, 184, 54, 255))
    d.rectangle([19, 13, 24, 15], fill=(246, 184, 54, 255))
    d.rectangle([14, 7, 17, 28], fill=(214, 176, 58, 255))
    d.rectangle([5, 19, 26, 20], fill=(214, 176, 58, 255))
    for gy in (22, 25):
        d.rectangle([7, gy, 12, gy + 1], fill=(18, 20, 24, 255))
        d.rectangle([19, gy, 24, gy + 1], fill=(18, 20, 24, 255))
    fill_steel(im, 1, 0, (48, 52, 62), 2302, gold_trim=False, rivets=True)
    fill_steel(im, 2, 0, (54, 58, 70), 2303, gold_trim=True, rivets=True)
    fill_gold(im, 3, 0, 2304, dark=False)
    # Row 1: (0,1) Royal Crimson Solar Brocade, (1,1) Gilded Chainmail, (2,1) Honed Mirror Greatsword Steel, (3,1) Solar Heart Relic Core
    fill_royal_brocade(im, 0, 1, 2305, solar=True)
    fill_chain(im, 1, 1, (112, 108, 96), 2306)
    fill_steel(im, 2, 1, (164, 172, 184), 2307, gold_trim=False, rivets=False)
    fill_solar_heart(im, 3, 1, 2308)
    # Row 2: (0,2) Dark Burnished Bronze, (1,2) Crimson Plume/Velvet, (2,2) Dark Wrapped Leather Grip, (3,2) Ivory/Silver Trim
    fill_gold(im, 0, 2, 2309, dark=True)
    fill_leather(im, 1, 2, (128, 22, 28), 2310)
    fill_leather(im, 2, 2, (48, 30, 20), 2311)
    fill_steel(im, 3, 2, (196, 200, 208), 2312, gold_trim=False, rivets=False)

    out = TEX_DIR / "valthera_fallen_guardian_128.png"
    im.save(out)
    print(f"GENERATED_V6_GUARDIAN_TEX {out.name} bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()
