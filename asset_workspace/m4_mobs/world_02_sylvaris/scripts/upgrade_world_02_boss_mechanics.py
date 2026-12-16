"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) Bespoke Boss & Mini-Boss Animation Choreographer
Upgrades all 5 World 02 Boss .bbmodel files (#19-#23) with 100% custom Sylvaris skill choreography
tailored to their exact bone rigs (3-Headed Hydra, Winged Archdruid Queen, Shrine Tortoise,
16-Point Stag-Lord, and 4-Legged Centaur-Treant World Guardian) — 24 bespoke Boss skill clips,
preserving all 209 total clips across the 23 World 02 models.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
W1_SCRIPTS = MOB_ROOT.parent / "world_01_valthera" / "scripts"
sys.path.insert(0, str(W1_SCRIPTS))

from upgrade_world_01_movement_and_skills import collect_bones  # noqa: E402
import uuid


def _make_bb_anim(clip_name: str, spec: dict, bone_map: dict[str, str]) -> dict:
    animators: dict[str, dict] = {}
    for bn, chans in spec.get("bones", {}).items():
        buuid = bone_map.get(bn)
        if not buuid:
            continue
        kfs = []
        for ch_name, tmap in chans.items():
            for t, vec in sorted(tmap.items()):
                kfs.append({
                    "channel": ch_name,
                    "data_points": [{"x": str(vec[0]), "y": str(vec[1]), "z": str(vec[2])}],
                    "uuid": str(uuid.uuid4()),
                    "time": float(t),
                    "color": -1,
                    "interpolation": "catmullrom",
                })
        animators[buuid] = {"name": bn, "type": "bone", "keyframes": kfs}
    return {
        "uuid": str(uuid.uuid4()),
        "name": clip_name,
        "loop": spec.get("loop", "once"),
        "override": False,
        "length": float(spec.get("length", 2.0)),
        "snapping": 24,
        "selected": False,
        "anim_time_update": "",
        "blend_weight": "",
        "start_delay": "",
        "loop_delay": "",
        "animators": animators,
    }

# Bespoke choreography for all 5 World 02 Bosses (rotation / position keyframes in seconds)
W2_BESPOKE_BOSS_ANIMS: dict[str, dict[str, dict]] = {
    # #19 Heartwood Briar Hydra (3 independent snapping heads: head, arm_l, arm_r + core_crystal + root mound)
    "sylvaris_heartwood_hydra": {
        "briar_hydra_tri_snap": {
            "length": 2.1, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.35: [-14, 0, 0], 0.65: [12, -16, 0], 1.05: [14, 16, 0], 1.50: [22, 0, 0], 2.1: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.30: [-34, 18, -14], 0.65: [42, -26, 10], 1.05: [-10, 0, 0], 2.1: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.65: [-36, -18, 14], 1.05: [44, 26, -10], 1.45: [-10, 0, 0], 2.1: [0, 0, 0]}},
                "head":  {"rotation": {0.0: [0, 0, 0], 0.95: [-42, 0, 0], 1.45: [52, 0, 0], 1.75: [20, 0, 0], 2.1: [0, 0, 0]}},
                "core_crystal": {"rotation": {0.0: [0, 0, 0], 1.45: [0, 180, 0], 2.1: [0, 360, 0]}},
            },
        },
        "venom_spore_quake": {
            "length": 1.9, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.55: [0, 5.0, 0], 0.90: [0, -3.5, 0], 1.35: [0, 1.0, 0], 1.9: [0, 0, 0]}},
                "leg_l": {"rotation": {0.0: [0, 0, 0], 0.55: [0, 0, -28], 0.90: [0, 0, 18], 1.9: [0, 0, 0]}},
                "leg_r": {"rotation": {0.0: [0, 0, 0], 0.55: [0, 0, 28], 0.90: [0, 0, -18], 1.9: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.55: [-32, 0, 0], 0.90: [38, 0, 0], 1.9: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.55: [-26, 20, -18], 0.90: [34, -18, 12], 1.9: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.55: [-26, -20, 18], 0.90: [34, 18, -12], 1.9: [0, 0, 0]}},
            },
        },
        "sap_heart_eruption": {
            "length": 2.4, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.85: [-22, 0, 0], 1.25: [16, 0, 0], 1.85: [8, 0, 0], 2.4: [0, 0, 0]}},
                "core_crystal": {"rotation": {0.0: [0, 0, 0], 0.85: [0, 180, 0], 1.45: [0, 540, 0], 2.4: [0, 720, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.85: [-44, 0, 0], 1.25: [-12, 0, 0], 2.4: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.85: [-24, 34, -26], 1.25: [12, 42, -32], 2.4: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.85: [-24, -34, 26], 1.25: [12, -42, 32], 2.4: [0, 0, 0]}},
            },
        },
        "root_aegis_bloom": {
            "length": 2.0, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.50: [0, -2.5, 0], 1.40: [0, -2.5, 0], 2.0: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.50: [24, -44, 22], 1.40: [24, -44, 22], 2.0: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.50: [24, 44, -22], 1.40: [24, 44, -22], 2.0: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.50: [22, 0, 0], 1.40: [22, 0, 0], 2.0: [0, 0, 0]}},
            },
        },
    },

    # #20 Archdruid Queen Sylvara (Levitating High-Elf Winged Caster with Crescent Moon-Staff)
    "sylvaris_archdruid_queen": {
        "lunar_petal_verdict": {
            "length": 1.8, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.55: [0, 6.0, 0], 1.05: [0, 2.0, 0], 1.8: [0, 0, 0]}},
                "torso": {"rotation": {0.0: [0, 0, 0], 0.55: [-14, -24, 0], 1.00: [18, 28, 0], 1.8: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.55: [-118, 0, 22], 1.00: [38, -22, -14], 1.8: [0, 0, 0]}},
                "weapon_r": {"rotation": {0.0: [0, 0, 0], 0.55: [-26, 0, 0], 1.00: [48, 0, 0], 1.8: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.55: [-54, 0, -28], 1.00: [-22, 0, -40], 1.8: [0, 0, 0]}},
            },
        },
        "monarch_wing_tempest": {
            "length": 2.0, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.45: [0, 8.5, 0], 1.45: [0, 8.5, 0], 2.0: [0, 0, 0]},
                           "rotation": {0.0: [0, 0, 0], 0.45: [0, -35, 0], 0.95: [0, 180, 0], 1.45: [0, 360, 0], 2.0: [0, 360, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.45: [-82, 0, 68], 1.45: [-82, 0, 68], 2.0: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.45: [-82, 0, -68], 1.45: [-82, 0, -68], 2.0: [0, 0, 0]}},
            },
        },
        "spirit_lantern_barrage": {
            "length": 2.2, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.60: [0, 5.5, 0], 1.70: [0, 5.5, 0], 2.2: [0, 0, 0]}},
                "torso": {"rotation": {0.0: [0, 0, 0], 0.55: [-12, 18, 0], 1.05: [-8, -18, 0], 1.55: [-10, 14, 0], 2.2: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.55: [-96, 16, -18], 1.05: [-96, -16, -24], 1.55: [-110, 0, -14], 2.2: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.55: [-78, 0, 20], 1.55: [-106, 0, 24], 2.2: [0, 0, 0]}},
            },
        },
        "sylvan_eclipse_decree": {
            "length": 2.6, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.80: [0, 12.0, 0], 1.95: [0, 12.0, 0], 2.6: [0, 0, 0]}},
                "torso": {"rotation": {0.0: [0, 0, 0], 0.80: [-20, 0, 0], 1.55: [14, 0, 0], 2.6: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.80: [-148, 0, 16], 1.55: [-148, 0, 16], 2.6: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.80: [-148, 0, -16], 1.55: [-148, 0, -16], 2.6: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.80: [-24, 0, 0], 1.95: [-12, 0, 0], 2.6: [0, 0, 0]}},
            },
        },
    },

    # #21 Ancient Shellback Leviathan (Colossal Shrine-Carrying Moss Tortoise)
    "sylvaris_ancient_shellback": {
        "shrine_shell_quake": {
            "length": 2.1, "loop": "once",
            "bones": {
                "body": {"rotation": {0.0: [0, 0, 0], 0.70: [-24, 0, 0], 1.05: [14, 0, 0], 1.50: [4, 0, 0], 2.1: [0, 0, 0]},
                         "position": {0.0: [0, 0, 0], 0.70: [0, 6.0, 0], 1.05: [0, -3.0, 0], 2.1: [0, 0, 0]}},
                "leg_fl": {"rotation": {0.0: [0, 0, 0], 0.70: [-42, 0, 0], 1.05: [18, 0, 0], 2.1: [0, 0, 0]}},
                "leg_fr": {"rotation": {0.0: [0, 0, 0], 0.70: [-42, 0, 0], 1.05: [18, 0, 0], 2.1: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.70: [-18, 0, 0], 1.05: [22, 0, 0], 2.1: [0, 0, 0]}},
            },
        },
        "leviathan_shell_charge": {
            "length": 2.0, "loop": "once",
            "bones": {
                "body": {"rotation": {0.0: [0, 0, 0], 0.45: [10, 0, 0], 1.45: [14, 0, 0], 2.0: [0, 0, 0]},
                         "position": {0.0: [0, 0, 0], 0.45: [0, -2.0, 4.0], 1.45: [0, -2.0, -8.0], 2.0: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.45: [18, 0, 0], 1.45: [24, 0, 0], 2.0: [0, 0, 0]}},
                "leg_fl": {"rotation": {0.0: [0, 0, 0], 0.65: [34, 0, 0], 1.05: [-34, 0, 0], 1.45: [34, 0, 0], 2.0: [0, 0, 0]}},
                "leg_fr": {"rotation": {0.0: [0, 0, 0], 0.65: [-34, 0, 0], 1.05: [34, 0, 0], 1.45: [-34, 0, 0], 2.0: [0, 0, 0]}},
                "leg_bl": {"rotation": {0.0: [0, 0, 0], 0.65: [-30, 0, 0], 1.05: [30, 0, 0], 1.45: [-30, 0, 0], 2.0: [0, 0, 0]}},
                "leg_br": {"rotation": {0.0: [0, 0, 0], 0.65: [30, 0, 0], 1.05: [-30, 0, 0], 1.45: [30, 0, 0], 2.0: [0, 0, 0]}},
            },
        },
        "sanctuary_bell_roar": {
            "length": 2.3, "loop": "once",
            "bones": {
                "neck": {"rotation": {0.0: [0, 0, 0], 0.65: [-26, 0, 0], 1.65: [-26, 0, 0], 2.3: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.65: [-22, 0, 0], 1.15: [-28, 12, 0], 1.65: [-28, -12, 0], 2.3: [0, 0, 0]}},
                "jaw":  {"rotation": {0.0: [0, 0, 0], 0.65: [36, 0, 0], 1.65: [36, 0, 0], 2.3: [0, 0, 0]}},
                "tail_base": {"rotation": {0.0: [0, 0, 0], 0.85: [14, 28, 0], 1.55: [14, -28, 0], 2.3: [0, 0, 0]}},
            },
        },
        "shell_bastion_stagger": {
            "length": 2.4, "loop": "once",
            "bones": {
                "body": {"position": {0.0: [0, 0, 0], 0.45: [0, -5.0, 0], 1.85: [0, -5.0, 0], 2.4: [0, 0, 0]},
                         "rotation": {0.0: [0, 0, 0], 0.45: [10, 0, 8], 1.15: [10, 0, -8], 1.85: [8, 0, 4], 2.4: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.45: [28, 0, 0], 1.85: [28, 0, 0], 2.4: [0, 0, 0]}},
            },
        },
    },

    # #22 Cernunnos, Verdant Stag-Lord (16-Point Crystal-Antler Sovereign)
    "sylvaris_verdant_stag_lord": {
        "crystal_antler_gore": {
            "length": 1.8, "loop": "once",
            "bones": {
                "body": {"position": {0.0: [0, 0, 0], 0.45: [0, -2.0, 5.0], 0.90: [0, 2.0, -7.0], 1.8: [0, 0, 0]}},
                "neck": {"rotation": {0.0: [0, 0, 0], 0.45: [36, 0, 0], 0.90: [-34, 0, 0], 1.8: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.45: [38, 0, 0], 0.90: [-38, 0, 0], 1.8: [0, 0, 0]}},
            },
        },
        "verdant_drift_cleave": {
            "length": 1.9, "loop": "once",
            "bones": {
                "body": {"rotation": {0.0: [0, 0, 0], 0.45: [0, -34, -10], 0.95: [0, 42, 12], 1.45: [0, 14, 0], 1.9: [0, 0, 0]}},
                "neck": {"rotation": {0.0: [0, 0, 0], 0.45: [24, -36, 0], 0.95: [16, 48, 0], 1.9: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.45: [18, -28, -18], 0.95: [12, 34, 18], 1.9: [0, 0, 0]}},
            },
        },
        "sylvan_crown_call": {
            "length": 2.2, "loop": "once",
            "bones": {
                "body": {"rotation": {0.0: [0, 0, 0], 0.60: [-32, 0, 0], 1.45: [-32, 0, 0], 2.2: [0, 0, 0]},
                         "position": {0.0: [0, 0, 0], 0.60: [0, 8.0, 0], 1.45: [0, 8.0, 0], 2.2: [0, 0, 0]}},
                "leg_fl": {"rotation": {0.0: [0, 0, 0], 0.60: [-52, 0, 0], 1.05: [-26, 0, 0], 1.45: [-52, 0, 0], 2.2: [0, 0, 0]}},
                "leg_fr": {"rotation": {0.0: [0, 0, 0], 0.60: [-28, 0, 0], 1.05: [-54, 0, 0], 1.45: [-28, 0, 0], 2.2: [0, 0, 0]}},
                "neck": {"rotation": {0.0: [0, 0, 0], 0.60: [-24, 0, 0], 1.45: [-24, 0, 0], 2.2: [0, 0, 0]}},
            },
        },
        "spirit_glade_dash": {
            "length": 1.6, "loop": "once",
            "bones": {
                "body": {"position": {0.0: [0, 0, 0], 0.35: [0, -3.0, 5.0], 0.85: [0, 4.5, -10.0], 1.6: [0, 0, 0]},
                         "rotation": {0.0: [0, 0, 0], 0.35: [14, 0, 0], 0.85: [-12, 0, 0], 1.6: [0, 0, 0]}},
                "leg_fl": {"rotation": {0.0: [0, 0, 0], 0.35: [42, 0, 0], 0.85: [-48, 0, 0], 1.6: [0, 0, 0]}},
                "leg_fr": {"rotation": {0.0: [0, 0, 0], 0.35: [42, 0, 0], 0.85: [-48, 0, 0], 1.6: [0, 0, 0]}},
                "leg_bl": {"rotation": {0.0: [0, 0, 0], 0.35: [-42, 0, 0], 0.85: [48, 0, 0], 1.6: [0, 0, 0]}},
                "leg_br": {"rotation": {0.0: [0, 0, 0], 0.35: [-42, 0, 0], 0.85: [48, 0, 0], 1.6: [0, 0, 0]}},
            },
        },
    },

    # #23 Ancient Forest Warden (V7 Centaur-Treant World Guardian — 8 Bespoke 3-Phase Boss Skills!)
    "sylvaris_ancient_forest_warden": {
        "p1_sylphara_bough_combo": {
            "length": 2.2, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.40: [-10, -32, 0], 0.78: [12, 34, 0], 1.20: [-12, -26, 0], 1.65: [18, 42, 0], 2.2: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.40: [-112, 0, 32], 0.78: [36, -34, -18], 1.20: [-128, 0, 18], 1.65: [48, 0, -10], 2.2: [0, 0, 0]}},
                "weapon_r": {"rotation": {0.0: [0, 0, 0], 0.40: [-28, 0, 0], 0.78: [44, 0, 0], 1.20: [-34, 0, 0], 1.65: [56, 0, 0], 2.2: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.40: [-36, 22, -16], 1.65: [-24, -18, -28], 2.2: [0, 0, 0]}},
            },
        },
        "p1_greatleaf_aegis_slam": {
            "length": 2.0, "loop": "once",
            "bones": {
                "pelvis": {"rotation": {0.0: [0, 0, 0], 0.65: [-18, 0, 0], 1.05: [14, 0, 0], 2.0: [0, 0, 0]},
                           "position": {0.0: [0, 0, 0], 0.65: [0, 7.0, 0], 1.05: [0, -3.5, 0], 2.0: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.65: [-118, 0, -22], 1.05: [42, 18, -12], 2.0: [0, 0, 0]}},
                "shield_l": {"rotation": {0.0: [0, 0, 0], 0.65: [-24, 0, 0], 1.05: [36, 0, 0], 2.0: [0, 0, 0]}},
                "leg_l": {"rotation": {0.0: [0, 0, 0], 0.65: [-32, 0, 0], 1.05: [16, 0, 0], 2.0: [0, 0, 0]}},
                "leg_r": {"rotation": {0.0: [0, 0, 0], 0.65: [-32, 0, 0], 1.05: [16, 0, 0], 2.0: [0, 0, 0]}},
            },
        },
        "p1_thorn_counter_thrust": {
            "length": 1.9, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.45: [6, 28, 0], 0.95: [6, 28, 0], 1.30: [12, -34, 0], 1.9: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.45: [-68, 42, -14], 0.95: [-68, 42, -14], 1.30: [-22, -24, -36], 1.9: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.45: [-42, 0, 28], 0.95: [-42, 0, 28], 1.30: [-92, 0, 8], 1.9: [0, 0, 0]}},
                "weapon_r": {"rotation": {0.0: [0, 0, 0], 1.30: [72, 0, 0], 1.9: [0, 0, 0]}},
            },
        },
        "p2_verdant_seed_awakening": {
            "length": 2.8, "loop": "once",
            "bones": {
                "pelvis": {"rotation": {0.0: [0, 0, 0], 0.85: [-26, 0, 0], 1.95: [-26, 0, 0], 2.8: [0, 0, 0]},
                           "position": {0.0: [0, 0, 0], 0.85: [0, 10.0, 0], 1.95: [0, 10.0, 0], 2.8: [0, 0, 0]}},
                "torso": {"rotation": {0.0: [0, 0, 0], 0.85: [-22, 0, 0], 1.95: [-22, 0, 0], 2.8: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.85: [-144, 0, 34], 1.95: [-144, 0, 34], 2.8: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.85: [-144, 0, -34], 1.95: [-144, 0, -34], 2.8: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.85: [-28, 0, 0], 1.95: [-28, 0, 0], 2.8: [0, 0, 0]}},
            },
        },
        "p2_emerald_canopy_cyclone": {
            "length": 2.2, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.40: [8, -45, 0], 0.95: [12, 180, 0], 1.50: [12, 360, 0], 2.2: [0, 360, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.40: [-86, 0, 74], 1.50: [-86, 0, 74], 2.2: [0, 0, 0]}},
                "weapon_r": {"rotation": {0.0: [0, 0, 0], 0.40: [64, 0, 0], 1.50: [64, 0, 0], 2.2: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.40: [-78, 0, -64], 1.50: [-78, 0, -64], 2.2: [0, 0, 0]}},
            },
        },
        "p2_spirit_root_pillars": {
            "length": 2.3, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.65: [-18, 0, 0], 1.15: [24, 0, 0], 2.3: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.65: [-152, 0, 12], 1.15: [36, 0, 8], 2.3: [0, 0, 0]}},
                "weapon_r": {"rotation": {0.0: [0, 0, 0], 0.65: [-20, 0, 0], 1.15: [52, 0, 0], 2.3: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.65: [-110, 0, -24], 1.15: [24, 0, -16], 2.3: [0, 0, 0]}},
            },
        },
        "p3_wrath_of_sylvaris": {
            "length": 3.0, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.90: [0, 12.0, 0], 1.55: [0, -4.5, 0], 2.25: [0, 2.0, 0], 3.0: [0, 0, 0]},
                           "rotation": {0.0: [0, 0, 0], 0.90: [-28, 0, 0], 1.55: [22, 0, 0], 3.0: [0, 0, 0]}},
                "torso": {"rotation": {0.0: [0, 0, 0], 0.90: [-26, 0, 0], 1.55: [32, 0, 0], 3.0: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.90: [-158, 0, 24], 1.55: [54, 0, -14], 3.0: [0, 0, 0]}},
                "weapon_r": {"rotation": {0.0: [0, 0, 0], 0.90: [-34, 0, 0], 1.55: [68, 0, 0], 3.0: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.90: [-158, 0, -24], 1.55: [48, 0, 14], 3.0: [0, 0, 0]}},
            },
        },
        "p3_overgrowth_breaker_combo": {
            "length": 2.6, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.45: [0, 4.0, -5.0], 1.15: [0, 6.0, -9.0], 1.75: [0, -3.0, -4.0], 2.6: [0, 0, 0]}},
                "torso": {"rotation": {0.0: [0, 0, 0], 0.45: [12, -38, 0], 0.95: [14, 42, 0], 1.45: [-18, 0, 0], 1.85: [28, 0, 0], 2.6: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.45: [-104, 0, 42], 0.95: [42, -36, -18], 1.45: [-144, 0, 18], 1.85: [56, 0, -10], 2.6: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.45: [-46, 26, -24], 0.95: [-98, -20, -38], 1.45: [-136, 0, -18], 1.85: [48, 0, 10], 2.6: [0, 0, 0]}},
            },
        },
    },
}


def main() -> None:
    bb_dir = MOB_ROOT / "bbmodel"
    bm_dst = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f\scratch\m4_mob_bm_qa\server\plugins\BetterModel\models")
    total_upgraded = 0
    for mob_id, skill_map in W2_BESPOKE_BOSS_ANIMS.items():
        p = bb_dir / f"{mob_id}.bbmodel"
        doc = json.loads(p.read_text(encoding="utf-8"))
        bones = collect_bones(doc.get("outliner", []))
        # Keep movement + basic attack clips, replace bespoke skill clips with custom W2 choreography
        kept = [a for a in doc.get("animations", []) if a["name"] not in skill_map]
        for clip_name, spec in skill_map.items():
            kept.append(_make_bb_anim(clip_name, spec, bones))
            total_upgraded += 1
        doc["animations"] = kept
        p.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
        if bm_dst.exists():
            shutil.copy2(p, bm_dst / p.name)
        print(f"BESPOKE_W2_BOSS_ANIMS {mob_id:32s} total_clips={len(kept)} bespoke={len(skill_map)}")
    print(f"DONE_W2_BESPOKE_ANIMS upgraded_clips={total_upgraded}")


if __name__ == "__main__":
    main()
