package com.ashenrealms.rpg.skills;

import java.util.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.skills.ActiveEffectRegistry.*;

/** All friendly recipients come from the party port or from the caster's own current life. */
final class SupportKits {
    private final WorldPort world;
    private final Sink sink;
    private final ActiveEffectRegistry effects;
    private final PassiveEngine passives;
    private final CastCooldowns cooldowns;
    private final SoloTargetResolver targets;
    private record Bond(Cast cast,UUID encounter) {}
    private final Map<UUID,Bond> bonds = new HashMap<>();

    SupportKits(WorldPort world, Sink sink, ActiveEffectRegistry effects, PassiveEngine passives, CastCooldowns cooldowns) {
        this.world = world; this.sink = sink; this.effects = effects; this.passives = passives;
        this.cooldowns = cooldowns; targets = new SoloTargetResolver(world);
    }
    void buff(Cast c, UUID id, String name, Effect effect, double value, double seconds) {
        effects.buff(key(c,id,Kind.TEMP_BUFF,name),value,seconds,false);
        sink.effect(c,id,effect,value,seconds);
    }
    private double wisdom(Cast c, double base, double multiplier) {
        return base * (1 + .025 * c.actor().stat("WIS")) * multiplier * (1 + .04 * passives.stacks(c,"grace"));
    }
    private double secondary(Cast c,String base,String multiplier) {
        return wisdom(c,c.param(base)*(1+c.param("heal-growth")*(c.actor().level()-1)),c.param(multiplier));
    }
    private void heal(Cast c,Target t,double amount) {
        sink.effect(c,t.id(),Effect.HEAL,RaceModifierResolver.activeHeal(t.race(),amount),0);
    }
    void shield(Cast c,Target t,double amount,boolean solo) {
        UUID grant = UUID.randomUUID();
        passives.grant(grant,c,t.id(),solo);
        if (c.skill().behavior()==SkillBehaviorId.ARCANE_SHIELD)
            effects.buff(key(c,t.id(),Kind.TEMP_BUFF,"shield-poise-"+grant),c.param("poise-dr"),c.skill().durationSec(),false);
        sink.shield(c,t.id(),grant,Math.min(amount,t.maxHp()*c.param("shield-cap")),c.skill().durationSec());
    }
    void primary(Cast c,boolean shielding) {
        List<Target> allies=targets.allies(c.actor(),c.skill().range());
        Target self=world.self(c.actor());
        double amount=wisdom(c,c.skill().primaryPowerAtLevel(c.actor().level()),c.skill().multiplier());
        boolean solo=allies.isEmpty();
        if (shielding) {
            if (!solo) sacred(c,allies.getFirst(),amount,false);
            sacred(c,self,amount*(solo?1:.5),solo);
        } else {
            if (!solo) heal(c,allies.getFirst(),amount);
            heal(c,self,amount*(solo?1:c.param("self-splash")));
        }
    }
    private void sacred(Cast c,Target target,double amount,boolean solo) {
        shield(c,target,amount,solo);
        buff(c,target.id(),"sacred-res",Effect.RES,c.param("res-bonus"),c.skill().durationSec());
    }
    private List<Target> recipients(Cast c) {
        List<Target> result=new ArrayList<>(targets.allies(c.actor(),c.skill().radius()));
        result.add(world.self(c.actor()));
        return result;
    }
    void wave(Cast c) {
        for (Target target:recipients(c)) {
            if (!sink.tryCleanse(c,target.id(),effects,(int)c.param("cleanse-count"))) continue;
            buff(c,target.id(),"cleanse-immunity",Effect.CLEANSE_IMMUNE,1,c.param("immunity-sec"));
            heal(c,target,secondary(c,"heal-base","heal-multiplier"));
        }
    }
    void sanctuary(Cast c,int pulse) {
        // Ground geometry is measured from the placed zone, not from its caster.
        List<Target> candidates=new ArrayList<>(targets.allies(c.actor(),Double.POSITIVE_INFINITY));
        candidates.add(world.self(c.actor()));
        for (Target target:candidates) {
            if (!world.inGroundZone(c,target.id(),pulse)) continue;
            heal(c,target,secondary(c,"heal-base","heal-multiplier"));
            buff(c,target.id(),"sanctuary",Effect.DR,c.param("dr"),c.param("tick-sec"));
            buff(c,target.id(),"sanctuary-kb",Effect.KB_IMMUNE,1,c.param("tick-sec"));
        }
    }
    void celestial(Cast c) {
        blessing(c,world.self(c.actor()),1);
        targets.allies(c.actor(),c.skill().radius()).stream().limit((int)c.param("ally-count"))
                .forEach(t -> blessing(c,t,c.param("ally-ratio")));
    }
    private void blessing(Cast c,Target t,double fraction) {
        if (cooldowns.proc(t.id(),"celestial-grace",c.param("lockout-sec")))
            shield(c,t,(t.maxHp()*c.param("hp-ratio")+c.actor().stat("WIS")*c.param("wis-factor"))*fraction,false);
    }
    void bond(Cast c) {
        var allies=targets.allies(c.actor(),c.skill().range());
        if (allies.isEmpty()) {
            UUID id=c.life().id();
            buff(c,id,"vow-def",Effect.DEF,c.param("solo-def-res"),c.skill().durationSec());
            buff(c,id,"vow-res",Effect.RES,c.param("solo-def-res"),c.skill().durationSec());
            buff(c,id,"vow-poise",Effect.POISE_DR,c.param("solo-poise-dr"),c.skill().durationSec());
            effects.schedule(key(c,id,Kind.TEMP_BUFF,"vow-heal"),1,1,(int)c.param("ticks"),false,
                    n -> heal(c,world.self(c.actor()),c.actor().maxHp()*c.param("hp-per-sec")));
            return;
        }
        prune();
        UUID target=allies.getFirst().id();
        if (bonds.containsKey(target)) return;
        for (UUID id=c.life().id(); id!=null; ) {
            if (id.equals(target)) return;
            Bond incoming=bonds.get(id);
            id=incoming==null?null:incoming.cast().life().id();
        }
        bonds.put(target,new Bond(c,world.encounter(c.life(),target)));
        buff(c,target,"bond",Effect.BOND,c.param("redirect-ratio"),c.skill().durationSec());
    }
    Optional<SkillExecutor.Redirect> redirect(UUID target,double damage,boolean redirected) {
        prune();
        Bond link=bonds.get(target);
        if (link==null || redirected) return Optional.empty();
        Cast c=link.cast();
        double share=damage*c.param("redirect-ratio");
        return Optional.of(new SkillExecutor.Redirect(c.life().id(),damage-share,share));
    }
    void prune() {
        bonds.entrySet().removeIf(entry -> {
            Cast c=entry.getValue().cast(); UUID target=entry.getKey();
            boolean expired=effects.value(key(c,target,Kind.TEMP_BUFF,"bond"))==0
                    || !world.liveTarget(target,c.life().world()) || world.distance(c.life().id(),target)>16
                    || !Objects.equals(entry.getValue().encounter(),world.encounter(c.life(),target))
                    || world.hpFraction(c.life().id())<.20;
            if (expired) effects.remove(key(c,target,Kind.TEMP_BUFF,"bond"));
            return expired;
        });
    }
    void clear() { bonds.clear(); }
}
