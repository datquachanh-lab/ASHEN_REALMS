package com.ashenrealms.rpg.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;

/** Owner-thread confined. Keep the epoch while online, even when the last effect expires. */
final class SessionStates<S> {
    private final Map<UUID, Long> epochs = new HashMap<>();
    private final Map<UUID, S> effects = new HashMap<>();

    boolean admit(SessionKey key) {
        Long current = epochs.get(key.uuid());
        if (current != null && key.sessionEpoch() < current) return false;
        if (current == null || key.sessionEpoch() > current) {
            effects.remove(key.uuid());
            epochs.put(key.uuid(), key.sessionEpoch());
        }
        return true;
    }

    S read(SessionKey key) {
        return admit(key) ? effects.get(key.uuid()) : null;
    }

    S acquire(SessionKey key, Supplier<S> factory) {
        return admit(key) ? effects.computeIfAbsent(key.uuid(), ignored -> factory.get()) : null;
    }

    void discardEmpty(SessionKey key, S state) {
        effects.remove(key.uuid(), state);
    }

    void clear(SessionKey key) {
        if (epochs.remove(key.uuid(), key.sessionEpoch())) effects.remove(key.uuid());
    }

    int effectCount() {
        return effects.size();
    }

    /** Unlike read(), sampling cannot admit a new epoch or discard the old one. */
    S peek(SessionKey key) {
        return java.util.Objects.equals(epochs.get(key.uuid()), key.sessionEpoch())
                ? effects.get(key.uuid()) : null;
    }
}
