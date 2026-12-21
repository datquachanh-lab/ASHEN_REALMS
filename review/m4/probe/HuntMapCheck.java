import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.valthera.Valthera;
import com.ashenrealms.rpg.world.MobModels;
import java.util.*;

class HuntMapCheck {
    public static void main(String[] args) throws Exception {
        if(args.length==1){
            var rules=Valthera.load(java.nio.file.Path.of(args[0]));
            verifySpawns(rules);
            var map=rules.atlas();
            print(map);
            var boss=map.arena();
            System.out.println(List.of(boss.x(),boss.y(),boss.z()));
            var start=rules.firstHunt();
            System.out.println(List.of(start.x(),start.z()));
            return;
        }
        var towers=HuntingAtlas.load();
        for(int i=1;i<=7;i++)print(towers.get(i));
        var moved=HuntingAtlas.load(row->{
            var site=towers.get(1).waypoint(4).orElseThrow();
            row.put("arena",List.of(site.x(),74,site.z()));
        });
        print(moved.get(1));
    }
    static void verifySpawns(Valthera rules){
        var rng=new Random(5351);
        var map=rules.atlas();
        var registry=new HashSet<String>();
        for(int i=0;i<6;i++){
            var s=map.waypoint(i).orElseThrow();
            var player=new Valthera.Point(s.x()+.5,s.z()+.5);
            var zone=map.zones().get(i);
            var expected=new HashSet<>(zone.normal());
            expected.add(zone.elite());
            var seen=new HashSet<String>();
            for(int j=0;j<8;j++){
                double angle=j*Math.PI/4;
                var ground=new Valthera.Point(player.x()+28*Math.cos(angle),player.z()+28*Math.sin(angle));
                var site=new Valthera.SpawnSite(player,ground,0,0,0);
                for(int k=0;k<250;k++){
                    String id=rules.spawn(site,rng).orElseThrow().id();
                    if(!MobModels.permits("floor_01_valthera",id,id))throw new AssertionError(id);
                    seen.add(id);
                }
            }
            if(!seen.equals(expected))throw new AssertionError(zone.name()+" "+seen);
            registry.addAll(seen);
        }
        if(registry.size()!=18)throw new AssertionError(registry);
    }
    static void print(HuntingAtlas.Floor f){
        var positions=new ArrayList<List<Integer>>();
        for(int i=0;i<6;i++){
            var s=f.waypoint(i).orElseThrow();
            positions.add(List.of(s.x(),s.z()));
        }
        System.out.println(positions);
    }
}
