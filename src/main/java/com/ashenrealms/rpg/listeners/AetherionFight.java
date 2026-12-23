package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatHits;
import com.ashenrealms.rpg.skills.ValtheraEffects;
import com.ashenrealms.rpg.stats.DamageType;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import java.util.*;
import org.bukkit.*;
import org.bukkit.boss.*;
import org.bukkit.entity.*;

/** Participant-only warnings. Registration and host lifetime belong to the arena owner. */
final class AetherionFight implements AutoCloseable {
    private final AetherionTrial trial;
    private final Set<Member> roster;
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Mob boss;
    private final double damage,max;
    private final BossBar bar;
    private boolean closed;

    AetherionFight(AetherionTrial trial,Mob boss,PaperCombat combat,PaperSkills skills,double baseDamage){
        this.trial=trial;
        this.boss=boss;
        this.combat=combat;
        this.skills=skills;
        damage=baseDamage*trial.damageMultiplier();
        max=trial.hp();
        roster=trial.roster();
        if(!Double.isFinite(damage) || damage<=0 || !valid() || !positions().keySet().equals(roster))
            throw new IllegalStateException("Raid not ready");
        trial.begin(boss.getUniqueId(),roster);
        bar=Bukkit.createBossBar("Aetherion",BarColor.PURPLE,BarStyle.SOLID);
        for(var m:roster)bar.addPlayer(Objects.requireNonNull(active(m)));
    }
    private boolean valid(){
        return !closed && boss.isValid() && !boss.isDead() && inside(boss.getLocation())
                && combat.dawnwatchEnabled() && combat.managed(boss.getWorld())
                && !combat.plugin.getDatabaseManager().requiresReconciliation();
    }
    private static boolean inside(Location at){
        return AetherionArena.inside(at.getWorld().getName(),at.getX(),at.getY(),at.getZ());
    }
    private Player active(Member m){
        var p=Bukkit.getPlayer(m.owner());
        if(p==null || !p.isOnline() || p.isDead() || p.getGameMode()!=GameMode.SURVIVAL
                || p.getWorld()!=boss.getWorld() || !inside(p.getLocation()) || combat.safe(p)
                || combat.plugin.getResourceManager().isCustodyPending(m.owner())
                || !m.life().equals(skills.admittedLife(p)))return null;
        var data=combat.data(p);
        return data!=null && data.hasPlayerClass() && data.generation()==m.characterGeneration()
                && data.getLevel()==m.level()?p:null;
    }
    Map<Member,Point> positions(){
        var result=new HashMap<Member,Point>();
        for(var m:roster){
            var p=active(m);
            if(p==null)continue;
            var at=p.getLocation();
            result.put(m,new Point(at.getX(),at.getZ()));
        }
        return result;
    }
    private CombatHits.Policy policy(Member m,Player p){
        if(!valid() || active(m)!=p || !m.life().equals(skills.valtheraTarget(p,boss)))
            return new CombatHits.Policy(false,true,false,false,false);
        return combat.policy(p,boss);
    }
    void tick(long tick){
        if(!valid()){close();return;}
        var frame=trial.tick(boss.getUniqueId(),tick,positions());
        if(trial.hp()<=0){close();return;}
        bar.setProgress(trial.hp()/max);
        String phase="Aetherion · "+(trial.phase().ordinal()+1)+"/3";
        if(frame.cue()==null){
            if(!bar.getTitle().startsWith(phase))bar.setTitle(phase);
            return;
        }
        var cast=frame.cue();
        var move=cast.move();
        if(tick==cast.start() && boss instanceof org.bukkit.entity.Husk husk)
            ValtheraHost.finaleVisual(combat.plugin,husk,move.name().toLowerCase(java.util.Locale.ROOT));
        bar.setTitle(frame.impact()?phase:phase+" · "+move.warning);
        var dust=new Particle.DustOptions(Color.fromRGB(frame.impact()?0xfff7cd:switch(move){
            case MARK -> 0xffae2e;
            case CROSS -> 0x58efff;
            case PULSE -> 0xff4545;
            case ECLIPSE -> 0xdc6aff;
        }),frame.impact()?1.8f:1.35f);
        var points=cast.dots();
        for(var m:roster){
            var player=active(m);
            if(player==null)continue;
            for(var dot:points)player.spawnParticle(Particle.DUST,dot.x(),AetherionArena.FLOOR+.12,dot.z(),
                    1,0,0,0,0,dust);
            if(tick==cast.start() || frame.impact())
                player.playSound(player.getLocation(),frame.impact()?Sound.ENTITY_GENERIC_EXPLODE:
                        Sound.BLOCK_AMETHYST_BLOCK_CHIME,.65f,frame.impact()?.85f:1.3f);
        }
        for(var m:frame.victims()){
            var p=active(m);
            if(p==null || !valid() || !boss.hasLineOfSight(p) || !m.life().equals(skills.valtheraTarget(p,boss)))continue;
            ValtheraEffects.strike(skills.valtheraBridge(),combat.hits(),m.life(),boss.getUniqueId(),
                    ValtheraEffects.Status.NONE,damage,damage*move.power,50,DamageType.MAGICAL,true,()->policy(m,p));
        }
    }
    @Override public void close(){
        if(closed)return;
        closed=true;
        trial.abort();
        bar.removeAll();
    }
}
