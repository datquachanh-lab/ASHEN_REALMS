package com.ashenrealms.rpg.character;

/** delta counts credited XP (before spending on levels), or the signed penalty.
 * A null deathId identifies a gain. Unknown row values are represented by level zero.
 */
public record XpResult(Status status, int beforeLevel, int afterLevel, long beforeXp, long afterXp,
                       long appliedDelta, int levelUps, boolean committed, boolean publishedToCache,
                       long sessionEpoch, Long deathId) {
    public enum Status {
        COMMITTED, STALE_SESSION_COMMITTED, NO_CHANGE, DUPLICATE_DEATH_ID, NOT_FOUND,
        INVALID_AMOUNT, INVALID_DEATH_ID, STALE_SESSION, OVERFLOW, PERSISTENCE_FAILED, RECONCILIATION_REQUIRED
    }

    static XpResult unchanged(Status status, int level, long xp, long epoch, Long deathId) {
        return new XpResult(status, level, level, xp, xp, 0, 0, false, false, epoch, deathId);
    }
}
