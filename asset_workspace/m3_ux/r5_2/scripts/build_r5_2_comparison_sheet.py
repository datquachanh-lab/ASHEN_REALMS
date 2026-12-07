import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R52 = ROOT / "asset_workspace" / "m3_ux" / "r5_2"
OUT = ROOT / "design_workspace" / "M3_UX_COMPLETION" / "R5_2_CHARACTER_PILOT_COMPARISON.png"

CELL_W, CELL_H = 220, 240
HDR_H = 36
LABEL_W = 140

cols = [
    "1. Concept",
    "2. Ref Face",
    "3. Ref Hair",
    "4. Owner R5.1",
    "5. R5.2 Face",
    "6. Hair Clay",
    "7. Blender",
    "8. MC Front",
    "9. MC 3/4",
    "10. MC Side",
    "11. MC Back",
    "12. Gameplay",
    "13. Helmets",
]

pilots = [
    ("human_male", "human_male_r52", "Screenshot 2026-12-07 045841.png"),
    ("human_female", "human_female_r52", "Screenshot 2026-12-07 045917.png"),
    ("dwarf_female", "dwarf_female_r52", "Screenshot 2026-12-07 050547.png"),
]


def fit_tile(im: Image.Image, w: int = CELL_W - 8, h: int = CELL_H - 8) -> Image.Image:
    im = im.convert("RGB")
    im.thumbnail((w, h), Image.BILINEAR)
    bg = Image.new("RGB", (w, h), (26, 30, 38))
    bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return bg


def crop_mc_center(path: pathlib.Path) -> Image.Image:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    return im.crop((int(w * 0.28), int(h * 0.16), int(w * 0.72), int(h * 0.88)))


def main():
    total_w = LABEL_W + len(cols) * CELL_W
    total_h = HDR_H + len(pilots) * CELL_H
    canvas = Image.new("RGB", (total_w, total_h), (18, 22, 28))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()

    for ci, cname in enumerate(cols):
        x = LABEL_W + ci * CELL_W + 6
        draw.text((x, 10), cname, fill=(230, 238, 248), font=font)

    for ri, (cid, r52_id, owner_fn) in enumerate(pilots):
        y0 = HDR_H + ri * CELL_H
        draw.text((10, y0 + CELL_H // 2 - 10), f"{cid}\n(R5.2 Pilot)", fill=(245, 200, 110), font=font)

        # Load source images
        concept = Image.open(R52 / "renders" / "comparison" / f"{cid}_concept_full.png")
        ref_face = Image.open(R52 / "renders" / "comparison" / f"{cid}_ref_face.png")
        ref_hair = Image.open(R52 / "renders" / "comparison" / f"{cid}_ref_hair.png")
        owner_mc = Image.open(R52 / "owner_evidence" / owner_fn)
        prop_face = Image.open(R52 / "candidates" / cid / f"{cid}_cand_b_face.png")
        clay = Image.open(R52 / "renders" / "clay" / f"{cid}_cand_b_hair_clay_4view_three_quarter.png")
        blender_3q = Image.open(R52 / "renders" / "textured" / f"{cid}_cand_b_4view_three_quarter.png")

        mc_front = crop_mc_center(R52 / "client_qa" / "pilots" / f"{r52_id}_front_full.png")
        mc_3q = crop_mc_center(R52 / "client_qa" / "pilots" / f"{r52_id}_three_quarter.png")
        side_p = R52 / "client_qa" / "pilots" / f"{r52_id}_side.png"
        mc_side = crop_mc_center(side_p) if side_p.exists() else Image.open(R52 / "renders" / "textured" / f"{cid}_cand_b_4view_side.png")
        mc_back = crop_mc_center(R52 / "client_qa" / "pilots" / f"{r52_id}_back.png")
        mc_game = Image.open(R52 / "client_qa" / "pilots" / "pilots3_gameplay_distance.png")

        # Helmet composite (T1 + T7 side-by-side)
        t1_im = crop_mc_center(R52 / "client_qa" / "helmets" / f"{r52_id}_t1_helmet.png")
        t7_im = Image.open(R52 / "client_qa" / "helmets" / "pilots3_t7_helmet.png")
        helm_comb = Image.new("RGB", (CELL_W - 8, CELL_H - 8), (26, 30, 38))
        helm_comb.paste(fit_tile(t1_im, (CELL_W - 12) // 2, CELL_H - 12), (2, 2))
        helm_comb.paste(fit_tile(t7_im, (CELL_W - 12) // 2, CELL_H - 12), ((CELL_W - 8) // 2 + 2, 2))

        row_imgs = [
            fit_tile(concept),
            fit_tile(ref_face),
            fit_tile(ref_hair),
            fit_tile(owner_mc),
            fit_tile(prop_face),
            fit_tile(clay),
            fit_tile(blender_3q),
            fit_tile(mc_front),
            fit_tile(mc_3q),
            fit_tile(mc_side),
            fit_tile(mc_back),
            fit_tile(mc_game),
            helm_comb,
        ]
        for ci, tile in enumerate(row_imgs):
            canvas.paste(tile, (LABEL_W + ci * CELL_W + 4, y0 + 4))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT)
    print(f"Saved {OUT} ({canvas.size[0]}x{canvas.size[1]})")


if __name__ == "__main__":
    main()
