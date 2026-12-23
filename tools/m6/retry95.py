"""Read a closed arrival94 fixture. Conditional benchmark only, no RNG replay."""
import json
import sqlite3
import sys
from pathlib import Path

import yaml


def multiplier(delta, rules):
    for rule in rules:
        above = "player_above_mob_min" in rule
        prefix = "player_above_mob_" if above else "mob_above_player_"
        if rule[prefix+"min"] <= (delta if above else -delta) <= rule.get(prefix+"max", 999):
            return rule["loot_multiplier"]
    return 1


def report(path, config):
    if not path.is_file() or any(Path(str(path)+ext).exists() for ext in ("-wal", "-journal")):
        raise ValueError("Use a closed, checkpointed fixture")
    world = yaml.safe_load((config/"valthera.yml").read_text(encoding="utf8"))
    species = yaml.safe_load((config/"valthera_balance.yml").read_text(encoding="utf8"))["species"]
    db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)
    try:
        records = [(a, json.loads(p)) for a, p in db.execute(
            "SELECT action,payload_json FROM item_tx_ledger ORDER BY rowid")]
    finally:
        db.close()
    first, second = [i for i, (a, _) in enumerate(records) if a == "TIER_UPGRADE"]
    if records[first][1]["succeeded"] or not records[second][1]["succeeded"]:
        raise ValueError("Expected one miss then a success")
    zero, one, mean, reduced = 1., 0., 0., 0
    drops = []
    kills = records[first+1:second]
    for n, (action, row) in enumerate(kills, 1):
        if action != "VALTHERA_MATERIALS_V1":
            raise ValueError(action)
        k = row["kill"]
        mob = k["mob"]
        factor = multiplier(k["playerLevel"]-k["level"], world["rules"]["anti_farm_level_diff_multipliers"])
        reduced += int(factor < 1)
        p = min(1., species[mob]["stone_t1"]*factor/100)
        table = world["mobs"][mob]["loot_table_id"]
        roll, = [d for d in world["loot"][table]["rolls"] if d["item"] == "stone_t1"]
        if roll["min_qty"] != 1 or roll["max_qty"] < 1:
            raise ValueError(table)
        # P(total = 1) includes only a single one-unit roll, even for elites.
        one = one*(1-p) + zero*p/roll["max_qty"]
        zero *= 1-p
        mean += p*(1+roll["max_qty"])/2
        if row["materials"].get("stone_t1"):
            drops.append([n, row["materials"]["stone_t1"]])
    return dict(kills=len(kills), reduced_rate_kills=reduced, drops=drops,
                fixed_sequence_expected_units=round(mean, 5),
                fixed_sequence_probability_below_two=round(zero+one, 7))


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1]), Path(sys.argv[2])), indent=2))
