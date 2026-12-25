package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import java.nio.file.Path;
import java.util.List;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class BlueprintStatsTest {
    private final Path dir = Path.of("src/main/resources/config");
    private final ItemRegistry items = ItemConfigLoader.loadFromPaths(dir.resolve("items.yml"), dir.resolve("runes.yml"));
    private final CraftingRecipeRegistry recipes = CraftingConfigLoader.loadRecipes(dir.resolve("recipes.yml"));
    BlueprintStatsTest() throws Exception {}

    private List<String> lines(CraftingRecipe recipe) {
        return BlacksmithGui.blueprintStats(recipe, items.requireTemplate(recipe.templateId())).stream()
                .map(PlainTextComponentSerializer.plainText()::serialize).toList();
    }

    @Test void baseValuesMatchTheSentinelAndGreatswordExamples() {
        assertEquals(List.of("Gốc: VIT +3 • DEF +5"), lines(recipes.getRecipes().get("recipe_armor_ashen_helmet")));
        assertEquals(List.of("Sức mạnh vũ khí: 18", "Gốc: STR +6 • VIT +3"),
                lines(recipes.getRecipes().get("recipe_wpn_vanguard_greatsword")));
    }

    @Test void everyRecipePreservesCostsRestrictionAndActionInBothStates() {
        assertEquals(18, recipes.getRecipes().size());
        for (var r : recipes.getRecipes().values()) {
            var tpl = items.requireTemplate(r.templateId());
            var stats = BlacksmithGui.blueprintStats(r, tpl);
            assertEquals(tpl.slot().isWeapon() ? 2 : 1, stats.size());
            for (boolean selected : new boolean[]{true,false}) {
                var original = BlacksmithGui.recipeLore(r,"Class","A","B",selected);
                var actual = BlacksmithGui.blueprintLore(r,tpl,"Class","A","B",selected);
                assertEquals(original.getFirst(), actual.getFirst());
                assertEquals(stats, actual.subList(1,1+stats.size()));
                assertEquals(original.subList(1,original.size()),actual.subList(1+stats.size(),actual.size()));
            }
        }
    }

    @Test void critUsesVietnameseDecimalAndRarityScalesPower() {
        assertTrue(recipes.getRecipes().values().stream().flatMap(r -> lines(r).stream())
                .anyMatch(line -> line.contains("CRIT +2,5%")));
        var rare = new CraftingRecipe("sample","wpn_vanguard_greatsword",Tier.T1,Rarity.RARE,"a",1,"b",2,3);
        assertEquals(List.of("Sức mạnh vũ khí: 21,24", "Gốc: STR +7,08 • VIT +3,54"),lines(rare));
        assertTrue(BlacksmithGui.blueprintStats(rare,null).isEmpty());
        assertTrue(BlacksmithGui.blueprintStats(rare,items.requireTemplate("armor_ashen_helmet")).isEmpty());
    }

    @Test void starterCardsKeepClassPricesAndFloorSourcesSeparateFromTier() {
        var roles = com.ashenrealms.rpg.classes.PlayerClass.values();
        var plain = PlainTextComponentSerializer.plainText();
        var starters = new java.util.HashSet<String>();
        for (var role : roles) {
            var starter = BlacksmithGui.starter(role,items,recipes).orElseThrow();
            assertTrue(starters.add(starter.id()));
            for (var recipe : recipes.getRecipes().values()) {
                var tpl = items.requireTemplate(recipe.templateId());
                boolean suggested = recipe.id().equals(starter.id());
                for (boolean selected : new boolean[]{true,false}) {
                    var lines = BlacksmithGui.craftPreview(recipe,tpl,items,role,selected,suggested)
                            .stream().map(plain::serialize).toList();
                    assertEquals(suggested,lines.getFirst().equals("★ Gợi ý Tầng 1 • " + role.getDisplayName()));
                    assertEquals(selected,lines.getLast().startsWith("Đã chọn"));
                    assertTrue(lines.contains("Chi phí: " + recipe.goldCost() + " vàng"));
                    assertTrue(lines.containsAll(lines(recipe)));
                    for (var id : List.of(recipe.materialAId(),recipe.materialBId())) {
                        var material = items.findMaterial(id).orElseThrow();
                        assertTrue(lines.stream().anyMatch(line -> line.startsWith(
                                material.displayName() + " (Tầng " + material.floor() + ") ×")));
                        if (suggested) assertEquals(1,material.floor());
                    }
                }
            }
        }
        assertEquals(4,starters.size());
        assertTrue(BlacksmithGui.starter(null,items,recipes).isEmpty());
        assertEquals("unknown",BlacksmithGui.materialSource(items,"unknown"));
    }
}
