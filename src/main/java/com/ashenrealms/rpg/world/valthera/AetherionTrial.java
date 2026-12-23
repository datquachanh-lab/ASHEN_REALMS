package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.Cycle;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import com.google.gson.Gson;
import java.sql.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Main-thread encounter. Only immutable snapshots cross the SQLite boundary. */
public final class AetherionTrial {
    public static final String WORLD="world_eternal_nexus";
    public enum Phase { SEALS, FRACTURE, CORE, DEFEATED, ABORTED }
    private static final Gson JSON=new Gson();
    private final UUID encounter=UUID.randomUUID();
    private final ValtheraJournal journal;
    private final FrontierRoute route;
    private final Cycle cycle;
    private final Map<UUID,Member> team;
    private final Map<UUID,Long> generations;
    private final Set<UUID> contributors=new HashSet<>(),attackers=new HashSet<>();
    private final Valthera.Guardian scale;
    private final double phaseHp;
    private double remaining;
    private Phase phase=Phase.SEALS;
    private long lastTick=-1,transition=-1;
    private UUID entity;
    private final AetherionArena.Clock clock=new AetherionArena.Clock();

    public Set<Member> roster(){return Set.copyOf(team.values());}
    public boolean bound(UUID boss){return entity!=null && entity.equals(boss);}
    public AetherionArena.Frame tick(UUID boss,long tick,Map<Member,Valthera.Point> positions){
        if(!bound(boss) || tick<lastTick || tick<0 || phase==Phase.ABORTED || phase==Phase.DEFEATED)
            return AetherionArena.Frame.EMPTY;
        if(!matches(positions.keySet()) || positions.values().stream().anyMatch(p->!AetherionArena.inside(p))){
            abort();
            return AetherionArena.Frame.EMPTY;
        }
        lastTick=tick;
        return clock.step(tick,phase,positions);
    }

    private AetherionTrial(Valthera rules,ValtheraJournal journal,FrontierRoute route,Cycle cycle,
                           UUID world,List<Member> players,double baseHp){
        this.journal=journal;
        this.route=route;
        this.cycle=Objects.requireNonNull(cycle);
        var members=new LinkedHashMap<UUID,Member>();
        var owners=new HashMap<UUID,Long>();
        for(var m:players){
            if(m.level()<50 || !m.life().world().equals(world) || members.putIfAbsent(m.owner(),m)!=null)
                throw new IllegalArgumentException("Invalid raid member");
            owners.put(m.owner(),m.characterGeneration());
        }
        team=Map.copyOf(members);
        generations=Map.copyOf(owners);
        scale=rules.partyScale(team.size(),true).orElseThrow(IllegalArgumentException::new);
        phaseHp=Math.rint(baseHp*scale.hpMultiplier()/3);
        if(!Double.isFinite(phaseHp*3) || phaseHp<1)throw new IllegalArgumentException("Invalid raid HP");
        remaining=phaseHp;
    }

    public static CompletableFuture<AetherionTrial> prepare(Valthera rules,ValtheraJournal journal,
            FrontierRoute route,Cycle cycle,String worldName,UUID world,List<Member> players,double baseHp){
        if(!WORLD.equals(worldName))throw new IllegalArgumentException("Outside Eternal Nexus");
        var trial=new AetherionTrial(rules,journal,route,cycle,world,players,baseHp);
        return trial.validate(false).thenApply(ignored->trial);
    }

    public Phase phase(){return phase;}
    public double hp(){return switch(phase){
        case SEALS -> remaining+2*phaseHp;
        case FRACTURE -> remaining+phaseHp;
        case CORE -> remaining;
        default -> 0;
    };}
    public double damageMultiplier(){return scale.damageMultiplier();}

