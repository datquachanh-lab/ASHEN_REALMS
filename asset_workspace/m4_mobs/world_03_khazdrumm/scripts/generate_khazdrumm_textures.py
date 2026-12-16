"""
ASHEN REALMS: THE ETERNAL TOWER - World 03 (Khaz Drumm — Runic Forge Fantasy)
Generates 23 ornate 128x128 pixel-art texture atlases (8 tiles of 32x32, 4x2 grid) with:
  - Hammered riveted Blackforge iron & obsidian basalt with glowing lava veins
  - Dwarven geometric knotwork & Runic-Gold filigree trim
  - Faceted crystal-geode highlights & glowing cyan/amber rune cores
  - Interlocking brass clockwork cog motifs & molten furnace grates
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from PIL import Image

MOB_ROOT = Path(__file__).resolve().parent.parent
TEX_DIR = MOB_ROOT / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)


def _clamp(v: float) -> int:
    return max(0, min(255, int(round(v))))


def _tint(c: tuple[int, int, int], f: float) -> tuple[int, int, int]:
    return (_clamp(c[0] * f), _clamp(c[1] * f), _clamp(c[2] * f))


def _blend(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (_clamp(a[0] * (1 - t) + b[0] * t), _clamp(a[1] * (1 - t) + b[1] * t), _clamp(a[2] * (1 - t) + b[2] * t))


def _hash(seed: int, x: int, y: int) -> float:
    h = hashlib.md5(f"{seed}:{x}:{y}".encode()).digest()
    return h[0] / 255.0


def _draw_runic_plate(img: Image.Image, ox: int, oy: int, base: tuple[int, int, int], trim: tuple[int, int, int], glow: tuple[int, int, int], seed: int, style: str = "plate") -> None:
    px = img.load()
    for y in range(32):
        for x in range(32):
            n = (_hash(seed, x, y) - 0.5) * 0.16
            c = _tint(base, 1.0 + n)
            # Outer beveled Dwarven border + corner rivets
            if x in (0, 31) or y in (0, 31):
                c = _tint(base, 0.52)
            elif x in (1, 30) or y in (1, 30):
                c = _tint(trim, 0.92 if (x + y) % 2 == 0 else 1.08)
            elif (x in (3, 28) and y in (3, 28)):
                c = _tint(trim, 1.25)
            else:
                if style == "plate":
                    # Geometric Dwarven chevron & glowing magma/rune channel
                    if (x == 15 or x == 16) and 6 <= y <= 25:
                        c = _blend(base, glow, 0.72)
                    elif abs(x - 15.5) + abs(y - 15.5) in (7, 8):
                        c = trim
                    elif (y in (6, 25) and 6 <= x <= 25):
                        c = _tint(base, 0.68)
                elif style == "lava_stone":
                    # Cracked obsidian/basalt with branching molten magma veins
                    vein = ((x * 3 + y * 2) % 13 == 0 and (x + y) % 3 != 0) or ((x - y * 2) % 17 == 0)
                    if vein:
                        c = _blend(glow, (255, 236, 150), 0.35)
                    elif (x + y * 3) % 7 == 0:
                        c = _tint(base, 0.72)
                elif style == "gear":
                    # Clockwork brass filigree + concentric gear teeth
                    dx, dy = x - 15.5, y - 15.5
                    r = (dx * dx + dy * dy) ** 0.5
                    if 9.2 <= r <= 11.4 or 4.2 <= r <= 5.6:
                        c = _tint(trim, 1.12)
                    elif r < 3.6:
                        c = glow
                    elif (abs(dx) < 1.3 or abs(dy) < 1.3) and r < 11.5:
                        c = _tint(trim, 0.95)
                elif style == "crystal":
                    # Faceted glowing crystalline geode
                    dx, dy = abs(x - 15.5), abs(y - 15.5)
                    if dx + dy < 8:
                        c = _blend(glow, (255, 255, 255), 0.45)
                    elif dx + dy < 14:
                        c = _tint(glow, 0.95 if (x < 16) ^ (y < 16) else 0.78)
                    else:
                        c = _tint(glow, 0.58)
                elif style == "rune_cloth":
                    # Dwarven tapestry / forge-banner diamond rune weave
                    if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                        c = _blend(base, trim, 0.65)
                    if abs(x - 15.5) + abs(y - 15.5) <= 5:
                        c = glow if abs(x - 15.5) + abs(y - 15.5) <= 2 else trim
                elif style == "face":
                    # Forged Dwarven/Construct glowing visor & runic eyes
                    if y in (12, 13, 14, 15) and (7 <= x <= 12 or 19 <= x <= 24):
                        c = _blend(glow, (255, 255, 220), 0.55)
                    elif y in (11, 16) and (6 <= x <= 13 or 18 <= x <= 25):
                        c = _tint(base, 0.40)
                    elif y in (20, 21, 22) and 10 <= x <= 21 and x % 2 == 0:
                        c = trim
                    elif y in (5, 6) and 8 <= x <= 23:
                        c = trim
            px[ox + x, oy + y] = c


def build_khazdrumm_atlas(pal: dict, idx: int) -> Path:
    img = Image.new("RGB", (128, 128), pal["dk"])
    # 4x4 grid of 32x32 tiles matching _u() UV coordinates from World 01/02:
    # Row 0: (0,0)=p1, (32,0)=p2, (64,0)=dk, (96,0)=broc
    # Row 1: (0,32)=gld, (32,32)=met, (64,32)=cry, (96,32)=face
    # Row 2: (0,64)=cap, (32,64)=ant, (64,64)=lth, (96,64)=hoof
    # Row 3: extra ornate runic tiles
    s = idx * 31 + 7
    _draw_runic_plate(img, 0, 0, pal["p1"], pal["gld"], pal["cry"], s + 1, pal.get("s1", "lava_stone"))
    _draw_runic_plate(img, 32, 0, pal["p2"], pal["gld"], pal["cry"], s + 2, pal.get("s2", "plate"))
    _draw_runic_plate(img, 64, 0, pal["dk"], pal["met"], pal["cry"], s + 3, "lava_stone")
    _draw_runic_plate(img, 96, 0, pal["broc"], pal["gld"], pal["cry"], s + 4, "rune_cloth")

    _draw_runic_plate(img, 0, 32, pal["gld"], _tint(pal["gld"], 1.25), pal["cry"], s + 5, "gear")
    _draw_runic_plate(img, 32, 32, pal["met"], pal["gld"], pal["cry"], s + 6, "plate")
    _draw_runic_plate(img, 64, 32, pal["cry"], pal["gld"], pal["cry"], s + 7, "crystal")
    _draw_runic_plate(img, 96, 32, pal["face"], pal["gld"], pal["eye"], s + 8, "face")

    _draw_runic_plate(img, 0, 64, pal["cap"], pal["gld"], pal["cry"], s + 9, "crystal")
    _draw_runic_plate(img, 32, 64, pal["ant"], pal["gld"], pal["cry"], s + 10, "plate")
    _draw_runic_plate(img, 64, 64, pal.get("lth", (82, 54, 36)), pal["gld"], pal["cry"], s + 11, "rune_cloth")
    _draw_runic_plate(img, 96, 64, pal["dk"], pal["gld"], pal["cry"], s + 12, "gear")

    # Fill row 3 cleanly
    for col in range(4):
        _draw_runic_plate(img, col * 32, 96, pal["p1"], pal["gld"], pal["cry"], s + 20 + col, "gear")

    out = TEX_DIR / f"{pal['id']}_128.png"
    img.save(out)
    return out


KHAZDRUMM_23_PALETTES: list[dict] = [
    # 12 Normal Mobs
    {"id": "khazdrumm_slag_slime", "face": (58, 44, 42), "eye": (255, 198, 58), "p1": (54, 46, 48), "p2": (184, 72, 28), "dk": (30, 26, 28), "cry": (255, 146, 36), "met": (146, 134, 124), "broc": (162, 56, 24), "gld": (218, 168, 62), "ant": (236, 198, 118), "cap": (255, 118, 32)},
    {"id": "khazdrumm_clockwork_scarab", "face": (166, 122, 54), "eye": (86, 232, 255), "p1": (152, 112, 48), "p2": (76, 68, 64), "dk": (44, 38, 36), "cry": (78, 224, 255), "met": (182, 166, 136), "broc": (132, 84, 34), "gld": (228, 184, 68), "ant": (224, 214, 188), "cap": (196, 142, 54), "s1": "gear"},
    {"id": "khazdrumm_crystal_bat", "face": (62, 52, 74), "eye": (228, 122, 255), "p1": (56, 48, 68), "p2": (132, 74, 182), "dk": (34, 28, 42), "cry": (214, 118, 255), "met": (162, 152, 182), "broc": (106, 52, 146), "gld": (208, 174, 88), "ant": (236, 218, 248), "cap": (186, 94, 238)},
    {"id": "khazdrumm_forge_imp", "face": (118, 66, 48), "eye": (255, 206, 68), "p1": (108, 62, 46), "p2": (68, 58, 56), "dk": (38, 32, 32), "cry": (255, 134, 36), "met": (136, 132, 134), "broc": (148, 52, 28), "gld": (214, 162, 58), "ant": (228, 206, 172), "cap": (236, 96, 36)},
    {"id": "khazdrumm_runic_wisp", "face": (76, 218, 255), "eye": (255, 248, 198), "p1": (168, 132, 58), "p2": (86, 158, 198), "dk": (38, 46, 58), "cry": (88, 232, 255), "met": (198, 212, 224), "broc": (46, 108, 148), "gld": (234, 192, 72), "ant": (236, 238, 244), "cap": (122, 238, 255), "s1": "gear"},
    {"id": "khazdrumm_tunnel_mole", "face": (84, 72, 62), "eye": (255, 194, 68), "p1": (88, 76, 66), "p2": (136, 104, 54), "dk": (46, 40, 36), "cry": (255, 186, 58), "met": (168, 162, 156), "broc": (112, 78, 42), "gld": (218, 176, 68), "ant": (214, 202, 182), "cap": (192, 146, 64)},
    {"id": "khazdrumm_basalt_crab", "face": (52, 50, 56), "eye": (98, 242, 214), "p1": (58, 54, 62), "p2": (144, 98, 48), "dk": (32, 30, 36), "cry": (88, 238, 204), "met": (162, 152, 142), "broc": (122, 72, 36), "gld": (216, 172, 64), "ant": (222, 212, 194), "cap": (72, 198, 172)},
    {"id": "khazdrumm_steam_hound", "face": (136, 102, 54), "eye": (255, 146, 42), "p1": (128, 96, 52), "p2": (68, 66, 70), "dk": (38, 36, 40), "cry": (255, 138, 38), "met": (172, 168, 164), "broc": (146, 62, 28), "gld": (224, 182, 68), "ant": (226, 214, 192), "cap": (242, 126, 42), "s1": "gear"},
    {"id": "khazdrumm_ember_salamander", "face": (64, 42, 38), "eye": (255, 216, 68), "p1": (68, 46, 42), "p2": (196, 76, 28), "dk": (36, 24, 24), "cry": (255, 164, 38), "met": (148, 128, 118), "broc": (168, 54, 24), "gld": (226, 174, 58), "ant": (244, 216, 148), "cap": (248, 112, 32)},
    {"id": "khazdrumm_rune_sentry", "face": (148, 114, 58), "eye": (82, 228, 255), "p1": (142, 108, 56), "p2": (64, 72, 82), "dk": (36, 40, 48), "cry": (78, 226, 255), "met": (184, 192, 198), "broc": (42, 94, 132), "gld": (228, 186, 68), "ant": (226, 232, 238), "cap": (96, 214, 248), "s1": "gear"},
    {"id": "khazdrumm_pickaxe_revenant", "face": (88, 92, 98), "eye": (255, 176, 52), "p1": (78, 82, 88), "p2": (132, 96, 48), "dk": (42, 44, 48), "cry": (255, 168, 48), "met": (176, 180, 186), "broc": (138, 56, 32), "gld": (220, 178, 66), "ant": (232, 218, 188), "cap": (238, 142, 44)},
    {"id": "khazdrumm_magma_worm", "face": (56, 44, 42), "eye": (255, 184, 44), "p1": (62, 52, 50), "p2": (178, 68, 28), "dk": (34, 28, 28), "cry": (255, 142, 34), "met": (158, 148, 138), "broc": (156, 52, 24), "gld": (218, 172, 60), "ant": (236, 212, 168), "cap": (246, 108, 28)},
    # 6 Elite Mobs
    {"id": "khazdrumm_runesmith_guard", "face": (96, 100, 108), "eye": (86, 234, 255), "p1": (72, 76, 84), "p2": (152, 112, 52), "dk": (38, 40, 46), "cry": (82, 232, 255), "met": (188, 194, 202), "broc": (148, 46, 32), "gld": (232, 188, 68), "ant": (236, 224, 194), "cap": (96, 218, 248)},
    {"id": "khazdrumm_steam_juggernaut", "face": (146, 106, 52), "eye": (255, 152, 38), "p1": (134, 98, 50), "p2": (62, 64, 70), "dk": (36, 36, 42), "cry": (255, 146, 36), "met": (178, 176, 172), "broc": (156, 56, 26), "gld": (230, 186, 68), "ant": (228, 216, 192), "cap": (248, 128, 36), "s1": "gear"},
    {"id": "khazdrumm_obsidian_gargoyle", "face": (46, 44, 54), "eye": (255, 136, 38), "p1": (52, 48, 60), "p2": (88, 76, 98), "dk": (28, 26, 34), "cry": (255, 132, 36), "met": (142, 136, 154), "broc": (118, 44, 38), "gld": (218, 176, 66), "ant": (214, 204, 192), "cap": (244, 108, 34)},
    {"id": "khazdrumm_crystal_drake", "face": (56, 64, 78), "eye": (98, 246, 232), "p1": (58, 68, 84), "p2": (68, 138, 176), "dk": (32, 38, 48), "cry": (92, 246, 236), "met": (176, 198, 212), "broc": (44, 96, 138), "gld": (222, 184, 72), "ant": (228, 242, 248), "cap": (104, 224, 248)},
    {"id": "khazdrumm_magma_elemental", "face": (48, 38, 38), "eye": (255, 224, 76), "p1": (54, 42, 42), "p2": (208, 78, 26), "dk": (28, 22, 24), "cry": (255, 168, 38), "met": (144, 128, 118), "broc": (176, 52, 22), "gld": (232, 182, 58), "ant": (248, 224, 156), "cap": (255, 124, 28)},
    {"id": "khazdrumm_clockwork_valkyrie", "face": (196, 184, 154), "eye": (86, 236, 255), "p1": (178, 144, 68), "p2": (208, 204, 194), "dk": (56, 52, 48), "cry": (88, 236, 255), "met": (214, 216, 220), "broc": (46, 108, 148), "gld": (238, 198, 74), "ant": (244, 238, 222), "cap": (122, 236, 255), "s1": "gear"},
    # 4 Mini Bosses (V7 Mastercraft)
    {"id": "khazdrumm_furnace_behemoth", "face": (52, 46, 48), "eye": (255, 176, 42), "p1": (58, 52, 56), "p2": (152, 106, 48), "dk": (30, 28, 32), "cry": (255, 142, 34), "met": (172, 164, 158), "broc": (168, 52, 24), "gld": (228, 182, 64), "ant": (238, 214, 172), "cap": (255, 118, 28)},
    {"id": "khazdrumm_clockwork_sovereign", "face": (184, 146, 62), "eye": (88, 238, 255), "p1": (162, 122, 52), "p2": (56, 60, 68), "dk": (32, 34, 40), "cry": (86, 236, 255), "met": (198, 202, 208), "broc": (146, 44, 34), "gld": (238, 196, 72), "ant": (238, 232, 212), "cap": (112, 226, 252), "s1": "gear"},
    {"id": "khazdrumm_crystal_wyrm", "face": (54, 46, 74), "eye": (228, 138, 255), "p1": (52, 46, 68), "p2": (128, 68, 184), "dk": (28, 24, 38), "cry": (212, 118, 255), "met": (172, 164, 196), "broc": (96, 44, 148), "gld": (226, 186, 78), "ant": (242, 226, 255), "cap": (176, 88, 238)},
    {"id": "khazdrumm_forge_scorpion", "face": (58, 42, 38), "eye": (255, 206, 62), "p1": (54, 44, 44), "p2": (168, 92, 42), "dk": (30, 24, 26), "cry": (255, 148, 34), "met": (182, 168, 152), "broc": (164, 44, 24), "gld": (236, 188, 66), "ant": (244, 222, 178), "cap": (255, 116, 28), "s1": "lava_stone"},
    # World Guardian (#23 — THE IRON COLOSSUS)
    {"id": "khazdrumm_iron_colossus", "face": (68, 72, 80), "eye": (92, 242, 255), "p1": (58, 62, 70), "p2": (162, 118, 50), "dk": (30, 32, 38), "cry": (88, 238, 255), "met": (198, 204, 212), "broc": (166, 48, 26), "gld": (238, 196, 70), "ant": (244, 236, 216), "cap": (255, 142, 34)},
]


def main() -> None:
    for i, pal in enumerate(KHAZDRUMM_23_PALETTES):
        out = build_khazdrumm_atlas(pal, i)
        print(f"TEX_W3 {i+1:02d} {out.name}")


if __name__ == "__main__":
    main()
