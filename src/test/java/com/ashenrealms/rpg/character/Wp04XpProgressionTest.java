package com.ashenrealms.rpg.character;

import org.junit.jupiter.api.Test;

import java.util.concurrent.atomic.AtomicInteger;

import static com.ashenrealms.rpg.character.XpResult.Status.*;
import static org.junit.jupiter.api.Assertions.*;

class Wp04XpProgressionTest extends Wp04XpFixture {
    @Test void curveMatchesSignedAnchors() {
        assertEquals(50, XpProgression.LEVEL_CAP);
        assertEquals(100, XpProgression.requiredXp(1));
        assertEquals(314, XpProgression.requiredXp(2));
        assertEquals(27368, XpProgression.requiredXp(30));
        assertEquals(61493, XpProgression.requiredXp(49));
    }

    @Test void zeroNegativeAndOverflowDoNotWriteOrPublish() throws Exception {
        seed(2, 15);
        sql("CREATE TRIGGER forbid BEFORE UPDATE ON players BEGIN SELECT RAISE(ABORT,'unexpected write'); END");
        var initial = cached();
        var zero = chars.addXpAsync(id, 0, epoch).join();
        var negative = chars.addXpAsync(id, -5, epoch).join();
        var overflow = chars.addXpAsync(id, Long.MAX_VALUE, epoch).join();
        assertEquals(NO_CHANGE, zero.status());
        assertEquals(INVALID_AMOUNT, negative.status());
        assertEquals(OVERFLOW, overflow.status());
        for (var result : new XpResult[]{zero, negative, overflow}) {
            assertFalse(result.committed());
            assertFalse(result.publishedToCache());
            assertEquals(15, result.afterXp());
        }
        assertFields(cached(), 2, 15);
        assertEquals(initial.getUpdatedAt(), reopened().getUpdatedAt());
    }

    @Test void gainsCrossSingleAndMultipleThresholdsAndDiscardAtCap() throws Exception {
        seed(1, 15);
        var before = cached();
        var single = chars.addXpAsync(id, 85, epoch).join();
        assertEquals(COMMITTED, single.status());
        assertTrue(single.committed() && single.publishedToCache());
        assertEquals(1, single.levelUps());
        assertEquals(85, single.appliedDelta());
        var middle = cached();
        assertFields(middle, 2, 0);
        var multi = chars.addXpAsync(id, 314 + XpProgression.requiredXp(3) + 7, epoch).join();
        assertEquals(2, multi.levelUps());
        assertFields(cached(), 4, 7);
        assertFields(reopened(), 4, 7);
        assertFields(before, 1, 15);
        assertEquals(11, before.getUpdatedAt());
        assertFields(middle, 2, 0);
        assertEquals(46, chars.addXpAsync(id, 10_000_000, epoch).join().levelUps());
        assertFields(cached(), 50, 0);
        assertFields(reopened(), 50, 0);
        assertEquals(NO_CHANGE, chars.addXpAsync(id, 7, epoch).join().status());
    }

    @Test void legacyLevelAboveCapKeepsLevelAndDropsResidualXp() throws Exception {
        seed(55, 7);
        assertEquals(COMMITTED, chars.addXpAsync(id, 1, epoch).join().status());
        assertFields(reopened(), 55, 0);
    }

    @Test void integerPenaltyIsCopyOnWriteAndDeduplicatedAcrossReconnect() throws Exception {
        seed(9, 15);
        var before = cached();
        var penalty = chars.applyDeathXpPenaltyAsync(id, epoch, 4).join();
        assertTrue(penalty.committed() && penalty.publishedToCache());
        assertEquals(-1, penalty.appliedDelta());
        assertEquals(4L, penalty.deathId().longValue());
        assertFields(before, 9, 15);
        assertEquals(11, before.getUpdatedAt());
        assertFields(cached(), 9, 14);
        assertEquals(cached().getUpdatedAt(), reopened().getUpdatedAt());
        chars.unloadPlayer(id).join();
        chars.loadPlayer(id, "Hero").join();
        assertEquals(DUPLICATE_DEATH_ID, chars.applyDeathXpPenaltyAsync(id, chars.sessions().currentEpoch(id), 4).join().status());
        assertFields(reopened(), 9, 14);
    }

    @Test void zeroXpPenaltyClaimsDeathWithoutWriting() throws Exception {
        seed(9, 0);
        sql("CREATE TRIGGER forbid BEFORE UPDATE ON players BEGIN SELECT RAISE(ABORT,'unexpected write'); END");
        assertEquals(INVALID_DEATH_ID, chars.applyDeathXpPenaltyAsync(id, epoch, -1).join().status());
        assertEquals(NO_CHANGE, chars.applyDeathXpPenaltyAsync(id, epoch, 8).join().status());
        assertEquals(DUPLICATE_DEATH_ID, chars.applyDeathXpPenaltyAsync(id, epoch, 8).join().status());
        assertFields(reopened(), 9, 0);
    }

    @Test void missingRowAndAbortedUpdatesNeverPublishAndPenaltyCanRetry() {
        seed(1, 15);
        sql("CREATE TRIGGER fail BEFORE UPDATE ON players BEGIN SELECT RAISE(ABORT,'injected'); END");
        for (var failed : new XpResult[]{chars.addXpAsync(id, 1000, epoch).join(),
                chars.applyDeathXpPenaltyAsync(id, epoch, 5).join()}) {
            assertEquals(PERSISTENCE_FAILED, failed.status());
            assertFalse(failed.publishedToCache() || failed.committed());
        }
        assertFields(cached(), 1, 15);
        sql("DROP TRIGGER fail");
        assertEquals(COMMITTED, chars.applyDeathXpPenaltyAsync(id, epoch, 5).join().status());
        sql("DELETE FROM players");
        var missing = chars.addXpAsync(id, 100, epoch).join();
        assertEquals(NOT_FOUND, missing.status());
        assertFalse(missing.publishedToCache() || missing.committed());
        assertFields(cached(), 1, 14);
    }

    @Test void offlineCalculationLeavesStatsCacheAndListenersUntouched() throws Exception {
        seed(1, 0);
        chars.addXpAsync(id, 100, epoch).join();
        chars.unloadPlayer(id).join();
        stats.invalidate(id);
        var calls = new AtomicInteger();
        stats.registerListener((uuid, old, next) -> calls.incrementAndGet());
        assertNotNull(stats.calculateSnapshotOnly(reopened()));
        assertTrue(stats.getStats(id).isEmpty());
        assertEquals(0, calls.get());
    }
}
