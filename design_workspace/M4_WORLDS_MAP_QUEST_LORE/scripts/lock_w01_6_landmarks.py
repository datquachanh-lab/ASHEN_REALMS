#!/usr/bin/env python3
"""
Lock the 6 AAA pre-built landmarks of World 01 (Valthera) into M4 YAML configs
and cross-verify 23/23 Valthera mob coverage against m4_spawn_rules.yml.
"""
import yaml
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
CFG = REPO / "design_workspace" / "M4_WORLDS_MAP_QUEST_LORE" / "config"
SPAWN = yaml.safe_load((REPO / "asset_workspace" / "m4_mobs" / "config" / "m4_spawn_rules.yml").read_text(encoding="utf-8"))

w1_spawn = SPAWN["worlds"]["world_01"]
valid_w1_mobs = set(
    w1_spawn["dynamic_spawn"]["pools"]["NORMAL"]
    + w1_spawn["dynamic_spawn"]["pools"]["ELITE"]
    + w1_spawn["dynamic_spawn"]["pools"]["MINI_BOSS"]
    + [w1_spawn["world_guardian_arena"]["mob_id"]]
)

# 1) m4_worlds_regions.yml
wr_p = CFG / "m4_worlds_regions.yml"
wr = yaml.safe_load(wr_p.read_text(encoding="utf-8"))
w1 = wr["worlds"]["world_01"]
w1["base_map_source"] = "CurseForge: Fantasy Medieval City 1.21.4 (Silveran666, File 7375330) + ashen_w01_valthera_overlay V6"
w1["status"] = "OWNER_LOCKED_W01_VERTICAL_SLICE"
w1["bridges_and_highways"] = [
    {
        "id": "bridge_north_bay",
        "name": "Grand North Bay Stone-Arch Bridge",
        "from": [95, 65, 134],
        "via_gate": [95, 65, 80],
        "to": [95, 65, -26],
        "connects": "Dawnwatch Citadel -> North Gate -> Desert Harbor & Sailing Ship (Landmark #1)",
    },
    {
        "id": "highway_south_sanctum",
        "name": "Valthera Royal Highway (A* Walkable, |dy|<=1)",
        "from": [96, 66, 276],
        "to": [480, 64, 424],
        "connects": "Dawnwatch South Gate -> Fallen Guardian Gothic Boss Sanctum",
    },
]
w1["landmarks"] = [
    {
        "id": "w01_landmark_01_desert_harbor",
        "name": "Desert Harbor & Pirate Galleon (Occupied Trade Port)",
        "zone_role": "ZONE_1A_PORT_COMBAT",
        "recommended_level": "2-4",
        "pvp_enabled": False,
        "access": "Cross Grand North Bay Bridge (z=134 -> z=-26)",
        "normal_pool": ["valthera_starving_brigand", "valthera_fallen_militia", "valthera_ash_boar", "valthera_ashen_wolf"],
        "elite_pool": ["valthera_mercenary_halberdier"],
        "mini_boss": "valthera_gilded_warhound",
        "unlocks_feature": "Fast-Travel Harbor Ferryman & Mat Floor 01 Port Crates",
    },
    {
        "id": "w01_landmark_02_crimson_gothic_castle",
        "name": "Crimson Gothic Castle & Windmill Fields (Ashen Cult Stronghold)",
        "zone_role": "OPEN_WORLD_DUNGEON",
        "recommended_level": "6-8",
        "pvp_enabled": False,
        "normal_pool": ["valthera_ash_cultist", "valthera_hollow_archer", "valthera_timber_bear"],
        "elite_pool": ["valthera_hollow_sharpshooter", "valthera_briar_stalker"],
        "mini_boss": "valthera_crimson_executioner",
        "key_drop": "challenge_key_world_01_fragment_a",
    },
    {
        "id": "w01_landmark_03_waterfall_observatory",
        "name": "Waterfall Cliff City & Crystal Observatory (Runic Ruins)",
        "zone_role": "ZONE_1C_ELITE_HIGHLANDS",
        "recommended_level": "5-7",
        "pvp_enabled": False,
        "normal_pool": ["valthera_pebble_golem", "valthera_moss_crawler"],
        "elite_pool": ["valthera_runic_warden_corrupt", "valthera_oathbreaker_knight", "valthera_moss_sentinel"],
        "mini_boss": "valthera_wardstone_colossus",
        "key_drop": "challenge_key_world_01_fragment_b",
        "lore_poi": "Crystal Observatory Summit Lore Chest",
    },
    {
        "id": "w01_landmark_04_cherry_blossom_palace",
        "name": "Cherry Blossom Palace (Verdant Sanctuary Outpost)",
        "zone_role": "SECONDARY_SANCTUARY_OUTPOST",
        "recommended_level": "1-8",
        "no_spawn": True,
        "pvp_enabled": False,
        "services": ["Alchemist Herbal Annex", "The Verdant Circle Emissary", "1v1 Soulslike Duel Shrine"],
    },
    {
        "id": "w01_landmark_05_skyward_rift_islands",
        "name": "Arcane Spire & Floating Sky Airship Islands (Skyward Rift)",
        "zone_role": "SECRET_WORLD_EVENT_ZONE",
        "recommended_level": "6-8",
        "access": "Arcane Teleporter Pad at Purple Magic Tower base (Lv. 6+)",
        "mini_boss": "valthera_armored_warbear",
        "rewards": "Sky Treasure Chests (stone_t1 bonus) + Floor 2 Sylvaris Ascension Gate",
    },
    {
        "id": "w01_landmark_06_old_graveyard",
        "name": "Dawnwatch Old Stone Graveyard (Starter Combat Grounds)",
        "zone_role": "ZONE_1B_STARTER_TRAINING",
        "recommended_level": "1-2",
        "approx_center": [65, 66, 165],
        "normal_pool": ["valthera_rusted_rat", "valthera_scavenger_crow", "valthera_rotting_hound"],
    },
]

