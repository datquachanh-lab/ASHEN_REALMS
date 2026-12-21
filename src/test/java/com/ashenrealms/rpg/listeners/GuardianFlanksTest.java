package com.ashenrealms.rpg.listeners;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class GuardianFlanksTest {
    @Test void sevenWidthsBothSidesAndShiftedGuardians(){
        for(int[] pair:new int[][]{{2,1},{4,1},{11,2},{7,1},{27,1},{28,1}}){
            for(int dx=-8;dx<=8;dx++)for(int dz=-8;dz<=8;dz++){
                var b=new GuardianArena.Footprint(-80+dx,-200+dz,pair[0]);
                for(int side:new int[]{-5,5}){
                    int x=b.flank(-80,-200,side,pair[1]);
                    assertFalse(b.overlaps(x,-200,pair[1]));
                    if(!b.overlaps(-80+side,-200,pair[1]))assertEquals(-80+side,x);
                    else assertTrue(b.overlaps(x-Integer.signum(side),-200,pair[1]));
                }
            }
        }
    }
    @Test void sharedCornerIsOccupied(){
        var b=new GuardianArena.Footprint(-12,10,28);
        assertTrue(b.overlaps(17,39,1));
        assertFalse(b.overlaps(18,39,1));
        assertFalse(b.overlaps(17,40,1));
    }
}
