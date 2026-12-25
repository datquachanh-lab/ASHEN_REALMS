package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.Path;
import java.util.*;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import com.ashenrealms.rpg.gui.MapNavigation;
import com.ashenrealms.rpg.gui.NexusWalk;
import org.bukkit.plugin.java.JavaPlugin;

/** Resolve synthetic final quest snapshots against the seven live directories. No progress grants. */
public final class Passage134Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"Passage134 failed",t);}
        },55L);
    }
    private static Object field(Object o,String name)throws Exception{
        var f=o.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return Objects.requireNonNull(f.get(o));
    }
    private static void check(boolean ok,String detail){if(!ok)throw new IllegalStateException(detail);}
    private ValtheraJournal.Visit visit(int level,int goal,boolean open){
        var proof=new ValtheraLoot.Result(UUID.randomUUID(),false,Map.of(),0,0);
        return new ValtheraJournal.Visit(5,null,Map.of(),0,0,level,goal,false,false,false,true,open,List.of(),proof);
    }
    private void verify()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_passage134","server"))
                && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1")
                && Bukkit.getPort()==25757,"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var guides=(Map<?,?>)field(field(field(core.getCombat(),"skills"),"valthera"),"guides");
        var codec=GsonComponentSerializer.gson();
        int farms=0,returns=0,blocked=0;
        for(String world:TowerPortal.FLOORS){
            var guide=(HuntDirectory)guides.get(world);
            var atlas=(HuntingAtlas.Floor)field(guide,"atlas");
            var quests=field(guide,"chain");
            var required=quests.getClass().getDeclaredMethod("requiredLevel");
            required.setAccessible(true);
            int goal=(int)required.invoke(quests);
            check(goal==atlas.maxLevel(),world+" threshold");
            double x=atlas.city().x()+.5,z=atlas.city().z()+.5;
            for(int level=atlas.minLevel();level<=goal;level++){
                boolean open=level==goal;
                var row=visit(level,goal,open);
                var plan=guide.passage(row,x,z,0,r->Bukkit.getWorld(r.origin.world())!=null);
                var event=codec.deserialize(codec.serialize(plan.button())).clickEvent();
                check(event!=null && event.action()==ClickEvent.Action.RUN_COMMAND,world+" button");
                var trail=open?guide.toNexus(1,x,z):guide.route(1,22,level,x,z);
                check(trail!=null && trail.matches(guide,1) && !trail.matches(guide,2),world+" trail "+level);
                if(open){
                    check(plan.next()==HuntDirectory.Next.RETURN && event.value().equals("/ashen tower")
                            && trail.toNexus(),world+" return");
                    check(guide.passage(row,x,z,0,r->false).button()==null,world+" unavailable");
                    returns++;
                }else{
                    check(plan.next()==HuntDirectory.Next.TRAIN && event.value().equals("/ashen hunt guide")
                            && !trail.toNexus() && plan.lines().get(1).contains("Bãi "+trail.destination().substring(4)+" ·"),world+" training");
                    farms++;
                }
            }
            if(atlas.minLevel()>1){
                check(guide.passage(visit(atlas.minLevel()-1,goal,false),x,z,0,r->true).button()==null,world+" low");
                blocked++;
            }
        }
        check(farms==43 && returns==7 && blocked==6,"counts");
        checkNavigation();
    }
    private static Player viewer(){
        return (Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),
                new Class<?>[]{Player.class},(self,method,args)->{
                    if(method.getName().equals("getLocation") && Bukkit.isPrimaryThread())
                        return new org.bukkit.Location(null,.5,100,12.5);
                    throw new UnsupportedOperationException(method.getName());
                });
    }
    private static byte[] render(ClassLoader loader,Player p,byte[] terrain)throws Exception{
        var session=loader.loadClass("su.nezushin.nminimap.player.NMapPlayer");
        var event=loader.loadClass("su.nezushin.nminimap.api.events.AsyncMapRenderEvent");
        var user=session.getConstructor().newInstance();
        var id=session.getDeclaredField("player");
        id.setAccessible(true);
        id.set(user,p);
        var e=(org.bukkit.event.Event)event.getConstructor(session,byte[].class).newInstance(user,terrain);
        check(e.isAsynchronous()&&!Bukkit.isPrimaryThread(),"async");
        Bukkit.getPluginManager().callEvent(e);
        return (byte[])event.getMethod("getMapData").invoke(e);
    }
    private void checkNavigation()throws Exception{
        var loader=Bukkit.getPluginManager().getPlugin("NMinimap").getClass().getClassLoader();
        var a=viewer();var b=viewer();
        var path=NexusWalk.class.getDeclaredMethod("mapPath",TowerPortal.Route.class,int.class,int.class);
        path.setAccessible(true);
        var gate=TowerPortal.entryFor(TowerPortal.FLOORS.getFirst());
        var points=(List<?>)path.invoke(null,gate,0,12);
        check(!points.isEmpty(),"empty route");
        var show=MapNavigation.class.getDeclaredMethod("show",Player.class,List.class,boolean.class,boolean.class);
        show.setAccessible(true);
        show.invoke(null,a,points,true,false);
        var terrain=new byte[16384];
        var lines=new java.io.BufferedReader(new java.io.InputStreamReader(
                NexusWalk.class.getResourceAsStream("/config/nexus_walk_v4.txt"))).lines().toList();
        for(int y=0;y<128;y++)for(int x=0;x<128;x++){
            int i=x-4,j=y+8;
            terrain[x+y*128]=(byte)(i<0||j<0||i>120||j>120?29:lines.get(j).charAt(i)=='#'?85:87);
        }
        var original=terrain.clone();
        Bukkit.getScheduler().runTaskAsynchronously(this,()->{
            try{
                var out=render(loader,a,terrain);
                int changed=0;
                for(int i=0;i<out.length;i++)if(out[i]!=terrain[i])changed++;
                check(changed>80 && Arrays.equals(original,terrain),"route pixels "+changed);
                check(out[64+gate.origin.x()+(64+gate.origin.z()-12)*128]==34,"destination");
                check(Arrays.equals(original,render(loader,b,terrain)),"viewer leak");
                MapNavigation.stop(a);
                check(Arrays.equals(original,render(loader,a,terrain)),"route still active");
                var image=new java.awt.image.BufferedImage(512,512,2);
                for(int y=0;y<128;y++)for(int x=0;x<128;x++){
                    int d=(x-64)*(x-64)+(y-64)*(y-64);
                    int rgb=d>3969?0xff111827:d<7?0xfffcffff:org.bukkit.map.MapPalette.getColor(out[x+y*128]).getRGB();
                    for(int v=0;v<4;v++)for(int u=0;u<4;u++)image.setRGB(x*4+u,y*4+v,rgb);
                }
                javax.imageio.ImageIO.write(image,"PNG",Path.of("../gps.png").toFile());
                getLogger().info("GPS async route pixels="+changed+" viewerIsolation=true stopped=true "+points);
                getLogger().info("Passage134 verified 43 training routes, 7 returns and 6 low-level exclusions");
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"GPS failed",t);}
        });
    }
}