covered = set()
for lm in w1["landmarks"]:
    for m in lm.get("normal_pool", []) + lm.get("elite_pool", []):
        assert m in valid_w1_mobs, f"Unknown mob {m}"
        covered.add(m)
    if "mini_boss" in lm:
        assert lm["mini_boss"] in valid_w1_mobs, f"Unknown mini_boss {lm['mini_boss']}"
        covered.add(lm["mini_boss"])
covered.add(w1["guardian_sanctum"]["boss_mob_id"])
assert covered == valid_w1_mobs, f"Missing mobs: {valid_w1_mobs - covered}"
wr_p.write_text(yaml.safe_dump(wr, sort_keys=False, allow_unicode=True), encoding="utf-8")

# 2) m4_npcs_cities.yml (12 Dawnwatch + 3 Landmark Outpost NPCs = 15 W01 NPCs)
nc_p = CFG / "m4_npcs_cities.yml"
nc = yaml.safe_load(nc_p.read_text(encoding="utf-8"))
existing_ids = {n["id"] for n in nc["city_npcs"]["world_01"]}
outpost_npcs = [
    {"id": "npc_world_01_harbor_ferryman", "name": "Ferryman Corin", "role": "FAST_TRAVEL_HARBOR", "landmark": "w01_landmark_01_desert_harbor", "pos": [95, 65, -24]},
    {"id": "npc_world_01_verdant_envoy", "name": "Sylvan Envoy Thalia", "role": "FACTION_VERDANT_CIRCLE_OUTPOST", "landmark": "w01_landmark_04_cherry_blossom_palace"},
    {"id": "npc_world_01_duel_master", "name": "Blademaster Ren", "role": "DUEL_SHRINE_TRAINER", "landmark": "w01_landmark_04_cherry_blossom_palace"},
]
for npc in outpost_npcs:
    if npc["id"] not in existing_ids:
        nc["city_npcs"]["world_01"].append(npc)
