"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Movement & Skill Animation Pipeline
Upgrades all 23 World 01 .bbmodel files with:
  - Full Movement / Locomotion Suite: idle, walk, run, stagger, hurt, death
  - Archetype & Mob-Specific Skill Clips:
      * Normal (#01-#12):      attack + skill_1                              (8 clips)
      * Elite (#13-#18):       attack + skill_1 + skill_2                    (9 clips)
      * Mini Boss (#19-#22):   attack + skill_1 + skill_2 + skill_3          (10 clips)
      * World Guardian (#23):  attack + skill_1..3 + phase_2 + ultimate      (12 clips)
  - Outputs runtime-ready manifests/world_01_movement_and_skills.json for M4 AshenRPG integration.
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

MOB_ROOT = Path(__file__).resolve().parent.parent
BB_DIR = MOB_ROOT / "bbmodel"
MANIFEST_DIR = MOB_ROOT / "manifests"
NS = uuid.UUID("a54e9012-7b4d-4c88-9a21-01a417e2a001")


def det_uuid(key: str) -> str:
    return str(uuid.uuid5(NS, key))


def collect_bones(outliner: list[Any]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    def walk(nodes: list[Any]) -> None:
        for n in nodes:
            if isinstance(n, dict) and "name" in n and "uuid" in n:
                mapping[n["name"]] = n["uuid"]
                walk(n.get("children", []))
    walk(outliner)
    return mapping


def build_bb_anim(
    mob_id: str,
    clip_name: str,
    loop_mode: str,
    keyframes: list[tuple[float, dict[str, dict[str, tuple[float, float, float]]]]],
    bone_map: dict[str, str],
) -> dict[str, Any]:
    """Build a Blockbench 4.10 animation dict targeting exact bone UUIDs."""
    # Bone name aliases so clips seamlessly map across HUMANOID_STD / HUMANOID_SOVEREIGN / CONSTRUCT
    alias = {
        "torso": ("torso", "chest"),
        "pelvis": ("pelvis", "hip"),
        "waist": ("waist", "pelvis", "hip"),
        "offhand_l": ("offhand_l", "shield_l", "arm_l"),
        "shield_l": ("shield_l", "offhand_l", "arm_l"),
    }
    def resolve(bname: str) -> str | None:
        if bname in bone_map:
            return bname
        for cand in alias.get(bname, ()):
            if cand in bone_map:
                return cand
        return None

    animators: dict[str, dict[str, Any]] = {}
    max_t = 0.0
    for t, pose in keyframes:
        max_t = max(max_t, float(t))
        for raw_b, channels in pose.items():
            bname = resolve(raw_b)
            if not bname:
                continue
            buuid = bone_map[bname]
            if buuid not in animators:
                animators[buuid] = {"name": bname, "type": "bone", "keyframes": []}
            for ch_short, vec in channels.items():
                ch_full = "rotation" if ch_short == "rot" else "position"
                animators[buuid]["keyframes"].append({
                    "channel": ch_full,
                    "data_points": [{"x": f"{vec[0]:.2f}", "y": f"{vec[1]:.2f}", "z": f"{vec[2]:.2f}"}],
                    "uuid": det_uuid(f"{mob_id}:{clip_name}:{bname}:{ch_full}:{t:.3f}"),
                    "time": round(float(t), 4),
                    "color": -1,
                    "interpolation": "linear",
                })

    return {
        "uuid": det_uuid(f"{mob_id}:anim:{clip_name}"),
        "name": clip_name,
        "loop": loop_mode,
        "override": False,
        "length": round(max(0.25, max_t), 4),
        "snapping": 24,
        "selected": False,
        "anim_time_update": "",
        "blend_weight": "",
        "start_delay": "",
        "loop_delay": "",
        "animators": animators,
    }


# ==============================================================================
# ARCHETYPE BASE MOVEMENT SUITES (idle, walk, run, stagger, hurt, death)
# ==============================================================================
def humanoid_movement(heavy: bool = False, ranged: bool = False) -> dict[str, tuple[str, list]]:
    s = 0.75 if heavy else 1.0
    run_t = 0.72 if heavy else 0.56
    walk_t = 1.08 if heavy else 0.88
    return {
        "idle": ("loop", [
            (0.0, {"torso": {"rot": (2, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12 if ranged else -8, 0, -4)}, "arm_l": {"rot": (-14 if ranged else -6, 0, 4)}, "cloak": {"rot": (4, 0, 0)}}),
            (0.75, {"torso": {"rot": (5, 0, 0), "pos": (0, -0.35, 0)}, "head": {"rot": (-3, 5, 0)}, "arm_r": {"rot": (-16 if ranged else -12, 0, -6)}, "arm_l": {"rot": (-18 if ranged else -10, 0, 6)}, "cloak": {"rot": (9, 0, 0)}}),
            (1.5, {"torso": {"rot": (2, 0, 0), "pos": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12 if ranged else -8, 0, -4)}, "arm_l": {"rot": (-14 if ranged else -6, 0, 4)}, "cloak": {"rot": (4, 0, 0)}}),
        ]),
        "walk": ("loop", [
            (0.0, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (6, 4, 0)}, "leg_l": {"rot": (24 * s, 0, 0)}, "leg_r": {"rot": (-24 * s, 0, 0)}, "arm_l": {"rot": (-18 * s, 0, 0)}, "arm_r": {"rot": (16 * s, 0, 0)}, "cloak": {"rot": (10, 0, 0)}}),
            (walk_t * 0.25, {"pelvis": {"pos": (0, 0.7, 0)}, "torso": {"rot": (4, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "cloak": {"rot": (14, 0, 0)}}),
            (walk_t * 0.5, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (6, -4, 0)}, "leg_l": {"rot": (-24 * s, 0, 0)}, "leg_r": {"rot": (24 * s, 0, 0)}, "arm_l": {"rot": (18 * s, 0, 0)}, "arm_r": {"rot": (-16 * s, 0, 0)}, "cloak": {"rot": (10, 0, 0)}}),
            (walk_t * 0.75, {"pelvis": {"pos": (0, 0.7, 0)}, "torso": {"rot": (4, 0, 0)}, "leg_l": {"rot": (0, 0, 0)}, "leg_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "cloak": {"rot": (14, 0, 0)}}),
            (walk_t, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (6, 4, 0)}, "leg_l": {"rot": (24 * s, 0, 0)}, "leg_r": {"rot": (-24 * s, 0, 0)}, "arm_l": {"rot": (-18 * s, 0, 0)}, "arm_r": {"rot": (16 * s, 0, 0)}, "cloak": {"rot": (10, 0, 0)}}),
        ]),
        "run": ("loop", [
            (0.0, {"pelvis": {"pos": (0, -0.5, 0)}, "torso": {"rot": (18, 10, 0)}, "head": {"rot": (-10, 0, 0)}, "leg_l": {"rot": (42 * s, 0, 0)}, "leg_r": {"rot": (-38 * s, 0, 0)}, "arm_l": {"rot": (-36 * s, 0, 6)}, "arm_r": {"rot": (28 * s, 0, -6)}, "cloak": {"rot": (28, 0, 0)}}),
            (run_t * 0.25, {"pelvis": {"pos": (0, 1.4, 0)}, "torso": {"rot": (14, 0, 0)}, "leg_l": {"rot": (4, 0, 0)}, "leg_r": {"rot": (-4, 0, 0)}, "arm_l": {"rot": (-8, 0, 6)}, "arm_r": {"rot": (8, 0, -6)}, "cloak": {"rot": (34, 0, 0)}}),
            (run_t * 0.5, {"pelvis": {"pos": (0, -0.5, 0)}, "torso": {"rot": (18, -10, 0)}, "head": {"rot": (-10, 0, 0)}, "leg_l": {"rot": (-38 * s, 0, 0)}, "leg_r": {"rot": (42 * s, 0, 0)}, "arm_l": {"rot": (28 * s, 0, 6)}, "arm_r": {"rot": (-36 * s, 0, -6)}, "cloak": {"rot": (28, 0, 0)}}),
            (run_t * 0.75, {"pelvis": {"pos": (0, 1.4, 0)}, "torso": {"rot": (14, 0, 0)}, "leg_l": {"rot": (-4, 0, 0)}, "leg_r": {"rot": (4, 0, 0)}, "arm_l": {"rot": (8, 0, 6)}, "arm_r": {"rot": (-8, 0, -6)}, "cloak": {"rot": (34, 0, 0)}}),
            (run_t, {"pelvis": {"pos": (0, -0.5, 0)}, "torso": {"rot": (18, 10, 0)}, "head": {"rot": (-10, 0, 0)}, "leg_l": {"rot": (42 * s, 0, 0)}, "leg_r": {"rot": (-38 * s, 0, 0)}, "arm_l": {"rot": (-36 * s, 0, 6)}, "arm_r": {"rot": (28 * s, 0, -6)}, "cloak": {"rot": (28, 0, 0)}}),
        ]),
        "stagger": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}}),
            (0.18, {"pelvis": {"pos": (0, -1.6, 1.8)}, "torso": {"rot": (-24, 10, 0)}, "head": {"rot": (-28, -8, 0)}, "arm_r": {"rot": (-42, 0, -34)}, "arm_l": {"rot": (-38, 0, 34)}}),
            (0.62, {"pelvis": {"pos": (0, -2.0, 2.0)}, "torso": {"rot": (-16, -6, 0)}, "head": {"rot": (-18, 6, 0)}, "arm_r": {"rot": (-28, 0, -26)}, "arm_l": {"rot": (-24, 0, 26)}}),
            (0.95, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}}),
        ]),
        "hurt": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
            (0.10, {"torso": {"rot": (-16, 10, 0)}, "head": {"rot": (-18, -12, 0)}, "arm_r": {"rot": (-20, 0, -16)}}),
            (0.35, {"torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}}),
        ]),
        "death": ("hold", [
            (0.0, {"pelvis": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}}),
            (0.35, {"pelvis": {"pos": (0, -4.0, 2.0), "rot": (-22, 0, 8)}, "torso": {"rot": (-18, 0, 0)}, "arm_r": {"rot": (-45, 0, -30)}, "arm_l": {"rot": (-35, 0, 28)}}),
            (0.85, {"pelvis": {"pos": (0, -12.0, 6.0), "rot": (-84, 0, 12)}, "torso": {"rot": (-10, 0, 0)}, "head": {"rot": (18, 14, 0)}, "arm_r": {"rot": (-78, 0, -46)}, "arm_l": {"rot": (-64, 0, 42)}}),
            (1.25, {"pelvis": {"pos": (0, -13.0, 6.5), "rot": (-88, 0, 12)}, "torso": {"rot": (-8, 0, 0)}, "head": {"rot": (22, 16, 0)}}),
        ]),
    }


