package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.TargetKind;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.SkillPorts.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraCastTest extends BridgeFixture {
    private final List<Cast> during = new ArrayList<>();

    private void listen() {
        hits.observe(report -> bridge.publishingMobCast(report).ifPresent(during::add));
    }

    @Test void lethalBasicPreservesGenerationBeforeStartReturns() {
        listen();
        var mob = spawn(UUID.randomUUID(),1,TargetKind.MOB,1,100);
        aim(mob);
        var actor = new Actor(owner,"vanguard","human",6,100,
                resources.getMax(owner.id(),ResourceType.HP),0,Map.of("STR",20.),19);
        var token = bridge.casts().start(actor,1,"basic_vanguard").orElseThrow();
        assertEquals(List.of(token.cast()),during);
        assertEquals(19,during.getFirst().actor().characterGeneration());
        assertFalse(registry.alive(mob));
        assertTrue(bridge.publishingMobCast(reports.getFirst()).isEmpty());
    }
    @Test void playerHitIsNotAMobPublication() {
        listen();
        aim(target(victim.id()));
        cast(owner,"basic_vanguard");
        assertFalse(reports.isEmpty());
        assertTrue(during.isEmpty());
    }
    @Test void delayedProjectileCannotBecomeNewLifeKill() {
        listen();
        aim(spawn(UUID.randomUUID(),1,TargetKind.MOB,1,100));
        range=14;
        cast(owner,"arcane_bolt");
        lives.put(owner.id(),new Life(owner.session(),owner.generation()+1,realm));
        step(1);
        assertTrue(during.isEmpty());
    }
    @Test void areaTargetsHaveSeparateLivePublications() {
        listen();
        aim(spawn(UUID.randomUUID(),1,TargetKind.MOB,5000,100),
            spawn(UUID.randomUUID(),1,TargetKind.MOB,5000,100));
        var cast=cast(owner,"meteor_fall");
        step(cast.param("descent-sec"));
        assertEquals(List.of(cast,cast),during);
        assertNotEquals(reports.getFirst().targetId(),reports.getLast().targetId());
        assertTrue(reports.stream().allMatch(hit->bridge.publishingMobCast(hit).isEmpty()));
    }
}
