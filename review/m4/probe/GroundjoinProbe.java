package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class GroundjoinProbe extends JavaPlugin {
    private int floor;
    private void checkMenu(AshenRPG core,Object adapter,World w,int f)throws Exception{
        var cmd=Objects.requireNonNull(core.getCommand("ashen"));
        var completer=(org.bukkit.command.TabCompleter)cmd.getExecutor();
        for(boolean allowed:List.of(false,true)){
            Player viewer=(Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
                (p,m,args)->{
                    if(m.getName().equals("hasPermission"))return allowed&&"ashenrpg.profile".equals(args[0]);
                    throw new AssertionError(m.getName());
                });
            check(completer.onTabComplete(viewer,cmd,"ashen",new String[]{"hunt","jo"}).equals(
                    allowed?List.of("join"):List.of()),"permission");
        }
        var guide=(com.ashenrealms.rpg.gui.HuntDirectory)((Map<?,?>)field(adapter,"guides")).get(w.getName());
        var party=field(field(field(core.getCombat(),"skills"),"party"),"manager");
        var type=party.getClass();
        var roster=Class.forName(type.getName()+"$Roster",true,type.getClassLoader());
        var seat=Class.forName(type.getName()+"$Seat",true,type.getClassLoader());
        var signup=Class.forName(type.getPackageName()+".GuardianSignup",true,type.getClassLoader());
        var notice=signup.getDeclaredMethod("notice",type,seat,roster,List.class,int.class,boolean.class,boolean.class,boolean.class);
        notice.setAccessible(true);
        var ctor=seat.getDeclaredConstructor(com.ashenrealms.rpg.combat.SessionKey.class,long.class);
        ctor.setAccessible(true);
        var viewer=ctor.newInstance(new com.ashenrealms.rpg.combat.SessionKey(UUID.randomUUID(),17),1L);
        var other=ctor.newInstance(new com.ashenrealms.rpg.combat.SessionKey(UUID.randomUUID(),18),1L);
        for(int state=0;state<6;state++){
            var seats=switch(state){case 0->List.of();case 3->List.of(viewer);default->List.of(other);};
            var lines=(List<String>)notice.invoke(null,party,viewer,null,seats,81,state==2,state==4,state==5);
            var inv=guide.create(0,0,core.getItemRegistry(),1,0,Map.of(),lines);
            var star=inv.getItem(31);
            var plain=net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText();
            var lore=star.getItemMeta().lore().stream().map(plain::serialize).toList();
            check(star.getType()==Material.NETHER_STAR && lore.subList(0,lines.size()).equals(lines),"lore");
            check(lore.stream().filter(s->s.contains("/ashen hunt join")).count()==(state<3?1:0),"command visibility");
            if(state<3)check(lines.stream().anyMatch(s->s.contains("nhấp phải")) &&
                    lines.getLast().contains(state==2?"hắc diện thạch khóc":"khối nền thường"),"mode");
        }
        getLogger().info("rallyjoin-menu "+f+" states=6 permission=2");
    }
    private void attempt(Object arena,Location feet,String expected){
        var notices=new ArrayList<String>();
        Player fake=(Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
            (p,m,a)->switch(m.getName()){
                case "getLocation"->feet.clone();
                case "isOnline"->false;
                case "sendMessage"->{notices.add((String)a[0]);yield null;}
                default->throw new AssertionError("unexpected player access "+m.getName());
            });
        call(arena,"joinFromGround",new Class[]{Player.class},fake);
        check(notices.size()==1&&notices.getFirst().contains(expected),"mismatch "+notices);
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                var path=java.nio.file.Path.of("").toRealPath();
                boolean rally=path.endsWith(java.nio.file.Path.of(".runtime_sandbox","m4_rallyjoin","play","server"));
                check(Boolean.getBoolean("qa.groundjoin")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1")
                    &&(rally||path.endsWith(java.nio.file.Path.of(".runtime_sandbox","m4_groundjoin","play","server"))),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                int f=++floor;
                var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)));
                var rules=(Valthera)field(a,"rules");
                var u=(UpperHunts)call(a,"upper",new Class[]{World.class},w);
                Object arena=switch(f){
                    case 1->field(a,"arena");
                    case 2->field(a,"grove");
                    case 3->field(a,"forge");
                    default->((Map<?,?>)field(a,"frontierArenas")).get(w.getName());
                };
                int x=f==1?(int)rules.arenaCenter().x():u.arena().x();
                int y=f==1?rules.arenaHeight():u.arena().y();
                int z=f==1?(int)rules.arenaCenter().z():u.arena().z();
                if(u instanceof Frontier frontier){x=frontier.rally().x();z=frontier.rally().z();}
                else if(rally)z-=8;
                if(rally)checkMenu(core,a,w,f);
                var pos=new Location(w,x+.5,y,z+.5);
                var block=w.getBlockAt(x,y-1,z);
                check(w.getWorldType()==WorldType.FLAT&&Set.of(Material.AIR,Material.GRASS_BLOCK,Material.DIRT,Material.STONE,Material.GOLD_BLOCK,Material.GILDED_BLACKSTONE,Material.BEDROCK).contains(block.getType()),"test pad "+block.getType());
                var original=block.getBlockData();
                try{
                    block.setType(Material.AIR,false);
                    attempt(arena,pos,"Đứng trên mặt nền");
                    attempt(arena,pos.clone().add(0,20,0),"Đến điểm đăng ký");
                    attempt(arena,pos.clone().add(60,0,0),"Đến điểm đăng ký");
                    for(var mat:List.of(Material.STONE,Material.CRYING_OBSIDIAN,Material.STONE_SLAB)){
                        block.setType(mat,false);
                        var feet=pos.clone().subtract(0,mat==Material.STONE_SLAB?.5:0,0);
                        check(call(arena,"signupGround",new Class[]{Location.class},feet)==mat,"surface "+mat);
                        attempt(arena,feet,"Chưa thể đăng ký");
                        attempt(arena,feet.clone().add(0,.15,0),"Đứng trên mặt nền");
                        check(((Map<?,?>)field(arena,"queued")).isEmpty(),"ineligible queued");
                    }
                }finally{block.setBlockData(original,false);}
                check(original.equals(block.getBlockData()),"restore pad");
                getLogger().info("groundjoin-pad "+f+" "+x+" "+y+" "+z+" surfaces=3 rejected=9");
                if(f==7){
                    getLogger().info("groundjoin-verified warm="+Boolean.getBoolean("qa.warm"));
                    task.cancel();
                    getLogger().info("groundjoin-finished");
                }
            }catch(Throwable t){
                task.cancel();getLogger().log(java.util.logging.Level.SEVERE,"groundjoin-failed",t);getLogger().info("groundjoin-finished");
            }
        },50,5);
    }
}
