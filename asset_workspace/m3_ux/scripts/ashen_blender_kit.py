"""
ASHEN REALMS: THE ETERNAL TOWER - Reusable Blender 5.3.0 Technical Art Kit
=========================================================================
Provides standardized utilities for M3-UX asset production and QA:
  - Clean scene reset & collection organization
  - Integer-grid voxel cuboid mesh builder (applied transforms, outward normals, zero z-fighting)
  - Closest pixel-art PNG atlas material setup (sRGB color)
  - Standardized studio lighting (#1E2026 slate backdrop, warm key + cool rim)
  - Standardized cameras (front, back, left, right, top, three_quarter, transparent, icon)
  - UV layout preview PNG export (works headlessly without external addons)
  - Geometry stats JSON export
  - Minecraft Java 1.21.4 3D Item JSON exporter (valid rotations & display transforms)
"""

from __future__ import annotations

import json
import math
import os
from typing import Any, Callable, Iterable, Sequence

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

PX = 0.0625  # 1 Minecraft pixel = 1/16 block = 0.0625 m
HALF_PX = 0.03125  # 1/32 block = 0.03125 m
VALID_MC_ROTATIONS = (-45.0, -22.5, 0.0, 22.5, 45.0)
MC_FACE_NAMES = ("north", "east", "south", "west", "up", "down")

STANDARD_COLLECTIONS = (
    "Voxel_Base",
    "Voxel_Trim",
    "Voxel_Attachments",
    "Preview_Studio",
)

STANDARD_CAMERA_NAMES = (
    "front",
    "back",
    "left",
    "right",
    "top",
    "three_quarter",
    "transparent",
    "icon",
)

DEFAULT_DISPLAY_TRANSFORMS = {
    "thirdperson_righthand": {
        "rotation": [0, -90, 55],
        "translation": [0, 4.0, 0.5],
        "scale": [0.85, 0.85, 0.85],
    },
    "firstperson_righthand": {
        "rotation": [0, -90, 25],
        "translation": [1.13, 3.2, 1.13],
        "scale": [0.68, 0.68, 0.68],
    },
    "gui": {
        "rotation": [30, 225, 0],
        "translation": [0, 0, 0],
        "scale": [0.75, 0.75, 0.75],
    },
    "ground": {
        "rotation": [0, 0, 0],
        "translation": [0, 3.0, 0],
        "scale": [0.5, 0.5, 0.5],
    },
}


# ---------------------------------------------------------------------------
# Color & Math Helpers
# ---------------------------------------------------------------------------

