package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.google.gson.Gson;
import java.io.InputStreamReader;
import java.nio.file.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryGuardianTest {
    record Plan(int floor,int[][] path){}
    @Test void routeAndRally(@TempDir Path dir)throws Exception{
        Plan[] plans;
        try(var reader=new InputStreamReader(getClass().getResourceAsStream("/config/guardian_roads_v4.json"))){
            plans=new Gson().fromJson(reader,Plan[].class);
        }
        assertEquals(7,plans.length);
        var book=TowerBestiary.load();
        var defaults=HuntingAtlas.load();
        for(var plan:plans){
            int f=plan.floor;
            var world=TowerPortal.FLOORS.get(f-1);
            Path input=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(input,"world: "+world+"\nterrain: v4\n");
            var atlas=f==1?Valthera.load(input).atlas():HuntingAtlas.upper(f,dir);
            var road=GuardianRoad.match(f,atlas);
            assertNotNull(road);
            assertNull(GuardianRoad.match(f,defaults.get(f)));
            assertNull(GuardianRoad.match(f%7+1,atlas));
            assertNull(road.next(-950,950));
            assertNull(road.next(Double.NaN,0));
            int[] last=plan.path[plan.path.length-1];
            var end=road.rally();
            {
            var walk=road.new Follow();
            double x=atlas.city().x()+.5,z=atlas.city().z()+.5;
            int t=Integer.MAX_VALUE-4;
            assertEquals(GuardianRoad.State.WALK,walk.sample(t,x,80,z));
            assertEquals(GuardianRoad.State.WAIT,walk.sample(t+9,x,80,z));
            assertEquals(GuardianRoad.State.WAIT,walk.sample(t+10,-950,80,950));
            assertEquals(GuardianRoad.State.WALK,walk.sample(t+100,x,80,z));
            assertEquals(GuardianRoad.State.WALK,walk.sample(t+1290,x,80,z));
            assertEquals(GuardianRoad.State.IDLE,walk.sample(t+1300,x,80,z));
            walk=road.new Follow();
            assertEquals(GuardianRoad.State.LOST,walk.sample(0,-950,80,950));
            walk=road.new Follow();
            assertEquals(GuardianRoad.State.WALK,walk.sample(0,x,80,z));
            assertEquals(GuardianRoad.State.WAIT,walk.sample(10,-950,80,950));
            assertEquals(GuardianRoad.State.LOST,walk.sample(110,-950,80,950));
            assertEquals(GuardianRoad.State.HEIGHT,road.new Follow().sample(0,end.x()+.5,end.y()+8,end.z()+.5));
            assertEquals(GuardianRoad.State.ARRIVED,road.new Follow().sample(0,end.x()+.5,end.y(),end.z()+.5));
            }
            assertEquals(last[0],end.x());assertEquals(last[1],end.z());
            if(f<=3)assertEquals(atlas.arena().z()-8,end.z());
            else assertEquals(new Frontier(book,f,dir).rally(),end);
            var at=road.next(end.x()+.5,end.z()+.5);
            assertTrue(at.showY());
            assertEquals(end,at.site());
            assertEquals(end,road.next(atlas.arena().x()+.5,atlas.arena().z()+.5).site());
            for(int i=1;i<plan.path.length;i++){
                var a=plan.path[i-1];var b=plan.path[i];
                int n=(int)Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1]));
                for(int k=0;k<n;k++){
                    double x=a[0]+.5+(b[0]-a[0])*(double)k/n;
                    double z=a[1]+.5+(b[1]-a[1])*(double)k/n;
                    var step=road.next(x,z);
                    assertNotNull(step,"off route "+f+" "+i);
                    if(!step.showY())assertTrue(Math.hypot(step.site().x()+.5-x,step.site().z()+.5-z)>1);
                }
            }
            var cursor=atlas.city();
            for(int turn=0;turn<=plan.path.length&&!cursor.equals(end);turn++)
                cursor=road.next(cursor.x()+.5,cursor.z()+.5).site();
            assertEquals(end,cursor);
        }
    }
}
