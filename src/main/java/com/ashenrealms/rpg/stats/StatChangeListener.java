package com.ashenrealms.rpg.stats;

import java.util.UUID;

/**
 * Read-only observer notified when a character's {@link CharacterStats} are recalculated.
 * Intended for future UI/HUD and ASHEN GUARD telemetry integration.
 */
@FunctionalInterface
public interface StatChangeListener {

    void onStatsRecalculated(UUID ownerUuid, CharacterStats previous, CharacterStats current);
}
