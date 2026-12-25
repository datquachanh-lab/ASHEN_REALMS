package com.ashenrealms.rpg.database;

import java.sql.*;
import java.util.List;

/** Runner owns the only transaction. Never infer a legacy item's generation from today's player. */
public final class V4CharacterIdentityMigration implements DatabaseMigration {
    @Override public int getVersion() { return 4; }
    @Override public String getDescription() { return "Character identity and generation-scoped ownership"; }

    @Override public void migrate(Connection c) throws SQLException {
        try (Statement s=c.createStatement()) {
            s.execute("ALTER TABLE players ADD COLUMN gender TEXT CHECK(gender IN ('MALE','FEMALE'))");
            s.execute("CREATE TABLE character_generations(uuid TEXT PRIMARY KEY NOT NULL, generation_id INTEGER NOT NULL CHECK(typeof(generation_id)='integer' AND generation_id>0))");
            s.execute("INSERT INTO character_generations SELECT uuid,1 FROM players");
            s.execute("CREATE VIEW active_characters AS SELECT p.uuid,g.generation_id FROM players p JOIN character_generations g ON p.uuid=g.uuid");
            for (String table : List.of("item_instances","item_tx_ledger")) {
                s.execute("ALTER TABLE "+table+" ADD COLUMN owner_generation_id INTEGER CHECK(owner_generation_id>0)");
                s.execute("CREATE INDEX idx_"+table+"_generation ON "+table+"(owner_uuid,owner_generation_id)");
            }
            s.execute("ALTER TABLE item_tx_ledger ADD COLUMN delivery_attempt TEXT");
            s.execute("ALTER TABLE item_tx_ledger ADD COLUMN request_key TEXT");
            // Keep every legacy balance under its original key, outside the spendable namespace.
            partition(s,"material_balances","material_id TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>=0)",",material_id");
            partition(s,"pity_state","target_tier INTEGER NOT NULL CHECK(target_tier BETWEEN 2 AND 7), fail_count INTEGER NOT NULL CHECK(fail_count>=0)",",target_tier");
            partition(s,"durability_death_ledger","last_death_id INTEGER NOT NULL CHECK(last_death_id>=0)","");
            s.execute("CREATE TABLE reset_holds(uuid TEXT PRIMARY KEY NOT NULL, generation_id INTEGER NOT NULL CHECK(generation_id>0))");
            for (String trigger : guards()) s.execute(trigger);
            verify(c);
        }
    }

    private static void partition(Statement s,String table,String data,String key) throws SQLException {
        s.execute("ALTER TABLE "+table+" RENAME TO legacy_"+table);
        s.execute("CREATE TABLE "+table+"(owner_uuid TEXT NOT NULL,owner_generation_id INTEGER NOT NULL CHECK(owner_generation_id>0),"
                +data+",updated_at INTEGER NOT NULL,PRIMARY KEY(owner_uuid,owner_generation_id"+key+"))");
    }

