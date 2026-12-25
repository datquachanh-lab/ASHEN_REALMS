package com.ashenrealms.rpg.combat;

import org.junit.jupiter.api.Test;

import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

class Wp04ShieldTest {
    private final SessionKey key = new SessionKey(UUID.randomUUID(), 1);
    private final ShieldManager shields = new ShieldManager();

    @Test
    void refreshExtendsExpiryAndOnlyGrantIncrementUsesCapacity() {
        assertEquals(30, shields.grant(key, new ShieldGrant("ward", 30, 10), 100, 0));
        assertEquals(0, shields.grant(key, new ShieldGrant("ward", 20, 20), 100, 5));
        assertEquals(30, shields.totalShield(key, 10));
        assertEquals(15, shields.grant(key, new ShieldGrant("ultimate", 25, 50), 100, 10));
        assertEquals(45, shields.totalShield(key, 10));
        assertEquals(0, shields.grant(key, new ShieldGrant("third", 10, 50), 100, 10));
        assertEquals(0, shields.grant(key, new ShieldGrant("ward", 99, 15), 100, 10));
        var hit = shields.absorb(key, 10, 10);
        assertEquals(new Absorption(10, 0, false), hit);
        assertTrue(hit.absorbedAll());
        assertEquals(35, shields.totalShield(key, 10));
        assertEquals(15, shields.totalShield(key, 25));
    }

    @Test
    void shortestExpiryWinsAndEqualExpiryUsesGrantFifoAcrossWrap() {
        long start = Long.MAX_VALUE - 5;
        shields.grant(key, new ShieldGrant("long", 20, 20), 100, start);
        shields.grant(key, new ShieldGrant("short", 10, 6), 100, start);
        assertTrue(shields.absorb(key, 10, start + 2).brokeAnyLayer());
        assertEquals(20, shields.totalShield(key, start + 6));

        // 'late' ends at exactly the same instant as 'long'.
        shields.grant(key, new ShieldGrant("late", 15, 14), 100, start + 6);
        assertEquals(new Absorption(20, 0, true), shields.absorb(key, 20, start + 7));
        // The oldest layer was exhausted. Regranting one point must add one.
        assertEquals(1, shields.grant(key, new ShieldGrant("long", 1, 13), 100, start + 7));
        assertEquals(16, shields.totalShield(key, start + 7));
    }

    @Test
    void allOperationsDropExpiredLayersAtExactDeadline() {
        shields.grant(key, new ShieldGrant("a", 45, 4), 100, 0);
        assertEquals(45, shields.grant(key, new ShieldGrant("b", 45, 4), 100, 4));
        assertEquals(new Absorption(0, 10, false), shields.absorb(key, 10, 8));
        assertEquals(0, shields.activeSessionCount());
        shields.grant(key, new ShieldGrant("c", 10, 4), 100, 9);
        assertEquals(0, shields.totalShield(key, 13));
        assertEquals(0, shields.activeSessionCount());
    }

    @Test
    void reconnectClearsOldLayersAndIgnoresStaleTokensEvenAfterAbsorb() {
        shields.grant(key, new ShieldGrant("a", 40, 99), 100, 0);
        var next = new SessionKey(key.uuid(), 2);
        var other = new SessionKey(UUID.randomUUID(), 0);
        shields.grant(other, new ShieldGrant("independent", 10, 99), 100, 0);
        assertEquals(0, shields.totalShield(next, 1));
        shields.grant(next, new ShieldGrant("b", 15, 99), 100, 2);
        shields.clearSession(key);
        assertEquals(0, shields.grant(key, new ShieldGrant("old", 30, 99), 100, 3));
        assertEquals(9, shields.absorb(key, 9, 3).remaining());
        assertEquals(15, shields.absorb(next, 15, 4).absorbed());
        assertEquals(0, shields.grant(key, new ShieldGrant("old", 30, 99), 100, 5));
        assertEquals(10, shields.totalShield(other, 5));
        shields.grant(next, new ShieldGrant("new", 9, 99), 100, 5);
        shields.clearSession(next);
        shields.clearSession(other);
        assertEquals(0, shields.activeSessionCount());
    }

    @Test
    void rejectsInvalidGrantsDamageAndSessionTokens() {
        for (double bad : new double[]{0, -1, Double.NaN, Double.POSITIVE_INFINITY}) {
            assertThrows(IllegalArgumentException.class, () -> new ShieldGrant("x", bad, 1));
            assertThrows(IllegalArgumentException.class, () -> shields.grant(key, new ShieldGrant("x", 1, 1), bad, 0));
        }
        assertThrows(IllegalArgumentException.class, () -> shields.absorb(key, Double.NaN, 0));
        assertThrows(IllegalArgumentException.class, () -> shields.absorb(key, -1, 0));
        assertThrows(IllegalArgumentException.class, () -> new ShieldGrant("x", 4, 0));
        assertThrows(IllegalArgumentException.class, () -> new SessionKey(key.uuid(), -1));
        assertThrows(NullPointerException.class, () -> new SessionKey(null, 1));
    }
}
