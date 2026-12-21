package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.*;
import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class MiniHintProbe extends JavaPlugin {
    private AshenRPG core;
    private int hints;

    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            check(Path.of("").toAbsolutePath().endsWith(Path.of(".runtime_sandbox","m4_townwalk17","economy","server"))
                    &&Boolean.getBoolean("qa.fit")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getPort()==25755
                    &&Bukkit.getOnlinePlayers().isEmpty(),"isolation");
            core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            survey(0);
        },140);
    }
    private void survey(int index){
        try{
            if(index==700){
                check(hints==2800,"hint count");
                getLogger().info("survey-ended mini hints="+hints);
                return;
            }
            String name=TowerPortal.FLOORS.get(index/100);
            var world=Bukkit.getWorld(name);
            var adapter=field(field(core.getCombat(),"skills"),"valthera");
            var guide=(HuntDirectory)((Map<?,?>)field(adapter,"guides")).get(name);
            var atlas=(HuntingAtlas.Floor)field(guide,"atlas");
            double sx=atlas.city().x()+.5,sz=atlas.city().z()+.5;
            int lv=index%50+1;
            boolean live=index%100<50;
            var camps=new HashMap<String,HuntDirectory.Camp>();
            for(var area:atlas.territories())camps.put(area.mob(),new HuntDirectory.Camp(live,live?0:300,area.center().y(),31));
            var inv=guide.create(sx,sz,core.getItemRegistry(),lv,0,camps,List.of(),null);
            check(inv.getSize()==45 && lore(inv,23).contains("Xem rìu vàng"),"stone guide");
            int count=0;
            for(int slot:new int[]{28,29,33,34}){
                String lore=lore(inv,slot);
                var area=(HuntingAtlas.Territory)guide.targets().get(slot).region();
                var lines=lore.lines().filter(l->l.startsWith("Đá T")).toList();
                check(lines.size()==1 && lines.getFirst().startsWith("Đá T"+Math.min(6,index/100+1)+" · "),"tier "+lore);
                check(lore.contains("Mini boss đang hiện diện")==live && lore.contains("15 giây ở 20 TPS")!=live,"state "+lore);
                check(guide.route(1,slot,lv,sx,sz,camps)!=null,"road "+slot);
                if(lv==50)getLogger().info("boss-hint "+name+" "+area.mob()+" "+live+" "+lines.getFirst());
                count++;hints++;
            }
            check(count==4,"axes");
            Bukkit.getScheduler().runTaskLater(this,()->survey(index+1),1);
        }catch(Throwable t){fail(t);}
    }
    private String lore(org.bukkit.inventory.Inventory inv,int slot){
        var plain=net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText();
        return inv.getItem(slot).getItemMeta().lore().stream().map(plain::serialize)
                .collect(java.util.stream.Collectors.joining("\n"));
    }
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",t);}
}
