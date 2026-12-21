package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import com.ashenrealms.rpg.gui.HuntDirectory.Activity;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import static org.junit.jupiter.api.Assertions.*;

class HuntActivityTest {
    @Test void appliesRealCapsAndRejectsInconsistentSamples() throws Exception {
        var rules=Valthera.load();
        var p=new Valthera.Point(10,2);
        var w=TowerPortal.FLOORS.getFirst();
        assertTrue(Activity.snapshot(w,p,5,119,rules).room());
        assertFalse(Activity.snapshot(w,p,6,6,rules).room());
        assertFalse(Activity.snapshot(w,p,0,120,rules).room());
        assertNull(Activity.snapshot(w,p,3,2,rules));
        assertNull(Activity.snapshot(w,p,-1,0,rules));
    }

    @Test void onlyCurrentFieldUsesSnapshotAcrossSevenFloors(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        var rules=Valthera.load();
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            Path file=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(file,"world: "+world+"\nterrain: v4\n");
            var atlas=f==1?Valthera.load(file).atlas():HuntingAtlas.upper(f,dir);
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob());
            for(int i=0;i<6;i++){
                var target=atlas.waypoint(i).orElseThrow();
                double x=target.x()+.5,z=target.z()+.5;
                var p=new Valthera.Point(x,z);
                var sample=Activity.snapshot(world,p,2,3,rules);
                var lines=guide.activityLines(sample,i,x,z);
                assertEquals(2,lines.size());
                assertTrue(lines.getFirst().contains("2 quái trong 44 khối"));
                assertTrue(lines.getLast().contains("18–44 khối"));
                assertTrue(lines.getLast().contains("5 giây ở 20 TPS"));
                assertTrue(guide.activityLines(null,i,x,z).isEmpty());
                assertTrue(guide.activityLines(sample,(i+1)%6,x,z).isEmpty());
                assertTrue(guide.activityLines(sample,i,x+1,z).isEmpty());
                assertTrue(guide.activityLines(sample,i,Double.NaN,z).isEmpty());
                assertTrue(guide.activityLines(Activity.snapshot(TowerPortal.HUB,p,2,2,rules),i,x,z).isEmpty());
                var full=guide.activityLines(Activity.snapshot(world,p,6,6,rules),i,x,z);
                assertTrue(full.getLast().contains("giới hạn"));
                assertFalse(full.getLast().contains("giây"));
            }
        }
    }

    @Test void cityAndArenaNeverShowHuntPressure(@TempDir Path dir)throws Exception{
        var w=TowerPortal.FLOORS.getFirst();
        var layout=dir.resolve("valthera-layout.yml");
        Files.writeString(layout,"world: "+w+"\nterrain: v4\n");
        var rules=Valthera.load(layout);
        var guide=new HuntDirectory(w,rules.atlas(),rules.registry()::get);
        var town=rules.atlas().city();
        for(var p:java.util.List.of(new Valthera.Point(town.x(),town.z()),rules.arenaCenter())){
            var snapshot=Activity.snapshot(w,p,2,2,rules);
            for(int i=0;i<6;i++)assertTrue(guide.activityLines(snapshot,i,p.x(),p.z()).isEmpty());
        }
    }
}
