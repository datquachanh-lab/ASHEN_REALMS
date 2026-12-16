"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Batch 4 Medieval Soldiers & Ranged Textures
Pure Medieval High Fantasy 128x128 (4x4 = 16 tiles of 32x32):
  1. valthera_fallen_militia_128.png       (Normal · HUMANOID_MOB · Fallen Valthera Militia)
  2. valthera_hollow_archer_128.png        (Normal · HUMANOID_MOB · Watchtower Skirmisher)
  3. valthera_hollow_sharpshooter_128.png  (Elite  · HUMANOID_MOB · Gale-Eye Arbalist)
  4. valthera_runic_warden_corrupt_128.png (Elite  · HUMANOID_MOB · Shattered Banneret)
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


def _edge(lx: int, ly: int) -> int:
    if lx == 0 or ly == 0:
        return 1
    if lx == 31 or ly == 31:
        return -1
    return 0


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
        return hi if h > 225 else (lo if h < 70 else mid)
    return fn


def _cloth(hi, mid, lo, seed, trim=None):
    def fn(lx: int, ly: int):
        if trim and (lx <= 2 or lx >= 29 or ly >= 28):
            return trim
        if lx % 8 in (0, 1):
            return lo
        if lx % 8 in (3, 4):
            return hi
        return lo if _hash(lx, ly, seed) < 85 else mid
    return fn


def _wood(hi, mid, lo, seed):
    def fn(lx: int, ly: int):
        if lx % 5 == 0:
            return lo
        return hi if _hash(lx, ly, seed) > 165 else mid
    return fn


