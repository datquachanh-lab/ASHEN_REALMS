package com.ashenrealms.rpg.skills;
import com.ashenrealms.rpg.world.valthera.Warhound;
import com.ashenrealms.rpg.world.valthera.FallenGuardian;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.world.valthera.Warbear;
import com.ashenrealms.rpg.world.valthera.Executioner;
import com.ashenrealms.rpg.world.valthera.Colossus;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Move;
import java.util.UUID;
import java.util.function.Supplier;
import static com.ashenrealms.rpg.skills.ActiveEffectRegistry.*;
import static com.ashenrealms.rpg.skills.SkillPorts.Life;

/** Valthera-only secondary effects. The player's exact life owns the cleanseable timer.
 * The actual monster UUID stays on every primary and periodic damage receipt. */
public final class ValtheraEffects {
    private ValtheraEffects() {}
    public record Push(double horizontal,double vertical,boolean countered) {
        public Push(double horizontal,double vertical) { this(horizontal,vertical,false); }
    }
    private static final Push NONE=new Push(0,0);
    public enum Status {
        NONE, SLOW_WOLF, BLEED, SHOVE, UP, ROOT, BREAK, BLEED_SHORT, WOUND, SLOW_ARROW, STAGGER,
        WEAKEN, POISON, STUN, HEAVY_BREAK, HEAVY_BLEED, HOWL, BANNER, CRUSH, BLEED_LONG,
        PUSH, PISTON_PULL, HEAVY_SLOW, HEAVY_PUSH, PIERCE, SNIPE;

        public static Status parse(String text) {
            return switch(text) {
                case "" -> NONE;
                case "Slow I (2.5s)" -> SLOW_WOLF;
                case "Bleed (3s)" -> BLEED;
                case "Knockback + 0.6s Stagger" -> SHOVE;
                case "Knockup" -> UP;
                case "Root (1.2s)" -> ROOT;
                case "Armor Break (-10% DEF, 4s)" -> BREAK;
                case "Bleed (2.5s)" -> BLEED_SHORT;
                case "Wound (-15% Heal, 3s)" -> WOUND;
                case "Slow I (2s)" -> SLOW_ARROW;
                case "Stagger (0.5s)" -> STAGGER;
                case "Weaken (-10% ATK, 4s)" -> WEAKEN;
                case "Poison I (3s)" -> POISON;
                case "Stun (0.8s)" -> STUN;
                case "Armor Break (-15% DEF, 5s)" -> HEAVY_BREAK;
                case "Bleed II (4s)" -> HEAVY_BLEED;
                case "+15% Speed/ATK buff (6s)" -> HOWL;
                case "Ally +15% DEF (6s) + Push" -> BANNER;
                case "Poise Crush" -> CRUSH;
                case "Bleed (3.5s)" -> BLEED_LONG;
                case "Knockback" -> PUSH;
                case "Piston Pull" -> PISTON_PULL;
                case "Slow II (3s)" -> HEAVY_SLOW;
                case "Heavy Knockback" -> HEAVY_PUSH;
                case "Armor Pierce" -> PIERCE;
                case "Stagger + Bleed" -> SNIPE;
                default -> throw new IllegalArgumentException("Unknown Valthera status "+text);
            };
        }
    }

    public static Push strike(CombatSkillBridge bridge,CombatHits hits,Life victim,UUID mob,Status effect,
                              double base,double amount,int level,DamageType type,boolean ranged,
                              Supplier<CombatHits.Policy> policy) {
        return strike(bridge,hits,victim,mob,effect,base,amount,level,type,ranged,policy,null);
    }

    private static Key executionMark(Life victim,UUID mob) {
        return new Key(victim,victim.id(),Kind.MARK,"executioner-"+mob);
    }

    public static int marks(CombatSkillBridge bridge,Life victim,UUID mob) {
        return (int)bridge.casts().executor().effects().value(executionMark(victim,mob));
    }

    public static Push executionStrike(CombatSkillBridge bridge,CombatHits hits,Life victim,UUID mob,Move move,
                                        int hit,double base,double amount,int level,Supplier<CombatHits.Policy> policy) {
        if (Executioner.VERDICT.equals(move.clip()) && marks(bridge,victim,mob)==3) amount*=1.35;
        Status status=Executioner.HOOK.equals(move.clip()) && hit==0 ? Status.STAGGER : Status.parse(move.status());
        return strike(bridge,hits,victim,mob,status,base,amount,level,DamageType.PHYSICAL,false,policy,executionMark(victim,mob));
    }

