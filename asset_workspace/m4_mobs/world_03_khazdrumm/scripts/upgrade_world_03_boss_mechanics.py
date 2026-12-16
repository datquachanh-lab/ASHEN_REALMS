"""
ASHEN REALMS: THE ETERNAL TOWER - World 03 (Khaz Drumm) Bespoke Boss & Mini-Boss Animation Choreographer
Bakes 24 bespoke Boss skill clips tailored to the exact bone rigs of:
  #19 Vulcan, Furnace Behemoth (4-legged Smelter-Forge Spider-Tank)
  #20 Aurelius, Clockwork Gear-Sovereign (4-Armed Brass Emperor + Zodiac Halo)
  #21 Krystallos, Geode Wyrm (6-Segment Coiled Amethyst Cave Wyrm)
  #22 Skorgrimm, Blackforge Siege-Scorpion (6-Legged Hydraulic Pincer + 7-Segment Stinger Tail)
  #23 THE IRON COLOSSUS (10.7-Block 5-Gemstone & Ore Mountain Titan — 3 Phases!)
"""
from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
W1_SCRIPTS = MOB_ROOT.parent / "world_01_valthera" / "scripts"
sys.path.insert(0, str(W1_SCRIPTS))

from upgrade_world_01_movement_and_skills import collect_bones  # noqa: E402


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


