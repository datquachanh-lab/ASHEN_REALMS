package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.Valthera.Giver;
import org.bukkit.*;
import org.bukkit.entity.Villager;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.*;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;

/** Test-only. Real Core NPC creation on the shipped regions, synthetic viewer positions. */
public final class ResidentProbe extends JavaPlugin {
    private static void check(boolean ok,String msg){if(!ok) throw new IllegalStateException(msg);}
    private static Object field(Object host,String name)throws Exception {
        var f=host.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(host);
    }
    @Override public void onEnable(){
        getServer().getScheduler().runTaskLater(this,()->{
            try{
                var base=Path.of("").toRealPath();
                boolean town=base.endsWith(Path.of(".runtime_sandbox","m4_towncity01","server"));
                check((town || base.endsWith(Path.of(".runtime_sandbox","m4_arrival01","server")))
                    && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755 && Boolean.getBoolean("qa.fit")
                    && Bukkit.getOnlinePlayers().isEmpty(),"localhost only");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var g=field(field(field(core.getCombat(),"skills"),"valthera"),"givers");
                var active=(Map<Giver,Villager>)field(g,"active");
                var refresh=g.getClass().getDeclaredMethod("refresh",World.class,List.class);
                refresh.setAccessible(true);
                var expected=new LinkedHashMap<String,Location>();
                var groups=new LinkedHashMap<World,List<Location>>();
                for(String line:Files.readAllLines(base.resolve("residents.tsv"))){
                    var s=line.split("\t");
                    var w=Objects.requireNonNull(Bukkit.getWorld(s[0]));
                    var p=new Location(w,Integer.parseInt(s[2])+.5,Integer.parseInt(s[3]),Integer.parseInt(s[4])+.5);
                    check(w.loadChunk(p.getBlockX()>>4,p.getBlockZ()>>4,false),"chunk "+line);
                    check(expected.put(s[1],p)==null,"duplicate id");
                    groups.computeIfAbsent(w,key->new ArrayList<>()).add(p);
                }
                var marker=expected.remove("npc_world_01_waystone");
                check(marker!=null && marker.clone().subtract(0,1,0).getBlock().getType()==Material.GOLD_BLOCK
                        && marker.getBlock().isEmpty() && marker.clone().add(0,1,0).getBlock().isEmpty(),"waystone");
                check(groups.size()==8 && expected.size()==30 && active.isEmpty(),"initial");
                for(var entry:groups.entrySet())refresh.invoke(g,entry.getKey(),entry.getValue());
                var snapshot=Map.copyOf(active);
                for(var entry:groups.entrySet())refresh.invoke(g,entry.getKey(),entry.getValue());
                check(active.equals(snapshot) && active.size()==30,"duplicate or missing "+active.size());
                Set<UUID> ids=new HashSet<>();
                for(var entry:active.entrySet()){
                    var key=entry.getKey();
                    var npc=entry.getValue();
                    var at=npc.getLocation();
                    var target=expected.remove(key.id());
                    check(ids.add(npc.getUniqueId()) && npc.isValid() && !npc.isPersistent() && !npc.hasAI()
                          && npc.isInvulnerable() && npc.hasMetadata("NPC") && npc.customName()!=null,"identity "+key.id());
                    String name=PlainTextComponentSerializer.plainText().serialize(npc.customName());
                    getLogger().info("resident "+key.id()+" "+at.getWorld().getName()+" "+at.getX()+" "+at.getY()+" "+at.getZ()+" "+npc.getUniqueId()+" "+name);
                    check(target!=null && at.distanceSquared(target)<0.0001,"offset "+key.id());
                    if(key.id().endsWith("_blacksmith")){
                        check(npc.getProfession()==Villager.Profession.WEAPONSMITH,"profession");
                        if(key.id().startsWith("npc_world_"))check(name.contains("Shift"),"forge hint");
                    }
                }
                check(expected.isEmpty(),"missing residents");
                if(town) verifyMenus(core,active);
                for(var w:groups.keySet())refresh.invoke(g,w,List.of(new Location(w,800,100,800)));
                check(active.isEmpty() && snapshot.values().stream().noneMatch(Villager::isValid),"retire");
                getLogger().info("survey-ended residents=30 waystone=1 duplicate=0 retired=30");
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",t);}
        },120L);
    }
    private void verifyMenus(AshenRPG core,Map<Giver,Villager> active)throws Exception{
        var adapter=field(field(core.getCombat(),"skills"),"valthera");
        var guides=(Map<String,com.ashenrealms.rpg.gui.HuntDirectory>)field(adapter,"guides");
        var text=PlainTextComponentSerializer.plainText();
        var slots=Map.of("quest",38,"blacksmith",39,"gatekeeper",41,"merchant",42,"vault",43);
        int count=0;
        for(var world:com.ashenrealms.rpg.world.TowerPortal.FLOORS){
            var guide=Objects.requireNonNull(guides.get(world));
            var atlas=(com.ashenrealms.rpg.world.HuntingAtlas.Floor)field(guide,"atlas");
            check(atlas.terrainV4(),"missing v4 "+world);
            double x=atlas.city().x()+.5,z=atlas.city().z()+.5;
            var menu=guide.create(x,z,core.getItemRegistry(),atlas.minLevel());
            for(var entry:active.entrySet()){
                if(!world.equals(entry.getValue().getWorld().getName()))continue;
                var npc=entry.getKey();
                int slot=slots.get(npc.id().substring(13));
                check(guide.pointsTo(slot),"slot "+npc.id());
                var meta=menu.getItem(slot).getItemMeta();
                var title=text.serialize(meta.displayName());
                check(title.contains(npc.name()) && meta.hasLore(),"title "+title);
                if(slot==39) check(meta.lore().stream().anyMatch(l->text.serialize(l).contains("Shift")),"smith");
                var trail=guide.route(1,slot,atlas.minLevel(),x,z);
                check(trail!=null && trail.destination().equals(npc.name()),"wrong destination "+title);
                getLogger().info("town-menu "+world+" "+slot+" "+title);
                count++;
            }
        }
        check(count==23,"town buttons "+count);
    }
}