def _srgb_channel_to_linear(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgb(hex_color: str) -> tuple[float, float, float]:
    """Convert a '#RRGGBB' sRGB hex string to Blender linear RGB tuple."""
    h = hex_color.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected 6-digit hex color, got: {hex_color!r}")
    r = _srgb_channel_to_linear(int(h[0:2], 16) / 255.0)
    g = _srgb_channel_to_linear(int(h[2:4], 16) / 255.0)
    b = _srgb_channel_to_linear(int(h[4:6], 16) / 255.0)
    return (r, g, b)


def snap_to_grid(val: float, step: float = 1.0) -> float:
    """Snap a pixel-space value to the given grid step (e.g. 1.0 = integer px, 0.5 = half px)."""
    if step <= 0:
        return float(val)
    return round(val / step) * step


def blender_to_mc_coords(pt_px: Sequence[float]) -> list[float]:
    """
    Convert Blender Z-up pixel coords (X, Y_depth, Z_up)
    to Minecraft Java Y-up pixel coords (X, Y_up, Z_depth).
    """
    return [round(float(pt_px[0]), 4), round(float(pt_px[2]), 4), round(float(pt_px[1]), 4)]


# ---------------------------------------------------------------------------
# Scene Reset & Collection Management
# ---------------------------------------------------------------------------

def ensure_collection(name: str, scene: bpy.types.Scene | None = None, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    """Return existing collection by name or create and link it."""
    sc = scene or bpy.context.scene
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    target_parent = parent or sc.collection
    if col.name not in target_parent.children:
        target_parent.children.link(col)
    return col


def link_object_to_collection(obj: bpy.types.Object, col: bpy.types.Collection, exclusive: bool = True) -> None:
    """Link an object to a collection, optionally unlinking from all others."""
    if exclusive:
        for existing in list(obj.users_collection):
            existing.objects.unlink(obj)
    if obj.name not in col.objects:
        col.objects.link(obj)


def reset_scene(
    scene_name: str | None = None,
    factory_empty: bool = False,
    create_standard_collections: bool = True,
) -> bpy.types.Scene:
    """
    Cleanly reset the Blender scene for isolated asset building/QA.
    Removes all scene objects and purges unused datablocks, sets metric scale (1 unit = 1 m),
    and optionally creates ASHEN REALMS standard collections.
    """
    if factory_empty:
        bpy.ops.wm.read_factory_settings(use_empty=True)

    sc = bpy.context.scene
    if scene_name:
        sc.name = scene_name

    # Unlink and remove all objects in current scene
    for obj in list(sc.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    # Remove child collections in current scene
    for col in list(sc.collection.children):
        sc.collection.children.unlink(col)
        if col.users == 0:
            bpy.data.collections.remove(col)

    # Purge orphaned meshes, materials, images, cameras, lights, etc.
    for _ in range(3):
        try:
            bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
        except Exception:
            break

    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0

    if create_standard_collections:
        for col_name in STANDARD_COLLECTIONS:
            ensure_collection(col_name, scene=sc)

    return sc


# ---------------------------------------------------------------------------
# Voxel Cuboid Mesh Builder (Integer-Grid, Outward Normals, Zero Z-Fighting)
# ---------------------------------------------------------------------------

def _pixel_uv_to_blender_uv(uv_rect: Sequence[float], tex_size: tuple[int, int]) -> tuple[float, float, float, float]:
    """
    Convert Minecraft-style top-left pixel UV rect [u0, v0, u1, v1]
    to Blender bottom-left normalized UV bounds (bu0, bv0, bu1, bv1).
    """
    tw, th = float(tex_size[0]), float(tex_size[1])
    u0, v0, u1, v1 = [float(x) for x in uv_rect]
    bu0 = u0 / tw
    bu1 = u1 / tw
    bv0 = 1.0 - (v1 / th)
    bv1 = 1.0 - (v0 / th)
    return (bu0, bv0, bu1, bv1)


def _add_cuboid_to_bmesh(
    bm: bmesh.types.BMesh,
    from_px: Sequence[float],
    to_px: Sequence[float],
    origin_px: Sequence[float] = (0.0, 0.0, 0.0),
    grid_step_px: float | None = 1.0,
    z_fight_inset_m: float = 0.0,
    uv_layer: bmesh.types.BMLayerItem | None = None,
    uv_rect: Sequence[float] = (0, 0, 16, 16),
    faces_uv: dict[str, Sequence[float]] | None = None,
    tex_size: tuple[int, int] = (16, 16),
    rotation_deg: tuple[float, float, float] | None = None,
    pivot_px: Sequence[float] | None = None,
    box_uv: bool = False,
) -> list[bmesh.types.BMFace]:
    """
    Append an axis-aligned (or optionally rotated) cuboid to an existing BMesh.
    All coordinates are in Blender Z-up pixel units (1 px = 0.0625 m).
    Ensures outward normals and optional epsilon inset to prevent coplanar z-fighting.
    """
    fx, fy, fz = [float(v) for v in from_px]
    tx, ty, tz = [float(v) for v in to_px]
    if grid_step_px is not None:
        fx, fy, fz = snap_to_grid(fx, grid_step_px), snap_to_grid(fy, grid_step_px), snap_to_grid(fz, grid_step_px)
        tx, ty, tz = snap_to_grid(tx, grid_step_px), snap_to_grid(ty, grid_step_px), snap_to_grid(tz, grid_step_px)

    dx_px = max(fx, tx) - min(fx, tx)
    dy_px = max(fy, ty) - min(fy, ty)
    dz_px = max(fz, tz) - min(fz, tz)

    x0, x1 = min(fx, tx) * PX, max(fx, tx) * PX
    y0, y1 = min(fy, ty) * PX, max(fy, ty) * PX
    z0, z1 = min(fz, tz) * PX, max(fz, tz) * PX

    if z_fight_inset_m > 0.0:
        x0 += z_fight_inset_m
        x1 -= z_fight_inset_m
        y0 += z_fight_inset_m
        y1 -= z_fight_inset_m
        z0 += z_fight_inset_m
        z1 -= z_fight_inset_m

    ox, oy, oz = [float(v) * PX for v in origin_px]
    x0, x1 = x0 - ox, x1 - ox
    y0, y1 = y0 - oy, y1 - oy
    z0, z1 = z0 - oz, z1 - oz

    # 8 corners in Blender Z-up
    corners = [
        (x0, y0, z0),  # 0: -X -Y -Z
        (x1, y0, z0),  # 1: +X -Y -Z
        (x1, y1, z0),  # 2: +X +Y -Z
        (x0, y1, z0),  # 3: -X +Y -Z
        (x0, y0, z1),  # 4: -X -Y +Z
        (x1, y0, z1),  # 5: +X -Y +Z
        (x1, y1, z1),  # 6: +X +Y +Z
        (x0, y1, z1),  # 7: -X +Y +Z
    ]
    verts = [bm.verts.new(c) for c in corners]

    if rotation_deg is not None and any(abs(a) > 1e-6 for a in rotation_deg):
        piv = Vector(pivot_px if pivot_px is not None else origin_px) * PX - Vector((ox, oy, oz))
        rot_mat = Euler([math.radians(a) for a in rotation_deg], "XYZ").to_matrix().to_4x4()
        for v in verts:
            v.co = piv + (rot_mat @ (v.co - piv))

    # Outward-wound quad definitions mapped to Minecraft face names
    face_defs = [
        ("north", (verts[0], verts[1], verts[5], verts[4])),  # -Y
        ("south", (verts[2], verts[3], verts[7], verts[6])),  # +Y
        ("west",  (verts[3], verts[0], verts[4], verts[7])),  # -X
        ("east",  (verts[1], verts[2], verts[6], verts[5])),  # +X
        ("down",  (verts[3], verts[2], verts[1], verts[0])),  # -Z
        ("up",    (verts[4], verts[5], verts[6], verts[7])),  # +Z
    ]

    face_uv_dims = {
        "north": (dx_px, dz_px),
        "south": (dx_px, dz_px),
        "west": (dy_px, dz_px),
        "east": (dy_px, dz_px),
        "down": (dx_px, dy_px),
        "up": (dx_px, dy_px),
    }

    created_faces: list[bmesh.types.BMFace] = []
    for fname, fverts in face_defs:
        face = bm.faces.new(fverts)
        face.smooth = False
        if uv_layer is not None:
            rect = faces_uv.get(fname, uv_rect) if faces_uv else uv_rect
            if box_uv:
                u0, v0, u1, v1 = [float(x) for x in rect]
                fw_px, fh_px = face_uv_dims[fname]
                sw = min(u1 - u0, max(0.5, fw_px))
                sh = min(v1 - v0, max(0.5, fh_px))
                rect = (u0, v0, u0 + sw, v0 + sh)
            bu0, bv0, bu1, bv1 = _pixel_uv_to_blender_uv(rect, tex_size)
            quad_uvs = [(bu0, bv0), (bu1, bv0), (bu1, bv1), (bu0, bv1)]
            for idx, loop in enumerate(face.loops):
                loop[uv_layer].uv = quad_uvs[idx]
        created_faces.append(face)

    return created_faces


def build_voxel_cuboid(
    name: str,
    from_px: Sequence[float],
    to_px: Sequence[float],
    origin_px: Sequence[float] = (0.0, 0.0, 0.0),
    material: bpy.types.Material | None = None,
    collection: str | bpy.types.Collection = "Voxel_Base",
    grid_step_px: float | None = 1.0,
    z_fight_inset_m: float = 0.0,
    uv_rect: Sequence[float] = (0, 0, 16, 16),
    faces_uv: dict[str, Sequence[float]] | None = None,
    tex_size: tuple[int, int] = (16, 16),
    rotation_deg: tuple[float, float, float] | None = None,
    pivot_px: Sequence[float] | None = None,
    scene: bpy.types.Scene | None = None,
    box_uv: bool = False,
) -> bpy.types.Object:
    """
    Create a single integer-grid voxel cuboid mesh object with:
      - Applied transforms (rotation = (0,0,0), scale = (1,1,1))
      - Recalculated outward normals and flat shading
      - Optional z-fighting epsilon inset
      - Clean pixel-aligned UVMap
    """
    sc = scene or bpy.context.scene
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    _add_cuboid_to_bmesh(
        bm=bm,
        from_px=from_px,
        to_px=to_px,
        origin_px=origin_px,
        grid_step_px=grid_step_px,
        z_fight_inset_m=z_fight_inset_m,
        uv_layer=uv_layer,
        uv_rect=uv_rect,
        faces_uv=faces_uv,
        tex_size=tex_size,
        rotation_deg=rotation_deg,
        pivot_px=pivot_px,
        box_uv=box_uv,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    for poly in mesh.polygons:
        poly.use_smooth = False

    obj = bpy.data.objects.new(name, mesh)
    obj.location = (float(origin_px[0]) * PX, float(origin_px[1]) * PX, float(origin_px[2]) * PX)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)

    if material is not None:
        obj.data.materials.append(material)

    col = ensure_collection(collection, scene=sc) if isinstance(collection, str) else collection
    link_object_to_collection(obj, col, exclusive=True)
    return obj


def build_voxel_batch(
    name: str,
    cuboids: Iterable[dict[str, Any]],
    origin_px: Sequence[float] = (0.0, 0.0, 0.0),
    material: bpy.types.Material | None = None,
    collection: str | bpy.types.Collection = "Voxel_Base",
    grid_step_px: float | None = 1.0,
    z_fight_inset_m: float = 0.0005,
    tex_size: tuple[int, int] = (16, 16),
    scene: bpy.types.Scene | None = None,
    box_uv: bool = False,
) -> bpy.types.Object:
    """
    Batch multiple voxel cuboids into a single mesh object for optimal performance.
    Applies a small deterministic epsilon inset by default (0.0005 m) per cuboid when
    adjacent/overlapping cuboids are batched, preventing coplanar z-fighting.
    """
    sc = scene or bpy.context.scene
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    for spec in cuboids:
        # Deterministic micro-inset so overlapping trim/base cuboids never z-fight
        eps = float(spec.get("z_fight_inset_m", z_fight_inset_m))
        _add_cuboid_to_bmesh(
            bm=bm,
            from_px=spec["from_px"],
            to_px=spec["to_px"],
            origin_px=origin_px,
            grid_step_px=spec.get("grid_step_px", grid_step_px),
            z_fight_inset_m=eps,
            uv_layer=uv_layer,
            uv_rect=spec.get("uv_rect", (0, 0, tex_size[0], tex_size[1])),
            faces_uv=spec.get("faces_uv"),
            tex_size=tex_size,
            rotation_deg=spec.get("rotation_deg"),
            pivot_px=spec.get("pivot_px"),
            box_uv=bool(spec.get("box_uv", box_uv)),
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    for poly in mesh.polygons:
        poly.use_smooth = False

    obj = bpy.data.objects.new(name, mesh)
    obj.location = (float(origin_px[0]) * PX, float(origin_px[1]) * PX, float(origin_px[2]) * PX)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)

    if material is not None:
        obj.data.materials.append(material)

    col = ensure_collection(collection, scene=sc) if isinstance(collection, str) else collection
    link_object_to_collection(obj, col, exclusive=True)
    return obj


# ---------------------------------------------------------------------------
# Closest Pixel-Art PNG Atlas Material Setup
# ---------------------------------------------------------------------------

def create_solid_pixel_png(
    out_path: str,
    width: int,
    height: int,
    pixel_fn: Callable[[int, int, int, int], Sequence[float]],
    image_name: str | None = None,
) -> bpy.types.Image:
    """Create and save a crisp RGBA PNG pixel texture via Blender's image API."""
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    name = image_name or os.path.splitext(os.path.basename(out_path))[0]
    if name in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[name])
    img = bpy.data.images.new(name, width=width, height=height, alpha=True)
    img.colorspace_settings.name = "sRGB"

    pixels: list[float] = []
    for y in range(height):
        for x in range(width):
            pixels.extend(pixel_fn(x, y, width, height))

    img.pixels.foreach_set(pixels)
    img.filepath_raw = os.path.abspath(out_path)
    img.file_format = "PNG"
    img.save()
    return img


def load_pixel_image(image_path: str, colorspace: str = "sRGB") -> bpy.types.Image:
    """Load a PNG atlas image and enforce sRGB/Non-Color colorspace."""
    abs_path = os.path.abspath(image_path)
    if not os.path.isfile(abs_path):
        raise FileNotFoundError(f"Pixel atlas image not found: {abs_path}")
    img = bpy.data.images.load(abs_path, check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def create_pixel_atlas_material(
    name: str,
    image_path: str | None = None,
    image: bpy.types.Image | None = None,
    colorspace: str = "sRGB",
    roughness: float = 0.85,
    metallic: float = 0.0,
    use_alpha: bool = True,
    emission_image_path: str | None = None,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    """
    Create a Blender 5.3 Principled BSDF material wired to a pixel-art PNG atlas
    with Nearest-Neighbor ('Closest') filtering and sRGB color management.
    """
    if image is None:
        if not image_path:
            raise ValueError("Provide either image_path or image.")
        image = load_pixel_image(image_path, colorspace=colorspace)
    else:
        image.colorspace_settings.name = colorspace

    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])

    mat = bpy.data.materials.new(name)
    # Blender 5.x materials already have a node tree; lookup by node.type (locale-safe)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = float(roughness)
    bsdf.inputs["Metallic"].default_value = float(metallic)

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Closest"
    tex.extension = "CLIP"
    tex.location = (-320, 220)

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if use_alpha:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])

    if emission_image_path and emission_strength > 0.0:
        em_img = load_pixel_image(emission_image_path, colorspace="sRGB")
        em_tex = nt.nodes.new("ShaderNodeTexImage")
        em_tex.image = em_img
        em_tex.interpolation = "Closest"
        em_tex.extension = "CLIP"
        em_tex.location = (-320, -100)
        if "Emission Color" in bsdf.inputs:
            nt.links.new(em_tex.outputs["Color"], bsdf.inputs["Emission Color"])
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = float(emission_strength)

    return mat


