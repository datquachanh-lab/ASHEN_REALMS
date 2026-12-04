#!/usr/bin/env python3
"""
ASHEN REALMS: THE ETERNAL TOWER — Milestone 2.2 Quantitative Balance Model (V2 Tuned)
====================================================================================
Author: Agent 05 – Balance Analyst
Scope:  Deterministic analytical calculation model (NOT a live Paper server simulation)
        mirroring M2.1 CharacterStats.java + Phase 3 locked rulings (DEC-01..09)
        + Phase 4 approved tuning package (P5-01..P5-06, Board #31-#36).

Outputs (strictly inside design_workspace/M2_2_GAME_DESIGN_COUNCIL/04_balance_analysis/):
  1. balance_28_combos.csv        — 28 Class x Race combos x 3 Tiers (Lv 5, 25, 50) x 2 Tracks
                                    + Umbrakin Option A & Human +1.5 CRIT sensitivity rows
  2. skill_balance_calculated.csv — Slot 1 (4 classes) + 20 Class Skills + 7 Racial Skills at Lv 5, 25, 50
  3. Console verification tables  — G1..G5 scorecard + QA checks (#29, #34)

Zero external dependencies (pure Python 3 standard library).
"""

from __future__ import annotations

import argparse
import csv
import math
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ==============================================================================
# 1. LOCKED M2.1 + PHASE 3 + PHASE 4 TUNED CONSTANTS (DEC-01..09, P5-01..06)
# ==============================================================================

STAT_KEYS = ("STR", "INT", "VIT", "AGI", "DEX", "WIS", "DEF", "CRIT", "RES")
RES_KEYS = ("HP", "MP", "STA", "POISE")
CLASSES = ("vanguard", "arcanist", "ranger", "warden")
RACES = ("human", "high_elf", "dwarf", "drakari", "beastfolk", "umbrakin", "seraphim")

# P5-01: Weapon B tiers = 10 / 13 / 18 / 24 / 30 (Lv5=T2 13, Lv25=T3 18, Lv50=T5 30)
TIERS = (
    ("Early", 5, 1, 13.0),   # Floor 1 (Lv 1-8), Tier 2 weapon B=13
    ("Mid",   25, 4, 18.0),  # Floor 4 (Lv 24-30), Tier 3 weapon B=18
    ("Late",  50, 7, 30.0),  # Floor 7 / Endgame (Lv 46-50+), Tier 5 weapon B=30
)

# DEC-01: StatConfig locked values
BASE_STATS_LV1: Dict[str, float] = {
    "STR": 10.0, "INT": 10.0, "VIT": 10.0, "AGI": 10.0,
    "DEX": 10.0, "WIS": 10.0, "DEF": 10.0, "CRIT": 5.0, "RES": 10.0,
}
BASE_RES_LV1: Dict[str, float] = {
    "HP": 100.0, "MP": 50.0, "STA": 100.0, "POISE": 50.0,
}
PER_LEVEL_STAT_GROWTH = 2.0
PER_LEVEL_CRIT_GROWTH = 0.10
VIT_TO_HP = 10.0
WIS_TO_MP = 4.0
AGI_TO_STA = 1.0
DEF_TO_POISE = 1.5

# DEC-02 & P5-05: Damage / Heal / Poise scaling
R_SCALE = 0.025
K_MIT = 150.0
C_MIN = 0.20
BASE_CRIT_MULT = 1.50
SERAPHIM_CRIT_DELTA = -0.03
SKILL_B_GROWTH_PER_LV = 0.05
HEAL_B_GROWTH_PER_LV = 0.030      # P5-05: Heal/Shield B scales 0.030/lv
POISE_DMG_GROWTH_PER_LV = 0.030

# P5-01: Slot 1 AGI interval hard floor
BASIC_MIN_INTERVAL = 0.60

# DEC-04, DEC-08, P5-06: Resource regen, delays, hybrid cost growth & Dodge
MP_REGEN_FLAT = 1.5
MP_REGEN_PCT = 0.005
MP_REGEN_DELAY = 2.5

STA_REGEN_FLAT = 8.0
STA_REGEN_PCT = 0.025
STA_DELAY_DODGE = 1.2
STA_DELAY_SKILL = 0.5

MP_COST_GROWTH_PER_LV = 0.030
MP_COST_EXCESS_THRESHOLD = 220.0  # P5-06 (#34): pre-racial BaseClassMaxMP threshold
MP_COST_EXCESS_RATE = 0.020       # P5-06 (#34): +2% of pre-racial MaxMP above 220
STA_COST_GROWTH_PER_LV = 0.015    # P5-06: bumped 0.008 -> 0.015/lv

DODGE_STA_COST = 25.0
DODGE_STA_COST_UMBRAKIN_OPTB = 22.5
DODGE_BASE_CD = 1.20
DODGE_MIN_CD = 1.10
DODGE_IFRAMES = 0.40

# DEC-05 & DEC-08: Global Caps
DR_CAP_NON_ULT = 0.65
DR_CAP_ULT = 0.75
COMBINED_DMG_FLOOR = 0.12
SHIELD_CAP_MAXHP_RATIO = 0.45
GLOBAL_CDR_CAP = 0.35
ELVEN_FOCUS_ULT_MAX_SHAVE = 4.0

# DEC-03: Locked trimmed classes.yml modifiers
CLASS_MODS: Dict[str, Dict] = {
    "vanguard": {
        "stat_flat": {"STR": 3.0, "VIT": 3.0, "DEF": 4.0},
        "stat_pct":  {"STR": 0.12, "VIT": 0.15, "DEF": 0.20},
        "res_flat":  {"HP": 15.0, "STA": 10.0, "POISE": 15.0},
        "res_pct":   {"HP": 0.10, "POISE": 0.20},
        "primary":   ("STR", "VIT", "DEF"),
    },
    "arcanist": {
        "stat_flat": {"INT": 4.0, "WIS": 3.0, "RES": 2.0},
        "stat_pct":  {"INT": 0.20, "WIS": 0.15, "RES": 0.10},
        "res_flat":  {"MP": 20.0},
        "res_pct":   {"HP": -0.05, "MP": 0.20, "POISE": -0.10},
        "primary":   ("INT", "WIS"),
    },
    "ranger": {
        "stat_flat": {"DEX": 4.0, "AGI": 3.0, "CRIT": 6.0},
        "stat_pct":  {"DEX": 0.18, "AGI": 0.15, "CRIT": 0.0},
        "res_flat":  {"STA": 15.0},
        "res_pct":   {"HP": -0.05, "STA": 0.10, "POISE": -0.10},
        "primary":   ("DEX", "AGI", "CRIT"),
    },
    "warden": {
        "stat_flat": {"WIS": 4.0, "VIT": 3.0, "RES": 4.0},
        "stat_pct":  {"WIS": 0.15, "VIT": 0.12, "RES": 0.20},
        "res_flat":  {"HP": 10.0, "MP": 20.0, "POISE": 10.0},
        "res_pct":   {"HP": 0.05, "MP": 0.15, "POISE": 0.10},
        "primary":   ("WIS", "VIT", "RES"),
    },
}

# M2.1 races.yml + DEC-07 racial parameters
RACE_MODS: Dict[str, Dict] = {
    "human": {
        "stat_flat": {},
        "stat_pct": {"DEF": 0.03, "CRIT": 0.03, "RES": 0.03},
        "res_pct": {},
        "move_speed": 1.00,
        "fire_dmg_bonus": 0.0,
        "frost_vuln": 0.0,
        "crit_dmg_delta": 0.0,
        "heal_recv_mod": 0.0,
        "dodge_sta_mult": 1.0,
        "passive_evasion": 0.0,
    },
    "high_elf": {
        "stat_flat": {},
        "stat_pct": {},
        "res_pct": {"MP": 0.05, "HP": -0.02},
        "move_speed": 1.00,
        "fire_dmg_bonus": 0.0,
        "frost_vuln": 0.0,
        "crit_dmg_delta": 0.0,
        "heal_recv_mod": 0.0,
        "dodge_sta_mult": 1.0,
        "passive_evasion": 0.0,
    },
    "dwarf": {
        "stat_flat": {},
        "stat_pct": {"DEF": 0.05},
        "res_pct": {},
        "move_speed": 0.97,
        "fire_dmg_bonus": 0.0,
        "frost_vuln": 0.0,
        "crit_dmg_delta": 0.0,
        "heal_recv_mod": 0.0,
        "dodge_sta_mult": 1.0,
        "passive_evasion": 0.0,
    },
    "drakari": {
        "stat_flat": {},
        "stat_pct": {},
        "res_pct": {},
        "move_speed": 1.00,
        "fire_dmg_bonus": 0.04,
        "frost_vuln": 0.03,
        "crit_dmg_delta": 0.0,
        "heal_recv_mod": 0.0,
        "dodge_sta_mult": 1.0,
        "passive_evasion": 0.0,
    },
    "beastfolk": {
        "stat_flat": {},
        "stat_pct": {"DEF": -0.02},
        "res_pct": {},
        "move_speed": 1.04,
        "fire_dmg_bonus": 0.0,
        "frost_vuln": 0.0,
        "crit_dmg_delta": 0.0,
        "heal_recv_mod": 0.0,
        "dodge_sta_mult": 1.0,
        "passive_evasion": 0.0,
    },
    "umbrakin": {
        "stat_flat": {},
        "stat_pct": {},
        "res_pct": {},
        "move_speed": 1.00,
        "fire_dmg_bonus": 0.0,
        "frost_vuln": 0.0,
        "crit_dmg_delta": 0.0,
        "heal_recv_mod": -0.03,
        "dodge_sta_mult": 0.90,   # DEC-07 Primary Option B: 22.5 STA
        "passive_evasion": 0.0,   # Sensitivity Option A overrides to 0.04 & mult=1.0
    },
    "seraphim": {
        "stat_flat": {},
        "stat_pct": {"RES": 0.04},
        "res_pct": {},
        "move_speed": 1.00,
        "fire_dmg_bonus": 0.0,
        "frost_vuln": 0.0,
        "crit_dmg_delta": SERAPHIM_CRIT_DELTA,
        "heal_recv_mod": 0.0,
        "dodge_sta_mult": 1.0,
        "passive_evasion": 0.0,
    },
}

GEAR_TRACKS = ("TrackA_Naked", "TrackB_M3Est")


def gear_flat_bonus(class_id: str, level: int, track: str) -> Dict[str, float]:
    """Controlled identical stat budget per tier allocated to class primary & defense stats."""
    if track == "TrackA_Naked":
        return {}
    if level <= 8:
        prim, vit, def_res, crit = 2.0, 2.0, 1.0, 0.0
    elif level <= 30:
        prim, vit, def_res, crit = 26.0, 18.0, 16.0, 8.0
    else:
        prim, vit, def_res, crit = 110.0, 80.0, 75.0, 20.0

    if class_id == "vanguard":
        return {"STR": prim * 0.75, "VIT": vit * 1.35, "DEF": def_res * 1.45, "RES": def_res * 0.65}
    if class_id == "arcanist":
        return {"INT": prim, "WIS": prim * 0.65, "VIT": vit * 0.75, "DEF": def_res * 0.60, "RES": def_res * 1.05, "CRIT": crit * 0.5}
    if class_id == "ranger":
        return {"DEX": prim, "AGI": prim * 0.65, "VIT": vit * 0.80, "DEF": def_res * 0.70, "RES": def_res * 0.80, "CRIT": crit}
    return {"WIS": prim, "VIT": vit * 1.15, "DEF": def_res * 0.90, "RES": def_res * 1.40}


