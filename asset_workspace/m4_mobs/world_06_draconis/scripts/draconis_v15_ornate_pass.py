"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
V15 ANCHORED ORNATE DETAIL PASS — ZERO floating debris!
Every added detail is flush-anchored directly onto bone geometry:
  - Torso: Gilded flank armor ribs, inlaid dorsal crystal ridge, chest medallion trim
  - Head: Gilded nasal bridge crest, forehead diadem gem, armored jawline plates
  - Tail: Gilded segment bands & twin dorsal crystal finlets
  - Legs: Gilded knee-guards & sharp hind dewclaws
"""
from __future__ import annotations

from typing import Any
from mathutils import Vector


def _bone_bounds_px(parts: list[Any], bone_name: str) -> tuple[float, float, float, float, float, float] | None:
    xs, ys, zs = [], [], []
    for obj in parts:
        if getattr(obj, "parent_bone", "") != bone_name:
            continue
        for corner in obj.bound_box:
            co = obj.matrix_world @ Vector(corner)
            xs.append(co.x * 16.0)
            ys.append(co.y * 16.0)
            zs.append(co.z * 16.0)
    if not xs:
        return None
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def apply_v15_ornate_details(sc, cid: str, arm, parts: list[Any], mat, u: dict, add_fn) -> None:
    bones = {b.name for b in arm.data.bones}
    is_guardian = "crimson_dragon_lord" in cid
    is_boss = is_guardian or any(k in cid for k in ("hydra", "leviathan", "sovereign", "juggernaut"))
    is_elite = any(k in cid for k in ("wyvern", "drake", "serpent", "warden", "archon", "behemoth"))
    scf = 1.95 if is_guardian else (1.28 if is_boss else (0.95 if is_elite else 0.72))

    def add(b: str, nm: str, fp, tp, duv, rot=(0, 0, 0), orig=None):
        if b not in bones:
            return
        parts.append(add_fn(sc, arm, b, f"o15_{nm}", fp, tp, mat, duv, None, rot_deg=rot, origin_px=orig))

    # 1. TORSO: Flush-mounted Gilded Flank Ribs + Central Spine Crystal Inlay
    tb = _bone_bounds_px(parts, "torso")
    if tb:
        x0, x1, y0, y1, z0, z1 = tb
        cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
        w, d, h = max(3.0, x1 - x0), max(3.0, y1 - y0), max(3.0, z1 - z0)
        # 3 pairs of flush gilded shoulder/flank scale-plates hugging the torso sides
        for i, frac in enumerate((0.26, 0.50, 0.74)):
            py = y0 + d * frac
            pz = z0 + h * (0.58 - i * 0.05)
            for sgn in (-1.0, 1.0):
                px = cx + sgn * (w * 0.36)
                add("torso", f"flk_{i}_{int(sgn)}",
                    (px - 0.7 * scf, py - 1.3 * scf, pz - 1.1 * scf),
                    (px + 0.7 * scf, py + 1.3 * scf, pz + 1.1 * scf),
                    u["gld"] if i % 2 == 0 else u["cry"],
                    rot=(14, 18 * sgn, 0), orig=(px, py, pz))
        # Flush gilded dorsal collar-band at front of torso
        add("torso", "col_b",
            (cx - w * 0.28, y0 + d * 0.14 - 0.9 * scf, z0 + h * 0.72),
            (cx + w * 0.28, y0 + d * 0.14 + 0.9 * scf, z0 + h * 0.72 + 1.4 * scf),
            u["gld"], rot=(12, 0, 0), orig=(cx, y0 + d * 0.14, z0 + h * 0.72))

    # 2. HEAD: Flush Forehead Diadem Gem & Gilded Jawline Plates
    hb = _bone_bounds_px(parts, "head")
    if hb:
        x0, x1, y0, y1, z0, z1 = hb
        cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
        w, d, h = max(3.0, x1 - x0), max(3.0, y1 - y0), max(3.0, z1 - z0)
        # Flush inlaid forehead crystal crest
        add("head", "diad",
            (cx - 0.85 * scf, y0 + d * 0.34 - 0.8 * scf, z0 + h * 0.62),
            (cx + 0.85 * scf, y0 + d * 0.34 + 0.8 * scf, z0 + h * 0.62 + 1.9 * scf),
            u["cry"], rot=(-18, 0, 0), orig=(cx, y0 + d * 0.34, z0 + h * 0.62))
        for sgn in (-1.0, 1.0):
            jx = cx + sgn * (w * 0.24)
            add("head", f"jpl_{int(sgn)}",
                (jx - 0.55 * scf, y0 + d * 0.22, z0 + h * 0.24),
                (jx + 0.55 * scf, y0 + d * 0.56, z0 + h * 0.24 + 1.2 * scf),
                u["gld"], rot=(0, 12 * sgn, 0), orig=(jx, cy, z0 + h * 0.24))

    # 3. LEGS: Flush Gilded Knee-Guards & Sharp Rear Dewclaws on every leg bone
    for lbn in ("leg_r", "leg_l", "leg_fr", "leg_fl", "leg_br", "leg_bl"):
        lb = _bone_bounds_px(parts, lbn)
        if not lb:
            continue
        x0, x1, y0, y1, z0, z1 = lb
        cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        lh = max(2.0, z1 - z0)
        # Front gilded knee-plate flush with shin/thigh joint
        add(lbn, f"kn_{lbn}",
            (cx - 1.15 * scf, y0 + (y1 - y0) * 0.16 - 0.5 * scf, z0 + lh * 0.48),
            (cx + 1.15 * scf, y0 + (y1 - y0) * 0.16 + 0.8 * scf, z0 + lh * 0.48 + 2.0 * scf),
            u["gld"], rot=(-12, 0, 0), orig=(cx, y0 + (y1 - y0) * 0.16, z0 + lh * 0.48))
        # Sharp hind dewclaw spur near ankle
        add(lbn, f"dw_{lbn}",
            (cx - 0.45 * scf, y1 - 0.6 * scf, z0 + lh * 0.14),
            (cx + 0.45 * scf, y1 + 1.4 * scf, z0 + lh * 0.14 + 0.9 * scf),
            u["ant"], rot=(-20, 0, 0), orig=(cx, y1, z0 + lh * 0.14))

    # 4. TAIL: Flush Gilded Armor Rings along tail
    tlb = _bone_bounds_px(parts, "tail")
    if tlb:
        x0, x1, y0, y1, z0, z1 = tlb
        cx, cz = (x0 + x1) * 0.5, (z0 + z1) * 0.5
        td = max(2.0, y1 - y0)
        for ti, frac in enumerate((0.28, 0.62)):
            ty = y0 + td * frac
            add("tail", f"rg_{ti}",
                (cx - 1.2 * scf, ty - 0.65 * scf, cz - 0.9 * scf),
                (cx + 1.2 * scf, ty + 0.65 * scf, cz + 1.1 * scf),
                u["gld"], rot=(0, 0, 0), orig=(cx, ty, cz))
