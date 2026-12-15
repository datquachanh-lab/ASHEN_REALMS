package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import java.util.*;
import static com.ashenrealms.rpg.combat.CombatTarget.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static org.junit.jupiter.api.Assertions.*;

class BridgeFixture implements CombatSkillBridge.Scene {
    long now;
    final UUID realm=UUID.randomUUID();
    final CombatClock clock=new CombatClock(()->now);
    final SessionRegistry sessions=new SessionRegistry();
    final ResourceManager resources=new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
    final CombatLife life=new CombatLife(sessions,resources,clock);
    final Map<UUID,Life> lives=new HashMap<>();
    final Map<UUID,CombatTarget> identities=new HashMap<>();
    final List<CombatTarget> candidates=new ArrayList<>();
    final NonPlayerCombatRegistry registry=new NonPlayerCombatRegistry(clock);
    final MobCombatSink mobs=new MobCombatSink(registry,clock);
    final CombatHits hits=new CombatHits(life,resources,new CombatHits.Hooks() {
        public DamageInput.Armor armor(SessionKey k) { return new DamageInput.Armor(0,0,0,0); }
        public void lethal(SessionKey k,boolean exempt) { life.claim(k); }
    });
    final CombatSkillBridge bridge=new CombatSkillBridge(KitFixture.CATALOG,life,hits,resources,registry,this);
    final Life owner=player(), victim=player();
    final List<HitReport> reports=new ArrayList<>();
    final List<ShieldManager.Notice> grants=new ArrayList<>();
    final List<SkillPorts.Effect> applied=new ArrayList<>();
    final List<Target> party=new ArrayList<>();
    boolean los=true,collision=true,safe,duel=true,inWorld=true;
    double range,roll=.99;
    BridgeFixture() { hits.observe(reports::add); life.shields().observe(grants::add); }
    Life player() {
        var key=sessions.beginSession(UUID.randomUUID());
        resources.initializeOrSync(key.uuid(),new StatManager(null,null,null).recalculateUnassigned(key.uuid()));
        life.enter(key); var who=new Life(key,1,realm);
        lives.put(key.uuid(),who); identities.put(key.uuid(),new PlayerTarget(key,realm.toString())); return who;
    }
    NonPlayerTarget spawn(UUID id,long generation,TargetKind kind,double hp,double poise) {
        var who=new NonPlayerTarget(id,realm.toString(),generation,kind);
        registry.spawn(who,hp,poise,0,0);identities.put(id,who);return who;
    }
    void aim(CombatTarget... targets) { candidates.clear();candidates.addAll(List.of(targets)); }
    CastArbiter.Token start(Life who,String id) {
        var skill=KitFixture.CATALOG.get(id);
        var actor=new Actor(who,skill.slot()==6?"ranger":skill.ownerId(),skill.slot()==6?skill.ownerId():"human",1,100,
                resources.getMax(who.id(),ResourceType.HP),0,Map.of("STR",10.,"DEF",20.,"CRIT",50.));
        return bridge.casts().start(actor,skill.slot(),id).orElseThrow();
    }
    Cast cast(Life who,String id) {
        var token=start(who,id);step(token.cast().skill().castTimeSec()); assertEquals(CastArbiter.State.COMMITTED,token.state());
        return token.cast();
    }
    void step(double seconds) { now+=Math.round(seconds*1e9);bridge.advance(); }
    public Life lifeOf(UUID id) { return lives.get(id); }
    public CombatTarget target(UUID id) { return identities.get(id); }
    public Target playerView(PlayerTarget player) {
        double max=resources.getMax(player.id(),ResourceType.HP);
        return new Target(player.id(),TargetKind.PLAYER,"human",0,0,max,resources.getCurrent(player.id(),ResourceType.HP)/max,range);
    }
    public List<CombatCandidate> candidates(Cast c,SkillPhase.Kind phase,int n,double range,double radius,double angle) {
        return candidates.stream().map(t->inspect(c,t,phase,n)).toList();
    }
    public CombatCandidate inspect(Cast c,CombatTarget t,SkillPhase.Kind phase,int n) {
        return new CombatCandidate(t,range,false,safe,false,false,duel,false,inWorld,los,collision);
    }
    public Blink blink(Life owner,double range) { return new Blink(true,true,true,0); }
    public double distance(UUID a,UUID b) { return range; }
    public double roll() { return roll; }
    public boolean partyAvailable(Life l) { return !party.isEmpty(); }
    public List<Target> partyMembers(Life l) { return List.copyOf(party); }
    public boolean insideZone(Cast c,UUID id,int n) { return true; }
    public boolean stunned(UUID id) { return false; }
    public void effect(Cast c,UUID id,Effect e,double v,double s) { applied.add(e); }
    public void cleanse(Cast c,UUID id,List<String> removed) {}
    double pool(Life l,ResourceType type) { return resources.getCurrent(l.id(),type); }
    CombatHits.Outcome vanilla(Life target,double damage,double poise) {
        var attack=new CombatHits.Attack(DamageType.TRUE,new DamageInput.Power(damage,0,1),DamageInput.Critical.disabled(),
                0,poise,1,false,false,null);
        return hits.hit(target.session(),owner.session(),CombatHits.Cause.DIRECT,new CombatHits.Policy(true,false,true,false,true),
                false,attack,0);
    }
}
