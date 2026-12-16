"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) V2 Ornate Pixel-Art Textures (128x128)
Upgrades all 23 World 02 textures with rich High-Elf & Ancient Nature ornamentation:
  - Elven moon-silver & antique gold scroll filigree, corner runes, beveled rivets
  - Intricate Sylvan World-Tree / Diamond-Leaf tapestry brocade
  - Deep-furrowed Elderwood bark laced with glowing jade spirit-sap veins & moss
  - Dappled forest fur, layered plumage/wing eyespots, bioluminescent spotted mushroom caps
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


def _j(rgb: tuple[int, int, int], rng: random.Random, amt: int = 9) -> tuple[int, int, int, int]:
    d = rng.randint(-amt, amt)
    return (_c(rgb[0] + d), _c(rgb[1] + d), _c(rgb[2] + d), 255)


def fill_ornate_bark(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], sap: tuple[int, int, int], seed: int, moss_top: bool = True) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for x in range(T):
        ridge = 18 if x % 6 == 0 else (-16 if x % 6 == 3 else (6 if x % 6 == 1 else -4))
        for y in range(T):
            wave = 6 if ((x + y // 4) % 5 == 0) else 0
            d = rng.randint(-7, 7) + ridge + wave
            px[x0 + x, y0 + y] = (_c(base[0] + d), _c(base[1] + d), _c(base[2] + d), 255)
    # Glowing carved sylvan spirit-sap veins winding vertically through the bark
    vx = 8 + (seed % 7)
    for y in range(T):
        if y % 5 == 0:
            vx = max(4, min(T - 5, vx + rng.choice((-1, 0, 1))))
        px[x0 + vx, y0 + y] = (*sap, 255)
        px[x0 + vx - 1, y0 + y] = (_c(base[0] - 28), _c(base[1] - 24), _c(base[2] - 20), 255)
        px[x0 + (T - 1 - vx), y0 + y] = (_c(sap[0] * 0.75), _c(sap[1] * 0.85), _c(sap[2] * 0.8), 255)
    if moss_top:
        for y in range(T):
            for x in range(T):
                if (y < 7 and rng.random() < 0.82) or (y < 14 and (x % 4 < 2) and rng.random() < 0.42):
                    px[x0 + x, y0 + y] = _j((56, 138, 66), rng, 14)


def fill_ornate_leaves(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], accent: tuple[int, int, int], seed: int, spots: bool = False) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    # Layered overlapping leaf-scales with crisp veins
    for y in range(T):
        for x in range(T):
            lx = (x + (4 if (y // 6) % 2 else 0)) % 8
            ly = y % 6
            edge = (ly == 5) or (lx in (0, 7) and ly > 2)
            vein = (lx == 4 and ly < 4)
            if edge:
                c = (_c(base[0] - 26), _c(base[1] - 24), _c(base[2] - 20), 255)
            elif vein:
                c = (_c(base[0] + 28), _c(base[1] + 34), _c(base[2] + 22), 255)
            else:
                c = _j(base, rng, 10)
            px[x0 + x, y0 + y] = c
    if spots:
        # Glowing forest spore spots / blossom clusters / moth wing eyespots
        for sx, sy in ((8, 8), (22, 10), (15, 22), (6, 24), (25, 23)):
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    d2 = dx * dx + dy * dy
                    if d2 <= 1:
                        px[x0 + _c(min(T - 1, sx + dx)), y0 + _c(min(T - 1, sy + dy))] = (242, 252, 234, 255)
                    elif d2 <= 4:
                        px[x0 + _c(min(T - 1, sx + dx)), y0 + _c(min(T - 1, sy + dy))] = (*accent, 255)


def fill_ornate_fur(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], accent: tuple[int, int, int], seed: int, dappled: bool = True) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            tuft = 14 if ((x * 2 + y // 3) % 6 == 0) else (-14 if (x * 3 + y // 2) % 7 == 0 else 0)
            d = rng.randint(-7, 7) + tuft
            px[x0 + x, y0 + y] = (_c(base[0] + d), _c(base[1] + d), _c(base[2] + d), 255)
    if dappled:
        # Subtle natural fawn/sylvan dappled fur markings & braided moss highlights
        for _ in range(9):
            sx, sy = rng.randint(3, T - 4), rng.randint(3, T - 4)
            for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0)):
                px[x0 + sx + dx, y0 + sy + dy] = _j(accent, rng, 10)


def fill_ornate_crystal(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], trim: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            dx, dy = abs(x - 15.5) / 15.5, abs(y - 15.5) / 15.5
            facet = 18 if (abs(x - y) < 3 or abs((T - 1 - x) - y) < 3) else 0
            glow = max(0.0, 1.0 - (dx * dx + dy * dy) * 0.8)
            r = _c(base[0] * 0.45 + glow * (255 - base[0] * 0.45) * 0.78 + facet + rng.randint(-5, 5))
            g = _c(base[1] * 0.45 + glow * (255 - base[1] * 0.45) * 0.88 + facet + rng.randint(-5, 5))
            b = _c(base[2] * 0.45 + glow * (255 - base[2] * 0.45) * 0.88 + facet + rng.randint(-5, 5))
            px[x0 + x, y0 + y] = (r, g, b, 255)
    # Carved filigree frame around crystal
    for i in range(T):
        for b in (0, 1, T - 2, T - 1):
            px[x0 + i, y0 + b] = (*trim, 255)
            px[x0 + b, y0 + i] = (*trim, 255)
    for cx, cy in ((3, 3), (T - 4, 3), (3, T - 4), (T - 4, T - 4)):
        px[x0 + cx, y0 + cy] = (248, 252, 236, 255)


def fill_elven_filigree_metal(im: Image.Image, tx: int, ty: int, base: tuple[int, int, int], trim: tuple[int, int, int], gem: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    for y in range(T):
        for x in range(T):
            sheen = 18 if (x + y) % 10 < 2 else (-8 if (x + y) % 10 > 7 else 0)
            d = rng.randint(-6, 6) + sheen
            px[x0 + x, y0 + y] = (_c(base[0] + d), _c(base[1] + d), _c(base[2] + d), 255)
    # Double-beveled gilded border
    for i in range(T):
        for b in (0, 1, T - 2, T - 1):
            px[x0 + i, y0 + b] = _j(trim, rng, 8)
            px[x0 + b, y0 + i] = _j(trim, rng, 8)
        px[x0 + i, y0 + 2] = (_c(base[0] - 32), _c(base[1] - 30), _c(base[2] - 26), 255)
        px[x0 + i, y0 + T - 3] = (_c(base[0] - 32), _c(base[1] - 30), _c(base[2] - 26), 255)
    # Engraved High-Elf leaf-scroll arabesque & central inlaid jade rune!
    for i in range(5, T - 5):
        if i % 2 == 0:
            px[x0 + i, y0 + 5] = (*trim, 255)
            px[x0 + i, y0 + T - 6] = (*trim, 255)
            px[x0 + 5, y0 + i] = (*trim, 255)
            px[x0 + T - 6, y0 + i] = (*trim, 255)
    # Corner floral filigree curls + central diamond rune
    for cx, cy in ((7, 7), (24, 7), (7, 24), (24, 24)):
        for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
            px[x0 + cx + dx, y0 + cy + dy] = (*trim, 255)
    for y in range(11, 21):
        for x in range(11, 21):
            dist = abs(x - 15.5) + abs(y - 15.5)
            if 4.0 <= dist <= 5.5:
                px[x0 + x, y0 + y] = (*trim, 255)
            elif dist < 3.0:
                px[x0 + x, y0 + y] = (*gem, 255)


def fill_sylvan_tapestry(im: Image.Image, tx: int, ty: int, cloth: tuple[int, int, int], trim: tuple[int, int, int], gem: tuple[int, int, int], seed: int) -> None:
    rng = random.Random(seed)
    px = im.load()
    x0, y0 = tx * T, ty * T
    # Woven damask diamond pattern
    for y in range(T):
        for x in range(T):
            damask = 14 if ((x + y) % 8 == 0 or (x - y) % 8 == 0) else 0
            px[x0 + x, y0 + y] = _j((_c(cloth[0] + damask), _c(cloth[1] + damask), _c(cloth[2] + damask)), rng, 6)
    # Ornate Celtic gold border
    for i in range(T):
        for b in (0, 1, 2, T - 3, T - 2, T - 1):
            px[x0 + i, y0 + b] = _j(trim, rng, 8)
            px[x0 + b, y0 + i] = _j(trim, rng, 8)
        if i % 4 == 0:
            px[x0 + i, y0 + 1] = (_c(cloth[0] - 10), _c(cloth[1] - 10), _c(cloth[2] - 10), 255)
            px[x0 + 1, y0 + i] = (_c(cloth[0] - 10), _c(cloth[1] - 10), _c(cloth[2] - 10), 255)
    # Central Sylvan World-Tree / Star-Leaf Crest!
    cx, cy = 15, 15
    for y in range(5, 27):
        for x in range(5, 27):
            dist = abs(x - cx) + abs(y - cy)
            if dist in (8, 9) or (abs(x - cx) <= 1 and abs(y - cy) <= 10) or (abs(y - cy) <= 1 and abs(x - cx) <= 9):
                px[x0 + x, y0 + y] = (*trim, 255)
            elif dist <= 3:
                px[x0 + x, y0 + y] = (*gem, 255)


def draw_ornate_face(im: Image.Image, bg: tuple[int, int, int], eye: tuple[int, int, int], trim: tuple[int, int, int], seed: int, helm: bool = False) -> None:
    if helm:
        fill_elven_filigree_metal(im, 0, 0, bg, trim, eye, seed)
        d = ImageDraw.Draw(im)
        d.rectangle([4, 11, 27, 17], fill=(14, 22, 20, 255))
        d.rectangle([7, 13, 12, 15], fill=(*eye, 255))
        d.rectangle([19, 13, 24, 15], fill=(*eye, 255))
        d.rectangle([14, 6, 17, 27], fill=(*trim, 255))
        d.rectangle([6, 19, 25, 20], fill=(*trim, 255))
    else:
        fill_ornate_fur(im, 0, 0, bg, trim, seed, dappled=False)
        d = ImageDraw.Draw(im)
        # Carved sylvan forehead rune + glowing forest eyes
        d.rectangle([15, 4, 16, 10], fill=(*eye, 255))
        d.rectangle([13, 6, 18, 7], fill=(*trim, 255))
        d.rectangle([5, 12, 11, 17], fill=(14, 20, 16, 255))
        d.rectangle([6, 13, 10, 16], fill=(*eye, 255))
        d.rectangle([20, 12, 26, 17], fill=(14, 20, 16, 255))
        d.rectangle([21, 13, 25, 16], fill=(*eye, 255))


from generate_sylvaris_all_23_textures import PALETTES  # noqa: E402


def build_ornate_atlas(spec: dict, idx: int) -> Path:
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    s = 4000 + idx * 37
    draw_ornate_face(im, spec["face"], spec["eye"], spec["gld"], s + 1, helm=spec["helm"])
    is_wood = any(k in spec["id"] for k in ("bark", "treant", "colossus", "warden", "mycelium", "beetle"))
    if is_wood:
        fill_ornate_bark(im, 1, 0, spec["p1"], spec["cry"], s + 2, moss_top=True)
    elif spec["helm"]:
        fill_elven_filigree_metal(im, 1, 0, spec["p1"], spec["gld"], spec["cry"], s + 2)
    else:
        fill_ornate_fur(im, 1, 0, spec["p1"], spec["ant"], s + 2, dappled=True)
    fill_ornate_leaves(im, 2, 0, spec["p2"], spec["cap"], s + 3, spots=("moth" in spec["id"] or "bloom" in spec["id"] or "warden" in spec["id"]))
    fill_ornate_bark(im, 3, 0, spec["dk"], spec["gld"], s + 4, moss_top=False)

    fill_ornate_crystal(im, 0, 1, spec["cry"], spec["gld"], s + 5)
    fill_elven_filigree_metal(im, 1, 1, spec["met"], spec["gld"], spec["cry"], s + 6)
    fill_sylvan_tapestry(im, 2, 1, spec["broc"], spec["gld"], spec["cry"], s + 7)
    fill_elven_filigree_metal(im, 3, 1, spec["gld"], (148, 114, 34), spec["cry"], s + 8)

    fill_ornate_fur(im, 0, 2, spec["ant"], spec["gld"], s + 9, dappled=False)
    fill_ornate_bark(im, 1, 2, (74, 52, 34), spec["gld"], s + 10, moss_top=False)
    fill_ornate_leaves(im, 2, 2, spec["cap"], spec["cry"], s + 11, spots=True)
    fill_ornate_bark(im, 3, 2, spec["dk"], spec["p2"], s + 12, moss_top=False)

    out = TEX_DIR / f"{spec['id']}_128.png"
    im.save(out)
    return out


def main() -> None:
    for i, sp in enumerate(PALETTES):
        p = build_ornate_atlas(sp, i)
        print(f"SYLVARIS_ORNATE_TEX {i+1:02d}/23 {p.name} bytes={p.stat().st_size}")


if __name__ == "__main__":
    main()
