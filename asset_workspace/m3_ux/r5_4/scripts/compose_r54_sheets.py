"""
Generates all 7 required R5.4 high-resolution comparison sheets under design_workspace/M3_UX_COMPLETION/:
1. R5_4_FACE_COMPARISON.png
2. R5_4_HAIR_FRONT_COMPARISON.png
3. R5_4_HAIR_SIDE_COMPARISON.png
4. R5_4_HAIR_BACK_COMPARISON.png
5. R5_4_CLAY_GEOMETRY_COMPARISON.png
6. R5_4_BLENDER_BLOCKBENCH_CLIENT_COMPARISON.png
7. R5_4_FULLBODY_COMPARISON.png
"""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R54 = ROOT / "asset_workspace" / "m3_ux" / "r5_4"
R531_SHOTS = ROOT / "asset_workspace" / "m3_ux" / "r5_3_1" / "client_qa" / "screenshots"
OUT = ROOT / "design_workspace" / "M3_UX_COMPLETION"


def load_font(size: int, bold: bool = False):
    cands = ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"] if bold else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    for fp in cands:
        if pathlib.Path(fp).exists():
            return ImageFont.truetype(fp, size=size)
    return ImageFont.load_default()


def fit(im: Image.Image, tw: int, th: int, nearest: bool = False) -> Image.Image:
    im = im.convert("RGB")
    s = min(tw / im.width, th / im.height)
    nw, nh = max(1, int(im.width * s)), max(1, int(im.height * s))
    r = im.resize((nw, nh), Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS)
    bg = Image.new("RGB", (tw, th), (24, 28, 36))
    bg.paste(r, ((tw - nw) // 2, (th - nh) // 2))
    return bg


def crop_mc(p: pathlib.Path, frac=(0.28, 0.10, 0.72, 0.92)) -> Image.Image:
    im = Image.open(p).convert("RGB")
    w, h = im.size
    return im.crop((int(w * frac[0]), int(h * frac[1]), int(w * frac[2]), int(h * frac[3])))


def save_grid(filename: str, title: str, subtitle: str, cards: list[tuple[str, str, str, tuple[int, int, int], Image.Image]], cols: int = 4) -> None:
    rows = (len(cards) + cols - 1) // cols
    pad, hh, cw, ch = 22, 100, 620, 620
    iw, ih = cw - 20, ch - 82
    canvas = Image.new("RGB", (pad + cols * (cw + pad), hh + rows * (ch + pad) + pad), (13, 16, 22))
    dr = ImageDraw.Draw(canvas)
    ft, fs, fct, fcs, fb = load_font(30, True), load_font(17, False), load_font(18, True), load_font(13, False), load_font(12, True)
    dr.text((pad, 18), title, fill=(244, 247, 252), font=ft)
    dr.text((pad, 58), subtitle, fill=(178, 190, 210), font=fs)
    for i, (ct, csub, badge, bcol, pim) in enumerate(cards):
        ci, ri = i % cols, i // cols
        cx, ry = pad + ci * (cw + pad), hh + ri * (ch + pad)
        dr.rounded_rectangle((cx, ry, cx + cw, ry + ch), radius=10, fill=(21, 25, 33), outline=(48, 56, 72), width=2)
        dr.text((cx + 12, ry + 10), ct[:44], fill=(240, 244, 250), font=fct)
        bw = int(dr.textlength(badge, font=fb)) + 14
        dr.rounded_rectangle((cx + cw - bw - 10, ry + 10, cx + cw - 10, ry + 32), radius=5, fill=bcol)
        dr.text((cx + cw - bw - 3, ry + 13), badge, fill=(255, 255, 255), font=fb)
        dr.text((cx + 12, ry + 38), csub[:74], fill=(165, 178, 198), font=fcs)
        canvas.paste(fit(pim, iw, ih), (cx + 10, ry + 72))
    out = OUT / filename
    canvas.save(out, "PNG", optimize=True)
    print(f"SAVED {out.name} ({canvas.size[0]}x{canvas.size[1]}, {out.stat().st_size}B)")


def main() -> None:
    ra = R54 / "reference_analysis"
    clay = R54 / "renders" / "clay"
    tex = R54 / "renders" / "textured"
    shots = R54 / "client_qa" / "screenshots"

    ref_front = Image.open(ra / "REF_FRONT.png")
    ref_3q = Image.open(ra / "REF_THREE_QUARTER.png")
    ref_side = Image.open(ra / "REF_SIDE.png")
    ref_back = Image.open(ra / "REF_BACK_HAIR.png")
    ref_full = Image.open(ra / "REF_FULLBODY_CONTEXT.png")

    r531_face = crop_mc(R531_SHOTS / "r531_c_front_face_zoom.png", (0.28, 0.14, 0.72, 0.78))
    r531_3q = crop_mc(R531_SHOTS / "r531_c_three_quarter.png", (0.31, 0.14, 0.69, 0.90))
    r531_side = crop_mc(R531_SHOTS / "r531_c_side.png", (0.30, 0.10, 0.70, 0.92))

    # 1. R5_4_FACE_COMPARISON.png
    save_grid(
        "R5_4_FACE_COMPARISON.png",
        "ASHEN REALMS (R5.4) — FACE ARTWORK & EXPRESSION COMPARISON",
        "Approved ChatGPT Reference vs Rejected R5.3.1 vs R5.4 Flat Texture, Blender Render & Live MC 1.21.4",
        [
            ("1. Approved Ref (Front)", "Warm peach skin, crisp brows, white sclera+glint", "APPROVED REF", (46, 125, 210), ref_front),
            ("2. Approved Ref (3/4)", "Lively hero gaze, subtle nose & calm smile", "APPROVED REF", (46, 125, 210), ref_3q),
            ("3. Rejected R5.3.1 (MC 1.21.4)", "Rejected baseline: older tan skin & simple hair", "R5.3.1 REJECTED", (185, 52, 52), r531_face),
            ("4. R5.4 Flat Face UV (24x24)", "Brand-new R5.4 pixel art (0% R5.3.1 reuse)", "R5.4 TEXTURE", (58, 132, 188), Image.open(R54 / "textures" / "human_male_r54_face_flat.png")),
            ("5. R5.4 Blender Front", "0-gap brows, crisp eyes + glint, calm smile", "R5.4 BLENDER", (38, 150, 92), Image.open(tex / "r54_front_face.png")),
            ("6. R5.4 Blender 3/4", "Warm peach cheek & 3D fringe framing", "R5.4 BLENDER", (38, 150, 92), Image.open(tex / "r54_three_quarter.png")),
            ("7. R5.4 Live MC 1.21.4 Front", "BetterModel 2.2.0 daylight front close-up", "LIVE MC 1.21.4", (38, 150, 92), crop_mc(shots / "R54_FRONT_FACE.png", (0.28, 0.12, 0.72, 0.80))),
            ("8. R5.4 Live MC 1.21.4 3/4", "BetterModel 2.2.0 daylight 3/4 close-up", "LIVE MC 1.21.4", (38, 150, 92), crop_mc(shots / "R54_THREE_QUARTER_FACE.png", (0.30, 0.14, 0.70, 0.88))),
        ], cols=4
    )

    # 2. R5_4_HAIR_FRONT_COMPARISON.png
    save_grid(
        "R5_4_HAIR_FRONT_COMPARISON.png",
        "ASHEN REALMS (R5.4) — FRONT & 3/4 LAYERED 3D HAIR RECONSTRUCTION",
        "41-Cluster Voluminous Layered Voxel Hair: Asymmetric Fringe, Open Forehead Notch & Crown Ridges",
        [
            ("1. Approved Ref Front", "Asymmetric fringe + central hero swept lock", "APPROVED REF", (46, 125, 210), ref_front),
            ("2. Approved Ref 3/4", "Stepped crown volume + temple framing", "APPROVED REF", (46, 125, 210), ref_3q),
            ("3. Rejected R5.3.1 (3/4)", "Prior compact R5.3 hair (rejected direction)", "R5.3.1 REJECTED", (185, 52, 52), r531_3q),
            ("4. R5.4 Clay Geometry Front", "41 hair clusters verified before texturing", "CLAY QA", (130, 100, 60), Image.open(clay / "r54_clay_front.png")),
            ("5. R5.4 Blender Front", "Layered dark-brown fringe & crown locks", "R5.4 BLENDER", (38, 150, 92), Image.open(tex / "r54_front_face.png")),
            ("6. R5.4 Blender 3/4", "3D depth separation across fringe & temples", "R5.4 BLENDER", (38, 150, 92), Image.open(tex / "r54_three_quarter.png")),
            ("7. R5.4 Live MC 1.21.4 Front", "Crisp BetterModel cuboid hair in MC daylight", "LIVE MC 1.21.4", (38, 150, 92), crop_mc(shots / "R54_FRONT_FACE.png", (0.28, 0.10, 0.72, 0.72))),
            ("8. R5.4 Live MC 1.21.4 Elevated", "Elevated 3/4 crown & fringe silhouette", "LIVE MC 1.21.4", (38, 150, 92), crop_mc(shots / "R54_ELEVATED_VIEW.png", (0.30, 0.14, 0.70, 0.88))),
        ], cols=4
    )

    # 3. R5_4_HAIR_SIDE_COMPARISON.png
    save_grid(
        "R5_4_HAIR_SIDE_COMPARISON.png",
        "ASHEN REALMS (R5.4) — SIDE HAIR SILHOUETTE & EAR POCKET COMPARISON",
        "2-Tier Stepped Sideburn, Clean 3D Ear Pocket & Swept-Back Side Locks",
        [
            ("1. Approved Ref Side", "High crown, fwd fringe, 2-tier sideburn, swept back", "APPROVED REF", (46, 125, 210), ref_side),
            ("2. Rejected R5.3.1 Side", "Prior compact R5.3 side profile", "R5.3.1 REJECTED", (185, 52, 52), r531_side),
            ("3. R5.4 Clay Right Side", "Neutral clay ear pocket & stepped side locks", "CLAY QA", (130, 100, 60), Image.open(clay / "r54_clay_right_side.png")),
            ("4. R5.4 Blender Right Side", "Textured 3D ear, sideburn & swept rear tiers", "R5.4 BLENDER", (38, 150, 92), Image.open(tex / "r54_right_side.png")),
            ("5. R5.4 Live MC Right Side", "MC 1.21.4 right profile (ear pocket & silhouette)", "LIVE MC 1.21.4", (38, 150, 92), crop_mc(shots / "R54_RIGHT_SIDE.png", (0.30, 0.12, 0.70, 0.90))),
            ("6. R5.4 Live MC Left Side", "MC 1.21.4 left profile (consistent volume)", "LIVE MC 1.21.4", (38, 150, 92), crop_mc(shots / "R54_LEFT_SIDE.png", (0.30, 0.12, 0.70, 0.90))),
        ], cols=3
    )

    # 4. R5_4_HAIR_BACK_COMPARISON.png
    save_grid(
        "R5_4_HAIR_BACK_COMPARISON.png",
        "ASHEN REALMS (R5.4) — REAR LAYERED HAIR RECONSTRUCTION COMPARISON",
        "Multi-Tiered Cascading Rear Voxel Locks & Tapered Nape Above Preserved Royal-Navy Cape",
        [
            ("1. Approved Ref Back Hair", "Voluminous staggered rear locks & tapered nape", "APPROVED REF", (46, 125, 210), ref_back),
            ("2. R5.4 Clay Back", "13 staggered rear lock clusters (0% bald skin)", "CLAY QA", (130, 100, 60), Image.open(clay / "r54_clay_back.png")),
            ("3. R5.4 Blender Back", "Dedicated rear hair shading + preserved cape", "R5.4 BLENDER", (38, 150, 92), Image.open(tex / "r54_back.png")),
            ("4. R5.4 Live MC Back", "MC 1.21.4 rear hair silhouette & nape taper", "LIVE MC 1.21.4", (38, 150, 92), crop_mc(shots / "R54_BACK_HAIR.png", (0.30, 0.12, 0.70, 0.90))),
        ], cols=4
    )

    # 5. R5_4_CLAY_GEOMETRY_COMPARISON.png
    save_grid(
        "R5_4_CLAY_GEOMETRY_COMPARISON.png",
        "ASHEN REALMS (R5.4) — PHASE 6 INDEPENDENT CLAY GEOMETRY QA",
        "All 6 Untextured Clay Views Audited Against Approved Reference Before Texturing",
        [
            ("1. Clay Front", "Asymmetric fringe + open right notch", "CLAY FRONT", (130, 100, 60), Image.open(clay / "r54_clay_front.png")),
            ("2. Clay 3/4", "Crown volume & temple separation", "CLAY 3/4", (130, 100, 60), Image.open(clay / "r54_clay_three_quarter.png")),
            ("3. Clay Right Side", "2-tier sideburn + 3D ear + swept back", "CLAY SIDE", (130, 100, 60), Image.open(clay / "r54_clay_right_side.png")),
            ("4. Clay Left Side", "Symmetric side sweep & ear pocket", "CLAY SIDE", (130, 100, 60), Image.open(clay / "r54_clay_left_side.png")),
            ("5. Clay Back", "Multi-tier rear locks & tapered nape", "CLAY BACK", (130, 100, 60), Image.open(clay / "r54_clay_back.png")),
            ("6. Clay Top", "Crown whorl & diagonal ridge layering", "CLAY TOP", (130, 100, 60), Image.open(clay / "r54_clay_top.png")),
        ], cols=3
    )

    # 6. R5_4_BLENDER_BLOCKBENCH_CLIENT_COMPARISON.png
    save_grid(
        "R5_4_BLENDER_BLOCKBENCH_CLIENT_COMPARISON.png",
        "ASHEN REALMS (R5.4) — BLENDER TO BLOCKBENCH TO MINECRAFT 1.21.4 FIDELITY",
        "End-to-End Export Fidelity: Approved Ref -> Blender -> Blockbench (.bbmodel) -> BetterModel MC 1.21.4 + Helmets & Player F5",
        [
            ("1. Approved Ref (3/4)", "Target head & hair art direction", "APPROVED REF", (46, 125, 210), ref_3q),
            ("2. Blender Full 3/4", "human_male_r54.blend (47 head/hair + R5.3 body)", "BLENDER 5.3", (58, 132, 188), Image.open(tex / "r54_fullbody_3q.png")),
            ("3. Live MC 1.21.4 3/4", "human_male_r54.bbmodel via BetterModel 2.2.0", "LIVE MC 1.21.4", (38, 150, 92), crop_mc(shots / "R54_FULLBODY_THREE_QUARTER.png", (0.30, 0.12, 0.70, 0.90))),
            ("4. Gameplay Distance", "Uncropped combat-distance readability in MC 1.21.4", "GAMEPLAY VIEW", (38, 150, 92), Image.open(shots / "R54_GAMEPLAY_DISTANCE.png")),
            ("5. Player F5 Disguise (Back)", "Actual BetterModel disguise on AshenTester1 (NOT vanilla)", "PLAYER F5", (58, 132, 188), crop_mc(shots / "R54_PLAYER_F5_DISGUISE.png", (0.28, 0.12, 0.72, 0.90))),
            ("6. Turn Hotfix Posture", "Y-yaw turn fix (0 deg sideways roll tilt)", "TURN HOTFIX", (38, 150, 92), crop_mc(shots / "R54_TURN_HOTFIX_POSTURE.png", (0.30, 0.12, 0.70, 0.90))),
            ("7. T1 Steel Helmet Fit", "TogglePart helmet compatibility (note hair side poke)", "T1 HELMET", (185, 130, 40), crop_mc(shots / "R54_HELMET_T1.png", (0.30, 0.12, 0.70, 0.90))),
            ("8. T7 Royal Helmet Fit", "TogglePart T7 helmet compatibility", "T7 HELMET", (185, 130, 40), crop_mc(shots / "R54_HELMET_T7.png", (0.30, 0.12, 0.70, 0.90))),
        ], cols=4
    )

    # 7. R5_4_FULLBODY_COMPARISON.png
    orig_webp = Image.open(ROOT / "asset_workspace" / "m3_ux" / "originals" / "VREF-UI-MAIN" / "Human-Male.webp").convert("RGB").crop((642, 108, 948, 566))
    save_grid(
        "R5_4_FULLBODY_COMPARISON.png",
        "ASHEN REALMS (R5.4) — FULL-BODY INTEGRATION (R5.4 HEAD + PRESERVED R5.3 BODY)",
        "Body Authority: Human-Male.webp (Preserved R5.3 Costume) | Head/Hair Authority: Owner-Approved ChatGPT Sheet",
        [
            ("1. Body Authority (Human-Male.webp)", "Locked costume: pauldrons, V-collar, tassets, boots, cape", "BODY REF", (46, 125, 210), orig_webp),
            ("2. Head/Hair Context Ref", "ChatGPT contextual full-body sheet", "HEAD/HAIR REF", (46, 125, 210), ref_full),
            ("3. R5.4 Blender Full 3/4", "Integrated R5.4 head/hair on preserved R5.3 body", "R5.4 BLENDER", (38, 150, 92), Image.open(tex / "r54_fullbody_3q.png")),
            ("4. R5.4 Live MC Full Front", "MC 1.21.4 front silhouette & neck/collar fit", "LIVE MC FRONT", (38, 150, 92), crop_mc(shots / "R54_FULLBODY_FRONT.png", (0.30, 0.10, 0.70, 0.92))),
            ("5. R5.4 Live MC Full 3/4", "MC 1.21.4 3/4 hero silhouette", "LIVE MC 3/4", (38, 150, 92), crop_mc(shots / "R54_FULLBODY_THREE_QUARTER.png", (0.30, 0.10, 0.70, 0.92))),
            ("6. R5.4 Live MC Back", "MC 1.21.4 rear hair + gold-trimmed royal cape", "LIVE MC BACK", (38, 150, 92), crop_mc(shots / "R54_BACK_HAIR.png", (0.30, 0.10, 0.70, 0.92))),
        ], cols=3
    )


if __name__ == "__main__":
    main()
