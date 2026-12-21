package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.crafting.CraftingRecipe;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.Optional;
import java.util.UUID;

/** Single SQLite snapshot for a displayed price. Never authorizes spending. */
public record CraftingBalances(long gold, long first, long second) {
    private static final String QUERY = """
            SELECT p.gold, COALESCE(a.quantity,0), COALESCE(b.quantity,0)
            FROM players p JOIN character_generations g ON g.uuid=p.uuid
            LEFT JOIN material_balances a ON a.owner_uuid=p.uuid
                AND a.owner_generation_id=g.generation_id AND a.material_id=?
            LEFT JOIN material_balances b ON b.owner_uuid=p.uuid
                AND b.owner_generation_id=g.generation_id AND b.material_id=?
            WHERE p.uuid=? AND g.generation_id=?
            """;

    public static Optional<CraftingBalances> read(Connection db, UUID owner, long generation,
                                                   CraftingRecipe recipe) throws SQLException {
        return read(db, owner, generation, recipe.materialAId(), recipe.materialBId());
    }

    /** For fusion, first is the source stone and second is the resulting tier. */
    public static Optional<CraftingBalances> read(Connection db, UUID owner, long generation,
                                                  String firstId, String secondId) throws SQLException {
        if (generation <= 0 || firstId == null || secondId == null) return Optional.empty();
        try (var statement = db.prepareStatement(QUERY)) {
            statement.setString(1, firstId);
            statement.setString(2, secondId);
            statement.setString(3, owner.toString());
            statement.setLong(4, generation);
            try (var rows = statement.executeQuery()) {
                if (!rows.next()) return Optional.empty();
                long gold = rows.getLong(1);
                if (rows.wasNull()) return Optional.empty();
                var result = new CraftingBalances(gold, rows.getLong(2), rows.getLong(3));
                if (rows.next() || gold < 0 || result.first < 0 || result.second < 0)
                    return Optional.empty();
                return Optional.of(result);
            }
        }
    }
}
