package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.EquipmentStatProvider;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.StatModifierSource;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import java.util.List;
import java.util.Set;

/** Read-only. Never infer active bonuses from the number of saved slots alone. */
public final class ProfileSet {
    private ProfileSet() {}

    public static List<String> lines(CharacterData data, EquipmentManager equipment, CharacterStats snapshot) {
        return confirmed(data,equipment,snapshot,0L) ? BlacksmithGui.setPreview(data, equipment) : List.of();
    }

    static boolean confirmed(CharacterData data, EquipmentManager equipment, CharacterStats snapshot, long epoch) {
        if (snapshot == null || !data.getUuid().equals(snapshot.getOwnerUuid())) return false;
        var live = equipment.forAttack(data.getUuid(), epoch);
        for (var item : live.equippedItems())
            if (!item.isOwnedBy(data.getUuid()) || item.generation() != data.generation()) return false;
        // Reject stale stats and hypothetical Blacksmith previews, including broken items.
        if (!live.equals(equipment.getEffectiveLoadout(data.getUuid()))) return false;
        var expected = new EquipmentStatProvider(equipment).getStatModifiers(data);
        var applied = snapshot.getModifiersBySource(StatModifierSource.EQUIPMENT);
        return expected.size() == applied.size() && Set.copyOf(expected).equals(Set.copyOf(applied));
    }

    public static Component summary(List<String> lines) {
        var text = Component.text("Bộ trang bị • " + lines.getFirst(), NamedTextColor.GOLD)
                .append(Component.text("  [Xem hiệu ứng]", NamedTextColor.AQUA));
        return text.hoverEvent(Component.text(String.join("\n", lines), NamedTextColor.YELLOW));
    }

    static boolean portrait(int slot) {
        return slot >= 0 && slot < 54 && slot % 9 < 2;
    }
}
