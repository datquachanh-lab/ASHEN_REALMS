"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4 Phase 7 & 8
Integrates the new R5.4 Head + 41-cluster Layered 3D Hair with the preserved R5.3 Human Male body,
renders textured Blender views, and exports:
  - human_male_r54.blend
  - human_male_r54.bbmodel (preserved R5.3 body + 12 anims)
  - human_male_r54_turn_hotfix.bbmodel (separately versioned Y-yaw turn fix per §20)
  - human_male_r54_dynamic_armor.bbmodel (TogglePart T1/T7 helmet compatibility per §15)
"""
from __future__ import annotations

import base64
import json
import math
import os
import sys
import traceback
import uuid
import bpy
from mathutils import Euler, Vector

ROOT = r"c:\Users\Admin\Desktop\ASHEN_REALMS"
R53_DIR = os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_3")
R54_DIR = os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_4")
LOG_FILE = os.path.join(R54_DIR, "scripts", "build_r54_full_and_export.log")

sys.path.insert(0, os.path.join(R54_DIR, "scripts"))
from build_r54_head_and_hair import build_head_and_hair_objects, setup_clay_studio, PX  # noqa: E402

UV_MAP_PX = {
    "head_front":   (0,   0,  48,  48),
    "head_side_w":  (48,  0,  96,  48),
    "head_side_e":  (96,  0, 144,  48),
    "head_back":    (144, 0, 192,  48),
    "ear_l":        (192, 0, 216,  24),
    "ear_r":        (216, 0, 240,  24),
    "neck":         (192, 24, 240, 48),
    "hair_crown_hi":(0,  48,  48,  96),
    "hair_crown_md":(48, 48,  96,  96),
    "hair_side_r":  (96, 48, 144,  96),
    "hair_side_l":  (144, 48, 192, 96),
    "hair_fringe_hi":(192, 48, 224, 96),
    "hair_fringe_md":(192, 48, 224, 96),
    "hair_back":    (224, 48, 256, 96),
}


def set_blender_box_uvs(obj: bpy.types.Object, uv_tag: str) -> None:
    mesh = obj.data
    uv_layer = mesh.uv_layers.active or mesh.uv_layers.new(name="UVMap")
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    z0, z1 = min(zs), max(zs)
    dx = max(1e-5, x1 - x0)
    dy = max(1e-5, y1 - y0)
    dz = max(1e-5, z1 - z0)

    for poly in mesh.polygons:
        n = poly.normal
        if uv_tag == "head":
            if n.y < -0.5:
                rect = UV_MAP_PX["head_front"]
            elif n.y > 0.5:
                rect = UV_MAP_PX["head_back"]
            elif n.x < -0.5:
                rect = UV_MAP_PX["head_side_w"]
            elif n.x > 0.5:
                rect = UV_MAP_PX["head_side_e"]
            else:
                rect = UV_MAP_PX["hair_crown_md"]
        else:
            rect = UV_MAP_PX.get(uv_tag, UV_MAP_PX["hair_crown_md"])

        u0, v0 = rect[0] / 256.0, 1.0 - rect[3] / 256.0
        u1, v1 = rect[2] / 256.0, 1.0 - rect[1] / 256.0

        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if abs(n.y) >= 0.5:
                tu = (co.x - x0) / dx if n.y < 0 else (x1 - co.x) / dx
                tv = (co.z - z0) / dz
            elif abs(n.x) >= 0.5:
                tu = (y1 - co.y) / dy if n.x < 0 else (co.y - y0) / dy
                tv = (co.z - z0) / dz
            else:
                tu = (co.x - x0) / dx
                tv = (co.y - y0) / dy
            uv_layer.data[li].uv = (u0 + tu * (u1 - u0), v0 + tv * (v1 - v0))


def render_cam(sc: bpy.types.Scene, cam: bpy.types.Object, loc: tuple[float, float, float], tgt: tuple[float, float, float], out_png: str, rw: int = 1200, rh: int = 1200, lens: float = 55.0) -> None:
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x = rw
    sc.render.resolution_y = rh
    sc.render.filepath = out_png
    bpy.ops.render.render(write_still=True)


def make_bb_uid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"ashen-r54-{seed}"))


def export_bbmodel(groups: dict[str, list[bpy.types.Object]], tex_png_path: str) -> None:
    r53_bb_path = os.path.join(R53_DIR, "bbmodel", "human_male_r53.bbmodel")
    base_bb = json.loads(open(r53_bb_path, "r", encoding="utf-8").read())

    # Collect old head element UUIDs to strip from base_bb["elements"] & base_bb["outliner"]
    def _collect_uuids(node, out_set: set[str]) -> None:
        if isinstance(node, str):
            out_set.add(node)
        elif isinstance(node, dict):
            for ch in node.get("children", []):
                _collect_uuids(ch, out_set)

    old_head_uuids: set[str] = set()
    def _find_and_strip_head(nodes):
        for n in nodes:
            if isinstance(n, dict):
                if n.get("name") == "head":
                    _collect_uuids(n, old_head_uuids)
                    return n
                res = _find_and_strip_head(n.get("children", []))
                if res is not None:
                    return res
        return None

    head_node = _find_and_strip_head(base_bb["outliner"])
    assert head_node is not None, "Could not locate 'head' bone in human_male_r53.bbmodel"
    base_bb["elements"] = [e for e in base_bb["elements"] if e["uuid"] not in old_head_uuids]

    new_head_children = []
    # Keep head_base cuboids directly inside 'head', and put hair groups as child bones under 'head'
    # so BetterModel renders tilted cuboids cleanly and supports TogglePart helmet hiding!
    group_order = ["head_base", "hair_crown", "hair_fringe", "hair_side_r", "hair_side_l", "hair_back"]
    for gname in group_order:
        child_uuids = []
        for obj in groups[gname]:
            x0, y0, z0, x1, y1, z1 = obj["mc_box"]
            rx, ry, rz = obj["mc_rot"]
            ox, oy, oz = obj["mc_origin"]
            utag = obj["uv_tag"]

            bb_from = [round(-x1, 4), round(z0, 4), round(y0, 4)]
            bb_to   = [round(-x0, 4), round(z1, 4), round(y1, 4)]
            bb_orig = [round(-ox, 4), round(oz, 4), round(oy, 4)]
            bb_rot  = [round(rx, 4), round(rz, 4), round(-ry, 4)]

            def _uv(r):
                return {"uv": [float(r[0]), float(r[1]), float(r[2]), float(r[3])], "texture": 0}

            if utag == "head":
                faces = {
                    "north": _uv(UV_MAP_PX["head_front"]),
                    "south": _uv(UV_MAP_PX["head_back"]),
                    "east":  _uv(UV_MAP_PX["head_side_w"]),
                    "west":  _uv(UV_MAP_PX["head_side_e"]),
                    "up":    _uv(UV_MAP_PX["hair_crown_md"]),
                    "down":  _uv(UV_MAP_PX["neck"]),
                }
            else:
                r = UV_MAP_PX.get(utag, UV_MAP_PX["hair_crown_md"])
                faces = {f: _uv(r) for f in ("north", "east", "south", "west", "up", "down")}

            uid = make_bb_uid(obj.name)
            elem = {
                "name": obj.name,
                "box_uv": False,
                "rescale": False,
                "locked": False,
                "from": bb_from,
                "to": bb_to,
                "autouv": 0,
                "color": 0,
                "origin": bb_orig,
                "faces": faces,
                "type": "cube",
                "uuid": uid,
            }
            if any(abs(a) > 0.01 for a in bb_rot):
                elem["rotation"] = bb_rot
            base_bb["elements"].append(elem)
            child_uuids.append(uid)

        if gname == "head_base":
            new_head_children.extend(child_uuids)
        else:
            new_head_children.append({
                "name": gname,
                "origin": [0.0, 24.0, 0.0],
                "color": 0,
                "uuid": make_bb_uid(f"bone-{gname}"),
                "export": True,
                "mirror_uv": False,
                "isOpen": False,
                "locked": False,
                "visibility": True,
                "autouv": 0,
                "children": child_uuids,
            })

    head_node["children"] = new_head_children

    # Update texture to human_male_r54.png
    b64 = base64.b64encode(open(tex_png_path, "rb").read()).decode("ascii")
    base_bb["name"] = "human_male_r54"
    base_bb["model_identifier"] = "human_male_r54"
    base_bb["textures"][0]["name"] = "human_male_r54"
    base_bb["textures"][0]["path"] = tex_png_path
    base_bb["textures"][0]["source"] = f"data:image/png;base64,{b64}"

    bb_dir = os.path.join(R54_DIR, "bbmodel")
    os.makedirs(bb_dir, exist_ok=True)
    with open(os.path.join(bb_dir, "human_male_r54.bbmodel"), "w", encoding="utf-8") as f:
        json.dump(base_bb, f, indent=2)

    # §20 Separately versioned turn animation hotfix (fixes Blender Z-roll -> Blockbench Y-yaw)
    bb_hotfix = json.loads(json.dumps(base_bb))
    bb_hotfix["name"] = "human_male_r54_turn_hotfix"
    bb_hotfix["model_identifier"] = "human_male_r54_turn_hotfix"
    for anim in bb_hotfix.get("animations", []):
        if anim.get("name") == "turn":
            for _bid, animator in anim.get("animators", {}).items():
                if animator.get("name") == "root":
                    for kf in animator.get("keyframes", []):
                        for dp in kf.get("data_points", []):
                            z_val = float(dp.get("z", "0") or 0)
                            dp["y"] = str(round(z_val * 1.25, 2))
                            dp["z"] = "0.0"
                elif animator.get("name") == "chest":
                    for kf in animator.get("keyframes", []):
                        for dp in kf.get("data_points", []):
                            z_val = float(dp.get("z", "0") or 0)
                            dp["y"] = str(round(z_val, 2))
                            dp["z"] = "0.0"
    with open(os.path.join(bb_dir, "human_male_r54_turn_hotfix.bbmodel"), "w", encoding="utf-8") as f:
        json.dump(bb_hotfix, f, indent=2)

    # §15 Dynamic armor T1/T7 helmet compatibility variant (clones T1/T7 armor elements from r53_dynamic_armor)
    dyn_src = json.loads(open(os.path.join(R53_DIR, "bbmodel", "human_male_r53_dynamic_armor.bbmodel"), "r", encoding="utf-8").read())
    bb_dyn = json.loads(json.dumps(base_bb))
    bb_dyn["name"] = "human_male_r54_dynamic_armor"
    bb_dyn["model_identifier"] = "human_male_r54_dynamic_armor"
    armor_elems = [e for e in dyn_src["elements"] if "armor_t" in e.get("name", "")]
    for ae in armor_elems:
        bb_dyn["elements"].append(ae)
    # Attach armor_t1_helmet & armor_t7_helmet groups to head
    def _find_bone(nodes, bname):
        for n in nodes:
            if isinstance(n, dict):
                if n.get("name") == bname:
                    return n
                r = _find_bone(n.get("children", []), bname)
                if r is not None:
                    return r
        return None
    src_head = _find_bone(dyn_src["outliner"], "head")
    dst_head = _find_bone(bb_dyn["outliner"], "head")
    if src_head and dst_head:
        for ch in src_head.get("children", []):
            if isinstance(ch, dict) and "armor_t" in ch.get("name", ""):
                dst_head["children"].append(ch)
    with open(os.path.join(bb_dir, "human_male_r54_dynamic_armor.bbmodel"), "w", encoding="utf-8") as f:
        json.dump(bb_dyn, f, indent=2)


def main() -> None:
    r53_blend = os.path.join(R53_DIR, "blender", "human_male_r53.blend")
    tex_png = os.path.join(R54_DIR, "textures", "human_male_r54.png")
    bpy.ops.wm.open_mainfile(filepath=r53_blend)
    sc = bpy.context.scene

    # Update all existing materials to human_male_r54.png (body region y=96..256 is identical!)
    mat_r54 = None
    for img in bpy.data.images:
        if "human_male" in img.name.lower() or "human_male" in (img.filepath or "").lower():
            img.filepath = tex_png
            img.reload()
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree:
            for node in m.node_tree.nodes:
                if node.type == "TEX_IMAGE":
                    node.interpolation = "Closest"
                    mat_r54 = m
    assert mat_r54 is not None, "Could not find textured material in human_male_r53.blend"

    # Remove ONLY old R5.3 head/hair/ear/neck/crown objects (preserve body/armor/cape/rig!)
    to_remove = [
        o for o in list(bpy.data.objects)
        if o.type == "MESH" and (
            o.parent_bone == "head" or any(k in o.name.lower() for k in ("head", "hair", "crown", "ear", "fringe", "sideburn", "nape", "brow", "neck"))
        )
    ]
    for o in to_remove:
        bpy.data.objects.remove(o, do_unlink=True)

    # Build new R5.4 head & layered 3D hair, apply UVs, and parent to armature 'head' bone cleanly
    arm_obj = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    bpy.context.view_layer.update()
    head_bone_world = arm_obj.matrix_world @ arm_obj.pose.bones["head"].matrix
    head_inv = head_bone_world.inverted()
    groups = build_head_and_hair_objects(mat_r54, mat_r54)
    for gname, objs in groups.items():
        for o in objs:
            set_blender_box_uvs(o, o["uv_tag"])
            o.parent = arm_obj
            o.parent_type = "BONE"
            o.parent_bone = "head"
            o.matrix_parent_inverse = head_inv

    os.makedirs(os.path.join(R54_DIR, "blender"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(R54_DIR, "blender", "human_male_r54.blend"))

    # Render textured Blender views
    cam = next((o for o in sc.objects if o.type == "CAMERA"), None)
    if cam is None:
        cam = setup_clay_studio(sc)
    tex_dir = os.path.join(R54_DIR, "renders", "textured")
    os.makedirs(tex_dir, exist_ok=True)
    views = [
        ("front_face",    (0.0,  -1.95, 1.82), (0.0, 0.0, 1.80), 1200, 1200, 55.0),
        ("three_quarter", (1.35, -1.55, 2.02), (0.0, 0.0, 1.80), 1200, 1200, 55.0),
        ("right_side",    (-2.05, 0.05, 1.82), (0.0, 0.0, 1.80), 1200, 1200, 55.0),
        ("left_side",     (2.05,  0.05, 1.82), (0.0, 0.0, 1.80), 1200, 1200, 55.0),
        ("back",          (0.0,   2.05, 1.82), (0.0, 0.0, 1.80), 1200, 1200, 55.0),
        ("fullbody_3q",   (2.35, -2.75, 1.85), (0.0, 0.0, 1.08), 1200, 1400, 52.0),
    ]
    for vn, cloc, ctgt, rw, rh, lens in views:
        render_cam(sc, cam, cloc, ctgt, os.path.join(tex_dir, f"r54_{vn}.png"), rw, rh, lens)

    # Export .bbmodel variants
    export_bbmodel(groups, tex_png)

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("R54_FULL_AND_EXPORT_OK\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        raise