def quadruped_movement(heavy: bool = False) -> dict[str, tuple[str, list]]:
    s = 0.72 if heavy else 1.0
    run_t = 0.64 if heavy else 0.48
    walk_t = 0.96 if heavy else 0.76
    return {
        "idle": ("loop", [
            (0.0, {"body": {"pos": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}, "tail_base": {"rot": (0, 8, 0)}}),
            (0.75, {"body": {"pos": (0, -0.4, 0)}, "chest": {"rot": (4, 0, 0)}, "head": {"rot": (5, 6, 0)}, "jaw": {"rot": (12, 0, 0)}, "tail_base": {"rot": (6, -10, 0)}}),
            (1.5, {"body": {"pos": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}, "tail_base": {"rot": (0, 8, 0)}}),
        ]),
        "walk": ("loop", [
            (0.0, {"body": {"pos": (0, 0, 0)}, "leg_fl": {"rot": (24 * s, 0, 0)}, "leg_br": {"rot": (24 * s, 0, 0)}, "leg_fr": {"rot": (-24 * s, 0, 0)}, "leg_bl": {"rot": (-24 * s, 0, 0)}, "tail_base": {"rot": (0, 10, 0)}}),
            (walk_t * 0.5, {"body": {"pos": (0, 0.5, 0)}, "leg_fl": {"rot": (-24 * s, 0, 0)}, "leg_br": {"rot": (-24 * s, 0, 0)}, "leg_fr": {"rot": (24 * s, 0, 0)}, "leg_bl": {"rot": (24 * s, 0, 0)}, "tail_base": {"rot": (0, -10, 0)}}),
            (walk_t, {"body": {"pos": (0, 0, 0)}, "leg_fl": {"rot": (24 * s, 0, 0)}, "leg_br": {"rot": (24 * s, 0, 0)}, "leg_fr": {"rot": (-24 * s, 0, 0)}, "leg_bl": {"rot": (-24 * s, 0, 0)}, "tail_base": {"rot": (0, 10, 0)}}),
        ]),
        "run": ("loop", [
            (0.0, {"body": {"pos": (0, 1.4, 0), "rot": (-10, 0, 0)}, "chest": {"rot": (-8, 0, 0)}, "head": {"rot": (12, 0, 0)}, "jaw": {"rot": (18, 0, 0)}, "leg_fl": {"rot": (42 * s, 0, 0)}, "leg_fr": {"rot": (34 * s, 0, 0)}, "leg_bl": {"rot": (-38 * s, 0, 0)}, "leg_br": {"rot": (-30 * s, 0, 0)}, "tail_base": {"rot": (-14, 0, 0)}}),
            (run_t * 0.5, {"body": {"pos": (0, -0.8, 0), "rot": (10, 0, 0)}, "chest": {"rot": (8, 0, 0)}, "head": {"rot": (-6, 0, 0)}, "jaw": {"rot": (10, 0, 0)}, "leg_fl": {"rot": (-34 * s, 0, 0)}, "leg_fr": {"rot": (-42 * s, 0, 0)}, "leg_bl": {"rot": (32 * s, 0, 0)}, "leg_br": {"rot": (40 * s, 0, 0)}, "tail_base": {"rot": (10, 0, 0)}}),
            (run_t, {"body": {"pos": (0, 1.4, 0), "rot": (-10, 0, 0)}, "chest": {"rot": (-8, 0, 0)}, "head": {"rot": (12, 0, 0)}, "jaw": {"rot": (18, 0, 0)}, "leg_fl": {"rot": (42 * s, 0, 0)}, "leg_fr": {"rot": (34 * s, 0, 0)}, "leg_bl": {"rot": (-38 * s, 0, 0)}, "leg_br": {"rot": (-30 * s, 0, 0)}, "tail_base": {"rot": (-14, 0, 0)}}),
        ]),
        "stagger": ("once", [
            (0.0, {"body": {"rot": (0, 0, 0)}, "neck": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
            (0.18, {"body": {"pos": (0, -1.2, 2.0), "rot": (-16, 0, 10)}, "neck": {"rot": (-22, 12, 0)}, "head": {"rot": (-18, -14, 0)}, "jaw": {"rot": (34, 0, 0)}}),
            (0.65, {"body": {"pos": (0, -1.0, 1.5), "rot": (-10, 0, -8)}, "neck": {"rot": (-12, -10, 0)}, "head": {"rot": (-10, 10, 0)}, "jaw": {"rot": (22, 0, 0)}}),
            (0.95, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "neck": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (0, 0, 0)}}),
        ]),
        "hurt": ("once", [
            (0.0, {"chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
            (0.10, {"chest": {"rot": (-14, 8, 0)}, "head": {"rot": (-20, -12, 0)}, "jaw": {"rot": (26, 0, 0)}}),
            (0.35, {"chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (0, 0, 0)}}),
        ]),
        "death": ("hold", [
            (0.0, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}}),
            (0.40, {"body": {"pos": (0, -4.5, 0), "rot": (12, 0, 48)}, "head": {"rot": (18, 0, 16)}, "jaw": {"rot": (28, 0, 0)}}),
            (0.95, {"body": {"pos": (0, -8.5, 0), "rot": (6, 0, 86)}, "head": {"rot": (22, 0, 22)}, "leg_fl": {"rot": (32, 0, 0)}, "leg_fr": {"rot": (-22, 0, 0)}}),
        ]),
    }


def construct_movement() -> dict[str, tuple[str, list]]:
    return {
        "idle": ("loop", [
            (0.0, {"torso": {"rot": (2, 0, 0)}, "core_crystal": {"pos": (0, 0, 0)}, "arm_r": {"rot": (-6, 0, -4)}, "arm_l": {"rot": (-6, 0, 4)}}),
            (0.85, {"torso": {"rot": (5, 0, 0), "pos": (0, -0.5, 0)}, "core_crystal": {"pos": (0, 0, -0.45)}, "arm_r": {"rot": (-10, 0, -6)}, "arm_l": {"rot": (-10, 0, 6)}}),
            (1.70, {"torso": {"rot": (2, 0, 0), "pos": (0, 0, 0)}, "core_crystal": {"pos": (0, 0, 0)}, "arm_r": {"rot": (-6, 0, -4)}, "arm_l": {"rot": (-6, 0, 4)}}),
        ]),
        "walk": ("loop", [
            (0.0, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (6, 6, 4)}, "leg_l": {"rot": (20, 0, 0)}, "leg_r": {"rot": (-20, 0, 0)}, "arm_l": {"rot": (-16, 0, 6)}, "arm_r": {"rot": (14, 0, -6)}}),
            (0.60, {"pelvis": {"pos": (0, 0.8, 0)}, "torso": {"rot": (6, -6, -4)}, "leg_l": {"rot": (-20, 0, 0)}, "leg_r": {"rot": (20, 0, 0)}, "arm_l": {"rot": (14, 0, 6)}, "arm_r": {"rot": (-16, 0, -6)}}),
            (1.20, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (6, 6, 4)}, "leg_l": {"rot": (20, 0, 0)}, "leg_r": {"rot": (-20, 0, 0)}, "arm_l": {"rot": (-16, 0, 6)}, "arm_r": {"rot": (14, 0, -6)}}),
        ]),
        "run": ("loop", [
            (0.0, {"pelvis": {"pos": (0, -0.8, 0)}, "torso": {"rot": (16, 10, 6)}, "leg_l": {"rot": (30, 0, 0)}, "leg_r": {"rot": (-28, 0, 0)}, "arm_l": {"rot": (-30, 0, 10)}, "arm_r": {"rot": (24, 0, -10)}}),
            (0.42, {"pelvis": {"pos": (0, 1.2, 0)}, "torso": {"rot": (16, -10, -6)}, "leg_l": {"rot": (-28, 0, 0)}, "leg_r": {"rot": (30, 0, 0)}, "arm_l": {"rot": (24, 0, 10)}, "arm_r": {"rot": (-30, 0, -10)}}),
            (0.84, {"pelvis": {"pos": (0, -0.8, 0)}, "torso": {"rot": (16, 10, 6)}, "leg_l": {"rot": (30, 0, 0)}, "leg_r": {"rot": (-28, 0, 0)}, "arm_l": {"rot": (-30, 0, 10)}, "arm_r": {"rot": (24, 0, -10)}}),
        ]),
        "stagger": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}}),
            (0.22, {"pelvis": {"pos": (0, -2.0, 2.2)}, "torso": {"rot": (-22, 8, 0)}, "head": {"rot": (-24, 0, 0)}, "arm_r": {"rot": (-36, 0, -32)}, "arm_l": {"rot": (-36, 0, 32)}}),
            (0.75, {"pelvis": {"pos": (0, -2.4, 2.4)}, "torso": {"rot": (-14, -6, 0)}, "arm_r": {"rot": (-24, 0, -22)}, "arm_l": {"rot": (-24, 0, 22)}}),
            (1.10, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}}),
        ]),
        "hurt": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}}),
            (0.12, {"torso": {"rot": (-12, 8, 0)}, "head": {"rot": (-14, -10, 0)}}),
            (0.40, {"torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
        ]),
        "death": ("hold", [
            (0.0, {"pelvis": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}}),
            (0.45, {"pelvis": {"pos": (0, -6.0, 0), "rot": (18, 0, 0)}, "torso": {"rot": (24, 0, 0)}, "arm_r": {"rot": (45, 0, -28)}, "arm_l": {"rot": (45, 0, 28)}}),
            (1.15, {"pelvis": {"pos": (0, -16.0, 0), "rot": (84, 0, 0)}, "torso": {"rot": (12, 0, 0)}, "head": {"rot": (-20, 0, 0)}}),
        ]),
    }


