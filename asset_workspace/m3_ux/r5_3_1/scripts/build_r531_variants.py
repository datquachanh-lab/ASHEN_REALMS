"""
ASHEN REALMS: THE ETERNAL TOWER — R5.3.1 Targeted Human Male Facial Polish
Generates R531-A, R531-B, R531-C 256x256 textures (modifying ONLY UV_FACE 0..48,0..48)
and clones human_male_r53.bbmodel with 100% identical geometry, hair, costume, rig, and anims.
"""
from __future__ import annotations

import base64
import json
import pathlib
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R53_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_3"
R531_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_3_1"

sys.path.insert(0, str(R53_DIR / "scripts"))
from r53_textures import PAL, blit_grid, hex_rgba  # noqa: E402


def face_r531_a() -> list[list[tuple[int, int, int, int]]]:
    """
    R531-A: Minimal lower-face correction on 16x16 cand_1.
    Preserves cand_1 forehead, brows (y=5..6), and eyes (y=7..8) identically.
    Removes the prominent vertical nose square (y=10) and heavy dark 4x2 mouth block (y=11..12),
    replacing them with a subtle low-contrast horizontal 4x1 lower-face shading bar at y=11.
    """
    P = PAL
    M = {
        "H": P["hr_hi"],   "h": P["hr_mid"],  "d": P["hr_shad"],
        "S": P["sk_spec"], "L": P["sk_hi"],   "M": P["sk_mid"],  "C": P["sk_shad"],
        "D": P["sk_deep"], "O": P["sk_ao"],
        "B": P["brow_dk"], "b": P["brow_md"],
        "W": P["scl_bot"], "w": P["scl_top"],
        "P": P["iris_pup"],"U": P["iris_up"], "I": P["iris_md"], "i": P["iris_lo"],
        # Subtle low-contrast horizontal lower-face shading (~15-18% darker than mid skin)
        "n": hex_rgba("#A26B4F"),
        "m": hex_rgba("#9A6348"),
    }
    rows_16 = [
        #0123456789ABCDEF
        "hhHHHhhhhhhHHhhh",  # 0
        "dDDDDDDDhhhhhhhh",  # 1
        "CLSSLLLMMDDDDDDd",  # 2
        "CLLLLLLSSMMMMCDd",  # 3
        "CLLLLLLSSMMMMMCD",  # 4
        "CCBBbbMLLMbbBBCD",  # 5: preserved cand_1 brow
        "CCBBBBMLMMBBBBCD",  # 6: preserved cand_1 brow
        "CCwwUPMLMMPUwwCD",  # 7: preserved cand_1 eye
        "CMWWiIMMMMIiWWCD",  # 8: preserved cand_1 eye
        "CMLLLMMMMMMLLMCD",  # 9: clean cheek/mid-face
        "CCMLLMMMMMMLLCCD",  # 10: removed protruding vertical NN nose square
        "DCCMMMnnmmMMMCCD",  # 11: subtle low-contrast horizontal lower-face bar
        "DCCMMMMMMMMMMCCD",  # 12: clean skin below bar (no heavy 4x2 snout)
        "DCCMMMLLLLMMMCCD",  # 13: warm chin catchlight
        "DDCCCCCCCCCCCCDD",  # 14: soft jaw contour
        "OODDDDDDDDDDDDOO",  # 15: chin underside
    ]
    return [[M[ch] for ch in r] for r in rows_16]


