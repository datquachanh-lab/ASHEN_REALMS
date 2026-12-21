package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class EndlessPadProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{survey();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error pad",t);}
        },140);
    }
    @SuppressWarnings("unchecked")
    private void survey()throws Exception{
        check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                && Bukkit.getOnlinePlayers().isEmpty() && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var adapter=field(field(core.getCombat(),"skills"),"valthera");
        var guides=(Map<String,HuntDirectory>)field(adapter,"guides");
        var arenas=new ArrayList<Object>();
        for(var key:List.of("arena","grove","forge"))arenas.add(field(adapter,key));
        for(int i=3;i<7;i++)arenas.add(((Map<?,?>)field(adapter,"frontierArenas")).get(TowerPortal.FLOORS.get(i)));
        boolean active=getResource("expect-open")!=null;
        check(core.getConfig().getBoolean("eternal-council.endless-tower",false)==active,"config");
        for(int i=0;i<7;i++){
            var name=TowerPortal.FLOORS.get(i);
            var world=Objects.requireNonNull(Bukkit.getWorld(name));
            var guide=guides.get(name);
            var arena=arenas.get(i);
            check(((Map<?,?>)field(arena,"queued")).isEmpty(),"queue");
            check((boolean)call(arena,"endlessOpen",new Class[]{})==active,"season");
            var r=(HuntingAtlas.Site)call(field(guide,"guardianRoad"),"rally",new Class[]{});
            for(int dx=-2;dx<=2;dx++){
                var at=new Location(world,r.x()+dx+.5,r.y(),r.z()+.5);
                check(world.loadChunk(at.getBlockX()>>4,at.getBlockZ()>>4,false),"chunk");
                var material=(Material)call(arena,"signupGround",new Class[]{Location.class},at);
                check(material!=null && (material==Material.CRYING_OBSIDIAN)==(dx==0),"material");
                var mode=call(arena,"padMode",new Class[]{boolean.class},material==Material.CRYING_OBSIDIAN);
                check(mode.toString().equals(dx!=0?"NORMAL":active?"ENDLESS":"CLOSED"),"mode");
                for(boolean requested:List.of(false,true)){
                    var trail=requested?guide.endlessRoute(1):guide.route(1,31,50,at.getX(),at.getZ());
                    var state=call(trail,"sample",new Class[]{int.class,double.class,double.class,double.class,boolean.class},
                            0,at.getX(),at.getY(),at.getZ(),false);
                    check(state.toString().equals(requested==(dx==0)?"ARRIVED":"WALK"),"destination");
                }
                getLogger().info("pad-ok "+name+" "+at.getBlockX()+" "+at.getBlockY()+" "+at.getBlockZ()+" "+material+" "+mode);
            }
            check(((Map<?,?>)field(arena,"queued")).isEmpty(),"unexpected signup");
        }
        getLogger().info("survey-ended summit 35 pads");
    }
}
