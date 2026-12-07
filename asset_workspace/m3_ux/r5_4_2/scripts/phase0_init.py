"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.2 Phase 0
Creates isolated asset_workspace/m3_ux/r5_4_2/ structure, copies sandbox_harness from r5_1,
verifies protected baselines & reference hashes, initializes manifests/checkpoints,
and builds design_workspace/M3_UX_COMPLETION/R5_4_2_REFERENCE_FEATURE_MAP.png.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import subprocess
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R51_HARNESS = ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "sandbox_harness"
R54 = ROOT / "asset_workspace" / "m3_ux" / "r5_4"
R541 = ROOT / "asset_workspace" / "m3_ux" / "r5_4_1"
R542 = ROOT / "asset_workspace" / "m3_ux" / "r5_4_2"
DOCS = ROOT / "design_workspace" / "M3_UX_COMPLETION"
DOCS.mkdir(parents=True, exist_ok=True)


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest().upper()


def font(size: int, bold: bool = False):
    p = r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"
    return ImageFont.truetype(p, size)


def build_feature_map() -> None:
    ref = Image.open(R54 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png").convert("RGB")
    rw, rh = ref.size
    ref_front = ref.crop((int(rw * 0.03), int(rh * 0.11), int(rw * 0.37), int(rh * 0.49)))
    ref_3q    = ref.crop((int(rw * 0.39), int(rh * 0.11), int(rw * 0.72), int(rh * 0.49)))
    ref_side  = ref.crop((int(rw * 0.03), int(rh * 0.54), int(rw * 0.37), int(rh * 0.92)))
    ref_back  = ref.crop((int(rw * 0.39), int(rh * 0.54), int(rw * 0.72), int(rh * 0.92)))

    def crop_mc(name: str, box: tuple[float, float, float, float]) -> Image.Image:
        im = Image.open(R541 / "client_qa" / "screenshots" / name).convert("RGB")
        w, h = im.size
        return im.crop((int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])))

    mc_front = crop_mc("R541_FRONT_FACE.png", (0.31, 0.10, 0.69, 0.55))
    mc_3q    = crop_mc("R541_THREE_QUARTER_FACE.png", (0.31, 0.08, 0.69, 0.52))
    mc_side  = crop_mc("R541_RIGHT_SIDE.png", (0.32, 0.24, 0.66, 0.60))
    mc_back  = crop_mc("R541_BACK_HAIR.png", (0.32, 0.22, 0.68, 0.60))

    W, H = 2240, 1480
    c = Image.new("RGB", (W, H), (16, 19, 25))
    d = ImageDraw.Draw(c)
    ft, fs, fh, fb, ftag = font(32, True), font(19), font(22, True), font(17), font(16, True)
    d.rectangle([0, 0, W, 94], fill=(26, 31, 42))
    d.text((34, 16), "R5.4.2 REFERENCE FEATURE & DISCREPANCY MAP (APPROVED REF vs R5.4.1 ACTUAL)", fill=(245, 224, 175), font=ft)
    d.text((34, 56), "Track A Target: Eyes, Brows, Cheek Planes, Sweeping Fringe Locks, Ear Exposure, Asymmetric Crown & Nape Cascade", fill=(180, 198, 224), font=fs)

    rows = [
        ("1. FRONT FACE & FRINGE", ref_front, mc_front, [
            "R542-ART-001 (Eyes): Enlarge rich chestnut iris ratio (~65% width vs ~55%), crisper 2px upper lash, consistent top-left glint.",
            "R542-ART-002 (Brows): Thicken & angle brows closer to eyes (1px inner gap, 2px outer taper) for heroic reference expression.",
            "R542-ART-003 (Facial Shading): Add subtle temple/cheek & under-fringe pixel depth without reintroducing nose blocks or chin bands.",
            "R542-ART-004 (Fringe): Replace uniform fringe boxes with sharper sweeping diagonal central lock + asymmetrical right notch.",
        ]),
        ("2. 3/4 VIEW (CROWN & DEPTH)", ref_3q, mc_3q, [
            "R542-ART-006 (Direction/Depth): Increase directional variation and Z-depth stepping across crown & front clumps.",
            "R542-ART-007 (Hair Material): Separate lit top crest (#7D4E30), mid locks (#522F1A), and under-layer shadows (#3D2111).",
        ]),
        ("3. SIDE VIEW (EAR & SIDEBURN)", ref_side, mc_side, [
            "R542-ART-005 (Around Ears): Narrow front sideburn strip to fully frame/expose the bright 3D ear like the reference.",
            "R542-ART-006 (Side Flow): Extend layered upper/mid side sweeps cleanly backward to connect seamlessly with rear locks.",
        ]),
        ("4. BACK HAIR (CROWN -> NAPE)", ref_back, mc_back, [
            "R542-ART-008 (Rear Silhouette): Taper lower nape inward above collar so neck/ears read clearly while preserving organic asymmetry.",
            "R542-ART-007 (Rear Plane Contrast): Highlight upper rear crown tips vs deeper recessed mid/nape lock clusters.",
        ]),
    ]
    y = 112
    row_h = 332
    for title, rim, mim, notes in rows:
        d.rectangle([28, y, W - 28, y + row_h - 12], fill=(24, 28, 36), outline=(58, 66, 86), width=2)
        d.text((48, y + 12), title, fill=(250, 215, 130), font=fh)
        cw, ch = 360, 255
        c.paste(rim.resize((cw, ch), Image.Resampling.LANCZOS), (48, y + 48))
        c.paste(mim.resize((cw, ch), Image.Resampling.NEAREST), (436, y + 48))
        d.rectangle([48, y + 48, 228, y + 74], fill=(22, 92, 54))
        d.text((54, y + 51), "APPROVED REF", fill=(255, 255, 255), font=ftag)
        d.rectangle([436, y + 48, 636, y + 74], fill=(138, 44, 44))
        d.text((442, y + 51), "R5.4.1 ACTUAL (MC)", fill=(255, 255, 255), font=ftag)
        d.text((828, y + 48), "Verified Discrepancies & Track A Corrections:", fill=(140, 210, 255), font=fh)
        ny = y + 86
        for n in notes:
            d.text((836, ny), f"• {n}", fill=(225, 232, 242), font=fb)
            ny += 38
        y += row_h

    out = DOCS / "R5_4_2_REFERENCE_FEATURE_MAP.png"
    c.save(out, "PNG")
    print("SAVED", out)


