import sys, traceback
from pathlib import Path
import bpy

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(SCRIPT_DIR.parent.parent / "world_01_valthera" / "scripts"))
LOG = SCRIPT_DIR.parent / "draconis_v13_3mobs.log"

try:
    from build_valthera_mob_pilots import clear_scene
    from build_draconis_normal_v12 import build_10_crystal_crab
    from build_draconis_elite_v12 import build_16_obsidian_warden
    from build_draconis_bosses_v12 import build_22_obsidian_juggernaut

    out = []
    for fn in (build_10_crystal_crab, build_16_obsidian_warden, build_22_obsidian_juggernaut):
        clear_scene()
        info = fn(bpy.context.scene)
        out.append(f"V13 OK: {info['mob_id']} ({info['cuboids']} cuboids)")
    LOG.write_text("\n".join(out) + "\n", encoding="utf-8")
except Exception:
    LOG.write_text(traceback.format_exc(), encoding="utf-8")
    raise
