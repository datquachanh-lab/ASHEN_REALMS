"""
R5.4 Phase 0 (Baseline Freeze) & Phase 1 (Multi-View Reference Analysis).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R54 = ROOT / "asset_workspace" / "m3_ux" / "r5_4"
OUT_DOCS = ROOT / "design_workspace" / "M3_UX_COMPLETION"


def sha256_up(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


def sample_rgb(im: Image.Image, x: int, y: int, r: int = 3) -> str:
    pxs = []
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            px = im.getpixel((max(0, min(im.width - 1, x + dx)), max(0, min(im.height - 1, y + dy))))
            pxs.append(px[:3])
    rs = sorted(p[0] for p in pxs)[len(pxs) // 2]
    gs = sorted(p[1] for p in pxs)[len(pxs) // 2]
    bs = sorted(p[2] for p in pxs)[len(pxs) // 2]
    return f"#{rs:02X}{gs:02X}{bs:02X}"


def main() -> None:
    local_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    remote_head = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"], cwd=ROOT, text=True).strip().split()[0]

    protected = {
        "target_jar": sha256_up(ROOT / "target" / "AshenRPG.jar"),
        "server_jar": sha256_up(ROOT / "server" / "plugins" / "AshenRPG.jar"),
        "db_file": sha256_up(ROOT / "test_runtime_server" / "plugins" / "AshenRPG" / "ashen_realms.db"),
        "originals_count": len(list((ROOT / "asset_workspace" / "m3_ux" / "originals").rglob("*.*"))),
        "r51_pack": sha256_up(ROOT / "ASHEN_REALMS_M3_UX_S0_R5_1_BETTERMODEL_PROTOTYPE_PACK.zip"),
        "r52_pack": sha256_up(ROOT / "ASHEN_REALMS_M3_UX_S0_R5_2_CHARACTER_PILOT_PACK.zip"),
        "r53_pack": sha256_up(ROOT / "ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip"),
        "r531_pack": sha256_up(ROOT / "ASHEN_REALMS_M3_UX_S0_R5_3_1_FACE_POLISH_PACK.zip"),
    }

    ref_jpg = R54 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE_ORIGINAL.jpg"
    ref_png = R54 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png"
    im = Image.open(ref_png).convert("RGB")
    w, h = im.size  # 1024 x 768

    # Exact bounding boxes on 1024x768 reference sheet (removing framing labels cleanly)
    crops = {
        "REF_FRONT.png": (14, 64, 366, 368),
        "REF_THREE_QUARTER.png": (374, 64, 728, 368),
        "REF_SIDE.png": (14, 392, 366, 742),
        "REF_BACK_HAIR.png": (374, 392, 728, 742),
        "REF_FULLBODY_CONTEXT.png": (738, 64, 1008, 514),
        "REF_PALETTE.png": (738, 540, 774, 742),
    }
    ra_dir = R54 / "reference_analysis"
    for fname, box in crops.items():
        im.crop(box).save(ra_dir / fname, "PNG")

    # Sample the 7 vertical palette swatches in REF_PALETTE (x ~ 756, y centers)
    pal_swatches = {}
    swatch_names = [
        "hair_mid_swatch", "skin_mid_swatch", "hair_dark_swatch",
        "armor_navy_swatch", "armor_gold_swatch", "armor_steel_swatch", "hair_deep_swatch"
    ]
    for i, sname in enumerate(swatch_names):
        sy = 555 + i * 28
        pal_swatches[sname] = sample_rgb(im, 756, sy, r=4)

    # Sample facial & hair colors directly from REF_FRONT (1024x768 coords)
    front_samples = {
        "skin_lit_forehead": sample_rgb(im, 190, 212, r=3),
        "skin_mid_cheek": sample_rgb(im, 125, 290, r=3),
        "skin_chin_shadow": sample_rgb(im, 190, 326, r=2),
        "brow_dark": sample_rgb(im, 148, 224, r=2),
        "sclera_white": sample_rgb(im, 134, 250, r=2),
        "iris_chestnut": sample_rgb(im, 152, 254, r=2),
        "pupil_dark": sample_rgb(im, 155, 248, r=1),
        "mouth_line": sample_rgb(im, 190, 306, r=1),
        "hair_crown_lit": sample_rgb(im, 196, 118, r=3),
        "hair_mid": sample_rgb(im, 180, 150, r=3),
        "hair_shadow": sample_rgb(im, 112, 165, r=3),
    }

    manifest = {
        "revision": "R5.4",
        "art_direction": "OPTION F — FULL HEAD RECONSTRUCTION",
        "local_git_head": local_head,
        "remote_git_head": remote_head,
        "reference_original_jpg": {
            "path": "asset_workspace/m3_ux/r5_4/references/OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE_ORIGINAL.jpg",
            "sha256": sha256_up(ref_jpg),
            "size": [w, h],
        },
        "reference_png": {
            "path": "asset_workspace/m3_ux/r5_4/references/OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png",
            "sha256": sha256_up(ref_png),
            "size": [w, h],
        },
        "protected_baselines": protected,
        "palette_swatches": pal_swatches,
        "front_samples": front_samples,
    }
    (OUT_DOCS / "R5_4_OWNER_APPROVED_REFERENCE_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (R54 / "manifests" / "R5_4_OWNER_APPROVED_REFERENCE_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Checkpoint state
    state = {
        "revision": "R5.4",
        "current_phase": "PHASE_1_COMPLETE",
        "completed_phases": ["PHASE_0", "PHASE_1"],
        "next_phase": "PHASE_2_3_HEAD_AND_HAIR_GEOMETRY",
        "local_git_head": local_head,
        "remote_git_head": remote_head,
    }
    (R54 / "checkpoints" / "AUTONOMOUS_PRODUCTION_STATE.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
