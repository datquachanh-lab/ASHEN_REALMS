package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import java.nio.file.*;
import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class FloorArrivalTest {
    static List<String> actions(Component c){
        return c.children().stream().map(Component::clickEvent).filter(Objects::nonNull)
                .peek(e->assertEquals(ClickEvent.Action.RUN_COMMAND,e.action())).map(ClickEvent::value).toList();
    }
    @Test void arrivalFollowsCurrentCompassAtEveryLevel(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        for(int f=2;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(world+"-hunts.yml"),"world: "+world+"\nterrain: v4\n");
            var atlas=HuntingAtlas.upper(f,dir);
            var g=new HuntDirectory(world,atlas,id->book.require(world,id).mob());
            var pad=TowerPortal.upperTown(world);
            double x=pad.x()+.5,z=pad.z()+.5;
            int y=pad.y();
            for(int level=atlas.minLevel();level<=atlas.maxLevel();level++){
                var msg=g.arrival(world,2,level,x,y,z);
                String line=PlainTextComponentSerializer.plainText().serialize(msg);
                int i=g.tip(x,z,level).index();
                assertTrue(line.contains("Bãi "+(i+1)+" · "+atlas.zones().get(i).name()),line);
                assertTrue(level>=atlas.low(i) && level<=atlas.high(i),line);
                assertEquals(List.of("/ashen quest guide","/ashen hunt guide","/ashen hunt"),actions(msg),line);
                assertNotNull(g.route(2,22,level,x,z));
            }
            var below=g.arrival(world,2,atlas.minLevel()-1,x,y,z);
            assertEquals(List.of("/ashen quest guide","/ashen hunt"),actions(below));
            assertTrue(PlainTextComponentSerializer.plainText().serialize(below).contains("Ưu tiên nhiệm vụ"));
            assertNull(g.arrival(world,0,atlas.minLevel(),x,y,z));
            assertNull(g.arrival(TowerPortal.HUB,2,atlas.minLevel(),x,y,z));
            assertNull(g.arrival(world,2,atlas.minLevel(),x+13,y,z));
            assertNull(g.arrival(world,2,atlas.minLevel(),x,y+4,z));
            assertNull(g.arrival(world,2,atlas.minLevel(),Double.NaN,y,z));
            assertNull(g.arrival(world,2,0,x,y,z));
        }
    }
}
