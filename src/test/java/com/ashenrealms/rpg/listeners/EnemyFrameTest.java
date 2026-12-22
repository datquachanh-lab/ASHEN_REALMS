package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Tier;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Shape;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.HashSet;

class EnemyFrameTest {
    private void check(EnemyFrame f) {
        var first=f.at(0);
        assertTrue(first.size()>=3 && first.size()<=24);
        for(double t:new double[]{0,1./3,2./3,1}) {
            var lines=f.at(t);
            assertEquals(first.size(),lines.size());
            for(int i=0;i<lines.size();i++) {
                var s=lines.get(i);
                assertEquals(first.get(i).hue(),s.hue());
                var m=SpellDisplays.transform(s,.71);
                assertTrue(m.isFinite() && m.determinant()>0,f.toString());
            }
        }
    }

    @Test void allRanksAndFloors() {
        for(Tier tier:Tier.values()) for(Shape shape:Shape.values()) {
            var colors=new HashSet<SpellFrame.Hue>();
            for(int floor=1;floor<=7;floor++) {
                var frame=new EnemyFrame(shape,4,shape==Shape.ARC?120:1,tier,floor,false,false);
                assertTrue(colors.add(frame.tint()));
                check(frame);
            }
        }
    }

    @Test void guardianMultiHit() {
        for(var move:FallenGuardian.profile().moves()) for(int hit=0;hit<move.area().hits();hit++) {
            var f=EnemyFrame.from(move,hit,Tier.WORLD_GUARDIAN,1,false);
            check(f);
            if(move.clip().equals(FallenGuardian.SOLARIS))
                assertEquals(hit==0?Shape.ARC:Shape.STRIP,f.shape());
            if(move.clip().equals(FallenGuardian.ECLIPSE) && hit<2)
                assertEquals(hit==0?30:-30,Math.toDegrees(EnemyFrame.offset(move,hit)),1e-6);
        }
        check(new EnemyFrame(Shape.CIRCLE,3,360,Tier.WORLD_GUARDIAN,1,true,false));
    }
}
