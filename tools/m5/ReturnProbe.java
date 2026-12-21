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

/** Live menus, blocks and NPCs. Synthetic route samples only, no command dispatch. */
public final class ReturnProbe extends JavaPlugin {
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
        var g=field(adapter,"givers");
        var active=(Map<Giver,Villager>)field(g,"active");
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
            for(int i=-2;i<=2;i++){
                var at=new Location(w,r.x()+i+.5,r.y(),r.z()+.5);
                check(w.loadChunk(at.getBlockX()>>4,at.getBlockZ()>>4,false),"missing pad");
                var block=(Material)call(arena,"signupGround",new Class[]{Location.class},at);
                check(block!=null && (block==Material.CRYING_OBSIDIAN)==(i==0),"pad "+i);
                for(boolean endless:new boolean[]{false,true}){
                    var walk=field(guide.route(1,31,atlas.minLevel(),at.getX(),at.getZ()),"walk");
                    var pad=Class.forName("com.ashenrealms.rpg.gui.GuardianRoad$Pad",true,walk.getClass().getClassLoader());
                    var mode=Enum.valueOf((Class)pad,endless?"ENDLESS":"NORMAL");
                    var result=call(walk,"sample",new Class[]{int.class,double.class,double.class,double.class,pad},
                        0,at.getX(),at.getY(),at.getZ(),mode);
                    check(result.toString().equals((i==0)==endless?"ARRIVED":"WALK"),"mode "+i);
                    var mark=field(walk,"target");
                    var dest=(HuntingAtlas.Site)call(mark,"site",new Class[]{});
                    var goal=new Location(w,dest.x()+.5,dest.y(),dest.z()+.5);
                    check(Math.abs(dest.x()-r.x())<=2 && dest.z()==r.z() && dest.y()==r.y(),"strip");
                    var type=(Material)call(arena,"signupGround",new Class[]{Location.class},goal);
                    check(type!=null && (type==Material.CRYING_OBSIDIAN)==endless,"goal mode");
                }
            }
            double x=a.x()+.5,z=a.z()+.5;
            var menu=guide.create(x,z,core.getItemRegistry(),atlas.minLevel());
            check(menu.getItem(31).getItemMeta().lore().stream().anyMatch(l->plain.serialize(l).contains("Vô Tận ở giữa")),"star");
            check(menu.getItem(40).getType()==Material.LANTERN && menu.getItem(41).getType()==Material.SHIELD,"return icons");
            for(String line:Files.readAllLines(root.resolve("residents.tsv"))){
                var s=line.split("\t");
                if(world.equals(s[0]))check(w.loadChunk(Integer.parseInt(s[2])>>4,Integer.parseInt(s[4])>>4,false),"resident chunk");
            }
            var gate=guide.route(1,41,atlas.minLevel(),x,z);
            var home=guide.route(1,40,atlas.minLevel(),x,z);
            check(home!=null && gate!=null && !home.sameDestination(gate),"route buttons");
            var walk=field(gate,"walk");
            int tick=0;
            for(;;tick+=10){
                check(tick<20000,"loop");
                var state=call(walk,"sample",new Class[]{int.class,double.class,double.class,double.class},tick,x,(double)atlas.city().y(),z);
                if(state.toString().equals("ARRIVED"))break;
                check(state.toString().equals("WALK"),"path "+state);
                var to=(HuntingAtlas.Site)call(field(walk,"target"),"site",new Class[]{});
                double dx=to.x()+.5-x,dz=to.z()+.5-z,k=Math.min(1,2.1/Math.hypot(dx,dz));
                x+=dx*k;z+=dz*k;
            }
            var finish=new Location(w,x,atlas.city().y(),z);
            var args=new Class[]{World.class,List.class};
            call(g,"refresh",args,w,List.of(finish));
            var npc=active.entrySet().stream().filter(e->e.getKey().id().endsWith("_gatekeeper") && e.getValue().getWorld().equals(w)).findFirst().orElseThrow();
            var v=npc.getValue();
            check(v.isValid() && !v.isPersistent() && v.getLocation().distance(finish)<=1.5 && gate.destination().equals(npc.getKey().name())
                && plain.serialize(menu.getItem(41).getItemMeta().displayName()).contains(gate.destination()),"NPC");
            getLogger().info("return-ok "+world+" "+npc.getKey().id()+" "+v.getUniqueId()+" "+tick+" "+v.getLocation().distance(finish));
            call(g,"refresh",args,w,List.of(new Location(w,800,100,800)));
            check(!v.isValid() && active.isEmpty(),"retire");
            count++;
        }
        check(count==7,"count");
        getLogger().info("survey-ended return=7 pads=35 modes=70");
    }
}