    private boolean matches(Collection<Member> live){
        return live.size()==team.size() && new HashSet<>(live).equals(new HashSet<>(team.values()));
    }
    public void begin(UUID boss,Collection<Member> live){
        if(entity!=null || phase!=Phase.SEALS || !matches(live))throw new IllegalStateException("Stale raid");
        entity=Objects.requireNonNull(boss);
    }
    public void abort(){
        if(phase!=Phase.DEFEATED)phase=Phase.ABORTED;
    }
    /** Actual damage after mitigation. Never spill a lethal hit into the next phase. */
    public double strike(UUID boss,Member actor,double damage,long tick,Collection<Member> live){
        if(entity==null || !entity.equals(boss) || phase==Phase.DEFEATED || phase==Phase.ABORTED
                || !Double.isFinite(damage) || damage<=0 || tick<lastTick || tick<=transition
                || actor==null || !actor.equals(team.get(actor.owner())))return 0;
        if(!matches(live)){abort();return 0;}
        lastTick=tick;
        double applied=Math.min(damage,remaining);
        if(remaining-applied==remaining)return 0;
        remaining-=applied;
        attackers.add(actor.owner());
        contributors.add(actor.owner());
        if(remaining==0){
            transition=tick;
            phase=switch(phase){
                case SEALS -> Phase.FRACTURE;
                case FRACTURE -> Phase.CORE;
                case CORE -> Phase.DEFEATED;
                default -> throw new IllegalStateException();
            };
            if(phase!=Phase.DEFEATED)remaining=phaseHp;
        }
        return applied;
    }

    public void support(Member helper,Member ally,double actual){
        if(entity==null || phase==Phase.DEFEATED || phase==Phase.ABORTED || helper==null || ally==null
                || !Double.isFinite(actual) || actual<=0 || helper.owner().equals(ally.owner())
                || !helper.equals(team.get(helper.owner())) || !ally.equals(team.get(ally.owner())))return;
        if(attackers.contains(ally.owner()))contributors.add(helper.owner());
    }

    public record Clear(UUID encounter,UUID boss,UUID owner,long generation,String season){}
    private static String action(Cycle cycle){return "AETHERION_V1/"+cycle.id();}
    private static String key(Cycle cycle,UUID owner,long gen){return action(cycle)+"/"+owner+"/"+gen;}
    private static Optional<Clear> read(Connection c,Cycle cycle,UUID owner,long gen)throws SQLException{
        String key=key(cycle,owner,gen);
        var row=new ItemTransactionLedger().findByTxId(c,EternalCouncil.token(key)).orElse(null);
        if(row==null)return Optional.empty();
        EternalCouncil.require(row,action(cycle),key);
        var proof=JSON.fromJson(row.payloadJson(),Clear.class);
        if(proof==null || proof.encounter()==null || proof.boss()==null || !owner.equals(row.ownerUuid())
                || row.generation()!=gen || !owner.equals(proof.owner()) || gen!=proof.generation()
                || !cycle.id().equals(proof.season()))throw new SQLException("Invalid raid receipt");
        return Optional.of(proof);
    }
    public static CompletableFuture<Optional<Clear>> proof(ValtheraJournal journal,Cycle cycle,UUID owner,long gen){
        return journal.raidTransaction(Map.of(owner,gen),c->read(c,cycle,owner,gen));
    }
    /** Number of new first clears. Returning veterans keep their original proof. */
    public CompletableFuture<Integer> record(){
        if(phase!=Phase.DEFEATED)throw new IllegalStateException("Incomplete raid");
        return validate(true);
    }
    private CompletableFuture<Integer> validate(boolean write){
        var credited=Set.copyOf(contributors);
        UUID boss=entity;
        return journal.raidTransaction(generations,c->{
            int added=0;
            for(var m:team.values()){
                UUID id=m.owner();
                long gen=m.characterGeneration();
                if(GenerationFence.state(c,id)!=gen)throw new SQLException("Stale raid member");
                try(var scope=GenerationFence.bind(c,id,gen)){
                    if(!journal.raidEligible(c,id,gen,route))throw new SQLException("Missing seals or level");
                    if(read(c,cycle,id,gen).isEmpty() && write && credited.contains(id)){
                        EternalCouncil.write(c,id,action(cycle),key(cycle,id,gen),
                                new Clear(encounter,boss,id,gen,cycle.id()));
                        added++;
                    }
                }
            }
            return added;
        });
    }
}
