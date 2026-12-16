"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 Mob QA Sheet Stitcher & .bbmodel Validator
Validates each exported .bbmodel (format_version 4.10, bedrock, box_uv=false,
embedded 128x128 RGBA PNG, 5 clips) and stitches 4 views (Front / Side / Back / 3-4)
into a single 2x2 QA review contact sheet per mob.
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path
from PIL import Image, ImageDraw

MOB_ROOT = Path(__file__).resolve().parent.parent
MOBS = [
    ("valthera_ashen_wolf", "01 · Ashen Mire Wolf (Normal · Quadruped)"),
    ("valthera_starving_brigand", "02 · Ashen Road Brigand (Normal · Humanoid)"),
    ("valthera_fallen_militia", "03 · Fallen Valthera Militia (Normal · Humanoid)"),
    ("valthera_ash_boar", "04 · Iron-Tusk Boar (Normal · Quadruped)"),
    ("valthera_moss_crawler", "05 · Mossback Crawler (Normal · Quadruped)"),
    ("valthera_timber_bear", "06 · Valthera Timber Bear (Normal · Quadruped)"),
    ("valthera_scavenger_crow", "07 · Iron-Beak Raven (Normal · Floating Spirit)"),
    ("valthera_rotting_hound", "08 · Crypt Stray Hound (Normal · Quadruped)"),
    ("valthera_hollow_archer", "09 · Watchtower Skirmisher (Normal · Humanoid)"),
    ("valthera_pebble_golem", "10 · Rubble Sprite (Normal · Construct)"),
    ("valthera_ash_cultist", "11 · Acolyte of Ash (Normal · Humanoid)"),
    ("valthera_rusted_rat", "12 · Trench Mire Rat (Normal · Quadruped)"),
    ("valthera_oathbreaker_knight", "13 · Oathbreaker Vanguard (Elite · Humanoid)"),
    ("valthera_briar_stalker", "14 · Briarfang Alpha (Elite · Quadruped)"),
    ("valthera_runic_warden_corrupt", "15 · Shattered Banneret (Elite · Humanoid)"),
    ("valthera_mercenary_halberdier", "16 · Ironbound Mercenary Halberdier (Elite · Humanoid)"),
    ("valthera_moss_sentinel", "17 · Sanctuary Stone Sentinel (Elite · Construct)"),
    ("valthera_hollow_sharpshooter", "18 · Gale-Eye Arbalist (Elite · Humanoid)"),
    ("valthera_wardstone_colossus", "19 · Mossbound Wardstone Colossus (Mini Boss · Construct)"),
    ("valthera_crimson_executioner", "20 · Dreadlord Varek Executioner (Mini Boss · Humanoid)"),
    ("valthera_armored_warbear", "21 · Ironclad War-Bear (Mini Boss · Quadruped)"),
    ("valthera_gilded_warhound", "22 · Blighted Maw Alpha (Mini Boss · Quadruped)"),
    ("valthera_fallen_guardian", "23 · The Fallen Guardian (World Guardian · Floor 1 Boss)"),
]


def validate_bbmodel(bb_path: Path) -> dict:
    doc = json.loads(bb_path.read_text(encoding="utf-8"))
    meta = doc.get("meta", {})
    assert meta.get("format_version") == "4.10", f"Bad format_version in {bb_path.name}"
    assert meta.get("model_format") == "bedrock", f"Bad model_format in {bb_path.name}"
    assert meta.get("box_uv") is False, f"Expected box_uv=false in {bb_path.name}"
    res = doc.get("resolution", {})
    assert res.get("width") == 128 and res.get("height") == 128, f"Bad resolution in {bb_path.name}"
    elements = doc.get("elements", [])
    outliner = doc.get("outliner", [])
    anims = {a.get("name"): a for a in doc.get("animations", [])}
    required_anims = {"idle", "walk", "attack", "hurt", "death"}
    assert required_anims.issubset(anims.keys()), f"Missing animations in {bb_path.name}: {required_anims - anims.keys()}"

    textures = doc.get("textures", [])
    assert len(textures) == 1, f"Expected 1 embedded texture in {bb_path.name}"
    src = textures[0].get("source", "")
    assert src.startswith("data:image/png;base64,"), f"Texture not embedded base64 PNG in {bb_path.name}"
    raw_png = base64.b64decode(src.split(",", 1)[1])
    im = Image.open(io.BytesIO(raw_png))
    assert im.size == (128, 128), f"Decoded PNG size mismatch in {bb_path.name}: {im.size}"

    return {
        "file": bb_path.name,
        "bytes": bb_path.stat().st_size,
        "elements": len(elements),
        "root_bones": len(outliner),
        "animations": sorted(anims.keys()),
        "texture_size": list(im.size),
    }


def make_qa_sheet(mob_id: str, title: str) -> Path:
    rdir = MOB_ROOT / "renders" / mob_id
    tiles = [
        ("FRONT (ORTHO)", rdir / f"{mob_id}_front.png"),
        ("SIDE (ORTHO)", rdir / f"{mob_id}_side.png"),
        ("BACK (ORTHO)", rdir / f"{mob_id}_back.png"),
        ("3/4 HERO (PERSP)", rdir / f"{mob_id}_three_quarter.png"),
    ]
    pad = 12
    header_h = 40
    cell = 512
    sheet = Image.new("RGB", (pad * 3 + cell * 2, header_h + pad * 3 + cell * 2), (24, 27, 34))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 12), f"ASHEN REALMS · WORLD 01 VALTHERA · {title}", fill=(226, 232, 240))

    for idx, (label, path) in enumerate(tiles):
        if not path.is_file():
            raise FileNotFoundError(f"Missing render: {path}")
        im = Image.open(path).convert("RGB").resize((cell, cell), Image.Resampling.NEAREST)
        col = idx % 2
        row = idx // 2
        x = pad + col * (cell + pad)
        y = header_h + pad + row * (cell + pad)
        sheet.paste(im, (x, y))
        draw.rectangle([x + 6, y + 6, x + 150, y + 26], fill=(15, 18, 24))
        draw.text((x + 12, y + 10), label, fill=(212, 175, 55))

    out_path = rdir / f"{mob_id}_qa_sheet.png"
    sheet.save(out_path)
    return out_path


def main() -> None:
    report = []
    for mob_id, title in MOBS:
        bb_path = MOB_ROOT / "bbmodel" / f"{mob_id}.bbmodel"
        bb_info = validate_bbmodel(bb_path)
        sheet = make_qa_sheet(mob_id, title)
        bb_info["qa_sheet"] = str(sheet)
        report.append(bb_info)
        print(f"VALID {mob_id}: elems={bb_info['elements']} anims={len(bb_info['animations'])} bb_bytes={bb_info['bytes']}")
    out_json = MOB_ROOT / "manifests" / "bbmodel_validation.json"
    out_json.write_text(json.dumps({"validated": report}, indent=2), encoding="utf-8")
    print(f"WROTE {out_json}")


if __name__ == "__main__":
    main()