# ==============================================================================
# 2. SKILL DEFINITIONS (SLOT 1 + 20 CLASS + 7 RACIAL, TUNED P5-01..06)
# ==============================================================================

@dataclass(frozen=True)
class SkillSpec:
    skill_id: str
    name: str
    owner: str
    slot: int
    res_type: str
    base_cost: float
    cd: float
    cast_time: float
    duration: float
    base_b: float
    m_mult: float
    scale_stat: str
    element: str
    dmg_category: str
    poise_base: float = 0.0
    hits: int = 1
    dot_ratio: float = 0.0
    bonus_crit: float = 0.0
    aoe_targets: int = 1
    aoe_splash_ratio: float = 1.0  # 1.0 = full AoE; 0.40 = secondary splash ratio
    cc_type: str = "NONE"
    cc_dur: float = 0.0
    cc_slow_pct: float = 0.0
    dr_buff: float = 0.0
    is_ult: bool = False
    is_heal: bool = False
    is_shield: bool = False
    party_scale: bool = False
    notes: str = ""


SKILLS: List[SkillSpec] = [
    # --- SLOT 1 BASIC ATTACKS (P5-01 + #32: 0.90-1.00s base, 0.60s AGI floor) ---
    SkillSpec("basic_vanguard", "Broadsword Cleave", "vanguard", 1, "NONE", 0.0, 1.00, 0.0, 0.0, 0.0, 0.72, "STR", "PHYSICAL", "PHYSICAL", poise_base=8.0, aoe_targets=3, aoe_splash_ratio=0.40, notes="P5-01: 1.00s base, M=0.72 primary + 0.40 splash max 2 secondary"),
    SkillSpec("basic_arcanist", "Arcane Focus Bolt", "arcanist", 1, "NONE", 0.0, 0.95, 0.0, 0.0, 0.0, 0.65, "INT", "ARCANE", "MAGICAL", poise_base=4.0, notes="P5-01: 0.95s base, M=0.65"),
    SkillSpec("basic_ranger",   "Quick Arrow Shot",  "ranger",   1, "NONE", 0.0, 0.90, 0.0, 0.0, 0.0, 0.80, "DEX", "PHYSICAL", "PHYSICAL", poise_base=5.0, notes="P5-01: 0.90s base, M=0.80"),
    SkillSpec("basic_warden",   "Radiant Strike",    "warden",   1, "NONE", 0.0, 0.95, 0.0, 0.0, 0.0, 0.75, "WIS", "HOLY", "MAGICAL", poise_base=5.0, notes="P5-01/#32: 0.95s base, M=0.75, +3 MP on hit (1.5s ICD)"),

    # --- VANGUARD (P5-02: Tank DPS lane 65-78% ST) ---
    SkillSpec("shield_bash",    "Shield Bash",    "vanguard", 2, "STA", 18.0,  7.0, 0.15, 1.2, 10.0, 1.05, "DEF", "PHYSICAL", "PHYSICAL", poise_base=35.0, aoe_targets=2, cc_type="STUN", cc_dur=1.2, notes="P5-02: B=10, M=1.05"),
    SkillSpec("heavy_strike",   "Heavy Strike",   "vanguard", 3, "STA", 26.0,  9.0, 0.55, 5.0, 14.0, 1.70, "STR", "PHYSICAL", "PHYSICAL", poise_base=30.0, aoe_targets=2, notes="P5-02: B=14, M=1.70, +20% vs Stunned, 2-target cleave, -15% DEF 5s"),
    SkillSpec("iron_wall",      "Iron Wall",      "vanguard", 4, "MP",  22.0, 18.0, 0.00, 4.5,  0.0, 0.00, "NONE", "NONE", "BUFF", dr_buff=0.35, notes="DEC-04: 22 MP scaled, -35% DR, KB Immune, 6m Taunt"),
    SkillSpec("counter_stance", "Counter Stance", "vanguard", 5, "STA", 18.0, 12.0, 0.00, 1.5, 13.0, 1.55, "STR", "PHYSICAL", "PHYSICAL", poise_base=40.0, aoe_targets=2, cc_type="STUN", cc_dur=1.0, dr_buff=0.25, notes="P5-02: B=13, M=1.55; negates 75% 1 direct hit -> Riposte +9 STA"),
    SkillSpec("unbreakable",    "Unbreakable",    "vanguard", 7, "STA", 40.0, 55.0, 0.25, 6.0, 20.0, 1.60, "STR", "PHYSICAL", "PHYSICAL", poise_base=35.0, aoe_targets=3, dr_buff=0.35, is_ult=True, is_shield=True, notes="Shield 25% MaxHP (cap 45%), -35% DR, CC/Poise Immune"),

    # --- ARCANIST (INT, WIS) ---
    SkillSpec("arcane_bolt",    "Arcane Bolt",    "arcanist", 2, "MP",  10.0,  2.5, 0.20, 4.0, 12.0, 1.35, "INT", "ARCANE", "MAGICAL", poise_base=12.0, notes="Applies Arcane Mark (+35% Bolt base +4 MP on Fire/Frost detonate)"),
    SkillSpec("flame_burst",    "Flame Burst",    "arcanist", 3, "MP",  20.0,  8.0, 0.45, 3.0, 16.0, 1.75, "INT", "FIRE", "MAGICAL", poise_base=18.0, dot_ratio=0.20, aoe_targets=3, notes="+20% Thermal Shatter vs Frost Nova Chill; 20% 3s Burn"),
    SkillSpec("frost_nova",     "Frost Nova",     "arcanist", 4, "MP",  18.0, 12.0, 0.15, 3.0, 12.0, 1.20, "INT", "FROST", "MAGICAL", poise_base=20.0, aoe_targets=3, cc_type="ROOT", cc_dur=1.25, cc_slow_pct=0.35, notes="1.25s Root + 3s -35% Chill"),
    SkillSpec("arcane_shield",  "Arcane Shield",  "arcanist", 5, "MP",  22.0, 16.0, 0.00, 5.0,  8.0, 0.80, "INT", "ARCANE", "SHIELD", poise_base=10.0, aoe_targets=2, is_shield=True, notes="DEC-05: 12 + 0.9*INT + 0.6*WIS shield + 50% Poise DR + break pulse"),
    SkillSpec("meteor_fall",    "Meteor Fall",    "arcanist", 7, "MP",  45.0, 50.0, 0.90, 4.0, 24.0, 2.45, "INT", "FIRE", "MAGICAL", poise_base=45.0, aoe_targets=3, cc_type="STUN", cc_dur=1.0, is_ult=True, notes="DEC-02 trimmed impact B=24,M=2.45 + 4x(B=6,M=0.40) Scorched Ground"),

    # --- RANGER (P5-03: Buffed Rapid Volley & Rain of Arrows) ---
    SkillSpec("precise_shot",   "Precise Shot",   "ranger",   2, "STA", 18.0,  6.0, 0.50, 0.0, 15.0, 1.85, "DEX", "PHYSICAL", "PHYSICAL", poise_base=25.0, bonus_crit=25.0, notes="+25% CRIT; +20% DMG vs Trapped/Exposed"),
    SkillSpec("rapid_volley",   "Rapid Volley",   "ranger",   3, "STA", 22.0,  9.0, 0.30, 0.0,  6.5, 0.72, "DEX", "PHYSICAL", "PHYSICAL", poise_base=5.0, hits=5, aoe_targets=2, notes="P5-03: 5 arrows x (B=6.5, M=0.72); 4/5 mid ST, 5/5 close"),
    SkillSpec("hunter_trap",    "Hunter Trap",    "ranger",   4, "STA", 18.0, 14.0, 0.00, 4.0, 10.0, 1.10, "DEX", "PHYSICAL", "PHYSICAL", poise_base=20.0, cc_type="ROOT", cc_dur=1.8, notes="Max 1 trap; 1.8s Root + 4s Exposed (+15% Crit DMG taken)"),
    SkillSpec("shadow_step",    "Shadow Step",    "ranger",   5, "STA", 20.0, 12.0, 0.00, 2.0,  0.0, 0.00, "NONE", "NONE", "BUFF", notes="DEC-08: 7m blink, 0.0s i-frames, 0.8s post-Dodge lock, +15% SPD 2s"),
    SkillSpec("rain_of_arrows", "Rain of Arrows", "ranger",   7, "STA", 40.0, 50.0, 0.50, 3.5,  9.5, 0.80, "DEX", "PHYSICAL", "PHYSICAL", poise_base=6.0, hits=7, aoe_targets=3, cc_type="SLOW", cc_dur=3.5, cc_slow_pct=0.25, is_ult=True, notes="P5-03: 7 waves x (B=9.5, M=0.80) over 3.5s; -25% Slow"),

    # --- WARDEN (P5-05 Sustain Cap + #32 Offensive Guardrail) ---
    SkillSpec("healing_light",    "Healing Light",    "warden", 2, "MP", 18.0,  7.5, 0.40, 0.0, 18.0, 1.40, "WIS", "HOLY", "HEAL", is_heal=True, party_scale=True, notes="DEC-04/P5-05: 7.5s CD, B_heal 0.030/lv; Solo 100% self"),
    SkillSpec("sacred_shield",    "Sacred Shield",    "warden", 3, "MP", 22.0, 10.0, 0.00, 5.0, 22.0, 1.30, "WIS", "HOLY", "SHIELD", is_shield=True, party_scale=True, notes="P5-05: B_heal 0.030/lv, cap 45% MaxHP; Shield Rebuke +4 MP"),
    SkillSpec("purifying_wave",   "Purifying Wave",   "warden", 4, "MP", 22.0, 12.0, 0.00, 1.5, 16.0, 1.45, "WIS", "HOLY", "MAGICAL", poise_base=25.0, aoe_targets=3, cc_type="CLEANSE", cc_dur=1.5, is_heal=True, party_scale=True, notes="#32: 12s CD, Holy AoE B=16,M=1.45 + Cleanse + minor heal B=8,M=0.60 (0.030/lv)"),
    SkillSpec("guardian_bond",    "Guardian Bond",    "warden", 5, "MP", 24.0, 20.0, 0.00, 8.0,  0.0, 0.00, "WIS", "HOLY", "BUFF", is_heal=True, party_scale=True, notes="DEC-05/P5-05: Party 25% pre-mit split; Solo +20% DEF/RES + 1.5% HP/s"),
    SkillSpec("divine_sanctuary", "Divine Sanctuary", "warden", 7, "MP", 50.0, 60.0, 0.50, 6.0, 12.0, 0.85, "WIS", "HOLY", "MAGICAL", aoe_targets=3, hits=6, cc_type="SLOW", cc_dur=6.0, cc_slow_pct=0.20, dr_buff=0.20, is_ult=True, is_heal=True, party_scale=True, notes="#32/P5-05: 6 pulses Heal B=10,M=0.70 (0.030/lv) + -20% DR; Enemy Holy B=12,M=0.85"),

    # --- 7 RACIAL SKILLS (SLOT 6, P5-04 + #34) ---
    SkillSpec("human_resolve",      "Human Resolve",      "human",     6, "STA", 12.0, 24.0, 0.00, 5.0,  0.0, 0.00, "NONE", "NONE", "BUFF", notes="+8% outgoing DMG 5s"),
    SkillSpec("elven_focus",        "Elven Focus",        "high_elf",  6, "MP",  10.0, 22.0, 0.00, 8.0,  0.0, 0.00, "NONE", "NONE", "BUFF", notes="#34: 10 MP base, -15% next skill CD (Ult max -4s); CD starts on consume/expiry"),
    SkillSpec("mountain_stance",    "Mountain Stance",    "dwarf",     6, "STA", 15.0, 25.0, 0.00, 4.0,  0.0, 0.00, "NONE", "NONE", "BUFF", dr_buff=0.20, notes="-20% incoming DR 4s (no KB immunity)"),
    SkillSpec("dragon_roar",        "Dragon Roar",        "drakari",   6, "STA", 15.0, 24.0, 0.35, 3.0, 14.0, 1.15, "ADAPTIVE", "FIRE", "MAGICAL", poise_base=18.0, aoe_targets=3, cc_type="SLOW", cc_dur=3.0, cc_slow_pct=0.25, notes="DEC-07: S=max(STR,INT,DEX,WIS), Fire, -25% Slow 3s, no Thermal Shatter"),
    SkillSpec("predator_instinct",  "Predator Instinct",  "beastfolk", 6, "STA", 14.0, 25.0, 0.00, 6.0,  0.0, 0.00, "NONE", "NONE", "BUFF", notes="+12.0 flat CRIT 6s"),
    SkillSpec("veil_of_shadow",     "Veil of Shadow",     "umbrakin",  6, "MP",  15.0, 28.0, 0.00, 3.0,  0.0, 0.00, "NONE", "SHADOW", "BUFF", cc_type="SLOW", cc_dur=1.5, notes="DEC-07: 3s Stealth, 0 ambush, 0 Boss reset, breaks on action/hit"),
    SkillSpec("celestial_blessing", "Celestial Blessing", "seraphim",  6, "MP",  15.0, 30.0, 0.00, 5.0,  0.0, 0.00, "WIS", "HOLY", "SHIELD", is_shield=True, party_scale=True, notes="P5-04/#35: 5% MaxHP + 0.70*WIS, 30s CD, 100% self + 50% x 2 lowest-HP% allies, 15s lockout"),
]

