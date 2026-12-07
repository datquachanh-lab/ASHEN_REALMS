"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4 Phase 2, 3 & 6
Reconstructs the Owner-Approved Human Male Hero Head & Voluminous Layered 3D Voxel Hair
in Blender 5.3+ (1 MC-px = 0.0625 m, -Y = Front, -X = Viewer Left / Char Right, +X = Viewer Right / Char Left).
Produces neutral clay renders (front, three_quarter, left_side, right_side, back, top)
and saves human_male_r54_head_clay.blend.
"""
from __future__ import annotations

import math
import os
import traceback
import bpy
from mathutils import Euler, Vector

ROOT = r"c:\Users\Admin\Desktop\ASHEN_REALMS"
R54_DIR = os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_4")
LOG_FILE = os.path.join(R54_DIR, "scripts", "build_r54_head_and_hair.log")
PX = 0.0625


def make_clay_mats() -> tuple[bpy.types.Material, bpy.types.Material]:
    def _mat(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
        bsdf.inputs["Roughness"].default_value = 0.88
        return m
    return _mat("ClaySkin", (0.64, 0.57, 0.52)), _mat("ClayHair", (0.29, 0.22, 0.18))


def add_voxel_box(
    name: str,
    x0: float, x1: float,
    y0: float, y1: float,
    z0: float, z1: float,
    mat: bpy.types.Material,
    rot_deg: tuple[float, float, float] = (0.0, 0.0, 0.0),
    origin_px: tuple[float, float, float] | None = None,
    uv_tag: str = "hair",
) -> bpy.types.Object:
    cx = (x0 + x1) * 0.5 * PX
    cy = (y0 + y1) * 0.5 * PX
    cz = (z0 + z1) * 0.5 * PX
    sx = max(0.05, abs(x1 - x0)) * PX
    sy = max(0.05, abs(y1 - y0)) * PX
    sz = max(0.05, abs(z1 - z0)) * PX

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    if origin_px is not None:
        ox, oy, oz = origin_px[0] * PX, origin_px[1] * PX, origin_px[2] * PX
    else:
        ox, oy, oz = cx, cy, cz

    # Shift mesh vertices relative to pivot origin
    for v in obj.data.vertices:
        v.co.x += (cx - ox)
        v.co.y += (cy - oy)
        v.co.z += (cz - oz)
    obj.location = (ox, oy, oz)
    obj.rotation_euler = Euler((math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])), "XYZ")
    obj.data.materials.append(mat)

    # Store exact MC-px metadata for clean Blockbench .bbmodel conversion
    obj["mc_box"] = [x0, y0, z0, x1, y1, z1]
    obj["mc_rot"] = list(rot_deg)
    obj["mc_origin"] = [ox / PX, oy / PX, oz / PX]
    obj["uv_tag"] = uv_tag
    return obj


def build_head_and_hair_objects(skin_mat: bpy.types.Material, hair_mat: bpy.types.Material) -> dict[str, list[bpy.types.Object]]:
    groups: dict[str, list[bpy.types.Object]] = {
        "head_base": [],
        "hair_crown": [],
        "hair_fringe": [],
        "hair_side_r": [],
        "hair_side_l": [],
        "hair_back": [],
    }

    # --- 1. Base Head, 3D Ears & Neck ---
    groups["head_base"].append(add_voxel_box("head_skull", -4.0, 4.0, -4.0, 4.0, 24.0, 32.0, skin_mat, uv_tag="head"))
    groups["head_base"].append(add_voxel_box("ear_r", -4.60, -4.0, -0.75, 1.05, 25.55, 27.95, skin_mat, uv_tag="ear_r"))
    groups["head_base"].append(add_voxel_box("ear_l", 4.0, 4.60, -0.75, 1.05, 25.55, 27.95, skin_mat, uv_tag="ear_l"))
    groups["head_base"].append(add_voxel_box("neck_base", -1.95, 1.95, -1.65, 1.65, 22.4, 24.2, skin_mat, uv_tag="neck"))

    # --- 2. Hair Crown (High voluminous stepped & tilted crown ridges z=31.4..35.8) ---
    crown_specs = [
        ("crown_core_cap",       -4.25,  4.25, -4.15,  4.45, 31.35, 33.15, (0, 0, 0),    "hair_crown_md"),
        ("crown_peak_center",    -1.60,  1.45, -3.15,  2.35, 33.10, 35.65, (6, -5, 4),   "hair_crown_hi"),
        ("crown_ridge_mid_r",    -3.85, -0.95, -3.65,  2.85, 32.85, 34.95, (8, -6, 0),   "hair_crown_hi"),
        ("crown_ridge_mid_l",     0.85,  3.75, -3.45,  2.65, 32.75, 34.70, (6, 7, -4),   "hair_crown_hi"),
        ("crown_step_outer_r",   -4.75, -2.55, -2.95,  3.35, 32.10, 34.10, (4, -10, 0),  "hair_crown_md"),
        ("crown_step_outer_l",    2.45,  4.65, -2.95,  3.35, 32.05, 33.95, (4, 10, 0),   "hair_crown_md"),
        ("crown_top_tuft_back",  -2.20,  2.20,  1.25,  4.75, 33.05, 35.15, (-10, 0, 0),  "hair_crown_hi"),
        ("crown_whorl_bridge",   -0.65,  2.15, -4.25, -1.55, 32.95, 34.55, (10, 4, -5),  "hair_crown_hi"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in crown_specs:
        groups["hair_crown"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 3. Front Fringe (Signature center-right swept lock + asymmetric left cascade + right open notch) ---
    fringe_specs = [
        # Center hero swept lock dipping cleanly to nose-bridge without blocking left brow
        ("fringe_hero_sweep",    -1.25,  0.55, -5.05, -3.65, 29.25, 33.45, (7, -11, 0),  "hair_fringe_hi"),
        ("fringe_hero_tip",      -1.40, -0.15, -5.15, -3.85, 29.05, 30.55, (4, -8, 0),   "hair_fringe_md"),
        # Viewer-left (character right, -X) cascading 3-tier fringe above brow line
        ("fringe_r_inner",       -2.95, -1.15, -4.95, -3.75, 29.85, 33.15, (6, -5, 0),   "hair_fringe_hi"),
        ("fringe_r_mid",         -4.35, -2.55, -4.85, -3.65, 29.65, 32.85, (5, -4, 0),   "hair_fringe_md"),
        ("fringe_r_outer",       -5.25, -3.75, -4.55, -3.25, 29.25, 32.30, (0, -8, 0),   "hair_fringe_md"),
        # Viewer-right (character left, +X) open squared forehead notch + temple arch
        ("fringe_l_notch_arch",   0.35,  2.55, -4.85, -3.75, 31.15, 33.25, (6, 4, 0),    "hair_fringe_hi"),
        ("fringe_l_temple_step",  2.35,  4.45, -4.85, -3.55, 29.85, 32.75, (4, 6, 0),    "hair_fringe_md"),
        ("fringe_l_outer_drop",   3.75,  5.15, -4.55, -3.15, 28.55, 32.05, (0, 8, 0),    "hair_fringe_md"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in fringe_specs:
        groups["hair_fringe"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 4. Right Side Hair (-X, Viewer Left: 2-tier sideburn in front of ear + stepped swept-back locks) ---
    side_r_specs = [
        ("side_r_sideburn_upper", -4.95, -3.85, -3.75, -1.75, 26.85, 31.45, (0, 0, 0),    "hair_side_r"),
        ("side_r_sideburn_tip",   -4.75, -3.95, -2.55, -1.05, 25.35, 28.45, (0, 0, 0),    "hair_side_r"),
        ("side_r_upper_fwd",      -5.45, -3.85, -2.65,  0.95, 29.45, 32.75, (-8, -5, 0),  "hair_side_r"),
        ("side_r_upper_aft",      -5.65, -3.85,  0.45,  4.35, 29.15, 32.55, (-12, -6, 0), "hair_side_r"),
        ("side_r_mid_sweep",      -5.35, -3.85,  1.05,  5.45, 27.35, 30.55, (-14, -5, 0), "hair_side_r"),
        ("side_r_behind_ear",     -4.85, -3.85,  1.25,  4.65, 24.45, 28.35, (0, 0, 0),    "hair_side_r"),
        ("side_r_flare_tuft",     -5.75, -4.35,  2.55,  6.15, 27.65, 30.15, (-16, -9, 0), "hair_side_r"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in side_r_specs:
        groups["hair_side_r"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 5. Left Side Hair (+X, Viewer Right: symmetric 2-tier sideburn + stepped swept-back locks) ---
    side_l_specs = [
        ("side_l_sideburn_upper",  3.85,  4.95, -3.75, -1.75, 26.85, 31.45, (0, 0, 0),    "hair_side_l"),
        ("side_l_sideburn_tip",    3.95,  4.75, -2.55, -1.05, 25.35, 28.45, (0, 0, 0),    "hair_side_l"),
        ("side_l_upper_fwd",       3.85,  5.45, -2.65,  0.95, 29.45, 32.75, (-8, 5, 0),   "hair_side_l"),
        ("side_l_upper_aft",       3.85,  5.65,  0.45,  4.35, 29.15, 32.55, (-12, 6, 0),  "hair_side_l"),
        ("side_l_mid_sweep",       3.85,  5.35,  1.05,  5.45, 27.35, 30.55, (-14, 5, 0),  "hair_side_l"),
        ("side_l_behind_ear",      3.85,  4.85,  1.25,  4.65, 24.45, 28.35, (0, 0, 0),    "hair_side_l"),
        ("side_l_flare_tuft",      4.35,  5.75,  2.55,  6.15, 27.65, 30.15, (-16, 9, 0),  "hair_side_l"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in side_l_specs:
        groups["hair_side_l"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 6. Rear Layered Hair (+Y, Back: staggered Y-depth cascading locks + tapered nape) ---
    back_specs = [
        ("back_core_base",        -4.15,  4.15,  3.65,  4.85, 25.15, 32.45, (0, 0, 0),    "hair_back"),
        ("back_upper_row_r",      -4.35, -1.45,  3.85,  6.25, 29.75, 33.45, (-10, -5, 0), "hair_back"),
        ("back_upper_row_c",      -1.55,  1.65,  4.05,  6.65, 30.15, 34.15, (-13, 0, 0),  "hair_back"),
        ("back_upper_row_l",       1.45,  4.35,  3.85,  6.10, 29.55, 33.25, (-10, 5, 0),  "hair_back"),
        ("back_mid_lock_r2",      -4.15, -2.35,  4.05,  5.45, 26.45, 30.45, (-6, -4, 0),  "hair_back"),
        ("back_mid_lock_r1",      -2.45, -0.55,  4.25,  6.25, 26.05, 30.85, (-9, 0, 0),   "hair_back"),
        ("back_mid_lock_c",       -0.65,  1.25,  4.15,  5.75, 26.85, 31.25, (-7, 0, 0),   "hair_back"),
        ("back_mid_lock_l1",       1.15,  2.85,  4.25,  6.20, 26.25, 30.65, (-9, 3, 0),   "hair_back"),
        ("back_mid_lock_l2",       2.65,  4.25,  4.05,  5.35, 26.75, 30.25, (-5, 5, 0),   "hair_back"),
        ("back_nape_r",           -3.35, -1.55,  3.85,  5.05, 24.45, 27.35, (-3, 0, 0),   "hair_back"),
        ("back_nape_c_r",         -1.65,  0.15,  3.95,  5.55, 23.65, 27.15, (-5, 0, 0),   "hair_back"),
        ("back_nape_c_l",          0.05,  1.85,  3.85,  5.15, 24.15, 27.25, (-3, 0, 0),   "hair_back"),
        ("back_nape_l",            1.75,  3.45,  3.85,  5.35, 24.55, 27.45, (-4, 0, 0),   "hair_back"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in back_specs:
        groups["hair_back"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    return groups


def setup_clay_studio(sc: bpy.types.Scene) -> bpy.types.Object:
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in sc.render.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("ClayWorld")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.78, 0.77, 0.75, 1.0)
    bg.inputs["Strength"].default_value = 0.75

    def _add_light(name: str, loc: tuple[float, float, float], rot_deg: tuple[float, float, float], energy: float, size: float) -> None:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = Euler((math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])), "XYZ")

    _add_light("Key",  (1.4, -2.0, 2.8), (55, 0, 35), 115.0, 2.2)
    _add_light("Fill", (-1.8, -1.6, 2.1), (68, 0, -45), 55.0, 2.8)
    _add_light("Rim",  (0.2, 2.2, 2.7), (120, 0, 0), 105.0, 2.4)

    cd = bpy.data.cameras.new("ClayCam")
    cam = bpy.data.objects.new("ClayCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def render_cam(sc: bpy.types.Scene, cam: bpy.types.Object, loc: tuple[float, float, float], tgt: tuple[float, float, float], out_png: str, rw: int = 1024, rh: int = 1024, lens: float = 55.0) -> None:
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x = rw
    sc.render.resolution_y = rh
    sc.render.filepath = out_png
    bpy.ops.render.render(write_still=True)


def main() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    skin_m, hair_m = make_clay_mats()
    groups = build_head_and_hair_objects(skin_m, hair_m)
    cam = setup_clay_studio(sc)

    clay_dir = os.path.join(R54_DIR, "renders", "clay")
    os.makedirs(clay_dir, exist_ok=True)
    os.makedirs(os.path.join(R54_DIR, "blender"), exist_ok=True)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(R54_DIR, "blender", "human_male_r54_head_clay.blend"))

    views = [
        ("front",         (0.0,  -1.95, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("three_quarter", (1.35, -1.55, 2.02), (0.0, 0.0, 1.80), 55.0),
        ("right_side",    (-2.05, 0.05, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("left_side",     (2.05,  0.05, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("back",          (0.0,   2.05, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("top",           (0.0,  -0.02, 3.85), (0.0, 0.0, 1.80), 55.0),
    ]
    for vn, cloc, ctgt, lens in views:
        render_cam(sc, cam, cloc, ctgt, os.path.join(clay_dir, f"r54_clay_{vn}.png"), 1024, 1024, lens)

    total = sum(len(v) for v in groups.values())
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"R54_CLAY_OK elements={total}\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        raise
