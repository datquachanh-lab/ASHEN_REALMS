"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R3 Vanilla Biped Worn Preview Renderer
================================================================================
Applies the actual MC 1.21.4 64x32 humanoid/ & humanoid_leggings/ PNG textures
to a 1:1 Minecraft Vanilla Biped mannequin (Inner Layer +0.5px, Outer Layer +1.0px,
Hat Layer +1.5px) in Blender 5.3.0 with Closest filtering and Alpha transparency.

Outputs:
  - asset_workspace/m3_ux/r3/renders/worn_armor/human_vanguard_t1_vanilla_worn_preview.png
  - asset_workspace/m3_ux/r3/renders/worn_armor/human_vanguard_t7_vanilla_worn_preview.png
"""

from __future__ import annotations

import json
import math
import os
import sys
import traceback

import bmesh
import bpy
from mathutils import Euler, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R3_DIR = os.path.dirname(SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R3_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import ashen_r3_kit as r3

PX = r3.PX
R3_ASHEN = os.path.join(M3_UX_DIR, "prototype_pack_r3", "assets", "ashen")


def _make_uv_box(
    bm: bmesh.types.BMesh,
    uv_layer: bmesh.types.BMLayerItem,
    center_px: tuple[float, float, float],
    size_px: tuple[float, float, float],
    inflate_px: float,
    tex_origin_uv: tuple[int, int],
    tex_size: tuple[int, int] = (64, 32),
    mirror_x: bool = False,
) -> None:
    """
    Create a Minecraft UV-mapped box in Blender space:
      - X: right (+), left (-)
      - Y: back (+), front (-)   [facing -Y camera]
      - Z: up (+), down (-)
    MC box UV layout at (u, v) for box (w, h, d):
      top:    (u + d,         v,     u + d + w,     v + d)
      bottom: (u + d + w,     v,     u + d + 2*w,   v + d)
      right:  (u,             v + d, u + d,         v + d + h)
      front:  (u + d,         v + d, u + d + w,     v + d + h)
      left:   (u + d + w,     v + d, u + 2*d + w,   v + d + h)
      back:   (u + 2*d + w,   v + d, u + 2*d + 2*w, v + d + h)
    """
    w, h, d = size_px
    cx, cy, cz = [c * PX for c in center_px]
    hx = (w * 0.5 + inflate_px) * PX
    hy = (d * 0.5 + inflate_px) * PX
    hz = (h * 0.5 + inflate_px) * PX

    corners = [
        (cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
        (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
        (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
        (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz),
    ]
    verts = [bm.verts.new(p) for p in corners]

    u, v = tex_origin_uv
    faces_spec = [
        ("front",  (verts[0], verts[1], verts[5], verts[4]), (u + d,         v + d, u + d + w,     v + d + h)),
        ("back",   (verts[2], verts[3], verts[7], verts[6]), (u + 2*d + w,   v + d, u + 2*d + 2*w, v + d + h)),
        ("right",  (verts[3], verts[0], verts[4], verts[7]), (u,             v + d, u + d,         v + d + h)),
        ("left",   (verts[1], verts[2], verts[6], verts[5]), (u + d + w,     v + d, u + 2*d + w,   v + d + h)),
        ("top",    (verts[4], verts[5], verts[6], verts[7]), (u + d,         v,     u + d + w,     v + d)),
        ("bottom", (verts[3], verts[2], verts[1], verts[0]), (u + d + w,     v,     u + d + 2*w,   v + d)),
    ]

    tw, th = float(tex_size[0]), float(tex_size[1])
    for fname, fverts, (u0, v0, u1, v1) in faces_spec:
        face = bm.faces.new(fverts)
        face.smooth = False
        bu0, bu1 = u0 / tw, u1 / tw
        bv0, bv1 = 1.0 - (v1 / th), 1.0 - (v0 / th)
        if mirror_x:
            bu0, bu1 = bu1, bu0
        quad_uvs = [(bu0, bv0), (bu1, bv0), (bu1, bv1), (bu0, bv1)]
        for i, loop in enumerate(face.loops):
            loop[uv_layer].uv = quad_uvs[i]


def create_mannequin_skin_image(out_path: str) -> bpy.types.Image:
    """Create a clean 64x64 Steve-like mannequin skin PNG so face cutout alpha=0 is unmistakable."""
    c = r3.PixelCanvas(64, 64, bg=r3.hex_to_rgba("#3B404D"))
    skin = r3.hex_to_rgba("#E0AE8A")
    skin_sh = r3.hex_to_rgba("#C8926E")
    hair = r3.hex_to_rgba("#3D2719")
    eye_w = r3.hex_to_rgba("#FFFFFF")
    eye_b = r3.hex_to_rgba("#2B59C3")
    mouth = r3.hex_to_rgba("#9E6248")
    shirt = r3.hex_to_rgba("#3A4759")
    pants = r3.hex_to_rgba("#293242")

    # Head (0,0)-(32,16)
    c.fill_rect(8, 0, 16, 8, hair)
    c.fill_rect(0, 8, 8, 16, hair)
    c.fill_rect(16, 8, 24, 16, hair)
    c.fill_rect(24, 8, 32, 16, hair)
    c.fill_rect(8, 8, 16, 16, skin)
    c.fill_rect(8, 8, 16, 10, hair)  # Forehead hair
    c.set_px(9, 12, eye_w); c.set_px(10, 12, eye_b)
    c.set_px(13, 12, eye_b); c.set_px(14, 12, eye_w)
    c.fill_rect(11, 13, 13, 14, skin_sh)
    c.fill_rect(11, 14, 13, 15, mouth)

    # Body/Arms/Legs base
    c.fill_rect(16, 16, 40, 32, shirt)
    c.fill_rect(40, 16, 56, 32, skin)
    c.fill_rect(40, 16, 56, 24, shirt)
    c.fill_rect(0, 16, 16, 32, pants)
    return c.save_png(out_path, image_name="Mannequin_Skin_64")


def make_alpha_material(name: str, image: bpy.types.Image, metallic: float = 0.25, roughness: float = 0.65) -> bpy.types.Material:
    image.colorspace_settings.name = "sRGB"
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Closest"
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    return mat


def build_biped_mesh(name: str, parts: list[dict], mat: bpy.types.Material, tex_size: tuple[int, int]) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for p in parts:
        _make_uv_box(
            bm, uv,
            center_px=p["center"],
            size_px=p["size"],
            inflate_px=p["inflate"],
            tex_origin_uv=p["uv"],
            tex_size=tex_size,
            mirror_x=p.get("mirror", False),
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = False
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    r3.link_object_to_collection(obj, r3.ensure_collection("Voxel_Base"), exclusive=True)
    return obj


def spawn_worn_biped(tier_id: str, x_offset: float, yaw_deg: float, skin_mat: bpy.types.Material, hum_mat: bpy.types.Material, leg_mat: bpy.types.Material) -> list[bpy.types.Object]:
    parent = bpy.data.objects.new(f"Biped_{tier_id}_{int(yaw_deg)}", None)
    parent.location = (x_offset, 0.0, 0.0)
    parent.rotation_euler = Euler((0.0, 0.0, math.radians(yaw_deg)), "XYZ")
    r3.link_object_to_collection(parent, r3.ensure_collection("Voxel_Base"), exclusive=True)

    skin_parts = [
        {"center": (0, 0, 28), "size": (8, 8, 8), "inflate": 0.0, "uv": (0, 0)},
        {"center": (0, 0, 18), "size": (8, 12, 4), "inflate": 0.0, "uv": (16, 16)},
        {"center": (-6, 0, 18), "size": (4, 12, 4), "inflate": 0.0, "uv": (40, 16)},
        {"center": (6, 0, 18), "size": (4, 12, 4), "inflate": 0.0, "uv": (40, 16), "mirror": True},
        {"center": (-2, 0, 6), "size": (4, 12, 4), "inflate": 0.0, "uv": (0, 16)},
        {"center": (2, 0, 6), "size": (4, 12, 4), "inflate": 0.0, "uv": (0, 16), "mirror": True},
    ]
    leg_parts = [
        {"center": (0, 0, 18), "size": (8, 12, 4), "inflate": 0.45, "uv": (16, 16)},
        {"center": (-2, 0, 6), "size": (4, 12, 4), "inflate": 0.45, "uv": (0, 16)},
        {"center": (2, 0, 6), "size": (4, 12, 4), "inflate": 0.45, "uv": (0, 16), "mirror": True},
    ]
    hum_parts = [
        {"center": (0, 0, 28), "size": (8, 8, 8), "inflate": 0.85, "uv": (0, 0)},
        {"center": (0, 0, 28), "size": (8, 8, 8), "inflate": 1.35, "uv": (32, 0)},   # Hat Layer!
        {"center": (0, 0, 18), "size": (8, 12, 4), "inflate": 0.90, "uv": (16, 16)},
        {"center": (-6, 0, 18), "size": (4, 12, 4), "inflate": 0.90, "uv": (40, 16)},
        {"center": (6, 0, 18), "size": (4, 12, 4), "inflate": 0.90, "uv": (40, 16), "mirror": True},
        {"center": (-2, 0, 6), "size": (4, 12, 4), "inflate": 0.95, "uv": (0, 16)},   # Boots!
        {"center": (2, 0, 6), "size": (4, 12, 4), "inflate": 0.95, "uv": (0, 16), "mirror": True},
    ]

    objs = [
        build_biped_mesh(f"{parent.name}_Skin", skin_parts, skin_mat, (64, 64)),
        build_biped_mesh(f"{parent.name}_Leggings", leg_parts, leg_mat, (64, 32)),
        build_biped_mesh(f"{parent.name}_Humanoid", hum_parts, hum_mat, (64, 32)),
    ]
    for o in objs:
        o.parent = parent
    return objs


def render_worn_preview(tier_id: str) -> str:
    is_t7 = tier_id.endswith("t7")
    r3.reset_scene(scene_name=f"ASHEN_R3_WORN_{tier_id}")
    r3.setup_studio_lighting()

    skin_path = os.path.join(R3_DIR, "renders", "worn_armor", "_mannequin_skin.png")
    skin_img = create_mannequin_skin_image(skin_path)
    hum_img = bpy.data.images.load(os.path.join(R3_ASHEN, "textures", "entity", "equipment", "humanoid", f"{tier_id}.png"), check_existing=True)
    leg_img = bpy.data.images.load(os.path.join(R3_ASHEN, "textures", "entity", "equipment", "humanoid_leggings", f"{tier_id}.png"), check_existing=True)

    skin_mat = make_alpha_material(f"Mat_Skin_{tier_id}", skin_img, metallic=0.0, roughness=0.85)
    hum_mat = make_alpha_material(f"Mat_Hum_{tier_id}", hum_img, metallic=0.35 if is_t7 else 0.22, roughness=0.58)
    leg_mat = make_alpha_material(f"Mat_Leg_{tier_id}", leg_img, metallic=0.28 if is_t7 else 0.18, roughness=0.65)

    all_objs = []
    all_objs.extend(spawn_worn_biped(tier_id, x_offset=-0.78, yaw_deg=24.0, skin_mat=skin_mat, hum_mat=hum_mat, leg_mat=leg_mat))
    all_objs.extend(spawn_worn_biped(tier_id, x_offset=0.78, yaw_deg=156.0, skin_mat=skin_mat, hum_mat=hum_mat, leg_mat=leg_mat))

    sc = bpy.context.scene
    studio_col = r3.ensure_collection("Preview_Studio", scene=sc)
    cdata = bpy.data.cameras.new("Cam_Worn_Data")
    cdata.type = "PERSP"
    cdata.lens = 48.0
    cobj = bpy.data.objects.new("Cam_Worn", cdata)
    cobj.location = Vector((0.0, -4.45, 1.15))
    cobj.rotation_euler = (Vector((0.0, 0.0, 1.02)) - cobj.location).to_track_quat("-Z", "Y").to_euler()
    r3.link_object_to_collection(cobj, studio_col, exclusive=True)
    sc.camera = cobj

    out_png = os.path.join(R3_DIR, "renders", "worn_armor", f"{tier_id}_vanilla_worn_preview.png")
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 1024
    sc.render.resolution_y = 640
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    return out_png


def main() -> None:
    outputs = []
    for tier_id in ("human_vanguard_t1", "human_vanguard_t7"):
        outputs.append(render_worn_preview(tier_id))
    log_path = os.path.join(R3_DIR, "renders", "worn_armor", "_worn_preview.log")
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump({"status": "OK", "outputs": outputs}, f, indent=2)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        err_path = os.path.join(R3_DIR, "renders", "worn_armor", "_worn_preview_ERROR.log")
        os.makedirs(os.path.dirname(err_path), exist_ok=True)
        with open(err_path, "w", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        sys.exit(1)