    private static Push strike(CombatSkillBridge bridge,CombatHits hits,Life victim,UUID mob,Status effect,
                              double base,double amount,int level,DamageType type,boolean ranged,
                              Supplier<CombatHits.Policy> policy,Key mark) {
        if (!bridge.current(victim) || effect==Status.HOWL) return NONE;
        var attack=new CombatHits.Attack(type,new DamageInput.Power(amount,0,1),DamageInput.Critical.disabled(),
                0,effect==Status.CRUSH?amount*1.5:amount,level,false,false,null);
        var receipt=hits.mobHit(mob,victim.session(),ranged?CombatHits.Cause.PROJECTILE:CombatHits.Cause.DIRECT,
                policy.get(),attack,effect==Status.PIERCE?.25:0);
        if (!receipt.landed() || receipt.parried() || receipt.appliedHp()<=0 || !bridge.current(victim)
                || !victim.id().equals(receipt.targetId()) || !mob.equals(receipt.sourceId())) return NONE;
        var effects=bridge.casts().executor().effects();
        if (effects.strongest(victim.id(),"cleanse-immunity")>0) return NONE;
        if (mark!=null) effects.buff(mark,Math.min(3,effects.value(mark)+1),8,true);
        switch(effect) {
            case WOUND -> mark(effects,victim,"valthera-wound",.15,3);
            case BREAK -> mark(effects,victim,"def-down",.1,4);
            case HEAVY_BREAK -> mark(effects,victim,"def-down",.15,5);
            case WEAKEN -> mark(effects,victim,"valthera-weaken",.1,4);
            case BLEED, BLEED_LONG, BLEED_SHORT, HEAVY_BLEED, SNIPE, POISON -> {
                int pulses=switch(effect) {
                    case BLEED_SHORT -> 5;
                    case HEAVY_BLEED -> 8;
                    case BLEED_LONG -> 7;
                    default -> 6;
                };
                boolean poison=effect==Status.POISON;
                double pulse=base*(poison?.06:effect==Status.HEAVY_BLEED?.12:.08);
                var dot=new CombatHits.Attack(poison?DamageType.MAGICAL:DamageType.PHYSICAL,
                        new DamageInput.Power(pulse,0,1),DamageInput.Critical.disabled(),0,0,level,false,false,null);
                Key key=new Key(victim,victim.id(),Kind.DOT,poison?"valthera-poison":"valthera-bleed");
                effects.schedule(key,.5,.5,pulses,true,ordinal->{
                    if (!bridge.current(victim)) return;
                    var current=policy.get();
                    if (!current.managed() || current.denied()) { effects.remove(key); return; }
                    hits.mobHit(mob,victim.session(),CombatHits.Cause.DOT,current,dot,0);
                });
            }
            default -> {}
        }
        if (effects.strongest(victim.id(),"cc-immune")>0) return NONE;
        switch(effect) {
            case ROOT -> bridge.mobControl(victim,"control-ROOT",1.2);
            case STAGGER, SNIPE -> bridge.mobControl(victim,"control-STAGGER",.5);
            case SHOVE -> bridge.mobControl(victim,"control-STAGGER",.6);
            case STUN -> bridge.mobControl(victim,"control-STUN",.8);
            case SLOW_WOLF -> mark(effects,victim,"valthera-slow",.15,2.5);
            case SLOW_ARROW -> mark(effects,victim,"valthera-slow",.15,2);
            case HEAVY_SLOW -> mark(effects,victim,"valthera-slow",.30,3);
            default -> {}
        }
        return switch(effect) {
            case PISTON_PULL -> new Push(-.65,.12);
            case PUSH,SHOVE,BANNER -> new Push(.55,.18);
            case HEAVY_PUSH -> new Push(.85,.28);
            case UP -> new Push(.12,.52);
            default -> NONE;
        };
    }

