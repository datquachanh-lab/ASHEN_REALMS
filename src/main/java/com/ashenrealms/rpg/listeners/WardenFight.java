package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatHits;
import com.ashenrealms.rpg.skills.ValtheraEffects;
import com.ashenrealms.rpg.stats.DamageType;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Move;
import java.util.*;
import org.bukkit.*;
import org.bukkit.boss.*;
import org.bukkit.entity.*;
import org.bukkit.util.Vector;

/** Freeze telegraphs at cast start. Resolve against live positions and roster at impact. */
final class WardenFight implements GuardianArena.Fight {
    private final GuardianArena arena;
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Husk host;
    private final GuardianTrial trial;
    private final double damage;
    private final ForestWarden clock;
    private final int level;
    private final String title;
    private final BarColor color;
    private final BossBar bar;
    private List<Location> sites=List.of();
    private List<WardenWarning> warning=List.of();
    private static final Particle.DustOptions BORDER=new Particle.DustOptions(Color.fromRGB(255,74,40),1.35f);
    private static final Particle.DustOptions INTERIOR=new Particle.DustOptions(Color.ORANGE,1.15f);
    private Vector aim;
    private boolean closed,called;
    private int ticks;
    WardenFight(GuardianArena arena,PaperCombat combat,PaperSkills skills,Husk host,GuardianTrial trial,Valthera rules,UpperHunts region){
        clock=new ForestWarden(region);
        title=region.guardian().name();
        level=region.guardian().maxLevel();
        color=region instanceof Frontier?BarColor.RED:region instanceof Khazrund?BarColor.YELLOW:BarColor.GREEN;
        bar=Bukkit.createBossBar(title,color,BarStyle.SEGMENTED_10);
        this.arena=arena;
        this.combat=combat;
        this.skills=skills;
        this.host=host;
        this.trial=trial;
        damage=trial.damage(rules);
        Bukkit.getMobGoals().removeAllGoals(host);
    }
    public boolean alive(){return !closed && host.isValid() && !host.isDead() && arena.inside(host.getLocation());}
    private Player target(Member m){
        var p=Bukkit.getPlayer(m.owner());
        return arena.member(p) && m.life().equals(skills.valtheraTarget(p,host))?p:null;
    }
    private CombatHits.Policy policy(Member m){
        Player p=Bukkit.getPlayer(m.owner());
        if(!alive() || !arena.member(p) || !m.life().equals(skills.admittedLife(p))
                || combat.plugin.getDatabaseManager().requiresReconciliation())
            return new CombatHits.Policy(false,true,false,false,false);
        return combat.policy(p,host);
    }
    private boolean covers(Move m,Location center,Location pos,int hit){
        if(pos.getWorld()!=host.getWorld() || Math.abs(center.getY()-pos.getY())>3)return false;
        double x=pos.getX()-center.getX(),z=pos.getZ()-center.getZ();
        return m.area().covers(x*aim.getX()+z*aim.getZ(),z*aim.getX()-x*aim.getZ(),hit);
    }
    private void warn(){
        for(var site:sites)for(var dot:warning){
            var p=dot.at(site,aim);
            if(arena.inside(p) && host.getWorld().isChunkLoaded(p.getBlockX()>>4,p.getBlockZ()>>4))
                host.getWorld().spawnParticle(Particle.DUST,p,1,0,0,0,0,dot.edge()?BORDER:INTERIOR);
        }
    }
    private void impact(List<Member> members,Move m,int hit){
        for(var site:sites) skills.enemyCues.release(host,site,aim,m,hit,Valthera.Tier.WORLD_GUARDIAN,ForestWarden.pillars(m));
        if(ForestWarden.awakening(m) && trial.scale().adds() && !called){
            called=true;
            arena.summon(host.getWorld());
        }
        for(var member:members){
            Player p=target(member);
            if(p==null || !alive() || !host.hasLineOfSight(p))continue;
            var point=p.getLocation();
            if(sites.stream().noneMatch(center->covers(m,center,point,hit)))continue;
            ValtheraEffects.strike(skills.valtheraBridge(),combat.hits(),member.life(),host.getUniqueId(),
                ValtheraEffects.Status.parse(m.status()),damage,damage*m.damage()/m.area().hits(),level,
                clock.phase()==1?DamageType.PHYSICAL:DamageType.MAGICAL,ForestWarden.pillars(m)||m.area().ranged(),()->policy(member));
        }
    }
    public void tick(List<Member> members){
        if(!alive())return;
        double fraction=skills.valtheraBridge().hpFraction(host.getUniqueId());
        boolean broken=skills.valtheraInterrupted(host.getUniqueId());
        int hit=clock.advance(fraction,broken);
        if(ticks++%5==0){
            for(var p:bar.getPlayers())if(!arena.member(p))bar.removePlayer(p);
            for(var m:members){
                var p=Bukkit.getPlayer(m.owner());
                if(p!=null && !bar.getPlayers().contains(p))bar.addPlayer(p);
            }
            bar.setProgress(fraction);
            bar.setColor(clock.phase()==3?BarColor.RED:color);
            bar.setTitle(title+" · "+clock.phase()+"/3");
        }
        if(broken){host.getPathfinder().stopPathfinding();return;}
        var current=clock.current();
        if(current!=null){
            if(hit>=0)impact(members,current,hit);
            else if(clock.elapsed()<current.windup() && clock.elapsed()%6==0)warn();
            return;
        }
        var origin=host.getLocation();
        var players=members.stream().map(this::target).filter(Objects::nonNull)
            .sorted(Comparator.comparingDouble(p->origin.distanceSquared(p.getLocation()))).toList();
        if(players.isEmpty()){
            host.getPathfinder().stopPathfinding();
            skills.idleHost(host,1);
            return;
        }
        var p=players.getFirst();
        var to=p.getLocation();
        host.lookAt(p);
        var move=host.hasLineOfSight(p)?clock.start(origin.distance(to)):null;
        if(move==null){if(ticks%5==0)host.getPathfinder().moveTo(p,1.25);return;}
        host.getPathfinder().stopPathfinding();
        aim=to.toVector().subtract(origin.toVector()).setY(0);
        if(aim.lengthSquared()<1e-6)aim=new Vector(0,0,1);else aim.normalize();
        sites=ForestWarden.pillars(move)?players.stream().filter(host::hasLineOfSight)
                .limit(trial.scale().aoe()?3:1).map(Player::getLocation).toList():List.of(origin);
        var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
        if(visuals!=null)visuals.cue(host,move.clip());
        warning=WardenWarning.trace(move.area());
        warn();
    }
    public void close(){closed=true;sites=List.of();bar.removeAll();}
}
