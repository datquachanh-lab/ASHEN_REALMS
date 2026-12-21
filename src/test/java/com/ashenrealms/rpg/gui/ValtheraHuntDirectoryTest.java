package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraHuntDirectoryTest {
    @Test void nativeOnly() throws Exception {
        var book=TowerBestiary.load();
        var all=HuntingAtlas.load();
        var seen=new HashSet<String>();
        for(int i=1;i<=7;i++){
            String world=TowerPortal.FLOORS.get(i-1);
            var atlas=all.get(i);
            var guide=new HuntDirectory(world,atlas,id->{seen.add(id);return book.require(world,id).mob();});
            assertEquals(11,guide.targets().size());
            checkFields(atlas);
            for(var target:guide.targets().values()){
                var s=target.site();
                assertNotNull(s);
                if(target.region() instanceof HuntingAtlas.Territory t)
                    assertSame(t,atlas.territory(s.x()+.5,s.z()+.5));
            }
            assertEquals(atlas.arena(),guide.targets().get(31).site());
            String wrong=TowerPortal.FLOORS.get(i%7);
            assertThrows(IllegalArgumentException.class,()->new HuntDirectory(wrong,atlas,id->fail("Foreign lookup")));
        }
        assertEquals(161,seen.size());
    }
    private static void checkFields(HuntingAtlas.Floor atlas){
        for(int n=0;n<6;n++){
            var s=atlas.waypoint(n).orElseThrow();
            assertSame(atlas.zones().get(n),atlas.zone(s.x()+.5,s.z()+.5));
            assertNull(atlas.territory(s.x()+.5,s.z()+.5));
            assertFalse(atlas.inArena(s.x()+.5,s.z()+.5));
        }
    }
    @Test void relocated() throws Exception {
        var boxes=new ArrayList<List<Integer>>();
        for(int i=0;i<6;i++)boxes.add(List.of(3000+i*160,4000,3120+i*160,4120));
        var map=HuntingAtlas.load(row->row.put("hunt_boxes",boxes)).get(1);
        checkFields(map);
        assertTrue(map.waypoint(0).orElseThrow().x()>=3000);
    }
    @Test void compass(){
        var s=new HuntingAtlas.Site(0,50,0);
        assertTrue(HuntDirectory.bearing(s,.5,20.5).contains("Bắc ~20"));
        assertTrue(HuntDirectory.bearing(s,20.5,.5).contains("Tây ~20"));
        assertTrue(HuntDirectory.bearing(s,-9.5,-9.5).contains("Đông Nam ~14"));
    }
}