# ---------------------------------------------------------------------------
# Standardized Studio Lighting (#1E2026 Slate Backdrop, Warm Key + Cool Rim)
# ---------------------------------------------------------------------------

def setup_studio_lighting(
    scene: bpy.types.Scene | None = None,
    backdrop_hex: str = "#1E2026",
    backdrop_strength: float = 1.0,
    key_energy: float = 3.2,
    rim_energy: float = 2.4,
    fill_energy: float = 0.9,
) -> dict[str, bpy.types.Object]:
    """
    Configure standardized ASHEN REALMS inspection lighting:
      - Neutral slate studio backdrop (#1E2026)
      - Warm key light (front-right-top)
      - Cool rim light (back-left-top)
      - Soft neutral fill light (front-left)
    """
    sc = scene or bpy.context.scene
    studio_col = ensure_collection("Preview_Studio", scene=sc)

    # World slate backdrop
    world = sc.world or bpy.data.worlds.new("ASHEN_Studio_World")
    sc.world = world
    if world.node_tree is None:
        world.use_nodes = True
    bg_node = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg_node is None:
        bg_node = world.node_tree.nodes.new("ShaderNodeBackground")
    r, g, b = hex_to_linear_rgb(backdrop_hex)
    bg_node.inputs["Color"].default_value = (r, g, b, 1.0)
    bg_node.inputs["Strength"].default_value = float(backdrop_strength)

    # Remove previous studio lights
    for obj in list(studio_col.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)

    def _add_sun(light_name: str, energy: float, color: tuple[float, float, float], rot_deg: tuple[float, float, float]) -> bpy.types.Object:
        ldata = bpy.data.lights.new(name=f"{light_name}_Data", type="SUN")
        ldata.energy = float(energy)
        ldata.color = color
        ldata.angle = math.radians(12.0)
        lobj = bpy.data.objects.new(light_name, ldata)
        lobj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
        link_object_to_collection(lobj, studio_col, exclusive=True)
        return lobj

    lights = {
        "Key_Warm": _add_sun("Studio_Key_Warm", key_energy, (1.0, 0.92, 0.80), (50.0, 12.0, -35.0)),
        "Rim_Cool": _add_sun("Studio_Rim_Cool", rim_energy, (0.68, 0.84, 1.0), (55.0, -10.0, 145.0)),
        "Fill_Soft": _add_sun("Studio_Fill_Soft", fill_energy, (0.88, 0.92, 0.98), (65.0, 0.0, 35.0)),
    }

    # Color management safe setup for Blender 5.3
    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
    except TypeError:
        pass
    sc.view_settings.exposure = 0.0

    return lights


