"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Batch 3 Medieval Mob Textures (V3 16-tile)
Pure Medieval High Fantasy palette (steel, leather, coarse fur, wood, cloth, ivory, iron):
  1. valthera_starving_brigand_128.png   (Normal    · HUMANOID_MOB    · Ashen Road Brigand)
  2. valthera_ash_boar_128.png           (Normal    · QUADRUPED_BEAST · Iron-Tusk Boar)
  3. valthera_crimson_executioner_128.png(Mini Boss · HUMANOID_MOB    · Dreadlord Varek Executioner)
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


def build_brigand_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    skin_hi = _hex("#C99E7B")
    skin_lo = _hex("#9E7454")
    lth_hi = _hex("#785E47")
    lth_mid = _hex("#5C4938")
    lth_lo = _hex("#3E3024")
    lth_dk = _hex("#261D15")
    scf_hi = _hex("#9B3A32")
    scf_mid = _hex("#7B2D26")
    scf_lo = _hex("#4F1B16")
    lin_hi = _hex("#B8AD99")
    lin_lo = _hex("#8C816E")
    st_hi = _hex("#B0B7C3")
    st_mid = _hex("#7E8591")
    st_lo = _hex("#4B515C")
    st_dk = _hex("#272B33")
    rust = _hex("#8C4A2B")
    br_hi = _hex("#C49E4F")
    br_lo = _hex("#785B24")

    def brigand_face(lx: int, ly: int):
        # Hood shadow top, weathered skin eyes, crimson bandana covering nose & mouth!
        if ly < 8:
            return lth_lo if (lx + ly) % 3 else lth_dk
        if 8 <= ly <= 17:
            if 11 <= ly <= 14 and (6 <= lx <= 11 or 20 <= lx <= 25):
                if ly == 11:
                    return lth_dk  # Angry brow
                if (lx in (8, 9) or lx in (22, 23)) and ly in (12, 13):
                    return _hex("#1E1B18")
                return _hex("#E5DEC9")
            return skin_hi if _hash(lx, ly, 501) > 130 else skin_lo
        # Crimson bandana mask below eyes
        if ly in (18, 19):
            return scf_hi if lx % 4 != 0 else scf_lo
        if (lx + ly) % 7 == 0:
            return scf_lo
        return scf_mid if _hash(lx, ly, 503) > 90 else scf_lo

    def leather_tunic(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return lth_hi
        if b < 0:
            return lth_dk
        if lx in (14, 15, 16, 17) and ly % 4 in (1, 2):
            return lth_dk  # Laced chest cord
        if lx in (3, 28) and ly % 6 == 2:
            return br_hi  # Stitching / studs
        return lth_lo if _hash(lx, ly, 505) < 85 else lth_mid

    def crimson_scarf(lx: int, ly: int):
        if lx % 7 in (0, 1):
            return scf_lo
        if lx % 7 in (3, 4):
            return scf_hi
        if ly >= 28 and (lx + _hash(lx, 0, 507)) % 3 == 0:
            return lth_dk  # Tattered fray
        return scf_mid

    def patched_linen(lx: int, ly: int):
        if lx % 6 == 0 or ly % 6 == 0:
            return lin_lo
        return lin_hi if _hash(lx, ly, 509) > 95 else lin_lo

    def studded_pad(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return lth_hi
        if b < 0:
            return lth_dk
        if lx in (6, 15, 25) and ly in (6, 15, 25):
            return st_hi  # Iron studs
        return lth_lo if _hash(lx, ly, 511) < 95 else lth_mid

    def rusted_blade(lx: int, ly: int):
        if lx <= 3 or lx >= 28:
            return st_hi
        if _hash(lx, ly, 513) > 205:
            return rust  # Battle rust
        if 14 <= lx <= 17 and 4 <= ly <= 26:
            return st_lo
        return st_mid if _hash(lx, ly, 515) > 85 else st_lo

    def belt_pouch(lx: int, ly: int):
        if 11 <= ly <= 20:
            if 13 <= lx <= 18:
                return br_hi if ly in (12, 13, 18, 19) else br_lo
            return lth_dk if ly in (11, 20) else lth_lo
        return leather_tunic(lx, ly)

    def dark_boots(lx: int, ly: int):
        if ly <= 4:
            return lth_hi  # Boot cuff
        if ly >= 26:
            return st_dk  # Muddy sole
        return lth_dk if _hash(lx, ly, 517) < 120 else lth_lo

    def wood_handle(lx: int, ly: int):
        if ly % 5 == 0:
            return lth_dk
        return _hex("#6B4F35") if _hash(lx, ly, 519) > 100 else lth_lo

    def dark_iron(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return st_hi
        if b < 0:
            return st_dk
        return st_lo if _hash(lx, ly, 521) < 100 else st_mid

    tiles = [
        brigand_face, leather_tunic, crimson_scarf, patched_linen,
        studded_pad, rusted_blade, belt_pouch, dark_boots,
        wood_handle, dark_iron, leather_tunic, crimson_scarf,
        patched_linen, studded_pad, dark_boots, belt_pouch,
    ]
    for i, fn in enumerate(tiles):
        _fill_tile(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_boar_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    hide_hi = _hex("#6B5242")
    hide_mid = _hex("#4A372B")
    hide_lo = _hex("#30231B")
    hide_dk = _hex("#1C140F")
    bris_hi = _hex("#3A322E")
    bris_lo = _hex("#1A1614")
    mud_hi = _hex("#786552")
    mud_lo = _hex("#544537")
    tusk_w = _hex("#E6DBC3")
    tusk_m = _hex("#C9BA9B")
    tusk_lo = _hex("#948466")
    snout_hi = _hex("#7D5B52")
    snout_lo = _hex("#4E352E")
    eye_a = _hex("#D97706")
    eye_hi = _hex("#FDE68A")
    hoof_dk = _hex("#171514")

    def boar_face(lx: int, ly: int):
        if ly < 8:
            return bris_lo if (lx + ly) % 3 else hide_lo
        if 11 <= ly <= 15 and (5 <= lx <= 10 or 21 <= lx <= 26):
            if ly == 11 or ly == 15 or lx in (5, 10, 21, 26):
                return hide_dk
            if (lx == 7 and ly == 13) or (lx == 24 and ly == 13):
                return eye_hi
            return eye_a
        if 14 <= lx <= 17 and 10 <= ly <= 22:
            return hide_hi
        return hide_mid if _hash(lx, ly, 601) > 95 else hide_lo

    def coarse_hide(lx: int, ly: int):
        h = _hash(lx // 2, (ly + (lx % 2)) // 3, 603)
        if ly == 0 or lx == 0:
            return hide_hi
        if ly == 31 or lx == 31:
            return hide_dk
        return hide_hi if h > 195 else (hide_lo if h < 75 else hide_mid)

    def dorsal_bristle(lx: int, ly: int):
        if ly < 7:
            return hide_hi if (lx + ly) % 4 == 0 else bris_hi
        return bris_lo if _hash(lx, ly // 2, 605) < 140 else bris_hi

    def muddy_belly(lx: int, ly: int):
        h = _hash(lx // 2, ly // 2, 607)
        return mud_hi if h > 155 else (hide_lo if h < 65 else mud_lo)

    def boar_snout(lx: int, ly: int):
        if (7 <= lx <= 12 or 19 <= lx <= 24) and 11 <= ly <= 20:
            return hide_dk  # Large boar nostrils
        b = _edge_bevel(lx, ly)
        if b > 0:
            return snout_hi
        if b < 0:
            return hide_dk
        return snout_lo if _hash(lx, ly, 609) < 110 else snout_hi

    def ivory_tusk(lx: int, ly: int):
        if ly < 6:
            return tusk_lo
        if ly > 24:
            return tusk_w
        return tusk_w if lx < 15 else tusk_m

    def scarred_hide(lx: int, ly: int):
        d = abs((lx - ly) - 2)
        if d == 0 and 6 <= lx <= 25:
            return snout_hi
        if d == 1:
            return hide_dk
        return coarse_hide(lx, ly)

    def cloven_hoof(lx: int, ly: int):
        if ly >= 20:
            if 14 <= lx <= 17:
                return _hex("#0A0908")  # Cloven split
            return hoof_dk if ly >= 23 else hide_dk
        return hide_lo

    def ear_hide(lx: int, ly: int):
        if 7 <= lx <= 24 and 7 <= ly <= 25:
            return snout_lo
        return hide_lo

    tiles = [
        boar_face, coarse_hide, dorsal_bristle, muddy_belly,
        boar_snout, ivory_tusk, scarred_hide, cloven_hoof,
        ear_hide, coarse_hide, dorsal_bristle, muddy_belly,
        ivory_tusk, scarred_hide, cloven_hoof, boar_snout,
    ]
    for i, fn in enumerate(tiles):
        _fill_tile(img, i % 4, i // 4, fn)
    img.save(out_path)


def build_executioner_atlas(out_path: Path) -> None:
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 255))
    ir_hi = _hex("#6B7280")
    ir_mid = _hex("#3F3F46")
    ir_lo = _hex("#27272A")
    ir_dk = _hex("#18181B")
    ax_hi = _hex("#CBD5E1")
    ax_mid = _hex("#64748B")
    ax_lo = _hex("#334155")
    rust = _hex("#8C4A2B")
    br_hi = _hex("#B8934A")
    br_lo = _hex("#6B5124")
    lth_hi = _hex("#573F32")
    lth_mid = _hex("#3D2B22")
    lth_lo = _hex("#241812")
    blood_hi = _hex("#7F1D1D")
    blood_lo = _hex("#450A0A")
    eye_r = _hex("#DC2626")
    eye_hi = _hex("#FCA5A5")
    oak_hi = _hex("#5C4033")
    oak_lo = _hex("#2E1D15")

    def exec_helm(lx: int, ly: int):
        # Heavy riveted iron executioner face cage + twin cold red eye slits
        if 14 <= lx <= 17 and 2 <= ly <= 29:
            return ir_hi if lx == 15 else ir_lo  # Center iron nose bar
        if 12 <= ly <= 17 and 4 <= lx <= 27:
            if ly in (14, 15) and ((7 <= lx <= 11) or (20 <= lx <= 24)):
                return eye_hi if (lx in (9, 22) and ly == 14) else eye_r
            return ir_dk
        if ly >= 21 and lx % 4 == 1:
            return ir_dk  # Iron cage breathing bars
        if lx in (3, 28) and ly % 6 == 3:
            return br_hi  # Bronze rivets
        b = _edge_bevel(lx, ly)
        if b > 0:
            return ir_hi
        if b < 0:
            return ir_dk
        return ir_lo if _hash(lx, ly, 701) < 100 else ir_mid

    def forged_iron(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return ir_hi
        if b < 0:
            return ir_dk
        if lx in (4, 27) and ly in (4, 27):
            return br_hi
        if abs(lx - ly) <= 1 and 8 <= lx <= 18:
            return ir_hi if lx == ly else ir_dk  # Battle notch
        return ir_lo if _hash(lx, ly, 703) < 90 else ir_mid

    def butcher_leather(lx: int, ly: int):
        if lx in (3, 28) or ly in (3, 28):
            return ir_lo
        if ly >= 22 and _hash(lx // 2, ly // 2, 705) > 135:
            return blood_lo if ly >= 27 else blood_hi  # Weathered crimson stain
        if (lx + ly) % 9 == 0:
            return lth_hi
        return lth_lo if _hash(lx, ly, 707) < 95 else lth_mid

    def crimson_cloth(lx: int, ly: int):
        if lx % 8 in (0, 1):
            return blood_lo
        if lx % 8 in (3, 4):
            return blood_hi
        return _hex("#5E1717") if _hash(lx, ly, 709) > 100 else blood_lo

    def axe_blade(lx: int, ly: int):
        if lx <= 4 or lx >= 27 or ly <= 3 or ly >= 28:
            return ax_hi  # Honed steel edge
        if _hash(lx, ly, 711) > 215:
            return rust  # Tarnished bronze-rust patina
        if 12 <= lx <= 19 and 6 <= ly <= 25:
            return ax_lo
        return ax_mid if _hash(lx, ly, 713) > 85 else ax_lo

    def iron_chain(lx: int, ly: int):
        if (lx % 6 in (1, 2, 3, 4)) and (ly % 6 in (0, 5)):
            return ir_hi
        if (ly % 6 in (1, 2, 3, 4)) and (lx % 6 in (1, 4)):
            return ir_mid
        return ir_dk

    def bronze_collar(lx: int, ly: int):
        b = _edge_bevel(lx, ly)
        if b > 0:
            return br_hi
        if b < 0:
            return lth_lo
        if lx in (5, 15, 26) and ly in (5, 26):
            return br_hi
        return br_lo if _hash(lx, ly, 715) < 85 else br_hi

    def dark_oak(lx: int, ly: int):
        if lx % 5 == 0:
            return lth_lo
        return oak_hi if _hash(lx, ly, 717) > 120 else oak_lo

    def riveted_brigandine(lx: int, ly: int):
        if lx % 6 == 3 and ly % 6 == 3:
            return br_hi  # Studded brigandine rivets
        if ly % 6 == 0:
            return ir_dk
        return ir_mid if _hash(lx, ly, 719) > 95 else ir_lo

    def spiked_steel(lx: int, ly: int):
        if ly < 7:
            return ax_hi
        if ly < 16:
            return ax_mid
        return forged_iron(lx, ly)

    tiles = [
        exec_helm, forged_iron, butcher_leather, crimson_cloth,
        axe_blade, iron_chain, bronze_collar, dark_oak,
        riveted_brigandine, spiked_steel, forged_iron, butcher_leather,
        axe_blade, iron_chain, bronze_collar, riveted_brigandine,
    ]
    for i, fn in enumerate(tiles):
        _fill_tile(img, i % 4, i // 4, fn)
    img.save(out_path)


def main() -> None:
    out_dir = Path(__file__).resolve().parent.parent / "textures"
    out_dir.mkdir(parents=True, exist_ok=True)
    build_brigand_atlas(out_dir / "valthera_starving_brigand_128.png")
    build_boar_atlas(out_dir / "valthera_ash_boar_128.png")
    build_executioner_atlas(out_dir / "valthera_crimson_executioner_128.png")
    for nm in (
        "valthera_starving_brigand_128.png",
        "valthera_ash_boar_128.png",
        "valthera_crimson_executioner_128.png",
    ):
        p = out_dir / nm
        im = Image.open(p)
        print(f"GENERATED {p.name} size={im.size} mode={im.mode} bytes={p.stat().st_size}")


if __name__ == "__main__":
    main()
