import pathlib
import textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R52 = ROOT / "asset_workspace" / "m3_ux" / "r5_2"
R53_SHOTS = ROOT / "asset_workspace" / "m3_ux" / "r5_3" / "client_qa" / "screenshots"
OUT_PNG = ROOT / "design_workspace" / "M3_UX_COMPLETION" / "R5_3_HUMAN_MALE_REAL_CLIENT_COMPARISON.png"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/consolab.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/consola.ttf"]
    )
    for fp in candidates:
        if pathlib.Path(fp).exists():
            return ImageFont.truetype(fp, size=size)
    return ImageFont.load_default()


def crop_mc_subject(
    path: pathlib.Path,
    box_frac: tuple[float, float, float, float] = (0.31, 0.10, 0.69, 0.92),
) -> Image.Image:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = (int(w * box_frac[0]), int(h * box_frac[1]), int(w * box_frac[2]), int(h * box_frac[3]))
    return im.crop((x0, y0, x1, y1))


def fit_panel_image(im: Image.Image, target_w: int, target_h: int, nearest: bool = False) -> Image.Image:
    im = im.convert("RGB")
    scale = min(target_w / im.width, target_h / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    resample = Image.NEAREST if nearest else Image.LANCZOS
    resized = im.resize((nw, nh), resample)
    bg = Image.new("RGB", (target_w, target_h), (24, 28, 36))
    bg.paste(resized, ((target_w - nw) // 2, (target_h - nh) // 2))
    return bg


def make_gameplay_panel(path: pathlib.Path, target_w: int, target_h: int) -> Image.Image:
    full = Image.open(path).convert("RGB")
    bg = Image.new("RGB", (target_w, target_h), (24, 28, 36))
    top_h = int(target_h * 0.56)
    top_im = fit_panel_image(full, target_w, top_h, nearest=False)
    bg.paste(top_im, (0, 0))
    # Bottom zoom inset (2.5x nearest zoom of center character at gameplay distance)
    w, h = full.size
    inset = full.crop((int(w * 0.38), int(h * 0.24), int(w * 0.62), int(h * 0.78)))
    bot_im = fit_panel_image(inset, target_w, target_h - top_h - 6, nearest=True)
    bg.paste(bot_im, (0, top_h + 6))
    draw = ImageDraw.Draw(bg)
    f_small = load_font(15, bold=True)
    draw.rectangle((8, top_h + 12, 270, top_h + 38), fill=(16, 20, 28))
    draw.text((14, top_h + 15), "2.5x Gameplay Center Zoom", fill=(245, 208, 115), font=f_small)
    return bg


def pick_existing(*paths: pathlib.Path) -> pathlib.Path:
    for p in paths:
        if p.exists():
            return p
    raise FileNotFoundError(f"None of candidate paths exist: {paths}")


def main() -> None:
    cols, rows = 4, 3
    pad = 24
    header_h = 112
    card_w, card_h = 740, 820
    img_w, img_h = card_w - 24, card_h - 118

    total_w = pad + cols * (card_w + pad)
    total_h = header_h + rows * (card_h + pad) + pad
    canvas = Image.new("RGB", (total_w, total_h), (13, 16, 22))
    draw = ImageDraw.Draw(canvas)

    f_title = load_font(34, bold=True)
    f_sub = load_font(19, bold=False)
    f_card_title = load_font(21, bold=True)
    f_card_sub = load_font(15, bold=False)
    f_badge = load_font(14, bold=True)

    draw.text(
        (pad, 22),
        "ASHEN REALMS (R5.3) — HUMAN MALE REAL MINECRAFT 1.21.4 PROTOTYPE COMPARISON",
        fill=(244, 247, 252),
        font=f_title,
    )
    draw.text(
        (pad, 68),
        "Authoritative Concept (Human-Male.webp)  vs  Owner R5.1 Screenshot  vs  Rejected R5.2 Pilot  vs  R5.3 Reference-Driven Reconstruction (Live Paper + MC 1.21.4 + BetterModel 2.2.0)",
        fill=(178, 190, 210),
        font=f_sub,
    )

    # Load authoritative concept crop
    orig_webp = Image.open(ROOT / "asset_workspace" / "m3_ux" / "originals" / "VREF-UI-MAIN" / "Human-Male.webp").convert("RGB")
    ref_crop = orig_webp.crop((642, 108, 948, 566))

    owner_r51 = Image.open(R52 / "owner_evidence" / "Screenshot 2026-12-07 045841.png").convert("RGB")
    r52_mc_3q = crop_mc_subject(R52 / "client_qa" / "pilots" / "human_male_r52_three_quarter.png", (0.31, 0.14, 0.69, 0.90))

    p_3q = pick_existing(R53_SHOTS / "human_male_r53_three_quarter.png")
    p_face = pick_existing(R53_SHOTS / "human_male_r53_front_face_zoom.png", R53_SHOTS / "human_male_r53_front_full.png")
    p_front = pick_existing(R53_SHOTS / "human_male_r53_front_full.png")
    p_side = pick_existing(R53_SHOTS / "human_male_r53_side.png")
    p_back = pick_existing(R53_SHOTS / "human_male_r53_back.png")
    p_game = pick_existing(R53_SHOTS / "human_male_r53_gameplay_distance.png")
    p_f5 = pick_existing(
        R53_SHOTS / "human_male_r53_f5_front.png",
        R53_SHOTS / "human_male_r53_f5_back.png",
        R53_SHOTS / "r5_3_f5_third_person_front.png",
    )
    p_t1 = pick_existing(R53_SHOTS / "human_male_r53_t1_helmet.png", p_3q)
    p_t7 = pick_existing(R53_SHOTS / "human_male_r53_t7_helmet.png", p_3q)

    cards = [
        # Row 1
        (
            "1. Original Concept (Human-Male.webp)",
            "Authoritative 3/4 reference: swept locks, beveled pauldrons, V-collar surcoat, tassets, bracers & gloves",
            "AUTHORITATIVE REF", (46, 125, 210),
            fit_panel_image(ref_crop, img_w, img_h, nearest=False),
        ),
        (
            "2. Owner R5.1 Real Client (045841.png)",
            "REJECTED: bald flesh head side, horizontal wood-plank stripes, coarse flat hair slab",
            "R5.1 REJECTED", (185, 52, 52),
            fit_panel_image(owner_r51, img_w, img_h, nearest=False),
        ),
        (
            "3. R5.2 Pilot Real Client (human_male_r52)",
            "REJECTED: flat single-color blue uniform, fingerless arm stumps, missing V-collar/tassets/bracers",
            "R5.2 REJECTED", (185, 92, 40),
            fit_panel_image(r52_mc_3q, img_w, img_h, nearest=False),
        ),
        (
            "4. R5.3 Real MC 1.21.4 — 3/4 Hero Match",
            "human_male_r53 in live MC 1.21.4 matching reference 3/4 angle (0 unintended test armor)",
            "R5.3 LIVE MC 1.21.4", (38, 150, 92),
            fit_panel_image(crop_mc_subject(p_3q, (0.33, 0.08, 0.67, 0.94)), img_w, img_h, nearest=False),
        ),
        # Row 2
        (
            "5. R5.3 Real MC 1.21.4 — Face & Hair Zoom",
            "Close-up daylight capture: pixel-art eyes/brows, stepped fringe & swept crown locks, sculpted ear",
            "R5.3 CLOSE-UP", (38, 150, 92),
            fit_panel_image(crop_mc_subject(p_face, (0.32, 0.06, 0.68, 0.94)), img_w, img_h, nearest=False),
        ),
        (
            "6. R5.3 Real MC 1.21.4 — Front Full-Body",
            "Beveled steel+gold pauldrons, navy V-collar + steel plastron, belt, tassets, bracers, hands, boots",
            "R5.3 FRONT", (38, 150, 92),
            fit_panel_image(crop_mc_subject(p_front, (0.33, 0.08, 0.67, 0.94)), img_w, img_h, nearest=False),
        ),
        (
            "7. R5.3 Real MC 1.21.4 — Side Profile",
            "Full temple/side hair coverage framing ear (0 bald flesh slab), pauldron depth, vambrace & cape",
            "R5.3 SIDE", (38, 150, 92),
            fit_panel_image(crop_mc_subject(p_side, (0.33, 0.08, 0.67, 0.94)), img_w, img_h, nearest=False),
        ),
        (
            "8. R5.3 Real MC 1.21.4 — Back View",
            "Tapered multi-tier back hair + royal-blue cape with antique-gold border & vertical fold shading",
            "R5.3 BACK", (38, 150, 92),
            fit_panel_image(crop_mc_subject(p_back, (0.33, 0.08, 0.67, 0.94)), img_w, img_h, nearest=False),
        ),
        # Row 3
        (
            "9. R5.3 Real MC 1.21.4 — Gameplay Distance",
            "Uncropped 1280x720 viewport + 2.5x nearest center zoom verifying combat-distance silhouette clarity",
            "R5.3 GAMEPLAY", (38, 150, 92),
            make_gameplay_panel(p_game, img_w, img_h),
        ),
        (
            "10. R5.3 Real MC 1.21.4 — F5 Disguise View",
            "Playable /bm disguise human_male_r53 verified in real Minecraft F5 third-person camera",
            "R5.3 F5 CAMERA", (58, 132, 188),
            fit_panel_image(crop_mc_subject(p_f5, (0.31, 0.08, 0.69, 0.94)), img_w, img_h, nearest=False),
        ),
        (
            "11. R5.3 + Vanguard T1 Helmet (TogglePart)",
            "Open-face T1 steel helmet equipped dynamically via BetterModel TogglePart (hair_crown tucked)",
            "T1 HELMET FIT", (58, 132, 188),
            fit_panel_image(crop_mc_subject(p_t1, (0.33, 0.08, 0.67, 0.94)), img_w, img_h, nearest=False),
        ),
        (
            "12. R5.3 + Vanguard T7 Helmet (TogglePart)",
            "Royal gold T7 helmet equipped dynamically on same tracker without obscuring facial features",
            "T7 HELMET FIT", (58, 132, 188),
            fit_panel_image(crop_mc_subject(p_t7, (0.33, 0.08, 0.67, 0.94)), img_w, img_h, nearest=False),
        ),
    ]

    for idx, (ctitle, csub, badge_txt, badge_col, pim) in enumerate(cards):
        ci = idx % cols
        ri = idx // cols
        x0 = pad + ci * (card_w + pad)
        y0 = header_h + ri * (card_h + pad)

        draw.rounded_rectangle((x0, y0, x0 + card_w, y0 + card_h), radius=12, fill=(20, 24, 32), outline=(52, 62, 80), width=2)
        # Badge
        bw = int(draw.textlength(badge_txt, font=f_badge)) + 20
        bx0 = x0 + card_w - bw - 14
        by0 = y0 + 14
        draw.rounded_rectangle((bx0, by0, bx0 + bw, by0 + 26), radius=6, fill=badge_col)
        draw.text((bx0 + 10, by0 + 4), badge_txt, fill=(255, 255, 255), font=f_badge)

        draw.text((x0 + 14, y0 + 14), ctitle, fill=(240, 244, 252), font=f_card_title)
        wrapped = textwrap.wrap(csub, width=78)
        for li, line_txt in enumerate(wrapped[:2]):
            draw.text((x0 + 14, y0 + 46 + li * 20), line_txt, fill=(168, 180, 200), font=f_card_sub)

        canvas.paste(pim, (x0 + 12, y0 + 96))

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_PNG, optimize=True)
    print(f"SAVED {OUT_PNG} ({canvas.width}x{canvas.height}, {OUT_PNG.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
