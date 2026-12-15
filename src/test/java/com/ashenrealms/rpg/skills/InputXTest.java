package com.ashenrealms.rpg.skills;
import com.ashenrealms.rpg.listeners.*;
import java.util.*;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

final class InputXTest extends PaperBridgeHarness {
    final SkillHotbar layout=new SkillHotbar(catalog);
    final PaperCastInput input=new PaperCastInput();
    final Actor actor=new Actor(caster,"vanguard","human",1,100,pools.getMax(caster.id(),HP),0,Map.of("STR",10.,"DEF",20.));
    final List<Cast> log=new ArrayList<>();
    boolean send(int i,boolean main,boolean valid,SkillHotbar.Binding b,Actor who){
        return input.dispatch(1,i,i==0,main,b,valid,()->who,skills,log::add,a->fail());
    }
    @ParameterizedTest @ValueSource(ints={0,1,2,3,4,5,6})
    void onlyMainAndCurrentCanDispatch(int i) {
        var b=layout.binding(caster.id(),UUID.randomUUID(),"human","vanguard",i);
        assertNotNull(b);
        double sta=value(caster,STA),mp=value(caster,MP);
        targetMob();
        assertFalse(send(i,false,true,b,actor));
        assertFalse(send(i,true,false,b,actor));
        assertFalse(send(i,true,true,new SkillHotbar.Binding(defender.id(),i,b.skill(),b.issuance()),actor));
        assertEquals(sta,value(caster,STA));assertEquals(mp,value(caster,MP));
        assertTrue(log.isEmpty() && events.isEmpty() && outputs.isEmpty());
        assertEquals(0,skills.casts().peekCooldownView(caster.session(),b.skill(),i+1,now).activeSkillRemainingNanos());
        assertTrue(send(i,true,true,b,actor));ticks(catalog.get(b.skill()).castTimeSec());
        assertEquals(1,log.size());assertEquals(b.skill(),log.getFirst().skill().id());
        assertTrue(skills.casts().peekCooldownView(caster.session(),b.skill(),i+1,now).activeSkillRemainingNanos()>0);
    }
    @ParameterizedTest @ValueSource(ints={0,1,2,3,4,5,6})
    void safeTargetDoesNotCancelSelf(int i){
        var b=layout.binding(caster.id(),UUID.randomUUID(),"human","vanguard",i);
        var mob=targetMob();safe=true;
        assertTrue(send(i,true,true,b,actor));ticks(catalog.get(b.skill()).castTimeSec());
        assertEquals(1,log.size());assertTrue(events.isEmpty());
        assertEquals(900,mobPools.snapshot(mob).orElseThrow().hp());
        assertEquals(120,mobPools.snapshot(mob).orElseThrow().poise());
        assertFalse(bridge.stunned(mob.id()));assertFalse(outputs.contains(Effect.TAUNT));
        String tag=switch(i){case 3->"wall";case 4->"counter";case 5->"human";case 6->"unbreakable";default->null;};
        if(tag!=null)assertTrue(skills.casts().executor().effects().strongest(caster.id(),tag)>0);
        if(i==6)assertTrue(life.shieldTotal(caster.session())>0);
    }
}