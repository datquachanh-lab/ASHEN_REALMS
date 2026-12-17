#!/usr/bin/env python3
"""
Deterministic generator & cross-validator for ASHEN REALMS M4/M5 World, City,
NPC, Quest, Faction, and Floor Progression YAML configs.
Cross-checks every mob_id against m4_spawn_rules.yml (161 locked mobs) and
every material_id / stone_id against src/main/resources/config/items.yml.
"""
from pathlib import Path
import yaml

REPO = Path(__file__).resolve().parents[3]
SPAWN_YML = REPO / "asset_workspace" / "m4_mobs" / "config" / "m4_spawn_rules.yml"
ITEMS_YML = REPO / "src" / "main" / "resources" / "config" / "items.yml"
OUT_DIR = REPO / "design_workspace" / "M4_WORLDS_MAP_QUEST_LORE" / "config"
OUT_DIR.mkdir(parents=True, exist_ok=True)

spawn_data = yaml.safe_load(SPAWN_YML.read_text(encoding="utf-8"))
items_data = yaml.safe_load(ITEMS_YML.read_text(encoding="utf-8"))

valid_materials = {m["id"]: m["display-name"] for m in items_data["materials"]}
valid_stones = {s["id"]: s["tier"] for s in items_data["stones"]}

WORLD_META = {
    "world_01": {
        "floor": 1,
        "city_name": "Dawnwatch Citadel",
        "city_y": 65,
        "arena_y": 68,
        "arena_z": 840,
        "arena_radius": 45,
        "min_level": 1,
        "unlock_next_level": 8,
        "mat_a": "mat_floor_01",
        "mat_b": "mat_floor_02",
        "stone_id": "stone_t1",
        "quest_giver": "Commander Aldric",
        "blacksmith": "Master Smith Gareth",
        "merchant": "Merchant Elena",
        "gatekeeper": "Warden Captain Vance",
        "zones": ("Ashen Meadows (East)", "Ruined Outpost (West)", "Oathbreaker Woods (North)"),
        "main_titles": (
            "Awakening of the Mark",
            "Shadows on the Meadows",
            "The Dawnwatch Forge",
            "Trail of the Oathbreakers",
            "Trial of the Fallen Guardian",
        ),
    },
    "world_02": {
        "floor": 2,
        "city_name": "Aethelgard Canopy",
        "city_y": 70,
        "arena_y": 72,
        "arena_z": 850,
        "arena_radius": 48,
        "min_level": 9,
        "unlock_next_level": 16,
        "mat_a": "mat_floor_03",
        "mat_b": "mat_floor_04",
        "stone_id": "stone_t2",
        "quest_giver": "Elder Lyra",
        "blacksmith": "Sylvan Forger Theren",
        "merchant": "Herbalist Siora",
        "gatekeeper": "Grove Keeper Faelar",
        "zones": ("Firefly Glade (East)", "Spore Marsh (West)", "Corrupted Sanctum Grove (North)"),
        "main_titles": (
            "Whispers of the Great Tree",
            "Blight in the Mist",
            "Runic Resonance",
            "Hunt of the Ancient Canopy",
            "Heart of the Forest Warden",
        ),
    },
    "world_03": {
        "floor": 3,
        "city_name": "Ironhearth Hold",
        "city_y": 62,
        "arena_y": 62,
        "arena_z": 860,
        "arena_radius": 52,
        "min_level": 17,
        "unlock_next_level": 23,
        "mat_a": "mat_floor_05",
        "mat_b": "mat_floor_06",
        "stone_id": "stone_t3",
        "quest_giver": "Forgemaster Borin",
        "blacksmith": "Runesmith Dain",
        "merchant": "Ore Broker Helga",
        "gatekeeper": "Anvil Guard Torin",
        "zones": ("Thermal Mines (East)", "Clockwork Foundry (West)", "Deep Runic Galleries (North)"),
        "main_titles": (
            "Hammer of the Mountain",
            "Blackforge & Cinder",
            "Five-to-One Fusion",
            "Engines of the Deep",
            "The Gem-Forged Colossus",
        ),
    },
    "world_04": {
        "floor": 4,
        "city_name": "Sunfang Encampment",
        "city_y": 66,
        "arena_y": 66,
        "arena_z": 860,
        "arena_radius": 55,
        "min_level": 24,
        "unlock_next_level": 30,
        "mat_a": "mat_floor_07",
        "mat_b": "mat_floor_08",
        "stone_id": "stone_t4",
        "quest_giver": "Chieftain Krag",
        "blacksmith": "Bonecrafter Zul",
        "merchant": "Caravan Master Mira",
        "gatekeeper": "Bloodhorn Sentinel",
        "zones": ("Scorpion Dunes (East)", "Ancient Bone Canyon (West)", "Tribal Blood Grounds (North)"),
        "main_titles": (
            "Oath of the Red Wastes",
            "Sandstorm & Fossil",
            "Sentinel of the Dunes",
            "Warlord's Challenge",
            "Wrath of the Primal Behemoth",
        ),
    },
    "world_05": {
        "floor": 5,
        "city_name": "Duskveil Abbey",
        "city_y": 70,
        "arena_y": 70,
        "arena_z": 860,
        "arena_radius": 55,
        "min_level": 31,
        "unlock_next_level": 37,
        "mat_a": "mat_floor_09",
        "mat_b": "mat_floor_10",
        "stone_id": "stone_t5",
        "quest_giver": "Abbess Seraphina",
        "blacksmith": "Relic Smith Corvus",
        "merchant": "Lantern Peddler Nyx",
        "gatekeeper": "Belfry Watcher Malrik",
        "zones": ("Bell-Toll Graveyard (East)", "Shrouded Old Quarter (West)", "Cursed Grand Cathedral (North)"),
        "main_titles": (
            "Candle in the Mist",
            "Toll of the Restless",
            "Full Sentinel Ward",
            "Four Wardens of the Nave",
            "Oracle of the Veiled Prophet",
        ),
    },
    "world_06": {
        "floor": 6,
        "city_name": "Scalewatch Bastion",
        "city_y": 80,
        "arena_y": 82,
        "arena_z": 880,
        "arena_radius": 65,
        "min_level": 38,
        "unlock_next_level": 45,
        "mat_a": "mat_floor_11",
        "mat_b": "mat_floor_12",
        "stone_id": "stone_t6",
        "quest_giver": "Dragonknight Vaelor",
        "blacksmith": "Obsidian Smith Ignis",
        "merchant": "Scale Trader Kael",
        "gatekeeper": "Wyrmgate Commander",
        "zones": ("Lava Slopes (East)", "Elemental Spire Cliffs (West)", "Valley of Four Elements (North)"),
        "main_titles": (
            "Hymn of Obsidian",
            "Tempest of Four Elements",
            "Forging for Legends",
            "Subduing the Draconic Guard",
            "Ignarion the Crimson Lord",
        ),
    },
    "world_07": {
        "floor": 7,
        "city_name": "Solis Sanctum",
        "city_y": 108,
        "arena_y": 110,
        "arena_z": 900,
        "arena_radius": 75,
        "min_level": 46,
        "unlock_next_level": 50,
        "mat_a": "mat_floor_13",
        "mat_b": "mat_floor_14",
        "stone_id": "stone_t6",  # Per KS proposal: T7 stone is fusion-only (5x T6 -> T7)
        "quest_giver": "Herald Solis",
        "blacksmith": "Astral Artificer Aurel",
        "merchant": "Starlight Broker Lyriel",
        "gatekeeper": "Archon of the Spire",
        "zones": ("Starlight Isles (East)", "Shattered Observatory (West)", "Zodiac Ring (North)"),
        "main_titles": (
            "Threshold of the Astral",
            "Fractured Radiance",
            "Ascension to Tier 7",
            "Court of the Zodiac",
            "Aetherion, the First Awakening",
        ),
    },
}

