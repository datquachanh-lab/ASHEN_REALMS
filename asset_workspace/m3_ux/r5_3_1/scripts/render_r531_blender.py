import os
import sys
import traceback
import bpy

ROOT = r"c:\Users\Admin\Desktop\ASHEN_REALMS"
R53_BLEND = os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_3", "blender", "human_male_r53.blend")
R531_DIR = os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_3_1")
LOG_FILE = os.path.join(R531_DIR, "scripts", "render_r531_blender.log")

sys.path.insert(0, os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_3", "scripts"))
from build_r53_character import render_view, setup_r53_studio  # noqa: E402


def main() -> None:
    os.makedirs(os.path.join(R531_DIR, "renders"), exist_ok=True)
    os.makedirs(os.path.join(R531_DIR, "blender"), exist_ok=True)

    for v in ("a", "b", "c"):
        bpy.ops.wm.open_mainfile(filepath=R53_BLEND)
        sc = bpy.context.scene
        tex_path = os.path.join(R531_DIR, "textures", f"human_male_r531_{v}.png")
        for img in bpy.data.images:
            if "human_male" in img.name.lower() or "human_male" in (img.filepath or "").lower():
                img.filepath = tex_path
                img.reload()
        for mat in bpy.data.materials:
            if mat.use_nodes and mat.node_tree:
                for node in mat.node_tree.nodes:
                    if node.type == "TEX_IMAGE":
                        node.interpolation = "Closest"

        # Ensure camera/studio matches Stage 1/Stage 2 setup
        cam_obj = next((o for o in sc.objects if o.type == "CAMERA"), None)
        if cam_obj is None:
            cam_obj = setup_r53_studio(sc, clay_mode=False)
        else:
            sc.camera = cam_obj

        blend_out = os.path.join(R531_DIR, "blender", f"human_male_r531_{v}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=blend_out)

        views = [
            ("front",         (0.0,  -1.95, 1.76), (0.0, 0.0, 1.68), 1200, 1200, 55.0),
            ("three_quarter", (-1.38,-1.52, 1.98), (0.0, 0.0, 1.67), 1200, 1200, 55.0),
            ("side",          (-2.05, 0.0,  1.76), (0.0, 0.0, 1.70), 1200, 1200, 55.0),
            ("full_3q",       (-2.35,-2.75, 1.85), (0.0, 0.0, 1.08), 1200, 1400, 52.0),
        ]
        for vname, cloc, ctgt, rw, rh, lens in views:
            out_p = os.path.join(R531_DIR, "renders", f"r531_{v}_{vname}.png")
            render_view(sc, cam_obj, cloc, ctgt, out_p, rw, rh, lens=lens)

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("RENDER_R531_OK\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        raise
