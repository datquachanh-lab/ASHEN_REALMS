"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R3 Domain C Worn Armor 64x32 Builder
===============================================================================
1. Hand-paints genuine MC Java 1.21.4 UV-accurate 64x32 RGBA textures for:
     - human_vanguard_t1 (steel / navy / bronze, visored hat-layer, chainmail arms)
     - human_vanguard_t7 (sovereign gold / pale steel / royal blue / azure runes, crowned hat-layer)
   Both have:
     - Transparent alpha=0 face cutout at (8,8)-(16,16)
     - Transparent alpha=0 neck/hat-bottom at (16,0)-(24,8) and (48,0)-(56,8)
     - Hat-layer (32,0)-(64,16) helmet crown/visor relief with eye slit alpha=0
     - Ornate breastplate crest (20,20)-(28,32), chainmail arms (40,16)-(56,32), belt buckle
     - Boots-only lower legs (y=26..32) in humanoid/, full leggings in humanoid_leggings/
2. Carries forward all 14 other R2 armor sets into prototype_pack_r3/assets/ashen/textures/entity/equipment/
   and fixes alpha=0 face cutout (8,8)-(16,16) on every humanoid/*.png!
3. Carries forward all 16 equipment/*.json into prototype_pack_r3/assets/ashen/equipment/.
"""

from __future__ import annotations

import os
import shutil
from PIL import Image

M3_UX_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R2_ASHEN = os.path.join(M3_UX_DIR, "prototype_pack", "assets", "ashen")
R3_ASHEN = os.path.join(M3_UX_DIR, "prototype_pack_r3", "assets", "ashen")
R3_WORN_TEX = os.path.join(M3_UX_DIR, "r3", "textures", "worn_armor")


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


def _fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    px = img.load()
    for y in range(max(0, y0), min(img.height, y1)):
        for x in range(max(0, x0), min(img.width, x1)):
            px[x, y] = c


def paint_vanguard_humanoid_64x32(is_t7: bool) -> Image.Image:
    """Paint UV-accurate 64x32 MC 1.21.4 Layer-1 armor texture (Helmet + Chestplate + Boots)."""
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    px = img.load()

    if not is_t7:
        steel = _hex("#98A4B8")
        steel_hi = _hex("#C2CCDC")
        steel_sh = _hex("#5B6475")
        navy = _hex("#1F3B73")
        navy_hi = _hex("#2E539B")
        trim = _hex("#8F6B3E")      # Bronze
        trim_hi = _hex("#B88D56")
        leather = _hex("#4E3422")
        chain = _hex("#4B5260")
        chain_hi = _hex("#6B7485")
        gem = _hex("#3A5F94")
        outline = _hex("#171A21")
    else:
        steel = _hex("#D6DFEC")     # Pale steel
        steel_hi = _hex("#F1F5FA")
        steel_sh = _hex("#7F8EA6")
        navy = _hex("#224694")      # Royal blue
        navy_hi = _hex("#3563C2")
        trim = _hex("#D9AE3E")      # Sovereign gold
        trim_hi = _hex("#F6D878")
        leather = _hex("#49352D")
        chain = _hex("#3C465C")
        chain_hi = _hex("#5B6987")
        gem = _hex("#38BDF8")       # Azure rune/gem
        outline = _hex("#141824")

    # 1. HEAD INNER LAYER (0,0)-(32,16) - face (8,8)-(16,16) MUST remain alpha=0!
    _fill(img, 8, 0, 16, 8, steel)         # Head Top
    _fill(img, 9, 1, 15, 7, steel_hi if is_t7 else steel)
    _fill(img, 11, 0, 13, 8, trim)         # Center ridge
    _fill(img, 0, 8, 8, 16, steel)         # Head Right
    _fill(img, 16, 8, 24, 16, steel)       # Head Left
    _fill(img, 24, 8, 32, 16, steel_sh)    # Head Back
    _fill(img, 0, 14, 8, 16, trim)         # Side rim
    _fill(img, 16, 14, 24, 16, trim)
    _fill(img, 24, 14, 32, 16, chain)      # Back aventail
    # Explicitly ensure (8,8)-(16,16) face cutout and (16,0)-(24,8) neck hole are alpha=0
    _fill(img, 8, 8, 16, 16, (0, 0, 0, 0))
    _fill(img, 16, 0, 24, 8, (0, 0, 0, 0))

    # 2. HAT LAYER (32,0)-(64,16) - 3D Visor / Sovereign Crown Relief!
    if not is_t7:
        # T1 Visored Vanguard Helm: brow bar, cheek guards, nasal bar, central crest
        _fill(img, 40, 0, 48, 8, steel_sh)     # Hat Top
        _fill(img, 43, 0, 45, 8, trim)         # Central bronze ridge
        # Front (40,8)-(48,16): brow at y=8..9, cheek guards x=40,47, nasal x=43..44 y=9..13, eye slit alpha=0!
        _fill(img, 40, 8, 48, 10, trim)        # Brow band
        _fill(img, 40, 10, 41, 16, steel)      # Right cheek
        _fill(img, 47, 10, 48, 16, steel)      # Left cheek
        _fill(img, 43, 10, 45, 13, steel_hi)   # Nasal bridge
        _fill(img, 41, 14, 47, 16, steel_sh)   # Chin guard
        # Side & Back visor/aventail
        _fill(img, 32, 8, 40, 11, trim)
        _fill(img, 48, 8, 56, 11, trim)
        _fill(img, 56, 8, 64, 12, steel)
        _fill(img, 56, 12, 64, 16, chain)
    else:
        # T7 Sovereign Crowned Helm: 5-point gold crown + azure gem + royal cheek wings
        _fill(img, 40, 0, 48, 8, navy)         # Royal blue crown cap
        _fill(img, 41, 1, 47, 7, trim)         # Gold filigree top
        px[43, 3] = px[44, 3] = px[43, 4] = px[44, 4] = gem
        # Front (40,8)-(48,16): Crown spires at y=8..10, azure gem at (43..44, 9..10), eye window (41..47, 11..14) alpha=0!
        _fill(img, 40, 9, 48, 11, trim)        # Sovereign gold crown band
        px[40, 8] = trim_hi; px[43, 8] = trim_hi; px[44, 8] = trim_hi; px[47, 8] = trim_hi  # Crown points
        px[43, 9] = gem; px[44, 9] = gem       # Azure crown gem
        _fill(img, 40, 11, 41, 16, trim_hi)    # Gold cheek wing R
        _fill(img, 47, 11, 48, 16, trim_hi)    # Gold cheek wing L
        _fill(img, 41, 15, 47, 16, trim)       # Chin rim
        # Side wings & back crown
        _fill(img, 32, 8, 40, 11, trim)
        _fill(img, 34, 11, 38, 14, navy_hi)
        _fill(img, 48, 8, 56, 11, trim)
        _fill(img, 50, 11, 54, 14, navy_hi)
        _fill(img, 56, 8, 64, 11, trim)
        _fill(img, 56, 11, 64, 16, navy)
        px[59, 12] = px[60, 12] = gem

    # 3. TORSO (16,16)-(40,32) - Breastplate, Gorget, Crest, Belt Buckle
    _fill(img, 20, 16, 28, 20, trim if is_t7 else steel_sh)   # Shoulders top
    _fill(img, 28, 16, 36, 20, leather)                        # Bottom
    # Front Chest (20,20)-(28,32)
    _fill(img, 20, 20, 28, 32, navy)                           # Royal navy base
    _fill(img, 20, 20, 28, 27, steel)                          # Steel breastplate
    _fill(img, 21, 21, 27, 26, steel_hi if is_t7 else steel)
    # Gorget collar (y=20..21)
    _fill(img, 21, 20, 27, 21, trim)
    # Ornate Chest Crest (center 23..25, 22..25)
    _fill(img, 22, 22, 26, 26, trim)
    if is_t7:
        px[23, 23] = px[24, 23] = px[23, 24] = px[24, 24] = gem
        # Gold trim border on surcoat
        _fill(img, 20, 20, 21, 32, trim)
        _fill(img, 27, 20, 28, 32, trim)
        _fill(img, 23, 27, 25, 30, navy_hi)
    else:
        px[23, 23] = px[24, 23] = trim_hi
        px[23, 24] = px[24, 24] = navy_hi
    # Belt & Buckle (y=29..31)
    _fill(img, 20, 29, 28, 31, leather)
    _fill(img, 23, 29, 25, 31, trim_hi if is_t7 else trim)
    # Sides (16,20)-(20,32) & (28,20)-(32,32)
    _fill(img, 16, 20, 20, 32, steel_sh)
    _fill(img, 28, 20, 32, 32, steel_sh)
    _fill(img, 16, 29, 20, 31, leather)
    _fill(img, 28, 29, 32, 31, leather)
    # Backplate (32,20)-(40,32)
    _fill(img, 32, 20, 40, 32, navy)
    _fill(img, 33, 20, 39, 27, steel_sh)
    _fill(img, 35, 21, 37, 26, trim)
    _fill(img, 32, 29, 40, 31, leather)
    if is_t7:
        px[35, 23] = px[36, 23] = gem
        _fill(img, 32, 20, 33, 32, trim)
        _fill(img, 39, 20, 40, 32, trim)

    # 4. ARMS (40,16)-(56,32) - Pauldrons (y=20..24), Chainmail (y=24..28), Vambraces (y=28..32)
    _fill(img, 44, 16, 48, 20, trim if is_t7 else steel_hi)   # Pauldron top
    _fill(img, 40, 20, 56, 24, steel)                          # Pauldron body
    _fill(img, 40, 20, 56, 21, trim)                           # Pauldron gold/bronze rim
    _fill(img, 40, 23, 56, 24, trim)
    if is_t7:
        px[41, 21] = px[42, 21] = gem
        px[45, 21] = px[46, 21] = gem
    # Chainmail sleeves (y=24..28)
    for y in range(24, 28):
        for x in range(40, 56):
            px[x, y] = chain_hi if ((x + y) % 2 == 0) else chain
    # Vambraces (y=28..32)
    _fill(img, 40, 28, 56, 32, steel_sh)
    _fill(img, 40, 28, 56, 29, trim)
    if is_t7:
        _fill(img, 40, 31, 56, 32, trim)

    # 5. BOOTS ONLY in Layer 1 Legs (0,16)-(16,32): y=26..32 opaque, y=20..26 alpha=0!
    _fill(img, 8, 16, 12, 20, outline)                         # Boot sole
    _fill(img, 0, 26, 16, 32, steel)                           # Boot greave
    _fill(img, 0, 26, 16, 27, trim)                            # Boot cuff trim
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
        steel = _hex("#8C98AC")
        navy = _hex("#1F3B73")
        trim = _hex("#8F6B3E")
        leather = _hex("#4E3422")
        chain = _hex("#4B5260")
        gem = _hex("#3A5F94")
    else:
        steel = _hex("#D6DFEC")
        navy = _hex("#224694")
        trim = _hex("#D9AE3E")
        leather = _hex("#49352D")
        chain = _hex("#3C465C")
        gem = _hex("#38BDF8")

    # Torso waist & tassets (y=26..32 only; y=20..26 transparent so chestplate dominates)
    _fill(img, 16, 27, 40, 32, navy)
    _fill(img, 16, 27, 40, 29, leather)
    _fill(img, 23, 27, 25, 29, trim)
    if is_t7:
        _fill(img, 20, 31, 28, 32, trim)
        _fill(img, 32, 31, 40, 32, trim)

    # Legs (0,16)-(16,32): cuisses, knee cops, greaves
    _fill(img, 4, 16, 8, 20, chain)
    _fill(img, 0, 20, 16, 31, navy)
    # Chainmail inner thigh
    for y in range(20, 25):
        for x in range(8, 12):
            px[x, y] = chain if ((x + y) % 2 == 0) else _shade(chain, 1.25)
    # Armored thigh & knee plates on Front (4..8) & Outer (0..4)
    _fill(img, 0, 20, 8, 23, steel)
    _fill(img, 4, 24, 8, 27, steel)       # Knee cop
    _fill(img, 4, 24, 8, 25, trim)        # Knee trim
    if is_t7:
        _fill(img, 0, 20, 1, 30, trim)    # Gold side stripe
        _fill(img, 7, 20, 8, 30, trim)
        px[5, 25] = px[6, 25] = gem       # Azure knee gem
    return img


def carry_forward_and_fix_r2_sets() -> list[str]:
    """Copy all 14 other R2 sets into prototype_pack_r3 and fix alpha=0 face cutout (8,8)-(16,16)."""
    r2_hum = os.path.join(R2_ASHEN, "textures", "entity", "equipment", "humanoid")
    r2_leg = os.path.join(R2_ASHEN, "textures", "entity", "equipment", "humanoid_leggings")
    r2_eq = os.path.join(R2_ASHEN, "equipment")

    r3_hum = os.path.join(R3_ASHEN, "textures", "entity", "equipment", "humanoid")
    r3_leg = os.path.join(R3_ASHEN, "textures", "entity", "equipment", "humanoid_leggings")
    r3_eq = os.path.join(R3_ASHEN, "equipment")

    os.makedirs(r3_hum, exist_ok=True)
    os.makedirs(r3_leg, exist_ok=True)
    os.makedirs(r3_eq, exist_ok=True)

    fixed_sets: list[str] = []
    for fname in sorted(os.listdir(r2_hum)):
        if not fname.endswith(".png"):
            continue
        set_id = fname[:-4]
        # Copy equipment JSON for all 16 sets
        eq_src = os.path.join(r2_eq, f"{set_id}.json")
        if os.path.exists(eq_src):
            shutil.copy2(eq_src, os.path.join(r3_eq, f"{set_id}.json"))

        if set_id in ("human_vanguard_t1", "human_vanguard_t7"):
            continue

        # Fix humanoid/<set>.png: enforce alpha=0 face cutout (8,8)-(16,16) + neck holes
        im = Image.open(os.path.join(r2_hum, fname)).convert("RGBA")
        _fill(im, 8, 8, 16, 16, (0, 0, 0, 0))
        _fill(im, 16, 0, 24, 8, (0, 0, 0, 0))
        _fill(im, 48, 0, 56, 8, (0, 0, 0, 0))
        im.save(os.path.join(r3_hum, fname))

        # Copy humanoid_leggings/<set>.png and ensure head/arm region is alpha=0
        leg_src = os.path.join(r2_leg, fname)
        if os.path.exists(leg_src):
            lim = Image.open(leg_src).convert("RGBA")
            _fill(lim, 0, 0, 64, 16, (0, 0, 0, 0))
            lim.save(os.path.join(r3_leg, fname))

        fixed_sets.append(set_id)
    return fixed_sets


def main() -> None:
    r3_hum = os.path.join(R3_ASHEN, "textures", "entity", "equipment", "humanoid")
    r3_leg = os.path.join(R3_ASHEN, "textures", "entity", "equipment", "humanoid_leggings")
    os.makedirs(r3_hum, exist_ok=True)
    os.makedirs(r3_leg, exist_ok=True)
    os.makedirs(R3_WORN_TEX, exist_ok=True)

    for tier_id, is_t7 in [("human_vanguard_t1", False), ("human_vanguard_t7", True)]:
        hum = paint_vanguard_humanoid_64x32(is_t7=is_t7)
        leg = paint_vanguard_leggings_64x32(is_t7=is_t7)
        hum.save(os.path.join(r3_hum, f"{tier_id}.png"))
        leg.save(os.path.join(r3_leg, f"{tier_id}.png"))
        hum.save(os.path.join(R3_WORN_TEX, f"{tier_id}_humanoid_64x32.png"))
        leg.save(os.path.join(R3_WORN_TEX, f"{tier_id}_leggings_64x32.png"))

    fixed = carry_forward_and_fix_r2_sets()
    print(f"[R3-WORN] Painted T1 & T7 64x32 worn textures + carried forward & fixed {len(fixed)} R2 sets: {fixed}")


if __name__ == "__main__":
    main()
