package com.ashenrealms.rpg.world.valthera;

import net.kyori.adventure.text.Component;
import org.bukkit.Location;
import org.bukkit.NamespacedKey;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.Husk;
import org.bukkit.event.entity.CreatureSpawnEvent;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.Plugin;
import java.util.logging.Level;

/** Creates only the physical body. Encounter registration and drops belong to PaperValthera. */
public final class ValtheraHost {
    private static final java.util.Map<Husk,String> HOSTS=new java.util.WeakHashMap<>();
    /** Includes hosts in CreatureSpawnEvent, before encounter registration and visual attachment. */
    public static boolean bound(Husk host){return HOSTS.containsKey(host);}
    public static boolean owns(Husk host,String model){
        return com.ashenrealms.rpg.world.MobModels.permits(host.getWorld().getName(),HOSTS.get(host),model);
    }
    private ValtheraHost() {}

    /** Thin snow carpets (1-2 layers) count as open footing for spawns; deeper snow and solids stay blocked. */
    public static boolean openAtFeet(org.bukkit.block.Block block) {
        if (block.isEmpty()) return true;
        if (block.getType() != org.bukkit.Material.SNOW) return false;
        return block.getBlockData() instanceof org.bukkit.block.data.type.Snow snow && snow.getLayers() <= 2;
    }

    public static boolean fits(Location at,Valthera.Clearance shape) {
        var w=at.getWorld();
        int y=at.getBlockY(),r=shape.radius();
        if(w==null || y<=w.getMinHeight() || y+shape.height()>w.getMaxHeight())return false;
        for(int x=at.getBlockX()-r;x<=at.getBlockX()+r;x++)for(int z=at.getBlockZ()-r;z<=at.getBlockZ()+r;z++){
            if(!w.isChunkLoaded(x>>4,z>>4) || !w.getWorldBorder().isInside(new Location(w,x+.5,y,z+.5)))return false;
            var support=w.getBlockAt(x,y-1,z).getType();
            if(!support.isOccluding() || support==org.bukkit.Material.MAGMA_BLOCK)return false;
            for(int dy=0;dy<shape.height();dy++){
                var block=w.getBlockAt(x,y+dy,z);
                if(dy==0?!openAtFeet(block):!block.isEmpty())return false;
            }
        }
        return true;
    }

    /** Optional presentation service. A missing service leaves the ordinary host visible. */
    public static void finaleVisual(Plugin core,Husk host,String clip){
        String id=com.ashenrealms.rpg.world.MobModels.AETHERION;
        if(!host.isValid() || !host.getScoreboardTags().contains("ashen.boss")
                || !com.ashenrealms.rpg.world.TowerPortal.FINALE.equals(host.getWorld().getName()))return;
        if(clip==null)HOSTS.putIfAbsent(host,id);
        if(!owns(host,id))return;
        try{
            var visuals=core.getServer().getServicesManager().load(Visuals.class);
            if(visuals==null)return;
            if(clip==null)visuals.attach(host,id);
            else visuals.cue(host,clip);
        }catch(RuntimeException | LinkageError ex){
            core.getLogger().log(Level.WARNING,"Aetherion visual unavailable",ex);
        }
    }

    public interface Visuals {
        void attach(Husk host, String model);
        default void attach(Husk host, String model, int logicalMax) { attach(host,model); }
        default void cue(Husk host, String clip) {}
    }

    public static Husk spawnHunt(Plugin core,Location at,Valthera.Mob spec,int level){
        if(spec.tier()==Valthera.Tier.WORLD_GUARDIAN)throw new IllegalArgumentException("Guardian in hunt");
        return create(core,at,spec,level);
    }

    public static Husk spawn(Plugin core, Location at, Valthera.Mob mob, int level) {
        if(!"floor_01_valthera".equals(at.getWorld().getName()))
            throw new IllegalArgumentException("Unsupported Valthera host");
        return create(core,at,mob,level);
    }

    public static Husk spawnNative(Plugin core, Location at, com.ashenrealms.rpg.world.TowerBestiary book, String id, int level) {
        return create(core,at,book.require(at.getWorld().getName(),id).mob(),level);
    }

