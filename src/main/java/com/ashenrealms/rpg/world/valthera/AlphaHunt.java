package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;

/** One tracker per server. Events on independent resource threads also invalidate the hunt. */
public final class AlphaHunt implements ResourceChangeListener {
    private static final class Target{
        Life attacker;
        long generation;
        boolean disqualified;
        double damage;
        final double hp;
        Target(double hp){this.hp=hp;}
    }
    public static final class Proof {
        private final ValtheraLoot.Kill kill;
        private Proof(ValtheraLoot.Kill kill){this.kill=kill;}
        boolean matches(ValtheraLoot.Kill expected){return kill.equals(expected);}
    }
    private final Map<UUID,Target> active=new HashMap<>();
    public synchronized void track(UUID id,double hp){
        if(!(hp>0 && Double.isFinite(hp)) || active.putIfAbsent(id,new Target(hp))!=null)
            throw new IllegalArgumentException("Invalid quarry");
    }
    public synchronized boolean tracking(UUID id){return active.containsKey(id);}
    public synchronized void damage(UUID id,Life life,long gen,double amount){
        var t=active.get(id);
        if(t==null)return;
        if(life==null||gen<=0||!Double.isFinite(amount)||amount<=0){t.disqualified=true;return;}
        if(t.attacker==null){t.attacker=life;t.generation=gen;}
        if(!life.equals(t.attacker)||gen!=t.generation)t.disqualified=true;
        t.damage+=amount;
    }
    @Override public synchronized void onResourceRestored(UUID owner,ResourceType type,double amount,double current){
        if(type!=ResourceType.HP||amount<=0)return;
        for(var t:active.values())if(t.attacker!=null && owner.equals(t.attacker.id()))t.disqualified=true;
    }
    public synchronized void retire(UUID id){active.remove(id);}
    public synchronized Proof finish(ValtheraLoot.Kill kill){
        var t=active.remove(kill.encounter());
        return t!=null && !t.disqualified && t.attacker!=null && t.damage+1e-6>=t.hp
                && kill.generation()==t.generation && kill.owner().equals(t.attacker.id())
                && Heritage.PREY.equals(kill.mob())?new Proof(kill):null;
    }
}
