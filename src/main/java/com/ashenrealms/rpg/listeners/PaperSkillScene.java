package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.StatType;
import com.ashenrealms.rpg.world.valthera.ValtheraHealth;
import org.bukkit.*;
import com.ashenrealms.rpg.skills.SkillPorts.Effect;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.*;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;
import java.util.*;
import java.util.concurrent.ThreadLocalRandom;
import static com.ashenrealms.rpg.combat.CombatTarget.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

/** Geometry is sampled on the gameplay thread. Delayed actions retain only world UUID and coordinates. */
final class PaperSkillScene implements CombatSkillBridge.Scene {
    record Aim(Life owner,Vector eye,Vector facing,Vector center,long captured) {}
    private final PaperCombat combat;
    final NonPlayerCombatRegistry registry;
    private final Map<UUID,Life> lives;
    private final Map<UUID,Aim> aim=new HashMap<>();
    private final Map<UUID,Map<UUID,Double>> flightDistances=new HashMap<>();
    private final Map<UUID,NonPlayerTarget> mobs=new HashMap<>();
    private final Map<UUID,CombatClock.Deadline> veils=new HashMap<>(),bossSight=new HashMap<>();
    boolean concealed(UUID player,Entity mob) {
        var end=(mob instanceof Boss || mob.getScoreboardTags().contains("ashen.boss")?bossSight:veils).get(player);
        return end!=null && end.isActiveAt(combat.life.clock.monotonicNanos());
    }
    private void reveal(UUID id) {
        if(veils.remove(id)!=null && Bukkit.getPlayer(id) instanceof Player hidden)
            for(Player viewer:Bukkit.getOnlinePlayers()) viewer.showPlayer(combat.plugin,hidden);
        bossSight.remove(id);
        for(var entry:Map.copyOf(distractedBosses).entrySet()) {
            if(entry.getValue().player.equals(id)) {
                distractedBosses.remove(entry.getKey());restoreTarget(entry.getKey(),entry.getValue());
            }
        }
    }
    final SummonWindow summons=new SummonWindow();
    @Override public void watchBash(NonPlayerTarget target, Runnable onInterrupt) {
        if (summoning(target, true)) summons.arm(target, Bukkit.getCurrentTick(), onInterrupt);
    }

    boolean summoning(NonPlayerTarget target, boolean warming) {
        if (target==null || !target.equals(trackedMob(target.id())) || !registry.alive(target)
                || !(entity(target.id()) instanceof Evoker evoker) || !evoker.isValid() || evoker.isDead()
                || !target.worldId().equals(evoker.getWorld().getUID().toString()) || !combat.managed(evoker.getWorld())
                || ((Spellcaster)evoker).getSpell()!=Spellcaster.Spell.SUMMON_VEX) return false;
        var goals=Bukkit.getMobGoals().getRunningGoals(evoker).stream()
                .filter(g -> com.destroystokyo.paper.entity.ai.VanillaGoal.EVOKER_SUMMON_SPELL.equals(g.getKey())).toList();
        return goals.size()==1 && goals.getFirst().shouldStayActive()==warming;
    }

