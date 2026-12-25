package com.ashenrealms.rpg.skills;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import java.util.OptionalLong;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static org.junit.jupiter.api.Assertions.*;

class DodgeAdmissionTest extends KitFixture {
    @Test void independentWindowsOpenAtFourAndEightTenths() {
        last=OptionalLong.of(0);
        var a=forSkill("shadow_step",5); step(.399);
        assertTrue(arb.start(a,1,"basic_ranger").isEmpty());
        step(.001); cast(a,"basic_ranger"); step(.399);
        assertTrue(arb.start(a,5,"shadow_step").isEmpty());
        step(.001); cast(a,"shadow_step");
        assertEquals(.15,effect(Effect.SPEED).value()); assertEquals(2,effect(Effect.SPEED).seconds());
        assertEquals(7,effect(Effect.TELEPORT).value()); assertEquals(2,applied.size());
    }
    @ParameterizedTest @CsvSource({"false,true,true,0,false","true,false,true,0,false","true,true,false,0,false",
            "true,true,true,1.51,false","true,true,true,-1.51,false","true,true,true,1.50,true"})
    void invalidBlinkNeverChargesOrStartsCooldown(boolean los,boolean clear,boolean same,double height,boolean valid) {
        blink=new Blink(los,clear,same,height); arb.dodge(owner,false);
        assertEquals(valid,arb.start(forSkill("shadow_step",5),5,"shadow_step").isPresent());
        assertEquals(valid?1:0,charges.size()); assertEquals(valid?1:0,effects(Effect.TELEPORT));
        assertTrue(holds.isEmpty()); assertEquals(valid,arb.remaining(owner.id(),"shadow_step")>0);
    }
}
