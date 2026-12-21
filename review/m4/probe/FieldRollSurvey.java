package com.ashenrealms.rpg.world.valthera;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;

public final class FieldRollSurvey{
    public static void main(String[] args)throws Exception{
        Path dir=Path.of(args[0]);
        for(int f=1;f<=7;f++){
            String w=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":w+"-hunts.yml"),"world: "+w+"\nterrain: v4\n");
        }
        var loader=FieldRollSurvey.class.getClassLoader();
        var items=ItemConfigLoader.loadFromStreams(loader.getResourceAsStream("config/items.yml"),loader.getResourceAsStream("config/runes.yml"));
        var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        var book=TowerBestiary.load();
        int total=0,wrong=0;
        for(int f=1;f<=7;f++){
            var w=TowerPortal.FLOORS.get(f-1);
            UpperHunts u=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var a=u==null?rules.atlas():u.atlas();
            var q=u==null?rules.quests():u.quests();
            var menu=new HuntDirectory(w,a,id->book.require(w,id).mob(),q,rules,u);
            var src=new FieldSources(rules,u,id->book.require(w,id).mob());
            for(int i=0;i<6;i++){
                var site=a.waypoint(i).orElseThrow();
                var point=new Valthera.Point(site.x()+.5,site.z()+.5);
                var zone=a.zones().get(i);
                var keys=List.of(String.format(Locale.ROOT,"mat_floor_%02d",2*f-1),
                    String.format(Locale.ROOT,"mat_floor_%02d",2*f),"stone_t"+Math.min(6,f));
                for(int level:new TreeSet<>(List.of(a.low(i),a.high(i),Math.min(50,a.high(i)+6),50))){
                    long seed=774411000L+f*10000+i*100+level;
                    var rng=new Random(seed);
                    int n=50000,elite=0;
                    int[] hits=new int[3],units=new int[3];
                    for(int j=0;j<n;j++){
                        String id=zone.roll(rng);
                        if(id.equals(zone.elite()))elite++;
                        var m=f==1?rules.registry().get(id):book.require(w,id).mob();
                        int lvl=f==1?rules.levelAt(m,point,rng):u.level(m,point,rng);
                        if(lvl<a.low(i)||lvl>a.high(i))throw new AssertionError(id+" "+lvl);
                        double k=rules.multiplier(level-lvl);
                        var loot=switch(u){
                            case null->rules.rollMaterials(id,lvl,level,rng);
                            case Sylvaris forest->forest.materials(id,lvl,level,k,rng);
                            case Khazrund mines->mines.materials(id,lvl,level,k,rng);
                            case Frontier frontier->frontier.materials(m,lvl,level,k,rng);
                        };
                        if(!keys.containsAll(loot.keySet()))throw new AssertionError(id+" "+loot);
                        for(int t=0;t<3;t++){
                            int num=loot.getOrDefault(keys.get(t),0);
                            if(num>0){hits[t]++;units[t]+=num;}
                        }
                    }
                    System.out.printf(Locale.ROOT,"%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%.8f\t%d%n",
                        f,i+1,level,n,zone.elitePct(),elite,hits[0],units[0],hits[1],units[1],hits[2],units[2],a.low(i),src.stonePercent(i,level),seed);
                }
            }
        }
    }
}
