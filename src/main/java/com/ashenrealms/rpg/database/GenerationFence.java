package com.ashenrealms.rpg.database;

import org.sqlite.Function;
import java.sql.*;
import java.util.*;

/** A statement may see only the original owners of the admitted work, including batch rows. */
public final class GenerationFence {
    private GenerationFence() {}
    private static final ThreadLocal<Map<UUID,Long>> EXPECTED = new ThreadLocal<>();
    private static final Set<Connection> ACTIVE = Collections.synchronizedSet(
            Collections.newSetFromMap(new WeakHashMap<>()));

    static void install(Connection c) throws SQLException {
        Function.create(c, "ashen_generation", new Function() {
            @Override protected void xFunc() throws SQLException {
                var owners = EXPECTED.get();
                if (owners == null || owners.size() != 1) throw new SQLException("Missing generation scope");
                result(owners.values().iterator().next());
            }
        });
        Function.create(c, "ashen_expected", new Function() {
            @Override protected void xFunc() throws SQLException {
                var owners = EXPECTED.get();
                String id = value_text(0);
                result(owners == null || id == null ? 0L : owners.getOrDefault(UUID.fromString(id), 0L));
            }
        });
        Function.create(c, "ashen_reset", new Function() {
            @Override protected void xFunc() throws SQLException {
                result(com.ashenrealms.rpg.character.CharacterManager.resetAuthorized(
                        c,UUID.fromString(value_text(0))) ? 1 : 0);
            }
        });
        ACTIVE.add(c);
    }

    public static boolean enabled(Connection c) { return ACTIVE.contains(c); }
    public static long expected(UUID id) {
        var map = EXPECTED.get();
        return map == null ? 0L : map.getOrDefault(id, 0L);
    }

    public static final class Scope implements AutoCloseable {
        private final Map<UUID,Long> previous;
        private Scope(Map<UUID,Long> next) {
            previous = EXPECTED.get();
            EXPECTED.set(next);
        }
        @Override public void close() {
            if (previous == null) EXPECTED.remove();
            else EXPECTED.set(previous);
        }
    }

    public static Scope bind(Connection c, UUID id, long generation) throws SQLException {
        return batch(c, Map.of(id, generation));
    }

    static Scope batch(Connection c, Map<UUID,Long> rows) throws SQLException {
        if (enabled(c)) {
            for (var row : rows.entrySet()) {
                if (row.getValue() <= 0 || (EXPECTED.get() != null && expected(row.getKey()) != row.getValue()))
                    throw new SQLException("Missing or conflicting original generation");
            }
        }
        return new Scope(Map.copyOf(rows));
    }

    // A negative value is a tombstone. Zero means no generation has ever committed.
    public static long state(Connection c, UUID id) throws SQLException {
        if (!enabled(c)) return 0;
        try (var q = c.prepareStatement("""
                SELECT generation_id, EXISTS(SELECT 1 FROM players WHERE uuid=g.uuid)
                FROM character_generations g WHERE uuid=?
                """)) {
            q.setString(1,id.toString());
            try (var rs=q.executeQuery()) {
                if (!rs.next()) {
                    try (var check=c.prepareStatement("SELECT 1 FROM players WHERE uuid=?")) {
                        check.setString(1,id.toString());
                        try (var found=check.executeQuery()) {
                            if (found.next()) throw new SQLException("Missing generation counter");
                        }
                    }
                    return 0;
                }
                long n = rs.getLong(1);
                return rs.getBoolean(2) ? n : -n;
            }
        }
    }

    static void allocate(Connection c, UUID id) throws SQLException {
        long n = expected(id);
        if (n <= 0) throw new SQLException("Missing creation token");
        try (var q=c.prepareStatement("""
                INSERT INTO character_generations(uuid,generation_id) SELECT ?,1 WHERE ?=1
                ON CONFLICT(uuid) DO NOTHING
                """)) {
            q.setString(1,id.toString());
            q.setLong(2,n);
            if (n == 1 && q.executeUpdate() == 1) return;
        }
        try (var q=c.prepareStatement("""
                UPDATE character_generations SET generation_id=?
                WHERE uuid=? AND generation_id=? AND NOT EXISTS
                (SELECT 1 FROM players WHERE uuid=character_generations.uuid)
                """)) {
            q.setLong(1,n);
            q.setString(2,id.toString());
            q.setLong(3,n-1);
            if (q.executeUpdate()!=1) throw new SQLException("Stale creation token");
        }
    }
}
