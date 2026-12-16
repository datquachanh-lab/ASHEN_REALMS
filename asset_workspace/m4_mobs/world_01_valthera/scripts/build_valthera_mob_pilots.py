"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) 3D Mob Pilot Builder (V2 Angled-Voxel)
Upgrades all 3 pilot mobs from boxy axis-aligned blocks to dynamic, angled, tapered,
layered High-Fantasy Minecraft voxel silhouettes with full per-element rotation support
for Blockbench .bbmodel (4.10 / bedrock) & BetterModel 2.2.0:
  1. valthera_ashen_wolf         (Normal · Quadruped Beast — digitigrade legs, fanned mane, arched tail)
  2. valthera_oathbreaker_knight (Elite  · Humanoid Mob — sloped pauldrons, V-torso, tassets, kite shield, swept plume)
  3. valthera_wardstone_colossus (Mini Boss · Heavy Construct — 45° diamond core, jagged back monoliths, hunched frame)
"""
from __future__ import annotations

import base64
import json
import math
import os
import sys
import uuid
from pathlib import Path
from typing import Any

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

PX = 0.0625
TEX_W = 128
TEX_H = 128

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
REPO_ROOT = MOB_ROOT.parent.parent.parent
R5_SCRIPTS = REPO_ROOT / "asset_workspace" / "m3_ux" / "r5" / "scripts"
sys.path.insert(0, str(R5_SCRIPTS))

from export_r5_bbmodel import _extract_animations_from_armature, blender_to_mc_pos  # noqa: E402


def tile(tx: int, ty: int) -> tuple[int, int, int, int]:
    return (tx * 32, ty * 32, (tx + 1) * 32, (ty + 1) * 32)


def clear_scene() -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    if not sc.world:
        sc.world = bpy.data.worlds.new("StudioWorld")
    sc.world.use_nodes = True
    return sc


def make_atlas_material(name: str, tex_path: Path, roughness: float = 0.85, metallic: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metallic

    tex_node = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(tex_path), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    tex_node.image = img
    tex_node.interpolation = "Closest"
    nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def create_armature(sc: bpy.types.Scene, name_prefix: str, bones_def: list[tuple[str, str | None, tuple[float, float, float]]]) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new(f"{name_prefix}_Armature")
    arm_obj = bpy.data.objects.new(f"{name_prefix}_Rig", arm_data)
    sc.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb_map: dict[str, bpy.types.EditBone] = {}
    for bname, parent, head_px in bones_def:
        eb = arm_data.edit_bones.new(bname)
        hx, hy, hz = head_px[0] * PX, head_px[1] * PX, head_px[2] * PX
        eb.head = (hx, hy, hz)
        eb.tail = (hx, hy, hz + 2.0 * PX)
        eb.roll = 0.0
        eb.use_connect = False
        if parent and parent in eb_map:
            eb.parent = eb_map[parent]
        eb_map[bname] = eb

    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"
    return arm_obj


def add_angled_cuboid(
    sc: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    bone_name: str,
    part_name: str,
    from_px: tuple[float, float, float],
    to_px: tuple[float, float, float],
    mat: bpy.types.Material,
    default_uv: tuple[int, int, int, int],
    face_uvs: dict[str, tuple[int, int, int, int]] | None = None,
    rot_deg: tuple[float, float, float] = (0.0, 0.0, 0.0),
    origin_px: tuple[float, float, float] | None = None,
) -> bpy.types.Object:
    """
    Create a pixel-aligned cuboid optionally rotated around `origin_px` in Blender Z-up
    (rot_deg = (rx_pitch, ry_roll, rz_yaw) in degrees), while storing exact Blockbench 4.10
    unrotated from/to + origin + rotation metadata for clean .bbmodel export.
    """
    x0, y0, z0 = min(from_px[0], to_px[0]), min(from_px[1], to_px[1]), min(from_px[2], to_px[2])
    x1, y1, z1 = max(from_px[0], to_px[0]), max(from_px[1], to_px[1]), max(from_px[2], to_px[2])
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    cz = (z0 + z1) * 0.5
    ox, oy, oz = origin_px if origin_px is not None else (cx, cy, cz)

    sx = max(0.05, x1 - x0) * PX
    sy = max(0.05, y1 - y0) * PX
    sz = max(0.05, z1 - z0) * PX

    mesh = bpy.data.meshes.new(f"{part_name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)

    # First place unrotated vertices in world meters
    for v in bm.verts:
        v.co.x = v.co.x * sx + cx * PX
        v.co.y = v.co.y * sy + cy * PX
        v.co.z = v.co.z * sz + cz * PX

    # Assign UVs while faces are still axis-aligned so face mapping is 100% exact
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    uv_layer = mesh.uv_layers.new(name="UVMap")
    fuv = face_uvs or {}
    faces_bb: dict[str, dict[str, Any]] = {}
    for poly in mesh.polygons:
        n = poly.normal
        if abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z):
            fname = "east" if n.x > 0 else "west"
        elif abs(n.y) >= abs(n.x) and abs(n.y) >= abs(n.z):
            fname = "south" if n.y > 0 else "north"
        else:
            fname = "up" if n.z > 0 else "down"

        u0, v0, u1, v1 = fuv.get(fname, default_uv)
        faces_bb[fname] = {"uv": [float(u0), float(v0), float(u1), float(v1)], "texture": 0}
        bu0, bu1 = u0 / TEX_W, u1 / TEX_W
        bv0, bv1 = 1.0 - (v1 / TEX_H), 1.0 - (v0 / TEX_H)

        verts_2d = []
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if fname in ("north", "south"):
                px_u = co.x if fname == "north" else -co.x
                px_v = co.z
            elif fname in ("east", "west"):
                px_u = -co.y if fname == "east" else co.y
                px_v = co.z
            else:
                px_u = co.x
                px_v = -co.y if fname == "up" else co.y
            verts_2d.append((li, px_u, px_v))

        min_u = min(t[1] for t in verts_2d)
        max_u = max(t[1] for t in verts_2d)
        min_v = min(t[2] for t in verts_2d)
        max_v = max(t[2] for t in verts_2d)
        du = max(1e-6, max_u - min_u)
        dv = max(1e-6, max_v - min_v)
        for li, pu, pv in verts_2d:
            tu = (pu - min_u) / du
            tv = (pv - min_v) / dv
            uv_layer.data[li].uv = (bu0 + tu * (bu1 - bu0), bv0 + tv * (bv1 - bv0))

    # Now rotate mesh vertices around (ox, oy, oz) in Blender space for visual rendering
    rx, ry, rz = rot_deg
    if abs(rx) > 1e-4 or abs(ry) > 1e-4 or abs(rz) > 1e-4:
        pivot_m = Vector((ox * PX, oy * PX, oz * PX))
        rmat = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix()
        for v in mesh.vertices:
            v.co = pivot_m + (rmat @ (v.co - pivot_m))
        mesh.update()

    obj = bpy.data.objects.new(part_name, mesh)
    obj.data.materials.append(mat)
    sc.collection.objects.link(obj)

    bone = arm_obj.data.bones[bone_name]
    obj.parent = arm_obj
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    bone_len = (bone.tail_local - bone.head_local).length
    m_bone_tail = arm_obj.matrix_world @ bone.matrix_local @ Matrix.Translation((0.0, bone_len, 0.0))
    obj.matrix_parent_inverse = m_bone_tail.inverted()
    obj.location = (0.0, 0.0, 0.0)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)

    # Store exact Blockbench metadata (Y-up pixels: X=X, Y=Z_up, Z=Y_depth)
    obj["bb_from"] = [round(x0, 4), round(z0, 4), round(y0, 4)]
    obj["bb_to"] = [round(x1, 4), round(z1, 4), round(y1, 4)]
    obj["bb_origin"] = [round(ox, 4), round(oz, 4), round(oy, 4)]
    obj["bb_rot"] = [round(rx, 3), round(rz, 3), round(ry, 3)]
    obj["bb_faces_json"] = json.dumps(faces_bb)
    return obj


def export_angled_bbmodel(arm_obj: bpy.types.Object, out_path: Path, tex_path: Path, model_name: str, fps: float = 24.0) -> dict[str, Any]:
    """Export rigged Armature + rotated voxel cuboids + 5 Actions into Blockbench .bbmodel 4.10."""
    saved_action = arm_obj.animation_data.action if arm_obj.animation_data else None
    if arm_obj.animation_data:
        arm_obj.animation_data.action = None
    reset_pose(arm_obj)
    bpy.context.view_layer.update()

    bone_nodes: dict[str, dict[str, Any]] = {}
    bone_uuids: dict[str, str] = {}
    arm_mw = arm_obj.matrix_world
    for bone in arm_obj.data.bones:
        buuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_bone_{bone.name}"))
        bone_uuids[bone.name] = buuid
        origin_mc = blender_to_mc_pos(arm_mw @ bone.head_local)
        bone_nodes[bone.name] = {
            "name": bone.name,
            "origin": origin_mc,
            "color": 0,
            "uuid": buuid,
            "export": True,
            "mirror_uv": False,
            "isOpen": True,
            "locked": False,
            "visibility": True,
            "autouv": 0,
            "children": [],
        }

    elements: list[dict[str, Any]] = []
    for child in sorted(arm_obj.children, key=lambda o: o.name):
        if child.type != "MESH" or "bb_from" not in child:
            continue
        bname = child.parent_bone if child.parent_type == "BONE" and child.parent_bone in bone_nodes else "root"
        euuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_elem_{child.name}"))
        elem: dict[str, Any] = {
            "name": child.name,
            "box_uv": False,
            "rescale": False,
            "locked": False,
            "from": list(child["bb_from"]),
            "to": list(child["bb_to"]),
            "autouv": 0,
            "color": 0,
            "origin": list(child["bb_origin"]),
            "faces": json.loads(child["bb_faces_json"]),
            "type": "cube",
            "uuid": euuid,
        }
        rot = list(child["bb_rot"])
        if any(abs(a) > 0.01 for a in rot):
            elem["rotation"] = rot
        elements.append(elem)
        bone_nodes[bname]["children"].append(euuid)

    root_outliner: list[dict[str, Any]] = []
    for bone in arm_obj.data.bones:
        if bone.parent and bone.parent.name in bone_nodes:
            bone_nodes[bone.parent.name]["children"].append(bone_nodes[bone.name])
        else:
            root_outliner.append(bone_nodes[bone.name])

    animations = _extract_animations_from_armature(arm_obj, bone_uuids, fps=fps)
    if arm_obj.animation_data and saved_action:
        arm_obj.animation_data.action = saved_action

    b64 = base64.b64encode(tex_path.read_bytes()).decode("ascii")
    tex_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_tex_0"))
    bb_doc = {
        "meta": {"format_version": "4.10", "model_format": "bedrock", "box_uv": False},
        "name": model_name,
        "model_identifier": model_name,
        "visible_box": [1.8, 2.8, 0],
        "variable_placeholders": "",
        "variable_placeholder_buttons": [],
        "timeline_setups": [],
        "unhandled_root_fields": {},
        "resolution": {"width": TEX_W, "height": TEX_H},
        "elements": elements,
        "outliner": root_outliner,
        "textures": [{
            "path": tex_path.name,
            "name": tex_path.name,
            "folder": "",
            "namespace": "",
            "id": "0",
            "width": TEX_W,
            "height": TEX_H,
            "uv_width": TEX_W,
            "uv_height": TEX_H,
            "particle": False,
            "use_as_default": True,
            "layers_enabled": False,
            "sync_to_project": "",
            "render_mode": "default",
            "render_sides": "auto",
            "frame_time": 1,
            "frame_order_type": "loop",
            "frame_order": "",
            "frame_interpolate": False,
            "visible": True,
            "internal": True,
            "saved": True,
            "uuid": tex_uuid,
            "relative_path": tex_path.name,
            "source": f"data:image/png;base64,{b64}",
        }],
        "animations": animations,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(bb_doc, indent=2), encoding="utf-8")
    return bb_doc


def reset_pose(arm_obj: bpy.types.Object) -> None:
    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def key_pose(arm_obj: bpy.types.Object, frame: int, pose_dict: dict[str, dict[str, tuple[float, float, float]]]) -> None:
    for bname, chans in pose_dict.items():
        pb = arm_obj.pose.bones.get(bname)
        if not pb:
            continue
        if "rot" in chans:
            rx, ry, rz = chans["rot"]
            pb.rotation_euler = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ")
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        if "loc" in chans:
            lx, ly, lz = chans["loc"]
            pb.location = (lx * PX, ly * PX, lz * PX)
            pb.keyframe_insert(data_path="location", frame=frame)


def author_animations(arm_obj: bpy.types.Object, clips: dict[str, list[tuple[int, dict[str, Any]]]]) -> list[str]:
    if not arm_obj.animation_data:
        arm_obj.animation_data_create()
    names = []
    for anim_name, kf_list in clips.items():
        act_name = f"{arm_obj.name}|{anim_name}"
        if act_name in bpy.data.actions:
            bpy.data.actions.remove(bpy.data.actions[act_name])
        act = bpy.data.actions.new(act_name)
        act.use_fake_user = True
        act["r5_anim_owner"] = arm_obj.name
        act["r5_anim_name"] = anim_name
        arm_obj.animation_data.action = act
        if hasattr(act, "slots") and len(act.slots) == 0:
            slot = act.slots.new(id_type="OBJECT", name=arm_obj.name)
            arm_obj.animation_data.action_slot = slot
        reset_pose(arm_obj)
        for fr, pdict in kf_list:
            key_pose(arm_obj, fr, pdict)
        names.append(anim_name)
    reset_pose(arm_obj)
    arm_obj.animation_data.action = None
    return names


def setup_studio(sc: bpy.types.Scene) -> bpy.types.Object:
    sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.18

    bg = sc.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.045, 0.050, 0.062, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    def add_light(name: str, loc: tuple[float, float, float], tgt: tuple[float, float, float], energy: float, color: tuple[float, float, float]):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.color = color
        ld.size = 4.0
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)

    add_light("KeyLight", (-2.6, -3.5, 3.6), (0.0, 0.0, 1.0), 230.0, (1.0, 0.96, 0.90))
    add_light("FillLight", (2.8, -2.8, 2.4), (0.0, 0.0, 1.0), 100.0, (0.85, 0.92, 1.0))
    add_light("RimLight", (0.2, 3.5, 3.2), (0.0, 0.0, 1.0), 175.0, (0.90, 0.96, 1.0))

    cam_data = bpy.data.cameras.new("QA_Cam")
    cam_obj = bpy.data.objects.new("QA_Cam", cam_data)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj
    return cam_obj


def render_4_views(sc: bpy.types.Scene, cam_obj: bpy.types.Object, parts: list[bpy.types.Object], out_dir: Path, prefix: str) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    pts = []
    for o in parts:
        mw = o.matrix_world
        for v in o.data.vertices:
            pts.append(mw @ v.co)
    min_v = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    max_v = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    center = (min_v + max_v) * 0.5
    dims = max_v - min_v
    max_span = max(dims.x, dims.y, dims.z)
    ortho_scale = max(1.4, max_span * 1.28)

    views = {
        "front": ("ORTHO", (center.x, center.y - 6.0, center.z), center),
        "side":  ("ORTHO", (center.x + 6.0, center.y, center.z), center),
        "back":  ("ORTHO", (center.x, center.y + 6.0, center.z), center),
        "three_quarter": ("PERSP", (center.x - max_span * 1.85, center.y - max_span * 2.05, center.z + max_span * 0.62), center),
    }

    sc.render.resolution_x = 512
    sc.render.resolution_y = 512
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"

    rendered: dict[str, str] = {}
    for vname, (ctype, loc, tgt) in views.items():
        cam_obj.data.type = ctype
        if ctype == "ORTHO":
            cam_obj.data.ortho_scale = ortho_scale
        else:
            cam_obj.data.lens = 48.0
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        out_png = out_dir / f"{prefix}_{vname}.png"
        sc.render.filepath = str(out_png)
        bpy.ops.render.render(write_still=True)
        rendered[vname] = str(out_png)

    return {
        "bounds_m": [round(dims.x, 4), round(dims.y, 4), round(dims.z, 4)],
        "bounds_px": [round(dims.x / PX, 2), round(dims.y / PX, 2), round(dims.z / PX, 2)],
        "renders": rendered,
    }


def build_wolf(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_ashen_wolf"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.86, metallic=0.0)

    arm = create_armature(sc, "Wolf", [
        ("root", None, (0, 0, 0)),
        ("body", "root", (0, 3.0, 10.0)),
        ("chest", "body", (0, -3.5, 11.2)),
        ("neck", "chest", (0, -7.2, 13.0)),
        ("head", "neck", (0, -10.2, 14.2)),
        ("jaw", "head", (0, -12.2, 11.6)),
        ("leg_fl", "chest", (3.2, -5.4, 9.2)),
        ("leg_fr", "chest", (-3.2, -5.4, 9.2)),
        ("leg_bl", "body", (2.8, 5.2, 9.4)),
        ("leg_br", "body", (-2.8, 5.2, 9.4)),
        ("tail_base", "body", (0, 7.6, 11.8)),
        ("tail_tip", "tail_base", (0, 11.8, 13.0)),
    ])

    uv_face, uv_fur, uv_mane, uv_belly = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_snout, uv_paw, uv_ear, uv_tail = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_scar, uv_claw, uv_tongue, uv_spine_emb = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)
    uv_nose, uv_silver, uv_eye_emb, uv_collar = tile(0, 3), tile(1, 3), tile(2, 3), tile(3, 3)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_fur, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"wolf_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Tapered athletic hind waist + arched spine + 4 dorsal cinder-ember ridges + rib scars
    add("body", "waist_core", (-2.8, -0.5, 8.6), (2.8, 7.6, 13.6), uv_fur, {"down": uv_belly}, rot=(-8, 0, 0), orig=(0, 3.5, 11.0))
    add("body", "belly_tuck", (-2.2, -0.2, 7.6), (2.2, 6.2, 9.0), uv_silver, rot=(-14, 0, 0), orig=(0, 3.0, 8.3))
    add("body", "rib_scar_l", (2.4, -0.4, 9.6), (3.4, 4.4, 12.8), uv_scar, rot=(-6, 10, 4), orig=(2.9, 2.0, 11.2))
    add("body", "rib_scar_r", (-3.4, -0.4, 9.6), (-2.4, 4.4, 12.8), uv_scar, rot=(-6, -10, -4), orig=(-2.9, 2.0, 11.2))
    add("body", "spine_ridge_1", (-1.3, -0.4, 13.4), (1.3, 2.6, 15.2), uv_spine_emb, rot=(-18, 0, 0), orig=(0, 1.1, 14.0))
    add("body", "spine_ridge_2", (-1.1, 2.2, 12.8), (1.1, 5.2, 14.5), uv_spine_emb, rot=(-22, 0, 0), orig=(0, 3.7, 13.5))
    add("body", "spine_ridge_3", (-0.9, 4.8, 12.1), (0.9, 7.2, 13.7), uv_mane, rot=(-26, 0, 0), orig=(0, 6.0, 12.8))
    add("body", "haunch_l", (2.2, 3.2, 7.8), (4.0, 7.8, 13.0), uv_fur, rot=(10, 0, 6), orig=(3.0, 5.5, 10.4))
    add("body", "haunch_tuft_l", (3.3, 4.6, 9.0), (4.5, 7.4, 11.8), uv_silver, rot=(18, 14, 10), orig=(3.9, 6.0, 10.4))
    add("body", "haunch_r", (-4.0, 3.2, 7.8), (-2.2, 7.8, 13.0), uv_fur, rot=(10, 0, -6), orig=(-3.0, 5.5, 10.4))
    add("body", "haunch_tuft_r", (-4.5, 4.6, 9.0), (-3.3, 7.4, 11.8), uv_silver, rot=(18, -14, -10), orig=(-3.9, 6.0, 10.4))

    # Broad prowling chest + silver chest ruff + 10 staggered multi-angle cinder mane spikes!
    add("chest", "chest_core", (-3.8, -6.8, 7.8), (3.8, -0.2, 14.8), uv_mane, {"down": uv_belly}, rot=(8, 0, 0), orig=(0, -3.5, 11.2))
    add("chest", "chest_breast", (-3.1, -8.3, 8.4), (3.1, -5.8, 13.6), uv_silver, rot=(22, 0, 0), orig=(0, -7.0, 11.0))
    add("chest", "chest_ruff_low", (-2.4, -8.9, 7.4), (2.4, -6.8, 10.8), uv_silver, rot=(32, 0, 0), orig=(0, -7.8, 9.2))
    add("chest", "shoulder_scar_l", (3.2, -6.6, 9.6), (4.4, -2.4, 13.4), uv_scar, rot=(6, 12, 8), orig=(3.8, -4.5, 11.5))
    add("chest", "shoulder_scar_r", (-4.4, -6.6, 9.6), (-3.2, -2.4, 13.4), uv_scar, rot=(6, -12, -8), orig=(-3.8, -4.5, 11.5))
    add("chest", "mane_crest_top", (-2.4, -6.6, 14.4), (2.4, -0.6, 16.8), uv_mane, rot=(-16, 0, 0), orig=(0, -3.6, 15.2))
    add("chest", "mane_spike_c1", (-1.1, -5.8, 15.6), (1.1, -1.6, 18.4), uv_spine_emb, rot=(-28, 0, 0), orig=(0, -3.7, 16.2))
    add("chest", "mane_spike_c2", (-1.0, -2.8, 14.8), (1.0, 1.4, 17.6), uv_spine_emb, rot=(-34, 0, 0), orig=(0, -0.7, 15.6))
    add("chest", "mane_flare_l1", (3.2, -7.2, 10.4), (5.3, -1.8, 15.4), uv_mane, rot=(-12, 18, 14), orig=(4.0, -4.5, 12.8))
    add("chest", "mane_flare_l2", (3.6, -4.8, 12.6), (5.8, -0.4, 16.4), uv_spine_emb, rot=(-24, 28, 18), orig=(4.4, -2.6, 14.2))
    add("chest", "mane_flare_r1", (-5.3, -7.2, 10.4), (-3.2, -1.8, 15.4), uv_mane, rot=(-12, -18, -14), orig=(-4.0, -4.5, 12.8))
    add("chest", "mane_flare_r2", (-5.8, -4.8, 12.6), (-3.6, -0.4, 16.4), uv_spine_emb, rot=(-24, -28, -18), orig=(-4.4, -2.6, 14.2))
    add("chest", "mane_cheek_l", (2.8, -8.6, 11.0), (4.7, -5.2, 14.8), uv_silver, rot=(0, 16, 22), orig=(3.7, -6.9, 12.9))
    add("chest", "mane_cheek_r", (-4.7, -8.6, 11.0), (-2.8, -5.2, 14.8), uv_silver, rot=(0, -16, -22), orig=(-3.7, -6.9, 12.9))

    # Muscular neck + battered iron war-collar & broken hanging chain link!
    add("neck", "neck_core", (-2.7, -9.8, 10.8), (2.7, -6.2, 15.8), uv_mane, rot=(22, 0, 0), orig=(0, -8.0, 13.2))
    add("neck", "iron_collar", (-3.1, -9.2, 11.2), (3.1, -7.4, 15.8), uv_collar, rot=(22, 0, 0), orig=(0, -8.3, 13.5))
    add("neck", "collar_spike_l", (2.8, -8.7, 13.2), (4.2, -7.7, 14.6), uv_collar, rot=(14, 24, 12), orig=(3.2, -8.2, 13.9))
    add("neck", "collar_spike_r", (-4.2, -8.7, 13.2), (-2.8, -7.7, 14.6), uv_collar, rot=(14, -24, -12), orig=(-3.2, -8.2, 13.9))
    add("neck", "broken_chain", (-0.6, -9.6, 8.8), (0.6, -8.4, 11.4), uv_collar, rot=(-12, 0, 0), orig=(0, -9.0, 11.2))

    # Predatory Wolf Head: sculpted nose, 4 individual 3D ivory fangs, crimson tongue, double cheek ruffs, layered ears!
    add("head", "skull_core", (-3.3, -13.4, 11.8), (3.3, -7.8, 17.8), uv_fur, {"north": uv_face, "up": uv_mane}, rot=(6, 0, 0), orig=(0, -10.6, 14.8))
    add("head", "brow_l", (0.5, -14.0, 16.4), (3.8, -9.2, 18.3), uv_mane, rot=(14, 14, -8), orig=(2.1, -11.6, 17.3))
    add("head", "brow_r", (-3.8, -14.0, 16.4), (-0.5, -9.2, 18.3), uv_mane, rot=(14, -14, 8), orig=(-2.1, -11.6, 17.3))
    add("head", "cheek_tuft_l1", (2.8, -12.6, 11.4), (4.6, -8.6, 14.8), uv_fur, rot=(-8, 18, 18), orig=(3.6, -10.6, 13.0))
    add("head", "cheek_tuft_l2", (3.2, -11.6, 10.6), (4.8, -8.8, 12.8), uv_silver, rot=(-16, 26, 24), orig=(4.0, -10.2, 11.7))
    add("head", "cheek_tuft_r1", (-4.6, -12.6, 11.4), (-2.8, -8.6, 14.8), uv_fur, rot=(-8, -18, -18), orig=(-3.6, -10.6, 13.0))
    add("head", "cheek_tuft_r2", (-4.8, -11.6, 10.6), (-3.2, -8.8, 12.8), uv_silver, rot=(-16, -26, -24), orig=(-4.0, -10.2, 11.7))
    add("head", "snout_upper", (-1.9, -17.8, 12.2), (1.9, -13.0, 15.0), uv_snout, {"up": uv_fur}, rot=(8, 0, 0), orig=(0, -15.4, 13.6))
    add("head", "snout_bridge", (-1.3, -17.6, 14.4), (1.3, -12.8, 15.9), uv_fur, rot=(14, 0, 0), orig=(0, -15.2, 15.0))
    add("head", "nose_tip", (-1.1, -18.5, 13.4), (1.1, -17.3, 15.1), uv_nose, rot=(10, 0, 0), orig=(0, -17.9, 14.2))
    add("head", "fang_ul", (1.1, -17.3, 11.2), (1.7, -16.6, 12.5), uv_claw, rot=(8, 0, 0), orig=(1.4, -16.9, 12.4))
    add("head", "fang_ur", (-1.7, -17.3, 11.2), (-1.1, -16.6, 12.5), uv_claw, rot=(8, 0, 0), orig=(-1.4, -16.9, 12.4))
    # Snarling lower jaw + crimson tongue + lower fangs
    add("jaw", "lower_jaw", (-1.6, -17.3, 10.0), (1.6, -12.6, 11.6), uv_snout, {"up": uv_tongue}, rot=(-14, 0, 0), orig=(0, -13.0, 11.4))
    add("jaw", "tongue", (-0.9, -16.6, 11.0), (0.9, -13.2, 11.8), uv_tongue, rot=(-10, 0, 0), orig=(0, -14.8, 11.4))
    add("jaw", "fang_ll", (0.9, -16.8, 11.2), (1.5, -16.2, 12.2), uv_claw, rot=(-16, 0, 0), orig=(1.2, -16.5, 11.4))
    add("jaw", "fang_lr", (-1.5, -16.8, 11.2), (-0.9, -16.2, 12.2), uv_claw, rot=(-16, 0, 0), orig=(-1.2, -16.5, 11.4))
    # Layered swept-back pointed ears + ear-base fur tufts
    add("head", "ear_l_base", (1.6, -10.6, 17.2), (3.7, -8.8, 20.8), uv_ear, rot=(-16, 18, 8), orig=(2.6, -9.7, 17.6))
    add("head", "ear_l_tip", (2.1, -10.0, 20.2), (3.5, -8.6, 22.4), uv_spine_emb, rot=(-24, 20, 8), orig=(2.8, -9.3, 20.2))
    add("head", "ear_l_tuft", (2.4, -11.0, 17.0), (3.8, -9.8, 18.6), uv_silver, rot=(-10, 28, 14), orig=(3.1, -10.4, 17.8))
    add("head", "ear_r_base", (-3.7, -10.6, 17.2), (-1.6, -8.8, 20.8), uv_ear, rot=(-16, -18, -8), orig=(-2.6, -9.7, 17.6))
    add("head", "ear_r_tip", (-3.5, -10.0, 20.2), (-2.1, -8.6, 22.4), uv_spine_emb, rot=(-24, -20, -8), orig=(-2.8, -9.3, 20.2))
    add("head", "ear_r_tuft", (-3.8, -11.0, 17.0), (-2.4, -9.8, 18.6), uv_silver, rot=(-10, -28, -14), orig=(-3.1, -10.4, 17.8))

    # Articulated Front Legs + dewclaws + 3 individual 3D angled ivory claws per paw!
    for side, sgn, bnm in (("l", 1.0, "leg_fl"), ("r", -1.0, "leg_fr")):
        cx = 3.2 * sgn
        add(bnm, f"f{side}_upper", (cx - 1.15, -6.6, 4.6), (cx + 1.15, -4.0, 9.6), uv_fur, rot=(12, 0, 0), orig=(cx, -5.3, 9.0))
        add(bnm, f"f{side}_elbow_tuft", (cx - 0.8, -4.4, 4.6), (cx + 0.8, -3.2, 6.8), uv_silver, rot=(-18, 0, 0), orig=(cx, -3.8, 5.7))
        add(bnm, f"f{side}_lower", (cx - 1.0, -6.2, 1.8), (cx + 1.0, -4.2, 5.2), uv_fur, rot=(-8, 0, 0), orig=(cx, -5.2, 5.0))
        add(bnm, f"paw_f{side}", (cx - 1.25, -7.3, 0.0), (cx + 1.25, -4.0, 2.0), uv_paw)
        for ci, offx in enumerate((-0.8, 0.0, 0.8)):
            add(bnm, f"claw_f{side}_{ci}", (cx + offx - 0.25, -8.2, 0.0), (cx + offx + 0.25, -7.1, 1.1), uv_claw, rot=(18, 0, 0), orig=(cx + offx, -7.2, 0.55))

    # Digitigrade Hind Legs + hock tufts + 3 individual 3D claws per hind paw!
    for side, sgn, bnm in (("l", 1.0, "leg_bl"), ("r", -1.0, "leg_br")):
        cx = 3.0 * sgn
        add(bnm, f"b{side}_thigh", (cx - 1.2, 3.6, 5.2), (cx + 1.2, 6.8, 9.8), uv_fur, rot=(-18, 0, 0), orig=(cx, 5.2, 9.2))
        add(bnm, f"b{side}_hock_tuft", (cx - 0.8, 6.6, 4.4), (cx + 0.8, 7.9, 6.6), uv_mane, rot=(28, 0, 0), orig=(cx, 7.2, 5.5))
        add(bnm, f"b{side}_shin", (cx - 1.0, 5.4, 1.8), (cx + 1.0, 7.4, 6.2), uv_fur, rot=(20, 0, 0), orig=(cx, 6.4, 5.6))
        add(bnm, f"paw_b{side}", (cx - 1.2, 3.8, 0.0), (cx + 1.2, 7.0, 2.0), uv_paw)
        for ci, offx in enumerate((-0.75, 0.0, 0.75)):
            add(bnm, f"claw_b{side}_{ci}", (cx + offx - 0.25, 2.9, 0.0), (cx + offx + 0.25, 4.0, 1.0), uv_claw, rot=(18, 0, 0), orig=(cx + offx, 3.9, 0.5))

    # 6-Part Multi-Tufted Arched Bushy Tail with glowing ember tips!
    add("tail_base", "tail_seg1", (-1.3, 7.2, 10.6), (1.3, 11.6, 13.0), uv_fur, rot=(22, 0, 0), orig=(0, 7.6, 11.8))
    add("tail_base", "tail_ruff_1", (-1.7, 9.2, 11.4), (1.7, 12.2, 13.8), uv_mane, rot=(28, 0, 0), orig=(0, 10.6, 12.6))
    add("tail_tip", "tail_seg2", (-1.6, 11.2, 12.2), (1.6, 15.8, 15.0), uv_tail, rot=(30, 0, 0), orig=(0, 11.8, 13.2))
    add("tail_tip", "tail_flare_l", (0.8, 12.8, 13.0), (2.2, 16.4, 15.4), uv_silver, rot=(24, 16, 14), orig=(1.5, 14.6, 14.2))
    add("tail_tip", "tail_flare_r", (-2.2, 12.8, 13.0), (-0.8, 16.4, 15.4), uv_silver, rot=(24, -16, -14), orig=(-1.5, 14.6, 14.2))
    add("tail_tip", "tail_seg3", (-1.2, 15.0, 14.2), (1.2, 19.0, 16.8), uv_spine_emb, rot=(14, 0, 0), orig=(0, 15.4, 15.2))

    clips = {
        "idle": [
            (1, {"chest": {"loc": (0, 0, 0)}, "head": {"rot": (4, 0, 0)}, "jaw": {"rot": (5, 0, 0)}, "tail_base": {"rot": (-8, 0, -5)}, "tail_tip": {"rot": (-6, 0, -8)}}),
            (17, {"chest": {"loc": (0, 0, -0.45)}, "head": {"rot": (8, 0, 4)}, "jaw": {"rot": (12, 0, 0)}, "tail_base": {"rot": (-4, 0, 7)}, "tail_tip": {"rot": (-2, 0, 10)}}),
            (33, {"chest": {"loc": (0, 0, 0)}, "head": {"rot": (4, 0, 0)}, "jaw": {"rot": (5, 0, 0)}, "tail_base": {"rot": (-8, 0, -5)}, "tail_tip": {"rot": (-6, 0, -8)}}),
        ],
        "walk": [
            (1, {"body": {"loc": (0, 0, 0)}, "leg_fl": {"rot": (24, 0, 0)}, "leg_br": {"rot": (24, 0, 0)}, "leg_fr": {"rot": (-22, 0, 0)}, "leg_bl": {"rot": (-22, 0, 0)}, "tail_base": {"rot": (-6, 0, -8)}}),
            (9, {"body": {"loc": (0, 0, 0.7)}, "leg_fl": {"rot": (-24, 0, 0)}, "leg_br": {"rot": (-24, 0, 0)}, "leg_fr": {"rot": (22, 0, 0)}, "leg_bl": {"rot": (22, 0, 0)}, "tail_base": {"rot": (-6, 0, 8)}}),
            (17, {"body": {"loc": (0, 0, 0)}, "leg_fl": {"rot": (24, 0, 0)}, "leg_br": {"rot": (24, 0, 0)}, "leg_fr": {"rot": (-22, 0, 0)}, "leg_bl": {"rot": (-22, 0, 0)}, "tail_base": {"rot": (-6, 0, -8)}}),
        ],
        "attack": [
            (1, {"body": {"loc": (0, 0, 0)}, "jaw": {"rot": (0, 0, 0)}}),
            (6, {"body": {"loc": (0, 1.8, -1.6), "rot": (-12, 0, 0)}, "head": {"rot": (15, 0, 0)}, "jaw": {"rot": (26, 0, 0)}, "leg_fl": {"rot": (-25, 0, 0)}, "leg_fr": {"rot": (-25, 0, 0)}}),
            (11, {"body": {"loc": (0, -3.5, 2.2), "rot": (16, 0, 0)}, "head": {"rot": (-8, 0, 0)}, "jaw": {"rot": (40, 0, 0)}, "leg_fl": {"rot": (45, 0, 0)}, "leg_fr": {"rot": (45, 0, 0)}, "leg_bl": {"rot": (-38, 0, 0)}, "leg_br": {"rot": (-38, 0, 0)}}),
            (18, {"body": {"loc": (0, 0, 0), "rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}, "leg_fl": {"rot": (0, 0, 0)}, "leg_fr": {"rot": (0, 0, 0)}, "leg_bl": {"rot": (0, 0, 0)}, "leg_br": {"rot": (0, 0, 0)}}),
        ],
        "hurt": [
            (1, {"body": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
            (4, {"body": {"loc": (0, 1.4, -0.6), "rot": (-16, 0, 10)}, "head": {"rot": (-20, 0, -14)}, "jaw": {"rot": (22, 0, 0)}}),
            (10, {"body": {"loc": (0, 0, 0), "rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (0, 0, 0)}}),
        ],
        "death": [
            (1, {"root": {"rot": (0, 0, 0), "loc": (0, 0, 0)}}),
            (8, {"root": {"loc": (0, 0, -2.0)}, "body": {"rot": (0, 35, 0)}, "head": {"rot": (18, 0, 12)}, "jaw": {"rot": (24, 0, 0)}}),
            (16, {"root": {"loc": (0, 0, -6.2)}, "body": {"rot": (0, 86, 0)}, "leg_fl": {"rot": (0, 0, -25)}, "leg_bl": {"rot": (0, 0, -25)}, "jaw": {"rot": (30, 0, 0)}}),
        ],
    }
    anims = author_animations(arm, clips)
    cam = setup_studio(sc)
    metrics = render_4_views(sc, cam, p, MOB_ROOT / "renders" / cid, cid)

    blend_path = MOB_ROOT / "blender" / f"{cid}.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
    bb_doc = export_angled_bbmodel(arm, bb_path, tex, cid)
    return {
        "mob_id": cid, "tier": "Normal", "archetype": "QUADRUPED_BEAST",
        "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims,
        "blend": str(blend_path), "bbmodel": str(bb_path), "texture": str(tex), **metrics,
    }


def build_knight(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_oathbreaker_knight"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.48, metallic=0.38)

    arm = create_armature(sc, "Knight", [
        ("root", None, (0, 0, 0)),
        ("hip", "root", (0, 0, 12.5)),
        ("waist", "hip", (0, 0, 16.0)),
        ("chest", "waist", (0, 0, 20.5)),
        ("head", "chest", (0, 0, 28.0)),
        ("arm_l", "chest", (6.8, 0, 25.5)),
        ("arm_r", "chest", (-6.8, 0, 25.5)),
        ("offhand_l", "arm_l", (8.2, -1.5, 17.0)),
        ("weapon_r", "arm_r", (-7.4, -2.5, 14.5)),
        ("leg_l", "hip", (2.6, 0, 12.5)),
        ("leg_r", "hip", (-2.6, 0, 12.5)),
        ("cloak", "chest", (0, 3.0, 26.8)),
    ])

    uv_helm, uv_iron, uv_bronze, uv_cloak = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_blade, uv_chain, uv_sigil, uv_shield = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_oath_crk, uv_filigree, uv_rblade, uv_tabard = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)
    uv_chains, uv_ruby, uv_leather, uv_weath = tile(0, 3), tile(1, 3), tile(2, 3), tile(3, 3)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_iron, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"knight_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Articulated Greaves: cuisses, spiked knee poleyns, contoured shin ridges, sabatons + heel spurs
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 2.65 * sgn
        add(bnm, f"thigh_{side}", (cx - 1.95, -2.1, 7.2), (cx + 1.95, 2.1, 12.6), uv_chain, rot=(0, -3 * sgn, 0), orig=(cx, 0, 12.5))
        add(bnm, f"cuisse_{side}", (cx - 2.1, -2.5, 8.2), (cx + 2.1, -1.6, 12.2), uv_weath, rot=(-6, -3 * sgn, 0), orig=(cx, -2.0, 10.2))
        add(bnm, f"shin_{side}", (cx - 1.85, -2.0, 2.2), (cx + 1.85, 2.1, 7.6), uv_weath, rot=(4, -2 * sgn, 0), orig=(cx, 0, 7.5))
        add(bnm, f"shin_ridge_{side}", (cx - 0.65, -2.6, 2.6), (cx + 0.65, -1.8, 7.2), uv_filigree, rot=(4, -2 * sgn, 0), orig=(cx, -2.2, 4.9))
        add(bnm, f"knee_{side}", (cx - 1.75, -3.1, 6.2), (cx + 1.75, -1.9, 9.3), uv_filigree, rot=(16, 0, 0), orig=(cx, -2.2, 7.7))
        add(bnm, f"knee_spike_{side}", (cx - 0.55, -3.8, 7.1), (cx + 0.55, -2.8, 8.4), uv_bronze, rot=(28, 0, 0), orig=(cx, -3.2, 7.7))
        add(bnm, f"boot_{side}", (cx - 2.1, -3.2, 0.0), (cx + 2.1, 2.4, 2.4), uv_iron, {"up": uv_bronze})
        add(bnm, f"boot_toe_{side}", (cx - 1.6, -4.3, 0.0), (cx + 1.6, -2.8, 1.8), uv_filigree, rot=(14, 0, 0), orig=(cx, -3.2, 0.8))
        add(bnm, f"boot_spur_{side}", (cx - 0.5, 2.2, 0.8), (cx + 0.5, 3.6, 1.6), uv_bronze, rot=(-10, 0, 0), orig=(cx, 2.4, 1.2))

    # Tapered Waist + Gold-Buckled Belt + Hanging Iron Oath-Chains + 4 Layered Tassets + 3-Panel Embroidered Tabard
    add("hip", "pelvis_mail", (-4.0, -2.3, 12.2), (4.0, 2.3, 15.8), uv_chain)
    add("hip", "belt_band", (-4.4, -2.7, 14.4), (4.4, 2.7, 16.0), uv_leather)
    add("hip", "belt_buckle", (-1.4, -3.2, 14.1), (1.4, -2.5, 16.4), uv_filigree)
    add("hip", "belt_gem", (-0.55, -3.45, 14.7), (0.55, -3.0, 15.8), uv_ruby)
    add("hip", "oath_chain_l", (2.6, -2.9, 10.6), (3.6, -2.1, 14.6), uv_chains, rot=(-8, 10, 0), orig=(3.1, -2.5, 14.4))
    add("hip", "oath_chain_r", (-3.6, -2.9, 10.6), (-2.6, -2.1, 14.6), uv_chains, rot=(-8, -10, 0), orig=(-3.1, -2.5, 14.4))
    add("hip", "tasset_l_main", (3.6, -2.6, 9.0), (5.3, 2.6, 15.0), uv_weath, {"east": uv_filigree}, rot=(0, 18, 0), orig=(4.0, 0, 14.8))
    add("hip", "tasset_l_low", (4.1, -2.2, 6.8), (5.5, 2.2, 10.2), uv_iron, {"east": uv_bronze}, rot=(0, 26, 0), orig=(4.5, 0, 10.0))
    add("hip", "tasset_r_main", (-5.3, -2.6, 9.0), (-3.6, 2.6, 15.0), uv_weath, {"west": uv_filigree}, rot=(0, -18, 0), orig=(-4.0, 0, 14.8))
    add("hip", "tasset_r_low", (-5.5, -2.2, 6.8), (-4.1, 2.2, 10.2), uv_iron, {"west": uv_bronze}, rot=(0, -26, 0), orig=(-4.5, 0, 10.0))
    add("hip", "tabard_top", (-2.5, -2.9, 10.2), (2.5, -2.35, 14.8), uv_tabard, rot=(-6, 0, 0), orig=(0, -2.5, 14.8))
    add("hip", "tabard_mid", (-2.1, -3.25, 6.4), (2.1, -2.7, 10.6), uv_tabard, rot=(-14, 0, 0), orig=(0, -2.8, 10.5))
    add("hip", "tabard_tail", (-1.5, -3.8, 4.2), (1.5, -3.2, 6.8), uv_tabard, rot=(-22, 0, 0), orig=(0, -3.4, 6.6))
    add("waist", "waist_taper", (-4.2, -2.5, 15.6), (4.2, 2.5, 19.6), uv_weath, {"north": uv_chain, "south": uv_chain})
    add("waist", "ab_lame_1", (-3.8, -3.0, 16.2), (3.8, -2.2, 17.8), uv_iron, rot=(8, 0, 0), orig=(0, -2.6, 17.0))
    add("waist", "ab_lame_2", (-4.1, -3.1, 17.8), (4.1, -2.3, 19.4), uv_iron, rot=(6, 0, 0), orig=(0, -2.7, 18.6))

    # Multi-Plate Gothic Cuirass with Glowing Broken-Oath Crack + Sternum Ridge + 3-Piece Gorget!
    add("chest", "cuirass_core", (-5.2, -2.9, 19.6), (5.2, 2.9, 27.4), uv_iron, {"north": uv_oath_crk})
    add("chest", "breast_bevel_l", (0.3, -3.7, 20.4), (4.9, -2.4, 26.8), uv_oath_crk, {"up": uv_filigree}, rot=(6, 0, -13), orig=(2.5, -3.0, 23.8))
    add("chest", "breast_bevel_r", (-4.9, -3.7, 20.4), (-0.3, -2.4, 26.8), uv_weath, {"north": uv_sigil, "up": uv_filigree}, rot=(6, 0, 13), orig=(-2.5, -3.0, 23.8))
    add("chest", "sternum_ridge", (-0.65, -4.1, 20.2), (0.65, -3.2, 26.8), uv_filigree, rot=(8, 0, 0), orig=(0, -3.6, 23.5))
    add("chest", "oath_heart_gem", (-0.85, -4.25, 22.8), (0.85, -3.6, 24.5), uv_ruby, rot=(8, 45, 0), orig=(0, -3.9, 23.6))
    add("chest", "gorget_front", (-4.0, -3.9, 26.2), (4.0, -2.0, 28.4), uv_filigree, rot=(20, 0, 0), orig=(0, -2.9, 27.3))
    add("chest", "gorget_back", (-4.0, 2.0, 26.4), (4.0, 3.8, 28.6), uv_filigree, rot=(-18, 0, 0), orig=(0, 2.9, 27.5))
    add("chest", "clasp_l", (3.6, -2.8, 26.8), (5.2, 2.8, 28.2), uv_filigree, rot=(0, -10, 0), orig=(4.4, 0, 27.5))
    add("chest", "clasp_r", (-5.2, -2.8, 26.8), (-3.6, 2.8, 28.2), uv_filigree, rot=(0, 10, 0), orig=(-4.4, 0, 27.5))

    # Triple-Tiered Sloped Pauldrons + Elbow Couters + Ribbed Vambraces + Knuckle Cuffs
    add("arm_l", "pauldron_l_top", (4.8, -3.4, 25.2), (9.8, 3.4, 28.4), uv_weath, {"up": uv_filigree}, rot=(0, -18, 0), orig=(5.4, 0, 27.4))
    add("arm_l", "pauldron_l_mid", (6.0, -3.1, 22.6), (10.4, 3.1, 25.8), uv_filigree, rot=(0, -30, 0), orig=(6.8, 0, 25.2))
    add("arm_l", "pauldron_l_low", (6.8, -2.7, 20.4), (10.4, 2.7, 23.2), uv_iron, {"east": uv_bronze}, rot=(0, -38, 0), orig=(7.4, 0, 22.6))
    add("arm_l", "arm_l_upper", (5.4, -2.0, 18.8), (8.8, 2.0, 24.4), uv_chain, rot=(0, -6, 0), orig=(6.8, 0, 24.0))
    add("arm_l", "couter_l", (6.8, -1.6, 17.6), (9.6, 2.6, 20.4), uv_filigree, rot=(-12, -22, 0), orig=(8.2, 0.5, 19.0))
    add("arm_l", "arm_l_gauntlet", (5.6, -2.3, 13.8), (9.2, 2.3, 19.2), uv_weath, {"east": uv_filigree}, rot=(-10, -4, 0), orig=(7.2, 0, 19.0))
    add("arm_l", "knuckle_l", (5.8, -2.7, 13.0), (9.0, -1.4, 14.6), uv_bronze, rot=(-10, -4, 0), orig=(7.4, -2.0, 13.8))

    add("arm_r", "pauldron_r_top", (-9.9, -3.5, 25.2), (-4.8, 3.5, 28.6), uv_weath, {"up": uv_filigree}, rot=(0, 20, 0), orig=(-5.4, 0, 27.6))
    add("arm_r", "pauldron_r_mid", (-10.6, -3.2, 22.6), (-6.0, 3.2, 26.0), uv_filigree, rot=(0, 32, 0), orig=(-6.8, 0, 25.4))
    add("arm_r", "pauldron_r_low", (-10.5, -2.7, 20.4), (-6.8, 2.7, 23.2), uv_iron, {"west": uv_bronze}, rot=(0, 40, 0), orig=(-7.4, 0, 22.6))
    add("arm_r", "pauldron_r_spike1", (-10.0, -0.9, 27.6), (-8.2, 0.9, 32.2), uv_filigree, rot=(0, 30, 0), orig=(-9.0, 0, 28.0))
    add("arm_r", "pauldron_r_spike2", (-7.8, -0.8, 28.0), (-6.2, 0.8, 31.6), uv_bronze, rot=(-14, 14, 0), orig=(-7.0, 0, 28.4))
    add("arm_r", "pauldron_r_spike3", (-9.6, 1.4, 26.6), (-8.2, 2.8, 30.2), uv_bronze, rot=(-26, 24, 0), orig=(-8.9, 2.0, 27.2))
    add("arm_r", "arm_r_upper", (-8.8, -2.0, 18.8), (-5.4, 2.0, 24.4), uv_chain, rot=(0, 6, 0), orig=(-6.8, 0, 24.0))
    add("arm_r", "couter_r", (-9.6, -1.6, 17.6), (-6.8, 2.6, 20.4), uv_filigree, rot=(-12, 22, 0), orig=(-8.2, 0.5, 19.0))
    add("arm_r", "arm_r_gauntlet", (-9.2, -2.4, 13.8), (-5.6, 2.4, 19.2), uv_weath, {"west": uv_filigree}, rot=(-14, 4, 0), orig=(-7.2, 0, 19.0))
    add("arm_r", "knuckle_r", (-9.0, -2.8, 13.0), (-5.8, -1.5, 14.6), uv_bronze, rot=(-14, 4, 0), orig=(-7.4, -2.1, 13.8))

    # Ornate Greathelm: winged gold brow crest, riveted cheeks, chin guard, 5-part flowing crimson plume!
    add("head", "helm_core", (-4.1, -4.1, 28.2), (4.1, 4.1, 35.8), uv_iron, {"north": uv_helm, "up": uv_filigree})
    add("head", "helm_crown", (-3.5, -3.6, 35.6), (3.5, 3.6, 37.2), uv_weath, {"up": uv_filigree})
    add("head", "helm_brow", (-4.5, -4.9, 32.8), (4.5, -3.5, 34.6), uv_filigree, rot=(14, 0, 0), orig=(0, -4.1, 33.7))
    add("head", "helm_wing_l", (3.6, -4.2, 33.4), (5.8, -0.6, 36.6), uv_filigree, rot=(-18, -24, -18), orig=(4.2, -2.4, 34.0))
    add("head", "helm_wing_r", (-5.8, -4.2, 33.4), (-3.6, -0.6, 36.6), uv_filigree, rot=(-18, 24, 18), orig=(-4.2, -2.4, 34.0))
    add("head", "helm_cheek_l", (3.2, -4.5, 28.0), (4.6, -0.6, 33.6), uv_weath, rot=(0, 8, -14), orig=(3.8, -2.5, 30.8))
    add("head", "helm_cheek_r", (-4.6, -4.5, 28.0), (-3.2, -0.6, 33.6), uv_weath, rot=(0, -8, 14), orig=(-3.8, -2.5, 30.8))
    add("head", "helm_chin", (-2.6, -4.7, 27.6), (2.6, -3.5, 29.8), uv_iron, rot=(-12, 0, 0), orig=(0, -4.1, 28.7))
    add("head", "plume_clasp", (-1.1, -2.4, 36.8), (1.1, 2.8, 39.2), uv_filigree, rot=(-10, 0, 0), orig=(0, 0.2, 37.2))
    add("head", "plume_crest", (-1.2, -1.6, 38.4), (1.2, 3.8, 41.0), uv_cloak, rot=(-18, 0, 0), orig=(0, 1.0, 39.0))
    add("head", "plume_mid", (-1.15, 2.4, 35.6), (1.15, 6.6, 39.4), uv_cloak, rot=(-34, 0, 0), orig=(0, 3.4, 38.2))
    add("head", "plume_low", (-0.95, 5.2, 32.0), (0.95, 8.8, 36.4), uv_tabard, rot=(-54, 0, 0), orig=(0, 6.0, 35.6))
    add("head", "plume_tip", (-0.75, 7.2, 28.6), (0.75, 10.0, 32.6), uv_cloak, rot=(-66, 0, 0), orig=(0, 7.8, 32.0))

    # Embossed 6-Part Pointed Kite Shield with raised gold border, central ruby boss & battle gash
    add("offhand_l", "shield_top", (9.2, -5.0, 17.0), (10.4, 3.6, 23.2), uv_shield, rot=(0, -6, 0), orig=(9.8, -0.7, 20.0))
    add("offhand_l", "shield_mid", (9.3, -4.2, 12.2), (10.3, 2.8, 17.2), uv_shield, rot=(0, -8, 0), orig=(9.8, -0.7, 15.0))
    add("offhand_l", "shield_tip", (9.4, -2.8, 9.0), (10.2, 1.4, 12.6), uv_filigree, rot=(0, -10, 0), orig=(9.8, -0.7, 11.2))
    add("offhand_l", "shield_rim_top", (9.6, -5.2, 22.6), (10.7, 3.8, 23.7), uv_filigree, rot=(0, -6, 0), orig=(10.0, -0.7, 23.1))
    add("offhand_l", "shield_boss", (10.1, -2.2, 16.0), (11.1, 0.8, 19.0), uv_filigree, rot=(45, -6, 0), orig=(10.5, -0.7, 17.5))
    add("offhand_l", "shield_gem", (10.6, -1.4, 16.8), (11.4, 0.0, 18.2), uv_ruby, rot=(45, -6, 0), orig=(10.9, -0.7, 17.5))

    # Heroic Runic Greatsword: ruby-set faceted pommel, leather grip, 5-part winged crossguard, runic fuller blade!
    add("weapon_r", "sword_pommel", (-8.1, -0.8, 13.5), (-6.3, 1.0, 15.5), uv_filigree, rot=(45, 0, 0), orig=(-7.2, 0.1, 14.5))
    add("weapon_r", "sword_pommel_gem", (-8.3, -0.4, 14.0), (-6.1, 0.6, 15.0), uv_ruby, rot=(45, 0, 0), orig=(-7.2, 0.1, 14.5))
    add("weapon_r", "sword_grip", (-7.9, -5.8, 13.8), (-6.5, -0.4, 15.2), uv_leather)
    add("weapon_r", "sword_guard_core", (-8.2, -7.2, 13.2), (-6.2, -5.4, 15.8), uv_filigree)
    add("weapon_r", "sword_guard_gem", (-8.4, -6.8, 13.9), (-6.0, -5.8, 15.1), uv_ruby)
    add("weapon_r", "sword_guard_up", (-8.0, -7.4, 15.4), (-6.4, -5.6, 20.0), uv_filigree, rot=(-26, 0, 0), orig=(-7.2, -6.0, 15.6))
    add("weapon_r", "sword_guard_dn", (-8.0, -7.4, 9.0), (-6.4, -5.6, 13.6), uv_filigree, rot=(26, 0, 0), orig=(-7.2, -6.0, 13.4))
    add("weapon_r", "sword_ricasso", (-7.9, -11.4, 12.8), (-6.5, -6.8, 16.2), uv_weath)
    add("weapon_r", "sword_blade_base", (-7.8, -18.5, 13.0), (-6.6, -11.0, 16.0), uv_rblade)
    add("weapon_r", "sword_blade_mid", (-7.7, -25.4, 13.4), (-6.7, -18.2, 15.6), uv_rblade)
    add("weapon_r", "sword_blade_tip", (-7.6, -29.6, 13.9), (-6.8, -25.2, 15.1), uv_blade)

    # 6-Panel Wind-Swept Battle-Torn Royal Cape with gold trim & jagged tattered hem strips!
    add("cloak", "cloak_mantle", (-5.8, 2.6, 24.4), (5.8, 3.8, 27.6), uv_tabard, rot=(6, 0, 0), orig=(0, 3.2, 27.2))
    add("cloak", "cloak_top", (-5.4, 3.0, 18.8), (5.4, 3.8, 25.0), uv_cloak, rot=(9, 0, 0), orig=(0, 3.3, 25.0))
    add("cloak", "cloak_mid", (-5.9, 4.0, 11.2), (5.9, 4.8, 19.2), uv_cloak, rot=(16, 0, 0), orig=(0, 4.3, 19.0))
    add("cloak", "cloak_hem_c", (-2.6, 5.6, 4.2), (2.6, 6.4, 11.8), uv_tabard, rot=(22, 0, 0), orig=(0, 6.0, 11.6))
    add("cloak", "cloak_hem_l", (2.4, 5.4, 5.4), (6.4, 6.2, 11.8), uv_cloak, rot=(26, -6, 6), orig=(4.4, 5.8, 11.6))
    add("cloak", "cloak_hem_r", (-6.4, 5.4, 5.0), (-2.4, 6.2, 11.8), uv_cloak, rot=(20, 6, -6), orig=(-4.4, 5.8, 11.6))

    clips = {
        "idle": [
            (1, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-14, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
            (17, {"chest": {"rot": (7, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "arm_l": {"rot": (-10, 0, 0)}, "cloak": {"rot": (9, 0, 0)}}),
            (33, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-14, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
        ],
        "walk": [
            (1, {"hip": {"loc": (0, 0, 0)}, "leg_l": {"rot": (24, 0, 0)}, "leg_r": {"rot": (-24, 0, 0)}, "arm_l": {"rot": (-18, 0, 0)}, "arm_r": {"rot": (10, 0, 0)}, "cloak": {"rot": (12, 0, 0)}}),
            (11, {"hip": {"loc": (0, 0, 0.5)}, "leg_l": {"rot": (-24, 0, 0)}, "leg_r": {"rot": (24, 0, 0)}, "arm_l": {"rot": (8, 0, 0)}, "arm_r": {"rot": (-18, 0, 0)}, "cloak": {"rot": (18, 0, 0)}}),
            (21, {"hip": {"loc": (0, 0, 0)}, "leg_l": {"rot": (24, 0, 0)}, "leg_r": {"rot": (-24, 0, 0)}, "arm_l": {"rot": (-18, 0, 0)}, "arm_r": {"rot": (10, 0, 0)}, "cloak": {"rot": (12, 0, 0)}}),
        ],
        "attack": [
            (1, {"chest": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}}),
            (8, {"chest": {"rot": (-12, 0, -28)}, "arm_r": {"rot": (-115, 0, -16)}, "arm_l": {"rot": (-35, 0, 12)}, "cloak": {"rot": (20, 0, -12)}}),
            (14, {"chest": {"rot": (18, 0, 32)}, "arm_r": {"rot": (24, 0, 26)}, "arm_l": {"rot": (15, 0, -10)}, "cloak": {"rot": (32, 0, 18)}}),
            (22, {"chest": {"rot": (4, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-14, 0, 0)}, "cloak": {"rot": (4, 0, 0)}}),
        ],
        "hurt": [
            (1, {"chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
            (4, {"chest": {"rot": (-18, 0, 12)}, "head": {"rot": (-20, 0, -10)}, "arm_r": {"rot": (-28, 0, -15)}, "arm_l": {"rot": (-40, 0, 10)}}),
            (11, {"chest": {"rot": (4, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-14, 0, 0)}}),
        ],
        "death": [
            (1, {"root": {"loc": (0, 0, 0), "rot": (0, 0, 0)}}),
            (10, {"hip": {"loc": (0, 2.0, -5.0)}, "chest": {"rot": (28, 0, 8)}, "leg_l": {"rot": (-52, 0, 0)}, "leg_r": {"rot": (-52, 0, 0)}, "arm_r": {"rot": (20, 0, -20)}}),
            (20, {"hip": {"loc": (0, 3.0, -10.5)}, "chest": {"rot": (78, 0, 12)}, "head": {"rot": (22, 0, 0)}, "leg_l": {"rot": (-82, 0, 0)}, "leg_r": {"rot": (-78, 0, 0)}, "arm_l": {"rot": (42, 0, 28)}, "arm_r": {"rot": (36, 0, -30)}}),
        ],
    }
    anims = author_animations(arm, clips)
    cam = setup_studio(sc)
    metrics = render_4_views(sc, cam, p, MOB_ROOT / "renders" / cid, cid)

    blend_path = MOB_ROOT / "blender" / f"{cid}.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
    bb_doc = export_angled_bbmodel(arm, bb_path, tex, cid)
    return {
        "mob_id": cid, "tier": "Elite", "archetype": "HUMANOID_MOB",
        "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims,
        "blend": str(blend_path), "bbmodel": str(bb_path), "texture": str(tex), **metrics,
    }


def build_colossus(sc: bpy.types.Scene) -> dict[str, Any]:
    cid = "valthera_wardstone_colossus"
    tex = MOB_ROOT / "textures" / f"{cid}_128.png"
    mat = make_atlas_material(f"{cid}_Mat", tex, roughness=0.86, metallic=0.12)

    arm = create_armature(sc, "Colossus", [
        ("root", None, (0, 0, 0)),
        ("pelvis", "root", (0, 0, 14.5)),
        ("torso", "pelvis", (0, 0, 21.5)),
        ("core_crystal", "torso", (0, -8.5, 28.0)),
        ("head", "torso", (0, -4.5, 36.5)),
        ("shoulder_l", "torso", (12.0, -0.5, 34.0)),
        ("shoulder_r", "torso", (-12.0, -0.5, 34.0)),
        ("arm_l", "shoulder_l", (13.8, -1.0, 26.5)),
        ("arm_r", "shoulder_r", (-13.8, -1.0, 26.5)),
        ("leg_l", "pelvis", (6.0, 0, 14.5)),
        ("leg_r", "pelvis", (-6.0, 0, 14.5)),
    ])

    uv_face, uv_stone, uv_moss, uv_rune = tile(0, 0), tile(1, 0), tile(2, 0), tile(3, 0)
    uv_bronze, uv_basalt, uv_cracked, uv_moss_cap = tile(0, 1), tile(1, 1), tile(2, 1), tile(3, 1)
    uv_rune_hi, uv_obelisk, uv_vines, uv_br_chain = tile(0, 2), tile(1, 2), tile(2, 2), tile(3, 2)
    uv_magma, uv_relief, uv_cavity, uv_verd = tile(0, 3), tile(1, 3), tile(2, 3), tile(3, 3)

    p: list[bpy.types.Object] = []
    def add(bone, nm, fp, tp, duv=uv_stone, fuv=None, rot=(0, 0, 0), orig=None):
        p.append(add_angled_cuboid(sc, arm, bone, f"colossus_{nm}", fp, tp, mat, duv, fuv, rot_deg=rot, origin_px=orig))

    # Heavy Pillar Legs with 3 splayed stone stomp-toes per foot, engraved obelisk shins & monolith knee guards!
    for side, sgn, bnm in (("l", 1.0, "leg_l"), ("r", -1.0, "leg_r")):
        cx = 6.0 * sgn
        add(bnm, f"foot_{side}", (cx - 3.4, -5.0, 0.0), (cx + 3.4, 4.2, 3.8), uv_basalt, {"up": uv_stone})
        for ti, txoff in enumerate((-2.3, 0.0, 2.3)):
            add(bnm, f"toe_{side}_{ti}", (cx + txoff - 0.95, -6.9, 0.0), (cx + txoff + 0.95, -4.6, 2.6), uv_stone, {"up": uv_verd if ti == 1 else uv_stone}, rot=(18, 0, -txoff * 4), orig=(cx + txoff, -5.0, 1.3))
        add(bnm, f"ankle_band_{side}", (cx - 3.1, -3.7, 3.4), (cx + 3.1, 3.7, 5.2), uv_verd)
        add(bnm, f"shin_{side}", (cx - 2.7, -3.4, 4.6), (cx + 2.7, 3.4, 10.8), uv_obelisk, {"east": uv_moss, "west": uv_moss}, rot=(6, -4 * sgn, 0), orig=(cx, 0, 7.2))
        add(bnm, f"knee_guard_{side}", (cx - 3.1, -4.9, 9.2), (cx + 3.1, -2.0, 14.8), uv_relief if sgn > 0 else uv_cracked, {"up": uv_verd}, rot=(18, -4 * sgn, 0), orig=(cx, -3.4, 12.0))
        add(bnm, f"knee_bolt_{side}", (cx - 1.1, -5.4, 11.2), (cx + 1.1, -4.2, 13.4), uv_verd, rot=(18, 45, 0), orig=(cx, -4.8, 12.3))
        add(bnm, f"thigh_{side}", (cx - 2.6, -3.2, 10.4), (cx + 2.6, 3.2, 15.2), uv_basalt, rot=(-6, -4 * sgn, 0), orig=(cx, 0, 12.8))

    # Tapered Pelvis + Carved Relief Loinplate + Waist Chains + Hunched Sculpted Torso!
    add("pelvis", "pelvis_core", (-6.2, -4.2, 14.2), (6.2, 4.2, 20.6), uv_basalt, {"up": uv_stone})
    add("pelvis", "loin_slab", (-4.4, -5.4, 11.8), (4.4, -3.6, 19.0), uv_relief, rot=(-14, 0, 0), orig=(0, -4.2, 18.6))
    add("pelvis", "loin_trim", (-3.2, -5.7, 10.6), (3.2, -4.6, 12.6), uv_verd, rot=(-18, 0, 0), orig=(0, -5.0, 11.6))
    add("torso", "waist_ring", (-5.8, -4.4, 20.2), (5.8, 4.4, 23.4), uv_br_chain)
    add("torso", "chest_core", (-9.4, -7.2, 22.8), (9.4, 5.6, 36.2), uv_stone, {"north": uv_moss, "south": uv_moss, "up": uv_moss_cap}, rot=(8, 0, 0), orig=(0, -0.8, 29.0))
    add("torso", "chest_bevel_l", (3.2, -8.4, 23.8), (10.4, -2.0, 35.8), uv_moss, {"up": uv_moss_cap}, rot=(10, -8, -16), orig=(6.8, -5.0, 29.8))
    add("torso", "chest_bevel_r", (-10.4, -8.4, 23.8), (-3.2, -2.0, 35.8), uv_magma, {"up": uv_moss_cap}, rot=(10, 8, 16), orig=(-6.8, -5.0, 29.8))
    # 4 Stone Rib-Clamps & Verdigris Anchor Bolts framing the Core Chamber
    add("torso", "core_cavity", (-5.0, -8.4, 24.0), (5.0, -6.6, 34.0), uv_cavity, rot=(8, 0, 0), orig=(0, -7.5, 29.0))
    for rx_s, rz_s, nm in ((1, 1, "tl"), (-1, 1, "tr"), (1, -1, "bl"), (-1, -1, "br")):
        add("torso", f"core_bolt_{nm}", (rx_s * 3.8 - 1.1, -9.2, 29.0 + rz_s * 3.8 - 1.1), (rx_s * 3.8 + 1.1, -7.6, 29.0 + rz_s * 3.8 + 1.1), uv_verd, rot=(8, 45, 0), orig=(rx_s * 3.8, -8.4, 29.0 + rz_s * 3.8))

    # Back Ancient Temple Obelisk Cluster (5 staggered engraved rune pillars + bronze bands + draping vines!)
    add("torso", "back_pillar_c", (-3.2, 4.8, 28.0), (3.2, 9.6, 44.0), uv_obelisk, {"up": uv_moss_cap}, rot=(-20, 4, 0), orig=(0, 6.8, 30.0))
    add("torso", "back_pillar_c_band", (-3.6, 4.5, 34.5), (3.6, 9.9, 36.6), uv_verd, rot=(-20, 4, 0), orig=(0, 6.8, 30.0))
    add("torso", "back_pillar_l", (3.4, 4.2, 27.0), (8.6, 8.8, 40.6), uv_obelisk, {"up": uv_moss_cap}, rot=(-16, -22, -12), orig=(5.8, 6.4, 29.0))
    add("torso", "back_pillar_r", (-8.8, 4.2, 27.5), (-3.2, 9.2, 41.8), uv_cracked, {"up": uv_moss_cap}, rot=(-22, 24, 10), orig=(-6.0, 6.4, 29.0))
    add("torso", "back_shard_l", (7.6, 3.4, 28.5), (10.6, 6.4, 36.8), uv_magma, rot=(-12, -34, -18), orig=(9.0, 4.9, 30.0))
    add("torso", "back_shard_r", (-10.8, 3.4, 29.0), (-7.8, 6.4, 37.6), uv_magma, rot=(-14, 36, 18), orig=(-9.2, 4.9, 30.0))
    add("torso", "back_vine_1", (-2.2, 8.2, 23.0), (0.8, 9.6, 35.0), uv_vines, rot=(-10, 0, 0), orig=(-0.7, 8.9, 34.5))
    add("torso", "back_vine_2", (4.0, 7.6, 22.0), (6.6, 8.8, 32.5), uv_vines, rot=(-8, -10, 0), orig=(5.3, 8.2, 32.0))

    # Multi-Layer 3D Star/Octahedral Glowing Wardstone Core (grounded recessed sanctuary seal!)
    add("core_crystal", "core_bezel", (-4.6, -8.8, 24.4), (4.6, -7.2, 33.6), uv_basalt, rot=(8, 45, 0), orig=(0, -8.0, 29.0))
    add("core_crystal", "core_outer_star", (-3.6, -9.4, 25.4), (3.6, -8.2, 32.6), uv_rune, rot=(8, 45, 0), orig=(0, -8.8, 29.0))
    add("core_crystal", "core_inner_star", (-2.5, -9.8, 26.5), (2.5, -8.6, 31.5), uv_rune_hi, rot=(8, 0, 0), orig=(0, -9.2, 29.0))

    # Ancient Ruined Monolith Head: chiseled jawplate, overhanging mossy brow, hanging vines & crown horns!
    add("head", "head_core", (-4.3, -9.6, 34.4), (4.3, -1.8, 42.0), uv_stone, {"north": uv_face, "up": uv_moss_cap}, rot=(10, 0, 0), orig=(0, -5.6, 38.0))
    add("head", "head_jaw", (-3.5, -10.1, 33.2), (3.5, -7.2, 35.6), uv_basalt, rot=(14, 0, 0), orig=(0, -8.6, 34.4))
    add("head", "head_brow", (-5.0, -10.6, 39.4), (5.0, -6.2, 42.0), uv_basalt, {"up": uv_moss_cap}, rot=(18, 0, 0), orig=(0, -8.2, 40.6))
    add("head", "head_horn_l", (3.2, -8.6, 41.0), (5.4, -5.6, 44.8), uv_stone, rot=(-12, -24, 0), orig=(4.2, -7.1, 41.6))
    add("head", "head_horn_r", (-5.4, -8.6, 41.0), (-3.2, -5.6, 44.8), uv_cracked, rot=(-12, 24, 0), orig=(-4.2, -7.1, 41.6))
    add("head", "head_moss_l", (0.2, -9.4, 41.2), (4.8, -2.8, 44.2), uv_moss_cap, rot=(12, -16, 0), orig=(2.4, -6.0, 42.4))
    add("head", "head_vine_l", (3.0, -10.4, 34.0), (4.6, -9.4, 40.2), uv_vines, rot=(8, -6, 0), orig=(3.8, -9.9, 39.8))

    # Asymmetric Ruined Architecture Shoulders (Left: Temple Arch + Broken Columns + Vines; Right: Jagged Cracked Basalt + Magma Spikes)
    add("shoulder_l", "sh_l_armor", (9.6, -5.4, 29.2), (17.4, 4.4, 37.2), uv_relief, {"up": uv_moss_cap}, rot=(6, -18, 0), orig=(11.2, -0.5, 34.2))
    add("shoulder_l", "sh_l_clamp", (9.2, -5.8, 30.8), (17.8, -3.8, 33.4), uv_verd, rot=(6, -18, 0), orig=(11.2, -0.5, 34.2))
    add("shoulder_l", "sh_l_col1", (11.2, -3.6, 36.2), (15.4, 0.8, 41.4), uv_obelisk, {"up": uv_moss_cap}, rot=(6, -20, 0), orig=(13.2, -1.4, 37.0))
    add("shoulder_l", "sh_l_col2", (14.4, 0.2, 35.0), (17.6, 3.8, 39.6), uv_stone, {"up": uv_moss_cap}, rot=(-8, -28, 0), orig=(15.8, 2.0, 36.2))
    add("shoulder_l", "sh_l_vine", (14.8, -5.6, 23.0), (16.8, -4.4, 34.0), uv_vines, rot=(4, -12, 0), orig=(15.8, -5.0, 33.5))

    add("shoulder_r", "sh_r_boulder", (-18.0, -5.6, 28.8), (-9.6, 4.8, 38.2), uv_stone, {"west": uv_magma, "up": uv_moss_cap}, rot=(8, 20, 0), orig=(-11.4, -0.4, 34.6))
    add("shoulder_r", "sh_r_plate", (-18.6, -4.4, 31.2), (-14.8, 3.6, 36.8), uv_verd, rot=(8, 28, 0), orig=(-16.4, -0.4, 34.0))
    add("shoulder_r", "sh_r_spike1", (-16.8, -2.4, 36.8), (-11.6, 2.4, 43.2), uv_magma, rot=(-12, 30, 0), orig=(-14.0, 0, 37.4))
    add("shoulder_r", "sh_r_spike2", (-18.6, 0.4, 34.2), (-14.8, 4.0, 40.4), uv_cracked, rot=(-22, 38, 0), orig=(-16.6, 2.2, 35.4))

    # Left Articulated Stone Claw Arm (thumb + 3 heavy fingers + verdigris bands)
    add("arm_l", "arm_l_upper", (11.2, -3.4, 18.8), (16.2, 2.6, 29.4), uv_basalt, rot=(10, -8, 0), orig=(13.6, -0.4, 28.0))
    add("arm_l", "arm_l_band", (10.8, -3.8, 21.8), (16.6, 3.0, 24.2), uv_verd, rot=(10, -8, 0), orig=(13.6, -0.4, 28.0))
    add("arm_l", "arm_l_forearm", (10.6, -5.6, 10.6), (17.0, 2.4, 19.6), uv_stone, {"north": uv_moss, "east": uv_moss}, rot=(-14, -4, 0), orig=(13.6, -1.6, 19.0))
    add("arm_l", "arm_l_knuckle", (11.0, -6.6, 9.2), (16.6, -1.8, 12.6), uv_verd, rot=(-18, 0, 0), orig=(13.6, -4.2, 10.8))
    add("arm_l", "arm_l_thumb", (10.0, -7.2, 6.4), (12.0, -4.6, 10.2), uv_basalt, rot=(-24, 18, 0), orig=(11.0, -5.8, 9.8))
    for fi, fx in enumerate((11.8, 13.8, 15.8)):
        add("arm_l", f"arm_l_finger_{fi}", (fx - 0.85, -7.6, 5.4), (fx + 0.85, -4.8, 9.8), uv_stone, rot=(-26, -4 * (fi - 1), 0), orig=(fx, -6.0, 9.4))

    # Massive Right Runic Hammer-Fist Arm (bronze wrist chains, magma impact face, 4 bronze knuckle spikes!)
    add("arm_r", "arm_r_upper", (-16.4, -3.4, 18.6), (-11.2, 2.8, 29.0), uv_basalt, rot=(12, 8, 0), orig=(-13.8, -0.4, 28.0))
    add("arm_r", "arm_r_chain", (-17.2, -4.6, 17.6), (-10.6, 3.0, 21.2), uv_br_chain, rot=(-10, 6, 0), orig=(-13.8, -0.8, 19.4))
    add("arm_r", "hammer_fist", (-18.8, -7.4, 6.2), (-10.0, 3.8, 18.8), uv_magma, {"up": uv_verd, "down": uv_basalt}, rot=(-16, 6, 0), orig=(-14.4, -1.8, 18.2))
    add("arm_r", "hammer_bevel_out", (-19.8, -5.8, 8.4), (-16.8, 2.2, 16.8), uv_relief, rot=(-16, 20, 0), orig=(-18.2, -1.8, 12.6))
    add("arm_r", "hammer_bevel_in", (-11.6, -5.8, 9.2), (-9.2, 1.8, 16.0), uv_verd, rot=(-16, -16, 0), orig=(-10.4, -2.0, 12.6))
    for ki, kz in enumerate((7.8, 10.6, 13.4)):
        add("arm_r", f"hammer_spike_{ki}", (-17.6, -9.2, kz - 0.9), (-11.4, -6.8, kz + 0.9), uv_bronze, rot=(-16, 6, 0), orig=(-14.5, -7.6, kz))

    clips = {
        "idle": [
            (1, {"torso": {"rot": (3, 0, 0)}, "core_crystal": {"loc": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "arm_l": {"rot": (-6, 0, 0)}}),
            (19, {"torso": {"loc": (0, 0, -0.5), "rot": (6, 0, 0)}, "core_crystal": {"loc": (0, -0.35, 0)}, "arm_r": {"rot": (-4, 0, 0)}, "arm_l": {"rot": (-3, 0, 0)}}),
            (37, {"torso": {"loc": (0, 0, 0), "rot": (3, 0, 0)}, "core_crystal": {"loc": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "arm_l": {"rot": (-6, 0, 0)}}),
        ],
        "walk": [
            (1, {"pelvis": {"loc": (0, 0, 0), "rot": (0, 0, -4)}, "leg_l": {"rot": (20, 0, 0)}, "leg_r": {"rot": (-20, 0, 0)}, "arm_r": {"rot": (16, 0, 0)}, "arm_l": {"rot": (-16, 0, 0)}}),
            (13, {"pelvis": {"loc": (0, 0, 0.8), "rot": (0, 0, 4)}, "leg_l": {"rot": (-20, 0, 0)}, "leg_r": {"rot": (20, 0, 0)}, "arm_r": {"rot": (-16, 0, 0)}, "arm_l": {"rot": (16, 0, 0)}}),
            (25, {"pelvis": {"loc": (0, 0, 0), "rot": (0, 0, -4)}, "leg_l": {"rot": (20, 0, 0)}, "leg_r": {"rot": (-20, 0, 0)}, "arm_r": {"rot": (16, 0, 0)}, "arm_l": {"rot": (-16, 0, 0)}}),
        ],
        "attack": [
            (1, {"torso": {"rot": (0, 0, 0)}, "shoulder_r": {"rot": (0, 0, 0)}, "shoulder_l": {"rot": (0, 0, 0)}}),
            (10, {"torso": {"rot": (-18, 0, 0)}, "shoulder_r": {"rot": (-115, 0, 0)}, "shoulder_l": {"rot": (-115, 0, 0)}, "core_crystal": {"loc": (0, -0.8, 0)}}),
            (16, {"torso": {"rot": (32, 0, 0), "loc": (0, -1.5, -2.0)}, "shoulder_r": {"rot": (-22, 0, 0)}, "shoulder_l": {"rot": (-22, 0, 0)}, "arm_r": {"rot": (-15, 0, 0)}}),
            (26, {"torso": {"rot": (3, 0, 0), "loc": (0, 0, 0)}, "shoulder_r": {"rot": (0, 0, 0)}, "shoulder_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}}),
        ],
        "hurt": [
            (1, {"torso": {"rot": (0, 0, 0)}}),
            (5, {"torso": {"rot": (-12, 0, -8)}, "head": {"rot": (-14, 0, 10)}, "shoulder_r": {"rot": (-12, 0, -12)}}),
            (12, {"torso": {"rot": (3, 0, 0)}, "head": {"rot": (0, 0, 0)}, "shoulder_r": {"rot": (0, 0, 0)}}),
        ],
        "death": [
            (1, {"root": {"loc": (0, 0, 0)}}),
            (12, {"pelvis": {"loc": (0, 0, -6.0)}, "torso": {"rot": (38, 0, 0)}, "shoulder_r": {"rot": (25, 0, -20)}, "shoulder_l": {"rot": (25, 0, 20)}}),
            (24, {"pelvis": {"loc": (0, 0, -12.0)}, "torso": {"rot": (84, 0, 6)}, "head": {"rot": (18, 0, -10)}, "arm_r": {"rot": (30, 0, -25)}, "arm_l": {"rot": (30, 0, 25)}}),
        ],
    }
    anims = author_animations(arm, clips)
    cam = setup_studio(sc)
    metrics = render_4_views(sc, cam, p, MOB_ROOT / "renders" / cid, cid)

    blend_path = MOB_ROOT / "blender" / f"{cid}.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
    bb_doc = export_angled_bbmodel(arm, bb_path, tex, cid)
    return {
        "mob_id": cid, "tier": "Mini Boss", "archetype": "HEAVY_CONSTRUCT",
        "cuboids": len(bb_doc["elements"]), "bones": len(arm.data.bones), "animations": anims,
        "blend": str(blend_path), "bbmodel": str(bb_path), "texture": str(tex), **metrics,
    }


def main() -> None:
    manifest: list[dict[str, Any]] = []
    for builder in (build_wolf, build_knight, build_colossus):
        sc = clear_scene()
        info = builder(sc)
        manifest.append(info)
        print(f"BUILT_V3 {info['mob_id']}: cuboids={info['cuboids']} bones={info['bones']} px={info['bounds_px']}", flush=True)

    man_path = MOB_ROOT / "manifests" / "world_01_pilot_manifest.json"
    man_path.parent.mkdir(parents=True, exist_ok=True)
    man_path.write_text(json.dumps({"world": "floor_01_valthera", "revision": "v3_high_detail", "pilots": manifest}, indent=2), encoding="utf-8")
    print(f"WROTE_MANIFEST {man_path}", flush=True)


if __name__ == "__main__":
    main()
