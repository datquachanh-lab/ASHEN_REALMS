package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraColumnTest {
    static final class Draw extends Random {
        int rolls;
        public double nextDouble(double bound){return 0;}
        public double nextDouble(double lo,double hi){return Math.pow(21+rolls++,2);}
    }
    @Test void invalidTerrainCanUseLastColumnButNoNinth(){
        var origin=new Point(-80.5,-10.5);
        for(int target:new int[]{1,2,8,9}){
            var rng=new Draw();
            List<Point> seen=new ArrayList<>();
            PaperValthera.huntColumns(origin,18,44,rng,p->{
                seen.add(p);
                return seen.size()==target;
            });
            assertEquals(Math.min(8,target),rng.rolls);
            assertEquals(rng.rolls,seen.size());
            for(int i=0;i<seen.size();i++)assertEquals(new Point(-59.5+i,-10.5),seen.get(i));
        }
    }
    @Test void roundedCentersStayInAnnulusAndOnlyOneDrawIsConsumed(){
        var rng=new SplittableRandom(4291);
        for(int i=0;i<10000;i++){
            var origin=new Point(rng.nextDouble(-600,600),rng.nextDouble(-600,600));
            int[] attempts={0},draws={0};
            PaperValthera.huntColumns(origin,18,44,rng,p->{
                assertTrue(p.distance(origin)>=18&&p.distance(origin)<=44);
                if(++attempts[0]<3)return false;
                draws[0]++;
                return true;
            });
            assertEquals(1,draws[0]);
            assertEquals(3,attempts[0]);
        }
    }
}
