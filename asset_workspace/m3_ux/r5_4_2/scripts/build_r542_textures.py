"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.2 Track A (Face & Hair Texture Finalization)
Generates human_male_r542.png (256x256 RGBA):
- Preserves y=96..256 body/armor/cape bit-identically from R5.3
- Refines native 48x48 face (R542-ART-001..003): larger ~65% chestnut iris, consistent top-left catchlight,
  2px upper lash, bold 3px confident brows with 1px inner gap, subtle under-fringe & temple planes,
  preserved subtle nose tint & 1px horizontal calm-smile mouth, ZERO chin banding.
- Strengthens warm chestnut hair plane contrast (R542-ART-007) across crown, fringe, side, and back islands.
"""
from __future__ import annotations

import pathlib
import sys
from PIL import Image

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R53_TEX = ROOT / "asset_workspace" / "m3_ux" / "r5_3" / "textures" / "human_male_r53.png"
R542_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_4_2"

sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_3" / "scripts"))
from r53_textures import blit_grid, hex_rgba  # noqa: E402


R542_PAL = {
    # Warm sunlit peach-cream skin (R542-ART-003)
    "sk_lit":   hex_rgba("#F6C79C"),
    "sk_hi":    hex_rgba("#F0BD8E"),
    "sk_mid":   hex_rgba("#E8B07F"),
    "sk_sh":    hex_rgba("#DCA06F"),
    "sk_deep":  hex_rgba("#CE8F5E"),
    "sk_ao":    hex_rgba("#B8794B"),

    # Face Details (R542-ART-001, 002)
    "brow_dk":  hex_rgba("#201008"),
    "brow_md":  hex_rgba("#351C0F"),
    "lash":     hex_rgba("#1A0C06"),
    "scl_top":  hex_rgba("#EAE2DB"),
    "scl_wht":  hex_rgba("#FAF6F1"),
    "iris_dk":  hex_rgba("#461C08"),
    "iris_md":  hex_rgba("#763715"),
    "iris_hi":  hex_rgba("#90471D"),
    "pupil":    hex_rgba("#190904"),
    "glint":    hex_rgba("#FFFFFF"),
    "nose":     hex_rgba("#ECC095"),
    "mouth":    hex_rgba("#A26544"),
    "mouth_e":  hex_rgba("#C98E68"),

    # Warm Chestnut Hair Material Planes (R542-ART-007)
    "hr_top":   hex_rgba("#7D4E30"),  # sunlit crown top
    "hr_lit":   hex_rgba("#673E24"),  # upper/front lock plane
    "hr_mid":   hex_rgba("#522F1A"),  # core chestnut
    "hr_sh":    hex_rgba("#3D2111"),  # lower / recessed plane
    "hr_ao":    hex_rgba("#2A150A"),  # deep under-layer shadow
}


def build_r542_face_48() -> list[list[tuple[int, int, int, int]]]:
    P = R542_PAL
    grid = [[P["sk_lit"] for _ in range(48)] for _ in range(48)]

    def fill_rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for yy in range(max(0, y0), min(48, y1)):
            for xx in range(max(0, x0), min(48, x1)):
                grid[yy][xx] = col

    # Subtle top under-fringe ambient shadow (asymmetric matching front fringe + open right forehead notch)
    fill_rect(0, 0, 48, 2, P["hr_sh"])
    fill_rect(0, 2, 23, 5, P["sk_mid"])
    fill_rect(23, 2, 43, 3, P["sk_hi"])
    fill_rect(43, 2, 48, 5, P["sk_mid"])

    # Gentle temple framing on outer edges ONLY (zero horizontal chin banding!)
    fill_rect(0, 5, 2, 46, P["sk_hi"])
    fill_rect(46, 5, 48, 46, P["sk_hi"])
    fill_rect(0, 47, 48, 48, P["sk_hi"])

    # Confident thick dark-espresso eyebrows (R542-ART-002): 3px tall, closer to eyes (1px inner gap)
    # Left viewer brow (x=4..19, sloping downward-inward from y=14..17 to y=15..18)
    fill_rect(4, 14, 6, 16, P["brow_md"])
    fill_rect(6, 14, 13, 17, P["brow_dk"])
    fill_rect(13, 15, 19, 18, P["brow_dk"])
    # Right viewer brow (x=29..44, mirror)
    fill_rect(42, 14, 44, 16, P["brow_md"])
    fill_rect(35, 14, 42, 17, P["brow_dk"])
    fill_rect(29, 15, 35, 18, P["brow_dk"])

    # Refined Hero Eyes (R542-ART-001): y=19..27, 13px wide (x=5..18 & x=30..43)
    # Larger rich chestnut iris (~62% width = 8px, outer sclera = 5px), 1px upper lash + 1px crease, consistent top-left glint
    # Left viewer eye (outer sclera x=5..10, iris/pupil x=10..18)
    fill_rect(5, 19, 18, 21, P["lash"])       # crisp 2px upper eyelid/lash at top-inner weight
    fill_rect(5, 20, 10, 21, P["brow_md"])    # slight outer lash taper
    fill_rect(5, 21, 10, 22, P["scl_top"])
    fill_rect(5, 22, 10, 27, P["scl_wht"])
    fill_rect(10, 21, 18, 26, P["iris_md"])   # large chestnut iris
    fill_rect(12, 22, 16, 25, P["pupil"])     # dark pupil core
    fill_rect(10, 26, 18, 27, P["iris_dk"])   # lower iris rim
    fill_rect(15, 23, 18, 26, P["iris_hi"])   # rich inner chestnut gleam
    fill_rect(11, 21, 13, 23, P["glint"])     # consistent top-left 2x2 catchlight

    # Right viewer eye (iris/pupil x=30..38, outer sclera x=38..43)
    fill_rect(30, 19, 43, 21, P["lash"])
    fill_rect(38, 20, 43, 21, P["brow_md"])
    fill_rect(38, 21, 43, 22, P["scl_top"])
    fill_rect(38, 22, 43, 27, P["scl_wht"])
    fill_rect(30, 21, 38, 26, P["iris_md"])
    fill_rect(32, 22, 36, 25, P["pupil"])
    fill_rect(30, 26, 38, 27, P["iris_dk"])
    fill_rect(35, 23, 38, 26, P["iris_hi"])
    fill_rect(31, 21, 33, 23, P["glint"])     # consistent top-left 2x2 catchlight

    # Subtle warm peach nose tint (preserved from R5.4.1, zero harsh box)
    fill_rect(21, 30, 27, 33, P["nose"])

    # Clean thin 1px calm-smile horizontal mouth line (y=38, subtle 1px corner upturn tip)
    fill_rect(19, 38, 29, 39, P["mouth"])
    grid[37][18] = P["mouth_e"]
    grid[37][29] = P["mouth_e"]

    return grid


def make_hair_island(w: int, h: int, mode: str) -> list[list[tuple[int, int, int, int]]]:
    """Deliberate non-striped, non-noisy plane-separated chestnut hair islands (R542-ART-007)."""
    P = R542_PAL
    grid = []
    for y in range(h):
        row = []
        yf = y / max(1, h - 1)
        for x in range(w):
            xf = x / max(1, w - 1)
            if mode == "crown_hi":
                c = P["hr_top"] if yf < 0.48 else (P["hr_lit"] if yf < 0.85 else P["hr_mid"])
            elif mode == "crown_md":
                c = P["hr_lit"] if yf < 0.42 else (P["hr_mid"] if yf < 0.85 else P["hr_sh"])
            elif mode == "fringe":
                # Slight bevel highlight near top-left crest + soft tip transition
                if yf < 0.28 and xf < 0.70:
                    c = P["hr_top"]
                elif yf < 0.72:
                    c = P["hr_lit"]
                else:
                    c = P["hr_mid"]
            elif mode == "side":
                c = P["hr_lit"] if yf < 0.35 else (P["hr_mid"] if yf < 0.78 else P["hr_sh"])
            else:  # back
                c = P["hr_mid"] if yf < 0.40 else (P["hr_sh"] if yf < 0.82 else P["hr_ao"])
            row.append(c)
        grid.append(row)
    return grid


def main() -> None:
    tex = Image.open(R53_TEX).convert("RGBA")
    r53_ref = Image.open(R53_TEX).convert("RGBA")
    P = R542_PAL

    blit_grid(tex, (0, 0, 48, 48), build_r542_face_48())

    # Bright ear-area & head side skin matching front face (so exposed 3D ear stands out crisply like Ref Side!)
    side_grid = []
    for y in range(16):
        row = []
        for x in range(16):
            if y < 3:
                row.append(P["hr_sh"])
            elif y < 4:
                row.append(P["sk_mid"])
            elif y > 14:
                row.append(P["sk_mid"])
            else:
                row.append(P["sk_lit"] if x < 11 else P["sk_hi"])
        side_grid.append(row)
    blit_grid(tex, (48, 0, 96, 48), side_grid)
    blit_grid(tex, (96, 0, 144, 48), side_grid)
    blit_grid(tex, (144, 0, 192, 48), make_hair_island(16, 16, "back"))

    # Crisp 3D Ear (192..240, 0..24) & Neck (192..240, 24..48)
    ear_grid = [
        [P["sk_sh"] if (2 <= x <= 4 and 2 <= y <= 5) else P["sk_lit"] for x in range(8)]
        for y in range(8)
    ]
    blit_grid(tex, (192, 0, 216, 24), ear_grid)
    blit_grid(tex, (216, 0, 240, 24), ear_grid)
    neck_grid = [[P["sk_deep"] if y < 2 else (P["sk_sh"] if y < 5 else P["sk_hi"]) for _ in range(16)] for y in range(8)]
    blit_grid(tex, (192, 24, 240, 48), neck_grid)

    # Dedicated Hair Islands (y=48..96)
    blit_grid(tex, (0, 48, 48, 96),    make_hair_island(16, 16, "crown_hi"))
    blit_grid(tex, (48, 48, 96, 96),   make_hair_island(16, 16, "crown_md"))
    blit_grid(tex, (96, 48, 144, 96),  make_hair_island(16, 16, "side"))
    blit_grid(tex, (144, 48, 192, 96), make_hair_island(16, 16, "side"))
    blit_grid(tex, (192, 48, 224, 96), make_hair_island(12, 16, "fringe"))
    blit_grid(tex, (224, 48, 256, 96), make_hair_island(12, 16, "back"))

    # Verify body region bit-identical to R5.3
    assert tex.crop((0, 96, 256, 256)).tobytes() == r53_ref.crop((0, 96, 256, 256)).tobytes(), "Body texture altered!"

    out_tex = R542_DIR / "textures" / "human_male_r542.png"
    out_tex.parent.mkdir(parents=True, exist_ok=True)
    tex.save(out_tex, "PNG")
    tex.crop((0, 0, 48, 48)).resize((384, 384), Image.Resampling.NEAREST).save(R542_DIR / "textures" / "human_male_r542_face_flat.png", "PNG")
    print(f"SAVED {out_tex} ({out_tex.stat().st_size} bytes) [BODY_BIT_IDENTICAL=TRUE]")


if __name__ == "__main__":
    main()
