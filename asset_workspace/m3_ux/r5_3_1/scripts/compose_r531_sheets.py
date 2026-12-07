"""
Builds high-resolution R5.3.1 comparison sheets:
1. design_workspace/M3_UX_COMPLETION/R5_3_1_HUMAN_MALE_FACE_VARIANTS.png
2. design_workspace/M3_UX_COMPLETION/R5_3_1_REAL_CLIENT_FACE_COMPARISON.png (when MC shots exist)
"""
from __future__ import annotations

import pathlib
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R53_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_3"
R531_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_3_1"
OUT_DIR = ROOT / "design_workspace" / "M3_UX_COMPLETION"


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


def fit_box(im: Image.Image, tw: int, th: int, nearest: bool = False) -> Image.Image:
    im = im.convert("RGB")
    scale = min(tw / im.width, th / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    res = im.resize((nw, nh), Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS)
    bg = Image.new("RGB", (tw, th), (24, 28, 36))
    bg.paste(res, ((tw - nw) // 2, (th - nh) // 2))
    return bg


def crop_mc(path: pathlib.Path, frac: tuple[float, float, float, float]) -> Image.Image:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    return im.crop((int(w * frac[0]), int(h * frac[1]), int(w * frac[2]), int(h * frac[3])))


def draw_wrapped(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, font, fill, max_w: int) -> None:
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    y = xy[1]
    for ln in lines[:2]:
        draw.text((xy[0], y), ln, fill=fill, font=font)
        y += 18


def build_variants_sheet() -> pathlib.Path:
    orig_webp = Image.open(ROOT / "asset_workspace" / "m3_ux" / "originals" / "VREF-UI-MAIN" / "Human-Male.webp").convert("RGB")
    ref_face = orig_webp.crop((764, 176, 828, 242))
    ref_head_3q = orig_webp.crop((728, 134, 862, 268))
    ref_full = orig_webp.crop((642, 108, 948, 566))

    r53_flat = Image.open(R53_DIR / "textures" / "human_male_r53_face_flat_cand_1.png")
    r53_front = Image.open(R53_DIR / "renders" / "stage1_heads" / "cand_1_textured_front.png")
    r53_3q = Image.open(R53_DIR / "renders" / "stage1_heads" / "cand_1_textured_three_quarter.png")
    r53_side = Image.open(R53_DIR / "renders" / "stage1_heads" / "cand_1_textured_side.png")

    rows_data = [
        ("AUTHORITATIVE CONCEPT (Human-Male.webp)", "TARGET", (46, 125, 210),
         "Subtle horizontal 2x1 lower-face bar; slim espresso brows; crisp outer sclera + inner iris",
         ref_face, ref_head_3q, ref_head_3q, ref_full, True),
        ("R5.3 BASELINE (cand_1 — Before Polish)", "R5.3 BASE", (185, 92, 40),
         "Excessively prominent central vertical nose + dark 4x2 mouth block; thicker 2-row brow",
         r53_flat, r53_front, r53_3q, r53_side, True),
    ]
    labels = {
        "a": ("R531-A — Minimal Lower-Face Fix", "VARIANT A", (58, 132, 188),
              "16x16 cand_1 brows/eyes preserved; protruding nose removed; subtle 4x1 horizontal lower-face bar"),
        "b": ("R531-B — Ref Eye + Lower-Face Fix", "VARIANT B", (58, 132, 188),
              "Slimmer 2/24 brow + taller 3/24 sclera/iris eyes + subtle 6x2 horizontal lower-face bar"),
        "c": ("R531-C — Ref Composition + Shading", "VARIANT C", (38, 150, 92),
              "R531-B proportions + cohesive warm-tan nose-bridge, malar cheek & blended lower-face shading"),
    }
    for v in ("a", "b", "c"):
        title, badge, bcol, desc = labels[v]
        rows_data.append((
            title, badge, bcol, desc,
            Image.open(R531_DIR / "textures" / f"human_male_r531_{v}_face_flat.png"),
            Image.open(R531_DIR / "renders" / f"r531_{v}_front.png"),
            Image.open(R531_DIR / "renders" / f"r531_{v}_three_quarter.png"),
            Image.open(R531_DIR / "renders" / f"r531_{v}_side.png"),
            True,
        ))

    cols = 4
    pad = 22
    header_h = 104
    card_w, card_h = 620, 560
    img_w, img_h = card_w - 20, card_h - 86
    total_w = pad + cols * (card_w + pad)
    total_h = header_h + len(rows_data) * (card_h + pad) + pad

    canvas = Image.new("RGB", (total_w, total_h), (13, 16, 22))
    draw = ImageDraw.Draw(canvas)
    f_t = load_font(32, bold=True)
    f_s = load_font(18, bold=False)
    f_ct = load_font(19, bold=True)
    f_cs = load_font(14, bold=False)
    f_b = load_font(13, bold=True)

    draw.text((pad, 20), "ASHEN REALMS (R5.3.1) — TARGETED HUMAN MALE FACIAL POLISH VARIANTS", fill=(244, 247, 252), font=f_t)
    draw.text((pad, 62), "Identical R5.3 Geometry, 24 Hair Clusters, Costume, Lighting & Camera — Comparing Flat Face, Front, Elevated 3/4, and Side", fill=(178, 190, 210), font=f_s)

    col_names = ["1. Flat UV Face (Nearest)", "2. Blender Front Close-Up", "3. Blender Elevated 3/4", "4. Blender Side / Context"]
    for r_idx, (r_title, badge, bcol, r_desc, im0, im1, im2, im3, near0) in enumerate(rows_data):
        ry = header_h + r_idx * (card_h + pad)
        for c_idx, (im, cname) in enumerate(zip((im0, im1, im2, im3), col_names)):
            cx = pad + c_idx * (card_w + pad)
            draw.rounded_rectangle((cx, ry, cx + card_w, ry + card_h), radius=10, fill=(21, 25, 33), outline=(48, 56, 72), width=2)
            head_txt = r_title if c_idx == 0 else f"{r_title.split('—')[0].strip()} — {cname.split('.', 1)[1].strip()}"
            draw.text((cx + 12, ry + 10), head_txt[:46], fill=(240, 244, 250), font=f_ct)
            bw = int(draw.textlength(badge, font=f_b)) + 16
            draw.rounded_rectangle((cx + card_w - bw - 10, ry + 10, cx + card_w - 10, ry + 32), radius=5, fill=bcol)
            draw.text((cx + card_w - bw - 2, ry + 13), badge, fill=(255, 255, 255), font=f_b)
            draw_wrapped(draw, (cx + 12, ry + 38), r_desc if c_idx == 0 else cname, f_cs, (165, 178, 198), card_w - 24)
            fitted = fit_box(im, img_w, img_h, nearest=(near0 and c_idx == 0))
            canvas.paste(fitted, (cx + 10, ry + 76))

    out_p = OUT_DIR / "R5_3_1_HUMAN_MALE_FACE_VARIANTS.png"
    canvas.save(out_p, "PNG", optimize=True)
    print(f"SAVED {out_p} ({canvas.size[0]}x{canvas.size[1]}, {out_p.stat().st_size} bytes)")
    return out_p


def build_real_client_sheet() -> pathlib.Path:
    shots = R531_DIR / "client_qa" / "screenshots"
    orig_webp = Image.open(ROOT / "asset_workspace" / "m3_ux" / "originals" / "VREF-UI-MAIN" / "Human-Male.webp").convert("RGB")
    ref_3q = orig_webp.crop((642, 108, 948, 566))
    ref_face = orig_webp.crop((740, 150, 845, 260))

    r53_face = crop_mc(R53_DIR / "client_qa" / "screenshots" / "human_male_r53_front_face_zoom.png", (0.28, 0.14, 0.72, 0.78))
    r53_3q = crop_mc(R53_DIR / "client_qa" / "screenshots" / "human_male_r53_three_quarter.png", (0.31, 0.14, 0.69, 0.90))

    variants = [
        ("R531-A (Minimal Lower-Face)", "VARIANT A", (58, 132, 188), "r531_a"),
        ("R531-B (Ref Eye + Lower-Face)", "VARIANT B", (58, 132, 188), "r531_b"),
        ("R531-C (Ref Composition + Shading)", "VARIANT C", (38, 150, 92), "r531_c"),
    ]

    cols = 5
    rows = 4  # Row 0: Ref + R5.3 baseline; Rows 1..3: R531-A, R531-B, R531-C across 5 MC angles
    pad = 20
    header_h = 104
    card_w, card_h = 560, 620
    img_w, img_h = card_w - 20, card_h - 84
    total_w = pad + cols * (card_w + pad)
    total_h = header_h + rows * (card_h + pad) + pad

    canvas = Image.new("RGB", (total_w, total_h), (13, 16, 22))
    draw = ImageDraw.Draw(canvas)
    f_t = load_font(32, bold=True)
    f_s = load_font(18, bold=False)
    f_ct = load_font(18, bold=True)
    f_cs = load_font(14, bold=False)
    f_b = load_font(13, bold=True)

    draw.text((pad, 20), "ASHEN REALMS (R5.3.1) — REAL MINECRAFT 1.21.4 FACIAL POLISH COMPARISON", fill=(244, 247, 252), font=f_t)
    draw.text((pad, 62), "Identical Paper 1.21.4 + BetterModel 2.2.0 Camera, Daylight & Costume — Human-Male.webp vs R5.3 Baseline vs R531-A / R531-B / R531-C", fill=(178, 190, 210), font=f_s)

    # Row 0: Reference & R5.3 Baseline
    row0 = [
        ("Ref: Human-Male.webp (3/4)", "REF 3/4", (46, 125, 210), "Authoritative concept silhouette & face", fit_box(ref_3q, img_w, img_h)),
        ("Ref: Human-Male.webp (Face Zoom)", "REF FACE", (46, 125, 210), "Slim espresso brow, crisp eye, subtle horizontal lower bar", fit_box(ref_face, img_w, img_h, nearest=True)),
        ("R5.3 Baseline — Front Face Zoom", "R5.3 BASE", (185, 92, 40), "Prior cand_1 in MC 1.21.4: prominent nose/mouth block", fit_box(r53_face, img_w, img_h)),
        ("R5.3 Baseline — Elevated 3/4", "R5.3 BASE", (185, 92, 40), "Prior cand_1 in MC 1.21.4 3/4 view", fit_box(r53_3q, img_w, img_h)),
        ("R5.3.1 Pilot Scope & Preservation", "PRESERVED", (72, 86, 108), "Same 59 cuboids, 24 hair clusters, costume, rig & 12 anims", fit_box(crop_mc(R53_DIR / "client_qa" / "screenshots" / "human_male_r53_back.png", (0.29, 0.08, 0.71, 0.94)), img_w, img_h)),
    ]
    for ci, (ct, badge, bcol, desc, pim) in enumerate(row0):
        cx = pad + ci * (card_w + pad)
        ry = header_h
        draw.rounded_rectangle((cx, ry, cx + card_w, ry + card_h), radius=10, fill=(21, 25, 33), outline=(48, 56, 72), width=2)
        draw.text((cx + 12, ry + 10), ct, fill=(240, 244, 250), font=f_ct)
        bw = int(draw.textlength(badge, font=f_b)) + 16
        draw.rounded_rectangle((cx + card_w - bw - 10, ry + 10, cx + card_w - 10, ry + 32), radius=5, fill=bcol)
        draw.text((cx + card_w - bw - 2, ry + 13), badge, fill=(255, 255, 255), font=f_b)
        draw_wrapped(draw, (cx + 12, ry + 36), desc, f_cs, (165, 178, 198), card_w - 24)
        canvas.paste(pim, (cx + 10, ry + 74))

    angles = [
        ("front_face_zoom", "Front Face Close-Up", (0.28, 0.14, 0.72, 0.78)),
        ("three_quarter", "Elevated 3/4 (Ref Match)", (0.31, 0.14, 0.69, 0.90)),
        ("side", "Side Profile", (0.30, 0.10, 0.70, 0.92)),
        ("front_full", "Full-Body Front", (0.30, 0.10, 0.70, 0.92)),
        ("gameplay_distance", "Gameplay Distance", (0.36, 0.22, 0.64, 0.80)),
    ]
    for ri, (vtitle, badge, bcol, prefix) in enumerate(variants, start=1):
        ry = header_h + ri * (card_h + pad)
        for ci, (ang_key, ang_lbl, crop_f) in enumerate(angles):
            cx = pad + ci * (card_w + pad)
            draw.rounded_rectangle((cx, ry, cx + card_w, ry + card_h), radius=10, fill=(21, 25, 33), outline=(48, 56, 72), width=2)
            draw.text((cx + 12, ry + 10), f"{prefix.upper()} — {ang_lbl}", fill=(240, 244, 250), font=f_ct)
            bw = int(draw.textlength(badge, font=f_b)) + 16
            draw.rounded_rectangle((cx + card_w - bw - 10, ry + 10, cx + card_w - 10, ry + 32), radius=5, fill=bcol)
            draw.text((cx + card_w - bw - 2, ry + 13), badge, fill=(255, 255, 255), font=f_b)
            draw_wrapped(draw, (cx + 12, ry + 36), vtitle, f_cs, (165, 178, 198), card_w - 24)
            p_shot = shots / f"{prefix}_{ang_key}.png"
            pim = fit_box(crop_mc(p_shot, crop_f), img_w, img_h, nearest=(ang_key == "gameplay_distance"))
            canvas.paste(pim, (cx + 10, ry + 74))

    out_p = OUT_DIR / "R5_3_1_REAL_CLIENT_FACE_COMPARISON.png"
    canvas.save(out_p, "PNG", optimize=True)
    print(f"SAVED {out_p} ({canvas.size[0]}x{canvas.size[1]}, {out_p.stat().st_size} bytes)")
    return out_p


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "variants"
    if mode == "variants":
        build_variants_sheet()
    elif mode == "real_client":
        build_real_client_sheet()
