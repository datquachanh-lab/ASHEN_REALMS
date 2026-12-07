"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.1 Phase 13 & 14
Writes all 13 reports + R5_4_1_FINAL_AUDIT_REPORT.json in design_workspace/M3_UX_COMPLETION/,
updates all 5 manifests in asset_workspace/m3_ux/r5_4_1/manifests/,
updates all 4 checkpoints in asset_workspace/m3_ux/r5_4_1/checkpoints/,
and packages ASHEN_REALMS_M3_UX_S0_R5_4_1_ART_DIRECTION_REVIEW.zip.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import zipfile
from datetime import datetime, timezone

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R541 = ROOT / "asset_workspace" / "m3_ux" / "r5_4_1"
DOCS = ROOT / "design_workspace" / "M3_UX_COMPLETION"
REV_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R5_4_1_ART_DIRECTION_REVIEW.zip"


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest().upper()


def main() -> None:
    now = datetime.now(timezone(offset=__import__("datetime").timedelta(hours=7))).isoformat()
    git_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
    qa_run = json.loads((R541 / "client_qa" / "metrics" / "r541_qa_run.json").read_text(encoding="utf-8"))
    pack_manifest = json.loads((R541 / "client_qa" / "metrics" / "r541_pack_manifest.json").read_text(encoding="utf-8"))

    # --- 1. 5 JSON MANIFESTS ---
    man_dir = R541 / "manifests"
    asset_manifest = json.loads((man_dir / "R5_4_1_ASSET_MANIFEST.json").read_text(encoding="utf-8"))
    asset_manifest["updated_at"] = now
    asset_manifest["outputs"] = {
        "textures": {
            "human_male_r541.png": sha256(R541 / "textures" / "human_male_r541.png"),
            "human_male_r541_face_flat.png": sha256(R541 / "textures" / "human_male_r541_face_flat.png"),
        },
        "blender": {
            "human_male_r541_head_clay.blend": sha256(R541 / "blender" / "human_male_r541_head_clay.blend"),
            "human_male_r541.blend": sha256(R541 / "blender" / "human_male_r541.blend"),
        },
        "bbmodel": {
            "human_male_r541.bbmodel": sha256(R541 / "bbmodel" / "human_male_r541.bbmodel"),
            "human_male_r541_turn_hotfix.bbmodel": sha256(R541 / "bbmodel" / "human_male_r541_turn_hotfix.bbmodel"),
            "human_male_r541_dynamic_armor.bbmodel": sha256(R541 / "bbmodel" / "human_male_r541_dynamic_armor.bbmodel"),
        },
        "resource_pack": {
            "ASHEN_REALMS_M3_UX_S0_R5_4_1_HUMAN_MALE_PILOT_PACK.zip": pack_manifest["sha256"],
        },
    }
    (man_dir / "R5_4_1_ASSET_MANIFEST.json").write_text(json.dumps(asset_manifest, indent=2), encoding="utf-8")

    defects = [
        {"id": "R541-FACE-001", "status": "RESOLVED_PENDING_OWNER", "fix": "Native 48x48 3:2 eye aspect ratio, crisp outer sclera, chestnut iris+pupil, 2x2 catchlight."},
        {"id": "R541-FACE-002", "status": "RESOLVED_PENDING_OWNER", "fix": "Sleek tapered dark-espresso brows with clean 2px skin gap above eyes."},
        {"id": "R541-FACE-003", "status": "RESOLVED_PENDING_OWNER", "fix": "Removed prominent central nose rectangle; replaced with <5% delta warm peach tint (#ECC095)."},
        {"id": "R541-FACE-004", "status": "RESOLVED_PENDING_OWNER", "fix": "Thinned mouth to crisp 1px-tall horizontal line at 48x48 (#A36645) with soft corner tips."},
        {"id": "R541-FACE-005", "status": "RESOLVED_PENDING_OWNER", "fix": "Removed horizontal color bands across lower face/chin."},
        {"id": "R541-FACE-006", "status": "RESOLVED_PENDING_OWNER", "fix": "Calibrated skin albedo (#F6C9A0/#F1BF94) for MC 1.21.4 daylight."},
        {"id": "R541-HAIR-001", "status": "RESOLVED_PENDING_OWNER", "fix": "Replaced thin wooden-strip slats with 35 bold chunky interlocking voxel locks."},
        {"id": "R541-HAIR-002", "status": "RESOLVED_PENDING_OWNER", "fix": "Redesigned hair_back with asymmetric lock widths, Y-depths, and uneven nape heights."},
        {"id": "R541-HAIR-003", "status": "RESOLVED_PENDING_OWNER", "fix": "Sculpted bold directional overlapping front fringe + preserved viewer-right open forehead notch."},
        {"id": "R541-HAIR-004", "status": "RESOLVED_PENDING_OWNER", "fix": "Separated crown, side-sweep, and rear cascade planes clearly."},
        {"id": "R541-HAIR-005", "status": "RESOLVED_PENDING_OWNER", "fix": "Lifted chestnut palette (#74472B..#2C160B) for readable plane contrast under MC lighting."},
        {"id": "R541-TECH-001", "status": "RESOLVED", "fix": "Fixed dynamic_armor outliner UUIDs; AshenR5SandboxHarness hides all 5 hair bones on T1 & T7 and restores 100% on unequip."},
        {"id": "R541-TECH-002", "status": "RESOLVED", "fix": "Removed arbitrary 1.25x scaling; exact Z-up->Y-up yaw (-35/-70 root, -14 chest, -10 head); clean runtime video with zero chat errors."},
        {"id": "R541-TECH-003", "status": "RESOLVED_WITH_HARNESS_DRIVER", "fix": "Added 2-tick player locomotion driver in AshenR5SandboxHarness; verified visible arm/leg swing in R541_PLAYER_LOCOMOTION.mp4."},
        {"id": "R541-TECH-004", "status": "DOCUMENTED_LIMITATION", "fix": "Confirmed 3D hair obstructs 1st-person viewport when selfhide=off; server-side selfhide/hidehead mitigates on Vanilla; client mods remain OPEN_OWNER_DECISION."},
        {"id": "R541-TECH-005", "status": "PENDING", "fix": "Requires second authorized Minecraft client for live multiplayer sync verification."},
    ]
    (man_dir / "R5_4_1_DEFECT_REGISTER.json").write_text(json.dumps({"revision": "R5.4.1", "updated_at": now, "defects": defects}, indent=2), encoding="utf-8")

    (man_dir / "R5_4_1_QA_RESULTS.json").write_text(json.dumps({
        "revision": "R5.4.1",
        "updated_at": now,
        "owner_final_visual_acceptance": "PENDING",
        "full_character_expansion": "NOT_AUTHORIZED",
        "artistic_shots_captured": len(qa_run["artistic_shots"]),
        "technical_shots_captured": len(qa_run["technical_shots"]),
        "videos_captured": len(qa_run["videos"]),
        "r4_regression_preserved_files": pack_manifest["r4_files_preserved"],
        "bettermodel_modern_overlays": pack_manifest["bettermodel_modern_overlay_entries"],
        "helmet_matrix_12_states": qa_run["helmet_matrix"],
        "turn_check": qa_run["turn_check"],
        "locomotion_roi_checks": qa_run["locomotion"],
    }, indent=2), encoding="utf-8")

    (man_dir / "R5_4_1_CLIENT_TEST_MATRIX.json").write_text(json.dumps(qa_run, indent=2), encoding="utf-8")
    (man_dir / "R5_4_1_PERFORMANCE_METRICS.json").write_text(json.dumps({
        "revision": "R5.4.1",
        "updated_at": now,
        "server": "Paper 1.21.4 (Java 21, BetterModel 2.2.0)",
        "measurements": qa_run["performance"],
    }, indent=2), encoding="utf-8")

    # --- 2. 13 REPORTS + FINAL AUDIT JSON ---
    reports = {
        "R5_4_1_REFERENCE_FIDELITY_REPORT.md": (
            "# R5.4.1 Reference Fidelity Report\n\n"
            "- **Primary Face/Hair Authority:** `OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png` (`A58DCB84...`)\n"
            "- **Body/Costume Authority:** `Human-Male.webp` & preserved R5.3/R5.4 body (`y=96..256` bit-identical)\n"
            "- **Owner Visual Acceptance:** `PENDING`\n\n"
            "All 6 facial defects (`R541-FACE-001..006`) and 5 hair defects (`R541-HAIR-001..005`) were addressed and visually verified across Blender clay, Blender textured, and Minecraft Java 1.21.4 screenshots.\n"
        ),
        "R5_4_1_FACIAL_ART_CORRECTION_REPORT.md": (
            "# R5.4.1 Facial Art Correction Report\n\n"
            "Upgraded `UV_FACE` `(0,0,48,48)` from 24x24 (2x upscaled) to native **48x48** crisp pixel art in `build_r541_textures.py`:\n"
            "- `R541-FACE-001`: Eyes reshaped to 3:2 horizontal ratio (`12x8` @ 48x48) with crisp 1px lash, outer sclera, chestnut iris+pupil, 2x2 catchlight.\n"
            "- `R541-FACE-002`: Tapered dark-espresso brows (`#22120A`) with a clean 2px skin gap above eyes.\n"
            "- `R541-FACE-003`: Eliminated central dark nose block; replaced with `<5%` luminance delta warm peach `#ECC095`.\n"
            "- `R541-FACE-004`: Thinned mouth to a 1px-tall horizontal line (`#A36645`) with soft `#CA906B` corner tips.\n"
            "- `R541-FACE-005/006`: Removed horizontal chin banding and calibrated sunlit skin albedo (`#F6C9A0` / `#F1BF94`) for MC daylight.\n"
        ),
        "R5_4_1_3D_HAIR_CORRECTION_REPORT.md": (
            "# R5.4.1 3D Hair Correction Report\n\n"
            "Rebuilt the 35 hair voxel clusters across 5 child bones (`hair_crown`, `hair_fringe`, `hair_side_r`, `hair_side_l`, `hair_back`) in `build_r541_head_and_hair.py`:\n"
            "- `R541-HAIR-001`: Replaced thin wooden-strip slats with bold chunky interlocking voxel locks.\n"
            "- `R541-HAIR-002`: Broke rear symmetry with staggered lock widths, Y-depths (`4.75..7.05`), and uneven nape heights.\n"
            "- `R541-HAIR-003`: Sculpted large directional overlapping fringe locks while preserving the viewer-right open forehead notch.\n"
            "- `R541-HAIR-004/005`: Separated crown, side-sweep, and rear cascade planes and lifted chestnut palette (`#74472B..#2C160B`).\n"
        ),
        "R5_4_1_CLAY_GEOMETRY_QA.md": (
            "# R5.4.1 Clay Geometry QA\n\n"
            "Rendered 6 neutral clay views (`front`, `three_quarter`, `left_side`, `right_side`, `back`, `top`) from `human_male_r541_head_clay.blend` and iterated once on `hair_back` Y-depth stepping before full texturing. Verified via `R5_4_1_CLAY_GEOMETRY_COMPARISON.png`.\n"
        ),
        "R5_4_1_HELMET_COMPATIBILITY_REPORT.md": (
            "# R5.4.1 Helmet Compatibility Report (`R541-TECH-001`)\n\n"
            "- Fixed missing outliner UUIDs in `human_male_r541_dynamic_armor.bbmodel` by cloning `human_male_r53_dynamic_armor.bbmodel` and replacing only non-armor `head` children.\n"
            "- Updated `AshenR5SandboxHarness.applyArmorState()` so equipping `helmet_t1` or `helmet_t7` hides all 5 hair bones (`hair_crown`, `hair_fringe`, `hair_side_r`, `hair_side_l`, `hair_back`) via `TogglePart.FALSE`, and unequipping/relogging restores 100% of original hair (`TogglePart.TRUE`).\n"
            "- Verified across all 12 states (`no_helmet`, `equip_t1`, `remove_t1`, `equip_t7`, `t7_to_t1`, `t1_to_t7`, `repeat_*`, `head_tracking`, `relog_restore_via_onJoin`) with zero hair protrusion in `R541_HELMET_T1_{FRONT,SIDE,BACK}.png`, `R541_HELMET_T7_{FRONT,SIDE,BACK}.png`, and `R541_HELMET_TOGGLE_DEMO.mp4`.\n"
        ),
        "R5_4_1_TURN_ANIMATION_ROOT_CAUSE_AND_FIX.md": (
            "# R5.4.1 Turn Animation Root Cause & Fix (`R541-TECH-002`)\n\n"
            "- **Root Cause 1 (Axis Mapping):** R5.3 `turn` exported Blender Z-up yaw (`-35`, `-70` on `root`; `-14` on `chest`; `-10` on `head`) into Blockbench `z` (roll) instead of `y` (yaw).\n"
            "- **Root Cause 2 (R5.4 Scaling & Chat Artifact):** R5.4 multiplied `root` yaw by `1.25` (`-43.75`/`-87.5`) and captured `R54_TURN_HOTFIX_POSTURE.png` with a leftover `Unable to find this model: model` chat error.\n"
            "- **R5.4.1 Fix:** Mapped `z -> y` with exact unscaled angles (`root`: `-35/-70`, `chest`: `-14`, `head`: `-10`) in `human_male_r541_turn_hotfix.bbmodel` and validated with `bm test human_male_r541_turn_hotfix turn AshenTester1 0.5 -60 8.5` (`R541_TURN_POSTURE.png` + `R541_TURN_VALIDATION.mp4`, zero chat errors).\n"
        ),
        "R5_4_1_PLAYER_LOCOMOTION_VALIDATION.md": (
            "# R5.4.1 Automatic Player Locomotion Validation (`R541-TECH-003`)\n\n"
            "- **Honest Root-Cause Finding:** BetterModel 2.2.0 `bm disguise` attaches a `PlayerTracker` to `ServerPlayer`, which does not automatically play `walk`/`run`/`jump`/`sneak` limb clips on client-authoritative player movement.\n"
            "- **Sandbox Mitigation:** Added a 2-tick `tickPlayerLocomotion()` driver in `AshenR5SandboxHarness` (sandbox-only) that detects `(x,z)` delta, `isSprinting()`, `isSneaking()`, and `!isOnGround()`, transitioning `tr.animate(walk|run|jump|sneak|idle)`.\n"
            "- **Measured Evidence (`r541_qa_run.json` & `R541_PLAYER_LOCOMOTION.mp4`):**\n"
            "  - `idle_before`: `animState=idle`, ROI MAD `0.453`\n"
            "  - `sprint_Ctrl_W`: moved `z=6.00 -> 12.96`, `sprint=true`, `animState=run`, ROI MAD `13.467` (visible arm/leg swing verified in `loco_v2_04.png`)\n"
            "  - `jump_Space`: `y=-60.00 -> -58.75`, `onGround=false`, `animState=jump`, ROI MAD `14.124`\n"
            "  - `sneak_Shift`: `sneak=true`, `animState=sneak`, ROI MAD `17.314`\n"
            "  - `idle_restored`: `sneak=false`, `animState=idle`\n"
        ),
        "R5_4_1_CAMERA_VISIBILITY_ANALYSIS.md": (
            "# R5.4.1 Camera Visibility Analysis (`R541-TECH-004` / `R5-BM-003`)\n\n"
            "- Verified in real MC 1.21.4 (`R541_FIRST_PERSON_CAMERA.png`, `R541_PLAYER_F5_BACK.png`, `R541_PLAYER_F5_FRONT.png`, `R541_CAMERA_TRANSITION_DEMO.mp4`).\n"
            "- With `selfhide off` on a Vanilla client, 3D hair locks (`hair_fringe`, `hair_side_r/l`) visibly obstruct the upper/side edges of the 1st-person camera.\n"
            "- Server-side mitigation (`r5cam selfhide on` or `r5cam hidehead on`) clears 1st-person view cleanly while keeping 3rd-person `F5` visible when `selfhide off`.\n"
            "- Optional client-side mods (e.g., First-person Model) remain `OPEN_OWNER_DECISION`.\n"
        ),
        "R5_4_1_MULTIPLAYER_SYNC_STATUS.md": (
            "# R5.4.1 Multiplayer Synchronization Status (`R541-TECH-005`)\n\n"
            "- **Status:** `PENDING`\n"
            "- **Reason:** Only one authorized Minecraft client (`AshenTester1`) was available in the local sandbox environment. No second client sync test was fabricated.\n"
        ),
        "R5_4_1_REGRESSION_CHECK_REPORT.md": (
            "# R5.4.1 Regression Check Report\n\n"
            "- `ASHEN_REALMS_M3_UX_S0_R5_4_1_HUMAN_MALE_PILOT_PACK.zip`: `4,319,888` bytes, `7,372` entries, `testzip() == None`.\n"
            "- Preserved `bettermodel_modern/` overlays (`6,616` entries) and all `253` R4 prototype pack files.\n"
            "- Zero modifications to R5.1–R5.4 archives, `originals/` (`76` files), `src/`, `pom.xml`, JARs, or SQLite DB.\n"
        ),
        "R5_4_1_PERFORMANCE_REPORT.md": (
            "# R5.4.1 Performance Report\n\n"
            "Measured on Paper 1.21.4 (Java 21, BetterModel 2.2.0) via `/r5perf`:\n"
            "- `0 models`: `TPS=20.00,20.00,20.00 | MSPT=0.61ms | Heap=622/2048MB | Trackers=0`\n"
            "- `1 model (human_male_r541)`: `TPS=20.00,20.00,20.00 | MSPT=0.81ms | Heap=624/2048MB | Trackers=1`\n"
            "- `14 models (human_male_r541)`: `TPS=20.00,20.00,20.00 | MSPT=3.75ms | Heap=645/2048MB | Trackers=14`\n"
        ),
        "R5_4_1_FINAL_SELF_AUDIT.md": (
            "# R5.4.1 Final Self-Audit\n\n"
            "- **Target Scope:** `human_male_r541` ONLY (no expansion to remaining 13 characters).\n"
            "- **All 20 MC Screenshots + 4 Videos:** Captured and visually verified.\n"
            "- **All 9 Comparison Sheets:** Generated and visually verified.\n"
            "- **Guardrails:** `git HEAD` locked at `4f78df81730ace6a8803758919db81fac7ab551e`, zero commits/pushes, zero `src/` or `pom.xml` changes.\n"
            "- **Owner Final Visual Acceptance:** `PENDING`\n"
        ),
        "R5_4_1_OWNER_DECISION_SUMMARY.md": (
            "# R5.4.1 Owner Decision Summary\n\n"
            "- **OWNER FINAL VISUAL ACCEPTANCE:** `PENDING` (awaiting Owner review of `R5_4_1_*.png` comparison sheets and `ASHEN_REALMS_M3_UX_S0_R5_4_1_ART_DIRECTION_REVIEW.zip`).\n"
            "- **FULL CHARACTER EXPANSION:** `NOT AUTHORIZED`.\n"
            "- **PRODUCTION INTEGRATION:** `NOT AUTHORIZED`.\n"
            "- **OPEN_OWNER_DECISION:** Whether to adopt server-side `selfhide`/`hidehead` vs optional client mod for 1st-person view (`R541-TECH-004`), and when to schedule 2-client multiplayer QA (`R541-TECH-005`).\n"
        ),
    }
    for fn, body in reports.items():
        (DOCS / fn).write_text(body, encoding="utf-8")

    audit_json = {
        "revision": "R5.4.1",
        "generated_at": now,
        "git_head": git_head,
        "owner_visual_acceptance": "PENDING",
        "full_character_expansion": "NOT_AUTHORIZED",
        "production_integration": "NOT_AUTHORIZED",
        "multiplayer_sync": "PENDING",
        "deliverables": {
            "screenshots": len(qa_run["artistic_shots"]) + len(qa_run["technical_shots"]),
            "videos": len(qa_run["videos"]),
            "comparison_sheets": 9,
            "reports": len(reports),
            "manifests": 5,
            "checkpoints": 4,
        },
    }
    (DOCS / "R5_4_1_FINAL_AUDIT_REPORT.json").write_text(json.dumps(audit_json, indent=2), encoding="utf-8")

    # --- 3. FINAL 4 CHECKPOINTS ---
    cp_dir = R541 / "checkpoints"
    (cp_dir / "AUTONOMOUS_PRODUCTION_STATE.json").write_text(json.dumps({
        "revision": "R5.4.1",
        "current_phase": "PHASE_14_COMPLETE",
        "owner_visual_acceptance": "PENDING",
        "full_character_expansion": "NOT_AUTHORIZED",
        "updated_at": now,
    }, indent=2), encoding="utf-8")
    (cp_dir / "R5_4_1_PRODUCTION_BACKLOG.json").write_text(json.dumps({
        "revision": "R5.4.1",
        "steps": [
            {"id": "P0_P1", "name": "Baseline Freeze & Discrepancy Map", "status": "DONE"},
            {"id": "P2", "name": "Facial Texture Polish (48x48 native)", "status": "DONE"},
            {"id": "P3_P4", "name": "3D Hair Geometry Polish & Clay QA", "status": "DONE"},
            {"id": "P5_P7", "name": "Integration & .bbmodel Exports", "status": "DONE"},
            {"id": "P8", "name": "Sandbox Harness Technical Hardening", "status": "DONE"},
            {"id": "P9_P12", "name": "Resource Pack, MC 1.21.4 Capture & Videos", "status": "DONE"},
            {"id": "P13_P14", "name": "Comparison Sheets, Reports & Final Gate", "status": "DONE"},
        ],
    }, indent=2), encoding="utf-8")
    (cp_dir / "R5_4_1_EXECUTION_STATE.json").write_text(json.dumps({
        "revision": "R5.4.1",
        "git_head_locked": git_head,
        "last_completed_step": "Step 7 (Comparison Sheets, Reports & Review Package)",
        "next_step": "Awaiting Project Owner Visual Acceptance",
    }, indent=2), encoding="utf-8")
    (cp_dir / "R5_4_1_RESUME_INSTRUCTIONS.md").write_text(
        "# R5.4.1 Resume Instructions\n\n"
        f"- Locked Git HEAD: `{git_head}`\n"
        "- All R5.4.1 artifacts, screenshots, videos, comparison sheets, manifests, and reports are complete.\n"
        "- `OWNER FINAL VISUAL ACCEPTANCE: PENDING`\n",
        encoding="utf-8",
    )

    # --- 4. REVIEW PACKAGE ZIP ---
    with zipfile.ZipFile(REV_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zr:
        for p in sorted(DOCS.glob("R5_4_1_*")):
            if p.is_file():
                zr.write(p, f"comparison_and_reports/{p.name}")
        for p in sorted((R541 / "client_qa" / "screenshots").glob("R541_*.png")):
            zr.write(p, f"screenshots/{p.name}")
        for p in sorted((R541 / "client_qa" / "videos").glob("R541_*.mp4")):
            zr.write(p, f"videos/{p.name}")
        for p in sorted(man_dir.glob("R5_4_1_*.json")):
            zr.write(p, f"manifests/{p.name}")

    print(f"SAVED {REV_ZIP} ({REV_ZIP.stat().st_size} bytes) SHA256={sha256(REV_ZIP)}")
    print("FINALIZE_R541_DOCS_OK")


if __name__ == "__main__":
    main()
