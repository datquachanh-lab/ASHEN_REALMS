import sys, traceback
from pathlib import Path
import bpy

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(SCRIPT_DIR.parent.parent / "world_01_valthera" / "scripts"))
LOG = SCRIPT_DIR.parent / "draconis_v16_boss23.log"
ART_CAT = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f\world_06_catalog")

try:
    from build_valthera_mob_pilots import clear_scene, render_4_views, setup_studio
    from build_draconis_bosses_v12 import build_23_crimson_dragon_lord

    clear_scene()
    sc = bpy.context.scene
    info = build_23_crimson_dragon_lord(sc)

    # Now add a bright cyan 1.8-block Minecraft Player reference silhouette standing in front of #23's claws (visual scale proof ONLY, not exported!)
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

    # Standard 1.80-block Player (standing at y = -9.5 blk in front of Ignarion's front claws)
    py = -9.5
    pl_parts = [
        _box("pl_legs", -0.25, py - 0.14, 0.0, 0.25, py + 0.14, 0.75),
        _box("pl_body", -0.26, py - 0.14, 0.75, 0.26, py + 0.14, 1.38),
        _box("pl_arms", -0.50, py - 0.13, 0.76, 0.50, py + 0.13, 1.38),
        _box("pl_head", -0.25, py - 0.25, 1.38, 0.25, py + 0.25, 1.88),
    ]
    all_objs = [o for o in sc.objects if o.type == "MESH"]
    out_dir = SCRIPT_DIR.parent / "renders" / "scale_proof"
    out_dir.mkdir(parents=True, exist_ok=True)
    render_4_views(sc, setup_studio(sc), all_objs, out_dir, "ignarion_vs_player")

    import shutil
    shutil.copy2(out_dir / "ignarion_vs_player_three_quarter.png", ART_CAT / "draconis_23_vs_player_scale.png")
    LOG.write_text(f"V16 BOSS 23 OK: {info['mob_id']} ({info['cuboids']} cuboids) + Player 1.8-blk scale proof rendered!\n", encoding="utf-8")
except Exception:
    LOG.write_text(traceback.format_exc(), encoding="utf-8")
    raise