# 1. Build m4_worlds_regions.yml
worlds_regions = {
    "schema_version": "m4_worlds_v1",
    "hub": {
        "world_id": "world_nexus",
        "display_name": "The Nexus",
        "safe_zone": True,
        "pvp_enabled": False,
        "mob_spawn_enabled": False,
        "spawn_point": {"x": 0, "y": 100, "z": 0},
        "radius_blocks": 80,
        "services": [
            "character_creation_sanctuary",
            "seven_floor_portal_plaza",
            "auction_house",
            "six_faction_hall",
            "divine_relic_altar",
            "eternal_nexus_finale_gate",
        ],
    },
    "worlds": {},
}

# 2. Build m4_npcs_cities.yml
npcs_cities = {
    "schema_version": "m4_npcs_v1",
    "hub_npcs": [
        {"id": "npc_nexus_guide", "name": "Keeper of the Mark", "role": "TUTORIAL_GUIDE", "world": "world_nexus", "pos": [0, 100, -10]},
        {"id": "npc_nexus_blacksmith", "name": "Grand Blacksmith Orin", "role": "BLACKSMITH", "command": "/ashen blacksmith", "world": "world_nexus", "pos": [22, 100, -8]},
        {"id": "npc_nexus_auctioneer", "name": "Auctioneer Valen", "role": "AUCTION_HOUSE", "command": "/ah", "world": "world_nexus", "pos": [-22, 100, -8]},
        {"id": "npc_nexus_faction_envoy", "name": "Council Envoy", "role": "FACTION_HUB", "world": "world_nexus", "pos": [0, 100, 24]},
        {"id": "npc_nexus_relic_keeper", "name": "Chronicle Archivist", "role": "RELIC_ALTAR", "world": "world_nexus", "pos": [0, 100, -32]},
        {"id": "npc_nexus_portal_master", "name": "Tower Wayfarer", "role": "PORTAL_MASTER", "world": "world_nexus", "pos": [0, 100, 38]},
        {"id": "npc_nexus_guild_registrar", "name": "Guild Registrar Mara", "role": "GUILD_VAULT", "world": "world_nexus", "pos": [-18, 100, 18]},
    ],
    "city_npcs": {},
}

