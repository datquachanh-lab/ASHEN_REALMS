"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.1 Phase 3 & 4
Reconstructs the R5.4.1 Human Male Hero Head & Chunky Asymmetric Layered 3D Voxel Hair
in Blender 5.3+ (1 MC-px = 0.0625 m, -Y = Front, -X = Viewer Left / Char Right, +X = Viewer Right / Char Left).
Resolves R541-HAIR-001..004 (no wooden strips, broken rear symmetry, bold directional fringe, clear planes).
"""
from __future__ import annotations

import math
import os
import traceback
import bpy
from mathutils import Euler, Vector

ROOT = r"c:\Users\Admin\Desktop\ASHEN_REALMS"
R541_DIR = os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_4_1")
LOG_FILE = os.path.join(R541_DIR, "scripts", "build_r541_head_and_hair.log")
PX = 0.0625


def make_clay_mats() -> tuple[bpy.types.Material, bpy.types.Material]:
    def _mat(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
        bsdf.inputs["Roughness"].default_value = 0.86
        return m
    return _mat("ClaySkin", (0.72, 0.63, 0.56)), _mat("ClayHair", (0.35, 0.24, 0.17))


def add_voxel_box(
    name: str,
    x0: float, x1: float,
    y0: float, y1: float,
    z0: float, z1: float,
    mat: bpy.types.Material,
    rot_deg: tuple[float, float, float] = (0.0, 0.0, 0.0),
    origin_px: tuple[float, float, float] | None = None,
    uv_tag: str = "hair_crown_md",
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

    for v in obj.data.vertices:
        v.co.x += (cx - ox)
        v.co.y += (cy - oy)
        v.co.z += (cz - oz)
    obj.location = (ox, oy, oz)
    obj.rotation_euler = Euler((math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])), "XYZ")
    obj.data.materials.append(mat)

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

    # --- 1. Base Head, 3D Ears & Neck (preserved architecture) ---
    groups["head_base"].append(add_voxel_box("head_skull", -4.0, 4.0, -4.0, 4.0, 24.0, 32.0, skin_mat, uv_tag="head"))
    groups["head_base"].append(add_voxel_box("ear_r", -4.60, -4.0, -0.75, 1.05, 25.55, 27.95, skin_mat, uv_tag="ear_r"))
    groups["head_base"].append(add_voxel_box("ear_l", 4.0, 4.60, -0.75, 1.05, 25.55, 27.95, skin_mat, uv_tag="ear_l"))
    groups["head_base"].append(add_voxel_box("neck_base", -1.95, 1.95, -1.65, 1.65, 22.4, 24.2, skin_mat, uv_tag="neck"))

    # --- 2. Hair Crown (Chunky stepped crest + clear top-lit plane separation, NO thin strips) ---
    crown_specs = [
        ("crown_core_cap",       -4.20,  4.20, -4.05,  4.45, 31.30, 33.25, (0, 0, 0),    "hair_crown_md"),
        ("crown_peak_hero",      -2.10,  1.25, -3.20,  2.40, 33.00, 35.85, (5, -4, 3),   "hair_crown_hi"),
        ("crown_crest_r",        -4.10, -1.35, -3.55,  2.90, 32.65, 34.85, (6, -7, 0),   "hair_crown_hi"),
        ("crown_crest_l",         0.75,  3.85, -3.35,  2.75, 32.55, 34.60, (5, 7, -3),   "hair_crown_hi"),
        ("crown_step_outer_r",   -4.85, -2.50, -2.65,  3.45, 31.95, 33.90, (3, -9, 0),   "hair_crown_md"),
        ("crown_step_outer_l",    2.45,  4.75, -2.65,  3.45, 31.85, 33.75, (3, 9, 0),    "hair_crown_md"),
        ("crown_rear_ridge",     -2.85,  2.35,  1.15,  4.95, 32.95, 35.25, (-9, 3, 0),   "hair_crown_hi"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in crown_specs:
        groups["hair_crown"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 3. Front Fringe (Bold directional overlapping locks, signature center-left sweep + right notch) ---
    fringe_specs = [
        ("fringe_hero_upper",    -1.05,  1.35, -5.05, -3.55, 30.25, 33.65, (7, -9, 0),   "hair_fringe_hi"),
        ("fringe_hero_tip",      -1.55,  0.15, -5.25, -3.80, 28.95, 31.35, (4, -10, 0),  "hair_fringe_md"),
        ("fringe_r_inner_lock",  -3.25, -0.95, -5.00, -3.65, 29.75, 33.25, (5, -6, 0),   "hair_fringe_hi"),
        ("fringe_r_outer_lock",  -5.15, -2.85, -4.65, -3.20, 29.15, 32.60, (2, -7, 0),   "hair_fringe_md"),
        ("fringe_l_notch_arch",   0.75,  2.85, -4.85, -3.70, 31.25, 33.35, (6, 4, 0),    "hair_fringe_hi"),
        ("fringe_l_temple_lock",  2.45,  4.85, -4.85, -3.35, 29.25, 32.75, (4, 7, 0),    "hair_fringe_md"),
        ("fringe_l_outer_drop",   3.95,  5.25, -4.45, -2.95, 28.15, 31.65, (0, 6, 0),    "hair_fringe_md"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in fringe_specs:
        groups["hair_fringe"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 4. Right Side Hair (-X, Viewer Left: 5 bold layered masses, no thin wooden slats) ---
    side_r_specs = [
        ("side_r_sideburn",       -4.95, -3.85, -3.75, -1.25, 25.55, 31.45, (0, 0, 0),    "hair_side_r"),
        ("side_r_temple_mass",    -5.55, -3.85, -2.85,  1.25, 29.45, 32.85, (-7, -5, 0),  "hair_side_r"),
        ("side_r_mid_sweep",      -5.65, -3.85,  0.45,  5.15, 27.65, 32.25, (-11, -6, 0), "hair_side_r"),
        ("side_r_behind_ear",     -4.95, -3.85,  1.20,  4.75, 24.55, 28.65, (0, 0, 0),    "hair_side_r"),
        ("side_r_flare_chunk",    -5.85, -4.25,  2.45,  6.05, 27.85, 30.75, (-14, -8, 0), "hair_side_r"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in side_r_specs:
        groups["hair_side_r"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 5. Left Side Hair (+X, Viewer Right: 5 bold layered masses, slight organic offset vs R) ---
    side_l_specs = [
        ("side_l_sideburn",        3.85,  4.95, -3.75, -1.25, 25.45, 31.45, (0, 0, 0),    "hair_side_l"),
        ("side_l_temple_mass",     3.85,  5.55, -2.85,  1.35, 29.35, 32.85, (-7, 5, 0),   "hair_side_l"),
        ("side_l_mid_sweep",       3.85,  5.65,  0.35,  5.30, 27.55, 32.15, (-12, 6, 0),  "hair_side_l"),
        ("side_l_behind_ear",      3.85,  4.95,  1.20,  4.75, 24.45, 28.55, (0, 0, 0),    "hair_side_l"),
        ("side_l_flare_chunk",     4.25,  5.85,  2.55,  6.15, 27.95, 30.85, (-13, 8, 0),  "hair_side_l"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in side_l_specs:
        groups["hair_side_l"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 6. Rear Asymmetric Cascade (+Y, Back: breaks R5.4 grid symmetry with strong Y-depth stepping) ---
    back_specs = [
        ("back_core_under",       -4.15,  4.15,  3.60,  4.75, 24.85, 32.45, (0, 0, 0),    "hair_back"),
        ("back_crest_left_high",  -4.45, -1.45,  3.95,  6.35, 29.85, 34.05, (-10, -5, 0), "hair_crown_md"),
        ("back_crest_center_big", -1.25,  1.85,  4.15,  7.05, 29.35, 34.55, (-14, 2, 0),  "hair_crown_hi"),
        ("back_crest_right_step",  2.00,  4.50,  3.85,  5.95, 29.45, 33.15, (-8, 6, 0),   "hair_back"),
        ("back_lock_l_outer",     -4.35, -2.35,  4.05,  5.65, 25.55, 30.65, (-6, -5, 0),  "hair_back"),
        ("back_lock_l_mid_long",  -2.05, -0.05,  4.25,  6.75, 24.25, 30.15, (-10, -2, 0), "hair_back"),
        ("back_lock_r_mid_high",   0.25,  2.25,  4.00,  5.75, 25.75, 30.95, (-7, 3, 0),   "hair_back"),
        ("back_lock_r_outer",      2.45,  4.45,  4.05,  6.45, 26.05, 30.25, (-9, 6, 0),   "hair_back"),
        ("back_nape_asym_l",      -3.45, -1.45,  3.85,  5.15, 24.05, 27.15, (-4, 0, 0),   "hair_back"),
        ("back_nape_asym_c",      -1.15,  1.25,  3.95,  5.85, 23.45, 26.85, (-6, 2, 0),   "hair_back"),
        ("back_nape_asym_r",       1.45,  3.55,  3.85,  5.05, 24.35, 27.35, (-3, -2, 0),  "hair_back"),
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

    clay_dir = os.path.join(R541_DIR, "renders", "clay")
    os.makedirs(clay_dir, exist_ok=True)
    os.makedirs(os.path.join(R541_DIR, "blender"), exist_ok=True)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(R541_DIR, "blender", "human_male_r541_head_clay.blend"))

    views = [
        ("front",         (0.0,  -1.95, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("three_quarter", (1.35, -1.55, 2.02), (0.0, 0.0, 1.80), 55.0),
        ("right_side",    (-2.05, 0.05, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("left_side",     (2.05,  0.05, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("back",          (0.0,   2.05, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("top",           (0.0,  -0.02, 3.85), (0.0, 0.0, 1.80), 55.0),
    ]
    for vn, cloc, ctgt, lens in views:
        render_cam(sc, cam, cloc, ctgt, os.path.join(clay_dir, f"r541_clay_{vn}.png"), 1024, 1024, lens)

    total = sum(len(v) for v in groups.values())
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"R541_CLAY_OK elements={total}\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        raise