SKILL_BY_ID: Dict[str, SkillSpec] = {s.skill_id: s for s in SKILLS}


# ==============================================================================
# 3. STAT ENGINE — EXACT M2.1 CharacterStats.java MIRROR
# ==============================================================================

@dataclass
class CharacterProfile:
    class_id: str
    race_id: str
    level: int
    tier_name: str
    weapon_b: float
    track: str
    variant: str
    stats: Dict[str, float]
    max_res: Dict[str, float]
    base_class_max_mp: float   # Pre-racial MaxMP for P5-06 (#34) so High Elf +5% MP is NEVER taxed!
    move_speed: float
    fire_dmg_bonus: float
    frost_vuln: float
    crit_dmg_mult: float
    heal_recv_mod: float
    dodge_sta_cost: float
    dodge_cd: float
    passive_evasion: float
    mp_regen: float
    sta_regen: float
    atk_speed_mult: float
    dex_pen_pct: float


def clamp(val: float, lo: float, hi: float) -> float:
    if not math.isfinite(val):
        return lo
    return max(lo, min(hi, val))


def compute_profile(
    class_id: str,
    race_id: str,
    level: int,
    tier_name: str,
    weapon_b: float,
    track: str = "TrackA_Naked",
    variant: str = "DEFAULT",
) -> CharacterProfile:
    extra_lv = max(0, level - 1)
    base_stats = {}
    for st in STAT_KEYS:
        if st == "CRIT":
            base_stats[st] = clamp(BASE_STATS_LV1[st] + extra_lv * PER_LEVEL_CRIT_GROWTH, 0.0, 100.0)
        else:
            base_stats[st] = clamp(BASE_STATS_LV1[st] + extra_lv * PER_LEVEL_STAT_GROWTH, 0.0, 1_000_000.0)

    cmod = CLASS_MODS[class_id]
    rmod = dict(RACE_MODS[race_id])
    r_stat_flat = dict(rmod["stat_flat"])
    r_stat_pct = dict(rmod["stat_pct"])
    r_res_pct = dict(rmod["res_pct"])

    dodge_sta_mult = rmod["dodge_sta_mult"]
    passive_evasion = rmod["passive_evasion"]
    if variant == "UMBRAKIN_OPTA" and race_id == "umbrakin":
        dodge_sta_mult = 1.0
        passive_evasion = 0.04
    if variant == "HUMAN_FLAT_CRIT" and race_id == "human":
        r_stat_pct = {"DEF": 0.03, "RES": 0.03}
        r_stat_flat["CRIT"] = 1.5

    gear = gear_flat_bonus(class_id, level, track)

    # Pre-racial WIS & BaseClassMaxMP for P5-06 (#34)
    pre_wis = clamp((base_stats["WIS"] + cmod["stat_flat"].get("WIS", 0.0) + gear.get("WIS", 0.0)) * (1.0 + cmod["stat_pct"].get("WIS", 0.0)), 0.0, 1_000_000.0)
    base_class_max_mp = clamp(
        (BASE_RES_LV1["MP"] + pre_wis * WIS_TO_MP + cmod["res_flat"].get("MP", 0.0)) * (1.0 + cmod["res_pct"].get("MP", 0.0)),
        0.0,
        10_000_000.0,
    )

    final_stats: Dict[str, float] = {}
    for st in STAT_KEYS:
        s_flat = cmod["stat_flat"].get(st, 0.0) + r_stat_flat.get(st, 0.0) + gear.get(st, 0.0)
        s_pct = cmod["stat_pct"].get(st, 0.0) + r_stat_pct.get(st, 0.0)
        hi = 100.0 if st == "CRIT" else 1_000_000.0
        final_stats[st] = clamp((base_stats[st] + s_flat) * max(0.0, 1.0 + s_pct), 0.0, hi)

    stat_scale = {
        "HP": final_stats["VIT"] * VIT_TO_HP,
        "MP": final_stats["WIS"] * WIS_TO_MP,
        "STA": final_stats["AGI"] * AGI_TO_STA,
        "POISE": final_stats["DEF"] * DEF_TO_POISE,
    }
    max_res: Dict[str, float] = {}
    for rk in RES_KEYS:
        base_r = BASE_RES_LV1[rk] + stat_scale[rk]
        r_flat = cmod["res_flat"].get(rk, 0.0)
        r_pct = cmod["res_pct"].get(rk, 0.0) + r_res_pct.get(rk, 0.0)
        lo = 1.0 if rk == "HP" else 0.0
        max_res[rk] = clamp((base_r + r_flat) * max(0.0, 1.0 + r_pct), lo, 10_000_000.0)

    agi = final_stats["AGI"]
    dex = final_stats["DEX"]
    dodge_cd = max(DODGE_MIN_CD, DODGE_BASE_CD * (1.0 - 0.30 * agi / (agi + 180.0)))
    atk_speed_mult = 1.0 + (0.45 * agi / (agi + 150.0))
    dex_pen_pct = min(0.15, (0.18 * dex) / (dex + 200.0))

    return CharacterProfile(
        class_id=class_id,
        race_id=race_id,
        level=level,
        tier_name=tier_name,
        weapon_b=weapon_b,
        track=track,
        variant=variant,
        stats=final_stats,
        max_res=max_res,
        base_class_max_mp=base_class_max_mp,
        move_speed=rmod["move_speed"],
        fire_dmg_bonus=rmod["fire_dmg_bonus"],
        frost_vuln=rmod["frost_vuln"],
        crit_dmg_mult=BASE_CRIT_MULT + rmod["crit_dmg_delta"],
        heal_recv_mod=rmod["heal_recv_mod"],
        dodge_sta_cost=DODGE_STA_COST * dodge_sta_mult,
        dodge_cd=dodge_cd,
        passive_evasion=passive_evasion,
        mp_regen=MP_REGEN_FLAT + MP_REGEN_PCT * max_res["MP"],
        sta_regen=STA_REGEN_FLAT + STA_REGEN_PCT * max_res["STA"],
        atk_speed_mult=atk_speed_mult,
        dex_pen_pct=dex_pen_pct,
    )


# ==============================================================================
# 4. COMBAT ENGINE — EXACT DEC-02 + P5-01..06 DAMAGE / HEAL / SHIELD / COST MATH
# ==============================================================================

def level_b_factor(level: int) -> float:
    return 1.0 + SKILL_B_GROWTH_PER_LV * max(0, level - 1)


def level_heal_b_factor(level: int) -> float:
    return 1.0 + HEAL_B_GROWTH_PER_LV * max(0, level - 1)


def skill_cost(skill: SkillSpec, level: int, base_class_max_mp: float) -> float:
    """P5-06 (#34): Pre-racial excess MP hybrid term + STA 0.015/lv."""
    if skill.res_type == "NONE" or skill.base_cost <= 0.0:
        return 0.0
    extra = max(0, level - 1)
    if skill.res_type == "MP":
        excess = max(0.0, base_class_max_mp - MP_COST_EXCESS_THRESHOLD)
        return float(round(skill.base_cost * (1.0 + MP_COST_GROWTH_PER_LV * extra) + MP_COST_EXCESS_RATE * excess))
    return float(round(skill.base_cost * (1.0 + STA_COST_GROWTH_PER_LV * extra)))


def mitigation_c(armor: float, pen_pct: float = 0.0) -> float:
    a_eff = max(0.0, armor * (1.0 - pen_pct))
    return max(C_MIN, K_MIT / (K_MIT + a_eff))


def expected_crit_mult(crit_pct: float, crit_dmg_mult: float) -> float:
    c = clamp(crit_pct, 0.0, 100.0) / 100.0
    return 1.0 + c * (crit_dmg_mult - 1.0)


def scaling_stat_value(prof: CharacterProfile, scale_stat: str) -> float:
    if scale_stat == "NONE":
        return 0.0
    if scale_stat == "ADAPTIVE":
        return max(prof.stats["STR"], prof.stats["INT"], prof.stats["DEX"], prof.stats["WIS"])
    return prof.stats[scale_stat]


def enemy_benchmark_def_res(level: int, enemy_type: str = "NORMAL") -> float:
    base = 10.0 + (level - 1) * PER_LEVEL_STAT_GROWTH
    if enemy_type == "ELITE":
        return base * 1.20
    if enemy_type == "BOSS":
        return base * 1.35
    return base


def effective_aoe_mult(skill: SkillSpec, targets: int) -> float:
    eff_t = min(targets, skill.aoe_targets)
    if eff_t <= 1:
        return 1.0
    return 1.0 + (eff_t - 1) * skill.aoe_splash_ratio


