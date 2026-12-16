"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
V12 SCULPTURAL ANATOMY KIT — Zero Boxy Slabs, Zero Floating Clutter!
Provides true high-fantasy Blockbench-style organic sculpting primitives:
  - add_sculpted_torso: Chamfered/beveled muscular dragon torso + layered belly scutes + dorsal ridge
  - add_dragon_head: Tapered snout, hinged fanged lower jaw, brow ridges, cheek frills & 3-segment curved horns
  - add_curved_horn: Smooth 3-segment curving tapered dragon horn
  - add_tapered_chain: Seamless overlapping S-curved neck or sweeping tail with dorsal fin crest
  - add_dragon_wing: True articulated bat-dragon wing with angled arm/forearm, thumb claw & 5 fanned thin membranes
  - add_digitigrade_leg: 3-joint muscular dragon leg (thigh -> angled shin -> 3 fanned claws)
  - add_crystal_spire: Tapered multi-shard elemental crystal cluster
"""
from __future__ import annotations

import math


def add_curved_horn(add, bone: str, tag: str, base_xyz: tuple[float, float, float],
                    sgn: float, length: float, thick: float, uv,
                    pitch: float = 26.0, yaw: float = 20.0, curl: float = 16.0) -> None:
    """3-segment smoothly curving & tapering dragon horn."""
    x, y, z = base_xyz
    seg_l = length / 3.0
    p_ang = pitch
    y_ang = yaw * sgn
    for i in range(3):
        t = thick * (1.0 - i * 0.28)
        rp = math.radians(p_ang)
        ry = math.radians(y_ang)
        dx = math.sin(ry) * math.cos(rp) * seg_l
        dy = math.cos(ry) * math.cos(rp) * seg_l
        dz = math.sin(rp) * seg_l
        mx, my, mz = x + dx * 0.5, y + dy * 0.5, z + dz * 0.5
        add(bone, f"{tag}_h{i}",
            (mx - t * 0.5, my - seg_l * 0.58, mz - t * 0.5),
            (mx + t * 0.5, my + seg_l * 0.58, mz + t * 0.5),
            uv, rot=(p_ang, 0, -y_ang), orig=(mx, my, mz))
        x, y, z = x + dx * 0.88, y + dy * 0.88, z + dz * 0.88
        p_ang += curl * (0.7 if i == 0 else -0.9)
        y_ang *= 0.82


def add_dragon_head(add, bone: str, tag: str, origin_xyz: tuple[float, float, float],
                    scale: float, u: dict, jaw_open: float = 16.0,
                    horn_style: str = "twin", crest: bool = True) -> None:
    """Sculpted high-fantasy dragon head: tapered skull, ridged brows, snout, fanged jaw, cheek frills & curved horns."""
    cx, cy, cz = origin_xyz
    s = scale
    # Sculpted cranium (main + chamfered top dome)
    add(bone, f"{tag}_cr", (cx - 3.6 * s, cy - 5.2 * s, cz - 2.2 * s), (cx + 3.6 * s, cy + 2.2 * s, cz + 3.2 * s), u["p1"], {"north": u["face"]})
    add(bone, f"{tag}_top", (cx - 2.6 * s, cy - 4.4 * s, cz + 2.6 * s), (cx + 2.6 * s, cy + 2.0 * s, cz + 4.0 * s), u["p1"], rot=(-8, 0, 0), orig=(cx, cy - 1.0 * s, cz + 3.2 * s))
    # Tapered 2-step snout + nostril bridge
    add(bone, f"{tag}_sn1", (cx - 2.7 * s, cy - 9.2 * s, cz - 1.4 * s), (cx + 2.7 * s, cy - 4.6 * s, cz + 2.2 * s), u["p1"], rot=(5, 0, 0), orig=(cx, cy - 5.0 * s, cz + 0.4 * s))
    add(bone, f"{tag}_sn2", (cx - 2.0 * s, cy - 11.4 * s, cz - 1.0 * s), (cx + 2.0 * s, cy - 8.6 * s, cz + 1.5 * s), u["p1"])
    add(bone, f"{tag}_ns", (cx - 0.8 * s, cy - 11.0 * s, cz + 1.2 * s), (cx + 0.8 * s, cy - 8.8 * s, cz + 2.8 * s), u["ant"], rot=(26, 0, 0), orig=(cx, cy - 9.8 * s, cz + 1.4 * s))
    # Hinged lower jaw + glowing mouth interior + twin fangs!
    add(bone, f"{tag}_jw", (cx - 2.2 * s, cy - 10.6 * s, cz - 2.8 * s), (cx + 2.2 * s, cy - 3.4 * s, cz - 1.1 * s), u["p2"], rot=(-jaw_open, 0, 0), orig=(cx, cy - 3.6 * s, cz - 1.4 * s))
    add(bone, f"{tag}_maw", (cx - 1.5 * s, cy - 9.4 * s, cz - 1.8 * s), (cx + 1.5 * s, cy - 4.8 * s, cz - 0.4 * s), u["cry"], rot=(-jaw_open * 0.4, 0, 0), orig=(cx, cy - 4.8 * s, cz - 1.2 * s))
    for sgn in (-1.0, 1.0):
        # Sharp armored brow ridge + cheek sweep-frills + upper fangs
        add(bone, f"{tag}_br_{int(sgn)}", (cx + 2.2 * sgn * s - 0.9 * s, cy - 6.0 * s, cz + 2.2 * s), (cx + 2.2 * sgn * s + 0.9 * s, cy - 1.2 * s, cz + 3.6 * s), u["gld"], rot=(12, 14 * sgn, 0), orig=(cx + 2.2 * sgn * s, cy - 3.5 * s, cz + 2.8 * s))
        add(bone, f"{tag}_fr_{int(sgn)}", (cx + 3.4 * sgn * s - 0.6 * s, cy - 2.0 * s, cz - 1.4 * s), (cx + 3.4 * sgn * s + 0.6 * s, cy + 4.0 * s, cz + 1.2 * s), u["gld"], rot=(8, 28 * sgn, 0), orig=(cx + 3.4 * sgn * s, cy - 1.0 * s, cz))
        add(bone, f"{tag}_fg_{int(sgn)}", (cx + 1.6 * sgn * s - 0.35 * s, cy - 10.6 * s, cz - 2.5 * s), (cx + 1.6 * sgn * s + 0.35 * s, cy - 9.4 * s, cz - 0.8 * s), u["ant"])
        # Curved 3-segment horns!
        if horn_style == "crown":
            add_curved_horn(add, bone, f"{tag}_hA_{int(sgn)}", (cx + 2.6 * sgn * s, cy + 0.6 * s, cz + 3.2 * s), sgn, 11.5 * s, 1.6 * s, u["ant"], pitch=32, yaw=22, curl=18)
            add_curved_horn(add, bone, f"{tag}_hB_{int(sgn)}", (cx + 3.4 * sgn * s, cy - 0.4 * s, cz + 1.6 * s), sgn, 8.0 * s, 1.15 * s, u["gld"], pitch=18, yaw=36, curl=14)
        elif horn_style == "antler":
            add_curved_horn(add, bone, f"{tag}_hA_{int(sgn)}", (cx + 2.4 * sgn * s, cy + 0.4 * s, cz + 3.2 * s), sgn, 10.5 * s, 1.3 * s, u["gld"], pitch=40, yaw=24, curl=20)
            add_curved_horn(add, bone, f"{tag}_hB_{int(sgn)}", (cx + 4.4 * sgn * s, cy + 3.6 * s, cz + 6.4 * s), sgn, 5.5 * s, 0.9 * s, u["cry"], pitch=52, yaw=36, curl=10)
        else:
            add_curved_horn(add, bone, f"{tag}_hA_{int(sgn)}", (cx + 2.6 * sgn * s, cy + 0.6 * s, cz + 3.0 * s), sgn, 8.8 * s, 1.4 * s, u["ant"], pitch=26, yaw=20, curl=16)
    if crest:
        for ci in range(3):
            add(bone, f"{tag}_cs{ci}", (cx - 0.45 * s, cy - 2.8 * s + ci * 2.4 * s, cz + 3.2 * s), (cx + 0.45 * s, cy - 1.0 * s + ci * 2.4 * s, cz + (5.8 - ci * 0.4) * s), u["cry"], rot=(28 + ci * 6, 0, 0), orig=(cx, cy - 2.0 * s + ci * 2.4 * s, cz + 3.4 * s))


def add_sculpted_torso(add, bone: str, tag: str, center_xyz: tuple[float, float, float],
                       rx: float, ry: float, rz: float, u: dict, pitch: float = -10.0,
                       n_spines: int = 4, heart_glow: bool = False) -> None:
    """Chamfered 3-tier muscular dragon torso (tapered chest -> waist -> belly scutes + dorsal crest) — zero boxy slab!"""
    cx, cy, cz = center_xyz
    # Main tapered chest & streamlined abdomen (narrower waist!)
    add(bone, f"{tag}_ch", (cx - rx, cy - ry, cz - rz * 0.72), (cx + rx, cy + ry * 0.15, cz + rz * 0.85), u["p1"], rot=(pitch, 0, 0), orig=(cx, cy, cz))
    add(bone, f"{tag}_ab", (cx - rx * 0.78, cy - ry * 0.1, cz - rz * 0.60), (cx + rx * 0.78, cy + ry, cz + rz * 0.68), u["p1"], rot=(pitch * 0.6, 0, 0), orig=(cx, cy, cz))
    # Beveled upper spine ridge (octagonal top taper)
    add(bone, f"{tag}_bk", (cx - rx * 0.62, cy - ry * 0.85, cz + rz * 0.62), (cx + rx * 0.62, cy + ry * 0.85, cz + rz * 1.06), u["dk"], rot=(pitch, 0, 0), orig=(cx, cy, cz))
    # Layered belly scutes underneath
    add(bone, f"{tag}_bl", (cx - rx * 0.72, cy - ry * 0.88, cz - rz * 0.96), (cx + rx * 0.72, cy + ry * 0.82, cz - rz * 0.48), u["p2"], rot=(pitch, 0, 0), orig=(cx, cy, cz))
    # Angled muscular rib-flanks
    for sgn in (-1.0, 1.0):
        add(bone, f"{tag}_fl_{int(sgn)}", (cx + sgn * rx * 0.82 - rx * 0.25, cy - ry * 0.75, cz - rz * 0.35), (cx + sgn * rx * 0.82 + rx * 0.25, cy + ry * 0.35, cz + rz * 0.50), u["gld"], rot=(pitch, 18 * sgn, 0), orig=(cx + sgn * rx * 0.82, cy - ry * 0.2, cz))
    # Clean dorsal crest spines
    for i in range(n_spines):
        t = (i + 0.5) / max(1, n_spines)
        sy = cy - ry * 0.72 + t * (ry * 1.48)
        sz = cz + rz * (0.98 - 0.18 * t)
        sh = rz * (0.55 + 0.28 * math.sin(t * math.pi))
        add(bone, f"{tag}_sp{i}", (cx - rx * 0.12, sy - ry * 0.10, sz), (cx + rx * 0.12, sy + ry * 0.10, sz + sh), u["cry"] if i % 2 == 0 else u["gld"], rot=(28 + i * 4, 0, 0), orig=(cx, sy, sz))
    if heart_glow:
        add(bone, f"{tag}_hrt", (cx - rx * 0.42, cy - ry * 1.08, cz - rz * 0.25), (cx + rx * 0.42, cy - ry * 0.62, cz + rz * 0.48), u["cry"], rot=(0, 0, 45), orig=(cx, cy - ry * 0.85, cz + rz * 0.1))


def add_tapered_chain(add, bone: str, tag: str, points: list[tuple[float, float, float, float]],
                      u: dict, spine_fins: bool = True, tip_style: str = "blade") -> None:
    """Seamless overlapping articulated chain (neck or sweeping tail) from [(x,y,z,radius), ...]. Zero disconnected gaps!"""
    for i in range(len(points) - 1):
        x0, y0, z0, r0 = points[i]
        x1, y1, z1, r1 = points[i + 1]
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        if dist < 0.01:
            continue
        rm = (r0 + r1) * 0.5
        mx, my, mz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
        horiz = math.hypot(dx, dy)
        pitch = math.degrees(math.atan2(dz, max(0.001, horiz)))
        yaw = math.degrees(math.atan2(dx, dy))
        ov = dist * 0.62  # generous overlap for seamless joint!
        add(bone, f"{tag}_s{i}",
            (mx - rm, my - ov, mz - rm * 0.88),
            (mx + rm, my + ov, mz + rm * 0.88),
            u["p1"] if i % 2 == 0 else u["p2"],
            rot=(pitch, 0, -yaw), orig=(mx, my, mz))
        if spine_fins:
            add(bone, f"{tag}_f{i}",
                (mx - rm * 0.16, my - dist * 0.25, mz + rm * 0.70),
                (mx + rm * 0.16, my + dist * 0.25, mz + rm * 1.65),
                u["cry"] if i % 2 == 0 else u["gld"],
                rot=(pitch + 24, 0, -yaw), orig=(mx, my, mz + rm * 0.72))
    if tip_style != "none" and len(points) >= 2:
        x0, y0, z0, _ = points[-2]
        x1, y1, z1, r1 = points[-1]
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        yaw = math.degrees(math.atan2(dx, dy))
        if tip_style == "blade":
            add(bone, f"{tag}_tip", (x1 - r1 * 0.35, y1 - r1 * 0.5, z1 - r1 * 1.4), (x1 + r1 * 0.35, y1 + r1 * 3.8, z1 + r1 * 1.8), u["cry"], rot=(12, 0, -yaw), orig=(x1, y1, z1))
        elif tip_style == "spade":
            for sgn in (-1.0, 1.0):
                add(bone, f"{tag}_sp_{int(sgn)}", (x1 + sgn * r1 * 0.2, y1 - r1 * 0.4, z1 - r1 * 0.5), (x1 + sgn * r1 * 2.8, y1 + r1 * 3.6, z1 + r1 * 0.7), u["cry"], rot=(0, 0, -yaw + 24 * sgn), orig=(x1, y1, z1))
        elif tip_style == "mace":
            add(bone, f"{tag}_mc", (x1 - r1 * 1.6, y1 - r1 * 1.6, z1 - r1 * 1.6), (x1 + r1 * 1.6, y1 + r1 * 1.6, z1 + r1 * 1.6), u["gld"], rot=(45, 45, 0), orig=(x1, y1, z1))


def add_dragon_wing(add, bone: str, tag: str, shoulder_xyz: tuple[float, float, float],
                    sgn: float, span: float, u: dict, style: str = "membrane") -> None:
    """True high-fantasy majestic swept bat-dragon wing: soaring high arm -> wrist claw -> huge outer pinion -> 6 deep fanned membranes!"""
    sx, sy, sz = shoulder_xyz
    # Key wing joints (shoulder -> soaring high wrist peak -> majestic wide outer wingtip!)
    ex, ey, ez = sx + sgn * span * 0.46, sy + span * 0.06, sz + span * 0.46
    tx, ty, tz = sx + sgn * span * 1.04, sy + span * 0.22, sz + span * 0.32
    t_bone = max(0.9, span * 0.052)

    # Leading-edge inner arm & outer forearm bones
    add_tapered_chain(add, bone, f"{tag}_arm", [(sx, sy, sz, t_bone * 1.3), (ex, ey, ez, t_bone), (tx, ty, tz, t_bone * 0.65)], u, spine_fins=False, tip_style="none")
    # Swept wing-thumb claw at wrist peak!
    add_curved_horn(add, bone, f"{tag}_th", (ex, ey - t_bone, ez + t_bone * 0.5), sgn, span * 0.18, t_bone * 0.92, u["ant"], pitch=48, yaw=14, curl=-18)

    # 6 Deep Fanned wing fingers radiating from wrist/arm + wide overlapping razor-thin membranes!
    n_f = 6
    for i in range(n_f):
        if i == 0:
            ax, ay, az = sx + sgn * span * 0.24, sy + span * 0.03, sz + span * 0.24
            bx, by, bz = sx + sgn * span * 0.18, sy + span * 0.28, sz - span * 0.32
        else:
            f2 = (i - 1) / (n_f - 2)
            ax = ex + (tx - ex) * (f2 * 0.92)
            ay = ey + (ty - ey) * (f2 * 0.92)
            az = ez + (tz - ez) * (f2 * 0.92)
            bx = ex + sgn * span * (0.04 + f2 * 0.66)
            by = ey + span * (0.36 - f2 * 0.04)
            bz = ez - span * (0.66 - f2 * 0.22)
        mx, my, mz = (ax + bx) * 0.5, (ay + by) * 0.5, (az + bz) * 0.5
        flen = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
        pitch = math.degrees(math.atan2(bz - az, max(0.01, math.hypot(bx - ax, by - ay))))
        yaw = math.degrees(math.atan2(bx - ax, by - ay))
        add(bone, f"{tag}_fg{i}", (mx - t_bone * 0.44, my - flen * 0.5, mz - t_bone * 0.44), (mx + t_bone * 0.44, my + flen * 0.5, mz + t_bone * 0.44), u["dk"] if style == "membrane" else u["gld"], rot=(pitch, 0, -yaw), orig=(mx, my, mz))
        pw = span * (0.24 if style == "membrane" else 0.15)
        m_uv = u["broc"] if style == "membrane" else (u["cry"] if i % 2 == 0 else u["p1"])
        add(bone, f"{tag}_mb{i}", (mx - pw * 0.54, my - flen * 0.48, mz - 0.85), (mx + pw * 0.54, my + flen * 0.48, mz + 0.85), m_uv, rot=(pitch, 12 * sgn, -yaw), orig=(mx, my, mz))


def add_digitigrade_leg(add, bone: str, tag: str, hip_xyz: tuple[float, float, float],
                        sgn: float, height: float, thick: float, u: dict, hind: bool = False) -> None:
    """3-joint muscular dragon leg (angled thigh -> reverse-angled shin -> foot + 3 fanned razor claws!)."""
    hx, hy, hz = hip_xyz
    kx = hx
    ky = hy + (height * 0.18 if hind else -height * 0.14)
    kz = hz - height * 0.44
    ax = hx
    ay = hy + (height * 0.24 if hind else -height * 0.04)
    az = height * 0.14
    add_tapered_chain(add, bone, f"{tag}_j", [(hx, hy, hz, thick * 1.15), (kx, ky, kz, thick * 0.82), (ax, ay, az, thick * 0.68)], u, spine_fins=False, tip_style="none")
    # Foot pad + 3 fanned talons
    add(bone, f"{tag}_ft", (ax - thick * 0.95, ay - thick * 1.25, 0.0), (ax + thick * 0.95, ay + thick * 0.95, az + thick * 0.3), u["dk"])
    for ci in (-1, 0, 1):
        cx = ax + ci * thick * 0.62
        add(bone, f"{tag}_cl{ci}", (cx - thick * 0.22, ay - thick * 2.25, 0.0), (cx + thick * 0.22, ay - thick * 0.95, thick * 0.75), u["ant"], rot=(12, 0, ci * 14), orig=(cx, ay - thick * 1.1, thick * 0.35))


def add_crystal_spire(add, bone: str, tag: str, base_xyz: tuple[float, float, float],
                      height: float, thick: float, uv, rot=(0, 0, 0)) -> None:
    """Stepped 2-tier tapered crystal spire (pointed silhouette instead of boxy cube!)."""
    x, y, z = base_xyz
    add(bone, f"{tag}_c1", (x - thick, y - thick, z), (x + thick, y + thick, z + height * 0.68), uv, rot=rot, orig=(x, y, z))
    add(bone, f"{tag}_c2", (x - thick * 0.58, y - thick * 0.58, z + height * 0.60), (x + thick * 0.58, y + thick * 0.58, z + height), uv, rot=rot, orig=(x, y, z))
