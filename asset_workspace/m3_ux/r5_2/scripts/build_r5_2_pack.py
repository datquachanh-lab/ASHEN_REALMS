import hashlib
import pathlib
import shutil
import zipfile

root = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
bm_build = root / ".runtime_sandbox" / "m3_ux_r5_bettermodel" / "plugins" / "BetterModel" / "build.zip"
r4_dir = root / "asset_workspace" / "m3_ux" / "prototype_pack_r4"
out_zip = root / "ASHEN_REALMS_M3_UX_S0_R5_2_CHARACTER_PILOT_PACK.zip"
r51_zip = root / "ASHEN_REALMS_M3_UX_S0_R5_1_BETTERMODEL_PROTOTYPE_PACK.zip"

entries: dict[str, bytes] = {}
with zipfile.ZipFile(bm_build, "r") as zb:
    for info in zb.infolist():
        if not info.is_dir():
            entries[info.filename.replace("\\", "/")] = zb.read(info.filename)

import json
for f in r4_dir.rglob("*"):
    if f.is_file():
        rel = f.relative_to(r4_dir).as_posix()
        if rel == "pack.mcmeta":
            continue  # preserve build.zip overlays!
        entries[rel] = f.read_bytes()

meta = json.loads(entries["pack.mcmeta"].decode("utf-8"))
meta["pack"]["description"] = "ASHEN REALMS M3-UX-S0 R5.2 Character Pilot Pack (MC 1.21.4)"
entries["pack.mcmeta"] = json.dumps(meta, indent=2).encode("utf-8")

with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zo:
    for k in sorted(entries):
        zo.writestr(k, entries[k])

with zipfile.ZipFile(out_zip, "r") as zchk:
    bad = zchk.testzip()
    assert bad is None, f"Corrupt entry in R5.2 pack: {bad}"

r52_sha = hashlib.sha256(out_zip.read_bytes()).hexdigest().upper()
r51_sha = hashlib.sha256(r51_zip.read_bytes()).hexdigest().upper()
print(f"R5.2 pack: {out_zip.name} | {out_zip.stat().st_size} bytes | entries={len(entries)} | SHA256={r52_sha}")
print(f"R5.1 pack untouched SHA256={r51_sha}")

mc_rp = pathlib.Path.home() / "AppData" / "Roaming" / ".minecraft" / "resourcepacks" / out_zip.name
shutil.copy2(out_zip, mc_rp)
print(f"Copied to {mc_rp}")

opt_p = pathlib.Path.home() / "AppData" / "Roaming" / ".minecraft" / "options.txt"
lines = opt_p.read_text(encoding="utf-8").splitlines()
new_lines = []
for ln in lines:
    if ln.startswith("resourcePacks:"):
        new_lines.append('resourcePacks:["vanilla","file/ASHEN_REALMS_M3_UX_S0_R5_2_CHARACTER_PILOT_PACK.zip"]')
    else:
        new_lines.append(ln)
opt_p.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
print("Updated options.txt resourcePacks to R5.2 pilot pack.")
