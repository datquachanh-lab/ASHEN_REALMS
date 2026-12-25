package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class MapRouteTest {
    private static int at(int x,int z){return (64+z)*128+64+x;}
    @Test void zoomAndNegativeCoordinates(){
        for(int zoom:new int[]{1,2,4,8}){
            var map=new MapRoute(-90,20,List.of(new Site(-90,0,20-20*zoom)),true);
            var pixels=map.paint(new byte[16384],zoom,127);
            assertEquals(MapRoute.WHITE,pixels[at(0,-20)]);
            assertEquals(MapRoute.GOLD,pixels[at(2,-20)]);
            assertEquals(MapRoute.LIGHT,pixels[at(0,-10)]);
            assertEquals(0,pixels[at(0,10)]);
        }
    }
    @Test void routeFollowsCornerAndPreservesViewerAndTerrain(){
        byte[] terrain=new byte[16384];
        Arrays.fill(terrain,(byte)11);
        var original=terrain.clone();
        var sites=new ArrayList<>(List.of(new Site(20,0,0),new Site(20,0,24)));
        var route=new MapRoute(0,0,sites,true);
        sites.clear();
        var pixels=route.paint(terrain,1,127);
        assertArrayEquals(original,terrain);
        assertEquals(11,pixels[at(1,0)]);
        assertEquals(11,pixels[at(10,12)]);
        assertEquals(MapRoute.LIGHT,pixels[at(20,12)]);
        assertEquals(MapRoute.LIGHT,pixels[at(10,0)]);
        assertArrayEquals(Arrays.copyOf(original,128),Arrays.copyOf(pixels,128));
    }
    @Test void offscreenArrowAndNoFalseFinish(){
        var route=new MapRoute(0,0,List.of(new Site(200,64,0)),true);
        assertEquals(MapRoute.WHITE,route.paint(new byte[16384],1,127)[at(57,0)]);
        var shortLeg=new MapRoute(0,0,List.of(new Site(20,64,0)),false);
        assertEquals(MapRoute.LIGHT,shortLeg.paint(new byte[16384],1,127)[at(20,0)]);
        var tiny=new byte[128];
        assertSame(tiny,route.paint(tiny,1,127));
    }
    @Test void nexusPathsEndAtCorrectPortal(){
        for(var gate:TowerDirectory.Gate.values()){
            var path=NexusWalk.mapPath(gate.route,0,12);
            assertFalse(path.isEmpty(),gate.name());
            int x=0,z=12;
            for(var s:path){
                assertTrue(s.x()==x || s.z()==z);
                x=s.x();z=s.z();
            }
            assertEquals(gate.route.origin.x(),x);
            assertEquals(gate.route.origin.z(),z);
            assertTrue(NexusWalk.mapPath(gate.route,500,500).isEmpty());
        }
    }
    @Test void previewDoesNotAdvanceActualJourney(@org.junit.jupiter.api.io.TempDir java.nio.file.Path dir)throws Exception{
        for(int f=1;f<=7;f++){
            var world=com.ashenrealms.rpg.world.TowerPortal.FLOORS.get(f-1);
            var input=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            java.nio.file.Files.writeString(input,"world: "+world+"\nterrain: v4\n");
            var atlas=f==1?com.ashenrealms.rpg.world.valthera.Valthera.load(input).atlas()
                    :com.ashenrealms.rpg.world.HuntingAtlas.upper(f,dir);
            var guardian=GuardianRoad.match(f,atlas);
            var roads=FarmRoad.routes(f,atlas);
            assertEquals(6,roads.size());
            for(var road:roads){
                var walk=guardian.new Follow(road);
                var city=atlas.city();
                assertEquals(GuardianRoad.State.WALK,walk.sample(0,city.x()+.5,city.y(),city.z()+.5));
                var original=walk.target();
                var plan=walk.preview(GuardianRoad.Pad.NORMAL);
                assertSame(original,walk.target());
                assertEquals(original.site(),plan.points().getFirst());
                assertTrue(plan.complete(),world+" "+plan);
                assertEquals(GuardianRoad.State.WAIT,walk.sample(1,city.x()+.5,city.y(),city.z()+.5));
            }
        }
    }
}