nc_p.write_text(yaml.safe_dump(nc, sort_keys=False, allow_unicode=True), encoding="utf-8")

# 3) m4_quests_progression.yml (6 Landmark Quests)
qp_p = CFG / "m4_quests_progression.yml"
qp = yaml.safe_load(qp_p.read_text(encoding="utf-8"))
qp["floors"]["world_01"]["landmark_quests"] = [
    {
        "id": "q_w01_lm01_harbor_liberation",
        "landmark": "w01_landmark_01_desert_harbor",
        "title": "Liberation of the North Bay Port",
        "giver_npc": "npc_world_01_harbor_ferryman",
        "objective": "Cross the Grand North Bay Bridge, defeat 8 brigands/militia and Mini Boss valthera_gilded_warhound",
        "reward_gold": 450,
        "reward_materials": {"mat_floor_01": 6},
        "unlocks": "Fast-Travel Harbor Ferryman",
    },
    {
        "id": "q_w01_lm02_crimson_stronghold",
        "landmark": "w01_landmark_02_crimson_gothic_castle",
        "title": "Purge the Ashen Cult Stronghold",
        "giver_npc": "npc_world_01_quest",
        "objective": "Infiltrate Crimson Gothic Castle, slay 2 Elites and Mini Boss valthera_crimson_executioner",
        "reward_gold": 650,
        "reward_item": "challenge_key_world_01_fragment_a",
    },
    {
        "id": "q_w01_lm03_waterfall_observatory",
        "landmark": "w01_landmark_03_waterfall_observatory",
        "title": "Secrets of the Crystal Observatory",
        "giver_npc": "npc_world_01_lorekeeper",
        "objective": "Defeat Mini Boss valthera_wardstone_colossus beneath the waterfall and inspect the Observatory Summit Lore Chest",
        "reward_gold": 650,
        "reward_item": "challenge_key_world_01_fragment_b",
        "reward_stones": {"stone_t1": 2},
    },
    {
        "id": "q_w01_lm04_cherry_blossom_sanctuary",
        "landmark": "w01_landmark_04_cherry_blossom_palace",
        "title": "Petals of the Verdant Circle",
        "giver_npc": "npc_world_01_verdant_envoy",
        "objective": "Visit Cherry Blossom Palace, complete 1 Duel Shrine trial with Blademaster Ren & deliver herbs to Alchemist Vespera",
        "reward_gold": 380,
        "reward_note": "Grants +150 Verdant Circle Faction Reputation & Tonic Discount",
    },
    {
        "id": "q_w01_lm05_skyward_rift",
        "landmark": "w01_landmark_05_skyward_rift_islands",
        "title": "Echoes Above the Clouds (Secret World Event)",
        "giver_npc": "npc_world_01_scout",
        "min_level": 6,
        "objective": "Activate the Purple Arcane Spire teleporter, defeat valthera_armored_warbear on the Sky Airship Islands & claim the Sky Chest",
        "reward_gold": 800,
        "reward_stones": {"stone_t1": 4},
    },
    {
        "id": "q_w01_lm06_graveyard_first_blood",
        "landmark": "w01_landmark_06_old_graveyard",
        "title": "First Blood at Dawnwatch Graveyard",
        "giver_npc": "npc_world_01_trainer",
        "objective": "Clear 6 starter mobs (rusted_rat / scavenger_crow / rotting_hound) at the Old Stone Graveyard",
        "reward_gold": 180,
        "reward_materials": {"mat_floor_01": 3, "mat_floor_02": 2},
    },
]
qp_p.write_text(yaml.safe_dump(qp, sort_keys=False, allow_unicode=True), encoding="utf-8")

w1_npc_cnt = len(nc["city_npcs"]["world_01"])
print(f"W01_6_LANDMARKS_LOCKED_OK | mobs_covered={len(covered)}/23 | w01_npcs={w1_npc_cnt} | landmark_quests=6")
