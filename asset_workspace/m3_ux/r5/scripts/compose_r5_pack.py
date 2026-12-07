"""Compose ASHEN_REALMS_M3_UX_S0_R5_BETTERMODEL_PROTOTYPE_PACK.zip by merging
BetterModel 2.2.0 build.zip with asset_workspace/m3_ux/prototype_pack_r4/.
"""

import hashlib
import json
import os
import zipfile


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
BM_BUILD_ZIP = os.path.join(
    REPO_ROOT, ".runtime_sandbox", "m3_ux_r5_bettermodel", "plugins", "BetterModel", "build.zip"
)
R4_PACK_DIR = os.path.join(REPO_ROOT, "asset_workspace", "m3_ux", "prototype_pack_r4")
OUT_ZIP = os.path.join(REPO_ROOT, "ASHEN_REALMS_M3_UX_S0_R5_BETTERMODEL_PROTOTYPE_PACK.zip")


def main() -> None:
    if not os.path.isfile(BM_BUILD_ZIP):
        raise FileNotFoundError(f"Missing BetterModel build.zip: {BM_BUILD_ZIP}")
    if not os.path.isdir(R4_PACK_DIR):
        raise FileNotFoundError(f"Missing prototype_pack_r4: {R4_PACK_DIR}")

    seen: set[str] = set()
    collisions: list[str] = []
    bm_count = 0
    r4_count = 0

    with zipfile.ZipFile(BM_BUILD_ZIP, "r") as bm_zf:
        bm_mcmeta = json.loads(bm_zf.read("pack.mcmeta").decode("utf-8"))
        merged_mcmeta = {
            "pack": {
                "pack_format": 46,
                "description": "ASHEN REALMS M3-UX-S0 R5 BetterModel + R4 Prototype Pack (MC 1.21.4)",
                "supported_formats": bm_mcmeta.get("pack", {}).get("supported_formats", [34, 75]),
            },
            "overlays": bm_mcmeta.get("overlays", {}),
        }

        with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as out_zf:
            out_zf.writestr("pack.mcmeta", json.dumps(merged_mcmeta, indent=2) + "\n")
            seen.add("pack.mcmeta")

            for info in bm_zf.infolist():
                if info.is_dir() or info.filename == "pack.mcmeta":
                    continue
                if info.filename in seen:
                    collisions.append(info.filename)
                    continue
                out_zf.writestr(info.filename, bm_zf.read(info.filename))
                seen.add(info.filename)
                bm_count += 1

            for root, _, files in os.walk(R4_PACK_DIR):
                for fname in sorted(files):
                    full = os.path.join(root, fname)
                    rel = os.path.relpath(full, R4_PACK_DIR).replace("\\", "/")
                    if rel == "pack.mcmeta":
                        continue
                    if rel in seen:
                        collisions.append(rel)
                        continue
                    with open(full, "rb") as f:
                        out_zf.writestr(rel, f.read())
                    seen.add(rel)
                    r4_count += 1

    if collisions:
        raise RuntimeError(f"Asset collisions detected ({len(collisions)}): {collisions[:10]}")

    with zipfile.ZipFile(OUT_ZIP, "r") as check_zf:
        bad = check_zf.testzip()
        if bad is not None:
            raise RuntimeError(f"Corrupted zip entry: {bad}")
        total_entries = len(check_zf.namelist())

    sha256 = hashlib.sha256()
    sha1 = hashlib.sha1()
    with open(OUT_ZIP, "rb") as f:
        while chunk := f.read(65536):
            sha256.update(chunk)
            sha1.update(chunk)

    summary = {
        "output_zip": OUT_ZIP,
        "size_bytes": os.path.getsize(OUT_ZIP),
        "total_entries": total_entries,
        "bettermodel_entries": bm_count,
        "r4_entries": r4_count,
        "collisions": len(collisions),
        "testzip_result": None,
        "pack_format": 46,
        "sha256": sha256.hexdigest(),
        "sha1": sha1.hexdigest(),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
