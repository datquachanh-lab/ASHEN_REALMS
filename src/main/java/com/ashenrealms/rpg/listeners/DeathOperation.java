package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import java.util.UUID;

/** Main-thread ticket. A respawn closes the life, not the database transaction. */
final class DeathOperation {
    final SessionKey key;
    final long generation;
    final UUID world;
    final UUID token = UUID.randomUUID();
    final boolean routed, exempt;
    private Object event;
    private boolean confirmed, recovered, retired;
    long claim;

    DeathOperation(SessionKey key, long generation, UUID world, boolean routed, boolean exempt) {
        if (generation <= 0 || key.sessionEpoch() <= 0) throw new IllegalArgumentException();
        this.key = key;
        this.generation = generation;
        this.world = world;
        this.routed = routed;
        this.exempt = exempt;
    }

    boolean matches(SessionKey session, long life, UUID location) {
        return !retired && key.equals(session) && generation == life && world.equals(location);
    }

    boolean observe(Object paperEvent) {
        if (retired || confirmed || event != null || paperEvent == null) return false;
        event = paperEvent;
        return true;
    }

    boolean confirm(Object paperEvent) {
        if (retired || confirmed || event == null || event != paperEvent) return false;
        event = null;
        confirmed = true;
        return true;
    }

    boolean respawn() {
        if (retired || !confirmed || recovered) return false;
        recovered = true;
        return true;
    }

    boolean recovered() { return recovered; }
    void retire() { event = null; retired = true; }
}
