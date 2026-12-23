package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.skills.ValtheraEffects;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import java.util.*;
import java.util.logging.Level;
import org.bukkit.*;
import org.bukkit.entity.Husk;
import org.bukkit.entity.Player;
import org.bukkit.util.Vector;
import org.bukkit.util.BoundingBox;

/** One world-thread state machine per living encounter. No delayed damage tasks. */
final class ValtheraAgent {
    private final PaperValthera world;
    private long howlUntil;
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Valthera rules;
    private final Valthera.Mob spec;
    private final ValtheraBehaviour style;
    private final Warbear bear;
    private final Executioner executioner;
    private final Colossus colossus;
    private final Warhound hound;
    private HoundDash dash;
    private boolean staggered;
    private long now;
    private final Brain brain;
    private final int level;
    private final Husk body;
    private final Location home;
    private final int offset;
    private Life target;
    private Location origin;
    private Vector aim;
    private long began;
    private boolean returning;
    private record Shot(ValtheraFlight bolt,Move move,double amount) {}
    private final List<Shot> shots=new ArrayList<>();
    private double slope;
    private ValtheraRush rush;
    private Move charge;
    private double chargeDamage;
    private CrowDive dive;

    private final boolean fieldBound;
    private final Valthera.Point spawnPoint;
    ValtheraAgent(PaperValthera world,PaperCombat combat,PaperSkills skills,Valthera rules,Valthera.Mob spec,int level,Husk body,boolean fieldBound) {
        this.world=world;
        this.combat=combat;
        this.skills=skills;
        this.rules=rules;
        this.spec=spec;
        this.level=level;
        this.body=body;
        home=body.getLocation();
        this.fieldBound=fieldBound;
        spawnPoint=new Valthera.Point(home.getX(),home.getZ());
        offset=Math.floorMod(body.getEntityId(),5);
        style=world.behaviour(body.getWorld(),spec.id());
        bear=Warbear.ID.equals(spec.id())?skills.bindWarbear(body.getUniqueId()):null;
        executioner=Executioner.ID.equals(spec.id())?skills.bindExecutioner(body.getUniqueId()):null;
        colossus=Colossus.ID.equals(spec.id())?skills.bindColossus(body.getUniqueId()):null;
        hound=Warhound.ID.equals(spec.id())?skills.bindWarhound(body.getUniqueId()):null;
        brain=new Brain(style);
        Bukkit.getMobGoals().removeAllGoals(body);
    }

    void howl(long tick) { howlUntil=tick+120; }

    private Life valid(Player p) {
        if (p==null || p.getWorld()!=body.getWorld() || p.getGameMode()!=GameMode.SURVIVAL || p.isDead()
                || !p.isOnline() || p.getLocation().distanceSquared(home)>style.leash()*style.leash()
                || combat.plugin.getResourceManager().isCustodyPending(p.getUniqueId())
                || safe(p.getLocation()) || world.arenaDenied(p,body) || combat.policy(p,body).denied()) return null;
        return skills.valtheraTarget(p,body);
    }

    private boolean safe(Location at) {
        return world.forbidden(body,at) || world.resetAggro(body,at) || outsideHomeArea(at);
    }
    private boolean outsideHomeArea(Location at) {
        if(world.upperWorld(at.getWorld()))return world.outsideForestHome(body,home,at);
        if(fieldBound)return outsideRoamingField(at);
        return rules.territory(new Valthera.Point(at.getX(),at.getZ()))!=rules.territory(spawnPoint);
    }
    boolean fieldBound(){return fieldBound;}
    boolean outsideRoamingField(Location at) {
        return at.getWorld()!=home.getWorld() || !rules.sameRoamingField(spawnPoint,
                new Valthera.Point(at.getX(),at.getZ()));
    }

    private void cancel() {
        if (executioner!=null && executioner.interrupt(now)) cue("stagger");
        if (bear!=null) bear.cancel();
        if (hound!=null) hound.interrupt();
        if (dash!=null) { dash.stop(); dash=null; }
        if (dive!=null) { dive.stop(); dive=null; }
        if (rush!=null) { rush.stop(); rush=null; }
        brain.interrupt();
        body.getPathfinder().stopPathfinding();
        target=null;
    }

