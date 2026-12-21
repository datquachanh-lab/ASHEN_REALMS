package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import static qa.BossHealthProbe.*;

public final class DirectoryProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.directory") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var givers=field(adapter,"givers");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(givers,"route");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(new HashSet<>(ids).size()==7,"owners");
                var checks=ids.stream().map(id->journal.directory(id,1,route.forest(),route)).toList();
                CompletableFuture.allOf(checks.toArray(CompletableFuture[]::new)).whenComplete((v,error)->
                    Bukkit.getScheduler().runTask(this,()->{
                        try{
                            if(error!=null)throw new IllegalStateException(error);
                            for(int i=0;i<checks.size();i++){
                                var d=checks.get(i).join();
                                check(d.exits()==7 && d.level()==50 && d.proved(8),"complete");
                                inspect(d,true);
                                getLogger().info("directory-owner="+ids.get(i)+" gates=8");
                            }
                            inspect(new ValtheraJournal.Directory(1,0,4,false,8),false);
                            getLogger().info("directory-verified");
                            getLogger().info("directory-finished");
                        }catch(Throwable e){fail(e);}
                    }));
            }catch(Throwable e){fail(e);}
        },40);
    }
    void inspect(ValtheraJournal.Directory d,boolean full){
        var inv=TowerDirectory.create(d,r->full);
        check(inv.getSize()==45 && inv.getHolder(false) instanceof AshenGuiHolder h &&
                h.getGuiType()==AshenGuiHolder.GuiType.TOWER && h.getInventory()==inv,"protected menu");
        check(inv.getItem(22).getType()==Material.COMPASS,"compass");
        var plain=PlainTextComponentSerializer.plainText();
        var icons=new HashSet<Material>();
        for(int n=1;n<=8;n++){
            var item=inv.getItem(n==8?31:9+n);
            check(icons.add(item.getType()),"duplicate icon");
            var lore=item.getItemMeta().lore().stream().map(plain::serialize).toList();
            var a=n==8?TowerPortal.Route.ETERNAL.origin:TowerPortal.entrance(n);
            check(lore.get(2).equals(full?"X "+a.x()+"   Y "+a.y()+"   Z "+a.z():"Cổng chưa hoạt động"),"arch");
            check(lore.get(1).equals(full||n==1?"Đủ điều kiện tiến độ":"Hạ Guardian tầng 1"),"reason");
        }
    }
    void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"directory-failed",e);
        getLogger().info("directory-finished");
    }
}
