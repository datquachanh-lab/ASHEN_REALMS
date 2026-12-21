package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import java.util.function.Function;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraGatherTest {
    @TempDir Path dir;
    Valthera rules;
    TowerBestiary book;
    @BeforeEach void setup()throws Exception{
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml"),"world: "+world+"\nterrain: v4\n");
        }
        rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        book=TowerBestiary.load();
    }
    UpperHunts roster(int f)throws Exception{
        return switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
    }
    boolean drops(UpperHunts u,Valthera.Mob m,int level,int player,double value,String key){
        var rng=new Random(1){
            public double nextDouble(double bound){assertEquals(100.0,bound);return value;}
        };
        double factor=rules.multiplier(player-level);
        var rolled=switch(u){
            case null ->rules.rollMaterials(m.id(),level,player,rng);
            case Sylvaris forest ->forest.materials(m.id(),level,player,factor,rng);
            case Khazrund mines ->mines.materials(m.id(),level,player,factor,rng);
            case Frontier top ->top.materials(m,level,player,factor,rng);
        };
        return rolled.containsKey(key);
    }
    @Test void noExtraHuntForEnoughStonesEvenWhenShortOfGold()throws Exception{
        var cfg=com.ashenrealms.rpg.crafting.CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            var u=roster(f);
            var q=u==null?rules.quests():u.quests();
            var atlas=u==null?rules.atlas():u.atlas();
            var menu=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),q,rules,u);
            var rule=cfg.findUpgradeRule(com.ashenrealms.rpg.gui.ForgeSources.dropTier(f)).orElseThrow();
            assertEquals(q.forgeTier(),rule.toTier().getValue());
            for(long gold:new long[]{rule.goldCost()-1,rule.goldCost(),Long.MAX_VALUE})
                for(long stones:new long[]{0,rule.stoneCost()-1,rule.stoneCost(),Long.MAX_VALUE}){
                    var quote=new ForgeBudget(rule,"stone_t"+Math.min(f,6),stones);
                    var state=new Visit(2,null,Map.of(),gold,0,atlas.low(0),50,false,false,false,false,false,List.of(),null,ForgeCheck.NOT_PROVEN,quote);
                    var text=quote.summary(gold);
                    assertTrue(text.contains("Vàng "+gold+"/"+rule.goldCost()));
                    assertTrue(text.contains("Đá "+rule.stoneTier()+" "+stones+"/"+rule.stoneCost()));
                    assertEquals(stones>=rule.stoneCost(),menu.questRoute(state,0,0).isEmpty());
                    assertEquals(stones<rule.stoneCost()||gold<rule.goldCost(),text.contains("thiếu"));
                    assertTrue(menu.townRoute(state,0,0).isEmpty());
                }
        }
    }
    @Test void weightedStoneHintMatchesRealRollsAcrossAllFields()throws Exception{
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            var u=roster(f);
            var q=u==null?rules.quests():u.quests();
            var atlas=u==null?rules.atlas():u.atlas();
            var sources=new FieldSources(rules,u,id->book.require(world,id).mob());
            var menu=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),q,rules,u);
            var city=atlas.city();
            assertTrue(menu.pointsTo(23));
            assertNull(menu.route(1,23,0,city.x()+.5,city.z()+.5));
            for(int level=1;level<=50;level++){
                var chosen=sources.upgradeStone(level,city.x()+.5,city.z()+.5);
                int idx=chosen.source().index();
                var trail=menu.route(1,23,level,city.x()+.5,city.z()+.5);
                assertNotNull(trail);
                assertTrue(trail.sameDestination(menu.route(1,new int[]{10,11,12,14,15,16}[idx],level,city.x()+.5,city.z()+.5)));
                for(int i=0;i<6;i++){
                    var zone=atlas.zones().get(i);
                    var ids=new ArrayList<>(zone.normal());
                    ids.add(zone.elite());
                    double expected=0;
                    for(String id:ids){
                        var mob=book.require(world,id).mob();
                        int lower=Math.max(atlas.low(i),mob.minLevel()),upper=Math.min(atlas.high(i),mob.maxLevel());
                        for(int m=lower;m<=upper;m++){
                            double lo=0,hi=100;
                            for(int t=0;t<21;t++){
                                double mid=(hi+lo)/2;
                                if(drops(u,mob,m,level,mid,"stone_t"+Math.min(f,6)))lo=mid;
                                else hi=mid;
                            }
                            expected+=lo*(id.equals(zone.elite())?zone.elitePct()/100d:
                                    (1-zone.elitePct()/100d)/zone.normal().size())/(upper-lower+1);
                        }
                    }
                    assertEquals(expected,sources.stonePercent(i,level),.00005,world+" "+level+" "+i);
                    if(f==1 && level<=8 && Boolean.getBoolean("ashen.stone.trace"))
                        System.out.println("stone-odds "+level+" "+i+" "+idx+" "+sources.stonePercent(i,level));
                }
            }
        }
    }
    @Test void stoneHintFollowsLastUpgradeAndActualDropThresholds()throws Exception{
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            var u=roster(f);
            var q=u==null?rules.quests():u.quests();
            var atlas=u==null?rules.atlas():u.atlas();
            var sources=new FieldSources(rules,u,id->book.require(world,id).mob());
            var menu=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),q,rules,u);
            String tier="T"+Math.min(f,6);
            String key="stone_"+tier.toLowerCase(Locale.ROOT);
            assertNull(sources.pick(key,1,0,0));
            for(int level=1;level<=50;level++){
                var pick=sources.upgradeStone(level,0,0);
                assertNotNull(pick,world);
                var source=pick.source();
                assertTrue(atlas.zones().get(source.index()).normal().contains(source.mob().id()));
                double lo=100,hi=0;
                for(int l=source.low();l<=source.high();l++){
                    double p=Math.min(100,source.base()*rules.multiplier(level-l));
                    assertTrue(p>0&&drops(u,source.mob(),l,level,Math.nextDown(p),key),world);
                    if(p<100)assertFalse(drops(u,source.mob(),l,level,p,key));
                    lo=Math.min(lo,p);hi=Math.max(hi,p);
                }
                assertEquals(lo,pick.min());assertEquals(hi,pick.max());
                var state=new Visit(2,null,Map.of(),0,0,level,50,false,false,false,false,false,List.of(),null,ForgeCheck.NOT_PROVEN);
                var lines=menu.questRoute(state,0,0);
                assertEquals(2,lines.size(),world);
                assertTrue(lines.getFirst().contains("đá "+tier+" để nâng lên T"+q.forgeTier()));
                assertTrue(lines.getFirst().contains("Bãi "+(source.index()+1)+" · "));
                assertTrue(lines.getLast().contains(source.mob().name()));
                assertTrue(menu.questRoute(state,Double.NaN,0).isEmpty());
            }
            for(var proof:List.of(ForgeCheck.READY,ForgeCheck.UNCHECKED)){
                var state=new Visit(2,null,Map.of(),0,0,1,50,false,false,false,false,false,List.of(),null,proof);
                assertTrue(menu.questRoute(state,0,0).isEmpty());
            }
        }
    }
    @Test void tipsMatchTheActualRollThresholdAtEveryEncounterLevel()throws Exception{
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            var u=roster(f);
            var q=u==null?rules.quests():u.quests();
            var atlas=u==null?rules.atlas():u.atlas();
            var sources=new FieldSources(rules,u,id->book.require(world,id).mob());
            assertNull(sources.pick("stone_t1",5,1,1));
            assertEquals(2,q.materials().size());
            for(String key:q.materials().keySet()){
                for(int lv=1;lv<=50;lv++){
                    var pick=sources.pick(key,lv,0,0);
                    if(pick==null){
                        assertTrue(lv<atlas.low(0)||lv>atlas.high(5));
                        continue;
                    }
                    var s=pick.source();
                    var zone=atlas.zones().get(s.index());
                    assertTrue(zone.normal().contains(s.mob().id())||zone.elite().equals(s.mob().id()));
                    double min=100,max=0;
                    for(int l=s.low();l<=s.high();l++){
                        double p=Math.min(100,s.base()*rules.multiplier(lv-l));
                        if(p>0)assertTrue(drops(u,s.mob(),l,lv,Math.nextDown(p),key),world+key);
                        if(p<100)assertFalse(drops(u,s.mob(),l,lv,p,key),world+key);
                        min=Math.min(min,p);max=Math.max(max,p);
                    }
                    assertEquals(min,pick.min());assertEquals(max,pick.max());
                }
            }
        }
    }
    @Test void bothMaterialsStayAtTheSameLocalGateAcrossAllFloors()throws Exception{
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            var u=roster(f);
            var q=u==null?rules.quests():u.quests();
            var atlas=u==null?rules.atlas():u.atlas();
            var sources=new FieldSources(rules,u,id->book.require(world,id).mob());
            for(int i=0;i<6;i++){
                var gate=atlas.gate(i);
                int lv=atlas.low(i);
                var picks=sources.together(q.materials().keySet(),lv,gate.x()+.5,gate.z()+.5);
                assertEquals(q.materials().keySet(),picks.keySet());
                for(var e:picks.entrySet()){
                    var s=e.getValue().source();
                    assertEquals(i,s.index(),world+" "+e.getKey());
                    assertTrue(drops(u,s.mob(),lv,lv,0,e.getKey()));
                }
            }
        }
    }
    @Test void onlyMissingWalletEntriesAfterConfirmedKillsShowRoutes()throws Exception{
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            var u=roster(f);
            var q=u==null?rules.quests():u.quests();
            var atlas=u==null?rules.atlas():u.atlas();
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),q,rules,u);
            var obj=q.objectives().getFirst();
            var needs=q.materials().keySet().stream().sorted().toList();
            for(int mask=0;mask<=3;mask++){
                var supplies=new ArrayList<Supply>();
                for(int i=0;i<2;i++){
                    int required=q.materials().get(needs.get(i));
                    supplies.add(new Supply(needs.get(i),required-((mask>>i)&1),required));
                }
                Function<Integer,Visit> visit=n->new Visit(1,null,Map.of(obj.name(),n),0,0,atlas.low(0),50,
                        false,false,false,false,false,supplies);
                var lines=guide.questRoute(visit.apply(obj.required()),0,0);
                assertEquals(Integer.bitCount(mask),lines.stream().filter(s->s.contains("% mỗi lần hạ")).count(),world+lines);
                for(int i=0;i<2;i++)assertEquals((mask&(1<<i))!=0,lines.toString().contains(needs.get(i)));
                if(mask==0)assertTrue(lines.getFirst().contains("NPC"));
                else assertTrue(lines.get(1).contains("Lối vào"));
                assertFalse(guide.questRoute(visit.apply(obj.required()-1),0,0).toString().contains("mỗi lần hạ"));
                assertFalse(guide.questRoute(visit.apply(obj.required()),Double.NaN,0).toString().contains("mỗi lần hạ"));
            }
        }
    }
}