def avian_movement() -> dict[str, tuple[str, list]]:
    return {
        "idle": ("loop", [
            (0.0, {"body_core": {"pos": (0, 0, 0)}, "wing_l": {"rot": (0, 0, 12)}, "wing_r": {"rot": (0, 0, -12)}, "tail_wisp": {"rot": (4, 0, 0)}}),
            (0.45, {"body_core": {"pos": (0, 1.4, 0)}, "wing_l": {"rot": (0, 0, -34)}, "wing_r": {"rot": (0, 0, 34)}, "tail_wisp": {"rot": (-6, 0, 0)}}),
            (0.90, {"body_core": {"pos": (0, 0, 0)}, "wing_l": {"rot": (0, 0, 12)}, "wing_r": {"rot": (0, 0, -12)}, "tail_wisp": {"rot": (4, 0, 0)}}),
        ]),
        "walk": ("loop", [
            (0.0, {"body_core": {"pos": (0, 0.5, 0), "rot": (10, 0, 0)}, "wing_l": {"rot": (0, 0, 26)}, "wing_r": {"rot": (0, 0, -26)}}),
            (0.32, {"body_core": {"pos": (0, 2.2, 0), "rot": (6, 0, 0)}, "wing_l": {"rot": (0, 0, -42)}, "wing_r": {"rot": (0, 0, 42)}}),
            (0.64, {"body_core": {"pos": (0, 0.5, 0), "rot": (10, 0, 0)}, "wing_l": {"rot": (0, 0, 26)}, "wing_r": {"rot": (0, 0, -26)}}),
        ]),
        "run": ("loop", [
            (0.0, {"body_core": {"pos": (0, 1.0, 0), "rot": (24, 0, 0)}, "head": {"rot": (-16, 0, 0)}, "wing_l": {"rot": (0, 0, 44)}, "wing_r": {"rot": (0, 0, -44)}}),
            (0.20, {"body_core": {"pos": (0, 3.0, 0), "rot": (18, 0, 0)}, "head": {"rot": (-12, 0, 0)}, "wing_l": {"rot": (0, 0, -54)}, "wing_r": {"rot": (0, 0, 54)}}),
            (0.40, {"body_core": {"pos": (0, 1.0, 0), "rot": (24, 0, 0)}, "head": {"rot": (-16, 0, 0)}, "wing_l": {"rot": (0, 0, 44)}, "wing_r": {"rot": (0, 0, -44)}}),
        ]),
        "stagger": ("once", [
            (0.0, {"body_core": {"rot": (0, 0, 0)}}),
            (0.18, {"body_core": {"pos": (0, -2.0, 2.0), "rot": (-28, 0, 22)}, "wing_l": {"rot": (0, 0, 58)}, "wing_r": {"rot": (0, 0, -58)}}),
            (0.65, {"body_core": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "wing_l": {"rot": (0, 0, 0)}, "wing_r": {"rot": (0, 0, 0)}}),
        ]),
        "hurt": ("once", [
            (0.0, {"body_core": {"rot": (0, 0, 0)}}),
            (0.10, {"body_core": {"rot": (-20, 14, 0)}, "wing_l": {"rot": (0, 0, 40)}, "wing_r": {"rot": (0, 0, -40)}}),
            (0.32, {"body_core": {"rot": (0, 0, 0)}, "wing_l": {"rot": (0, 0, 0)}, "wing_r": {"rot": (0, 0, 0)}}),
        ]),
        "death": ("hold", [
            (0.0, {"body_core": {"pos": (0, 0, 0), "rot": (0, 0, 0)}}),
            (0.45, {"body_core": {"pos": (0, -5.0, 0), "rot": (42, 0, 72)}, "wing_l": {"rot": (0, 0, -60)}, "wing_r": {"rot": (0, 0, 50)}}),
            (0.85, {"body_core": {"pos": (0, -7.0, 0), "rot": (12, 0, 92)}, "wing_l": {"rot": (0, 0, -75)}, "wing_r": {"rot": (0, 0, 68)}}),
        ]),
    }