def face_r531_b() -> list[list[tuple[int, int, int, int]]]:
    """
    R531-B: Reference-matched eye & lower-face correction (24x24 crisp pixel grid = 2x2 texels in 48x48).
    - Slimmer eyebrows (2 sub-px tall, y=7..8) touching eyes directly (0 skin gap).
    - Taller, clearer eyes (3 sub-px tall, y=9..11; outer 3px warm-ivory sclera + inner 3px deep iris/pupil).
    - Subtle low-contrast horizontal 6x2 lower-face bar (y=17..18, x=9..14) matching 03_face_closeup.png.
    """
    P = PAL
    M = {
        "H": P["hr_hi"],   "h": P["hr_mid"],  "d": P["hr_shad"],
        "S": P["sk_spec"], "L": P["sk_hi"],   "M": P["sk_mid"],  "C": P["sk_shad"],
        "D": P["sk_deep"], "O": P["sk_ao"],
        "B": P["brow_dk"], "b": P["brow_md"],
        "W": P["scl_bot"], "v": P["scl_mid"], "w": P["scl_top"],
        "P": P["iris_pup"],"U": P["iris_up"], "I": P["iris_md"], "i": P["iris_lo"],
        "n": hex_rgba("#A36C50"),
        "m": hex_rgba("#9A6348"),
    }
    rows_24 = [
        #012345678901234567890123
        "hhhhHHHHhhhhhhHHHhhhhhhh",  # 0
        "dDDDDDDDDDDDdhhhhhhhhhhd",  # 1
        "CDDDDDDDDDDDdddddhhhhddd",  # 2
        "CCLLSSSSLLLMMMMDDDDDDDdd",  # 3
        "CCLLLLLLLLLSSMMMMMMDDDDC",  # 4
        "CCLLLLLLLLLSSMMMMMMMCCDC",  # 5
        "CCCLLLLLLLLSSMMMMMMMMCCD",  # 6
        "CCCBBBBbbMMLLMMbbBBBBCCD",  # 7: slimmer 2-row brow upper
        "CCCBBBBBBMMLLMMBBBBBBCCD",  # 8: slimmer 2-row brow lower (0 gap to eye!)
        "DCCwwwUPPMMLLMMPPUwwwCCD",  # 9: taller 3-row eye (row 1: upper lid sclera + pupil)
        "DCMvvvIPPMMMMMMPPIvvvCCD",  # 10: eye row 2 (crisp outer sclera + inner iris)
        "DCMWWWiiIMMMMMMIiiWWWCCD",  # 11: eye row 3 (clean ivory sclera + chestnut lower iris)
        "DCMLLLLLLMMMMMMLLLLLMCCD",  # 12: malar cheek plane
        "DCCMMMMMMMMMMMMMMMMMMCCD",  # 13: mid-face plane
        "DCCMMMMMMMMMMMMMMMMMMCCD",  # 14: clean nose bridge (no vertical dark block)
        "DDCCMMMMMMMMMMMMMMMMCCDD",  # 15
        "DDCCMMMMMMMMMMMMMMMMCCDD",  # 16
        "DDCCMMMMMMnnmmMMMMMMCCDD",  # 17: subtle horizontal 6x2 lower-face bar (upper)
        "DDCCMMMMMMmmmmMMMMMMCCDD",  # 18: subtle horizontal 6x2 lower-face bar (lower)
        "DDCCMMMMMMMMMMMMMMMMCCDD",  # 19
        "DDDCCMMMMMMLLLLMMMMMCCDD",  # 20: warm chin catchlight
        "DDDCCCCCCCCCCCCCCCCCCCCD",  # 21
        "OOODDDDDCCCCCCCCCCDDDDOO",  # 22
        "OOOODDDDDDDDDDDDDDDDDOOO",  # 23
    ]
    return [[M[ch] for ch in r] for r in rows_24]


