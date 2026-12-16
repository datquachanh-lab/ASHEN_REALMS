"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
Single-session headless Blender 5.3.1 runner building ALL 23 V11 ULTRA-DETAIL models:
  - 12 Normal Mobs (#01-#12)
  - 6 Elite Mobs (#13-#18)
  - 4 Mini Bosses (#19-#22)
  - 1 World Guardian (#23 IGNARION, THE CRIMSON DRAGON LORD)
"""
from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

import bpy

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
LOG_FILE = MOB_ROOT / "draconis_build.log"
sys.path.insert(0, str(SCRIPT_DIR))


def main() -> None:
    try:
        from build_draconis_normal_v12 import build_all_normal  # noqa: E402
        from build_draconis_elite_v12 import build_all_elite  # noqa: E402
        from build_draconis_bosses_v12 import build_all_bosses  # noqa: E402

        results = []
        results.extend(build_all_normal())
        results.extend(build_all_elite())
        results.extend(build_all_bosses())
        out = MOB_ROOT / "draconis_v11_build_manifest.json"
        out.write_text(json.dumps(results, indent=2), encoding="utf-8")
        msg = f"WORLD 06 DRACONIS COMPLETE: {len(results)}/23 models built! Manifest -> {out}\n"
        LOG_FILE.write_text(msg, encoding="utf-8")
        print(msg)
    except Exception:
        LOG_FILE.write_text(traceback.format_exc(), encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