    public static Husk spawnUpperGuardian(Plugin core,Location at,UpperHunts region,Valthera.Mob spec){
        if(!region.worldName().equals(at.getWorld().getName()) || !region.guardian().id().equals(spec.id())
                || spec.tier()!=Valthera.Tier.WORLD_GUARDIAN)throw new IllegalArgumentException("Foreign Guardian");
        return create(core,at,spec,region.guardian().maxLevel());
    }

    public static Husk spawnWarden(Plugin core,Location at,Valthera.Mob spec){
        if(!Sylvaris.GUARDIAN.equals(spec.id()) || !Sylvaris.WORLD.equals(at.getWorld().getName())
                || spec.tier()!=Valthera.Tier.WORLD_GUARDIAN)throw new IllegalArgumentException("Forbidden Warden");
        return create(core,at,spec,16);
    }

    private static Husk create(Plugin core, Location at, Valthera.Mob mob, int level) {
        if (level<mob.minLevel() || level>mob.maxLevel()
                || !com.ashenrealms.rpg.world.MobModels.permits(at.getWorld().getName(),mob.id(),mob.id()))
            throw new IllegalArgumentException("Unsupported Valthera host");
        var entity=at.getWorld().spawn(at,Husk.class,CreatureSpawnEvent.SpawnReason.CUSTOM,false,h->{
            String worldName=at.getWorld().getName();
            boolean miniBoss=mob.tier()==Valthera.Tier.MINI_BOSS;
            boolean guardian=mob.tier()==Valthera.Tier.WORLD_GUARDIAN;
            double hpMult=1.0, dmgMult=1.0, defMult=1.0, scaleVal=1.0;
            if (miniBoss && "floor_01_valthera".equals(worldName)) {
                scaleVal=1.55;
            } else if ((miniBoss || guardian) && !"floor_01_valthera".equals(worldName)) {
                if ("floor_02_sylvaris".equals(worldName)) {
                    hpMult=1.35; dmgMult=1.28; defMult=1.15;
                } else if ("floor_03_khaz_drumm".equals(worldName)) {
                    hpMult=1.45; dmgMult=1.32; defMult=1.20;
                } else {
                    hpMult=1.55; dmgMult=1.38; defMult=1.25;
                }
            }
            int scaledHp=(int)Math.round(mob.hp()*hpMult);
            h.setAdult();
            h.setPersistent(false);
            h.setCanPickupItems(false);
            h.setRemoveWhenFarAway(false);
            h.getEquipment().clear();
            h.customName(Component.text(mob.name()+" [Lv. "+level+"]"));
            h.setCustomNameVisible(true);
            var health=h.getAttribute(Attribute.MAX_HEALTH);
            health.setBaseValue(Math.min(1024,scaledHp));
            var scale=new ValtheraHealth(scaledHp,health.getValue());
            h.setHealth(scale.display(scaledHp));
            if (miniBoss || guardian) {
                h.addScoreboardTag("ashen.boss");
                if (miniBoss) h.addScoreboardTag("ashen.miniboss");
                if (scaleVal > 1.0 && h.getAttribute(Attribute.SCALE) != null)
                    h.getAttribute(Attribute.SCALE).setBaseValue(scaleVal);
            }
            h.getAttribute(Attribute.ARMOR).setBaseValue(mob.defense()*defMult);
            h.getAttribute(Attribute.ATTACK_DAMAGE).setBaseValue(mob.damage()*dmgMult);
            h.getAttribute(Attribute.MOVEMENT_SPEED).setBaseValue(mob.speed());
            var data=h.getPersistentDataContainer();
            data.set(new NamespacedKey(core,"max_poise"),PersistentDataType.DOUBLE,(double)mob.poise());
            data.set(new NamespacedKey(core,"resistance"),PersistentDataType.DOUBLE,(double)mob.resistance());
            HOSTS.put(h,mob.id());
        });
        if (entity.isValid() && !entity.isDead()) {
            if(!owns(entity,mob.id())){
                entity.remove();
                throw new IllegalStateException("Non-native host after spawn: "+mob.id());
            }
            var visuals=core.getServer().getServicesManager().load(Visuals.class);
            if (visuals!=null) {
                try { visuals.attach(entity,mob.id(),mob.hp()); }
                catch (RuntimeException | LinkageError ex) {
                    core.getLogger().log(Level.WARNING,"Valthera visual unavailable for "+mob.id(),ex);
                }
            }
        }
        return entity;
    }
}
