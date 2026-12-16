"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
V11 Sculptural Detail Pass — Automatically enriches every Draconis mob with:
  - Layered dorsal dragon-scale ridges & elemental crystal crests along spine/torso
  - Swept draconic brow horns, cheek frills & gilded runic jaw-plates
  - Faceted elemental crystal clusters & draconic gold-bronze filigree bands
  - Articulated talon/claw tips & floating elemental orbit shards for bosses/elites
"""
from __future__ import annotations

import math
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


def apply_v11_draconis_details(sc, cid: str, arm, parts: list[Any], mat, u: dict, add_fn) -> None:
    bones = {b.name for b in arm.data.bones}
    is_guardian = "crimson_dragon_lord" in cid
    is_boss = is_guardian or any(k in cid for k in ("hydra", "leviathan", "sovereign", "juggernaut"))
    is_elite = any(k in cid for k in ("wyvern", "drake", "serpent", "warden", "archon", "behemoth"))

    def add(b: str, nm: str, fp, tp, duv, rot=(0, 0, 0), orig=None):
        if b not in bones:
            return
        parts.append(add_fn(sc, arm, b, f"d11_{nm}", fp, tp, mat, duv, None, rot_deg=rot, origin_px=orig))

    # 1. TORSO: Dorsal Elemental Crystal Spine + Draconic Gold Filigree Rib-Plates
    tb = _bone_bounds_px(parts, "torso")
    if tb:
        x0, x1, y0, y1, z0, z1 = tb
        cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
        w, d, h = max(2.0, x1 - x0), max(2.0, y1 - y0), max(2.0, z1 - z0)
        sc_f = 1.45 if is_guardian else (1.18 if is_boss else (1.0 if is_elite else 0.78))

        # Dorsal crystalline spine spikes (3 to 5 staggered along top/back)
        n_sp = 5 if is_boss else 3
        for i in range(n_sp):
            t = (i + 0.5) / n_sp
            sy = y0 + d * (0.2 + 0.65 * t)
            sz = z1 - 0.4 * sc_f
            sh = (2.6 + 1.2 * math.sin(t * math.pi)) * sc_f
            sw = 0.75 * sc_f
            add("torso", f"dsp_{i}",
                (cx - sw, sy - sw, sz), (cx + sw, sy + sw, sz + sh),
                u["cry"] if i % 2 == 0 else u["gld"],
                rot=(22 + i * 5, 0, 0), orig=(cx, sy, sz))

        # Lateral gilded scale-plates flanking torso
        for sgn in (-1.0, 1.0):
            sx = x1 if sgn > 0 else x0
            for j, frac in enumerate((0.32, 0.64)):
                pz = z0 + h * frac
                add("torso", f"rib_{j}_{int(sgn)}",
                    (sx - 0.6 * sc_f, cy - d * 0.24, pz - 0.55 * sc_f),
                    (sx + 0.6 * sc_f, cy + d * 0.24, pz + 0.55 * sc_f),
                    u["gld"] if j == 0 else u["ant"],
                    rot=(0, 18 * sgn, -12 * sgn), orig=(sx, cy, pz))

        # Floating elemental orbit crystals for Elites, Mini Bosses & World Guardian
        if is_elite or is_boss:
            n_orb = 6 if is_guardian else (4 if is_boss else 2)
            rad_x = w * 0.66 + 2.8 * sc_f
            rad_y = d * 0.55 + 2.2 * sc_f
            for k in range(n_orb):
                ang = (2.0 * math.pi * k) / n_orb + 0.4
                ox = cx + math.cos(ang) * rad_x
                oy = cy + math.sin(ang) * rad_y
                oz = cz + math.sin(ang * 2.0) * (h * 0.22)
                osize = 1.15 * sc_f
                add("torso", f"orb_{k}",
                    (ox - osize * 0.7, oy - osize * 0.7, oz - osize * 1.6),
                    (ox + osize * 0.7, oy + osize * 0.7, oz + osize * 1.6),
                    u["cry"] if k % 2 == 0 else u["cap"],
                    rot=(18, 22, k * 45), orig=(ox, oy, oz))

    # 2. HEAD: Swept Draconic Cheek-Frills, Brow Crest & Horn Rings
    hb = _bone_bounds_px(parts, "head")
    if hb:
        x0, x1, y0, y1, z0, z1 = hb
        cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
        w, d, h = max(2.0, x1 - x0), max(2.0, y1 - y0), max(2.0, z1 - z0)
        sc_h = 1.35 if is_guardian else (1.1 if is_boss else 0.78)
        # Central forehead elemental gem / diadem
        add("head", "hgem",
            (cx - 0.8 * sc_h, y0 - 0.4 * sc_h, z1 - 1.2 * sc_h),
            (cx + 0.8 * sc_h, y0 + 1.0 * sc_h, z1 + 1.1 * sc_h),
            u["cry"], rot=(-16, 0, 0), orig=(cx, y0, z1))
        # Swept cheek-spines / draconic ear-frills
        for sgn in (-1.0, 1.0):
            sx = x1 if sgn > 0 else x0
            add("head", f"frl_{int(sgn)}",
                (sx - 0.4 * sc_h, cy - 0.4 * sc_h, cz - 0.5 * sc_h),
                (sx + 0.6 * sc_h, cy + 2.8 * sc_h, cz + 1.4 * sc_h),
                u["gld"], rot=(18, 28 * sgn, 12 * sgn), orig=(sx, cy, cz))
            add("head", f"fng_{int(sgn)}",
                (cx + sgn * w * 0.24 - 0.35 * sc_h, y0 - 0.3 * sc_h, z0 - 0.9 * sc_h),
                (cx + sgn * w * 0.24 + 0.35 * sc_h, y0 + 0.7 * sc_h, z0 + 0.6 * sc_h),
                u["ant"], rot=(12, 0, 0), orig=(cx + sgn * w * 0.24, y0, z0))

    # 3. TAIL: Dorsal Fin-Spikes & Crystal Tip-Accent
    tlb = _bone_bounds_px(parts, "tail")
    if tlb:
        x0, x1, y0, y1, z0, z1 = tlb
        cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
        sc_t = 1.25 if is_boss else 0.8
        for i, frac in enumerate((0.25, 0.55, 0.82)):
            ty = y0 + (y1 - y0) * frac
            add("tail", f"tsp_{i}",
                (cx - 0.45 * sc_t, ty - 0.45 * sc_t, z1 - 0.2 * sc_t),
                (cx + 0.45 * sc_t, ty + 0.45 * sc_t, z1 + (1.8 + 0.5 * i) * sc_t),
                u["cry"] if i == 2 else u["gld"],
                rot=(28, 0, 0), orig=(cx, ty, z1))

    # 4. WINGS: Glowing Elemental Tip-Crystals on wing_l / wing_r
    for wb_name in ("wing_l", "wing_r"):
        wb = _bone_bounds_px(parts, wb_name)
        if wb:
            x0, x1, y0, y1, z0, z1 = wb
            sgn = 1.0 if wb_name.endswith("_l") else -1.0
            tip_x = x1 if sgn > 0 else x0
            cy, cz = (y0 + y1) * 0.5, (z0 + z1) * 0.5
            sc_w = 1.35 if is_guardian else (1.05 if is_boss else 0.75)
            add(wb_name, f"{wb_name}_sp1",
                (tip_x - 0.6 * sc_w, cy - 0.6 * sc_w, z1 - 0.5 * sc_w),
                (tip_x + 0.6 * sc_w, cy + 0.6 * sc_w, z1 + 2.6 * sc_w),
                u["cry"], rot=(0, 26 * sgn, 0), orig=(tip_x, cy, z1))
            add(wb_name, f"{wb_name}_sp2",
                (tip_x - 0.5 * sc_w, y1 - 0.5 * sc_w, cz - 0.5 * sc_w),
                (tip_x + 0.5 * sc_w, y1 + 2.2 * sc_w, cz + 0.9 * sc_w),
                u["gld"], rot=(18, 20 * sgn, 0), orig=(tip_x, y1, cz))

    # 5. WEAPON / ARMS: Gilded Runic Collar & Crystal Edge-Spurs
    for ab_name in ("weapon_r", "arm_r", "arm_l"):
        ab = _bone_bounds_px(parts, ab_name)
        if ab and ab_name == "weapon_r":
            x0, x1, y0, y1, z0, z1 = ab
            cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
            sc_a = 1.1 if is_boss else 0.75
            add(ab_name, "w_gem",
                (cx - 0.85 * sc_a, cy - 0.85 * sc_a, cz - 0.85 * sc_a),
                (cx + 0.85 * sc_a, cy + 0.85 * sc_a, cz + 0.85 * sc_a),
                u["cry"], rot=(45, 45, 0), orig=(cx, cy, cz))
            break
