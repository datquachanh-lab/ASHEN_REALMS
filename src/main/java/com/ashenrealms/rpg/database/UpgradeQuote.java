package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.items.ItemInstance;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.Optional;
import java.util.UUID;

/** One read snapshot. Pity belongs to the character and destination tier, not the item. */
public record UpgradeQuote(long gold, long stones, int failures) {
    private static final String QUERY = """
            SELECT p.gold, COALESCE(m.quantity,0), COALESCE(s.fail_count,0)
            FROM players p JOIN character_generations g ON g.uuid=p.uuid
            JOIN item_instances i ON i.owner_uuid=p.uuid AND i.owner_generation_id=g.generation_id
            LEFT JOIN material_balances m ON m.owner_uuid=p.uuid AND m.owner_generation_id=g.generation_id
                AND m.material_id=?
            LEFT JOIN pity_state s ON s.owner_uuid=p.uuid AND s.owner_generation_id=g.generation_id
                AND s.target_tier=?
            WHERE p.uuid=? AND g.generation_id=? AND i.instance_id=? AND i.revision=?
                AND i.tier=? AND i.template_id=?
            """;

    public static Optional<UpgradeQuote> read(Connection db, UUID owner, long life, ItemInstance item,
                                               String stoneId) throws SQLException {
        if (life <= 0 || item == null || !item.isOwnedBy(owner) || item.generation() != life
                || item.tier().isMax() || stoneId == null || stoneId.isBlank()) return Optional.empty();
        try (var st = db.prepareStatement(QUERY)) {
            st.setString(1, stoneId);
            st.setInt(2, item.tier().next().orElseThrow().getValue());
            st.setString(3, owner.toString());
            st.setLong(4, life);
            st.setString(5, item.instanceId().toString());
            st.setInt(6, item.revision());
            st.setInt(7, item.tier().getValue());
            st.setString(8, item.templateId());
            try (var rows = st.executeQuery()) {
                if (!rows.next()) return Optional.empty();
                long gold = rows.getLong(1);
                if (rows.wasNull()) return Optional.empty();
                long stones = rows.getLong(2), failures = rows.getLong(3);
                if (rows.next() || gold < 0 || stones < 0 || failures < 0 || failures > Integer.MAX_VALUE)
                    return Optional.empty();
                return Optional.of(new UpgradeQuote(gold, stones, (int) failures));
            }
        }
    }
}