    private static List<String> guards() {
        var sql = new java.util.ArrayList<String>();
        for (String table : List.of("players","character_resources","player_floors","player_equipment",
                "item_instances","item_tx_ledger","material_balances","pity_state","durability_death_ledger")) {
            String col = table.equals("players") || table.equals("player_floors") || table.equals("character_resources")
                    ? "uuid" : "owner_uuid";
            boolean owned = col.equals("owner_uuid") && !table.equals("player_equipment");
            for (String event : List.of("INSERT","UPDATE","DELETE")) {
                boolean delete = event.equals("DELETE");
                String row = delete ? "OLD." : "NEW.";
                String id = row+col;
                String constraint = "g.uuid="+id+" AND g.generation_id=ashen_expected("+id+")";
                if (owned) constraint += " AND g.generation_id="+row+"owner_generation_id";
                if (table.equals("player_equipment") && !delete)
                    constraint += " AND EXISTS(SELECT 1 FROM item_instances i WHERE i.instance_id=NEW.instance_id AND i.owner_uuid=g.uuid AND i.owner_generation_id=g.generation_id)";
                if (event.equals("UPDATE")) {
                    constraint += " AND OLD."+col+"=NEW."+col;
                    if (owned) constraint += " AND OLD.owner_generation_id=NEW.owner_generation_id";
                }
                // During an FK cascade the parent is already absent but its counter remains.
                String source = table.equals("players") || delete ? "character_generations" : "active_characters";
                sql.add("CREATE TRIGGER guard_"+table+"_"+event+" BEFORE "+event+" ON "+table+
                        " WHEN NOT EXISTS(SELECT 1 FROM "+source+" g WHERE "+constraint+
                        ") BEGIN SELECT RAISE(ABORT,'unverified character generation'); END");
            }
        }
        sql.add("""
            CREATE TRIGGER guard_player_reset BEFORE DELETE ON players WHEN
              ashen_reset(OLD.uuid)<>1 OR
              EXISTS(SELECT 1 FROM item_instances WHERE owner_uuid=OLD.uuid)
              OR EXISTS(SELECT 1 FROM auction_listings WHERE seller_uuid=OLD.uuid)
              OR EXISTS(SELECT 1 FROM player_equipment WHERE owner_uuid=OLD.uuid)
              OR EXISTS(SELECT 1 FROM item_tx_ledger WHERE owner_uuid=OLD.uuid
                AND (owner_generation_id IS NULL OR action='CRAFT_T1' OR delivery_attempt IS NOT NULL
                     OR state='COMMITTED_PENDING_DELIVERY'))
              OR EXISTS(SELECT 1 FROM legacy_material_balances WHERE owner_uuid=OLD.uuid)
              OR EXISTS(SELECT 1 FROM legacy_pity_state WHERE owner_uuid=OLD.uuid)
              OR EXISTS(SELECT 1 FROM legacy_durability_death_ledger WHERE owner_uuid=OLD.uuid)
            BEGIN SELECT RAISE(ABORT,'reset blocked: unresolved RPG ownership'); END
            """);
        for (String table : List.of("legacy_material_balances","legacy_pity_state","legacy_durability_death_ledger")) {
            for (String event : List.of("INSERT","UPDATE","DELETE"))
                sql.add("CREATE TRIGGER guard_"+table+"_"+event+" BEFORE "+event+" ON "+table+
                        " BEGIN SELECT RAISE(ABORT,'legacy data is read only'); END");
        }
        for (String table : List.of("item_instances","item_tx_ledger")) {
            String key=table.equals("item_instances") ? "instance_id" : "tx_id";
            sql.add("CREATE TRIGGER guard_"+table+"_legacy BEFORE INSERT ON "+table+
                    " WHEN EXISTS(SELECT 1 FROM "+table+" WHERE "+key+"=NEW."+key+" AND owner_generation_id IS NULL)"+
                    " BEGIN SELECT RAISE(ABORT,'legacy identifier reserved'); END");
        }
        for (String event : List.of("DELETE","UPDATE")) {
            sql.add("CREATE TRIGGER guard_old_slot_"+event+" BEFORE "+event+" ON player_equipment"+
                    " WHEN NOT EXISTS(SELECT 1 FROM item_instances i WHERE i.instance_id=OLD.instance_id"+
                    " AND i.owner_uuid=OLD.owner_uuid AND i.owner_generation_id=ashen_expected(OLD.owner_uuid))"+
                    " BEGIN SELECT RAISE(ABORT,'unverified original slot'); END");
        }
        sql.add("CREATE TRIGGER guard_replaced_player BEFORE INSERT ON players"+
                " WHEN EXISTS(SELECT 1 FROM players WHERE uuid=NEW.uuid)"+
                " BEGIN SELECT RAISE(ABORT,'cannot replace a profile'); END");
        return sql;
    }

    static void verify(Connection c) throws SQLException {
        // Compare definitions, not just trigger count. sqlite_master omits trailing whitespace.
        try (var s=c.createStatement(); var r=s.executeQuery(
                "SELECT sql FROM sqlite_master WHERE type='trigger' AND name GLOB 'guard_*'")) {
            var expected = new java.util.HashSet<String>();
            guards().forEach(sql -> expected.add(sql.strip()));
            while (r.next()) {
                if (!expected.remove(r.getString(1).strip())) throw new SQLException("Unexpected generation trigger");
            }
            if (!expected.isEmpty()) throw new SQLException("Missing generation trigger");
        }
        try (var s=c.createStatement()) {
            for (String projection : List.of("uuid,gender FROM players", "uuid,generation_id FROM reset_holds",
                    "owner_uuid,owner_generation_id,instance_id,revision FROM item_instances",
                    "owner_uuid,owner_generation_id,request_key,delivery_attempt,state,payload_hash FROM item_tx_ledger",
                    "owner_uuid,owner_generation_id,material_id,quantity FROM material_balances",
                    "owner_uuid,owner_generation_id,target_tier,fail_count FROM pity_state",
                    "owner_uuid,owner_generation_id,last_death_id FROM durability_death_ledger")) {
                s.executeQuery("SELECT "+projection+" LIMIT 0").close();
            }
            for (var entry : java.util.Map.of(
                    "character_generations","uuid",
                    "reset_holds","uuid",
                    "item_instances","instance_id",
                    "item_tx_ledger","tx_id",
                    "material_balances","owner_uuid,owner_generation_id,material_id",
                    "pity_state","owner_uuid,owner_generation_id,target_tier",
                    "durability_death_ledger","owner_uuid,owner_generation_id").entrySet()) {
                try (var r=s.executeQuery("SELECT group_concat(name,',') FROM (SELECT name FROM pragma_table_info('"
                        +entry.getKey()+"') WHERE pk>0 ORDER BY pk)")) {
                    if (!r.next() || !entry.getValue().equals(r.getString(1))) throw new SQLException("Ownership key mismatch: "+entry.getKey());
                }
            }
            try (var r=s.executeQuery("""
                 SELECT (SELECT count(*) FROM players)=(SELECT count(*) FROM active_characters)
                    AND NOT EXISTS(SELECT 1 FROM players WHERE gender NOT IN ('MALE','FEMALE'))
                    AND NOT EXISTS(SELECT 1 FROM reset_holds)
                    AND NOT EXISTS(SELECT 1 FROM character_generations WHERE typeof(generation_id)<>'integer' OR generation_id<=0)
                 """)) {
                if (!r.next() || !r.getBoolean(1)) throw new SQLException("Invalid V4 identity or unresolved reset. Reconcile before opening writes");
            }
        }
    }
}
