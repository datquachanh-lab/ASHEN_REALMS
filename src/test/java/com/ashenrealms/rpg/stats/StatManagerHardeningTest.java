package com.ashenrealms.rpg.stats;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceType;
import org.junit.jupiter.api.Test;

import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;
import java.util.logging.Level;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class StatManagerHardeningTest {

    @Test
    void runtimeExceptionFromListenerDoesNotPreventLaterListenersButErrorPropagates() {
        StatManager manager = newStatManager();
        AtomicInteger laterListenerCalls = new AtomicInteger();
        Logger logger = Logger.getLogger(StatManager.class.getName());
        Level originalLevel = logger.getLevel();
        logger.setLevel(Level.OFF);
        try {
        manager.registerListener((uuid, previous, current) -> {
            throw new IllegalStateException("listener failure");
        });
        manager.registerListener((uuid, previous, current) -> laterListenerCalls.incrementAndGet());

        CharacterData data = CharacterData.createNew(UUID.randomUUID(), "Listener", Race.HUMAN, 1, 1L);
        manager.recalculate(data);
        assertEquals(1, laterListenerCalls.get());

        StatManager errorManager = newStatManager();
        errorManager.registerListener((uuid, previous, current) -> {
            throw new AssertionError("JVM errors must not be swallowed");
        });
        org.junit.jupiter.api.Assertions.assertThrows(AssertionError.class,
                () -> errorManager.recalculate(data));
        } finally {
            logger.setLevel(originalLevel);
        }
    }

    @Test
    void listenerRegistrationIsDeduplicatedAndCanBeRemoved() {
        StatManager manager = newStatManager();
        AtomicInteger calls = new AtomicInteger();
        StatChangeListener listener = (uuid, previous, current) -> calls.incrementAndGet();
        manager.registerListener(listener);
        manager.registerListener(listener);

        CharacterData data = CharacterData.createNew(UUID.randomUUID(), "Listener", Race.HUMAN, 1, 1L);
        manager.recalculate(data);
        assertEquals(1, calls.get());
        assertTrue(manager.unregisterListener(listener));
        manager.recalculate(data);
        assertEquals(1, calls.get());
        assertFalse(manager.unregisterListener(listener));
    }

    @Test
    void snapshotOnlyDoesNotCacheOrNotifyAndMatchesRecalculation() {
        StatManager manager = newStatManager();
        AtomicInteger calls = new AtomicInteger();
        manager.registerListener((uuid, previous, current) -> calls.incrementAndGet());
        CharacterData data = CharacterData.createNew(UUID.randomUUID(), "Offline", Race.SERAPHIM, 1, 1L);

        CharacterStats snapshot = manager.calculateSnapshotOnly(data);
        assertTrue(manager.getStats(data.getUuid()).isEmpty());
        assertEquals(0, calls.get());

        CharacterStats cached = manager.recalculate(data);
        for (StatType type : StatType.values()) {
            assertEquals(cached.getFinal(type), snapshot.getFinal(type), 1e-9, type.name());
        }
        for (ResourceType type : ResourceType.values()) {
            assertEquals(cached.getMaxResource(type), snapshot.getMaxResource(type), 1e-9, type.name());
        }
        assertEquals(1, calls.get());
    }

    @Test
    void staleSessionRecalculationCannotReplaceNewerSessionStats() {
        StatManager manager = newStatManager();
        UUID uuid = UUID.randomUUID();
        CharacterData stale = CharacterData.createNew(uuid, "Session", Race.HUMAN, 1, 1L);
        CharacterData current = stale.copy();
        current.setLevel(40);

        CharacterStats currentStats = manager.recalculate(current, 3L);
        manager.recalculate(stale, 1L);
        manager.invalidateIfEpoch(uuid, 1L);

        CharacterStats stored = manager.getStats(uuid).orElse(null);
        assertNotNull(stored);
        for (StatType type : StatType.values()) {
            assertEquals(currentStats.getFinal(type), stored.getFinal(type), 1e-9, type.name());
        }

        // Unbound callers update the snapshot while retaining its session tag.
        manager.recalculate(stale);
        manager.invalidateIfEpoch(uuid, 1L);
        assertTrue(manager.getStats(uuid).isPresent());
    }

    @Test
    void listenersRunOnTheCallingThread() {
        StatManager manager = newStatManager();
        AtomicReference<String> callbackThread = new AtomicReference<>();
        manager.registerListener((uuid, previous, current) -> callbackThread.set(Thread.currentThread().getName()));
        CharacterData data = CharacterData.createNew(UUID.randomUUID(), "Thread", Race.HUMAN, 1, 1L);

        Thread worker = new Thread(() -> manager.recalculate(data), "ashen-db-worker-test");
        worker.start();
        try {
            worker.join(2_000L);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new AssertionError("Interrupted while waiting for stat calculation", ex);
        }
        assertFalse(worker.isAlive(), "Stat calculation should complete without dispatching or blocking");
        assertEquals("ashen-db-worker-test", callbackThread.get());
    }

    private static StatManager newStatManager() {
        return new StatManager(StatConfig.defaults(), RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults());
    }
}