    void tick(long tick) {
        now=tick;
        Location at=body.getLocation();
        if (!body.isValid() || body.isDead() || at.getWorld()!=home.getWorld()) return;
        if (!shots.isEmpty()) advanceShots();
        if (hound!=null) {
            if (hound.exposed() || hound.disrupted()) {
                if (!staggered) { cancel(); cue("stagger"); }
                staggered=true;
                return;
            }
            staggered=false;
        }
        if (colossus!=null) {
            if (colossus.advance(tick)) {
                cancel();
                cue("stagger");
                return;
            }
            if (tick%3==0 && colossus.hot()) {
                double yaw=Math.toRadians(body.getBodyYaw());
                body.getWorld().spawnParticle(Particle.FLAME,at.clone().add(-.35*Math.sin(yaw),
                        body.getHeight()*.64,.35*Math.cos(yaw)),3,.05,.08,.05,0);
            }
            if (tick%5==0 && colossus.shield()>0)
                body.getWorld().spawnParticle(Particle.END_ROD,at.clone().add(0,1,0),6,.5,.75,.5,0);
        }
        if (executioner!=null) {
            if (executioner.disrupted()) cancel();
            if (executioner.advance(tick,at.getX(),at.getY(),at.getZ())) {
                cancel();
                cue("stagger");
            }
            if (executioner.exposed(tick)) return;
            if (executioner.active(tick) && tick%5==0) bannerRing();
        }
        if (skills.valtheraInterrupted(body.getUniqueId())) {
            cancel();
            return;
        }
        boolean scan=tick%5==offset;
        double fromHome=at.distanceSquared(home);
        if (world.resetAggro(body,at) || outsideHomeArea(at)) {
            if(!returning || target!=null)cancel();
            returning=true;
            if(scan){
                body.getPathfinder().moveTo(home,1);
                if(shots.isEmpty())skills.idleHost(body,5);
            }
            return;
        }
        if (fromHome>style.leash()*style.leash()) returning=true;
        if (returning) {
            if (target!=null) cancel();
            if (fromHome<4) returning=false;
            else if (scan) {
                body.getPathfinder().moveTo(home,1);
                if(shots.isEmpty())skills.idleHost(body,5);
            }
            return;
        }
        if (!scan && brain.current()==null && rush==null && dash==null) return;
        if (hound!=null && scan && brain.current()==null && dash==null) {
            Life prey=hound.prey();
            if (body.getTarget() instanceof Player forced && valid(forced)!=null) target=valid(forced);
            else if (prey!=null) {
                Player marked=Bukkit.getPlayer(prey.id());
                if (prey.equals(valid(marked)) && body.hasLineOfSight(marked)) target=prey;
            }
        }
        Player player=target==null?null:Bukkit.getPlayer(target.id());
        if (target!=null && !target.equals(valid(player))) {
            cancel();
            return;
        }
        if (player==null) {
            double best=style.aggro()*style.aggro();
            var forced=body.getTarget();
            if (forced instanceof Player focus && valid(focus)!=null) player=focus;
            else for (Player p:body.getWorld().getPlayers()) {
                double d=at.distanceSquared(p.getLocation());
                if (d<best && valid(p)!=null && body.hasLineOfSight(p)) { best=d; player=p; }
            }
            if (player==null) {
                if (fromHome>9) body.getPathfinder().moveTo(home,1);
                if(scan && shots.isEmpty())skills.idleHost(body,5);
                return;
            }
            target=valid(player);
            if (target==null) return;
        }
        if (dash!=null) {
            advanceDash(player,tick);
            return;
        }
        if (rush!=null) {
            advanceRush();
            brain.advance(tick);
            return;
        }
        if (dive!=null) {
            advanceDive(tick);
            return;
        }
        if (brain.current()!=null) {
            Move cast=brain.current();
            if (cast.area().ranged() && !cast.clip().equals("attack") && tick-began<cast.windup()
                    && player.getLocation().distanceSquared(at)<4) {
                cancel();
                return;
            }
            int hit=brain.advance(tick);
            if (tick-began<cast.windup() && (tick-began)%4==0) telegraph(cast);
            if (hit>=0) release(cast,hit,player,tick);
            return;
        }
        if (brain.recovering(tick)) return;
        Location to=player.getLocation();
        double distance=at.distance(to);
        body.lookAt(player);
        Move move=null;
        if(body.hasLineOfSight(player) && Math.abs(at.getY()-to.getY())<=2.5) {
            if (hound!=null) {
                var data=combat.data(player);
                move=hound.choose(brain,tick,distance,data!=null && data.hasPlayerClass()?data.getPlayerClass().getId():"");
            }
            else if (colossus!=null) move=colossus.choose(brain,distance,skills.valtheraBridge().hpFraction(body.getUniqueId()));
            else if (executioner!=null) move=executioner.choose(brain,tick,distance,skills.valtheraBridge().hpFraction(body.getUniqueId()));
            else move=brain.begin(tick,distance,spec.id().equals("valthera_briar_stalker")
                    && world.rally(body,8,false,false));
        }
        if (move==null) {
            navigate(at,to,distance,tick);
            return;
        }
        beginMove(move,player,tick);
    }
    private void beginMove(Move move,Player player,long tick) {
        Location at=body.getLocation(),to=player.getLocation();
        body.getPathfinder().stopPathfinding();
        began=tick;
        origin=at;
        aim=to.toVector().subtract(at.toVector()).setY(0);
        slope=(to.getY()+player.getHeight()*.55-at.getY()-body.getEyeHeight())/Math.max(1,aim.length());
        if (aim.lengthSquared()<1e-6) aim=new Vector(0,0,1);
        else aim.normalize();
        if (CrowDive.ID.equals(spec.id()) && move.clip().equals("skill_1")) {
            dive=new CrowDive(body,aim,move,p->!safe(p) && p.distanceSquared(home)<=style.leash()*style.leash());
            charge=move;
            chargeDamage=spec.damage()*move.damage()*(tick<howlUntil?1.15:1);
            advanceDive(tick);
            if(dive==null)return;
            body.getWorld().playSound(at,Sound.ENTITY_PHANTOM_SWOOP, .7f,1.55f);
        }
        cue(move.clip());
        telegraph(move);
    }

