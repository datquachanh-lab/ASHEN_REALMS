package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Giver;
import java.util.*;
import java.nio.file.*;
import org.bukkit.*;
import org.bukkit.entity.Villager;
import org.bukkit.plugin.java.JavaPlugin;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import static qa.BossHealthProbe.*;

/** Live menus and signup blocks. Synthetic route samples only, no command dispatch. */
public final class StarProbe extends JavaPlugin {
    public void onEnable(){
        getServer().getScheduler().runTaskLater(this,()->{
            try{run();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",t);}
        },120L);
    }
    void run()throws Exception{
        var root=Path.of("").toRealPath();
        check(root.endsWith(Path.of(".runtime_sandbox","m4_towncity01","server")) && Bukkit.getIp().equals("127.0.0.1")
            && Bukkit.getPort()==25755 && Boolean.getBoolean("qa.fit") && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var adapter=field(field(core.getCombat(),"skills"),"valthera");
        var guides=(Map<String,HuntDirectory>)field(adapter,"guides");


        var plain=PlainTextComponentSerializer.plainText();
        var arenas=Files.readAllLines(root.resolve("arenas.tsv"));
        int count=0;
        for(var world:TowerPortal.FLOORS){
            var w=Objects.requireNonNull(Bukkit.getWorld(world));
            var guide=guides.get(world);
            var atlas=(HuntingAtlas.Floor)field(guide,"atlas");
            var a=atlas.arena();
            var r=(HuntingAtlas.Site)call(field(guide,"guardianRoad"),"rally",new Class[]{});
            var row=arenas.get(count*5+4).split("\t");
            check(row[0].equals(world) && row[1].equals(atlas.guardian()) && atlas.terrainV4()
                  && row[5].equals(""+r.x()) && row[6].equals(""+r.y()) && row[7].equals(""+r.z()),"plan");
            var arena= switch(count){
                case 0 ->field(adapter,"arena");
                case 1 ->field(adapter,"grove");
                case 2 ->field(adapter,"forge");
                default ->((Map<?,?>)field(adapter,"frontierArenas")).get(world);
            };
            check(!(boolean)call(arena,"waitingForEndless",new Class[]{}),"queue");
            var origins=new ArrayList<HuntingAtlas.Site>();
            for(int j=0;j<6;j++)origins.add(atlas.waypoint(j).orElseThrow());
            for(int j=0;j<4;j++){
                var line=arenas.get(count*5+j).split("\t");
                check(world.equals(line[0]),"floor");
                origins.add(new HuntingAtlas.Site(Integer.parseInt(line[5]),Integer.parseInt(line[6]),Integer.parseInt(line[7])));
            }
            for(var p:origins){
                double sx=p.x()+.5,sz=p.z()+.5;
                var menu=guide.create(sx,sz,core.getItemRegistry(),atlas.minLevel());
                check(menu.getItem(31).getType()==Material.NETHER_STAR && menu.getItem(31).getItemMeta().lore()
                    .stream().anyMatch(l->plain.serialize(l).contains("Qua thành tới Guardian")),"star "+world+p);
                for(String kind:List.of("NORMAL","ENDLESS")){
                    var walk=field(guide.route(1,31,atlas.minLevel(),sx,sz),"walk");
                    var pad=Class.forName("com.ashenrealms.rpg.gui.GuardianRoad$Pad",true,walk.getClass().getClassLoader());
                    var mode=Enum.valueOf((Class)pad,kind);
                    var sample=walk.getClass().getDeclaredMethod("sample",int.class,double.class,double.class,double.class,pad);
                    sample.setAccessible(true);
                    double x=sx,z=sz;
                    boolean via=false;
                    int t=0;
                    for(;;t+=10){
                        check(t<30000,"loop");
                        var state=sample.invoke(walk,t,x,(double)r.y(),z,mode).toString();
                        if(Math.hypot(x-atlas.city().x()-.5,z-atlas.city().z()-.5)<=1.5)via=true;
                        if(state.equals("ARRIVED"))break;
                        check(state.equals("WALK"),state);
                        var dest=(HuntingAtlas.Site)field(field(walk,"target"),"site");
                        double dx=dest.x()+.5-x,dz=dest.z()+.5-z;
                        double k=Math.min(1,2.1/Math.hypot(dx,dz));
                        x+=dx*k;z+=dz*k;
                    }
                    var at=new Location(w,x,r.y(),z);
                    check(via && w.loadChunk(at.getBlockX()>>4,at.getBlockZ()>>4,false),"missing pad");
                    var type=(Material)call(arena,"signupGround",new Class[]{Location.class},at);
                    check(type!=null && (type==Material.CRYING_OBSIDIAN)==kind.equals("ENDLESS"),"mode");
                    getLogger().info("star-ok "+world+" "+origins.indexOf(p)+" "+kind+" "+at.getBlockX()+" "+r.y()+" "+at.getBlockZ()+" "+type+" "+t);
                }
            }
            count++;
        }
        check(count==7,"floors");
        getLogger().info("survey-ended star=140");
    }
}
