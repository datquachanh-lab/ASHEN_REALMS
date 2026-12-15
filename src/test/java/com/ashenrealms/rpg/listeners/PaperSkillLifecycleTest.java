package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.combat.*;
import org.bukkit.NamespacedKey;
import org.bukkit.attribute.*;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import java.lang.reflect.Proxy;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;

class PaperSkillLifecycleTest extends PaperBridgeHarness {
    @ParameterizedTest @ValueSource(strings={"quit","respawn","world","disable"})
    void staleQueuedWorkNeverMaterializesIntoAnotherLife(String transition) throws Exception {
        var state=new SkillLives();var box=new CombatMailbox();var original=state.begin(caster.session(),caster.world());
        var ownerThread=Thread.currentThread();List<Thread> reads=new ArrayList<>();
        var seen=new AtomicInteger();
        try(var worker=Executors.newSingleThreadExecutor(r->new Thread(r,"ashen-db-worker"))) {
            worker.submit(()->state.post(box,original,()->{reads.add(Thread.currentThread());seen.incrementAndGet();})).get();
            assertTrue(reads.isEmpty());state.retire(original);
            if(transition.equals("disable"))box.close();
            else {
                var replacement=state.begin(transition.equals("quit")?new SessionKey(caster.id(),caster.session().sessionEpoch()+1):caster.session(),
                        transition.equals("world")?UUID.randomUUID():caster.world());
                worker.submit(()->state.post(box,replacement,()->reads.add(Thread.currentThread()))).get();
            }
            box.drain();assertEquals(0,seen.get());assertEquals(transition.equals("disable")?List.of():List.of(ownerThread),reads);
        }
    }
    @Test void retireCancelsFlightTrapZoneAndMarkAcrossWorldWithoutChangingCharacterData() {
        var mob=targetMob();Actor arcanist=actor("arcanist");Actor ranger=actor("ranger");
        skills.casts().start(arcanist,2,"arcane_bolt").orElseThrow();ticks(.2);
        assertTrue(skills.casts().executor().effects().strongest(mob.id(),"arcane-mark")>0);ticks(.5);
        skills.casts().start(ranger,4,"hunter_trap").orElseThrow();ticks(.5);
        skills.casts().start(ranger,7,"rain_of_arrows").orElseThrow();ticks(.5);
        ticks(1.5);delayed(14);skills.casts().start(arcanist,2,"arcane_bolt").orElseThrow();ticks(.2);
        var next=new Life(caster.session(),caster.generation()+1,UUID.randomUUID());renew(caster,next);
        int count=events.size();ticks(4);assertEquals(count,events.size());
        assertEquals(0,skills.casts().executor().effects().strongest(mob.id(),"arcane-mark"));
        assertTrue(skills.casts().remaining(caster.id(),"rain_of_arrows")>0);
    }
    @Test void deathUsesOneClaimPreservesLongCooldownAndShutdownClosesAdmission() {
        targetMob();Actor a=actor("vanguard");skills.casts().start(a,2,"shield_bash").orElseThrow();ticks(.15);ticks(.5);
        skills.casts().start(a,7,"unbreakable").orElseThrow();ticks(.25);ticks(.5);
        double sta=value(caster,STA);var token=skills.casts().start(a,3,"heavy_strike").orElseThrow();
        long death=combatLife.claim(caster.session());assertTrue(death>0);assertEquals(0,combatLife.claim(caster.session()));
        assertEquals(CastArbiter.State.INVALIDATED,token.state());assertEquals(sta,value(caster,STA));combatLife.settle(caster.session(),death,true);
        assertEquals(0,skills.casts().remaining(caster.id(),"shield_bash"));assertTrue(skills.casts().remaining(caster.id(),"unbreakable")>15e9);
        assertTrue(combatLife.recover(caster.session(),()->{}));var next=new Life(caster.session(),2,caster.world());renew(caster,next);
        skills.close();int count=events.size();ticks(30);assertTrue(skills.casts().start(a,3,"heavy_strike").isEmpty());
        assertEquals(count,events.size());
    }
    Actor actor(String profession) {return new Actor(caster,profession,"human",1,100,100,0,Map.of());}
    @Test void oneTransientSpeedModifierTracksRacialAimBlinkAndSlowWithoutTouchingForeignModifier() {
        var key=new NamespacedKey("ashenrpg","skill_movement");var other=new NamespacedKey("other","speed");
        Map<NamespacedKey,AttributeModifier> entries=new HashMap<>();
        var foreign=new AttributeModifier(other,.2,AttributeModifier.Operation.MULTIPLY_SCALAR_1);entries.put(other,foreign);
        var a=(AttributeInstance)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{AttributeInstance.class},(p,m,args)->{
            switch(m.getName()) {
                case "getModifier":return entries.get(args[0]);case "removeModifier":entries.remove(args[0]);return null;
                case "addTransientModifier":var mod=(AttributeModifier)args[0];assertNull(entries.put(mod.getKey(),mod));return null;
                default:throw new AssertionError(m);
            }
        });
        for(int i=0;i<3;i++){
            double ratio=MovementSpeedResolver.ratio("dwarf",false,true,TargetKind.PLAYER,.9);assertEquals(.4,ratio);
            PaperSkills.applySpeed(a,key,ratio);assertEquals(-.6,entries.get(key).getAmount(),1e-9);
            ratio=MovementSpeedResolver.ratio("beastfolk",true,false,TargetKind.PLAYER,0);
            PaperSkills.applySpeed(a,key,ratio);var present=entries.get(key);PaperSkills.applySpeed(a,key,ratio);
            assertSame(present,entries.get(key));assertEquals(2,entries.size());
        }
        PaperSkills.applySpeed(a,key,1);assertEquals(Map.of(other,foreign),entries);
    }
    @Test void paperHitboxesUseNearestFaceRayConeAndGroundAnchor() {
        Vector origin=new Vector(),forward=new Vector(1,0,0);
        BoundingBox near=new BoundingBox(2,-.5,-.25,3,.5,.25), side=new BoundingBox(2,0,2,3,1,3);
        assertTrue(PaperSkillScene.contains(near,origin,forward,2.1,0,0,false));
        assertFalse(PaperSkillScene.contains(side,origin,forward,8,.3,0,false));
        assertFalse(PaperSkillScene.contains(side,origin,forward,8,0,70,false));
        assertTrue(PaperSkillScene.contains(side,new Vector(0,0,2),forward,0,2,0,true));
        assertFalse(PaperSkillScene.contains(near,origin,forward,0,1.99,0,true));
    }
}
