"""Offline check and isolated build. Arguments: stopped sandbox server directory, new output directory."""
import hashlib
from pathlib import Path
import os
import subprocess
import sys
from zipfile import ZipFile

base = Path(__file__).resolve().parent
if len(sys.argv) not in (3,4) or (len(sys.argv)==4 and sys.argv[3]!="--jw"):
    raise SystemExit("Usage: check.py SERVER NEW_OUTPUT [--jw]")
server, out = [Path(arg).resolve() for arg in sys.argv[1:3]]
js = "B09A856A2177B042A6BD9EB0F39B014507F156D1045A5232C5E141B1C0E9D174"
if server in out.parents or out == server:
    raise SystemExit("Choose an output directory outside the server.")
paper = server / "versions/1.21.4/paper-1.21.4.jar"
core = server / "plugins/AshenRPG.jar"
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

if sha(paper) != "9CD431F4B77D66A3BD565C01720DAE617843684A363C4D9AD2EAB590F8450819" or \
        sha(core) not in {
            js,
            "DD7417A5519B199A682C0CF6544EA8D1A9130B897983452AE6B70F544C922D89",
            "E1D481EF813CA51832AA4F89D99D52CB6155109789B5BF8092DD3E6936D3AD1B",
            "7345C0249C1E830483A8B50FA05E0AA7088594EBE3FEB6DBB59938325E4A2B2E",
            "98EE792315A52D033F96941E1DD631E4443A592A912A765FFE60063B6EF096A1",
            "FD43B917E2A6591463F857ED172D06A05E1B0B3EDC891057862A49908A0FD762",
            "5E0C9F030707B02DDCC3DA2F7C73211F191C8EB44628BA25883D228E8EBD07E2",
        }:
    raise SystemExit("Unexpected Paper or AshenRPG JAR")
extra = []
if "--jw" in sys.argv:
    player = server / "floor_01_valthera/playerdata/597b8668-c570-3381-8404-90fc22d4c220.dat"
    if sha(core) != js or sha(player) != "B54B842A886F792AC33D3E5CB80B4EC9923601BFAEAC7FB42DC2C101A68A1322":
        raise SystemExit("Expected the stopped JW restart sample")
    extra.append(player)
out.mkdir(parents=True, exist_ok=False)
cp = os.pathsep.join(map(str, [paper, core, *sorted((server / "libraries").rglob("*.jar"))]))

def run(exe, args):
    argfile = out / (exe + ".args")
    argfile.write_text("\n".join('"' + str(x).replace(chr(92), "/") + '"' for x in args), encoding="utf8")
    subprocess.run([exe, "@" + argfile.name], cwd=out, check=True)

run("javac", ["--release", "21", "-proc:none", "-encoding", "UTF-8", "-cp", cp, "-d", "classes",
              base / "PanelCheck.java", base / "PanelView.java", base / "PanelSync.java"])
run("java", ["-ea", "-Xmx1G", "-cp", "classes" + os.pathsep + cp, "com.ashenrealms.panel.PanelCheck", *extra])
jar = out / "AshenPanelView.jar"
with ZipFile(jar, "x") as archive:
    archive.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\r\npaperweight-mappings-namespace: mojang\r\n\r\n")
    archive.writestr("plugin.yml", (base / "plugin.yml").read_bytes())
    for name in ("PanelView", "PanelView$View", "PanelSync"):
        path = "com/ashenrealms/panel/" + name + ".class"
        archive.writestr(path, (out / "classes" / path).read_bytes())
print("SHA256", sha(jar))
