package com.ashenrealms.rpg.world;

import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class AetherionModelTest {
    @Test void finaleOnly(){
        String id=MobModels.AETHERION;
        assertEquals(TowerPortal.FINALE,MobModels.nativeWorld(id).orElseThrow());
        assertTrue(MobModels.permits(TowerPortal.FINALE,id,id));
        for(String floor:TowerPortal.FLOORS)assertFalse(MobModels.permits(floor,id,id));
        assertFalse(MobModels.permits("world_nexus",id,id));
        assertFalse(MobModels.permits(TowerPortal.FINALE,null,id));
        assertFalse(MobModels.permits(TowerPortal.FINALE,id,"guardian"));
    }

    @Test void rejectRenamedImpostor(@TempDir Path dir)throws Exception{
        String id=MobModels.AETHERION;
        Path file=Files.writeString(dir.resolve(id+".bbmodel"),"{}");
        assertFalse(MobModels.matches(TowerPortal.FINALE,id,file));
    }
}