    NonPlayerTarget trackedMob(UUID id) { return mobs.get(id); }
    static boolean chestRay(BoundingBox box,float yaw,Vector eye,Vector facing,double range) {
        if (!(range>0) || box.contains(eye) || facing.lengthSquared()<1e-9) return false;
        var ray=box.rayTrace(eye,facing,range);
        if (ray==null) return false;
        Vector contact=ray.getHitPosition();
        double height=(contact.getY()-box.getMinY())/box.getHeight();
        if (height<.48 || height>.80) return false;
        double x=contact.getX()-box.getCenterX(),z=contact.getZ()-box.getCenterZ();
        double angle=Math.toRadians(yaw),dx=-Math.sin(angle),dz=Math.cos(angle);
        double width=Math.min(box.getWidthX(),box.getWidthZ());
        return dx*x+dz*z>=.18*width && Math.abs(dx*z-dz*x)<=.33*width;
    }
    @Override public boolean frontContact(Cast c,NonPlayerTarget target) {
        if (!target.equals(trackedMob(target.id())) || !(entity(target.id()) instanceof Husk body)) return false;
        Vector offset=snapshot(c).eye().clone().subtract(body.getLocation().toVector()).setY(0);
        double yaw=Math.toRadians(body.getBodyYaw());
        return -offset.getX()*Math.sin(yaw)+offset.getZ()*Math.cos(yaw)>=0;
    }
    @Override public boolean chestContact(Cast c,NonPlayerTarget target) {
        if (!target.equals(trackedMob(target.id())) || !(entity(target.id()) instanceof Husk body)) return false;
        Aim a=snapshot(c);
        double reach=c.skill().range();
        var box=body.getBoundingBox();
        if (!chestRay(box,body.getBodyYaw(),a.eye,a.facing,reach)) return false;
        double distance=box.rayTrace(a.eye,a.facing,reach).getHitPosition().distance(a.eye);
        return body.getWorld().rayTraceBlocks(a.eye.toLocation(body.getWorld()),a.facing,distance,
                FluidCollisionMode.NEVER,true)==null;
    }
    private record LostTarget(UUID player,UUID world,CombatClock.Deadline until) {}
    private final Map<UUID,LostTarget> distractedBosses=new HashMap<>();
    private void restoreTarget(UUID id,LostTarget prior) {
        if(entity(id) instanceof Mob mob && mob.isValid() && mob.getTarget()==null
                && mob.getWorld().getUID().equals(prior.world) && Bukkit.getPlayer(prior.player) instanceof Player p
                && p.isOnline() && !p.isDead() && p.getWorld()==mob.getWorld()) mob.setTarget(p);
    }
    private final Map<Life,Vector> destinations=new HashMap<>();
    private final NamespacedKey poise,res;
    private final Map<UUID,Double> observedHp=new HashMap<>();
    private final Map<UUID,ValtheraHealth> scales=new HashMap<>();
    void bindHost(LivingEntity body,int maxHp) {
        UUID id=body.getUniqueId();
        var scale=new ValtheraHealth(maxHp,attribute(body,Attribute.MAX_HEALTH));
        if (!body.isValid() || body.isDead() || body.getHealth()!=scale.display(maxHp)
                || mobs.containsKey(id) || scales.putIfAbsent(id,scale)!=null)
            throw new IllegalStateException("Invalid Valthera spawn "+id);
        try {
            if (!(target(id) instanceof NonPlayerTarget)) throw new IllegalStateException("Missing host "+id);
        } catch(RuntimeException ex) { retireMob(id); throw ex; }
    }
    double hostDisplay(NonPlayerTarget target) {
        var scale=Objects.requireNonNull(scales.get(target.id()));
        var pool=registry.snapshot(target).orElseThrow();
        if (pool.maxHp()!=scale.logicalMax()) throw new IllegalStateException("Host scale mismatch");
        return scale.display(pool.hp());
    }
    private long generation;
    void publishing(UUID id,double hp) { observedHp.put(id,hp); }
    PaperSkillScene(PaperCombat combat,Map<UUID,Life> lives) {
        this.combat=combat;this.lives=lives;registry=NonPlayerCombatRegistry.forGlobalSpawnSequence(combat.life.clock);
        poise=new NamespacedKey(combat.plugin,"max_poise");res=new NamespacedKey(combat.plugin,"resistance");
    }
    static void main() { if (!Bukkit.isPrimaryThread()) throw new IllegalStateException("Paper skill access off main thread"); }
    static Entity entity(UUID id) { main();return Bukkit.getEntity(id); }
    public Life lifeOf(UUID id) { return lives.get(id); }
    public CombatTarget target(UUID id) {
        Entity e=entity(id);
        if (!(e instanceof LivingEntity living) || !e.isValid() || living.isDead()) return null;
        String world=e.getWorld().getUID().toString();
        if (e instanceof Player p) {
            Life l=lives.get(id);
            return p.isOnline() && l!=null && l.world().equals(e.getWorld().getUID())?new PlayerTarget(l.session(),world):null;
        }
        if (living instanceof ArmorStand || living.hasMetadata("NPC")) return null;
        var old=mobs.get(id);
        if (old!=null && old.worldId().equals(world)) {
            double hp=living.getHealth();
            if(!Objects.equals(observedHp.get(id),hp)) {
                var scale=scales.get(id);
                MobEntityHealth.observed(registry,old,scale==null ? hp : scale.logical(hp));
                observedHp.put(id,hp);
            }
            return old;
        }
        if(old!=null) retireMob(id);
        var kind=living instanceof Boss || living.getScoreboardTags().contains("ashen.boss")?TargetKind.BOSS:TargetKind.MOB;
        generation = Math.incrementExact(generation);
        var mob=new NonPlayerTarget(id,world,generation,kind);
        var data=e.getPersistentDataContainer();
        double hp=living.getHealth();
        if(hp<=0)return null;
        double maxPoise=data.getOrDefault(poise,PersistentDataType.DOUBLE,attribute(living,Attribute.MAX_HEALTH));
        var scale=scales.get(id);
        double max=scale==null ? Math.max(hp,attribute(living,Attribute.MAX_HEALTH)) : scale.logicalMax();
        registry.spawn(mob,max,maxPoise>0 && Double.isFinite(maxPoise)?maxPoise:hp,attribute(living,Attribute.ARMOR),
                Math.max(0,data.getOrDefault(res,PersistentDataType.DOUBLE,0.)));
        MobEntityHealth.observed(registry,mob,scale==null ? hp : scale.logical(hp));observedHp.put(id,hp);
        mobs.put(id,mob);return mob;
    }
    private static double attribute(LivingEntity e,Attribute type) {
        var a=e.getAttribute(type);return a==null?0:a.getValue();
    }
    void retireMob(UUID id) { summons.retire(mobs.get(id)); distractedBosses.remove(id);scales.remove(id);observedHp.remove(id);var mob=mobs.remove(id);if(mob!=null) registry.despawn(mob); }
    @Override public boolean ascended(){
        var skills=combat.skills;
        return skills!=null && skills.ascended();
    }
    public Target playerView(PlayerTarget t) {
        Player p=Bukkit.getPlayer(t.id());var data=combat.data(p);var resources=combat.plugin.getResourceManager();
        double max=resources.getMax(t.id(),ResourceType.HP);
        return new Target(t.id(),TargetKind.PLAYER,data!=null && data.hasRace()?data.getRace().getId():"",
                combat.incomingDefense(t.id()),combat.stat(t.id(),StatType.RES),max,max>0?resources.getCurrent(t.id(),ResourceType.HP)/max:0,0);
    }
    void capture(Cast c) { snapshot(c); }
    private Aim snapshot(Cast c) {
        return aim.computeIfAbsent(c.id(),ignored->{
            Player p=Bukkit.getPlayer(c.life().id());
            Location eye=p.getEyeLocation();Vector facing=eye.getDirection();
            Vector center=p.getLocation().toVector();
            if(c.skill().range()>0) {
                boolean ground=placed(c);
                double raySize=ground?1.35:0.0;
                var hit=p.getWorld().rayTrace(eye,facing,c.skill().range(),FluidCollisionMode.NEVER,true,raySize,
                        e->e!=p && e instanceof LivingEntity && !(e instanceof ArmorStand));
                if(hit!=null && hit.getHitPosition()!=null) {
                    center=hit.getHitPosition();
                } else {
                    center=eye.toVector().add(facing.clone().multiply(c.skill().range()));
                    if(ground) {
                        var down=p.getWorld().rayTraceBlocks(center.toLocation(p.getWorld()),new Vector(0,-1,0),16,FluidCollisionMode.NEVER,true);
                        if(down!=null && down.getHitPosition()!=null) center=down.getHitPosition();
                        else center.setY(p.getLocation().getY());
                    }
                }
            }
            return new Aim(c.life(),eye.toVector(),facing,center,combat.life.clock.monotonicNanos());
        });
    }
    private static boolean placed(Cast c) {
        return switch(c.skill().behavior()) {
            case METEOR_FALL,FLAME_BURST,HUNTER_TRAP,RAIN_OF_ARROWS,DIVINE_SANCTUARY -> true; default -> false;
        };
    }
    private static Vector nearest(BoundingBox box,Vector p) {
        return new Vector(Math.clamp(p.getX(),box.getMinX(),box.getMaxX()),Math.clamp(p.getY(),box.getMinY(),box.getMaxY()),
                Math.clamp(p.getZ(),box.getMinZ(),box.getMaxZ()));
    }
    static boolean contains(BoundingBox box,Vector origin,Vector facing,double range,double radius,double angle,boolean ground) {
        Vector delta=nearest(box,origin).subtract(origin);double d=delta.length();
        if(ground)return Math.hypot(delta.getX(),delta.getZ())<=radius && Math.abs(delta.getY())<=Math.max(radius,4.0);
        if(range==0)return d<=radius;
        if(angle>0)return d<=range && (d==0 || facing.dot(delta)/d>=Math.cos(Math.toRadians(angle*.5)));
        var rayBox=box.clone().expand(radius);
        return rayBox.contains(origin) || rayBox.rayTrace(origin,facing,range)!=null;
    }
    private CombatCandidate sample(Cast c,Entity e,CombatTarget t,SkillPhase.Kind phase,double range,double radius,double angle) {
        Player caster=Bukkit.getPlayer(c.life().id());Aim a=snapshot(c);
        boolean ground=placed(c);
        boolean responsive=c.skill().behavior()==SkillBehaviorId.SACRED_SHIELD || c.skill().behavior()==SkillBehaviorId.ARCANE_SHIELD
                || c.skill().behavior()==SkillBehaviorId.COUNTER_STANCE;
        if(responsive) range=0;
        Vector origin=responsive?caster.getLocation().toVector():ground?a.center:a.eye;
        BoundingBox box=e.getBoundingBox();Vector delta=nearest(box,origin).subtract(origin);
        double d=delta.length();boolean shape;
        shape=contains(box,origin,a.facing,range,radius,angle,ground);
        if(phase==SkillPhase.Kind.PROJECTILE && c.skill().parameters().containsKey("flight-speed")) {
            // The core schedules arrival at the original contact time. A target that outruns
            // that contact plane is a miss even if it remains on the same unobstructed ray.
            var contacts=flightDistances.computeIfAbsent(c.id(),ignored->new HashMap<>());
            Double initial=contacts.putIfAbsent(t.id(),d);
            if(initial!=null && d>initial+1e-6)shape=false;
        }
        boolean dot=phase==SkillPhase.Kind.DOT && c.skill().behavior()==SkillBehaviorId.FLAME_BURST;
        if(dot) { origin=caster.getEyeLocation().toVector();shape=true; }
        // Trace toward an interior point, including cover newly placed after launch.
        Vector ray=box.getCenter().subtract(origin);double length=ray.length();
        boolean los=length<.001 || e.getWorld().rayTraceBlocks(origin.toLocation(e.getWorld()),ray.normalize(),length,
                FluidCollisionMode.NEVER,true)==null;
        boolean npc=e.hasMetadata("NPC") || e instanceof ArmorStand || e.getUniqueId().equals(caster.getUniqueId());
        boolean safe=combat.safe(caster) || e.getScoreboardTags().contains("ashen.safe")
                || combat.skills!=null && combat.skills.arenaDenied(caster,e);
        boolean duel=false,pvp=false,team=false;
        if (e instanceof Player player) {
            var policy=combat.policy(player,caster);safe|=policy.rejected();
            duel=policy.exempt();pvp=policy.pvpEnabled();
        } else {
            var sourceTeam=caster.getScoreboard().getEntryTeam(caster.getName());
            team=sourceTeam!=null && !sourceTeam.allowFriendlyFire() && sourceTeam.hasEntry(e.getScoreboardEntryName());
        }
        return new CombatCandidate(t,d,npc,safe,e.isInvulnerable(),team,duel,pvp,combat.managed(e.getWorld()),los,shape);
    }
    public List<CombatCandidate> candidates(Cast c,SkillPhase.Kind phase,int n,double range,double radius,double angle) {
        main();Aim a=snapshot(c); World w=Bukkit.getWorld(c.life().world());
        if(w==null)return List.of();
        Vector origin=switch(c.skill().behavior()) {
            case SACRED_SHIELD,ARCANE_SHIELD,COUNTER_STANCE -> Bukkit.getPlayer(c.life().id()).getLocation().toVector();
            default -> placed(c)?a.center:a.eye;
        };
        double reach=Math.max(range,radius)+2;
        List<CombatCandidate> result=new ArrayList<>();
        for(Entity e:w.getNearbyEntities(origin.toLocation(w),reach,reach,reach)) {
            if(e.getUniqueId().equals(c.life().id()) || !(e instanceof LivingEntity))continue;
            CombatTarget t=target(e.getUniqueId());if(t!=null)result.add(sample(c,e,t,phase,range,radius,angle));
        }
        return List.copyOf(result);
    }
    public CombatCandidate inspect(Cast c,CombatTarget t,SkillPhase.Kind phase,int n) {
        Entity e=entity(t.id());
        if(e==null || !t.worldId().equals(e.getWorld().getUID().toString()))return null;
        // Sacred Shield's solo retaliation is centered on the caster, independently of its friendly cast range.
        if(c.skill().behavior()==SkillBehaviorId.SACRED_SHIELD)
            return sample(c,e,t,phase,0,c.param("solo-pulse-radius"),0);
        return sample(c,e,t,phase,c.skill().range(),c.skill().radius(),c.skill().angleDeg());
    }
    public Blink blink(Life l,double range) {
        Player p=Bukkit.getPlayer(l.id());var dest=PaperBlink.trace(p,range,where->combat.permitsBlink(p,where));
        destinations.put(l,dest.feet().toVector());return dest.check();
    }
    public double distance(UUID a,UUID b) {
        Entity x=entity(a),y=entity(b);
        return x==null || y==null || x.getWorld()!=y.getWorld()?Double.POSITIVE_INFINITY:x.getLocation().distance(y.getLocation());
    }
    public double roll() { return ThreadLocalRandom.current().nextDouble(); }
    public boolean partyAvailable(Life owner) { return !partyMembers(owner).isEmpty(); }
    @Override public UUID encounter(Life owner,UUID target){
        var roster=combat.skills==null?null:combat.skills.guardianParty(owner);
        if(roster!=null)return roster.encounter(Bukkit.getPlayer(target));
        return combat.skills==null?null:combat.skills.party.supportLink(owner,Bukkit.getPlayer(target));
    }
    public List<Target> partyMembers(Life owner) {
        var roster=combat.skills==null?null:combat.skills.guardianParty(owner);
        if(combat.skills==null)return List.of();
        var caster=Bukkit.getPlayer(owner.id());
        if(caster==null)return List.of();
        List<Target> allies=new ArrayList<>();
        List<Life> members=roster==null?combat.skills.party.fieldAllies(owner)
                :roster.present().stream().map(m->m.life()).toList();
        for(var m:members){
            if(m.id().equals(owner.id()))continue;
            var ally=Bukkit.getPlayer(m.id());
            if(ally==null || ally.getWorld()!=caster.getWorld() || !(target(m.id()) instanceof PlayerTarget t)
                    || !m.session().equals(t.session()))continue;
            var v=playerView(t);
            allies.add(new Target(v.id(),v.kind(),v.race(),v.defense(),v.resistance(),v.maxHp(),v.hpFraction(),
                    caster.getLocation().distance(ally.getLocation())));
        }
        return List.copyOf(allies);
    }
    @Override public void supported(Cast c,UUID target,double gain){
        var roster=combat.skills==null?null:combat.skills.guardianParty(c.life());
        if(roster!=null)roster.support(c,target,gain);
        else if(combat.skills!=null)combat.skills.huntSupport(c,target,gain);
    }
    public boolean insideZone(Cast c,UUID id,int pulse) {
        Entity e=entity(id);return e!=null && e.getWorld().getUID().equals(c.life().world())
                && nearest(e.getBoundingBox(),snapshot(c).center).distanceSquared(snapshot(c).center)<=Math.pow(c.skill().radius(),2);
    }
    public boolean stunned(UUID id) { return false; }
    public void effect(Cast c,UUID id,Effect kind,double amount,double seconds) {
        Entity e=entity(id);if(!(e instanceof LivingEntity living))return;
        switch(kind) {
            case TELEPORT -> {
                var point=destinations.remove(c.life());
                if(point!=null && living instanceof Player player) {
                    var pos=player.getLocation();float fall=player.getFallDistance();
                    pos.setX(point.getX());pos.setY(point.getY());pos.setZ(point.getZ());
                    if(player.teleport(pos))player.setFallDistance(fall);
                }
            }
            case KNOCKBACK -> {
                if(combat.skills!=null && combat.skills.knockbackImmune(id))break;
                Entity source=entity(c.life().id());if(source!=null) {
                var v=e.getLocation().subtract(source.getLocation()).toVector().setY(0);
                if(v.lengthSquared()>0)e.setVelocity(v.normalize().multiply(amount));
            } }
            case STEALTH -> {
                veils.put(id,combat.life.clock.deadlineAfter(ActiveEffectRegistry.nanos(seconds)));
                if(e instanceof Player hidden) for(Player viewer:Bukkit.getOnlinePlayers())
                    if(viewer!=hidden)viewer.hidePlayer(combat.plugin,hidden);
            }
            case LOST_SIGHT -> {
                bossSight.put(id,combat.life.clock.deadlineAfter(ActiveEffectRegistry.nanos(seconds)));
                for(Entity nearby:e.getNearbyEntities(32,32,32)) if(nearby instanceof Mob mob && mob.getTarget()==e) {
                    if(mob instanceof Boss || mob.getScoreboardTags().contains("ashen.boss"))
                        distractedBosses.put(mob.getUniqueId(),new LostTarget(id,e.getWorld().getUID(),bossSight.get(id)));
                    mob.setTarget(null);
                }
            }
            case TRAIL -> living.getWorld().spawnParticle(Particle.SMOKE,living.getLocation(),3);
            case BREAK_STEALTH -> reveal(id);
            case TAUNT -> { if(e instanceof Mob mob)mob.setTarget(Bukkit.getPlayer(c.life().id())); }
            default -> { /* Numerical buffs, CC and grants are owned by the Java bridge. */ }
        }
    }
    public void cleanse(Cast c,UUID target,List<String> removed) { /* Registry already removed the identified sources. */ }
    void retire(Life l) { reveal(l.id());destinations.remove(l);aim.values().removeIf(a->a.owner.equals(l));flightDistances.keySet().retainAll(aim.keySet()); }
    void prune() {
        long now=combat.life.clock.monotonicNanos();
        for(UUID id:Set.copyOf(veils.keySet())) if(!veils.get(id).isActiveAt(now))reveal(id);
        for(var entry:Map.copyOf(distractedBosses).entrySet()) if(!entry.getValue().until.isActiveAt(now)) {
            distractedBosses.remove(entry.getKey());restoreTarget(entry.getKey(),entry.getValue());
        }
        aim.values().removeIf(a->now-a.captured>=30_000_000_000L);flightDistances.keySet().retainAll(aim.keySet()); }
    Set<UUID> trackedMobs() { return Set.copyOf(mobs.keySet()); }
}