# 3. Build m4_quests_progression.yml
quests_prog = {
    "schema_version": "m4_quests_v1",
    "floor_unlock_contract": {
        "required_gates": ["LEVEL", "MAIN_QUEST_PRE_BOSS", "WORLD_GUARDIAN_KILL", "FLOOR_SEAL"],
        "party_max_size": 5,
        "solo_allowed": True,
        "dynamic_boss_scaling": {
            1: {"hp_mult": 1.00, "dmg_mult": 1.00, "extra_aoe": False, "summons": False},
            2: {"hp_mult": 1.65, "dmg_mult": 1.15, "extra_aoe": False, "summons": False},
            3: {"hp_mult": 2.30, "dmg_mult": 1.30, "extra_aoe": True, "summons": True},
            4: {"hp_mult": 2.95, "dmg_mult": 1.45, "extra_aoe": True, "summons": True},
            5: {"hp_mult": 3.60, "dmg_mult": 1.60, "extra_aoe": True, "summons": True},
        },
        "anti_farm_loot_multipliers": {
            "player_higher_gt_10": 0.05,
            "player_higher_6_to_10": 0.25,
            "player_higher_1_to_5": 0.70,
            "equal_level": 1.00,
            "mob_higher_5_to_10": 1.10,
        },
    },
    "floors": {},
    "racial_quests": [
        {"id": "q_race_human", "race": "human", "world": "world_01", "title": "Oath of Dawnwatch", "min_level": 5, "reward_gold": 400},
        {"id": "q_race_high_elf", "race": "high_elf", "world": "world_02", "title": "Dew of Eternity", "min_level": 12, "reward_gold": 750},
        {"id": "q_race_dwarf", "race": "dwarf", "world": "world_03", "title": "Hammer of Khaz Drumm", "min_level": 19, "reward_gold": 1200},
        {"id": "q_race_beastfolk", "race": "beastfolk", "world": "world_04", "title": "Roar of the Alpha", "min_level": 26, "reward_gold": 1800},
        {"id": "q_race_umbrakin", "race": "umbrakin", "world": "world_05", "title": "Unbound Shadow", "min_level": 33, "reward_gold": 2500},
        {"id": "q_race_drakari", "race": "drakari", "world": "world_06", "title": "Bloodline of Ignar", "min_level": 40, "reward_gold": 3500},
        {"id": "q_race_seraphim", "race": "seraphim", "world": "world_07", "title": "Memory of Broken Wings", "min_level": 47, "reward_gold": 5000},
    ],
    "factions": [
        {"id": "dawn_covenant", "name": "The Dawn Covenant", "unlock_level": 20, "aligned_ending": "ending_01_eternal_seal"},
        {"id": "verdant_circle", "name": "The Verdant Circle", "unlock_level": 20, "aligned_ending": "ending_01_eternal_seal"},
        {"id": "ashen_choir", "name": "The Ashen Choir", "unlock_level": 20, "aligned_ending": "ending_02_shattered_rebirth"},
        {"id": "arcane_conclave", "name": "The Arcane Conclave", "unlock_level": 20, "aligned_ending": "ending_03_divine_ascension"},
        {"id": "dragon_throne", "name": "The Dragon Throne", "unlock_level": 20, "aligned_ending": "ending_03_divine_ascension"},
        {"id": "veiled_order", "name": "The Veiled Order", "unlock_level": 20, "aligned_ending": "ending_04_mortal_freedom"},
    ],
    "server_endings": [
        {"id": "ending_01_eternal_seal", "title": "Eternal Seal", "factions": ["dawn_covenant", "verdant_circle"], "world_effect": "server_defense_regen_blessing"},
        {"id": "ending_02_shattered_rebirth", "title": "Shattered Rebirth", "factions": ["ashen_choir"], "world_effect": "ashen_hardcore_stone_surge"},
        {"id": "ending_03_divine_ascension", "title": "Divine Ascension", "factions": ["arcane_conclave", "dragon_throne"], "world_effect": "server_elemental_power_blessing"},
        {"id": "ending_04_mortal_freedom", "title": "Mortal Freedom", "factions": ["veiled_order"], "world_effect": "unlock_endless_tower_mode"},
    ],
}

