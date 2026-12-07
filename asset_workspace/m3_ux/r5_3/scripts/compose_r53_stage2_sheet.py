"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R5.3
High-Resolution Stage 2 Full-Body Comparison Sheet Compositor (System Python + PIL)
===================================================================================
Produces:
  design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_FULLBODY_COMPARISON.png
Comparing side-by-side at large, crisp inspection resolution:
  Original Human-Male.webp vs Owner R5.1 (`045841.png`) vs Rejected R5.2 vs
  `human_male_r53` (Front, 3/4 Hero, Side, Back, Sculptural Clay, 256x256 UV Atlas & Animations)
"""

from __future__ import annotations

import os
from PIL import Image, ImageDraw

from compose_r53_stage1_sheets import (
    BG_CARD,
    BG_MAIN,
    BG_PANEL,
    BORDER_GOLD,
    BORDER_GREEN,
    BORDER_RED,
    M3_UX_DIR,
    OUT_DIR,
    OWNER_R51_PNG,
    R52_REND_DIR,
    R53_DIR,
    REF_WEBP,
    TEX_DIR,
    TXT_GOLD,
    TXT_GREEN,
    TXT_MUTED,
    TXT_RED,
    TXT_WHITE,
    draw_panel_box,
    fit_panel,
    load_font,
)

S2_DIR = os.path.join(R53_DIR, "renders", "stage2_fullbody")


def build_fullbody_comparison_sheet() -> str:
    ref_im = Image.open(REF_WEBP).convert("RGB")
    owner_r51 = Image.open(OWNER_R51_PNG).convert("RGB")

    PW, PH = 540, 680
    GAP = 26
    MX, MY = 42, 36
    COLS = 5
    HEADER_TOP = 118
    ROW_H = PH + 68

    W = MX * 2 + COLS * PW + (COLS - 1) * GAP
    H = HEADER_TOP + 2 * ROW_H + GAP + 56

    canvas = Image.new("RGB", (W, H), BG_MAIN)
    draw = ImageDraw.Draw(canvas)

    draw.text(
        (MX, MY),
        "R5.3 STAGE 2 — HUMAN MALE (`human_male_r53`) FULL-BODY REFERENCE-DRIVEN RECONSTRUCTION",
        fill=TXT_GOLD,
        font=load_font(34, bold=True),
    )
    draw.text(
        (MX, MY + 46),
        "Original Human-Male.webp vs Owner R5.1 vs Rejected R5.2 vs R5.3 Bespoke Reconstruction (Beveled Steel+Gold Pauldrons, V-Collar & Plastron, 3D Belt & Split Tassets, Bracers, Gloved Hands, Greaves, Boots, Cape)",
        fill=TXT_MUTED,
        font=load_font(19),
    )

    # Row 0: Authoritative Reference, Owner R5.1, Rejected R5.2, R5.3 3/4 Hero, R5.3 Front
    ref_full = fit_panel(ref_im.crop((674, 122, 912, 466)), PW, PH, nearest=True)
    r51_full = fit_panel(owner_r51.crop((45, 50, 345, 485)), PW, PH, nearest=False)
    r52_full = fit_panel(
        Image.open(os.path.join(R52_REND_DIR, "textured", "human_male_cand_b_4view_three_quarter.png")),
        PW, PH,
    )
    r53_3q = fit_panel(Image.open(os.path.join(S2_DIR, "human_male_r53_textured_three_quarter.png")), PW, PH)
    r53_front = fit_panel(Image.open(os.path.join(S2_DIR, "human_male_r53_textured_front.png")), PW, PH)

    row0 = [
        ("1. AUTHORITATIVE REF", "Human-Male.webp (3/4 Royal Knight)", BORDER_GOLD, ("TARGET", TXT_GOLD), ref_full),
        ("2. OWNER R5.1 (REJECTED)", "045841.png: Bald sides, flat torso", BORDER_RED, ("REJECTED", TXT_RED), r51_full),
        ("3. R5.2 PILOT (REJECTED)", "solid() flat blue shirt, no hands", BORDER_RED, ("REJECTED", TXT_RED), r52_full),
        ("4. R5.3 `human_male_r53` 3/4", "Full reference costume & 3D hair", BORDER_GREEN, ("R5.3 HERO", TXT_GREEN), r53_3q),
        ("5. R5.3 `human_male_r53` FRONT", "V-collar, plastron, belt, tassets", BORDER_GREEN, ("R5.3 FRONT", TXT_GREEN), r53_front),
    ]
    for c_idx, (t, s, bc, bg, p) in enumerate(row0):
        draw_panel_box(canvas, draw, MX + c_idx * (PW + GAP), HEADER_TOP, PW, PH, p, t, s, bc, bg)

    # Row 1: R5.3 Side, R5.3 Back (Cape), R5.3 Sculptural Clay 3/4, R5.3 256x256 UV Atlas, R5.3 Upright Action Poses
    r53_side = fit_panel(Image.open(os.path.join(S2_DIR, "human_male_r53_textured_side.png")), PW, PH)
    r53_back = fit_panel(Image.open(os.path.join(S2_DIR, "human_male_r53_textured_back.png")), PW, PH)
    r53_clay = fit_panel(Image.open(os.path.join(S2_DIR, "human_male_r53_clay_three_quarter.png")), PW, PH)
    r53_atlas = fit_panel(Image.open(os.path.join(TEX_DIR, "human_male_r53.png")), PW, PH, nearest=True)

    # 2x2 Action quad (walk, run, equip_interact, rpg_skill)
    pose_card = Image.new("RGB", (PW, PH), BG_PANEL)
    pdraw = ImageDraw.Draw(pose_card)
    qw, qh = (PW - 18) // 2, (PH - 44) // 2
    for idx, (aname, lbl) in enumerate([("walk", "walk"), ("run", "run"), ("equip_interact", "equip"), ("rpg_skill", "rpg_skill")]):
        ap = os.path.join(S2_DIR, f"human_male_r53_anim_{aname}.png")
        if os.path.exists(ap):
            sub = fit_panel(Image.open(ap), qw, qh)
            qx = 6 + (idx % 2) * (qw + 6)
            qy = 28 + (idx // 2) * (qh + 6)
            pose_card.paste(sub, (qx, qy))
            pdraw.text((qx + 8, qy + 6), lbl, fill=TXT_GOLD, font=load_font(15, bold=True))
    pdraw.text((12, 6), "12 Upright BetterModel Animations", fill=TXT_MUTED, font=load_font(16, bold=True))

    row1 = [
        ("6. R5.3 SIDE PROFILE", "Pauldron, bracer, greave, boot toe", BORDER_GREEN, ("0% BALD", TXT_GREEN), r53_side),
        ("7. R5.3 BACK & ROYAL CAPE", "Gold-bordered draped navy cape", BORDER_GREEN, ("CAPE + NAPE", TXT_GREEN), r53_back),
        ("8. R5.3 SCULPTURAL CLAY 3/4", "Pure 3D geometry relief audit", BORDER_GREEN, ("3D RELIEF", TXT_GREEN), r53_clay),
        ("9. R5.3 256x256 UV ATLAS", "31 dedicated hand-shaded islands", BORDER_GOLD, ("0% SOLID()", TXT_GOLD), r53_atlas),
        ("10. R5.3 UPRIGHT RIG POSES", "walk / run / equip / rpg_skill", BORDER_GREEN, ("12 ANIMS", TXT_GREEN), pose_card),
    ]
    ry1 = HEADER_TOP + ROW_H + GAP
    for c_idx, (t, s, bc, bg, p) in enumerate(row1):
        draw_panel_box(canvas, draw, MX + c_idx * (PW + GAP), ry1, PW, PH, p, t, s, bc, bg)

    out_path = os.path.join(OUT_DIR, "R5_3_HUMAN_MALE_FULLBODY_COMPARISON.png")
    os.makedirs(OUT_DIR, exist_ok=True)
    canvas.save(out_path)
    print(f"Saved {out_path} -> {canvas.size}")
    return out_path


if __name__ == "__main__":
    build_fullbody_comparison_sheet()
