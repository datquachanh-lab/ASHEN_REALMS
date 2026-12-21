package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryQuestTest {
    static Visit visit(int done,int level,Map<String,Integer> counts){
        return new Visit(done,null,counts,0,0,level,50,false);
    }
    @Test void guidesFollowVerifiedCountsAcrossFloors(@TempDir Path dir)throws Exception{
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml"),"world: "+world+"\nterrain: v4\n");
        }
        var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        var forest=new Sylvaris(dir);
        var book=TowerBestiary.load();
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            UpperHunts u=switch(f){case 1->null;case 2->forest;case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var atlas=f==1?rules.atlas():u.atlas();
            var q=f==1?rules.quests():u.quests();
            var menu=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),q);
            var classic=new HuntDirectory(world,HuntingAtlas.load().get(f),id->book.require(world,id).mob(),q);
            var ordinary=q.objectives().get(0);
            var elite=q.objectives().get(1);
            var mini=q.objectives().get(2);
            for(int lv=1;lv<=50;lv++){
                for(var obj:List.of(ordinary,elite)){
                    var status=visit(obj.step()-1,lv,Map.of(obj.name(),obj.required()-1));
                    var route=menu.questRoute(status,0,0);
                    assertEquals(2,route.size());
                    assertTrue(route.getFirst().contains("Còn 1 "));
                    assertTrue(classic.questRoute(status,0,0).isEmpty());
                    int gap=100,chosen=-1;
                    for(int i=0;i<6;i++){
                        var zone=atlas.zones().get(i);
                        var ids=obj==ordinary?zone.normal():List.of(zone.elite());
                        if(Collections.disjoint(ids,obj.species()))continue;
                        int d=Math.max(0,Math.max(lv-atlas.high(i),atlas.low(i)-lv));
                        gap=Math.min(gap,d);
                        if(route.getLast().contains("Bãi "+(i+1)+" · ")){
                            chosen=d;
                            assertTrue(ids.stream().filter(obj.species()::contains).anyMatch(id->route.getFirst().contains(book.require(world,id).mob().name())));
                            var gate=atlas.gate(i);
                            assertTrue(menu.questRoute(status,gate.x()+.5,gate.z()+.5).getLast().contains("Tâm bãi"));
                        }
                    }
                    assertEquals(gap,chosen);
                }
            }
            for(var t:atlas.territories()){
                var loc=t.center();
                var route=menu.questRoute(visit(3,1,Map.of("elite",elite.required(),"mini",0)),loc.x()+.5,loc.z()+.5);
                assertTrue(route.getFirst().contains(book.require(world,t.mob()).mob().name()));
                assertTrue(route.getLast().endsWith("Ngay đây"));
                var pending=visit(3,1,Map.of("elite",elite.required(),"mini",0));
                var states=new HashMap<String,HuntDirectory.Camp>();
                for(var other:atlas.territories())states.put(other.mob(),new HuntDirectory.Camp(false,100,64,31));
                assertTrue(menu.questRoute(pending,loc.x(),loc.z(),Map.of()).getFirst().contains("Chưa xác minh"));
                states.put(t.mob(),new HuntDirectory.Camp(false,101,64,31));
                var otherRoute=menu.questRoute(pending,loc.x(),loc.z(),states);
                assertFalse(otherRoute.getFirst().equals(route.getFirst()));
                assertTrue(otherRoute.get(1).contains("5 giây"));
                states.put(t.mob(),new HuntDirectory.Camp(false,1,64,31));
                assertTrue(menu.questRoute(pending,loc.x(),loc.z(),states).get(1).contains("1 giây"));
                states.put(t.mob(),new HuntDirectory.Camp(false,0,64,31));
                assertTrue(menu.questRoute(pending,loc.x(),loc.z(),states).get(1).contains("31 khối ở Y 64"));
                states.put(t.mob(),new HuntDirectory.Camp(true,0,64,31));
                assertTrue(menu.questRoute(pending,loc.x(),loc.z(),states).get(1).contains("hiện diện"));
            }
            assertTrue(menu.questRoute(visit(3,1,Map.of("elite",elite.required(),"mini",mini.required())),0,0).getFirst().contains("NPC"));
            assertTrue(menu.questRoute(visit(3,1,Map.of()),0,0).isEmpty());
            for(int done:List.of(0,2,4,5))assertTrue(menu.questRoute(visit(done,1,Map.of()),0,0).isEmpty());
            for(int n=0;n<=1;n++){
                var v=new Visit(1,null,Map.of(ordinary.name(),ordinary.required()),0,0,1,50,false,false,false,false,false,List.of(new Supply("sample",n,1)));
                assertTrue(menu.questRoute(v,0,0).getFirst().contains(n==0?"nguyên liệu":"NPC"));
            }
        }
    }
}
