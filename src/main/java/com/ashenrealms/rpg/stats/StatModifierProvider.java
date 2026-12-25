package com.ashenrealms.rpg.stats;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.resources.ResourceModifier;

import java.util.Collection;
import java.util.Collections;

/**
 * Extension hook for future Milestone systems (Equipment, Buffs, Debuffs)
 * to contribute modifiers without modifying {@link StatManager}.
 */
@FunctionalInterface
public interface StatModifierProvider {

    Collection<StatModifier> getStatModifiers(CharacterData data);

    default Collection<ResourceModifier> getResourceModifiers(CharacterData data) {
        return Collections.emptyList();
    }
}
