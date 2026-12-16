"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Pure Medieval Replacement Textures (V3+ 16-tile)
Replaces #06, #16, #21 with 100% pure Medieval High Fantasy Floor 1 creatures:
  #06 valthera_timber_bear_128.png          (Normal    · QUADRUPED_BEAST · Valthera Timber Bear)
  #16 valthera_mercenary_halberdier_128.png (Elite     · HUMANOID_MOB    · Ironbound Mercenary Halberdier)
  #21 valthera_armored_warbear_128.png      (Mini Boss · QUADRUPED_BEAST · Ironclad War-Bear)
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


def _fur(hi, mid, lo, dk, seed):
    def fn(lx: int, ly: int):
        if lx == 0 or ly == 0:
            return hi
        if lx == 31 or ly == 31:
            return dk
        h = _hash(lx // 2, (ly + (lx % 2)) // 3, seed)
        return hi if h > 195 else (lo if h < 70 else mid)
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


def build_timber_bear_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    br_hi, br_mid, br_lo, br_dk = _hex("#785138"), _hex("#573824"), _hex("#3B2416"), _hex("#21130B")
    tan_hi, tan_mid, tan_lo = _hex("#A68262"), _hex("#826144"), _hex("#5C422C")
    nose_dk = _hex("#171311")
    claw_w, claw_s = _hex("#ECE5D3"), _hex("#BDB49E")
    eye_a, eye_hi = _hex("#D97706"), _hex("#FDE68A")
    tng = _hex("#991B1B")

    def face(lx: int, ly: int):
        if 11 <= ly <= 15 and (5 <= lx <= 10 or 21 <= lx <= 26):
            if ly in (11, 15) or lx in (5, 10, 21, 26):
                return br_dk
            return eye_hi if (lx in (7, 24) and ly == 13) else eye_a
        if 12 <= lx <= 19 and 12 <= ly <= 25:
            return tan_mid if ly < 20 else tan_lo
        return _fur(br_hi, br_mid, br_lo, br_dk, 1101)(lx, ly)

    def scar_fur(lx: int, ly: int):
        d = abs((lx - ly) - 2)
        if d == 0 and 6 <= lx <= 25:
            return _hex("#9E786B")
        if d == 1:
            return br_dk
        return _fur(br_hi, br_mid, br_lo, br_dk, 1103)(lx, ly)

    def nose_fn(lx: int, ly: int):
        if (7 <= lx <= 11 or 20 <= lx <= 24) and 12 <= ly <= 18:
            return _hex("#080706")
        return nose_dk if _hash(lx, ly, 1105) < 180 else _hex("#2B231F")

    tiles = [
        face, _fur(br_hi, br_mid, br_lo, br_dk, 1107),
        _fur(tan_hi, tan_mid, tan_lo, br_dk, 1109), scar_fur,
        nose_fn, _fur(claw_w, claw_s, br_lo, br_dk, 1111),
        _plate(tng, _hex("#7F1D1D"), _hex("#450A0A"), br_dk, 1113), _fur(br_mid, br_lo, br_dk, br_dk, 1115),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_halberdier_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    st_hi, st_mid, st_lo, st_dk = _hex("#8C95A3"), _hex("#5B6370"), _hex("#393E47"), _hex("#1E2126")
    lth_hi, lth_mid, lth_lo, lth_dk = _hex("#6E543E"), _hex("#4F3B2B"), _hex("#33251A"), _hex("#1C140E")
    olv_hi, olv_mid, olv_lo = _hex("#596348"), _hex("#3F4733"), _hex("#262B1E")
    br_hi, br_mid, br_lo = _hex("#C9A24B"), _hex("#9A7B3E"), _hex("#5E481E")
    bl_hi, bl_mid, bl_lo = _hex("#E2E8F0"), _hex("#94A3B8"), _hex("#475569")
    oak_hi, oak_lo = _hex("#6E4F37"), _hex("#362519")
    skin_hi, skin_lo = _hex("#C99E7B"), _hex("#946B4D")
    plume = _hex("#8C2D23")

    def face(lx: int, ly: int):
        if ly < 10:
            return st_mid
        if 10 <= ly <= 18 and 6 <= lx <= 25:
            if 12 <= ly <= 15 and ((8 <= lx <= 12) or (19 <= lx <= 23)):
                if ly == 12:
                    return lth_dk
                return _hex("#1A1715") if lx in (10, 21) else _hex("#E5DEC9")
            return skin_hi if _hash(lx, ly, 1121) > 120 else skin_lo
        if ly >= 19:
            return st_mid if (lx + ly) % 4 else st_lo  # Chin/bevor guard
        return st_lo

    def blade(lx: int, ly: int):
        if lx <= 4 or lx >= 27 or ly <= 3:
            return bl_hi
        if 13 <= lx <= 18:
            return bl_lo
        return bl_mid if _hash(lx, ly, 1123) > 95 else bl_lo

    def cloak(lx: int, ly: int):
        if lx <= 2 or lx >= 29 or ly >= 27:
            return br_mid
        if lx % 8 in (0, 1):
            return olv_lo
        return olv_hi if lx % 8 in (3, 4) else olv_mid

    tiles = [
        face, _plate(st_hi, st_mid, st_lo, st_dk, 1125, br_hi),
        _plate(lth_hi, lth_mid, lth_lo, lth_dk, 1127, br_hi), cloak,
        _plate(br_hi, br_mid, br_lo, st_dk, 1129), blade,
        _plate(oak_hi, _hex("#523926"), oak_lo, lth_dk, 1131), _plate(plume, _hex("#6B1E17"), _hex("#3D0F0B"), lth_dk, 1133),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_warbear_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    fr_hi, fr_mid, fr_lo, fr_dk = _hex("#523E34"), _hex("#362822"), _hex("#211814"), _hex("#120D0B")
    st_hi, st_mid, st_lo, st_dk = _hex("#7D8796"), _hex("#4B5360"), _hex("#2D333D"), _hex("#171A21")
    br_hi, br_mid, br_lo = _hex("#D4AF37"), _hex("#A6833E"), _hex("#614B1F")
    cr_hi, cr_mid, cr_lo = _hex("#991B1B"), _hex("#731616"), _hex("#400B0B")
    claw_w, claw_s = _hex("#ECE5D3"), _hex("#BDB49E")
    eye_a, eye_hi = _hex("#F59E0B"), _hex("#FEF3C7")

    def face(lx: int, ly: int):
        if 11 <= ly <= 15 and (5 <= lx <= 10 or 21 <= lx <= 26):
            if ly in (11, 15) or lx in (5, 10, 21, 26):
                return fr_dk
            return eye_hi if (lx in (7, 24) and ly == 13) else eye_a
        return _fur(fr_hi, fr_mid, fr_lo, fr_dk, 1141)(lx, ly)

    def war_cloth(lx: int, ly: int):
        if lx <= 3 or lx >= 28 or ly >= 27:
            return br_hi if (lx + ly) % 3 else br_mid
        if lx % 7 in (0, 1):
            return cr_lo
        return cr_hi if lx % 7 in (3, 4) else cr_mid

    tiles = [
        face, _fur(fr_hi, fr_mid, fr_lo, fr_dk, 1143),
        _plate(st_hi, st_mid, st_lo, st_dk, 1145, br_hi), war_cloth,
        _plate(br_hi, br_mid, br_lo, st_dk, 1147), _fur(claw_w, claw_s, fr_lo, fr_dk, 1149),
        _plate(_hex("#6E503B"), _hex("#4A3425"), _hex("#2B1D14"), fr_dk, 1151, br_hi), _plate(_hex("#8C1D1D"), cr_mid, cr_lo, fr_dk, 1153),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def main() -> None:
    out_dir = Path(__file__).resolve().parent.parent / "textures"
    out_dir.mkdir(parents=True, exist_ok=True)
    build_timber_bear_atlas(out_dir / "valthera_timber_bear_128.png")
    build_halberdier_atlas(out_dir / "valthera_mercenary_halberdier_128.png")
    build_warbear_atlas(out_dir / "valthera_armored_warbear_128.png")
    for nm in (
        "valthera_timber_bear_128.png",
        "valthera_mercenary_halberdier_128.png",
        "valthera_armored_warbear_128.png",
    ):
        print(f"GENERATED {nm} bytes={(out_dir / nm).stat().st_size}")


if __name__ == "__main__":
    main()