# ---------------------------------------------------------------------------
# Standardized Cameras & Rendering
# ---------------------------------------------------------------------------

def compute_bounds(objects: Iterable[bpy.types.Object] | None = None, scene: bpy.types.Scene | None = None) -> tuple[Vector, Vector, Vector]:
    """Compute world-space (min_v, max_v, dimensions) for mesh objects."""
    sc = scene or bpy.context.scene
    if objects is None:
        objs = [o for o in sc.objects if o.type == "MESH"]
    else:
        objs = [o for o in objects if o.type == "MESH"]

    if not objs:
        return Vector((-0.5, -0.5, 0.0)), Vector((0.5, 0.5, 1.0)), Vector((1.0, 1.0, 1.0))

    depsgraph = bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()

    xs, ys, zs = [], [], []
    for obj in objs:
        mat = obj.matrix_world
        for corner in obj.bound_box:
            wc = mat @ Vector(corner)
            xs.append(wc.x)
            ys.append(wc.y)
            zs.append(wc.z)

    min_v = Vector((min(xs), min(ys), min(zs)))
    max_v = Vector((max(xs), max(ys), max(zs)))
    dims = max_v - min_v
    return min_v, max_v, dims


def _point_camera_at(cam_obj: bpy.types.Object, target: Vector) -> None:
    direction = target - cam_obj.location
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = rot_quat.to_euler()


