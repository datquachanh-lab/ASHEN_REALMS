package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import java.util.*;
import java.util.function.Consumer;
import org.yaml.snakeyaml.Yaml;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static org.junit.jupiter.api.Assertions.*;

/** Real S1 catalog, manually advanced monotonic time, and in-memory test combatants. */
class KitFixture implements WorldPort,Ledger,Sink {
    static final SkillCatalog CATALOG=loadCatalog();
    static final double EPS=1e-8;
    record Applied(Cast cast,UUID target,Effect kind,double value,double seconds) {}
    record Shield(Cast cast,UUID target,UUID grant,double amount,double seconds) {
        ShieldGrantEvent event(ShieldGrantEvent.Kind kind,boolean absorbed,boolean melee) {
            return new ShieldGrantEvent(UUID.randomUUID(),grant,cast.skill().id(),cast.life().id(),target,kind,
                    absorbed?3:0,absorbed,melee);
        }
    }
    private static SkillCatalog loadCatalog() {
        Map<?,?> root=new Yaml().load(KitFixture.class.getResourceAsStream("/config/skills.yml"));
        List<SkillDefinition> skills=new ArrayList<>();
        for (Object item:(List<?>)root.get("skills")) {
            Map<?,?> s=(Map<?,?>)item;
            List<SkillPhase> phases=new ArrayList<>();
            for (Object row:(List<?>)s.get("phases")) {
                Map<?,?> p=(Map<?,?>)row;
                phases.add(new SkillPhase(SkillPhase.Kind.valueOf((String)p.get("kind")),(boolean)p.get("can-dodge"),
                        (boolean)p.get("can-crit"),(boolean)p.get("applies-poise"),(boolean)p.get("can-parry")));
            }
            Map<String,Double> params=new HashMap<>();
            ((Map<?,?>)s.get("parameters")).forEach((k,v)->params.put((String)k,((Number)v).doubleValue()));
            String id=(String)s.get("id");
            skills.add(new SkillDefinition(id,SkillDefinition.OwnerType.valueOf((String)s.get("owner-type")),
                    (String)s.get("owner-id"),(int)s.get("slot"),SkillBehaviorId.valueOf(id.toUpperCase(Locale.ROOT)),
                    SkillDefinition.Resource.valueOf((String)s.get("resource-type")),num(s,"base-cost"),num(s,"cooldown-sec"),
                    num(s,"cast-time-sec"),num(s,"duration-sec"),num(s,"base-power"),num(s,"multiplier"),(int)s.get("hits"),
                    (String)s.get("scaling-stat"),(String)s.get("element"),num(s,"base-poise"),(int)s.get("aoe-targets"),
                    num(s,"range"),num(s,"radius"),num(s,"angle-deg"),(boolean)s.get("is-ultimate"),(boolean)s.get("is-heal"),
                    (boolean)s.get("is-shield"),(boolean)s.get("party-scale"),(boolean)s.get("micro-gcd"),phases,params));
        }
        return SkillCatalog.build((int)root.get("schema-version"),skills);
    }
    private static double num(Map<?,?> row,String key) { return ((Number)row.get(key)).doubleValue(); }
    long now;
    final UUID realm=UUID.randomUUID();
    final Life owner=new Life(new SessionKey(UUID.randomUUID(),1),1,realm);
    final Map<UUID,Life> lives=new HashMap<>(Map.of(owner.id(),owner));
    final CastArbiter arb=new CastArbiter(new CombatClock(()->now),CATALOG,this,this,this);
    final SkillExecutor exec=arb.executor();
    final List<Target> foes=new ArrayList<>(),party=new ArrayList<>();
    final Target mob=target(UUID.randomUUID(),TargetKind.MOB,1);
    final List<Impact> hits=new ArrayList<>();
    final List<HitReport> reports=new ArrayList<>();
    final List<Applied> applied=new ArrayList<>();
    final List<Shield> shields=new ArrayList<>();
    final List<String> removed=new ArrayList<>();
    final Map<UUID,Long> holds=new HashMap<>();
    final List<Double> charges=new ArrayList<>();
    final EnumMap<SkillDefinition.Resource,Double> restored=new EnumMap<>(SkillDefinition.Resource.class);
    final Queue<Double> rolls=new ArrayDeque<>();
    boolean partyOn,denied,blocked,evaded,stun,interrupt;
    double roll=.999, distance,hp=1;
    int rollCount;
    OptionalLong last=OptionalLong.empty();
    Blink blink=new Blink(true,true,true,0);
    Runnable inSettle=()->{}, inReserve=()->{};
    Consumer<HitReport> echo=r->{};
    KitFixture() { foes.add(mob); }
    Target target(UUID id,TargetKind kind,double hp) { return new Target(id,kind,"human",0,0,1000,hp,1); }
    Actor actor(Life life,String profession,String race,int level) {
        return new Actor(life,profession,race,level,240,1000,0,Map.of("STR",10.,"INT",20.,"DEX",30.,
                "WIS",40.,"DEF",60.,"CRIT",50.));
    }
    Actor forSkill(String id,int level) {
        var s=CATALOG.get(id); boolean racial=s.slot()==6;
        return actor(owner,racial?"warden":s.ownerId(),racial?s.ownerId():"human",level);
    }
    CastArbiter.Token start(Actor a,String id) { return arb.start(a,CATALOG.get(id).slot(),id).orElseThrow(); }
    Cast cast(Actor a,String id) {
        var token=start(a,id);
        step(token.cast().skill().castTimeSec());
        assertEquals(CastArbiter.State.COMMITTED,token.state(),id); return token.cast();
    }
    Cast cast(String id) { return cast(forSkill(id,5),id); }
    void step(double seconds) { now+=ActiveEffectRegistry.nanos(seconds); arb.advance(); }
    double restored(SkillDefinition.Resource type) { return restored.getOrDefault(type,0.); }
    long effects(Effect e) { return applied.stream().filter(a->a.kind()==e).count(); }
    Applied effect(Effect e) { return applied.stream().filter(a->a.kind()==e).findFirst().orElseThrow(); }
    double parry(Life victim,boolean direct,boolean unblockable,boolean riposte) {
        var id=new HitReport.ImpactId(UUID.randomUUID(),direct?SkillPhase.Kind.MELEE:SkillPhase.Kind.DOT,0,victim.id());
        double reduction=exec.parryReduction(victim,id,direct,unblockable,riposte);
        var receipt=new HitReport(id,"incoming",false,mob.id(),TargetKind.PLAYER,"PHYSICAL",false,false,
                reduction>0,false,10*(1-reduction),0,null,false);
        exec.incoming(victim,receipt);
        exec.incoming(victim,receipt);
        return reduction;
    }
    public boolean current(Life life) { return life.equals(lives.get(life.id())); }
    public Life lifeOf(UUID id) { return lives.get(id); }
    public OptionalLong lastSuccessfulDodge(Life life) { return last; }
    public Blink blinkDestination(Life life,double range) { return blink; }
    public List<Target> enemies(Cast c,SkillPhase.Kind k,int n,double range,double radius,double angle) { return List.copyOf(foes); }
    public Target self(Actor a) { return new Target(a.life().id(),TargetKind.PLAYER,a.race(),0,0,a.maxHp(),hp,0); }
    public boolean partyAvailable(Life life) { return partyOn; }
    public List<Target> partyMembers(Life life) { return party; }
    public double distance(UUID a,UUID b) { return distance; }
    public double hpFraction(UUID id) { return hp; }
    public double critRoll() { rollCount++; return rolls.isEmpty()?roll:rolls.remove(); }
    public boolean inGroundZone(Cast c,UUID recipient,int pulse) { return true; }
    public boolean stunned(UUID id) { return stun; }
    public boolean liveTarget(UUID id,UUID world) {
        return realm.equals(world) && (lives.containsKey(id) || foes.stream().anyMatch(t->t.id().equals(id))
                || party.stream().anyMatch(t->t.id().equals(id)));
    }
    public boolean reserve(Life l,UUID id,SkillDefinition.Resource type,long amount) {
        if (denied) return false;
        assertNull(holds.put(id,amount)); inReserve.run(); return true;
    }
    public void settle(UUID id,double amount) {
        Long quote=holds.remove(id); assertNotNull(quote); assertTrue(amount>=0 && amount<=quote);
        charges.add(amount); inSettle.run();
    }
    public void restore(UUID id,SkillDefinition.Resource type,double amount) { restored.merge(type,amount,Double::sum); }
    public HitReport hit(Impact i) {
        hits.add(i); Cast c=i.cast();
        HitReport r=new HitReport(i.id(),c.skill().id(),c.skill().slot()==1,c.life().id(),i.target().kind(),i.element(),
                blocked,evaded,false,i.crit(),i.damage(),i.poise(),null,interrupt && i.interruptCast());
        reports.add(r); echo.accept(r); return r;
    }
    public void effect(Cast c,UUID id,Effect e,double value,double sec) { applied.add(new Applied(c,id,e,value,sec)); }
    public double control(Cast c,Target target,Effect control,double amount,double seconds) {
        effect(c,target.id(),control,amount,seconds); return seconds;
    }
    public void bossControl(Cast c,Target t,Effect control,double poise) { effect(c,t.id(),Effect.BOSS_POISE,poise,0); }
    public void cleanse(Cast c,UUID id,List<String> names) { removed.addAll(names); }
    public void shield(Cast c,UUID id,UUID grant,double value,double sec) { shields.add(new Shield(c,id,grant,value,sec)); }
}
