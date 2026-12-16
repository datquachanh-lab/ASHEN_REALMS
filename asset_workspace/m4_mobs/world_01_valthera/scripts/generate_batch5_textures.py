"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Batch 5 Medieval Wilderness Beasts Textures
Pure Medieval High Fantasy 128x128 (4x4 = 16 tiles of 32x32):
  1. valthera_moss_crawler_128.png   (Normal · QUADRUPED_BEAST · Mossback Crawler)
  2. valthera_scavenger_crow_128.png (Normal · FLOATING_SPIRIT · Iron-Beak Raven)
  3. valthera_rotting_hound_128.png  (Normal · QUADRUPED_BEAST · Crypt Stray Hound)
  4. valthera_rusted_rat_128.png     (Normal · QUADRUPED_BEAST · Trench Mire Rat)
  5. valthera_briar_stalker_128.png  (Elite  · QUADRUPED_BEAST · Briarfang Alpha)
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


def _fur(hi, mid, lo, dk, seed):
    def fn(lx: int, ly: int):
        if lx == 0 or ly == 0:
            return hi
        if lx == 31 or ly == 31:
            return dk
        h = _hash(lx // 2, (ly + (lx % 2)) // 3, seed)
        return hi if h > 195 else (lo if h < 70 else mid)
    return fn


def build_crawler_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    st_hi, st_mid, st_lo, st_dk = _hex("#787E87"), _hex("#575B62"), _hex("#393C42"), _hex("#1E2024")
    ms_hi, ms_mid, ms_lo = _hex("#6B964E"), _hex("#4B6B3C"), _hex("#2D4223")
    ch_hi, ch_mid, ch_lo = _hex("#544B40"), _hex("#3B342C"), _hex("#211D18")
    eye = _hex("#84CC16")

    def face(lx: int, ly: int):
        if 11 <= ly <= 16 and (5 <= lx <= 10 or 21 <= lx <= 26):
            return eye if 12 <= ly <= 15 and lx not in (5, 10, 21, 26) else st_dk
        return _fur(ch_hi, ch_mid, ch_lo, st_dk, 901)(lx, ly)

    def moss_stone(lx: int, ly: int):
        if _hash(lx // 2, ly // 2, 903) < (190 - ly * 4):
            return ms_hi if (lx + ly) % 3 == 0 else (ms_lo if _hash(lx, ly, 905) < 80 else ms_mid)
        return _fur(st_hi, st_mid, st_lo, st_dk, 907)(lx, ly)

    tiles = [
        face, moss_stone, _fur(ms_hi, ms_mid, ms_lo, st_dk, 909), _fur(ch_hi, ch_mid, ch_lo, st_dk, 911),
        _fur(st_hi, st_mid, st_lo, st_dk, 913), _fur(_hex("#D6C7A9"), _hex("#A89A7E"), ch_lo, st_dk, 915),
        moss_stone, _fur(ch_mid, ch_lo, st_dk, st_dk, 917),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_raven_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    bk_hi, bk_mid, bk_lo, bk_dk = _hex("#3B4252"), _hex("#1F242D"), _hex("#14171F"), _hex("#0B0D12")
    ir_hi, ir_mid, ir_lo = _hex("#CBD5E1"), _hex("#9CA3AF"), _hex("#4B5563")
    eye = _hex("#FBBF24")

    def face(lx: int, ly: int):
        if 10 <= ly <= 15 and (5 <= lx <= 10 or 21 <= lx <= 26):
            return eye if 11 <= ly <= 14 and lx not in (5, 10, 21, 26) else bk_dk
        return _fur(bk_hi, bk_mid, bk_lo, bk_dk, 921)(lx, ly)

    def feather(lx: int, ly: int):
        if ly >= 25 and lx % 5 in (1, 2, 3):
            return bk_hi
        if lx % 6 == 0:
            return bk_dk
        return bk_mid if _hash(lx, ly, 923) > 100 else bk_lo

    tiles = [
        face, feather, _fur(bk_hi, bk_mid, bk_lo, bk_dk, 925), _fur(ir_hi, ir_mid, ir_lo, bk_dk, 927),
        feather, _fur(_hex("#525866"), bk_hi, bk_mid, bk_dk, 929), _fur(ir_hi, ir_mid, ir_lo, bk_dk, 931), feather,
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_hound_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    sk_hi, sk_mid, sk_lo, sk_dk = _hex("#6B7280"), _hex("#4B5563"), _hex("#2F3540"), _hex("#191C22")
    bn_hi, bn_mid, bn_lo = _hex("#E2DCD0"), _hex("#C7C1B2"), _hex("#8C8678")
    lth_hi, lth_lo = _hex("#5C4230"), _hex("#2E1F16")
    eye = _hex("#D97706")

    def face(lx: int, ly: int):
        if 11 <= ly <= 15 and (5 <= lx <= 10 or 21 <= lx <= 26):
            return eye if 12 <= ly <= 14 and lx not in (5, 10, 21, 26) else sk_dk
        return _fur(sk_hi, sk_mid, sk_lo, sk_dk, 941)(lx, ly)

    def rib_pelt(lx: int, ly: int):
        if ly % 6 in (1, 2) and 5 <= lx <= 26:
            return bn_hi if ly % 6 == 1 else bn_mid
        return _fur(sk_hi, sk_mid, sk_lo, sk_dk, 943)(lx, ly)

    tiles = [
        face, _fur(sk_hi, sk_mid, sk_lo, sk_dk, 945), rib_pelt, _fur(bn_hi, bn_mid, bn_lo, sk_dk, 947),
        _fur(lth_hi, lth_lo, sk_dk, sk_dk, 949), _fur(sk_mid, sk_lo, sk_dk, sk_dk, 951),
        _fur(bn_hi, bn_mid, bn_lo, sk_dk, 953), rib_pelt,
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_rat_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    rt_hi, rt_mid, rt_lo, rt_dk = _hex("#736B5E"), _hex("#524B42"), _hex("#36312B"), _hex("#1E1B18")
    tl_hi, tl_lo = _hex("#9E7872"), _hex("#6E4F4B")
    tooth = _hex("#ECE5D3")
    eye = _hex("#DC2626")

    def face(lx: int, ly: int):
        if 10 <= ly <= 14 and (5 <= lx <= 10 or 21 <= lx <= 26):
            return eye if 11 <= ly <= 13 and lx not in (5, 10, 21, 26) else rt_dk
        return _fur(rt_hi, rt_mid, rt_lo, rt_dk, 961)(lx, ly)

    tiles = [
        face, _fur(rt_hi, rt_mid, rt_lo, rt_dk, 963), _fur(tl_hi, tl_lo, rt_lo, rt_dk, 965),
        _fur(tooth, _hex("#CFC7B4"), rt_lo, rt_dk, 967), _fur(rt_mid, rt_lo, rt_dk, rt_dk, 969),
        _fur(tl_hi, tl_lo, rt_lo, rt_dk, 971), _fur(rt_hi, rt_mid, rt_lo, rt_dk, 973), _fur(tooth, tooth, rt_lo, rt_dk, 975),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_briar_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    fr_hi, fr_mid, fr_lo, fr_dk = _hex("#4B5160"), _hex("#2C303A"), _hex("#1D2028"), _hex("#111318")
    ms_hi, ms_mid, ms_lo = _hex("#6B964E"), _hex("#4C6B3C"), _hex("#2C4222")
    th_hi, th_lo = _hex("#6B523E"), _hex("#3A2B1F")
    eye = _hex("#22C55E")
    eye_hi = _hex("#BBF7D0")
    fang = _hex("#ECE5D3")

    def face(lx: int, ly: int):
        if 11 <= ly <= 15 and (5 <= lx <= 10 or 21 <= lx <= 26):
            if ly in (11, 15) or lx in (5, 10, 21, 26):
                return fr_dk
            return eye_hi if (lx in (7, 24) and ly == 13) else eye
        return _fur(fr_hi, fr_mid, fr_lo, fr_dk, 981)(lx, ly)

    def moss_thorn(lx: int, ly: int):
        if (lx + ly) % 7 == 0:
            return th_hi
        if _hash(lx // 2, ly // 2, 983) > 100:
            return ms_hi if (lx + ly) % 3 == 0 else ms_mid
        return ms_lo

    tiles = [
        face, _fur(fr_hi, fr_mid, fr_lo, fr_dk, 985), moss_thorn, _fur(_hex("#7D8596"), fr_hi, fr_mid, fr_dk, 987),
        _fur(th_hi, th_lo, fr_dk, fr_dk, 989), _fur(fang, _hex("#C4BCAA"), fr_lo, fr_dk, 991),
        moss_thorn, _fur(fr_mid, fr_lo, fr_dk, fr_dk, 993),
    ] * 2
    for i, fn in enumerate(tiles):
        _fill(img, i % 4, i // 4, fn)
    img.save(out_path)


def main() -> None:
    out_dir = Path(__file__).resolve().parent.parent / "textures"
    out_dir.mkdir(parents=True, exist_ok=True)
    build_crawler_atlas(out_dir / "valthera_moss_crawler_128.png")
    build_raven_atlas(out_dir / "valthera_scavenger_crow_128.png")
    build_hound_atlas(out_dir / "valthera_rotting_hound_128.png")
    build_rat_atlas(out_dir / "valthera_rusted_rat_128.png")
    build_briar_atlas(out_dir / "valthera_briar_stalker_128.png")
    for nm in (
        "valthera_moss_crawler_128.png",
        "valthera_scavenger_crow_128.png",
        "valthera_rotting_hound_128.png",
        "valthera_rusted_rat_128.png",
        "valthera_briar_stalker_128.png",
    ):
        print(f"GENERATED {nm} bytes={(out_dir / nm).stat().st_size}")


if __name__ == "__main__":
    main()