def setup_cameras(
    target_objects: Iterable[bpy.types.Object] | None = None,
    scene: bpy.types.Scene | None = None,
    ortho_padding: float = 1.4,
    persp_lens_mm: float = 50.0,
) -> dict[str, bpy.types.Object]:
    """
    Create or update all 8 standardized ASHEN REALMS QA/preview cameras:
      - front, back, left, right, top (orthographic)
      - three_quarter, transparent, icon (perspective / tight framing)
    """
    sc = scene or bpy.context.scene
    studio_col = ensure_collection("Preview_Studio", scene=sc)

    min_v, max_v, dims = compute_bounds(target_objects, scene=sc)
    center = (min_v + max_v) * 0.5
    max_dim = max(dims.x, dims.y, dims.z, PX * 4.0)
    ortho_scale = max_dim * float(ortho_padding)
    dist = max_dim * 3.0

    # Remove previous studio cameras
    for obj in list(studio_col.objects):
        if obj.type == "CAMERA" and obj.name.startswith("Cam_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    specs = {
        "front":         {"type": "ORTHO", "pos": center + Vector((0.0, -dist, 0.0)), "ortho_scale": ortho_scale},
        "back":          {"type": "ORTHO", "pos": center + Vector((0.0, +dist, 0.0)), "ortho_scale": ortho_scale},
        "left":          {"type": "ORTHO", "pos": center + Vector((-dist, 0.0, 0.0)), "ortho_scale": ortho_scale},
        "right":         {"type": "ORTHO", "pos": center + Vector((+dist, 0.0, 0.0)), "ortho_scale": ortho_scale},
        "top":           {"type": "ORTHO", "pos": center + Vector((0.0, 0.0, +dist)), "ortho_scale": ortho_scale},
        "three_quarter": {"type": "PERSP", "pos": center + Vector((1.0, -1.0, 0.72)).normalized() * (max_dim * 2.35), "lens": persp_lens_mm},
        "transparent":   {"type": "PERSP", "pos": center + Vector((1.0, -1.0, 0.72)).normalized() * (max_dim * 2.35), "lens": persp_lens_mm},
        "icon":          {"type": "ORTHO", "pos": center + Vector((1.0, -1.0, 0.85)).normalized() * dist, "ortho_scale": max_dim * 1.55},
    }

    cameras: dict[str, bpy.types.Object] = {}
    for cam_key, cfg in specs.items():
        cdata = bpy.data.cameras.new(f"Cam_{cam_key}_Data")
        cdata.type = cfg["type"]
        if cfg["type"] == "ORTHO":
            cdata.ortho_scale = cfg["ortho_scale"]
        else:
            cdata.lens = cfg["lens"]
        cdata.clip_start = 0.01
        cdata.clip_end = 1000.0

        cobj = bpy.data.objects.new(f"Cam_{cam_key}", cdata)
        cobj.location = cfg["pos"]
        _point_camera_at(cobj, center)
        link_object_to_collection(cobj, studio_col, exclusive=True)
        cameras[cam_key] = cobj

    sc.camera = cameras["three_quarter"]
    return cameras


