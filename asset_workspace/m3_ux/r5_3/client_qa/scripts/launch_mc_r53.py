import json
import pathlib
import subprocess
import sys

mc_dir = pathlib.Path.home() / "AppData" / "Roaming" / ".minecraft"
opt_p = mc_dir / "options.txt"
pack_name = "ASHEN_REALMS_M3_UX_S0_R5_3_HUMAN_MALE_PILOT_PACK.zip"

# Atomically enforce R5.3 pack and pauseOnLostFocus:false right before JVM launch (no UTF-8 BOM!)
if opt_p.exists():
    raw = opt_p.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    lines = raw.decode("utf-8").splitlines()
    new_lines = []
    for ln in lines:
        if ln.startswith("resourcePacks:"):
            new_lines.append(f'resourcePacks:["vanilla","file/{pack_name}"]')
        elif ln.startswith("pauseOnLostFocus:"):
            new_lines.append("pauseOnLostFocus:false")
        else:
            new_lines.append(ln)
    opt_p.write_bytes(("\r\n".join(new_lines) + "\r\n").encode("utf-8"))

ver_dir = mc_dir / "versions" / "1.21.4"
ver_json = json.loads((ver_dir / "1.21.4.json").read_text(encoding="utf-8"))


def rules_allow(rules):
    if not rules:
        return True
    allowed = False
    for r in rules:
        act = r.get("action") == "allow"
        os_req = r.get("os")
        if os_req and os_req.get("name") and os_req["name"] != "windows":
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

proc = subprocess.Popen(cmd, cwd=str(mc_dir))
pid_log = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS\asset_workspace\m3_ux\r5_3\client_qa\logs\mc_r53_pid.txt")
pid_log.write_text(str(proc.pid), encoding="utf-8")
if sys.stdout is not None:
    print(f"LAUNCHED_MC_R53_PID={proc.pid}", flush=True)
if "--wait" in sys.argv:
    proc.wait()