    public record SolarImpact(boolean landed,Push push) {}
    public static SolarImpact guardianStrike(CombatSkillBridge bridge,CombatHits hits,Life victim,UUID mob,
            String clip,double base,double amount,int level,Supplier<CombatHits.Policy> policy) {
        var miss=new SolarImpact(false,NONE);
        if (!bridge.current(victim)) return miss;
        boolean counter=FallenGuardian.COUNTER.equals(clip), ultimate=FallenGuardian.JUDGMENT.equals(clip);
        boolean cyclone=FallenGuardian.CYCLONE.equals(clip), eclipse=FallenGuardian.ECLIPSE.equals(clip);
        boolean flame=FallenGuardian.PILLARS.equals(clip) || "solar_seal".equals(clip);
        var attack=new CombatHits.Attack(flame?DamageType.MAGICAL:DamageType.PHYSICAL,new DamageInput.Power(amount,0,1),
                DamageInput.Critical.disabled(),0,amount*(ultimate?3:eclipse?2:1),level,false,false,null);
        var receipt=hits.mobHit(mob,victim.session(),CombatHits.Cause.DIRECT,policy.get(),attack,counter?1:0);
        if (!receipt.landed() || receipt.parried() || receipt.appliedHp()<=0 || !bridge.current(victim)
                || !victim.id().equals(receipt.targetId()) || !mob.equals(receipt.sourceId())) return miss;
        var effects=bridge.casts().executor().effects();
        if (effects.strongest(victim.id(),"cleanse-immunity")<=0) {
            if (FallenGuardian.SOLARIS.equals(clip)) mark(effects,victim,"def-down",.2,6);
            if (counter || cyclone) solarDot(bridge,hits,victim,mob,base,level,policy,false,counter);
            if (flame || cyclone || eclipse || ultimate) solarDot(bridge,hits,victim,mob,base,level,policy,true,ultimate);
            if (FallenGuardian.SLAM.equals(clip) && effects.strongest(victim.id(),"cc-immune")<=0)
                bridge.mobControl(victim,"control-STUN",1);
        }
        return new SolarImpact(true,switch(clip) {
            case FallenGuardian.AWAKEN -> new Push(1.2,.32);
            case FallenGuardian.SLAM -> new Push(.85,.25);
            default -> NONE;
        });
    }
    private static void solarDot(CombatSkillBridge bridge,CombatHits hits,Life victim,UUID mob,double base,int level,
                                 Supplier<CombatHits.Policy> policy,boolean fire,boolean heavy) {
        var effects=bridge.casts().executor().effects();
        var key=new Key(victim,victim.id(),Kind.DOT,(fire?"guardian-burn-":"guardian-bleed-")+mob);
        var dot=new CombatHits.Attack(fire?DamageType.MAGICAL:DamageType.PHYSICAL,
                new DamageInput.Power(base*(heavy?.12:.08),0,1),DamageInput.Critical.disabled(),0,0,level,false,false,null);
        effects.schedule(key,.5,.5,heavy?10:6,true,n->{
            var context=policy.get();
            if (!bridge.current(victim) || !context.managed() || context.denied()) { effects.remove(key);return; }
            hits.mobHit(mob,victim.session(),CombatHits.Cause.DOT,context,dot,0);
        });
    }