def main() -> None:
    dirs = [
        "references", "reference_analysis", "track_a_artistic", "track_b_technical",
        "blender", "bbmodel", "textures", "scripts", "sandbox_harness",
        "renders/clay", "renders/textured", "comparisons", "exports",
        "client_qa/screenshots", "client_qa/videos", "client_qa/metrics",
        "manifests", "checkpoints",
    ]
    for d in dirs:
        (R542 / d).mkdir(parents=True, exist_ok=True)

    # Copy r5_1 sandbox harness cleanly into versioned r5_4_2/sandbox_harness without editing r5_1
    shutil.copytree(R51_HARNESS / "src", R542 / "sandbox_harness" / "src", dirs_exist_ok=True)
    shutil.copy2(R54 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png", R542 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png")

    now = datetime.now(timezone(timedelta(hours=7))).isoformat()
    git_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
    git_remote = subprocess.check_output(["git", "rev-parse", "origin/main"], cwd=ROOT).decode().strip()

    baselines = {
        "local_git_head": git_head,
        "remote_origin_main": git_remote,
        "ref_original_jpg": sha256(R54 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE_ORIGINAL.jpg"),
        "ref_png": sha256(R54 / "references" / "OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png"),
        "target_jar": sha256(ROOT / "target" / "AshenRPG.jar"),
        "server_jar": sha256(ROOT / "server" / "plugins" / "AshenRPG.jar"),
        "test_db": sha256(ROOT / "test_runtime_server" / "plugins" / "AshenRPG" / "ashen_realms.db"),
        "originals_files": sum(1 for p in (ROOT / "asset_workspace" / "m3_ux" / "originals").rglob("*") if p.is_file()),
        "r541_blend": sha256(R541 / "blender" / "human_male_r541.blend"),
        "r541_bbmodel": sha256(R541 / "bbmodel" / "human_male_r541.bbmodel"),
        "r541_tex": sha256(R541 / "textures" / "human_male_r541.png"),
    }
    print(json.dumps(baselines, indent=2))

    # Manifests
    (R542 / "manifests" / "R5_4_2_ASSET_MANIFEST.json").write_text(json.dumps({
        "revision": "R5.4.2",
        "target_character": "human_male_r542",
        "updated_at": now,
        "baselines": baselines,
        "outputs": {},
    }, indent=2), encoding="utf-8")

    art_discrepancies = [
        {"id": "R542-ART-001", "area": "eyes", "status": "OPEN", "observation": "Iris width smaller vs reference; needs ~65% eye width, crisp 2px upper lash, aligned catchlight."},
        {"id": "R542-ART-002", "area": "eyebrows", "status": "OPEN", "observation": "Brows slightly too high/thin vs reference confident expression; thicken & reduce inner gap to 1px."},
        {"id": "R542-ART-003", "area": "facial_shading", "status": "OPEN", "observation": "Add subtle temple/forehead/cheek depth without nose block or chin bands."},
        {"id": "R542-ART-004", "area": "hair_fringe", "status": "OPEN", "observation": "Make front sweeping lock sharper/asymmetric rather than nearly uniform rectangular blocks."},
        {"id": "R542-ART-005", "area": "hair_ears", "status": "OPEN", "observation": "Taper sideburns to clearly expose/frame 3D ears matching reference Side view."},
        {"id": "R542-ART-006", "area": "hair_depth", "status": "OPEN", "observation": "Increase directional variation and overlapping depth between crown/side locks."},
        {"id": "R542-ART-007", "area": "hair_material", "status": "OPEN", "observation": "Strengthen plane contrast between lit crest, mid locks, and shadow recesses."},
        {"id": "R542-ART-008", "area": "hair_back", "status": "OPEN", "observation": "Taper lower nape inward above collar and sharpen organic rear cascade silhouette."},
    ]
    (R542 / "manifests" / "R5_4_2_REFERENCE_DISCREPANCY_REGISTER.json").write_text(json.dumps({"revision": "R5.4.2", "updated_at": now, "discrepancies": art_discrepancies}, indent=2), encoding="utf-8")

    tech_defects = [
        {"id": "R542-TECH-001", "status": "OPEN", "summary": "Cross-entity equipment tracker contamination via getNearbyEntities in applyArmorState()."},
        {"id": "R542-TECH-002", "status": "OPEN", "summary": "Canonical turn hotfix not integrated into human_male.bbmodel & dynamic_armor.bbmodel."},
        {"id": "R542-TECH-003", "status": "OPEN", "summary": "Incomplete automatic player locomotion validation (R5.4.1 walk_W pos remained static)."},
        {"id": "R542-TECH-004", "status": "OPEN", "summary": "Incomplete animation state machine (missing fall, landing, hysteresis, teleport suppression)."},
        {"id": "R542-TECH-005", "status": "OPEN", "summary": "Missing animation priority & interruption arbitration policy."},
        {"id": "R542-TECH-006", "status": "OPEN", "summary": "Camera hidehead vs equipment visibility state coupling risk."},
        {"id": "R542-TECH-007", "status": "PENDING", "summary": "Incomplete multiplayer isolation evidence (single authorized client)."},
        {"id": "R542-TECH-008", "status": "OPEN", "summary": "Incomplete tracker lifecycle cleanup & overly broad r5clear deletion."},
        {"id": "R542-TECH-009", "status": "OPEN", "summary": "Potential stale animation/visibility state on tracker replacement."},
        {"id": "R542-TECH-010", "status": "IN_PROGRESS", "summary": "Copy harness to r5_4_2/sandbox_harness/ so historical r5_1 source stays preserved."},
    ]
    (R542 / "manifests" / "R5_4_2_DEFECT_REGISTER.json").write_text(json.dumps({
        "revision": "R5.4.2", "updated_at": now, "track_a": art_discrepancies, "track_b": tech_defects
    }, indent=2), encoding="utf-8")

    # Initial 4 checkpoints
    cp = R542 / "checkpoints"
    (cp / "AUTONOMOUS_PRODUCTION_STATE.json").write_text(json.dumps({
        "revision": "R5.4.2",
        "track_a_status": "PENDING",
        "track_b_status": "IN_PROGRESS_PHASE0",
        "owner_visual_acceptance": "PENDING",
        "full_character_expansion": "NOT_AUTHORIZED",
        "sandbox_owner": "Coordinator (cua-driver single GUI lock)",
        "updated_at": now,
    }, indent=2), encoding="utf-8")
    (cp / "R5_4_2_EXECUTION_STATE.json").write_text(json.dumps({
        "revision": "R5.4.2",
        "current_task": "Step 1 complete -> Step 2 Track A Face & Hair Finalization",
        "completed_tasks": ["PHASE_0_WORKSPACE_AND_SOURCE_INDEX"],
        "pending_tasks": ["TRACK_A_FACE_AND_HAIR", "TRACK_B_CANONICAL_TURN_AND_HARNESS", "RESOURCE_PACK", "REAL_CLIENT_QA", "SHEETS_AND_REPORTS", "FINAL_AUDIT"],
        "blocked_tasks": ["R542-TECH-007_MULTIPLAYER (requires 2nd client -> PENDING)"],
    }, indent=2), encoding="utf-8")
    (cp / "R5_4_2_PRODUCTION_BACKLOG.json").write_text(json.dumps({
        "revision": "R5.4.2",
        "steps": [
            {"id": "S1", "name": "Phase 0 Isolated Workspace & Feature Map", "status": "DONE"},
            {"id": "S2", "name": "Track A Face Texture & 3D Hair Finalization", "status": "IN_PROGRESS"},
            {"id": "S3", "name": "Track B Canonical Turn Fix & Hardened Sandbox Harness", "status": "PENDING"},
            {"id": "S4", "name": "Resource Pack Build & R4 Regression", "status": "PENDING"},
            {"id": "S5", "name": "Real MC 1.21.4 Client Validation (20+ shots, 6 videos)", "status": "PENDING"},
            {"id": "S6", "name": "9 Comparison Sheets, 14+ Reports & Review Package", "status": "PENDING"},
            {"id": "S7", "name": "Clean Shutdown & Protected Baseline Verification", "status": "PENDING"},
        ],
    }, indent=2), encoding="utf-8")
    (cp / "R5_4_2_RESUME_INSTRUCTIONS.md").write_text(
        f"# R5.4.2 Resume Instructions\n\n- Locked Git HEAD: `{git_head}`\n- Sandbox Harness isolated at `asset_workspace/m3_ux/r5_4_2/sandbox_harness/`.\n",
        encoding="utf-8",
    )

    build_feature_map()
    print("PHASE0_R542_OK")


if __name__ == "__main__":
    main()
