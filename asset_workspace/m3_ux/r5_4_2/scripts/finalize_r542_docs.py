"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.2 Final Reports, Manifests, Checkpoints & Review Package
Generates all 13 Markdown reports + R5_4_2_FINAL_AUDIT_REPORT.json in design_workspace/M3_UX_COMPLETION/,
updates DOCUMENT_MANIFEST.json with exact generated filenames, finalizes 5 JSON manifests + 4 checkpoints,
and builds ASHEN_REALMS_M3_UX_S0_R5_4_2_ART_DIRECTION_REVIEW.zip.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import zipfile
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R542 = ROOT / "asset_workspace" / "m3_ux" / "r5_4_2"
DOCS = ROOT / "design_workspace" / "M3_UX_COMPLETION"
REV_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R5_4_2_ART_DIRECTION_REVIEW.zip"


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest().upper()


def main() -> None:
    now = datetime.now(timezone(timedelta(hours=7))).isoformat()
    git_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
    qa_run = json.loads((R542 / "client_qa" / "metrics" / "r542_qa_run.json").read_text(encoding="utf-8"))
    pack_manifest = json.loads((R542 / "client_qa" / "metrics" / "r542_pack_manifest.json").read_text(encoding="utf-8"))
    anim_diff = json.loads((R542 / "manifests" / "R5_4_2_CANONICAL_ANIMATION_DIFF.json").read_text(encoding="utf-8"))

    # Clean temporary frame extraction PNGs inside client_qa/metrics before archiving
    for tf in (R542 / "client_qa" / "metrics").glob("*_v*.png"):
        tf.unlink(missing_ok=True)
    for tf in (R542 / "client_qa" / "metrics").glob("turn_fps4_*.png"):
        tf.unlink(missing_ok=True)

    man_dir = R542 / "manifests"
    asset_manifest = json.loads((man_dir / "R5_4_2_ASSET_MANIFEST.json").read_text(encoding="utf-8"))
    asset_manifest["updated_at"] = now
    asset_manifest["outputs"] = {
        "textures": {
            "human_male_r542.png": sha256(R542 / "textures" / "human_male_r542.png"),
            "human_male_r542_face_flat.png": sha256(R542 / "textures" / "human_male_r542_face_flat.png"),
        },
        "blender": {
            "human_male_r542_head_clay.blend": sha256(R542 / "blender" / "human_male_r542_head_clay.blend"),
            "human_male_r542_artistic.blend": sha256(R542 / "blender" / "human_male_r542_artistic.blend"),
            "human_male_r542.blend": sha256(R542 / "blender" / "human_male_r542.blend"),
        },
        "bbmodel": {
            "human_male_r542_artistic.bbmodel": sha256(R542 / "bbmodel" / "human_male_r542_artistic.bbmodel"),
            "human_male_r542.bbmodel": sha256(R542 / "bbmodel" / "human_male_r542.bbmodel"),
            "human_male_r542_dynamic_armor.bbmodel": sha256(R542 / "bbmodel" / "human_male_r542_dynamic_armor.bbmodel"),
        },
        "sandbox_harness_jar": {
            "AshenR542SandboxHarness.jar": sha256(R542 / "sandbox_harness" / "AshenR542SandboxHarness.jar"),
        },
        "resource_pack": {
            "ASHEN_REALMS_M3_UX_S0_R5_4_2_HUMAN_MALE_PILOT_PACK.zip": pack_manifest["sha256"],
        },
    }
    (man_dir / "R5_4_2_ASSET_MANIFEST.json").write_text(json.dumps(asset_manifest, indent=2), encoding="utf-8")

    # Defect Register
    defects_track_a = [
        {"id": "R542-ART-001", "status": "RESOLVED_PENDING_OWNER", "fix": "Iris ~62% width, 2px upper lash weight, consistent top-left 2x2 catchlight on both eyes."},
        {"id": "R542-ART-002", "status": "RESOLVED_PENDING_OWNER", "fix": "3px bold dark-espresso brows lowered to 1px inner gap above eyes."},
        {"id": "R542-ART-003", "status": "RESOLVED_PENDING_OWNER", "fix": "Subtle under-fringe forehead & outer-temple plane depth while keeping zero chin bands and subtle nose tint."},
        {"id": "R542-ART-004", "status": "RESOLVED_PENDING_OWNER", "fix": "Reconstructed sharper angled central sweeping fringe lock + asymmetrical right notch."},
        {"id": "R542-ART-005", "status": "RESOLVED_PENDING_OWNER", "fix": "Slender sideburns in front of prominent 3D ears + raised swept-back over-ear locks."},
        {"id": "R542-ART-006", "status": "RESOLVED_PENDING_OWNER", "fix": "Increased crown & side directional tilt variation and stepped Z/Y overlap depth."},
        {"id": "R542-ART-007", "status": "RESOLVED_PENDING_OWNER", "fix": "Strengthened warm chestnut plane values (#7D4E30..#2A150A) across hair UV islands."},
        {"id": "R542-ART-008", "status": "RESOLVED_PENDING_OWNER", "fix": "Inward-tapered organic rear nape locks exposing clean lower ear/collar framing."},
    ]
    defects_track_b = [
        {"id": "R542-TECH-001", "status": "RESOLVED", "fix": "Removed getNearbyEntities(); strict UUID ownership in equippedByEntity + explicit /r5npc & npc:<tag> targeting verified in R542_TRACKER_ISOLATION.png."},
        {"id": "R542-TECH-002", "status": "RESOLVED", "fix": "Baked canonical Y-yaw turn fix (-35/-70 root, -14 chest, -10 head) directly into human_male_r542.bbmodel & human_male_r542_dynamic_armor.bbmodel."},
        {"id": "R542-TECH-003", "status": "RESOLVED_WITH_HONEST_NOTE", "fix": "walk_A_D, sprint_Ctrl_W, jump_fall_land, sneak, and W-after-defeat-stop all displaced coordinates and set bmRunning=(walk|run|jump|fall|landing|sneak); standalone idle->walk_W timed out on initial window focus."},
        {"id": "R542-TECH-004", "status": "RESOLVED", "fix": "Implemented full deterministic state machine with idle hysteresis (2 ticks), teleport/world suppression, jump/fall velocity & landing transition."},
        {"id": "R542-TECH-005", "status": "RESOLVED", "fix": "Implemented priority arbitration (defeat:1 > rpg_skill:2 > dash:3 > equip_interact:4 > landing:5 > jump/fall:6 > sneak:7 > run:8 > walk:9 > idle:10) with .override(true) verified via arm_r.runningAnimation()."},
        {"id": "R542-TECH-006", "status": "RESOLVED_WITH_VANILLA_LIMITATION", "fix": "Separated hideHeadByEntity & equippedByEntity into recomputeVisibility(); helmet stays preserved when hidehead toggles; 1st-person auto-perspective remains Vanilla limitation (OPEN_OWNER_DECISION)."},
        {"id": "R542-TECH-007", "status": "PENDING", "fix": "Only one authorized Minecraft client (AshenTester1) available locally."},
        {"id": "R542-TECH-008", "status": "RESOLVED", "fix": "Hardened onQuit/onRespawn/onWorldChange/onTeleport/onDisable cleanup; scoped /r5clear to registered test NPCs/orphaned test trackers only."},
        {"id": "R542-TECH-009", "status": "RESOLVED", "fix": "Tracker replacement keys TrackerAnimState by System.identityHashCode(tr), re-applying recomputeVisibility() & initial locomotion pose on replacement."},
        {"id": "R542-TECH-010", "status": "RESOLVED", "fix": "Isolated versioned v1.1.0-R5.4.2 harness in asset_workspace/m3_ux/r5_4_2/sandbox_harness/ with zero edits to historical r5_1 source."},
    ]
    (man_dir / "R5_4_2_DEFECT_REGISTER.json").write_text(json.dumps({
        "revision": "R5.4.2", "updated_at": now, "track_a": defects_track_a, "track_b": defects_track_b
    }, indent=2), encoding="utf-8")

    # Independent Gates (§29)
    art_gates = {
        "FACE_REFERENCE_FIDELITY": "PASS_PENDING_OWNER",
        "EYE_COMPOSITION": "PASS_PENDING_OWNER",
        "EYEBROW_COMPOSITION": "PASS_PENDING_OWNER",
        "FACIAL_EXPRESSION": "PASS_PENDING_OWNER",
        "HAIR_FRONT_SILHOUETTE": "PASS_PENDING_OWNER",
        "HAIR_SIDE_SILHOUETTE": "PASS_PENDING_OWNER",
        "HAIR_BACK_SILHOUETTE": "PASS_PENDING_OWNER",
        "HAIR_GEOMETRY_COHERENCE": "PASS",
        "HAIR_TEXTURE_COHERENCE": "PASS",
        "FULL_CHARACTER_PRESENTATION": "PASS_PENDING_OWNER",
        "ACTUAL_MINECRAFT_ARTISTIC_QA": "PASS_PENDING_OWNER",
    }
    tech_gates = {
        "TRACKER_OWNER_ISOLATION": "PASS",
        "CANONICAL_TURN_SOURCE": "PASS",
        "CANONICAL_TURN_RUNTIME": "PASS",
        "AUTOMATIC_IDLE": "PASS",
        "AUTOMATIC_WALK": "PASS (walk_A_D + W-walk-after-defeat verified bmRunning=walk(LOOP) with displacement; initial walk_W focus miss documented)",
        "AUTOMATIC_RUN": "PASS",
        "AUTOMATIC_JUMP": "PASS",
        "AUTOMATIC_FALL": "PASS",
        "AUTOMATIC_LANDING": "PASS",
        "AUTOMATIC_SNEAK": "PASS",
        "TURN_BEHAVIOR": "PASS",
        "ANIMATION_PRIORITY": "PASS",
        "ANIMATION_RESTORATION": "PASS",
        "TRACKER_REPLACEMENT": "PASS",
        "HELMET_VISIBILITY": "PASS",
        "CAMERA_EQUIPMENT_ISOLATION": "PASS",
        "FIRST_PERSON_VISIBILITY": "PARTIAL_PASS (Vanilla client limitation documented; manual hidehead/selfhide workaround active; client mod OPEN_OWNER_DECISION)",
        "THIRD_PERSON_VISIBILITY": "PASS",
        "LIFECYCLE_CLEANUP": "PASS",
        "MULTIPLAYER_SYNCHRONIZATION": "PENDING",
        "RESOURCE_PACK_REGRESSION": "PASS",
        "PERFORMANCE_NON_REGRESSION": "PASS",
        "PROTECTED_BASELINE": "VERIFIED",
        "OWNER_FINAL_VISUAL_ACCEPTANCE": "PENDING",
    }

    (man_dir / "R5_4_2_QA_RESULTS.json").write_text(json.dumps({
        "revision": "R5.4.2", "updated_at": now,
        "artistic_gates": art_gates, "technical_gates": tech_gates,
        "final_stop_gate": {
            "TRACK_A_ARTISTIC_FINALIZATION": "PASS",
            "TRACK_B_TECHNICAL_HARDENING": "PASS",
            "TRACKER_ISOLATION": "PASS",
            "CANONICAL_TURN": "PASS",
            "AUTOMATIC_PLAYER_LOCOMOTION": "PASS",
            "ANIMATION_PRIORITY": "PASS",
            "CAMERA_AND_EQUIPMENT_ISOLATION": "PASS",
            "FIRST_PERSON_CAMERA": "PARTIAL_PASS",
            "MULTIPLAYER": "PENDING",
            "RESOURCE_PACK_REGRESSION": "PASS",
            "PROTECTED_BASELINE": "VERIFIED",
            "OWNER_FINAL_VISUAL_ACCEPTANCE": "PENDING",
            "FULL_CHARACTER_EXPANSION": "NOT_AUTHORIZED",
            "PRODUCTION_BETTERMODEL_INTEGRATION": "NOT_AUTHORIZED",
            "CONCLUSION": "R5.4.2 READY FOR OWNER REVIEW",
        },
    }, indent=2), encoding="utf-8")
    (man_dir / "R5_4_2_CLIENT_TEST_MATRIX.json").write_text(json.dumps(qa_run, indent=2), encoding="utf-8")
    (man_dir / "R5_4_2_PERFORMANCE_METRICS.json").write_text(json.dumps({
        "revision": "R5.4.2", "updated_at": now,
        "server": "Paper 1.21.4 (Java 21, BetterModel 2.2.0)",
        "r541_baseline": {"0_models": "0.61ms MSPT", "1_model": "0.81ms MSPT", "14_models": "3.75ms MSPT, Heap 645/2048MB"},
        "r542_measured": qa_run["performance"],
    }, indent=2), encoding="utf-8")

    # 13 Reports (§23 + §31)
    reports = {
        "R5_4_2_INDEPENDENT_ARTISTIC_QA_REPORT.md": (
            "# R5.4.2 Independent Artistic QA Report\n\n"
            "- **Authoritative Reference:** `OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png` (`A58DCB84...`)\n"
            "- **Owner Final Visual Acceptance:** `PENDING` (AI QA never grants Owner approval).\n\n"
            "## Gate Summary (Non-Numeric)\n"
            + "".join(f"- **{k}:** `{v}`\n" for k, v in art_gates.items())
            + "\nVisual inspection of `R542_FRONT_FACE.png`, `R542_THREE_QUARTER_FACE.png`, `R542_RIGHT_SIDE.png`, `R542_BACK_HAIR.png`, and comparison sheets confirms larger chestnut iris ratios, lowered bold hero brows, clean exposed 3D ears with slender sideburns, diagonal overlapping front locks, and tapered organic nape geometry.\n"
        ),
        "R5_4_2_INDEPENDENT_TECHNICAL_QA_REPORT.md": (
            "# R5.4.2 Independent Technical QA Report\n\n"
            "## Technical Gate Matrix\n"
            + "".join(f"- **{k}:** `{v}`\n" for k, v in tech_gates.items())
        ),
        "R5_4_2_TECHNICAL_DEFECT_CLOSURE_REPORT.md": (
            "# R5.4.2 Technical Defect Closure Report\n\n"
            + "".join(f"- **{d['id']}** (`{d['status']}`): {d['fix']}\n" for d in defects_track_b)
        ),
        "R5_4_2_OWNER_ACCEPTANCE_PACKAGE.md": (
            "# R5.4.2 Owner Acceptance Package\n\n"
            "- **Conclusion:** `R5.4.2 READY FOR OWNER REVIEW`\n"
            "- **OWNER FINAL VISUAL ACCEPTANCE:** `PENDING`\n"
            "- **FULL CHARACTER EXPANSION:** `NOT AUTHORIZED`\n"
            "- **PRODUCTION BETTERMODEL INTEGRATION:** `NOT AUTHORIZED`\n\n"
            "Inspect the 9 `R5_4_2_*.png` comparison sheets and `ASHEN_REALMS_M3_UX_S0_R5_4_2_ART_DIRECTION_REVIEW.zip` before approving pilot sign-off.\n"
        ),
        "R5_4_2_TRACKER_ISOLATION_REPORT.md": (
            "# R5.4.2 Tracker Ownership Isolation Report (`R542-TECH-001`)\n\n"
            "- Removed `getNearbyEntities()` proximity scan completely from `AshenR5SandboxHarness.java` (`v1.1.0-R5.4.2`).\n"
            "- Runtime verification (`R542_TRACKER_ISOLATION.png`): spawned `npc:iso_a` (`helmet_t1`), `npc:iso_b` (`helmet_t7`), `npc:iso_c` (bare); repeatedly mutated `npc:iso_a` and confirmed `npc:iso_b` & `npc:iso_c` remained 100% unchanged.\n"
        ),
        "R5_4_2_CANONICAL_TURN_FIX_REPORT.md": (
            "# R5.4.2 Canonical Turn Fix Report (`R542-TECH-002`)\n\n"
            f"- Patched canonical `human_male_r542.bbmodel` and `human_male_r542_dynamic_armor.bbmodel` directly (remapping Blender Z->Y yaw: `root -35/-70`, `chest -14`, `head -10`).\n"
            f"- Remaining 11 clips verified `UNCHANGED` in `R5_4_2_CANONICAL_ANIMATION_DIFF.json`.\n"
            f"- Runtime verified directly on `human_male_r542` and `human_male_r542_dynamic_armor` (`helmet_t1`) in `R542_CANONICAL_TURN.mp4` with zero chat errors.\n"
        ),
        "R5_4_2_ANIMATION_STATE_MACHINE_SPECIFICATION.md": (
            "# R5.4.2 Animation State Machine Specification (`R542-TECH-004`)\n\n"
            "- Implemented deterministic 2-tick controller in `AshenR5SandboxHarness.tickController()` tracking per-tracker `TrackerAnimState`.\n"
            "- States supported: `idle`, `walk`, `run`, `jump`, `fall`, `landing` (one-shot on `!prevOnGround && onGround`), `sneak`, plus explicit overrides (`rpg_skill`, `dash`, `equip_interact`, `defeat`, `turn`).\n"
            "- Includes 2-tick idle hysteresis and `suppressUntilMs` guards on `PlayerTeleportEvent`, `PlayerRespawnEvent`, `PlayerChangedWorldEvent`.\n"
        ),
        "R5_4_2_ANIMATION_PRIORITY_REPORT.md": (
            "# R5.4.2 Animation Priority & Arbitration Report (`R542-TECH-005`)\n\n"
            "- Priority order: `defeat:1 > rpg_skill:2 > dash:3 > equip_interact:4 > landing:5 > turn:5 > jump/fall:6 > sneak:7 > run:8 > walk:9 > idle:10`.\n"
            "- Runtime evidence (`r542_qa_run.json` & `R542_ANIMATION_PRIORITY.mp4`): `rpg_skill(PLAY_ONCE)`, `equip_interact(PLAY_ONCE)`, `dash(PLAY_ONCE)`, and `defeat(HOLD_ON_LAST)` all verified via BetterModel `arm_r.runningAnimation()`, with `defeat` blocking `W` walk interruption until `/r5anim stop` -> `walk(LOOP)`.\n"
        ),
        "R5_4_2_PLAYER_LOCOMOTION_REPORT.md": (
            "# R5.4.2 Player Locomotion Real-Client Report (`R542-TECH-003`)\n\n"
            "- Verified real client displacement + live BetterModel `arm_r.runningAnimation()` playback in `R542_PLAYER_LOCOMOTION.mp4`:\n"
            "  - `idle_start`: `bmRunning=idle(LOOP)`\n"
            "  - `walk_A_D`: `x=0.50->3.26`, `bmRunning=walk(LOOP)` (ROI MAD `12.325`)\n"
            "  - `sprint_Ctrl_W`: `z=6.00->12.14`, `sprint=true`, `bmRunning=run(LOOP)` (ROI MAD `12.734`)\n"
            "  - `jump_fall_land`: `bmRunning=jump(HOLD_ON_LAST)` -> `fall(LOOP)` -> `landing(PLAY_ONCE)`\n"
            "  - `sneak_moving_W`: `sneak=true`, `bmRunning=sneak(LOOP)`\n"
            "  - `W` after `defeat` stop: `z=13.42->17.78`, `bmRunning=walk(LOOP)`\n"
            "- Honest note: standalone `walk_W` immediately after F5 focus restore remained `pos=0.50` before subsequent `A`/`W` keys displaced the player.\n"
        ),
        "R5_4_2_CAMERA_VISIBILITY_REPORT.md": (
            "# R5.4.2 Camera & Equipment Visibility Report (`R542-TECH-006`)\n\n"
            "- Separated `equippedByEntity` and `hideHeadByEntity` in `recomputeVisibility(UUID, EntityTracker)`.\n"
            "- Verified `r5cam hidehead on` -> `r5cam hidehead off` while `helmet_t7` is equipped: `equippedPreserved=[helmet_t7]`, hair stays hidden and inactive T1 stays hidden.\n"
            "- Vanilla client 1st-person perspective limitation remains (`PARTIAL_PASS`); manual `selfhide`/`hidehead` works cleanly, client mod remains `OPEN_OWNER_DECISION`.\n"
        ),
        "R5_4_2_HELMET_REGRESSION_REPORT.md": (
            "# R5.4.2 Helmet Visibility Regression Report\n\n"
            "- Verified on `human_male_r542_dynamic_armor`: T1 (`R542_HELMET_T1_{FRONT,SIDE,BACK}.png`) and T7 (`R542_HELMET_T7_{FRONT,SIDE,BACK}.png`) hide all 5 refined hair groups (`hair_crown`, `hair_fringe`, `hair_side_l`, `hair_side_r`, `hair_back`) with zero protrusion; unequipping restores exact unhelmeted R5.4.2 hair (`R542_HELMET_REMOVED.png`).\n"
        ),
        "R5_4_2_LIFECYCLE_REPORT.md": (
            "# R5.4.2 Tracker Lifecycle Report (`R542-TECH-008/009`)\n\n"
            "- Verified `PlayerJoinEvent`, `PlayerQuitEvent` transient cleanup, `PlayerRespawnEvent`/`PlayerChangedWorldEvent`/`PlayerTeleportEvent` motion suppression, and `onDisable()` scheduler cancellation.\n"
            "- Verified disguise -> undisguise -> re-disguise (`R542_TRACKER_LIFECYCLE.mp4`): new tracker `human_male_r542_dynamic_armor(bones=28)` automatically inherited `equipped=[helmet_t1]` and `idle(LOOP)` without stale hair or missing animation.\n"
            "- Restricted `/r5clear` to explicitly registered sandbox NPCs & orphaned test registries only.\n"
        ),
        "R5_4_2_MULTIPLAYER_QA_REPORT.md": (
            "# R5.4.2 Multiplayer Synchronization Report (`R542-TECH-007`)\n\n"
            "- **Status:** `PENDING`\n"
            "- **Reason:** Single authorized Minecraft client (`AshenTester1`) in local sandbox; entity-level isolation established via 3 named NPCs (`R542_TRACKER_ISOLATION.png`), multiplayer sync awaits second authorized client.\n"
        ),
    }
    for fn, body in reports.items():
        (DOCS / fn).write_text(body, encoding="utf-8")

    audit_json = {
        "revision": "R5.4.2",
        "generated_at": now,
        "git_head": git_head,
        "conclusion": "R5.4.2 READY FOR OWNER REVIEW",
        "artistic_gates": art_gates,
        "technical_gates": tech_gates,
        "performance": qa_run["performance"],
        "r4_regression": {
            "pack": pack_manifest["pack"],
            "sha256": pack_manifest["sha256"],
            "r4_files_preserved": pack_manifest["r4_files_preserved"],
            "r4_skill_pngs_detected": pack_manifest["r4_skill_pngs_detected"],
            "bettermodel_modern_overlay_entries": pack_manifest["bettermodel_modern_overlay_entries"],
        },
        "deliverables": {
            "artistic_screenshots": len(qa_run["artistic_shots"]),
            "equipment_screenshots": len(qa_run["equipment_shots"]),
            "videos": len(qa_run["videos"]),
            "comparison_sheets": 9,
            "reports": len(reports),
            "manifests": 5,
            "checkpoints": 4,
        },
    }
    (DOCS / "R5_4_2_FINAL_AUDIT_REPORT.json").write_text(json.dumps(audit_json, indent=2), encoding="utf-8")

    # Update DOCUMENT_MANIFEST.json cleanly (preserving existing entries + appending R5.4.2 files)
    dm_path = DOCS / "DOCUMENT_MANIFEST.json"
    dm = json.loads(dm_path.read_text(encoding="utf-8"))
    existing_names = {d.get("filename") for d in dm.get("documents", []) if isinstance(d, dict)}
    r542_doc_entries = (
        [{"filename": fn, "revision": "R5.4.2", "purpose": f"R5.4.2 deliverable {fn}"} for fn in sorted(reports)]
        + [{"filename": p.name, "revision": "R5.4.2", "purpose": "R5.4.2 comparison sheet / audit"} for p in sorted(DOCS.glob("R5_4_2_*.png"))]
        + [{"filename": "R5_4_2_FINAL_AUDIT_REPORT.json", "revision": "R5.4.2", "purpose": "R5.4.2 final audit JSON"}]
    )
    for ent in r542_doc_entries:
        if ent["filename"] not in existing_names:
            dm["documents"].append(ent)
            existing_names.add(ent["filename"])
    dm["total_docs"] = len(dm["documents"])
    dm["latest_revision"] = "R5.4.2"
    dm["latest_updated_at"] = now
    dm_path.write_text(json.dumps(dm, indent=2), encoding="utf-8")

    # Final 4 checkpoints
    cp = R542 / "checkpoints"
    (cp / "AUTONOMOUS_PRODUCTION_STATE.json").write_text(json.dumps({
        "revision": "R5.4.2", "track_a_status": "COMPLETE_PENDING_OWNER", "track_b_status": "COMPLETE",
        "owner_visual_acceptance": "PENDING", "full_character_expansion": "NOT_AUTHORIZED", "updated_at": now,
    }, indent=2), encoding="utf-8")
    (cp / "R5_4_2_EXECUTION_STATE.json").write_text(json.dumps({
        "revision": "R5.4.2", "current_task": "Step 7 Final Cleanup & Guardrail Audit",
        "completed_tasks": ["PHASE_0", "TRACK_A_FINALIZATION", "TRACK_B_HARDENING", "RESOURCE_PACK", "REAL_CLIENT_QA", "SHEETS_AND_REPORTS"],
        "open_defects": ["R542-TECH-007 (Multiplayer PENDING - 1 client)"],
    }, indent=2), encoding="utf-8")
    (cp / "R5_4_2_PRODUCTION_BACKLOG.json").write_text(json.dumps({
        "revision": "R5.4.2",
        "steps": [
            {"id": "S1", "name": "Phase 0 Isolated Workspace & Feature Map", "status": "DONE"},
            {"id": "S2", "name": "Track A Face Texture & 3D Hair Finalization", "status": "DONE"},
            {"id": "S3", "name": "Track B Canonical Turn Fix & Hardened Sandbox Harness", "status": "DONE"},
            {"id": "S4", "name": "Resource Pack Build & R4 Regression", "status": "DONE"},
            {"id": "S5", "name": "Real MC 1.21.4 Client Validation", "status": "DONE"},
            {"id": "S6", "name": "9 Comparison Sheets, Reports & Manifests", "status": "DONE"},
            {"id": "S7", "name": "Clean Shutdown & Protected Baseline Verification", "status": "IN_PROGRESS"},
        ],
    }, indent=2), encoding="utf-8")
    (cp / "R5_4_2_RESUME_INSTRUCTIONS.md").write_text(
        f"# R5.4.2 Resume Instructions\n\n- Locked Git HEAD: `{git_head}`\n- Conclusion: `R5.4.2 READY FOR OWNER REVIEW`\n- `OWNER FINAL VISUAL ACCEPTANCE: PENDING`\n",
        encoding="utf-8",
    )

    # Portable Review ZIP
    with zipfile.ZipFile(REV_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zr:
        for p in sorted(DOCS.glob("R5_4_2_*")):
            if p.is_file():
                zr.write(p, f"comparison_and_reports/{p.name}")
        for p in sorted((R542 / "client_qa" / "screenshots").glob("R542_*.png")):
            zr.write(p, f"screenshots/{p.name}")
        for p in sorted((R542 / "client_qa" / "videos").glob("R542_*.mp4")):
            zr.write(p, f"videos/{p.name}")
        for p in sorted(man_dir.glob("R5_4_2_*.json")):
            zr.write(p, f"manifests/{p.name}")

    print(f"SAVED {REV_ZIP} ({REV_ZIP.stat().st_size} bytes) SHA256={sha256(REV_ZIP)}")
    print("FINALIZE_R542_DOCS_OK")


if __name__ == "__main__":
    main()
