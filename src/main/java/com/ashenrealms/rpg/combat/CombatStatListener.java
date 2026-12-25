package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.stats.*;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import java.util.function.Predicate;

/** Paper-facing checks run only when the scheduler drains the mailbox. */
public final class CombatStatListener implements StatChangeListener {
    private final SessionRegistry sessions;
    private final StatManager stats;
    private final ResourceManager resources;
    private final CombatMailbox mailbox;
    private final BooleanSupplier enabled;
    private final Predicate<UUID> online;

    public CombatStatListener(SessionRegistry sessions, StatManager stats, ResourceManager resources,
                              CombatMailbox mailbox, BooleanSupplier enabled, Predicate<UUID> online) {
        this.sessions = sessions;
        this.stats = stats;
        this.resources = resources;
        this.mailbox = mailbox;
        this.enabled = enabled;
        this.online = online;
    }

    @Override public void onStatsRecalculated(UUID id, CharacterStats previous, CharacterStats snapshot) {
        long epoch = sessions.currentEpoch(id);
        if (!stats.isSnapshotForSession(id, epoch, snapshot)) return;
        mailbox.post(() -> {
            if (enabled.getAsBoolean() && sessions.isCurrent(id, epoch) && online.test(id)
                    && stats.isSnapshotForSession(id, epoch, snapshot)) {
                resources.syncMaxResources(id, snapshot);
            }
        });
    }
}
