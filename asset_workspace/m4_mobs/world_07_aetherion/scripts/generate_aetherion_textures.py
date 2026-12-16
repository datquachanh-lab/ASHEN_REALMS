"""
ASHEN REALMS: THE ETERNAL TOWER - World 07 (AETHERION — Divine Astral Fantasy)
V16 CLEAN STYLIZED CELESTIAL TEXTURE GENERATOR (23 bespoke 128x128 atlases):
  - Pure alabaster / ivory marble with soft cel-shaded value gradients & subtle gold veining
  - Brushed celestial white-gold & antique solar gold filigree
  - Radiant translucent astral crystal (sapphire starlight / solar gold / fallen eclipse violet)
  - Smooth layered seraphic wing feathers with luminous edge gradients
  - Deep cosmic nebula-blue starfield cloth for capes & astral entities
  - Crisp divine / seraphic visor & celestial guardian faces (zero grainy noise!)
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


def _draw_ivory_marble(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int], vein: tuple[int, int, int]) -> None:
    """Clean alabaster/ivory marble with subtle smooth gold-vein marbling."""
    hi = _tint(base, 1.12)
    for y in range(32):
        vg = 1.06 - (y / 31.0) * 0.14
        for x in range(32):
            col = _tint(base, vg)
            v = abs(math.sin((x * 0.18 + y * 0.14) + math.sin(y * 0.22) * 0.9))
            if v < 0.08:
                col = _mix(col, vein, 0.42)
            elif v > 0.92:
                col = _mix(col, hi, 0.35)
            if y in (0, 1):
                col = _mix(col, hi, 0.25)
            elif y in (30, 31):
                col = _mix(col, dark, 0.22)
            img.putpixel((ox + x, oy + y), col)


def _draw_white_gold(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], dark: tuple[int, int, int]) -> None:
    """Brushed celestial white-gold / champagne metallic sheen."""
    hi = _mix(base, (255, 255, 248), 0.55)
    for y in range(32):
        for x in range(32):
            s = math.sin((x + y) * 0.15)
            if s > 0.45:
                col = _mix(base, hi, (s - 0.45) * 1.4)
            elif s < -0.45:
                col = _mix(base, dark, (-s - 0.45) * 0.85)
            else:
                col = base
            if y in (2, 29):
                col = _mix(col, dark, 0.32)
            img.putpixel((ox + x, oy + y), col)


def _draw_seraph_feathers(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], tip: tuple[int, int, int], dark: tuple[int, int, int]) -> None:
    """Smooth luminous seraphic feathers with glowing tips and clean central shaft."""
    for y in range(32):
        t = y / 31.0
        for x in range(32):
            dist_c = abs(x - 15.5) / 15.5
            col = _mix(base, tip, t * 0.72)
            if abs(x - 15.5) < 1.2:
                col = _mix(col, (255, 255, 250), 0.48)
            elif (x + y // 2) % 8 == 0:
                col = _mix(col, dark, 0.18)
            elif dist_c > 0.86:
                col = _mix(col, tip, 0.45)
            img.putpixel((ox + x, oy + y), col)


def _draw_astral_crystal(img: Image.Image, ox: int, oy: int, core: tuple[int, int, int], mid: tuple[int, int, int], dark: tuple[int, int, int]) -> None:
    """Radiant faceted starlight crystal."""
    for y in range(32):
        for x in range(32):
            u = (x - 15.5) / 15.5
            v = (y - 15.5) / 15.5
            d = abs(u) * 0.7 + abs(v) * 0.7
            if d < 0.40:
                col = _mix(core, (255, 255, 255), 0.60 - d)
            elif d < 0.80:
                col = _mix(mid, core, 0.68 if (u + v) < 0 else 0.28)
            else:
                col = _mix(dark, mid, 0.45)
            if abs(u - v) < 0.08 and d < 0.75:
                col = _mix(col, (255, 255, 255), 0.50)
            img.putpixel((ox + x, oy + y), col)


def _draw_nebula_cloth(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], star: tuple[int, int, int], gold: tuple[int, int, int]) -> None:
    """Deep astral twilight cloth dusted with crisp celestial stars and golden hem."""
    for y in range(32):
        t = y / 31.0
        for x in range(32):
            swirl = 0.10 * math.sin(x * 0.24 + y * 0.16)
            col = _tint(base, 0.96 + swirl + t * 0.14)
            if y in (27, 28):
                col = gold
            elif ((x * 13 + y * 29) % 79) == 0:
                col = _mix(star, (255, 255, 255), 0.65)
            img.putpixel((ox + x, oy + y), col)


def _draw_celestial_face(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], eye: tuple[int, int, int], dark: tuple[int, int, int], gold: tuple[int, int, int]) -> None:
    """Noble serene celestial mask / visor with radiant glowing starlight eyes."""
    _draw_ivory_marble(img, ox, oy, base, dark, gold)
    # Golden celestial brow tiara line
    for x in range(4, 28):
        img.putpixel((ox + x, oy + 7), gold)
        img.putpixel((ox + x, oy + 8), _mix(gold, (255, 255, 245), 0.35))
    # Radiant luminous eyes (clean almond/starlight glow)
    for sx0, sx1 in ((5, 12), (20, 27)):
        cx = (sx0 + sx1) // 2
        for y in range(12, 17):
            for x in range(sx0, sx1):
                if abs(y - 14) <= 1:
                    col = _mix(eye, (255, 255, 255), 0.70 if abs(x - cx) <= 1 else 0.25)
                    img.putpixel((ox + x, oy + y), col)
                else:
                    img.putpixel((ox + x, oy + y), _mix(base, dark, 0.35))
    # Subtle golden nose-bridge sigil
    for y in range(10, 22):
        img.putpixel((ox + 15, oy + y), gold)
        img.putpixel((ox + 16, oy + y), gold)


def build_aetherion_atlas(pal: dict) -> Path:
    img = Image.new("RGB", (128, 128), pal["dk"])
    kind = pal.get("kind", "marble")

    # Row 0: p1 (ivory marble / celestial armor / nebula), p2 (secondary astral cloth/armor), dk (deep astral navy/void), broc (seraphic feathers!)
    if kind == "nebula":
        _draw_nebula_cloth(img, 0, 0, pal["p1"], pal["cry"], pal["gld"])
    elif kind == "crystal":
        _draw_astral_crystal(img, 0, 0, pal["p1"], pal["p2"], pal["dk"])
    else:
        _draw_ivory_marble(img, 0, 0, pal["p1"], pal["dk"], pal["gld"])

    _draw_nebula_cloth(img, 32, 0, pal["p2"], pal["cry"], pal["gld"])
    _draw_nebula_cloth(img, 64, 0, pal["dk"], pal["cry"], pal["gld"])
    _draw_seraph_feathers(img, 96, 0, pal["broc"], pal["cry"], pal["dk"])

    # Row 1: gld (celestial white-gold), met (silver-platinum), cry (starlight crystal), face (celestial mask)
    _draw_white_gold(img, 0, 32, pal["gld"], pal["dk"])
    _draw_white_gold(img, 32, 32, pal["met"], pal["dk"])
    _draw_astral_crystal(img, 64, 32, pal["cry"], pal["cap"], pal["dk"])
    _draw_celestial_face(img, 96, 32, pal["face"], pal["eye"], pal["dk"], pal["gld"])

    # Row 2: cap (secondary radiant energy), ant (ivory/pearlescent horn), lth (astral silk), hoof (platinum-obsidian)
    _draw_astral_crystal(img, 0, 64, pal["cap"], pal["p2"], pal["dk"])
    _draw_ivory_marble(img, 32, 64, pal["ant"], pal["dk"], pal["gld"])
    _draw_seraph_feathers(img, 64, 64, pal["lth"], pal["gld"], pal["dk"])
    _draw_white_gold(img, 96, 64, pal["dk"], (12, 16, 32))

    # Row 3: extra clean tiles
    _draw_ivory_marble(img, 0, 96, pal["p1"], pal["dk"], pal["gld"])
    _draw_astral_crystal(img, 32, 96, pal["cry"], pal["gld"], pal["dk"])
    _draw_white_gold(img, 64, 96, pal["gld"], pal["dk"])
    _draw_seraph_feathers(img, 96, 96, pal["broc"], pal["gld"], pal["dk"])

    out = TEX_DIR / f"{pal['id']}_128.png"
    img.save(out)
    return out


PALETTES: list[dict] = [
    # 12 Normal Mobs (#01-#12)
    {"id": "aetherion_starlight_cherub", "kind": "marble", "p1": (238, 234, 224), "p2": (72, 118, 198), "dk": (34, 48, 88), "broc": (244, 244, 250), "gld": (242, 212, 128), "met": (212, 222, 238), "cry": (138, 232, 255), "cap": (255, 228, 128), "face": (244, 240, 232), "eye": (132, 242, 255), "ant": (246, 242, 228), "lth": (222, 228, 242)},
    {"id": "aetherion_astral_stag", "kind": "crystal", "p1": (136, 218, 252), "p2": (52, 88, 168), "dk": (24, 38, 82), "broc": (218, 242, 255), "gld": (248, 218, 124), "met": (198, 218, 242), "cry": (162, 246, 255), "cap": (255, 232, 126), "face": (212, 236, 252), "eye": (255, 246, 164), "ant": (248, 222, 134), "lth": (92, 146, 218)},
    {"id": "aetherion_eclipse_ophanim", "kind": "marble", "p1": (242, 228, 186), "p2": (54, 72, 138), "dk": (26, 32, 68), "broc": (248, 244, 232), "gld": (250, 216, 108), "met": (224, 228, 240), "cry": (255, 234, 112), "cap": (128, 228, 255), "face": (246, 238, 214), "eye": (126, 244, 255), "ant": (248, 240, 218), "lth": (232, 214, 168)},
    {"id": "aetherion_celestial_owl", "kind": "marble", "p1": (236, 238, 246), "p2": (64, 96, 174), "dk": (28, 40, 82), "broc": (244, 246, 252), "gld": (244, 212, 118), "met": (204, 216, 236), "cry": (146, 234, 255), "cap": (255, 226, 122), "face": (242, 244, 250), "eye": (255, 232, 108), "ant": (244, 238, 220), "lth": (182, 206, 238)},
    {"id": "aetherion_ivory_sentinel", "kind": "marble", "p1": (240, 236, 226), "p2": (58, 92, 168), "dk": (30, 42, 78), "broc": (246, 244, 238), "gld": (244, 208, 112), "met": (214, 220, 234), "cry": (132, 228, 255), "cap": (255, 224, 116), "face": (244, 240, 232), "eye": (142, 242, 255), "ant": (246, 242, 230), "lth": (218, 224, 238)},
    {"id": "aetherion_nebula_manta", "kind": "nebula", "p1": (48, 78, 162), "p2": (108, 74, 186), "dk": (20, 28, 68), "broc": (138, 212, 252), "gld": (246, 216, 124), "met": (196, 216, 244), "cry": (152, 244, 255), "cap": (208, 148, 255), "face": (68, 102, 188), "eye": (255, 242, 152), "ant": (236, 242, 252), "lth": (84, 128, 212)},
    {"id": "aetherion_prism_harp", "kind": "marble", "p1": (242, 236, 218), "p2": (86, 126, 204), "dk": (32, 46, 88), "broc": (248, 246, 240), "gld": (248, 216, 116), "met": (218, 226, 242), "cry": (158, 242, 255), "cap": (255, 234, 142), "face": (246, 242, 230), "eye": (148, 246, 255), "ant": (248, 244, 232), "lth": (228, 232, 244)},
    {"id": "aetherion_lunar_moth", "kind": "crystal", "p1": (216, 238, 252), "p2": (96, 128, 212), "dk": (28, 42, 86), "broc": (238, 248, 255), "gld": (248, 220, 128), "met": (212, 228, 246), "cry": (164, 246, 255), "cap": (255, 234, 138), "face": (232, 242, 252), "eye": (255, 244, 154), "ant": (246, 244, 234), "lth": (184, 218, 246)},
    {"id": "aetherion_marble_lion", "kind": "marble", "p1": (240, 236, 226), "p2": (214, 182, 104), "dk": (44, 48, 72), "broc": (248, 246, 240), "gld": (246, 210, 108), "met": (218, 222, 234), "cry": (255, 232, 118), "cap": (142, 232, 255), "face": (244, 240, 230), "eye": (138, 242, 255), "ant": (248, 242, 224), "lth": (236, 224, 196)},
    {"id": "aetherion_astrolabe_wisp", "kind": "marble", "p1": (236, 224, 188), "p2": (58, 94, 178), "dk": (22, 34, 72), "broc": (244, 242, 236), "gld": (248, 214, 112), "met": (214, 224, 242), "cry": (136, 240, 255), "cap": (255, 228, 122), "face": (240, 234, 214), "eye": (148, 248, 255), "ant": (248, 242, 226), "lth": (216, 226, 242)},
    {"id": "aetherion_fallen_acolyte", "kind": "nebula", "p1": (68, 52, 118), "p2": (214, 208, 222), "dk": (24, 18, 46), "broc": (152, 108, 218), "gld": (228, 196, 122), "met": (176, 172, 198), "cry": (198, 128, 255), "cap": (255, 196, 108), "face": (222, 218, 230), "eye": (214, 138, 255), "ant": (232, 226, 238), "lth": (118, 86, 174)},
    {"id": "aetherion_solar_phoenix", "kind": "marble", "p1": (248, 236, 196), "p2": (244, 168, 68), "dk": (68, 42, 34), "broc": (255, 224, 118), "gld": (252, 212, 92), "met": (242, 234, 212), "cry": (255, 238, 128), "cap": (255, 148, 62), "face": (252, 242, 214), "eye": (132, 246, 255), "ant": (252, 244, 224), "lth": (248, 204, 108)},

    # 6 Elite Mobs (#13-#18)
    {"id": "aetherion_valkyrie_justicar", "kind": "marble", "p1": (242, 238, 230), "p2": (56, 98, 184), "dk": (28, 44, 86), "broc": (248, 248, 254), "gld": (248, 214, 116), "met": (218, 226, 242), "cry": (142, 236, 255), "cap": (255, 228, 118), "face": (246, 242, 236), "eye": (146, 246, 255), "ant": (248, 244, 234), "lth": (224, 232, 246)},
    {"id": "aetherion_fallen_seraph", "kind": "nebula", "p1": (54, 42, 98), "p2": (232, 226, 234), "dk": (20, 14, 42), "broc": (168, 116, 236), "gld": (236, 202, 122), "met": (188, 184, 212), "cry": (208, 134, 255), "cap": (255, 212, 118), "face": (234, 228, 238), "eye": (222, 146, 255), "ant": (238, 234, 244), "lth": (118, 82, 182)},
    {"id": "aetherion_astral_pegasus", "kind": "marble", "p1": (242, 244, 250), "p2": (68, 118, 204), "dk": (26, 44, 92), "broc": (248, 250, 255), "gld": (248, 218, 124), "met": (214, 228, 246), "cry": (148, 242, 255), "cap": (255, 234, 132), "face": (246, 248, 252), "eye": (142, 244, 255), "ant": (248, 234, 168), "lth": (196, 224, 250)},
    {"id": "aetherion_zodiac_arbiter", "kind": "marble", "p1": (238, 232, 218), "p2": (62, 82, 162), "dk": (24, 34, 74), "broc": (246, 244, 238), "gld": (250, 216, 112), "met": (218, 224, 238), "cry": (144, 238, 255), "cap": (255, 226, 118), "face": (244, 240, 228), "eye": (255, 242, 142), "ant": (248, 242, 228), "lth": (222, 226, 240)},
    {"id": "aetherion_radiant_paladin", "kind": "marble", "p1": (244, 240, 230), "p2": (212, 168, 72), "dk": (38, 44, 74), "broc": (250, 246, 234), "gld": (252, 214, 102), "met": (226, 230, 240), "cry": (255, 234, 122), "cap": (138, 234, 255), "face": (248, 244, 234), "eye": (148, 248, 255), "ant": (250, 246, 232), "lth": (238, 228, 202)},
    {"id": "aetherion_star_leviathan", "kind": "nebula", "p1": (42, 86, 174), "p2": (118, 178, 236), "dk": (18, 30, 74), "broc": (162, 228, 255), "gld": (248, 218, 122), "met": (206, 224, 246), "cry": (162, 246, 255), "cap": (255, 234, 134), "face": (58, 106, 194), "eye": (255, 246, 152), "ant": (242, 246, 252), "lth": (92, 148, 224)},

    # 4 Mini Bosses (#19-#22)
    {"id": "aetherion_solaris_phoenix", "kind": "marble", "p1": (250, 238, 200), "p2": (244, 156, 56), "dk": (72, 38, 32), "broc": (255, 228, 118), "gld": (255, 214, 88), "met": (246, 238, 216), "cry": (255, 242, 132), "cap": (255, 136, 52), "face": (252, 244, 218), "eye": (138, 248, 255), "ant": (254, 246, 228), "lth": (250, 198, 96)},
    {"id": "aetherion_fallen_archangel", "kind": "nebula", "p1": (48, 36, 94), "p2": (238, 232, 242), "dk": (18, 12, 38), "broc": (176, 118, 246), "gld": (242, 206, 118), "met": (196, 192, 222), "cry": (214, 138, 255), "cap": (255, 218, 116), "face": (240, 236, 244), "eye": (228, 148, 255), "ant": (244, 240, 248), "lth": (124, 84, 192)},
    {"id": "aetherion_cosmic_orrery", "kind": "marble", "p1": (240, 234, 214), "p2": (46, 78, 168), "dk": (20, 30, 70), "broc": (248, 246, 238), "gld": (252, 218, 108), "met": (220, 228, 244), "cry": (146, 244, 255), "cap": (255, 232, 122), "face": (246, 242, 228), "eye": (152, 248, 255), "ant": (248, 244, 230), "lth": (224, 232, 246)},
    {"id": "aetherion_astral_sphinx", "kind": "marble", "p1": (244, 240, 228), "p2": (64, 104, 188), "dk": (30, 42, 82), "broc": (250, 248, 244), "gld": (250, 216, 108), "met": (222, 228, 242), "cry": (144, 240, 255), "cap": (255, 228, 116), "face": (248, 244, 234), "eye": (148, 246, 255), "ant": (250, 246, 234), "lth": (236, 228, 206)},

    # 1 World Guardian (#23) — AETHERION, THE CELESTIAL SOVEREIGN!
    {"id": "aetherion_celestial_sentinel", "kind": "marble", "p1": (246, 244, 238), "p2": (48, 86, 178), "dk": (22, 34, 78), "broc": (252, 252, 255), "gld": (254, 222, 112), "met": (226, 234, 248), "cry": (152, 246, 255), "cap": (255, 236, 128), "face": (250, 248, 242), "eye": (158, 250, 255), "ant": (252, 248, 236), "lth": (236, 240, 252)},
]


def main() -> None:
    for i, pal in enumerate(PALETTES):
        out = build_aetherion_atlas(pal)
        print(f"AETHERION TEX OK [{i+1:02d}/23]: {out.name}")


if __name__ == "__main__":
    main()
