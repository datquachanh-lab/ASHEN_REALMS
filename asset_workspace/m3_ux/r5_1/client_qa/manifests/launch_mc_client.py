import json
import os
import pathlib
import platform
import subprocess

mc_dir = pathlib.Path.home() / "AppData" / "Roaming" / ".minecraft"
ver_dir = mc_dir / "versions" / "1.21.4"
ver_json = json.loads((ver_dir / "1.21.4.json").read_text(encoding="utf-8"))

def rules_allow(rules):
    if not rules:
        return True
    allowed = False
    for r in rules:
        act = r.get("action") == "allow"
        os_req = r.get("os")
        if os_req:
            if os_req.get("name") and os_req["name"] != "windows":
                continue
        if r.get("features"):
            continue
        allowed = act
    return allowed

cp_entries = []
lib_dir = mc_dir / "libraries"
for lib in ver_json.get("libraries", []):
    if not rules_allow(lib.get("rules")):
        continue
    dl = lib.get("downloads", {}).get("artifact")
    if dl and dl.get("path"):
        p = lib_dir / dl["path"]
        if p.exists():
            cp_entries.append(str(p))

cp_entries.append(str(ver_dir / "1.21.4.jar"))
cp = ";".join(cp_entries)
natives = str(ver_dir / "natives")
assets = str(mc_dir / "assets")
asset_idx = ver_json.get("assetIndex", {}).get("id", "19")
main_cls = ver_json.get("mainClass", "net.minecraft.client.main.Main")

cmd = [
    "java",
    "-Xmx2G",
    f"-Djava.library.path={natives}",
    "-cp", cp,
    main_cls,
    "--username", "AshenTester1",
    "--version", "1.21.4",
    "--gameDir", str(mc_dir),
    "--assetsDir", assets,
    "--assetIndex", asset_idx,
    "--uuid", "00000000-0000-3000-8000-000000000001",
    "--accessToken", "0",
    "--userType", "legacy",
    "--width", "1280",
    "--height", "720",
    "--quickPlayMultiplayer", "127.0.0.1:25575",
]

import sys
proc = subprocess.Popen(cmd, cwd=str(mc_dir))
print(f"LAUNCHED_MC_PID={proc.pid}", flush=True)
if "--wait" in sys.argv:
    proc.wait()
