package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerBestiary;
import com.ashenrealms.rpg.world.valthera.ForestWarden;
import com.ashenrealms.rpg.world.valthera.Frontier;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import org.bukkit.Location;
import org.bukkit.util.Vector;
import org.junit.jupiter.api.Test;
import java.util.ArrayList;
import java.util.List;
import static java.lang.Math.*;
import static org.junit.jupiter.api.Assertions.*;

class WardenWarningTest {
    static List<Move> attacks() throws Exception {
        var moves=new ArrayList<>(ForestWarden.MOVES);
        moves.addAll(ForestWarden.IRON);
        var book=TowerBestiary.load();
        for(int n=4;n<=7;n++){
            var region=new Frontier(book,n);
            moves.addAll(region.style(region.guardian().id()).moves().subList(0,8));
        }
        assertEquals(48,moves.size());
        return moves;
    }

    static boolean hits(Area a,double f,double s){
        for(int i=0;i<a.hits();i++)if(a.covers(f,s,i))return true;
        return false;
    }

    @Test void everyDotStaysInsideAfterRotationAndTranslation() throws Exception {
        for(var move:attacks()){
            var a=move.area();
            var dots=WardenWarning.trace(a);
            assertTrue(dots.size()<=160 && dots.stream().anyMatch(p->!p.edge()),move.clip());
            for(int angle=0;angle<360;angle+=15){
                var dir=new Vector(cos(toRadians(angle)),0,sin(toRadians(angle)));
                var site=new Location(null,-810.25,69.75,504.5);
                for(var dot:dots){
                    var p=dot.at(site,dir);
                    double x=p.getX()+810.25,z=p.getZ()-504.5;
                    assertEquals(69.9,p.getY(),1e-9);
                    assertTrue(hits(a,x*dir.getX()+z*dir.getZ(),z*dir.getX()-x*dir.getZ()),move.clip());
                }
                assertEquals(-810.25,site.getX());
                assertEquals(504.5,site.getZ());
                assertEquals(1,dir.length(),1e-9);
            }
        }
    }

    @Test void edgesFollowDangerAndWideAreasKeepInteriorCues() throws Exception {
        for(var move:attacks()){
            var a=move.area();
            var dots=WardenWarning.trace(a);
            int span=(int)ceil((a.range()+a.width()/2.*(a.shape()==Shape.ARC?0:1))*4);
            for(int i=-span;i<=span;i++)for(int j=-span;j<=span;j++){
                double f=i*.25,s=j*.25;
                if(!hits(a,f,s))continue;
                boolean edge=!hits(a,f+.25,s)||!hits(a,f-.25,s)||!hits(a,f,s+.25)||!hits(a,f,s-.25);
                double best=Double.POSITIVE_INFINITY;
                for(var p:dots)if(!edge||p.edge()){
                    double df=p.forward()-f,ds=p.side()-s;
                    best=min(best,df*df+ds*ds);
                }
                if(best>(edge?.55*.55:2*2))fail(move.clip()+" "+f+","+s+" distance "+sqrt(best));
            }
        }
    }

    @Test void oneFanLanePerHitAtFullReach() throws Exception {
        int count=0;
        for(var m:attacks())if(m.area().shape()==Shape.FAN){
            count++;
            var dots=WardenWarning.trace(m.area());
            for(int i=0;i<3;i++){
                double angle=toRadians((i-1)*12),r=m.area().range();
                assertTrue(dots.stream().anyMatch(p->p.edge() &&
                        hypot(p.forward()-r*cos(angle),p.side()-r*sin(angle))<.01));
            }
        }
        assertEquals(4,count);
    }
}