    private void cue(String clip) {
        var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
        try {
            if (visuals!=null) visuals.cue(body,clip);
        } catch (RuntimeException | LinkageError problem) {
            combat.plugin.getLogger().log(Level.WARNING,"Valthera animation "+spec.id(),problem);
        }
    }

    private void navigate(Location at, Location to, double distance, long tick) {
        boolean ranged=style.basic().equals("h_ranged_shot");
        Vector dir=to.toVector().subtract(at.toVector()).setY(0);
        if (dir.lengthSquared()<1e-6) return;
        dir.normalize();
        Location goal=to;
        if (ranged && distance<8) goal=at.clone().subtract(dir.multiply(3));
        else if (distance>3 && (spec.id().endsWith("_wolf") || spec.id().endsWith("_stalker")
                || spec.id().endsWith("_rat") || (ranged && distance<13))) {
            double side=((tick/20+offset)%2==0?1:-1)*2;
            goal=(ranged?at:to).clone().add(-dir.getZ()*side,0,dir.getX()*side);
        }
        if (safe(goal) || goal.distanceSquared(home)>style.leash()*style.leash()
                || !goal.getWorld().isChunkLoaded(goal.getBlockX()>>4,goal.getBlockZ()>>4)) return;
        double run=style.run()*(bear==null?1:bear.speed());
        body.getPathfinder().moveTo(goal,(distance>4?run/style.walk():1)*(tick<howlUntil?1.15:1)*(hound==null?1:hound.power()));
    }

