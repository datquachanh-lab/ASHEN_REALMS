package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.XpProgression;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.*;
import org.bukkit.inventory.Inventory;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class ForecastProbe extends JavaPlugin {
    private static final int[] SLOTS={10,11,12,14,15,16};
    private List<String> lore(Inventory inv,int slot){
        return inv.getItem(slot).getItemMeta().lore().stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.forecast")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                var guides=(Map<?,?>)field(a,"guides");
                int samples=0,matched=0;
                for(int f=1;f<=7;f++){
                    String world=TowerPortal.FLOORS.get(f-1);
                    var w=Objects.requireNonNull(Bukkit.getWorld(world));
                    var atlas=f==1?((Valthera)field(a,"rules")).atlas():((UpperHunts)call(a,"upper",new Class[]{World.class},w)).atlas();
                    var guide=(HuntDirectory)guides.get(world);
                    check(atlas.terrainV4()&&guide.pointsTo(22)&&!guide.pointsTo(23),"preset");
                    for(int level=Math.max(1,atlas.minLevel()-1);level<=atlas.maxLevel();level++){
                        long xp=level==50?0:XpProgression.requiredXp(level)-1;
                        var inv=guide.create(f==1?95:0,f==1?175:0,core.getItemRegistry(),level,xp);
                        check(inv.getItem(22).getType()==Material.COMPASS,"icon");
                        var key=lore(inv,22);
                        check(key.contains(level==50?"Đã đạt cấp tối đa":"Còn 1 XP lên cấp "+(level+1)),"XP");
                        int count=0;
                        var empty=guide.create(f==1?95:0,f==1?175:0,core.getItemRegistry(),level,0);
                        var unknown=guide.create(0,0,core.getItemRegistry(),level);
                        for(int j=0;j<6;j++){
                            var lines=lore(inv,SLOTS[j]);
                            boolean valid=level>=atlas.low(j)&&level<=atlas.high(j);
                            check(lines.contains("Phù hợp cấp hiện tại")==valid,"band");
                            var baseline=lore(empty,SLOTS[j]);
                            int elite=atlas.zones().get(j).elitePct();
                            String weight=java.math.BigDecimal.valueOf(100-elite).divide(java.math.BigDecimal.valueOf(4)).toPlainString().replace('.',',');
                            check(lines.contains("Mỗi loài thường "+weight+"% · Tinh anh "+elite+"%"),"roll");
                            check(lore(unknown,SLOTS[j]).stream().noneMatch(l->l.startsWith("Solo ·")),"unknown xp");
                            check(lines.stream().anyMatch(l->l.startsWith("Hệ số theo cấp · ")),"factor");
                            if(level==50){
                                check(baseline.stream().noneMatch(l->l.startsWith("Solo ·")),"cap");
                            }else check(lines.contains("Solo · Khoảng 1 lượt hạ lên cấp "+(level+1)),"last xp");
                            if(valid){
                                var factor=baseline.stream().filter(l->l.startsWith("Hệ số theo cấp · ")).findFirst().orElseThrow().split(" · ")[1];
                                var kills=baseline.stream().filter(l->l.startsWith("Solo ·")).map(l->l.split(" ")[3]).findFirst().orElse("0");
                                getLogger().info("forecast-row "+f+" "+(j+1)+" "+level+" "+kills+" "+factor);
                                matched++;
                            }
                            if(lines.contains("✦ Đích la bàn")){
                                count++;
                                check(valid||(j<2&&level<atlas.minLevel()),"selection");
                                check(key.contains("Nhấp la bàn · Lối vào · "+atlas.zones().get(j).name()),"entrance");
                                var gate=atlas.gate(j);
                                var inside=guide.create(gate.x()+.5,gate.z()+.5,core.getItemRegistry(),level,xp);
                                check(lore(inside,22).contains("Nhấp la bàn · Tâm bãi · "+atlas.zones().get(j).name()),"center");
                            }
                        }
                        check(count==1,"multiple tips");
                        if(level<atlas.minLevel()){
                            check(key.contains("Quái từ cấp "+atlas.minLevel()+" · Tránh tinh anh"),"transition");
                            getLogger().info("forecast-transition="+f+" level="+level);
                        }
                        samples++;
                    }
                }
                check(samples==56 && matched==100,"sample count");
                getLogger().info("forecast-verified samples="+samples+" warm="+Boolean.getBoolean("qa.warm"));
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"forecast-failed",t);}
            getLogger().info("forecast-finished");
        },50);
    }
}
