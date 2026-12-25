package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DeathDurability.Snapshot;
import java.util.*;

/** Main-thread event pairing. XP policy and the in-memory XP death counter are deliberately absent. */
final class DeathWindow {
    private final Map<SessionKey,Snapshot> observed = new HashMap<>();
    private final Set<SessionKey> dead = new HashSet<>();

    void captureAtDeathClaim(Snapshot s) {
        var key = new SessionKey(s.owner(),s.epoch());
        if (!dead.contains(key)) observed.putIfAbsent(key,s);
    }

    Snapshot confirm(SessionKey key, UUID world, boolean managed, boolean cancelled, boolean keep) {
        var s = observed.remove(key);
        if (s == null || cancelled || !managed || !s.world().equals(world) || !dead.add(key)) return null;
        return new Snapshot(s.owner(),s.generation(),s.epoch(),s.token(),world,s.cause(),s.routed(),
                keep,s.state(),s.weapon(),s.durability(),s.upgrade(),s.armor());
    }

    static boolean sameCustody(com.ashenrealms.rpg.items.WeaponCustody expected,
                               com.ashenrealms.rpg.items.WeaponCustody unique,
                               UUID player, long life, long session, int copies) {
        return expected != null && copies == 1 && expected.equals(unique) && player.equals(expected.owner())
                && expected.life() == life && expected.epoch() == session && life > 0 && session > 0;
    }

    void discard(SessionKey key) { observed.remove(key); }
    void retire(SessionKey key) {
        discard(key);
        dead.remove(key);
    }
}
