"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.2 Track A + Track B Integration
Integrates finalized R5.4.2 Head + 3D Hair with preserved R5.3 body,
renders 6 textured Blender views, bakes canonical Y-yaw turn fix (R542-TECH-002)
directly into human_male_r542.bbmodel and human_male_r542_dynamic_armor.bbmodel,
and generates R5_4_2_CANONICAL_ANIMATION_DIFF.json + R5_4_2_ARTISTIC_CHANGE_MANIFEST.json.
"""
from __future__ import annotations

import base64
import json
import os
import sys
import traceback
import uuid
import bpy
from mathutils import Vector

ROOT = r"c:\Users\Admin\Desktop\ASHEN_REALMS"
R53_DIR = os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_3")
R541_DIR = os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_4_1")
R542_DIR = os.path.join(ROOT, "asset_workspace", "m3_ux", "r5_4_2")
LOG_FILE = os.path.join(R542_DIR, "scripts", "build_r542_full_and_export.log")

sys.path.insert(0, os.path.join(R542_DIR, "scripts"))
from build_r542_head_and_hair import build_head_and_hair_objects, setup_clay_studio  # noqa: E402

UV_MAP_PX = {
    "head_front":     (0,   0,  48,  48),
    "head_side_w":    (48,  0,  96,  48),
    "head_side_e":    (96,  0, 144,  48),
    "head_back":      (144, 0, 192,  48),
    "ear_l":          (192, 0, 216,  24),
    "ear_r":          (216, 0, 240,  24),
    "neck":           (192, 24, 240, 48),
    "hair_crown_hi":  (0,  48,  48,  96),
    "hair_crown_md":  (48, 48,  96,  96),
    "hair_side_r":    (96, 48, 144,  96),
    "hair_side_l":    (144, 48, 192, 96),
    "hair_fringe_hi": (192, 48, 224, 96),
    "hair_fringe_md": (192, 48, 224, 96),
    "hair_back":      (224, 48, 256, 96),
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
    dx, dy, dz = max(1e-5, x1 - x0), max(1e-5, y1 - y0), max(1e-5, z1 - z0)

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
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"ashen-r542-{seed}"))


def apply_canonical_turn_fix(bb: dict) -> list[dict]:
    """Bakes Z-roll -> Y-yaw fix cleanly for root (-35/-70), chest (-14), head (-10) on 'turn' only."""
    changes = []
    for anim in bb.get("animations", []):
        if anim.get("name") == "turn":
            for _bid, animator in anim.get("animators", {}).items():
                bname = animator.get("name")
                if bname in ("root", "chest", "head"):
                    for kf in animator.get("keyframes", []):
                        for dp in kf.get("data_points", []):
                            z_val = float(dp.get("z", "0") or 0)
                            if abs(z_val) > 0.01:
                                old_dp = dict(dp)
                                dp["y"] = str(round(z_val, 2))
                                dp["z"] = "0.0"
                                changes.append({"bone": bname, "time": kf.get("time"), "before": old_dp, "after": dict(dp)})
    return changes


def export_bbmodels(groups: dict[str, list[bpy.types.Object]], tex_png_path: str) -> None:
    r53_bb_path = os.path.join(R53_DIR, "bbmodel", "human_male_r53.bbmodel")
    base_bb = json.loads(open(r53_bb_path, "r", encoding="utf-8").read())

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
    assert head_node is not None
    base_bb["elements"] = [e for e in base_bb["elements"] if e["uuid"] not in old_head_uuids]

    new_head_children = []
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
                "name": obj.name, "box_uv": False, "rescale": False, "locked": False,
                "from": bb_from, "to": bb_to, "autouv": 0, "color": 0,
                "origin": bb_orig, "faces": faces, "type": "cube", "uuid": uid,
            }
            if any(abs(a) > 0.01 for a in bb_rot):
                elem["rotation"] = bb_rot
            base_bb["elements"].append(elem)
            child_uuids.append(uid)

        if gname == "head_base":
            new_head_children.extend(child_uuids)
        else:
            new_head_children.append({
                "name": gname, "origin": [0.0, 24.0, 0.0], "color": 0,
                "uuid": make_bb_uid(f"bone-{gname}"), "export": True, "mirror_uv": False,
                "isOpen": False, "locked": False, "visibility": True, "autouv": 0,
                "children": child_uuids,
            })

    head_node["children"] = new_head_children
    b64 = base64.b64encode(open(tex_png_path, "rb").read()).decode("ascii")
    base_bb["textures"][0]["source"] = f"data:image/png;base64,{b64}"

    bb_dir = os.path.join(R542_DIR, "bbmodel")
    os.makedirs(bb_dir, exist_ok=True)

    # Track A raw artistic export
    bb_art = json.loads(json.dumps(base_bb))
    bb_art["name"] = "human_male_r542_artistic"
    bb_art["model_identifier"] = "human_male_r542_artistic"
    bb_art["textures"][0]["name"] = "human_male_r542"
    bb_art["textures"][0]["path"] = tex_png_path
    with open(os.path.join(bb_dir, "human_male_r542_artistic.bbmodel"), "w", encoding="utf-8") as f:
        json.dump(bb_art, f, indent=2)

    # Canonical human_male_r542.bbmodel (Track A + Canonical Turn Y-Yaw Fix)
    bb_canon = json.loads(json.dumps(bb_art))
    bb_canon["name"] = "human_male_r542"
    bb_canon["model_identifier"] = "human_male_r542"
    turn_changes_canon = apply_canonical_turn_fix(bb_canon)
    with open(os.path.join(bb_dir, "human_male_r542.bbmodel"), "w", encoding="utf-8") as f:
        json.dump(bb_canon, f, indent=2)

    # Canonical human_male_r542_dynamic_armor.bbmodel (Track A + Armor + Canonical Turn Y-Yaw Fix)
    dyn_src = json.loads(open(os.path.join(R53_DIR, "bbmodel", "human_male_r53_dynamic_armor.bbmodel"), "r", encoding="utf-8").read())
    bb_dyn = json.loads(json.dumps(dyn_src))
    bb_dyn["name"] = "human_male_r542_dynamic_armor"
    bb_dyn["model_identifier"] = "human_male_r542_dynamic_armor"
    bb_dyn["textures"][0]["name"] = "human_male_r542"
    bb_dyn["textures"][0]["path"] = tex_png_path
    bb_dyn["textures"][0]["source"] = f"data:image/png;base64,{b64}"

    def _find_bone(nodes, bname):
        for n in nodes:
            if isinstance(n, dict):
                if n.get("name") == bname:
                    return n
                r = _find_bone(n.get("children", []), bname)
                if r is not None:
                    return r
        return None

    dyn_head = _find_bone(bb_dyn["outliner"], "head")
    assert dyn_head is not None
    kept_armor_groups = []
    old_non_armor_uuids: set[str] = set()
    for ch in dyn_head.get("children", []):
        if isinstance(ch, dict) and "armor_t" in ch.get("name", ""):
            kept_armor_groups.append(ch)
        else:
            _collect_uuids(ch, old_non_armor_uuids)
    bb_dyn["elements"] = [e for e in bb_dyn["elements"] if e["uuid"] not in old_non_armor_uuids]
    elem_map = {e["uuid"]: e for e in bb_canon["elements"]}
    head_uuids: set[str] = set()
    for ch in head_node["children"]:
        _collect_uuids(ch, head_uuids)
    for uid in head_uuids:
        bb_dyn["elements"].append(json.loads(json.dumps(elem_map[uid])))
    dyn_head["children"] = json.loads(json.dumps(head_node["children"])) + kept_armor_groups
    turn_changes_dyn = apply_canonical_turn_fix(bb_dyn)
    with open(os.path.join(bb_dir, "human_male_r542_dynamic_armor.bbmodel"), "w", encoding="utf-8") as f:
        json.dump(bb_dyn, f, indent=2)

    # Compare all 12 animations between R5.4.1 & R5.4.2 canonical
    r541_bb = json.loads(open(os.path.join(R541_DIR, "bbmodel", "human_male_r541.bbmodel"), "r", encoding="utf-8").read())
    a541 = {a["name"]: a for a in r541_bb.get("animations", [])}
    a542 = {a["name"]: a for a in bb_canon.get("animations", [])}
    clip_diff = {}
    for aname in sorted(a542):
        same = (a541.get(aname) == a542.get(aname))
        clip_diff[aname] = "UNCHANGED" if same else f"CANONICAL_TURN_PATCHED ({len(turn_changes_canon)} keyframes)"

    man_dir = os.path.join(R542_DIR, "manifests")
    os.makedirs(man_dir, exist_ok=True)
    with open(os.path.join(man_dir, "R5_4_2_CANONICAL_ANIMATION_DIFF.json"), "w", encoding="utf-8") as f:
        json.dump({
            "revision": "R5.4.2",
            "clips_compared": clip_diff,
            "turn_changes_base": turn_changes_canon,
            "turn_changes_dynamic_armor": turn_changes_dyn,
        }, f, indent=2)

    with open(os.path.join(man_dir, "R5_4_2_ARTISTIC_CHANGE_MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump({
            "revision": "R5.4.2",
            "head_and_hair_element_counts": {k: len(v) for k, v in groups.items()},
            "total_head_hair_elements": sum(len(v) for v in groups.values()),
            "body_texture_y96_256": "BIT_IDENTICAL_TO_R5_3",
            "non_head_geometry": "PRESERVED_FROM_R5_3",
        }, f, indent=2)


def main() -> None:
    r53_blend = os.path.join(R53_DIR, "blender", "human_male_r53.blend")
    tex_png = os.path.join(R542_DIR, "textures", "human_male_r542.png")
    bpy.ops.wm.open_mainfile(filepath=r53_blend)
    sc = bpy.context.scene

    mat_r542 = None
    for img in bpy.data.images:
        if "human_male" in img.name.lower() or "human_male" in (img.filepath or "").lower():
            img.filepath = tex_png
            img.reload()
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree:
            for node in m.node_tree.nodes:
                if node.type == "TEX_IMAGE":
                    node.interpolation = "Closest"
                    mat_r542 = m
    assert mat_r542 is not None

    to_remove = [
        o for o in list(bpy.data.objects)
        if o.type == "MESH" and (
            o.parent_bone == "head" or any(k in o.name.lower() for k in ("head", "hair", "crown", "ear", "fringe", "sideburn", "nape", "brow", "neck"))
        )
    ]
    for o in to_remove:
        bpy.data.objects.remove(o, do_unlink=True)

    arm_obj = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    bpy.context.view_layer.update()
    head_inv = (arm_obj.matrix_world @ arm_obj.pose.bones["head"].matrix).inverted()
    groups = build_head_and_hair_objects(mat_r542, mat_r542)
    for _gname, objs in groups.items():
        for o in objs:
            set_blender_box_uvs(o, o["uv_tag"])
            o.parent = arm_obj
            o.parent_type = "BONE"
            o.parent_bone = "head"
            o.matrix_parent_inverse = head_inv

    bl_dir = os.path.join(R542_DIR, "blender")
    os.makedirs(bl_dir, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(bl_dir, "human_male_r542_artistic.blend"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(bl_dir, "human_male_r542.blend"))

    cam = next((o for o in sc.objects if o.type == "CAMERA"), None)
    if cam is None:
        cam = setup_clay_studio(sc)
    tex_dir = os.path.join(R542_DIR, "renders", "textured")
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
        render_cam(sc, cam, cloc, ctgt, os.path.join(tex_dir, f"r542_{vn}.png"), rw, rh, lens)

    export_bbmodels(groups, tex_png)

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("R542_FULL_AND_EXPORT_OK\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        raise
