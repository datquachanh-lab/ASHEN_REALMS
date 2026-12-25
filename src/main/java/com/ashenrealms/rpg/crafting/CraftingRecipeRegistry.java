package com.ashenrealms.rpg.crafting;

import java.util.Collection;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;

/**
 * Immutable registry of T1 dual-material crafting recipes.
 */
public final class CraftingRecipeRegistry {

    private final Map<String, CraftingRecipe> byId;
    private final Map<String, CraftingRecipe> byTemplateId;

    public CraftingRecipeRegistry(Collection<CraftingRecipe> recipes) {
        Objects.requireNonNull(recipes, "recipes must not be null");
        Map<String, CraftingRecipe> idMap = new LinkedHashMap<>();
        Map<String, CraftingRecipe> tplMap = new LinkedHashMap<>();
        for (CraftingRecipe recipe : recipes) {
            if (idMap.put(recipe.id(), recipe) != null) {
                throw new IllegalArgumentException("Duplicate recipe id: " + recipe.id());
            }
            tplMap.putIfAbsent(recipe.templateId(), recipe);
        }
        this.byId = Collections.unmodifiableMap(idMap);
        this.byTemplateId = Collections.unmodifiableMap(tplMap);
    }

    public Optional<CraftingRecipe> findById(String id) {
        return id == null ? Optional.empty() : Optional.ofNullable(byId.get(id));
    }

    public Optional<CraftingRecipe> findByTemplateId(String templateId) {
        return templateId == null ? Optional.empty() : Optional.ofNullable(byTemplateId.get(templateId));
    }

    public Map<String, CraftingRecipe> getRecipes() {
        return byId;
    }
}
