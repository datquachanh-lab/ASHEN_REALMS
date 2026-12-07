"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R5
Reusable Blender 5.3.0 -> Blockbench .bbmodel (4.10 / bedrock) Exporter
=======================================================================
Exports a rigged Blender Armature + bone-parented cuboid meshes + 128x128 PNG
texture + Blender Actions (channelbag API) into a valid Blockbench .bbmodel
file compatible with Blockbench 4.10+ / 5.2.4 and BetterModel 2.2.0.

Usage (module):
    from export_r5_bbmodel import export_rigged_character_to_bbmodel
    export_rigged_character_to_bbmodel(armature_obj, out_bbmodel, tex_png, model_name)

Usage (CLI):
    blender-launcher.exe -b <file.blend> --python export_r5_bbmodel.py -- \
        --armature HumanMale_Rig --tex path/to/tex.png --out path/to/out.bbmodel --name human_male
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import sys
import uuid
from typing import Any

import bpy
from mathutils import Vector

PX = 0.0625  # 1 Minecraft pixel = 1/16 block = 0.0625 m


def blender_to_mc_pos(pt_m: Vector | tuple[float, float, float]) -> list[float]:
    """Convert Blender Z-up meters (X, Y_depth, Z_up) -> MC/Blockbench Y-up pixels (X, Y_up, Z_depth)."""
    return [
        round(float(pt_m[0]) / PX, 4),
        round(float(pt_m[2]) / PX, 4),
        round(float(pt_m[1]) / PX, 4),
    ]


def blender_to_mc_rot_deg(rot_rad: tuple[float, float, float]) -> list[float]:
    """Convert Blender Z-up Euler XYZ radians -> Blockbench Y-up Euler XYZ degrees."""
    rx = math.degrees(rot_rad[0])
    ry = math.degrees(rot_rad[2])
    rz = math.degrees(rot_rad[1])
    return [round(rx, 3), round(ry, 3), round(rz, 3)]


def _extract_cuboid_from_mesh(obj: bpy.types.Object, tex_w: int, tex_h: int) -> dict[str, Any] | None:
    """
    Extract axis-aligned cuboid bounds (in world-space MC pixels) and per-face UVs
    from a bone-parented cuboid mesh object.
    """
    if obj.type != "MESH" or not obj.data or len(obj.data.vertices) == 0:
        return None

    mw = obj.matrix_world
    world_verts = [mw @ v.co for v in obj.data.vertices]
    xs = [v.x for v in world_verts]
    ys = [v.y for v in world_verts]
    zs = [v.z for v in world_verts]

    p_min = blender_to_mc_pos((min(xs), min(ys), min(zs)))
    p_max = blender_to_mc_pos((max(xs), max(ys), max(zs)))

    mc_from = [min(p_min[0], p_max[0]), min(p_min[1], p_max[1]), min(p_min[2], p_max[2])]
    mc_to = [max(p_min[0], p_max[0]), max(p_min[1], p_max[1]), max(p_min[2], p_max[2])]

    # Compute UV bounding rect from UVMap (Blender UV Y=0 is bottom, Blockbench UV Y=0 is top)
    uv_layer = obj.data.uv_layers.active
    u0, v0, u1, v1 = 0.0, 0.0, float(tex_w), float(tex_h)
    if uv_layer and len(uv_layer.data) > 0:
        us = [d.uv[0] * tex_w for d in uv_layer.data]
        vs = [(1.0 - d.uv[1]) * tex_h for d in uv_layer.data]
        u0 = round(min(us), 3)
        v0 = round(min(vs), 3)
        u1 = round(max(us), 3)
        v1 = round(max(vs), 3)

    # Per-face UVs (support face-specific UV if polygons have distinct UVs, else shared rect)
    faces: dict[str, dict[str, Any]] = {}
    if uv_layer and len(obj.data.polygons) == 6:
        for poly in obj.data.polygons:
            n_world = (mw.to_3x3() @ poly.normal).normalized()
            # Map Blender world normal -> Blockbench face name
            ax = [(abs(n_world.x), "x", n_world.x),
                  (abs(n_world.y), "y", n_world.y),
                  (abs(n_world.z), "z", n_world.z)]
            ax.sort(key=lambda t: t[0], reverse=True)
            dom_axis, dom_sign = ax[0][1], ax[0][2]
            if dom_axis == "x":
                fname = "east" if dom_sign > 0 else "west"
            elif dom_axis == "y":
                fname = "south" if dom_sign > 0 else "north"
            else:
                fname = "up" if dom_sign > 0 else "down"

            pus = [uv_layer.data[li].uv[0] * tex_w for li in poly.loop_indices]
            pvs = [(1.0 - uv_layer.data[li].uv[1]) * tex_h for li in poly.loop_indices]
            faces[fname] = {
                "uv": [round(min(pus), 3), round(min(pvs), 3), round(max(pus), 3), round(max(pvs), 3)],
                "texture": 0,
            }

    for fname in ("north", "east", "south", "west", "up", "down"):
        if fname not in faces:
            faces[fname] = {"uv": [u0, v0, u1, v1], "texture": 0}

    return {
        "name": obj.name,
        "from": mc_from,
        "to": mc_to,
        "faces": faces,
        "bone": obj.parent_bone if obj.parent_type == "BONE" and obj.parent_bone else "root",
    }


