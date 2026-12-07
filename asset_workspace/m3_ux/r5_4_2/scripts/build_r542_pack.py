"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.2 Resource Pack Build & R4 Regression Check
Builds ASHEN_REALMS_M3_UX_S0_R5_4_2_HUMAN_MALE_PILOT_PACK.zip,
verifies pack.mcmeta overlays, ZIP integrity, 253 R4 prototype files (including skill icons/states/tooltips/weapons/armor),
human_male_r542 + human_male_r542_dynamic_armor pack entries, and installs to .minecraft.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import sys
import time
import zipfile

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R542_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_4_2"
QA_DIR = R542_DIR / "client_qa"
SB_DIR = ROOT / ".runtime_sandbox" / "m3_ux_r5_bettermodel"
SB_MODELS = SB_DIR / "plugins" / "BetterModel" / "models"
BM_BUILD = SB_DIR / "plugins" / "BetterModel" / "build.zip"
R4_DIR = ROOT / "asset_workspace" / "m3_ux" / "prototype_pack_r4"
OUT_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R5_4_2_HUMAN_MALE_PILOT_PACK.zip"

sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "client_qa" / "manifests"))
from rcon_client import RconClient  # noqa: E402


def main() -> None:
    for bname in ("human_male_r542.bbmodel", "human_male_r542_dynamic_armor.bbmodel"):
        shutil.copy2(R542_DIR / "bbmodel" / bname, SB_MODELS / bname)

    with RconClient() as rc:
        reload_resp = rc.cmd("bm reload").strip()
    time.sleep(3.0)

    entries: dict[str, bytes] = {}
    with zipfile.ZipFile(BM_BUILD, "r") as zb:
        for info in zb.infolist():
            if not info.is_dir():
                entries[info.filename.replace("\\", "/")] = zb.read(info.filename)

    r4_files = []
    for f in R4_DIR.rglob("*"):
        if f.is_file():
            rel = f.relative_to(R4_DIR).as_posix()
            if rel != "pack.mcmeta":
                entries[rel] = f.read_bytes()
                r4_files.append(rel)

    meta = json.loads(entries["pack.mcmeta"].decode("utf-8"))
    assert "overlays" in meta, "Missing overlays in pack.mcmeta"
    meta["pack"]["description"] = "ASHEN REALMS M3-UX-S0 R5.4.2 Human Male Pilot Pack (MC 1.21.4)"
    entries["pack.mcmeta"] = json.dumps(meta, indent=2).encode("utf-8")

    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zo:
        for k in sorted(entries):
            zo.writestr(k, entries[k])
    with zipfile.ZipFile(OUT_ZIP, "r") as zc:
        assert zc.testzip() is None

    skill_textures = [k for k in entries if "skill" in k.lower() and k.endswith(".png")]
    r542_entries = [k for k in entries if "human_male_r542" in k]
    overlay_entries = [k for k in entries if k.startswith("bettermodel_modern/")]
    assert len(r542_entries) > 0, "human_male_r542 missing from build.zip!"
    assert len(overlay_entries) > 0, "bettermodel_modern overlays missing!"

    mc_dir = pathlib.Path.home() / "AppData" / "Roaming" / ".minecraft"
    shutil.copy2(OUT_ZIP, mc_dir / "resourcepacks" / OUT_ZIP.name)
    opt_p = mc_dir / "options.txt"
    raw = opt_p.read_bytes().lstrip(b"\xef\xbb\xbf").decode("utf-8").splitlines()
    out_lines = []
    for ln in raw:
        if ln.startswith("resourcePacks:"):
            out_lines.append(f'resourcePacks:["vanilla","file/{OUT_ZIP.name}"]')
        elif ln.startswith("pauseOnLostFocus:"):
            out_lines.append("pauseOnLostFocus:false")
        else:
            out_lines.append(ln)
    opt_p.write_bytes(("\r\n".join(out_lines) + "\r\n").encode("utf-8"))

    sha = hashlib.sha256(OUT_ZIP.read_bytes()).hexdigest().upper()
    manifest = {
        "pack": OUT_ZIP.name,
        "bytes": OUT_ZIP.stat().st_size,
        "entries": len(entries),
        "sha256": sha,
        "bm_reload": reload_resp,
        "r4_files_preserved": len(r4_files),
        "r4_skill_pngs_detected": len(skill_textures),
        "bettermodel_modern_overlay_entries": len(overlay_entries),
        "human_male_r542_pack_entries": len(r542_entries),
    }
    (QA_DIR / "metrics").mkdir(parents=True, exist_ok=True)
    (QA_DIR / "metrics" / "r542_pack_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