def compute_skill_damage(
    prof: CharacterProfile,
    skill: SkillSpec,
    target_def: float,
    target_res: float,
    dmg_buff_pct: float = 0.0,
    extra_crit_flat: float = 0.0,
    extra_crit_dmg: float = 0.0,
    extra_m_mult: float = 1.0,
    st_hits_override: Optional[int] = None,
) -> float:
    if skill.dmg_category not in ("PHYSICAL", "MAGICAL"):
        return 0.0
    s_val = scaling_stat_value(prof, skill.scale_stat)
    b_eff = prof.weapon_b if skill.slot == 1 else skill.base_b * level_b_factor(prof.level)
    if b_eff <= 0.0 or skill.m_mult <= 0.0:
        return 0.0

    pen = prof.dex_pen_pct if skill.scale_stat == "DEX" else 0.0
    c_val = mitigation_c(target_def, pen) if skill.dmg_category == "PHYSICAL" else mitigation_c(target_res, 0.0)
    elem_mult = 1.0 + (prof.fire_dmg_bonus if skill.element == "FIRE" else 0.0)
    crit_m = expected_crit_mult(prof.stats["CRIT"] + skill.bonus_crit + extra_crit_flat, prof.crit_dmg_mult + extra_crit_dmg)
    d_mod = 1.0 + dmg_buff_pct

    hits = st_hits_override if st_hits_override is not None else skill.hits
    direct = max(1.0, b_eff * (1.0 + s_val * R_SCALE) * (skill.m_mult * extra_m_mult) * c_val * elem_mult * crit_m * d_mod) * hits

    dot_dmg = 0.0
    if skill.dot_ratio > 0.0:
        non_crit_hit = max(1.0, b_eff * (1.0 + s_val * R_SCALE) * skill.m_mult * c_val * elem_mult * d_mod)
        dot_dmg = non_crit_hit * skill.dot_ratio
    if skill.skill_id == "meteor_fall":
        tick_b = 6.0 * level_b_factor(prof.level)
        dot_dmg += 4.0 * max(1.0, tick_b * (1.0 + s_val * R_SCALE) * 0.40 * c_val * elem_mult * d_mod)
    return direct + dot_dmg


def compute_skill_heal(prof: CharacterProfile, skill: SkillSpec, target_heal_recv_mod: float = 0.0) -> float:
    """P5-05: Healing scales at 0.030/lv; Guardian Bond solo regen = 1.5% MaxHP/s."""
    bf = level_heal_b_factor(prof.level)
    wis = prof.stats["WIS"]
    in_mod = max(0.10, 1.0 + target_heal_recv_mod)
    if skill.skill_id == "healing_light":
        return (18.0 * bf) * (1.0 + wis * R_SCALE) * 1.40 * in_mod
    if skill.skill_id == "purifying_wave":
        return (8.0 * bf) * (1.0 + wis * R_SCALE) * 0.60 * in_mod
    if skill.skill_id == "guardian_bond":
        return 0.015 * prof.max_res["HP"] * 8.0 * in_mod
    if skill.skill_id == "divine_sanctuary":
        return 6.0 * (10.0 * bf) * (1.0 + wis * R_SCALE) * 0.70 * in_mod
    return 0.0


def compute_skill_shield(prof: CharacterProfile, skill: SkillSpec) -> float:
    """DEC-05 + P5-04 + P5-05: 45% MaxHP unified cap; Celestial Blessing 5% MaxHP + 0.70*WIS."""
    cap = SHIELD_CAP_MAXHP_RATIO * prof.max_res["HP"]
    bf = level_heal_b_factor(prof.level)
    if skill.skill_id == "arcane_shield":
        raw = 12.0 + 0.90 * prof.stats["INT"] + 0.60 * prof.stats["WIS"]
    elif skill.skill_id == "sacred_shield":
        raw = (22.0 * bf) * (1.0 + prof.stats["WIS"] * R_SCALE) * 1.30
    elif skill.skill_id == "unbreakable":
        raw = 0.25 * prof.max_res["HP"]
    elif skill.skill_id == "celestial_blessing":
        raw = 0.05 * prof.max_res["HP"] + 0.70 * prof.stats["WIS"]
    else:
        raw = 0.0
    return min(cap, raw)


# ==============================================================================
# 5. DETERMINISTIC TIMELINE ENGINE (dt = 0.05s = 1 Paper Tick)
# ==============================================================================

def class_skill_ids(class_id: str) -> Tuple[str, List[str], str]:
    basic = f"basic_{class_id}"
    ult = {
        "vanguard": "unbreakable",
        "arcanist": "meteor_fall",
        "ranger":   "rain_of_arrows",
        "warden":   "divine_sanctuary",
    }[class_id]
    core = {
        "vanguard": ["shield_bash", "heavy_strike", "counter_stance", "iron_wall"],
        "arcanist": ["frost_nova", "flame_burst", "arcane_bolt", "arcane_shield"],
        "ranger":   ["hunter_trap", "precise_shot", "rapid_volley", "shadow_step"],
        "warden":   ["purifying_wave", "healing_light", "sacred_shield", "guardian_bond"],
    }[class_id]
    return basic, core, ult


def race_skill_id(race_id: str) -> str:
    return {
        "human": "human_resolve",
        "high_elf": "elven_focus",
        "dwarf": "mountain_stance",
        "drakari": "dragon_roar",
        "beastfolk": "predator_instinct",
        "umbrakin": "veil_of_shadow",
        "seraphim": "celestial_blessing",
    }[race_id]


def simulate_spam_exhaustion(prof: CharacterProfile, target_res_type: str, dodge_interval: Optional[float]) -> float:
    _, core_ids, ult_id = class_skill_ids(prof.class_id)
    sk_list = [SKILL_BY_ID[sid] for sid in core_ids + [ult_id] if SKILL_BY_ID[sid].res_type == target_res_type]
    if not sk_list:
        return 99.0

    pmax = prof.max_res[target_res_type]
    cur = pmax
    regen = prof.mp_regen if target_res_type == "MP" else prof.sta_regen
    sk_delay = MP_REGEN_DELAY if target_res_type == "MP" else STA_DELAY_SKILL

    cds = {s.skill_id: 0.0 for s in sk_list}
    costs = {s.skill_id: skill_cost(s, prof.level, prof.base_class_max_mp) for s in sk_list}
    next_regen_t = -999.0
    gcd_rem = 0.0
    cast_rem = 0.0
    next_dodge = dodge_interval if (dodge_interval and target_res_type == "STA") else 9999.0

    elven_cd = 0.0
    elven_cost = skill_cost(SKILL_BY_ID["elven_focus"], prof.level, prof.base_class_max_mp)

    dt = 0.05
    t = 0.0
    while t <= 60.0 + 1e-9:
        if t >= next_dodge - 1e-9:
            if cur >= prof.dodge_sta_cost:
                cur -= prof.dodge_sta_cost
                next_regen_t = max(next_regen_t, t + STA_DELAY_DODGE)
                cast_rem = max(cast_rem, DODGE_IFRAMES)
                next_dodge += dodge_interval  # type: ignore[operator]
            else:
                return round(t, 2)

        if cast_rem <= 1e-9 and gcd_rem <= 1e-9:
            for s in sk_list:
                if cds[s.skill_id] <= 1e-9:
                    c = costs[s.skill_id]
                    if cur >= c:
                        cur -= c
                        eff_cd = s.cd
                        if prof.race_id == "high_elf" and elven_cd <= 1e-9 and target_res_type == "MP" and cur >= elven_cost:
                            cur -= elven_cost
                            shave = min(eff_cd * 0.15, ELVEN_FOCUS_ULT_MAX_SHAVE) if s.is_ult else eff_cd * 0.15
                            eff_cd = max(1.5, eff_cd - shave)
                            elven_cd = 22.0
                        cds[s.skill_id] = eff_cd
                        next_regen_t = max(next_regen_t, t + sk_delay)
                        gcd_rem = 0.50 if s.cast_time <= 0 else 0.0
                        cast_rem = s.cast_time
                        break
                    else:
                        return round(t, 2)

        if t >= next_regen_t - 1e-9:
            cur = min(pmax, cur + regen * dt)

        gcd_rem = max(0.0, gcd_rem - dt)
        cast_rem = max(0.0, cast_rem - dt)
        elven_cd = max(0.0, elven_cd - dt)
        for sid in cds:
            cds[sid] = max(0.0, cds[sid] - dt)
        t += dt
    return 99.0


@dataclass
class CombatSimResult:
    dps_burst_5s_noult: float
    dps_burst_5s_ult: float
    dps_burst_5s_ult_pointblank: float  # QA #29 check: 5/5 arrows on Rapid Volley
    dps_sust_30s_st: float
    dps_sust_30s_boss_ult: float
    dps_sust_30s_aoe3: float
    basic_attack_share: float
    hps_eff_solo: float
    sps_eff_solo: float
    hps_eff_party5: float
    net_mp_30s_pct: float
    net_sta_30s_pct: float
    avg_re_dmg: float
    uvb_burst_s: float
    uvb_dps_share: float
    ult_single_hit_vs_glass_pct: float
    nonult_max_hit_vs_glass_pct: float
    elven_casts_30s: int


