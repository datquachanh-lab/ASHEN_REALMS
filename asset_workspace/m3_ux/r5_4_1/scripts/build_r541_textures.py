"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.1 Phase 2
Generates human_male_r541.png (256x256 RGBA):
- Preserves y=96..256 (R5.3 body, armor, gloves, boots, cape) bit-identically from human_male_r53.png
- Upgrades (0,0,48,48) face to native 48x48 crisp pixel art resolving R541-FACE-001..006
- Upgrades hair islands (y=48..96) to warmer chestnut with clear value separation (R541-HAIR-005)
"""
from __future__ import annotations

import pathlib
import sys
from PIL import Image

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R53_TEX = ROOT / "asset_workspace" / "m3_ux" / "r5_3" / "textures" / "human_male_r53.png"
R541_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_4_1"

sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_3" / "scripts"))
from r53_textures import blit_grid, hex_rgba  # noqa: E402


R541_PAL = {
    # Bright, warm peach-cream skin calibrated for MC 1.21.4 daylight (R541-FACE-006)
    "sk_lit":   hex_rgba("#F6C9A0"),  # main sunlit face
    "sk_hi":    hex_rgba("#F1BF94"),  # upper cheek / soft mid
    "sk_mid":   hex_rgba("#EAB486"),  # gentle temple / side transition
    "sk_sh":    hex_rgba("#E0A676"),  # hairline / ear shadow
    "sk_deep":  hex_rgba("#D29464"),  # under-chin / jaw rim
    "sk_ao":    hex_rgba("#BD7E50"),  # neck / deep AO

    # Facial Artwork (native 48x48 matching OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png)
    "brow_dk":  hex_rgba("#22120A"),
    "brow_md":  hex_rgba("#381E11"),
    "lash":     hex_rgba("#1E0F08"),
    "scl_top":  hex_rgba("#EAE3DC"),
    "scl_wht":  hex_rgba("#FAF6F2"),
    "iris_dk":  hex_rgba("#461D09"),
    "iris_md":  hex_rgba("#723615"),
    "iris_hi":  hex_rgba("#8A431C"),
    "pupil":    hex_rgba("#1A0A04"),
    "glint":    hex_rgba("#FFFFFF"),
    "nose":     hex_rgba("#ECC095"),  # ultra-subtle <5% delta warm peach (R541-FACE-003)
    "mouth":    hex_rgba("#A36645"),  # thin 1px horizontal line (R541-FACE-004)
    "mouth_e":  hex_rgba("#CA906B"),

    # Rich Warm Chestnut Hair (R541-HAIR-005)
    "hr_hi":    hex_rgba("#74472B"),
    "hr_lit":   hex_rgba("#623A22"),
    "hr_mid":   hex_rgba("#502E1A"),
    "hr_sh":    hex_rgba("#3D2212"),
    "hr_ao":    hex_rgba("#2C160B"),
}


def build_r541_face_48() -> list[list[tuple[int, int, int, int]]]:
    """
    Native 48x48 crisp pixel-art face:
    - Smooth unified warm peach skin without lower-face horizontal banding (R541-FACE-005/006)
    - Sleek dark-espresso brows with 2px skin gap above eyes, subtle heroic angle (R541-FACE-002)
    - Wider, less-tall rectangular eyes with crisp 1px upper lash, outer sclera, inner iris+pupil, 2x2 catchlight (R541-FACE-001)
    - Ultra-subtle 1-tone nose tint (R541-FACE-003)
    - Clean 1px-tall thin horizontal mouth line (R541-FACE-004)
    """
    P = R541_PAL
    grid = [[P["sk_lit"] for _ in range(48)] for _ in range(48)]

    def fill_rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for yy in range(max(0, y0), min(48, y1)):
            for xx in range(max(0, x0), min(48, x1)):
                grid[yy][xx] = col

    # Subtle top hairline shadow under bangs (asymmetric: left bangs dip lower, right forehead open)
    fill_rect(0, 0, 48, 2, P["hr_sh"])
    fill_rect(0, 2, 24, 4, P["sk_sh"])
    fill_rect(24, 2, 44, 3, P["sk_hi"])
    fill_rect(44, 2, 48, 4, P["sk_sh"])

    # Gentle side temple framing (zero horizontal banding across lower face/chin!)
    fill_rect(0, 4, 2, 47, P["sk_hi"])
    fill_rect(46, 4, 48, 47, P["sk_hi"])
    fill_rect(0, 47, 48, 48, P["sk_hi"])

    # Sleek tapered eyebrows (R541-FACE-002): y=14..17, leaving clean 2px skin gap above eyes (y=19)
    # Left viewer brow (x=5..18): outer high at y=14..16, inner angled slightly down to y=15..17
    fill_rect(5, 14, 7, 16, P["brow_md"])
    fill_rect(7, 14, 13, 17, P["brow_dk"])
    fill_rect(13, 15, 18, 17, P["brow_dk"])
    fill_rect(18, 16, 19, 17, P["brow_md"])

    # Right viewer brow (x=29..42): mirror
    fill_rect(41, 14, 43, 16, P["brow_md"])
    fill_rect(35, 14, 41, 17, P["brow_dk"])
    fill_rect(30, 15, 35, 17, P["brow_dk"])
    fill_rect(29, 16, 30, 17, P["brow_md"])

    # Crisp horizontal-proportioned eyes (R541-FACE-001): y=19..27 (8px tall, 12px wide -> 3:2 ratio)
    # Left viewer eye: x=6..18 (outer sclera x=6..11, inner iris/pupil x=11..18)
    fill_rect(6, 19, 18, 20, P["lash"])      # crisp 1px upper lash line
    fill_rect(6, 20, 11, 21, P["scl_top"])   # subtle upper sclera shadow
    fill_rect(6, 21, 11, 27, P["scl_wht"])   # crisp outer white sclera
    fill_rect(11, 20, 18, 26, P["iris_md"])  # chestnut iris
    fill_rect(12, 21, 16, 25, P["pupil"])    # dark pupil core
    fill_rect(11, 26, 18, 27, P["iris_dk"])  # lower iris rim
    fill_rect(16, 23, 18, 26, P["iris_hi"])  # warm chestnut inner highlight
    fill_rect(15, 20, 17, 22, P["glint"])    # 2x2 crisp white catchlight

    # Right viewer eye: x=30..42 (inner iris/pupil x=30..37, outer sclera x=37..42)
    fill_rect(30, 19, 42, 20, P["lash"])
    fill_rect(37, 20, 42, 21, P["scl_top"])
    fill_rect(37, 21, 42, 27, P["scl_wht"])
    fill_rect(30, 20, 37, 26, P["iris_md"])
    fill_rect(32, 21, 36, 25, P["pupil"])
    fill_rect(30, 26, 37, 27, P["iris_dk"])
    fill_rect(30, 23, 32, 26, P["iris_hi"])
    fill_rect(31, 20, 33, 22, P["glint"])

    # Ultra-subtle nose tint (R541-FACE-003): barely-there 6x3 warm peach
    fill_rect(21, 30, 27, 33, P["nose"])

    # Thin crisp horizontal mouth line (R541-FACE-004): 1px tall at y=38, x=19..29
    fill_rect(19, 38, 29, 39, P["mouth"])
    grid[38][18] = P["mouth_e"]
    grid[38][29] = P["mouth_e"]

    return grid


def make_planar_hair_island(w: int, h: int, mode: str = "crown_hi") -> list[list[tuple[int, int, int, int]]]:
    """Rich non-flat chestnut hair shading with clear plane separation (R541-HAIR-005)."""
    P = R541_PAL
    grid = []
    for y in range(h):
        row = []
        frac = y / max(1, h - 1)
        for x in range(w):
            if mode == "crown_hi":
                c = P["hr_hi"] if frac < 0.42 else (P["hr_lit"] if frac < 0.78 else P["hr_mid"])
            elif mode == "crown_md":
                c = P["hr_lit"] if frac < 0.35 else (P["hr_mid"] if frac < 0.78 else P["hr_sh"])
            elif mode == "fringe":
                c = P["hr_lit"] if frac < 0.30 else (P["hr_mid"] if frac < 0.72 else P["hr_sh"])
            elif mode == "side":
                c = P["hr_lit"] if frac < 0.28 else (P["hr_mid"] if frac < 0.74 else P["hr_sh"])
            else:  # back
                c = P["hr_mid"] if frac < 0.35 else (P["hr_sh"] if frac < 0.80 else P["hr_ao"])
            row.append(c)
        grid.append(row)
    return grid


def main() -> None:
    tex = Image.open(R53_TEX).convert("RGBA")
    r53_ref = Image.open(R53_TEX).convert("RGBA")
    P = R541_PAL

    # 1. Face (0,0,48,48) — native 48x48
    blit_grid(tex, (0, 0, 48, 48), build_r541_face_48())

    # 2. Head Sides (48..144, 0..48) & Head Back (144..192, 0..48)
    side_grid = []
    for y in range(16):
        row = []
        for x in range(16):
            if y < 3:
                row.append(P["hr_sh"])
            elif y < 5:
                row.append(P["sk_sh"])
            elif y > 13:
                row.append(P["sk_mid"])
            else:
                row.append(P["sk_lit"] if x < 9 else P["sk_hi"])
        side_grid.append(row)
    blit_grid(tex, (48, 0, 96, 48), side_grid)
    blit_grid(tex, (96, 0, 144, 48), side_grid)
    blit_grid(tex, (144, 0, 192, 48), make_planar_hair_island(16, 16, mode="back"))

    # 3. Ears (192..240, 0..24) & Neck (192..240, 24..48)
    ear_grid = [[P["sk_sh"] if (2 <= x <= 5 and 2 <= y <= 5) else P["sk_hi"] for x in range(8)] for y in range(8)]
    blit_grid(tex, (192, 0, 216, 24), ear_grid)
    blit_grid(tex, (216, 0, 240, 24), ear_grid)
    neck_grid = [[P["sk_deep"] if y < 2 else (P["sk_sh"] if y < 5 else P["sk_hi"]) for _ in range(16)] for y in range(8)]
    blit_grid(tex, (192, 24, 240, 48), neck_grid)

    # 4. Dedicated Hair Islands (y=48..96)
    blit_grid(tex, (0, 48, 48, 96),    make_planar_hair_island(16, 16, mode="crown_hi"))
    blit_grid(tex, (48, 48, 96, 96),   make_planar_hair_island(16, 16, mode="crown_md"))
    blit_grid(tex, (96, 48, 144, 96),  make_planar_hair_island(16, 16, mode="side"))
    blit_grid(tex, (144, 48, 192, 96), make_planar_hair_island(16, 16, mode="side"))
    blit_grid(tex, (192, 48, 224, 96), make_planar_hair_island(12, 16, mode="fringe"))
    blit_grid(tex, (224, 48, 256, 96), make_planar_hair_island(12, 16, mode="back"))

    # Assert y=96..256 bit-identical to R5.3 body
    assert tex.crop((0, 96, 256, 256)).tobytes() == r53_ref.crop((0, 96, 256, 256)).tobytes(), "Body texture modified!"

    out_tex = R541_DIR / "textures" / "human_male_r541.png"
    out_tex.parent.mkdir(parents=True, exist_ok=True)
    tex.save(out_tex, "PNG")
    tex.crop((0, 0, 48, 48)).resize((384, 384), Image.Resampling.NEAREST).save(R541_DIR / "textures" / "human_male_r541_face_flat.png", "PNG")
    print(f"SAVED {out_tex} ({out_tex.stat().st_size} bytes) [BODY_BIT_IDENTICAL=TRUE]")


if __name__ == "__main__":
    main()
