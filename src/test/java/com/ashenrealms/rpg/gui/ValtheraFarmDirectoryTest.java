package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.XpProgression;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import org.junit.jupiter.api.Test;
import java.nio.file.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraFarmDirectoryTest {
    @Test void markOnlyNativeQuestSpecies(@org.junit.jupiter.api.io.TempDir Path dir)throws Exception {
        var book=TowerBestiary.load();
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            Path file=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(file,"world: "+world+"\nterrain: v4\n");
            var atlas=f==1?Valthera.load(file).atlas():HuntingAtlas.upper(f,dir);
            var quests=switch(f){
                case 1->Valthera.load(file).quests();
                case 2->new com.ashenrealms.rpg.world.valthera.Sylvaris(dir).quests();
                case 3->new com.ashenrealms.rpg.world.valthera.Khazrund(book,dir).quests();
                default->new com.ashenrealms.rpg.world.valthera.Frontier(book,f,dir).quests();
            };
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),quests);
            var found=new java.util.HashSet<String>();
            for(var target:guide.targets().values()){
                var ids=new java.util.ArrayList<String>();
                if(target.region() instanceof HuntingAtlas.Zone z){ids.addAll(z.normal());ids.add(z.elite());}
                if(target.region() instanceof HuntingAtlas.Territory t)ids.add(t.mob());
                for(String id:ids){
                    String name=book.require(world,id).mob().name();
                    String line=target.detail().stream().filter(s->s.contains(name)).findFirst().orElseThrow();
                    var obj=quests.objectives().stream().filter(o->o.species().contains(id)).findFirst();
                    assertEquals(obj.isPresent(),line.contains("[NV"),line);
                    obj.ifPresent(o->{assertTrue(line.endsWith("[NV"+o.step()+"]"));found.add(id);});
                }
            }
            for(var obj:quests.objectives())assertTrue(found.containsAll(obj.species()));
        }
    }
    @Test void routesAndAllLevelTransitions() throws Exception {
        var book=TowerBestiary.load();
        var dir=Files.createTempDirectory("farm-layout");
        int covered=0;
        for(int floor=1;floor<=7;floor++){
            String world=TowerPortal.FLOORS.get(floor-1);
            Path file=dir.resolve(floor==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(file,"world: "+world+"\nterrain: v4\n");
            var atlas=floor==1?Valthera.load(file).atlas():HuntingAtlas.upper(floor,dir);
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob());
            assertTrue(guide.pointsTo(22));
            assertFalse(guide.pointsTo(23));
            assertNull(guide.tip(0,0,0));
            assertNull(guide.tip(0,0,51));
            for(int level=atlas.minLevel();level<=atlas.maxLevel();level++){
                covered++;
                var tip=guide.tip(0,0,level);
                assertTrue(atlas.low(tip.index())<=level && level<=atlas.high(tip.index()));
                assertEquals(atlas.gate(tip.index()),tip.site());
                var other=atlas.gate(tip.index()^1);
                assertTrue(Math.hypot(tip.site().x()+.5,tip.site().z()+.5)<=Math.hypot(other.x()+.5,other.z()+.5));
                for(int i=tip.index()/2*2;i<=tip.index()/2*2+1;i++){
                    var p=atlas.waypoint(i).orElseThrow();
                    var entry=atlas.gate(i);
                    assertEquals(p,guide.tip(p.x()+.5,p.z()+.5,level).site());
                    assertEquals(p,guide.tip(entry.x()+.5,entry.z()+.5,level).site());
                }
            }
            if(floor>1)assertTrue(guide.tip(0,0,atlas.minLevel()-1).index()<2);
            if(floor<7)assertTrue(guide.tip(0,0,50).index()>=4);
            Files.delete(file);
        }
        Files.delete(dir);
        assertEquals(50,covered);
    }
    @Test void noGuidanceOutsidePreset() throws Exception {
        var base=Valthera.load();
        var guide=new HuntDirectory(TowerPortal.FLOORS.getFirst(),base.atlas(),base.registry()::get);
        assertNull(guide.tip(0,0,1));
        assertFalse(guide.pointsTo(22));
        assertTrue(guide.pointsTo(10));
    }
    @Test void xpAndCap(){
        for(int n=1;n<50;n++){
            long cost=XpProgression.requiredXp(n);
            assertEquals("Còn 1 XP lên cấp "+(n+1),HuntDirectory.progress(n,cost-1));
            assertEquals("",HuntDirectory.progress(n,cost));
        }
        assertEquals("",HuntDirectory.progress(49,-1));
        assertEquals("Đã đạt cấp tối đa",HuntDirectory.progress(50,0));
    }
}
