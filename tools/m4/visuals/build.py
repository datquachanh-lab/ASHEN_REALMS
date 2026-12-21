"""Compile the optional presentation plugin from a local Paper cache. Never installs it."""
from pathlib import Path
import argparse
import os
import subprocess
import tempfile

p = argparse.ArgumentParser()
p.add_argument("server", type=Path, help="local Paper 1.21.4 cache with plugins/BetterModel-2.2.0-paper.jar")
p.add_argument("core", type=Path, help="AshenRPG.jar with ValtheraHost")
p.add_argument("output", type=Path, help="new ValtheraVisuals.jar outside the server")
args = p.parse_args()
src = Path(__file__).resolve().parent
server = args.server.resolve()
output = args.output.resolve()
bm = server / "plugins" / "BetterModel-2.2.0-paper.jar"
if output.is_relative_to(server) or output.exists() or output.suffix != ".jar":
    p.error("Choose a new output JAR outside the server")
if not bm.is_file() or not args.core.is_file():
    p.error("Missing local plugin JAR")
cp = [*sorted((server/"libraries").rglob("*.jar")),
      *sorted((server/"plugins"/"BetterModel"/".libs").rglob("*.jar")),
      bm, args.core.resolve()]
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    opts = folder/"javac.args"
    classes = folder/"classes"
    classes.mkdir()
    (classes/"plugin.yml").write_bytes((src/"plugin.yml").read_bytes())
    opts.write_text('-cp "'+os.pathsep.join(j.as_posix() for j in cp)+'"\n', encoding="utf8")
    subprocess.run(["javac","--release","21","-proc:none","-encoding","UTF-8","@"+str(opts),
                    "-d",classes,src/"ValtheraVisuals.java",src/"TowerPack.java"],check=True)
    subprocess.run(["jar","cf",folder/"visual.jar","-C",classes,"."],check=True)
    with output.open("xb") as out:
        out.write((folder/"visual.jar").read_bytes())