    private void bannerRing() {
        var dust=new Particle.DustOptions(Color.fromRGB(178,12,31),1.25f);
        for(int i=0;i<36;i++) {
            double angle=Math.PI*i/18;
            body.getWorld().spawnParticle(Particle.DUST,executioner.x()+7*Math.cos(angle),
                    executioner.y()+.15,executioner.z()+7*Math.sin(angle),1,0,0,0,0,dust);
        }
    }
    private void telegraph(Move move) {
        var area=move.area();
        var dust=new Particle.DustOptions(area.ranged()?Color.ORANGE:Color.RED,1.1f);
        for (int i=0;i<=8;i++) {
            double f=i/8.0;
            double degrees=switch(area.shape()) {
                case CIRCLE,AURA -> f*360;
                case ARC -> (f-.5)*area.width();
                case FAN -> ((i%3)-1)*12;
                default -> 0;
            };
            double radius=switch(area.shape()) {
                case CIRCLE,AURA,ARC -> area.range();
                case FAN -> (1+i/3)*area.range()/3;
                default -> f*area.range();
            };
            Vector v=aim.clone().rotateAroundY(Math.toRadians(degrees)).multiply(radius);
            if (Colossus.QUAKE.equals(move.clip()))
                body.getWorld().spawnParticle(Particle.DUST,origin.clone().add(v.clone().multiply(.5)).add(0,.25,0),
                        1,0,0,0,0,new Particle.DustOptions(Color.ORANGE,1.3f));
            if(area.shape()==Shape.STRIP) {
                for(int side:new int[]{-1,1}) {
                    Vector edge=new Vector(-aim.getZ(),0,aim.getX()).multiply(side*area.width()/2);
                    body.getWorld().spawnParticle(Particle.DUST,origin.clone().add(v).add(edge).add(0,.22,0),1,0,0,0,0,dust);
                }
                continue;
            }
            body.getWorld().spawnParticle(Particle.DUST,origin.clone().add(v).add(0,.25,0),1,0,0,0,0,dust);
        }
    }

    private void release(Move move,int hit,Player focus,long tick) {
        if (!target.equals(valid(focus)) || !body.hasLineOfSight(focus)
                || origin.distanceSquared(body.getLocation())>4) {
            if (executioner!=null && Executioner.BANNER.equals(move.clip())) cancel();
            if (hound!=null) hound.interrupt();
            return;
        }
        Area area=move.area();
        skills.enemyCues.release(body,origin,aim,move,hit,spec.tier(),false);
        if (area.shape()==Shape.AURA) {
            world.rally(body,area.range(),true,false);
            return;
        }
        double amount=spec.damage()*move.damage()*(tick<howlUntil?1.15:1)/area.hits();
        if (hound!=null) {
            amount*=hound.power();
            if (Warhound.HOWL.equals(move.clip())) hound.howl();
            if (area.shape()==Shape.LINE || Warhound.TAIL.equals(move.clip())) {
                dash=new HoundDash(body,move,aim,focus.getLocation(),(began+offset)%2==0?1:-1,hound.speed(target));
                charge=move;
                chargeDamage=amount;
                advanceDash(focus,tick);
                return;
            }
        }
        if (colossus!=null) {
            if (Colossus.CRASH.equals(move.clip())) colossus.overheat();
            if (Colossus.QUAKE.equals(move.clip())) {
                amount*=area.hits();
                for (int i=0;i<32;i++) {
                    double a=i*Math.PI/16,r=hit==0?3.5:7;
                    body.getWorld().spawnParticle(Particle.CRIT,origin.clone().add(r*Math.cos(a),.25,r*Math.sin(a)),1,0,0,0,0);
                }
            }
        }
        if (executioner!=null) {
            if (executioner.active(tick)) amount*=1.2;
            if (Executioner.BANNER.equals(move.clip())) {
                executioner.raise(tick,origin.getX(),origin.getY(),origin.getZ());
                bannerRing();
            }
        }
        if (area.shape()==Shape.LINE) {
            if (bear!=null) bear.launch();
            rush=new ValtheraRush(body,aim,move);
            charge=move;
            chargeDamage=amount;
            advanceRush();
            return;
        }
        if (area.ranged()) {
            Vector heading=aim.clone().setY(slope);
            if (area.shape()==Shape.FAN) heading.rotateAroundY(Math.toRadians((hit-1)*12));
            Set<Life> candidates=new HashSet<>();
            for (Player p:body.getWorld().getPlayers()) {
                Life life=valid(p);
                if (life!=null) candidates.add(life);
            }
            boolean piercing=move.status().equals("Stagger + Bleed");
            shots.add(new Shot(new ValtheraFlight(body.getEyeLocation().toVector(),heading,area.range(),
                    piercing?2.4:1.6,piercing,candidates),move,amount));
            return;
        }
        if (bear!=null && Warbear.ROAR.equals(move.clip())) bear.roar();
        if (move.status().startsWith("Ally +15% DEF")) world.rally(body,area.range(),true,true);
        for (Player p:body.getWorld().getPlayers()) {
            if (body.isDead() || !body.isValid() || skills.valtheraInterrupted(body.getUniqueId())) return;
            var delta=p.getLocation().toVector().subtract(origin.toVector());
            double forward=aim.dot(delta),side=aim.getX()*delta.getZ()-aim.getZ()*delta.getX();
            if (Math.abs(delta.getY())>2.5) continue;
            boolean covers=colossus!=null?Colossus.covers(move,forward,side,hit)
                    :executioner!=null?Executioner.covers(move,forward,side,hit):area.covers(forward,side,hit);
            if (!covers) continue;
            Life life=valid(p);
            if (life==null || !body.hasLineOfSight(p)) continue;
            if (executioner!=null) {
                int previous=ValtheraEffects.marks(skills.valtheraBridge(),life,body.getUniqueId());
                ValtheraEffects.executionStrike(skills.valtheraBridge(),combat.hits(),life,body.getUniqueId(),
                        move,hit,spec.damage(),amount,level,()->world.effectPolicy(life));
                if (life.equals(valid(p))) {
                    int stacks=ValtheraEffects.marks(skills.valtheraBridge(),life,body.getUniqueId());
                    if (stacks==3 && previous<3) p.sendMessage(net.kyori.adventure.text.Component.text("Dấu hành quyết  3/3  ·  Né ngang đòn bổ!",
                            net.kyori.adventure.text.format.NamedTextColor.RED));
                }
            } else if (colossus!=null) {
                var push=ValtheraEffects.colossusStrike(skills.valtheraBridge(),combat.hits(),life,body.getUniqueId(),
                        move,hit,spec.damage(),amount,level,()->world.effectPolicy(life));
                displace(p,life,push);
            } else strike(p,life,move,amount);
        }
    }