W3_BESPOKE_BOSS_ANIMS: dict[str, dict[str, dict]] = {
    "khazdrumm_furnace_behemoth": {
        "molten_crucible_quake": {
            "length": 2.1, "loop": "once",
            "bones": {
                "body": {"position": {0.0: [0, 0, 0], 0.65: [0, 8.0, 0], 1.05: [0, -4.5, 0], 2.1: [0, 0, 0]},
                         "rotation": {0.0: [0, 0, 0], 0.65: [-18, 0, 0], 1.05: [12, 0, 0], 2.1: [0, 0, 0]}},
                "leg_fl": {"rotation": {0.0: [0, 0, 0], 0.65: [-38, 0, 18], 1.05: [16, 0, -10], 2.1: [0, 0, 0]}},
                "leg_fr": {"rotation": {0.0: [0, 0, 0], 0.65: [-38, 0, -18], 1.05: [16, 0, 10], 2.1: [0, 0, 0]}},
            },
        },
        "furnace_spider_trample": {
            "length": 2.0, "loop": "once",
            "bones": {
                "body": {"position": {0.0: [0, 0, 0], 0.45: [0, -2.0, 5.0], 1.45: [0, -2.0, -9.0], 2.0: [0, 0, 0]}},
                "leg_fl": {"rotation": {0.0: [0, 0, 0], 0.65: [36, 0, 0], 1.05: [-36, 0, 0], 1.45: [36, 0, 0], 2.0: [0, 0, 0]}},
                "leg_fr": {"rotation": {0.0: [0, 0, 0], 0.65: [-36, 0, 0], 1.05: [36, 0, 0], 1.45: [-36, 0, 0], 2.0: [0, 0, 0]}},
                "jaw": {"rotation": {0.0: [0, 0, 0], 0.45: [32, 0, 0], 1.45: [32, 0, 0], 2.0: [0, 0, 0]}},
            },
        },
        "smokestack_cinder_roar": {
            "length": 2.3, "loop": "once",
            "bones": {
                "body": {"rotation": {0.0: [0, 0, 0], 0.65: [-22, 0, 0], 1.65: [-22, 0, 0], 2.3: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.65: [-20, 14, 0], 1.15: [-20, -14, 0], 2.3: [0, 0, 0]}},
                "jaw": {"rotation": {0.0: [0, 0, 0], 0.65: [40, 0, 0], 1.65: [40, 0, 0], 2.3: [0, 0, 0]}},
            },
        },
        "slag_core_overheat": {
            "length": 2.5, "loop": "once",
            "bones": {
                "body": {"position": {0.0: [0, 0, 0], 0.45: [0, -6.0, 0], 1.95: [0, -6.0, 0], 2.5: [0, 0, 0]},
                         "rotation": {0.0: [0, 0, 0], 0.45: [12, 0, 8], 1.20: [12, 0, -8], 2.5: [0, 0, 0]}},
            },
        },
    },
    "khazdrumm_clockwork_sovereign": {
        "quad_blade_verdict": {
            "length": 1.9, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.40: [-10, -34, 0], 0.85: [14, 38, 0], 1.35: [18, -32, 0], 1.9: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.40: [-122, 0, 24], 0.85: [42, -26, -12], 1.35: [-96, 0, 20], 1.9: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.40: [-42, 0, -24], 0.85: [-118, 0, -24], 1.35: [38, 22, -10], 1.9: [0, 0, 0]}},
            },
        },
        "zodiac_gear_tempest": {
            "length": 2.1, "loop": "once",
            "bones": {
                "pelvis": {"rotation": {0.0: [0, 0, 0], 0.40: [0, -40, 0], 1.00: [0, 180, 0], 1.60: [0, 360, 0], 2.1: [0, 360, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.40: [-86, 0, 74], 1.60: [-86, 0, 74], 2.1: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.40: [-86, 0, -74], 1.60: [-86, 0, -74], 2.1: [0, 0, 0]}},
            },
        },
        "piston_hook_pull": {
            "length": 1.8, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.45: [10, 26, 0], 1.05: [-14, -28, 0], 1.8: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.45: [-98, 0, -14], 1.05: [-24, 34, -22], 1.8: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.95: [-126, 0, 18], 1.35: [46, 0, -12], 1.8: [0, 0, 0]}},
            },
        },
        "imperial_chronos_decree": {
            "length": 2.6, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.75: [0, 10.0, 0], 1.95: [0, 10.0, 0], 2.6: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.75: [-148, 0, 22], 1.95: [-148, 0, 22], 2.6: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.75: [-148, 0, -22], 1.95: [-148, 0, -22], 2.6: [0, 0, 0]}},
            },
        },
    },
    "khazdrumm_crystal_wyrm": {
        "amethyst_fang_sweep": {
            "length": 2.0, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.45: [-18, -36, 0], 1.05: [24, 42, 0], 2.0: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.45: [-28, -24, 0], 1.05: [36, 32, 0], 2.0: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 1.05: [0, 180, 0], 2.0: [0, 360, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 1.05: [0, -180, 0], 2.0: [0, -360, 0]}},
            },
        },
        "geode_chasm_quake": {
            "length": 2.1, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.65: [-34, 0, 0], 1.05: [44, 0, 0], 2.1: [0, 0, 0]}},
                "head": {"rotation": {0.0: [0, 0, 0], 0.65: [-26, 0, 0], 1.05: [38, 0, 0], 2.1: [0, 0, 0]}},
            },
        },
        "prism_spire_eruption": {
            "length": 2.3, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.75: [-26, 0, 0], 1.55: [-16, 0, 0], 2.3: [0, 0, 0]}},
                "core_crystal": {"rotation": {0.0: [0, 0, 0], 1.15: [0, 360, 0], 2.3: [0, 720, 0]}},
                "arm_l": {"position": {0.0: [0, 0, 0], 0.75: [6.0, 8.0, 0], 1.55: [10.0, 4.0, -6.0], 2.3: [0, 0, 0]}},
                "arm_r": {"position": {0.0: [0, 0, 0], 0.75: [-6.0, 8.0, 0], 1.55: [-10.0, 4.0, -6.0], 2.3: [0, 0, 0]}},
            },
        },
        "crystal_resonance_aegis": {
            "length": 2.2, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.55: [18, 0, 0], 1.65: [18, 0, 0], 2.2: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.55: [0, -45, 24], 1.65: [0, -45, 24], 2.2: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.55: [0, 45, -24], 1.65: [0, 45, -24], 2.2: [0, 0, 0]}},
            },
        },
    },
    "khazdrumm_forge_scorpion": {
        "siege_pincer_crush": {
            "length": 1.8, "loop": "once",
            "bones": {
                "chest": {"rotation": {0.0: [0, 0, 0], 0.45: [-12, 0, 0], 0.90: [16, 0, 0], 1.8: [0, 0, 0]}},
                "leg_fl": {"rotation": {0.0: [0, 0, 0], 0.45: [-24, -36, 0], 0.90: [18, 28, 0], 1.8: [0, 0, 0]}},
                "leg_fr": {"rotation": {0.0: [0, 0, 0], 0.45: [-24, 36, 0], 0.90: [18, -28, 0], 1.8: [0, 0, 0]}},
            },
        },
        "molten_stinger_impale": {
            "length": 2.0, "loop": "once",
            "bones": {
                "body": {"rotation": {0.0: [0, 0, 0], 0.60: [-14, 0, 0], 1.00: [18, 0, 0], 2.0: [0, 0, 0]}},
                "tail_base": {"rotation": {0.0: [0, 0, 0], 0.60: [-34, 0, 0], 1.00: [52, 0, 0], 2.0: [0, 0, 0]}},
                "tail_tip": {"rotation": {0.0: [0, 0, 0], 0.60: [-28, 0, 0], 1.00: [48, 0, 0], 2.0: [0, 0, 0]}},
            },
        },
        "blackforge_tail_sweep": {
            "length": 2.1, "loop": "once",
            "bones": {
                "body": {"rotation": {0.0: [0, 0, 0], 0.50: [0, -32, 0], 1.15: [0, 44, 0], 2.1: [0, 0, 0]}},
                "tail_base": {"rotation": {0.0: [0, 0, 0], 0.50: [14, -48, 0], 1.15: [22, 54, 0], 2.1: [0, 0, 0]}},
                "tail_tip": {"rotation": {0.0: [0, 0, 0], 0.50: [20, -32, 0], 1.15: [28, 36, 0], 2.1: [0, 0, 0]}},
            },
        },
        "boiler_carapace_vent": {
            "length": 1.9, "loop": "once",
            "bones": {
                "body": {"position": {0.0: [0, 0, 0], 0.50: [0, -4.0, 0], 1.25: [0, 3.0, 0], 1.9: [0, 0, 0]}},
                "tail_base": {"rotation": {0.0: [0, 0, 0], 0.50: [-24, 0, 0], 1.25: [14, 0, 0], 1.9: [0, 0, 0]}},
            },
        },
    },
    # #23 THE IRON COLOSSUS — 10.7-Block 5-Gemstone & Ore Mountain Titan (8 Bespoke 3-Phase Boss Skills!)
    "khazdrumm_iron_colossus": {
        "p1_mountainbreaker_combo": {
            "length": 2.3, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.45: [-12, -32, 0], 0.90: [16, 36, 0], 1.35: [-14, 28, 0], 1.80: [22, -34, 0], 2.3: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.45: [-126, 0, 28], 0.90: [48, -22, -12], 1.80: [24, 0, 12], 2.3: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.90: [-42, 0, -24], 1.35: [-128, 0, -28], 1.80: [52, 24, 12], 2.3: [0, 0, 0]}},
            },
        },
        "p1_crucible_aegis_slam": {
            "length": 2.2, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.75: [-24, 0, 0], 1.15: [34, 0, 0], 2.2: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.75: [-152, 0, 16], 1.15: [54, 0, -10], 2.2: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.75: [-152, 0, -16], 1.15: [54, 0, 10], 2.2: [0, 0, 0]}},
            },
        },
        "p1_hydraulic_counter_beam": {
            "length": 2.1, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.65: [-18, 0, 0], 1.35: [12, 0, 0], 2.1: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.65: [-68, 0, 54], 1.35: [-68, 0, 54], 2.1: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.65: [-68, 0, -54], 1.35: [-68, 0, -54], 2.1: [0, 0, 0]}},
            },
        },
        "p2_tidal_reactor_overdrive": {
            "length": 2.8, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.85: [0, 10.0, 0], 2.00: [0, 10.0, 0], 2.8: [0, 0, 0]}},
                "torso": {"rotation": {0.0: [0, 0, 0], 0.85: [-24, 0, 0], 2.00: [-24, 0, 0], 2.8: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.85: [-144, 0, 42], 2.00: [-144, 0, 42], 2.8: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.85: [-144, 0, -42], 2.00: [-144, 0, -42], 2.8: [0, 0, 0]}},
            },
        },
        "p2_runic_gear_cyclone": {
            "length": 2.3, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.45: [10, -45, 0], 1.05: [12, 180, 0], 1.65: [12, 360, 0], 2.3: [0, 360, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.45: [-86, 0, 78], 1.65: [-86, 0, 78], 2.3: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.45: [-86, 0, -78], 1.65: [-86, 0, -78], 2.3: [0, 0, 0]}},
            },
        },
        "p2_cathedral_magma_pillars": {
            "length": 2.4, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.70: [-20, 0, 0], 1.20: [28, 0, 0], 2.4: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.70: [-148, 0, 20], 1.20: [48, 0, 8], 2.4: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.70: [-148, 0, -20], 1.20: [48, 0, -8], 2.4: [0, 0, 0]}},
            },
        },
        "p3_cataclysm_of_khazdrumm": {
            "length": 3.2, "loop": "once",
            "bones": {
                "pelvis": {"position": {0.0: [0, 0, 0], 0.95: [0, 14.0, 0], 1.65: [0, -6.0, 0], 3.2: [0, 0, 0]}},
                "torso": {"rotation": {0.0: [0, 0, 0], 0.95: [-28, 0, 0], 1.65: [38, 0, 0], 3.2: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.95: [-162, 0, 26], 1.65: [62, 0, -14], 3.2: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.95: [-162, 0, -26], 1.65: [62, 0, 14], 3.2: [0, 0, 0]}},
            },
        },
        "p3_iron_titan_annihilation": {
            "length": 2.7, "loop": "once",
            "bones": {
                "torso": {"rotation": {0.0: [0, 0, 0], 0.45: [14, -38, 0], 0.95: [14, 42, 0], 1.45: [-22, 0, 0], 1.90: [34, 0, 0], 2.7: [0, 0, 0]}},
                "arm_r": {"rotation": {0.0: [0, 0, 0], 0.45: [-114, 0, 38], 0.95: [48, -32, -16], 1.45: [-152, 0, 18], 1.90: [58, 0, -10], 2.7: [0, 0, 0]}},
                "arm_l": {"rotation": {0.0: [0, 0, 0], 0.45: [-46, 24, -24], 0.95: [-118, -22, -38], 1.45: [-152, 0, -18], 1.90: [58, 0, 10], 2.7: [0, 0, 0]}},
            },
        },
    },
}


def main() -> None:
    bb_dir = MOB_ROOT / "bbmodel"
    bm_dst = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f\scratch\m4_mob_bm_qa\server\plugins\BetterModel\models")
    total_upgraded = 0
    for mob_id, skill_map in W3_BESPOKE_BOSS_ANIMS.items():
        p = bb_dir / f"{mob_id}.bbmodel"
        doc = json.loads(p.read_text(encoding="utf-8"))
        bones = collect_bones(doc.get("outliner", []))
        kept = [a for a in doc.get("animations", []) if a["name"] not in skill_map]
        for clip_name, spec in skill_map.items():
            kept.append(_make_bb_anim(clip_name, spec, bones))
            total_upgraded += 1
        doc["animations"] = kept
        p.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
        if bm_dst.exists():
            shutil.copy2(p, bm_dst / p.name)
        print(f"BESPOKE_W3_BOSS_ANIMS {mob_id:32s} total_clips={len(kept)} bespoke={len(skill_map)}")
    print(f"DONE_W3_BESPOKE_ANIMS upgraded_clips={total_upgraded}")


if __name__ == "__main__":
    main()