    public static void houndStrike(CombatSkillBridge bridge,CombatHits hits,Life victim,UUID mob,Warhound hound,
                                   String clip,double base,double amount,int level,Supplier<CombatHits.Policy> policy) {
        if (!bridge.current(victim) || hound.exposed()) return;
        var context=policy.get();
        if (!context.managed() || context.denied()) return;
        var attack=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(amount,0,1),
                DamageInput.Critical.disabled(),0,amount,level,false,false,null);
        var receipt=hits.mobHit(mob,victim.session(),CombatHits.Cause.DIRECT,context,attack,0);
        if (!bridge.current(victim) || !victim.id().equals(receipt.targetId()) || !mob.equals(receipt.sourceId())) return;
        boolean jaw=Warhound.JAW.equals(clip);
        if (jaw && receipt.evaded()) { hound.losePrey(); return; }
        if ((!jaw && !Warhound.TAIL.equals(clip)) || !receipt.landed() || receipt.parried() || receipt.appliedHp()<=0) return;
        var effects=bridge.casts().executor().effects();
        if (effects.strongest(victim.id(),"cleanse-immunity")>0) return;
        var dot=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(base*(jaw?.12:.08),0,1),
                DamageInput.Critical.disabled(),0,0,level,false,false,null);
        Key key=new Key(victim,victim.id(),Kind.DOT,"warhound-bleed-"+mob);
        effects.schedule(key,.5,.5,jaw?10:6,true,n->{
            if (!bridge.current(victim)) return;
            var current=policy.get();
            if (!current.managed() || current.denied()) { effects.remove(key); return; }
            hits.mobHit(mob,victim.session(),CombatHits.Cause.DOT,current,dot,0);
        },()->hound.cleansed(victim));
        hound.mark(victim);
        if (!jaw && effects.strongest(victim.id(),"cc-immune")<=0) mark(effects,victim,"valthera-slow",.30,3);
    }

    public static Push colossusStrike(CombatSkillBridge bridge,CombatHits hits,Life victim,UUID mob,Move move,
                                       int hit,double base,double amount,int level,Supplier<CombatHits.Policy> policy) {
        if (!Colossus.QUAKE.equals(move.clip()) && !Colossus.CRASH.equals(move.clip()))
            return strike(bridge,hits,victim,mob,Status.parse(move.status()),base,amount,level,DamageType.PHYSICAL,false,policy);
        if (!bridge.current(victim)) return NONE;
        var attack=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(amount,0,1),
                DamageInput.Critical.disabled(),0,amount,level,false,false,null);
        var receipt=hits.mobHit(mob,victim.session(),CombatHits.Cause.DIRECT,policy.get(),attack,0);
        if (!receipt.landed() || receipt.parried() || receipt.appliedHp()<=0 || !bridge.current(victim)
                || !victim.id().equals(receipt.targetId()) || !mob.equals(receipt.sourceId())) return NONE;
        var effects=bridge.casts().executor().effects();
        if (effects.strongest(victim.id(),"cleanse-immunity")>0) return NONE;
        if (Colossus.QUAKE.equals(move.clip())) {
            if (hit==0 && effects.strongest(victim.id(),"cc-immune")<=0) bridge.mobControl(victim,"control-STUN",1);
        } else {
            var burn=new CombatHits.Attack(DamageType.MAGICAL,new DamageInput.Power(base*.08,0,1),
                    DamageInput.Critical.disabled(),0,0,level,false,false,null);
            Key key=new Key(victim,victim.id(),Kind.DOT,"valthera-burn");
            effects.schedule(key,.5,.5,8,true,n->{
                if (!bridge.current(victim)) return;
                var current=policy.get();
                if (!current.managed() || current.denied()) { effects.remove(key); return; }
                hits.mobHit(mob,victim.session(),CombatHits.Cause.DOT,current,burn,0);
            });
        }
        return NONE;
    }

    public static Push bearStrike(CombatSkillBridge bridge,CombatHits hits,Life victim,UUID mob,String clip,
                                  double amount,int level,Supplier<CombatHits.Policy> policy) {
        if (!bridge.current(victim)) return NONE;
        var attack=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(amount,0,1),
                DamageInput.Critical.disabled(),0,amount,level,false,false,null);
        var receipt=hits.mobHit(mob,victim.session(),CombatHits.Cause.DIRECT,policy.get(),attack,0);
        if (!receipt.landed() || !victim.id().equals(receipt.targetId()) || !mob.equals(receipt.sourceId())) return NONE;
        if (receipt.parried()) return new Push(0,0,Warbear.TRAMPLE.equals(clip));
        if (receipt.appliedHp()<=0 || !bridge.current(victim)) return NONE;
        var effects=bridge.casts().executor().effects();
        if (effects.strongest(victim.id(),"cleanse-immunity")>0) return NONE;
        if (Warbear.MAUL.equals(clip)) mark(effects,victim,"def-down",.20,5);
        if (effects.strongest(victim.id(),"cc-immune")>0) return NONE;
        if (Warbear.TRAMPLE.equals(clip)) {
            bridge.mobControl(victim,"control-STUN",.8);
            return new Push(.12,.52);
        }
        return Warbear.ROAR.equals(clip)?new Push(.55,.18):NONE;
    }

    private static void mark(ActiveEffectRegistry effects,Life victim,String name,double amount,double seconds) {
        Key key=new Key(victim,victim.id(),Kind.MARK,name);
        if (effects.value(key)<=amount) effects.buff(key,amount,seconds,true);
    }
}
