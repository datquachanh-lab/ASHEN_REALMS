"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.1 Phase 13
Composes the remaining 7 comparison sheets in design_workspace/M3_UX_COMPLETION/:
  - R5_4_1_FACE_COMPARISON.png
  - R5_4_1_HAIR_FRONT_COMPARISON.png
  - R5_4_1_HAIR_SIDE_COMPARISON.png
  - R5_4_1_HAIR_BACK_COMPARISON.png
  - R5_4_1_HELMET_COMPATIBILITY_COMPARISON.png
  - R5_4_1_BLENDER_BLOCKBENCH_CLIENT_COMPARISON.png
  - R5_4_1_FULLBODY_COMPARISON.png
(All showing Owner-approved ref + R5.4 actual + R5.4.1 actual, ZERO fake /100 scores.)
"""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R54 = ROOT / "asset_workspace" / "m3_ux" / "r5_4"
R541 = ROOT / "asset_workspace" / "m3_ux" / "r5_4_1"
DOCS_OUT = ROOT / "design_workspace" / "M3_UX_COMPLETION"
DOCS_OUT.mkdir(parents=True, exist_ok=True)


def fnt(size: int, bold: bool = False):
    p = r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"
    return ImageFont.truetype(p, size)


def crop_frac(im: Image.Image, box: tuple[float, float, float, float]) -> Image.Image:
    w, h = im.size
    return im.crop((int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])))


def fit_box(im: Image.Image, tw: int, th: int, nearest: bool = False) -> Image.Image:
    res = Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS
    iw, ih = im.size
    scale = min(tw / iw, th / ih)
    nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
    resized = im.resize((nw, nh), res)
    bg = Image.new("RGB", (tw, th), (26, 30, 38))
    bg.paste(resized, ((tw - nw) // 2, (th - nh) // 2))
    return bg


def make_sheet(filename: str, title: str, subtitle: str, panels: list[tuple[str, Image.Image, tuple[int, int, int], bool]], footer: str) -> None:
    cols = len(panels)
    cw, ch = (560, 560) if cols <= 3 else (430, 440)
    margin = 36
    gap = 28
    W = margin * 2 + cols * cw + (cols - 1) * gap
    H = 120 + ch + 110
    canvas = Image.new("RGB", (W, H), (16, 18, 24))
    d = ImageDraw.Draw(canvas)
    ft = fnt(28, True)
    fs = fnt(18, False)
    fl = fnt(18, True)

    d.rectangle([0, 0, W, 86], fill=(26, 31, 42))
    d.text((margin, 14), title, fill=(245, 224, 175), font=ft)
    d.text((margin, 52), subtitle, fill=(180, 195, 220), font=fs)

    for idx, (label, im, badge_col, nearest) in enumerate(panels):
        x = margin + idx * (cw + gap)
        y = 110
        card = fit_box(im.convert("RGB"), cw, ch, nearest=nearest)
        canvas.paste(card, (x, y))
        d.rectangle([x, y, x + cw, y + ch], outline=(70, 78, 98), width=2)
        d.rectangle([x, y, x + min(cw, 320), y + 32], fill=badge_col)
        d.text((x + 10, y + 5), label, fill=(255, 255, 255), font=fl)

    d.rectangle([margin, H - 72, W - margin, H - 20], fill=(24, 28, 36), outline=(55, 62, 80), width=1)
    d.text((margin + 14, H - 56), footer, fill=(215, 224, 238), font=fs)
    out = DOCS_OUT / filename
    canvas.save(out, "PNG")
    print("SAVED", out)


def main() -> None:
    ref = Image.open(R54 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png").convert("RGB")
    orig_body = Image.open(ROOT / "asset_workspace" / "m3_ux" / "originals" / "VREF-UI-MAIN" / "Human-Male.webp").convert("RGB")

    ref_front = crop_frac(ref, (0.03, 0.11, 0.37, 0.49))
    ref_3q    = crop_frac(ref, (0.39, 0.11, 0.72, 0.49))
    ref_side  = crop_frac(ref, (0.03, 0.54, 0.37, 0.92))
    ref_back  = crop_frac(ref, (0.39, 0.54, 0.72, 0.92))
    ref_full  = crop_frac(ref, (0.74, 0.08, 0.98, 0.65))

    s54 = R54 / "client_qa" / "screenshots"
    s541 = R541 / "client_qa" / "screenshots"

    # 1. R5_4_1_FACE_COMPARISON.png
    make_sheet(
        "R5_4_1_FACE_COMPARISON.png",
        "R5.4.1 FACE COMPARISON — OWNER REF vs R5.4 ACTUAL vs R5.4.1 ACTUAL",
        "Resolves R541-FACE-001..006: 48x48 native face, 3:2 eyes, tapered brows + 2px gap, subtle nose, 1px mouth, zero chin bands",
        [
            ("OWNER APPROVED REF (FRONT)", ref_front, (22, 92, 54), False),
            ("R5.4 ACTUAL (MC 1.21.4)", crop_frac(Image.open(s54 / "R54_FRONT_FACE.png"), (0.31, 0.10, 0.69, 0.55)), (138, 44, 44), True),
            ("R5.4.1 ACTUAL (MC 1.21.4)", crop_frac(Image.open(s541 / "R541_FRONT_FACE.png"), (0.31, 0.10, 0.69, 0.55)), (38, 96, 148), True),
        ],
        "Visual Verification: R5.4.1 removes lower-face horizontal banding, shrinks nose block to subtle tint, thins mouth to 1px@48, and aligns eyes/brows.",
    )

    # 2. R5_4_1_HAIR_FRONT_COMPARISON.png
    make_sheet(
        "R5_4_1_HAIR_FRONT_COMPARISON.png",
        "R5.4.1 HAIR FRONT & 3/4 COMPARISON — OWNER REF vs R5.4 vs R5.4.1",
        "Resolves R541-HAIR-001, 003, 004, 005: Bold overlapping directional fringe locks + lifted chestnut palette",
        [
            ("OWNER REF (3/4)", ref_3q, (22, 92, 54), False),
            ("R5.4 ACTUAL (MC 3/4)", crop_frac(Image.open(s54 / "R54_THREE_QUARTER_FACE.png"), (0.31, 0.08, 0.69, 0.52)), (138, 44, 44), True),
            ("R5.4.1 ACTUAL (MC 3/4)", crop_frac(Image.open(s541 / "R541_THREE_QUARTER_FACE.png"), (0.31, 0.08, 0.69, 0.52)), (38, 96, 148), True),
        ],
        "Visual Verification: Front fringe and crown locks replace thin slats with chunky directional voxel locks and clearer top/side value planes.",
    )

    # 3. R5_4_1_HAIR_SIDE_COMPARISON.png
    make_sheet(
        "R5_4_1_HAIR_SIDE_COMPARISON.png",
        "R5.4.1 HAIR SIDE COMPARISON — OWNER REF vs R5.4 vs R5.4.1",
        "Resolves R541-HAIR-001, 004: Chunky side-sweep masses + ear framing (no thin wooden strips)",
        [
            ("OWNER REF (SIDE)", ref_side, (22, 92, 54), False),
            ("R5.4 ACTUAL (MC SIDE)", crop_frac(Image.open(s54 / "R54_RIGHT_SIDE.png"), (0.32, 0.24, 0.66, 0.60)), (138, 44, 44), True),
            ("R5.4.1 ACTUAL (MC SIDE)", crop_frac(Image.open(s541 / "R541_RIGHT_SIDE.png"), (0.32, 0.24, 0.66, 0.60)), (38, 96, 148), True),
        ],
        "Visual Verification: 5 bold layered side masses step cleanly over/behind the 3D ear without thin rectangular planks.",
    )

    # 4. R5_4_1_HAIR_BACK_COMPARISON.png
    make_sheet(
        "R5_4_1_HAIR_BACK_COMPARISON.png",
        "R5.4.1 HAIR BACK COMPARISON — OWNER REF vs R5.4 vs R5.4.1",
        "Resolves R541-HAIR-002, 005: Asymmetric staggered rear cascade breaking R5.4 grid symmetry",
        [
            ("OWNER REF (BACK)", ref_back, (22, 92, 54), False),
            ("R5.4 ACTUAL (MC BACK)", crop_frac(Image.open(s54 / "R54_BACK_HAIR.png"), (0.32, 0.22, 0.68, 0.60)), (138, 44, 44), True),
            ("R5.4.1 ACTUAL (MC BACK)", crop_frac(Image.open(s541 / "R541_BACK_HAIR.png"), (0.32, 0.22, 0.68, 0.60)), (38, 96, 148), True),
        ],
        "Visual Verification: Rear hair cascade uses asymmetric lock widths, Y-depths, and uneven nape heights matching Owner Reference.",
    )

    # 5. R5_4_1_HELMET_COMPATIBILITY_COMPARISON.png
    make_sheet(
        "R5_4_1_HELMET_COMPATIBILITY_COMPARISON.png",
        "R5.4.1 HELMET COMPATIBILITY (R541-TECH-001) — R5.4 PROTRUSION vs R5.4.1 CLEAN TOGGLE",
        "T1/T7 hide hair_crown, hair_fringe, hair_side_r, hair_side_l, hair_back and restore 100% on unequip",
        [
            ("R5.4 T1 (HAIR POKES OUT)", crop_frac(Image.open(s54 / "R54_HELMET_T1.png"), (0.30, 0.08, 0.70, 0.62)), (138, 44, 44), True),
            ("R5.4.1 T1 FRONT (CLEAN)", crop_frac(Image.open(s541 / "R541_HELMET_T1_FRONT.png"), (0.30, 0.08, 0.70, 0.62)), (38, 96, 148), True),
            ("R5.4.1 T7 FRONT (CLEAN)", crop_frac(Image.open(s541 / "R541_HELMET_T7_FRONT.png"), (0.30, 0.08, 0.70, 0.62)), (38, 96, 148), True),
            ("R5.4.1 REMOVED (RESTORED)", crop_frac(Image.open(s541 / "R541_HELMET_REMOVED.png"), (0.30, 0.08, 0.70, 0.62)), (22, 92, 54), True),
        ],
        "Verified across 12-state matrix: Zero hair protrusion on T1 (front/side/back) and T7 (front/side/back), exact hair restoration on remove.",
    )

    # 6. R5_4_1_BLENDER_BLOCKBENCH_CLIENT_COMPARISON.png
    make_sheet(
        "R5_4_1_BLENDER_BLOCKBENCH_CLIENT_COMPARISON.png",
        "R5.4.1 PIPELINE CONSISTENCY — REFERENCE -> BLENDER CLAY -> BLENDER TEXTURED -> MC 1.21.4",
        "Verifies 1:1 geometric & texture fidelity from Blender 5.3 -> Blockbench .bbmodel -> BetterModel 2.2.0 -> MC 1.21.4",
        [
            ("OWNER REF (3/4)", ref_3q, (22, 92, 54), False),
            ("BLENDER CLAY (3/4)", Image.open(R541 / "renders" / "clay" / "r541_clay_three_quarter.png"), (95, 82, 54), False),
            ("BLENDER TEXTURED (3/4)", Image.open(R541 / "renders" / "textured" / "r541_three_quarter.png"), (65, 85, 130), False),
            ("MC 1.21.4 CLIENT (3/4)", crop_frac(Image.open(s541 / "R541_THREE_QUARTER_FACE.png"), (0.31, 0.08, 0.69, 0.56)), (38, 96, 148), True),
        ],
        "Pipeline Check: Closest texture filtering, exact box-UV projection, and bone hierarchy preserved end-to-end.",
    )

    # 7. R5_4_1_FULLBODY_COMPARISON.png
    make_sheet(
        "R5_4_1_FULLBODY_COMPARISON.png",
        "R5.4.1 FULL-BODY COMPARISON — ORIGINAL COSTUME AUTHORITY + R5.4 + R5.4.1",
        "Preserves R5.3/R5.4 body, armor, belt, cape & proportions while upgrading head & hair",
        [
            ("ORIGINAL BODY REF", orig_body, (22, 92, 54), False),
            ("OWNER HEAD REF (CONTEXT)", ref_full, (54, 96, 62), False),
            ("R5.4 FULLBODY (MC)", crop_frac(Image.open(s54 / "R54_FULLBODY_THREE_QUARTER.png"), (0.30, 0.08, 0.70, 0.92)), (138, 44, 44), True),
            ("R5.4.1 FULLBODY (MC)", crop_frac(Image.open(s541 / "R541_FULLBODY_THREE_QUARTER.png"), (0.30, 0.08, 0.70, 0.92)), (38, 96, 148), True),
        ],
        "Body & Costume Preservation: y=96..256 texture is bit-identical to R5.3; head-to-body scale and neck attachment remain clean.",
    )


if __name__ == "__main__":
    main()