    private void advanceDive(long tick) {
        var flight=dive;
        brain.advance(tick);
        flight.step();
        if(flight.stopped() && !flight.finished()){cancel();return;}
        if(tick-began==charge.windup()-2)telegraph(charge);
        body.getWorld().spawnParticle(Particle.SQUID_INK,body.getLocation().add(0,.6,0),3,.15,.08,.15,.01);
        if(tick-began>charge.windup())for(Player p:body.getWorld().getPlayers()){
            if (!body.isValid() || body.isDead() || skills.valtheraInterrupted(body.getUniqueId()))break;
            if (!flight.contact(p.getUniqueId(),p.getLocation()))continue;
            var life=valid(p);
            if (life!=null && body.hasLineOfSight(p))strike(p,life,charge,chargeDamage);
        }
        if(flight.stopped())dive=null;
    }

    private void advanceDash(Player focus,long tick) {
        dash.step(at->!safe(at) && at.distanceSquared(home)<=style.leash()*style.leash());
        for (Player p:body.getWorld().getPlayers()) {
            if (!body.isValid() || body.isDead() || hound.exposed() || skills.valtheraInterrupted(body.getUniqueId())) break;
            Life life=valid(p);
            if (life!=null && body.hasLineOfSight(p) && dash.contact(p.getUniqueId(),p.getLocation()))
                strike(p,life,charge,chargeDamage);
        }
        if (!dash.done()) return;
        boolean chain=dash.complete() && Warhound.FLANK.equals(charge.clip());
        dash=null;
        if (chain && body.isValid() && !body.isDead() && !skills.valtheraInterrupted(body.getUniqueId())
                && target.equals(valid(focus)) && body.hasLineOfSight(focus)) {
            Move bite=brain.followFlank(tick,focus.getLocation().distance(body.getLocation()));
            if (bite!=null) {
                body.lookAt(focus);
                beginMove(bite,focus,tick);
                return;
            }
        }
        brain.advance(tick);
    }

