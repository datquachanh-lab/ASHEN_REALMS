package com.ashenrealms.rpg.world;

import com.ashenrealms.rpg.world.valthera.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class TowerHuntLayoutTest {
    @TempDir Path dir;
    private static final String BOXES="[[150,-450,440,-145],[150,145,440,450],[-440,-450,-150,-145],[-440,145,-150,450],[-750,-900,-80,-500],[80,-900,750,-500]]";
    Path path(int floor){return dir.resolve(TowerPortal.FLOORS.get(floor-1)+"-hunts.yml");}
    String config(int floor){return "world: "+TowerPortal.FLOORS.get(floor-1)+"\nhunts: "+BOXES+"\n";}
    @Test void separateWorlds() throws Exception {
        var stock=HuntingAtlas.load();
        var ids=new HashSet<String>();
        for(int n=2;n<=7;n++)Files.writeString(path(n),config(n));
        var forest=new Sylvaris(dir);
        for(int n=2;n<=7;n++){
            UpperHunts hunts=n==2?forest:n==3?new Khazrund(forest.book,dir):new Frontier(forest.book,n,dir);
            var f=hunts.atlas();
            assertEquals(stock.get(n).zones(),f.zones());
            assertEquals(stock.get(n).territories(),f.territories());
            assertEquals(stock.get(n).guardian(),f.guardian());
            assertEquals(stock.get(n).arena(),f.arena());
            assertNull(f.zone(170,0));
            assertNotNull(stock.get(n).zone(170,0));
            assertSame(f.zones().getFirst(),f.zone(440.5,-144.5));
            assertNull(f.zone(441,-144.5));
            for(int i=0;i<6;i++){
                var s=f.waypoint(i).orElseThrow();
                var z=hunts.zone(new Valthera.Point(s.x()+.5,s.z()+.5));
                assertSame(f.zones().get(i),z);
                for(String id:List.of(z.normal().getFirst(),z.elite())){
                    assertTrue(MobModels.permits(hunts.worldName(),id,id));
                    ids.add(id);
                }
            }
        }
        assertTrue(ids.size()>=42);
    }
    @Test void missingIsStockAndOtherFilesAreIgnored() throws Exception {
        Files.writeString(path(3),config(2));
        var f=HuntingAtlas.upper(2,dir);
        assertNotNull(f.zone(170,0));
        assertThrows(java.io.IOException.class,()->HuntingAtlas.upper(3,dir));
        assertThrows(IllegalArgumentException.class,()->HuntingAtlas.upper(1,dir));
    }
    @Test void rejectBadEdits(){
        var ok=config(2);
        for(String bad:List.of(config(4),ok+"loot: 100\n",ok+"world: x\n",ok+"arena: [1,1,1]\n",
            ok.replace("150,-450","150.0,-450"),ok.replace("-900","-1001"),ok.replace("440,-145","200,-145"),
            ok.replace("150,145","150,-200"),ok.replace(BOXES,"[]"),ok.replace("150,-450,440,-145","-48,-48,47,47"))){
            assertDoesNotThrow(()->Files.writeString(path(2),bad));
            assertThrows(Exception.class,()->HuntingAtlas.upper(2,dir),bad);
        }
    }
}
