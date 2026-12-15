"""Read-only DX review. Optional local artifacts are never uploaded."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DX = "7e80db4afeb9b936b8038bd34e615378f0500620"


def require(ok, message):
    if not ok:
        raise SystemExit("Mismatch: " + message)


def digest(data):
    return sha256(data).hexdigest().upper()


def read(name):
    return json.loads((HERE / (name + ".json")).read_text(encoding="utf8"))


def verify_sources():
    tree = subprocess.check_output(
        ["git", "ls-tree", "-rz", DX, "--", "pom.xml", "src"], cwd=ROOT)
    entries = {}
    for line in tree.rstrip(b"\0").split(b"\0"):
        meta, path = line.split(b"\t", 1)
        entries[path.decode()] = meta.split()[2]
    inputs = read("inputs")
    require(entries.keys() == inputs.keys() and len(inputs) == 381, "input paths")
    data = subprocess.check_output(["git", "cat-file", "--batch"], cwd=ROOT,
                                   input=b"\n".join(entries.values()) + b"\n")
    pos = 0
    for path, oid in entries.items():
        end = data.index(b"\n", pos)
        obj, kind, size = data[pos:end].split()
        pos = end + 1
        require(obj == oid and kind == b"blob" and
                digest(data[pos:pos + int(size)]) == inputs[path], path)
        pos += int(size) + 1
    print("DX Git blobs verified:", len(inputs))


def verify_suites(xml):
    dx = read("dx")
    totals = {"DX-focused": dx["focused"], "DX-regression": dx["regression"],
              "DY-focused": read("dy")["testCount"]}
    require(dx["original"] + dx["added"] == dx["regression"] == 1177, "DX baseline")
    reports = read("suites")
    require(reports.keys() == totals.keys(), "suite groups")
    for group, expected in totals.items():
        report = reports[group]
        suites = report["suites"]
        require(sum(s["tests"] for s in suites.values()) == report["count"] == expected
                and all(report[k] == 0 for k in ("failures", "errors", "skipped")), group)
        print(group, "manifest total:", expected)
    if xml is None:
        print("Regression XML not supplied")
        return
    suites = reports["DX-regression"]["suites"]
    require({p.name for p in xml.glob("TEST-*.xml")} ==
            {"TEST-" + name + ".xml" for name in suites}, "XML inventory")
    for name, suite in suites.items():
        raw = (xml / ("TEST-" + name + ".xml")).read_bytes()
        require(digest(raw) == suite["sha256"], name)
        root = ET.fromstring(raw)
        cases = root.findall("testcase")
        require(root.get("name") == name and len(cases) == suite["tests"] == int(root.get("tests"))
                and all(int(root.get(k)) == 0 for k in ("failures", "errors", "skipped"))
                and not any(c.find(k) is not None for c in cases
                            for k in ("failure", "error", "skipped")), name)
    print("Regression XML verified:", len(suites), "suites")


def verify_jar(path):
    classes = read("classes")
    require(len(classes) == 446 and all(re.fullmatch("[A-F0-9]{64}", h)
                                        for h in classes.values()), "class manifest")
    if path is None:
        print("JAR not supplied. Class manifest only:", len(classes))
        return
    require(digest(path.read_bytes()) == read("provenance")["jar"], "candidate JAR")
    with ZipFile(path) as jar:
        names = [n for n in jar.namelist() if n.startswith("com/ashenrealms/rpg/")
                 and n.endswith(".class")]
        require(len(names) == len(classes) and set(names) == classes.keys(), "JAR inventory")
        for name in names:
            require(digest(jar.read(name)) == classes[name], name)
    print("DX JAR and classes verified:", len(classes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path)
    parser.add_argument("--xml", type=Path, help="DX regression Surefire directory")
    args = parser.parse_args()
    verify_sources()
    verify_suites(args.xml)
    verify_jar(args.jar)
