package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.Villager;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class DawnserviceProbe extends JavaPlugin {
    private static String label(Villager v){
        var c=v.customName();
        return c instanceof net.kyori.adventure.text.TextComponent t?t.content():"";
    }
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::run,50);}
    private static void refresh(Object g,World w,List<Location> viewers){
        call(g,"refresh",new Class<?>[]{World.class,List.class},w,viewers);
    }
    @SuppressWarnings("unchecked")
    private void run(){
        try{
            check(Boolean.getBoolean("qa.dawnservice") && Bukkit.getOnlinePlayers().isEmpty()
                    && Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var g=field(field(field(core.getCombat(),"skills"),"valthera"),"givers");
            var active=(Map<Valthera.Giver,Villager>)field(g,"active");
            {
                var name=TowerPortal.FLOORS.getFirst();
                var w=Objects.requireNonNull(Bukkit.getWorld(name));
                var sites=((Valthera)field(g,"rules")).residents();
                check(sites.size()==5 && active.isEmpty(),"initial "+name);
                var viewers=new ArrayList<Location>();
                for(var n:sites){
                    viewers.add(new Location(w,n.x(),n.y(),n.z()));
                    for(int x=(n.x()-3)>>4;x<=((n.x()+3)>>4);x++)
                        for(int z=(n.z()-3)>>4;z<=((n.z()+3)>>4);z++)
                            if(!w.isChunkLoaded(x,z))w.loadChunk(x,z,false);
                }
                var names=sites.stream().map(Valthera.Giver::name).toList();
                var existing=w.getEntitiesByClass(Villager.class).stream().filter(v->names.stream().anyMatch(label(v)::startsWith)).toList();
                check(existing.isEmpty(),"surviving villager "+name);
                refresh(g,w,viewers);
                var first=Map.copyOf(active);
                refresh(g,w,viewers);
                check(active.equals(first) && new HashSet<>(active.values()).size()==active.size(),"duplicate");
                for(var n:sites){
                    var v=active.get(n);
                    String at="ABSENT";
                    check(v!=null,"missing "+n.id());
                    if(n.id().endsWith("_vault"))check(v.getProfession()==Villager.Profession.TOOLSMITH,"vault");
                    if(n.id().endsWith("_merchant"))check(v.getProfession()==Villager.Profession.FARMER,"merchant");
                    if(v!=null){
                        var p=v.getLocation();
                        getLogger().info("dawnservice-state "+n.id()+" valid="+v.isValid()+" persistent="+v.isPersistent()
                                +" ai="+v.hasAI()+" collidable="+v.isCollidable()+" invulnerable="+v.isInvulnerable()
                                +" name="+v.getName()+" custom="+label(v));
                        check(v.isValid() && v.getWorld()==w && !v.isPersistent() && !v.hasAI() && !v.isCollidable()
                                && v.isInvulnerable() && label(v).startsWith(n.name()),"state "+n.id());
                        check(Math.abs(p.getBlockX()-n.x())<=3 && Math.abs(p.getBlockZ()-n.z())<=3
                                && Math.abs(p.getBlockY()-n.y())<=2,"offset");
                        check(w.getEntitiesByClass(Villager.class).stream().filter(a->label(a).startsWith(n.name())).count()==1,"count");
                        at=p.getBlockX()+","+p.getBlockY()+","+p.getBlockZ();
                    }
                    getLogger().info("dawnservice-row "+name+" "+n.id()+" "+at);
                }
                refresh(g,w,List.of());
                check(active.isEmpty() && first.values().stream().noneMatch(Villager::isValid),"departure");
            }
            var owners=java.nio.file.Files.readAllLines(java.nio.file.Path.of("owners.txt"));
            check(owners.size()==7,"owners");
            var done=java.util.concurrent.CompletableFuture.completedFuture((Void)null);
            for(var owner:owners){
                var id=UUID.fromString(owner);
                done=done.thenCompose(ignored->core.getDatabaseManager().forGeneration(id,1,c->
                    com.ashenrealms.rpg.database.DawnwatchWallet.read(c,id,1))).thenAccept(b->
                    getLogger().info("dawnservice-wallet "+id+" "+b.gold()+" "+b.iron()+" "+b.moss()+" "+b.stones()));
            }
            done.whenComplete((ignored,error)->{
                if(error!=null)getLogger().log(java.util.logging.Level.SEVERE,"dawnservice-failed",error);
                else getLogger().info("dawnservice-verified warm="+Boolean.getBoolean("qa.warm"));
                getLogger().info("dawnservice-finished");
            });
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"dawnservice-failed",e);getLogger().info("dawnservice-finished");}
    }
}
