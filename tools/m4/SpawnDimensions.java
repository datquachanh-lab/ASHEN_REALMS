import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.util.*;
import java.nio.file.*;

class SpawnDimensions {
    public static void main(String[] args) throws Exception {
        var root=Path.of(args[0]);
        var first=Valthera.load(root.resolve("valthera-layout.yml"));
        var upper=TowerBestiary.load();
        for(int floor=1;floor<=7;floor++){
            var atlas=floor==1?first.atlas():HuntingAtlas.upper(floor,root);
            String world=TowerPortal.FLOORS.get(floor-1);
            for(int i=0;i<6;i++){
                var zone=atlas.zones().get(i);
                var keys=new ArrayList<>(zone.normal());
                keys.add(zone.elite());
                for(var key:keys){
                    var shape=floor==1?first.clearance(key):upper.require(world,key).clearance();
                    System.out.println(world+" "+(i+1)+" "+key+" "+(shape.radius()*2+1)+" "+shape.height());
                }
            }
        }
    }
}