def _iter_action_fcurves(action: bpy.types.Action):
    """Yield all FCurves from a Blender 5.3+ Action (layers -> strips -> channelbags)."""
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in getattr(layer, "strips", ()):
                for cb in getattr(strip, "channelbags", ()):
                    for fc in getattr(cb, "fcurves", ()):
                        yield fc
    elif hasattr(action, "fcurves"):
        for fc in action.fcurves:
            yield fc


def _extract_animations_from_armature(
    armature_obj: bpy.types.Object,
    bone_uuids: dict[str, str],
    fps: float = 24.0,
) -> list[dict[str, Any]]:
    """
    Extract all Blender Actions targeting this armature into Blockbench 4.10 animations.
    Expects Actions named '<model_prefix>|<anim_name>' or '<anim_name>' with fake_user or active.
    """
    anims_out: list[dict[str, Any]] = []
    prefix = f"{armature_obj.name}|"

    loop_anims = {"idle", "walk", "run", "fall", "sneak"}

    for act in bpy.data.actions:
        if act.name.startswith(prefix):
            anim_name = act.name[len(prefix):]
        elif act.get("r5_anim_owner") == armature_obj.name:
            anim_name = act.get("r5_anim_name", act.name)
        else:
            continue

        # Collect keyframes per bone -> channel -> frame -> [x, y, z]
        bone_chan_frames: dict[str, dict[str, dict[float, list[float]]]] = {}
        max_frame = 1.0

        for fc in _iter_action_fcurves(act):
            dp = fc.data_path
            if not dp.startswith('pose.bones["'):
                continue
            rest = dp[len('pose.bones["'):]
            bname, _, prop = rest.partition('"].')
            if bname not in bone_uuids:
                continue

            if prop == "rotation_euler":
                channel = "rotation"
            elif prop == "location":
                channel = "position"
            elif prop == "scale":
                channel = "scale"
            else:
                continue

            idx = fc.array_index
            if idx not in (0, 1, 2):
                continue

            for kp in fc.keyframe_points:
                fr = float(kp.co[0])
                max_frame = max(max_frame, fr)
                b_dict = bone_chan_frames.setdefault(bname, {})
                c_dict = b_dict.setdefault(channel, {})
                vec = c_dict.setdefault(fr, [0.0, 0.0, 0.0] if channel != "scale" else [1.0, 1.0, 1.0])
                vec[idx] = float(kp.co[1])

        length_sec = round(max(0.25, (max_frame - 1.0) / fps), 4)
        animators: dict[str, Any] = {}

        for bname, chans in bone_chan_frames.items():
            buuid = bone_uuids[bname]
            kfs: list[dict[str, Any]] = []
            for channel, frames_map in chans.items():
                for fr in sorted(frames_map.keys()):
                    t_sec = round(max(0.0, (fr - 1.0) / fps), 4)
                    raw = frames_map[fr]
                    if channel == "rotation":
                        val = blender_to_mc_rot_deg(tuple(raw))
                    elif channel == "position":
                        val = blender_to_mc_pos(tuple(raw))
                    else:
                        val = [round(raw[0], 4), round(raw[2], 4), round(raw[1], 4)]

                    kuuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{armature_obj.name}_{anim_name}_{bname}_{channel}_{t_sec}"))
                    kfs.append({
                        "channel": channel,
                        "data_points": [{"x": str(val[0]), "y": str(val[1]), "z": str(val[2])}],
                        "uuid": kuuid,
                        "time": t_sec,
                        "color": -1,
                        "interpolation": "linear",
                    })
            if kfs:
                animators[buuid] = {
                    "name": bname,
                    "type": "bone",
                    "keyframes": kfs,
                }

        auuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{armature_obj.name}_anim_{anim_name}"))
        loop_mode = "loop" if anim_name in loop_anims else ("hold" if anim_name in {"jump", "defeat"} else "once")
        anims_out.append({
            "uuid": auuid,
            "name": anim_name,
            "loop": loop_mode,
            "override": False,
            "length": length_sec,
            "snapping": int(fps),
            "selected": False,
            "anim_time_update": "",
            "blend_weight": "",
            "start_delay": "",
            "loop_delay": "",
            "animators": animators,
        })

    return anims_out


