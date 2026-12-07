"""
ASHEN REALMS: THE ETERNAL TOWER - M3-UX-S0 R5.3
Reference-Driven Blender 5.3 Character Builder, Renderer & .bbmodel Exporter
============================================================================
Strictly scoped to ONE character: `human_male_r53` (`Human-Male.webp`).

Supports two execution modes via `--stage`:
  - `stage1`: Builds & renders all 3 head/face/hair candidates (`cand_1`, `cand_2`, `cand_3`)
              at 1200x1200 per panel (Daylight Textured + Matte Sculptural Clay across
              Front, 3/4, Side, Back, Face Close-Up), plus saves Stage 1 .blend & .bbmodel.
  - `stage2`: Builds full reference-faithful `human_male_r53` costume & rig (12 upright
              BetterModel animations), renders 1200x1500 full-body Daylight & Clay views +
              animation hero poses, saves all 3 candidate .blend/.bbmodel variants, exports
              100% pure `human_male_r53.bbmodel` (0 default-visible test armor!) AND separate
              `human_male_r53_dynamic_armor.bbmodel`.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from typing import Any

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
R53_DIR = os.path.dirname(SCRIPT_DIR)
M3_UX_DIR = os.path.dirname(R53_DIR)
R5_SCRIPT_DIR = os.path.join(M3_UX_DIR, "r5", "scripts")
R51_SCRIPT_DIR = os.path.join(M3_UX_DIR, "r5_1", "scripts")

for p in (R5_SCRIPT_DIR, R51_SCRIPT_DIR, SCRIPT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from export_r5_bbmodel import export_rigged_character_to_bbmodel
import build_r5_1_pilot as r51
import r53_textures as r53t

DIR_TEX = os.path.join(R53_DIR, "textures")
DIR_BLEND = os.path.join(R53_DIR, "blender")
DIR_BB = os.path.join(R53_DIR, "bbmodel")
DIR_S1 = os.path.join(R53_DIR, "renders", "stage1_heads")
DIR_S2 = os.path.join(R53_DIR, "renders", "stage2_fullbody")
DIR_MANIFESTS = os.path.join(R53_DIR, "manifests")

for d in (DIR_TEX, DIR_BLEND, DIR_BB, DIR_S1, DIR_S2, DIR_MANIFESTS):
    os.makedirs(d, exist_ok=True)

PX = 0.0625
TEX_W = 256
TEX_H = 256
FPS = 24


# ---------------------------------------------------------------------------
# Blockbench-Exact Per-Face UV Cuboid Builder (100% Chirality Match to MC 1.21.4)
# ---------------------------------------------------------------------------

def add_cuboid_r53(
    sc: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    bone_name: str,
    part_name: str,
    from_px: tuple[float, float, float],
    to_px: tuple[float, float, float],
    mat: bpy.types.Material,
    face_uvs: dict[str, tuple[int, int, int, int]],
    default_uv: tuple[int, int, int, int],
) -> bpy.types.Object:
    """
    Create a pixel-aligned cuboid parented to `bone_name` whose per-face UVs match
    Blockbench 4.10 (`model_format: bedrock`, `box_uv: false`) + `export_r5_bbmodel.py` 1:1:
      - north (-Y_bl -> -Z_mc): u0 at +X (Viewer Left in MC), u1 at -X (Viewer Right in MC)
      - south (+Y_bl -> +Z_mc): u0 at -X, u1 at +X
      - west  (-X_bl -> -X_mc, 3/4 visible side): u0 at -Y (Front), u1 at +Y (Back)
      - east  (+X_bl -> +X_mc, sword side):       u0 at +Y (Back),  u1 at -Y (Front)
      - up    (+Z_bl -> +Y_mc): u0 at +X, u1 at -X, v0 at +Y (Back), v1 at -Y (Front)
      - down  (-Z_bl -> -Y_mc): u0 at +X, u1 at -X, v0 at -Y (Front), v1 at +Y (Back)
    """
    cx = (from_px[0] + to_px[0]) * 0.5 * PX
    cy = (from_px[1] + to_px[1]) * 0.5 * PX
    cz = (from_px[2] + to_px[2]) * 0.5 * PX
    sx = abs(to_px[0] - from_px[0]) * PX
    sy = abs(to_px[1] - from_px[1]) * PX
    sz = abs(to_px[2] - from_px[2]) * PX

    mesh = bpy.data.meshes.new(f"{part_name}_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * sx + cx
        v.co.y = v.co.y * sy + cy
        v.co.z = v.co.z * sz + cz
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        if abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z):
            fname = "east" if n.x > 0 else "west"
        elif abs(n.y) >= abs(n.x) and abs(n.y) >= abs(n.z):
            fname = "south" if n.y > 0 else "north"
        else:
            fname = "up" if n.z > 0 else "down"

        u0, v0, u1, v1 = face_uvs.get(fname, default_uv)
        # Tiny 0.0003-texel inset prevents Blender EEVEE `Closest` neighbor-tile seam bleed
        # while rounding to exact integers (`round(..., 3)`) in `export_r5_bbmodel.py`!
        eps = 0.0003
        bu0, bu1 = (u0 + eps) / TEX_W, (u1 - eps) / TEX_W
        bv0, bv1 = 1.0 - ((v1 - eps) / TEX_H), 1.0 - ((v0 + eps) / TEX_H)

        verts_2d = []
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if fname in ("north", "south"):
                px_u = -co.x if fname == "north" else co.x
                px_v = co.z
            elif fname in ("east", "west"):
                px_u = -co.y if fname == "east" else co.y
                px_v = co.z
            else:
                px_u = -co.x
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
    return obj


# ---------------------------------------------------------------------------
# Materials (Strict Closest Nearest-Neighbor sRGB + Crisp Sculptural Clay)
# ---------------------------------------------------------------------------

def load_pixel_material(tex_png: str, mat_name: str) -> tuple[bpy.types.Image, bpy.types.Material]:
    img = bpy.data.images.load(tex_png, check_existing=False)
    img.colorspace_settings.name = "sRGB"

    mat = bpy.data.materials.new(name=mat_name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return img, mat


def make_clay_materials() -> tuple[bpy.types.Material, bpy.types.Material]:
    """Two-tone museum clay: warm alabaster head/skin + slightly darker warm stone hair/armor relief."""
    def _mk(name: str, rgba: tuple[float, float, float, float], rough: float) -> bpy.types.Material:
        m = bpy.data.materials.new(name=name)
        nt = m.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = rough
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.22
        return m

    clay_base = _mk("R53_Clay_Base", (0.82, 0.80, 0.77, 1.0), 0.72)
    clay_hair = _mk("R53_Clay_Sculpt", (0.68, 0.65, 0.62, 1.0), 0.64)
    return clay_base, clay_hair


# ---------------------------------------------------------------------------
# Rig Hierarchy (100% Compatible with BetterModel 2.2.0 & R5.1 Upright Anims)
# ---------------------------------------------------------------------------

def build_r53_rig(sc: bpy.types.Scene, include_dynamic_armor_bones: bool = False) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new("human_male_r53_Armature")
    arm_obj = bpy.data.objects.new("human_male_r53_Rig", arm_data)
    sc.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    bones_spec = [
        ("root", None, (0.0, 0.0, 0.0)),
        ("hip", "root", (0.0, 0.0, 12.0)),
        ("waist", "hip", (0.0, 0.0, 14.0)),
        ("chest", "waist", (0.0, 0.0, 18.0)),
        ("head", "chest", (0.0, 0.0, 24.0)),
        ("hair_crown", "head", (0.0, 0.0, 24.0)),
        ("hair_fringe", "head", (0.0, 0.0, 24.0)),
        ("hair_lower", "head", (0.0, 0.0, 24.0)),
        ("arm_l", "chest", (6.0, 0.0, 22.0)),
        ("arm_r", "chest", (-6.0, 0.0, 22.0)),
        ("leg_l", "hip", (2.0, 0.0, 12.0)),
        ("leg_r", "hip", (-2.0, 0.0, 12.0)),
        ("cloak", "chest", (0.0, 2.2, 23.4)),
        ("loc_helmet", "head", (0.0, 0.0, 32.0)),
        ("loc_chest", "chest", (0.0, -2.5, 19.0)),
        ("loc_hand_r", "arm_r", (-6.0, 0.0, 13.0)),
        ("loc_hand_l", "arm_l", (6.0, 0.0, 13.0)),
        ("loc_back", "chest", (0.0, 3.0, 19.0)),
    ]
    if include_dynamic_armor_bones:
        bones_spec.extend([
            ("armor_t1_helmet", "head", (0.0, 0.0, 24.0)),
            ("armor_t7_helmet", "head", (0.0, 0.0, 24.0)),
            ("armor_t1_chest", "chest", (0.0, 0.0, 18.0)),
            ("armor_t1_arm_l", "arm_l", (6.0, 0.0, 22.0)),
            ("armor_t1_arm_r", "arm_r", (-6.0, 0.0, 22.0)),
            ("armor_t1_leg_l", "leg_l", (2.0, 0.0, 12.0)),
            ("armor_t1_leg_r", "leg_r", (-2.0, 0.0, 12.0)),
            ("armor_t1_boot_l", "leg_l", (2.0, 0.0, 4.0)),
            ("armor_t1_boot_r", "leg_r", (-2.0, 0.0, 4.0)),
        ])

    eb_map: dict[str, bpy.types.EditBone] = {}
    for bname, parent, head_px in bones_spec:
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


# ---------------------------------------------------------------------------
# Reference-Faithful Geometry Reconstruction (`Human-Male.webp`)
# ---------------------------------------------------------------------------

def build_human_male_r53_geometry(
    sc: bpy.types.Scene,
    arm_obj: bpy.types.Object,
    cand: str,
    mat: bpy.types.Material,
    include_dynamic_armor: bool = False,
) -> dict[str, list[bpy.types.Object]]:
    """
    Reconstructs `human_male_r53` strictly from `Human-Male.webp`:
      - Head core + 3D sculpted ears + 23-26 intentional 3D voxel hair clusters
      - Layered 3D brushed-steel & antique-gold pauldrons
      - Open V-collar royal-navy surcoat + 3D brushed-steel chest plastron with gold studs
      - 3D dark-leather war belt + 3D antique-gold rectangular center buckle
      - 3D split left/right gold-hemmed royal-blue hip tasset skirts
      - Royal-blue upper sleeves + 3D gold elbow cuffs + 3D steel/leather forearm vambraces
      - Fingerless dark-leather gloves + warm sculpted skin hands/fingers
      - Dark charcoal-umber trousers + 3D articulated steel knee-guards/shin greaves
      - 3D cuffed mahogany leather war boots + heavy soles
      - Draped gold-bordered royal-blue cape
    """
    groups: dict[str, list[bpy.types.Object]] = {
        "head_base": [],
        "hair": [],
        "collar_preview": [],
        "costume": [],
        "dynamic_armor": [],
    }

    def add(
        grp: str,
        bone: str,
        name: str,
        fp: tuple[float, float, float],
        tp: tuple[float, float, float],
        fuv: dict[str, tuple[int, int, int, int]] | None = None,
        duv: tuple[int, int, int, int] = r53t.UV_HAIR_CROWN_MD,
    ) -> bpy.types.Object:
        obj = add_cuboid_r53(sc, arm_obj, bone, name, fp, tp, mat, fuv or {}, duv)
        groups[grp].append(obj)
        return obj

    # Directional UV helper for 3D hair locks (every face deliberately mapped!)
    hair_lock_uv_hi = {
        "up": r53t.UV_HAIR_CROWN_HI,
        "down": r53t.UV_HAIR_SCALP_AO,
        "west": r53t.UV_HAIR_LOCK_SIDE_W,
        "east": r53t.UV_HAIR_LOCK_SIDE_E,
        "north": r53t.UV_HAIR_FRINGE,
        "south": r53t.UV_HAIR_BACK_TIER,
    }
    hair_lock_uv_md = {
        "up": r53t.UV_HAIR_CROWN_MD,
        "down": r53t.UV_HAIR_SCALP_AO,
        "west": r53t.UV_HAIR_LOCK_SIDE_W,
        "east": r53t.UV_HAIR_LOCK_SIDE_E,
        "north": r53t.UV_HAIR_FRINGE,
        "south": r53t.UV_HAIR_BACK_TIER,
    }

    # ==================== 1. HEAD CORE & SCULPTED 3D EARS ====================
    add("head_base", "head", "head_core", (-4.0, -4.0, 24.0), (4.0, 4.0, 32.0), {
        "north": r53t.UV_FACE,
        "west":  r53t.UV_HEAD_SIDE_W,
        "east":  r53t.UV_HEAD_SIDE_E,
        "south": r53t.UV_HEAD_BACK,
        "up":    r53t.UV_HAIR_SCALP_AO,
        "down":  r53t.UV_NECK_SKIN,
    }, r53t.UV_NECK_SKIN)

    # 3D Sculpted Ears (Verifier Fix #3: compact 1.55px deep x 2.15px tall x 0.26px proud inside inverted-U hair pocket!)
    add("head_base", "head", "ear_l", (-4.24, -1.45, 26.85), (-3.98, 0.10, 29.00), {
        "west": r53t.UV_EAR_L,
        "north": r53t.UV_NECK_SKIN,
        "south": r53t.UV_HAIR_SCALP_AO,
        "up": r53t.UV_NECK_SKIN,
        "down": r53t.UV_NECK_SKIN,
    }, r53t.UV_EAR_L)
    add("head_base", "head", "ear_r", (3.98, -1.45, 26.85), (4.24, 0.10, 29.00), {
        "east": r53t.UV_EAR_R,
        "north": r53t.UV_NECK_SKIN,
        "south": r53t.UV_HAIR_SCALP_AO,
        "up": r53t.UV_NECK_SKIN,
        "down": r53t.UV_NECK_SKIN,
    }, r53t.UV_EAR_R)

    # Candidate 3: Subtle Rimless 3D Micro-Voxel Angled Eyebrows (0.16px proud, aligned to y_16=5..6 -> z=28.55..29.45)
    if cand == "cand_3":
        add("head_base", "head", "brow_relief_r_outer", (1.48, -4.16, 28.62), (2.98, -3.98, 29.46), {}, r53t.UV_BROW_3D)
        add("head_base", "head", "brow_relief_r_inner", (1.02, -4.15, 28.54), (1.48, -3.98, 29.16), {}, r53t.UV_BROW_3D)
        add("head_base", "head", "brow_relief_l_outer", (-2.98, -4.16, 28.62), (-1.48, -3.98, 29.46), {}, r53t.UV_BROW_3D)
        add("head_base", "head", "brow_relief_l_inner", (-1.48, -4.15, 28.54), (-1.02, -3.98, 29.16), {}, r53t.UV_BROW_3D)

    # ==================== 2. SCULPTED 3D HAIRSTYLE (22-24 CONTINUOUS PLANAR CLUSTERS) ====================
    # --- A. `hair_crown`: 4 Continuous Shingled Swept Ridges (Verifier Fix #1: compact max z=33.15, ZERO pillow turrets!) ---
    add("hair", "hair_crown", "crown_bed_inner",     (-4.08, -4.05, 31.30), (4.08, 4.05, 32.22), hair_lock_uv_md)
    # Continuous Shingled Ridge 1 (+X, Viewer's Left outer swept bar)
    add("hair", "hair_crown", "crown_ridge1_main",   (2.05,  -4.12, 31.55), (4.26, 3.85, 32.58), hair_lock_uv_md)
    add("hair", "hair_crown", "crown_ridge1_front",  (2.20,  -4.24, 31.35), (4.16, -3.60, 32.38), hair_lock_uv_md)
    # Continuous Shingled Ridge 2 (Right-of-part continuous swept ridge)
    add("hair", "hair_crown", "crown_ridge2_main",   (0.25,  -4.18, 31.80), (2.10, 3.98, 32.88), hair_lock_uv_hi)
    add("hair", "hair_crown", "crown_ridge2_front",  (0.35,  -4.28, 31.50), (2.05, -3.60, 32.62), hair_lock_uv_hi)
    # Continuous Shingled Ridge 3 (Central-left Hero Swept Ridge — compact max z=33.15!)
    add("hair", "hair_crown", "crown_ridge3_main",   (-1.80, -4.22, 31.95), (0.30, 4.05, 33.15), hair_lock_uv_hi)
    add("hair", "hair_crown", "crown_ridge3_front",  (-1.68, -4.30, 31.65), (0.25, -3.60, 32.85), hair_lock_uv_hi)
    # Continuous Shingled Ridge 4 (-X, Viewer's Right 3/4 two-step temple stair!)
    add("hair", "hair_crown", "crown_ridge4_upper",  (-3.35, -4.14, 31.75), (-1.75, 3.95, 32.86), hair_lock_uv_hi)
    add("hair", "hair_crown", "crown_ridge4_outer",  (-4.32, -3.88, 31.38), (-3.30, 3.80, 32.46), hair_lock_uv_md)
    # Smooth rear crown rounding terrace
    add("hair", "hair_crown", "crown_rear_terrace",  (-3.85, 3.40,  31.30), (3.85, 4.42, 32.55), hair_lock_uv_md)

    # --- B. `hair_fringe`: Asymmetric Stepped Forehead Bangs (Verifier Fix #2: tucked temple, ZERO overhang over eye!) ---
    fringe_ext = -0.10 if cand == "cand_3" else 0.0
    # High notch over R-brow (+X, Viewer's Left: z=31.05 exposes 2 warm sunlit forehead rows!)
    add("hair", "hair_fringe", "fringe_high_r",       (1.05,  -4.32 + fringe_ext, 31.05), (3.25,  -3.85, 32.15), hair_lock_uv_md)
    # Outer right corner step (C0, z=30.25 stays cleanly above brow)
    add("hair", "hair_fringe", "fringe_corner_r",     (3.20,  -4.26 + fringe_ext, 30.25), (4.30,  -2.68, 31.65), hair_lock_uv_md)
    # Diagonal downward sweep across center -> left forehead (stepping to 1 skin row over L-brow!)
    add("hair", "hair_fringe", "fringe_sweep_mid",    (-0.60, -4.36 + fringe_ext, 30.75), (1.10,  -3.85, 32.12), hair_lock_uv_hi)
    add("hair", "hair_fringe", "fringe_sweep_l1",     (-2.15, -4.38 + fringe_ext, 30.38), (-0.55, -3.85, 32.02), hair_lock_uv_hi)
    add("hair", "hair_fringe", "fringe_sweep_l2",     (-3.52, -4.34 + fringe_ext, 29.98), (-2.10, -3.82, 31.82), hair_lock_uv_md)
    # Tucked C7 outer-left temple transition (z_min=29.55, y=-4.24 — ZERO sausage overhang onto left eye!)
    add("hair", "hair_fringe", "fringe_temple_drop_l", (-4.32, -4.24 + fringe_ext, 29.55), (-3.48, -2.68, 31.60), hair_lock_uv_md)
    if cand == "cand_3":
        # Low-profile micro-fringe layering (no lone center-top spike!)
        add("hair", "hair_fringe", "fringe_micro_tip_c", (-1.50, -4.48, 30.52), (0.30,  -4.20, 31.58), hair_lock_uv_hi)
        add("hair", "hair_fringe", "fringe_micro_tip_l", (-3.15, -4.45, 30.08), (-1.70, -4.18, 31.25), hair_lock_uv_md)

    # --- C. `hair_lower`: Slimmer 1.18px Sideburns & Full Rear-Corner Hair Wrap (Verifier Fix #3: 0% Back Skin Slivers!) ---
    add("hair", "hair_lower", "sideburn_l",       (-4.28, -2.68, 27.65), (-3.85, -1.48, 31.38), hair_lock_uv_md)
    add("hair", "hair_lower", "sideburn_r",       (3.85,  -2.68, 27.65), (4.28,  -1.48, 31.38), hair_lock_uv_md)
    add("hair", "hair_lower", "ear_arch_l",       (-4.34, -1.50, 29.02), (-3.80, 3.85,  31.55), hair_lock_uv_md)
    add("hair", "hair_lower", "behind_ear_l",     (-4.34, 0.10,  24.05), (-3.72, 4.38,  29.05), hair_lock_uv_md)
    add("hair", "hair_lower", "ear_arch_r",       (3.80,  -1.50, 29.02), (4.34,  3.85,  31.55), hair_lock_uv_md)
    add("hair", "hair_lower", "behind_ear_r",     (3.72,  0.10,  24.05), (4.34,  4.38,  29.05), hair_lock_uv_md)
    add("hair", "hair_lower", "back_hair_upper",  (-4.34, 3.35,  26.30), (4.34,  4.50,  31.50), hair_lock_uv_md)
    add("hair", "hair_lower", "back_hair_nape",   (-4.22, 3.35,  23.98), (4.22,  4.38,  26.35), hair_lock_uv_md)

    # ==================== 3. BESPOKE ROYAL-KNIGHT COSTUME (`Human-Male.webp`) ====================
    # --- Torso Core (Verifier Fix #5: Deep Royal-Navy Open V-Collar + Twin Lower Gold Stripes, ZERO gold clavicle blocks!) ---
    add("collar_preview", "chest", "torso_core", (-4.0, -2.0, 15.0), (4.0, 2.0, 24.0), {
        "north": r53t.UV_TORSO_FRONT,
        "south": r53t.UV_TORSO_BACK,
        "west":  r53t.UV_TORSO_SIDE,
        "east":  r53t.UV_TORSO_SIDE,
        "up":    r53t.UV_NECK_SKIN,
        "down":  r53t.UV_SURCOAT_LOWER,
    }, r53t.UV_TORSO_SIDE)

    # 3D Raised Brushed-Steel Upper-Chest Plastron (x=-3.62..+3.62 leaves 0.14px air gap from pauldron gold rims = ZERO z-fighting!)
    add("collar_preview", "chest", "chest_plastron_3d", (-3.62, -2.24, 18.25), (3.62, -1.95, 22.15), {
        "north": r53t.UV_CUIRASS_PLATE,
        "west":  r53t.UV_PAULDRON_SIDE,
        "east":  r53t.UV_PAULDRON_SIDE,
        "up":    r53t.UV_PAULDRON_TOP,
        "down":  r53t.UV_PAULDRON_UND,
    }, r53t.UV_CUIRASS_PLATE)

    # --- Pelvis Under-Tunic + 3D Dark-Leather War Belt + 3D Antique-Gold Buckle ---
    add("costume", "waist", "pelvis_undertunic", (-3.95, -1.95, 12.0), (3.95, 1.95, 15.05), {
        "north": r53t.UV_LEG_TROUSER,
        "south": r53t.UV_LEG_TROUSER,
        "west":  r53t.UV_LEG_TROUSER,
        "east":  r53t.UV_LEG_TROUSER,
    }, r53t.UV_LEG_TROUSER)

    add("costume", "waist", "war_belt_3d", (-4.24, -2.30, 13.80), (4.24, 2.24, 15.40), {
        "north": r53t.UV_BELT_FRONT,
        "south": r53t.UV_BELT_WRAP,
        "west":  r53t.UV_BELT_WRAP,
        "east":  r53t.UV_BELT_WRAP,
        "up":    r53t.UV_LEATHER_STRAP,
        "down":  r53t.UV_LEATHER_STRAP,
    }, r53t.UV_BELT_WRAP)

    add("costume", "waist", "belt_buckle_gold_3d", (-1.30, -2.50, 13.62), (1.30, -2.10, 15.58), {
        "north": r53t.UV_BUCKLE_GOLD,
        "west":  r53t.UV_GOLD_TRIM,
        "east":  r53t.UV_GOLD_TRIM,
        "up":    r53t.UV_GOLD_TRIM,
        "down":  r53t.UV_GOLD_TRIM,
    }, r53t.UV_BUCKLE_GOLD)

    # --- 3D Split Gold-Hemmed Royal-Blue Hip Tassets / Surcoat Skirts ---
    add("costume", "leg_l", "hip_tasset_r_skirt", (0.65, -2.22, 8.95), (4.26, 2.18, 13.76), {
        "north": r53t.UV_TASSET_R,
        "south": r53t.UV_TASSET_L,
        "east":  r53t.UV_CAPE_OUTER,
        "west":  r53t.UV_GOLD_TRIM,
        "down":  r53t.UV_GOLD_TRIM,
    }, r53t.UV_TASSET_R)

    add("costume", "leg_r", "hip_tasset_l_skirt", (-4.26, -2.22, 8.95), (-0.65, 2.18, 13.76), {
        "north": r53t.UV_TASSET_L,
        "south": r53t.UV_TASSET_R,
        "west":  r53t.UV_CAPE_OUTER,
        "east":  r53t.UV_GOLD_TRIM,
        "down":  r53t.UV_GOLD_TRIM,
    }, r53t.UV_TASSET_L)

    # --- Compact Beveled Brushed-Steel & L-Shaped Antique-Gold Pauldrons (Verifier Fixes #5 & #6: ZERO overlap/z-fight!) ---
    for side, bname, sgn in (("l", "arm_l", 1.0), ("r", "arm_r", -1.0)):
        def _x(a: float, b: float) -> tuple[float, float]:
            return (a, b) if sgn > 0 else (-b, -a)

        # Sleek beveled brushed-steel shoulder block (abuts gold rims cleanly with 0 coplanar overlap!)
        xa, xb = _x(4.36, 8.62)
        add("collar_preview", bname, f"pauldron_{side}_steel_main", (xa, -2.42, 20.82), (xb, 2.42, 24.08), {
            "up":    r53t.UV_PAULDRON_TOP,
            "north": r53t.UV_PAULDRON_SIDE,
            "south": r53t.UV_PAULDRON_SIDE,
            "east":  r53t.UV_PAULDRON_SIDE,
            "west":  r53t.UV_PAULDRON_SIDE,
            "down":  r53t.UV_PAULDRON_UND,
        }, r53t.UV_PAULDRON_SIDE)

        # Subtle top steel bevel crown
        xa, xb = _x(4.65, 8.28)
        add("collar_preview", bname, f"pauldron_{side}_steel_crown", (xa, -2.05, 24.08), (xb, 2.05, 24.42), {
            "up": r53t.UV_PAULDRON_TOP,
        }, r53t.UV_PAULDRON_SIDE)

        # L-Shaped Antique-Gold Inner-Neck Rim (`05`: x=3.76..4.35, clear of chest_plastron x=3.62!)
        xa, xb = _x(3.76, 4.35)
        add("collar_preview", bname, f"pauldron_{side}_gold_collar_rim", (xa, -2.52, 20.83), (xb, 2.52, 24.58), {}, r53t.UV_GOLD_TRIM)

        # L-Shaped Antique-Gold Bottom Overhang Rim (`05`: z=20.22..20.81, strictly below steel_main z=20.82!)
        xa, xb = _x(3.76, 8.76)
        add("collar_preview", bname, f"pauldron_{side}_gold_lower_rim", (xa, -2.52, 20.22), (xb, 2.52, 20.81), {}, r53t.UV_GOLD_TRIM)

    # --- Classic 4px Arms: Sleek 0.18px Relief Cuff & Bracer + 1.45px Dark Fingerless Glove + Chunky Voxel Fingers (`08`) ---
    for side, bname, sgn, arm_uv in (
        ("l", "arm_l", 1.0, r53t.UV_ARM_BASE_R),
        ("r", "arm_r", -1.0, r53t.UV_ARM_BASE_L),
    ):
        def _ax(a: float, b: float) -> tuple[float, float]:
            return (a, b) if sgn > 0 else (-b, -a)

        xa, xb = _ax(4.0, 8.0)
        add("costume", bname, f"arm_{side}_core", (xa, -2.0, 12.0), (xb, 2.0, 24.0), {
            "north": arm_uv,
            "south": arm_uv,
            "east":  arm_uv,
            "west":  arm_uv,
            "up":    r53t.UV_SLEEVE_NAVY,
            "down":  r53t.UV_HAND_FINGERS,
        }, arm_uv)

        # 1 Sleek Antique-Gold Elbow Ring (0.18px proud, z=16.82..17.52)
        xa, xb = _ax(3.82, 8.18)
        add("costume", bname, f"arm_{side}_gold_cuff", (xa, -2.18, 16.82), (xb, 2.18, 17.52), {}, r53t.UV_GOLD_TRIM)

        # Sleek Brushed-Steel & Dark-Leather Forearm Bracer (0.15px proud, z=14.56..16.80)
        xa, xb = _ax(3.85, 8.15)
        add("costume", bname, f"arm_{side}_vambrace_3d", (xa, -2.15, 14.56), (xb, 2.15, 16.80), {
            "north": r53t.UV_VAMBRACE_3D,
            "south": r53t.UV_VAMBRACE_3D,
            "east":  r53t.UV_VAMBRACE_3D,
            "west":  r53t.UV_VAMBRACE_3D,
            "up":    r53t.UV_LEATHER_STRAP,
            "down":  r53t.UV_LEATHER_STRAP,
        }, r53t.UV_VAMBRACE_3D)

        # Expanded 1.42 MC-px Dark Fingerless Leather Glove (0.10px proud, z=13.12..14.54) exposing 1.12px warm voxel fingers!
        xa, xb = _ax(3.90, 8.10)
        add("costume", bname, f"arm_{side}_glove_cuff", (xa, -2.10, 13.12), (xb, 2.10, 14.54), {
            "north": r53t.UV_GLOVE_HAND,
            "south": r53t.UV_GLOVE_HAND,
            "east":  r53t.UV_GLOVE_HAND,
            "west":  r53t.UV_GLOVE_HAND,
            "up":    r53t.UV_LEATHER_STRAP,
            "down":  r53t.UV_SKIN_FINGERS_TOP,
        }, r53t.UV_GLOVE_HAND)

    # --- Legs, 3D Articulated Steel Knee-Greaves & 3D Cuffed Mahogany Leather War Boots ---
    for side, bname, sgn in (("l", "leg_l", 1.0), ("r", "leg_r", -1.0)):
        def _lx(a: float, b: float) -> tuple[float, float]:
            return (a, b) if sgn > 0 else (-b, -a)

        # Dark charcoal-umber padded war trouser leg core (z=2.8..12.0)
        xa, xb = _lx(0.06, 3.94)
        add("costume", bname, f"leg_{side}_trouser", (xa, -2.0, 2.8), (xb, 2.0, 12.0), {
            "north": r53t.UV_LEG_TROUSER,
            "south": r53t.UV_LEG_TROUSER,
            "east":  r53t.UV_LEG_TROUSER,
            "west":  r53t.UV_LEG_TROUSER,
            "up":    r53t.UV_TROUSER_BOTTOM,
            "down":  r53t.UV_TROUSER_BOTTOM,
        }, r53t.UV_LEG_TROUSER)

        # 3D Articulated Brushed-Steel Knee-Guard & Shin Greave (z=2.95..7.95, proud 0.28px!)
        xa, xb = _lx(0.02, 4.18)
        add("costume", bname, f"leg_{side}_shin_greave_3d", (xa, -2.28, 2.95), (xb, 2.18, 7.95), {
            "north": r53t.UV_GREAVE_FRONT,
            "south": r53t.UV_GREAVE_SIDE,
            "east":  r53t.UV_GREAVE_SIDE,
            "west":  r53t.UV_GREAVE_SIDE,
            "up":    r53t.UV_LEATHER_STRAP,
            "down":  r53t.UV_PAULDRON_UND,
        }, r53t.UV_GREAVE_SIDE)

        # Raised 3D Knee Poleyn Ridge (z=6.25..7.65, subtle extra front relief)
        xa, xb = _lx(0.35, 3.85)
        add("costume", bname, f"leg_{side}_knee_cop", (xa, -2.44, 6.25), (xb, -2.05, 7.65), {
            "north": r53t.UV_PAULDRON_TOP,
            "up":    r53t.UV_PAULDRON_TOP,
            "down":  r53t.UV_PAULDRON_UND,
        }, r53t.UV_PAULDRON_SIDE)

        # 3D Cuffed Dark-Mahogany Leather & Iron War Boot + Forward Toe Box (z=0.0..3.15)
        xa, xb = _lx(0.00, 4.12)
        add("costume", bname, f"boot_{side}_vamp_3d", (xa, -2.55, 0.0), (xb, 2.20, 3.10), {
            "north": r53t.UV_BOOT_FRONT,
            "up":    r53t.UV_BOOT_FRONT,
            "south": r53t.UV_BOOT_SIDE,
            "east":  r53t.UV_BOOT_SIDE,
            "west":  r53t.UV_BOOT_SIDE,
            "down":  r53t.UV_TROUSER_BOTTOM,
        }, r53t.UV_BOOT_SIDE)

    # --- Gold-Bordered Royal-Navy Cape (`cloak` bone, z=4.8..23.4; in collar_preview so Back bust renders include cape!) ---
    add("collar_preview", "cloak", "royal_cape_main", (-4.30, 2.12, 4.80), (4.30, 2.92, 23.45), {
        "south": r53t.UV_CAPE_OUTER,
        "north": r53t.UV_CAPE_INNER,
        "west":  r53t.UV_GOLD_TRIM,
        "east":  r53t.UV_GOLD_TRIM,
        "up":    r53t.UV_GOLD_TRIM,
        "down":  r53t.UV_GOLD_TRIM,
    }, r53t.UV_CAPE_OUTER)

    # ==================== 4. OPTIONAL DYNAMIC ARMOR TEST BONES ====================
    # ONLY included when `include_dynamic_armor=True` (`human_male_r53_dynamic_armor.bbmodel`)
    # so base `human_male_r53.bbmodel` spawns 100% pure without test armor covering the bespoke costume!
    if include_dynamic_armor:
        add("dynamic_armor", "armor_t1_helmet", "t1_helm_top",    (-4.65, -4.65, 31.1), (4.65, 4.65, 33.4), {}, r53t.UV_DYN_ARMOR_T1)
        add("dynamic_armor", "armor_t1_helmet", "t1_helm_back",   (-4.65, 3.30,  25.0), (4.65, 4.65, 31.2), {}, r53t.UV_DYN_ARMOR_T1)
        add("dynamic_armor", "armor_t1_helmet", "t1_helm_side_l", (3.70,  -4.50, 25.8), (4.65, 3.40, 31.2), {}, r53t.UV_DYN_ARMOR_T1)
        add("dynamic_armor", "armor_t1_helmet", "t1_helm_side_r", (-4.65, -4.50, 25.8), (-3.70, 3.40, 31.2), {}, r53t.UV_DYN_ARMOR_T1)
        add("dynamic_armor", "armor_t1_helmet", "t1_helm_brow",   (-4.65, -4.85, 30.2), (4.65, -3.80, 31.3), {}, r53t.UV_DYN_ARMOR_T1)

        add("dynamic_armor", "armor_t7_helmet", "t7_helm_top",     (-4.75, -4.75, 31.1), (4.75, 4.75, 33.7), {}, r53t.UV_DYN_ARMOR_T7)
        add("dynamic_armor", "armor_t7_helmet", "t7_helm_crest",   (-0.95, -4.95, 33.5), (0.95, 4.50, 35.6), {}, r53t.UV_DYN_ARMOR_T7)
        add("dynamic_armor", "armor_t7_helmet", "t7_helm_back",    (-4.75, 3.30,  25.0), (4.75, 4.75, 31.2), {}, r53t.UV_DYN_ARMOR_T7)
        add("dynamic_armor", "armor_t7_helmet", "t7_helm_cheek_l", (3.75,  -4.60, 25.4), (4.75, 3.40, 31.2), {}, r53t.UV_DYN_ARMOR_T7)
        add("dynamic_armor", "armor_t7_helmet", "t7_helm_cheek_r", (-4.75, -4.60, 25.4), (-3.75, 3.40, 31.2), {}, r53t.UV_DYN_ARMOR_T7)

        add("dynamic_armor", "armor_t1_chest",  "t1_chestplate", (-4.45, -2.65, 14.8), (4.45, 2.55, 24.3), {}, r53t.UV_DYN_ARMOR_T1)
        add("dynamic_armor", "armor_t1_arm_l",  "t1_gauntlet_l", (3.65,  -2.75, 11.8), (9.15, 2.75, 25.2), {}, r53t.UV_DYN_ARMOR_T1)
        add("dynamic_armor", "armor_t1_arm_r",  "t1_gauntlet_r", (-9.15, -2.75, 11.8), (-3.65, 2.75, 25.2), {}, r53t.UV_DYN_ARMOR_T1)
        add("dynamic_armor", "armor_t1_leg_l",  "t1_greave_l",   (-0.05, -2.55, 3.2),  (4.35, 2.45, 12.2), {}, r53t.UV_DYN_ARMOR_T1)
        add("dynamic_armor", "armor_t1_leg_r",  "t1_greave_r",   (-4.35, -2.55, 3.2),  (0.05, 2.45, 12.2), {}, r53t.UV_DYN_ARMOR_T1)
        add("dynamic_armor", "armor_t1_boot_l", "t1_boot_l",     (-0.10, -2.75, -0.05), (4.35, 2.45, 3.3), {}, r53t.UV_DYN_ARMOR_T1)
        add("dynamic_armor", "armor_t1_boot_r", "t1_boot_r",     (-4.35, -2.75, -0.05), (0.10, 2.45, 3.3), {}, r53t.UV_DYN_ARMOR_T1)

    return groups


# ---------------------------------------------------------------------------
# Studio Lighting & High-Resolution Rendering (1200x1200 / 1200x1500)
# ---------------------------------------------------------------------------

def setup_r53_studio(sc: bpy.types.Scene, clay_mode: bool = False) -> bpy.types.Object:
    sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.render.film_transparent = False

    world = bpy.data.worlds.new("R53_World")
    sc.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        if clay_mode:
            bg.inputs["Color"].default_value = (0.15, 0.17, 0.21, 1.0)
            bg.inputs["Strength"].default_value = 0.72
        else:
            # Grounded neutral medieval slate studio backdrop (#22262E) with balanced ambient fill
            bg.inputs["Color"].default_value = (0.18, 0.21, 0.26, 1.0)
            bg.inputs["Strength"].default_value = 0.95

    def add_light(name: str, loc: tuple[float, float, float], energy: float, color=(1.0, 1.0, 1.0), size: float = 3.2):
        ldata = bpy.data.lights.new(name, type="AREA")
        ldata.energy = energy
        ldata.color = color
        ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        direction = Vector((0.0, 0.0, 1.35)) - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lobj)

    # Note: +X in our MC-aligned rig corresponds to Viewer's Left after X-chirality mirror,
    # matching Human-Male.webp's exact upper-front-left key light direction!
    add_light("Key_UpperFrontLeft", (2.6, -3.2, 3.5), 115.0 if not clay_mode else 135.0, (1.0, 0.97, 0.93), 3.4)
    add_light("Fill_FrontRight",    (-2.8, -2.6, 2.2), 58.0 if not clay_mode else 52.0,  (0.88, 0.93, 1.0), 3.6)
    add_light("Rim_UpperBack",      (-1.2, 3.4, 3.2),  75.0 if not clay_mode else 90.0,  (0.95, 0.98, 1.0), 3.2)
    add_light("Back_Fill",          (1.6, 3.2, 1.5),   42.0, (0.92, 0.95, 1.0), 3.5)

    cam_data = bpy.data.cameras.new("R53_Cam")
    cam_data.lens = 52.0
    cam_obj = bpy.data.objects.new("R53_Cam", cam_data)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj
    return cam_obj


def mirror_saved_png_horizontally(png_path: str) -> None:
    """
    Flip rendered PNG horizontally in Blender's Image buffer so (+X_bl, +Z_bl, +Y_bl) ->
    (mc_x=+X_bl, mc_y=+Z_bl, mc_z=+Y_bl) matches Minecraft 1.21.4 pinhole chirality 100%!
    """
    img = bpy.data.images.load(png_path, check_existing=False)
    w, h = img.size[0], img.size[1]
    px = list(img.pixels)
    out = [0.0] * len(px)
    row_stride = w * 4
    for y in range(h):
        r_off = y * row_stride
        for x in range(w):
            mx = (w - 1) - x
            out[r_off + mx * 4 : r_off + mx * 4 + 4] = px[r_off + x * 4 : r_off + x * 4 + 4]
    img.pixels.foreach_set(out)
    img.filepath_raw = png_path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def render_view(
    sc: bpy.types.Scene,
    cam_obj: bpy.types.Object,
    cam_loc: tuple[float, float, float],
    target: tuple[float, float, float],
    out_png: str,
    res_w: int,
    res_h: int,
    lens: float = 55.0,
    ortho_scale: float | None = None,
) -> None:
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens

    cam_obj.location = Vector(cam_loc)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x = res_w
    sc.render.resolution_y = res_h
    sc.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    mirror_saved_png_horizontally(out_png)


# ---------------------------------------------------------------------------
# Stage 1 & Stage 2 Execution
# ---------------------------------------------------------------------------

def run_stage1() -> None:
    manifest: dict[str, Any] = {"stage": "stage1", "candidates": {}}
    for cand in ("cand_1", "cand_2", "cand_3"):
        tex_png = os.path.join(DIR_TEX, f"human_male_r53_{cand}.png")
        if not os.path.exists(tex_png):
            raise FileNotFoundError(f"Missing texture atlas: {tex_png}")

        # --- Pass A: Textured Studio Head + Collar/Pauldrons Context (1200x1200 per panel!) ---
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.fps = FPS
        _, mat = load_pixel_material(tex_png, f"Mat_human_male_r53_{cand}")
        arm_obj = build_r53_rig(sc, include_dynamic_armor_bones=False)
        groups = build_human_male_r53_geometry(sc, arm_obj, cand, mat, include_dynamic_armor=False)
        r51.author_r51_animations(arm_obj, "human_male")

        # Save Stage 1 candidate .blend & .bbmodel
        blend_p = os.path.join(DIR_BLEND, f"human_male_r53_head_{cand}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=blend_p)
        bb_p = os.path.join(DIR_BB, f"human_male_r53_head_{cand}.bbmodel")
        bb_doc = export_rigged_character_to_bbmodel(arm_obj, bb_p, tex_png, f"human_male_r53_{cand}", TEX_W, TEX_H, FPS)

        # Hide lower body for focused bust/head portrait renders (keep collar & pauldrons just like `02_head_three_quarter.png`!)
        for o in groups["costume"]:
            o.hide_render = True

        cam_obj = setup_r53_studio(sc, clay_mode=False)

        # Note: camera at (-X, -Y, +Z) views Front (-Y) + West (-X) 3/4 side, matching Human-Male.webp 1:1!
        head_views = [
            ("face_zoom",     (0.0,  -1.45, 1.77), (0.0, 0.0, 1.75), 65.0),
            ("front",         (0.0,  -1.95, 1.76), (0.0, 0.0, 1.68), 55.0),
            ("three_quarter", (-1.38,-1.52, 1.98), (0.0, 0.0, 1.67), 55.0),
            ("side",          (-2.05, 0.0,  1.76), (0.0, 0.0, 1.70), 55.0),
            ("back",          (0.0,   2.05, 1.76), (0.0, 0.0, 1.70), 55.0),
        ]
        rendered_tex = {}
        for vname, cloc, ctgt, lens in head_views:
            out_p = os.path.join(DIR_S1, f"{cand}_textured_{vname}.png")
            render_view(sc, cam_obj, cloc, ctgt, out_p, 1200, 1200, lens=lens)
            rendered_tex[vname] = out_p

        # Also render full-body gameplay-scale context for Head Candidates sheet
        for o in groups["costume"]:
            o.hide_render = False
        gp_p = os.path.join(DIR_S1, f"{cand}_full_3q_preview.png")
        render_view(sc, cam_obj, (-2.35, -2.75, 1.85), (0.0, 0.0, 1.08), gp_p, 1200, 1400, lens=52.0)
        rendered_tex["full_3q_preview"] = gp_p

        # --- Pass B: Pure Sculptural Clay Head & Hair Renders (1200x1200 per panel!) ---
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc_c = bpy.context.scene
        clay_base, clay_hair = make_clay_materials()
        arm_c = build_r53_rig(sc_c, include_dynamic_armor_bones=False)
        groups_c = build_human_male_r53_geometry(sc_c, arm_c, cand, clay_base, include_dynamic_armor=False)
        for o in groups_c["hair"]:
            o.data.materials[0] = clay_hair
        for o in groups_c["collar_preview"] + groups_c["costume"]:
            o.hide_render = True

        cam_c = setup_r53_studio(sc_c, clay_mode=True)
        clay_views = [
            ("front",         (0.0,  -1.78, 1.78), (0.0, 0.0, 1.76), 55.0),
            ("three_quarter", (-1.28,-1.42, 1.98), (0.0, 0.0, 1.76), 55.0),
            ("side",          (-1.85, 0.0,  1.78), (0.0, 0.0, 1.76), 55.0),
            ("back",          (0.0,   1.85, 1.78), (0.0, 0.0, 1.76), 55.0),
        ]
        rendered_clay = {}
        for vname, cloc, ctgt, lens in clay_views:
            out_p = os.path.join(DIR_S1, f"{cand}_clay_{vname}.png")
            render_view(sc_c, cam_c, cloc, ctgt, out_p, 1200, 1200, lens=lens)
            rendered_clay[vname] = out_p

        manifest["candidates"][cand] = {
            "hair_cluster_count": len(groups["hair"]),
            "head_part_count": len(groups["head_base"]),
            "total_pure_elements": len(bb_doc["elements"]),
            "animation_count": len(bb_doc["animations"]),
            "texture_png": tex_png,
            "blend_path": blend_p,
            "bbmodel_path": bb_p,
            "textured_renders": rendered_tex,
            "clay_renders": rendered_clay,
        }
        print(f"[R5.3 Stage 1] Completed {cand}: {len(groups['hair'])} hair clusters, {len(bb_doc['elements'])} total elements")

    with open(os.path.join(DIR_MANIFESTS, "R5_3_STAGE1_HEAD_MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)


def run_stage2(selected_cand: str = "cand_1") -> None:
    manifest: dict[str, Any] = {"stage": "stage2", "selected_candidate": selected_cand, "exports": {}}

    # Save full-body .blend & pure .bbmodel for all 3 candidates, and render full Stage 2 suite on `selected_cand`
    for cand in ("cand_1", "cand_2", "cand_3"):
        tex_png = os.path.join(DIR_TEX, f"human_male_r53_{cand}.png")
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.fps = FPS
        _, mat = load_pixel_material(tex_png, f"Mat_human_male_r53_{cand}")
        arm_obj = build_r53_rig(sc, include_dynamic_armor_bones=False)
        groups = build_human_male_r53_geometry(sc, arm_obj, cand, mat, include_dynamic_armor=False)
        hero_frames = r51.author_r51_animations(arm_obj, "human_male")

        blend_cand = os.path.join(DIR_BLEND, f"human_male_r53_{cand}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=blend_cand)
        bb_cand = os.path.join(DIR_BB, f"human_male_r53_{cand}.bbmodel")
        bb_doc = export_rigged_character_to_bbmodel(arm_obj, bb_cand, tex_png, f"human_male_r53_{cand}", TEX_W, TEX_H, FPS)
        manifest["exports"][cand] = {
            "blend": blend_cand,
            "bbmodel": bb_cand,
            "elements": len(bb_doc["elements"]),
            "animations": len(bb_doc["animations"]),
        }

        if cand == selected_cand:
            # Canonical `human_male_r53` texture, .blend, and 100% pure .bbmodel!
            canon_tex = os.path.join(DIR_TEX, "human_male_r53.png")
            with open(tex_png, "rb") as src_f, open(canon_tex, "wb") as dst_f:
                dst_f.write(src_f.read())
            canon_blend = os.path.join(DIR_BLEND, "human_male_r53.blend")
            bpy.ops.wm.save_as_mainfile(filepath=canon_blend)
            canon_bb = os.path.join(DIR_BB, "human_male_r53.bbmodel")
            canon_doc = export_rigged_character_to_bbmodel(arm_obj, canon_bb, canon_tex, "human_male_r53", TEX_W, TEX_H, FPS)
            manifest["canonical_pure_bbmodel"] = {
                "path": canon_bb,
                "texture": canon_tex,
                "blend": canon_blend,
                "elements": len(canon_doc["elements"]),
                "animations": [a["name"] for a in canon_doc["animations"]],
                "has_test_armor_elements": False,
            }

            # Render high-res 1200x1500 full-body Daylight Studio views!
            cam_obj = setup_r53_studio(sc, clay_mode=False)
            fb_views = [
                ("front",         (0.0,  -3.35, 1.18), (0.0, 0.0, 1.06), 52.0),
                ("three_quarter", (-2.25,-2.55, 1.88), (0.0, 0.0, 1.06), 52.0),
                ("side",          (-3.35, 0.0,  1.18), (0.0, 0.0, 1.06), 52.0),
                ("back",          (0.0,   3.35, 1.18), (0.0, 0.0, 1.06), 52.0),
            ]
            fb_renders = {}
            for vname, cloc, ctgt, lens in fb_views:
                out_p = os.path.join(DIR_S2, f"human_male_r53_textured_{vname}.png")
                render_view(sc, cam_obj, cloc, ctgt, out_p, 1200, 1500, lens=lens)
                fb_renders[vname] = out_p

            # Render hero animation frames (walk, run, equip_interact, rpg_skill)
            anim_renders = {}
            for aname in ("walk", "run", "equip_interact", "rpg_skill"):
                act = bpy.data.actions.get(f"{arm_obj.name}|{aname}")
                if act:
                    arm_obj.animation_data.action = act
                    if hasattr(act, "slots") and len(act.slots) > 0:
                        arm_obj.animation_data.action_slot = act.slots[0]
                    sc.frame_set(hero_frames.get(aname, 7))
                    bpy.context.view_layer.update()
                    ap = os.path.join(DIR_S2, f"human_male_r53_anim_{aname}.png")
                    render_view(sc, cam_obj, (-2.35, -2.65, 1.80), (0.0, 0.0, 1.05), ap, 900, 1125, lens=50.0)
                    anim_renders[aname] = ap

            manifest["fullbody_renders"] = fb_renders
            manifest["anim_renders"] = anim_renders

            # Full-body Clay renders (Front & 3/4 at 1200x1500)
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc_c = bpy.context.scene
            clay_base, clay_hair = make_clay_materials()
            arm_c = build_r53_rig(sc_c, include_dynamic_armor_bones=False)
            groups_c = build_human_male_r53_geometry(sc_c, arm_c, cand, clay_base, include_dynamic_armor=False)
            for o in groups_c["hair"] + groups_c["collar_preview"]:
                o.data.materials[0] = clay_hair
            cam_c = setup_r53_studio(sc_c, clay_mode=True)
            clay_fb = {}
            for vname, cloc, ctgt, lens in fb_views[:2]:
                cp = os.path.join(DIR_S2, f"human_male_r53_clay_{vname}.png")
                render_view(sc_c, cam_c, cloc, ctgt, cp, 1200, 1500, lens=lens)
                clay_fb[vname] = cp
            manifest["clay_fullbody_renders"] = clay_fb

            # Separate `human_male_r53_dynamic_armor.bbmodel` (with T1/T7 helmets & dynamic armor bones)
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc_d = bpy.context.scene
            sc_d.render.fps = FPS
            _, mat_d = load_pixel_material(canon_tex, "Mat_human_male_r53_dyn")
            arm_d = build_r53_rig(sc_d, include_dynamic_armor_bones=True)
            build_human_male_r53_geometry(sc_d, arm_d, cand, mat_d, include_dynamic_armor=True)
            r51.author_r51_animations(arm_d, "human_male")
            dyn_blend = os.path.join(DIR_BLEND, "human_male_r53_dynamic_armor.blend")
            bpy.ops.wm.save_as_mainfile(filepath=dyn_blend)
            dyn_bb = os.path.join(DIR_BB, "human_male_r53_dynamic_armor.bbmodel")
            dyn_doc = export_rigged_character_to_bbmodel(arm_d, dyn_bb, canon_tex, "human_male_r53_dynamic_armor", TEX_W, TEX_H, FPS)
            manifest["dynamic_armor_bbmodel"] = {
                "path": dyn_bb,
                "blend": dyn_blend,
                "elements": len(dyn_doc["elements"]),
                "animations": len(dyn_doc["animations"]),
            }

    with open(os.path.join(DIR_MANIFESTS, "R5_3_STAGE2_FULL_MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"[R5.3 Stage 2] Complete! Canonical pure model: {manifest['canonical_pure_bbmodel']['path']}")


def main() -> None:
    argv = sys.argv
    args_list = argv[argv.index("--") + 1 :] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["stage1", "stage2", "both"], default="stage1")
    parser.add_argument("--selected", default="cand_1")
    args = parser.parse_args(args_list)

    if args.stage in ("stage1", "both"):
        run_stage1()
    if args.stage in ("stage2", "both"):
        run_stage2(args.selected)


if __name__ == "__main__":
    import traceback
    log_file = os.path.join(DIR_MANIFESTS, "blender_run.log")
    try:
        main()
        with open(log_file, "w", encoding="utf-8") as lf:
            lf.write("SUCCESS\n")
    except Exception:
        with open(log_file, "w", encoding="utf-8") as lf:
            traceback.print_exc(file=lf)
        raise
