package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Admission snapshots stay on the world thread. Only receipt checks execute on the DB worker. */
public final class GuardianTrial {
    public static final String ID="valthera_fallen_guardian";
    /** Shared by the voluntary preflight and the mandatory check after registration. */
    public static CompletableFuture<Boolean> hasKey(ValtheraJournal journal,UUID id,long generation,
            UpperHunts region,Sylvaris priorForest,FrontierRoute route){
        if(region==null)return journal.hasKey(id,generation);
        if(region instanceof Frontier f)return journal.hasFrontierKey(id,generation,route,f.floor());
        if(region instanceof Khazrund mines)return journal.hasMineKey(id,generation,priorForest,mines);
        return journal.hasForestKey(id,generation,(Sylvaris)region);
    }
    public record Member(Life life,long characterGeneration,int level) {
        public Member {
            Objects.requireNonNull(life.world());
            if (life.session().sessionEpoch()<=0 || life.generation()<=0 || characterGeneration<=0 || level<1)
                throw new IllegalArgumentException("Invalid participant");
        }
        public UUID owner(){return life.id();}
    }
    public record Entry(Member member,Valthera.Point position) {}
    /** Only a fully resolved set of reads may yield individual advice. Never used for admission. */
    public static final class KeyDenied extends IllegalStateException {
        private final Map<Member,Boolean> decisions;
        private KeyDenied(Map<Member,Boolean> decisions){
            super("Missing challenge key");
            this.decisions=Map.copyOf(decisions);
        }
        public Optional<Boolean> verifiedFor(Member viewer){
            return viewer==null?Optional.empty():Optional.ofNullable(decisions.get(viewer));
        }
    }
    public static final class Victory {
        private final UUID encounter,world;
        private final Member recipient;
        private final int partySize;
        private final Valthera.Mob boss;
        private final EndlessTower.Run run;
        private final List<Member> eligible;
        boolean sameFinish(Victory other){return eligible==other.eligible;}
        int eligibleCount(){return eligible.size();}
        EndlessTower.Run run(){return run;}
        private Victory(UUID encounter,UUID world,Member recipient,int partySize,Valthera.Mob boss,EndlessTower.Run run,List<Member> eligible) {
            this.eligible=eligible;
            this.run=run;
            this.boss=boss;
            this.encounter=encounter;
            this.world=world;
            this.recipient=recipient;
            this.partySize=partySize;
        }
        public Member recipient(){return recipient;}
        public UUID world(){return world;}
        public int partySize(){return partySize;}
        ValtheraLoot.Kill kill(){
            return new ValtheraLoot.Kill(encounter,recipient.owner(),recipient.characterGeneration(),boss.id(),
                    boss.maxLevel(),recipient.level());
        }
    }
    private final Map<UUID,Member> team;
    private final Map<Member,Double> attackers=new HashMap<>();
    private final Map<Member,Map<Member,Double>> assists=new HashMap<>();
    private int minimum;
    private final Valthera.Guardian scale;
    private EndlessTower.Run run;
    void challenge(EndlessTower.Run run){
        if(entity!=null || closed || this.run!=null || !boss.id().equals(run.stage().boss()))
            throw new IllegalStateException("Invalid challenge");
        this.run=run;
    }
    public EndlessTower.Stage stage(){return run==null?null:run.stage();}
    private final UUID world;
    private UUID entity;
    private boolean closed;
    private final Valthera.Mob boss;
    private GuardianTrial(Map<UUID,Member> members,Valthera.Guardian scale,UUID world,Valthera.Mob boss) {
        this.boss=boss;
        team=Map.copyOf(members);
        this.scale=scale;
        this.world=world;
    }
    public static CompletableFuture<GuardianTrial> prepare(Valthera rules,ValtheraJournal journal,List<Entry> entries) {
        return prepare(rules,journal,entries,null);
    }
    public static CompletableFuture<GuardianTrial> prepare(Valthera rules,ValtheraJournal journal,List<Entry> entries,Sylvaris forest) {
        return prepare(rules,journal,entries,forest,forest);
    }
    public static CompletableFuture<GuardianTrial> prepare(Valthera rules,ValtheraJournal journal,List<Entry> entries,
                                                           UpperHunts region,Sylvaris priorForest) {
        return prepare(rules,journal,entries,region,priorForest,null);
    }
    public static CompletableFuture<GuardianTrial> prepare(Valthera rules,ValtheraJournal journal,List<Entry> entries,
                                                           UpperHunts region,Sylvaris priorForest,FrontierRoute route){
        if(region instanceof Frontier f && (route==null || route.floor(f.floor())!=f || route.forest()!=priorForest))
            throw new IllegalArgumentException("Inactive arena");
        if(region instanceof Khazrund && priorForest==null)throw new IllegalArgumentException("Missing forest");
        var roster=List.copyOf(entries);
        if (roster.isEmpty() || roster.size()>5) throw new IllegalArgumentException("Invalid party");
        UUID world=roster.getFirst().member.life.world();
        Map<UUID,Member> team=new HashMap<>();
        for(var entry:roster) {
            var m=entry.member;
            if (!world.equals(m.life.world()) || team.putIfAbsent(m.owner(),m)!=null
                    || !(region==null?rules.inArena(entry.position):region.inArena(entry.position)))
                throw new IllegalArgumentException("Invalid roster");
        }
        var members=List.copyOf(team.values());
        var checks=members.stream().map(m->hasKey(journal,m.owner(),m.characterGeneration(),region,priorForest,route)).toList();
        return CompletableFuture.allOf(checks.toArray(CompletableFuture[]::new)).thenApply(v->{
            var decisions=new HashMap<Member,Boolean>();
            for(int i=0;i<checks.size();i++)
                decisions.put(members.get(i),Objects.requireNonNull(checks.get(i).join()));
            boolean verified=!decisions.containsValue(false);
            if(!verified)throw new KeyDenied(decisions);
            var scale=rules.partyScale(team.size(),verified)
                    .orElseThrow(()->new IllegalStateException("Invalid party scaling"));
            return new GuardianTrial(team,scale,world,region==null?rules.registry().get(ID):region.guardian());
        });
    }
    public Valthera.Guardian scale(){return scale;}
    public Collection<Member> team(){return team.values();}
    // A level gain during combat changes reward scaling, never the signed contribution key.
    public boolean matches(Member m){
        if(m==null)return false;
        var signed=team.get(m.owner());
        return signed!=null && signed.life.equals(m.life) && signed.characterGeneration==m.characterGeneration
                && (m.level==signed.level || (entity!=null && m.level>signed.level
                    && m.level<=com.ashenrealms.rpg.character.XpProgression.LEVEL_CAP));
    }
    public int hp(Valthera rules){return Math.toIntExact(Math.round(boss.hp()*scale.hpMultiplier()*(run==null?1:stage().health())));}
    public double damage(Valthera rules){return boss.damage()*scale.damageMultiplier()*(run==null?1:stage().power());}
    public void begin(UUID entity,Collection<Member> current) {
        begin(entity,current,0);
    }
    public void begin(UUID entity,Collection<Member> current,int requiredHp) {
        if(requiredHp<0)throw new IllegalArgumentException("Negative contribution floor");
        if (closed || this.entity!=null || current.size()!=team.size() || !new HashSet<>(current).equals(new HashSet<>(team.values())))
            throw new IllegalStateException("Roster changed");
        this.entity=Objects.requireNonNull(entity);
        minimum=requiredHp;
    }
    public int minimum(){return minimum;}
    private static double plus(double a,double b){return Math.min(Integer.MAX_VALUE,a+b);}
    public boolean active(UUID host){return !closed && entity!=null && entity.equals(host);}
    public UUID encounter(){return closed?null:entity;}
    public boolean damage(UUID host,Member actor,double applied) {
        if(!active(host) || !matches(actor) || !Double.isFinite(applied) || applied<=0)return false;
        attackers.merge(team.get(actor.owner()),applied,GuardianTrial::plus);
        return true;
    }
    public boolean protection(com.ashenrealms.rpg.combat.CombatHits.Protection event,Member actor,Member ally){
        if(!matches(actor) || !matches(ally) || !actor.life().session().equals(event.protector())
                || !ally.life().session().equals(event.ally()))return false;
        var primary=event.primary();
        var split=event.redirected();
        if(!active(primary.sourceId()) || !active(split.sourceId()) || !primary.castId().equals(split.castId())
                || !primary.landed() || !split.landed() || !"legacy_BOND".equals(split.skillId())
                || !actor.owner().equals(split.targetId()) || !ally.owner().equals(primary.targetId()))return false;
        return support(actor,ally,split.appliedHp());
    }
    /** An effective heal, shield or intercepted hit may precede the ally's first attack. Never chain assists. */
    public boolean support(Member actor,Member ally,double gain) {
        if(closed || entity==null || !matches(actor) || !matches(ally) || actor.owner().equals(ally.owner())
                || !Double.isFinite(gain) || gain<=0)return false;
        assists.computeIfAbsent(team.get(actor.owner()),k->new HashMap<>()).merge(team.get(ally.owner()),gain,GuardianTrial::plus);
        return true;
    }
    public void abandon(){closed=true;}
    /** Consume once, and only after ValtheraDeaths.finish has observed the synchronous death. */
    public List<Victory> finish(ValtheraLoot.Kill kill,Life source,Collection<Member> present) {
        return finish(kill,source,present,0);
    }
    /** The lethal loss is reported once, only with the matching death claim. */
    public List<Victory> finish(ValtheraLoot.Kill kill,Life source,Collection<Member> present,double lethalHp) {
        if (closed) return List.of();
        closed=true;
        if (kill==null || entity==null || !entity.equals(kill.encounter()) || !boss.id().equals(kill.mob()) || kill.level()!=boss.maxLevel())
            return List.of();
        Map<UUID,Member> live=new HashMap<>();
        for(var m:present)if(matches(m) && live.putIfAbsent(m.owner(),m)!=null)return List.of();
        var killer=team.get(kill.owner());
        var current=live.get(kill.owner());
        // The lethal cast may have started before an XP callback.
        if (killer==null || !killer.life.equals(source) || killer.characterGeneration!=kill.generation()
                || current==null || kill.playerLevel()<killer.level || kill.playerLevel()>current.level) return List.of();
        if(minimum>0 && (!Double.isFinite(lethalHp) || lethalHp<=0))return List.of();
        attackers.merge(killer,minimum==0?0.0:lethalHp,GuardianTrial::plus);
        var eligible=team.values().stream().filter(m->live.containsKey(m.owner()))
                .filter(this::qualifies).map(m->live.get(m.owner())).toList();
        return eligible.stream().map(m->new Victory(entity,world,m,team.size(),boss,run,eligible)).toList();
    }
    private boolean qualifies(Member m){
        var help=assists.getOrDefault(m,Map.of());
        if(minimum==0)return attackers.containsKey(m) || help.keySet().stream().anyMatch(attackers::containsKey);
        return tally(m).enough();
    }
    public record Contribution(double credited,double pendingAid,int required){
        public boolean enough(){return credited>=required;}
    }
    public Optional<Contribution> contribution(Member m){
        if(minimum<=0 || entity==null || closed || !matches(m))return Optional.empty();
        return Optional.of(tally(team.get(m.owner())));
    }
    private Contribution tally(Member m){
        double total=attackers.getOrDefault(m,0.0),pending=0;
        for(var entry:assists.getOrDefault(m,Map.of()).entrySet()){
            // A token hit or an assist chain cannot unlock credit for another supporter.
            if(attackers.getOrDefault(entry.getKey(),0.0)>=minimum)total+=entry.getValue();
            else pending+=entry.getValue();
        }
        return new Contribution(total,pending,minimum);
    }
}
