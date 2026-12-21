package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.*;
import org.junit.jupiter.api.Test;
import java.nio.file.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraModelOwnershipTest {
    @Test void allSevenWorldsAndAllModelPairs() throws Exception {
        var origins=new HashMap<String,String>();
        for(var e:HuntingAtlas.load().entrySet()){
            var f=e.getValue();
            var group=new HashSet<>(f.lairs().keySet());
            group.add(f.guardian());
            for(var z:f.zones()){group.addAll(z.normal());group.add(z.elite());}
            assertEquals(23,group.size());
            for(var id:group)assertNull(origins.put(id,TowerPortal.FLOORS.get(e.getKey()-1)));
        }
        assertEquals(161,origins.size());
        origins.forEach((id,world)->{
            for(String map:TowerPortal.FLOORS)assertEquals(world.equals(map),MobModels.permits(map,id,id));
            for(String model:origins.keySet())assertEquals(id.equals(model),MobModels.permits(world,id,model));
            assertFalse(MobModels.permits("world_nexus",id,id));
        });
    }
    @Test void rejectRenamedFilesUnknownSpeciesAndSwappedGuardians(@org.junit.jupiter.api.io.TempDir Path dir)throws Exception{
        var world=TowerPortal.FLOORS.getFirst();
        String name="valthera_ash_boar";
        assertFalse(MobModels.matches(world,name,Files.writeString(dir.resolve(name+".bbmodel"),"swapped")));
        assertFalse(MobModels.permits(world,"valthera_unlisted","valthera_unlisted"));
        assertFalse(MobModels.permits("floor_06_noctharis","noctharis_veiled_prophet","noctharis_veiled_prophet"));
        assertThrows(java.io.IOException.class,()->HuntingAtlas.load(row->{
            row.put("guardian","sylvaris_ancient_forest_warden");
        }));
    }
}
