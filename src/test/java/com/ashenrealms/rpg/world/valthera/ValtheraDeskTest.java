package com.ashenrealms.rpg.world.valthera;
import com.ashenrealms.rpg.world.TowerPortal;
import static org.junit.jupiter.api.Assertions.*;
import org.junit.jupiter.api.Test;

class ValtheraDeskTest {
    @Test void desksMatchMainMaterials(){
        for(int i=1;i<=7;i++){
            int x=(i-4)*6;
            assertEquals(i,FactionReputation.desk(TowerPortal.HUB,x,100,-32));
            assertEquals(0,FactionReputation.desk(TowerPortal.FINALE,x,100,-32));
            assertEquals(0,FactionReputation.desk(TowerPortal.HUB,x,100,-24));
            assertEquals(0,FactionReputation.desk(TowerPortal.HUB,x+1,100,-32));
            assertEquals("mat_floor_"+(i<6?"0":"")+(i*2-1),FactionReputation.material(i));
        }
        assertThrows(IllegalArgumentException.class,()->FactionReputation.material(8));
    }
}
