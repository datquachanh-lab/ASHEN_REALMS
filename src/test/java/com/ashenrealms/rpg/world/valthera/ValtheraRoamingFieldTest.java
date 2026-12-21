package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import java.nio.file.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraRoamingFieldTest {
    private static Point at(Site s){return new Point(s.x()+.5,s.z()+.5);}
    @Test void originalFieldRequiredForBothParties(@TempDir Path dir)throws Exception{
        Path input=dir.resolve("valthera-layout.yml");
        Files.writeString(input,"world: floor_01_valthera\nterrain: v4\n");
        var rules=Valthera.load(input);
        var atlas=rules.atlas();
        assertTrue(atlas.terrainV4());
        for(int i=0;i<6;i++){
            var home=at(atlas.waypoint(i).orElseThrow());
            var gate=at(atlas.gate(i));
            assertSame(atlas.zones().get(i),rules.zone(home));
            assertNull(rules.zone(gate));
            assertFalse(rules.sameRoamingField(gate,gate));
            assertFalse(rules.sameRoamingField(home,gate));
            assertFalse(rules.sameRoamingField(home,at(atlas.city())));
            assertFalse(rules.sameRoamingField(home,at(atlas.arena())));
            for(var area:atlas.territories())assertFalse(rules.sameRoamingField(home,at(area.center())));
            for(int j=0;j<6;j++)assertEquals(i==j,rules.sameRoamingField(home,at(atlas.waypoint(j).orElseThrow())));
            Point prior=home;
            boolean crossed=false;
            for(int n=1;n<=256;n++){
                var p=new Point(home.x()+(gate.x()-home.x())*n/256,home.z()+(gate.z()-home.z())*n/256);
                if(rules.zone(p)==null){
                    assertTrue(prior.distance(p)<1);
                    assertTrue(rules.sameRoamingField(home,prior));
                    assertFalse(rules.sameRoamingField(prior,p));
                    assertFalse(rules.sameRoamingField(p,prior));
                    crossed=true;
                    break;
                }
                prior=p;
            }
            assertTrue(crossed);
        }
    }
    @Test void classicRetainsItsExistingChecks()throws Exception{
        var classic=Valthera.load();
        assertFalse(classic.atlas().terrainV4());
        assertTrue(classic.sameRoamingField(new Point(0,0),new Point(-100,50)));
    }
}
