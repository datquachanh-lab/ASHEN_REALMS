package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class TerrainProbe extends JavaPlugin {
    static final int[] slots={10,11,12,14,15,16};
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,()->step(0),50);}
    private void step(int k){
        try{
            check(Boolean.getBoolean("qa.terrain")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var a=field(field(core.getCombat(),"skills"),"valthera");
            var live=(Map<?,?>)field(a,"hosts");
            var w=Bukkit.getWorld(TowerPortal.FLOORS.get(k/6));
            var atlas=k<6?((Valthera)field(a,"rules")).atlas():((UpperHunts)call(a,"upper",new Class[]{World.class},w)).atlas();
            check(atlas.terrainV4()&&live.isEmpty(),"preset "+k);
            var g=(HuntDirectory)((Map<?,?>)field(a,"guides")).get(w.getName());
            int i=k%6;
            var site=atlas.waypoint(i).orElseThrow();
            var z=atlas.zones().get(i);
            check(g.targets().get(slots[i]).site().equals(site),"waypoint");
            var p=new Point(site.x()+.5,site.z()+.5);
            var inv=g.create(p.x(),p.z(),core.getItemRegistry(),atlas.low(i));
            for(int j=0;j<6;j++){
                var lore=inv.getItem(slots[j]).getItemMeta().lore().stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
                check(lore.contains("Phù hợp cấp hiện tại")==(i/2==j/2),"pair "+k);
                check(lore.contains("Bạn đang ở khu này")==(i==j),"position");
                check(lore.contains("Lối vào · X "+atlas.gate(j).x()+"  Z "+atlas.gate(j).z()),"gate");
            }
            int x=site.x()+20,y=100,b=site.z();
            check(atlas.zone(x+.5,b+.5)==z,"target "+k);
            for(int m=x-4;m<=x+4;m++)for(int n=b-4;n<=b+4;n++){
                w.addPluginChunkTicket(m>>4,n>>4,this);
                w.getBlockAt(m,y-1,n).setType(Material.STONE,false);
                w.getBlockAt(m,y+16,n).setType(Material.STONE,false);
            }
            var here=new Point(x+.5,b+.5);
            for(int tries=0;tries<32 && live.isEmpty();tries++)
                call(a,"rollHunt",new Class[]{World.class,Point.class,Point.class,List.class},w,p,here,List.of(new Viewer(p,y,true)));
            check(live.size()==1,"spawn "+k);
            var id=(UUID)live.keySet().iterator().next();
            var h=(Husk)w.getEntity(id);
            var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
            var binding=((Map<?,?>)field(visuals,"tracked")).get(id);
            var model=(String)field(binding,"model");
            int level=(int)field(live.get(id),"level");
            check((z.normal().contains(model)||z.elite().equals(model))&&MobModels.permits(w.getName(),model,model)
                    &&ValtheraHost.owns(h,model)&&field(binding,"tracker")!=null,"model");
            check(level>=atlas.low(i)&&level<=atlas.high(i)&&h.getLocation().getBlockY()==100,"level or height");
            getLogger().info("terrain-site="+k+" model="+model+" level="+level+" feet=100 pair=2");
            call(a,"retire",new Class[]{Mob.class},h);
            w.removePluginChunkTickets(this);
            if(k<41){Bukkit.getScheduler().runTaskLater(this,()->step(k+1),2);return;}
            getLogger().info("terrain-verified warm="+Boolean.getBoolean("qa.warm"));
        }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"terrain-failed",t);}
        getLogger().info("terrain-finished");
    }
}
