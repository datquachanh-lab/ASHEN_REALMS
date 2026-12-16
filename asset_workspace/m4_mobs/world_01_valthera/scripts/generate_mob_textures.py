"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Mob Pilot Texture Generator
Generates crisp, nearest-neighbor (no blur) 128x128 RGBA pixel-art texture atlases
using deterministic integer-grid tiles (4x2 32x32 tiles cleanly packed into 128x128):
  - valthera_ashen_wolf_128.png         (Normal · Quadruped Beast)
  - valthera_oathbreaker_knight_128.png (Elite  · Humanoid Mob)
  - valthera_wardstone_colossus_128.png (Mini Boss · Heavy Construct)
"""
from __future__ import annotations

import os
from pathlib import Path
from PIL import Image


def _hex(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def _hash(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


def _fill_tile(img: Image.Image, tx: int, ty: int, painter) -> None:
    ox, oy = tx * 32, ty * 32
    px = img.load()
    for ly in range(32):
        for lx in range(32):
            px[ox + lx, oy + ly] = painter(lx, ly)


def _edge_bevel(lx: int, ly: int) -> int:
    if lx == 0 or ly == 0:
        return 1
    if lx == 31 or ly == 31:
        return -1
    return 0


def build_wolf_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    fur_hi = _hex("#646A75")
    fur_mid = _hex("#454A54")
    fur_lo = _hex("#2F333B")
    fur_dark = _hex("#1D2026")
    mane_hi = _hex("#343944")
    mane_lo = _hex("#181B21")
    belly_hi = _hex("#828996")
    belly_lo = _hex("#5D6370")
    eye_glow = _hex("#F59E0B")
    eye_core = _hex("#FEF3C7")
    eye_rim = _hex("#121318")
    fang_w = _hex("#ECE5D3")
    fang_s = _hex("#BDB49E")
    ember = _hex("#D97706")

    def wolf_face(lx: int, ly: int):
        # Fur forehead streaks + brow ridge
        if ly < 9:
            return fur_hi if (lx + ly) % 5 == 0 else (fur_lo if _hash(lx, ly, 1) < 90 else fur_mid)
        if ly in (9, 10) and (4 <= lx <= 12 or 19 <= lx <= 27):
            return fur_dark  # Fierce angled brows
        # Glowing amber wolf eyes
        if 11 <= ly <= 15 and (5 <= lx <= 10 or 21 <= lx <= 26):
            if ly == 11 or ly == 15 or lx in (5, 10, 21, 26):
                return eye_rim
            if (lx == 7 and ly == 13) or (lx == 24 and ly == 13):
                return eye_core
            return eye_glow
        # Nose bridge & pale cheek markings
        if 14 <= lx <= 17 and 11 <= ly <= 23:
            return fur_hi if ly < 19 else fur_dark
        if ly >= 24 and 13 <= lx <= 18:
            return eye_rim
        if ly >= 20 and (lx < 8 or lx >= 24):
            return belly_lo if _hash(lx, ly, 2) < 120 else fur_lo
        return fur_mid if _hash(lx, ly, 3) > 85 else fur_lo

    def fur_streak(hi, mid, lo, seed):
        def fn(lx: int, ly: int):
            h = _hash(lx // 2, (ly + (lx % 2)) // 3, seed)
            if ly == 0 or lx == 0:
                return hi
            if ly == 31 or lx == 31:
                return lo
            if h > 195:
                return hi
            if h < 65:
                return lo
            return mid
        return fn

    def mane_fn(lx: int, ly: int):
        h = _hash(lx, ly // 2, 11)
        if h > 230:
            return fur_hi
        if h > 155 or (lx + ly) % 7 == 0:
            return mane_hi
        if h < 85:
            return mane_lo
        return fur_dark

    def snout_fang_fn(lx: int, ly: int):
        if ly <= 4 and 11 <= lx <= 20:
            return eye_rim
        if ly >= 25:
            # Jagged ivory fangs along bottom teeth border
            if lx in (4, 5, 11, 12, 19, 20, 26, 27) and ly <= 30:
                return fang_w if lx % 2 == 0 else fang_s
            return eye_rim
        if ly >= 22:
            return fur_dark
        return fur_mid if _hash(lx, ly, 19) > 90 else fur_hi

    def paw_fn(lx: int, ly: int):
        if ly >= 26:
            if lx in (3, 4, 5, 14, 15, 16, 25, 26, 27):
                return fang_w if ly < 29 else fang_s
            return eye_rim
        return fur_dark if ly >= 18 else fur_lo

    def ear_fn(lx: int, ly: int):
        if 7 <= lx <= 24 and 7 <= ly <= 27:
            return _hex("#27212B") if lx % 3 != 0 else _hex("#3B313F")
        return fur_dark if lx in (0, 31) or ly == 0 else fur_mid

    def tail_fn(lx: int, ly: int):
        if ly < 11:
            return belly_hi if _hash(lx, ly, 31) > 70 else fur_hi
        if ly < 18:
            return fur_mid
        return fur_lo if _hash(lx, ly, 33) > 90 else fur_dark

    def ember_scar_fn(lx: int, ly: int):
        # Weathered pale-ash battle scar across dark wolf pelt (no neon fire)
        diag = abs((lx - ly) - ((_hash(lx // 2, ly // 2, 13) % 5) - 2))
        if diag == 0 and 5 <= lx <= 26 and 5 <= ly <= 26:
            return _hex("#8C6D63") if lx % 3 == 0 else _hex("#6E4F47")
        if diag == 1 and 4 <= lx <= 27 and 4 <= ly <= 27:
            return fur_dark
        return fur_streak(fur_hi, fur_mid, fur_lo, 15)(lx, ly)

    def claw_ivory_fn(lx: int, ly: int):
        if ly < 6:
            return fur_dark
        if ly > 25:
            return fang_w
        return fang_w if lx < 16 else fang_s

    def tongue_mouth_fn(lx: int, ly: int):
        if lx in (0, 31) or ly in (0, 31):
            return _hex("#3A0D12")
        if 14 <= lx <= 17:
            return _hex("#7F1D1D")
        return _hex("#991B1B") if _hash(lx, ly, 21) > 100 else _hex("#7F1D1D")

    def spine_ember_fn(lx: int, ly: int):
        # Natural frosted silver-ash tipped wolf mane & spine bristles (Medieval wilderness!)
        if ly < 7:
            return _hex("#A3ABB8") if (lx + ly) % 3 == 0 else belly_hi
        if ly < 14:
            return fur_hi if _hash(lx, ly, 23) > 120 else fur_mid
        return mane_lo if _hash(lx, ly, 24) < 110 else mane_hi

    def nose_leather_fn(lx: int, ly: int):
        if (7 <= lx <= 11 or 20 <= lx <= 24) and 12 <= ly <= 18:
            return _hex("#07080A")
        if ly < 8 and (lx + ly) % 3 == 0:
            return _hex("#3B404C")
        return _hex("#14161B") if _hash(lx, ly, 25) > 90 else _hex("#0D0F13")

    def fur_silver_fn(lx: int, ly: int):
        return fur_streak(_hex("#B4BCC8"), belly_hi, belly_lo, 27)(lx, ly)

    def eye_ember_fn(lx: int, ly: int):
        d = max(abs(lx - 15.5), abs(ly - 15.5))
        if d < 5:
            return eye_core
        if d < 10:
            return eye_glow
        return ember if d < 14 else fur_dark

    def iron_collar_fn(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return _hex("#78808F")
        if b < 0:
            return _hex("#1E2128")
        if ly in (14, 15, 16, 17) and lx % 8 in (2, 3, 4, 5):
            return _hex("#9CA3AF")  # Rivets & chain stud
        return _hex("#3E434E") if _hash(lx, ly, 29) > 90 else _hex("#2A2E37")

    _fill_tile(img, 0, 0, wolf_face)
    _fill_tile(img, 1, 0, fur_streak(fur_hi, fur_mid, fur_lo, 5))
    _fill_tile(img, 2, 0, mane_fn)
    _fill_tile(img, 3, 0, fur_streak(belly_hi, belly_lo, fur_mid, 9))
    _fill_tile(img, 0, 1, snout_fang_fn)
    _fill_tile(img, 1, 1, paw_fn)
    _fill_tile(img, 2, 1, ear_fn)
    _fill_tile(img, 3, 1, tail_fn)
    _fill_tile(img, 0, 2, ember_scar_fn)
    _fill_tile(img, 1, 2, claw_ivory_fn)
    _fill_tile(img, 2, 2, tongue_mouth_fn)
    _fill_tile(img, 3, 2, spine_ember_fn)
    _fill_tile(img, 0, 3, nose_leather_fn)
    _fill_tile(img, 1, 3, fur_silver_fn)
    _fill_tile(img, 2, 3, eye_ember_fn)
    _fill_tile(img, 3, 3, iron_collar_fn)
    img.save(out_path)


def build_knight_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    st_hi = _hex("#6C7484")
    st_mid = _hex("#4A505C")
    st_lo = _hex("#2F343D")
    st_dk = _hex("#1B1E24")
    br_hi = _hex("#D4AF37")
    br_mid = _hex("#B8934A")
    br_lo = _hex("#785B24")
    cl_hi = _hex("#8B2C2C")
    cl_mid = _hex("#6E2222")
    cl_lo = _hex("#451313")
    eye_r = _hex("#EF4444")
    eye_hi = _hex("#FCA5A5")
    bl_hi = _hex("#E2E8F0")
    bl_mid = _hex("#94A3B8")
    bl_lo = _hex("#475569")
    lth_hi = _hex("#574435")
    lth_lo = _hex("#33271E")

    def helm_front(lx: int, ly: int):
        # Bronze vertical & brow cross-band
        if 14 <= lx <= 17 and 2 <= ly <= 29:
            return br_hi if lx == 15 else br_mid
        if 12 <= ly <= 14 and 3 <= lx <= 28:
            return br_mid if ly != 14 else br_lo
        # Visor slit + glowing crimson eyes
        if 15 <= ly <= 18 and 4 <= lx <= 27:
            if ly in (16, 17) and ((7 <= lx <= 11) or (20 <= lx <= 24)):
                return eye_hi if (lx in (9, 22) and ly == 16) else eye_r
            return st_dk
        # Breathing vents below visor
        if ly in (22, 25) and lx in (7, 10, 21, 24):
            return st_dk
        b = _edge_bevel(lx, ly)
        if b > 0:
            return st_hi
        if b < 0:
            return st_lo
        return st_lo if _hash(lx, ly, 41) < 60 else st_mid

    def iron_plate(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return st_hi
        if b < 0:
            return st_lo
        if (lx in (3, 28) and ly in (3, 28)):
            return st_hi
        if lx == ly and 8 <= lx <= 15:
            return st_lo  # Battle scratch
        h = _hash(lx, ly, 43)
        return st_hi if h > 228 else (st_lo if h < 45 else st_mid)

    def bronze_trim(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return br_hi
        if b < 0:
            return br_lo
        if lx in (4, 27) and ly in (4, 27):
            return br_hi
        return br_lo if _hash(lx, ly, 47) < 55 else br_mid

    def cloak_fn(lx: int, ly: int):
        if ly >= 28 and (lx + _hash(lx, 0, 51)) % 4 == 0:
            return cl_lo  # Tattered fray
        if lx % 8 in (0, 1):
            return cl_lo
        if lx % 8 in (3, 4):
            return cl_hi
        return cl_mid

    def blade_fn(lx: int, ly: int):
        if lx <= 3 or lx >= 28:
            return bl_hi  # Sharp beveled edge
        if 14 <= lx <= 17 and 3 <= ly <= 28:
            return bl_lo  # Center fuller groove
        if _hash(lx, ly, 59) > 220:
            return bl_hi
        return bl_lo if _hash(lx, ly, 61) < 60 else bl_mid

    def chain_leather_fn(lx: int, ly: int):
        if 12 <= ly <= 17:
            return br_mid if 14 <= lx <= 17 else lth_hi  # Belt + bronze buckle
        if (lx + ly) % 2 == 0:
            return st_lo
        return lth_lo if _hash(lx, ly, 67) < 120 else st_dk

    def chest_sigil(lx: int, ly: int):
        # Diagonal broken bronze chevron + tiny ember heart
        if 13 <= lx <= 18 and 11 <= ly <= 15 and ((lx + ly) % 3 != 0):
            return eye_r if (15 <= lx <= 16 and 12 <= ly <= 13) else br_hi
        if abs(lx - 15.5) + abs(ly - 14) in (5.5, 6.5, 7.5):
            return br_mid
        return iron_plate(lx, ly)

    def shield_plate(lx: int, ly: int):
        if lx < 3 or lx >= 29 or ly < 3 or ly >= 29:
            return bronze_trim(lx, ly)
        if 13 <= lx <= 18 and 13 <= ly <= 18:
            return br_hi
        return iron_plate(lx, ly)

    def oath_crack_fn(lx: int, ly: int):
        # Jagged glowing crimson-gold broken-oath fissure across dark iron chestplate
        diag = abs((lx - ly) - ((_hash(lx // 2, ly // 2, 141) % 5) - 2))
        if diag == 0 and 4 <= lx <= 27 and 4 <= ly <= 27:
            return eye_hi if lx % 4 == 0 else eye_r
        if diag == 1 and 3 <= lx <= 28 and 3 <= ly <= 28:
            return cl_hi if (lx + ly) % 2 == 0 else br_hi
        if diag == 2:
            return st_dk
        return iron_plate(lx, ly)

    def filigree_gold_fn(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return _hex("#FDE047")
        if b < 0:
            return br_lo
        if lx in (2, 29) or ly in (2, 29):
            return st_dk
        if (lx + ly) % 6 == 0 or (lx - ly) % 6 == 0:
            return br_hi
        return br_mid if _hash(lx, ly, 143) > 80 else br_lo

    def rune_blade_fn(lx: int, ly: int):
        if lx <= 3 or lx >= 28:
            return bl_hi
        if 13 <= lx <= 18 and 4 <= ly <= 27:
            if ly % 5 in (1, 2) and lx in (15, 16):
                return eye_hi if ly % 10 < 5 else eye_r  # Glowing oath runes!
            if lx in (13, 18):
                return br_mid
            return st_dk
        return blade_fn(lx, ly)

    def tattered_tabard_fn(lx: int, ly: int):
        if lx <= 3 or lx >= 28 or ly >= 27:
            return br_hi if (lx + ly) % 3 != 0 else br_mid  # Gold embroidered border
        if 14 <= lx <= 17 and 6 <= ly <= 22:
            return br_hi if (ly % 4 != 0) else cl_lo  # Vertical royal stripe
        return cloak_fn(lx, ly)

    def chain_links_fn(lx: int, ly: int):
        if (lx % 6 in (1, 2, 3, 4)) and (ly % 6 in (0, 5)):
            return st_hi
        if (ly % 6 in (1, 2, 3, 4)) and (lx % 6 in (1, 4)):
            return st_mid
        return st_dk

    def ruby_gem_fn(lx: int, ly: int):
        d = max(abs(lx - 15.5), abs(ly - 15.5))
        if d < 4:
            return eye_hi
        if d < 9:
            return eye_r
        if d < 13:
            return cl_hi
        return br_hi if (lx + ly) % 2 == 0 else br_lo

    def leather_grip_fn(lx: int, ly: int):
        if ly % 5 == 0:
            return _hex("#1F1711")
        if ly % 5 == 1:
            return lth_hi
        return lth_lo if _hash(lx, ly, 149) > 100 else _hex("#433326")

    def weathered_plate_fn(lx: int, ly: int):
        if lx in (4, 15, 27) and ly in (4, 27):
            return br_hi  # Bronze armor rivets
        if abs((lx + ly) - 31) <= 1 and 6 <= lx <= 24:
            return st_hi if (lx + ly) == 31 else st_dk  # Deep sword scar
        return iron_plate(lx, ly)

    _fill_tile(img, 0, 0, helm_front)
    _fill_tile(img, 1, 0, iron_plate)
    _fill_tile(img, 2, 0, bronze_trim)
    _fill_tile(img, 3, 0, cloak_fn)
    _fill_tile(img, 0, 1, blade_fn)
    _fill_tile(img, 1, 1, chain_leather_fn)
    _fill_tile(img, 2, 1, chest_sigil)
    _fill_tile(img, 3, 1, shield_plate)
    _fill_tile(img, 0, 2, oath_crack_fn)
    _fill_tile(img, 1, 2, filigree_gold_fn)
    _fill_tile(img, 2, 2, rune_blade_fn)
    _fill_tile(img, 3, 2, tattered_tabard_fn)
    _fill_tile(img, 0, 3, chain_links_fn)
    _fill_tile(img, 1, 3, ruby_gem_fn)
    _fill_tile(img, 2, 3, leather_grip_fn)
    _fill_tile(img, 3, 3, weathered_plate_fn)
    img.save(out_path)


def build_colossus_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    sg_hi = _hex("#6B7280")
    sg_mid = _hex("#525760")
    sg_lo = _hex("#363A42")
    sg_dk = _hex("#202329")
    moss_hi = _hex("#6B964E")
    moss_mid = _hex("#486B36")
    moss_lo = _hex("#2F4823")
    rune_hi = _hex("#FEF08A")
    rune_mid = _hex("#F59E0B")
    rune_lo = _hex("#B45309")
    br_hi = _hex("#C49E4F")
    br_mid = _hex("#9A7B3E")
    br_lo = _hex("#634D24")
    verd = _hex("#4E7D5E")

    def stone_block(lx: int, ly: int):
        if ly in (0, 15, 31) or (lx == 0 and ly < 16) or (lx == 16 and ly >= 16):
            return sg_dk
        if ly == 1 or lx == 1 or (ly == 16 and lx >= 1):
            return sg_hi
        h = _hash(lx, ly, 71)
        if h > 215:
            return sg_hi
        if h < 55:
            return sg_lo
        return sg_mid

    def stone_face(lx: int, ly: int):
        # Monolith sunken brow + twin glowing wardstone eyes + moss corner
        if lx < 9 and ly < 10 and _hash(lx, ly, 73) > 65:
            return moss_mid if (lx + ly) % 3 else moss_hi
        if 11 <= ly <= 14 and 3 <= lx <= 28:
            return sg_dk  # Deep brow overhang
        if 15 <= ly <= 19 and (6 <= lx <= 12 or 19 <= lx <= 25):
            if ly in (15, 19) or lx in (6, 12, 19, 25):
                return sg_dk
            if 16 <= ly <= 18 and (8 <= lx <= 10 or 21 <= lx <= 23):
                return rune_hi if ly == 17 else rune_mid
            return rune_lo
        if 23 <= ly <= 29 and lx in (14, 15, 16, 17):
            return rune_mid if ly in (25, 27) else sg_dk  # Carved nasal rune slit
        return stone_block(lx, ly)

    def stone_moss_fn(lx: int, ly: int):
        # Upper and patchy creeping Valthera moss
        threshold = 190 - ly * 4
        if _hash(lx // 2, ly // 2, 79) < threshold or (ly < 7 and lx % 3 != 2):
            return moss_hi if _hash(lx, ly, 81) > 175 else (moss_lo if _hash(lx, ly, 83) < 70 else moss_mid)
        return stone_block(lx, ly)

    def core_rune_fn(lx: int, ly: int):
        dx = abs(lx - 15.5)
        dy = abs(ly - 15.5)
        dist = max(dx, dy)
        if dist < 3.5:
            return rune_hi
        if dist < 6.5:
            return rune_mid
        if dist < 9.5 and (lx in (14, 15, 16, 17) or ly in (14, 15, 16, 17) or abs(dx - dy) < 1.5):
            return rune_mid
        if dist < 11.5:
            return rune_lo if (lx + ly) % 3 == 0 else sg_dk
        return sg_lo if (lx == 0 or ly == 0 or lx == 31 or ly == 31) else stone_block(lx, ly)

    def bronze_band_fn(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return br_hi
        if b < 0:
            return br_lo
        if lx in (4, 15, 27) and ly in (4, 15, 27):
            return br_hi
        if _hash(lx, ly, 89) > 228:
            return verd
        return br_lo if _hash(lx, ly, 91) < 55 else br_mid

    def basalt_fn(lx: int, ly: int):
        if _hash(lx, ly, 97) > 210:
            return sg_mid
        return sg_dk if _hash(lx, ly, 101) < 110 else sg_lo

    def cracked_amber_fn(lx: int, ly: int):
        # Weathered ancient ruin fissure with subtle tarnished-gold rune glint & moss
        diag = abs((lx - ly) - ((_hash(lx // 2, ly // 2, 103) % 5) - 2))
        if diag == 0 and 5 <= lx <= 26 and 5 <= ly <= 26:
            return br_hi if lx % 4 == 0 else moss_mid
        if diag == 1:
            return sg_dk
        return stone_block(lx, ly)

    def moss_cap_fn(lx: int, ly: int):
        h = _hash(lx, ly, 107)
        if h > 195:
            return moss_hi
        if h < 65:
            return moss_lo
        return moss_mid

    def rune_gold_bright_fn(lx: int, ly: int):
        d = max(abs(lx - 15.5), abs(ly - 15.5))
        if d < 5.5:
            return _hex("#FFFBEB")
        if d < 10.5:
            return rune_hi
        if d < 14.0:
            return rune_mid if (lx + ly) % 2 == 0 else rune_hi
        return rune_lo

    def engraved_obelisk_fn(lx: int, ly: int):
        if 12 <= lx <= 19 and 4 <= ly <= 27:
            if ly % 6 in (1, 2, 4) and (lx in (14, 15, 16, 17) or (ly % 6 == 2 and lx in (12, 19))):
                return rune_hi if ly % 12 < 6 else rune_mid
            return sg_dk
        if lx in (3, 28):
            return br_mid
        return stone_block(lx, ly)

    def hanging_vines_fn(lx: int, ly: int):
        if lx % 6 in (1, 2, 3) and ly < (26 + (_hash(lx // 3, 0, 161) % 6)):
            return moss_hi if (lx + ly) % 4 == 0 else (moss_lo if lx % 6 == 3 else moss_mid)
        return sg_dk if _hash(lx, ly, 163) < 120 else sg_lo

    def bronze_chain_fn(lx: int, ly: int):
        if ly % 7 in (0, 1) or lx % 7 in (0, 1):
            return sg_dk
        if ly % 7 in (2, 3) and lx % 7 in (2, 3, 4):
            return br_hi if (lx + ly) % 3 != 0 else verd
        return br_lo if _hash(lx, ly, 167) < 90 else br_mid

    def magma_fissure_fn(lx: int, ly: int):
        # Weathered cracked ruin-stone with deep moss & subtle antique bronze-gold mortar seams (no lava!)
        d1 = abs((lx - ly) - ((_hash(lx // 2, ly // 2, 171) % 5) - 2))
        d2 = abs(((31 - lx) - ly) - ((_hash(lx // 2, ly // 2, 173) % 5) - 2))
        d = min(d1, d2)
        if d == 0 and 4 <= lx <= 27 and 4 <= ly <= 27:
            return moss_hi if (lx + ly) % 3 == 0 else br_mid
        if d == 1:
            return sg_dk
        if d == 2:
            return moss_lo if _hash(lx, ly, 175) > 140 else sg_lo
        return stone_block(lx, ly)

    def carved_relief_fn(lx: int, ly: int):
        if lx in (2, 29) or ly in (2, 29):
            return br_hi
        if lx in (5, 26) or ly in (5, 26):
            return sg_dk
        if (lx + ly) % 8 == 0:
            return br_mid
        return stone_block(lx, ly)

    def dark_cavity_fn(lx: int, ly: int):
        if lx in (0, 31) or ly in (0, 31):
            return rune_lo
        if lx in (1, 30) or ly in (1, 30):
            return sg_lo
        return _hex("#0F1115") if _hash(lx, ly, 179) > 60 else _hex("#181B22")

    def verdigris_bronze_fn(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return br_hi
        if b < 0:
            return br_lo
        if _hash(lx, ly, 181) > 155:
            return verd
        return br_mid if _hash(lx, ly, 183) > 85 else br_lo

    _fill_tile(img, 0, 0, stone_face)
    _fill_tile(img, 1, 0, stone_block)
    _fill_tile(img, 2, 0, stone_moss_fn)
    _fill_tile(img, 3, 0, core_rune_fn)
    _fill_tile(img, 0, 1, bronze_band_fn)
    _fill_tile(img, 1, 1, basalt_fn)
    _fill_tile(img, 2, 1, cracked_amber_fn)
    _fill_tile(img, 3, 1, moss_cap_fn)
    _fill_tile(img, 0, 2, rune_gold_bright_fn)
    _fill_tile(img, 1, 2, engraved_obelisk_fn)
    _fill_tile(img, 2, 2, hanging_vines_fn)
    _fill_tile(img, 3, 2, bronze_chain_fn)
    _fill_tile(img, 0, 3, magma_fissure_fn)
    _fill_tile(img, 1, 3, carved_relief_fn)
    _fill_tile(img, 2, 3, dark_cavity_fn)
    _fill_tile(img, 3, 3, verdigris_bronze_fn)
    img.save(out_path)


def main() -> None:
    out_dir = Path(__file__).resolve().parent.parent / "textures"
    out_dir.mkdir(parents=True, exist_ok=True)
    build_wolf_atlas(out_dir / "valthera_ashen_wolf_128.png")
    build_knight_atlas(out_dir / "valthera_oathbreaker_knight_128.png")
    build_colossus_atlas(out_dir / "valthera_wardstone_colossus_128.png")
    for p in sorted(out_dir.glob("*_128.png")):
        im = Image.open(p)
        print(f"GENERATED {p.name} size={im.size} mode={im.mode} bytes={p.stat().st_size}")


if __name__ == "__main__":
    main()
