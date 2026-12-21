package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.world.valthera.Valthera.Tier.*;

class ValtheraSurgeTest {
    private Random draw(double roll) {
        return new Random(3) {
            @Override public double nextDouble(){return roll;}
        };
    }
    @Test void floorAndTierBoundaries(){
        var original=Map.of("mat_floor_01",2);
        for(int i=1;i<=7;i++){
            var key="stone_t"+Math.min(i,6);
            var expected=Map.of("mat_floor_01",2,key,1);
            assertEquals(expected,AshenSurge.roll(original,i,NORMAL,1,draw(.01999)));
            assertSame(original,AshenSurge.roll(original,i,NORMAL,1,draw(.02)));
            assertEquals(expected,AshenSurge.roll(original,i,ELITE,1,draw(.04999)));
            assertSame(original,AshenSurge.roll(original,i,ELITE,1,draw(.05)));
            assertSame(original,AshenSurge.roll(original,i,ELITE,.5,draw(.025)));
        }
    }
    @Test void preserveGuaranteedAwardsAndNoExtraRandomDraw(){
        var both=Map.of("mat_floor_01",2,"stone_t1",2);
        var none=Map.<String,Integer>of();
        assertSame(both,AshenSurge.roll(both,1,NORMAL,1,null));
        assertSame(none,AshenSurge.roll(none,1,NORMAL,0,null));
        assertSame(none,AshenSurge.roll(none,2,MINI_BOSS,1,null));
        assertSame(none,AshenSurge.roll(none,3,WORLD_GUARDIAN,1,null));
        assertThrows(IllegalArgumentException.class,()->AshenSurge.roll(none,8,NORMAL,1,null));
    }
}
