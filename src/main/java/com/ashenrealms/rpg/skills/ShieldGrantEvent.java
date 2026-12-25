package com.ashenrealms.rpg.skills;

import java.util.UUID;

public record ShieldGrantEvent(UUID eventId, UUID grantId, String sourceId, UUID casterId, UUID recipientId,
                               Kind kind, double absorbedAmount, boolean hadAbsorbedAnyHit, boolean meleeHit) {
    public enum Kind { ABSORBED, BROKEN, EXPIRED, REPLACED, CLEARED }
}