def export_rigged_character_to_bbmodel(
    armature_obj: bpy.types.Object,
    out_bbmodel_path: str,
    tex_png_path: str,
    model_name: str,
    tex_w: int = 128,
    tex_h: int = 128,
    fps: float = 24.0,
) -> dict[str, Any]:
    """Export a Blender 5.3.0 rigged character Armature + child meshes + Actions to .bbmodel 4.10."""
    # Ensure rest pose (frame 1 / cleared pose) while extracting rest geometry
    saved_action = armature_obj.animation_data.action if armature_obj.animation_data else None
    if armature_obj.animation_data:
        armature_obj.animation_data.action = None
    for pb in armature_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()

    # 1. Build bone nodes from Armature bones
    bone_nodes: dict[str, dict[str, Any]] = {}
    bone_uuids: dict[str, str] = {}
    bone_origins_mc: dict[str, list[float]] = {}

    arm_mw = armature_obj.matrix_world
    for bone in armature_obj.data.bones:
        buuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_bone_{bone.name}"))
        bone_uuids[bone.name] = buuid
        origin_mc = blender_to_mc_pos(arm_mw @ bone.head_local)
        bone_origins_mc[bone.name] = origin_mc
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

    # 2. Extract cuboid elements from child meshes
    elements: list[dict[str, Any]] = []
    for child in sorted(armature_obj.children, key=lambda o: o.name):
        if child.type != "MESH":
            continue
        cub = _extract_cuboid_from_mesh(child, tex_w, tex_h)
        if not cub:
            continue
        bname = cub["bone"] if cub["bone"] in bone_nodes else "root"
        euuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_elem_{cub['name']}"))
        elements.append({
            "name": cub["name"],
            "box_uv": False,
            "rescale": False,
            "locked": False,
            "from": cub["from"],
            "to": cub["to"],
            "autouv": 0,
            "color": 0,
            "origin": bone_origins_mc.get(bname, [0.0, 0.0, 0.0]),
            "faces": cub["faces"],
            "type": "cube",
            "uuid": euuid,
        })
        bone_nodes[bname]["children"].append(euuid)

    # 3. Assemble hierarchical outliner
    root_outliner: list[dict[str, Any]] = []
    for bone in armature_obj.data.bones:
        if bone.parent and bone.parent.name in bone_nodes:
            bone_nodes[bone.parent.name]["children"].append(bone_nodes[bone.name])
        else:
            root_outliner.append(bone_nodes[bone.name])

    # 4. Extract animations
    animations = _extract_animations_from_armature(armature_obj, bone_uuids, fps=fps)

    # Restore saved action
    if armature_obj.animation_data and saved_action:
        armature_obj.animation_data.action = saved_action

    # 5. Embed base64 PNG texture
    with open(tex_png_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    tex_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_tex_0"))

    bb_doc = {
        "meta": {
            "format_version": "4.10",
            "model_format": "bedrock",
            "box_uv": False,
        },
        "name": model_name,
        "model_identifier": model_name,
        "visible_box": [1.5, 2.5, 0],
        "variable_placeholders": "",
        "variable_placeholder_buttons": [],
        "timeline_setups": [],
        "unhandled_root_fields": {},
        "resolution": {"width": tex_w, "height": tex_h},
        "elements": elements,
        "outliner": root_outliner,
        "textures": [
            {
                "path": os.path.basename(tex_png_path),
                "name": os.path.basename(tex_png_path),
                "folder": "",
                "namespace": "",
                "id": "0",
                "width": tex_w,
                "height": tex_h,
                "uv_width": tex_w,
                "uv_height": tex_h,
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
                "relative_path": os.path.basename(tex_png_path),
                "source": f"data:image/png;base64,{b64}",
            }
        ],
        "animations": animations,
    }

    os.makedirs(os.path.dirname(os.path.abspath(out_bbmodel_path)), exist_ok=True)
    with open(out_bbmodel_path, "w", encoding="utf-8") as f:
        json.dump(bb_doc, f, indent=2)

    return bb_doc


def _main_cli():
    argv = sys.argv
    if "--" not in argv:
        return
    args_list = argv[argv.index("--") + 1:]
    parser = argparse.ArgumentParser(description="Export Blender 5.3 rigged character to .bbmodel 4.10")
    parser.add_argument("--armature", required=True, help="Armature object name")
    parser.add_argument("--tex", required=True, help="Path to 128x128 PNG texture")
    parser.add_argument("--out", required=True, help="Output .bbmodel path")
    parser.add_argument("--name", required=True, help="Model identifier")
    args = parser.parse_args(args_list)

    arm = bpy.data.objects.get(args.armature)
    if not arm or arm.type != "ARMATURE":
        raise RuntimeError(f"Armature not found: {args.armature}")

    doc = export_rigged_character_to_bbmodel(arm, args.out, args.tex, args.name)
    print(f"Exported {args.out}: {len(doc['elements'])} elements, {len(doc['animations'])} animations")


if __name__ == "__main__":
    _main_cli()
