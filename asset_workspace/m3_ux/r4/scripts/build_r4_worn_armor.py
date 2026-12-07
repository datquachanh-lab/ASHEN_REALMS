"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R4 Domain C Worn Armor 64x32 Builder
===============================================================================
1. Re-paints UV-accurate 64x32 RGBA textures for:
     - human_vanguard_t1 (beveled steel / navy / brushed bronze, visored hat-layer, shaded lamellar sleeves)
     - human_vanguard_t7 (royal gold / ivory-steel / royal blue / azure filigree, Hat-layer crown & plume)
   Both enforce:
     - alpha=0 face cutout (8,8)-(16,16) + neck holes (16,0)-(24,8) & (48,0)-(56,8)
     - ZERO (x+y)%2 checkerboards anywhere (shaded layered plate/scale sleeves)
     - Contoured breastplate lighting + articulated chest crest
     - Boots-only lower legs (y=26..32) in humanoid/, full leggings in humanoid_leggings/
2. Carries forward all 14 other equipment sets into prototype_pack_r4/assets/ashen/textures/entity/equipment/,
   enforces alpha=0 face cutouts, and removes ALL (x+y)%2 checkerboards (replacing them with
   shaded layered plate/scale bands).
3. Carries forward all 16 equipment/*.json into prototype_pack_r4/assets/ashen/equipment/.
"""

from __future__ import annotations

import os
import shutil
from PIL import Image

M3_UX_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R2_ASHEN = os.path.join(M3_UX_DIR, "prototype_pack", "assets", "ashen")
R4_ASHEN = os.path.join(M3_UX_DIR, "prototype_pack_r4", "assets", "ashen")
R4_WORN_TEX = os.path.join(M3_UX_DIR, "r4", "textures", "worn_armor")


def _hex(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def _shade(rgba: tuple[int, int, int, int], f: float) -> tuple[int, int, int, int]:
    return (
        max(0, min(255, int(round(rgba[0] * f)))),
        max(0, min(255, int(round(rgba[1] * f)))),
        max(0, min(255, int(round(rgba[2] * f)))),
        rgba[3],
    )


def _mix(a: tuple[int, int, int, int], b: tuple[int, int, int, int], t: float) -> tuple[int, int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(round(a[0] * (1.0 - t) + b[0] * t)),
        int(round(a[1] * (1.0 - t) + b[1] * t)),
        int(round(a[2] * (1.0 - t) + b[2] * t)),
        int(round(a[3] * (1.0 - t) + b[3] * t)),
    )


def _fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    px = img.load()
    for y in range(max(0, y0), min(img.height, y1)):
        for x in range(max(0, x0), min(img.width, x1)):
            px[x, y] = c


def _paint_contoured_plate(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    base: tuple[int, int, int, int],
    hi: tuple[int, int, int, int],
    sh: tuple[int, int, int, int],
) -> None:
    """Fill rect with directional top-left metallic highlight & bottom-right bevel."""
    px = img.load()
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    for ly in range(h):
        for lx in range(w):
            if lx == 0 or ly == 0:
                c = hi
            elif lx == w - 1 or ly == h - 1:
                c = sh
            else:
                nx = lx / max(1, w - 1)
                ny = ly / max(1, h - 1)
                f = 1.0 + (0.14 * (1.0 - nx) + 0.14 * (1.0 - ny) - 0.14)
                c = _shade(base, f)
            px[x0 + lx, y0 + ly] = c


def _paint_layered_sleeve(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    base: tuple[int, int, int, int],
    hi: tuple[int, int, int, int],
    sh: tuple[int, int, int, int],
) -> None:
    """Paint shaded horizontal articulated plate/scale bands (ZERO checkerboard)."""
    px = img.load()
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    for ly in range(h):
        band_y = ly % 2
        for lx in range(w):
            nx = lx / max(1, w - 1)
            # Horizontal articulated lames with subtle top-left sheen
            if band_y == 0:
                c = _mix(base, hi, 0.35 * (1.0 - nx * 0.6))
            else:
                c = _mix(base, sh, 0.35 + 0.20 * nx)
            px[x0 + lx, y0 + ly] = c


def paint_vanguard_humanoid_64x32(is_t7: bool) -> Image.Image:
    """Paint UV-accurate 64x32 MC 1.21.4 Layer-1 armor texture (Helmet + Chestplate + Boots)."""
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    px = img.load()

    if not is_t7:
        steel = _hex("#9CA8BC")
        steel_hi = _hex("#C8D2E3")
        steel_sh = _hex("#5B6578")
        navy = _hex("#1F3B73")
        navy_hi = _hex("#2F55A0")
        trim = _hex("#9C7444")      # Brushed bronze
        trim_hi = _hex("#C2955E")
        leather = _hex("#523623")
        under = _hex("#485161")
        under_hi = _hex("#677387")
        under_sh = _hex("#2E3542")
        gem = _hex("#3A649E")
        outline = _hex("#161922")
    else:
        steel = _hex("#DCE4F0")     # Ivory-pale steel
        steel_hi = _hex("#F6F9FC")
        steel_sh = _hex("#7F8EA8")
        navy = _hex("#214796")      # Royal blue
        navy_hi = _hex("#3868CC")
        trim = _hex("#DFB442")      # Sovereign gold
        trim_hi = _hex("#FAE082")
        leather = _hex("#4A342B")
        under = _hex("#39445C")
        under_hi = _hex("#576687")
        under_sh = _hex("#232B3D")
        gem = _hex("#38BDF8")       # Glowing azure crystal
        outline = _hex("#141824")

    # 1. HEAD INNER LAYER (0,0)-(32,16) - face (8,8)-(16,16) MUST remain alpha=0!
    _paint_contoured_plate(img, 8, 0, 16, 8, steel, steel_hi, steel_sh)     # Head Top
    _fill(img, 11, 0, 13, 8, trim)                                          # Center ridge
    _paint_contoured_plate(img, 0, 8, 8, 16, steel, steel_hi, steel_sh)     # Head Right
    _paint_contoured_plate(img, 16, 8, 24, 16, steel, steel_hi, steel_sh)   # Head Left
    _paint_contoured_plate(img, 24, 8, 32, 16, steel_sh, steel, outline)    # Head Back
    _fill(img, 0, 14, 8, 16, trim)
    _fill(img, 16, 14, 24, 16, trim)
    _paint_layered_sleeve(img, 24, 13, 32, 16, under, under_hi, under_sh)   # Back aventail
    _fill(img, 8, 8, 16, 16, (0, 0, 0, 0))                                  # Face cutout
    _fill(img, 16, 0, 24, 8, (0, 0, 0, 0))                                  # Neck cutout

    # 2. HAT LAYER (32,0)-(64,16) - Visor (T1) vs Royal Crown & Plume (T7)
    if not is_t7:
        _paint_contoured_plate(img, 40, 0, 48, 8, steel_sh, steel, outline) # Hat Top
        _fill(img, 43, 0, 45, 8, trim_hi)                                   # Bronze crest ridge
        _fill(img, 40, 8, 48, 10, trim)                                     # Brow band
        _fill(img, 40, 10, 41, 16, steel)                                   # Cheek R
        _fill(img, 47, 10, 48, 16, steel)                                   # Cheek L
        _fill(img, 43, 10, 45, 13, steel_hi)                                # Nasal bridge
        _fill(img, 41, 14, 47, 16, steel_sh)                                # Chin guard
        _fill(img, 32, 8, 40, 11, trim)
        _fill(img, 48, 8, 56, 11, trim)
        _fill(img, 56, 8, 64, 12, steel)
        _paint_layered_sleeve(img, 56, 12, 64, 16, under, under_hi, under_sh)
    else:
        # T7 Sovereign Crown + Royal Azure/Gold Plume
        _paint_contoured_plate(img, 40, 0, 48, 8, navy, navy_hi, outline)   # Crown cap
        _fill(img, 41, 1, 47, 7, trim)                                      # Gold filigree frame
        _fill(img, 43, 0, 45, 8, trim_hi)                                   # Dorsal gold crest
        px[43, 3] = px[44, 3] = px[43, 4] = px[44, 4] = gem                 # Crown top azure gem
        # Front (40,8)-(48,16): 5-point crown spires, azure gem, open eye window
        _fill(img, 40, 9, 48, 11, trim)
        px[40, 8] = trim_hi; px[43, 8] = trim_hi; px[44, 8] = trim_hi; px[47, 8] = trim_hi
        px[43, 9] = gem; px[44, 9] = gem
        _fill(img, 40, 11, 41, 16, trim_hi)
        _fill(img, 47, 11, 48, 16, trim_hi)
        _fill(img, 41, 15, 47, 16, trim)
        # Side wings & back plume
        _fill(img, 32, 8, 40, 11, trim)
        _paint_contoured_plate(img, 34, 11, 38, 14, navy_hi, gem, navy)
        _fill(img, 48, 8, 56, 11, trim)
        _paint_contoured_plate(img, 50, 11, 54, 14, navy_hi, gem, navy)
        _fill(img, 56, 8, 64, 11, trim)
        _paint_contoured_plate(img, 56, 11, 64, 16, navy, navy_hi, outline)
        _fill(img, 59, 8, 61, 15, trim_hi)                                  # Back dorsal plume
        px[59, 12] = px[60, 12] = gem
    _fill(img, 48, 0, 56, 8, (0, 0, 0, 0))                                  # Hat bottom cutout

    # 3. TORSO (16,16)-(40,32) - Contoured Breastplate, Gorget, Chest Crest, Belt
    _paint_contoured_plate(img, 20, 16, 28, 20, trim if is_t7 else steel_sh, trim_hi if is_t7 else steel, outline)
    _fill(img, 28, 16, 36, 20, leather)
    # Front Chest (20,20)-(28,32)
    _paint_contoured_plate(img, 20, 20, 28, 32, navy, navy_hi, outline)     # Royal surcoat base
    _paint_contoured_plate(img, 20, 20, 28, 27, steel, steel_hi, steel_sh)  # Contoured steel breastplate
    _fill(img, 21, 20, 27, 21, trim_hi if is_t7 else trim)                  # Sculpted gorget collar
    # Chest Crest (22..26, 22..26)
    _paint_contoured_plate(img, 22, 22, 26, 26, trim, trim_hi, leather)
    if is_t7:
        px[23, 23] = px[24, 23] = px[23, 24] = px[24, 24] = gem
        _fill(img, 20, 20, 21, 32, trim)
        _fill(img, 27, 20, 28, 32, trim)
        _fill(img, 23, 27, 25, 30, navy_hi)
    else:
        px[23, 23] = trim_hi; px[24, 23] = trim_hi
        px[23, 24] = navy_hi; px[24, 24] = navy_hi
    # Belt & Buckle
    _fill(img, 20, 29, 28, 31, leather)
    _fill(img, 23, 29, 25, 31, trim_hi if is_t7 else trim)
    # Sides (16,20)-(20,32) & (28,20)-(32,32)
    _paint_contoured_plate(img, 16, 20, 20, 32, steel_sh, steel, outline)
    _paint_contoured_plate(img, 28, 20, 32, 32, steel_sh, steel, outline)
    _fill(img, 16, 29, 20, 31, leather)
    _fill(img, 28, 29, 32, 31, leather)
    # Backplate (32,20)-(40,32)
    _paint_contoured_plate(img, 32, 20, 40, 32, navy, navy_hi, outline)
    _paint_contoured_plate(img, 33, 20, 39, 27, steel_sh, steel, outline)
    _fill(img, 35, 21, 37, 26, trim)
    _fill(img, 32, 29, 40, 31, leather)
    if is_t7:
        px[35, 23] = px[36, 23] = gem
        _fill(img, 32, 20, 33, 32, trim)
        _fill(img, 39, 20, 40, 32, trim)

    # 4. ARMS (40,16)-(56,32) - Pauldrons (y=20..24), Shaded Layered Sleeves (y=24..28), Vambraces (y=28..32)
    _paint_contoured_plate(img, 44, 16, 48, 20, trim if is_t7 else steel, trim_hi if is_t7 else steel_hi, steel_sh)
    _paint_contoured_plate(img, 40, 20, 56, 24, steel, steel_hi, steel_sh)
    _fill(img, 40, 20, 56, 21, trim_hi if is_t7 else trim)
    _fill(img, 40, 23, 56, 24, trim)
    if is_t7:
        px[41, 21] = px[42, 21] = gem
        px[45, 21] = px[46, 21] = gem
    # Shaded layered plate/scale sleeves (NO checkerboard!)
    _paint_layered_sleeve(img, 40, 24, 56, 28, under, under_hi, under_sh)
    # Vambraces
    _paint_contoured_plate(img, 40, 28, 56, 32, steel_sh, steel, outline)
    _fill(img, 40, 28, 56, 29, trim)
    if is_t7:
        _fill(img, 40, 31, 56, 32, trim_hi)

    # 5. BOOTS ONLY in Layer 1 Legs (0,16)-(16,32): y=26..32 opaque, y=20..26 alpha=0!
    _fill(img, 8, 16, 12, 20, outline)
    _paint_contoured_plate(img, 0, 26, 16, 32, steel, steel_hi, steel_sh)
    _fill(img, 0, 26, 16, 27, trim_hi if is_t7 else trim)
    _fill(img, 0, 30, 16, 32, leather if not is_t7 else steel_sh)
    if is_t7:
        px[5, 27] = px[6, 27] = gem
        _fill(img, 0, 31, 16, 32, trim)

    return img


def paint_vanguard_leggings_64x32(is_t7: bool) -> Image.Image:
    """Paint UV-accurate 64x32 MC 1.21.4 Layer-2 armor texture (Waistband + Leggings)."""
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    px = img.load()

    if not is_t7:
        steel = _hex("#8E9AAE")
        steel_hi = _hex("#B8C3D6")
        steel_sh = _hex("#535C6E")
        navy = _hex("#1F3B73")
        navy_hi = _hex("#2F55A0")
        trim = _hex("#9C7444")
        leather = _hex("#523623")
        under = _hex("#485161")
        under_hi = _hex("#677387")
        under_sh = _hex("#2E3542")
        gem = _hex("#3A649E")
    else:
        steel = _hex("#DCE4F0")
        steel_hi = _hex("#F6F9FC")
        steel_sh = _hex("#7F8EA8")
        navy = _hex("#214796")
        navy_hi = _hex("#3868CC")
        trim = _hex("#DFB442")
        leather = _hex("#4A342B")
        under = _hex("#39445C")
        under_hi = _hex("#576687")
        under_sh = _hex("#232B3D")
        gem = _hex("#38BDF8")

    # Torso waist & tassets (y=26..32)
    _paint_contoured_plate(img, 16, 27, 40, 32, navy, navy_hi, under_sh)
    _fill(img, 16, 27, 40, 29, leather)
    _fill(img, 23, 27, 25, 29, trim)
    if is_t7:
        _fill(img, 20, 31, 28, 32, trim)
        _fill(img, 32, 31, 40, 32, trim)

    # Legs (0,16)-(16,32)
    _fill(img, 4, 16, 8, 20, under)
    _paint_contoured_plate(img, 0, 20, 16, 31, navy, navy_hi, under_sh)
    # Shaded lamellar inner thigh (ZERO checkerboard!)
    _paint_layered_sleeve(img, 8, 20, 12, 25, under, under_hi, under_sh)
    # Armored thigh & knee plates
    _paint_contoured_plate(img, 0, 20, 8, 23, steel, steel_hi, steel_sh)
    _paint_contoured_plate(img, 4, 24, 8, 27, steel, steel_hi, steel_sh)
    _fill(img, 4, 24, 8, 25, trim)
    if is_t7:
        _fill(img, 0, 20, 1, 30, trim)
        _fill(img, 7, 20, 8, 30, trim)
        px[5, 25] = px[6, 25] = gem
    return img


def remove_checkerboards(img: Image.Image) -> int:
    """Detect any (x+y)%2 checkerboard pixels and replace each checkerboard region with shaded layered bands."""
    px = img.load()
    w, h = img.size
    cb_coords: list[tuple[int, int]] = []
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            c = px[x, y]
            if c[3] == 0:
                continue
            if px[x - 1, y] == px[x + 1, y] == px[x, y - 1] == px[x, y + 1] and px[x - 1, y] != c and px[x - 1, y][3] > 0:
                cb_coords.append((x, y))
    if not cb_coords:
        return 0

    # Group into connected/nearby bounding boxes or process per pixel neighborhood
    visited = set()
    cb_set = set(cb_coords)
    for sx, sy in cb_coords:
        if (sx, sy) in visited:
            continue
        # BFS to find contiguous checkerboard cluster
        stack = [(sx, sy)]
        cluster = []
        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in visited or (cx, cy) not in cb_set:
                continue
            visited.add((cx, cy))
            cluster.append((cx, cy))
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                nx, ny = cx + dx, cy + dy
                if (nx, ny) in cb_set and (nx, ny) not in visited:
                    stack.append((nx, ny))
        x0 = max(0, min(p[0] for p in cluster) - 1)
        y0 = max(0, min(p[1] for p in cluster) - 1)
        x1 = min(w, max(p[0] for p in cluster) + 2)
        y1 = min(h, max(p[1] for p in cluster) + 2)
        # Sample the two alternating colors from the center of the cluster
        c_a = px[cluster[0][0], cluster[0][1]]
        c_b = px[cluster[0][0] + 1, cluster[0][1]] if cluster[0][0] + 1 < w else c_a
        lum_a = c_a[0] + c_a[1] + c_a[2]
        lum_b = c_b[0] + c_b[1] + c_b[2]
        hi = c_a if lum_a >= lum_b else c_b
        sh = c_b if lum_a >= lum_b else c_a
        base = _mix(hi, sh, 0.5)
        _paint_layered_sleeve(img, x0, y0, x1, y1, base, hi, _shade(sh, 0.85))
    return len(cb_coords)


def carry_forward_and_reform_sets() -> dict[str, int]:
    """Copy all 14 other R2 sets into prototype_pack_r4, enforce alpha=0 face cutout, and remove checkerboards."""
    r2_hum = os.path.join(R2_ASHEN, "textures", "entity", "equipment", "humanoid")
    r2_leg = os.path.join(R2_ASHEN, "textures", "entity", "equipment", "humanoid_leggings")
    r2_eq = os.path.join(R2_ASHEN, "equipment")

    r4_hum = os.path.join(R4_ASHEN, "textures", "entity", "equipment", "humanoid")
    r4_leg = os.path.join(R4_ASHEN, "textures", "entity", "equipment", "humanoid_leggings")
    r4_eq = os.path.join(R4_ASHEN, "equipment")

    os.makedirs(r4_hum, exist_ok=True)
    os.makedirs(r4_leg, exist_ok=True)
    os.makedirs(r4_eq, exist_ok=True)

    reformed: dict[str, int] = {}
    for fname in sorted(os.listdir(r2_hum)):
        if not fname.endswith(".png"):
            continue
        set_id = fname[:-4]
        eq_src = os.path.join(r2_eq, f"{set_id}.json")
        if os.path.exists(eq_src):
            shutil.copy2(eq_src, os.path.join(r4_eq, f"{set_id}.json"))

        if set_id in ("human_vanguard_t1", "human_vanguard_t7"):
            continue

        im = Image.open(os.path.join(r2_hum, fname)).convert("RGBA")
        _fill(im, 8, 8, 16, 16, (0, 0, 0, 0))
        _fill(im, 16, 0, 24, 8, (0, 0, 0, 0))
        _fill(im, 48, 0, 56, 8, (0, 0, 0, 0))
        cb_removed = remove_checkerboards(im)
        im.save(os.path.join(r4_hum, fname))

        leg_src = os.path.join(r2_leg, fname)
        if os.path.exists(leg_src):
            lim = Image.open(leg_src).convert("RGBA")
            _fill(lim, 0, 0, 64, 16, (0, 0, 0, 0))
            cb_removed += remove_checkerboards(lim)
            lim.save(os.path.join(r4_leg, fname))

        reformed[set_id] = cb_removed
    return reformed


def main() -> None:
    r4_hum = os.path.join(R4_ASHEN, "textures", "entity", "equipment", "humanoid")
    r4_leg = os.path.join(R4_ASHEN, "textures", "entity", "equipment", "humanoid_leggings")
    os.makedirs(r4_hum, exist_ok=True)
    os.makedirs(r4_leg, exist_ok=True)
    os.makedirs(R4_WORN_TEX, exist_ok=True)

    for tier_id, is_t7 in [("human_vanguard_t1", False), ("human_vanguard_t7", True)]:
        hum = paint_vanguard_humanoid_64x32(is_t7=is_t7)
        leg = paint_vanguard_leggings_64x32(is_t7=is_t7)
        hum.save(os.path.join(r4_hum, f"{tier_id}.png"))
        leg.save(os.path.join(r4_leg, f"{tier_id}.png"))
        hum.save(os.path.join(R4_WORN_TEX, f"{tier_id}_humanoid_64x32.png"))
        leg.save(os.path.join(R4_WORN_TEX, f"{tier_id}_leggings_64x32.png"))

    reformed = carry_forward_and_reform_sets()
    print(f"[R4-WORN] Painted T1 & T7 64x32 worn textures + reformed {len(reformed)} sets (checkerboards removed): {reformed}")


if __name__ == "__main__":
    main()
