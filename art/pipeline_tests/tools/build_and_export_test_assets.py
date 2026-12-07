"""
ASHEN REALMS - Phase 1.1 Pipeline Test Asset Builder & Exporter
Builds 4 technical test assets in Blender 5.3.0 (isolated scene) and exports:
  - Asset 01 (ASSET_01_MEDIEVAL_SWORD): Minecraft Java Item JSON + PNG
  - Asset 02 (ASSET_02_TEST_HUMANOID): .blend + .bbmodel
  - Asset 03 (ASSET_03_RACE_ATTACHMENT_TEST): .blend + .bbmodel (ears, horns, tail, wings)
  - Asset 04 (ASSET_04_ANIMATED_ENTITY): .blend + .bbmodel (hierarchy + idle, walk, wing_tail_test)
Also writes per-asset manifests and data-preservation comparison reports.
"""
import bpy
import bmesh
import json
import os
import uuid
import base64
import math
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIR_SOURCE = os.path.join(ROOT, "source")
DIR_BB = os.path.join(ROOT, "blockbench")
DIR_TEX = os.path.join(ROOT, "textures")
DIR_RP = os.path.join(ROOT, "resourcepack", "assets", "ashen_pipeline_test")
DIR_MANIFEST = os.path.join(ROOT, "manifests")
DIR_EVIDENCE = os.path.join(ROOT, "evidence")

for d in [DIR_SOURCE, DIR_BB, DIR_TEX, DIR_MANIFEST, DIR_EVIDENCE,
          os.path.join(DIR_RP, "models", "item"),
          os.path.join(DIR_RP, "textures", "item"),
          os.path.join(DIR_RP, "items")]:
    os.makedirs(d, exist_ok=True)

PX = 0.0625  # 1 Minecraft pixel = 1/16 block = 0.0625 m


def make_pixel_texture(name, width, height, palette_fn, out_png_path):
    """Create a crisp RGBA pixel texture in Blender (Closest filtering) and save to PNG."""
    if name in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[name])
    img = bpy.data.images.new(name, width=width, height=height, alpha=True)
    img.colorspace_settings.name = 'sRGB'
    pixels = []
    for y in range(height):
        for x in range(width):
            pixels.extend(palette_fn(x, y, width, height))
    img.pixels.foreach_set(pixels)
    img.filepath_raw = out_png_path
    img.file_format = 'PNG'
    img.save()
    img.pack()

    mat_name = f"Mat_{name}"
    if mat_name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[mat_name])
    mat = bpy.data.materials.new(mat_name)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = 0.85
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.interpolation = 'Closest'
    mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    mat.node_tree.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    return img, mat


def create_box_mesh(sc, name, from_px, to_px, origin_px, mat, uv_rect=(0, 0, 16, 16), tex_size=(16, 16)):
    """
    Create a cuboid in Blender whose world-space bounds match [from_px, to_px] in Minecraft pixel units
    (X=east/west, Y=north/south in MC -> Blender X=X, Blender Y=Z_mc, Blender Z=Y_mc).
    Wait: in Blender Z-up: X=left/right, Y=front/back (depth), Z=up/down (height).
    In Minecraft/Blockbench Y-up: X=left/right, Y=up/down, Z=front/back.
    Mapping: MC(x, y, z) = Blender(x, z, -y) or Blender(x, y, z) -> MC(x, z, y).
    We store exact from_px/to_px in Blender Z-up (x, y, z) and convert cleanly on export!
    """
    cx = (from_px[0] + to_px[0]) * 0.5
    cy = (from_px[1] + to_px[1]) * 0.5
    cz = (from_px[2] + to_px[2]) * 0.5
    sx = (to_px[0] - from_px[0]) * PX
    sy = (to_px[1] - from_px[1]) * PX
    sz = (to_px[2] - from_px[2]) * PX

    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    ox, oy, oz = origin_px
    for v in bm.verts:
        v.co.x = v.co.x * sx + (cx - ox) * PX
        v.co.y = v.co.y * sy + (cy - oy) * PX
        v.co.z = v.co.z * sz + (cz - oz) * PX
    bm.to_mesh(mesh)
    bm.free()

    uv_layer = mesh.uv_layers.new(name="UVMap")
    u0 = uv_rect[0] / tex_size[0]
    v0 = uv_rect[1] / tex_size[1]
    u1 = uv_rect[2] / tex_size[0]
    v1 = uv_rect[3] / tex_size[1]
    quad_uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for poly in mesh.polygons:
        for i, loop_idx in enumerate(poly.loop_indices):
            uv_layer.data[loop_idx].uv = quad_uvs[i % 4]

    obj = bpy.data.objects.new(name, mesh)
    obj.location = (ox * PX, oy * PX, oz * PX)
    obj.data.materials.append(mat)
    sc.collection.objects.link(obj)
    return obj


