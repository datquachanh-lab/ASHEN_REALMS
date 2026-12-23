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
qa=args.add_mutually_exclusive_group()
qa.add_argument("--qa71",action="store_true",help="Check the pinned QA71 Core and use its cached Maven dependencies")
qa.add_argument("--qa85",action="store_true",help="Check the pinned QA85 Core and use its cached Maven dependencies")
qa.add_argument("--qa90",action="store_true",help="Use the verified Auth90 Core and cached Maven dependencies")
qa.add_argument("--qa92",action="store_true",help="Verify directory revocation and percent parsing with the cached PAPI jar")
opt=args.parse_args()
verified=opt.qa71 or opt.qa85 or opt.qa90 or opt.qa92
if verified:
    if opt.base!="m4_display2":raise SystemExit("Use QA presets without --base")
    opt.base="m4_townwalk90" if opt.qa90 else "m4_townwalk85b" if opt.qa85 else "m4_townwalk71"
    if opt.qa92:
        opt.base="m4_townwalk92"
        if opt.papi is not None:raise SystemExit("QA92 uses pinned PAPI")
        opt.papi=root/".runtime_sandbox/m4_directory91_cache/PlaceholderAPI-2.12.3.jar"
        if sha256(opt.papi.read_bytes()).hexdigest()!="fde03259f5af6938f3c33eeb4d814000a1adabf1d2304ce14970be81f609a437":
            raise SystemExit("QA92 PAPI mismatch")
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
if not verified and opt.papi is None:
    print("NOT_RUN: no local PlaceholderAPI jar requested")
    raise SystemExit(0)
libs=sorted((base/"play/server/libraries").rglob("*.jar"))
if verified:
    from xml.etree import ElementTree as ET
    pin="74da2e1b2da4a7c26dbc11cdb778c1186b61e8a2b546c745e36f2f7417387136"
    if opt.qa90:
        pin="4f5e885cf7363f01992a40b11ce0d0273a5dc84dedb81c97565145c0a5685e76"
        info=json.loads((root/"review/m4/auth90-offline.json").read_bytes())
        if info["jar"]!=pin or sha256((base/"regression.log").read_bytes()).hexdigest()!=info["regression"]["log"]:
            raise SystemExit("QA90 evidence mismatch")
    if opt.qa92:
        info=json.loads((root/"review/m4/directory92-offline.json").read_bytes())
        pin=info["jar"]
        if sha256((base/"regression.log").read_bytes()).hexdigest()!=info["regression"]["log"]:
            raise SystemExit("QA92 evidence mismatch")
    if opt.qa85:
        pin="73cf45b0ddf9875199cdfb50fbdb8f846abca63eb820abcd1432e22b243267f9"
        info=json.loads((root/"review/m4/gear85.json").read_bytes())
        if info["jar"]!=pin or sha256((base/"regression.log").read_bytes()).hexdigest()!=info["regression"]["logSha256"]:
            raise SystemExit("QA85 evidence mismatch")
    if sha256(core.read_bytes()).hexdigest()!=pin:
        raise SystemExit("Unexpected Core")
    report,=(base/"target/surefire-reports").glob("TEST-*.ValtheraDisplayTest.xml")
    suite=ET.parse(report).getroot()
    if int(suite.get("tests"))<1 or any(int(suite.get(k)) for k in ("errors","failures","skipped")):
        raise SystemExit("Display test incomplete")
    cp=suite.find(".//property[@name='java.class.path']").get("value")
    paths=[Path(p).resolve(strict=True) for p in cp.split(os.pathsep) if p]
    if paths[:2]!=[(base/"target"/name).resolve() for name in ("test-classes","classes")]:
        raise SystemExit("Unexpected report origin")
    libs=paths[2:]
    if not all(p.suffix==".jar" and p.is_relative_to((Path.home()/".m2/repository").resolve()) for p in libs):
        raise SystemExit("Unexpected dependency path")
    paper,=[p for p in libs if p.name.startswith("paper-api-1.21.4-")]
    if sha256(paper.read_bytes()).hexdigest()!="3feb8489c6a603f5b7bb9f623cf67dae42b893827f8b5fedb2c2b69648c168a0":
        raise SystemExit("Paper API cache changed")
    api=subprocess.check_output(["javap","-classpath",str(core),"-public","com.ashenrealms.rpg.AshenRPG"],text=True)
    if "public java.lang.String displayPlaceholder(org.bukkit.OfflinePlayer, java.lang.String);" not in api:
        raise SystemExit("Core signature mismatch")
    with TemporaryDirectory(dir=base) as temp:
        params=Path(temp)/"probe.args"
        cp=os.pathsep.join(p.as_posix() for p in [Path(temp),core,*libs]+([opt.papi] if opt.qa92 else []))
        params.write_text('-cp\n"'+cp+'"\n',encoding="utf8")
        sources=[src/"DirectoryProbe.java"]
        if opt.qa92:sources.append(src/"ParserProbe.java")
        subprocess.run(["javac","-proc:none","--release","21","-encoding","UTF-8","@"+str(params),"-d",temp,*sources],check=True)
        design=tab["header-footer"]["designs"]["ashen"]
        def plain(lines):return re.sub(r"&[0-9a-f]","","\n".join(lines))
        templates=[Path(temp)/name for name in ("header","footer")]
        for path in templates:path.write_bytes(plain(design[path.name]).encode("utf8"))
        probe="ParserProbe" if opt.qa92 else "DirectoryProbe"
        subprocess.run(["java","@"+str(params),"com.ashenrealms.rpg.listeners."+probe,*templates],check=True)
    if opt.qa92:raise SystemExit(0)
    print("Paper API",sha256(paper.read_bytes()).hexdigest())
    if opt.papi is None:
        print("NOT_RUN: external PlaceholderAPI and TAB")
        raise SystemExit(0)
papi=opt.papi.resolve(strict=True)
with ZipFile(papi) as z:
    if "me/clip/placeholderapi/expansion/PlaceholderExpansion.class" not in z.namelist():
        raise SystemExit("Not a PlaceholderAPI jar")
    if yaml.safe_load(z.read("plugin.yml"))["name"]!="PlaceholderAPI":raise SystemExit("Wrong plugin")
with ZipFile(core) as z:
    if b"displayPlaceholder" not in z.read("com/ashenrealms/rpg/AshenRPG.class"):
        raise SystemExit("Core API missing")
if not any("paper-api-" in p.name for p in libs):raise SystemExit("Missing sandbox Paper API")
output=(papi.parent if opt.qa90 else base)/"AshenPlaceholders.jar"
if opt.qa90 and output.parent!=(root/".runtime_sandbox/m4_directory91_cache").resolve():
    raise SystemExit("Expected dedicated directory91 sandbox cache")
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
