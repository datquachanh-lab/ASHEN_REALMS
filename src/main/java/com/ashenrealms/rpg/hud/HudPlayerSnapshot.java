package com.ashenrealms.rpg.hud;

import com.ashenrealms.rpg.combat.CombatLife;
import com.ashenrealms.rpg.resources.ResourceSnapshot;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.CastArbiter;
import com.ashenrealms.rpg.skills.PassiveEngine;
import com.ashenrealms.rpg.skills.SkillPorts.Life;

import java.util.Objects;

/** A single owner-thread sample; Life contains the UUID, epoch, generation and world. */
public record HudPlayerSnapshot(Life life, long sampleNanos, boolean ready, Readings resources,
                                CombatLife.Status combat, String activeSkillId, int activeSlot,
                                CastArbiter.CooldownView cooldown, PassiveEngine.BuffView buffs) {
    public HudPlayerSnapshot {
        Objects.requireNonNull(life);
        Objects.requireNonNull(combat);
        Objects.requireNonNull(cooldown);
        Objects.requireNonNull(buffs);
        if (!resources.snapshot().getOwnerUuid().equals(life.id())) throw new IllegalArgumentException("Wrong resource owner");
        activeSkillId = Objects.requireNonNullElse(activeSkillId, "");
    }

    /** ResourceSnapshot is immutable but uses identity equality. Compare its sampled values here. */
    public record Readings(ResourceSnapshot snapshot) {
        public Readings { Objects.requireNonNull(snapshot); }

        @Override public boolean equals(Object other) {
            if (!(other instanceof Readings that) || !snapshot.getOwnerUuid().equals(that.snapshot.getOwnerUuid())) return false;
            for (ResourceType type : ResourceType.values()) {
                if (Double.compare(snapshot.getCurrent(type), that.snapshot.getCurrent(type)) != 0
                        || Double.compare(snapshot.getMax(type), that.snapshot.getMax(type)) != 0) return false;
            }
            return true;
        }

        @Override public int hashCode() {
            int hash = snapshot.getOwnerUuid().hashCode();
            for (ResourceType type : ResourceType.values()) {
                hash = 31 * hash + Double.hashCode(snapshot.getCurrent(type));
                hash = 31 * hash + Double.hashCode(snapshot.getMax(type));
            }
            return hash;
        }
    }
}
