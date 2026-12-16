"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) Zero-Overlap 23 Ornate Textures (128x128)
Generates 23 intricate Elven-filigree & botanical pixel-art atlases for the 100% unique
World 02 — Sylvaris creature roster (zero repeats from World 01!).
"""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from generate_sylvaris_ornate_textures import build_ornate_atlas  # noqa: E402

UNIQUE_W2_PALETTES: list[dict] = [
    # 12 Normal (Zero overlap with World 1!)
    {"id": "sylvaris_blossom_mantis", "face": (64, 146, 78), "eye": (248, 224, 96), "helm": False, "p1": (58, 138, 72), "p2": (196, 108, 152), "dk": (32, 74, 42), "cry": (146, 252, 184), "met": (182, 206, 188), "broc": (164, 78, 124), "gld": (222, 188, 76), "ant": (236, 228, 206), "cap": (224, 134, 178)},
    {"id": "sylvaris_spore_crawler", "face": (76, 68, 56), "eye": (132, 254, 218), "helm": False, "p1": (88, 84, 68), "p2": (52, 128, 74), "dk": (46, 44, 38), "cry": (98, 248, 218), "met": (146, 172, 162), "broc": (48, 132, 108), "gld": (204, 182, 84), "ant": (224, 218, 198), "cap": (48, 176, 152)},
    {"id": "sylvaris_wild_stag", "face": (118, 88, 62), "eye": (168, 248, 204), "helm": False, "p1": (126, 94, 66), "p2": (60, 128, 62), "dk": (68, 48, 34), "cry": (112, 246, 208), "met": (186, 198, 200), "broc": (38, 106, 66), "gld": (212, 180, 76), "ant": (228, 224, 210), "cap": (96, 168, 84)},
    {"id": "sylvaris_lantern_wisp", "face": (96, 248, 224), "eye": (255, 252, 192), "helm": False, "p1": (44, 118, 92), "p2": (68, 174, 134), "dk": (24, 52, 46), "cry": (118, 255, 228), "met": (214, 230, 236), "broc": (36, 108, 92), "gld": (236, 198, 86), "ant": (242, 236, 206), "cap": (222, 246, 255)},
    {"id": "sylvaris_grove_moth", "face": (68, 98, 74), "eye": (248, 222, 106), "helm": False, "p1": (74, 108, 80), "p2": (82, 174, 124), "dk": (40, 58, 46), "cry": (148, 252, 212), "met": (190, 208, 196), "broc": (52, 148, 118), "gld": (228, 192, 78), "ant": (232, 226, 208), "cap": (212, 228, 118)},
    {"id": "sylvaris_snaptrap_flora", "face": (148, 38, 64), "eye": (248, 232, 104), "helm": False, "p1": (48, 128, 56), "p2": (168, 48, 78), "dk": (30, 68, 34), "cry": (196, 248, 104), "met": (148, 178, 142), "broc": (136, 34, 62), "gld": (214, 184, 72), "ant": (236, 230, 206), "cap": (198, 64, 96)},
    {"id": "sylvaris_silk_weaver", "face": (42, 56, 48), "eye": (124, 254, 192), "helm": False, "p1": (48, 62, 54), "p2": (54, 134, 74), "dk": (26, 34, 30), "cry": (106, 250, 204), "met": (162, 186, 178), "broc": (38, 102, 72), "gld": (204, 178, 76), "ant": (226, 222, 204), "cap": (78, 176, 128)},
    {"id": "sylvaris_moss_tortoise", "face": (74, 96, 62), "eye": (236, 204, 88), "helm": False, "p1": (78, 64, 46), "p2": (50, 132, 56), "dk": (44, 38, 28), "cry": (108, 242, 186), "met": (152, 168, 152), "broc": (44, 106, 56), "gld": (206, 174, 68), "ant": (218, 210, 184), "cap": (194, 118, 148)},
    {"id": "sylvaris_canopy_owl", "face": (154, 160, 154), "eye": (248, 208, 84), "helm": False, "p1": (122, 130, 124), "p2": (76, 114, 86), "dk": (54, 62, 58), "cry": (146, 242, 232), "met": (196, 208, 212), "broc": (46, 96, 82), "gld": (218, 186, 78), "ant": (236, 232, 218), "cap": (168, 186, 176)},
    {"id": "sylvaris_bloom_weaver", "face": (54, 102, 74), "eye": (248, 216, 128), "helm": True, "p1": (44, 112, 72), "p2": (182, 96, 142), "dk": (32, 62, 46), "cry": (124, 252, 218), "met": (188, 204, 200), "broc": (42, 116, 82), "gld": (220, 186, 76), "ant": (230, 222, 202), "cap": (214, 122, 168)},
    {"id": "sylvaris_vine_serpent", "face": (46, 114, 62), "eye": (248, 214, 78), "helm": False, "p1": (48, 108, 58), "p2": (78, 156, 74), "dk": (28, 62, 34), "cry": (136, 252, 164), "met": (164, 188, 168), "broc": (36, 94, 54), "gld": (218, 182, 68), "ant": (232, 226, 198), "cap": (124, 196, 84)},
    {"id": "sylvaris_amber_beetle", "face": (78, 56, 34), "eye": (250, 202, 76), "helm": False, "p1": (88, 64, 38), "p2": (54, 118, 54), "dk": (46, 34, 22), "cry": (242, 184, 58), "met": (176, 154, 96), "broc": (64, 106, 52), "gld": (224, 178, 58), "ant": (242, 204, 114), "cap": (208, 152, 48)},
    # 6 Elite (Zero overlap with World 1!)
    {"id": "sylvaris_grove_sentinel", "face": (162, 178, 176), "eye": (120, 254, 208), "helm": True, "p1": (166, 182, 180), "p2": (36, 112, 64), "dk": (42, 62, 56), "cry": (110, 252, 216), "met": (188, 204, 202), "broc": (30, 108, 64), "gld": (222, 186, 72), "ant": (232, 228, 212), "cap": (64, 154, 88)},
    {"id": "sylvaris_elder_treant", "face": (72, 52, 36), "eye": (118, 254, 204), "helm": False, "p1": (78, 56, 38), "p2": (44, 128, 56), "dk": (44, 32, 22), "cry": (96, 252, 208), "met": (158, 174, 164), "broc": (36, 102, 58), "gld": (208, 174, 68), "ant": (208, 196, 162), "cap": (72, 152, 68)},
    {"id": "sylvaris_antler_alpha", "face": (98, 76, 54), "eye": (134, 254, 222), "helm": False, "p1": (106, 82, 58), "p2": (46, 122, 66), "dk": (56, 42, 30), "cry": (114, 252, 222), "met": (190, 204, 206), "broc": (32, 106, 68), "gld": (220, 188, 74), "ant": (236, 232, 218), "cap": (78, 158, 94)},
    {"id": "sylvaris_mycelium_brute", "face": (84, 72, 60), "eye": (124, 254, 228), "helm": False, "p1": (92, 80, 66), "p2": (46, 154, 128), "dk": (52, 44, 38), "cry": (106, 254, 226), "met": (160, 180, 176), "broc": (42, 122, 102), "gld": (204, 182, 86), "ant": (226, 220, 202), "cap": (44, 168, 144)},
    {"id": "sylvaris_canopy_wyvern", "face": (48, 118, 74), "eye": (248, 224, 92), "helm": False, "p1": (44, 108, 68), "p2": (76, 164, 92), "dk": (28, 62, 44), "cry": (124, 254, 212), "met": (176, 198, 188), "broc": (36, 114, 78), "gld": (222, 186, 70), "ant": (234, 228, 206), "cap": (118, 204, 134)},
    {"id": "sylvaris_spirit_fox", "face": (212, 218, 210), "eye": (118, 254, 214), "helm": False, "p1": (204, 212, 206), "p2": (54, 156, 112), "dk": (52, 82, 72), "cry": (114, 254, 224), "met": (196, 212, 210), "broc": (34, 118, 84), "gld": (224, 188, 72), "ant": (238, 236, 226), "cap": (96, 208, 168)},
    # 4 Mini Bosses (100% Unique — Hydra, Winged Archdruid Queen, Shrine Tortoise Leviathan, 12-Point Stag-Lord!)
    {"id": "sylvaris_heartwood_hydra", "face": (46, 118, 64), "eye": (248, 222, 88), "helm": False, "p1": (68, 52, 36), "p2": (44, 134, 62), "dk": (34, 48, 32), "cry": (118, 254, 212), "met": (178, 198, 188), "broc": (152, 42, 78), "gld": (222, 186, 68), "ant": (236, 230, 208), "cap": (196, 68, 108)},
    {"id": "sylvaris_archdruid_queen", "face": (172, 186, 186), "eye": (132, 254, 222), "helm": True, "p1": (176, 192, 192), "p2": (44, 136, 86), "dk": (36, 64, 56), "cry": (118, 254, 224), "met": (196, 212, 212), "broc": (34, 118, 78), "gld": (228, 192, 72), "ant": (238, 232, 214), "cap": (206, 114, 168)},
    {"id": "sylvaris_ancient_shellback", "face": (68, 88, 58), "eye": (134, 254, 212), "helm": False, "p1": (76, 56, 38), "p2": (46, 132, 58), "dk": (42, 34, 24), "cry": (108, 254, 216), "met": (184, 200, 196), "broc": (30, 108, 66), "gld": (224, 188, 68), "ant": (232, 224, 200), "cap": (214, 128, 162)},
    {"id": "sylvaris_verdant_stag_lord", "face": (120, 94, 68), "eye": (136, 254, 224), "helm": False, "p1": (128, 100, 72), "p2": (44, 126, 68), "dk": (62, 46, 34), "cry": (118, 254, 226), "met": (194, 208, 210), "broc": (28, 108, 68), "gld": (226, 190, 70), "ant": (238, 234, 220), "cap": (78, 164, 96)},
    # World Guardian (#23 — Colossal 4-Legged Centaur-Treant Forest Deity Titan!)
    {"id": "sylvaris_ancient_forest_warden", "face": (64, 48, 34), "eye": (126, 255, 222), "helm": True, "p1": (74, 54, 38), "p2": (42, 136, 62), "dk": (38, 28, 20), "cry": (110, 255, 222), "met": (196, 212, 212), "broc": (26, 110, 68), "gld": (232, 196, 72), "ant": (238, 232, 214), "cap": (68, 168, 88)},
]


def main() -> None:
    for i, sp in enumerate(UNIQUE_W2_PALETTES):
        p = build_ornate_atlas(sp, i)
        print(f"W2_UNIQUE_TEX {i+1:02d}/23 {p.name} bytes={p.stat().st_size}")


if __name__ == "__main__":
    main()
