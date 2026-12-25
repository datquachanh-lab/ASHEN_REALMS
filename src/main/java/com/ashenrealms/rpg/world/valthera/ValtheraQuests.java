package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import static com.ashenrealms.rpg.world.valthera.Valthera.get;

/** Evaluate only verified, generation-scoped facts for the current quest step. */
public final class ValtheraQuests {
    public record Facts(int completed, String npc, Map<String,Integer> kills, Map<String,Long> wallet,
                        int forgedTier, boolean keyPresentedAtChallenge) {
        public Facts {
            kills = Map.copyOf(kills);
            wallet = Map.copyOf(wallet);
            if (completed<0 || completed>5 || forgedTier<0 || forgedTier>7 ||
                    kills.values().stream().anyMatch(i->i<0) || wallet.values().stream().anyMatch(i->i<0))
                throw new IllegalArgumentException("Invalid quest facts");
        }
    }
    public record Reward(String quest, int gold, Map<String,Integer> stones, Set<String> proofs) {
        public Reward {
            stones = Map.copyOf(stones);
            proofs = Set.copyOf(proofs);
        }
    }
    private final List<Map<String,Object>> steps;
    private final int requiredLevel;
    private final String seal, relic;
    private final int floor;
    public int floor(){return floor;}
    String scope(){return floor==1?"":floor==2?"sylvaris/":floor==3?"khazrund/":"world_0"+floor+"/";}
    String guardian(){return get(steps.getLast(),"target_boss");}
    int guardianLevel(){return requiredLevel;}
    public record Objective(int step,String name,List<String> species,int required) {
        public Objective { species=List.copyOf(species); }
    }
    private final List<Objective> objectives=new ArrayList<>();
    public List<Objective> objectives() { return List.copyOf(objectives); }
    public String giver(int step) { return get(steps.get(step-1),"giver_npc"); }
    public boolean readyToReturn(ValtheraJournal.Visit visit){
        if(visit.completed()!=1)return false;
        var goals=objectives().stream().filter(o->o.step()==2).toList();
        if(goals.isEmpty() || goals.stream().anyMatch(o->visit.counts().getOrDefault(o.name(),-1)!=o.required()))return false;
        var required=materials();
        return !required.isEmpty() && visit.supplies().size()==required.size()
                && required.entrySet().stream().allMatch(e->visit.supplies().stream()
                    .anyMatch(s->s.id().equals(e.getKey()) && s.required()==e.getValue() && s.available()>=s.required()));
    }
    public int forgeTier(){return Integer.parseInt(steps.get(2).get("target_tier").toString().substring(1));}
    String key() { return get(steps.get(3),"reward_item"); }
    String seal() { return seal; }
    Map<String,Integer> materials(){return Map.copyOf(Valthera.<Map<String,Integer>>get(steps.get(1),"gather_materials"));}
    int requiredLevel() { return requiredLevel; }
    Reward reward(int step) { return reward(steps.get(step-1)); }

