package com.ashenrealms.rpg.listeners;

import java.util.*;
import java.util.stream.Stream;
import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.skills.SkillPorts.*;
import org.bukkit.block.BlockFace;
import org.bukkit.event.block.Action;
import org.bukkit.event.player.*;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.util.Vector;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;
import static com.ashenrealms.rpg.resources.ResourceType.STA;
import static org.junit.jupiter.api.Assertions.*;

class SimultaneousInputTest extends PaperBridgeHarness {
    final SkillHotbar layout=new SkillHotbar(catalog);
    final PaperCastInput dispatch=new PaperCastInput();
    final UUID issuance=UUID.randomUUID();
    final Actor actor=new Actor(caster,"vanguard","human",1,100,100,0,Map.of("STR",10.,"DEF",20.));
    final List<Cast> accepted=new ArrayList<>();
    boolean route(int tick,int index,boolean left,boolean main) {
        return dispatch.dispatch(tick,index,left,main,layout.binding(caster.id(),issuance,"human","vanguard",index),
                true,()->actor,skills,accepted::add,a->fail("tutorial"));
    }

    static Stream<String> orders(){return permute("","AEBL");}
    static Stream<String> permute(String path,String left) {
        if(left.isEmpty()) return Stream.of(path);
        return left.chars().mapToObj(i->String.valueOf((char)i)).flatMap(s->permute(path+s,left.replace(s,"")));
    }
    @ParameterizedTest @MethodSource("orders")
    void oneBashForAllInputOrders(String order) {
        targetMob();
        double initial=value(caster,STA);
        for(char key:order.toCharArray()){
            switch(key){
                case 'A','L' -> PaperSkills.entityClick(new PlayerInteractAtEntityEvent(null,null,new Vector(),
                        key=='A'?EquipmentSlot.HAND:EquipmentSlot.OFF_HAND),(left,main)->route(70,1,left,main));
                case 'E' -> PaperSkills.entityClick(new PlayerInteractEntityEvent(null,null,EquipmentSlot.HAND),
                        (left,main)->route(70,1,left,main));
                case 'B' -> PaperSkills.clickEvent(new PlayerInteractEvent(null,Action.RIGHT_CLICK_BLOCK,null,null,
                        BlockFace.UP,EquipmentSlot.HAND),(left,main)->route(70,1,left,main));
            }
        }
        assertEquals(1,accepted.size());
        var first=skills.casts().windup(caster.session());
        assertNotNull(first);
        assertEquals(accepted.getFirst().id(),first.cast().id());
        ticks(.15);
        skills.casts().commit(first);
        assertEquals(1,events.size());
        assertEquals(initial-18,value(caster,STA),1e-8);
        assertTrue(skills.casts().remaining(caster.id(),"shield_bash")>0);
    }
    @ParameterizedTest @ValueSource(ints={1,2})
    void otherSlotCannotReplaceWindup(int first) {
        targetMob();
        double initial=value(caster,STA);
        int other=3-first;
        route(70,first,false,true);
        var token=skills.casts().windup(caster.session());
        assertNotNull(token);
        route(70,other,false,true);
        ticks(first==1?.149:.549);
        route(71,other,false,true);
        assertSame(token,skills.casts().windup(caster.session()));
        assertEquals(1,accepted.size());
        ticks(.001);
        assertEquals(CastArbiter.State.COMMITTED,token.state());
        skills.casts().commit(token);
        assertEquals(1,events.size());
        assertEquals(initial-(first==1?18:26),value(caster,STA),1e-8);
        assertEquals(0,skills.casts().remaining(caster.id(),other==1?"shield_bash":"heavy_strike"));
    }
}
