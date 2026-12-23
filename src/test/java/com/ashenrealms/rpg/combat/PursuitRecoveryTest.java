package com.ashenrealms.rpg.combat;

import java.util.UUID;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.world.valthera.ValtheraHealth;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class PursuitRecoveryTest {
    private final CombatClock clock=new CombatClock(()->0L);
    private final NonPlayerCombatRegistry registry=new NonPlayerCombatRegistry(clock);
    private final MobCombatSink hits=new MobCombatSink(registry,clock);
    private NonPlayerTarget spawn(TargetKind kind,double max){
        var t=new NonPlayerTarget(UUID.randomUUID(),"world",1,kind);
        registry.spawn(t,max,80,0,0);
        return t;
    }
    private double hp(NonPlayerTarget t){return registry.snapshot(t).orElseThrow().hp();}
    private boolean idle(NonPlayerTarget t,int tick,int step){return MobEntityHealth.idle(registry,t,tick,step);}

    @Test void fieldAndArenaClocks(){
        for(var kind: new TargetKind[]{TargetKind.MOB,TargetKind.BOSS})for(int step:new int[]{1,5}){
            var t=spawn(kind,200);
            hits.apply(t,75,10,false);
            for(int n=0;n<=160;n+=step){
                assertEquals(n==60||n==80||n==100||n==120,idle(t,n,step));
                assertFalse(idle(t,n,step));
                assertEquals(Math.min(200,125+20*Math.max(0,(n-40)/20)),hp(t));
            }
            assertEquals(70,registry.snapshot(t).orElseThrow().poise());
        }
    }
    @Test void targetReacquiredOrAiSuspendedRestartsDelay(){
        var t=spawn(TargetKind.MOB,100);
        hits.apply(t,40,0,false);
        for(int n=0;n<=55;n+=5)assertFalse(idle(t,n,5));
        // The scan at 60 had a valid target. No observed idle tick there.
        for(int n=65;n<125;n+=5)assertFalse(idle(t,n,5));
        assertTrue(idle(t,125,5));
        assertFalse(idle(t,10000,5));
        assertEquals(70,hp(t));
    }
    @Test void furtherDamageAndExternalHealthLossInterrupt(){
        var t=spawn(TargetKind.MOB,100);
        hits.apply(t,20,0,false);
        for(int n=0;n<=55;n+=5)idle(t,n,5);
        hits.apply(t,2,0,false);
        for(int n=60;n<=115;n+=5)assertFalse(idle(t,n,5));
        MobEntityHealth.observed(registry,t,61);
        for(int n=120;n<180;n+=5)assertFalse(idle(t,n,5));
        assertTrue(idle(t,180,5));
        assertEquals(71,hp(t));
    }
    @Test void castingAndDeadAndReusedIdentity(){
        var t=spawn(TargetKind.BOSS,100);
        hits.apply(t,60,0,false);
        registry.casting(t,true);
        for(int n=0;n<=100;n++)assertFalse(idle(t,n,1));
        registry.casting(t,false);
        for(int n=101;n<=160;n++)assertFalse(idle(t,n,1));
        hits.apply(t,40,0,false);
        for(int n=161;n<300;n++)assertFalse(idle(t,n,1));
        assertEquals(0,hp(t));
        registry.despawn(t);
        var replacement=new NonPlayerTarget(t.id(),"world",2,TargetKind.BOSS);
        registry.spawn(replacement,100,80,0,0);
        hits.apply(replacement,10,0,false);
        for(int n=300;n<400;n++)assertFalse(idle(t,n,1));
        assertEquals(90,hp(replacement));
    }
    @Test void largeBossUsesLogicalMaximumAcrossTickWrap(){
        var t=spawn(TargetKind.BOSS,20000);
        hits.apply(t,10000,0,false);
        var scale=new ValtheraHealth(20000,1024);
        for(int n=0;n<=60;n+=5)idle(t,Integer.MAX_VALUE-30+n,5);
        assertEquals(12000,hp(t));
        assertEquals(614.4,scale.display(hp(t)),.0001);
    }
}
