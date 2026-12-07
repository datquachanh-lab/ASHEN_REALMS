"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R5.3
High-Resolution Stage 1 Comparison Sheet Compositor (System Python + PIL)
=========================================================================
Generates LARGE, crystal-clear inspection boards (zero tiny compressed strips!):
  1. design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_FACE_COMPARISON.png
  2. design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_HAIR_COMPARISON.png
  3. design_workspace/M3_UX_COMPLETION/R5_3_HUMAN_MALE_HEAD_CANDIDATES.png
"""

from __future__ import annotations

import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R53_DIR = os.path.dirname(SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R53_DIR)
REPO_ROOT = os.path.dirname(os.path.dirname(M3_UX_DIR))
OUT_DIR = os.path.join(REPO_ROOT, "design_workspace", "M3_UX_COMPLETION")

REF_WEBP = os.path.join(M3_UX_DIR, "originals", "VREF-UI-MAIN", "Human-Male.webp")
OWNER_R51_PNG = os.path.join(M3_UX_DIR, "r5_2", "owner_evidence", "Screenshot 2026-12-07 045841.png")
R52_TEX = os.path.join(M3_UX_DIR, "r5_2", "candidates", "human_male", "human_male_cand_b.png")
R52_REND_DIR = os.path.join(M3_UX_DIR, "r5_2", "renders")

S1_DIR = os.path.join(R53_DIR, "renders", "stage1_heads")
TEX_DIR = os.path.join(R53_DIR, "textures")

BG_MAIN = (18, 21, 27)
BG_CARD = (28, 33, 42)
BG_PANEL = (36, 42, 53)
BORDER_SUB = (58, 68, 84)
BORDER_GOLD = (201, 158, 68)
BORDER_GREEN = (56, 189, 126)
BORDER_RED = (210, 78, 78)
TXT_WHITE = (242, 245, 249)
TXT_MUTED = (168, 179, 196)
TXT_GOLD = (236, 201, 108)
TXT_RED = (244, 130, 130)
TXT_GREEN = (120, 232, 174)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
    ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def fit_panel(im: Image.Image, w: int, h: int, nearest: bool = False, bg: tuple[int, int, int] = BG_PANEL) -> Image.Image:
    """Contain-fit image cleanly inside w x h panel without aspect distortion."""
    im_rgba = im.convert("RGBA")
    iw, ih = im_rgba.size
    scale = min(w / max(1, iw), h / max(1, ih))
    nw = max(1, int(round(iw * scale)))
    nh = max(1, int(round(ih * scale)))
    resample = Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS
    resized = im_rgba.resize((nw, nh), resample)
    canvas = Image.new("RGBA", (w, h), bg + (255,))
    ox = (w - nw) // 2
    oy = (h - nh) // 2
    canvas.paste(resized, (ox, oy), resized)
    return canvas.convert("RGB")


def crop_zoom_render(path: str, crop_frac: tuple[float, float, float, float], w: int, h: int, nearest: bool = False) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    iw, ih = im.size
    x0, y0, x1, y1 = crop_frac
    sub = im.crop((int(iw * x0), int(ih * y0), int(iw * x1), int(ih * y1)))
    return fit_panel(sub, w, h, nearest=nearest)


def draw_panel_box(
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    pw: int,
    ph: int,
    img_panel: Image.Image,
    title: str,
    subtitle: str = "",
    border_col: tuple[int, int, int] = BORDER_SUB,
    badge: tuple[str, tuple[int, int, int]] | None = None,
) -> None:
    f_title = load_font(21, bold=True)
    f_sub = load_font(16, bold=False)
    f_badge = load_font(15, bold=True)

    header_h = 68 if subtitle else 46
    draw.rounded_rectangle([x, y, x + pw, y + ph + header_h], radius=10, fill=BG_CARD, outline=border_col, width=3)
    draw.text((x + 14, y + 10), title, fill=TXT_WHITE, font=f_title)
    if subtitle:
        draw.text((x + 14, y + 38), subtitle, fill=TXT_MUTED, font=f_sub)

    if badge:
        btxt, bcol = badge
        bbox = draw.textbbox((0, 0), btxt, font=f_badge)
        bw = (bbox[2] - bbox[0]) + 20
        bh = 26
        bx = x + pw - bw - 12
        by = y + 10
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=6, fill=bcol)
        draw.text((bx + 10, by + 4), btxt, fill=(15, 18, 22), font=f_badge)

    canvas.paste(img_panel, (x + 3, y + header_h))
    draw.rectangle([x + 2, y + header_h, x + pw - 2, y + header_h + ph - 2], outline=border_col, width=1)


# ---------------------------------------------------------------------------
# 1. R5_3_HUMAN_MALE_FACE_COMPARISON.png
# ---------------------------------------------------------------------------

def build_face_comparison_sheet() -> str:
    ref_im = Image.open(REF_WEBP).convert("RGB")
    owner_r51 = Image.open(OWNER_R51_PNG).convert("RGB")
    r52_atlas = Image.open(R52_TEX).convert("RGBA")

    PW, PH = 500, 500
    GAP = 26
    MX, MY = 40, 36
    COLS = 6
    HEADER_TOP = 118

    W = MX * 2 + COLS * PW + (COLS - 1) * GAP
    ROW_H = PH + 68
    H = HEADER_TOP + 3 * ROW_H + 2 * GAP + 64

    canvas = Image.new("RGB", (W, H), BG_MAIN)
    draw = ImageDraw.Draw(canvas)

    draw.text((MX, MY), "R5.3 STAGE 1 — HUMAN MALE FACIAL ARTWORK RECONSTRUCTION COMPARISON", fill=TXT_GOLD, font=load_font(34, bold=True))
    draw.text(
        (MX, MY + 46),
        "Primary Reference: originals/VREF-UI-MAIN/Human-Male.webp  |  Comparing Reference vs Rejected R5.1 & R5.2 vs 3 Deliberate R5.3 Pixel-Art Candidates (Flat 2D + 3D Front + 3D 3/4)",
        fill=TXT_MUTED,
        font=load_font(20),
    )

    # Prepare Column 0 (Original Reference), Column 1 (Owner R5.1), Column 2 (Rejected R5.2)
    ref_face_zoom = fit_panel(ref_im.crop((764, 176, 828, 240)), PW, PH, nearest=True)
    ref_head_front_ctx = fit_panel(ref_im.crop((752, 134, 876, 258)), PW, PH, nearest=True)
    ref_bust_3q = fit_panel(ref_im.crop((732, 128, 896, 304)), PW, PH, nearest=True)

    r51_face_zoom = fit_panel(owner_r51.crop((115, 82, 222, 188)), PW, PH, nearest=True)
    r51_head_zoom = fit_panel(owner_r51.crop((95, 68, 275, 248)), PW, PH, nearest=True)
    r51_bust = fit_panel(owner_r51.crop((70, 58, 315, 315)), PW, PH, nearest=False)

    r52_face_flat = fit_panel(r52_atlas.crop((0, 0, 32, 32)), PW, PH, nearest=True)
    r52_front_p = os.path.join(R52_REND_DIR, "textured", "human_male_cand_b_4view_front.png")
    r52_3q_p = os.path.join(R52_REND_DIR, "textured", "human_male_cand_b_4view_three_quarter.png")
    r52_front_head = crop_zoom_render(r52_front_p, (0.22, 0.03, 0.78, 0.45), PW, PH, nearest=False)
    r52_3q_head = crop_zoom_render(r52_3q_p, (0.20, 0.03, 0.80, 0.46), PW, PH, nearest=False)

    col_specs = [
        ("1. AUTHORITATIVE REF", "Human-Male.webp (8x Native)", BORDER_GOLD, ("TARGET", TXT_GOLD), [ref_face_zoom, ref_head_front_ctx, ref_bust_3q]),
        ("2. OWNER R5.1 (REJECTED)", "045841.png: Bald sides & gap", BORDER_RED, ("REJECTED", TXT_RED), [r51_face_zoom, r51_head_zoom, r51_bust]),
        ("3. R5.2 PILOT (REJECTED)", "Startled brow gap & eye dot", BORDER_RED, ("REJECTED", TXT_RED), [r52_face_flat, r52_front_head, r52_3q_head]),
    ]

    cand_meta = [
        ("cand_1", "4. R5.3 CAND 1 (16x16)", "16x16 Authentic Voxel-Knight", BORDER_GREEN, ("RECOMMENDED", TXT_GREEN)),
        ("cand_2", "5. R5.3 CAND 2 (24x24)", "24x24 High-Craft Coherent RPG", BORDER_GOLD, ("CANDIDATE 2", TXT_GOLD)),
        ("cand_3", "6. R5.3 CAND 3 (16x16+3D)", "16x16 + 3D Micro-Brow Relief", BORDER_GOLD, ("CANDIDATE 3", TXT_GOLD)),
    ]
    for cid, title, sub, bcol, badge in cand_meta:
        flat_im = fit_panel(Image.open(os.path.join(TEX_DIR, f"human_male_r53_face_flat_{cid}.png")), PW, PH, nearest=True)
        fzoom_im = crop_zoom_render(os.path.join(S1_DIR, f"{cid}_textured_face_zoom.png"), (0.08, 0.08, 0.92, 0.92), PW, PH)
        h3q_im = crop_zoom_render(os.path.join(S1_DIR, f"{cid}_textured_three_quarter.png"), (0.06, 0.05, 0.94, 0.93), PW, PH)
        col_specs.append((title, sub, bcol, badge, [flat_im, fzoom_im, h3q_im]))

    row_Subtitles = [
        "Row A — Flat 2D Pixel Grid / Zoomed Face",
        "Row B — 3D Front Face & Hairline Framing",
        "Row C — 3D 3/4 Hero Bust & Ear/Collar Context",
    ]

    for c_idx, (ctitle, csub, bcol, badge, panels) in enumerate(col_specs):
        cx = MX + c_idx * (PW + GAP)
        for r_idx, panel in enumerate(panels):
            cy = HEADER_TOP + r_idx * (ROW_H + GAP)
            sub_txt = csub if r_idx == 0 else row_Subtitles[r_idx]
            draw_panel_box(canvas, draw, cx, cy, PW, PH, panel, ctitle if r_idx == 0 else f"{ctitle} — {['Flat','Front','3/4'][r_idx]}", sub_txt, bcol, badge if r_idx == 0 else None)

    out_path = os.path.join(OUT_DIR, "R5_3_HUMAN_MALE_FACE_COMPARISON.png")
    os.makedirs(OUT_DIR, exist_ok=True)
    canvas.save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# 2. R5_3_HUMAN_MALE_HAIR_COMPARISON.png
# ---------------------------------------------------------------------------

def build_hair_comparison_sheet() -> str:
    ref_im = Image.open(REF_WEBP).convert("RGB")
    owner_r51 = Image.open(OWNER_R51_PNG).convert("RGB")

    PW, PH = 640, 640
    GAP = 28
    MX, MY = 44, 36
    COLS = 4
    HEADER_TOP = 118
    ROW_H = PH + 68

    W = MX * 2 + COLS * PW + (COLS - 1) * GAP
    H = HEADER_TOP + 3 * ROW_H + 2 * GAP + 56

    canvas = Image.new("RGB", (W, H), BG_MAIN)
    draw = ImageDraw.Draw(canvas)

    draw.text((MX, MY), "R5.3 STAGE 1 — SCULPTED 3D HAIRSTYLE & EAR RECONSTRUCTION (CLAY + TEXTURED)", fill=TXT_GOLD, font=load_font(34, bold=True))
    draw.text(
        (MX, MY + 46),
        "24 Intentional Voxel Hair Clusters (4 Shingled Swept Crown Ridges + Stepped Asymmetric Bangs + 3D Sideburns + Inverted-U Shaded 3D Ear + Tapered Nape — 0% Bald Skin!)",
        fill=TXT_MUTED,
        font=load_font(20),
    )

    # Row 0: Reference vs Failed R5.1 & R5.2
    ref_hair_6x = fit_panel(ref_im.crop((754, 132, 880, 258)), PW, PH, nearest=True)
    r51_hair = fit_panel(owner_r51.crop((95, 65, 275, 245)), PW, PH, nearest=True)
    r52_clay = fit_panel(Image.open(os.path.join(R52_REND_DIR, "clay", "human_male_cand_b_hair_clay_4view_three_quarter.png")), PW, PH)
    r52_side = crop_zoom_render(os.path.join(R52_REND_DIR, "textured", "human_male_cand_b_4view_side.png"), (0.18, 0.02, 0.82, 0.50), PW, PH)

    row0 = [
        ("REF: Human-Male.webp Hair", "4 shingled crown ridges + ear pocket", BORDER_GOLD, ("TARGET", TXT_GOLD), ref_hair_6x),
        ("OWNER R5.1 (045841.png)", "Flat cap + bald flesh head side + stripes", BORDER_RED, ("REJECTED", TXT_RED), r51_hair),
        ("R5.2 CLAY HAIR (REJECTED)", "Coarse boxy slabs, weak lock steps", BORDER_RED, ("REJECTED", TXT_RED), r52_clay),
        ("R5.2 SIDE HAIR (REJECTED)", "Flat blocky side profile", BORDER_RED, ("REJECTED", TXT_RED), r52_side),
    ]
    for c_idx, (t, s, bc, bg, p) in enumerate(row0):
        draw_panel_box(canvas, draw, MX + c_idx * (PW + GAP), HEADER_TOP, PW, PH, p, t, s, bc, bg)

    # Row 1: R5.3 Pure Sculptural Clay (Front, 3/4, Side, Back)
    views = [
        ("front", "Front Silhouette & Asymmetric Bangs"),
        ("three_quarter", "3/4 Shingled Crown Ridges & Temple Stairs"),
        ("side", "Side Profile: 3D Sideburn + 3D Ear + Nape"),
        ("back", "Back Occipital Volume & Tapered Nape"),
    ]
    for c_idx, (vk, vsub) in enumerate(views):
        cp = crop_zoom_render(os.path.join(S1_DIR, f"cand_1_clay_{vk}.png"), (0.06, 0.06, 0.94, 0.94), PW, PH)
        draw_panel_box(
            canvas, draw,
            MX + c_idx * (PW + GAP),
            HEADER_TOP + (ROW_H + GAP),
            PW, PH, cp,
            f"R5.3 CLAY GEOMETRY — {vk.upper().replace('_', ' ')}",
            vsub, BORDER_GREEN, ("24 CLUSTERS", TXT_GREEN) if c_idx == 0 else None,
        )

    # Row 2: R5.3 Hand-Shaded 5-Tone Espresso-Chestnut Textured Hair (Front, 3/4, Side, Back)
    for c_idx, (vk, vsub) in enumerate(views):
        tp = crop_zoom_render(os.path.join(S1_DIR, f"cand_1_textured_{vk}.png"), (0.06, 0.05, 0.94, 0.93), PW, PH)
        draw_panel_box(
            canvas, draw,
            MX + c_idx * (PW + GAP),
            HEADER_TOP + 2 * (ROW_H + GAP),
            PW, PH, tp,
            f"R5.3 TEXTURED HAIR — {vk.upper().replace('_', ' ')}",
            f"5-tone espresso-chestnut locks ({vsub.split(':')[0]})",
            BORDER_GREEN, ("0% BALD SKIN", TXT_GREEN) if c_idx == 1 else None,
        )

    out_path = os.path.join(OUT_DIR, "R5_3_HUMAN_MALE_HAIR_COMPARISON.png")
    canvas.save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# 3. R5_3_HUMAN_MALE_HEAD_CANDIDATES.png
# ---------------------------------------------------------------------------

def build_head_candidates_sheet() -> str:
    ref_im = Image.open(REF_WEBP).convert("RGB")

    PW, PH = 470, 470
    GAP = 24
    MX, MY = 40, 34
    COLS = 6
    HEADER_TOP = 116
    ROW_H = PH + 68
    FOOTER_H = 148

    W = MX * 2 + COLS * PW + (COLS - 1) * GAP
    H = HEADER_TOP + 4 * ROW_H + 3 * GAP + FOOTER_H

    canvas = Image.new("RGB", (W, H), BG_MAIN)
    draw = ImageDraw.Draw(canvas)

    draw.text((MX, MY), "R5.3 STAGE 1 — OWNER PRE-APPROVAL HEAD & FACE CANDIDATES MATRIX (human_male_r53)", fill=TXT_GOLD, font=load_font(33, bold=True))
    draw.text(
        (MX, MY + 45),
        "Comparing Authoritative Reference vs 3 Deliberate R5.3 Candidates across Flat Pixel Art, Front, 3/4, Side, Full-Body Context & Gameplay-Distance Scale",
        fill=TXT_MUTED,
        font=load_font(19),
    )

    # Top Row: Authoritative Reference Benchmarks
    ref_panels = [
        ("REF FACE (8x)", "Native 8-col proportions", fit_panel(ref_im.crop((764, 176, 828, 240)), PW, PH, nearest=True)),
        ("REF HEAD 3/4 (6x)", "Brows touch eyes (0 gap)", fit_panel(ref_im.crop((752, 134, 878, 256)), PW, PH, nearest=True)),
        ("REF HAIR & EAR (6x)", "Shingled crown & ear arch", fit_panel(ref_im.crop((758, 134, 876, 236)), PW, PH, nearest=True)),
        ("REF BUST & COLLAR", "Open V-neck + steel/gold", fit_panel(ref_im.crop((728, 128, 898, 318)), PW, PH, nearest=True)),
        ("REF FULL SILHOUETTE", "Royal knight stance", fit_panel(ref_im.crop((680, 124, 905, 456)), PW, PH, nearest=True)),
        ("REF UI VIEWPORT SCALE", "Actual Race Selection UI size", fit_panel(ref_im.crop((640, 70, 965, 620)), PW, PH, nearest=False)),
    ]
    for c_idx, (t, s, p) in enumerate(ref_panels):
        draw_panel_box(canvas, draw, MX + c_idx * (PW + GAP), HEADER_TOP, PW, PH, p, t, s, BORDER_GOLD, ("REFERENCE", TXT_GOLD) if c_idx == 0 else None)

    cand_rows = [
        (
            "cand_1",
            "CAND 1 (16x16 VOXEL-KNIGHT)",
            "1:1 native 16x16 grid: 0-gap brows, 4x2 eyes, single 4x2 bar",
            BORDER_GREEN,
            ("PRIMARY REC", TXT_GREEN),
        ),
        (
            "cand_2",
            "CAND 2 (24x24 HIGH-CRAFT RPG)",
            "Coherent 24x24 clusters: 6x3 eyes, subtle nose + 6x2 mouth",
            BORDER_GOLD,
            ("OPTION 2", TXT_GOLD),
        ),
        (
            "cand_3",
            "CAND 3 (16x16 + 3D MICRO-RELIEF)",
            "16x16 athletic 4x2 eyes + physical 3D micro-brows & fringe",
            BORDER_GOLD,
            ("OPTION 3", TXT_GOLD),
        ),
    ]

    for r_offset, (cid, rtitle, rsub, bcol, badge) in enumerate(cand_rows, start=1):
        ry = HEADER_TOP + r_offset * (ROW_H + GAP)
        p_flat = fit_panel(Image.open(os.path.join(TEX_DIR, f"human_male_r53_face_flat_{cid}.png")), PW, PH, nearest=True)
        p_front = crop_zoom_render(os.path.join(S1_DIR, f"{cid}_textured_front.png"), (0.07, 0.05, 0.93, 0.93), PW, PH)
        p_3q = crop_zoom_render(os.path.join(S1_DIR, f"{cid}_textured_three_quarter.png"), (0.06, 0.05, 0.94, 0.93), PW, PH)
        p_side = crop_zoom_render(os.path.join(S1_DIR, f"{cid}_textured_side.png"), (0.07, 0.05, 0.93, 0.93), PW, PH)
        p_full = fit_panel(Image.open(os.path.join(S1_DIR, f"{cid}_full_3q_preview.png")), PW, PH)

        # Gameplay scale multi-distance card (0.55x + 0.28x side-by-side inside PW x PH)
        full_src = Image.open(os.path.join(S1_DIR, f"{cid}_full_3q_preview.png")).convert("RGB")
        gp_card = Image.new("RGB", (PW, PH), BG_PANEL)
        gdraw = ImageDraw.Draw(gp_card)
        med = fit_panel(full_src, int(PW * 0.54), int(PH * 0.72))
        far = fit_panel(full_src, int(PW * 0.28), int(PH * 0.38))
        gp_card.paste(med, (14, (PH - med.height) // 2))
        gp_card.paste(far, (PW - far.width - 24, (PH - far.height) // 2))
        gdraw.text((20, 14), "Mid (1x GUI) vs Gameplay (3-6m)", fill=TXT_MUTED, font=load_font(16, bold=True))

        cols = [
            (f"{rtitle}", rsub, p_flat, badge),
            (f"{cid.upper()} — FRONT", "Asymmetric fringe & brow/eye lock", p_front, None),
            (f"{cid.upper()} — 3/4 HERO", "Matches Human-Male.webp 3/4 view", p_3q, None),
            (f"{cid.upper()} — SIDE", "3D sideburn + shaded 3D ear + nape", p_side, None),
            (f"{cid.upper()} — FULL 3/4", "Head-to-body proportion & palette", p_full, None),
            (f"{cid.upper()} — READABILITY", "Crisp silhouette & gaze at distance", gp_card, None),
        ]
        for c_idx, (ct, cs, cp, cbadge) in enumerate(cols):
            draw_panel_box(canvas, draw, MX + c_idx * (PW + GAP), ry, PW, PH, cp, ct, cs, bcol, cbadge)

    # Internal Recommendation Banner
    fy = HEADER_TOP + 4 * ROW_H + 3 * GAP + 16
    draw.rounded_rectangle([MX, fy, W - MX, H - 24], radius=12, fill=BG_CARD, outline=BORDER_GREEN, width=3)
    draw.text(
        (MX + 22, fy + 14),
        "INTERNAL ART DIRECTION RECOMMENDATION FOR OWNER SELECTION:  CANDIDATE 1 (`cand_1` — 16x16 Authentic Voxel-Knight)",
        fill=TXT_GREEN,
        font=load_font(22, bold=True),
    )
    draw.text(
        (MX + 22, fy + 48),
        "• Why `cand_1` leads: Matches Human-Male.webp's native 8-column voxel face proportions 1:1 (thick dark-espresso brows touching eyes with 0 blank skin gap, crisp outer warm-ivory sclera + inner",
        fill=TXT_WHITE,
        font=load_font(18),
    )
    draw.text(
        (MX + 22, fy + 76),
        "  chestnut-espresso iris without floating anime dots, and the exact single 2-col warm terracotta mouth/nose-shadow bar), reading cleanest at both close-up GUI zoom and 4-8 block Minecraft distance.",
        fill=TXT_WHITE,
        font=load_font(18),
    )
    draw.text(
        (MX + 22, fy + 104),
        "• Owner Alternatives Preserved: `cand_2` (24x24 coherent RPG clusters with separate subtle nose shadow) & `cand_3` (16x16 + physical 3D micro-voxel brow/fringe relief). Status: AWAITING OWNER ART APPROVAL.",
        fill=TXT_GOLD,
        font=load_font(17, bold=True),
    )

    out_path = os.path.join(OUT_DIR, "R5_3_HUMAN_MALE_HEAD_CANDIDATES.png")
    canvas.save(out_path)
    return out_path


def main() -> None:
    p1 = build_face_comparison_sheet()
    p2 = build_hair_comparison_sheet()
    p3 = build_head_candidates_sheet()
    for p in (p1, p2, p3):
        im = Image.open(p)
        print(f"Saved {p} -> {im.size}")


if __name__ == "__main__":
    main()
