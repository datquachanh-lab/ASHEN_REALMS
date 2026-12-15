package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.combat.*;
import org.bukkit.Location;
import org.bukkit.block.BlockFace;
import org.bukkit.event.block.Action;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.player.*;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.util.Vector;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;

class PaperSkillPipelineTest extends PaperBridgeHarness {
    final SkillHotbar layout=new SkillHotbar(catalog);
    final PaperCastInput dispatcher=new PaperCastInput();
    final UUID issuance=UUID.randomUUID();
    int tick;
    boolean los=true,clear=true,arena=true;
    double height;
    Cast last;
    int casts;
    Actor actor(Life l,String profession,String race) {
        return new Actor(l,profession,race,1,100,100,0,Map.of("WIS",20.,"CRIT",50.,"STR",10.));
    }
    boolean input(Actor a,int index,boolean left,boolean main) {
        return dispatcher.dispatch(tick,index,left,main,layout.binding(a.life().id(),issuance,a.race(),a.profession(),index),
                true,()->a,skills,c->{last=c;casts++;},c->fail("unexpected tutorial"));
    }
    void click(Actor a,int index,Action action,EquipmentSlot hand) {
        var e=new PlayerInteractEvent(null,action,null,null,BlockFace.UP,hand);
        PaperSkills.clickEvent(e,(left,main)->input(a,index,left,main));
    }
    void advance(double sec) { ticks(sec);tick++; }
    void use(Actor a,String id) {
        var s=catalog.get(id);click(a,s.slot()-1,s.slot()==1?Action.LEFT_CLICK_AIR:Action.RIGHT_CLICK_AIR,EquipmentSlot.HAND);
        advance(s.castTimeSec());assertNotNull(last);assertEquals(id,last.skill().id());
    }
    @Override public Blink blink(Life who,double range) {
        return PaperBlink.trace(new Location(null,0,10,0),new Vector(1,0,0),range,new PaperBlink.Terrain(){
            public OptionalDouble floor(Location l) {return OptionalDouble.of(10+height);}
            public boolean lineClear(Vector path) {return los;}
            public boolean bodyClear(Location feet) {return clear || Math.abs(feet.getX()-3.5)>.05;}
            public boolean inside(Location feet) {return arena;}
        }).check();
    }
    void route(EntityDamageEvent e,java.util.function.BooleanSupplier owned,Runnable legacy) {
        new CombatDamageListener(pipeline,event->true,event->owned.getAsBoolean(),event->legacy.run()).damage(e);
    }
    EntityDamageEvent damage() {
        return new EntityDamageEvent(null,EntityDamageEvent.DamageCause.ENTITY_ATTACK,null,10);
    }
    @Test void focusSurvivesBasicDodgeAndCancelledWindupThenAppliesOnceToUltimate() {
        Actor a=actor(caster,"vanguard","high_elf");use(a,"elven_focus");advance(.5);use(a,"basic_vanguard");
        click(a,2,Action.RIGHT_CLICK_BLOCK,EquipmentSlot.HAND);var token=skills.casts().windup(caster.session());assertNotNull(token);
        var swap=new PlayerSwapHandItemsEvent(null,null,null);
        double sta=value(caster,STA);
        new DodgeListener(e->new DodgeListener.SwapInput(2,true,true,()->assertTrue(combatLife.dodge(caster.session(),false,0)))).swap(swap);
        assertTrue(swap.isCancelled());assertEquals(sta+token.quote()-25,value(caster,STA));
        assertEquals(CastArbiter.State.CANCELLED_DODGE,token.state());advance(1.5);
        use(a,"unbreakable");assertEquals(51_000_000_000L,skills.casts().remaining(caster.id(),"unbreakable"));
        assertTrue(skills.casts().remaining(caster.id(),"elven_focus")>0);
        advance(.5);use(a,"shield_bash");assertEquals(7_000_000_000L,skills.casts().remaining(caster.id(),"shield_bash"));
    }
    @ParameterizedTest @CsvSource({"false,true,true,0,false","true,false,true,0,false","true,true,false,0,false",
            "true,true,true,1.50,true","true,true,true,1.51,false"})
    void paperBlinkProbeChecksSweptBodyArenaLosHeightAndRealDodge(boolean line,boolean body,boolean same,double y,boolean success) {
        los=line;clear=body;arena=same;height=y;Actor a=actor(caster,"ranger","human");
        var swap=new PlayerSwapHandItemsEvent(null,null,null);
        double[] fall={18};
        DodgeListener.dispatchSwap(swap,4,true,true,()->assertTrue(DodgeMovement.apply(combatLife,caster.session(),false,0,new DodgeMovement.Body(){
            public double yaw(){return 0;}public double vertical(){return 0;}public boolean grounded(){return true;}
            public float fallDistance(){return (float)fall[0];}public void setFallDistance(float n){fall[0]=n;}
            public void setVelocity(CombatLife.Motion m){assertEquals(1.1,m.z(),1e-9);fall[0]=0;}
        })));
        assertEquals(18,fall[0]);double after=value(caster,STA);
        advance(.799);click(a,4,Action.RIGHT_CLICK_AIR,EquipmentSlot.HAND);assertEquals(0,casts);
        advance(.001);click(a,4,Action.RIGHT_CLICK_AIR,EquipmentSlot.HAND);assertEquals(success?1:0,casts);
        assertEquals(success,skills.casts().remaining(caster.id(),"shadow_step")>0);
        assertEquals(success,after>value(caster,STA));assertFalse(combatLife.immuneFrame(caster.session()));
    }
    @Test void clickAirBlockEntityAndDamageShareOneIntentPerCasterHandAndTick() {
        var m=targetMob();Actor a=actor(caster,"ranger","human"),b=actor(defender,"ranger","human");
        critical();pools.consume(caster.id(),STA,10);double initial=value(caster,STA);
        click(a,0,Action.LEFT_CLICK_AIR,EquipmentSlot.OFF_HAND);
        click(a,0,Action.LEFT_CLICK_AIR,EquipmentSlot.HAND);click(a,0,Action.LEFT_CLICK_BLOCK,EquipmentSlot.HAND);
        assertEquals(1,casts);var hit=events.getFirst();double hp=mobPools.snapshot(m).orElseThrow().hp();
        var ticket=skills.ownership(last).orElseThrow();var event=damage();
        route(event,()->{input(a,0,true,true);return ticket.cancelVanilla(hit.impactId());},()->fail("duplicate"));
        assertTrue(event.isCancelled());assertEquals(1,casts);assertEquals(hp,mobPools.snapshot(m).orElseThrow().hp());
        Set<UUID> writing=new HashSet<>();
        double[] entityHp={900};int[] writes={0};
        var entity=(org.bukkit.entity.LivingEntity)java.lang.reflect.Proxy.newProxyInstance(getClass().getClassLoader(),
                new Class[]{org.bukkit.entity.LivingEntity.class},(proxy,method,args)->switch(method.getName()) {
                    case "isDead" -> false;
                    case "getHealth" -> entityHp[0];
                    case "setHealth" -> {
                        writes[0]++;entityHp[0]=(double)args[0];
                        PaperSkills.publishMobHit((org.bukkit.entity.LivingEntity)proxy,hit,writing,(id,h)->fail("re-entry"));
                        yield null;
                    }
                    default -> throw new AssertionError(method);
                });
        PaperSkills.publishMobHit(entity,hit,writing,(id,h)->assertEquals(m.id(),id));
        assertTrue(writing.isEmpty());assertEquals(1,writes[0]);assertEquals(hp,entityHp[0],1e-9);
        MobEntityHealth.observed(mobPools,m,hp-3);assertEquals(hp-3,mobPools.snapshot(m).orElseThrow().hp());
        assertTrue(hit.crit());assertEquals(initial+4,value(caster,STA));skills.casts().executor().onHit(hit);
        assertEquals(initial+4,value(caster,STA));
        click(b,0,Action.LEFT_CLICK_AIR,EquipmentSlot.HAND);assertEquals(2,casts);assertEquals(2,events.size());
    }
    @Test void eventRouteDeliversOneParryAndOneStaggerSettlementWithLegacyReturnTypes() {
        var a=actor(defender,"vanguard","human");targetPlayer(caster);use(a,"counter_stance");
        var providers=new PaperCombat.Contributions(k->1);
        AtomicInteger durability=new AtomicInteger();providers.base(new PaperCombat.Extensions(){
            public void durability(SessionKey k){durability.incrementAndGet();}
            public boolean duel(org.bukkit.entity.Player x,org.bukkit.entity.Player y){return true;}
        });
        try(var contribution=providers.register(new PaperCombat.Extensions(){})) {
            route(damage(),()->false,()->{
                assertTrue(providers.duel(null,null));assertEquals(CombatHits.Outcome.APPLIED,legacy(defender,10,0));
            });
            assertEquals(1,events.stream().filter(HitReport::parried).count());
            assertEquals(1,events.stream().filter(r->r.skillId().equals("counter_stance")).count());
            advance(.5);click(a,2,Action.RIGHT_CLICK_AIR,EquipmentSlot.HAND);
            var token=skills.casts().windup(defender.session());double sta=value(defender,STA);
            route(damage(),()->false,()->legacy(defender,1,10000));
            assertEquals(CastArbiter.State.FIZZLED_STAGGER,token.state());assertEquals(sta+token.quote()*.5,value(defender,STA));
            providers.durability(defender.session());providers.durability(defender.session());assertEquals(1,durability.get());
            assertEquals(new Absorption(0,1,false),combatLife.shields().absorb(defender.session(),1,time.monotonicNanos()));
        } catch(Exception ex){throw new AssertionError(ex);}
    }
    @ParameterizedTest @ValueSource(strings={"sacred_shield","arcane_shield"})
    void damageEventBreaksRealGrantAndDeliversTheClassReactionOnce(String id) {
        targetMob();Actor a=actor(defender,id.equals("sacred_shield")?"warden":"arcanist","human");
        use(a,id);double mp=value(defender,MP);
        var e=damage();Runnable run=()->{e.setCancelled(true);legacy(defender,combatLife.shieldTotal(defender.session())+1,0);};
        route(e,()->false,run);route(e,()->false,run);
        assertEquals(1,events.stream().filter(r->r.skillId().equals(id)).count());
        assertEquals(mp+(id.equals("sacred_shield")?4:0),value(defender,MP));
    }
    @ParameterizedTest @ValueSource(strings={"healing_light","sacred_shield","purifying_wave","guardian_bond","divine_sanctuary","celestial_blessing"})
    void supportInputWithNoPartyOnlyReachesSelfAndHostiles(String id) {
        Actor a=actor(caster,"warden",id.equals("celestial_blessing")?"seraphim":"human");targetMob();
        pools.applyLossUpToCurrent(caster.id(),HP,40);pools.applyLossUpToCurrent(defender.id(),HP,20);
        double self=value(caster,HP),stranger=value(defender,HP);use(a,id);
        if(id.equals("divine_sanctuary")) {
            for(int i=0;i<6;i++)advance(1);assertEquals(6,events.size());assertEquals(6,Collections.frequency(outputs,Effect.SLOW));
        }
        if(id.equals("guardian_bond")) {advance(1);assertTrue(skills.casts().executor().redirect(caster.id(),10,false).isEmpty());}
        if(id.equals("celestial_blessing") || id.equals("sacred_shield")) assertTrue(combatLife.shieldTotal(caster.session())>0);
        else assertTrue(value(caster,HP)>self);
        assertEquals(stranger,value(defender,HP));assertEquals(0,combatLife.shieldTotal(defender.session()));
    }
    @Test void arenaDestinationRequiresPositiveEvidenceAndHonorsVeto() {
        var unknown=PaperCombat.DestinationDecision.UNKNOWN;
        var allow=PaperCombat.DestinationDecision.ALLOW;
        var deny=PaperCombat.DestinationDecision.DENY;
        assertTrue(PaperCombat.Contributions.permitsArenaBlink(false,List.of(unknown)));
        assertFalse(PaperCombat.Contributions.permitsArenaBlink(true,List.of(unknown)));
        assertTrue(PaperCombat.Contributions.permitsArenaBlink(true,List.of(unknown,allow)));
        assertFalse(PaperCombat.Contributions.permitsArenaBlink(true,List.of(allow,deny)));
        assertFalse(PaperCombat.Contributions.permitsArenaBlink(false,List.of(deny)));
    }
    @Test void paperInputObservesExactMicroGcdBoundary() {
        var actor=actor(caster,"vanguard","high_elf");use(actor,"elven_focus");advance(.249);
        int index=catalog.get("counter_stance").slot()-1;
        click(actor,index,Action.RIGHT_CLICK_AIR,EquipmentSlot.HAND);assertEquals(1,casts);
        advance(.001);click(actor,index,Action.RIGHT_CLICK_AIR,EquipmentSlot.HAND);
        assertEquals(2,casts);assertEquals("counter_stance",last.skill().id());
    }
    @Test void entityAndBlockRightClickShareAdmissionOnBothHands() {
        var a=actor(caster,"vanguard","human");
        for(var hand:List.of(EquipmentSlot.OFF_HAND,EquipmentSlot.HAND)) {
            var at=new PlayerInteractAtEntityEvent(null,null,new Vector(),hand);
            PaperSkills.entityClick(at,(left,main)->input(a,1,left,main));
            assertEquals(hand==EquipmentSlot.HAND,at.isCancelled());
        }
        var entity=new PlayerInteractEntityEvent(null,null,EquipmentSlot.HAND);
        PaperSkills.entityClick(entity,(left,main)->input(a,1,left,main));
        click(a,1,Action.RIGHT_CLICK_BLOCK,EquipmentSlot.HAND);
        assertEquals(1,casts);assertEquals("shield_bash",last.skill().id());
    }
}
