"""
ASHEN REALMS: THE ETERNAL TOWER - World 07 (AETHERION — Divine Astral Fantasy)
V16 CELESTIAL SCULPTURAL KIT:
  - add_angel_wing: Majestic soaring 2-tier feathered Seraphim wing (7 primary feathers + 5 inner gilded coverts!)
  - add_armillary_halo: 3D tilted celestial astrolabe ring with radiant starlight nodes
  - add_celestial_torso: V-tapered alabaster & white-gold cuirass with glowing Astral Core & flowing nebula cape
  - add_divine_crown: Multi-ray solar/astral crown + serene mask helmet
  - Re-exports smooth organic chains, curved horns, digitigrade legs & crystal spires from Draconis V12 kit!
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

W6_SCRIPTS = Path(__file__).resolve().parent.parent.parent / "world_06_draconis" / "scripts"
sys.path.insert(0, str(W6_SCRIPTS))

from draconis_sculpt_kit import (  # noqa: E402
    add_crystal_spire,
    add_curved_horn,
    add_digitigrade_leg,
    add_tapered_chain,
)


def add_angel_wing(add, bone: str, tag: str, shoulder_xyz: tuple[float, float, float],
                   sgn: float, span: float, u: dict, tilt_z: float = 0.0,
                   feather_uv=None, accent_uv=None) -> None:
    """Majestic 2-tier feathered Seraphim / Angel wing with soaring gilded arch & 7 fanned primary feathers!"""
    sx, sy, sz = shoulder_xyz
    f_uv = feather_uv if feather_uv is not None else u["broc"]
    a_uv = accent_uv if accent_uv is not None else u["gld"]
    tz_r = math.radians(tilt_z)
    # Wing arch joints: shoulder -> high soaring crest -> graceful swept wingtip
    ex = sx + sgn * span * 0.44
    ey = sy + span * 0.10
    ez = sz + span * (0.48 + math.sin(tz_r) * 0.35)
    tx = sx + sgn * span * 1.04
    ty = sy + span * 0.24
    tz = sz + span * (0.36 + math.sin(tz_r) * 0.50)
    t_b = max(0.85, span * 0.048)

    # Sculpted gilded upper wing-arch
    add_tapered_chain(add, bone, f"{tag}_arch", [(sx, sy, sz, t_b * 1.3), (ex, ey, ez, t_b), (tx, ty, tz, t_b * 0.65)], u, spine_fins=False, tip_style="none")

    # 7 Long Fanned Primary Feathers + 5 Inner Gilded Covert Feathers!
    n_p = 7
    for i in range(n_p):
        f = i / (n_p - 1)
        if f < 0.35:
            t1 = f / 0.35
            ax = sx + (ex - sx) * t1
            ay = sy + (ey - sy) * t1
            az = sz + (ez - sz) * t1
        else:
            t2 = (f - 0.35) / 0.65
            ax = ex + (tx - ex) * t2
            ay = ey + (ty - ey) * t2
            az = ez + (tz - ez) * t2
        # Feathers sweep downward and outward gracefully
        flen = span * (0.42 + 0.30 * math.sin(f * math.pi * 0.85))
        bx = ax + sgn * span * (0.04 + f * 0.26)
        by = ay + span * (0.14 - f * 0.04)
        bz = az - flen
        mx, my, mz = (ax + bx) * 0.5, (ay + by) * 0.5, (az + bz) * 0.5
        pitch = math.degrees(math.atan2(bz - az, max(0.01, math.hypot(bx - ax, by - ay))))
        yaw = math.degrees(math.atan2(bx - ax, by - ay))
        fw = span * 0.14
        add(bone, f"{tag}_pf{i}", (mx - fw * 0.5, my - flen * 0.5, mz - 0.7), (mx + fw * 0.5, my + flen * 0.5, mz + 0.7), f_uv if i % 3 != 0 else u["cry"], rot=(pitch, 10 * sgn, -yaw), orig=(mx, my, mz))
        if i < 5:
            # Inner shorter gilded covert feather layer
            clen = flen * 0.56
            cmx = ax + (bx - ax) * 0.28
            cmy = ay - 0.9
            cmz = az - clen * 0.5
            add(bone, f"{tag}_cf{i}", (cmx - fw * 0.44, cmy - clen * 0.48, cmz - 0.65), (cmx + fw * 0.44, cmy + clen * 0.48, cmz + 0.65), a_uv, rot=(pitch, 10 * sgn, -yaw), orig=(cmx, cmy, cmz))


def add_armillary_halo(add, bone: str, tag: str, center_xyz: tuple[float, float, float],
                       radius: float, thick: float, u: dict, n_seg: int = 8,
                       tilt_x: float = 0.0, tilt_y: float = 0.0) -> None:
    """Crisp 3D Celestial Armillary / Halo Ring with luminous starlight cardinal gems."""
    cx, cy, cz = center_xyz
    seg_len = (2.0 * math.pi * radius / n_seg) * 0.58
    for i in range(n_seg):
        ang = (2.0 * math.pi * i) / n_seg
        rx = math.cos(ang) * radius
        rz = math.sin(ang) * radius
        # Apply tilt_x around X and tilt_y around Y
        txr, tyr = math.radians(tilt_x), math.radians(tilt_y)
        y1 = -rz * math.sin(txr)
        z1 = rz * math.cos(txr)
        x2 = rx * math.cos(tyr) + z1 * math.sin(tyr)
        z2 = -rx * math.sin(tyr) + z1 * math.cos(tyr)
        px, py, pz = cx + x2, cy + y1, cz + z2
        add(bone, f"{tag}_r{i}",
            (px - seg_len, py - thick * 0.5, pz - thick * 0.5),
            (px + seg_len, py + thick * 0.5, pz + thick * 0.5),
            u["gld"] if i % 2 == 0 else u["cry"],
            rot=(tilt_x, tilt_y, math.degrees(ang) + 90), orig=(px, py, pz))


def add_celestial_torso(add, bone: str, tag: str, center_xyz: tuple[float, float, float],
                        rx: float, ry: float, rz: float, u: dict, cape: bool = True) -> None:
    """Heroic V-tapered Ivory & White-Gold Celestial Cuirass with Astral Core & Nebula Cape."""
    cx, cy, cz = center_xyz
    # Tapered waist -> broad armored upper chest -> gilded gorget
    add(bone, f"{tag}_ws", (cx - rx * 0.68, cy - ry * 0.80, cz - rz), (cx + rx * 0.68, cy + ry * 0.80, cz - rz * 0.15), u["p2"])
    add(bone, f"{tag}_ch", (cx - rx, cy - ry, cz - rz * 0.20), (cx + rx, cy + ry, cz + rz), u["p1"])
    add(bone, f"{tag}_pl", (cx - rx * 0.82, cy - ry * 1.12, cz + rz * 0.05), (cx + rx * 0.82, cy - ry * 0.72, cz + rz * 0.88), u["gld"])
    add(bone, f"{tag}_cr", (cx - rx * 0.34, cy - ry * 1.24, cz + rz * 0.22), (cx + rx * 0.34, cy - ry * 0.88, cz + rz * 0.72), u["cry"], rot=(0, 0, 45), orig=(cx, cy - ry * 1.06, cz + rz * 0.47))
    add(bone, f"{tag}_gr", (cx - rx * 0.72, cy - ry * 0.92, cz + rz * 0.88), (cx + rx * 0.72, cy + ry * 0.92, cz + rz * 1.18), u["gld"])
    if cape:
        add(bone, f"{tag}_cp", (cx - rx * 0.88, cy + ry * 0.85, cz - rz * 1.85), (cx + rx * 0.88, cy + ry * 1.18, cz + rz * 0.92), u["p2"], rot=(12, 0, 0), orig=(cx, cy + ry, cz + rz * 0.85))


def add_divine_helm(add, bone: str, tag: str, center_xyz: tuple[float, float, float],
                    scale: float, u: dict, rays: int = 5) -> None:
    """Serene Celestial Guardian Helm with Golden Sun-Ray Crown."""
    cx, cy, cz = center_xyz
    s = scale
    add(bone, f"{tag}_hd", (cx - 3.8 * s, cy - 4.0 * s, cz - 3.6 * s), (cx + 3.8 * s, cy + 4.0 * s, cz + 4.0 * s), u["p1"], {"north": u["face"]})
    add(bone, f"{tag}_bd", (cx - 4.2 * s, cy - 4.4 * s, cz + 2.4 * s), (cx + 4.2 * s, cy + 4.4 * s, cz + 4.2 * s), u["gld"])
    for i in range(rays):
        ang = -64 + (128.0 * i / max(1, rays - 1))
        rad = math.radians(ang)
        h = (6.5 + 3.0 * math.cos(rad)) * s
        add_crystal_spire(add, bone, f"{tag}_ry{i}", (cx + math.sin(rad) * 3.4 * s, cy - 0.5 * s, cz + 3.8 * s), h, 0.75 * s, u["gld"] if i % 2 == 0 else u["cry"], rot=(0, 0, -ang))