    ValtheraQuests(Map<String,Object> config, Map<String,Valthera.Mob> mobs) {
        this(config,mobs,1);
    }
    ValtheraQuests(Map<String,Object> config, Map<String,Valthera.Mob> mobs,int floor) {
        if(floor<1 || floor>7)throw new IllegalArgumentException("Unsupported quest floor");
        this.floor=floor;
        steps = get(config,"main_quests");
        requiredLevel = get(config,"unlock_required_level");
        seal = get(config,"unlock_required_seal");
        relic = get(config,"unlock_required_relic");
        if (!Integer.valueOf(floor).equals(config.get("floor")) || !(floor==7?"eternal_nexus_finale":"world_0"+(floor+1)).equals(config.get("unlock_next_world"))
                || !("floor_0"+floor+"_seal").equals(seal) || !List.of("solar_heart","verdant_seed","tidal_crown","ember_core","soul_prism","moon_fragment","celestial_sigil").get(floor-1).equals(relic)
                || requiredLevel!=List.of(8,16,23,30,37,45,50).get(floor-1)
                || steps.size()!=5 || !seal.equals(steps.getLast().get("reward_floor_seal"))
                || !("T"+Math.min(7,floor+1)).equals(steps.get(2).get("target_tier"))
                || !relic.equals(steps.getLast().get("reward_divine_relic"))
                || !steps.get(3).get("reward_item").equals(steps.getLast().get("requires_item"))
                || mobs.get(steps.getLast().get("target_boss")).tier()!=Valthera.Tier.WORLD_GUARDIAN)
            throw new IllegalArgumentException("Invalid quest chain");
        objectives.add(new Objective(2,floor==1?"meadow":floor==2?"glade":floor==3?"mine":"hunt",get(steps.get(1),"target_mobs"),get(steps.get(1),"slay_count")));
        objectives.add(new Objective(4,"elite",get(steps.get(3),"target_elites"),get(steps.get(3),"elite_count")));
        objectives.add(new Objective(4,"mini",get(steps.get(3),"target_mini_bosses"),get(steps.get(3),"mini_boss_count")));
        for (int i=0;i<steps.size();i++) {
            var step = steps.get(i);
            if (!Integer.valueOf(i+1).equals(step.get("step"))) throw new IllegalArgumentException("Quest order");
            for (String key : List.of("target_mobs","target_elites","target_mini_bosses"))
                if (step.containsKey(key) && !mobs.keySet().containsAll((List<?>)step.get(key)))
                    throw new IllegalArgumentException(key);
        }
    }

    private static long count(Facts facts, List<String> targets) {
        return targets.stream().mapToLong(id->facts.kills.getOrDefault(id,0)).sum();
    }

    public Optional<Reward> evaluate(Facts facts) {
        if (facts.completed==steps.size()) return Optional.empty();
        var step = steps.get(facts.completed);
        if (!step.get("giver_npc").equals(facts.npc)) return Optional.empty();
        String type = get(step,"type");
        boolean ready = switch (type) {
            case "TALK_AND_PREPARE" -> true;
            case "SLAY_AND_GATHER" -> {
                Map<String,Integer> materials = materials();
                yield count(facts,get(step,"target_mobs")) >= (int)step.get("slay_count")
                        && materials.entrySet().stream().allMatch(e->facts.wallet.getOrDefault(e.getKey(),0L)>=e.getValue());
            }
            case "BLACKSMITH_MILESTONE" -> facts.forgedTier >= forgeTier();
            case "ELITE_AND_MINIBOSS_HUNT" -> count(facts,get(step,"target_elites")) >= (int)step.get("elite_count")
                    && count(facts,get(step,"target_mini_bosses")) >= (int)step.get("mini_boss_count");
            case "WORLD_GUARDIAN_BOSS" -> facts.keyPresentedAtChallenge && facts.kills.getOrDefault(step.get("target_boss"),0)>0;
            default -> throw new IllegalArgumentException(type);
        };
        if (!ready) return Optional.empty();
        return Optional.of(reward(step));
    }

    private Reward reward(Map<String,Object> step) {
        Set<String> proofs = new HashSet<>();
        for (String key : List.of("reward_item","reward_floor_seal","reward_divine_relic"))
            if (step.containsKey(key)) proofs.add(step.get(key).toString());
        return new Reward(get(step,"id"), get(step,"reward_gold"),
                step.containsKey("reward_stones") ? get(step,"reward_stones") : Map.of(), proofs);
    }

    public boolean canUnlockFloorTwo(int level, int completed, Set<String> proofs) {
        return floor==1 && unlocksNext(level,completed,proofs);
    }
    boolean unlocksNext(int level,int completed,Set<String> proofs){
        return level >= requiredLevel && completed == steps.size() && proofs.containsAll(Set.of(seal,relic));
    }
}
