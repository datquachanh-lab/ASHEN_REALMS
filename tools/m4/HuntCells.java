import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.google.gson.Gson;
import java.nio.file.*;
import java.util.*;

class HuntCells {
    public static void main(String[] args)throws Exception{
        var dir=Path.of(args[0]);
        var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        if(rules.minDistance()!=18||rules.maxDistance()!=44)throw new AssertionError();
        var data=new ArrayList<List<int[]>>();
        for(int f=1;f<=7;f++){
            var a=f==1?rules.atlas():HuntingAtlas.upper(f,dir);
            if(!a.terrainV4())throw new AssertionError();
            for(int i=0;i<6;i++){
                var c=a.waypoint(i).orElseThrow();
                var zone=a.zones().get(i);
                List<int[]> spans=new ArrayList<>();
                for(int z=c.z()-160;z<=c.z()+160;z++){
                    int start=Integer.MIN_VALUE;
                    for(int x=c.x()-160;x<=c.x()+160;x++){
                        if(a.zone(x+.5,z+.5)==zone){
                            if(Math.abs(x-c.x())==160||Math.abs(z-c.z())==160)throw new AssertionError("bounds");
                            if(start==Integer.MIN_VALUE)start=x;
                        }else if(start!=Integer.MIN_VALUE){
                            spans.add(new int[]{z,start,x-1});start=Integer.MIN_VALUE;
                        }
                    }
                }
                if(spans.isEmpty())throw new AssertionError();
                data.add(spans);
            }
        }
        System.out.println(new Gson().toJson(data));
    }
}
