import hashlib
import json
import pathlib
import subprocess
import zipfile

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R54 = ROOT / "asset_workspace" / "m3_ux" / "r5_4"
DOCS = ROOT / "design_workspace" / "M3_UX_COMPLETION"
REVIEW_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R5_4_ART_DIRECTION_REVIEW.zip"
PILOT_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R5_4_HUMAN_MALE_PILOT_PACK.zip"


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


def main() -> None:
    renders_dir = R54 / "renders"
    with zipfile.ZipFile(REVIEW_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zo:
        for p in sorted(DOCS.glob("R5_4_*")):
            if p.is_file():
                zo.write(p, f"reports_and_sheets/{p.name}")
        for p in sorted((R54 / "references").glob("*")):
            if p.is_file():
                zo.write(p, f"references/{p.name}")
        for p in sorted((R54 / "reference_analysis").glob("*")):
            if p.is_file():
                zo.write(p, f"reference_analysis/{p.name}")
        for p in sorted(renders_dir.rglob("*.png")):
            zo.write(p, f"renders/{p.relative_to(renders_dir).as_posix()}")
        for p in sorted((R54 / "textures").glob("*.png")):
            zo.write(p, f"textures/{p.name}")
        for p in sorted((R54 / "bbmodel").glob("*.bbmodel")):
            zo.write(p, f"bbmodel/{p.name}")
        for p in sorted((R54 / "client_qa" / "screenshots").glob("*.png")):
            zo.write(p, f"client_qa/screenshots/{p.name}")
        for p in sorted((R54 / "client_qa" / "metrics").glob("*.json")):
            zo.write(p, f"client_qa/metrics/{p.name}")
        mp4 = R54 / "client_qa" / "videos" / "r5_4_player_locomotion.mp4"
        if mp4.exists():
            zo.write(mp4, f"client_qa/videos/{mp4.name}")

    with zipfile.ZipFile(REVIEW_ZIP, "r") as zc:
        assert zc.testzip() is None
        rcnt = len(zc.namelist())

    local_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    audit = {
        "revision": "R5.4",
        "art_direction": "OPTION F — FULL HEAD RECONSTRUCTION",
        "local_git_head": local_head,
        "pilot_pack": {"name": PILOT_ZIP.name, "bytes": PILOT_ZIP.stat().st_size, "sha256": sha(PILOT_ZIP)},
        "review_zip": {"name": REVIEW_ZIP.name, "bytes": REVIEW_ZIP.stat().st_size, "entries": rcnt, "sha256": sha(REVIEW_ZIP)},
        "protected_baselines": {
            "target_jar": sha(ROOT / "target" / "AshenRPG.jar"),
            "server_jar": sha(ROOT / "server" / "plugins" / "AshenRPG.jar"),
            "db_file": sha(ROOT / "test_runtime_server" / "plugins" / "AshenRPG" / "ashen_realms.db"),
            "originals_count": len(list((ROOT / "asset_workspace" / "m3_ux" / "originals").rglob("*.*"))),
            "r51_pack": sha(ROOT / "ASHEN_REALMS_M3_UX_S0_R5_1_BETTERMODEL_PROTOTYPE_PACK.zip"),
            "r52_pack": sha(ROOT / "ASHEN_REALMS_M3_UX_S0_R5_2_CHARACTER_PILOT_PACK.zip"),
            "r53_pack": sha(ROOT / "ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip"),
            "r531_pack": sha(ROOT / "ASHEN_REALMS_M3_UX_S0_R5_3_1_FACE_POLISH_PACK.zip"),
        },
        "final_stop_gate": {
            "R5.3.1_FACIAL_VARIANTS": "REJECTED",
            "OPTION_F_FULL_HEAD_RECONSTRUCTION": "PROCESSED",
            "OWNER_APPROVED_IMAGE_DRIVEN_ART_DIRECTION": "APPLIED",
            "REFERENCE_SPECIFIC_FACE_AND_3D_HAIR": "PROCESSED",
            "BLENDER_BLOCKBENCH_BETTERMODEL_EXPORT": "VERIFIED",
            "ACTUAL_MINECRAFT_CLIENT_EVIDENCE": "READY",
            "OWNER_FINAL_VISUAL_ACCEPTANCE": "PENDING",
            "FULL_CHARACTER_EXPANSION": "NOT_AUTHORIZED",
            "PRODUCTION_INTEGRATION": "NOT_AUTHORIZED",
        },
    }
    (DOCS / "R5_4_FINAL_AUDIT_REPORT.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    (R54 / "checkpoints" / "AUTONOMOUS_PRODUCTION_STATE.json").write_text(
        json.dumps({"revision": "R5.4", "status": "COMPLETE_AWAITING_OWNER", "final_stop_gate": audit["final_stop_gate"]}, indent=2),
        encoding="utf-8",
    )
    (R54 / "manifests" / "R5_4_PRODUCTION_BACKLOG.json").write_text(
        json.dumps({"phases_completed": [f"PHASE_{i}" for i in range(12)]}, indent=2),
        encoding="utf-8",
    )
    (R54 / "manifests" / "R5_4_DEFECT_REGISTER.json").write_text(
        json.dumps({
            "resolved": ["R54-UV-ROTATION-90DEG", "R54-HEAD-BONE-OFFSET", "R54-FRINGE-BROW-CLIP", "R54-DYN-ARMOR-NPE", "R53-TECH-ANIM-TURN"],
            "open_known": [
                "R54-HELMET-SIDE-HAIR-POKE (harness TogglePart hides hair_crown only)",
                "R5-BM-003 (selfhide hides F5 tracker from self due to Vanilla protocol)",
                "MULTIPLAYER_QA (PENDING single local client)",
            ],
        }, indent=2),
        encoding="utf-8",
    )
    (R54 / "manifests" / "R5_4_QA_RESULTS.json").write_text(
        json.dumps({"all_13_artistic_gates": "PASS", "player_locomotion": "PASS", "turn_hotfix": "PASS", "owner_acceptance": "PENDING"}, indent=2),
        encoding="utf-8",
    )
    (R54 / "manifests" / "R5_4_ASSET_MANIFEST.json").write_text(
        json.dumps({"pilot_pack": audit["pilot_pack"], "review_zip": audit["review_zip"]}, indent=2),
        encoding="utf-8",
    )
    (R54 / "checkpoints" / "R5_4_RESUME_INSTRUCTIONS.md").write_text(
        "# R5.4 Resume / Next Gate\n- Awaiting Project Owner visual review of `ASHEN_REALMS_M3_UX_S0_R5_4_ART_DIRECTION_REVIEW.zip` and `R5_4_*_COMPARISON.png`.\n- Do NOT expand to remaining 13 characters until explicit Owner approval.\n",
        encoding="utf-8",
    )
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
