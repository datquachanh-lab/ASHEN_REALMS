"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Batch 6 Final 5 Medieval Models Textures
Pure Medieval High Fantasy 128x128 (4x4 = 16 tiles of 32x32):
  1. valthera_pebble_golem_128.png     (Normal         · HEAVY_CONSTRUCT · Rubble Sprite)
  2. valthera_ash_cultist_128.png      (Normal         · HUMANOID_MOB    · Acolyte of Ash)
  3. valthera_moss_sentinel_128.png    (Elite          · HEAVY_CONSTRUCT · Sanctuary Stone Sentinel)
  4. valthera_gilded_warhound_128.png  (Mini Boss      · QUADRUPED_BEAST · Blighted Maw Alpha)
  5. valthera_fallen_guardian_128.png  (World Guardian · HUMANOID_MOB    · The Fallen Guardian)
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


def _fill(img: Image.Image, tx: int, ty: int, painter) -> None:
    ox, oy = tx * 32, ty * 32
    px = img.load()
    for ly in range(32):
        for lx in range(32):
            px[ox + lx, oy + ly] = painter(lx, ly)


def _edge(lx: int, ly: int) -> int:
    if lx == 0 or ly == 0:
        return 1
    if lx == 31 or ly == 31:
        return -1
    return 0


def _stone(hi, mid, lo, dk, seed):
    def fn(lx: int, ly: int):
        if ly in (0, 15, 31) or (lx == 0 and ly < 16) or (lx == 16 and ly >= 16):
            return dk
        h = _hash(lx, ly, seed)
        return hi if h > 210 else (lo if h < 60 else mid)
    return fn


def _plate(hi, mid, lo, dk, seed, rivet=None):
    def fn(lx: int, ly: int):
        b = _edge(lx, ly)
        if b > 0:
            return hi
        if b < 0:
            return dk
        if rivet and lx in (4, 27) and ly in (4, 27):
            return rivet
        h = _hash(lx, ly, seed)
        return hi if h > 220 else (lo if h < 65 else mid)
    return fn