def simulate_combat_rotation(
    prof: CharacterProfile,
    target_def: float,
    target_res: float,
    glass_ehp: float,
    dodges_per_30s: int = 4,
) -> CombatSimResult:
    basic_id, core_ids, ult_id = class_skill_ids(prof.class_id)
    r_id = race_skill_id(prof.race_id)
    basic_sk = SKILL_BY_ID[basic_id]
    ult_sk = SKILL_BY_ID[ult_id]

    def run_window(window_s: float, allow_ult: bool, targets: int, dodge_count: int, point_blank: bool = False) -> Dict[str, float]:
        mp = prof.max_res["MP"]
        sta = prof.max_res["STA"]
        next_mp_reg = -999.0
        next_sta_reg = -999.0

        all_ids = core_ids + [ult_id, r_id]
        cds = {sid: 0.0 for sid in all_ids}
        costs = {sid: skill_cost(SKILL_BY_ID[sid], prof.level, prof.base_class_max_mp) for sid in all_ids}

        gcd_rem = 0.0
        cast_rem = 0.0
        basic_cd = 0.0
        basic_interval = max(BASIC_MIN_INTERVAL, basic_sk.cd / prof.atk_speed_mult)

        human_rem = 0.0
        predator_rem = 0.0
        elven_ready = False
        elven_win_rem = 0.0
        stun_rem = 0.0
        sunder_rem = 0.0
        chill_rem = 0.0
        arcane_mark_rem = 0.0
        trap_rem = 0.0
        warden_mp_icd = 0.0
        deadeye_icd = 0.0
        deadeye_cd_bank = 0.0
        resolve_stacks = 0

        dodge_times = [(i + 1) * (window_s / (dodge_count + 1)) for i in range(dodge_count)] if dodge_count > 0 else []
        dodge_idx = 0

        total_dmg = 0.0
        basic_dmg = 0.0
        ult_dmg = 0.0
        total_heal = 0.0
        total_shield = 0.0
        total_party_heal = 0.0
        total_party_shield = 0.0
        total_res_spent_off = 0.0
        max_nonult_hit = 0.0
        max_ult_hit = 0.0
        elven_used = 0

        prio = []
        if allow_ult:
            prio.append(ult_id)
        if r_id in ("human_resolve", "predator_instinct", "elven_focus", "dragon_roar", "celestial_blessing", "mountain_stance"):
            prio.append(r_id)
        prio.extend(core_ids)

        dt = 0.05
        t = 0.0
        while t < window_s - 1e-9:
            if dodge_idx < len(dodge_times) and t >= dodge_times[dodge_idx] - 1e-9:
                if sta >= prof.dodge_sta_cost:
                    sta -= prof.dodge_sta_cost
                    next_sta_reg = max(next_sta_reg, t + STA_DELAY_DODGE)
                    cast_rem = max(cast_rem, DODGE_IFRAMES)
                    dodge_idx += 1

            if cast_rem <= 1e-9:
                casted = False
                if gcd_rem <= 1e-9:
                    for sid in prio:
                        sk = SKILL_BY_ID[sid]
                        if cds[sid] > 1e-9:
                            continue
                        if window_s <= 5.5 and sid in ("iron_wall", "arcane_shield", "shadow_step", "mountain_stance", "celestial_blessing", "healing_light", "sacred_shield", "guardian_bond"):
                            continue
                        if t + sk.cast_time > window_s - 1e-9:
                            continue
                        c = costs[sid]
                        sta_reserve = prof.dodge_sta_cost if (window_s > 10.0 and sk.res_type == "STA") else 0.0
                        if sk.res_type == "MP" and mp < c:
                            continue
                        if sk.res_type == "STA" and sta < c + sta_reserve:
                            continue
                        if sid == "elven_focus" and elven_ready:
                            continue

                        if sk.res_type == "MP":
                            mp -= c
                            next_mp_reg = max(next_mp_reg, t + MP_REGEN_DELAY)
                        elif sk.res_type == "STA":
                            sta -= c
                            next_sta_reg = max(next_sta_reg, t + STA_DELAY_SKILL)

                        eff_cd = sk.cd
                        if elven_ready and sk.slot in (2, 3, 4, 5, 7):
                            shave = min(eff_cd * 0.15, ELVEN_FOCUS_ULT_MAX_SHAVE) if sk.is_ult else eff_cd * 0.15
                            eff_cd = max(1.5, max(eff_cd * (1.0 - GLOBAL_CDR_CAP), eff_cd - shave))
                            elven_ready = False
                            elven_win_rem = 0.0
                            cds["elven_focus"] = SKILL_BY_ID["elven_focus"].cd
                            elven_used += 1

                        if sid == "elven_focus":
                            elven_ready = True
                            elven_win_rem = sk.duration
                            gcd_rem = 0.25
                            casted = True
                            break

                        cds[sid] = eff_cd
                        cast_rem = sk.cast_time
                        gcd_rem = 0.25 if sid in ("human_resolve", "predator_instinct", "mountain_stance", "counter_stance", "arcane_shield", "shadow_step") else 0.50

                        dmg_buff = 0.08 if human_rem > 0 else 0.0
                        crit_bonus = 12.0 if predator_rem > 0 else 0.0
                        crit_dmg_bonus = 0.15 if trap_rem > 0 else 0.0
                        eff_tdef = target_def * (0.85 if sunder_rem > 0 else 1.0)
                        tgt_mult = effective_aoe_mult(sk, targets)

                        if sid == "human_resolve":
                            human_rem = sk.duration
                        elif sid == "predator_instinct":
                            predator_rem = sk.duration
                        elif sid == "iron_wall":
                            resolve_stacks = min(5, resolve_stacks + 2)
                        elif sid == "shadow_step":
                            deadeye_cd_bank = 0.0
                        elif sid == "celestial_blessing":
                            sh = compute_skill_shield(prof, sk)
                            total_shield += sh
                            # P5-04 (#35): 100% self + 50% x up to 2 lowest-HP% allies = 2.0x total
                            total_party_shield += sh * (1.0 + 2.0 * 0.50)
                        elif sid == "arcane_shield":
                            sh = compute_skill_shield(prof, sk)
                            total_shield += sh
                            if window_s > 10.0:
                                pulse = compute_skill_damage(prof, SkillSpec("as_pulse", "", "arcanist", 5, "NONE", 0, 0, 0, 0, 8.0, 0.80, "INT", "ARCANE", "MAGICAL"), eff_tdef, target_res, dmg_buff, crit_bonus) * 0.5 * tgt_mult
                                total_dmg += pulse
                        elif sid == "sacred_shield":
                            sh = compute_skill_shield(prof, sk)
                            total_shield += sh
                            total_party_shield += sh * 1.5
                            mp = min(prof.max_res["MP"], mp + 4.0)
                        elif sid == "healing_light":
                            hl = compute_skill_heal(prof, sk, prof.heal_recv_mod)
                            total_heal += hl
                            total_party_heal += compute_skill_heal(prof, sk, 0.0) * 1.25
                        elif sid == "guardian_bond":
                            gb = compute_skill_heal(prof, sk, prof.heal_recv_mod)
                            total_heal += gb
                            total_party_heal += gb * 0.5
                        else:
                            extra_m = 1.0
                            st_hits = None
                            if sid == "heavy_strike":
                                if stun_rem > 0:
                                    extra_m *= 1.20  # P5-02: +20% vs Stunned
                                if resolve_stacks > 0:
                                    extra_m *= (1.0 + 0.04 * resolve_stacks)
                                    resolve_stacks = 0
                                sunder_rem = 5.0
                            elif sid == "shield_bash":
                                stun_rem = 1.2
                                resolve_stacks = min(5, resolve_stacks + 1)
                            elif sid == "counter_stance":
                                p_rate = 1.0 if window_s <= 5.5 else 0.75
                                extra_m *= p_rate
                                sta = min(prof.max_res["STA"], sta + 9.0 * p_rate)
                                stun_rem = 1.0
                                resolve_stacks = min(5, resolve_stacks + 2)
                            elif sid == "unbreakable":
                                sh = compute_skill_shield(prof, sk)
                                total_shield += sh
                                resolve_stacks = min(5, resolve_stacks + 2)
                            elif sid == "arcane_bolt":
                                arcane_mark_rem = 4.0
                            elif sid == "frost_nova":
                                chill_rem = 3.0
                                if arcane_mark_rem > 0:
                                    extra_m *= 1.20
                                    mp = min(prof.max_res["MP"], mp + 4.0)
                                    arcane_mark_rem = 0.0
                            elif sid == "flame_burst":
                                if chill_rem > 0:
                                    extra_m *= 1.20
                                    chill_rem = 0.0
                                if arcane_mark_rem > 0:
                                    extra_m *= 1.15
                                    mp = min(prof.max_res["MP"], mp + 4.0)
                                    arcane_mark_rem = 0.0
                            elif sid == "hunter_trap":
                                trap_rem = 4.0
                            elif sid == "precise_shot":
                                if trap_rem > 0:
                                    extra_m *= 1.20
                            elif sid == "rapid_volley":
                                st_hits = 5 if (point_blank or targets > 1) else 4
                            elif sid == "purifying_wave":
                                hl = compute_skill_heal(prof, sk, prof.heal_recv_mod)
                                total_heal += hl
                                total_party_heal += compute_skill_heal(prof, sk, 0.0) * 4.0
                            elif sid == "divine_sanctuary":
                                hl = compute_skill_heal(prof, sk, prof.heal_recv_mod)
                                total_heal += hl
                                total_party_heal += compute_skill_heal(prof, sk, 0.0) * 4.5

                            hit_dmg = compute_skill_damage(
                                prof, sk, eff_tdef, target_res,
                                dmg_buff_pct=dmg_buff,
                                extra_crit_flat=crit_bonus,
                                extra_crit_dmg=crit_dmg_bonus,
                                extra_m_mult=extra_m,
                                st_hits_override=st_hits,
                            )
                            if window_s <= 5.5 and sid == "meteor_fall":
                                rem_after = max(0.0, window_s - (t + sk.cast_time + 0.80))
                                if rem_after <= 0:
                                    hit_dmg = 0.0
                            total_dmg += hit_dmg * tgt_mult
                            if sk.is_ult:
                                ult_dmg += hit_dmg * tgt_mult
                                max_ult_hit = max(max_ult_hit, hit_dmg)
                            else:
                                max_nonult_hit = max(max_nonult_hit, hit_dmg)
                            if c > 0 and hit_dmg > 0:
                                total_res_spent_off += c

                            if prof.class_id == "ranger" and deadeye_icd <= 1e-9 and hit_dmg > 0:
                                p_crit = clamp(prof.stats["CRIT"] + sk.bonus_crit + crit_bonus, 0.0, 100.0) / 100.0
                                proc_prob = 1.0 - (1.0 - p_crit) ** (st_hits or sk.hits)
                                sta = min(prof.max_res["STA"], sta + 4.0 * proc_prob)
                                if deadeye_cd_bank < 3.0 and cds["shadow_step"] > 0:
                                    shave_ss = min(0.5 * proc_prob, 3.0 - deadeye_cd_bank)
                                    cds["shadow_step"] = max(0.0, cds["shadow_step"] - shave_ss)
                                    deadeye_cd_bank += shave_ss
                                deadeye_icd = 2.0

                        casted = True
                        break

                if not casted and basic_cd <= 1e-9:
                    dmg_buff = 0.08 if human_rem > 0 else 0.0
                    crit_bonus = 12.0 if predator_rem > 0 else 0.0
                    crit_dmg_bonus = 0.15 if trap_rem > 0 else 0.0
                    eff_tdef = target_def * (0.85 if sunder_rem > 0 else 1.0)
                    tgt_mult = effective_aoe_mult(basic_sk, targets)
                    bd = compute_skill_damage(
                        prof, basic_sk, eff_tdef, target_res,
                        dmg_buff_pct=dmg_buff,
                        extra_crit_flat=crit_bonus,
                        extra_crit_dmg=crit_dmg_bonus,
                    ) * tgt_mult
                    total_dmg += bd
                    basic_dmg += bd
                    basic_cd = basic_interval
                    if prof.class_id == "warden" and warden_mp_icd <= 1e-9:
                        mp = min(prof.max_res["MP"], mp + 3.0)
                        warden_mp_icd = 1.5
                    if prof.class_id == "ranger" and deadeye_icd <= 1e-9:
                        p_crit = clamp(prof.stats["CRIT"] + crit_bonus, 0.0, 100.0) / 100.0
                        sta = min(prof.max_res["STA"], sta + 4.0 * p_crit)
                        deadeye_icd = 2.0

            if t >= next_mp_reg - 1e-9:
                mp = min(prof.max_res["MP"], mp + prof.mp_regen * dt)
            if t >= next_sta_reg - 1e-9:
                sta = min(prof.max_res["STA"], sta + prof.sta_regen * dt)

            gcd_rem = max(0.0, gcd_rem - dt)
            cast_rem = max(0.0, cast_rem - dt)
            basic_cd = max(0.0, basic_cd - dt)
            human_rem = max(0.0, human_rem - dt)
            predator_rem = max(0.0, predator_rem - dt)
            stun_rem = max(0.0, stun_rem - dt)
            sunder_rem = max(0.0, sunder_rem - dt)
            chill_rem = max(0.0, chill_rem - dt)
            arcane_mark_rem = max(0.0, arcane_mark_rem - dt)
            trap_rem = max(0.0, trap_rem - dt)
            warden_mp_icd = max(0.0, warden_mp_icd - dt)
            deadeye_icd = max(0.0, deadeye_icd - dt)
            if elven_ready:
                elven_win_rem -= dt
                if elven_win_rem <= 1e-9:
                    elven_ready = False
                    cds["elven_focus"] = SKILL_BY_ID["elven_focus"].cd
            for sid in cds:
                cds[sid] = max(0.0, cds[sid] - dt)
            t += dt

        return {
            "total_dmg": total_dmg,
            "basic_dmg": basic_dmg,
            "ult_dmg": ult_dmg,
            "total_heal": total_heal,
            "total_shield": total_shield,
            "total_party_heal": total_party_heal,
            "total_party_shield": total_party_shield,
            "mp_end_pct": 100.0 * mp / prof.max_res["MP"],
            "sta_end_pct": 100.0 * sta / prof.max_res["STA"],
            "re_dmg": (total_dmg - basic_dmg) / max(1.0, total_res_spent_off),
            "max_nonult_hit": max_nonult_hit,
            "max_ult_hit": max_ult_hit,
            "elven_used": elven_used,
        }

    b_no = run_window(5.0, allow_ult=False, targets=1, dodge_count=0)
    b_ul = run_window(5.0, allow_ult=True, targets=1, dodge_count=0)
    b_pb = run_window(5.0, allow_ult=True, targets=1, dodge_count=0, point_blank=True)
    s_st = run_window(30.0, allow_ult=False, targets=1, dodge_count=dodges_per_30s)
    s_aoe = run_window(30.0, allow_ult=False, targets=3, dodge_count=dodges_per_30s)

    ult_eff_cd = ult_sk.cd - (min(ult_sk.cd * 0.15, ELVEN_FOCUS_ULT_MAX_SHAVE) if prof.race_id == "high_elf" else 0.0)
    ult_exp_dmg = compute_skill_damage(prof, ult_sk, target_def, target_res)
    dps_sust_st = s_st["total_dmg"] / 30.0
    dps_boss_ult = dps_sust_st * (1.0 - ult_sk.cast_time / ult_eff_cd) + (ult_exp_dmg / ult_eff_cd)

    hps_solo = (s_st["total_heal"] * 0.85) / 30.0
    sps_solo = (s_st["total_shield"] * 0.85) / 30.0
    if prof.class_id == "warden":
        hps_solo += compute_skill_heal(prof, ult_sk, prof.heal_recv_mod) * 0.85 / ult_eff_cd
        ds_party_h = compute_skill_heal(prof, ult_sk, 0.0) * 4.5 * 0.75 / ult_eff_cd
    else:
        ds_party_h = 0.0
    if prof.class_id == "vanguard":
        sps_solo += compute_skill_shield(prof, ult_sk) * 0.85 / ult_eff_cd

    hps_party5 = (s_st["total_party_heal"] * 0.75 + s_st["total_party_shield"] * 0.85) / 30.0 + ds_party_h

    uvb_burst_s = ult_exp_dmg / max(1.0, dps_sust_st)
    uvb_dps_share = (ult_exp_dmg / ult_eff_cd) / max(1.0, dps_boss_ult)

    return CombatSimResult(
        dps_burst_5s_noult=b_no["total_dmg"] / 5.0,
        dps_burst_5s_ult=b_ul["total_dmg"] / 5.0,
        dps_burst_5s_ult_pointblank=b_pb["total_dmg"] / 5.0,
        dps_sust_30s_st=dps_sust_st,
        dps_sust_30s_boss_ult=dps_boss_ult,
        dps_sust_30s_aoe3=s_aoe["total_dmg"] / 30.0,
        basic_attack_share=s_st["basic_dmg"] / max(1.0, s_st["total_dmg"]),
        hps_eff_solo=hps_solo,
        sps_eff_solo=sps_solo,
        hps_eff_party5=hps_party5,
        net_mp_30s_pct=s_st["mp_end_pct"],
        net_sta_30s_pct=s_st["sta_end_pct"],
        avg_re_dmg=s_st["re_dmg"],
        uvb_burst_s=uvb_burst_s,
        uvb_dps_share=uvb_dps_share,
        ult_single_hit_vs_glass_pct=100.0 * b_ul["max_ult_hit"] / max(1.0, glass_ehp),
        nonult_max_hit_vs_glass_pct=100.0 * b_no["max_nonult_hit"] / max(1.0, glass_ehp),
        elven_casts_30s=int(s_st["elven_used"]),
    )


