package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.crafting.CraftingRecipe;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.items.Tier;
import java.util.List;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ForgeRecipeLoreTest {
    private static List<String> lines(boolean selected, long cost) {
        var recipe = new CraftingRecipe("forge_test", "internal_id", Tier.T1, Rarity.COMMON,
                "mat_a", 4, "mat_b", 2, cost);
        return BlacksmithGui.recipeLore(recipe, "Dành cho Vanguard", "Sắt", "Đá", selected)
                .stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
    }

    @Test void previewUsesRecipeAmountsAndNoCommandOrInternalId() {
        assertEquals(List.of("Dành cho Vanguard", "Sắt ×4", "Đá ×2", "Chi phí: 150 vàng",
                "Nhấn để chọn bản vẽ"), lines(false, 150));
    }

    @Test void selectionOnlyChangesTheHint() {
        var selected = lines(true, 0);
        assertEquals(lines(false, 0).subList(0, 4), selected.subList(0, 4));
        assertEquals("Chi phí: 0 vàng", selected.get(3));
        assertEquals("Đã chọn • Nhấn đe để rèn", selected.getLast());
    }
}
