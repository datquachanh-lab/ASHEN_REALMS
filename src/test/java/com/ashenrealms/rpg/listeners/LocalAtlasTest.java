package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.Valthera.Giver;
import java.util.*;
import net.kyori.adventure.text.Component;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class LocalAtlasTest {
    private static final String FIRST=TowerPortal.FLOORS.getFirst();
    private static final Giver QUEST=new Giver("npc_world_01_quest","Test",78,66,172);
    private static List<String> links(Component root){
        return root.children().stream().filter(c->c.clickEvent()!=null).map(c->c.clickEvent().value()).toList();
    }
    @Test void yawAndVerticalOffsets(){
        var p=new LocalAtlas.Pin("test","Test",0,70,0,false);
        assertEquals("Bắc · bên phải · 5 khối ngang · cao hơn 4 khối",LocalAtlas.bearing(p,.5,66,.5+5,90));
        assertEquals("Bắc · bên trái · 5 khối ngang",LocalAtlas.bearing(p,.5,70,5.5,-90));
        assertEquals("Đông · phía trước · 3 khối ngang",LocalAtlas.bearing(p,-2.5,70,.5,270));
        assertEquals("Tây Nam · chéo phải · 7 khối ngang",LocalAtlas.bearing(p,5.5,70,-4.5,0));
        assertEquals("Cùng X/Z · thấp hơn 3 khối",LocalAtlas.bearing(p,.5,73,.5,90));
        assertEquals("Ngay tại mốc",LocalAtlas.bearing(p,.5,70.9,.5,360));
    }
    @Test void staleLinksAndUnknownWorld(){
        assertEquals(List.of("/ashen map"),links(LocalAtlas.render(TowerPortal.HUB,List.of(),0,100,0,0,QUEST.id())));
        assertEquals(List.of("/ashen map"),links(LocalAtlas.render(FIRST,List.of(QUEST),0,66,0,0,"gate_dawnwatch")));
        assertTrue(LocalAtlas.pins("other",List.of(QUEST)).isEmpty());
        assertTrue(LocalAtlas.pins(TowerPortal.FLOORS.get(1),List.of(QUEST)).stream().allMatch(LocalAtlas.Pin::gate));
        assertEquals(List.of("/ashen map"),links(LocalAtlas.render(FIRST,List.of(QUEST),0,66,0,0,"/op abc")));
    }
    @Test void fixedRoutesAndRefresh(){
        var hub=LocalAtlas.pins(TowerPortal.HUB,List.of());
        assertEquals(15,hub.size());
        assertEquals(15,hub.stream().map(LocalAtlas.Pin::key).distinct().count());
        assertEquals(8,hub.stream().filter(LocalAtlas.Pin::gate).count());
        for(var world:TowerPortal.FLOORS)assertEquals(1,LocalAtlas.pins(world,List.of()).size());
        assertEquals("gate_eternal_home",LocalAtlas.pins(TowerPortal.FINALE,List.of()).getFirst().key());
        var entries=links(LocalAtlas.render(FIRST,List.of(QUEST),0,66,0,0,""));
        assertEquals(List.of("/ashen map "+QUEST.id(),"/ashen map gate_dawnwatch_home"),entries);
        assertEquals(List.of(entries.getFirst(),"/ashen map"),links(LocalAtlas.render(FIRST,List.of(QUEST),0,66,0,0,QUEST.id())));
    }
}
