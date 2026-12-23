package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.ItemRegistry;

public final class StarterSelection {
    private StarterSelection() {}
    public static CraftingRecipe quote(PlayerClass job, ItemRegistry items, CraftingRecipeRegistry recipes) {
        return BlacksmithGui.starter(job,items,recipes).orElseThrow();
    }
}
