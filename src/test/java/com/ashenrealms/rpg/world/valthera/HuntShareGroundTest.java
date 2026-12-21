package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import java.nio.file.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class HuntShareGroundTest {
    private static Point at(HuntingAtlas.Site s){return new Point(s.x()+.5,s.z()+.5);}
    private static HuntingAtlas.Floor load(int f,Path dir)throws Exception{
        String world=TowerPortal.FLOORS.get(f-1);
        Path file=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
        Files.writeString(file,"world: "+world+"\nterrain: v4\n");
        return f==1?Valthera.load(file).atlas():HuntingAtlas.upper(f,dir);
    }
    private static void boundary(HuntingAtlas.Floor map,Point inside,Point outside){
        double delta=inside.distance(outside);
        assertTrue(delta>0 && delta<1);
        for(boolean active:new boolean[]{true,false}){
            assertTrue(HuntShare.withinGround(map,inside,inside,1024,active));
            assertFalse(HuntShare.withinGround(map,inside,inside,Math.nextUp(1024.0),active));
            assertFalse(HuntShare.withinGround(map,outside,inside,delta*delta,active));
            assertFalse(HuntShare.withinGround(map,inside,outside,delta*delta,active));
        }
    }
    @Test void fieldEdgesAcrossSevenWorlds(@TempDir Path dir)throws Exception{
        for(int f=1;f<=7;f++){
            var map=load(f,dir);
            assertTrue(map.terrainV4());
            for(int i=0;i<6;i++){
                var zone=map.zones().get(i);
                var a=at(map.waypoint(i).orElseThrow());
                var b=at(map.gate(i));
                assertSame(zone,map.zone(a.x(),a.z()));
                assertNull(map.zone(b.x(),b.z()));
                assertFalse(HuntShare.withinGround(map,b,b,0,false));
                for(int j=0;j<16;j++){
                    var mid=new Point((a.x()+b.x())/2,(a.z()+b.z())/2);
                    if(map.zone(mid.x(),mid.z())==zone)a=mid;else b=mid;
                }
                boundary(map,a,b);
            }
        }
    }
    @Test void lairEdgesAcrossSevenWorlds(@TempDir Path dir)throws Exception{
        int count=0;
        for(int f=1;f<=7;f++){
            var map=load(f,dir);
            for(var den:map.territories()){
                var a=at(den.center());
                assertSame(den,map.territory(a.x(),a.z()));
                var b=new Point(a.x()+den.radius()*3+1,a.z());
                assertNotSame(den,map.territory(b.x(),b.z()));
                for(int j=0;j<16;j++){
                    var mid=new Point((a.x()+b.x())/2,a.z());
                    if(map.territory(mid.x(),mid.z())==den)a=mid;else b=mid;
                }
                boundary(map,a,b);
                count++;
            }
        }
        assertEquals(28,count);
    }
    @Test void legacyProximityAndInvalidDistances()throws Exception{
        var map=Valthera.load().atlas();
        var city=at(map.city());
        assertFalse(map.terrainV4());
        assertTrue(HuntShare.withinGround(map,city,city,0,false));
        assertFalse(HuntShare.withinGround(map,city,city,0,true));
        for(double d:new double[]{Double.NaN,Double.POSITIVE_INFINITY,-1,1025})
            assertFalse(HuntShare.withinGround(map,city,city,d,false));
    }
}