# ==============================================================================
# SIGNATURE COMBAT & SKILL ANIMATION TEMPLATES (Soulslike Windup -> Strike -> Recovery)
# ==============================================================================
SKILL_CLIPS: dict[str, tuple[str, list]] = {
    # --- Humanoid Melee ---
    "h_slash": ("once", [
        (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}}),
        (0.22, {"torso": {"rot": (-10, -28, 0)}, "arm_r": {"rot": (-118, -18, -14)}, "arm_l": {"rot": (-24, 16, 10)}}),
        (0.36, {"torso": {"rot": (18, 34, 0)}, "arm_r": {"rot": (46, 22, 12)}, "weapon_r": {"rot": (24, 0, 0)}}),
        (0.70, {"torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (0, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
    ]),
    "h_overhead_cleave": ("once", [
        (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}}),
        (0.38, {"pelvis": {"pos": (0, 1.2, 0)}, "torso": {"rot": (-22, -16, 0)}, "arm_r": {"rot": (-154, -10, -12)}, "arm_l": {"rot": (-140, 12, 12)}, "weapon_r": {"rot": (-26, 0, 0)}}),
        (0.54, {"pelvis": {"pos": (0, -2.4, -2.0)}, "torso": {"rot": (34, 18, 0)}, "arm_r": {"rot": (52, 14, 10)}, "arm_l": {"rot": (42, -10, -8)}, "weapon_r": {"rot": (36, 0, 0)}}),
        (0.72, {"pelvis": {"pos": (0, -2.2, -2.0)}, "torso": {"rot": (30, 16, 0)}, "arm_r": {"rot": (48, 12, 8)}}),
        (1.15, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
    ]),
    "h_shield_bash": ("once", [
        (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_l": {"rot": (-18, 0, 0)}}),
        (0.28, {"torso": {"rot": (-8, 26, 0)}, "arm_l": {"rot": (-62, -22, 16)}, "arm_r": {"rot": (24, 0, -14)}}),
        (0.44, {"pelvis": {"pos": (0, -1.0, -3.2)}, "torso": {"rot": (18, -32, 0)}, "arm_l": {"rot": (-94, 24, -12)}, "shield_l": {"rot": (12, 0, 0)}}),
        (0.88, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_l": {"rot": (-18, 0, 0)}, "arm_r": {"rot": (0, 0, 0)}, "shield_l": {"rot": (0, 0, 0)}}),
    ]),
    "h_whirlwind": ("once", [
        (0.0, {"pelvis": {"rot": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}}),
        (0.30, {"pelvis": {"rot": (0, -45, 0)}, "torso": {"rot": (12, -22, 0)}, "arm_r": {"rot": (-84, -40, -68)}, "arm_l": {"rot": (-74, 30, 58)}}),
        (0.55, {"pelvis": {"rot": (0, 140, 0)}, "torso": {"rot": (16, 20, 0)}, "arm_r": {"rot": (-86, 20, -76)}, "arm_l": {"rot": (-76, -20, 64)}}),
        (0.80, {"pelvis": {"rot": (0, 320, 0)}, "torso": {"rot": (14, 14, 0)}, "arm_r": {"rot": (-84, 15, -72)}, "arm_l": {"rot": (-72, -15, 60)}}),
        (1.20, {"pelvis": {"rot": (0, 360, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}}),
    ]),
    "h_rally_shout": ("once", [
        (0.0, {"torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
        (0.32, {"torso": {"rot": (-18, 0, 0)}, "head": {"rot": (-28, 0, 0)}, "arm_r": {"rot": (-146, 0, -24)}, "arm_l": {"rot": (-146, 0, 24)}}),
        (0.72, {"torso": {"rot": (-14, 0, 0)}, "head": {"rot": (-24, 0, 0)}, "arm_r": {"rot": (-152, 0, -32)}, "arm_l": {"rot": (-152, 0, 32)}}),
        (1.10, {"torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}}),
    ]),
    "h_ranged_shot": ("once", [
        (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_l": {"rot": (-20, 0, 0)}, "arm_r": {"rot": (-20, 0, 0)}}),
        (0.32, {"torso": {"rot": (-4, -36, 0)}, "head": {"rot": (0, 32, 0)}, "arm_l": {"rot": (-88, 28, 0)}, "arm_r": {"rot": (-92, -12, -24)}}),
        (0.52, {"torso": {"rot": (-6, -40, 0)}, "head": {"rot": (0, 36, 0)}, "arm_l": {"rot": (-90, 30, 0)}, "arm_r": {"rot": (-94, -26, -34)}}),
        (0.62, {"torso": {"rot": (6, -24, 0)}, "arm_l": {"rot": (-82, 22, 0)}, "arm_r": {"rot": (-68, 12, -14)}}),
        (0.95, {"torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_l": {"rot": (-14, 0, 0)}, "arm_r": {"rot": (-14, 0, 0)}}),
    ]),
    "h_volley_barrage": ("once", [
        (0.0, {"torso": {"rot": (0, -28, 0)}, "arm_l": {"rot": (-84, 24, 0)}, "arm_r": {"rot": (-86, -18, -22)}}),
        (0.24, {"torso": {"rot": (-12, -32, 0)}, "arm_l": {"rot": (-108, 26, 0)}, "arm_r": {"rot": (-110, -24, -30)}}),
        (0.38, {"torso": {"rot": (2, -24, 0)}, "arm_l": {"rot": (-98, 20, 0)}, "arm_r": {"rot": (-82, 8, -16)}}),
        (0.54, {"torso": {"rot": (-12, -32, 0)}, "arm_l": {"rot": (-108, 26, 0)}, "arm_r": {"rot": (-110, -24, -30)}}),
        (0.68, {"torso": {"rot": (4, -20, 0)}, "arm_l": {"rot": (-96, 18, 0)}, "arm_r": {"rot": (-78, 12, -14)}}),
        (1.05, {"torso": {"rot": (0, 0, 0)}, "arm_l": {"rot": (-14, 0, 0)}, "arm_r": {"rot": (-14, 0, 0)}}),
    ]),
    "h_halberd_sweep": ("once", [
        (0.0, {"torso": {"rot": (0, 0, 0)}}),
        (0.34, {"torso": {"rot": (6, -52, 0)}, "arm_r": {"rot": (-74, -36, -42)}, "arm_l": {"rot": (-68, -24, 18)}}),
        (0.52, {"pelvis": {"pos": (0, -1.2, -1.8)}, "torso": {"rot": (14, 58, 0)}, "arm_r": {"rot": (-68, 42, -32)}, "arm_l": {"rot": (-64, 34, 16)}}),
        (0.98, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}}),
    ]),
    "h_guardian_nova": ("once", [
        (0.0, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}}),
        (0.45, {"pelvis": {"pos": (0, -3.5, 0)}, "torso": {"rot": (22, 0, 0)}, "head": {"rot": (18, 0, 0)}, "arm_r": {"rot": (-42, 24, 18)}, "arm_l": {"rot": (-42, -24, -18)}}),
        (0.75, {"pelvis": {"pos": (0, 2.4, 0)}, "torso": {"rot": (-24, 0, 0)}, "head": {"rot": (-28, 0, 0)}, "arm_r": {"rot": (-124, -18, -58)}, "arm_l": {"rot": (-124, 18, 58)}}),
        (1.15, {"pelvis": {"pos": (0, 1.2, 0)}, "torso": {"rot": (-16, 0, 0)}, "arm_r": {"rot": (-110, -14, -48)}, "arm_l": {"rot": (-110, 14, 48)}}),
        (1.55, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}}),
    ]),
    "h_guardian_ultimate": ("once", [
        (0.0, {"pelvis": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}}),
        (0.55, {"pelvis": {"pos": (0, 3.2, 0), "rot": (0, -36, 0)}, "torso": {"rot": (-28, -22, 0)}, "head": {"rot": (-24, 0, 0)}, "arm_r": {"rot": (-162, -16, -24)}, "arm_l": {"rot": (-120, 22, 32)}, "weapon_r": {"rot": (-30, 0, 0)}}),
        (0.88, {"pelvis": {"pos": (0, 3.8, 0), "rot": (0, -40, 0)}, "torso": {"rot": (-30, -24, 0)}, "arm_r": {"rot": (-166, -18, -26)}}),
        (1.06, {"pelvis": {"pos": (0, -4.2, -4.8), "rot": (0, 38, 0)}, "torso": {"rot": (42, 32, 0)}, "arm_r": {"rot": (58, 22, 16)}, "arm_l": {"rot": (28, -26, -18)}, "weapon_r": {"rot": (44, 0, 0)}}),
        (1.42, {"pelvis": {"pos": (0, -3.8, -4.5), "rot": (0, 34, 0)}, "torso": {"rot": (38, 28, 0)}, "arm_r": {"rot": (52, 18, 12)}}),
        (1.90, {"pelvis": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
    ]),

    # --- Quadruped Beast Skills ---
    "q_bite": ("once", [
        (0.0, {"chest": {"rot": (0, 0, 0)}, "neck": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}}),
        (0.22, {"chest": {"rot": (-14, 0, 0)}, "neck": {"rot": (-16, 0, 0)}, "head": {"rot": (-12, 0, 0)}, "jaw": {"rot": (44, 0, 0)}}),
        (0.36, {"body": {"pos": (0, 0, -2.8)}, "chest": {"rot": (16, 0, 0)}, "neck": {"rot": (22, 0, 0)}, "head": {"rot": (14, 0, 0)}, "jaw": {"rot": (2, 0, 0)}}),
        (0.72, {"body": {"pos": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "neck": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}}),
    ]),
    "q_lunge_pounce": ("once", [
        (0.0, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}}),
        (0.30, {"body": {"pos": (0, -2.8, 2.2), "rot": (18, 0, 0)}, "chest": {"rot": (12, 0, 0)}, "head": {"rot": (-16, 0, 0)}, "jaw": {"rot": (40, 0, 0)}, "leg_fl": {"rot": (-28, 0, 0)}, "leg_fr": {"rot": (-28, 0, 0)}}),
        (0.52, {"body": {"pos": (0, 4.2, -5.2), "rot": (-22, 0, 0)}, "chest": {"rot": (-14, 0, 0)}, "leg_fl": {"rot": (56, 0, 0)}, "leg_fr": {"rot": (56, 0, 0)}, "leg_bl": {"rot": (-48, 0, 0)}, "leg_br": {"rot": (-48, 0, 0)}, "jaw": {"rot": (48, 0, 0)}}),
        (0.70, {"body": {"pos": (0, -1.6, -4.0), "rot": (12, 0, 0)}, "jaw": {"rot": (2, 0, 0)}, "leg_fl": {"rot": (18, 0, 0)}, "leg_fr": {"rot": (18, 0, 0)}}),
        (1.08, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}, "leg_fl": {"rot": (0, 0, 0)}, "leg_fr": {"rot": (0, 0, 0)}, "leg_bl": {"rot": (0, 0, 0)}, "leg_br": {"rot": (0, 0, 0)}}),
    ]),
    "q_rear_slam": ("once", [
        (0.0, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}}),
        (0.42, {"body": {"pos": (0, 3.8, 2.0), "rot": (-38, 0, 0)}, "chest": {"rot": (-22, 0, 0)}, "head": {"rot": (-18, 0, 0)}, "jaw": {"rot": (46, 0, 0)}, "leg_fl": {"rot": (-62, 0, 18)}, "leg_fr": {"rot": (-62, 0, -18)}}),
        (0.62, {"body": {"pos": (0, -2.6, -3.2), "rot": (24, 0, 0)}, "chest": {"rot": (18, 0, 0)}, "head": {"rot": (16, 0, 0)}, "jaw": {"rot": (8, 0, 0)}, "leg_fl": {"rot": (38, 0, 0)}, "leg_fr": {"rot": (38, 0, 0)}}),
        (1.12, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}, "leg_fl": {"rot": (0, 0, 0)}, "leg_fr": {"rot": (0, 0, 0)}}),
    ]),
    "q_howl_roar": ("once", [
        (0.0, {"chest": {"rot": (0, 0, 0)}, "neck": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
        (0.32, {"body": {"pos": (0, 1.4, 0), "rot": (-16, 0, 0)}, "chest": {"rot": (-14, 0, 0)}, "neck": {"rot": (-26, 0, 0)}, "head": {"rot": (-32, 0, 0)}, "jaw": {"rot": (52, 0, 0)}}),
        (0.82, {"body": {"pos": (0, 1.6, 0), "rot": (-18, 0, 0)}, "chest": {"rot": (-16, 0, 0)}, "neck": {"rot": (-28, 6, 0)}, "head": {"rot": (-34, -6, 0)}, "jaw": {"rot": (56, 0, 0)}}),
        (1.22, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "neck": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}}),
    ]),
    "q_gore_charge": ("once", [
        (0.0, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}}),
        (0.34, {"body": {"pos": (0, -1.6, 2.8), "rot": (16, 0, 0)}, "neck": {"rot": (24, 0, 0)}, "head": {"rot": (28, 0, 0)}, "leg_fl": {"rot": (-30, 0, 0)}, "leg_fr": {"rot": (26, 0, 0)}}),
        (0.62, {"body": {"pos": (0, 0.8, -5.6), "rot": (-12, 0, 0)}, "neck": {"rot": (-18, 0, 0)}, "head": {"rot": (-28, 0, 0)}, "jaw": {"rot": (32, 0, 0)}}),
        (1.05, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "neck": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}, "leg_fl": {"rot": (0, 0, 0)}, "leg_fr": {"rot": (0, 0, 0)}}),
    ]),

    # --- Heavy Construct Skills ---
    "c_heavy_smash": ("once", [
        (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}}),
        (0.42, {"pelvis": {"pos": (0, 1.4, 0)}, "torso": {"rot": (-24, -20, 0)}, "arm_r": {"rot": (-146, -12, -16)}, "arm_l": {"rot": (-44, 16, 18)}}),
        (0.62, {"pelvis": {"pos": (0, -3.2, -2.4)}, "torso": {"rot": (36, 22, 0)}, "arm_r": {"rot": (48, 16, 10)}, "weapon_r": {"rot": (32, 0, 0)}}),
        (1.18, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "arm_l": {"rot": (-8, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
    ]),
    "c_seismic_quake": ("once", [
        (0.0, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}}),
        (0.48, {"pelvis": {"pos": (0, 2.4, 0)}, "torso": {"rot": (-26, 0, 0)}, "core_crystal": {"pos": (0, 0, -1.2)}, "arm_r": {"rot": (-156, 0, -24)}, "arm_l": {"rot": (-156, 0, 24)}}),
        (0.68, {"pelvis": {"pos": (0, -5.0, -2.0)}, "torso": {"rot": (44, 0, 0)}, "core_crystal": {"pos": (0, 0, -1.8)}, "arm_r": {"rot": (54, 0, -12)}, "arm_l": {"rot": (54, 0, 12)}}),
        (1.00, {"pelvis": {"pos": (0, -4.6, -2.0)}, "torso": {"rot": (40, 0, 0)}}),
        (1.45, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "core_crystal": {"pos": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "arm_l": {"rot": (-8, 0, 0)}}),
    ]),
    "c_pillar_sweep": ("once", [
        (0.0, {"torso": {"rot": (0, 0, 0)}}),
        (0.44, {"torso": {"rot": (8, -56, 0)}, "arm_r": {"rot": (-84, -34, -46)}, "weapon_r": {"rot": (-24, 0, 0)}}),
        (0.66, {"pelvis": {"pos": (0, -2.0, -2.0)}, "torso": {"rot": (16, 62, 0)}, "arm_r": {"rot": (-72, 46, -22)}, "weapon_r": {"rot": (38, 0, 0)}}),
        (1.24, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
    ]),

    # --- Avian Skills ---
    "a_peck_strike": ("once", [
        (0.0, {"body_core": {"rot": (0, 0, 0)}}),
        (0.18, {"body_core": {"pos": (0, 2.0, 1.5), "rot": (-18, 0, 0)}, "wing_l": {"rot": (0, 0, 48)}, "wing_r": {"rot": (0, 0, -48)}}),
        (0.32, {"body_core": {"pos": (0, -1.5, -3.5), "rot": (34, 0, 0)}, "head": {"rot": (22, 0, 0)}, "wing_l": {"rot": (0, 0, -52)}, "wing_r": {"rot": (0, 0, 52)}}),
        (0.65, {"body_core": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "wing_l": {"rot": (0, 0, 0)}, "wing_r": {"rot": (0, 0, 0)}}),
    ]),
    "a_dive_swoop": ("once", [
        (0.0, {"body_core": {"pos": (0, 0, 0), "rot": (0, 0, 0)}}),
        (0.28, {"body_core": {"pos": (0, 5.5, 2.5), "rot": (-24, 0, 0)}, "wing_l": {"rot": (0, 0, 62)}, "wing_r": {"rot": (0, 0, -62)}}),
        (0.52, {"body_core": {"pos": (0, -2.5, -6.5), "rot": (46, 0, 0)}, "wing_l": {"rot": (0, 0, -68)}, "wing_r": {"rot": (0, 0, 68)}}),
        (0.95, {"body_core": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "wing_l": {"rot": (0, 0, 0)}, "wing_r": {"rot": (0, 0, 0)}}),
    ]),
}


