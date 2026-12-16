"""
ASHEN REALMS: THE ETERNAL TOWER - World 01 (Valthera) Bespoke Mini-Boss & World Guardian
Mechanics + Unique Named Skill Animations Pipeline.

Replaces generic skill_1..3 templates on the 5 Boss-tier models (#19-#23) with
100% bespoke, boss-specific named animation clips and exports the complete runtime
mechanics spec to manifests/world_01_boss_mechanics_and_skills.json:
  #19 valthera_wardstone_colossus  -> 4 unique skill/mechanic clips + base movement (11 clips)
  #20 valthera_crimson_executioner -> 4 unique skill/mechanic clips + base movement (11 clips)
  #21 valthera_armored_warbear     -> 4 unique skill/mechanic clips + base movement (11 clips)
  #22 valthera_gilded_warhound     -> 4 unique skill/mechanic clips + base movement (11 clips)
  #23 valthera_fallen_guardian     -> 8 unique 3-phase boss clips + base movement   (15 clips)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
BB_DIR = MOB_ROOT / "bbmodel"
MANIFEST_DIR = MOB_ROOT / "manifests"
sys.path.insert(0, str(SCRIPT_DIR))

from upgrade_world_01_movement_and_skills import (  # noqa: E402
    build_bb_anim,
    collect_bones,
)

# ==============================================================================
# BESPOKE BOSS & MINI-BOSS ANIMATION CLIPS (Unique per Boss!)
# ==============================================================================
BESPOKE_ANIMS: dict[str, dict[str, tuple[str, list]]] = {
    # --------------------------------------------------------------------------
    # #19 MOSSBOUND WARDSTONE COLOSSUS (Siege Ruin Titan)
    # --------------------------------------------------------------------------
    "valthera_wardstone_colossus": {
        "obelisk_ruin_sweep": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
            (0.46, {"pelvis": {"pos": (0, -1.2, 0)}, "torso": {"rot": (10, -58, 0)}, "arm_r": {"rot": (-86, -38, -44)}, "arm_l": {"rot": (-28, 22, 16)}, "weapon_r": {"rot": (-22, 0, 0)}}),
            (0.68, {"pelvis": {"pos": (0, -2.4, -2.6)}, "torso": {"rot": (18, 66, 0)}, "arm_r": {"rot": (-70, 48, -20)}, "weapon_r": {"rot": (42, 0, 0)}}),
            (0.88, {"pelvis": {"pos": (0, -2.0, -2.2)}, "torso": {"rot": (14, 54, 0)}, "arm_r": {"rot": (-62, 42, -16)}}),
            (1.30, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "arm_l": {"rot": (-8, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
        ]),
        "cathedral_bell_quake": ("once", [
            (0.0, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "core_crystal": {"pos": (0, 0, 0)}}),
            (0.55, {"pelvis": {"pos": (0, 2.8, 0)}, "torso": {"rot": (-28, 0, 0)}, "head": {"rot": (-24, 0, 0)}, "core_crystal": {"pos": (0, 0, -1.8)}, "arm_r": {"rot": (-158, 0, -26)}, "arm_l": {"rot": (-158, 0, 26)}}),
            (0.76, {"pelvis": {"pos": (0, -5.8, -2.2)}, "torso": {"rot": (46, 0, 0)}, "core_crystal": {"pos": (0, 0, -2.2)}, "arm_r": {"rot": (56, 0, -10)}, "arm_l": {"rot": (56, 0, 10)}}),
            (1.12, {"pelvis": {"pos": (0, -5.0, -2.0)}, "torso": {"rot": (40, 0, 0)}, "core_crystal": {"pos": (0, 0, -1.5)}}),
            (1.58, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "core_crystal": {"pos": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "arm_l": {"rot": (-8, 0, 0)}}),
        ]),
        "furnace_brazier_crash": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "core_crystal": {"pos": (0, 0, 0)}}),
            (0.58, {"pelvis": {"pos": (0, 1.8, 1.2)}, "torso": {"rot": (-24, -22, 0)}, "core_crystal": {"pos": (0, 0, -2.4)}, "arm_r": {"rot": (-152, -10, -14)}, "weapon_r": {"rot": (-28, 0, 0)}}),
            (0.80, {"pelvis": {"pos": (0, -4.2, -3.4)}, "torso": {"rot": (42, 24, 0)}, "core_crystal": {"pos": (0, 0, -2.8)}, "arm_r": {"rot": (54, 18, 8)}, "weapon_r": {"rot": (46, 0, 0)}}),
            (1.42, {"pelvis": {"pos": (0, -3.8, -3.2)}, "torso": {"rot": (38, 20, 0)}, "core_crystal": {"pos": (0, 0, -2.6)}}),
            (1.90, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "core_crystal": {"pos": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
        ]),
        "wardstone_aegis_resonance": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "core_crystal": {"pos": (0, 0, 0)}}),
            (0.45, {"pelvis": {"pos": (0, -2.4, 0)}, "torso": {"rot": (16, 0, 0)}, "arm_r": {"rot": (-56, 30, 18)}, "arm_l": {"rot": (-56, -30, -18)}, "core_crystal": {"pos": (0, 0, -2.2)}}),
            (0.95, {"pelvis": {"pos": (0, 1.2, 0)}, "torso": {"rot": (-22, 0, 0)}, "head": {"rot": (-26, 0, 0)}, "arm_r": {"rot": (-118, -24, -52)}, "arm_l": {"rot": (-118, 24, 52)}, "core_crystal": {"pos": (0, 0, -2.8)}}),
            (1.45, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-8, 0, 0)}, "arm_l": {"rot": (-8, 0, 0)}, "core_crystal": {"pos": (0, 0, 0)}}),
        ]),
    },

    # --------------------------------------------------------------------------
    # #20 DREADLORD VAREK — EXECUTIONER (Crimson Warlord)
    # --------------------------------------------------------------------------
    "valthera_crimson_executioner": {
        "guillotine_verdict": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}}),
            (0.48, {"pelvis": {"pos": (0, 2.0, 1.0)}, "torso": {"rot": (-26, -18, 0)}, "arm_r": {"rot": (-160, -10, -14)}, "arm_l": {"rot": (-122, 24, 18)}, "weapon_r": {"rot": (-30, 0, 0)}}),
            (0.66, {"pelvis": {"pos": (0, -3.4, -3.2)}, "torso": {"rot": (40, 22, 0)}, "arm_r": {"rot": (56, 16, 10)}, "arm_l": {"rot": (32, -14, -12)}, "weapon_r": {"rot": (44, 0, 0)}}),
            (0.92, {"pelvis": {"pos": (0, -3.0, -3.0)}, "torso": {"rot": (36, 18, 0)}, "arm_r": {"rot": (50, 14, 8)}}),
            (1.36, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
        ]),
        "crimson_tempest": ("once", [
            (0.0, {"pelvis": {"rot": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}}),
            (0.36, {"pelvis": {"rot": (0, -50, 0)}, "torso": {"rot": (14, -24, 0)}, "arm_r": {"rot": (-86, -42, -72)}, "arm_l": {"rot": (-74, 34, 62)}}),
            (0.62, {"pelvis": {"rot": (0, 160, 0)}, "torso": {"rot": (18, 22, 0)}, "arm_r": {"rot": (-88, 22, -78)}, "arm_l": {"rot": (-78, -22, 66)}}),
            (0.88, {"pelvis": {"rot": (0, 350, 0)}, "torso": {"rot": (18, 22, 0)}, "arm_r": {"rot": (-88, 22, -78)}, "arm_l": {"rot": (-78, -22, 66)}}),
            (1.12, {"pelvis": {"rot": (0, 540, 0)}, "torso": {"rot": (14, 16, 0)}, "arm_r": {"rot": (-84, 14, -68)}, "arm_l": {"rot": (-72, -14, 58)}}),
            (1.56, {"pelvis": {"rot": (0, 720, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}}),
        ]),
        "shield_hook_drag": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}}),
            (0.28, {"torso": {"rot": (8, 32, 0)}, "arm_l": {"rot": (-74, -28, 20)}, "arm_r": {"rot": (20, -14, -18)}}),
            (0.46, {"pelvis": {"pos": (0, -1.4, -3.0)}, "torso": {"rot": (18, -36, 0)}, "arm_l": {"rot": (-98, 28, -14)}, "arm_r": {"rot": (-128, -18, -16)}}),
            (0.66, {"pelvis": {"pos": (0, -1.8, -3.6)}, "torso": {"rot": (24, 38, 0)}, "arm_r": {"rot": (48, 24, 12)}, "weapon_r": {"rot": (30, 0, 0)}}),
            (1.12, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
        ]),
        "dreadlord_banner_decree": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
            (0.42, {"pelvis": {"pos": (0, -2.0, 0)}, "torso": {"rot": (-22, 0, 0)}, "head": {"rot": (-30, 0, 0)}, "arm_r": {"rot": (-152, 0, -28)}, "arm_l": {"rot": (-146, 0, 28)}}),
            (0.92, {"pelvis": {"pos": (0, -1.6, 0)}, "torso": {"rot": (-18, 0, 0)}, "head": {"rot": (-26, 0, 0)}, "arm_r": {"rot": (-158, 0, -36)}, "arm_l": {"rot": (-152, 0, 36)}}),
            (1.40, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}}),
        ]),
    },

    # --------------------------------------------------------------------------
    # #21 IRONCLAD WAR-BEAR (Armored Siege Beast)
    # --------------------------------------------------------------------------
    "valthera_armored_warbear": {
        "ironclad_earth_maul": ("once", [
            (0.0, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}}),
            (0.46, {"body": {"pos": (0, 4.6, 2.2), "rot": (-42, 0, 0)}, "chest": {"rot": (-24, 0, 0)}, "head": {"rot": (-20, 0, 0)}, "jaw": {"rot": (50, 0, 0)}, "leg_fl": {"rot": (-66, 0, 22)}, "leg_fr": {"rot": (-66, 0, -22)}}),
            (0.68, {"body": {"pos": (0, -3.2, -3.8), "rot": (26, 0, 0)}, "chest": {"rot": (20, 0, 0)}, "head": {"rot": (18, 0, 0)}, "jaw": {"rot": (8, 0, 0)}, "leg_fl": {"rot": (42, 0, 0)}, "leg_fr": {"rot": (42, 0, 0)}}),
            (1.22, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}, "leg_fl": {"rot": (0, 0, 0)}, "leg_fr": {"rot": (0, 0, 0)}}),
        ]),
        "siege_barding_trample": ("once", [
            (0.0, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}}),
            (0.42, {"body": {"pos": (0, -2.0, 3.0), "rot": (18, 0, 0)}, "neck": {"rot": (26, 0, 0)}, "head": {"rot": (32, 0, 0)}, "leg_fl": {"rot": (-36, 0, 0)}, "leg_fr": {"rot": (30, 0, 0)}}),
            (0.76, {"body": {"pos": (0, 1.4, -6.8), "rot": (-14, 0, 0)}, "neck": {"rot": (-14, 0, 0)}, "head": {"rot": (-22, 0, 0)}, "jaw": {"rot": (38, 0, 0)}, "leg_fl": {"rot": (48, 0, 0)}, "leg_fr": {"rot": (-42, 0, 0)}}),
            (1.30, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "neck": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}, "leg_fl": {"rot": (0, 0, 0)}, "leg_fr": {"rot": (0, 0, 0)}}),
        ]),
        "fortress_war_roar": ("once", [
            (0.0, {"body": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
            (0.38, {"body": {"pos": (0, 2.4, 0), "rot": (-24, 0, 0)}, "chest": {"rot": (-18, 0, 0)}, "neck": {"rot": (-28, 0, 0)}, "head": {"rot": (-34, 0, 0)}, "jaw": {"rot": (58, 0, 0)}}),
            (0.92, {"body": {"pos": (0, 2.8, 0), "rot": (-26, 0, 0)}, "chest": {"rot": (-20, 0, 0)}, "neck": {"rot": (-30, 8, 0)}, "head": {"rot": (-36, -8, 0)}, "jaw": {"rot": (62, 0, 0)}}),
            (1.36, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "neck": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}}),
        ]),
        "barding_shatter_stagger": ("once", [
            (0.0, {"body": {"rot": (0, 0, 0)}}),
            (0.24, {"body": {"pos": (0, -2.4, 2.8), "rot": (-22, 0, 18)}, "head": {"rot": (-24, -18, 0)}, "jaw": {"rot": (42, 0, 0)}}),
            (0.90, {"body": {"pos": (0, -2.8, 3.0), "rot": (-14, 0, -14)}, "head": {"rot": (-14, 14, 0)}, "jaw": {"rot": (28, 0, 0)}}),
            (1.65, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}}),
        ]),
    },

    # --------------------------------------------------------------------------
    # #22 BLIGHTED MAW ALPHA (Hyper-Agile Armored Dire War-Mastiff)
    # --------------------------------------------------------------------------
    "valthera_gilded_warhound": {
        "gilded_jaw_rend": ("once", [
            (0.0, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}}),
            (0.30, {"body": {"pos": (0, -3.2, 2.6), "rot": (22, 0, 0)}, "head": {"rot": (-20, 0, 0)}, "jaw": {"rot": (46, 0, 0)}, "leg_fl": {"rot": (-34, 0, 0)}, "leg_fr": {"rot": (-34, 0, 0)}}),
            (0.52, {"body": {"pos": (0, 5.2, -6.2), "rot": (-24, 0, 0)}, "leg_fl": {"rot": (60, 0, 0)}, "leg_fr": {"rot": (60, 0, 0)}, "leg_bl": {"rot": (-52, 0, 0)}, "leg_br": {"rot": (-52, 0, 0)}, "jaw": {"rot": (54, 0, 0)}}),
            (0.72, {"body": {"pos": (0, -1.8, -4.6), "rot": (14, 0, 0)}, "jaw": {"rot": (0, 0, 0)}}),
            (1.06, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}, "leg_fl": {"rot": (0, 0, 0)}, "leg_fr": {"rot": (0, 0, 0)}, "leg_bl": {"rot": (0, 0, 0)}, "leg_br": {"rot": (0, 0, 0)}}),
        ]),
        "tail_halberd_drift": ("once", [
            (0.0, {"body": {"rot": (0, 0, 0)}, "tail_base": {"rot": (0, 0, 0)}}),
            (0.32, {"body": {"pos": (0, 0.8, -2.0), "rot": (0, -52, 0)}, "tail_base": {"rot": (16, -42, 0)}, "tail_tip": {"rot": (12, -48, 0)}}),
            (0.58, {"body": {"pos": (0, 0.4, -3.6), "rot": (0, 165, 0)}, "tail_base": {"rot": (18, 56, 0)}, "tail_tip": {"rot": (14, 62, 0)}}),
            (1.02, {"body": {"pos": (0, 0, 0), "rot": (0, 360, 0)}, "tail_base": {"rot": (0, 0, 0)}, "tail_tip": {"rot": (0, 0, 0)}}),
        ]),
        "chain_snap_frenzy": ("once", [
            (0.0, {"neck": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
            (0.36, {"body": {"pos": (0, 1.8, 0), "rot": (-20, 0, 0)}, "neck": {"rot": (-30, 0, 0)}, "head": {"rot": (-36, 0, 0)}, "jaw": {"rot": (56, 0, 0)}, "tail_base": {"rot": (-24, 0, 0)}}),
            (0.86, {"body": {"pos": (0, 2.0, 0), "rot": (-22, 0, 0)}, "neck": {"rot": (-32, 10, 0)}, "head": {"rot": (-38, -10, 0)}, "jaw": {"rot": (60, 0, 0)}}),
            (1.26, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "neck": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "jaw": {"rot": (4, 0, 0)}, "tail_base": {"rot": (0, 0, 0)}}),
        ]),
        "predator_stalk_dash": ("once", [
            (0.0, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}}),
            (0.24, {"body": {"pos": (0, -3.0, 0), "rot": (14, 24, 0)}, "chest": {"rot": (10, -18, 0)}, "head": {"rot": (-10, -24, 0)}}),
            (0.56, {"body": {"pos": (0, -2.4, -4.8), "rot": (10, -28, 0)}, "chest": {"rot": (8, 20, 0)}, "head": {"rot": (-8, 24, 0)}}),
            (0.92, {"body": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "chest": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}}),
        ]),
    },

    # --------------------------------------------------------------------------
    # #23 THE FALLEN GUARDIAN (WORLD GUARDIAN — FLOOR 1 FINAL BOSS · 3 PHASES)
    # --------------------------------------------------------------------------
    "valthera_fallen_guardian": {
        "p1_solaris_combo": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}}),
            (0.32, {"torso": {"rot": (-12, -36, 0)}, "arm_r": {"rot": (-128, -24, -18)}, "weapon_r": {"rot": (-18, 0, 0)}}),
            (0.50, {"pelvis": {"pos": (0, -1.6, -2.2)}, "torso": {"rot": (20, 42, 0)}, "arm_r": {"rot": (48, 28, 12)}, "weapon_r": {"rot": (32, 0, 0)}}),
            (0.84, {"pelvis": {"pos": (0, 1.4, -1.6)}, "torso": {"rot": (-24, -18, 0)}, "arm_r": {"rot": (-154, -10, -14)}, "weapon_r": {"rot": (-26, 0, 0)}}),
            (1.04, {"pelvis": {"pos": (0, -3.4, -4.2)}, "torso": {"rot": (38, 22, 0)}, "arm_r": {"rot": (58, 16, 10)}, "weapon_r": {"rot": (44, 0, 0)}}),
            (1.56, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
        ]),
        "p1_aegis_fortress_slam": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_l": {"rot": (-14, 0, 0)}}),
            (0.42, {"pelvis": {"pos": (0, 1.6, 0)}, "torso": {"rot": (-14, 28, 0)}, "arm_l": {"rot": (-108, -24, 18)}, "shield_l": {"rot": (-18, 0, 0)}, "arm_r": {"rot": (24, 0, -18)}}),
            (0.64, {"pelvis": {"pos": (0, -4.2, -3.6)}, "torso": {"rot": (32, -34, 0)}, "arm_l": {"rot": (34, 26, -12)}, "shield_l": {"rot": (24, 0, 0)}}),
            (1.18, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_l": {"rot": (-14, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "shield_l": {"rot": (0, 0, 0)}}),
        ]),
        "p1_aegis_counter_thrust": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_l": {"rot": (-42, 24, 0)}}),
            (0.36, {"pelvis": {"pos": (0, -1.6, 1.0)}, "torso": {"rot": (8, 32, 0)}, "arm_l": {"rot": (-66, 36, -10)}, "arm_r": {"rot": (-32, -22, -24)}}),
            (0.54, {"pelvis": {"pos": (0, -1.0, -4.4)}, "torso": {"rot": (16, -34, 0)}, "arm_l": {"rot": (-44, -22, 22)}, "arm_r": {"rot": (-92, 16, 0)}, "weapon_r": {"rot": (62, 0, 0)}}),
            (1.02, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_l": {"rot": (-14, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
        ]),
        "p2_solar_heart_awakening": ("once", [
            (0.0, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}}),
            (0.52, {"pelvis": {"pos": (0, -5.2, 0)}, "torso": {"rot": (26, 0, 0)}, "head": {"rot": (22, 0, 0)}, "arm_r": {"rot": (-48, 28, 18)}, "arm_l": {"rot": (-48, -28, -18)}}),
            (0.84, {"pelvis": {"pos": (0, 3.2, 0)}, "torso": {"rot": (-28, 0, 0)}, "head": {"rot": (-32, 0, 0)}, "arm_r": {"rot": (-132, -20, -64)}, "arm_l": {"rot": (-132, 20, 64)}}),
            (1.28, {"pelvis": {"pos": (0, 1.6, 0)}, "torso": {"rot": (-18, 0, 0)}, "arm_r": {"rot": (-118, -16, -52)}, "arm_l": {"rot": (-118, 16, 52)}}),
            (1.75, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}}),
        ]),
        "p2_sovereign_sun_cyclone": ("once", [
            (0.0, {"pelvis": {"rot": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}}),
            (0.42, {"pelvis": {"rot": (0, -54, 0)}, "torso": {"rot": (16, -24, 0)}, "arm_r": {"rot": (-88, -42, -74)}, "arm_l": {"rot": (-76, 32, 60)}}),
            (0.72, {"pelvis": {"rot": (0, 180, 0)}, "torso": {"rot": (18, 22, 0)}, "arm_r": {"rot": (-90, 22, -78)}, "arm_l": {"rot": (-78, -22, 64)}}),
            (1.02, {"pelvis": {"rot": (0, 360, 0)}, "torso": {"rot": (18, 22, 0)}, "arm_r": {"rot": (-90, 22, -78)}, "arm_l": {"rot": (-78, -22, 64)}}),
            (1.30, {"pelvis": {"rot": (0, 540, 0)}, "torso": {"rot": (14, 16, 0)}, "arm_r": {"rot": (-84, 14, -68)}, "arm_l": {"rot": (-72, -14, 56)}}),
            (1.76, {"pelvis": {"rot": (0, 720, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}}),
        ]),
        "p2_radiant_pillars": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}}),
            (0.48, {"pelvis": {"pos": (0, 1.8, 0)}, "torso": {"rot": (-18, 0, 0)}, "head": {"rot": (-24, 0, 0)}, "arm_r": {"rot": (-166, 0, -10)}, "weapon_r": {"rot": (-18, 0, 0)}}),
            (0.74, {"pelvis": {"pos": (0, -4.4, -1.8)}, "torso": {"rot": (34, 0, 0)}, "arm_r": {"rot": (38, 0, -6)}, "weapon_r": {"rot": (52, 0, 0)}}),
            (1.22, {"pelvis": {"pos": (0, -4.0, -1.8)}, "torso": {"rot": (30, 0, 0)}}),
            (1.64, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
        ]),
        "p3_judgment_of_valthera": ("once", [
            (0.0, {"pelvis": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}}),
            (0.58, {"pelvis": {"pos": (0, 3.8, 0), "rot": (0, -38, 0)}, "torso": {"rot": (-30, -24, 0)}, "head": {"rot": (-26, 0, 0)}, "arm_r": {"rot": (-166, -16, -24)}, "arm_l": {"rot": (-126, 24, 34)}, "weapon_r": {"rot": (-32, 0, 0)}}),
            (0.92, {"pelvis": {"pos": (0, 4.4, 0), "rot": (0, -42, 0)}, "torso": {"rot": (-32, -26, 0)}, "arm_r": {"rot": (-170, -18, -26)}}),
            (1.12, {"pelvis": {"pos": (0, -4.8, -5.4), "rot": (0, 40, 0)}, "torso": {"rot": (44, 34, 0)}, "arm_r": {"rot": (60, 24, 16)}, "arm_l": {"rot": (32, -26, -18)}, "weapon_r": {"rot": (48, 0, 0)}}),
            (1.52, {"pelvis": {"pos": (0, -4.4, -5.0), "rot": (0, 36, 0)}, "torso": {"rot": (40, 30, 0)}, "arm_r": {"rot": (54, 18, 12)}}),
            (2.05, {"pelvis": {"pos": (0, 0, 0), "rot": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
        ]),
        "p3_eclipse_breaker_combo": ("once", [
            (0.0, {"torso": {"rot": (0, 0, 0)}}),
            (0.28, {"torso": {"rot": (-10, -44, 0)}, "arm_r": {"rot": (-124, -28, -24)}}),
            (0.46, {"pelvis": {"pos": (0, -1.8, -2.6)}, "torso": {"rot": (22, 48, 0)}, "arm_r": {"rot": (50, 32, 16)}, "weapon_r": {"rot": (34, 0, 0)}}),
            (0.68, {"pelvis": {"pos": (0, -1.8, -4.2)}, "torso": {"rot": (20, -48, 0)}, "arm_r": {"rot": (-78, -36, -42)}}),
            (0.96, {"pelvis": {"pos": (0, 2.6, -4.0)}, "torso": {"rot": (-28, 0, 0)}, "arm_r": {"rot": (-162, 0, -16)}, "arm_l": {"rot": (-134, 0, 20)}}),
            (1.18, {"pelvis": {"pos": (0, -4.4, -6.2)}, "torso": {"rot": (42, 18, 0)}, "arm_r": {"rot": (58, 18, 12)}, "weapon_r": {"rot": (46, 0, 0)}}),
            (1.75, {"pelvis": {"pos": (0, 0, 0)}, "torso": {"rot": (0, 0, 0)}, "arm_r": {"rot": (-12, 0, 0)}, "arm_l": {"rot": (-12, 0, 0)}, "weapon_r": {"rot": (0, 0, 0)}}),
        ]),
    },
}


# ==============================================================================
# COMPLETE MACHINE-READABLE BOSS & MINI-BOSS MECHANICS SPECIFICATION
# ==============================================================================
BOSS_MECHANICS_SPEC: dict[str, Any] = {
    "world": "world_01_valthera",
    "dynamic_boss_scaling_blueprint": {
        "players_1": {"hp_mult": 1.00, "dmg_mult": 1.00, "extra_aoe": False, "summon_adds": False},
        "players_2": {"hp_mult": 1.65, "dmg_mult": 1.15, "extra_aoe": False, "summon_adds": False},
        "players_3": {"hp_mult": 2.30, "dmg_mult": 1.30, "extra_aoe": True, "summon_adds": True},
        "players_4": {"hp_mult": 2.95, "dmg_mult": 1.45, "extra_aoe": True, "summon_adds": True},
        "players_5": {"hp_mult": 3.60, "dmg_mult": 1.60, "extra_aoe": True, "summon_adds": True},
    },
    "minibosses": [
        {
            "num": 19, "mob_id": "valthera_wardstone_colossus", "name": "Mossbound Wardstone Colossus",
            "archetype": "Siege Ruin Construct", "poise": 260, "walk_speed": 0.16, "run_speed": 0.25,
            "signature_mechanic": {
                "name": "Furnace Core Overheat & Cathedral Bell Resonance",
                "rules": [
                    "Mặc định lớp đá phế tích giảm 15% sát thương vật lý; nhưng sau khi tung 'furnace_brazier_crash', song sắt lò lửa giữa ngực mở hé 2.2s (Overheat).",
                    "Đánh vào lõi ngực lúc Overheat gây 1.75x sát thương và gấp đôi sát thương Poise (dễ kích hoạt Stagger 1.5s).",
                    "Tại mốc 50% HP, Boss rung Chuông Thánh Đường sau lưng ('wardstone_aegis_resonance'): nếu không phá vỡ 120 Poise trong 0.95s tụ lực, Boss nhận khiên Đá Cổ Ngữ (12% Max HP) trong 10s.",
                ],
            },
            "skills": [
                {"clip": "obelisk_ruin_sweep", "name": "Obelisk Ruin Sweep", "windup_ms": 460, "active_ms": 220, "recovery_ms": 420, "cd_s": 7.5, "dmg_mult": 1.95, "shape": "Arc 5.5m / 180°", "status": "Heavy Knockback", "counterplay": "Lăn i-frame vào sát chân trụ ngược chiều quét"},
                {"clip": "cathedral_bell_quake", "name": "Cathedral Bell-Quake", "windup_ms": 550, "active_ms": 360, "recovery_ms": 460, "cd_s": 12.0, "dmg_mult": 2.35, "shape": "2 Vòng đồng tâm (3.5m trong -> 7.0m ngoài)", "status": "Stun 1.0s vòng trong", "counterplay": "Né sóng vòng trong ở 0.55s rồi bước vào trong khi sóng ngoài lan ra"},
                {"clip": "furnace_brazier_crash", "name": "Furnace Brazier Crash", "windup_ms": 580, "active_ms": 260, "recovery_ms": 620, "cd_s": 14.0, "dmg_mult": 2.60, "shape": "Khe nứt thẳng 8.5m × 2.5m", "status": "Burn (4s) + Mở yếu điểm Overheat 2.2s", "counterplay": "Né ngang khe nứt -> dồn sát thương vào lõi lò lửa đang mở"},
                {"clip": "wardstone_aegis_resonance", "name": "Wardstone Aegis Resonance", "windup_ms": 950, "active_ms": 300, "recovery_ms": 450, "cd_s": 24.0, "dmg_mult": 1.40, "shape": "Vòng chấn 6.0m + Khiên 12% Max HP", "status": "Shield + Knockback", "counterplay": "Ngắt bằng Shield Bash / Heavy Strike phá Poise trước 0.95s"},
            ],
        },
        {
            "num": 20, "mob_id": "valthera_crimson_executioner", "name": "Dreadlord Varek (Executioner)",
            "archetype": "Relentless Armored Warlord", "poise": 220, "walk_speed": 0.21, "run_speed": 0.34,
            "signature_mechanic": {
                "name": "Executioner's Mark & Bloodied War-Standards",
                "rules": [
                    "Mỗi đòn trúng của Varek cộng 1 tầng 'Executioner's Mark' (tối đa 3 tầng, tồn tại 8s). Ở 3 tầng, đòn 'guillotine_verdict' gây +35% sát thương hành quyết.",
                    "Tại mốc 55% HP, Varek hô 'dreadlord_banner_decree' tạo vùng Bloodied Ground bán kính 7m tăng +20% tốc đánh & ATK trong 12s.",
                    "Kéo Varek ra khỏi vùng cờ hoặc ngắt chiêu hô lệnh sẽ tước buff và mở 1.2s phản công.",
                ],
            },
            "skills": [
                {"clip": "guillotine_verdict", "name": "Guillotine Verdict", "windup_ms": 480, "active_ms": 200, "recovery_ms": 440, "cd_s": 8.0, "dmg_mult": 2.25, "shape": "Đường bổ thẳng 5.0m × 2.0m", "status": "Execute (+35% khi đủ 3 Mark)", "counterplay": "Lăn ngang ở đỉnh giơ rìu; không bao giờ lăn lùi"},
                {"clip": "crimson_tempest", "name": "Crimson Tempest", "windup_ms": 360, "active_ms": 760, "recovery_ms": 440, "cd_s": 11.5, "dmg_mult": 2.45, "shape": "Xoay 360° bán kính 4.5m (3 hit)", "status": "Bleed II + 1 Mark/hit", "counterplay": "Dash ra ngoài 4.5m -> phản công vào nhịp dừng 0.44s"},
                {"clip": "shield_hook_drag", "name": "Shield-Hook & Cleave", "windup_ms": 280, "active_ms": 380, "recovery_ms": 460, "cd_s": 9.0, "dmg_mult": 1.90, "shape": "Đập khiên 3.0m -> Chém nối 3.8m", "status": "Stagger 0.5s + Bleed", "counterplay": "Cẩn thận đòn 2 nhịp: né cú đập khiên rồi né tiếp nhát bổ ngang"},
                {"clip": "dreadlord_banner_decree", "name": "Dreadlord Banner Decree", "windup_ms": 420, "active_ms": 500, "recovery_ms": 480, "cd_s": 22.0, "dmg_mult": 1.65, "shape": "Vòng 7.0m Bloodied Ground (12s)", "status": "Self +20% ATK/Speed + Slow địch", "counterplay": "Ngắt bằng CC hoặc kéo Boss rời khỏi vùng cờ"},
            ],
        },
        {
            "num": 21, "mob_id": "valthera_armored_warbear", "name": "Ironclad War-Bear",
            "archetype": "Armored Siege Beast", "poise": 250, "walk_speed": 0.20, "run_speed": 0.35,
            "signature_mechanic": {
                "name": "3-Layer Siege Barding & Wall-Crash Stagger",
                "rules": [
                    "Khởi đầu trận với 3 lớp Giáp Công Thành (giảm 25% sát thương vật lý; không giảm sát thương phép).",
                    "Khi gấu dùng 'siege_barding_trample', nếu người chơi dụ gấu húc vào tường/cột đá hoặc chặn bằng kỹ năng Counter, gấu tự kích hoạt 'barding_shatter_stagger' (choáng 1.65s) và rớt vĩnh viễn 1 lớp giáp.",
                    "Khi bung hết 3 lớp giáp, gấu tăng +15% tốc chạy nhưng nhận đủ 100% sát thương vật lý + 1.25x sát thương chí mạng.",
                ],
            },
            "skills": [
                {"clip": "ironclad_earth_maul", "name": "Ironclad Earth-Maul", "windup_ms": 460, "active_ms": 220, "recovery_ms": 540, "cd_s": 7.5, "dmg_mult": 2.15, "shape": "Nón 4.5m / 130°", "status": "Armor Break (-20% DEF, 5s)", "counterplay": "Lăn qua chân sau khi gấu chồm thẳng đứng"},
                {"clip": "siege_barding_trample", "name": "Siege Barding Trample", "windup_ms": 420, "active_ms": 380, "recovery_ms": 540, "cd_s": 10.5, "dmg_mult": 2.35, "shape": "Đường húc 9.5m × 2.8m", "status": "Knockup + Stun 0.8s", "counterplay": "Đứng trước vật cản rồi né vuông góc để gấu húc tường tự choáng"},
                {"clip": "fortress_war_roar", "name": "Fortress War-Roar", "windup_ms": 380, "active_ms": 540, "recovery_ms": 440, "cd_s": 16.0, "dmg_mult": 1.60, "shape": "Vòng 6.5m", "status": "Self +20% DEF (6s) + Đẩy lùi", "counterplay": "Chuyển sang sát thương phép hoặc giữ khoảng cách chờ hết 6s"},
                {"clip": "barding_shatter_stagger", "name": "Barding Shatter (Mechanic State)", "windup_ms": 0, "active_ms": 1650, "recovery_ms": 0, "cd_s": 0.0, "dmg_mult": 0.0, "shape": "Self Vulnerability Window", "status": "-1 Lớp Giáp Barding + 1.5x DMG nhận vào", "counterplay": "Dồn toàn bộ burst skill & Ultimate trong 1.65s gấu ngã choáng"},
            ],
        },
        {
            "num": 22, "mob_id": "valthera_gilded_warhound", "name": "Blighted Maw Alpha",
            "archetype": "Hyper-Agile Apex Hunter", "poise": 190, "walk_speed": 0.26, "run_speed": 0.43,
            "signature_mechanic": {
                "name": "Predator's Scent & Chain-Tether Hunt",
                "rules": [
                    "Mục tiêu dính Bleed từ Alpha sẽ bị đánh dấu 'Marked Prey' trong 6s — Alpha tự động ưu tiên đổi mục tiêu sang người bị đánh dấu và tăng +15% tốc độ lao.",
                    "Alpha có chuỗi né ngang 'predator_stalk_dash' để vòng ra sau lưng người chơi đánh tầm xa/healer.",
                    "Nếu người chơi thanh tẩy Bleed hoặc né chuẩn (i-frame) cú 'gilded_jaw_rend', Alpha mất dấu Prey và lộ bụng không giáp trong 1.2s.",
                ],
            },
            "skills": [
                {"clip": "gilded_jaw_rend", "name": "Gilded Jaw-Rend", "windup_ms": 300, "active_ms": 260, "recovery_ms": 380, "cd_s": 6.5, "dmg_mult": 2.00, "shape": "Nhảy vồ 7.5m", "status": "Deep Bleed (5s) + Marked Prey", "counterplay": "Canh né 0.30s ngay lúc cất nhảy -> phản công khi chạm đất"},
                {"clip": "tail_halberd_drift", "name": "Tail-Halberd Drift Slash", "windup_ms": 320, "active_ms": 280, "recovery_ms": 420, "cd_s": 9.0, "dmg_mult": 2.15, "shape": "Lướt 4m + Quét đuôi 360° (3.8m)", "status": "Slow II (3s) + Bleed", "counterplay": "Không áp sát sớm ngay sau khi Alpha lướt ngang — chờ hết vòng đuôi"},
                {"clip": "chain_snap_frenzy", "name": "Chain-Snap Alpha Frenzy", "windup_ms": 360, "active_ms": 500, "recovery_ms": 400, "cd_s": 16.0, "dmg_mult": 1.50, "shape": "Vòng 7.0m", "status": "Self +25% Speed/ATK (7s)", "counterplay": "Ngắt tiếng hú bằng CC/Stun để triệt tiêu trạng thái cuồng nộ"},
                {"clip": "predator_stalk_dash", "name": "Predator Flank-Dash", "windup_ms": 240, "active_ms": 320, "recovery_ms": 360, "cd_s": 8.0, "dmg_mult": 1.25, "shape": "Lướt vòng cung 5.5m ra sau lưng", "status": "Tái định vị + Nối ngay Jaw-Rend", "counterplay": "Xoay camera theo hướng lướt và giữ sẵn 25 STA cho cú vồ nối tiếp"},
            ],
        },
    ],
    "world_guardian": {
        "num": 23, "mob_id": "valthera_fallen_guardian", "name": "The Fallen Guardian",
        "title": "World Guardian — Boss Cuối Tầng 1 (Valthera)",
        "scale_blocks": "4.4–5.1 blocks (169 sculpted elements)",
        "poise": 420, "walk_speed": 0.20, "run_speed": 0.33, "enrage_seconds": 480,
        "entry_requirement": "Challenge Key Tầng 1 (Solo hoặc Party 1–5 người)",
        "victory_reward": "Floor Seal Tầng 1 + Tiến trình Thánh Tích Solar Heart + Loot cá nhân",
        "core_mechanics": [
            {
                "name": "1. Aegis Guard Stance (Thế Thủ Đại Khiên — Phase 1 & 2)",
                "detail": "Mỗi 18s, Boss giơ Đại Khiên Aegis of Valthera trong 2.5s (giảm 60% sát thương từ phía trước). Nếu người chơi đánh thường liên tiếp 2 lần vào mặt khiên, Boss phản công tức thì bằng 'p1_aegis_counter_thrust' (2.10× xuyên giáp). Cách phá: đánh vòng sau lưng hoặc dùng kỹ năng phá giáp/Stun.",
            },
            {
                "name": "2. Solar Heart Resonance (Cộng Hưởng Trái Tim Mặt Trời — Phase 2 & 3)",
                "detail": "Từ 65% HP trở xuống, lõi Solar Heart giữa ngực bừng sáng. Sau mỗi kỹ năng lớn, trên sàn đấu trường xuất hiện Solar Seals (1 ấn khi Solo, 2–3 ấn khi Party 3–5 người) phát nổ sau 2.8s. Phá hoặc né sạch Solar Seals giúp Boss không tích tầng Solar Charge (tối đa 3 tầng = +30% sát thương Ultimate).",
            },
            {
                "name": "3. Sovereign Poise Break & Riposte Window (Vỡ Thế 420 Poise)",
                "detail": "Phá đủ 420 Poise kích hoạt 'stagger' trong 2.0s: Boss quỳ gối hạ đại khiên, nhận 1.50× sát thương và reset toàn bộ tầng Solar Charge.",
            },
            {
                "name": "4. Dynamic Boss Scaling (1–5 Người Chơi)",
                "detail": "Áp dụng đúng công thức Blueprint: 1 người (1.00× HP / 1.00× DMG) → 3 người (2.30× HP / 1.30× DMG + mở thêm Solar Seals & triệu hồi 2 Fallen Valthera Militia ở Phase 2) → 5 người (3.60× HP / 1.60× DMG).",
            },
        ],
        "phases": [
            {
                "phase": 1, "hp_range": "100% – 65%", "title": "The Oathbound Knight (Hiệp Sĩ Giữ Lời Thề)",
                "behavior": "Di chuyển đĩnh đạc, xen kẽ kiếm-khiên có nhịp rõ ràng, dùng Aegis Guard để trừng phạt spam đánh thường.",
                "skills": [
                    {"clip": "p1_solaris_combo", "name": "Solaris Oathbreaker Combo", "windup_ms": 320, "active_ms": 720, "recovery_ms": 520, "cd_s": 7.0, "dmg_mult": 2.35, "shape": "2 Nhịp: Chém ngang 5.5m -> Bổ dọc 6.0m", "status": "Armor Sundering (-20% DEF, 6s)", "counterplay": "Né nhịp 1 ngang, né nhịp 2 vào phía tay kiếm -> mở 1.0s phản công"},
                    {"clip": "p1_aegis_fortress_slam", "name": "Aegis Fortress Slam", "windup_ms": 420, "active_ms": 240, "recovery_ms": 520, "cd_s": 9.5, "dmg_mult": 2.20, "shape": "Nón 5.5m + Sóng chấn địa 6.5m", "status": "Stun 1.0s + Knockback", "counterplay": "Không đỡ trực diện; lăn i-frame vượt qua tay khiên"},
                    {"clip": "p1_aegis_counter_thrust", "name": "Aegis Counter-Thrust (Phản đòn)", "windup_ms": 360, "active_ms": 200, "recovery_ms": 460, "cd_s": 6.0, "dmg_mult": 2.10, "shape": "Đâm thẳng xuyên giáp 6.5m × 1.8m", "status": "Heavy Bleed + Phá Block", "counterplay": "Ngừng spam đánh khi khiên giơ lên; né ngang nếu lỡ kích hoạt"},
                ],
            },
            {
                "phase": 2, "hp_range": "65% – 30%", "title": "Solar Heart Awakened (Thức Tỉnh Trái Tim Mặt Trời)",
                "behavior": "Kích hoạt chuyển pha ở 65% HP, mở khóa chiêu diện rộng & Solar Seals trên sàn; Party 3–5 người triệu hồi 2 Fallen Militia hỗ trợ.",
                "skills": [
                    {"clip": "p2_solar_heart_awakening", "name": "Solar Heart Awakening (Chuyển Phase 2)", "windup_ms": 840, "active_ms": 440, "recovery_ms": 470, "cd_s": 999.0, "dmg_mult": 2.50, "shape": "Sóng đấu trường 9.5m", "status": "Knockback + Boss bật Solar Aura", "counterplay": "Quỳ tụ lực 0.84s rất rõ -> chạy/Dash ra ngoài vòng 9.5m"},
                    {"clip": "p2_sovereign_sun_cyclone", "name": "Sovereign Sun-Cyclone", "windup_ms": 420, "active_ms": 880, "recovery_ms": 460, "cd_s": 13.0, "dmg_mult": 2.75, "shape": "Xoay 360° bán kính 5.5m (3 hit)", "status": "Burn + Bleed", "counterplay": "Rút ra ngoài 5.5m trong 0.88s xoay -> dồn sát thương vào nhịp dừng"},
                    {"clip": "p2_radiant_pillars", "name": "Radiant Pillar Consecration", "windup_ms": 480, "active_ms": 480, "recovery_ms": 420, "cd_s": 14.0, "dmg_mult": 2.30, "shape": "Cắm kiếm tạo 3–5 cột sáng Solar Seals (r=2.5m)", "status": "Burn + Tích Solar Charge nếu trúng", "counterplay": "Di chuyển khỏi vòng sáng trên mặt đất trong 1.2s trước khi cột nổ"},
                ],
            },
            {
                "phase": 3, "hp_range": "< 30%", "title": "Twilight of Valthera (Hoàng Hôn Valthera)",
                "behavior": "Hào quang 9 tia chuyển sắc đỏ-vàng, giảm 20% cooldown toàn bộ chiêu, bỏ Aegis Guard để dồn toàn lực liên hoàn & tung tuyệt chiêu.",
                "skills": [
                    {"clip": "p3_eclipse_breaker_combo", "name": "Eclipse Breaker 3-Hit Combo", "windup_ms": 280, "active_ms": 900, "recovery_ms": 570, "cd_s": 11.0, "dmg_mult": 2.95, "shape": "Chém trái -> Quét ngược -> Nhảy bổ 6.5m", "status": "Poise Crush + Burn", "counterplay": "Né đúng nhịp 3 lần (tốn STA chuẩn Soulslike) -> thưởng 1.2s phản công"},
                    {"clip": "p3_judgment_of_valthera", "name": "Judgment of Valthera (Tuyệt Chiêu Boss Cuối)", "windup_ms": 920, "active_ms": 400, "recovery_ms": 730, "cd_s": 20.0, "dmg_mult": 3.50, "shape": "Đường kiếm xé đất 11.5m × 3.5m + 3 khe sáng chữ thập", "status": "Heavy Burn + Poise Shatter", "counterplay": "Nạp đại kiếm giơ cao 0.92s: né vuông góc 2 nhịp tránh khe chữ thập -> cửa sổ phản công lớn 1.5s"},
                ],
            },
        ],
    },
}


def main() -> None:
    for mob_id, bespoke_map in BESPOKE_ANIMS.items():
        bb_path = BB_DIR / f"{mob_id}.bbmodel"
        doc = json.loads(bb_path.read_text(encoding="utf-8"))
        bone_map = collect_bones(doc.get("outliner", []))

        # Keep base movement & basic combat clips (idle, walk, run, stagger, hurt, death, attack)
        base_keep = {"idle", "walk", "run", "stagger", "hurt", "death", "attack"}
        kept_anims = [a for a in doc.get("animations", []) if a.get("name") in base_keep]

        # Append bespoke named boss skill/mechanic clips
        new_names: list[str] = []
        for cname, (loop_mode, kfs) in bespoke_map.items():
            kept_anims.append(build_bb_anim(mob_id, cname, loop_mode, kfs, bone_map))
            new_names.append(cname)

        doc["animations"] = kept_anims
        bb_path.write_text(json.dumps(doc, indent=2), encoding="utf-8")
        print(f"BOSS_UPGRADED {mob_id:30s} total_clips={len(kept_anims):2d} bespoke={new_names}")

    out_json = MANIFEST_DIR / "world_01_boss_mechanics_and_skills.json"
    out_json.write_text(json.dumps(BOSS_MECHANICS_SPEC, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"WROTE {out_json}")


if __name__ == "__main__":
    main()