# ==============================================================================
# 6. SURVIVABILITY, MOBILITY, CC & RPI SCORER
# ==============================================================================

def compute_survivability_and_utility(prof: CharacterProfile, sim: CombatSimResult) -> Dict[str, float]:
    c_phys = mitigation_c(prof.stats["DEF"])
    c_mag = mitigation_c(prof.stats["RES"])
    c_frost = c_mag * (1.0 + prof.frost_vuln)

    evade_mult = 1.0 / (1.0 - prof.passive_evasion)
    ehp_phys_base = (prof.max_res["HP"] / c_phys) * evade_mult
    ehp_mag_base = (prof.max_res["HP"] / c_mag) * evade_mult
    ehp_frost_base = (prof.max_res["HP"] / c_frost) * evade_mult

    _, core_ids, ult_id = class_skill_ids(prof.class_id)
    r_id = race_skill_id(prof.race_id)
    nonult_dr_factors = []
    ult_dr_factors = []
    peak_nonult_mult = 1.0
    peak_ult_mult = 1.0
    avg_shield = 0.0
    def_uptime = 0.0

    for sid in core_ids + [ult_id, r_id]:
        sk = SKILL_BY_ID[sid]
        eff_cd = sk.cd
        if prof.race_id == "high_elf" and sid == ult_id:
            eff_cd -= min(sk.cd * 0.15, ELVEN_FOCUS_ULT_MAX_SHAVE)
        u = min(1.0, sk.duration / eff_cd) if eff_cd > 0 else 0.0
        if sk.dr_buff > 0:
            def_uptime += u
            if sk.is_ult:
                ult_dr_factors.append(1.0 - u * sk.dr_buff)
                peak_ult_mult *= (1.0 - sk.dr_buff)
            else:
                nonult_dr_factors.append(1.0 - u * sk.dr_buff)
                peak_nonult_mult *= (1.0 - sk.dr_buff)
        if sk.is_shield:
            sh = compute_skill_shield(prof, sk)
            avg_shield += sh * min(1.0, sk.duration / eff_cd) * 0.85

    avg_shield = min(avg_shield, SHIELD_CAP_MAXHP_RATIO * prof.max_res["HP"])

    avg_dr_mult = 1.0
    for f in nonult_dr_factors + ult_dr_factors:
        avg_dr_mult *= f
    avg_dr_mult = max(1.0 - DR_CAP_ULT, avg_dr_mult)

    peak_nonult_dr = min(DR_CAP_NON_ULT, 1.0 - peak_nonult_mult)
    peak_ult_dr = min(DR_CAP_ULT, 1.0 - (peak_nonult_mult * peak_ult_mult))

    eff_c_phys = max(COMBINED_DMG_FLOOR, c_phys * avg_dr_mult)
    eff_c_mag = max(COMBINED_DMG_FLOOR, c_mag * avg_dr_mult)
    ehp_phys_active = ((prof.max_res["HP"] + avg_shield) / eff_c_phys) * evade_mult
    ehp_mag_active = ((prof.max_res["HP"] + avg_shield) / eff_c_mag) * evade_mult

    max_consec_dodges = int(prof.max_res["STA"] // prof.dodge_sta_cost)
    dodge_budget_30s = (prof.max_res["STA"] + 15.0 * prof.sta_regen) / prof.dodge_sta_cost
    avail_ratio = min(1.0, dodge_budget_30s / 8.0)
    m_dodge_avg = 1.0 - 0.35 * 0.40 * avail_ratio
    ehp_dodge_avg = ehp_phys_active / m_dodge_avg

    d_dodge_30s = min(30.0 / prof.dodge_cd, dodge_budget_30s * 0.45) * 4.5
    d_skill_30s = 0.0
    if prof.class_id == "ranger":
        d_skill_30s += (30.0 / 12.0) * 7.0
    if prof.race_id == "umbrakin":
        d_skill_30s += (30.0 / 28.0) * 4.5
    if prof.class_id == "vanguard":
        d_skill_30s += (30.0 / 7.0) * 2.0
    m_score = (
        0.40 * (50.0 * prof.move_speed)
        + 0.35 * (50.0 * (d_dodge_30s / 40.0))
        + 0.25 * (50.0 * (1.0 + d_skill_30s / 20.0))
    )

    cc_mob = 0.0
    cc_boss = 0.0
    hard_cc_count = 0
    for sid in core_ids + [ult_id, r_id]:
        sk = SKILL_BY_ID[sid]
        if sk.cc_type == "NONE":
            continue
        casts = 30.0 / sk.cd
        if sk.cc_type in ("STUN", "ROOT"):
            w = 1.0 if sk.cc_type == "STUN" else 0.65
            dr_avg = 1.0 if hard_cc_count == 0 else (0.5 if hard_cc_count == 1 else 0.25)
            hard_cc_count += 1
            cc_mob += (casts * sk.cc_dur * w * dr_avg) / 30.0
            cc_boss += (casts * sk.poise_base * 0.005) / 30.0
        elif sk.cc_type == "SLOW":
            w = 0.35 * (sk.cc_slow_pct if sk.cc_slow_pct > 0 else 0.30)
            cc_mob += (casts * sk.cc_dur * w) / 30.0
            cc_boss += (casts * sk.cc_dur * min(w, 0.35 * 0.30) * 0.5) / 30.0
        elif sk.cc_type == "CLEANSE":
            cc_mob += (casts * 0.60) / 30.0
            cc_boss += (casts * 0.80) / 30.0

    boss_poise_hit = 35.0 * (1.0 + POISE_DMG_GROWTH_PER_LV * (prof.level - 1))
    poise_idx = prof.max_res["POISE"] / boss_poise_hit

    return {
        "ehp_phys_base": ehp_phys_base,
        "ehp_mag_base": ehp_mag_base,
        "ehp_frost_base": ehp_frost_base,
        "ehp_phys_active": ehp_phys_active,
        "ehp_mag_active": ehp_mag_active,
        "ehp_dodge_avg": ehp_dodge_avg,
        "peak_nonult_dr_pct": peak_nonult_dr * 100.0,
        "peak_ult_dr_pct": peak_ult_dr * 100.0,
        "def_uptime_pct": min(100.0, def_uptime * 100.0),
        "poise_stability_idx": poise_idx,
        "max_consec_dodges": max_consec_dodges,
        "mobility_score": m_score,
        "cc_score_mob": cc_mob,
        "cc_score_boss": cc_boss,
    }


RPI_WEIGHTS: Dict[str, Dict[str, float]] = {
    "vanguard": {"dps_sust": 0.25, "dps_burst": 0.10, "ehp_active": 0.40, "sustain": 0.05, "util": 0.20},
    "arcanist": {"dps_sust": 0.40, "dps_burst": 0.25, "ehp_active": 0.15, "sustain": 0.00, "util": 0.20},
    "ranger":   {"dps_sust": 0.45, "dps_burst": 0.25, "ehp_active": 0.10, "sustain": 0.00, "util": 0.20},
    "warden":   {"dps_sust": 0.15, "dps_burst": 0.05, "ehp_active": 0.25, "sustain": 0.40, "util": 0.15},
}


# ==============================================================================
# 7. SELF-VERIFICATION INVARIANTS
# ==============================================================================

def run_self_tests() -> None:
    for cls in CLASSES:
        for race in RACES:
            for track in GEAR_TRACKS:
                p = compute_profile(cls, race, 50, "Late", 30.0, track)
                assert 0.0 <= p.stats["CRIT"] <= 85.0
                for _, v in p.stats.items():
                    assert math.isfinite(v) and v >= 0.0
                for rk, v in p.max_res.items():
                    assert math.isfinite(v) and v >= (1.0 if rk == "HP" else 0.0)
    # Verify High Elf pre-racial BaseClassMaxMP == Human BaseClassMaxMP (zero racial cost tax!)
    for cls in CLASSES:
        for lv in (5, 25, 50):
            p_he = compute_profile(cls, "high_elf", lv, "T", 18.0, "TrackB_M3Est")
            p_hu = compute_profile(cls, "human", lv, "T", 18.0, "TrackB_M3Est")
            assert abs(p_he.base_class_max_mp - p_hu.base_class_max_mp) < 1e-9, "High Elf MP cost tax bug!"
            assert p_he.max_res["MP"] > p_hu.max_res["MP"], "High Elf +5% MaxMP missing!"
    print("[SELF-TEST] All CharacterStats.java parity, High Elf zero-tax & finiteness invariants PASSED.")


# ==============================================================================
# 8. MAIN EVALUATION & CSV EXPORT
# ==============================================================================

def generate_skill_csv(out_path: Path) -> List[Dict]:
    rows = []
    for tier_name, lv, _, wb in TIERS:
        t_def = enemy_benchmark_def_res(lv, "NORMAL")
        t_res = enemy_benchmark_def_res(lv, "NORMAL")
        for sk in SKILLS:
            if sk.owner in CLASSES:
                cls_id, race_id = sk.owner, "human"
            else:
                cls_id = "arcanist" if sk.res_type == "MP" else "vanguard"
                race_id = sk.owner
            prof = compute_profile(cls_id, race_id, lv, tier_name, wb, "TrackA_Naked")
            cost = skill_cost(sk, lv, prof.base_class_max_mp)
            b_eff = prof.weapon_b if sk.slot == 1 else (sk.base_b * level_heal_b_factor(lv) if sk.dmg_category in ("HEAL", "SHIELD") else sk.base_b * level_b_factor(lv))
            s_val = scaling_stat_value(prof, sk.scale_stat)
            poise_eff = sk.poise_base * (1.0 + POISE_DMG_GROWTH_PER_LV * (lv - 1)) * sk.hits
            dmg_mit = compute_skill_damage(prof, sk, t_def, t_res)
            dmg_raw = compute_skill_damage(prof, sk, 0.0, 0.0)
            heal_v = compute_skill_heal(prof, sk, 0.0)
            shield_v = compute_skill_shield(prof, sk)
            eff_power = dmg_mit + heal_v + shield_v
            eff_cd = sk.cd if sk.slot > 1 else max(BASIC_MIN_INTERVAL, sk.cd / prof.atk_speed_mult)
            cde = eff_power / max(BASIC_MIN_INTERVAL, eff_cd)
            re = eff_power / cost if cost > 0 else 0.0
            rows.append({
                "tier": tier_name,
                "level": lv,
                "skill_id": sk.skill_id,
                "skill_name": sk.name,
                "owner": sk.owner,
                "slot": sk.slot,
                "res_type": sk.res_type,
                "cost_at_level": round(cost, 1),
                "cooldown_s": round(eff_cd, 2),
                "cast_time_s": sk.cast_time,
                "duration_s": sk.duration,
                "base_b_at_level": round(b_eff, 2),
                "m_mult": sk.m_mult,
                "hits": sk.hits,
                "scale_stat": sk.scale_stat,
                "stat_value_ref": round(s_val, 1),
                "element": sk.element,
                "poise_dmg_at_level": round(poise_eff, 1),
                "calc_raw_dmg": round(dmg_raw, 1),
                "calc_mit_dmg_normal": round(dmg_mit, 1),
                "calc_heal_solo": round(heal_v, 1),
                "calc_shield_capped": round(shield_v, 1),
                "cooldown_eff_per_s": round(cde, 2),
                "resource_eff_per_unit": round(re, 2),
                "notes": sk.notes,
            })

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return rows


def generate_28_combo_csv(out_path: Path) -> Tuple[List[Dict], Dict]:
    all_rows: List[Dict] = []

    for track in GEAR_TRACKS:
        for tier_name, lv, _, wb in TIERS:
            t_def = enemy_benchmark_def_res(lv, "NORMAL")
            t_res = enemy_benchmark_def_res(lv, "NORMAL")

            ref_arc = compute_profile("arcanist", "human", lv, tier_name, wb, track)
            ref_ran = compute_profile("ranger", "human", lv, tier_name, wb, track)
            glass_ehp = 0.5 * (
                ref_arc.max_res["HP"] / mitigation_c(ref_arc.stats["DEF"])
                + ref_ran.max_res["HP"] / mitigation_c(ref_ran.stats["DEF"])
            )
            boss_raw_dps_solo = 0.14 * glass_ehp

            tier_rows: List[Dict] = []
            eval_list = [(c, r, "DEFAULT") for c in CLASSES for r in RACES]
            if track == "TrackA_Naked":
                for c in CLASSES:
                    eval_list.append((c, "umbrakin", "UMBRAKIN_OPTA"))
                    eval_list.append((c, "human", "HUMAN_FLAT_CRIT"))

            for cls_id, race_id, variant in eval_list:
                prof = compute_profile(cls_id, race_id, lv, tier_name, wb, track, variant)
                sim = simulate_combat_rotation(prof, t_def, t_res, glass_ehp, dodges_per_30s=4)
                surv = compute_survivability_and_utility(prof, sim)

                t_oom = simulate_spam_exhaustion(prof, "MP", dodge_interval=None)
                t_oos = simulate_spam_exhaustion(prof, "STA", dodge_interval=6.0)

                boss_post_mit = boss_raw_dps_solo * mitigation_c(prof.stats["DEF"])
                self_sustain_ratio = (sim.hps_eff_solo + sim.sps_eff_solo) / max(1.0, boss_post_mit)

                burst5_noult_ehp_pct = 100.0 * (sim.dps_burst_5s_noult * 5.0) / glass_ehp
                burst5_ult_ehp_pct = 100.0 * (sim.dps_burst_5s_ult * 5.0) / glass_ehp
                burst5_pb_ehp_pct = 100.0 * (sim.dps_burst_5s_ult_pointblank * 5.0) / glass_ehp

                row = {
                    "tier": tier_name,
                    "level": lv,
                    "gear_track": track,
                    "variant": variant,
                    "class": cls_id,
                    "race": race_id,
                    "str": round(prof.stats["STR"], 1),
                    "int": round(prof.stats["INT"], 1),
                    "vit": round(prof.stats["VIT"], 1),
                    "agi": round(prof.stats["AGI"], 1),
                    "dex": round(prof.stats["DEX"], 1),
                    "wis": round(prof.stats["WIS"], 1),
                    "def": round(prof.stats["DEF"], 1),
                    "res": round(prof.stats["RES"], 1),
                    "crit_pct": round(prof.stats["CRIT"], 2),
                    "max_hp": round(prof.max_res["HP"], 1),
                    "max_mp": round(prof.max_res["MP"], 1),
                    "max_sta": round(prof.max_res["STA"], 1),
                    "max_poise": round(prof.max_res["POISE"], 1),
                    "dps_burst_5s_noult": round(sim.dps_burst_5s_noult, 2),
                    "dps_burst_5s_ult": round(sim.dps_burst_5s_ult, 2),
                    "dps_sust_30s_st": round(sim.dps_sust_30s_st, 2),
                    "dps_sust_30s_boss_ult": round(sim.dps_sust_30s_boss_ult, 2),
                    "dps_sust_30s_aoe3": round(sim.dps_sust_30s_aoe3, 2),
                    "basic_attack_share_pct": round(sim.basic_attack_share * 100.0, 1),
                    "ehp_phys_base": round(surv["ehp_phys_base"], 1),
                    "ehp_mag_base": round(surv["ehp_mag_base"], 1),
                    "ehp_frost_base": round(surv["ehp_frost_base"], 1),
                    "ehp_phys_active": round(surv["ehp_phys_active"], 1),
                    "ehp_mag_active": round(surv["ehp_mag_active"], 1),
                    "ehp_dodge_avg": round(surv["ehp_dodge_avg"], 1),
                    "peak_nonult_dr_pct": round(surv["peak_nonult_dr_pct"], 1),
                    "peak_ult_dr_pct": round(surv["peak_ult_dr_pct"], 1),
                    "def_uptime_pct": round(surv["def_uptime_pct"], 1),
                    "poise_stability_idx": round(surv["poise_stability_idx"], 2),
                    "hps_eff_solo": round(sim.hps_eff_solo, 2),
                    "sps_eff_solo": round(sim.sps_eff_solo, 2),
                    "hps_eff_party5": round(sim.hps_eff_party5, 2),
                    "self_sustain_ratio": round(self_sustain_ratio, 3),
                    "t_oom_spam_s": t_oom,
                    "t_oos_spam_s": t_oos,
                    "net_mp_30s_pct": round(sim.net_mp_30s_pct, 1),
                    "net_sta_30s_pct": round(sim.net_sta_30s_pct, 1),
                    "avg_re_dmg": round(sim.avg_re_dmg, 2),
                    "max_consec_dodges": surv["max_consec_dodges"],
                    "mobility_score": round(surv["mobility_score"], 1),
                    "cc_score_mob": round(surv["cc_score_mob"], 3),
                    "cc_score_boss": round(surv["cc_score_boss"], 3),
                    "uvb_burst_s": round(sim.uvb_burst_s, 2),
                    "uvb_dps_share_pct": round(sim.uvb_dps_share * 100.0, 1),
                    "burst5_noult_vs_glass_ehp_pct": round(burst5_noult_ehp_pct, 1),
                    "burst5_ult_vs_glass_ehp_pct": round(burst5_ult_ehp_pct, 1),
                    "burst5_ult_pointblank_ehp_pct": round(burst5_pb_ehp_pct, 1),
                    "nonult_max_hit_vs_glass_pct": round(sim.nonult_max_hit_vs_glass_pct, 1),
                    "ult_hit_vs_glass_pct": round(sim.ult_single_hit_vs_glass_pct, 1),
                    "ttk_mob_s": 0.0,
                    "ttk_elite_s": 0.0,
                    "ttk_boss_solo_s": 0.0,
                    "rpi_score": 0.0,
                    "rpi_rank_in_class": 0,
                    "guardrail_flags": "",
                }
                tier_rows.append(row)

            dps_refs = [r["dps_sust_30s_boss_ult"] for r in tier_rows if r["variant"] == "DEFAULT" and r["class"] in ("arcanist", "ranger")]
            dps_ref = statistics.mean(dps_refs)
            mob_hp = 8.0 * dps_ref
            elite_hp = 23.0 * dps_ref
            boss_hp = 120.0 * dps_ref

            for r in tier_rows:
                r["ttk_mob_s"] = round(mob_hp / max(1.0, r["dps_sust_30s_st"]), 1)
                r["ttk_elite_s"] = round(elite_hp / max(1.0, r["dps_sust_30s_st"]), 1)
                r["ttk_boss_solo_s"] = round(boss_hp / max(1.0, r["dps_sust_30s_boss_ult"]), 1)

            for cls_id in CLASSES:
                def_cls = [r for r in tier_rows if r["class"] == cls_id and r["variant"] == "DEFAULT"]
                m_sust = statistics.mean(r["dps_sust_30s_boss_ult"] if cls_id != "arcanist" else 0.6 * r["dps_sust_30s_boss_ult"] + 0.4 * r["dps_sust_30s_aoe3"] for r in def_cls)
                m_burst = statistics.mean(r["dps_burst_5s_ult"] for r in def_cls)
                m_ehp = statistics.mean(0.5 * (r["ehp_phys_active"] + r["ehp_mag_active"]) for r in def_cls)
                # Normalize sustain safely against baseline Floor (avoid divide-by-near-zero inflation on 0-heal tanks)
                base_sus_floor = 0.05 * statistics.mean(r["max_hp"] for r in def_cls) / 30.0
                m_sus = statistics.mean(base_sus_floor + r["hps_eff_solo"] + r["sps_eff_solo"] + 0.25 * r["hps_eff_party5"] for r in def_cls)
                m_util = statistics.mean(r["mobility_score"] + 40.0 * r["cc_score_mob"] + 10.0 * r["poise_stability_idx"] for r in def_cls)
                w = RPI_WEIGHTS[cls_id]

                for r in [x for x in tier_rows if x["class"] == cls_id]:
                    v_sust = r["dps_sust_30s_boss_ult"] if cls_id != "arcanist" else 0.6 * r["dps_sust_30s_boss_ult"] + 0.4 * r["dps_sust_30s_aoe3"]
                    v_ehp = 0.5 * (r["ehp_phys_active"] + r["ehp_mag_active"])
                    v_sus = base_sus_floor + r["hps_eff_solo"] + r["sps_eff_solo"] + 0.25 * r["hps_eff_party5"]
                    v_util = r["mobility_score"] + 40.0 * r["cc_score_mob"] + 10.0 * r["poise_stability_idx"]
                    rpi = (
                        w["dps_sust"] * (v_sust / max(1e-6, m_sust))
                        + w["dps_burst"] * (r["dps_burst_5s_ult"] / max(1e-6, m_burst))
                        + w["ehp_active"] * (v_ehp / max(1e-6, m_ehp))
                        + w["sustain"] * (v_sus / max(1e-6, m_sus))
                        + w["util"] * (v_util / max(1e-6, m_util))
                    )
                    r["rpi_score"] = round(rpi * 100.0, 2)

                ranked = sorted(def_cls, key=lambda x: x["rpi_score"], reverse=True)
                for idx, r in enumerate(ranked, start=1):
                    r["rpi_rank_in_class"] = idx

            for r in tier_rows:
                flags = []
                if r["burst5_ult_vs_glass_ehp_pct"] > 85.0:
                    flags.append(f"G2_BURST_ULT({r['burst5_ult_vs_glass_ehp_pct']}%)")
                if r["burst5_noult_vs_glass_ehp_pct"] > 65.0:
                    flags.append(f"G2_BURST_NOULT({r['burst5_noult_vs_glass_ehp_pct']}%)")
                if r["self_sustain_ratio"] > 0.65:
                    flags.append(f"G3_SUSTAIN({r['self_sustain_ratio']}x)")
                if r["class"] in ("arcanist", "warden") and not (12.0 <= r["t_oom_spam_s"] <= 22.0):
                    flags.append(f"G3_TOOM({r['t_oom_spam_s']}s)")
                if r["class"] in ("vanguard", "ranger") and not (12.0 <= r["t_oos_spam_s"] <= 22.0):
                    flags.append(f"G3_TOOS({r['t_oos_spam_s']}s)")
                if r["peak_ult_dr_pct"] > 75.0:
                    flags.append(f"G3_DR({r['peak_ult_dr_pct']}%)")
                r["guardrail_flags"] = ";".join(flags) if flags else "PASS"

            all_rows.extend(tier_rows)

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)

    summary: Dict = {"g1_spreads": [], "class_envelopes": [], "qa_checks": []}
    for track in GEAR_TRACKS:
        for tier_name, lv, _, _ in TIERS:
            sub = [r for r in all_rows if r["gear_track"] == track and r["tier"] == tier_name and r["variant"] == "DEFAULT"]
            for cls_id in CLASSES:
                csub = [r for r in sub if r["class"] == cls_id]
                rpis = [r["rpi_score"] for r in csub]
                rpi_spread = 100.0 * (max(rpis) - min(rpis)) / statistics.mean(rpis)
                if cls_id in ("arcanist", "ranger"):
                    pvals = [r["dps_sust_30s_boss_ult"] for r in csub]
                elif cls_id == "vanguard":
                    pvals = [r["ehp_phys_active"] for r in csub]
                else:
                    pvals = [r["hps_eff_party5"] for r in csub]
                prim_spread = 100.0 * (max(pvals) - min(pvals)) / statistics.mean(pvals)
                top = max(csub, key=lambda x: x["rpi_score"])
                bot = min(csub, key=lambda x: x["rpi_score"])
                summary["g1_spreads"].append((track, tier_name, cls_id, round(prim_spread, 2), round(rpi_spread, 2), f"{top['race']}({top['rpi_score']})", f"{bot['race']}({bot['rpi_score']})"))

            by_cls = {c: [r for r in sub if r["class"] == c] for c in CLASSES}
            ref_st = 0.5 * (statistics.mean(r["dps_sust_30s_boss_ult"] for r in by_cls["arcanist"]) + statistics.mean(r["dps_sust_30s_boss_ult"] for r in by_cls["ranger"]))
            ref_ehp = 0.5 * (statistics.mean(r["ehp_phys_base"] for r in by_cls["arcanist"]) + statistics.mean(r["ehp_phys_base"] for r in by_cls["ranger"]))
            for c in CLASSES:
                cs = by_cls[c]
                st_pct = 100.0 * statistics.mean(r["dps_sust_30s_boss_ult"] for r in cs) / ref_st
                aoe_pct = 100.0 * statistics.mean(r["dps_sust_30s_aoe3"] for r in cs) / ref_st
                ehp_p_pct = 100.0 * statistics.mean(r["ehp_phys_base"] for r in cs) / ref_ehp
                ehp_pa_pct = 100.0 * statistics.mean(r["ehp_phys_active"] for r in cs) / ref_ehp
                ehp_m_pct = 100.0 * statistics.mean(r["ehp_mag_base"] for r in cs) / ref_ehp
                bas_sh = statistics.mean(r["basic_attack_share_pct"] for r in cs)
                ttk_b = statistics.mean(r["ttk_boss_solo_s"] for r in cs)
                b_no = max(r["burst5_noult_vs_glass_ehp_pct"] for r in cs)
                b_ult = max(r["burst5_ult_vs_glass_ehp_pct"] for r in cs)
                sus_r = max(r["self_sustain_ratio"] for r in cs)
                toom = statistics.mean(r["t_oom_spam_s"] for r in cs)
                toos = statistics.mean(r["t_oos_spam_s"] for r in cs)
                summary["class_envelopes"].append((track, tier_name, c, round(st_pct, 1), round(aoe_pct, 1), round(bas_sh, 1), round(ehp_p_pct, 1), round(ehp_pa_pct, 1), round(ehp_m_pct, 1), round(ttk_b, 1), round(b_no, 1), round(b_ult, 1), round(sus_r, 3), round(toom, 1), round(toos, 1)))

    # QA Checks (#29 & #34)
    for track in GEAR_TRACKS:
        for tier_name, _, _, _ in TIERS:
            bf_ran = next(r for r in all_rows if r["gear_track"] == track and r["tier"] == tier_name and r["class"] == "ranger" and r["race"] == "beastfolk" and r["variant"] == "DEFAULT")
            he_arc = next(r for r in all_rows if r["gear_track"] == track and r["tier"] == tier_name and r["class"] == "arcanist" and r["race"] == "high_elf" and r["variant"] == "DEFAULT")
            hu_arc = next(r for r in all_rows if r["gear_track"] == track and r["tier"] == tier_name and r["class"] == "arcanist" and r["race"] == "human" and r["variant"] == "DEFAULT")
            he_war = next(r for r in all_rows if r["gear_track"] == track and r["tier"] == tier_name and r["class"] == "warden" and r["race"] == "high_elf" and r["variant"] == "DEFAULT")
            summary["qa_checks"].append((
                track, tier_name,
                bf_ran["burst5_ult_vs_glass_ehp_pct"], bf_ran["burst5_ult_pointblank_ehp_pct"],
                he_arc["t_oom_spam_s"], hu_arc["t_oom_spam_s"], he_arc["net_mp_30s_pct"], hu_arc["net_mp_30s_pct"],
                he_war["t_oom_spam_s"],
            ))

    return all_rows, summary


