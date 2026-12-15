package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.stats.DamageInput;
import org.junit.jupiter.api.Test;
import java.lang.reflect.Proxy;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class SkillExtensionCompositionTest {
    @Test void legacyAndKitComposeAndDetachWithSingleConsumerAndDeathDelivery() throws Exception {
        var victim=new SessionKey(UUID.randomUUID(),1);var guardian=new SessionKey(UUID.randomUUID(),1);
        Map<String,Integer> legacy=new HashMap<>(), kit=new HashMap<>();
        var base=provider(legacy,guardian,true,false);
        var extension=provider(kit,guardian,false,true);
        var chain=new PaperCombat.Contributions(k->42);
        chain.base(base);
        var handle=chain.register(extension);
        assertTrue(chain.duel(null,null));assertTrue(chain.safe(null));assertTrue(chain.arena(null));
        assertTrue(chain.parry(victim));assertEquals(1,legacy.get("parry"));assertNull(kit.get("parry"));
        assertEquals(guardian,chain.bond(victim));assertNull(kit.get("bond"));
        assertEquals(.3,chain.fireElement(victim).bonus(),1e-9);
        chain.durability(victim);chain.durability(victim);
        assertEquals(1,legacy.get("durability"));assertEquals(1,kit.get("durability"));
        handle.close();handle.close();assertFalse(chain.safe(null));assertTrue(chain.duel(null,null));
        assertEquals(.1,chain.fireElement(victim).bonus(),1e-9);
        chain.base(extension);assertTrue(chain.safe(null));assertFalse(chain.duel(null,null));
    }
    private PaperCombat.Extensions provider(Map<String,Integer> calls,SessionKey guardian,boolean base,boolean kit) {
        return (PaperCombat.Extensions)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{PaperCombat.Extensions.class},(proxy,m,args)->{
            calls.merge(m.getName(),1,Integer::sum);
            return switch(m.getName()) {
                case "parry","duel" -> base; case "safe","arena" -> kit; case "bond" -> guardian;
                case "fireElement" -> new DamageInput.Element(base?.1:.2,0);
                case "durability" -> null; default -> throw new AssertionError(m);
            };
        });
    }
}
