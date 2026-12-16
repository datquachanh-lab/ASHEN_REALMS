package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.TargetKind;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.*;

class ConfirmedContactTest extends BridgeFixture {
    private final List<UUID> contacts=new ArrayList<>();

    private void observe() {
        hits.observe(r -> bridge.claimContactCue(r).ifPresent(c -> contacts.add(c.id())));
    }

    @Test void directPlayerHitIsPublishedBeforeStartReturns() {
        observe();
        aim(target(victim.id()));
        var c=start(owner,"basic_vanguard").cast();
        assertEquals(List.of(c.id()),contacts);
        assertTrue(reports.getFirst().appliedHp()>0);
        assertTrue(bridge.claimContactCue(reports.getFirst()).isEmpty());
        assertTrue(bridge.ownership(c).isPresent());
    }

    @Test void projectileSurvivesEightTickOpening() {
        observe();
        aim(spawn(UUID.randomUUID(),1,TargetKind.MOB,500,100));
        range=14;
        var c=cast(owner,"arcane_bolt");
        step(.499);
        assertTrue(contacts.isEmpty());
        step(.001);
        assertEquals(List.of(c.id()),contacts);
    }

    @Test void meteorKeepsOneContactAcrossTargetsAndGroundTicks() {
        observe();
        aim(spawn(UUID.randomUUID(),1,TargetKind.MOB,5000,100),
                spawn(UUID.randomUUID(),1,TargetKind.MOB,5000,100));
        var c=cast(owner,"meteor_fall");
        assertTrue(contacts.isEmpty());
        step(c.param("descent-sec"));
        assertEquals(2,reports.size());
        step(1);
        assertTrue(reports.size()>2);
        assertEquals(List.of(c.id()),contacts);
    }

    @Test void volleyPublishesFiveReportsAndOneCue() {
        observe();
        aim(spawn(UUID.randomUUID(),1,TargetKind.MOB,5000,100));
        var c=cast(owner,"rapid_volley");
        assertEquals(5,reports.size());
        assertEquals(List.of(c.id()),contacts);
    }

    @ParameterizedTest @ValueSource(strings={"session","caster","target","expired"})
    void staleReceiptCannotStartAVisual(String reason) {
        aim(target(victim.id()));
        cast(owner,"basic_vanguard");
        var r=reports.getFirst();
        assertTrue(r.appliedHp()>0);
        switch(reason) {
            case "session" -> bridge.clearSession(owner);
            case "expired" -> step(31);
            default -> {
                var who=reason.equals("caster")?owner:victim;
                lives.put(who.id(),new SkillPorts.Life(who.session(),2,realm));
            }
        }
        assertTrue(bridge.claimContactCue(r).isEmpty());
    }
}
