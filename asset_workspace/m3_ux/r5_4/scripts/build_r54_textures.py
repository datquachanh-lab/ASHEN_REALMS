"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4 Phase 4 & 5
Generates human_male_r54.png (256x256 RGBA):
- Preserves y=96..256 (R5.3 body, armor, gloves, boots, cape) bit-identically from human_male_r53.png
- Replaces y=0..96 with brand-new R5.4 Owner-approved face, head sides, ears, neck, and dedicated hair islands.
"""
from __future__ import annotations

import pathlib
import sys
from PIL import Image

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R53_TEX = ROOT / "asset_workspace" / "m3_ux" / "r5_3" / "textures" / "human_male_r53.png"
R54_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_4"

sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_3" / "scripts"))
from r53_textures import blit_grid, hex_rgba  # noqa: E402


R54_PAL = {
    # Warm Peach-Sand Skin (calibrated albedo so daylight & Blender don't blow out)
    "sk_lit":   hex_rgba("#ECAF86"),
    "sk_hi":    hex_rgba("#E4A57B"),
    "sk_mid":   hex_rgba("#DC9A70"),
    "sk_sh":    hex_rgba("#D18D62"),
    "sk_deep":  hex_rgba("#C27C52"),
    "sk_ao":    hex_rgba("#AD6942"),

    # Facial Artwork (from REF_FRONT.png)
    "brow_dk":  hex_rgba("#1E100A"),
    "brow_md":  hex_rgba("#2E1910"),
    "scl_top":  hex_rgba("#DDD3CC"),
    "scl_wht":  hex_rgba("#F5F0EB"),
    "iris_dk":  hex_rgba("#3D1908"),
    "iris_md":  hex_rgba("#6E3314"),
    "iris_hi":  hex_rgba("#823E1A"),
    "pupil":    hex_rgba("#1A0A05"),
    "glint":    hex_rgba("#FFFFFF"),
    "nose":     hex_rgba("#D8966C"),
    "mouth":    hex_rgba("#9E5E3E"),
    "mouth_e":  hex_rgba("#BE7F5B"),

    # Dark Espresso-Brown Hair (from REF_PALETTE & REF_FRONT/BACK)
    "hr_hi":    hex_rgba("#5E3925"),
    "hr_mid":   hex_rgba("#4B2C1B"),
    "hr_sh":    hex_rgba("#381F12"),
    "hr_ao":    hex_rgba("#26130A"),
}


def build_r54_face_24() -> list[list[tuple[int, int, int, int]]]:
    """
    24x24 crisp pixel-art face strictly matching REF_FRONT.png:
    - Asymmetric hairline shadow under left-side fringe & open right forehead notch
    - Clean dark-espresso brows (#1E100A) angled slightly inward-down, 0-gap above eyes
    - Crisp eyes: outer 3px warm-white sclera + inner 3px chestnut iris/pupil + 1px white catchlight
    - Ultra-subtle 6x2 flat warm-peach nose shadow (#E4A47A)
    - Thin crisp horizontal calm-smile mouth line (#9E5E3E)
    """
    P = R54_PAL
    M = {
        "S": P["sk_lit"], "L": P["sk_hi"], "M": P["sk_mid"], "C": P["sk_sh"],
        "D": P["sk_deep"], "O": P["sk_ao"],
        "B": P["brow_dk"], "b": P["brow_md"],
        "t": P["scl_top"], "W": P["scl_wht"],
        "r": P["iris_dk"], "I": P["iris_md"], "i": P["iris_hi"],
        "P": P["pupil"], "G": P["glint"],
        "N": P["nose"],
        "m": P["mouth"], "e": P["mouth_e"],
        "H": P["hr_mid"], "h": P["hr_sh"], "a": P["hr_ao"],
    }
    rows_24 = [
        #012345678901234567890123
        "hhhhhhhhHHHHHHhhhhhhhhhh",  # 0: top hairline under crown
        "DDDDDDDDDDDDSSSSSSSSSSDD",  # 1: left under-fringe shadow, right open forehead notch
        "MMMMMMMMMMMMSSSSSSSSSSMM",  # 2: right open forehead notch
        "LLLLLLLLLLLLSSSSSSSSSSLL",  # 3: warm sunlit forehead
        "SSSSSSSSSSSSSSSSSSSSSSSL",  # 4: clean brow-bone plane
        "SSSSSSSSSSSSSSSSSSSSSSSS",  # 5
        "LSSSSSSSSSSSSSSSSSSSSSSL",  # 6
        "LSSbbSSSSSSSSSSSSSSbbSSL",  # 7: outer brow tips (slightly angled inward-down)
        "LSSBBBBBbSSSSSSbBBBBBSSL",  # 8: determined espresso brow upper
        "LSSBBBBBBSSSSSSBBBBBBSSL",  # 9: brow underside touching eyes directly (0 gap!)
        "MSStttPrGSSSSSSGPrtttSSM",  # 10: eye row 1 (L: sclera-iris+glint | R: glint+iris-sclera)
        "MSSWWWPPISSSSSSIPPWWWSSM",  # 11: eye row 2 (crisp outer sclera + inner pupil/chestnut iris)
        "MSSWWWIIISSSSSSIIIWWWSSM",  # 12: eye row 3 (clean outer sclera + rich chestnut iris)
        "MSSWWWrrrSSSSSSrrrWWWSSM",  # 13: eye row 4 (crisp lower rim)
        "LSSSSSSSSSSSSSSSSSSSSSSL",  # 14: clean malar cheek plane
        "LSSSSSSSSSSSSSSSSSSSSSSL",  # 15: clean mid-face
        "LSSSSSSSSNNNNNNSSSSSSSSM",  # 16: ultra-subtle flat warm-peach nose rectangle (upper)
        "MSSSSSSSSNNNNNNSSSSSSSSM",  # 17: ultra-subtle nose rectangle (lower)
        "MSSSSSSSSSSSSSSSSSSSSSSM",  # 18: clean upper lip
        "MSSSSSSSSeemmmmeeSSSSSSM",  # 19: thin crisp horizontal slight-smile mouth line
        "MLLLLLLLLSSSSSSSSLLLLLLM",  # 20: clean warm chin
        "CMMMMMMMMLLLLLLLLMMMMMMC",  # 21: soft jaw transition
        "DCCCCCCCCLLLLLLLLCCCCCCD",  # 22: chin contour
        "OODDDDDDDDDDDDDDDDDDDDOO",  # 23: under-chin AO
    ]
    return [[M[ch] for ch in r] for r in rows_24]


def make_planar_hair_island(w: int, h: int, top_lit: bool = True) -> list[list[tuple[int, int, int, int]]]:
    """Clean planar directional dark-brown hair shading (NO stripes, NO noise, NO 4-sided borders)."""
    P = R54_PAL
    grid = []
    for y in range(h):
        row = []
        frac = y / max(1, h - 1)
        for x in range(w):
            if top_lit:
                if frac < 0.28:
                    c = P["hr_hi"]
                elif frac < 0.72:
                    c = P["hr_mid"]
                elif frac < 0.90:
                    c = P["hr_sh"]
                else:
                    c = P["hr_ao"]
            else:
                if frac < 0.18:
                    c = P["hr_sh"]
                elif frac < 0.75:
                    c = P["hr_mid"]
                else:
                    c = P["hr_sh"]
            row.append(c)
        grid.append(row)
    return grid


def main() -> None:
    tex = Image.open(R53_TEX).convert("RGBA")
    P = R54_PAL

    # 1. Face (0,0,48,48)
    blit_grid(tex, (0, 0, 48, 48), build_r54_face_24())

    # 2. Head Sides (48..144, 0..48) & Head Back (144..192, 0..48) in matching peach-sand skin + upper hair root
    side_grid = []
    for y in range(16):
        row = []
        for x in range(16):
            if y < 3:
                row.append(P["hr_sh"])
            elif y < 5:
                row.append(P["sk_sh"])
            elif y > 13:
                row.append(P["sk_deep"])
            else:
                row.append(P["sk_hi"] if x < 8 else P["sk_mid"])
        side_grid.append(row)
    blit_grid(tex, (48, 0, 96, 48), side_grid)
    blit_grid(tex, (96, 0, 144, 48), side_grid)
    blit_grid(tex, (144, 0, 192, 48), make_planar_hair_island(16, 16, top_lit=False))

    # 3. Ears (192..240, 0..24) & Neck (192..240, 24..48)
    ear_grid = [[P["sk_sh"] if (2 <= x <= 5 and 2 <= y <= 5) else P["sk_hi"] for x in range(8)] for y in range(8)]
    blit_grid(tex, (192, 0, 216, 24), ear_grid)
    blit_grid(tex, (216, 0, 240, 24), ear_grid)
    neck_grid = [[P["sk_ao"] if y < 2 else (P["sk_deep"] if y < 5 else P["sk_sh"]) for _ in range(16)] for y in range(8)]
    blit_grid(tex, (192, 24, 240, 48), neck_grid)

    # 4. Dedicated Hair Islands (y=48..96)
    blit_grid(tex, (0, 48, 48, 96),   make_planar_hair_island(16, 16, top_lit=True))   # crown hi
    blit_grid(tex, (48, 48, 96, 96),  make_planar_hair_island(16, 16, top_lit=False))  # crown md
    blit_grid(tex, (96, 48, 144, 96), make_planar_hair_island(16, 16, top_lit=True))   # side W
    blit_grid(tex, (144, 48, 192, 96),make_planar_hair_island(16, 16, top_lit=True))   # side E
    blit_grid(tex, (192, 48, 224, 96),make_planar_hair_island(12, 16, top_lit=True))   # fringe
    blit_grid(tex, (224, 48, 256, 96),make_planar_hair_island(12, 16, top_lit=False))  # back tier

    out_tex = R54_DIR / "textures" / "human_male_r54.png"
    out_tex.parent.mkdir(parents=True, exist_ok=True)
    tex.save(out_tex, "PNG")
    tex.crop((0, 0, 48, 48)).resize((384, 384), Image.Resampling.NEAREST).save(R54_DIR / "textures" / "human_male_r54_face_flat.png", "PNG")
    print(f"SAVED {out_tex} ({out_tex.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
