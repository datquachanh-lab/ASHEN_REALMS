"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
V12 CLEAN STYLIZED PIXEL-ART TEXTURE GENERATOR (23 bespoke 128x128 atlases):
  - ZERO noisy 6x6 checkerboard clutter!
  - Clean high-contrast hand-painted cel-shaded dragon scales with smooth vertical value gradients
  - Sleek dark volcanic basalt/obsidian with crisp luminous magma/elemental seams
  - Translucent-look faceted gemstone crystals with clean specular highlights
  - Smooth brushed royal draconic gold & ivory-horn gradients
  - Crisp, readable dragon eyes & snout textures
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
TEX_DIR = MOB_ROOT / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)


def _c(v: float) -> int:
    return max(0, min(255, int(round(v))))


def _tint(rgb: tuple[int, int, int], f: float) -> tuple[int, int, int]:
    return (_c(rgb[0] * f), _c(rgb[1] * f), _c(rgb[2] * f))


def _mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (_c(a[0] * (1 - t) + b[0] * t), _c(a[1] * (1 - t) + b[1] * t), _c(a[2] * (1 - t) + b[2] * t))


def _draw_clean_scales(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], hi: tuple[int, int, int]) -> None:
    """Large, clean overlapping stylized dragon scales (16x16 scale rhythm, smooth gradient, zero grainy noise)."""
    for y in range(32):
        # Soft top-to-bottom lighting gradient
        vg = 1.12 - (y / 31.0) * 0.24
        row = y // 8
        ly = y % 8
        x_off = 5 if (row % 2 == 1) else 0
        for x in range(32):
            lx = (x + x_off) % 10
            dx = abs(lx - 4.5) / 4.5
            dy = ly / 7.0
            # Clean rounded-diamond scale contour
            d = dx * 0.72 + dy * 0.82
            col = _tint(base, vg)
            if d > 1.16:
                col = _mix(col, dark, 0.58)
            elif d > 1.02:
                col = _mix(col, dark, 0.26)
            elif dy < 0.28 and dx < 0.55:
                col = _mix(col, hi, 0.34)
            img.putpixel((ox + x, oy + y), col)


def _draw_belly_scutes(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], hi: tuple[int, int, int]) -> None:
    """Clean horizontal layered dragon belly armor plates (scutes)."""
    for y in range(32):
        ly = y % 6
        for x in range(32):
            edge = abs(x - 15.5) / 15.5
            col = _tint(base, 1.08 - edge * 0.22)
            if ly == 5:
                col = _mix(col, dark, 0.62)
            elif ly == 0:
                col = _mix(col, hi, 0.36)
            img.putpixel((ox + x, oy + y), col)


def _draw_sleek_obsidian(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], glow: tuple[int, int, int], hi: tuple[int, int, int]) -> None:
    """Smooth dark volcanic obsidian with 2 clean glowing magma/elemental veins (no muddy noise)."""
    for y in range(32):
        vg = 1.14 - (y / 31.0) * 0.28
        for x in range(32):
            col = _tint(base, vg)
            # Clean diagonal beveled facet sheen
            if (x + y) in (10, 11, 24, 25):
                col = _mix(col, hi, 0.22)
            # Crisp thin glowing lava/elemental vein
            v1 = abs((x * 0.65 - y) + 6.0 * math.sin(y * 0.22))
            if v1 < 0.85:
                col = _mix(glow, (255, 250, 225), 0.35)
            elif v1 < 1.9:
                col = _mix(col, glow, 0.45)
            img.putpixel((ox + x, oy + y), col)


def _draw_clean_wing(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], glow: tuple[int, int, int]) -> None:
    """Smooth leathery dragon wing membrane with warm backlit gradient and subtle glowing edge."""
    for y in range(32):
        t = y / 31.0
        for x in range(32):
            # Subtle radiating rib sheen
            rib = 0.08 * math.sin(x * 0.38)
            col = _mix(_tint(base, 1.10 + rib), _mix(base, glow, 0.42), t * 0.72)
            if y < 3:
                col = _mix(col, dark, 0.48)
            elif y > 28:
                col = _mix(col, glow, 0.55)
            img.putpixel((ox + x, oy + y), col)


def _draw_clean_crystal(img: Image.Image, ox: int, oy: int, core: tuple[int, int, int], mid: tuple[int, int, int], dark: tuple[int, int, int]) -> None:
    """Crisp faceted gemstone/elemental crystal with luminous center and sharp white specular planes."""
    for y in range(32):
        for x in range(32):
            # 4 clean diagonal crystal facets
            u = (x - 15.5) / 15.5
            v = (y - 15.5) / 15.5
            d = abs(u) * 0.7 + abs(v) * 0.7
            if d < 0.38:
                col = _mix(core, (255, 255, 255), 0.52 - d)
            elif d < 0.78:
                col = _mix(mid, core, 0.65 if (u + v) < 0 else 0.25)
            else:
                col = _mix(dark, mid, 0.45)
            if abs(u - v) < 0.08 and d < 0.75:
                col = _mix(col, (255, 255, 255), 0.45)
            img.putpixel((ox + x, oy + y), col)


