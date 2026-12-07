import hashlib
import json
import pathlib
import shutil
import sys
import time
import zipfile

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "client_qa" / "manifests"))
from rcon_client import RconClient  # noqa: E402

R53_BB_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_3" / "bbmodel"
SB_MODELS = ROOT / ".runtime_sandbox" / "m3_ux_r5_bettermodel" / "plugins" / "BetterModel" / "models"
BM_BUILD = ROOT / ".runtime_sandbox" / "m3_ux_r5_bettermodel" / "plugins" / "BetterModel" / "build.zip"
SB_LOG = ROOT / ".runtime_sandbox" / "m3_ux_r5_bettermodel" / "logs" / "latest.log"
R4_DIR = ROOT / "asset_workspace" / "m3_ux" / "prototype_pack_r4"

OUT_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip"
R51_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R5_1_BETTERMODEL_PROTOTYPE_PACK.zip"
R52_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R5_2_CHARACTER_PILOT_PACK.zip"

EXPECTED_R51_SHA = "8E24B95022B2AA87DA00C5818D563214F62E9AF508D5D336FDA4C045FD468AA9"
EXPECTED_R52_SHA = "893868897247D7660AAA5A22859242FE253C7ADF25C01F6CE723F54C58A4E986"


def sha256_upper(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


def main() -> None:
    target_names = ["human_male_r53.bbmodel", "human_male_r53_dynamic_armor.bbmodel"]
    bb_files = [R53_BB_DIR / n for n in target_names if (R53_BB_DIR / n).exists()]
    if not bb_files:
        raise SystemExit(f"No {target_names} found under {R53_BB_DIR}")

    copied = []
    bb_audit = {}
    for bf in bb_files:
        raw_bb = json.loads(bf.read_text(encoding="utf-8"))
        elems = raw_bb.get("elements", [])
        vis_armor = [
            e.get("name", "")
            for e in elems
            if e.get("visibility", True) is not False
            and any(tag in e.get("name", "").lower() for tag in ("armor_t1", "armor_t7", "t1_helm", "t7_helm", "t1_chest", "t1_leg", "t1_boot"))
        ]
        bb_audit[bf.name] = {
            "total_elements": len(elems),
            "animations": [a.get("name") for a in raw_bb.get("animations", [])],
            "default_visible_test_armor_elements": vis_armor,
        }
        dst = SB_MODELS / bf.name
        shutil.copy2(bf, dst)
        copied.append(bf.name)

    with RconClient() as rc:
        reload_resp = rc.cmd("bm reload").strip()
    time.sleep(2.5)

    # Verify build.zip updated and check server log tail
    log_tail = SB_LOG.read_text(encoding="utf-8", errors="replace").splitlines()[-35:]

    entries: dict[str, bytes] = {}
    with zipfile.ZipFile(BM_BUILD, "r") as zb:
        for info in zb.infolist():
            if not info.is_dir():
                entries[info.filename.replace("\\", "/")] = zb.read(info.filename)

    collisions = []
    for f in R4_DIR.rglob("*"):
        if f.is_file():
            rel = f.relative_to(R4_DIR).as_posix()
            if rel == "pack.mcmeta":
                continue  # preserve BetterModel build.zip overlays!
            if rel in entries:
                collisions.append(rel)
            entries[rel] = f.read_bytes()

    meta = json.loads(entries["pack.mcmeta"].decode("utf-8"))
    assert meta.get("pack", {}).get("pack_format") == 46, f"Unexpected pack_format: {meta}"
    assert "overlays" in meta, f"Missing BetterModel overlays in pack.mcmeta: {meta}"
    meta["pack"]["description"] = "ASHEN REALMS M3-UX-S0 R5.3 Human Male Pilot Pack (MC 1.21.4)"
    entries["pack.mcmeta"] = json.dumps(meta, indent=2).encode("utf-8")

    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zo:
        for k in sorted(entries):
            zo.writestr(k, entries[k])

    with zipfile.ZipFile(OUT_ZIP, "r") as zchk:
        bad = zchk.testzip()
        assert bad is None, f"Corrupt entry in R5.3 pack: {bad}"

    r53_sha = sha256_upper(OUT_ZIP)
    r53_sha1 = hashlib.sha1(OUT_ZIP.read_bytes()).hexdigest()
    r51_sha = sha256_upper(R51_ZIP)
    r52_sha = sha256_upper(R52_ZIP)
    assert r51_sha == EXPECTED_R51_SHA, f"R5.1 SHA mismatch: {r51_sha}"
    assert r52_sha == EXPECTED_R52_SHA, f"R5.2 SHA mismatch: {r52_sha}"

    mc_dir = pathlib.Path.home() / "AppData" / "Roaming" / ".minecraft"
    mc_rp = mc_dir / "resourcepacks" / OUT_ZIP.name
    shutil.copy2(OUT_ZIP, mc_rp)

    opt_p = mc_dir / "options.txt"
    raw = opt_p.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    lines = raw.decode("utf-8").splitlines()
    new_lines = []
    for ln in lines:
        if ln.startswith("resourcePacks:"):
            new_lines.append(f'resourcePacks:["vanilla","file/{OUT_ZIP.name}"]')
        elif ln.startswith("pauseOnLostFocus:"):
            new_lines.append("pauseOnLostFocus:false")
        else:
            new_lines.append(ln)
    opt_p.write_bytes(("\r\n".join(new_lines) + "\r\n").encode("utf-8"))

    manifest = {
        "pack_name": OUT_ZIP.name,
        "pack_bytes": OUT_ZIP.stat().st_size,
        "entry_count": len(entries),
        "collisions": collisions,
        "pack_format": meta["pack"]["pack_format"],
        "overlays_count": len(meta.get("overlays", {}).get("entries", [])),
        "sha256": r53_sha,
        "sha1": r53_sha1,
        "copied_bbmodels": copied,
        "bbmodel_audit": bb_audit,
        "bm_reload_response": reload_resp,
        "r51_untouched_sha256": r51_sha,
        "r52_untouched_sha256": r52_sha,
        "server_log_tail": log_tail[-12:],
    }
    out_manifest = ROOT / "asset_workspace" / "m3_ux" / "r5_3" / "client_qa" / "metrics" / "r5_3_pack_build_manifest.json"
    out_manifest.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