total_assigned_mobs = 0
for wid, w in spawn_data["worlds"].items():
    meta = WORLD_META[wid]
    assert meta["mat_a"] in valid_materials, f"Invalid mat_a {meta['mat_a']}"
    assert meta["mat_b"] in valid_materials, f"Invalid mat_b {meta['mat_b']}"
    assert meta["stone_id"] in valid_stones, f"Invalid stone {meta['stone_id']}"

    normals = w["dynamic_spawn"]["pools"]["NORMAL"]
    elites = w["dynamic_spawn"]["pools"]["ELITE"]
    minibosses = w["dynamic_spawn"]["pools"]["MINI_BOSS"]
    guardian = w["world_guardian_arena"]["mob_id"]
    seal = w["world_guardian_arena"]["rewards_floor_seal"]
    relic = w["world_guardian_arena"]["rewards_divine_relic"]

    z_east, z_west, z_north = meta["zones"]
    cy = meta["city_y"]

    worlds_regions["worlds"][wid] = {
        "floor": meta["floor"],
        "display_name": w["world_name"],
        "theme": w["theme"],
        "recommended_level": w["recommended_level"],
        "world_border_size": 2000,
        "canonical_materials": [meta["mat_a"], meta["mat_b"]],
        "canonical_drop_stone": meta["stone_id"],
        "safe_city": {
            "name": meta["city_name"],
            "center": [0, cy, 0],
            "radius_blocks": w["safe_zone_radius_blocks"],
            "no_spawn": True,
            "pvp_enabled": False,
            "aggro_reset_radius": 125,
        },
        "wild_regions": [
            {
                "id": f"{wid}_zone_east",
                "name": z_east,
                "ring_blocks": [140, 500],
                "sector": "EAST",
                "normal_pool": normals[:6],
            },
            {
                "id": f"{wid}_zone_west",
                "name": z_west,
                "ring_blocks": [140, 540],
                "sector": "WEST",
                "normal_pool": normals[6:],
            },
            {
                "id": f"{wid}_zone_north",
                "name": z_north,
                "ring_blocks": [520, 860],
                "sector": "NORTH",
                "elite_pool": elites,
                "mini_boss_pool": minibosses,
                "mini_boss_lairs": [
                    {"mob_id": minibosses[0], "pos": [-420, cy, -620]},
                    {"mob_id": minibosses[1], "pos": [380, cy, -650]},
                    {"mob_id": minibosses[2], "pos": [-640, cy, 120]},
                    {"mob_id": minibosses[3], "pos": [640, cy, 140]},
                ],
            },
        ],
        "guardian_sanctum": {
            "id": f"{wid}_guardian_arena",
            "center": [0, meta["arena_y"], meta["arena_z"]],
            "radius_blocks": meta["arena_radius"],
            "boss_mob_id": guardian,
            "challenge_key_id": f"challenge_key_{wid}",
            "rewards_floor_seal": seal,
            "rewards_divine_relic": relic,
        },
    }
    total_assigned_mobs += len(normals) + len(elites) + len(minibosses) + 1

    npcs_cities["city_npcs"][wid] = [
        {"id": f"npc_{wid}_waystone", "name": f"{meta['city_name']} Waystone", "role": "WAYSTONE_PORTAL", "pos": [0, cy, 0]},
        {"id": f"npc_{wid}_blacksmith", "name": meta["blacksmith"], "role": "BLACKSMITH", "command": "/ashen blacksmith", "pos": [32, cy, -18]},
        {"id": f"npc_{wid}_quest", "name": meta["quest_giver"], "role": "MAIN_QUEST_GIVER", "pos": [-32, cy, -18]},
        {"id": f"npc_{wid}_merchant", "name": meta["merchant"], "role": "MERCHANT", "pos": [28, cy, 26]},
        {"id": f"npc_{wid}_vault", "name": f"{meta['city_name']} Quartermaster", "role": "GUILD_VAULT", "pos": [-28, cy, 26]},
        {"id": f"npc_{wid}_gatekeeper", "name": meta["gatekeeper"], "role": "BOSS_GATEKEEPER", "pos": [0, cy, 92]},
    ]

    t1, t2, t3, t4, t5 = meta["main_titles"]
    fl = meta["floor"]
    gold_base = 150 * fl
    quests_prog["floors"][wid] = {
        "floor": fl,
        "unlock_next_world": f"world_0{fl+1}" if fl < 7 else "eternal_nexus_finale",
        "unlock_required_level": meta["unlock_next_level"],
        "unlock_required_seal": seal,
        "unlock_required_relic": relic,
        "main_quests": [
            {
                "id": f"q_{wid}_01",
                "step": 1,
                "title": t1,
                "giver_npc": f"npc_{wid}_quest",
                "type": "TALK_AND_PREPARE",
                "reward_gold": gold_base,
            },
            {
                "id": f"q_{wid}_02",
                "step": 2,
                "title": t2,
                "giver_npc": f"npc_{wid}_quest",
                "type": "SLAY_AND_GATHER",
                "target_mobs": normals[:4],
                "slay_count": 6 + fl * 2,
                "gather_materials": {meta["mat_a"]: 4, meta["mat_b"]: 2},
                "reward_gold": gold_base * 2,
                "reward_stones": {meta["stone_id"]: 2},
            },
            {
                "id": f"q_{wid}_03",
                "step": 3,
                "title": t3,
                "giver_npc": f"npc_{wid}_blacksmith",
                "type": "BLACKSMITH_MILESTONE",
                "target_tier": f"T{min(fl + 1, 7)}",
                "reward_gold": gold_base * 2,
                "reward_stones": {meta["stone_id"]: 2},
            },
            {
                "id": f"q_{wid}_04",
                "step": 4,
                "title": t4,
                "giver_npc": f"npc_{wid}_gatekeeper",
                "type": "ELITE_AND_MINIBOSS_HUNT",
                "target_elites": elites[:3],
                "elite_count": min(2 + (fl // 2), 5),
                "target_mini_bosses": minibosses,
                "mini_boss_count": 1 if fl < 7 else 2,
                "reward_gold": gold_base * 3,
                "reward_item": f"challenge_key_{wid}",
            },
            {
                "id": f"q_{wid}_05",
                "step": 5,
                "title": t5,
                "giver_npc": f"npc_{wid}_gatekeeper",
                "type": "WORLD_GUARDIAN_BOSS",
                "requires_item": f"challenge_key_{wid}",
                "target_boss": guardian,
                "reward_gold": gold_base * 5,
                "reward_floor_seal": seal,
                "reward_divine_relic": relic,
            },
        ],
    }

assert total_assigned_mobs == 161, f"Expected 161 assigned mobs, got {total_assigned_mobs}"

(OUT_DIR / "m4_worlds_regions.yml").write_text(
    yaml.safe_dump(worlds_regions, sort_keys=False, allow_unicode=True), encoding="utf-8"
)
(OUT_DIR / "m4_npcs_cities.yml").write_text(
    yaml.safe_dump(npcs_cities, sort_keys=False, allow_unicode=True), encoding="utf-8"
)
(OUT_DIR / "m4_quests_progression.yml").write_text(
    yaml.safe_dump(quests_prog, sort_keys=False, allow_unicode=True), encoding="utf-8"
)

# Round-trip YAML validation
w_chk = yaml.safe_load((OUT_DIR / "m4_worlds_regions.yml").read_text(encoding="utf-8"))
n_chk = yaml.safe_load((OUT_DIR / "m4_npcs_cities.yml").read_text(encoding="utf-8"))
q_chk = yaml.safe_load((OUT_DIR / "m4_quests_progression.yml").read_text(encoding="utf-8"))

total_npcs = len(n_chk["hub_npcs"]) + sum(len(v) for v in n_chk["city_npcs"].values())
total_main_q = sum(len(f["main_quests"]) for f in q_chk["floors"].values())
print(
    f"VALIDATED_OK | worlds={len(w_chk['worlds'])} | assigned_mobs={total_assigned_mobs}/161 "
    f"| npcs={total_npcs} | main_quests={total_main_q} | racial_quests={len(q_chk['racial_quests'])} "
    f"| factions={len(q_chk['factions'])} | endings={len(q_chk['server_endings'])}"
)
