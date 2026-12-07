"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.1 Phase 0 & Phase 1
Initializes R5.4.1 manifests, checkpoints, defect register, and generates
design_workspace/M3_UX_COMPLETION/R5_4_1_REFERENCE_DISCREPANCY_MAP.png.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
from datetime import datetime, timezone
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R54 = ROOT / "asset_workspace" / "m3_ux" / "r5_4"
R541 = ROOT / "asset_workspace" / "m3_ux" / "r5_4_1"
DOCS_OUT = ROOT / "design_workspace" / "M3_UX_COMPLETION"
DOCS_OUT.mkdir(parents=True, exist_ok=True)


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest().upper()


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if pathlib.Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def build_discrepancy_map() -> None:
    ref_img = Image.open(R54 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png").convert("RGB")
    rw, rh = ref_img.size  # 1024 x 768

    # Exact panel crops from OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png
    ref_front = ref_img.crop((int(rw * 0.03), int(rh * 0.11), int(rw * 0.37), int(rh * 0.49)))
    ref_3q    = ref_img.crop((int(rw * 0.39), int(rh * 0.11), int(rw * 0.72), int(rh * 0.49)))
    ref_side  = ref_img.crop((int(rw * 0.03), int(rh * 0.54), int(rw * 0.37), int(rh * 0.92)))
    ref_back  = ref_img.crop((int(rw * 0.39), int(rh * 0.54), int(rw * 0.72), int(rh * 0.92)))

    def crop_mc_center(p: pathlib.Path, box_frac=(0.27, 0.08, 0.73, 0.72)) -> Image.Image:
        im = Image.open(p).convert("RGB")
        w, h = im.size
        return im.crop((int(w * box_frac[0]), int(h * box_frac[1]), int(w * box_frac[2]), int(h * box_frac[3])))

    mc_front = crop_mc_center(R54 / "client_qa" / "screenshots" / "R54_FRONT_FACE.png", (0.31, 0.10, 0.69, 0.55))
    mc_3q    = crop_mc_center(R54 / "client_qa" / "screenshots" / "R54_THREE_QUARTER_FACE.png", (0.31, 0.06, 0.69, 0.52))
    mc_side  = crop_mc_center(R54 / "client_qa" / "screenshots" / "R54_RIGHT_SIDE.png", (0.32, 0.25, 0.66, 0.62))
    mc_back  = crop_mc_center(R54 / "client_qa" / "screenshots" / "R54_BACK_HAIR.png", (0.32, 0.22, 0.68, 0.60))

    W, H = 2200, 1480
    canvas = Image.new("RGB", (W, H), (18, 20, 26))
    draw = ImageDraw.Draw(canvas)
    f_title = load_font(34, bold=True)
    f_sub   = load_font(20, bold=False)
    f_hdr   = load_font(22, bold=True)
    f_body  = load_font(17, bold=False)
    f_tag   = load_font(16, bold=True)

    draw.rectangle([0, 0, W, 96], fill=(28, 33, 44))
    draw.text((36, 18), "ASHEN REALMS R5.4.1 — REFERENCE DISCREPANCY MAP (R5.4 ACTUAL vs OWNER-APPROVED REFERENCE)", fill=(245, 224, 175), font=f_title)
    draw.text((36, 60), "Authoritative Ref: OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png (SHA256 A58DCB84...) | Target: human_male_r541", fill=(185, 198, 220), font=f_sub)

    rows = [
        ("FRONT (Face + Fringe)", ref_front, mc_front, [
            "R541-FACE-001: Eyes oversized/tall; need crisper horizontal ratio & outer sclera.",
            "R541-FACE-002: Brows too thick/stair-stepped; refine angle & slight separation.",
            "R541-FACE-003: Nose block too visible; replace with ultra-subtle peach tint.",
            "R541-FACE-004: Mouth too thick (2px@24); make thin 1px@48 horizontal line.",
            "R541-FACE-005/006: Lower-face horizontal banding + skin albedo calibration.",
            "R541-HAIR-003: Front fringe needs bolder sweeping directional locks.",
        ]),
        ("3/4 VIEW (Volume + Planes)", ref_3q, mc_3q, [
            "R541-HAIR-001: Clusters read as thin wooden strips; thicken into chunky locks.",
            "R541-HAIR-004: Top/side/rear plane contrast needs stronger stepped separation.",
            "R541-HAIR-005: Hair surfaces too dark/flat in MC shadow; lift chestnut values.",
        ]),
        ("SIDE VIEW (Ears + Side Sweep)", ref_side, mc_side, [
            "R541-HAIR-001: Side sweep slats too thin/regular; group into bold layered masses.",
            "R541-HAIR-004: Clarify ear-framing sideburn vs swept-back mid/upper tiers.",
            "R541-TECH-001: Side & rear hair protrude under T1/T7 helmet (fix TogglePart).",
        ]),
        ("BACK HAIR (Asymmetric Cascade)", ref_back, mc_back, [
            "R541-HAIR-002: Rear hair too symmetric/grid-like; break into organic diagonal locks.",
            "R541-HAIR-005: Add clear light/mid/shadow value separation between rear tiers.",
        ]),
    ]

    y = 114
    row_h = 330
    for idx, (label, ref_im, mc_im, notes) in enumerate(rows):
        draw.rectangle([28, y, W - 28, y + row_h - 12], fill=(26, 29, 38), outline=(58, 66, 86), width=2)
        draw.text((48, y + 12), f"{idx+1}. {label}", fill=(250, 215, 130), font=f_hdr)

        # Place reference crop
        cell_w, cell_h = 360, 255
        r_fit = ref_im.resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        m_fit = mc_im.resize((cell_w, cell_h), Image.Resampling.NEAREST)
        canvas.paste(r_fit, (48, y + 48))
        canvas.paste(m_fit, (436, y + 48))

        draw.rectangle([48, y + 48, 228, y + 74], fill=(22, 92, 54))
        draw.text((54, y + 51), "OWNER REF (TARGET)", fill=(255, 255, 255), font=f_tag)

        draw.rectangle([436, y + 48, 620, y + 74], fill=(138, 44, 44))
        draw.text((442, y + 51), "R5.4 ACTUAL (MC)", fill=(255, 255, 255), font=f_tag)

        # Notes panel
        nx = 824
        draw.text((nx, y + 48), "Observed Discrepancies -> R5.4.1 Corrective Actions:", fill=(140, 210, 255), font=f_hdr)
        ny = y + 84
        for n in notes:
            draw.text((nx + 8, ny), f"• {n}", fill=(225, 232, 242), font=f_body)
            ny += 34

        y += row_h

    out_path = DOCS_OUT / "R5_4_1_REFERENCE_DISCREPANCY_MAP.png"
    canvas.save(out_path, "PNG")
    print(f"SAVED {out_path}")


def write_initial_state() -> None:
    now = datetime.now(timezone(offset=__import__("datetime").timedelta(hours=7))).isoformat()
    git_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()

    defects = [
        {"id": "R541-FACE-001", "category": "face", "severity": "high", "status": "OPEN", "summary": "Eyes appear too oversized/square compared to approved reference."},
        {"id": "R541-FACE-002", "category": "face", "severity": "medium", "status": "OPEN", "summary": "Brow shape and inclination do not fully reproduce reference expression."},
        {"id": "R541-FACE-003", "category": "face", "severity": "high", "status": "OPEN", "summary": "Central nose shading block remains too prominent."},
        {"id": "R541-FACE-004", "category": "face", "severity": "medium", "status": "OPEN", "summary": "Mouth reads heavier/thicker than reference thin horizontal line."},
        {"id": "R541-FACE-005", "category": "face", "severity": "medium", "status": "OPEN", "summary": "Horizontal color bands visible across lower face/chin."},
        {"id": "R541-FACE-006", "category": "face", "severity": "medium", "status": "OPEN", "summary": "Facial palette & lighting presentation vs MC daylight calibration."},
        {"id": "R541-HAIR-001", "category": "hair", "severity": "high", "status": "OPEN", "summary": "Hair clusters resemble stacked rectangular wooden strips."},
        {"id": "R541-HAIR-002", "category": "hair", "severity": "high", "status": "OPEN", "summary": "Rear hair appears too regular and symmetrical."},
        {"id": "R541-HAIR-003", "category": "hair", "severity": "high", "status": "OPEN", "summary": "Front fringe does not fully reproduce large directional overlapping locks."},
        {"id": "R541-HAIR-004", "category": "hair", "severity": "medium", "status": "OPEN", "summary": "Hair volume transitions between top, sides and back lack clear plane separation."},
        {"id": "R541-HAIR-005", "category": "hair", "severity": "medium", "status": "OPEN", "summary": "Some hair surfaces appear too dark or flat."},
        {"id": "R541-TECH-001", "category": "tech", "severity": "critical", "status": "OPEN", "summary": "Side and rear hair protrude beyond T1 and T7 helmets (only hair_crown hidden)."},
        {"id": "R541-TECH-002", "category": "tech", "severity": "high", "status": "OPEN", "summary": "Turn animation root-cause & runtime validation (remove 1.25x scaling, clean chat capture, video)."},
        {"id": "R541-TECH-003", "category": "tech", "severity": "critical", "status": "OPEN", "summary": "Automatic player locomotion QA reopened (verify visible limb motion in ROI, not just MAD)."},
        {"id": "R541-TECH-004", "category": "tech", "severity": "medium", "status": "OPEN", "summary": "Camera visibility across 1st/3rd person, switching, undisguise, relog."},
        {"id": "R541-TECH-005", "category": "tech", "severity": "low", "status": "PENDING", "summary": "Multiplayer synchronization (requires second authorized client)."},
    ]
    (R541 / "manifests" / "R5_4_1_DEFECT_REGISTER.json").write_text(json.dumps({"revision": "R5.4.1", "updated_at": now, "defects": defects}, indent=2), encoding="utf-8")

    manifest = {
        "revision": "R5.4.1",
        "target_character": "human_male_r541",
        "baseline_git_head": git_head,
        "authoritative_references": {
            "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE_ORIGINAL.jpg": sha256(R54 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE_ORIGINAL.jpg"),
            "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png": sha256(R54 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png"),
        },
        "protected_baselines": {
            "target/AshenRPG.jar": sha256(ROOT / "target" / "AshenRPG.jar"),
            "server/plugins/AshenRPG.jar": sha256(ROOT / "server" / "plugins" / "AshenRPG.jar"),
            "test_runtime_server/plugins/AshenRPG/ashen_realms.db": sha256(ROOT / "test_runtime_server" / "plugins" / "AshenRPG" / "ashen_realms.db"),
            "originals_file_count": sum(1 for p in (ROOT / "asset_workspace" / "m3_ux" / "originals").rglob("*") if p.is_file()),
        },
        "outputs": {},
    }
    (R541 / "manifests" / "R5_4_1_ASSET_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    cp_dir = R541 / "checkpoints"
    (cp_dir / "AUTONOMOUS_PRODUCTION_STATE.json").write_text(json.dumps({
        "revision": "R5.4.1",
        "current_phase": "PHASE_1_COMPLETE",
        "owner_visual_acceptance": "PENDING",
        "full_character_expansion": "NOT_AUTHORIZED",
        "updated_at": now,
    }, indent=2), encoding="utf-8")

    (cp_dir / "R5_4_1_PRODUCTION_BACKLOG.json").write_text(json.dumps({
        "revision": "R5.4.1",
        "steps": [
            {"id": "P0_P1", "name": "Baseline Freeze & Discrepancy Map", "status": "DONE"},
            {"id": "P2", "name": "Facial Texture Polish (48x48 native)", "status": "IN_PROGRESS"},
            {"id": "P3_P4", "name": "3D Hair Geometry Polish & Clay QA", "status": "PENDING"},
            {"id": "P5_P7", "name": "Integration & .bbmodel Exports", "status": "PENDING"},
            {"id": "P8", "name": "Sandbox Harness Technical Hardening", "status": "PENDING"},
            {"id": "P9_P12", "name": "Resource Pack, MC 1.21.4 Capture & Videos", "status": "PENDING"},
            {"id": "P13_P14", "name": "Comparison Sheets, Reports & Final Gate", "status": "PENDING"},
        ],
    }, indent=2), encoding="utf-8")

    (cp_dir / "R5_4_1_EXECUTION_STATE.json").write_text(json.dumps({
        "revision": "R5.4.1",
        "git_head_locked": git_head,
        "last_completed_step": "Step 1 (Phase 0 & Phase 1)",
        "next_step": "Step 2 (Phase 2 Facial Texture Polish)",
    }, indent=2), encoding="utf-8")

    (cp_dir / "R5_4_1_RESUME_INSTRUCTIONS.md").write_text(
        "# R5.4.1 Resume Instructions\n\n"
        f"- Locked Git HEAD: `{git_head}` (DO NOT commit or push).\n"
        "- Current phase: Phase 2 (Facial & Hair Texture Polish).\n"
        "- Target model: `human_male_r541` ONLY.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    build_discrepancy_map()
    write_initial_state()
    print("PHASE0_PHASE1_OK")
