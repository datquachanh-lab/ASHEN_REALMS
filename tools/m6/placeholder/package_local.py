"""Optional offline build from existing sandbox jars. Never installs plugins."""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import argparse, json, os, subprocess, re
import yaml

root=Path(__file__).resolve().parents[3]
src=Path(__file__).resolve().parent
args=argparse.ArgumentParser()
args.add_argument("--papi",type=Path)
args.add_argument("--base",default="m4_display2")
opt=args.parse_args()
if not re.fullmatch("m4_[a-z0-9_]+",opt.base):raise SystemExit("Invalid sandbox")
base=root/".runtime_sandbox"/opt.base
if base.resolve().parent!=(root/".runtime_sandbox").resolve():raise SystemExit("Invalid sandbox base")
core=base/"target/AshenRPG.jar"
plugin=yaml.safe_load((src/"plugin.yml").read_text("utf8"))
tab=yaml.safe_load((src/"tab-section.yml").read_text("utf8"))
if plugin["depend"]!=["AshenRPG","PlaceholderAPI"] or not tab["header-footer"]["enabled"]:
    raise SystemExit("Missing plugin dependency or disabled TAB example")
fields=set(re.findall("%ashen_([a-z_]+)%",json.dumps(tab)))
code=(root/"src/main/java/com/ashenrealms/rpg/listeners/TowerDisplay.java").read_text("utf8")
valid=set(re.findall('"([a-z_]+)"',code.split("FIELDS=Set.of(",1)[1].split(");",1)[0]))
if fields!=valid-{"floor"}:raise SystemExit("Mismatched placeholder set")
print("Configuration only:",sorted(fields))
if opt.papi is None:
    print("NOT_RUN: no local PlaceholderAPI jar requested")
    raise SystemExit(0)
papi=opt.papi.resolve(strict=True)
with ZipFile(papi) as z:
    if "me/clip/placeholderapi/expansion/PlaceholderExpansion.class" not in z.namelist():
        raise SystemExit("Not a PlaceholderAPI jar")
    if yaml.safe_load(z.read("plugin.yml"))["name"]!="PlaceholderAPI":raise SystemExit("Wrong plugin")
with ZipFile(core) as z:
    if b"displayPlaceholder" not in z.read("com/ashenrealms/rpg/AshenRPG.class"):
        raise SystemExit("Core API missing")
libs=sorted((base/"play/server/libraries").rglob("*.jar"))
if not any("paper-api-" in p.name for p in libs):raise SystemExit("Missing sandbox Paper API")
output=base/"AshenPlaceholders.jar"
with TemporaryDirectory(dir=base) as work:
    work=Path(work)
    cp=os.pathsep.join(p.as_posix() for p in [core,papi,*libs])
    params=work/"args.txt"
    params.write_text('-cp\n"'+cp+'"\n',encoding="utf8")
    subprocess.run(["javac","-proc:none","--release","21","-encoding","UTF-8","@"+str(params),"-d",str(work),str(src/"AshenPlaceholders.java")],check=True)
    classes=sorted(work.rglob("*.class"))
    if not classes:raise SystemExit("No expansion classes")
    with ZipFile(output,"x") as jar:
        for f in classes:jar.write(f,f.relative_to(work).as_posix())
        jar.write(src/"plugin.yml","plugin.yml")
for file in [papi,core,output]:print(sha256(file.read_bytes()).hexdigest(),file.name)