# ==============================================================================
# COMPLETE 23-MOB WORLD 01 VALTHERA MOVEMENT & SKILL SPEC
# ==============================================================================
MOBS_SPEC: list[dict[str, Any]] = [
    # --- 12 NORMAL MOBS ---
    {
        "num": 1, "id": "valthera_ashen_wolf", "name": "Ashen Mire Wolf", "tier": "Normal", "rig": "quad", "heavy": False,
        "movement": {"walk_speed": 0.24, "run_speed": 0.38, "aggro_range": 14, "leash_range": 28, "poise": 35, "ai_style": "Pack Flanker (circles target, lunges when ally attacks)"},
        "attack_clip": "q_bite",
        "skills": [
            {"clip": "skill_1", "tpl": "q_lunge_pounce", "name": "Hamstring Lunge", "windup_ms": 300, "active_ms": 220, "recovery_ms": 380, "cd_s": 6.0, "dmg_mult": 1.35, "shape": "Dash 4.5m", "status": "Slow I (2.5s)", "vfx_sfx": "Ash dust trail + wolf snarl", "counterplay": "Sidestep/Dodge during crouch telegraph -> punish recovery"},
        ],
    },
    {
        "num": 2, "id": "valthera_starving_brigand", "name": "Ashen Road Brigand", "tier": "Normal", "rig": "humanoid", "heavy": False,
        "movement": {"walk_speed": 0.22, "run_speed": 0.34, "aggro_range": 14, "leash_range": 26, "poise": 30, "ai_style": "Skirmisher (rushes in, steps back after 2 swings)"},
        "attack_clip": "h_slash",
        "skills": [
            {"clip": "skill_1", "tpl": "h_overhead_cleave", "name": "Rusty Cleaver Chop", "windup_ms": 380, "active_ms": 180, "recovery_ms": 420, "cd_s": 6.5, "dmg_mult": 1.40, "shape": "Cone 2.8m / 70°", "status": "Bleed (3s)", "vfx_sfx": "Iron spark + leather grunt", "counterplay": "Interruptible with Shield Bash or Roll behind back"},
        ],
    },
    {
        "num": 3, "id": "valthera_fallen_militia", "name": "Fallen Valthera Militia", "tier": "Normal", "rig": "humanoid", "heavy": False,
        "movement": {"walk_speed": 0.20, "run_speed": 0.30, "aggro_range": 14, "leash_range": 26, "poise": 45, "ai_style": "Disciplined Footman (holds front line, raises shield)"},
        "attack_clip": "h_slash",
        "skills": [
            {"clip": "skill_1", "tpl": "h_shield_bash", "name": "Militia Shield Shove", "windup_ms": 320, "active_ms": 180, "recovery_ms": 380, "cd_s": 7.0, "dmg_mult": 1.15, "shape": "Front 2.4m", "status": "Knockback + 0.6s Stagger", "vfx_sfx": "Wood-iron clank + dust burst", "counterplay": "Roll diagonally past shield arm during windup"},
        ],
    },
    {
        "num": 4, "id": "valthera_ash_boar", "name": "Iron-Tusk Boar", "tier": "Normal", "rig": "quad", "heavy": True,
        "movement": {"walk_speed": 0.22, "run_speed": 0.37, "aggro_range": 13, "leash_range": 26, "poise": 55, "ai_style": "Charger (paws ground, commits to linear charge)"},
        "attack_clip": "q_bite",
        "skills": [
            {"clip": "skill_1", "tpl": "q_gore_charge", "name": "Iron-Tusk Rush", "windup_ms": 360, "active_ms": 320, "recovery_ms": 440, "cd_s": 7.5, "dmg_mult": 1.50, "shape": "Line 6.0m × 1.8m", "status": "Knockup", "vfx_sfx": "Hoof dust cloud + boar squeal", "counterplay": "Sidestep perpendicular -> boar overshoots & exposes flank"},
        ],
    },
    {
        "num": 5, "id": "valthera_moss_crawler", "name": "Mossback Crawler", "tier": "Normal", "rig": "quad", "heavy": True,
        "movement": {"walk_speed": 0.18, "run_speed": 0.28, "aggro_range": 12, "leash_range": 22, "poise": 60, "ai_style": "Stalker Tank (slow crawl, sudden lunge)"},
        "attack_clip": "q_bite",
        "skills": [
            {"clip": "skill_1", "tpl": "q_rear_slam", "name": "Moss Shell Slam", "windup_ms": 420, "active_ms": 200, "recovery_ms": 480, "cd_s": 8.0, "dmg_mult": 1.45, "shape": "Radius 3.0m", "status": "Root (1.2s)", "vfx_sfx": "Moss/stone particles + thud", "counterplay": "Back-dodge out of 3m moss ring"},
        ],
    },
    {
        "num": 6, "id": "valthera_timber_bear", "name": "Valthera Timber Bear", "tier": "Normal", "rig": "quad", "heavy": True,
        "movement": {"walk_speed": 0.20, "run_speed": 0.34, "aggro_range": 14, "leash_range": 28, "poise": 70, "ai_style": "Territorial Bruiser (lumbering pursuit, heavy claw slam)"},
        "attack_clip": "q_bite",
        "skills": [
            {"clip": "skill_1", "tpl": "q_rear_slam", "name": "Timber Maul Slam", "windup_ms": 440, "active_ms": 220, "recovery_ms": 500, "cd_s": 7.5, "dmg_mult": 1.60, "shape": "Cone 3.2m / 110°", "status": "Armor Break (-10% DEF, 4s)", "vfx_sfx": "Dirt shockwave + bear roar", "counterplay": "Roll through hind legs as bear rears upright"},
        ],
    },
    {
        "num": 7, "id": "valthera_scavenger_crow", "name": "Iron-Beak Raven", "tier": "Normal", "rig": "avian", "heavy": False,
        "movement": {"walk_speed": 0.28, "run_speed": 0.42, "aggro_range": 16, "leash_range": 30, "poise": 20, "ai_style": "Aerial Harasser (hovers 2.2m high, dives in arcs)"},
        "attack_clip": "a_peck_strike",
        "skills": [
            {"clip": "skill_1", "tpl": "a_dive_swoop", "name": "Iron-Beak Dive", "windup_ms": 280, "active_ms": 240, "recovery_ms": 380, "cd_s": 6.0, "dmg_mult": 1.35, "shape": "Dive Line 5.5m", "status": "Bleed (2.5s)", "vfx_sfx": "Dark feathers + sharp screech", "counterplay": "Any hit during hover interrupts dive; dodge laterally"},
        ],
    },
    {
        "num": 8, "id": "valthera_rotting_hound", "name": "Crypt Stray Hound", "tier": "Normal", "rig": "quad", "heavy": False,
        "movement": {"walk_speed": 0.25, "run_speed": 0.39, "aggro_range": 14, "leash_range": 26, "poise": 28, "ai_style": "Feral Pack Rusher (darts in for quick snaps)"},
        "attack_clip": "q_bite",
        "skills": [
            {"clip": "skill_1", "tpl": "q_lunge_pounce", "name": "Feral Throat Snap", "windup_ms": 280, "active_ms": 200, "recovery_ms": 360, "cd_s": 6.0, "dmg_mult": 1.30, "shape": "Dash 4.0m", "status": "Wound (-15% Heal, 3s)", "vfx_sfx": "Bone rattle + feral bark", "counterplay": "Low poise: 1 Heavy Strike staggers mid-pounce"},
        ],
    },
    {
        "num": 9, "id": "valthera_hollow_archer", "name": "Watchtower Skirmisher", "tier": "Normal", "rig": "humanoid", "heavy": False, "ranged": True,
        "movement": {"walk_speed": 0.22, "run_speed": 0.32, "aggro_range": 18, "leash_range": 30, "poise": 28, "ai_style": "Ranged Kiter (maintains 8–12m spacing, backpedals)"},
        "attack_clip": "h_ranged_shot",
        "skills": [
            {"clip": "skill_1", "tpl": "h_volley_barrage", "name": "Watchtower Twin-Shot", "windup_ms": 420, "active_ms": 300, "recovery_ms": 400, "cd_s": 7.5, "dmg_mult": 1.45, "shape": "2 Arrows (16m)", "status": "Slow I (2s)", "vfx_sfx": "Bowstring twang + arrow whoosh", "counterplay": "Strafe laterally or close gap with Dash to force melee cancel"},
        ],
    },
    {
        "num": 10, "id": "valthera_pebble_golem", "name": "Rubble Sprite", "tier": "Normal", "rig": "construct", "heavy": True,
        "movement": {"walk_speed": 0.17, "run_speed": 0.25, "aggro_range": 12, "leash_range": 22, "poise": 75, "ai_style": "Slow Juggernaut (marches steadily, ignores light hits)"},
        "attack_clip": "c_heavy_smash",
        "skills": [
            {"clip": "skill_1", "tpl": "c_seismic_quake", "name": "Cobblestone Stomp", "windup_ms": 480, "active_ms": 200, "recovery_ms": 520, "cd_s": 8.5, "dmg_mult": 1.55, "shape": "Radius 3.2m", "status": "Stagger (0.5s)", "vfx_sfx": "Stone cracks + granite slam", "counterplay": "Slow telegraph: easy roll-out + free 2-hit punish"},
        ],
    },
    {
        "num": 11, "id": "valthera_ash_cultist", "name": "Acolyte of Ash", "tier": "Normal", "rig": "humanoid", "heavy": False, "ranged": True,
        "movement": {"walk_speed": 0.20, "run_speed": 0.30, "aggro_range": 16, "leash_range": 28, "poise": 26, "ai_style": "Mid-Range Censer Caster (7–10m orbit, channels chants)"},
        "attack_clip": "h_ranged_shot",
        "skills": [
            {"clip": "skill_1", "tpl": "h_rally_shout", "name": "Ashen Bell Toll", "windup_ms": 450, "active_ms": 260, "recovery_ms": 420, "cd_s": 9.0, "dmg_mult": 1.30, "shape": "Radius 4.5m", "status": "Weaken (-10% ATK, 4s)", "vfx_sfx": "Low bronze bell + ash smoke ring", "counterplay": "Interruptible during chant windup -> grants Resolve"},
        ],
    },
    {
        "num": 12, "id": "valthera_rusted_rat", "name": "Trench Mire Rat", "tier": "Normal", "rig": "quad", "heavy": False,
        "movement": {"walk_speed": 0.26, "run_speed": 0.40, "aggro_range": 12, "leash_range": 22, "poise": 18, "ai_style": "Swarm Scurrier (zig-zag rush in packs of 2–3)"},
        "attack_clip": "q_bite",
        "skills": [
            {"clip": "skill_1", "tpl": "q_lunge_pounce", "name": "Trench Gnaw Leap", "windup_ms": 240, "active_ms": 180, "recovery_ms": 340, "cd_s": 5.5, "dmg_mult": 1.25, "shape": "Dash 3.5m", "status": "Poison I (3s)", "vfx_sfx": "Rat squeak + mud splash", "counterplay": "Cleave/AoE kills pack cleanly during leap telegraph"},
        ],
    },

    # --- 6 ELITE MOBS ---
    {
        "num": 13, "id": "valthera_oathbreaker_knight", "name": "Oathbreaker Vanguard", "tier": "Elite", "rig": "humanoid", "heavy": True,
        "movement": {"walk_speed": 0.21, "run_speed": 0.33, "aggro_range": 16, "leash_range": 32, "poise": 110, "ai_style": "Armored Duelist (advances behind guard, punishes spam)"},
        "attack_clip": "h_slash",
        "skills": [
            {"clip": "skill_1", "tpl": "h_shield_bash", "name": "Oathbreaker Shield Charge", "windup_ms": 360, "active_ms": 260, "recovery_ms": 420, "cd_s": 8.0, "dmg_mult": 1.55, "shape": "Line 5.0m", "status": "Stun (0.8s)", "vfx_sfx": "Heavy steel clang + ground scrape", "counterplay": "Dodge sideways; leaves back exposed for 0.8s"},
            {"clip": "skill_2", "tpl": "h_overhead_cleave", "name": "Broken Vow Cleave", "windup_ms": 480, "active_ms": 200, "recovery_ms": 500, "cd_s": 10.0, "dmg_mult": 1.85, "shape": "Cone 3.5m / 100°", "status": "Armor Break (-15% DEF, 5s)", "vfx_sfx": "Gold-steel arc + heavy impact", "counterplay": "Roll into weapon arm at peak overhead raise"},
        ],
    },
    {
        "num": 14, "id": "valthera_briar_stalker", "name": "Briarfang Alpha", "tier": "Elite", "rig": "quad", "heavy": False,
        "movement": {"walk_speed": 0.25, "run_speed": 0.41, "aggro_range": 16, "leash_range": 32, "poise": 85, "ai_style": "Apex Ambush Stalker (flanks rapidly, calls nearby wolves)"},
        "attack_clip": "q_bite",
        "skills": [
            {"clip": "skill_1", "tpl": "q_lunge_pounce", "name": "Briar-Thorn Pounce", "windup_ms": 320, "active_ms": 240, "recovery_ms": 380, "cd_s": 7.0, "dmg_mult": 1.65, "shape": "Leap 6.0m", "status": "Bleed II (4s)", "vfx_sfx": "Thorn burst + alpha snarl", "counterplay": "I-frame dodge at takeoff -> punish landing"},
            {"clip": "skill_2", "tpl": "q_howl_roar", "name": "Pack Hunter's Howl", "windup_ms": 450, "active_ms": 400, "recovery_ms": 400, "cd_s": 14.0, "dmg_mult": 0.0, "shape": "Aura 8.0m", "status": "+15% Speed/ATK buff (6s)", "vfx_sfx": "Echoing wolf howl + gold ring", "counterplay": "Interruptible with Stun/Poise break during howl"},
        ],
    },
    {
        "num": 15, "id": "valthera_runic_warden_corrupt", "name": "Shattered Banneret", "tier": "Elite", "rig": "humanoid", "heavy": True,
        "movement": {"walk_speed": 0.20, "run_speed": 0.31, "aggro_range": 16, "leash_range": 32, "poise": 120, "ai_style": "Battlefield Commander (anchors squad, buffs nearby mobs)"},
        "attack_clip": "h_slash",
        "skills": [
            {"clip": "skill_1", "tpl": "h_rally_shout", "name": "Valthera War-Banner Rally", "windup_ms": 480, "active_ms": 360, "recovery_ms": 440, "cd_s": 13.0, "dmg_mult": 1.20, "shape": "Radius 6.0m", "status": "Ally +15% DEF (6s) + Push", "vfx_sfx": "War-horn + crimson-gold banner wave", "counterplay": "Interrupt chant or burst Banneret first"},
            {"clip": "skill_2", "tpl": "h_overhead_cleave", "name": "Flanged Mace Judgment", "windup_ms": 460, "active_ms": 220, "recovery_ms": 480, "cd_s": 9.0, "dmg_mult": 1.75, "shape": "Cone 3.4m / 90°", "status": "Poise Crush", "vfx_sfx": "Mace crunch + shock dust", "counterplay": "Dodge left (away from mace hand) during overhead windup"},
        ],
    },
    {
        "num": 16, "id": "valthera_mercenary_halberdier", "name": "Ironbound Mercenary Halberdier", "tier": "Elite", "rig": "humanoid", "heavy": False,
        "movement": {"walk_speed": 0.22, "run_speed": 0.34, "aggro_range": 16, "leash_range": 32, "poise": 95, "ai_style": "Polearm Zoner (controls 3.5–4.5m reach, sweeps flankers)"},
        "attack_clip": "h_halberd_sweep",
        "skills": [
            {"clip": "skill_1", "tpl": "h_halberd_sweep", "name": "Halberd Crescent Sweep", "windup_ms": 380, "active_ms": 220, "recovery_ms": 440, "cd_s": 7.5, "dmg_mult": 1.60, "shape": "Arc 4.2m / 180°", "status": "Bleed (3.5s)", "vfx_sfx": "Wide steel crescent + metallic ring", "counterplay": "Roll inward inside halberd shaft dead-zone"},
            {"clip": "skill_2", "tpl": "h_whirlwind", "name": "Mercenary Polearm Tempest", "windup_ms": 420, "active_ms": 540, "recovery_ms": 500, "cd_s": 12.0, "dmg_mult": 2.10, "shape": "360° Radius 3.8m (2 hits)", "status": "Knockback", "vfx_sfx": "Double wind-blade vortex + steel hiss", "counterplay": "Disengage out of 3.8m ring -> punish dizzy recovery"},
        ],
    },
    {
        "num": 17, "id": "valthera_moss_sentinel", "name": "Sanctuary Stone Sentinel", "tier": "Elite", "rig": "construct", "heavy": True,
        "movement": {"walk_speed": 0.17, "run_speed": 0.26, "aggro_range": 14, "leash_range": 28, "poise": 140, "ai_style": "Relic Fortress Guard (unflinching advance, heavy ground slams)"},
        "attack_clip": "c_heavy_smash",
        "skills": [
            {"clip": "skill_1", "tpl": "c_seismic_quake", "name": "Sanctuary Tremor", "windup_ms": 520, "active_ms": 260, "recovery_ms": 540, "cd_s": 9.5, "dmg_mult": 1.80, "shape": "Radius 4.5m", "status": "Slow II (3s)", "vfx_sfx": "Stone ring eruption + deep rumble", "counterplay": "Jump/Dodge on arm-impact frame or kite outside 4.5m"},
            {"clip": "skill_2", "tpl": "c_pillar_sweep", "name": "Boulder Backhand", "windup_ms": 440, "active_ms": 220, "recovery_ms": 480, "cd_s": 8.0, "dmg_mult": 1.65, "shape": "Arc 3.8m / 150°", "status": "Heavy Knockback", "vfx_sfx": "Granite swoosh + impact thud", "counterplay": "Roll beneath sweeping shoulder into back"},
        ],
    },
    {
        "num": 18, "id": "valthera_hollow_sharpshooter", "name": "Gale-Eye Arbalist", "tier": "Elite", "rig": "humanoid", "heavy": False, "ranged": True,
        "movement": {"walk_speed": 0.22, "run_speed": 0.34, "aggro_range": 20, "leash_range": 36, "poise": 75, "ai_style": "Tactical Marksman (holds high ground/12m range, sidesteps)"},
        "attack_clip": "h_ranged_shot",
        "skills": [
            {"clip": "skill_1", "tpl": "h_volley_barrage", "name": "Triple Crossbow Barrage", "windup_ms": 440, "active_ms": 420, "recovery_ms": 440, "cd_s": 8.5, "dmg_mult": 1.75, "shape": "3-Bolt Fan (18m)", "status": "Armor Pierce", "vfx_sfx": "3x heavy crossbow crank + whistle", "counterplay": "Use terrain cover or i-frame through center bolt"},
            {"clip": "skill_2", "tpl": "h_ranged_shot", "name": "Gale-Eye Snipe", "windup_ms": 620, "active_ms": 140, "recovery_ms": 460, "cd_s": 11.0, "dmg_mult": 2.15, "shape": "Piercing Line 22m", "status": "Stagger + Bleed", "vfx_sfx": "Taut steel click + wind-line telegraph", "counterplay": "Clear laser-like wind cue: dodge at 0.55s mark"},
        ],
    },

    # --- 4 MINI BOSSES (V5 Mastercraft) ---
    {
        "num": 19, "id": "valthera_wardstone_colossus", "name": "Mossbound Wardstone Colossus", "tier": "Mini Boss", "rig": "construct", "heavy": True,
        "movement": {"walk_speed": 0.16, "run_speed": 0.25, "aggro_range": 18, "leash_range": 40, "poise": 260, "ai_style": "Siege Titan (methodical march, zones arena with obelisk & furnace)"},
        "attack_clip": "c_heavy_smash",
        "skills": [
            {"clip": "skill_1", "tpl": "c_pillar_sweep", "name": "Obelisk Ruin Sweep", "windup_ms": 500, "active_ms": 260, "recovery_ms": 540, "cd_s": 8.0, "dmg_mult": 1.95, "shape": "Arc 5.5m / 180°", "status": "Heavy Knockback", "vfx_sfx": "Bronze chain rattle + stone sweep", "counterplay": "Dodge inward through sweep -> punish exposed core"},
            {"clip": "skill_2", "tpl": "c_seismic_quake", "name": "Cathedral Bell-Quake", "windup_ms": 620, "active_ms": 340, "recovery_ms": 600, "cd_s": 12.0, "dmg_mult": 2.35, "shape": "2 Concentric Rings (6.5m)", "status": "Stun (1.0s) in inner ring", "vfx_sfx": "Deep bronze bell toll + double shockwave", "counterplay": "Dodge inner impact, then step in as outer ring expands"},
            {"clip": "skill_3", "tpl": "c_heavy_smash", "name": "Furnace Brazier Crash", "windup_ms": 680, "active_ms": 300, "recovery_ms": 650, "cd_s": 15.0, "dmg_mult": 2.60, "shape": "Line Fissure 8.0m × 2.5m", "status": "Burn (4s) + Armor Break", "vfx_sfx": "Amber ember burst + obelisk slam", "counterplay": "Sidestep fissure line -> 1.2s free punish on chest brazier"},
        ],
    },
    {
        "num": 20, "id": "valthera_crimson_executioner", "name": "Dreadlord Varek (Executioner)", "tier": "Mini Boss", "rig": "humanoid", "heavy": True,
        "movement": {"walk_speed": 0.21, "run_speed": 0.34, "aggro_range": 18, "leash_range": 40, "poise": 220, "ai_style": "Relentless Warlord (closes distance fast, chains 2-hit combos)"},
        "attack_clip": "h_slash",
        "skills": [
            {"clip": "skill_1", "tpl": "h_overhead_cleave", "name": "Guillotine Verdict", "windup_ms": 520, "active_ms": 220, "recovery_ms": 540, "cd_s": 8.0, "dmg_mult": 2.25, "shape": "Front Line 4.8m × 2.0m", "status": "Execute (+25% vs <35% HP)", "vfx_sfx": "Heavy axe whistle + crimson spark cleft", "counterplay": "Roll laterally at peak axe raise; never dodge backward"},
            {"clip": "skill_2", "tpl": "h_whirlwind", "name": "Crimson Tempest", "windup_ms": 460, "active_ms": 640, "recovery_ms": 560, "cd_s": 11.5, "dmg_mult": 2.40, "shape": "360° Radius 4.5m (3 hits)", "status": "Bleed II (4s)", "vfx_sfx": "Spinning steel vortex + cape snap", "counterplay": "Dash outside 4.5m ring; punishable during dizzy stop"},
            {"clip": "skill_3", "tpl": "h_rally_shout", "name": "Dreadlord Banner Judgment", "windup_ms": 560, "active_ms": 400, "recovery_ms": 520, "cd_s": 16.0, "dmg_mult": 1.85, "shape": "Radius 6.0m", "status": "Self +20% ATK (8s) + Fear Slow", "vfx_sfx": "War-horn + twin banner crimson pulse", "counterplay": "Interruptible with high-poise skill during banner raise"},
        ],
    },
    {
        "num": 21, "id": "valthera_armored_warbear", "name": "Ironclad War-Bear", "tier": "Mini Boss", "rig": "quad", "heavy": True,
        "movement": {"walk_speed": 0.20, "run_speed": 0.35, "aggro_range": 18, "leash_range": 40, "poise": 250, "ai_style": "Armored Siege Beast (charges through lines, crushes melee)"},
        "attack_clip": "q_bite",
        "skills": [
            {"clip": "skill_1", "tpl": "q_rear_slam", "name": "Ironclad Earth-Maul", "windup_ms": 500, "active_ms": 240, "recovery_ms": 520, "cd_s": 8.0, "dmg_mult": 2.15, "shape": "Cone 4.5m / 130°", "status": "Armor Break (-20% DEF, 5s)", "vfx_sfx": "Plate clatter + seismic bear slam", "counterplay": "Roll behind hind legs while bear rears up"},
            {"clip": "skill_2", "tpl": "q_gore_charge", "name": "Siege Barding Trample", "windup_ms": 480, "active_ms": 420, "recovery_ms": 560, "cd_s": 11.0, "dmg_mult": 2.30, "shape": "Line 9.0m × 2.6m", "status": "Knockup + Stun (0.8s)", "vfx_sfx": "Banner wind-snap + heavy hoof thunder", "counterplay": "Perpendicular dodge; hitting wall self-staggers bear 1.2s"},
            {"clip": "skill_3", "tpl": "q_howl_roar", "name": "Fortress War-Roar", "windup_ms": 520, "active_ms": 440, "recovery_ms": 460, "cd_s": 15.0, "dmg_mult": 1.60, "shape": "Radius 6.5m", "status": "Self Iron-Skin (+20% DEF, 6s)", "vfx_sfx": "Deafening grizzly roar + bronze ring", "counterplay": "Use magic/armor-pierce or wait out 6s Iron-Skin"},
        ],
    },
    {
        "num": 22, "id": "valthera_gilded_warhound", "name": "Blighted Maw Alpha", "tier": "Mini Boss", "rig": "quad", "heavy": False,
        "movement": {"walk_speed": 0.26, "run_speed": 0.43, "aggro_range": 20, "leash_range": 42, "poise": 190, "ai_style": "Hyper-Agile Apex Hunter (circles, chain-lunges, punishes healers)"},
        "attack_clip": "q_bite",
        "skills": [
            {"clip": "skill_1", "tpl": "q_lunge_pounce", "name": "Gilded Jaw-Rend", "windup_ms": 340, "active_ms": 240, "recovery_ms": 400, "cd_s": 6.5, "dmg_mult": 2.00, "shape": "Leap 7.5m", "status": "Deep Bleed (5s)", "vfx_sfx": "Iron chain whip + steel-jaw snap", "counterplay": "Tight 0.34s dodge window -> exposes unarmored belly"},
            {"clip": "skill_2", "tpl": "q_gore_charge", "name": "Tail-Halberd Drift Slash", "windup_ms": 400, "active_ms": 280, "recovery_ms": 460, "cd_s": 9.5, "dmg_mult": 2.15, "shape": "Dash + 3.8m Tail Arc", "status": "Slow II (3s)", "vfx_sfx": "Gold tail-blade arc + iron sparks", "counterplay": "Stay clear of tail-whip follow-up after dash"},
            {"clip": "skill_3", "tpl": "q_howl_roar", "name": "Chain-Snap Alpha Frenzy", "windup_ms": 480, "active_ms": 420, "recovery_ms": 440, "cd_s": 15.0, "dmg_mult": 1.50, "shape": "Radius 7.0m", "status": "Self +25% Speed/ATK (7s)", "vfx_sfx": "Snapping chains + resonant war-howl", "counterplay": "Interrupt howl with Shield Bash / CC to deny frenzy"},
        ],
    },

    # --- WORLD GUARDIAN (#23 — FLOOR 1 FINAL BOSS · 3 PHASES) ---
    {
        "num": 23, "id": "valthera_fallen_guardian", "name": "The Fallen Guardian", "tier": "World Guardian", "rig": "humanoid", "heavy": True,
        "movement": {"walk_speed": 0.20, "run_speed": 0.33, "aggro_range": 24, "leash_range": 55, "poise": 420, "ai_style": "3-Phase Sovereign Duelist (P1: Measured Sword & Greatshield; P2 <65%: Solar Heart Awakened; P3 <30%: Relentless Judgment)"},
        "attack_clip": "h_slash",
        "skills": [
            {"clip": "skill_1", "tpl": "h_overhead_cleave", "name": "Solaris Oathbreaker Cleave", "windup_ms": 540, "active_ms": 240, "recovery_ms": 560, "cd_s": 7.5, "dmg_mult": 2.40, "shape": "Cone 5.8m / 110°", "status": "Armor Sundering (-20% DEF, 6s)", "vfx_sfx": "Golden sword-trail + cathedral chime", "counterplay": "Roll through sword-side at peak raise -> 1.0s punish"},
            {"clip": "skill_2", "tpl": "h_shield_bash", "name": "Aegis of Valthera Slam", "windup_ms": 480, "active_ms": 280, "recovery_ms": 520, "cd_s": 10.0, "dmg_mult": 2.20, "shape": "Cone 5.5m + Shockwave", "status": "Stun (1.0s) + Knockback", "vfx_sfx": "Tower-shield thunder + gold shock ring", "counterplay": "Do NOT block; i-frame roll past shield arm"},
            {"clip": "skill_3", "tpl": "h_whirlwind", "name": "Sovereign Sun-Cyclone", "windup_ms": 520, "active_ms": 700, "recovery_ms": 620, "cd_s": 14.0, "dmg_mult": 2.75, "shape": "360° Radius 5.5m (3 hits)", "status": "Burn + Bleed", "vfx_sfx": "9-ray golden halo spin + blade tempest", "counterplay": "Sprint/Dash outside 5.5m -> punish end-lag"},
            {"clip": "phase_2", "tpl": "h_guardian_nova", "name": "Solar Heart Awakening (Phase 2 @ 65% HP)", "windup_ms": 750, "active_ms": 450, "recovery_ms": 550, "cd_s": 999.0, "dmg_mult": 2.50, "shape": "Arena Pulse 9.0m", "status": "Knockback + Boss Gains Solar Aura", "vfx_sfx": "Blinding amber-gold chest burst + cathedral bell", "counterplay": "Clear 0.75s kneel telegraph -> retreat beyond 9m"},
            {"clip": "ultimate", "tpl": "h_guardian_ultimate", "name": "Judgment of Valthera (Phase 3 Ultimate)", "windup_ms": 880, "active_ms": 360, "recovery_ms": 840, "cd_s": 22.0, "dmg_mult": 3.40, "shape": "Colossal Line 11.0m × 3.5m + Cross Fissures", "status": "Heavy Burn + Poise Shatter", "vfx_sfx": "Radiant gold-beam charge + earth-shattering cleave", "counterplay": "0.88s high-sword charge: dodge perpendicular twice -> huge 1.5s punish window"},
        ],
    },
]