def face_r531_c() -> list[list[tuple[int, int, int, int]]]:
    """
    R531-C: Reference-matched facial composition & cohesive planar shading refinement (24x24).
    - Builds on R531-B slimmer brows + taller crisp eyes + subtle horizontal lower-face bar.
    - Adds cohesive warm-tan nose-bridge highlight, cheek-to-jaw planar transitions,
      soft outer-eye socket hint, and blended lower-face bar edges matching 03_face_closeup.png.
    """
    P = PAL
    M = {
        "H": P["hr_hi"],   "h": P["hr_mid"],  "d": P["hr_shad"],
        "S": P["sk_spec"], "L": P["sk_hi"],   "M": P["sk_mid"],  "C": P["sk_shad"],
        "D": P["sk_deep"], "O": P["sk_ao"],
        "B": P["brow_dk"], "b": P["brow_md"],
        "W": P["scl_bot"], "v": P["scl_mid"], "w": P["scl_top"],
        "P": P["iris_pup"],"U": P["iris_up"], "I": P["iris_md"], "i": P["iris_lo"],
        "s": hex_rgba("#A87054"),  # subtle eye-corner / brow-shadow transition
        "n": hex_rgba("#A36C50"),
        "m": hex_rgba("#996247"),
    }
    rows_24 = [
        #012345678901234567890123
        "hhhhHHHHhhhhhhHHHhhhhhhh",  # 0
        "dDDDDDDDDDDDdhhhhhhhhhhd",  # 1
        "CDDDDDDDDDDDdddddhhhhddd",  # 2
        "CCLLSSSSLLLMMMMDDDDDDDdd",  # 3
        "CCLLLLLLLSSLLMMMMMMDDDDC",  # 4
        "CCLLLLLLLSSLLMMMMMMMCCDC",  # 5
        "CCCLLLLLLSSLLMMMMMMMMCCD",  # 6: brow-bone catchlight centered on nose bridge
        "CCCBBBBbbMLLLLMbbBBBBCCD",  # 7: slimmer 2-row brow + lit bridge
        "CCCBBBBBBMMLLMMBBBBBBCCD",  # 8: crisp 0-gap brow base
        "DCswwwUPPMMLLMMPPUwwwsCD",  # 9: subtle outer-socket plane + upper eye
        "DCMvvvIPPMMLLMMPPIvvvCCD",  # 10: crisp sclera + iris + warm bridge
        "DCMWWWiiIMMMMMMIiiWWWCCD",  # 11: lower eye row
        "DCLLLLLLLMMLLMMLLLLLLMCD",  # 12: cohesive upper malar + bridge highlight
        "DCCMLLLLLMMMMMMLLLLLMCCD",  # 13: soft cheek-to-midface gradient
        "DCCMMLLLMMMMMMMMLLLMMCCD",  # 14: natural mid-cheek transition
        "DDCCMMMMMMLLLLMMMMMMCCDD",  # 15: subtle upper-mouth plane highlight
        "DDCCMMMMMMMMMMMMMMMMCCDD",  # 16: clean transition above lower-face bar
        "DDCCMMMMMsnnnnmsMMMMCCDD",  # 17: subtle 6x2 lower-face bar with soft flanking s-tone
        "DDCCMMMMMsmmmmmsMMMMCCDD",  # 18: subtle lower-face bar lower row
        "DDCCMMMMMMCCCCMMMMMMCCDD",  # 19: soft under-mouth chin shadow
        "DDDCCMMMMLLLLLLMMMMMCCDD",  # 20: warm chin plane catchlight
        "DDDCCCCMMCCCCCCMMCCCCCCd" if False else "DDDCCCCMMCCCCCCMMCCCCCCD",  # 21
        "OOODDDDDCCCCCCCCCCDDDDOO",  # 22
        "OOOODDDDDDDDDDDDDDDDDOOO",  # 23
    ]
    return [[M[ch] for ch in r] for r in rows_24]


def main() -> None:
    for sub in ("textures", "bbmodel", "blender", "renders", "scripts", "client_qa"):
        (R531_DIR / sub).mkdir(parents=True, exist_ok=True)

    base_tex_path = R53_DIR / "textures" / "human_male_r53.png"
    base_bb_path = R53_DIR / "bbmodel" / "human_male_r53.bbmodel"
    base_bb = json.loads(base_bb_path.read_text(encoding="utf-8"))

    variants = {
        "a": ("human_male_r531_a", face_r531_a()),
        "b": ("human_male_r531_b", face_r531_b()),
        "c": ("human_male_r531_c", face_r531_c()),
    }

    for key, (model_id, face_grid) in variants.items():
        tex_img = Image.open(base_tex_path).convert("RGBA")
        blit_grid(tex_img, (0, 0, 48, 48), face_grid)
        tex_out = R531_DIR / "textures" / f"{model_id}.png"
        tex_img.save(tex_out, "PNG")

        # Save flat 192x192 nearest-neighbor face crop for side-by-side sheet
        flat_crop = tex_img.crop((0, 0, 48, 48)).resize((384, 384), Image.Resampling.NEAREST)
        flat_crop.save(R531_DIR / "textures" / f"{model_id}_face_flat.png", "PNG")

        # Clone human_male_r53.bbmodel identically, changing only model/texture identifiers
        bb = json.loads(json.dumps(base_bb))
        bb["name"] = model_id
        bb["model_identifier"] = model_id
        b64 = base64.b64encode(tex_out.read_bytes()).decode("ascii")
        if bb.get("textures"):
            bb["textures"][0]["name"] = model_id
            bb["textures"][0]["path"] = str(tex_out)
            bb["textures"][0]["source"] = f"data:image/png;base64,{b64}"
        bb_out = R531_DIR / "bbmodel" / f"{model_id}.bbmodel"
        bb_out.write_text(json.dumps(bb, indent=2), encoding="utf-8")

        print(f"BUILT {model_id}: tex={tex_out.stat().st_size}B, bb={bb_out.stat().st_size}B, elems={len(bb['elements'])}, anims={len(bb['animations'])}")


if __name__ == "__main__":
    main()
