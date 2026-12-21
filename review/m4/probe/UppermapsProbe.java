package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.*;
import com.ashenrealms.rpg.world.MobModels;
import com.ashenrealms.rpg.world.valthera.UpperHunts;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import org.bukkit.inventory.Inventory;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class UppermapsProbe extends JavaPlugin {
    private static List<String> lore(Inventory inv,int index){
        var item=Objects.requireNonNull(inv.getItem(index));
        return item.getItemMeta().lore().stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.uppermaps") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var items=core.getItemRegistry();
                var service=field(field(core.getCombat(),"skills"),"valthera");
                var guides=(Map<?,?>)field(service,"guides");
                check(guides.size()==7,"worlds");
                var book=TowerDirectory.create(new Directory(50,7,5,true,50),r->true,items);
                check(lore(book,22).stream().anyMatch(s->s.contains("/ashen hunt")),"discoverability");
                for(int f=1;f<=7;f++){
                    String world=TowerPortal.FLOORS.get(f-1);
                    var guide=(HuntDirectory)guides.get(world);
                    check(guide.targets().size()==11,"targets");
                    if(f>1){
                        World actual=Objects.requireNonNull(Bukkit.getWorld(world),world);
                        var roster=(UpperHunts)call(service,"upper",new Class<?>[]{World.class},actual);
                        check(roster.worldName().equals(world),"world");
                        var expected=java.nio.file.Files.readAllLines(java.nio.file.Path.of(world+".txt"));
                        check(expected.size()==6 && roster.zone(new Point(170,0))==null,"stock area");
                        int[] slots={10,11,12,14,15,16};
                        for(int i=0;i<6;i++){
                            var target=guide.targets().get(slots[i]);
                            var p=target.site();
                            check((p.x()+","+p.z()).equals(expected.get(i)),"map disagrees with Core");
                            var z=roster.zone(new Point(p.x()+.5,p.z()+.5));
                            check(z==target.region() && z==roster.atlas().zones().get(i),"runtime area");
                            check(MobModels.permits(world,z.elite(),z.elite()),"foreign elite");
                            for(String id:z.normal())check(MobModels.permits(world,id,id),"foreign species");
                        }
                        getLogger().info("uppermaps-match "+world+" "+expected);
                    }
                    for(var entry:guide.targets().entrySet()){
                        var site=entry.getValue().site();
                        var inv=guide.create(site.x()+.5,site.z()+.5,items);
                        check(inv.getHolder(false) instanceof AshenGuiHolder h && h.getGuiType()==AshenGuiHolder.GuiType.HUNT
                                && h.hunt()==guide,"wrong holder");
                        check(lore(inv,22).contains("• Đá nâng cấp T"+Math.min(f,6)),"stone");
                        int markers=0;
                        for(int slot:guide.targets().keySet()){
                            var lines=lore(inv,slot);
                            check(lines.getLast().startsWith("X "),"no coordinates");
                            if(lines.contains("Bạn đang ở khu này"))markers++;
                            if(slot==entry.getKey())check(lines.contains("Bạn đang ở khu này") && lines.getLast().endsWith("Ngay đây"),"location");
                        }
                        check(markers==1,"ambiguous");
                    }
                    getLogger().info("uppermaps-floor "+world+" markers=11");
                }
                getLogger().info("uppermaps-verified warm="+Boolean.getBoolean("qa.warm")+" menus=77");
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"uppermaps-failed",t);}
            finally{getLogger().info("uppermaps-finished");}
        },60);
    }
}
