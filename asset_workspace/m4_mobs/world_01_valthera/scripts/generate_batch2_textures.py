"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Batch 2 Mob Texture Generator (V3 16-tile)
Generates crisp, nearest-neighbor 128x128 RGBA pixel-art atlases (4x4 = 16 tiles of 32x32) for:
  1. valthera_wisp_sentinel_128.png         (Normal    · FLOATING_SPIRIT · Cinder Wisp)
  2. valthera_cinder_pyromancer_128.png     (Elite     · HUMANOID_MOB    · Ashen Pyromancer)
  3. valthera_ashen_wraith_matriarch_128.png(Mini Boss · FLOATING_SPIRIT · Veil-Torn Sovereign)
"""
from __future__ import annotations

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


def build_wisp_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    obs_hi = _hex("#4B5563")
    obs_mid = _hex("#374151")
    obs_lo = _hex("#1F2937")
    obs_dk = _hex("#111827")
    fire_w = _hex("#FEF3C7")
    fire_y = _hex("#FBBF24")
    fire_o = _hex("#F97316")
    fire_r = _hex("#C2410C")
    fire_dk = _hex("#7C2D12")
    br_hi = _hex("#D4AF37")
    br_mid = _hex("#9A7B3E")
    br_lo = _hex("#5E481E")

    def wisp_face(lx: int, ly: int):
        # Cracked obsidian visage with blazing single/twin ember eye slits
        if 11 <= ly <= 17 and (5 <= lx <= 12 or 19 <= lx <= 26):
            if ly in (11, 17) or lx in (5, 12, 19, 26):
                return obs_dk
            if 13 <= ly <= 15 and (7 <= lx <= 10 or 21 <= lx <= 24):
                return fire_w if ly == 14 else fire_y
            return fire_o
        if 21 <= ly <= 27 and 13 <= lx <= 18:
            return fire_o if ly in (23, 25) else obs_dk
        b = _edge_bevel(lx, ly)
        if b > 0:
            return obs_hi
        if b < 0:
            return obs_dk
        return obs_lo if _hash(lx, ly, 201) < 95 else obs_mid

    def cracked_obsidian(lx: int, ly: int):
        d = abs((lx - ly) - ((_hash(lx // 2, ly // 2, 203) % 5) - 2))
        if d == 0 and 4 <= lx <= 27 and 4 <= ly <= 27:
            return fire_y if lx % 3 == 0 else fire_o
        if d == 1:
            return fire_dk
        b = _edge_bevel(lx, ly)
        if b > 0:
            return obs_hi
        if b < 0:
            return obs_dk
        return obs_mid if _hash(lx, ly, 205) > 100 else obs_lo

    def core_flame(lx: int, ly: int):
        d = max(abs(lx - 15.5), abs(ly - 15.5))
        if d < 5.0:
            return fire_w
        if d < 9.5:
            return fire_y
        if d < 13.0:
            return fire_o
        return fire_r

    def flame_wisp(lx: int, ly: int):
        if ly < 8:
            return fire_w if (lx + ly) % 3 == 0 else fire_y
        if ly < 17:
            return fire_y if _hash(lx, ly, 207) > 160 else fire_o
        if ly < 25:
            return fire_r if _hash(lx, ly, 209) > 110 else fire_o
        return fire_dk if _hash(lx, ly, 211) > 90 else obs_dk

    def ash_stone(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return obs_hi
        if b < 0:
            return obs_dk
        h = _hash(lx, ly, 213)
        return obs_hi if h > 215 else (obs_dk if h < 55 else obs_mid)

    def rune_ring_bronze(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return br_hi
        if b < 0:
            return br_lo
        if ly in (14, 15, 16, 17) and lx % 6 in (2, 3):
            return fire_y
        return br_mid if _hash(lx, ly, 215) > 75 else br_lo

    def cinder_wing(lx: int, ly: int):
        if lx <= 3 or ly <= 3:
            return obs_hi
        if lx >= 24 or ly >= 24:
            return fire_y if (lx + ly) % 3 == 0 else fire_o
        if (lx + ly) % 7 == 0:
            return fire_r
        return obs_lo if _hash(lx, ly, 217) > 110 else obs_dk

    def orb_core(lx: int, ly: int):
        d = ((lx - 15.5) ** 2 + (ly - 15.5) ** 2) ** 0.5
        if d < 5.5:
            return fire_w
        if d < 9.5:
            return fire_y
        if d < 12.5:
            return fire_o
        if d < 14.5:
            return br_hi
        return obs_dk

    def dark_ash(lx: int, ly: int):
        if _hash(lx, ly, 219) > 240:
            return fire_o
        return obs_dk if _hash(lx, ly, 221) < 150 else obs_lo

    def magma_vein(lx: int, ly: int):
        d1 = abs(lx - ly)
        d2 = abs((31 - lx) - ly)
        d = min(d1, d2)
        if d <= 1:
            return fire_w if d == 0 and lx % 3 == 0 else fire_y
        if d == 2:
            return fire_o
        if d == 3:
            return fire_dk
        return obs_dk

    def engraved_slate(lx: int, ly: int):
        if 12 <= lx <= 19 and 4 <= ly <= 27:
            if ly % 5 in (1, 2) and lx in (14, 15, 16, 17):
                return fire_y
            return obs_dk
        return ash_stone(lx, ly)

    def ember_sparks(lx: int, ly: int):
        h = _hash(lx // 2, ly // 2, 223)
        if h > 215:
            return fire_w
        if h > 165:
            return fire_y
        if h > 105:
            return fire_o
        return fire_dk

    tiles = [
        wisp_face, cracked_obsidian, core_flame, flame_wisp,
        ash_stone, rune_ring_bronze, cinder_wing, orb_core,
        dark_ash, magma_vein, engraved_slate, ember_sparks,
        rune_ring_bronze, cracked_obsidian, core_flame, dark_ash,
    ]
    for i, fn in enumerate(tiles):
        _fill_tile(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_pyromancer_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    robe_hi = _hex("#44403C")
    robe_mid = _hex("#292524")
    robe_lo = _hex("#1C1917")
    robe_dk = _hex("#0F0D0C")
    fire_w = _hex("#FEF3C7")
    fire_y = _hex("#F59E0B")
    fire_o = _hex("#EA580C")
    fire_r = _hex("#9A3412")
    rust_hi = _hex("#78716C")
    rust_mid = _hex("#57534E")
    rust_lo = _hex("#3B332E")
    br_hi = _hex("#D4AF37")
    br_mid = _hex("#B08D57")
    br_lo = _hex("#6B5328")
    wood_hi = _hex("#5C4033")
    wood_lo = _hex("#2E1D15")
    page_w = _hex("#E7DEC8")
    page_s = _hex("#C2B496")

    def cowl_face(lx: int, ly: int):
        # Deep shadowed hood recess + iron half-mask + blazing orange eyes
        if ly < 7 or lx < 4 or lx > 27:
            return robe_mid if (lx + ly) % 3 else robe_lo
        if 12 <= ly <= 16 and (7 <= lx <= 12 or 19 <= lx <= 24):
            if 13 <= ly <= 15 and (8 <= lx <= 11 or 20 <= lx <= 23):
                return fire_w if (lx in (9, 21) and ly == 14) else fire_y
            return fire_o
        if ly >= 20 and 6 <= lx <= 25:
            # Rusted iron lower face mask with vertical breather slits
            if lx in (10, 14, 17, 21) and 22 <= ly <= 28:
                return robe_dk
            return rust_hi if ly == 20 else (rust_lo if _hash(lx, ly, 301) < 90 else rust_mid)
        return robe_dk

    def charred_robe(lx: int, ly: int):
        if lx % 8 in (0, 1):
            return robe_dk
        if lx % 8 in (3, 4):
            return robe_hi
        if ly >= 26:
            return fire_o if (lx + ly) % 3 == 0 else fire_r
        return robe_lo if _hash(lx, ly, 303) < 110 else robe_mid

    def flame_trim_robe(lx: int, ly: int):
        if lx <= 3 or lx >= 28 or ly >= 26:
            return fire_y if (lx + ly) % 4 == 0 else (fire_o if (lx + ly) % 2 == 0 else br_hi)
        if 13 <= lx <= 18 and 4 <= ly <= 25:
            return fire_o if ly % 4 in (1, 2) else br_mid
        return charred_robe(lx, ly)

    def rusted_iron(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return rust_hi
        if b < 0:
            return robe_dk
        h = _hash(lx, ly, 305)
        if h > 215:
            return fire_r  # Rust patch
        return rust_lo if h < 85 else rust_mid

    def bronze_filigree(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return br_hi
        if b < 0:
            return br_lo
        if (lx + ly) % 6 == 0:
            return br_hi
        return br_mid if _hash(lx, ly, 307) > 85 else br_lo

    def scorched_wood(lx: int, ly: int):
        if lx % 5 == 0:
            return robe_dk
        if ly < 8 and _hash(lx, ly, 309) > 150:
            return fire_o
        return wood_hi if _hash(lx, ly, 311) > 120 else wood_lo

    def fire_crystal(lx: int, ly: int):
        d = max(abs(lx - 15.5), abs(ly - 15.5))
        if d < 5.0:
            return fire_w
        if d < 10.0:
            return fire_y
        if d < 13.5:
            return fire_o
        return fire_r

    def grimoire_cover(lx: int, ly: int):
        if lx < 3 or lx > 28 or ly < 3 or ly > 28:
            return bronze_filigree(lx, ly)
        if 11 <= lx <= 20 and 11 <= ly <= 20 and abs(lx - 15.5) + abs(ly - 15.5) <= 5.5:
            return fire_y if abs(lx - 15.5) + abs(ly - 15.5) <= 2.5 else fire_o
        return _hex("#451A03") if _hash(lx, ly, 313) > 90 else robe_lo

    def grimoire_pages(lx: int, ly: int):
        if ly % 4 == 1 and 5 <= lx <= 26 and _hash(lx, ly, 315) > 95:
            return fire_r if lx % 5 == 0 else robe_mid
        return page_w if _hash(lx, ly, 317) > 90 else page_s

    def chain_iron(lx: int, ly: int):
        if (lx % 6 in (1, 2, 3, 4)) and (ly % 6 in (0, 5)):
            return rust_hi
        if (ly % 6 in (1, 2, 3, 4)) and (lx % 6 in (1, 4)):
            return rust_mid
        return robe_dk

    def ember_mantle(lx: int, ly: int):
        if ly >= 22:
            return fire_w if (lx + ly) % 5 == 0 else (fire_y if ly >= 26 else fire_o)
        return rusted_iron(lx, ly)

    def ash_belt(lx: int, ly: int):
        if 12 <= ly <= 19:
            return br_hi if 12 <= lx <= 19 else wood_hi
        return charred_robe(lx, ly)

    tiles = [
        cowl_face, charred_robe, flame_trim_robe, rusted_iron,
        bronze_filigree, scorched_wood, fire_crystal, grimoire_cover,
        grimoire_pages, chain_iron, ember_mantle, ash_belt,
        fire_crystal, bronze_filigree, rusted_iron, charred_robe,
    ]
    for i, fn in enumerate(tiles):
        _fill_tile(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_wraith_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    veil_hi = _hex("#4C465E")
    veil_mid = _hex("#312E3B")
    veil_lo = _hex("#1E1B26")
    veil_dk = _hex("#110F17")
    porc_hi = _hex("#D8D4DF")
    porc_mid = _hex("#A8A2B5")
    porc_lo = _hex("#6B647A")
    gold_hi = _hex("#E5C158")
    gold_mid = _hex("#B08D57")
    gold_lo = _hex("#6E542D")
    soul_w = _hex("#ECFEFF")
    soul_c = _hex("#67E8F9")
    soul_b = _hex("#0891B2")
    soul_dk = _hex("#164E63")

    def wraith_face(lx: int, ly: int):
        # Cracked pale porcelain veil mask with haunting cyan-white eyes & tear streaks
        if lx < 4 or lx > 27 or ly < 4:
            return veil_lo
        if 12 <= ly <= 16 and (7 <= lx <= 12 or 19 <= lx <= 24):
            if ly in (12, 16) or lx in (7, 12, 19, 24):
                return veil_dk
            if 13 <= ly <= 15 and (8 <= lx <= 11 or 20 <= lx <= 23):
                return soul_w if (lx in (9, 21) and ly == 14) else soul_c
            return soul_b
        # Vertical tear/crack lines down cheeks
        if lx in (9, 22) and 17 <= ly <= 26:
            return soul_b if ly < 21 else veil_dk
        if abs(lx - 15.5) < 1.5 and 5 <= ly <= 11:
            return gold_hi  # Forehead hairline crown mark
        return porc_hi if _hash(lx, ly, 401) > 195 else (porc_lo if _hash(lx, ly, 403) < 60 else porc_mid)

    def phantom_robe(lx: int, ly: int):
        if lx % 8 in (0, 1):
            return veil_dk
        if lx % 8 in (3, 4):
            return veil_hi
        if ly >= 26:
            return soul_dk if (lx + ly) % 3 == 0 else veil_dk
        return veil_lo if _hash(lx, ly, 405) < 95 else veil_mid

    def sovereign_trim(lx: int, ly: int):
        if lx <= 3 or lx >= 28 or ly >= 27:
            return gold_hi if (lx + ly) % 3 != 0 else gold_mid
        if 14 <= lx <= 17 and 4 <= ly <= 24:
            return soul_c if ly % 6 in (2, 3) else gold_mid
        return phantom_robe(lx, ly)

    def broken_gold(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return gold_hi
        if b < 0:
            return gold_lo
        if (lx + ly) % 6 == 0:
            return gold_hi
        return gold_mid if _hash(lx, ly, 407) > 80 else gold_lo

    def spectral_core(lx: int, ly: int):
        d = max(abs(lx - 15.5), abs(ly - 15.5))
        if d < 5.0:
            return soul_w
        if d < 9.5:
            return soul_c
        if d < 13.0:
            return soul_b
        return soul_dk

    def ribcage_core(lx: int, ly: int):
        if ly % 6 in (1, 2) and 5 <= lx <= 26:
            return porc_mid if abs(lx - 15.5) > 3.5 else soul_c
        if 11 <= lx <= 20 and 6 <= ly <= 25:
            return soul_w if 14 <= lx <= 17 and 11 <= ly <= 18 else soul_b
        return veil_dk

    def tattered_wing(lx: int, ly: int):
        if ly < 5 or lx < 4:
            return gold_mid
        if ly >= 24 or lx >= 25:
            return soul_c if (lx + ly) % 4 == 0 else soul_dk
        if lx % 6 == 0:
            return veil_dk
        return veil_hi if _hash(lx, ly, 409) > 160 else veil_mid

    def bone_claw(lx: int, ly: int):
        if ly < 6:
            return veil_lo
        if ly > 25:
            return soul_w
        return porc_hi if lx < 16 else porc_lo

    def reliquary_orb(lx: int, ly: int):
        d = ((lx - 15.5) ** 2 + (ly - 15.5) ** 2) ** 0.5
        if d < 5.5:
            return soul_w
        if d < 9.5:
            return soul_c
        if d < 12.5:
            return soul_b
        if d < 14.5:
            return gold_hi
        return veil_dk

    def chain_gold(lx: int, ly: int):
        if (lx % 6 in (1, 2, 3, 4)) and (ly % 6 in (0, 5)):
            return gold_hi
        if (ly % 6 in (1, 2, 3, 4)) and (lx % 6 in (1, 4)):
            return gold_mid
        return veil_dk

    def void_shadow(lx: int, ly: int):
        if _hash(lx, ly, 411) > 240:
            return soul_c
        return veil_dk if _hash(lx, ly, 413) < 160 else veil_lo

    def veil_silk(lx: int, ly: int):
        if lx <= 2 or lx >= 29:
            return gold_mid
        if (lx + ly) % 5 == 0:
            return veil_hi
        return veil_mid if _hash(lx, ly, 415) > 100 else veil_lo

    tiles = [
        wraith_face, phantom_robe, sovereign_trim, broken_gold,
        spectral_core, ribcage_core, tattered_wing, bone_claw,
        reliquary_orb, chain_gold, void_shadow, veil_silk,
        spectral_core, broken_gold, phantom_robe, void_shadow,
    ]
    for i, fn in enumerate(tiles):
        _fill_tile(img, i % 4, i // 4, fn)
    img.save(out_path)


def main() -> None:
    out_dir = Path(__file__).resolve().parent.parent / "textures"
    out_dir.mkdir(parents=True, exist_ok=True)
    build_wisp_atlas(out_dir / "valthera_wisp_sentinel_128.png")
    build_pyromancer_atlas(out_dir / "valthera_cinder_pyromancer_128.png")
    build_wraith_atlas(out_dir / "valthera_ashen_wraith_matriarch_128.png")
    for nm in (
        "valthera_wisp_sentinel_128.png",
        "valthera_cinder_pyromancer_128.png",
        "valthera_ashen_wraith_matriarch_128.png",
    ):
        p = out_dir / nm
        im = Image.open(p)
        print(f"GENERATED {p.name} size={im.size} mode={im.mode} bytes={p.stat().st_size}")


if __name__ == "__main__":
    main()
