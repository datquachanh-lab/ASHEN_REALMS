package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatHits;
import com.ashenrealms.rpg.skills.ValtheraEffects;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Move;
import java.util.*;
import org.bukkit.*;
import org.bukkit.boss.*;
import org.bukkit.entity.*;
import org.bukkit.util.Vector;
import static com.ashenrealms.rpg.world.valthera.FallenGuardian.*;

/** The world thread samples the actual participant positions at each impact, not at cast start. */
final class GuardianFight implements GuardianArena.Fight {
    private final GuardianArena arena;
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Husk host;
    private final FallenGuardian boss;
    private final double base;
    private final BossBar bar=Bukkit.createBossBar("Fallen Guardian",BarColor.YELLOW,BarStyle.SEGMENTED_10);
    private final List<Seal> seals=new ArrayList<>();
    private record Rune(Location center,SolarSeal seal) {}
    private record Seal(List<Rune> centers,long end,String clip,double amount) {}
    private Location landing;
    private EclipseLeap leap;
    private boolean explained;
    private long ticks;
    private boolean closed,staggered;
    private Location origin;
    private Vector aim;
    private Player focus;

    GuardianFight(GuardianArena arena,PaperCombat combat,PaperSkills skills,Husk host,GuardianTrial trial,Valthera rules){
        this.arena=arena;
        this.combat=combat;
        this.skills=skills;
        this.host=host;
        this.base=trial.damage(rules);
        boss=skills.bindGuardian(host.getUniqueId(),trial.team().size());
        Bukkit.getMobGoals().removeAllGoals(host);
    }
    public boolean alive(){return !closed && host.isValid() && !host.isDead() && arena.inside(host.getLocation());}
    private void cue(String name){
        var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
        if(visuals!=null)visuals.cue(host,name);
    }
    private void particle(Location pos,boolean danger){
        if(!arena.inside(pos) || !pos.getWorld().isChunkLoaded(pos.getBlockX()>>4,pos.getBlockZ()>>4))return;
        host.getWorld().spawnParticle(Particle.DUST,pos,1,0,0,0,0,
                new Particle.DustOptions(danger?Color.RED:Color.ORANGE,1.25f));
    }
    private void ring(Location center,double radius,boolean danger) {
        for(int i=0;i<32;i++){
            double angle=i*Math.PI/16;
            particle(center.clone().add(Math.sin(angle)*radius,.18,Math.cos(angle)*radius),danger);
        }
    }
    private void landingOutline(Location center) {
        double dx=center.getX()-origin.getX(), dz=center.getZ()-origin.getZ();
        double d=Math.hypot(dx,dz);
        double x=d==0?1:dx/d, z=d==0?0:dz/d;
        EclipseWarning.outline(d,(f,s)->particle(new Location(center.getWorld(),
                origin.getX()+x*f-z*s,center.getY()+.18,origin.getZ()+z*f+x*s),true));
    }
    private void warnArea(Move move){
        if(PILLARS.equals(move.clip()))return;
        boolean eclipse=ECLIPSE.equals(move.clip());
        if(eclipse)landingOutline(landing);
        if(move.area().shape()==ValtheraBehaviour.Shape.CIRCLE){ring(origin,move.area().range(),true);return;}
        double range=move.area().range(), width=JUDGMENT.equals(move.clip())?4.5:range;
        Vector right=new Vector(-aim.getZ(),0,aim.getX());
        for(double f=ECLIPSE.equals(move.clip())?-3:0;f<=range;f+=.75)
            for(double s=-width;s<=width;s+=.75) {
                boolean inside=eclipse && EclipseWarning.sweep(move,f,s);
                if(!eclipse)for(int i=0;i<move.area().hits();i++)if(covers(move,i,f,s)){inside=true;break;}
                if(inside)particle(origin.clone().add(aim.clone().multiply(f)).add(right.clone().multiply(s)).add(0,.22,0),true);
            }
    }
    private CombatHits.Policy policy(Member m) {
        var p=Bukkit.getPlayer(m.owner());
        if (!alive() || !arena.member(p) || !m.life().equals(skills.admittedLife(p))
                || combat.plugin.getDatabaseManager().requiresReconciliation())
            return new CombatHits.Policy(false,true,false,false,false);
        return combat.policy(p,host);
    }
    private boolean strike(Member m,String clip,double damage){
        Player player=Bukkit.getPlayer(m.owner());
        if(!alive() || !arena.member(player) || !host.hasLineOfSight(player) || skills.valtheraInterrupted(host.getUniqueId()))return false;
        var impact=ValtheraEffects.guardianStrike(skills.valtheraBridge(),combat.hits(),m.life(),host.getUniqueId(),clip,
                base,damage,8,()->policy(m));
        if(!impact.landed() || !arena.member(player))return false;
        if(COUNTER.equals(clip) && player.isBlocking())player.setCooldown(Material.SHIELD,40);
        if(impact.push().horizontal()>0 && !skills.knockbackImmune(m.owner())){
            Vector push=player.getLocation().toVector().subtract(host.getLocation().toVector()).setY(0);
            if(push.lengthSquared()<1e-6)push=aim.clone();
            player.setVelocity(push.normalize().multiply(impact.push().horizontal()).setY(impact.push().vertical()));
        }
        return true;
    }
    private void paint(List<Member> players,int count,boolean pillars,double amount){
        List<Rune> sites=new ArrayList<>();
        long end=ticks+(pillars?24:56);
        for(int i=0;i<count;i++){
            Player p=Bukkit.getPlayer(players.get(i%players.size()).owner());
            if(!arena.member(p))continue;
            Location loc=p.getLocation();
            if(i>=players.size()){
                double angle=2*Math.PI*i/count;
                loc.add(Math.cos(angle)*4,0,Math.sin(angle)*4);
            }
            loc=ground(loc);
            if(loc==null)continue;
            sites.add(new Rune(loc,new SolarSeal(end)));
            ring(loc,SolarSeal.RADIUS,false);
        }
        if(sites.isEmpty())return;
        seals.add(new Seal(sites,end,pillars?PILLARS:"solar_seal",amount));
        if(!explained) {
            explained=true;
            for(var m:players){
                var p=Bukkit.getPlayer(m.owner());
                if(arena.member(p))p.sendMessage("§6Ấn mặt trời · Giữ Shift trong lõi xanh 0,5 giây để phá ấn hoặc né ra ngoài vòng.");
            }
        }
    }
    private Location ground(Location loc){
        var w=loc.getWorld();
        int x=loc.getBlockX(),z=loc.getBlockZ();
        if(!arena.inside(loc) || !w.isChunkLoaded(x>>4,z>>4))return null;
        for(int i=0;i<=3;i++){
            int y=loc.getBlockY()-i;
            if(!w.getBlockAt(x,y,z).isPassable())break;
            if(w.getBlockAt(x,y-1,z).getType().isOccluding()){
                Location floor=loc.clone();
                floor.setY(y);
                return arena.inside(floor)?floor:null;
            }
        }
        return null;
    }
    private boolean disarmed(Rune rune,List<Member> players,Set<UUID> busy){
        var site=rune.center;
        var holders=new LinkedHashSet<com.ashenrealms.rpg.skills.SkillPorts.Life>();
        for(var m:players){
            var p=Bukkit.getPlayer(m.owner());
            if(busy.contains(m.owner()) || !arena.member(p) || !p.isSneaking() || !p.isOnGround()
                    || combat.life.castLocked(m.life().session()) || skills.valtheraInterrupted(m.owner()))continue;
            var d=p.getLocation().subtract(site);
            if(SolarSeal.inCore(d.getX(),d.getY(),d.getZ())){
                busy.add(m.owner());
                holders.add(m.life());
            }
        }
        if(rune.seal.hold(ticks,holders).isPresent()){
            host.getWorld().spawnParticle(Particle.HAPPY_VILLAGER,site.clone().add(0,.55,0),12,.35,.25,.35,0);
            host.getWorld().playSound(site,Sound.BLOCK_AMETHYST_BLOCK_CHIME,1,1.5f);
            return true;
        }
        if(ticks%3==0)host.getWorld().spawnParticle(Particle.DUST,site.clone().add(0,.2,0),holders.isEmpty()?5:14,
                .23,.08,.23,0,new Particle.DustOptions(Color.AQUA,1.2f));
        return false;
    }
    private void resolveSeals(List<Member> players){
        if(seals.isEmpty())return;
        Set<UUID> busy=new HashSet<>();
        for(var it=seals.iterator();it.hasNext();){
            var seal=it.next();
            if(ticks<seal.end){
                seal.centers.removeIf(r->disarmed(r,players,busy));
                if(seal.centers.isEmpty()){it.remove();continue;}
                if(ticks%5==0)for(var r:seal.centers)ring(r.center,SolarSeal.RADIUS,seal.end-ticks<=10);
                continue;
            }
            it.remove();
            for(var r:seal.centers) if(r.seal.explodes(ticks))
                skills.enemyCues.pillar(host,r.center,SolarSeal.RADIUS);
            for(var r:seal.centers)host.getWorld().spawnParticle(Particle.FLAME,r.center.clone().add(0,1,0),28,.6,1,.6,.05);
            Set<UUID> touched=new HashSet<>();
            for(var m:players){
                var p=Bukkit.getPlayer(m.owner());
                if(!arena.member(p))continue;
                var feet=p.getLocation();
                for(var r:seal.centers) if(r.seal.explodes(ticks) && SolarSeal.inBlast(feet.getX()-r.center.getX(),
                        feet.getY()-r.center.getY(),feet.getZ()-r.center.getZ()) && touched.add(m.owner())){
                    if(strike(m,seal.clip,seal.amount))boss.solarHit();
                }
            }
        }
    }
    private void release(Move move,int hit,List<Member> players) {
        boolean slam=ECLIPSE.equals(move.clip()) && hit==2;
        if(slam && (leap==null || !leap.landed()))return;
        if(slam)landingOutline(host.getLocation());
        if(!PILLARS.equals(move.clip())){
            if(slam) skills.enemyCues.pillar(host,host.getLocation(),EclipseLeap.RADIUS);
            else skills.enemyCues.release(host,origin,aim,move,hit,Valthera.Tier.WORLD_GUARDIAN,false);
            double amount=base*boss.multiplier(move);
            for(var m:players) {
                var p=Bukkit.getPlayer(m.owner());
                if(!arena.member(p))continue;
                var delta=p.getLocation().toVector().subtract(origin.toVector());
                if(slam?leap.covers(p.getLocation()):Math.abs(delta.getY())<=3 && covers(move,hit,aim.dot(delta),aim.getX()*delta.getZ()-aim.getZ()*delta.getX()))
                    strike(m,move.clip(),amount);
            }
        }
        if(!alive() || skills.valtheraInterrupted(host.getUniqueId()))return;
        if(boss.summoning()){boss.summoned();arena.summon(host.getWorld());}
        if(boss.phase()>=2 && hit+1==move.area().hits() && !"attack".equals(move.clip()))
            paint(players,boss.seals(),false,base);
    }
    public void tick(List<Member> players){
        if(!alive())return;
        double fraction=skills.valtheraBridge().hpFraction(host.getUniqueId());
        boolean broken=skills.valtheraInterrupted(host.getUniqueId());
        boss.advance(++ticks,fraction,broken);
        if(ticks%5==1) {
            for(var p:bar.getPlayers())if(!arena.member(p))bar.removePlayer(p);
            for(var m:players) {
                Player p=Bukkit.getPlayer(m.owner());
                if(p!=null && !bar.getPlayers().contains(p))bar.addPlayer(p);
            }
            bar.setProgress(Math.clamp(fraction,0,1));
            bar.setColor(boss.phase()==3?BarColor.RED:BarColor.YELLOW);
            bar.setTitle("Fallen Guardian · "+boss.phase()+"/3 · Solar "+boss.charge()+"/3"
                    +(boss.guarding()?" · Aegis":"")+(boss.enraged()?" · Cuồng nộ":""));
        }
        if(broken){
            stopLeap();
            if(!staggered){cue("stagger");seals.clear();host.getPathfinder().stopPathfinding();}
            staggered=true;
            return;
        }
        staggered=false;
        resolveSeals(players);
        if(!alive() || skills.valtheraInterrupted(host.getUniqueId()))return;
        if(boss.phase()>=2 && ticks%4==0)for(int i=0;i<9;i++){
            double a=i*2*Math.PI/9+ticks*.015;
            particle(host.getLocation().add(.78*Math.sin(a),1.8+.78*Math.cos(a),0),boss.phase()==3 && i%2==0);
        }
        var cast=boss.current();
        if(cast!=null){
            int hit=boss.impact();
            if(ECLIPSE.equals(cast.clip())){
                if(hit==1)leap=new EclipseLeap(host,origin,landing,arena::inside);
                if(leap!=null)leap.step();
            }
            if(hit>=0)release(cast,hit,players);
            else if(boss.current()!=null && boss.elapsed()<cast.windup() && ticks%5==0)warnArea(cast);
            if(hit==2 || boss.current()==null)stopLeap();
            return;
        }
        stopLeap();
        if(boss.waiting()){
            host.getPathfinder().stopPathfinding();
            if(boss.guarding() && ticks%3==0)host.getWorld().spawnParticle(Particle.END_ROD,host.getEyeLocation(),6,.55,.5,.55,0);
            return;
        }
        focus=null;
        double nearest=Double.POSITIVE_INFINITY;
        for(var m:players){
            Player player=Bukkit.getPlayer(m.owner());
            if(!arena.member(player) || skills.valtheraTarget(player,host)==null)continue;
            double d=host.getLocation().distance(player.getLocation());
            if(m.owner().equals(boss.counterTarget())) {focus=player;nearest=d;break;}
            if(d<nearest){nearest=d;focus=player;}
        }
        if(focus==null){
            host.getPathfinder().stopPathfinding();
            if(seals.isEmpty())skills.idleHost(host,1);
            return;
        }
        if(boss.counterTarget()!=null && !focus.getUniqueId().equals(boss.counterTarget()))boss.breakGuard();
        host.lookAt(focus);
        Move move=host.hasLineOfSight(focus)?boss.begin(nearest):null;
        if(move==null){
            if(ticks%5==0)host.getPathfinder().moveTo(focus,nearest>4?1.65:1);
            return;
        }
        host.getPathfinder().stopPathfinding();
        origin=host.getLocation();
        aim=focus.getLocation().toVector().subtract(origin.toVector()).setY(0);
        if(aim.lengthSquared()<1e-6)aim=new Vector(0,0,1);
        aim.normalize();
        if(ECLIPSE.equals(move.clip())){
            var vec=focus.getLocation().toVector().subtract(origin.toVector()).setY(0);
            landing=origin.clone().add(aim.clone().multiply(Math.min(EclipseLeap.RANGE,vec.length())));
        }
        cue(move.clip());
        if(PILLARS.equals(move.clip()))paint(players,boss.pillars(),true,base*boss.multiplier(move));
        else warnArea(move);
    }
    private void stopLeap(){
        if(leap!=null){leap.stop();leap=null;}
    }
    public void close(){closed=true;stopLeap();seals.clear();bar.removeAll();}
}
