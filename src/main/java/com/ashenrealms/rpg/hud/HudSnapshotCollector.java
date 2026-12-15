package com.ashenrealms.rpg.hud;

import com.ashenrealms.rpg.combat.CombatLife;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceSnapshot;
import com.ashenrealms.rpg.skills.CombatSkillBridge;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.Optional;
import java.util.UUID;
import java.util.function.Function;

/** Sample on the gameplay owner thread after CombatLife.tick() and CombatSkillBridge.advance(). */
public final class HudSnapshotCollector {
    private final Function<UUID, Optional<ResourceSnapshot>> resources;
    private final CombatLife combat;
    private final CombatSkillBridge skills;

    public HudSnapshotCollector(ResourceManager resources, CombatLife combat, CombatSkillBridge skills) {
        this(resources::getSnapshot, combat, skills);
    }

    HudSnapshotCollector(Function<UUID, Optional<ResourceSnapshot>> resources, CombatLife combat, CombatSkillBridge skills) {
        this.resources = resources;
        this.combat = combat;
        this.skills = skills;
    }

    public Optional<HudPlayerSnapshot> collect(Life owner, boolean ready, String skill, int slot, long now) {
        if (!combat.current(owner.session()) || !owner.equals(skills.lifeOf(owner.id()))) return Optional.empty();
        var values = resources.apply(owner.id());
        if (values.isEmpty()) return Optional.empty();
        var casts = skills.casts();
        var status = combat.peekStatus(owner.session(), now);
        return Optional.of(new HudPlayerSnapshot(owner, now, ready, new HudPlayerSnapshot.Readings(values.get()),
                status, skill, slot, casts.peekCooldownView(owner.session(), skill, slot, now),
                casts.executor().peekBuffView(owner, now)));
    }
}
