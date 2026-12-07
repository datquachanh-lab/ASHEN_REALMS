"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.2 Track A (3D Hair Geometry Finalization)
Builds R5.4.2 Human Male Head & Asymmetric Layered Voxel Hair in Blender 5.3+
(1 MC-px = 0.0625 m, -Y = Front, -X = Viewer Left / Char Right, +X = Viewer Right / Char Left).
Resolves R542-ART-004..008:
- Sharper sweeping central fringe lock & asymmetric outer fringe lengths (004, 006)
- Slender tapered sideburns cleanly exposing & framing 3D ears (005)
- Stronger directional crown & swept-back side tiers (006)
- Inward-tapered nape locks with staggered rear depth matching APPROVED REF BACK HAIR (008)
"""
from __future__ import annotations

import math
import os
import traceback
import bpy
from mathutils import Euler, Vector

ROOT = r"c:\Users\Admin\Desktop\ASHEN_REALMS"
R542_DIR = os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_4_2")
LOG_FILE = os.path.join(R542_DIR, "scripts", "build_r542_head_and_hair.log")
PX = 0.0625


def make_clay_mats() -> tuple[bpy.types.Material, bpy.types.Material]:
    def _mat(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
        bsdf.inputs["Roughness"].default_value = 0.85
        return m
    return _mat("ClaySkin", (0.74, 0.64, 0.56)), _mat("ClayHair", (0.37, 0.25, 0.17))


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

    # --- 1. Base Head, Prominent Clean 3D Ears & Neck ---
    groups["head_base"].append(add_voxel_box("head_skull", -4.0, 4.0, -4.0, 4.0, 24.0, 32.0, skin_mat, uv_tag="head"))
    groups["head_base"].append(add_voxel_box("ear_r", -4.70, -4.0, -0.85, 1.15, 25.40, 28.05, skin_mat, uv_tag="ear_r"))
    groups["head_base"].append(add_voxel_box("ear_l", 4.0, 4.70, -0.85, 1.15, 25.40, 28.05, skin_mat, uv_tag="ear_l"))
    groups["head_base"].append(add_voxel_box("neck_base", -1.95, 1.95, -1.65, 1.65, 22.4, 24.2, skin_mat, uv_tag="neck"))

    # --- 2. Hair Crown (High asymmetrical crest with varied angles & overlapping depth, NO flat slabs) ---
    crown_specs = [
        ("crown_core_cap",       -4.20,  4.20, -4.00,  4.45, 31.30, 33.25, (0, 0, 0),    "hair_crown_md"),
        ("crown_hero_peak",      -1.85,  1.45, -3.55,  2.15, 32.95, 36.05, (7, -6, 5),   "hair_crown_hi"),
        ("crown_crest_l_wing",   -4.25, -1.25, -3.35,  2.85, 32.55, 35.05, (5, -9, -3),  "hair_crown_hi"),
        ("crown_crest_r_wing",    0.95,  3.95, -3.15,  2.75, 32.45, 34.70, (6, 8, -4),   "hair_crown_hi"),
        ("crown_step_outer_r",   -4.95, -2.55, -2.55,  3.45, 31.85, 33.90, (3, -11, 0),  "hair_crown_md"),
        ("crown_step_outer_l",    2.55,  4.85, -2.55,  3.45, 31.75, 33.75, (3, 11, 0),   "hair_crown_md"),
        ("crown_rear_ridge_c",   -2.45,  2.25,  1.25,  5.35, 32.85, 35.45, (-11, 3, 0),  "hair_crown_hi"),
        ("crown_rear_wing_l",    -4.55, -1.45,  0.85,  4.95, 32.25, 34.55, (-9, -6, 0),  "hair_crown_md"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in crown_specs:
        groups["hair_crown"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 3. Front Fringe (R542-ART-004/006: Sweeping asymmetric locks + clean open right notch above brow) ---
    fringe_specs = [
        # Signature central-right-to-left diagonal hero lock dipping cleanly to nose-bridge (above eyes)
        ("fringe_hero_bridge",   -0.65,  1.45, -5.15, -3.55, 30.35, 34.05, (9, -12, -5), "hair_fringe_hi"),
        ("fringe_hero_tip",      -1.45, -0.05, -5.35, -3.85, 28.95, 31.45, (6, -13, -4), "hair_fringe_md"),
        # Viewer-left (-X) varied asymmetric cascade locks (different widths/angles/lengths!)
        ("fringe_l_inner_clump", -3.05, -0.95, -5.05, -3.65, 29.75, 33.45, (5, -8, 0),   "hair_fringe_hi"),
        ("fringe_l_outer_wing",  -5.25, -2.75, -4.65, -3.15, 29.10, 32.65, (3, -9, -3),  "hair_fringe_md"),
        # Viewer-right (+X) open forehead notch above inner brow + bold arched temple sweep
        ("fringe_r_notch_crest",  1.05,  3.15, -4.85, -3.70, 31.35, 33.45, (7, 5, 0),    "hair_fringe_hi"),
        ("fringe_r_temple_sweep", 2.65,  5.05, -4.75, -3.25, 29.35, 32.85, (5, 9, 4),    "hair_fringe_md"),
        ("fringe_r_corner_tip",   4.05,  5.35, -4.35, -2.95, 28.45, 31.55, (2, 7, 0),    "hair_fringe_md"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in fringe_specs:
        groups["hair_fringe"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 4. Right Side Hair (-X, Viewer Left: R542-ART-005 clean ear exposure + slender sideburn + backward sweep) ---
    side_r_specs = [
        # Slender tapered sideburn strictly in front of the ear (exposes ear from side & 3/4!)
        ("side_r_sideburn_slim",  -4.85, -3.85, -3.65, -1.75, 25.85, 31.25, (0, 0, 0),    "hair_side_r"),
        # Swept-back over-ear upper tiers (higher than ear_r top z=28.05!)
        ("side_r_temple_arch",    -5.55, -3.85, -2.75,  1.65, 29.45, 32.85, (-8, -5, 0),  "hair_side_r"),
        ("side_r_mid_sweep",      -5.75, -3.85,  0.55,  5.65, 28.35, 32.45, (-13, -6, 0), "hair_side_r"),
        ("side_r_flare_tail",     -5.95, -4.25,  2.65,  6.75, 27.95, 30.85, (-16, -9, 0), "hair_side_r"),
        # Behind-ear lower lock recessed cleanly behind ear_r (y1=1.15 < 1.55 gap!)
        ("side_r_behind_ear",     -4.65, -3.75,  1.65,  4.85, 25.05, 28.55, (-5, 0, 0),   "hair_side_r"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in side_r_specs:
        groups["hair_side_r"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 5. Left Side Hair (+X, Viewer Right: matching clean ear framing + swept-back volume) ---
    side_l_specs = [
        ("side_l_sideburn_slim",   3.85,  4.85, -3.65, -1.75, 25.75, 31.25, (0, 0, 0),    "hair_side_l"),
        ("side_l_temple_arch",     3.85,  5.55, -2.75,  1.75, 29.35, 32.85, (-8, 5, 0),   "hair_side_l"),
        ("side_l_mid_sweep",       3.85,  5.75,  0.45,  5.80, 28.25, 32.35, (-13, 6, 0),  "hair_side_l"),
        ("side_l_flare_tail",      4.25,  5.95,  2.75,  6.85, 28.05, 30.95, (-15, 9, 0),  "hair_side_l"),
        ("side_l_behind_ear",      3.75,  4.65,  1.65,  4.85, 24.95, 28.45, (-5, 0, 0),   "hair_side_l"),
    ]
    for nm, x0, x1, y0, y1, z0, z1, rot, utag in side_l_specs:
        groups["hair_side_l"].append(add_voxel_box(nm, x0, x1, y0, y1, z0, z1, hair_mat, rot_deg=rot, uv_tag=utag))

    # --- 6. Rear Asymmetric Cascade (+Y, Back: R542-ART-008 wide stepped crown -> inward-tapered organic nape) ---
    back_specs = [
        ("back_core_under",       -3.85,  3.85,  3.60,  4.75, 25.15, 32.45, (0, 0, 0),    "hair_back"),
        ("back_upper_l_shelf",    -4.95, -1.55,  3.95,  6.45, 29.75, 34.15, (-10, -6, 0), "hair_crown_md"),
        ("back_upper_c_peak",     -1.45,  1.95,  4.15,  7.15, 29.35, 34.75, (-14, 3, 0),  "hair_crown_hi"),
        ("back_upper_r_shelf",     1.95,  4.85,  3.85,  6.05, 29.45, 33.25, (-9, 6, 0),   "hair_back"),
        ("back_mid_l_wing",       -4.55, -2.25,  4.05,  5.95, 26.25, 30.85, (-7, -5, 0),  "hair_back"),
        ("back_mid_l_drop",       -2.15, -0.05,  4.25,  6.85, 24.35, 30.25, (-10, -2, 0), "hair_back"),
        ("back_mid_r_step",        0.15,  2.25,  4.00,  5.80, 25.65, 30.95, (-7, 3, 0),   "hair_back"),
        ("back_mid_r_wing",        2.35,  4.65,  4.05,  6.50, 26.35, 30.35, (-9, 6, 0),   "hair_back"),
        # Inward-tapered organic nape locks (narrower than ear width +/-4.0 so lower corners stay clean!)
        ("back_nape_taper_l",     -3.15, -1.35,  3.85,  5.15, 24.45, 27.15, (-4, -3, 0),  "hair_back"),
        ("back_nape_taper_c",     -1.15,  1.05,  3.95,  5.85, 23.55, 26.95, (-6, 2, 0),   "hair_back"),
        ("back_nape_taper_r",      1.15,  3.15,  3.85,  5.05, 24.65, 27.35, (-3, 3, 0),   "hair_back"),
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

    clay_dir = os.path.join(R542_DIR, "renders", "clay")
    os.makedirs(clay_dir, exist_ok=True)
    os.makedirs(os.path.join(R542_DIR, "blender"), exist_ok=True)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(R542_DIR, "blender", "human_male_r542_head_clay.blend"))

    views = [
        ("front",         (0.0,  -1.95, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("three_quarter", (1.35, -1.55, 2.02), (0.0, 0.0, 1.80), 55.0),
        ("right_side",    (-2.05, 0.05, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("left_side",     (2.05,  0.05, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("back",          (0.0,   2.05, 1.82), (0.0, 0.0, 1.80), 55.0),
        ("top",           (0.0,  -0.02, 3.85), (0.0, 0.0, 1.80), 55.0),
    ]
    for vn, cloc, ctgt, lens in views:
        render_cam(sc, cam, cloc, ctgt, os.path.join(clay_dir, f"r542_clay_{vn}.png"), 1024, 1024, lens)

    total = sum(len(v) for v in groups.values())
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"R542_CLAY_OK elements={total}\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        raise