def build_militia_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    st_hi, st_mid, st_lo, st_dk = _hex("#8C95A3"), _hex("#6C737F"), _hex("#474C54"), _hex("#272A30")
    lth_hi, lth_mid, lth_lo, lth_dk = _hex("#695240"), _hex("#4E3D2F"), _hex("#33271E"), _hex("#1E1711")
    tab_hi, tab_mid, tab_lo = _hex("#435A75"), _hex("#2E4057"), _hex("#1D2A3A")
    oak_hi, oak_mid, oak_lo = _hex("#78563A"), _hex("#593E28"), _hex("#382618")
    br_hi = _hex("#B8934A")
    eye = _hex("#D97706")

    def face(lx: int, ly: int):
        if ly < 10:
            return st_mid if (lx + ly) % 5 else st_lo
        if 11 <= ly <= 17 and 5 <= lx <= 26:
            if ly in (13, 14) and ((8 <= lx <= 11) or (20 <= lx <= 23)):
                return eye
            return st_dk
        if 14 <= lx <= 17 and 10 <= ly <= 25:
            return st_hi
        return st_lo if _hash(lx, ly, 801) < 110 else st_mid

    def buckler(lx: int, ly: int):
        if lx < 3 or lx > 28 or ly < 3 or ly > 28:
            return st_mid if (lx + ly) % 3 else st_hi
        if 12 <= lx <= 19 and 12 <= ly <= 19:
            return st_hi if (lx + ly) % 2 else st_mid
        return _wood(oak_hi, oak_mid, oak_lo, 803)(lx, ly)

    def blade(lx: int, ly: int):
        if lx <= 3 or lx >= 28:
            return _hex("#CBD5E1")
        if 14 <= lx <= 17:
            return st_lo
        return st_mid if _hash(lx, ly, 805) > 90 else st_lo

    tiles = [
        face, _plate(st_hi, st_mid, st_lo, st_dk, 807, br_hi),
        _plate(lth_hi, lth_mid, lth_lo, lth_dk, 809, st_hi), _cloth(tab_hi, tab_mid, tab_lo, 811, br_hi),
        buckler, blade, _wood(oak_hi, oak_mid, oak_lo, 813), _plate(br_hi, _hex("#8C6D32"), lth_lo, lth_dk, 815),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill_tile(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_archer_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    gr_hi, gr_mid, gr_lo, gr_dk = _hex("#4B6349"), _hex("#364935"), _hex("#233022"), _hex("#141C14")
    lth_hi, lth_mid, lth_lo, lth_dk = _hex("#6E543E"), _hex("#523E2D"), _hex("#36281C"), _hex("#211810")
    wd_hi, wd_mid, wd_lo = _hex("#855E3E"), _hex("#63442A"), _hex("#3D2918")
    fletch = _hex("#E5DEC9")
    st_hi = _hex("#B0B7C3")
    eye = _hex("#F59E0B")

    def face(lx: int, ly: int):
        if ly < 9 or lx < 4 or lx > 27:
            return gr_lo
        if 12 <= ly <= 16 and ((7 <= lx <= 11) or (20 <= lx <= 24)):
            return eye if ly in (13, 14) else gr_dk
        if ly >= 19:
            return lth_mid if (lx + ly) % 4 else lth_lo
        return gr_dk

    def quiver(lx: int, ly: int):
        if ly < 7:
            return fletch if lx % 4 in (1, 2) else lth_dk
        return _plate(lth_hi, lth_mid, lth_lo, lth_dk, 821)(lx, ly)

    tiles = [
        face, _cloth(gr_hi, gr_mid, gr_lo, 823, lth_hi),
        _plate(lth_hi, lth_mid, lth_lo, lth_dk, 825, _hex("#B8934A")), _wood(wd_hi, wd_mid, wd_lo, 827),
        quiver, _plate(st_hi, _hex("#78808C"), _hex("#474C54"), lth_dk, 829),
        _cloth(fletch, _hex("#BDB49E"), _hex("#8C8370"), 831), _plate(gr_hi, gr_mid, gr_lo, gr_dk, 833),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill_tile(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_arbalist_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    lth_hi, lth_mid, lth_lo, lth_dk = _hex("#735A46"), _hex("#574434"), _hex("#3A2D22"), _hex("#211912")
    br_hi, br_mid, br_lo, br_dk = _hex("#D4AF37"), _hex("#B08D57"), _hex("#785B24"), _hex("#473513")
    st_hi, st_mid, st_lo, st_dk = _hex("#94A3B8"), _hex("#64748B"), _hex("#3F4854"), _hex("#1E242B")
    cl_hi, cl_mid, cl_lo = _hex("#3B5249"), _hex("#273832"), _hex("#182420")
    eye = _hex("#F59E0B")

    def face(lx: int, ly: int):
        if ly < 10:
            return st_mid
        if 12 <= ly <= 16 and 4 <= lx <= 27:
            if ly in (13, 14) and ((7 <= lx <= 11) or (20 <= lx <= 24)):
                return eye
            return st_dk
        if 14 <= lx <= 17 and 10 <= ly <= 28:
            return br_hi
        return st_lo if _hash(lx, ly, 841) < 95 else st_mid

    tiles = [
        face, _plate(lth_hi, lth_mid, lth_lo, lth_dk, 843, br_hi),
        _plate(br_hi, br_mid, br_lo, br_dk, 845, _hex("#FEF08A")), _plate(st_hi, st_mid, st_lo, st_dk, 847, br_hi),
        _cloth(cl_hi, cl_mid, cl_lo, 849, br_mid), _wood(_hex("#7D5638"), _hex("#593C26"), _hex("#362315"), 851),
        _plate(_hex("#CBD5E1"), st_hi, st_mid, st_dk, 853), _plate(lth_mid, lth_lo, lth_dk, st_dk, 855),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill_tile(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_banneret_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    st_hi, st_mid, st_lo, st_dk = _hex("#788191"), _hex("#525866"), _hex("#343842"), _hex("#1C1E24")
    gd_hi, gd_mid, gd_lo, gd_dk = _hex("#E5C158"), _hex("#D4AF37"), _hex("#8C6D24"), _hex("#4F3C12")
    bn_hi, bn_mid, bn_lo = _hex("#9A3412"), _hex("#7C2D12"), _hex("#4D1A09")
    eye = _hex("#F59E0B")

    def face(lx: int, ly: int):
        if 14 <= lx <= 17 and 2 <= ly <= 29:
            return gd_hi
        if 12 <= ly <= 17 and 4 <= lx <= 27:
            if ly in (14, 15) and ((7 <= lx <= 11) or (20 <= lx <= 24)):
                return eye
            return st_dk
        return _plate(st_hi, st_mid, st_lo, st_dk, 861, gd_hi)(lx, ly)

    def banner_cloth(lx: int, ly: int):
        if lx <= 3 or lx >= 28 or ly <= 2:
            return gd_hi if (lx + ly) % 3 else gd_mid
        if abs(lx - 15.5) + abs(ly - 14) <= 6.5 and abs(lx - 15.5) + abs(ly - 14) >= 4.0:
            return gd_hi  # Golden Valthera Crest!
        if 14 <= lx <= 17 and 11 <= ly <= 17:
            return gd_mid
        return _cloth(bn_hi, bn_mid, bn_lo, 863)(lx, ly)

    def chest_rune(lx: int, ly: int):
        if abs(lx - 15.5) + abs(ly - 15.5) in (6.0, 7.0):
            return gd_hi
        if 14 <= lx <= 17 and 9 <= ly <= 22:
            return gd_mid
        return _plate(st_hi, st_mid, st_lo, st_dk, 865, gd_hi)(lx, ly)

    tiles = [
        face, _plate(st_hi, st_mid, st_lo, st_dk, 867, gd_hi),
        _plate(gd_hi, gd_mid, gd_lo, gd_dk, 869, _hex("#FEF08A")), banner_cloth,
        chest_rune, _wood(_hex("#6B4E37"), _hex("#4A3525"), _hex("#2B1E14"), 871),
        _plate(_hex("#CBD5E1"), st_hi, st_lo, st_dk, 873), _cloth(bn_hi, bn_mid, bn_lo, 875, gd_mid),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill_tile(img, i % 4, i // 4, fn)
    img.save(out_path)


def main() -> None:
    out_dir = Path(__file__).resolve().parent.parent / "textures"
    out_dir.mkdir(parents=True, exist_ok=True)
    build_militia_atlas(out_dir / "valthera_fallen_militia_128.png")
    build_archer_atlas(out_dir / "valthera_hollow_archer_128.png")
    build_arbalist_atlas(out_dir / "valthera_hollow_sharpshooter_128.png")
    build_banneret_atlas(out_dir / "valthera_runic_warden_corrupt_128.png")
    for nm in (
        "valthera_fallen_militia_128.png",
        "valthera_hollow_archer_128.png",
        "valthera_hollow_sharpshooter_128.png",
        "valthera_runic_warden_corrupt_128.png",
    ):
        p = out_dir / nm
        print(f"GENERATED {p.name} bytes={p.stat().st_size}")


if __name__ == "__main__":
    main()