    private void advanceRush() {
        rush.step(at->!safe(at) && at.distanceSquared(home)<=style.leash()*style.leash());
        for (Player p:body.getWorld().getPlayers()) {
            if (!body.isValid() || body.isDead() || (bear!=null && bear.stunned())) break;
            Life life=valid(p);
            if (life!=null && body.hasLineOfSight(p) && rush.contact(p.getUniqueId(),p.getLocation()))
                strike(p,life,charge,chargeDamage);
        }
        if (rush.done()) {
            if (bear!=null) {
                if (rush.hitWall()) shatter();
                bear.cancel();
            }
            rush=null;
        }
    }
    private void shatter() {
        if (!body.isValid() || body.isDead() || !bear.shatter()) return;
        rush.stop();
        brain.interrupt();
        body.getPathfinder().stopPathfinding();
        cue(Warbear.SHATTER);
        body.getWorld().spawnParticle(Particle.CRIT,body.getLocation().add(0,1,0),18,.55,.55,.55,.15);
        body.getWorld().playSound(body.getLocation(),org.bukkit.Sound.ENTITY_ITEM_BREAK,1,.75f);
    }

    private void advanceShots() {
        World arena=body.getWorld();
        for (var it=shots.iterator();it.hasNext();) {
            Shot shot=it.next();
            var bolt=shot.bolt();
            var from=bolt.start().toLocation(arena);
            var to=from.clone().add(bolt.direction().multiply(bolt.step()));
            if (safe(from) || safe(to) || !arena.getWorldBorder().isInside(to)
                    || !arena.isChunkLoaded(from.getBlockX()>>4,from.getBlockZ()>>4)
                    || !arena.isChunkLoaded(to.getBlockX()>>4,to.getBlockZ()>>4)
                    || !arena.isChunkLoaded(to.getBlockX()>>4,from.getBlockZ()>>4)
                    || !arena.isChunkLoaded(from.getBlockX()>>4,to.getBlockZ()>>4)) {
                it.remove();
                continue;
            }
            var obstruction=arena.rayTraceBlocks(from,bolt.direction(),bolt.step(),FluidCollisionMode.NEVER,true);
            double distance=obstruction==null?Double.POSITIVE_INFINITY:obstruction.getHitPosition().distance(bolt.start());
            var boxes=new HashMap<Life,BoundingBox>();
            for (Player p:arena.getPlayers()) {
                if (p.getLocation().distanceSquared(from)>25) continue;
                Life life=valid(p);
                if (life!=null) boxes.put(life,p.getBoundingBox().expand(.15));
            }
            for (var hit:bolt.advance(distance,boxes)) {
                Player p=Bukkit.getPlayer(hit.life().id());
                if (hit.life().equals(valid(p))) strike(p,hit.life(),shot.move(),shot.amount());
            }
            arena.spawnParticle(Particle.CRIT,bolt.start().toLocation(arena),2,0,0,0,0);
            if (bolt.ended()) it.remove();
        }
    }

    private void strike(Player p,Life life,Move move,double amount) {
        if (hound!=null) {
            ValtheraEffects.houndStrike(skills.valtheraBridge(),combat.hits(),life,body.getUniqueId(),hound,
                    move.clip(),spec.damage()*hound.power(),amount,level,()->world.effectPolicy(life));
            return;
        }
        var push=bear!=null ? ValtheraEffects.bearStrike(skills.valtheraBridge(),combat.hits(),life,
                body.getUniqueId(),move.clip(),amount,level,()->world.effectPolicy(life))
                : ValtheraEffects.strike(skills.valtheraBridge(),combat.hits(),life,body.getUniqueId(),
                ValtheraEffects.Status.parse(move.status()),spec.damage(),amount,level,
                spec.id().endsWith("_cultist") || spec.id().equals("sylvaris_archdruid_queen") ? DamageType.MAGICAL : DamageType.PHYSICAL,
                move.area().ranged(),()->world.effectPolicy(life));
        if (bear!=null && push.countered()) shatter();
        displace(p,life,push);
    }
    private void displace(Player p,Life life,ValtheraEffects.Push push) {
        if ((push.horizontal()>0 || push.vertical()>0) && life.equals(valid(p))
                && !skills.knockbackImmune(life.id())) {
            Vector away=p.getLocation().toVector().subtract(body.getLocation().toVector()).setY(0);
            if (away.lengthSquared()<1e-6) away=aim.clone();
            p.setVelocity(away.normalize().multiply(push.horizontal()).setY(push.vertical()));
        }
    }
}
