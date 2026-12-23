package com.ashenrealms.rpg.world.valthera;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraClearanceTest {
    @Test void dimensionsUseArtAndHost() throws Exception {
        var rules=Valthera.load();
        assertEquals(23,rules.registry().size());
        for(var id:rules.registry().keySet()){
            var s=rules.clearance(id);
            assertTrue(s.height()>=2 && s.height()<=6 && s.radius()>=0 && s.radius()<=2,id);
        }
        assertEquals(new Valthera.Clearance(2,6),rules.clearance(GuardianTrial.ID));
        assertEquals(new Valthera.Clearance(2,3),rules.clearance(Warhound.ID));
        assertEquals(new Valthera.Clearance(1,2),rules.clearance(CrowDive.ID));
        assertEquals(new Valthera.Clearance(1,2),rules.clearance("valthera_rusted_rat"));
    }
    @Test void refuseInvalidAndRetainYawClearance(){
        assertEquals(new Valthera.Clearance(1,3),Valthera.Clearance.of(1,1,2.01));
        assertEquals(new Valthera.Clearance(0,2),Valthera.Clearance.of(.6,.8,1.5));
        assertThrows(IllegalArgumentException.class,()->Valthera.Clearance.of(1,1,Double.NaN));
        assertThrows(IllegalArgumentException.class,()->Valthera.Clearance.of(1,0,2));
    }
    @Test void openAtFeetAllowsThinSnowOnly(){
        assertTrue(ValtheraHost.openAtFeet(block(org.bukkit.Material.AIR,true,0)));
        assertTrue(ValtheraHost.openAtFeet(block(org.bukkit.Material.SNOW,false,1)));
        assertTrue(ValtheraHost.openAtFeet(block(org.bukkit.Material.SNOW,false,2)));
        assertFalse(ValtheraHost.openAtFeet(block(org.bukkit.Material.SNOW,false,3)));
        assertFalse(ValtheraHost.openAtFeet(block(org.bukkit.Material.SNOW,false,8)));
        assertFalse(ValtheraHost.openAtFeet(block(org.bukkit.Material.STONE,false,0)));
        assertFalse(ValtheraHost.openAtFeet(block(org.bukkit.Material.WATER,false,0)));
    }
    private static org.bukkit.block.Block block(org.bukkit.Material type,boolean empty,int snowLayers){
        var cl=ValtheraClearanceTest.class.getClassLoader();
        var data=type==org.bukkit.Material.SNOW
                ?java.lang.reflect.Proxy.newProxyInstance(cl,new Class<?>[]{org.bukkit.block.data.type.Snow.class},
                        (p,m,a)->switch(m.getName()){case "getLayers"->snowLayers;default->null;})
                :null;
        return (org.bukkit.block.Block)java.lang.reflect.Proxy.newProxyInstance(cl,
                new Class<?>[]{org.bukkit.block.Block.class},(p,m,a)->switch(m.getName()){
                    case "isEmpty"->empty;
                    case "getType"->type;
                    case "getBlockData"->data;
                    default->null;
                });
    }
}
