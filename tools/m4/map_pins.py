"""Read-only handoff check for trusted, stopped Paper world copies."""
import argparse
import gzip
import pathlib
import uuid

FLOORS = ("floor_01_valthera", "floor_02_sylvaris", "floor_03_khaz_drumm",
          "floor_04_drakgor", "floor_05_noctharis", "floor_06_draconis", "floor_07_aetherion")


def inspect(root, count, finale=False):
    if finale and count != 7:
        raise ValueError("Eternal Nexus requires seven floors")
    seen = set()
    pins = []
    for name in ("world_nexus", *FLOORS[:count], *(("world_eternal_nexus",) if finale else ())):
        folder = root / name
        for path in (folder, folder / "uid.dat", folder / "level.dat", folder / "region"):
            if path.resolve(strict=True) != path:
                raise ValueError(f"Redirected map path {path}")
        uid = uuid.UUID(bytes=(folder / "uid.dat").read_bytes())
        if not uid.int or uid in seen:
            raise ValueError(f"Empty or duplicate Paper UUID in {folder}")
        seen.add(uid)
        with gzip.open(folder / "level.dat") as stream:
            if stream.read(1) != bytes([10]) or len(stream.read()) < 3:
                raise ValueError(f"Bad level header in {folder}")
        regions = list((folder / "region").glob("r.*.*.mca"))
        if any(p.is_symlink() or not p.is_file() for p in regions) or not any(p.stat().st_size > 8192 for p in regions):
            raise ValueError(f"Bad terrain folder in {folder}")
        if name == "world_eternal_nexus":
            pins.append(f'eternal-nexus-uuid: "{uid}"')
        elif name != "world_nexus":
            pins.append(f'  - "{uid}"  # {name}')
    return "tower-map-uuids:\n" + "\n".join(pins)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("container", type=pathlib.Path)
    parser.add_argument("--floors", type=int, choices=range(1, 8), required=True)
    parser.add_argument("--finale", action="store_true")
    args = parser.parse_args()
    try:
        print(inspect(args.container.resolve(strict=True), args.floors, args.finale))
    except (OSError, ValueError, EOFError) as error:
        parser.error(str(error))