def render_camera_view(
    cam_name: str,
    out_path: str,
    width: int = 512,
    height: int = 512,
    transparent: bool | None = None,
    engine: str = "BLENDER_EEVEE",
    samples: int = 16,
    scene: bpy.types.Scene | None = None,
) -> str:
    """Render a named standardized camera ('front', 'icon', etc.) to PNG."""
    sc = scene or bpy.context.scene
    obj_name = cam_name if cam_name.startswith("Cam_") else f"Cam_{cam_name}"
    cam_obj = bpy.data.objects.get(obj_name)
    if cam_obj is None or cam_obj.type != "CAMERA":
        raise KeyError(f"Camera {obj_name!r} not found. Run setup_cameras() first.")

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    prev_cam = sc.camera
    prev_trans = sc.render.film_transparent

    sc.camera = cam_obj
    try:
        sc.render.engine = engine
    except TypeError:
        sc.render.engine = "BLENDER_WORKBENCH"

    if engine == "BLENDER_EEVEE" and hasattr(sc, "eevee") and hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = int(samples)

    sc.render.resolution_x = int(width)
    sc.render.resolution_y = int(height)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"

    auto_trans = cam_name in ("transparent", "icon")
    sc.render.film_transparent = auto_trans if transparent is None else bool(transparent)
    sc.render.filepath = os.path.abspath(out_path)

    bpy.ops.render.render(write_still=True)

    sc.camera = prev_cam
    sc.render.film_transparent = prev_trans
    return os.path.abspath(out_path)


# ---------------------------------------------------------------------------
# UV Layout Preview Export (Headless-Safe Rasterizer)
# ---------------------------------------------------------------------------

