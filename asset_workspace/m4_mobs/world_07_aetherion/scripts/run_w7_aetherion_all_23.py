"""
ASHEN REALMS: THE ETERNAL TOWER - World 07 (AETHERION — Divine Astral Fantasy)
Single-session headless Blender 5.3.1 runner building ALL 23 FINAL MODELS (#139-#161)
+ 1:1 Minecraft Player (1.88 blk) scale proof beside World Guardian #23 AETHERION!
"""
from __future__ import annotations

import json
import shutil
import sys
import traceback
from pathlib import Path

import bpy

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
LOG_FILE = MOB_ROOT / "aetherion_build.log"
ART_CAT = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f\world_07_catalog")
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(MOB_ROOT.parent / "world_01_valthera" / "scripts"))


def main() -> None:
    try:
        from build_aetherion_normal_v16 import build_all_normal  # noqa: E402
        from build_aetherion_elite_v16 import build_all_elite  # noqa: E402
        from build_aetherion_bosses_v16 import build_all_bosses  # noqa: E402
        from build_valthera_mob_pilots import render_4_views, setup_studio  # noqa: E402

        results = []
        results.extend(build_all_normal())
        results.extend(build_all_elite())
        results.extend(build_all_bosses())

        # Scene currently holds #23 AETHERION — render 1:1 Player (1.88 blk) scale comparison!
        sc = bpy.context.scene
        mat_pl = bpy.data.materials.new("PlayerScaleRef")
        mat_pl.use_nodes = True
        bsdf = mat_pl.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.15, 0.95, 1.0, 1.0)
        bsdf.inputs["Emission Color"].default_value = (0.15, 0.95, 1.0, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 1.6

        def _box(nm, x0, y0, z0, x1, y1, z1):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5))
            ob = bpy.context.active_object
            ob.name = nm
            ob.scale = (x1 - x0, y1 - y0, z1 - z0)
            ob.data.materials.append(mat_pl)
            return ob

        py = -8.0
        _box("pl_legs", -0.25, py - 0.14, 0.0, 0.25, py + 0.14, 0.75)
        _box("pl_body", -0.26, py - 0.14, 0.75, 0.26, py + 0.14, 1.38)
        _box("pl_arms", -0.50, py - 0.13, 0.76, 0.50, py + 0.13, 1.38)
        _box("pl_head", -0.25, py - 0.25, 1.38, 0.25, py + 0.25, 1.88)
        all_objs = [o for o in sc.objects if o.type == "MESH"]
        out_dir = MOB_ROOT / "renders" / "scale_proof"
        out_dir.mkdir(parents=True, exist_ok=True)
        ART_CAT.mkdir(parents=True, exist_ok=True)
        render_4_views(sc, setup_studio(sc), all_objs, out_dir, "aetherion_vs_player")
        shutil.copy2(out_dir / "aetherion_vs_player_three_quarter.png", ART_CAT / "aetherion_23_vs_player_scale.png")

        out = MOB_ROOT / "aetherion_v16_build_manifest.json"
        out.write_text(json.dumps(results, indent=2), encoding="utf-8")
        msg = f"WORLD 07 AETHERION COMPLETE: {len(results)}/23 models built (161/161 TOTAL!) + Player scale proof!\n"
        LOG_FILE.write_text(msg, encoding="utf-8")
        print(msg)
    except Exception:
        LOG_FILE.write_text(traceback.format_exc(), encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
