"""Build character_14_reference_comparison_sheet.png (Original VREF-UI-MAIN vs R2 vs R3 vs R3.1)."""

import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
VREF_DIR = os.path.join(ROOT, "staging", "VREF-UI-MAIN")
R2_DIR = os.path.join(ROOT, "renders", "characters")
R3_DIR = os.path.join(ROOT, "r3", "renders", "characters")
R3_1_DIR = os.path.join(ROOT, "r3", "renders", "characters_r3_1")
OUT_PATH = os.path.join(R3_1_DIR, "character_14_reference_comparison_sheet.png")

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
    "R3 (64x64)",
    "R3.1 (128x128 High-Craft)",
]
for idx, htxt in enumerate(headers):
    x = LABEL_W + PAD + idx * (CELL_W + PAD) + 8
    draw.text((x, 14), htxt, fill=(245, 208, 120) if idx == 3 else (220, 225, 235), font=font_hdr)

for row, (cid, webp_name) in enumerate(CHARACTERS):
    y = HEADER_H + row * (CELL_H + PAD)
    draw.text((14, y + CELL_H // 2 - 10), cid, fill=(235, 238, 245), font=font_lbl)

    # Col 0: VREF-UI-MAIN cropped to the character showcase panel
    vref_img = Image.open(os.path.join(VREF_DIR, webp_name)).convert("RGB")
    vw, vh = vref_img.size
    # Character showcase sits in roughly x=[0.425..0.695], y=[0.105..0.775]
    crop_box = (int(vw * 0.425), int(vh * 0.105), int(vw * 0.695), int(vh * 0.775))
    vref_crop = vref_img.crop(crop_box)
    vref_fit = vref_crop.resize((CELL_W, CELL_H), Image.Resampling.LANCZOS)
    sheet.paste(vref_fit, (LABEL_W + PAD, y))

    # Col 1: R2, Col 2: R3, Col 3: R3.1
    paths = [
        os.path.join(R2_DIR, cid, f"{cid}_three_quarter.png"),
        os.path.join(R3_DIR, cid, f"{cid}_three_quarter.png"),
        os.path.join(R3_1_DIR, cid, f"{cid}_three_quarter.png"),
    ]
    for col_idx, p in enumerate(paths, start=1):
        x = LABEL_W + PAD + col_idx * (CELL_W + PAD)
        if os.path.exists(p):
            im = Image.open(p).convert("RGB").resize((CELL_W, CELL_H), Image.Resampling.LANCZOS)
            sheet.paste(im, (x, y))
        else:
            draw.rectangle([x, y, x + CELL_W, y + CELL_H], fill=(60, 20, 20))
            draw.text((x + 20, y + 120), "MISSING", fill=(255, 100, 100), font=font_lbl)

sheet.save(OUT_PATH, optimize=True)
print(f"Saved {OUT_PATH} ({W}x{H})")
