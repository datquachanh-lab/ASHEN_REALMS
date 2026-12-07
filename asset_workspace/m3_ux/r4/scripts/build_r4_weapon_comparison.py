"""
Generate ASHEN REALMS M3-UX-S0 R2 vs R3 vs R4 comparison sheet for the 9 Pilot Weapons:
  asset_workspace/m3_ux/r4/renders/weapons/weapon_9_r2_r3_r4_comparison.png
"""

from __future__ import annotations

import os
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R4_DIR = os.path.dirname(SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R4_DIR)

WEAPONS = [
    ("human_vanguard_t1",               "Human Vanguard T1 (Royal Bastion)"),
    ("human_vanguard_t7",               "Human Vanguard T7 (Royal Bastion T7)"),
    ("seraphim_vanguard_broadsword_t1", "Seraphim Broadsword T1 (Dawn Aegis)"),
    ("seraphim_vanguard_broadsword_t7", "Seraphim Broadsword T7 (Dawn Aegis T7)"),
    ("dwarf_vanguard_t1",               "Dwarf Vanguard T1 (Runeforge Cleaver)"),
    ("drakari_arcanist_t1",             "Drakari Arcanist T1 (Pyreheart Focus)"),
    ("umbrakin_warden_t1",              "Umbrakin Warden T1 (Twilight Seal Mace)"),
    ("high_elf_ranger_t1",              "High Elf Ranger T1 (Sylvan Whisper Bow)"),
    ("human_vanguard_warhammer_t1",     "Human Vanguard Warhammer T1"),
]


def _load_thumb(path: str, size: tuple[int, int] = (256, 256)) -> Image.Image:
    if os.path.exists(path):
        im = Image.open(path).convert("RGBA")
        return im.resize(size, Image.Resampling.NEAREST)
    im = Image.new("RGBA", size, (36, 38, 46, 255))
    d = ImageDraw.Draw(im)
    d.text((16, size[1] // 2 - 8), "MISSING", fill=(220, 90, 90, 255))
    return im


def main() -> None:
    cell_w, cell_h = 256, 256
    label_w = 340
    pad = 12
    header_h = 68
    row_h = cell_h + pad
    cols = 4  # R2, R3, R4 3/4, R4 128x128 Texture

    width = label_w + cols * (cell_w + pad) + pad
    height = header_h + len(WEAPONS) * row_h + pad

    sheet = Image.new("RGBA", (width, height), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font_title = ImageFont.truetype("arial.ttf", 22)
        font_hdr = ImageFont.truetype("arial.ttf", 16)
        font_lbl = ImageFont.truetype("arial.ttf", 14)
    except Exception:
        font_title = ImageFont.load_default()
        font_hdr = font_title
        font_lbl = font_title

    draw.text((16, 12), "ASHEN REALMS M3-UX-S0 - 9 Pilot Weapons: R2 vs R3 vs R4 Reform", fill=(235, 200, 110, 255), font=font_title)
    headers = ["R2 (Flat Swatch)", "R3 (Waffle/Barcode)", "R4 (Hero-Craft 3/4)", "R4 Texture (128x128)"]
    for ci, htxt in enumerate(headers):
        hx = label_w + ci * (cell_w + pad) + 12
        draw.text((hx, 44), htxt, fill=(200, 210, 225, 255), font=font_hdr)

    for ri, (wid, title) in enumerate(WEAPONS):
        ry = header_h + ri * row_h
        draw.rectangle([8, ry, width - 8, ry + cell_h], outline=(48, 52, 64, 255), width=1)
        draw.text((18, ry + cell_h // 2 - 14), title, fill=(230, 234, 242, 255), font=font_lbl)
        draw.text((18, ry + cell_h // 2 + 6), wid, fill=(140, 150, 168, 255), font=font_lbl)

        p_r2 = os.path.join(M3_UX_DIR, "renders", "weapons", wid, f"{wid}_three_quarter.png")
        p_r3 = os.path.join(M3_UX_DIR, "r3", "renders", "weapons", wid, f"{wid}_three_quarter.png")
        p_r4 = os.path.join(R4_DIR, "renders", "weapons", wid, f"{wid}_three_quarter.png")
        p_tx = os.path.join(R4_DIR, "textures", "weapons", f"{wid}_128.png")

        for ci, p in enumerate((p_r2, p_r3, p_r4, p_tx)):
            thumb = _load_thumb(p, (cell_w, cell_h))
            cx = label_w + ci * (cell_w + pad)
            sheet.alpha_composite(thumb, (cx, ry))

    out_path = os.path.join(R4_DIR, "renders", "weapons", "weapon_9_r2_r3_r4_comparison.png")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    sheet.save(out_path)
    print(f"Saved comparison sheet: {out_path} ({width}x{height})")


if __name__ == "__main__":
    main()
