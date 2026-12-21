"""Check the pinned sandbox run against the copied, saved world identities."""
from pathlib import Path
import json
from hashlib import sha256
from map_pins import inspect, FLOORS

base = Path(".runtime_sandbox/m4_maps_pinned")
server = base / "play/server"
log = (base / "play/paper.log").read_text(errors="replace").splitlines()
ids = json.loads((base / "play/worlds.json").read_text())
assert list(ids) == ["world_nexus", *FLOORS] and len(set(ids.values())) == 8
pins = inspect(server.resolve(), 7)
assert all(uid in pins for key, uid in ids.items() if key != "world_nexus")
from uuid import UUID
assert str(UUID(bytes=(server/"world_nexus/uid.dat").read_bytes())) == ids["world_nexus"]
events = [line.split("Tower map ready ")[1] for line in log if "Tower map ready " in line]
assert events == [f"{name} {ids[name]}" for name in FLOORS]
assert all(any("Saving chunks for level 'ServerLevel[" + name + "]'" in line for line in log) for name in ids)
assert any("All dimensions are saved" in line for line in log)
assert not any("Tower map loading stopped" in line for line in log)
assert not list((server / "plugins").glob("*Probe.jar"))
for name, number in (("focused",260),("regression",1688)):
    text = (base / (name + ".log")).read_text(errors="replace")
    assert f"Tests run: {number}, Failures: 0, Errors: 0, Skipped: 0" in text and "BUILD SUCCESS" in text
jar = base / "target/AshenRPG.jar"
assert jar.read_bytes() == (server/"plugins/AshenRPG.jar").read_bytes()
print(json.dumps(dict(worlds=ids, ready=events, saved=True, focused=260, regression=1688,
    scope="Paper sandbox only. No player or terrain acceptance.",
    warnings=[line for line in log if "Missing data pack" in line or "ERROR]:" in line],
    hashes={str(path.relative_to(base)): sha256(path.read_bytes()).hexdigest()
        for path in [jar, base/"play/paper.log", base/"play/worlds.json", server/"plugins/AshenRPG/config.yml",
                     base/"focused.log", base/"regression.log"]}), indent=2))
