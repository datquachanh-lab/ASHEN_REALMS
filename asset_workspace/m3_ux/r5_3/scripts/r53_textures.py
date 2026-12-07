"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R5.3
Hand-Crafted Reference-Faithful Pixel Art Texture Atlas Generator (human_male_r53)
=================================================================================
Strictly anchored to: asset_workspace/m3_ux/originals/VREF-UI-MAIN/Human-Male.webp

BANNED & ABSENT:
- ZERO solid() single-color tiles
- ZERO modulo/hash procedural noise ((cx*7+cy*13)%5)
- ZERO 1px barcode stripes or checkerboards
- ZERO semi-realistic portrait noise or anime eye sparkles

Produces 256x256 sRGB PNG atlases for:
- cand_1: 16x16 Authentic Voxel-Knight (exact 1:1 native pixel grid of Human-Male.webp)
- cand_2: 24x24 High-Craft Fantasy RPG (coherent 2-4px pixel clusters, angled brow & lash shadow)
- cand_3: 16x16 + 3D Micro-Voxel Brow & Fringe Relief (calibrated socket/forehead AO for 3D relief)
"""

from __future__ import annotations

import os
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from PIL import Image

TEX_W = 256
TEX_H = 256

# ---------------------------------------------------------------------------
# Dedicated Non-Overlapping 256x256 UV Atlas Islands
# ---------------------------------------------------------------------------
UV_FACE             = (0,   0,  48,  48)
UV_HEAD_SIDE_W      = (48,  0,  96,  48)   # -X (Character Left / Viewer Right 3/4 side): u0=Front, u1=Back
UV_HEAD_SIDE_E      = (96,  0, 144,  48)   # +X (Character Right / Viewer Left side): u0=Back, u1=Front
UV_HEAD_BACK        = (144, 0, 192,  48)
UV_EAR_L            = (192, 0, 216,  24)   # -X sculpted 3D ear
UV_EAR_R            = (216, 0, 240,  24)   # +X sculpted 3D ear
UV_NECK_SKIN        = (192, 24, 240, 48)
UV_BROW_3D          = (240, 0, 256,  24)
UV_HAIR_SCALP_AO    = (240, 24, 256, 48)

UV_HAIR_CROWN_HI    = (0,  48,  48,  96)
UV_HAIR_CROWN_MD    = (48, 48,  96,  96)
UV_HAIR_LOCK_SIDE_W = (96, 48, 144,  96)   # -X lock side: u0=Front, u1=Back
UV_HAIR_LOCK_SIDE_E = (144, 48, 192, 96)   # +X lock side: u0=Back, u1=Front
UV_HAIR_FRINGE      = (192, 48, 224, 96)
UV_HAIR_BACK_TIER   = (224, 48, 256, 96)

UV_TORSO_FRONT      = (0,  96,  48, 144)   # 16x24 (3x2 texels): V-collar navy + gold studs + steel chest + surcoat
UV_TORSO_BACK       = (48, 96,  96, 144)
UV_TORSO_SIDE       = (96, 96, 128, 144)
UV_CUIRASS_PLATE    = (128, 96, 160, 128)
UV_BUCKLE_GOLD      = (128, 128, 160, 144)
UV_BELT_FRONT       = (160, 96, 192, 112)
UV_BELT_WRAP        = (160, 112, 192, 128)
UV_SURCOAT_LOWER    = (160, 128, 192, 144)
UV_TASSET_R         = (192, 96, 224, 144)  # +X (Viewer Left) split hip tasset
UV_TASSET_L         = (224, 96, 256, 144)  # -X (Viewer Right) split hip tasset

UV_PAULDRON_TOP     = (0,  144,  32, 176)
UV_PAULDRON_SIDE    = (32, 144,  64, 176)
UV_GOLD_TRIM        = (64, 144,  96, 176)
UV_PAULDRON_UND     = (0,  176,  48, 192)
UV_LEATHER_STRAP    = (48, 176,  96, 192)
UV_ARM_BASE_R       = (96, 144, 128, 192)
UV_ARM_BASE_L       = (128, 144, 160, 192)
UV_VAMBRACE_3D      = (160, 144, 192, 176)
UV_GLOVE_HAND       = (192, 144, 224, 176)
UV_HAND_FINGERS     = (224, 144, 256, 176)
UV_SLEEVE_NAVY      = (160, 176, 208, 192)
UV_SKIN_FINGERS_TOP = (208, 176, 256, 192)

UV_LEG_TROUSER      = (0,  192,  32, 240)
UV_GREAVE_FRONT     = (32, 192,  64, 240)
UV_GREAVE_SIDE      = (64, 192,  96, 240)
UV_TROUSER_BOTTOM   = (0,  240,  96, 256)
UV_BOOT_FRONT       = (96, 192, 128, 224)
UV_BOOT_SIDE        = (96, 224, 128, 256)
UV_CAPE_OUTER       = (128, 192, 176, 256)
UV_CAPE_INNER       = (176, 192, 224, 256)
UV_DYN_ARMOR_T1     = (224, 192, 256, 224)
UV_DYN_ARMOR_T7     = (224, 224, 256, 256)


def hex_rgba(hx: str, a: int = 255) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# ---------------------------------------------------------------------------
# Reference-Sampled & Sclera/ACB-01 Calibrated sRGB Albedo Ramps
# (Exact match to human_male_palette_and_metrics.json `albedo_calibrated_hex`)
# ---------------------------------------------------------------------------
PAL = {
    # Warm Tanned Knight Skin (A:#CE9574 .. A:#784732)
    "sk_spec": hex_rgba("#CE9574"),
    "sk_hi":   hex_rgba("#C48B6A"),
    "sk_mid":  hex_rgba("#BC8262"),
    "sk_shad": hex_rgba("#B17758"),
    "sk_deep": hex_rgba("#9B6448"),
    "sk_ao":   hex_rgba("#784732"),

    # Facial Features (A:#382113 brow, A:#F2ECE6 sclera, A:#462C1D / #24160E iris, A:#844E36 bar)
    "brow_dk":  hex_rgba("#382113"),
    "brow_md":  hex_rgba("#4A2C1A"),
    "scl_top":  hex_rgba("#DDD3CA"),
    "scl_mid":  hex_rgba("#EAE2DA"),
    "scl_bot":  hex_rgba("#F2ECE6"),
    "iris_pup": hex_rgba("#24160E"),
    "iris_up":  hex_rgba("#2E1C12"),
    "iris_md":  hex_rgba("#3B2418"),
    "iris_lo":  hex_rgba("#462C1D"),
    "nose_sh":  hex_rgba("#9B6448"),
    "nose_wg":  hex_rgba("#A66D50"),
    "mouth_c":  hex_rgba("#844E36"),
    "mouth_e":  hex_rgba("#91593F"),

    # Dark Espresso-Chestnut Hair 5-Tone Ramp (A:#6E4326 .. A:#211108)
    "hr_spec": hex_rgba("#6E4326"),
    "hr_hi":   hex_rgba("#58341D"),
    "hr_mid":  hex_rgba("#442715"),
    "hr_shad": hex_rgba("#311B0E"),
    "hr_ao":   hex_rgba("#211108"),

    # Brushed Forged Steel 4-Tone + AO (A:#D6DCE2 .. A:#565E68)
    "st_spec": hex_rgba("#D6DCE2"),
    "st_hi":   hex_rgba("#B0B8C2"),
    "st_mid":  hex_rgba("#848D98"),
    "st_shad": hex_rgba("#565E68"),
    "st_ao":   hex_rgba("#3B424B"),

    # Antique Brass-Gold Trim 4-Tone + AO (A:#ECC96C .. A:#6B4D18)
    "gd_spec": hex_rgba("#ECC96C"),
    "gd_hi":   hex_rgba("#C99E44"),
    "gd_mid":  hex_rgba("#9C7428"),
    "gd_shad": hex_rgba("#6B4D18"),
    "gd_ao":   hex_rgba("#4B350F"),

    # Regal Medieval Royal-Navy Fabric 4-Tone + AO (A:#345CA3 .. A:#101E3F)
    "nv_spec": hex_rgba("#345CA3"),
    "nv_hi":   hex_rgba("#294A82"),
    "nv_mid":  hex_rgba("#23437E"),
    "nv_shad": hex_rgba("#182E5B"),
    "nv_ao":   hex_rgba("#101E3F"),

    # Dark Saddle & Mahogany War Leather (A:#684633 .. A:#1E1614)
    "lt_hi":   hex_rgba("#684633"),
    "lt_mid":  hex_rgba("#4B3123"),
    "lt_shad": hex_rgba("#322622"),
    "lt_ao":   hex_rgba("#1E1614"),

    # Dark Charcoal-Umber Padded Trousers & Fingerless Glove Leather
    "tr_hi":   hex_rgba("#443530"),
    "tr_mid":  hex_rgba("#322622"),
    "tr_shad": hex_rgba("#261D1A"),
    "tr_ao":   hex_rgba("#1E1614"),

    "gl_hi":   hex_rgba("#524540"),
    "gl_mid":  hex_rgba("#3B302C"),
    "gl_shad": hex_rgba("#28201E"),
}


def blit_grid(img: Any, uv_rect: tuple[int, int, int, int], grid: list[list[tuple[int, int, int, int]]]) -> None:
    """Blit a HxW pixel matrix cleanly onto `uv_rect` using exact integer nearest-neighbor scaling."""
    from PIL import Image
    u0, v0, u1, v1 = uv_rect
    tw, th = u1 - u0, v1 - v0
    gh = len(grid)
    gw = len(grid[0])
    sub = Image.new("RGBA", (gw, gh))
    flat = [px for row in grid for px in row]
    sub.putdata(flat)
    if (gw, gh) != (tw, th):
        sub = sub.resize((tw, th), Image.Resampling.NEAREST)
    img.paste(sub, (u0, v0))


# ---------------------------------------------------------------------------
# Hand-Crafted Facial Matrices (3 Distinct Stage 1 Candidates)
# ---------------------------------------------------------------------------

def build_face_cand_1() -> list[list[tuple[int, int, int, int]]]:
    """
    cand_1: 16x16 Authentic Voxel-Knight (Verifier-Refined)
    - Forehead rows y=1..4 expose warm sunlit forehead (`2` macro rows over R-brow, stepping to `1` over L-brow)
    - Thick 4x2 dark-espresso brows (`y=5..6`) IMMEDIATELY touching 4x2 eyes (`y=7..8`, 0-row gap!)
    - Outer 2x2 warm-ivory sclera + inner 2x2 deep espresso/chestnut iris (zero white glare dot)
    - Ultra-subtle warm nose bridge/tip hint (`y=10, x=7..8`) + properly seated 4x2 grounded
      terracotta mouth/shadow bar (`y=11..12, x=6..9`, leaving `3` chin/jaw rows `y=13..15` — zero high snout read!)
    """
    P = PAL
    M = {
        "H": P["hr_hi"],   "h": P["hr_mid"],  "d": P["hr_shad"], "a": P["hr_ao"],
        "S": P["sk_spec"], "L": P["sk_hi"],   "M": P["sk_mid"],  "C": P["sk_shad"],
        "D": P["sk_deep"], "O": P["sk_ao"],
        "B": P["brow_dk"], "b": P["brow_md"],
        "W": P["scl_bot"], "v": P["scl_mid"], "w": P["scl_top"],
        "P": P["iris_pup"],"U": P["iris_up"], "I": P["iris_md"], "i": P["iris_lo"],
        "N": P["nose_wg"],
        "m": P["mouth_c"], "e": P["mouth_e"],
    }
    rows_16 = [
        #0123456789ABCDEF
        "hhHHHhhhhhhHHhhh",  # 0: scalp root under 3D crown
        "dDDDDDDDhhhhhhhh",  # 1: left high forehead under-fringe shadow, right diagonal fringe base
        "CLSSLLLMMDDDDDDd",  # 2: sunlit upper-left forehead + right under-fringe AO
        "CLLLLLLSSMMMMCDd",  # 3: warm sunlit forehead plane (2 full rows over R-brow, 1+ over L-brow)
        "CLLLLLLSSMMMMMCD",  # 4: clean brow-bone catchlight plane
        "CCBBbbMLLMbbBBCD",  # 5: upper espresso brow arch (x=2..5 & x=10..13)
        "CCBBBBMLMMBBBBCD",  # 6: full 4px dark-espresso brows touching eye tops directly (0 gap!)
        "CCwwUPMLMMPUwwCD",  # 7: eye row 1 (upper lid-tinted sclera + deep espresso pupil)
        "CMWWiIMMMMIiWWCD",  # 8: eye row 2 (crisp ivory sclera + warm chestnut lower iris)
        "CMLLLMMMMMMLLMCD",  # 9: clean warm malar cheek & mid-face plane
        "CCMLLMMNNMMLLCCD",  # 10: ultra-subtle 2px warm nose hint (#A66D50, zero snout block!)
        "DCCMMMemmeMMMCCD",  # 11: grounded 4px warm terracotta mouth/shadow bar (upper)
        "DCCMMMmmmmMMMCCD",  # 12: grounded 4px warm terracotta mouth/shadow bar (lower)
        "DCCMMMLLLLMMMCCD",  # 13: warm chin catchlight plane (row 1 of 3 chin/jaw rows)
        "DDCCCCCCCCCCCCDD",  # 14: soft C-contour jaw shading (row 2 of 3)
        "OODDDDDDDDDDDDOO",  # 15: chin underside contour (row 3 of 3)
    ]
    return [[M[ch] for ch in r] for r in rows_16]


def build_face_cand_2() -> list[list[tuple[int, int, int, int]]]:
    """
    cand_2: 24x24 High-Craft Fantasy RPG (Verifier-Refined)
    - Zero dark hair pixels on outer cheek/jaw columns (`x=0..1` and `x=22..23` are 100% warm skin contour below y=5!)
    - Thick 6x3 dark-espresso brows (`y=7..9`) directly touching 6x3 eyes (`y=10..12`, 0-row gap!)
    - Subtle 1-step warm nose plane (`y=15`) above composed 6x2 knight mouth (`y=18..19`)
    """
    P = PAL
    M = {
        "H": P["hr_hi"],   "h": P["hr_mid"],  "d": P["hr_shad"], "a": P["hr_ao"],
        "S": P["sk_spec"], "L": P["sk_hi"],   "M": P["sk_mid"],  "C": P["sk_shad"],
        "D": P["sk_deep"], "O": P["sk_ao"],
        "B": P["brow_dk"], "b": P["brow_md"],
        "W": P["scl_bot"], "v": P["scl_mid"], "w": P["scl_top"],
        "P": P["iris_pup"],"U": P["iris_up"], "I": P["iris_md"], "i": P["iris_lo"],
        "N": P["nose_sh"], "n": P["nose_wg"],
        "m": P["mouth_c"], "e": P["mouth_e"],
    }
    rows_24 = [
        #012345678901234567890123
        "hhhhHHHHhhhhhhHHHhhhhhhh",  # 0
        "dDDDDDDDDDDDdhhhhhhhhhhd",  # 1
        "CDDDDDDDDDDDdddddhhhhddd",  # 2: asymmetric under-fringe AO
        "CCLLSSSSLLLMMMMDDDDDDDdd",  # 3: sunlit upper-left forehead
        "CCLLLLLLLLLSSMMMMMMDDDDC",  # 4: smooth forehead plane
        "CCLLLLLLLLLSSMMMMMMMCCDC",  # 5: clean brow-bone plane (100% skin edges from row 4 down!)
        "CCCLLLLLLLLSSMMMMMMMMCCD",  # 6: lower forehead above brows
        "CCCBBBBbbMMLLMMbbBBBBCCD",  # 7: outer brow arch (x=3..8 & x=15..20, 6-col bridge x=9..14)
        "CCCBBBBBbMMLLMMbBBBBBCCD",  # 8: thick dark-espresso brow core
        "CCCBBBBBBMMLLMMBBBBBBCCD",  # 9: brow underside touching eyes directly (0 skin gap!)
        "DCCwwwUPPMMLLMMPPUwwwCCD",  # 10: eye row 1 (x=3..8 wwwUPP, x=9..14 MMLLMM, x=15..20 PPUwww)
        "DCMvvvIPPMMMMMMPPIvvvCCD",  # 11: eye row 2 (coherent 3-col sclera + 3-col iris/pupil)
        "DCMWWWiiIMMMMMMIiiWWWCCD",  # 12: eye row 3 (crisp ivory sclera + warm chestnut lower iris)
        "DCMLLLLLLMMMMMMLLLLLMCCD",  # 13: cohesive warm malar cheek planes
        "DCCMLLLLMMMMMMMMLLLLCCDD",  # 14: clean mid-face plane
        "DCCMLLLMMnnNNnnMMLLLCCDD",  # 15: ultra-subtle warm nose shadow plane
        "DDCCMMMMMMnnnnMMMMMMCCDD",  # 16: subtle nose tip transition
        "DDCCMMMMMMMMMMMMMMMMCCDD",  # 17: clean upper-lip breathing room
        "DDCCMMMMMeemmmmeeMMMCCDD",  # 18: composed 6x2 knight mouth (upper row)
        "DDCCMMMMMemmmmmmeMMMCCDD",  # 19: composed 6x2 knight mouth (lower row)
        "DDDCCMMMMMMLLLLMMMMMCCDD",  # 20: warm chin catchlight plane
        "DDDCCCCMMMMLLLLMMMMCCCCD",  # 21: soft jaw transition
        "OOODDDDDCCCCCCCCCCDDDDOO",  # 22: jawline C-contour shadow
        "OOOODDDDDDDDDDDDDDDDDOOO",  # 23: under-jaw AO frame
    ]
    return [[M[ch] for ch in r] for r in rows_24]


def build_face_cand_3() -> list[list[tuple[int, int, int, int]]]:
    """
    cand_3: 16x16 + 3D Micro-Voxel Brow & Fringe Relief (Verifier-Refined)
    - Seated at y=5..6 (brows) and y=7..8 (4x2 eyes) matching refined cand_1 proportions
    - Subtle 1-step warm nose hint (`y=10`) + crisp 4x1 composed mouth (`y=12`)
    """
    P = PAL
    M = {
        "H": P["hr_hi"],   "h": P["hr_mid"],  "d": P["hr_shad"], "a": P["hr_ao"],
        "S": P["sk_spec"], "L": P["sk_hi"],   "M": P["sk_mid"],  "C": P["sk_shad"],
        "D": P["sk_deep"], "O": P["sk_ao"],
        "B": P["brow_dk"], "b": P["brow_md"],
        "W": P["scl_bot"], "w": P["scl_top"],
        "P": P["iris_pup"],"U": P["iris_up"], "I": P["iris_md"], "i": P["iris_lo"],
        "N": P["nose_sh"], "n": P["nose_wg"],
        "m": P["mouth_c"], "e": P["mouth_e"],
    }
    rows_16 = [
        #0123456789ABCDEF
        "hhHHHhhhhhhHHhhh",  # 0
        "dDDDDDDDhhhhhhhh",  # 1: AO pocket under 3D relief fringe
        "CLSSSLMMMDDDDDDd",  # 2: crisp forehead catchlight
        "CLLLLLLSSMMMMCDd",  # 3: warm forehead plane
        "CSSLLLLSSMMMMMCD",  # 4: brow-bone catchlight above 3D micro-brows
        "CCBBbbMLLMbbBBCD",  # 5: backing brow pigment aligned under 3D micro-voxel brow
        "CCBBBBMLMMBBBBCD",  # 6: 0-gap brow base touching eye tops directly
        "CCwwUPMLMMPUwwCD",  # 7: focused upper eye row (x=2..5 & x=10..13)
        "CMWWiiMMMMiiWWCD",  # 8: crisp lower eye row (4x2 athletic knight gaze)
        "CMSSLLMMMMLLSMCD",  # 9: warm sunlit malar cheek planes
        "CCMLLMnNNnMLLCCD",  # 10: subtle 1-step warm nose contour
        "DCCMMMMMMMMMMCCD",  # 11: clean upper lip
        "DCCMMMemmeMMMCCD",  # 12: crisp 4x1 composed knight mouth
        "DCCMMMLLLLMMMCCD",  # 13: warm chin plane catchlight
        "DDCCCCCCCCCCCCDD",  # 14: jaw C-contour
        "OODDDDDDDDDDDDOO",  # 15: chin AO
    ]
    return [[M[ch] for ch in r] for r in rows_16]


# ---------------------------------------------------------------------------
# Hand-Crafted Head Sides, Ear, Scalp & Directional Hair Lock Islands
# ---------------------------------------------------------------------------

def build_head_side_west() -> list[list[tuple[int, int, int, int]]]:
    """
    16x16 side of head (-X / west, Viewer's Right 3/4 side in Human-Male.webp):
    x=0 is FRONT (-Z_mc), x=15 is BACK (+Z_mc).
    Features rich temple hair, stepped sideburn (x=1..3), sculpted shaded ear pocket (x=4..7, y=5..10),
    and thick layered occipital/nape hair (x=8..15) — ZERO bare flesh slab!
    """
    P = PAL
    M = {
        "H": P["hr_hi"],   "h": P["hr_mid"],  "d": P["hr_shad"], "a": P["hr_ao"],
        "L": P["sk_hi"],   "M": P["sk_mid"],  "C": P["sk_shad"], "D": P["sk_deep"], "O": P["sk_ao"],
    }
    rows = [
        #0123456789ABCDEF  (0=Front cheek edge, F=Back of head)
        "hhhhHHHhhhhHHHhh",  # 0: top crown hair
        "dhhhhHHhhhhhHHhd",  # 1: upper temple hair
        "ddhhhhhhhhhhhhhd",  # 2: temple wrap
        "MDddhhhhhhhhhhhd",  # 3: upper cheek peek + sideburn root
        "MCDddaaahhhhhhhd",  # 4: sideburn + upper-ear hair arch AO
        "MCDDdaLLMdahhhhd",  # 5: sideburn + upper ear helix highlight + rear hair
        "MMCDdLCOOMdahhhd",  # 6: cheek + ear concha deep recess + rear hair
        "MMCDdLCOOMdahhhd",  # 7: cheek + ear concha + tragus + rear hair
        "MMCDdMCCMDdahhhd",  # 8: cheek + ear lobe + post-auricular hair
        "MMCCDOOOODddhhhd",  # 9: jaw + under-ear AO + lower hair
        "MMMCCDDDDddhhhhd",  # 10: mid-jaw + nape hair transition
        "CMMMCCCCddhhhhad",  # 11: lower jaw + nape hair
        "CCMMMMCCddhhhaad",  # 12: jaw contour + tapered nape locks
        "DCCMMMCCCDdhhadd",  # 13: lower jaw + nape tip
        "DDCCCCCDDDDdaadd",  # 14: neck/jaw shadow + nape hairline
        "OODDDDDDDDDOOOaa",  # 15: neck base shadow
    ]
    return [[M[c] for c in r] for r in rows]


def build_head_side_east() -> list[list[tuple[int, int, int, int]]]:
    """Mirrored horizontally so u0=Back (+Z_mc) and u1=Front (-Z_mc) on Blockbench east (+X) face!"""
    w_grid = build_head_side_west()
    return [list(reversed(row)) for row in w_grid]


def build_head_back() -> list[list[tuple[int, int, int, int]]]:
    """16x16 occipital hair + full corner-to-corner tapered nape locks (0% bare rear corner skin!)."""
    P = PAL
    M = {
        "H": P["hr_hi"], "h": P["hr_mid"], "d": P["hr_shad"], "a": P["hr_ao"],
    }
    rows = [
        "hhhHHHhhhhHHHhhh",
        "hhhhHHhhhhHHhhhh",
        "hhhhhhhhhhhhhhhh",
        "hhhhhhhhhhhhhhhh",
        "hhhhdhhhhhhdhhhh",
        "hhhhdhhhhhhdhhhh",
        "dhhhdhhhhhhdhhhd",
        "dhhhdhhhhhhdhhhd",
        "ddhhdhhhhhhdhhdd",
        "ddhhddhhhhddhhdd",
        "ddhhddddddddhhdd",
        "dddddddddddddddd",
        "ddddaaddddaadddd",
        "ddaaaaddddaaaadd",
        "daaaaaaddaaaaaad",
        "aaaaaaaaaaaaaaaa",
    ]
    return [[M[c] for c in r] for r in rows]


def build_ear_island(mirror: bool = False) -> list[list[tuple[int, int, int, int]]]:
    """8x8 dedicated compact 3D ear voxel texture (planar warm helix + inner concha shadow)."""
    P = PAL
    M = {"L": P["sk_hi"], "M": P["sk_mid"], "C": P["sk_shad"], "D": P["sk_deep"], "O": P["sk_ao"]}
    rows = [
        "CLLLLMMC",
        "LLCCCCDC",
        "LMCOOOMC",
        "LMCOOOMC",
        "LMCDDDMC",
        "CMMMMMMC",
        "CCMMMMCC",
        "DDCCCCDD",
    ]
    g = [[M[c] for c in r] for r in rows]
    return [list(reversed(r)) for r in g] if mirror else g


def build_hair_crown_island(bright: bool = True) -> list[list[tuple[int, int, int, int]]]:
    """
    16x16 PLANAR directional swept crown lock texture (Verifier Fix #1: ZERO 4-sided dark box outlines!
    Continuous front-to-back sunlit chestnut/espresso planes so shingled crown ridges read as
    cohesive swept hair locks rather than isolated pillow/cobblestone blocks!).
    """
    P = PAL
    S = P["hr_spec"] if bright else P["hr_hi"]
    H = P["hr_hi"]   if bright else P["hr_mid"]
    M = P["hr_mid"]
    D = P["hr_shad"]
    mp = {"S": S, "H": H, "M": M, "D": D}
    rows = [
        "DMMMMMMMMMMMMMMD",
        "MHHHHHHHHHHHHHHM",
        "MHHHSSSSSSSSHHHM",
        "MHHSSSSSSSSSSHHM",
        "MHHSSSSSSSSSSHHM",
        "MHHSSSSSSSSSSHHM",
        "MHHHSSSSSSSSHHHM",
        "MHHHHSSSSSSHHHHM",
        "MHHHHHHHHHHHHHHM",
        "MHHHHSSSSSSHHHHM",
        "MHHHSSSSSSSSHHHM",
        "MHHHHSSSSSSHHHHM",
        "MHHHHHHHHHHHHHHM",
        "MMHHHHHHHHHHHHMM",
        "MMMMMMMMMMMMMMMM",
        "DMMMMMMMMMMMMMMD",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_hair_side_lock_w() -> list[list[tuple[int, int, int, int]]]:
    """
    16x16 PLANAR side face of longitudinal/temple hair locks (-X west, u0=Front, u1=Back):
    Edge-to-edge front-to-back flow without vertical left/right dark borders!
    """
    P = PAL
    mp = {"S": P["hr_spec"], "H": P["hr_hi"], "M": P["hr_mid"], "D": P["hr_shad"], "A": P["hr_ao"]}
    rows = [
        "HHHHSSSSSSSSHHHH",
        "HHHHHSSSSSSHHHHH",
        "MMHHHHHHHHHHHHMM",
        "MMMMHHHHHHHHMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "DDDDMMMMMMMMDDDD",
        "DDDDDDDDDDDDDDDD",
        "DDDDDDDDDDDDDDDD",
        "DDDDDDDDDDDDDDDD",
        "AAAADDDDDDDDAAAA",
        "AAAAAAAAAAAAAAAA",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_hair_fringe_island() -> list[list[tuple[int, int, int, int]]]:
    """16x16 PLANAR forehead fringe & temple lock front face: zero vertical Lego-brick borders!"""
    P = PAL
    mp = {"S": P["hr_spec"], "H": P["hr_hi"], "M": P["hr_mid"], "D": P["hr_shad"], "A": P["hr_ao"]}
    rows = [
        "HHHHSSSSSSSSHHHH",
        "HHHHSSSSSSSSHHHH",
        "MMHHHHHHHHHHHHMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "MMMMMMMMMMMMMMMM",
        "DDDDMMMMMMMMDDDD",
        "DDDDDDDDDDDDDDDD",
        "DDDDDDDDDDDDDDDD",
        "DDDDDDDDDDDDDDDD",
        "AAAADDDDDDDDAAAA",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_hair_back_tier_island() -> list[list[tuple[int, int, int, int]]]:
    """16x16 PLANAR occipital & nape hair clusters: smooth vertical lock volume, zero box outlines."""
    P = PAL
    mp = {"H": P["hr_hi"], "M": P["hr_mid"], "D": P["hr_shad"], "A": P["hr_ao"]}
    rows = [
        "HHHMMMDDDDMMMHHH",
        "HHHMMMDDDDMMMHHH",
        "MMMMMMDDDDMMMMMM",
        "MMMMMMDDDDMMMMMM",
        "MMMMMMDDDDMMMMMM",
        "MMMMMMDDDDMMMMMM",
        "MMMMMMDDDDMMMMMM",
        "MMMMMDDDDDDMMMMM",
        "MMMMMDDDDDDMMMMM",
        "MMMMDDDDDDDDMMMM",
        "DDDDDDDDDDDDDDDD",
        "DDDDDDDDDDDDDDDD",
        "DDDDDDDDDDDDDDDD",
        "DDDDAAAAAAAADDDD",
        "DDAAAAAAAAAAAAAD",
        "AAAAAAAAAAAAAAAA",
    ]
    return [[mp[c] for c in r] for r in rows]


# ---------------------------------------------------------------------------
# Stage 2 Bespoke Reference-Faithful Costume Islands (Human-Male.webp)
# ---------------------------------------------------------------------------

def build_torso_front() -> list[list[tuple[int, int, int, int]]]:
    """
    16x24 bespoke Torso Front matching `06_surcoat_vcollar_and_plastron.png` (Verifier Fix #5):
    - y=0..4: Deep Royal-Navy Open V-Collar (`#294A82`/`#23437E`/`#182E5B`) across shoulders/clavicles
      framing the shaded warm throat-skin V-cutout (ZERO brown-gold shoulder blocks!)
    - y=5..13: Brushed-steel breastplate / plastron with 2 antique-gold collar studs along upper V-seam
    - y=14..23: Royal-navy surcoat emerging below breastplate with twin vertical antique-gold borders
    """
    P = PAL
    mp = {
        "S": P["nv_spec"], "N": P["nv_hi"], "n": P["nv_mid"], "v": P["nv_shad"], "u": P["nv_ao"],
        "L": P["sk_hi"],   "M": P["sk_mid"], "C": P["sk_shad"], "D": P["sk_deep"],
        "G": P["gd_spec"], "g": P["gd_hi"],  "z": P["gd_mid"],
        "W": P["st_spec"], "P": P["st_hi"],  "p": P["st_mid"],  "s": P["st_shad"], "k": P["st_ao"],
        "b": P["lt_shad"], "r": P["tr_mid"], "q": P["tr_ao"],
    }
    rows_24 = [
        #0123456789ABCDEF
        "vSSNNCDLLDCNNSSv",  # 0: deep royal-navy clavicle shoulders + warm V-neck throat skin!
        "vNNNNvCMMCvNNNNv",  # 1: open V-collar royal-navy lapel
        "vNNNNnvCDvnNNNNv",  # 2: deep royal-navy open V-collar
        "vnNNNnnvvnnNNNnv",  # 3: royal-navy V-collar meeting steel plastron
        "spGGGnnvvnnGGGps",  # 4: 2 crisp antique-gold collar studs on upper V-seam!
        "sPPPPWWWWWWPPPPs",  # 5: sunlit brushed-steel upper breastplate
        "sPPPPWWWWWWPPPPs",  # 6
        "spppppPPPPppppps",  # 7: mid forged steel breastplate
        "spppppppppppppps",  # 8
        "ssppppWWWWppppss",  # 9: horizontal breastplate bevel highlight
        "ssppppppppppppss",  # 10
        "kssppppppppppssk",  # 11
        "kksssssssssssskk",  # 12: breastplate bottom shadow bevel
        "vnkkksssssskkknv",  # 13: cast shadow onto royal-navy surcoat
        "vNNnzgpprppgznNv",  # 14: royal-navy surcoat + twin gold trim + steel/slate abdomen
        "vNNnzgpprppgznNv",  # 15
        "vNNnzgpprppgznNv",  # 16
        "vnNnzgpprppgznnv",  # 17
        "vnNnzgpprppgznnv",  # 18: flows cleanly into 3D war belt
        "vnnnzgbbrbbgznnv",  # 19
        "vnnnzgbbrbbgznnv",  # 20
        "unNNzgrqqrgzNNnu",  # 21
        "unNNzgrqqrgzNNnu",  # 22
        "uunzzgrqqrgzznuu",  # 23
    ]
    return [[mp[c] for c in r] for r in rows_24]


def build_cuirass_3d_plate() -> list[list[tuple[int, int, int, int]]]:
    """16x16 3D raised brushed-steel upper-chest plastron with 2 antique-gold collar studs (`06`)."""
    P = PAL
    mp = {
        "N": P["nv_hi"], "n": P["nv_mid"], "v": P["nv_shad"],
        "G": P["gd_spec"], "g": P["gd_hi"], "z": P["gd_mid"],
        "S": P["st_spec"], "P": P["st_hi"], "p": P["st_mid"], "s": P["st_shad"], "k": P["st_ao"],
    }
    rows = [
        "pNNggnnnnnnggNNp",
        "sPGGGpsssspGGGPs",
        "sPPSSSSSSSSSSPPs",
        "sPPPPSSSSSSSSPPs",
        "sppppPPPPPPpppps",
        "spppppppppppppps",
        "ssppppSSSSppppss",
        "ssppppPPPPppppss",
        "spppppppppppppps",
        "spppppppppppppps",
        "ssppppppppppppss",
        "kssppppppppppssk",
        "kksssssssssssskk",
        "kkksssssssssskkk",
        "kkkksssssssskkkk",
        "kkkkkkkkkkkkkkkk",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_torso_back() -> list[list[tuple[int, int, int, int]]]:
    """16x24 pure regal royal-navy surcoat back + antique-gold collar border (no front steel plate!)."""
    P = PAL
    mp = {
        "S": P["nv_spec"], "N": P["nv_hi"], "n": P["nv_mid"], "v": P["nv_shad"], "u": P["nv_ao"],
        "g": P["gd_hi"], "z": P["gd_mid"],
    }
    rows = [
        "vggzzzzzzzzzzggv",
        "vnnnnnnnnnnnnnnv",
        "vnNSSnnnnnnSSnnv",
        "vnNNNnnnnnnNNNnv",
        "vnNNNnnnnnnNNNnv",
        "vnNNnnnnnnnnNNnv",
        "vnNNnnnnnnnnNNnv",
        "vnnnnnnnnnnnnnnv",
        "vnNNNnnnnnnNNNnv",
        "vnNNNnnnnnnNNNnv",
        "vnNNnvvnnvvNNNnv",
        "vnnnnvvnnvvnnnnv",
        "vnnnnvvnnvvnnnnv",
        "vnnnnvvnnvvnnnnv",
        "vnzznvvnnvvnzznv",
        "vnzznvvnnvvnzznv",
        "vnzznvvnnvvnzznv",
        "vvzzvvvvvvvvzzvv",
        "vvvvvvvvvvvvvvvv",
        "uvvvvvvvvvvvvvvu",
        "uvvvvvvvvvvvvvvu",
        "unNNnvuuuuunNNnu",
        "unNNnvuuuuunNNnu",
        "uuzzuvuuuuuvzzuu",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_torso_side() -> list[list[tuple[int, int, int, int]]]:
    """8x24 side of torso: steel cuirass side + leather buckle strap + royal-navy surcoat."""
    P = PAL
    mp = {
        "n": P["nv_mid"], "v": P["nv_shad"], "u": P["nv_ao"],
        "P": P["st_hi"], "p": P["st_mid"], "s": P["st_shad"], "k": P["st_ao"],
        "g": P["gd_mid"], "t": P["lt_mid"], "b": P["lt_shad"], "a": P["lt_ao"],
    }
    rows = [
        "vnnnnnnv", "vnnnnnnv", "vggggggv", "spppppps",
        "sPPPPpps", "spppppps", "abbbbbba", "spppppps",
        "spppppps", "ssppppss", "kssssssk", "uvvvvvvu",
        "vnnnnnnv", "vnnnnnnv", "vnnnnnnv", "vnnnnnnv",
        "vvnnnnvv", "uvvvvvvu", "atttttta", "abbbbbba",
        "aaaaaaaa", "vnnnnnnv", "vvnnnnvv", "uggggggu",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_tasset_island(mirror: bool = False) -> list[list[tuple[int, int, int, int]]]:
    """
    16x24 Split Hip Tasset / Royal-Blue Surcoat Skirt (for +X Viewer's Left; mirrored for -X Viewer's Right):
    Outer side hangs lower, inner edge steps diagonally upward toward center split with crisp
    antique-gold border trim and royal-navy vertical drapery folds matching Human-Male.webp!
    """
    P = PAL
    mp = {
        "S": P["nv_spec"], "N": P["nv_hi"], "n": P["nv_mid"], "v": P["nv_shad"], "u": P["nv_ao"],
        "G": P["gd_spec"], "g": P["gd_hi"], "z": P["gd_mid"], "y": P["gd_shad"],
        "r": P["tr_shad"], "q": P["tr_ao"],
    }
    rows = [
        #0=outer hip edge, F=inner center-split edge
        "uNNNNnnnnnnvvgGu",  # 0: top under belt
        "uNSSNNnnnnnvvgGu",  # 1
        "uNSSNNnnnnnvvgGu",  # 2
        "uNNNNNnnnnnvvgGu",  # 3
        "uNNNNnnnnnnvvgGu",  # 4
        "uNNNNnnnnnnvgGzu",  # 5
        "uNNNnnnnnnvvgGqu",  # 6
        "uNNNnnnnnnvgGzqu",  # 7
        "uNNNnnnnnvvgGrrq",  # 8
        "uNNnnnnnnvgGzrrq",  # 9
        "uNNnnnnnvvgGrrrq",  # 10
        "uNNnnnnnvgGzrrrq",  # 11
        "uNnnnnnvvgGrrrrq",  # 12
        "uNnnnnnvgGzrrrrq",  # 13
        "unnnnnvvgGrrrrrq",  # 14
        "unnnnnvgGzrrrrrq",  # 15
        "uvvvvvgGzrrrrrrq",  # 16
        "ugggggGzrrrrrrrq",  # 17: stepped diagonal gold hem!
        "uGGGGGGyrrrrrrrq",  # 18
        "uyyyyyyqrrrrrrrq",  # 19
        "qqqqqqqqrrrrrrrq",  # 20
        "qqqqqqqqrrrrrrrq",  # 21
        "qqqqqqqqrrrrrrrq",  # 22
        "qqqqqqqqqqqqqqqq",  # 23
    ]
    g = [[mp[c] for c in r] for r in rows]
    return [list(reversed(r)) for r in g] if mirror else g


def build_belt_front() -> list[list[tuple[int, int, int, int]]]:
    """16x8 3D dark-leather war belt with raised antique-gold rectangular central buckle."""
    P = PAL
    mp = {
        "L": P["lt_hi"], "t": P["lt_mid"], "b": P["lt_shad"], "a": P["lt_ao"],
        "G": P["gd_spec"], "g": P["gd_hi"], "z": P["gd_mid"], "y": P["gd_shad"],
    }
    rows = [
        "aaaaaaaaaaaaaaaa",
        "bLLLLLGGGGLLLLLb",
        "bttttGggggGttttb",
        "bzgttGgbbgGttgzb",
        "bttttGgzbgGttttb",
        "bbbbbbggggbbbbbb",
        "bbbbbbzyyzbbbbbb",
        "aaaaaaaaaaaaaaaa",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_belt_wrap() -> list[list[tuple[int, int, int, int]]]:
    """16x8 3D dark-leather war belt side/back with brass rivets & stitched bevel."""
    P = PAL
    mp = {"L": P["lt_hi"], "t": P["lt_mid"], "b": P["lt_shad"], "a": P["lt_ao"], "g": P["gd_mid"]}
    rows = [
        "aaaaaaaaaaaaaaaa",
        "bLLLLLLLLLLLLLLb",
        "bttttttttttttttb",
        "btgtttttttgttttb",
        "bttttttttttttttb",
        "bbbbbbbbbbbbbbbb",
        "bbbbbbbbbbbbbbbb",
        "aaaaaaaaaaaaaaaa",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_buckle_gold() -> list[list[tuple[int, int, int, int]]]:
    """8x8 raised 3D antique-gold belt buckle."""
    P = PAL
    mp = {"G": P["gd_spec"], "g": P["gd_hi"], "z": P["gd_mid"], "y": P["gd_shad"], "a": P["lt_ao"]}
    rows = [
        "yGGGGGGy",
        "GGGGGGGz",
        "GGaaazgz",
        "GGaGGzgz",
        "GGaaazgz",
        "ggzzzzzy",
        "yzzzzzyy",
        "yyyyyyyy",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_pauldron_top() -> list[list[tuple[int, int, int, int]]]:
    """16x16 solid forged brushed-steel pauldron top plate with bright specular bar & clean bevel."""
    P = PAL
    mp = {"S": P["st_spec"], "P": P["st_hi"], "p": P["st_mid"], "s": P["st_shad"], "k": P["st_ao"]}
    rows = [
        "kssssssssssssssk",
        "sPPPPPPPPPPPPPPs",
        "sPPSSSSSSSSSSPPs",
        "sPPSSSSSSSSSSPPs",
        "sPPPSSSSSSSSPPPs",
        "sPPPPPPPPPPPPPPs",
        "sppppPPPPPPpppps",
        "spppppppppppppps",
        "spppppppppppppps",
        "sppppPPPPPPpppps",
        "spppppppppppppps",
        "spppppppppppppps",
        "ssppppppppppppss",
        "ssppppppppppppss",
        "kssssssssssssssk",
        "kkkkkkkkkkkkkkkk",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_pauldron_side() -> list[list[tuple[int, int, int, int]]]:
    """16x16 solid forged brushed-steel pauldron outer face (matching Human-Male.webp solid beveled plate!)."""
    P = PAL
    mp = {"S": P["st_spec"], "P": P["st_hi"], "p": P["st_mid"], "s": P["st_shad"], "k": P["st_ao"]}
    rows = [
        "sPPPPSSSSSSSSPPs",
        "sPPPPSSSSSSSSPPs",
        "sppppPPPPPPpppps",
        "sppppPPPPPPpppps",
        "spppppppppppppps",
        "spppppppppppppps",
        "spppppppppppppps",
        "spppppppppppppps",
        "spppppppppppppps",
        "spppppppppppppps",
        "ssppppppppppppss",
        "ssppppppppppppss",
        "sssppppppppppsss",
        "kssssssssssssssk",
        "kksssssssssssskk",
        "kkkkkkkkkkkkkkkk",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_gold_trim_island() -> list[list[tuple[int, int, int, int]]]:
    """16x16 solid antique-gold 3D armor trim (smooth beveled metallic gold without horizontal drawer seams)."""
    P = PAL
    mp = {"G": P["gd_spec"], "g": P["gd_hi"], "z": P["gd_mid"], "y": P["gd_shad"], "a": P["gd_ao"]}
    rows = [
        "yGGGGGGGGGGGGGGy",
        "gGGGGGGGGGGGGGGg",
        "gggggGGGGGGggggg",
        "gzzzzggggggzzzzg",
        "zzzzzggggggzzzzz",
        "zzzzzzzzzzzzzzzz",
        "zzzzzzzzzzzzzzzz",
        "zzzzzzzzzzzzzzzz",
        "zzzzzzzzzzzzzzzz",
        "zzzzzzzzzzzzzzzz",
        "yzzzzzzzzzzzzzzy",
        "yzzzzzzzzzzzzzzy",
        "yyzzzzzzzzzzzzyy",
        "yyzzzzzzzzzzzzyy",
        "ayyyyyyyyyyyyyya",
        "aayyyyyyyyyyyyaa",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_arm_core_island() -> list[list[tuple[int, int, int, int]]]:
    """
    8x24 full arm core matching `08_forearm_bracers_gloves_hands.png` (Verifier Fix #6):
    - y=0..12 (z=17.5..24.0): Pure Royal-Navy cloth upper sleeve
    - y=13..14 (z=16.5..17.5): 1 clean antique-gold elbow ring
    - y=15..18 (z=14.5..16.5): Dark-iron/leather border + brushed-steel middle bracer band
    - y=19..21 (z=13.0..14.5): Expanded 1.5 MC-px dark charcoal/espresso fingerless leather glove!
    - y=22..23 (z=12.0..13.0): 3-4 chunky voxel finger/knuckle blocks (2px wide each, ZERO 5 comb teeth!)
    """
    P = PAL
    mp = {
        "S": P["nv_spec"], "N": P["nv_hi"], "n": P["nv_mid"], "v": P["nv_shad"], "u": P["nv_ao"],
        "G": P["gd_spec"], "g": P["gd_hi"], "z": P["gd_mid"], "y": P["gd_shad"],
        "P": P["st_hi"],   "p": P["st_mid"], "s": P["st_shad"], "k": P["st_ao"],
        "t": P["lt_mid"],  "b": P["lt_shad"], "a": P["lt_ao"],
        "l": P["gl_hi"],   "f": P["gl_mid"], "d": P["gl_shad"],
        "H": P["sk_hi"],   "M": P["sk_mid"], "C": P["sk_shad"], "D": P["sk_deep"],
    }
    rows = [
        "unNNNNnu",  # 0
        "vNNNNnnv",  # 1
        "vNSSNnnv",  # 2
        "vNSSNnnv",  # 3
        "vNNNNnnv",  # 4
        "vNNNNnnv",  # 5
        "vnNNNnnv",  # 6
        "vnNNNnnv",  # 7: pure royal-navy upper sleeve
        "vnNNnnvv",  # 8
        "vnNNnnvv",  # 9
        "vnnnnnvv",  # 10
        "vvnnnvvv",  # 11
        "uvvvvvvu",  # 12: sleeve crease above elbow cuff
        "yGGGGGGy",  # 13: single clean antique-gold elbow cuff
        "yzzzzzzy",  # 14
        "abbbbbba",  # 15: dark leather upper bracer rim (`08`)
        "sPPPPPPs",  # 16: brushed-steel center bracer plate (`08`)
        "spppppps",  # 17: brushed-steel center bracer plate
        "kssssssk",  # 18: dark iron/leather lower bracer rim (`08`)
        "dffffffd",  # 19: expanded 1.5 MC-px dark fingerless leather glove (`08`)
        "dbbbbbbd",  # 20: dark leather back-of-hand fingerless glove
        "daaaaaad",  # 21: fingerless glove knuckle hem
        "HHMMCCDD",  # 22: 4 chunky 2px-wide voxel finger knuckles (ZERO thin comb teeth!)
        "MMCCDDDD",  # 23: 4 chunky 2px-wide voxel fingertips
    ]
    return [[mp[c] for c in r] for r in rows]


def build_vambrace_3d_island() -> list[list[tuple[int, int, int, int]]]:
    """16x16 sleek forearm bracer matching `08`: dark charcoal/leather borders + single steel center band."""
    P = PAL
    mp = {
        "S": P["st_spec"], "P": P["st_hi"], "p": P["st_mid"], "s": P["st_shad"], "k": P["st_ao"],
        "b": P["lt_shad"], "a": P["lt_ao"],
    }
    rows = [
        "abbbbbbbbbbbbbba",
        "abbbbbbbbbbbbbba",
        "kkkkkkkkkkkkkkkk",
        "sPPPPSSSSSSSSPPs",
        "sPPPPSSSSSSSSPPs",
        "sppppPPPPPPpppps",
        "sppppPPPPPPpppps",
        "spppppppppppppps",
        "spppppppppppppps",
        "ssppppppppppppss",
        "ssppppppppppppss",
        "kssssssssssssssk",
        "kkkkkkkkkkkkkkkk",
        "abbbbbbbbbbbbbba",
        "abbbbbbbbbbbbbba",
        "aaaaaaaaaaaaaaaa",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_glove_hand_island() -> list[list[tuple[int, int, int, int]]]:
    """16x16 dark espresso-charcoal fingerless combat glove (`~1.5 MC-px` tall, clean hem)."""
    P = PAL
    mp = {
        "l": P["gl_hi"], "f": P["gl_mid"], "d": P["gl_shad"],
        "t": P["lt_mid"], "b": P["lt_shad"], "a": P["lt_ao"],
    }
    rows = [
        "dffffffffffffffd",
        "dlllllllllllllld",
        "dffffffffffffffd",
        "dffffffffffffffd",
        "dbbbbbbbbbbbbbbd",
        "dbbbbbbbbbbbbbbd",
        "dbbbbbbbbbbbbbbd",
        "dbbbbbbbbbbbbbbd",
        "dbbbbbbbbbbbbbbd",
        "dbbbbbbbbbbbbbbd",
        "dbbbbbbbbbbbbbbd",
        "daaaaaaaaaaaaaad",
        "daaaaaaaaaaaaaad",
        "aaaaaaaaaaaaaaaa",
        "aaaaaaaaaaaaaaaa",
        "aaaaaaaaaaaaaaaa",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_hand_fingers_bottom() -> list[list[tuple[int, int, int, int]]]:
    """8x8 bottom of hand showing 4 clean 2px-wide blocky voxel fingers + shaded palm (ZERO 5 comb stripes!)."""
    P = PAL
    mp = {"H": P["sk_hi"], "M": P["sk_mid"], "C": P["sk_shad"], "D": P["sk_deep"], "O": P["sk_ao"]}
    rows = [
        "HHMMCCDD",
        "HHMMCCDD",
        "MMCCDDCC",
        "MMCCDDCC",
        "CCCCCCCC",
        "CDDDDDDC",
        "DOOOOOOD",
        "DDDDDDDD",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_leg_trouser_island() -> list[list[tuple[int, int, int, int]]]:
    """8x24 dark charcoal-umber padded war trousers + leather knee-top strap."""
    P = PAL
    mp = {
        "H": P["tr_hi"], "r": P["tr_mid"], "s": P["tr_shad"], "q": P["tr_ao"],
        "L": P["lt_hi"], "t": P["lt_mid"], "b": P["lt_shad"], "a": P["lt_ao"],
    }
    rows = [
        "qssssssq",
        "qsrrrrsq",
        "qrHHHHrq",
        "qrHHHHrq",
        "qrrrrrrq",
        "qrrrrrsq",
        "qsrrrrsq",
        "qssssssq",
        "aLLLLLLa",  # leather strap above knee guard!
        "atttttta",
        "abbbbbba",
        "qssssssq",
        "qsrrrrsq",
        "qsrrrrsq",
        "qssssssq",
        "qssssssq",
        "qssssssq",
        "qssssssq",
        "qssssssq",
        "qssssssq",
        "abbbbbba",
        "abbbbbba",
        "aaaaaaaa",
        "aaaaaaaa",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_greave_front_island() -> list[list[tuple[int, int, int, int]]]:
    """
    16x24 3D Brushed-Steel Knee-Guard & Shin Greave matching Human-Male.webp (ref_legs_boots_5x.png):
    - Upper leather knee-cuff strap
    - Beveled steel poleyn (knee plate)
    - Signature dark horizontal knee articulation slit
    - Bright vertical-ridged brushed-steel shin greave
    """
    P = PAL
    mp = {
        "L": P["lt_hi"], "t": P["lt_mid"], "b": P["lt_shad"], "a": P["lt_ao"],
        "S": P["st_spec"], "P": P["st_hi"], "p": P["st_mid"], "s": P["st_shad"], "k": P["st_ao"],
    }
    rows = [
        "abLLLLLLLLLLLLba",
        "abttttttttttttba",
        "aaaaaaaaaaaaaaaa",
        "ksPPPPSSSSPPPPsk",  # steel knee poleyn top
        "ksPPPPSSSSPPPPsk",
        "ksppppPPPPppppsk",
        "kssppppppppppssk",
        "kkkkkkkkkkkkkkkk",  # signature dark horizontal knee slit in Human-Male.webp!
        "kkkkkkkkkkkkkkkk",
        "ksPPPPSSSSPPPPsk",  # shin greave upper bevel
        "ksPPSSSSSSSSPPsk",
        "ksPPSSSSSSSSPPsk",
        "ksPPPPSSSSPPPPsk",
        "ksppppPPPPppppsk",
        "ksppppPPPPppppsk",
        "ksppppppppppppsk",
        "kssppppppppppssk",
        "kssppppppppppssk",
        "kksssssssssssskk",
        "abttttttttttttba",  # lower ankle leather cuff
        "abbbbbbbbbbbbbba",
        "aaaaaaaaaaaaaaaa",
        "aaaaaaaaaaaaaaaa",
        "aaaaaaaaaaaaaaaa",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_greave_side_island() -> list[list[tuple[int, int, int, int]]]:
    """16x24 side/back of shin greave showing dark leather straps buckling around steel greave."""
    P = PAL
    mp = {
        "t": P["lt_mid"], "b": P["lt_shad"], "a": P["lt_ao"],
        "P": P["st_hi"], "p": P["st_mid"], "s": P["st_shad"], "k": P["st_ao"],
        "r": P["tr_shad"], "q": P["tr_ao"],
    }
    rows = [
        "abttttttttttttba",
        "abbbbbbbbbbbbbba",
        "aaaaaaaaaaaaaaaa",
        "ksppppsssrrrrrqk",
        "ksppppsssrrrrrqk",
        "abttttttttttttba",
        "abbbbbbbbbbbbbba",
        "kkkkkkkkkqqqqqqk",
        "kkkkkkkkkqqqqqqk",
        "ksPPPPpssrrrrrqk",
        "kspppppssrrrrrqk",
        "kspppppssrrrrrqk",
        "abttttttttttttba",
        "abbbbbbbbbbbbbba",
        "kspppppssrrrrrqk",
        "kspppppssrrrrrqk",
        "ksspppssrrrrrrqk",
        "abttttttttttttba",
        "abbbbbbbbbbbbbba",
        "abbbbbbbbbbbbbba",
        "aaaaaaaaaaaaaaaa",
        "aaaaaaaaaaaaaaaa",
        "aaaaaaaaaaaaaaaa",
        "aaaaaaaaaaaaaaaa",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_boot_front_island() -> list[list[tuple[int, int, int, int]]]:
    """16x16 3D Cuffed Dark-Brown Leather & Iron War Boot front/toe cap + heavy sole."""
    P = PAL
    mp = {
        "L": P["lt_hi"], "t": P["lt_mid"], "b": P["lt_shad"], "a": P["lt_ao"],
        "p": P["st_mid"], "s": P["st_shad"], "k": P["st_ao"],
    }
    rows = [
        "ksppppppppppppsk",  # iron ankle rim
        "kssssssssssssssk",
        "abLLLLLLLLLLLLba",  # cuffed dark-brown leather vamp highlight
        "abLLttttttttLLba",
        "abttttLLLLttttba",
        "abttttLLLLttttba",
        "abttttttttttttba",
        "abbttttttttttbba",
        "abbttttttttttbba",
        "abbbttttttttbbba",
        "abbbbbbbbbbbbbba",
        "abbbbbbbbbbbbbba",
        "ksbbbbbbbbbbbbsk",  # reinforced toe/sole welt
        "aaaaaaaaaaaaaaaa",  # dark heavy war-boot sole
        "aaaaaaaaaaaaaaaa",
        "aaaaaaaaaaaaaaaa",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_boot_side_island() -> list[list[tuple[int, int, int, int]]]:
    """16x16 3D Cuffed War Boot side profile."""
    P = PAL
    mp = {
        "L": P["lt_hi"], "t": P["lt_mid"], "b": P["lt_shad"], "a": P["lt_ao"],
        "p": P["st_mid"], "s": P["st_shad"],
    }
    rows = [
        "abLLLLLLLLLLLLba",
        "abttttttttttttba",
        "abbbbbbbbbbbbbba",
        "spttttttttttttba",
        "sptttttLLLttttba",
        "abttttLLLLLtttba",
        "abttttttttttttba",
        "abttttttttttttba",
        "abbttttttttttbba",
        "abbbttttttttbbba",
        "abbbbbbbbbbbbbba",
        "abbbbbbbbbbbbbba",
        "aaaaaaaaaaaaaaaa",
        "aaaaabbbbbaaaaaa",  # heel arch step!
        "aaaaabbbbbaaaaaa",
        "aaaaaaaaaaaaaaaa",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_cape_island(inner: bool = False) -> list[list[tuple[int, int, int, int]]]:
    """
    16x24 Royal-Navy Cape with 3 vertical drapery fold columns & antique-gold border trim!
    """
    P = PAL
    mp = {
        "S": P["nv_spec"], "N": P["nv_hi"], "n": P["nv_mid"], "v": P["nv_shad"], "u": P["nv_ao"],
        "G": P["gd_spec"], "g": P["gd_hi"], "z": P["gd_mid"], "y": P["gd_shad"],
    }
    if inner:
        rows = [
            "yzuuuuuuuuuuuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuvvuuuuvvuuzy",
            "yzuuuuuuuuuuuuzy",
            "yzzzzzzzzzzzzzzy",
            "yggggggggggggggy",
            "yyyyyyyyyyyyyyyy",
            "uuuuuuuuuuuuuuuu",
        ]
    else:
        rows = [
            "ygzzzzzzzzzzzzgy",
            "ygvvnnvvvvnnvvgy",
            "ygvNNnvNNvnNNvgy",
            "ygvNSnvNNvnSNvgy",
            "ygvNSnvNNvnSNvgy",
            "ygvNNnvNNvnNNvgy",
            "ygvNNnvNNvnNNvgy",
            "ygvNNnvNNvnNNvgy",
            "ygvnnnvnnvnnnvgy",
            "ygvnnnvnnvnnnvgy",
            "ygvNNnvNNvnNNvgy",
            "ygvNNnvNNvnNNvgy",
            "ygvnnnvnnvnnnvgy",
            "ygvnnnvnnvnnnvgy",
            "ygvnnnvnnvnnnvgy",
            "ygvvnnvnnvnnvvgy",
            "ygvvnnvnnvnnvvgy",
            "ygvvvnvnnvnvvvgy",
            "ygvvvvvvvvvvvvgy",
            "yguuuuuuuuuuuugy",
            "ygzzzzzzzzzzzzgy",
            "yGGGGGGGGGGGGGGy",
            "yzzzzzzzzzzzzzzy",
            "yyyyyyyyyyyyyyyy",
        ]
    return [[mp[c] for c in r] for r in rows]


def build_small_shaded_island(c_hi, c_mid, c_lo, c_ao) -> list[list[tuple[int, int, int, int]]]:
    """8x8 hand-beveled helper for undersides/straps/neck (never flat solid!)."""
    mp = {"H": c_hi, "M": c_mid, "L": c_lo, "A": c_ao}
    rows = [
        "ALLLLLLA",
        "LHHHHHHL",
        "LHMMMMHL",
        "LMMMMMML",
        "LMMMMMML",
        "LMLLLLML",
        "LLLLLLLL",
        "AAAAAAAA",
    ]
    return [[mp[c] for c in r] for r in rows]


def build_dyn_armor_tile(t7: bool = False) -> list[list[tuple[int, int, int, int]]]:
    """16x16 beveled helmet/plate tile ONLY for separate dynamic-armor test model."""
    P = PAL
    if not t7:
        mp = {"S": P["st_spec"], "H": P["st_hi"], "M": P["st_mid"], "L": P["st_shad"], "G": P["gd_mid"], "A": P["st_ao"]}
    else:
        mp = {"S": P["gd_spec"], "H": P["gd_hi"], "M": P["gd_mid"], "L": P["gd_shad"], "G": hex_rgba("#38BDF8"), "A": P["gd_ao"]}
    rows = [
        "ALLLLLLLLLLLLLLA",
        "LHHHHSSSSSSHHHHL",
        "LHMMMMMMMMMMMMHL",
        "LMMGGGGGGGGGGMML",
        "LMMMMMMMMMMMMMML",
        "LMMMMMMMMMMMMMML",
        "ALLLLLLLLLLLLLLA",
        "LHHHHSSSSSSHHHHL",
        "LHMMMMMMMMMMMMHL",
        "LMMMMMMMMMMMMMML",
        "LMMGGGGGGGGGGMML",
        "LMMMMMMMMMMMMMML",
        "LLLLLLLLLLLLLLLL",
        "LHHHHMMMMMMHHHHL",
        "LLLLLLLLLLLLLLLL",
        "AAAAAAAAAAAAAAAA",
    ]
    return [[mp[c] for c in r] for r in rows]


def generate_r53_atlas(cand: str, out_png: str, flat_face_png: str | None = None):
    """Assemble the complete 256x256 non-overlapping sRGB pixel-art texture atlas for `cand`."""
    from PIL import Image
    P = PAL
    # Base background initialized to deep shadow espresso/slate (zero bright bleed)
    img = Image.new("RGBA", (TEX_W, TEX_H), P["hr_ao"])

    if cand == "cand_1":
        face_grid = build_face_cand_1()
    elif cand == "cand_2":
        face_grid = build_face_cand_2()
    elif cand == "cand_3":
        face_grid = build_face_cand_3()
    else:
        raise ValueError(f"Unknown candidate: {cand}")

    # Save crisp flat face preview (upscaled cleanly to 512x512 nearest-neighbor for inspection)
    if flat_face_png:
        gh, gw = len(face_grid), len(face_grid[0])
        f_img = Image.new("RGBA", (gw, gh))
        f_img.putdata([px for row in face_grid for px in row])
        os.makedirs(os.path.dirname(os.path.abspath(flat_face_png)), exist_ok=True)
        f_img.resize((512, 512), Image.Resampling.NEAREST).save(flat_face_png)

    # Row Band A: Head, Face, Sides, Back, Ears, Neck, 3D Brow
    blit_grid(img, UV_FACE, face_grid)
    blit_grid(img, UV_HEAD_SIDE_W, build_head_side_west())
    blit_grid(img, UV_HEAD_SIDE_E, build_head_side_east())
    blit_grid(img, UV_HEAD_BACK, build_head_back())
    blit_grid(img, UV_EAR_L, build_ear_island(mirror=False))
    blit_grid(img, UV_EAR_R, build_ear_island(mirror=True))
    blit_grid(img, UV_NECK_SKIN, build_small_shaded_island(P["sk_mid"], P["sk_shad"], P["sk_deep"], P["sk_ao"]))
    # Verifier Fix #4 (`cand_3`): Rimless directional solid brow shading (zero goggle outline!)
    brow_planar = [[P["brow_md"]]*8 for _ in range(2)] + [[P["brow_dk"]]*8 for _ in range(6)]
    blit_grid(img, UV_BROW_3D, brow_planar)
    blit_grid(img, UV_HAIR_SCALP_AO, [[P["hr_shad"]]*8 for _ in range(8)])

    # Row Band B: Sculpted 3D Hair Directional Islands
    blit_grid(img, UV_HAIR_CROWN_HI, build_hair_crown_island(bright=True))
    blit_grid(img, UV_HAIR_CROWN_MD, build_hair_crown_island(bright=False))
    side_lock_w = build_hair_side_lock_w()
    side_lock_e = [list(reversed(r)) for r in side_lock_w]
    blit_grid(img, UV_HAIR_LOCK_SIDE_W, side_lock_w)
    blit_grid(img, UV_HAIR_LOCK_SIDE_E, side_lock_e)
    blit_grid(img, UV_HAIR_FRINGE, build_hair_fringe_island())
    blit_grid(img, UV_HAIR_BACK_TIER, build_hair_back_tier_island())

    # Row Band C: Torso, Cuirass, Belt, Buckle, Split Hip Tassets
    blit_grid(img, UV_TORSO_FRONT, build_torso_front())
    blit_grid(img, UV_TORSO_BACK, build_torso_back())
    blit_grid(img, UV_TORSO_SIDE, build_torso_side())
    blit_grid(img, UV_CUIRASS_PLATE, build_cuirass_3d_plate())
    blit_grid(img, UV_BUCKLE_GOLD, build_buckle_gold())
    blit_grid(img, UV_BELT_FRONT, build_belt_front())
    blit_grid(img, UV_BELT_WRAP, build_belt_wrap())
    blit_grid(img, UV_SURCOAT_LOWER, build_small_shaded_island(P["nv_hi"], P["nv_mid"], P["nv_shad"], P["nv_ao"]))
    blit_grid(img, UV_TASSET_R, build_tasset_island(mirror=False))
    blit_grid(img, UV_TASSET_L, build_tasset_island(mirror=True))

    # Row Band D: Pauldrons, Gold Trim, Sleeves, Vambraces, Fingerless Gloves & Skin Hands
    blit_grid(img, UV_PAULDRON_TOP, build_pauldron_top())
    blit_grid(img, UV_PAULDRON_SIDE, build_pauldron_side())
    blit_grid(img, UV_GOLD_TRIM, build_gold_trim_island())
    blit_grid(img, UV_PAULDRON_UND, build_small_shaded_island(P["st_mid"], P["st_shad"], P["st_ao"], P["st_ao"]))
    blit_grid(img, UV_LEATHER_STRAP, build_small_shaded_island(P["lt_hi"], P["lt_mid"], P["lt_shad"], P["lt_ao"]))
    blit_grid(img, UV_ARM_BASE_R, build_arm_core_island())
    blit_grid(img, UV_ARM_BASE_L, build_arm_core_island())
    blit_grid(img, UV_VAMBRACE_3D, build_vambrace_3d_island())
    blit_grid(img, UV_GLOVE_HAND, build_glove_hand_island())
    blit_grid(img, UV_HAND_FINGERS, build_hand_fingers_bottom())
    blit_grid(img, UV_SLEEVE_NAVY, build_small_shaded_island(P["nv_spec"], P["nv_hi"], P["nv_mid"], P["nv_shad"]))
    blit_grid(img, UV_SKIN_FINGERS_TOP, build_small_shaded_island(P["sk_hi"], P["sk_mid"], P["sk_shad"], P["sk_deep"]))

    # Row Band E: Padded Trousers, 3D Steel Greaves, Cuffed War Boots, Royal Cape, Dynamic Armor
    blit_grid(img, UV_LEG_TROUSER, build_leg_trouser_island())
    blit_grid(img, UV_GREAVE_FRONT, build_greave_front_island())
    blit_grid(img, UV_GREAVE_SIDE, build_greave_side_island())
    blit_grid(img, UV_TROUSER_BOTTOM, build_small_shaded_island(P["lt_mid"], P["lt_shad"], P["lt_ao"], P["lt_ao"]))
    blit_grid(img, UV_BOOT_FRONT, build_boot_front_island())
    blit_grid(img, UV_BOOT_SIDE, build_boot_side_island())
    blit_grid(img, UV_CAPE_OUTER, build_cape_island(inner=False))
    blit_grid(img, UV_CAPE_INNER, build_cape_island(inner=True))
    blit_grid(img, UV_DYN_ARMOR_T1, build_dyn_armor_tile(t7=False))
    blit_grid(img, UV_DYN_ARMOR_T7, build_dyn_armor_tile(t7=True))

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    img.save(out_png)
    return img


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tex_dir = os.path.join(base_dir, "textures")
    for c in ("cand_1", "cand_2", "cand_3"):
        out_p = os.path.join(tex_dir, f"human_male_r53_{c}.png")
        flat_p = os.path.join(tex_dir, f"human_male_r53_face_flat_{c}.png")
        generate_r53_atlas(c, out_p, flat_p)
        print(f"Generated {out_p} and {flat_p}")
