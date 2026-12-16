"""
ASHEN REALMS: THE ETERNAL TOWER — M4 Config Generator & Validator
Reads all 161 OWNER-LOCKED .bbmodel files across Worlds 1-7 and produces
production-ready YAML & JSON configs for Codex M4 integration:
  - asset_workspace/m4_mobs/config/m4_mobs_registry.yml   (161 mobs, stats, hitboxes, 1,463 real clip names)
  - asset_workspace/m4_mobs/config/m4_spawn_rules.yml     (7 worlds dynamic spawn + Boss Arena rules)
  - asset_workspace/m4_mobs/config/m4_loot_tables.yml     (14 materials, 7 stones, anti-farm, Boss scaling)
  - asset_workspace/m4_mobs/config/m4_mobs_master_bundle.json (machine-readable mirror)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CFG_DIR = ROOT / "config"
CFG_DIR.mkdir(parents=True, exist_ok=True)

WORLDS: list[dict[str, Any]] = [
    {"id": "world_01", "folder": "world_01_valthera", "name": "Valoria (Valthera)", "theme": "Medieval High Fantasy", "lv_min": 1, "lv_max": 8, "mat_a": "knight_steel", "mat_b": "valor_essence", "stone": "upgrade_stone_t1", "relic": "solar_heart", "seal": "floor_01_seal", "guardian_hint": "fallen_guardian", "affinity": "PHYSICAL"},
    {"id": "world_02", "folder": "world_02_sylvaris", "name": "Sylvaris", "theme": "Ancient Nature Fantasy", "lv_min": 9, "lv_max": 16, "mat_a": "elderwood", "mat_b": "spirit_crystal", "stone": "upgrade_stone_t2", "relic": "verdant_seed", "seal": "floor_02_seal", "guardian_hint": "forest_warden", "affinity": "NATURE"},
    {"id": "world_03", "folder": "world_03_khazdrumm", "name": "Khazrund (Khaz Drumm)", "theme": "Runic Forge Fantasy", "lv_min": 17, "lv_max": 23, "mat_a": "blackforge_alloy", "mat_b": "runic_core", "stone": "upgrade_stone_t3", "relic": "tidal_crown", "seal": "floor_03_seal", "guardian_hint": "iron_colossus", "affinity": "EARTH_FIRE"},
    {"id": "world_04", "folder": "world_04_drakgor", "name": "Drak'Gor", "theme": "Primal Tribal Fantasy", "lv_min": 24, "lv_max": 30, "mat_a": "ancient_beastbone", "mat_b": "primal_essence", "stone": "upgrade_stone_t4", "relic": "ember_core", "seal": "floor_04_seal", "guardian_hint": "chimera", "affinity": "PRIMAL"},
    {"id": "world_05", "folder": "world_05_noctharis", "name": "Noctharis", "theme": "Gothic Dark Fantasy", "lv_min": 31, "lv_max": 37, "mat_a": "grave_metal", "mat_b": "soul_fragment", "stone": "upgrade_stone_t5", "relic": "soul_prism", "seal": "floor_05_seal", "guardian_hint": "veiled_prophet", "affinity": "SHADOW"},
    {"id": "world_06", "folder": "world_06_draconis", "name": "Draconis", "theme": "Draconic Elemental Fantasy", "lv_min": 38, "lv_max": 45, "mat_a": "draconic_scale", "mat_b": "elemental_heart", "stone": "upgrade_stone_t6", "relic": "moon_fragment", "seal": "floor_06_seal", "guardian_hint": "crimson_dragon_lord", "affinity": "ELEMENTAL"},
    {"id": "world_07", "folder": "world_07_aetherion", "name": "Aetherion", "theme": "Divine Astral Fantasy", "lv_min": 46, "lv_max": 50, "mat_a": "astral_alloy", "mat_b": "divine_essence", "stone": "upgrade_stone_t7", "relic": "celestial_sigil", "seal": "floor_07_seal", "guardian_hint": "celestial_sentinel", "affinity": "ASTRAL"},
]

TIER_STATS = {
    "NORMAL":         {"hp_m": 1.0,  "atk_m": 1.0,  "def_m": 1.0,  "poise": 60,  "spd": 0.28, "xp_m": 1.0,  "gold_m": 1.0},
    "ELITE":          {"hp_m": 2.8,  "atk_m": 1.45, "def_m": 1.25, "poise": 130, "spd": 0.30, "xp_m": 3.2,  "gold_m": 3.0},
    "MINI_BOSS":      {"hp_m": 11.5, "atk_m": 2.15, "def_m": 1.55, "poise": 260, "spd": 0.29, "xp_m": 14.0, "gold_m": 12.0},
    "WORLD_GUARDIAN": {"hp_m": 38.0, "atk_m": 2.90, "def_m": 1.90, "poise": 420, "spd": 0.27, "xp_m": 55.0, "gold_m": 45.0},
}


def _classify_tier(anims: list[str], mob_id: str, guardian_hint: str) -> str:
    n = len(anims)
    if guardian_hint in mob_id or n >= 14 or any(a.startswith("p3_") for a in anims):
        return "WORLD_GUARDIAN"
    if n >= 10:
        return "MINI_BOSS"
    if n == 9 or "skill_2" in anims:
        return "ELITE"
    return "NORMAL"


def _compute_bounds(doc: dict) -> tuple[float, float, float]:
    xs, ys, zs = [], [], []
    for el in doc.get("elements", []):
        xs.extend([el["from"][0], el["to"][0]])
        ys.extend([el["from"][1], el["to"][1]])
        zs.extend([el["from"][2], el["to"][2]])
    if not xs:
        return (1.0, 2.0, 1.0)
    return (
        round((max(xs) - min(xs)) / 16.0, 2),
        round((max(ys) - min(ys)) / 16.0, 2),
        round((max(zs) - min(zs)) / 16.0, 2),
    )


def _pretty_name(mob_id: str) -> str:
    parts = mob_id.split("_")[1:]
    return " ".join(p.capitalize() for p in parts)


def _dump_yaml(obj: Any, indent: int = 0) -> str:
    sp = "  " * indent
    if isinstance(obj, dict):
        lines = []
        for k, v in obj.items():
            if isinstance(v, (dict, list)) and v:
                lines.append(f"{sp}{k}:")
                lines.append(_dump_yaml(v, indent + 1))
            elif isinstance(v, list):
                lines.append(f"{sp}{k}: []")
            elif isinstance(v, bool):
                lines.append(f"{sp}{k}: {'true' if v else 'false'}")
            elif isinstance(v, (int, float)):
                lines.append(f"{sp}{k}: {v}")
            else:
                s = str(v).replace('"', '\\"')
                lines.append(f'{sp}{k}: "{s}"')
        return "\n".join(lines)
    if isinstance(obj, list):
        lines = []
        for item in obj:
            if isinstance(item, dict):
                first = True
                for k, v in item.items():
                    pref = f"{sp}- " if first else f"{sp}  "
                    first = False
                    if isinstance(v, (dict, list)) and v:
                        lines.append(f"{pref}{k}:")
                        lines.append(_dump_yaml(v, indent + 2))
                    elif isinstance(v, bool):
                        lines.append(f"{pref}{k}: {'true' if v else 'false'}")
                    elif isinstance(v, (int, float)):
                        lines.append(f"{pref}{k}: {v}")
                    else:
                        s = str(v).replace('"', '\\"')
                        lines.append(f'{pref}{k}: "{s}"')
            elif isinstance(item, (int, float)):
                lines.append(f"{sp}- {item}")
            else:
                s = str(item).replace('"', '\\"')
                lines.append(f'{sp}- "{s}"')
        return "\n".join(lines)
    return f"{sp}{obj}"


def main() -> None:
    mobs_registry: dict[str, Any] = {}
    spawn_rules: dict[str, Any] = {}
    loot_tables: dict[str, Any] = {}
    tier_totals = {"NORMAL": 0, "ELITE": 0, "MINI_BOSS": 0, "WORLD_GUARDIAN": 0}
    total_clips = 0

    for wi, w in enumerate(WORLDS, start=1):
        wdir = ROOT / w["folder"] / "bbmodel"
        bb_files = sorted(wdir.glob("*.bbmodel"))
        assert len(bb_files) == 23, f"Expected 23 bbmodels in {wdir}, found {len(bb_files)}"

        pools: dict[str, list[str]] = {"NORMAL": [], "ELITE": [], "MINI_BOSS": [], "WORLD_GUARDIAN": []}
        # Progressive RPG scaling across Worlds 1..7 (Lv 1 -> Lv 50)
        base_hp = round(140 * (1.58 ** (wi - 1)))
        base_atk = round(14 * (1.36 ** (wi - 1)))
        base_def = round(8 * (1.30 ** (wi - 1)))
        base_xp = round(25 * (1.45 ** (wi - 1)))
        base_gold = round(12 * (1.42 ** (wi - 1)))

        for bb in bb_files:
            mob_id = bb.stem
            doc = json.loads(bb.read_text(encoding="utf-8"))
            anims = [a.get("name", "") for a in doc.get("animations", []) if a.get("name")]
            tier = _classify_tier(anims, mob_id, w["guardian_hint"])
            w_blk, h_blk, d_blk = _compute_bounds(doc)
            ts = TIER_STATS[tier]

            pools[tier].append(mob_id)
            tier_totals[tier] += 1
            total_clips += len(anims)

            # Cap combat hitbox sensibly for playable Minecraft melee/ranged targeting while preserving visual scale
            hb_w = round(min(max(0.8, w_blk * 0.55), 6.0 if tier == "WORLD_GUARDIAN" else 3.5), 2)
            hb_h = round(min(max(1.0, h_blk * 0.85), 8.5 if tier == "WORLD_GUARDIAN" else 4.5), 2)

            entry: dict[str, Any] = {
                "display_name": _pretty_name(mob_id),
                "world_id": w["id"],
                "tier": tier,
                "level_min": w["lv_min"] if tier == "NORMAL" else (w["lv_min"] + 2 if tier == "ELITE" else w["lv_max"]),
                "level_max": w["lv_max"],
                "elemental_affinity": w["affinity"],
                "bbmodel_file": f"asset_workspace/m4_mobs/{w['folder']}/bbmodel/{bb.name}",
                "bettermodel_id": mob_id,
                "visual_bounds_blocks": {"width": w_blk, "height": h_blk, "depth": d_blk},
                "combat_hitbox_blocks": {"width": hb_w, "height": hb_h},
                "stats": {
                    "max_hp": int(round(base_hp * ts["hp_m"])),
                    "attack_damage": int(round(base_atk * ts["atk_m"])),
                    "defense": int(round(base_def * ts["def_m"])),
                    "magic_resistance": int(round(base_def * ts["def_m"] * 0.9)),
                    "max_poise": int(round(ts["poise"] * (1.0 + 0.12 * (wi - 1)))),
                    "move_speed": ts["spd"],
                    "xp_reward": int(round(base_xp * ts["xp_m"])),
                    "gold_min": int(round(base_gold * ts["gold_m"] * 0.8)),
                    "gold_max": int(round(base_gold * ts["gold_m"] * 1.25)),
                },
                "loot_table_id": f"{w['id']}_{tier.lower()}",
                "animation_clips": anims,
            }
            if tier in ("MINI_BOSS", "WORLD_GUARDIAN"):
                entry["dynamic_boss_scaling"] = True
                entry["boss_bar_enabled"] = True
            if tier == "WORLD_GUARDIAN":
                entry["phases"] = [
                    {"phase": 1, "hp_threshold_pct": 100, "clips": [a for a in anims if a.startswith("p1_")]},
                    {"phase": 2, "hp_threshold_pct": 65,  "clips": [a for a in anims if a.startswith("p2_")]},
                    {"phase": 3, "hp_threshold_pct": 30,  "clips": [a for a in anims if a.startswith("p3_")]},
                ]
            mobs_registry[mob_id] = entry

        assert len(pools["WORLD_GUARDIAN"]) == 1, f"{w['id']} guardian count != 1: {pools['WORLD_GUARDIAN']}"
        spawn_rules[w["id"]] = {
            "world_name": w["name"],
            "theme": w["theme"],
            "recommended_level": f"{w['lv_min']}-{w['lv_max']}",
            "safe_zone_no_spawn": True,
            "safe_zone_radius_blocks": 120,
            "dynamic_spawn": {
                "enabled": True,
                "check_interval_ticks": 100,
                "min_distance_from_player": 18,
                "max_distance_from_player": 44,
                "max_mobs_per_player": 6,
                "world_entity_cap": 120,
                "mini_boss_zone_cooldown_seconds": 600,
                "despawn_idle_no_player_seconds": 90,
                "tier_weights_pct": {"NORMAL": 95.5, "ELITE": 4.0, "MINI_BOSS": 0.5},
                "pools": {
                    "NORMAL": pools["NORMAL"],
                    "ELITE": pools["ELITE"],
                    "MINI_BOSS": pools["MINI_BOSS"],
                },
            },
            "world_guardian_arena": {
                "mob_id": pools["WORLD_GUARDIAN"][0],
                "requires_challenge_key": True,
                "max_party_size": 5,
                "solo_allowed": True,
                "rewards_floor_seal": w["seal"],
                "rewards_divine_relic": w["relic"],
            },
        }

        loot_tables[f"{w['id']}_normal"] = {
            "rolls": [
                {"item": w["mat_a"], "chance_pct": 40.0, "min_qty": 1, "max_qty": 2},
                {"item": w["mat_b"], "chance_pct": 15.0, "min_qty": 1, "max_qty": 1},
                {"item": w["stone"], "chance_pct": 5.0,  "min_qty": 1, "max_qty": 1},
            ]
        }
        loot_tables[f"{w['id']}_elite"] = {
            "rolls": [
                {"item": w["mat_a"], "chance_pct": 80.0, "min_qty": 3, "max_qty": 5},
                {"item": w["mat_b"], "chance_pct": 50.0, "min_qty": 1, "max_qty": 3},
                {"item": w["stone"], "chance_pct": 25.0, "min_qty": 1, "max_qty": 2},
            ]
        }
        loot_tables[f"{w['id']}_mini_boss"] = {
            "rolls": [
                {"item": w["mat_a"], "chance_pct": 100.0, "min_qty": 10, "max_qty": 15},
                {"item": w["mat_b"], "chance_pct": 100.0, "min_qty": 5,  "max_qty": 8},
                {"item": w["stone"], "chance_pct": 100.0, "min_qty": 3,  "max_qty": 5},
            ]
        }
        loot_tables[f"{w['id']}_world_guardian"] = {
            "per_player_instanced_loot": True,
            "rolls": [
                {"item": w["mat_a"], "chance_pct": 100.0, "min_qty": 20, "max_qty": 30},
                {"item": w["mat_b"], "chance_pct": 100.0, "min_qty": 10, "max_qty": 15},
                {"item": w["stone"], "chance_pct": 100.0, "min_qty": 8,  "max_qty": 12},
                {"item": w["seal"],  "chance_pct": 100.0, "min_qty": 1,  "max_qty": 1, "requires_main_quest": True},
                {"item": w["relic"], "chance_pct": 100.0, "min_qty": 1,  "max_qty": 1, "first_clear_or_quest": True},
            ]
        }

    anti_farm_and_scaling = {
        "anti_farm_level_diff_multipliers": [
            {"player_above_mob_min": 11, "loot_multiplier": 0.05},
            {"player_above_mob_min": 6,  "player_above_mob_max": 10, "loot_multiplier": 0.25},
            {"player_above_mob_min": 1,  "player_above_mob_max": 5,  "loot_multiplier": 0.70},
            {"player_above_mob_min": 0,  "player_above_mob_max": 0,  "loot_multiplier": 1.00},
            {"mob_above_player_min": 5,  "mob_above_player_max": 10, "loot_multiplier": 1.10},
        ],
        "dynamic_boss_scaling": {
            "1_player": {"hp_mult": 1.00, "dmg_mult": 1.00, "extra_aoe": False, "summon_adds": False},
            "2_players": {"hp_mult": 1.65, "dmg_mult": 1.15, "extra_aoe": False, "summon_adds": False},
            "3_players": {"hp_mult": 2.30, "dmg_mult": 1.30, "extra_aoe": True,  "summon_adds": True},
            "4_players": {"hp_mult": 2.95, "dmg_mult": 1.45, "extra_aoe": True,  "summon_adds": True},
            "5_players": {"hp_mult": 3.60, "dmg_mult": 1.60, "extra_aoe": True,  "summon_adds": True},
        },
        "combat_authority_contract": {
            "damage_engine": "AshenRPG_DamageCalculator",
            "dodge_iframes_seconds": 0.40,
            "dodge_stamina_cost_default": 25.0,
            "dodge_stamina_cost_umbrakin": 22.5,
            "bettermodel_role": "VISUAL_AND_ANIMATION_PLAYBACK_ONLY",
        },
    }

    reg_doc = {"schema_version": "m4_v1", "total_mobs": len(mobs_registry), "total_animation_clips": total_clips, "mobs": mobs_registry}
    spw_doc = {"schema_version": "m4_v1", "worlds": spawn_rules}
    lot_doc = {"schema_version": "m4_v1", "rules": anti_farm_and_scaling, "loot_tables": loot_tables}

    (CFG_DIR / "m4_mobs_registry.yml").write_text(_dump_yaml(reg_doc) + "\n", encoding="utf-8")
    (CFG_DIR / "m4_spawn_rules.yml").write_text(_dump_yaml(spw_doc) + "\n", encoding="utf-8")
    (CFG_DIR / "m4_loot_tables.yml").write_text(_dump_yaml(lot_doc) + "\n", encoding="utf-8")
    (CFG_DIR / "m4_mobs_master_bundle.json").write_text(
        json.dumps({"registry": reg_doc, "spawn_rules": spw_doc, "loot_tables": lot_doc}, indent=2),
        encoding="utf-8",
    )
    print(f"M4 CONFIGS GENERATED OK: mobs={len(mobs_registry)} | clips={total_clips} | tiers={tier_totals}")


if __name__ == "__main__":
    main()
