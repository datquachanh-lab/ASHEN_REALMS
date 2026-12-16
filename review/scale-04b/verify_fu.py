"""Read-only check of FU's exported trace, independent of the private sandbox."""
import hashlib
import json
from math import isclose
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


root = Path(__file__).resolve().parent
manifest = json.loads((root / "fu.json").read_bytes())
for name in ("fu-off.png", "fu-on.png", "fu.tsv"):
    blob = (root / name).read_bytes()
    if name.endswith(".tsv"):
        blob = blob.replace(b"\r\n", b"\n")
    require(hashlib.sha256(blob).hexdigest().upper() == manifest["files"][name], name)
rows = [line.split("\t") for line in blob.decode("ascii").splitlines()]
samples = [r for r in rows if r[2] == "sample"]
require(len(samples) == manifest["samples"] == 1432, "sample count")
require(all(int(r[0]) >= int(p[0]) and int(r[1]) >= int(p[1])
            for p, r in zip(rows, rows[1:])), "event order")
require([int(r[0]) for r in samples] == list(range(206, 1397)) + list(range(1778, 2019)), "ticks")
t = {int(r[0]): r for r in samples}
for tick, r in t.items():
    require(r[3:7] == ["1", "1" if tick < 1778 else "2", "true", "false"], "session")
    for i, low, high in [(8, 484.594, 547.844), (14, 162.132, 182.058)]:
        cap = low if 591 <= tick < 1003 else high
        require(0 < float(r[i]) <= float(r[i+1]) == cap, "cap")
        if 591 <= tick <= 1003:
            require(float(r[i]) == low, "retroactive gain")
        if tick in (590, 1396, 2018):
            require(float(r[i]) == high, "full pool")
        if tick == 1004:
            require(low < float(r[i]) < high, "next tick")
require([r[3:] for r in rows if r[2] == "consume"] == [["MP", "22.0", "68.0"]], "Iron Wall")
require(t[1396][7] == "true" and float(t[1396][10]) == 68, "before quit")
mp = 68.0
for r in rows:
    if int(r[0]) < 1778:
        continue
    if r[2:4] == ["restore", "MP"]:
        require(float(r[4]) > 0, "positive MP")
        mp += float(r[4])
        require(isclose(mp, float(r[5])), "MP credit")
    if r[2] == "sample":
        require(r[7] == "false" and isclose(float(r[10]), mp), "MP sample")
require(isclose(mp, 90), "MP full")
delay = (int(t[1778][1]) - int(t[1396][1])) / 1e9
print(f"FU trace OK: {len(samples)} samples, gap {delay:.3f}s, MP 68 -> {mp:.1f}")