def build_pebble_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    sg_hi, sg_mid, sg_lo, sg_dk = _hex("#8C929E"), _hex("#6B7280"), _hex("#464B54"), _hex("#262930")
    ms_hi, ms_mid, ms_lo = _hex("#78A357"), _hex("#587A42"), _hex("#344D25")
    wd_hi, wd_lo = _hex("#6E4F37"), _hex("#3B281A")
    core_hi, core_lo = _hex("#FDE68A"), _hex("#D97706")

    def face(lx: int, ly: int):
        if 12 <= ly <= 17 and (6 <= lx <= 11 or 20 <= lx <= 25):
            return core_hi if (lx in (8, 9, 22, 23) and ly in (14, 15)) else sg_dk
        return _stone(sg_hi, sg_mid, sg_lo, sg_dk, 1001)(lx, ly)

    def moss_cobble(lx: int, ly: int):
        if _hash(lx // 2, ly // 2, 1003) < (180 - ly * 4):
            return ms_hi if (lx + ly) % 3 == 0 else ms_mid
        return _stone(sg_hi, sg_mid, sg_lo, sg_dk, 1005)(lx, ly)

    def core(lx: int, ly: int):
        d = max(abs(lx - 15.5), abs(ly - 15.5))
        return core_hi if d < 6 else (core_lo if d < 10 else sg_dk)

    tiles = [
        face, _stone(sg_hi, sg_mid, sg_lo, sg_dk, 1007), moss_cobble, core,
        _plate(wd_hi, _hex("#523926"), wd_lo, sg_dk, 1009), _stone(sg_mid, sg_lo, sg_dk, sg_dk, 1011),
        moss_cobble, _plate(ms_hi, ms_mid, ms_lo, sg_dk, 1013),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_cultist_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    rb_hi, rb_mid, rb_lo, rb_dk = _hex("#664C42"), _hex("#49352D"), _hex("#2E201B"), _hex("#1A120F")
    br_hi, br_mid, br_lo = _hex("#D4AF37"), _hex("#B08D57"), _hex("#6E542B")
    wd_hi, wd_lo = _hex("#6B4E37"), _hex("#362519")
    lan_hi, lan_lo = _hex("#FEF3C7"), _hex("#F59E0B")

    def face(lx: int, ly: int):
        if ly < 9 or lx < 4 or lx > 27:
            return rb_mid
        if 13 <= ly <= 16 and (7 <= lx <= 11 or 20 <= lx <= 24):
            return lan_lo if ly in (14, 15) else rb_dk
        return rb_dk

    def robe_trim(lx: int, ly: int):
        if lx <= 3 or lx >= 28 or ly >= 27:
            return br_hi if (lx + ly) % 3 else br_mid
        if lx % 8 in (0, 1):
            return rb_dk
        return rb_hi if lx % 8 in (3, 4) else rb_mid

    def lantern(lx: int, ly: int):
        if lx < 4 or lx > 27 or ly < 4 or ly > 27:
            return rb_dk
        return lan_hi if 10 <= lx <= 21 and 10 <= ly <= 21 else lan_lo

    tiles = [
        face, robe_trim, _plate(br_hi, br_mid, br_lo, rb_dk, 1021), _plate(wd_hi, _hex("#4F3826"), wd_lo, rb_dk, 1023),
        lantern, _plate(rb_hi, rb_mid, rb_lo, rb_dk, 1025), robe_trim, _plate(br_hi, br_mid, br_lo, rb_dk, 1027),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_sentinel_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    sg_hi, sg_mid, sg_lo, sg_dk = _hex("#7E8591"), _hex("#5B616B"), _hex("#3B3F47"), _hex("#202329")
    vn_hi, vn_mid, vn_lo = _hex("#65A30D"), _hex("#3F6212"), _hex("#253D0A")
    em_w, em_hi, em_lo = _hex("#D1FAE5"), _hex("#10B981"), _hex("#047857")
    br_hi, br_lo = _hex("#B8934A"), _hex("#6E5424")

    def face(lx: int, ly: int):
        if 13 <= ly <= 18 and (6 <= lx <= 12 or 19 <= lx <= 25):
            if ly in (13, 18) or lx in (6, 12, 19, 25):
                return sg_dk
            return em_w if (lx in (9, 22) and ly in (15, 16)) else em_hi
        return _stone(sg_hi, sg_mid, sg_lo, sg_dk, 1041)(lx, ly)

    def emerald_core(lx: int, ly: int):
        d = max(abs(lx - 15.5), abs(ly - 15.5))
        return em_w if d < 5 else (em_hi if d < 10 else (em_lo if d < 13 else sg_dk))

    def moss_stone(lx: int, ly: int):
        if _hash(lx // 2, ly // 2, 1043) < (195 - ly * 4):
            return vn_hi if (lx + ly) % 3 == 0 else vn_mid
        return _stone(sg_hi, sg_mid, sg_lo, sg_dk, 1045)(lx, ly)

    tiles = [
        face, _stone(sg_hi, sg_mid, sg_lo, sg_dk, 1047), moss_stone, emerald_core,
        _plate(br_hi, _hex("#8C6D32"), br_lo, sg_dk, 1049), _plate(vn_hi, vn_mid, vn_lo, sg_dk, 1051),
        _stone(sg_mid, sg_lo, sg_dk, sg_dk, 1053), moss_stone,
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_warhound_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    fr_hi, fr_mid, fr_lo, fr_dk = _hex("#4A3F3A"), _hex("#2E2623"), _hex("#1C1715"), _hex("#0F0C0B")
    st_hi, st_mid, st_lo, st_dk = _hex("#788394"), _hex("#475569"), _hex("#2D3642"), _hex("#171C24")
    rd_hi, rd_mid, rd_lo = _hex("#991B1B"), _hex("#7F1D1D"), _hex("#450A0A")
    gd_hi = _hex("#D4AF37")
    fang = _hex("#ECE5D3")
    eye = _hex("#EF4444")

    def face(lx: int, ly: int):
        if 11 <= ly <= 15 and (5 <= lx <= 10 or 21 <= lx <= 26):
            return eye if 12 <= ly <= 14 and lx not in (5, 10, 21, 26) else fr_dk
        return _plate(fr_hi, fr_mid, fr_lo, fr_dk, 1061)(lx, ly)

    tiles = [
        face, _plate(fr_hi, fr_mid, fr_lo, fr_dk, 1063),
        _plate(st_hi, st_mid, st_lo, st_dk, 1065, gd_hi), _plate(rd_hi, rd_mid, rd_lo, fr_dk, 1067, gd_hi),
        _plate(gd_hi, _hex("#9A7B3E"), _hex("#5E481E"), fr_dk, 1069), _plate(fang, _hex("#C4BCAA"), fr_lo, fr_dk, 1071),
        _plate(st_hi, st_mid, st_lo, st_dk, 1073, gd_hi), _plate(rd_hi, rd_mid, rd_lo, fr_dk, 1075),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_guardian_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    st_hi, st_mid, st_lo, st_dk = _hex("#6E7787"), _hex("#424854"), _hex("#262A33"), _hex("#14161C")
    gd_w, gd_hi, gd_mid, gd_lo = _hex("#FEF08A"), _hex("#E5C158"), _hex("#B8934A"), _hex("#6E5320")
    cr_hi, cr_mid, cr_lo = _hex("#991B1B"), _hex("#6E1414"), _hex("#3B0A0A")
    bl_hi, bl_mid, bl_lo = _hex("#F1F5F9"), _hex("#94A3B8"), _hex("#475569")

    def face(lx: int, ly: int):
        if 14 <= lx <= 17 and 2 <= ly <= 29:
            return gd_hi
        if 12 <= ly <= 18 and 4 <= lx <= 27:
            if ly in (14, 15) and ((7 <= lx <= 12) or (19 <= lx <= 24)):
                return gd_w if (lx in (9, 22) and ly == 14) else _hex("#F59E0B")
            return st_dk
        return _plate(st_hi, st_mid, st_lo, st_dk, 1081, gd_hi)(lx, ly)

    def solar_chest(lx: int, ly: int):
        d = ((lx - 15.5) ** 2 + (ly - 15.5) ** 2) ** 0.5
        if d < 4.5:
            return gd_w
        if d < 8.0:
            return _hex("#F59E0B") if (lx + ly) % 2 == 0 else gd_hi
        if d < 12.5 and (lx in (14, 15, 16, 17) or ly in (14, 15, 16, 17) or abs(abs(lx - 15.5) - abs(ly - 15.5)) < 1.5):
            return gd_hi
        return _plate(st_hi, st_mid, st_lo, st_dk, 1083, gd_hi)(lx, ly)

    def royal_cape(lx: int, ly: int):
        if lx <= 3 or lx >= 28 or ly >= 27:
            return gd_hi if (lx + ly) % 3 else gd_mid
        if lx % 8 in (0, 1):
            return cr_lo
        return cr_hi if lx % 8 in (3, 4) else cr_mid

    def solar_blade(lx: int, ly: int):
        if lx <= 3 or lx >= 28:
            return bl_hi
        if 13 <= lx <= 18 and 3 <= ly <= 28:
            return gd_w if ly % 6 in (1, 2) else gd_hi
        return bl_mid if _hash(lx, ly, 1085) > 90 else bl_lo

    def tower_shield(lx: int, ly: int):
        if lx < 4 or lx > 27 or ly < 4 or ly > 27:
            return gd_hi if (lx + ly) % 3 else gd_mid
        return solar_chest(lx, ly)

    tiles = [
        face, _plate(st_hi, st_mid, st_lo, st_dk, 1087, gd_hi),
        _plate(gd_hi, gd_mid, gd_lo, st_dk, 1089, gd_w), royal_cape,
        solar_chest, solar_blade, tower_shield, _plate(cr_hi, cr_mid, cr_lo, st_dk, 1091, gd_hi),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def main() -> None:
    out_dir = Path(__file__).resolve().parent.parent / "textures"
    out_dir.mkdir(parents=True, exist_ok=True)
    build_pebble_atlas(out_dir / "valthera_pebble_golem_128.png")
    build_cultist_atlas(out_dir / "valthera_ash_cultist_128.png")
    build_sentinel_atlas(out_dir / "valthera_moss_sentinel_128.png")
    build_warhound_atlas(out_dir / "valthera_gilded_warhound_128.png")
    build_guardian_atlas(out_dir / "valthera_fallen_guardian_128.png")
    for nm in (
        "valthera_pebble_golem_128.png",
        "valthera_ash_cultist_128.png",
        "valthera_moss_sentinel_128.png",
        "valthera_gilded_warhound_128.png",
        "valthera_fallen_guardian_128.png",
    ):
        print(f"GENERATED {nm} bytes={(out_dir / nm).stat().st_size}")


if __name__ == "__main__":
    main()
