package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.XpResult;
import java.util.function.Consumer;

/** Claims on the main thread before submitting the one permitted worker operation. */
public final class DeathClaims {
    private final CharacterManager characters;
    private final CombatLife life;
    private final Consumer<Runnable> main;
    private final Consumer<String> warning;

    public DeathClaims(CharacterManager characters, CombatLife life, Consumer<Runnable> main, Consumer<String> warning) {
        this.characters = characters;
        this.life = life;
        this.main = main;
        this.warning = warning;
    }

    public boolean claim(SessionKey key, boolean exempt) {
        long id = life.claim(key);
        if (id == 0) return false;
        if (exempt) {
            life.settle(key, id, true);
            return true;
        }
        characters.applyDeathXpPenaltyAsync(key.uuid(), key.sessionEpoch(), id).whenComplete((result, error) -> {
            boolean ok = error == null && (result.committed() || result.status() == XpResult.Status.NO_CHANGE);
            // This sink is a java.util.logging.Logger, including after shutdown closes the mailbox.
            if (!ok) warning.accept("XP penalty " + id + " for " + key.uuid() + " requires review: "
                    + (error == null ? result.status() : error));
            main.accept(() -> life.settle(key, id, ok));
        });
        return true;
    }
}