def _draw_clean_gold(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int]) -> None:
    """Brushed royal draconic gold with smooth metallic sheen band."""
    hi = _tint(base, 1.32)
    for y in range(32):
        for x in range(32):
            diag = math.sin((x + y) * 0.14)
            if diag > 0.55:
                col = _mix(base, hi, (diag - 0.55) * 1.4)
            elif diag < -0.45:
                col = _mix(base, dark, (-diag - 0.45) * 0.9)
            else:
                col = base
            if y in (2, 29):
                col = _mix(col, dark, 0.40)
            img.putpixel((ox + x, oy + y), col)


def _draw_clean_horn(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int]) -> None:
    """Smooth ivory/bone dragon horn darkening cleanly toward the base with subtle growth ridges."""
    hi = _tint(base, 1.18)
    for y in range(32):
        t = y / 31.0
        ridge = 0.06 if (y % 6 == 0) else (-0.05 if (y % 6 == 5) else 0.0)
        for x in range(32):
            cyl = 1.0 - abs(x - 15.5) / 22.0
            col = _mix(_tint(base, (1.06 + ridge) * cyl), dark, t * 0.45)
            if 11 <= x <= 16 and y % 6 in (1, 2):
                col = _mix(col, hi, 0.28)
            img.putpixel((ox + x, oy + y), col)


def _draw_clean_face(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], eye: tuple[int, int, int], dark: tuple[int, int, int]) -> None:
    """Clean, fierce dragon face with glowing angled slit-pupil eyes & crisp brow ridges."""
    _draw_clean_scales(img, ox, oy, base, dark, _tint(base, 1.25))
    for sx0, sx1, sdir in ((3, 12, 1), (20, 29, -1)):
        cx = (sx0 + sx1) // 2
        for y in range(9, 17):
            for x in range(sx0, sx1):
                dy = (y - 12.5) - sdir * (x - cx) * 0.32
                if abs(dy) < 2.6:
                    img.putpixel((ox + x, oy + y), _tint(dark, 0.35))
                if abs(dy) < 1.6 and (sx0 + 1 <= x <= sx1 - 2):
                    if x == cx and abs(dy) < 1.3:
                        img.putpixel((ox + x, oy + y), (18, 12, 16))
                    else:
                        img.putpixel((ox + x, oy + y), _mix(eye, (255, 255, 240), 0.55 if abs(x - cx) == 1 else 0.15))
    # Subtle dark nostrils
    for nx in (11, 12, 19, 20):
        img.putpixel((ox + nx, oy + 21), _tint(dark, 0.30))
        img.putpixel((ox + nx, oy + 22), _tint(dark, 0.40))


def build_draconis_atlas_v12(pal: dict) -> Path:
    img = Image.new("RGB", (128, 128), pal["dk"])
    hi_p1 = _tint(pal["p1"], 1.28)
    hi_p2 = _tint(pal["p2"], 1.24)
    kind = pal.get("kind", "scale")

    # Row 0: p1 (primary clean scales/crystal/obsidian), p2 (clean belly scutes), dk (sleek obsidian), broc (smooth wing membrane)
    if kind == "crystal":
        _draw_clean_crystal(img, 0, 0, pal["p1"], pal["p2"], pal["dk"])
    elif kind == "obsidian":
        _draw_sleek_obsidian(img, 0, 0, pal["p1"], pal["cry"], hi_p1)
    else:
        _draw_clean_scales(img, 0, 0, pal["p1"], pal["dk"], hi_p1)

    _draw_belly_scutes(img, 32, 0, pal["p2"], pal["dk"], hi_p2)
    _draw_sleek_obsidian(img, 64, 0, pal["dk"], pal["cry"], pal["met"])
    _draw_clean_wing(img, 96, 0, pal["broc"], pal["dk"], pal["cry"])

    # Row 1: gld (brushed gold), met (dark obsidian steel), cry (clean glowing crystal), face (clean fierce eyes)
    _draw_clean_gold(img, 0, 32, pal["gld"], pal["dk"])
    _draw_sleek_obsidian(img, 32, 32, pal["met"], pal["cap"], pal["gld"])
    _draw_clean_crystal(img, 64, 32, pal["cry"], pal["cap"], pal["dk"])
    _draw_clean_face(img, 96, 32, pal["face"], pal["eye"], pal["dk"])

    # Row 2: cap (secondary crystal energy), ant (smooth dragon horn/ivory), lth (dark scale-trim), hoof (claw obsidian)
    _draw_clean_crystal(img, 0, 64, pal["cap"], pal["broc"], pal["dk"])
    _draw_clean_horn(img, 32, 64, pal["ant"], pal["dk"])
    _draw_clean_scales(img, 64, 64, pal["lth"], pal["dk"], pal["gld"])
    _draw_clean_horn(img, 96, 64, _tint(pal["dk"], 1.15), (12, 10, 14))

    # Row 3: extra clean variants
    _draw_clean_scales(img, 0, 96, pal["p1"], pal["dk"], pal["cry"])
    _draw_clean_crystal(img, 32, 96, pal["cry"], pal["gld"], pal["dk"])
    _draw_clean_gold(img, 64, 96, pal["gld"], pal["dk"])
    _draw_sleek_obsidian(img, 96, 96, pal["dk"], pal["cap"], pal["gld"])

    out = TEX_DIR / f"{pal['id']}_128.png"
    img.save(out)
    return out


from generate_draconis_textures import PALETTES  # noqa: E402


def main() -> None:
    for i, pal in enumerate(PALETTES):
        out = build_draconis_atlas_v12(pal)
        print(f"V12 CLEAN TEX OK [{i+1:02d}/23]: {out.name}")


if __name__ == "__main__":
    main()