def main() -> None:
    manifest_out: list[dict[str, Any]] = []
    for spec in MOBS_SPEC:
        cid = spec["id"]
        bb_path = BB_DIR / f"{cid}.bbmodel"
        doc = json.loads(bb_path.read_text(encoding="utf-8"))
        bone_map = collect_bones(doc.get("outliner", []))

        rig = spec["rig"]
        if rig == "humanoid":
            base_clips = humanoid_movement(heavy=spec.get("heavy", False), ranged=spec.get("ranged", False))
        elif rig == "quad":
            base_clips = quadruped_movement(heavy=spec.get("heavy", False))
        elif rig == "construct":
            base_clips = construct_movement()
        else:
            base_clips = avian_movement()

        # Build movement + basic attack + signature skill animations
        all_anims: list[dict[str, Any]] = []
        clip_names: list[str] = []
        for cname in ("idle", "walk", "run", "stagger", "hurt", "death"):
            loop_mode, kfs = base_clips[cname]
            all_anims.append(build_bb_anim(cid, cname, loop_mode, kfs, bone_map))
            clip_names.append(cname)

        # Basic attack
        atk_loop, atk_kfs = SKILL_CLIPS[spec["attack_clip"]]
        all_anims.append(build_bb_anim(cid, "attack", atk_loop, atk_kfs, bone_map))
        clip_names.append("attack")

        # Signature skills
        for sk in spec["skills"]:
            sk_loop, sk_kfs = SKILL_CLIPS[sk["tpl"]]
            all_anims.append(build_bb_anim(cid, sk["clip"], sk_loop, sk_kfs, bone_map))
            clip_names.append(sk["clip"])

        doc["animations"] = all_anims
        bb_path.write_text(json.dumps(doc, indent=2), encoding="utf-8")

        manifest_out.append({
            "num": spec["num"],
            "mob_id": cid,
            "name": spec["name"],
            "tier": spec["tier"],
            "rig": rig,
            "bones_count": len(bone_map),
            "animation_clips": clip_names,
            "movement": spec["movement"],
            "skills": [{k: v for k, v in sk.items() if k != "tpl"} for sk in spec["skills"]],
        })
        print(f"UPGRADED {cid:32s} tier={spec['tier']:14s} clips({len(clip_names)})={clip_names}")

    out_path = MANIFEST_DIR / "world_01_movement_and_skills.json"
    out_path.write_text(json.dumps({"world": "world_01_valthera", "mobs": manifest_out}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"WROTE {out_path} ({len(manifest_out)} mobs)")


if __name__ == "__main__":
    main()