def _draw_line_rgba(buf: list[float], w: int, h: int, x0: int, y0: int, x1: int, y1: int, color: tuple[float, float, float, float]) -> None:
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        if 0 <= x0 < w and 0 <= y0 < h:
            idx = (y0 * w + x0) * 4
            buf[idx] = color[0]
            buf[idx + 1] = color[1]
            buf[idx + 2] = color[2]
            buf[idx + 3] = color[3]
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def export_uv_layout(
    objects: bpy.types.Object | Iterable[bpy.types.Object],
    out_png_path: str,
    size: tuple[int, int] = (512, 512),
    bg_color: tuple[float, float, float, float] = (0.118, 0.125, 0.149, 1.0),
    grid_color: tuple[float, float, float, float] = (0.22, 0.24, 0.29, 1.0),
    edge_color: tuple[float, float, float, float] = (0.83, 0.69, 0.22, 1.0),
) -> str:
    """
    Export a crisp UV layout preview PNG directly using Blender's image buffer.
    Works 100% reliably in headless/factory-startup mode without io_mesh_uv_layout.
    """
    objs = [objects] if isinstance(objects, bpy.types.Object) else list(objects)
    w, h = int(size[0]), int(size[1])
    buf = list(bg_color) * (w * h)

    # Subtle 16x16 pixel-grid lines
    for i in range(1, 16):
        gx = int(round((i / 16.0) * (w - 1)))
        gy = int(round((i / 16.0) * (h - 1)))
        _draw_line_rgba(buf, w, h, gx, 0, gx, h - 1, grid_color)
        _draw_line_rgba(buf, w, h, 0, gy, w - 1, gy, grid_color)

    for obj in objs:
        if obj.type != "MESH" or not obj.data.uv_layers:
            continue
        uv_data = obj.data.uv_layers.active.data
        for poly in obj.data.polygons:
            loops = list(poly.loop_indices)
            n = len(loops)
            for i in range(n):
                u0, v0 = uv_data[loops[i]].uv
                u1, v1 = uv_data[loops[(i + 1) % n]].uv
                px0 = max(0, min(w - 1, int(round(u0 * (w - 1)))))
                py0 = max(0, min(h - 1, int(round(v0 * (h - 1)))))
                px1 = max(0, min(w - 1, int(round(u1 * (w - 1)))))
                py1 = max(0, min(h - 1, int(round(v1 * (h - 1)))))
                _draw_line_rgba(buf, w, h, px0, py0, px1, py1, edge_color)

    os.makedirs(os.path.dirname(os.path.abspath(out_png_path)), exist_ok=True)
    tmp_name = "__ashen_uv_preview__"
    if tmp_name in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[tmp_name])
    img = bpy.data.images.new(tmp_name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    img.filepath_raw = os.path.abspath(out_png_path)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return os.path.abspath(out_png_path)


# ---------------------------------------------------------------------------
# Geometry Stats JSON Export
# ---------------------------------------------------------------------------

def collect_geometry_stats(
    objects: Iterable[bpy.types.Object] | None = None,
    scene: bpy.types.Scene | None = None,
) -> dict[str, Any]:
    """Collect measured geometry, transform, normal, and texture stats for QA."""
    sc = scene or bpy.context.scene
    objs = [o for o in (objects or sc.objects) if o.type == "MESH"]

    total_tris = 0
    total_verts = 0
    total_faces = 0
    per_object = []
    seen_mats = {}
    seen_imgs = {}

    for obj in objs:
        mesh = obj.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        tri_count = sum(max(1, len(f.verts) - 2) for f in bm.faces)
        ngon_count = sum(1 for f in bm.faces if len(f.verts) > 4)
        non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
        zero_area = sum(1 for f in bm.faces if f.calc_area() <= 1e-8)
        bm.free()

        rot = [round(math.degrees(a), 4) for a in obj.rotation_euler]
        scl = [round(s, 4) for s in obj.scale]
        transforms_applied = all(abs(a) < 1e-4 for a in rot) and all(abs(s - 1.0) < 1e-4 for s in scl)

        total_tris += tri_count
        total_verts += len(mesh.vertices)
        total_faces += len(mesh.polygons)

        for mat in mesh.materials:
            if mat and mat.name not in seen_mats:
                seen_mats[mat.name] = mat
                if mat.node_tree:
                    for node in mat.node_tree.nodes:
                        if node.type == "TEX_IMAGE" and node.image:
                            im = node.image
                            seen_imgs[im.name] = {
                                "name": im.name,
                                "resolution": [int(im.size[0]), int(im.size[1])],
                                "colorspace": im.colorspace_settings.name,
                                "interpolation": node.interpolation,
                                "filepath": im.filepath,
                            }

        per_object.append({
            "name": obj.name,
            "vertices": len(mesh.vertices),
            "faces": len(mesh.polygons),
            "triangles": tri_count,
            "ngons": ngon_count,
            "non_manifold_edges": non_manifold,
            "zero_area_faces": zero_area,
            "transforms_applied": transforms_applied,
            "dimensions_m": [round(float(d), 5) for d in obj.dimensions],
        })

    min_v, max_v, dims = compute_bounds(objs, scene=sc)
    return {
        "blender_version": bpy.app.version_string,
        "object_count": len(objs),
        "total_vertices": total_verts,
        "total_faces": total_faces,
        "total_triangles": total_tris,
        "material_count": len(seen_mats),
        "textures": list(seen_imgs.values()),
        "bounding_box_m": {
            "min": [round(float(v), 5) for v in min_v],
            "max": [round(float(v), 5) for v in max_v],
            "dimensions": [round(float(v), 5) for v in dims],
        },
        "bounding_box_px": [round(float(d / PX), 3) for d in dims],
        "objects": per_object,
    }


def export_geometry_stats_json(
    out_json_path: str,
    objects: Iterable[bpy.types.Object] | None = None,
    scene: bpy.types.Scene | None = None,
) -> dict[str, Any]:
    """Export geometry & texture QA stats to a JSON file."""
    stats = collect_geometry_stats(objects=objects, scene=scene)
    os.makedirs(os.path.dirname(os.path.abspath(out_json_path)), exist_ok=True)
    with open(out_json_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    return stats


# ---------------------------------------------------------------------------
# Minecraft Java 1.21.4 3D Item JSON Exporter
# ---------------------------------------------------------------------------

def _validate_mc_rotation(rot_spec: dict[str, Any] | None) -> dict[str, Any] | None:
    if rot_spec is None:
        return None
    angle = float(rot_spec.get("angle", 0.0))
    if angle not in VALID_MC_ROTATIONS:
        raise ValueError(
            f"Invalid Minecraft item rotation angle {angle}; must be one of {VALID_MC_ROTATIONS}."
        )
    axis = rot_spec.get("axis", "y")
    if axis not in ("x", "y", "z"):
        raise ValueError(f"Invalid rotation axis {axis!r}; must be 'x', 'y', or 'z'.")
    origin = [round(float(v), 4) for v in rot_spec.get("origin", [8.0, 8.0, 8.0])]
    out = {"origin": origin, "axis": axis, "angle": angle}
    if "rescale" in rot_spec:
        out["rescale"] = bool(rot_spec["rescale"])
    return out


def export_mc_item_json(
    out_model_json_path: str,
    cuboids: Iterable[dict[str, Any]],
    texture_ref: str,
    particle_ref: str | None = None,
    credit: str = "ASHEN REALMS",
    display_transforms: dict[str, dict[str, list[float]]] | None = None,
    item_def_json_path: str | None = None,
    item_model_ref: str | None = None,
) -> dict[str, Any]:
    """
    Export a Minecraft Java 1.21.4 3D Item Model JSON (and optional 1.21.4 items/<id>.json).

    Each cuboid dict expects:
      - name: str
      - from_px: [x, y, z] in Blender Z-up pixel units
      - to_px: [x, y, z] in Blender Z-up pixel units
      - uv_rect (optional): [u0, v0, u1, v1] in 16x16 MC UV units (top-left origin)
      - faces_uv (optional): dict of face -> [u0, v0, u1, v1]
      - rotation (optional): {"origin": [x,y,z] (MC Y-up), "axis": "x|y|z", "angle": -45|-22.5|0|22.5|45}
    """
    elements = []
    for c in cuboids:
        f_mc = blender_to_mc_coords(c["from_px"])
        t_mc = blender_to_mc_coords(c["to_px"])
        mc_from = [min(f_mc[i], t_mc[i]) for i in range(3)]
        mc_to = [max(f_mc[i], t_mc[i]) for i in range(3)]

        default_uv = [float(v) for v in c.get("uv_rect", [0, 0, 16, 16])]
        faces_uv = c.get("faces_uv") or {}
        faces = {}
        for fname in MC_FACE_NAMES:
            uv = [float(v) for v in faces_uv.get(fname, default_uv)]
            faces[fname] = {"uv": uv, "texture": "#0"}

        elem: dict[str, Any] = {
            "name": c.get("name", "cuboid"),
            "from": mc_from,
            "to": mc_to,
            "faces": faces,
        }
        rot = _validate_mc_rotation(c.get("rotation"))
        if rot is not None:
            elem["rotation"] = rot
        elements.append(elem)

    display = {}
    merged_display = dict(DEFAULT_DISPLAY_TRANSFORMS)
    if display_transforms:
        merged_display.update(display_transforms)
    for key, val in merged_display.items():
        display[key] = {
            "rotation": [float(x) for x in val["rotation"]],
            "translation": [float(x) for x in val["translation"]],
            "scale": [float(x) for x in val["scale"]],
        }

    model_doc = {
        "credit": credit,
        "textures": {
            "0": texture_ref,
            "particle": particle_ref or texture_ref,
        },
        "elements": elements,
        "display": display,
    }

    os.makedirs(os.path.dirname(os.path.abspath(out_model_json_path)), exist_ok=True)
    with open(out_model_json_path, "w", encoding="utf-8") as f:
        json.dump(model_doc, f, indent=2)

    if item_def_json_path and item_model_ref:
        os.makedirs(os.path.dirname(os.path.abspath(item_def_json_path)), exist_ok=True)
        item_def = {
            "model": {
                "type": "minecraft:model",
                "model": item_model_ref,
            }
        }
        with open(item_def_json_path, "w", encoding="utf-8") as f:
            json.dump(item_def, f, indent=2)

    return model_doc
