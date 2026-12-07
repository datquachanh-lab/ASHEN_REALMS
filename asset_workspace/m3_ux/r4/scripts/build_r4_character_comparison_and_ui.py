"""Build character_14_r4_reference_comparison.png (VREF-UI-MAIN vs R2 vs R3.1 vs R4)
and re-composite character_profile_umbrakin_female_r4.png using the R4 umbrakin_female render."""

import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
VREF_DIR = os.path.join(ROOT, "staging", "VREF-UI-MAIN")
R2_DIR = os.path.join(ROOT, "renders", "characters")
R3_1_DIR = os.path.join(ROOT, "r3", "renders", "characters_r3_1")
R4_DIR = os.path.join(ROOT, "r4", "renders", "characters")

OUT_SHEET = os.path.join(R4_DIR, "character_14_r4_reference_comparison.png")
UI_BASE = os.path.join(ROOT, "textures", "ui", "character_profile_umbrakin_female.png")
UI_OUT = os.path.join(ROOT, "r4", "textures", "ui", "character_profile_umbrakin_female_r4.png")

CHARACTERS = [
    ("human_male", "Human-Male.webp"),
    ("human_female", "Human-Female.webp"),
    ("high_elf_male", "High Elf-Male.webp"),
    ("high_elf_female", "High Elf-Female.webp"),
    ("dwarf_male", "Dwarf-Male.webp"),
    ("dwarf_female", "Dwarf-Female.webp"),
    ("drakari_male", "Drakari-Male.webp"),
    ("drakari_female", "Drakari-Female.webp"),
    ("beastfolk_male", "Beastfolk-Male.webp"),
    ("beastfolk_female", "Beastfolk-Female.webp"),
    ("umbrakin_male", "Umbrakin-Male.webp"),
    ("umbrakin_female", "Umbrakin-Female.webp"),
    ("seraphim_male", "Seraphim-Male.webp"),
    ("seraphim_female", "Seraphim-Female.webp"),
]


def build_comparison_sheet() -> None:
    CELL_W, CELL_H = 260, 260
    LABEL_W = 190
    HEADER_H = 52
    PAD = 8

    W = LABEL_W + 4 * CELL_W + 5 * PAD
    H = HEADER_H + len(CHARACTERS) * (CELL_H + PAD) + PAD

    sheet = Image.new("RGB", (W, H), (22, 24, 30))
    draw = ImageDraw.Draw(sheet)

    try:
        font_hdr = ImageFont.truetype("arial.ttf", 20)
        font_lbl = ImageFont.truetype("arial.ttf", 16)
    except Exception:
        font_hdr = ImageFont.load_default()
        font_lbl = ImageFont.load_default()

    headers = [
        "Original (VREF-UI-MAIN)",
        "R2 (64x64)",
        "R3.1 (128x128)",
        "R4 (128x128 Reform)",
    ]
    for idx, htxt in enumerate(headers):
        x = LABEL_W + PAD + idx * (CELL_W + PAD) + 8
        draw.text((x, 14), htxt, fill=(245, 208, 120) if idx == 3 else (220, 225, 235), font=font_hdr)

    for row, (cid, webp_name) in enumerate(CHARACTERS):
        y = HEADER_H + row * (CELL_H + PAD)
        draw.text((14, y + CELL_H // 2 - 10), cid, fill=(235, 238, 245), font=font_lbl)

        vref_img = Image.open(os.path.join(VREF_DIR, webp_name)).convert("RGB")
        vw, vh = vref_img.size
        crop_box = (int(vw * 0.425), int(vh * 0.105), int(vw * 0.695), int(vh * 0.775))
        vref_fit = vref_img.crop(crop_box).resize((CELL_W, CELL_H), Image.Resampling.LANCZOS)
        sheet.paste(vref_fit, (LABEL_W + PAD, y))

        paths = [
            os.path.join(R2_DIR, cid, f"{cid}_three_quarter.png"),
            os.path.join(R3_1_DIR, cid, f"{cid}_three_quarter.png"),
            os.path.join(R4_DIR, cid, f"{cid}_three_quarter.png"),
        ]
        for col_idx, p in enumerate(paths, start=1):
            x = LABEL_W + PAD + col_idx * (CELL_W + PAD)
            if os.path.exists(p):
                im = Image.open(p).convert("RGB").resize((CELL_W, CELL_H), Image.Resampling.LANCZOS)
                sheet.paste(im, (x, y))
            else:
                draw.rectangle([x, y, x + CELL_W, y + CELL_H], fill=(60, 20, 20))
                draw.text((x + 20, y + 120), "MISSING", fill=(255, 100, 100), font=font_lbl)

    os.makedirs(os.path.dirname(OUT_SHEET), exist_ok=True)
    sheet.save(OUT_SHEET, optimize=True)
    print(f"Saved {OUT_SHEET} ({W}x{H})")


def recomposite_umbrakin_female_ui() -> None:
    base = Image.open(UI_BASE).convert("RGBA")
    render_path = os.path.join(R4_DIR, "umbrakin_female", "umbrakin_female_transparent.png")
    char_im = Image.open(render_path).convert("RGBA")

    # Clean out old character inside inner portrait box (preserving gold frame & purple pedestal at y>=482)
    px = base.load()
    for y in range(165, 483):
        t = (y - 165) / max(1, (483 - 165))
        r = int(20 + t * 18)
        g = int(16 + t * 14)
        b = int(38 + t * 28)
        for x in range(225, 444):
            px[x, y] = (r, g, b, 255)

    # Crop transparent character tightly and fit nicely above the pedestal
    bbox = char_im.getbbox()
    if bbox:
        char_crop = char_im.crop(bbox)
    else:
        char_crop = char_im

    target_h = 310
    scale = target_h / char_crop.height
    target_w = int(round(char_crop.width * scale))
    char_resized = char_crop.resize((target_w, target_h), Image.Resampling.NEAREST)

    paste_x = 335 - target_w // 2
    paste_y = 486 - target_h
    base.alpha_composite(char_resized, (paste_x, paste_y))

    os.makedirs(os.path.dirname(UI_OUT), exist_ok=True)
    base.save(UI_OUT, "PNG")
    print(f"Saved {UI_OUT} ({base.size[0]}x{base.size[1]})")


if __name__ == "__main__":
    build_comparison_sheet()
    recomposite_umbrakin_female_ui()