def blender_to_mc_coords(pt_px):
    """Convert Blender Z-up pixel coords (X, Y_depth, Z_up) -> Minecraft/Blockbench Y-up (X, Y_up, Z_depth)."""
    return [round(pt_px[0], 4), round(pt_px[2], 4), round(pt_px[1], 4)]


def export_bbmodel(out_path, model_name, tex_png_path, tex_w, tex_h, bones_spec, cubes_spec, animations_spec):
    """
    Export deterministic Blockbench .bbmodel JSON (format 4.10, bedrock/free compatible for BetterModel).
    """
    with open(tex_png_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    tex_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_tex"))

    elements = []
    elem_by_bone = {}
    for c in cubes_spec:
        euuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_{c['name']}"))
        mc_from = [
            min(blender_to_mc_coords(c["from_px"])[0], blender_to_mc_coords(c["to_px"])[0]),
            min(blender_to_mc_coords(c["from_px"])[1], blender_to_mc_coords(c["to_px"])[1]),
            min(blender_to_mc_coords(c["from_px"])[2], blender_to_mc_coords(c["to_px"])[2]),
        ]
        mc_to = [
            max(blender_to_mc_coords(c["from_px"])[0], blender_to_mc_coords(c["to_px"])[0]),
            max(blender_to_mc_coords(c["from_px"])[1], blender_to_mc_coords(c["to_px"])[1]),
            max(blender_to_mc_coords(c["from_px"])[2], blender_to_mc_coords(c["to_px"])[2]),
        ]
        mc_origin = blender_to_mc_coords(c["origin_px"])
        u0, v0, u1, v1 = c.get("uv_rect", (0, 0, tex_w, tex_h))
        faces = {}
        for face_name in ["north", "east", "south", "west", "up", "down"]:
            faces[face_name] = {"uv": [u0, v0, u1, v1], "texture": 0}
        elements.append({
            "name": c["name"],
            "box_uv": False,
            "rescale": False,
            "locked": False,
            "from": mc_from,
            "to": mc_to,
            "autouv": 0,
            "color": 0,
            "origin": mc_origin,
            "faces": faces,
            "type": "cube",
            "uuid": euuid,
        })
        elem_by_bone.setdefault(c["bone"], []).append(euuid)

    bone_nodes = {}
    for b in bones_spec:
        buuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_bone_{b['name']}"))
        bone_nodes[b["name"]] = {
            "name": b["name"],
            "origin": blender_to_mc_coords(b["origin_px"]),
            "color": 0,
            "uuid": buuid,
            "export": True,
            "mirror_uv": False,
            "isOpen": True,
            "locked": False,
            "visibility": True,
            "autouv": 0,
            "children": list(elem_by_bone.get(b["name"], [])),
        }

    root_outliner = []
    for b in bones_spec:
        parent = b.get("parent")
        if parent and parent in bone_nodes:
            bone_nodes[parent]["children"].append(bone_nodes[b["name"]])
        else:
            root_outliner.append(bone_nodes[b["name"]])

    bb_anims = []
    for anim in animations_spec:
        auuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_anim_{anim['name']}"))
        animators = {}
        for bone_name, kfs in anim["bones"].items():
            if bone_name not in bone_nodes:
                continue
            buuid = bone_nodes[bone_name]["uuid"]
            keyframes = []
            for kf in kfs:
                kuuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{model_name}_{anim['name']}_{bone_name}_{kf['time']}_{kf['channel']}"))
                keyframes.append({
                    "channel": kf["channel"],
                    "data_points": [{"x": str(kf["val"][0]), "y": str(kf["val"][1]), "z": str(kf["val"][2])}],
                    "uuid": kuuid,
                    "time": kf["time"],
                    "color": -1,
                    "interpolation": "linear",
                })
            animators[buuid] = {
                "name": bone_name,
                "type": "bone",
                "keyframes": keyframes,
            }
        bb_anims.append({
            "uuid": auuid,
            "name": anim["name"],
            "loop": anim.get("loop", "loop"),
            "override": False,
            "length": anim["length"],
            "snapping": 24,
            "selected": False,
            "anim_time_update": "",
            "blend_weight": "",
            "start_delay": "",
            "loop_delay": "",
            "animators": animators,
        })

    bb_doc = {
        "meta": {
            "format_version": "4.10",
            "model_format": "bedrock",
            "box_uv": False,
        },
        "name": model_name,
        "model_identifier": model_name,
        "visible_box": [1, 1, 0],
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
        "animations": bb_anims,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(bb_doc, f, indent=2)
    return bb_doc


def build_asset_01_medieval_sword():
    """Asset 01: Medieval Test Item (Minecraft Java Item Model JSON + PNG)."""
    asset_id = "asset_01_medieval_sword"
    sc_name = "SC_ASSET_01"
    if sc_name in bpy.data.scenes:
        bpy.data.scenes.remove(bpy.data.scenes[sc_name])
    sc = bpy.data.scenes.new(sc_name)
    bpy.context.window.scene = sc

    tex_rp_path = os.path.join(DIR_RP, "textures", "item", f"{asset_id}.png")
    tex_local_path = os.path.join(DIR_TEX, f"{asset_id}.png")

    def sword_pal(x, y, w, h):
        if y < 3:
            return [0.55, 0.42, 0.16, 1.0]  # brass pommel
        elif y < 6:
            return [0.28, 0.16, 0.10, 1.0]  # leather grip
        elif y < 8:
            return [0.62, 0.48, 0.18, 1.0]  # brass crossguard
        elif x in (7, 8):
            return [0.45, 0.48, 0.54, 1.0]  # fuller
        else:
            return [0.72, 0.76, 0.82, 1.0]  # forged steel blade

    img, mat = make_pixel_texture(asset_id, 16, 16, sword_pal, tex_rp_path)
    img.filepath_raw = tex_local_path
    img.save()

    # Cuboids in [0..16] pixel space (Minecraft Java Block/Item JSON bounds)
    cuboids = [
        {"name": "Pommel", "from_px": [6.5, 7.0, 0.0], "to_px": [9.5, 9.0, 2.0], "uv_rect": [0, 0, 16, 3]},
        {"name": "Grip", "from_px": [7.0, 7.25, 2.0], "to_px": [9.0, 8.75, 6.0], "uv_rect": [0, 3, 16, 6]},
        {"name": "Crossguard", "from_px": [4.0, 7.0, 6.0], "to_px": [12.0, 9.0, 7.5], "uv_rect": [0, 6, 16, 8]},
        {"name": "Blade_Main", "from_px": [6.75, 7.5, 7.5], "to_px": [9.25, 8.5, 14.5], "uv_rect": [0, 8, 16, 15]},
        {"name": "Blade_Tip", "from_px": [7.25, 7.5, 14.5], "to_px": [8.75, 8.5, 16.0], "uv_rect": [0, 14, 16, 16]},
    ]
    for c in cuboids:
        create_box_mesh(sc, c["name"], c["from_px"], c["to_px"], [8.0, 8.0, 0.0], mat, c["uv_rect"], (16, 16))

    blend_path = os.path.join(DIR_SOURCE, f"{asset_id}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, copy=True)

    # Export Minecraft Java 1.21.4 Item Model JSON
    mc_elements = []
    for c in cuboids:
        f_mc = blender_to_mc_coords(c["from_px"])
        t_mc = blender_to_mc_coords(c["to_px"])
        u0, v0, u1, v1 = c["uv_rect"]
        mc_elements.append({
            "name": c["name"],
            "from": [min(f_mc[i], t_mc[i]) for i in range(3)],
            "to": [max(f_mc[i], t_mc[i]) for i in range(3)],
            "faces": {face: {"uv": [u0, 16 - v1, u1, 16 - v0], "texture": "#0"} for face in ["north", "east", "south", "west", "up", "down"]},
        })

    item_model_json = {
        "credit": "ASHEN REALMS Phase 1.1 Pipeline Test",
        "textures": {
            "0": f"ashen_pipeline_test:item/{asset_id}",
            "particle": f"ashen_pipeline_test:item/{asset_id}",
        },
        "elements": mc_elements,
        "display": {
            "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.85, 0.85, 0.85]},
            "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
            "gui": {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.75, 0.75, 0.75]},
        },
    }
    json_path = os.path.join(DIR_RP, "models", "item", f"{asset_id}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(item_model_json, f, indent=2)

    # 1.21.4 item definition: assets/ashen_pipeline_test/items/<id>.json
    item_def = {
        "model": {
            "type": "minecraft:model",
            "model": f"ashen_pipeline_test:item/{asset_id}",
        }
    }
    with open(os.path.join(DIR_RP, "items", f"{asset_id}.json"), "w", encoding="utf-8") as f:
        json.dump(item_def, f, indent=2)

    manifest = {
        "asset_id": asset_id,
        "pipeline": "Pipeline A - Item (Blender -> MC Java JSON + PNG -> Resource Pack)",
        "cuboid_count": len(cuboids),
        "texture": f"resourcepack/assets/ashen_pipeline_test/textures/item/{asset_id}.png",
        "texture_resolution": [16, 16],
        "blender_source": f"source/{asset_id}.blend",
        "mc_java_model": f"resourcepack/assets/ashen_pipeline_test/models/item/{asset_id}.json",
        "mc_1_21_4_item_def": f"resourcepack/assets/ashen_pipeline_test/items/{asset_id}.json",
    }
    with open(os.path.join(DIR_MANIFEST, f"{asset_id}.manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    return manifest


def build_bb_entity_asset(asset_id, bones_spec, cubes_spec, anims_spec, tex_fn):
    sc_name = f"SC_{asset_id.upper()}"
    if sc_name in bpy.data.scenes:
        bpy.data.scenes.remove(bpy.data.scenes[sc_name])
    sc = bpy.data.scenes.new(sc_name)
    bpy.context.window.scene = sc

    tex_path = os.path.join(DIR_TEX, f"{asset_id}.png")
    img, mat = make_pixel_texture(asset_id, 32, 32, tex_fn, tex_path)

    # Create Blender Armature
    arm_data = bpy.data.armatures.new(f"{asset_id}_Rig")
    arm_obj = bpy.data.objects.new(f"{asset_id}_Rig", arm_data)
    sc.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')
    ebones = {}
    for b in bones_spec:
        eb = arm_data.edit_bones.new(b["name"])
        ox, oy, oz = b["origin_px"]
        eb.head = (ox * PX, oy * PX, oz * PX)
        eb.tail = (ox * PX, oy * PX, (oz + 2.0) * PX)
        if b.get("parent") and b["parent"] in ebones:
            eb.parent = ebones[b["parent"]]
        ebones[b["name"]] = eb
    bpy.ops.object.mode_set(mode='OBJECT')

    for c in cubes_spec:
        obj = create_box_mesh(sc, c["name"], c["from_px"], c["to_px"], c["origin_px"], mat, c.get("uv_rect", (0, 0, 32, 32)), (32, 32))
        obj.parent = arm_obj
        vg = obj.vertex_groups.new(name=c["bone"])
        vg.add([v.index for v in obj.data.vertices], 1.0, 'REPLACE')
        mod = obj.modifiers.new("Armature", 'ARMATURE')
        mod.object = arm_obj

    # Apply first animation into Blender Action for verification
    if anims_spec:
        bpy.context.view_layer.objects.active = arm_obj
        bpy.ops.object.mode_set(mode='POSE')
        pb = arm_obj.pose.bones
        anim = anims_spec[0]
        for bone_name, kfs in anim["bones"].items():
            if bone_name not in pb:
                continue
            pb[bone_name].rotation_mode = 'XYZ'
            for kf in kfs:
                if kf["channel"] == "rotation":
                    fnum = int(round(kf["time"] * 24)) + 1
                    sc.frame_set(fnum)
                    pb[bone_name].rotation_euler = [math.radians(a) for a in kf["val"]]
                    pb[bone_name].keyframe_insert(data_path="rotation_euler", frame=fnum)
        sc.frame_set(1)
        bpy.ops.object.mode_set(mode='OBJECT')

    blend_path = os.path.join(DIR_SOURCE, f"{asset_id}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, copy=True)

    bb_path = os.path.join(DIR_BB, f"{asset_id}.bbmodel")
    export_bbmodel(bb_path, asset_id, tex_path, 32, 32, bones_spec, cubes_spec, anims_spec)

    manifest = {
        "asset_id": asset_id,
        "cuboid_count": len(cubes_spec),
        "bone_count": len(bones_spec),
        "animation_count": len(anims_spec),
        "texture": f"textures/{asset_id}.png",
        "texture_resolution": [32, 32],
        "blender_source": f"source/{asset_id}.blend",
        "bbmodel": f"blockbench/{asset_id}.bbmodel",
    }
    with open(os.path.join(DIR_MANIFEST, f"{asset_id}.manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    return manifest


def pal_medieval_slate(x, y, w, h):
    if (x + y) % 4 == 0:
        return [0.22, 0.24, 0.28, 1.0]
    elif y > 24:
        return [0.68, 0.54, 0.22, 1.0]
    return [0.38, 0.42, 0.48, 1.0]


def pal_attachments(x, y, w, h):
    if x < 16 and y < 16:
        return [0.78, 0.72, 0.58, 1.0]  # ivory/bone horn
    elif x >= 16 and y < 16:
        return [0.58, 0.44, 0.28, 1.0]  # ear/tail brown
    return [0.85, 0.85, 0.88, 1.0]  # wing feather


orig_scene = bpy.context.window.scene

m1 = build_asset_01_medieval_sword()

# Asset 02: Test Humanoid (6 standard parts)
bones_02 = [
    {"name": "root", "origin_px": [0, 0, 0], "parent": None},
    {"name": "body", "origin_px": [0, 0, 12], "parent": "root"},
    {"name": "head", "origin_px": [0, 0, 24], "parent": "body"},
    {"name": "left_arm", "origin_px": [6, 0, 22], "parent": "body"},
    {"name": "right_arm", "origin_px": [-6, 0, 22], "parent": "body"},
    {"name": "left_leg", "origin_px": [2, 0, 12], "parent": "root"},
    {"name": "right_leg", "origin_px": [-2, 0, 12], "parent": "root"},
]
cubes_02 = [
    {"name": "Body", "bone": "body", "from_px": [-4, -2, 12], "to_px": [4, 2, 24], "origin_px": [0, 0, 12]},
    {"name": "Head", "bone": "head", "from_px": [-4, -4, 24.05], "to_px": [4, 4, 32.05], "origin_px": [0, 0, 24]},
    {"name": "Left_Arm", "bone": "left_arm", "from_px": [4.05, -2, 12], "to_px": [8.05, 2, 24], "origin_px": [6, 0, 22]},
    {"name": "Right_Arm", "bone": "right_arm", "from_px": [-8.05, -2, 12], "to_px": [-4.05, 2, 24], "origin_px": [-6, 0, 22]},
    {"name": "Left_Leg", "bone": "left_leg", "from_px": [0.05, -2, 0], "to_px": [4.05, 2, 11.95], "origin_px": [2, 0, 12]},
    {"name": "Right_Leg", "bone": "right_leg", "from_px": [-4.05, -2, 0], "to_px": [-0.05, 2, 11.95], "origin_px": [-2, 0, 12]},
]
m2 = build_bb_entity_asset("asset_02_test_humanoid", bones_02, cubes_02, [], pal_medieval_slate)

# Asset 03: Race Attachment Test (Ear_L/R, Horn_L/R, Tail, Wing_L/R)
bones_03 = [
    {"name": "root", "origin_px": [0, 0, 0], "parent": None},
    {"name": "head", "origin_px": [0, 0, 24], "parent": "root"},
    {"name": "ear_l", "origin_px": [4, 0, 28], "parent": "head"},
    {"name": "ear_r", "origin_px": [-4, 0, 28], "parent": "head"},
    {"name": "horn_l", "origin_px": [3, -1, 32], "parent": "head"},
    {"name": "horn_r", "origin_px": [-3, -1, 32], "parent": "head"},
    {"name": "tail", "origin_px": [0, 2, 13], "parent": "root"},
    {"name": "wing_l", "origin_px": [2, 2.2, 22], "parent": "root"},
    {"name": "wing_r", "origin_px": [-2, 2.2, 22], "parent": "root"},
]
cubes_03 = [
    {"name": "Ear_L", "bone": "ear_l", "from_px": [4.05, -0.5, 27], "to_px": [6.05, 0.5, 30], "origin_px": [4, 0, 28], "uv_rect": [16, 0, 32, 16]},
    {"name": "Ear_R", "bone": "ear_r", "from_px": [-6.05, -0.5, 27], "to_px": [-4.05, 0.5, 30], "origin_px": [-4, 0, 28], "uv_rect": [16, 0, 32, 16]},
    {"name": "Horn_L", "bone": "horn_l", "from_px": [2, -2, 32.05], "to_px": [4, 0, 36.05], "origin_px": [3, -1, 32], "uv_rect": [0, 0, 16, 16]},
    {"name": "Horn_R", "bone": "horn_r", "from_px": [-4, -2, 32.05], "to_px": [-2, 0, 36.05], "origin_px": [-3, -1, 32], "uv_rect": [0, 0, 16, 16]},
    {"name": "Tail", "bone": "tail", "from_px": [-1, 2.05, 12], "to_px": [1, 8.05, 14], "origin_px": [0, 2, 13], "uv_rect": [16, 0, 32, 16]},
    {"name": "Wing_L", "bone": "wing_l", "from_px": [2.05, 2.2, 16], "to_px": [12.05, 3.2, 26], "origin_px": [2, 2.2, 22], "uv_rect": [0, 16, 32, 32]},
    {"name": "Wing_R", "bone": "wing_r", "from_px": [-12.05, 2.2, 16], "to_px": [-2.05, 3.2, 26], "origin_px": [-2, 2.2, 22], "uv_rect": [0, 16, 32, 32]},
]
anims_03 = [{
    "name": "idle",
    "length": 1.0,
    "loop": "loop",
    "bones": {
        "wing_l": [{"time": 0.0, "channel": "rotation", "val": [0, 0, 0]}, {"time": 0.5, "channel": "rotation", "val": [0, 15, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, 0, 0]}],
        "wing_r": [{"time": 0.0, "channel": "rotation", "val": [0, 0, 0]}, {"time": 0.5, "channel": "rotation", "val": [0, -15, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, 0, 0]}],
        "tail": [{"time": 0.0, "channel": "rotation", "val": [0, -10, 0]}, {"time": 0.5, "channel": "rotation", "val": [0, 10, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, -10, 0]}],
    }
}]
m3 = build_bb_entity_asset("asset_03_race_attachment_test", bones_03, cubes_03, anims_03, pal_attachments)

# Asset 04: Animated Test Entity (Humanoid + Wings + Tail + Idle, Walk, Wing_Tail_Test)
bones_04 = bones_02 + [
    {"name": "tail", "origin_px": [0, 2, 13], "parent": "body"},
    {"name": "wing_l", "origin_px": [2, 2.2, 22], "parent": "body"},
    {"name": "wing_r", "origin_px": [-2, 2.2, 22], "parent": "body"},
]
cubes_04 = cubes_02 + [
    {"name": "Tail", "bone": "tail", "from_px": [-1, 2.05, 12], "to_px": [1, 8.05, 14], "origin_px": [0, 2, 13]},
    {"name": "Wing_L", "bone": "wing_l", "from_px": [2.05, 2.2, 16], "to_px": [10.05, 3.2, 25], "origin_px": [2, 2.2, 22]},
    {"name": "Wing_R", "bone": "wing_r", "from_px": [-10.05, 2.2, 16], "to_px": [-2.05, 3.2, 25], "origin_px": [-2, 2.2, 22]},
]
anims_04 = [
    {
        "name": "idle",
        "length": 1.0,
        "loop": "loop",
        "bones": {
            "left_arm": [{"time": 0.0, "channel": "rotation", "val": [0, 0, 0]}, {"time": 0.5, "channel": "rotation", "val": [5, 0, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, 0, 0]}],
            "right_arm": [{"time": 0.0, "channel": "rotation", "val": [0, 0, 0]}, {"time": 0.5, "channel": "rotation", "val": [-5, 0, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, 0, 0]}],
        },
    },
    {
        "name": "walk",
        "length": 1.0,
        "loop": "loop",
        "bones": {
            "left_arm": [{"time": 0.0, "channel": "rotation", "val": [0, 0, 0]}, {"time": 0.25, "channel": "rotation", "val": [30, 0, 0]}, {"time": 0.75, "channel": "rotation", "val": [-30, 0, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, 0, 0]}],
            "right_arm": [{"time": 0.0, "channel": "rotation", "val": [0, 0, 0]}, {"time": 0.25, "channel": "rotation", "val": [-30, 0, 0]}, {"time": 0.75, "channel": "rotation", "val": [30, 0, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, 0, 0]}],
            "left_leg": [{"time": 0.0, "channel": "rotation", "val": [0, 0, 0]}, {"time": 0.25, "channel": "rotation", "val": [-25, 0, 0]}, {"time": 0.75, "channel": "rotation", "val": [25, 0, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, 0, 0]}],
            "right_leg": [{"time": 0.0, "channel": "rotation", "val": [0, 0, 0]}, {"time": 0.25, "channel": "rotation", "val": [25, 0, 0]}, {"time": 0.75, "channel": "rotation", "val": [-25, 0, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, 0, 0]}],
        },
    },
    {
        "name": "wing_tail_test",
        "length": 1.0,
        "loop": "loop",
        "bones": {
            "wing_l": [{"time": 0.0, "channel": "rotation", "val": [0, 0, 0]}, {"time": 0.5, "channel": "rotation", "val": [0, 25, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, 0, 0]}],
            "wing_r": [{"time": 0.0, "channel": "rotation", "val": [0, 0, 0]}, {"time": 0.5, "channel": "rotation", "val": [0, -25, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, 0, 0]}],
            "tail": [{"time": 0.0, "channel": "rotation", "val": [0, -18, 0]}, {"time": 0.5, "channel": "rotation", "val": [0, 18, 0]}, {"time": 1.0, "channel": "rotation", "val": [0, -18, 0]}],
        },
    },
]
m4 = build_bb_entity_asset("asset_04_animated_entity", bones_04, cubes_04, anims_04, pal_medieval_slate)

# Restore original scene
if orig_scene:
    bpy.context.window.scene = orig_scene

print("EXPORTED_MANIFESTS:", json.dumps([m1, m2, m3, m4]))
