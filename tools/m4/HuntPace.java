package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.crafting.*;
import java.nio.file.*;
import java.io.*;
import java.util.*;

/** Replay the economics stream without consuming its random draws. One continuously active spawn cell. */
public final class HuntPace extends ArmorJourney {
    static final int[] SECONDS={3,6,10};
    static final class Clock {
        final Valthera rules;
        final Random arrivals;
        int now,next,live,busy,wait,draws,admitted;
        Clock(Valthera rules,long seed){
            this.rules=rules;
            arrivals=new Random(seed);
            next=rules.interval();
            if(next<=0||rules.densityPercent(0)!=100)throw new AssertionError();
        }
        void pulse(){
            draws++;
            if(arrivals.nextInt(100)<rules.densityPercent(live)){
                if(!rules.hasCapacity(live,live))throw new AssertionError();
                live++;admitted++;
            }
            next+=rules.interval();
        }
        void fight(int ticks){
            if(ticks<=0)throw new AssertionError();
            if(live==0){
                wait+=next-now;
                now=next;
                pulse();
            }
            if(live<1)throw new AssertionError();
            busy+=ticks;
            now+=ticks;
            // At equal timestamps, complete the kill before counting nearby hosts.
            while(next<now)pulse();
            live--;
            if(next==now)pulse();
            if(now!=busy+wait||live<0||next<=now)throw new AssertionError();
        }
    }
    final Clock[] clocks=new Clock[SECONDS.length];
    double reference;
    int ordinary,elite;
    HuntPace(TowerJourney tower,CraftingRecipe[] recipes,int policy,int sample){
        super(tower,recipes,policy,sample);
    }
    void start(int f){
        ordinary=elite=0;
        reference=floorsMean(f);
        for(int i=0;i<clocks.length;i++)clocks[i]=new Clock(tower.rules,8791L+sample*10L+f);
    }
    double floorsMean(int f){
        var u=tower.floors[f].u();
        return tower.floors[f].atlas().zones().stream().flatMap(z->z.normal().stream()).distinct()
            .mapToDouble(id->(f==1?tower.rules.registry().get(id):tower.forest.book.require(u.worldName(),id).mob()).hp())
            .average().orElseThrow();
    }
    @Override void observeHunt(Valthera.Mob mob,int lvl){
        if(mob.tier()==Valthera.Tier.ELITE)elite++;
        else if(mob.tier()==Valthera.Tier.NORMAL)ordinary++;
        else throw new AssertionError();
        int hp=floor.atlas().huntStats(mob,lvl).hp();
        for(int i=0;i<clocks.length;i++)clocks[i].fight((int)Math.ceil(20*SECONDS[i]*hp/reference));
    }
    public static void main(String[] args)throws Exception{
        var tower=new TowerJourney(Path.of(args[1]));
        var registry=CraftingConfigLoader.loadRecipes(Path.of("src/main/resources/config/recipes.yml"));
        var recipes=List.of("chestplate","leggings","helmet","boots").stream()
                .map(id->registry.findByTemplateId("armor_ashen_"+id).orElseThrow()).toArray(CraftingRecipe[]::new);
        try(var out=new PrintWriter(args[0],java.nio.charset.StandardCharsets.UTF_8);
            var sink=new PrintWriter(Writer.nullWriter())){
            out.println("mode sample floor sec count ordinary elite waits stone cash base finished ticks busy wait pulses spawned left interval".replace(' ','\t'));
            for(int mode=0;mode<2;mode++)for(int sample=0;sample<100;sample++){
                var run=new HuntPace(tower,recipes,mode,sample);
                for(int f=1;f<=7;f++){
                    run.start(f);
                    run.travel(sink,f);
                    for(int i=0;i<SECONDS.length;i++){
                        var c=run.clocks[i];
                        out.println(String.join("\t",List.of(mode,sample,f,SECONDS[i],run.count,run.ordinary,run.elite,
                            run.waits,run.shortStone,run.shortCash,run.shortBase,run.atExit,
                            c.now,c.busy,c.wait,c.draws,c.admitted,c.live,c.rules.interval())
                            .stream().map(Object::toString).toList()));
                    }
                }
                if(run.tier!=7||Arrays.stream(run.tiers).anyMatch(t->t!=7))throw new AssertionError();
            }
            if(out.checkError())throw new IOException();
        }
    }
}