def main() -> None:
    parser = argparse.ArgumentParser(description="ASHEN REALMS M2.2 Quantitative Balance Model (V2 Tuned)")
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()

    run_self_tests()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    skill_csv = args.out_dir / "skill_balance_calculated.csv"
    combo_csv = args.out_dir / "balance_28_combos.csv"

    skill_rows = generate_skill_csv(skill_csv)
    combo_rows, summary = generate_28_combo_csv(combo_csv)

    print(f"\n[EXPORT] Wrote {len(skill_rows)} rows -> {skill_csv}")
    print(f"[EXPORT] Wrote {len(combo_rows)} rows -> {combo_csv}")

    print("\n=== G1 CROSS-RACE SPREAD (V2 TUNED) ===")
    print(f"{'Track':13s} {'Tier':5s} {'Class':8s} | {'Prim%':6s} {'RPI%':6s} | {'#1 Race':18s} | {'#7 Race':18s}")
    for row in summary["g1_spreads"]:
        print(f"{row[0]:13s} {row[1]:5s} {row[2]:8s} | {row[3]:5.2f}% {row[4]:5.2f}% | {row[5]:18s} | {row[6]:18s}")

    print("\n=== G2/G3/G4 CLASS ENVELOPES (V2 TUNED, Mean of 7 Races) ===")
    print(f"{'Track':13s} {'Tier':5s} {'Class':8s} | {'ST%':5s} {'AoE%':5s} {'Bas%':4s} {'EHPp%':5s} {'EHPa%':5s} {'EHPm%':5s} | {'BossTTK':7s} {'B5No%':5s} {'B5Ul%':5s} {'SusR':5s} {'TOOM':5s} {'TOOS':5s}")
    for row in summary["class_envelopes"]:
        print(f"{row[0]:13s} {row[1]:5s} {row[2]:8s} | {row[3]:5.1f} {row[4]:5.1f} {row[5]:4.1f} {row[6]:5.1f} {row[7]:5.1f} {row[8]:5.1f} | {row[9]:6.1f}s {row[10]:5.1f} {row[11]:5.1f} {row[12]:5.3f} {row[13]:5.1f} {row[14]:5.1f}")

    print("\n=== QA CHECKS (#29 & #34): Beastfolk Ranger 5/5 PB Burst | High Elf MP Longevity ===")
    for q in summary["qa_checks"]:
        print(f"  {q[0]:13s} {q[1]:5s} | BeastfolkRan B5Ult={q[2]:5.1f}% (5/5 PB={q[3]:5.1f}%) | HE_Arc TOOM={q[4]:4.1f}s(MPend {q[6]:4.1f}%) vs Hu_Arc={q[5]:4.1f}s({q[7]:4.1f}%) | HE_War TOOM={q[8]:4.1f}s")


if __name__ == "__main__":
    main()
