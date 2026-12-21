package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import com.ashenrealms.rpg.gui.HuntDirectory.Camp;
import static qa.BossHealthProbe.*;

public final class RoadsProbe extends JavaPlugin {
    private int cursor;
    static Camp state(Object a,World w,String id)throws Exception{
        return (Camp)((Map<?,?>)call(a,"camps",new Class[]{World.class},w)).get(id);
    }
    static void spawn(Object a,World w,Viewer... v)throws Exception{
        call(a,"spawnLairs",new Class[]{World.class,List.class},w,List.of(v));
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                check(Boolean.getBoolean("qa.roads")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                var hosts=(Map<?,?>)field(a,"hosts");
                int f=cursor/4+1,i=cursor%4;
                boolean warm=Boolean.getBoolean("qa.warm");
                var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)));
                var rules=(Valthera)field(a,"rules");
                var u=(UpperHunts)call(a,"upper",new Class[]{World.class},w);
                var atlas=f==1?rules.atlas():u.atlas();
                check(atlas.terrainV4()&&w.getWorldType()==WorldType.FLAT&&hosts.isEmpty(),"preset");
                var s=(f==1?rules.lairs():u.lairs()).get(i);
                var c=state(a,w,s.mob());
                check(!c.active()&&c.y()==s.y()&&c.standOff()==31&&(warm?c.ticks()>0:c.ticks()==0),"initial");
                var quests=f==1?rules.quests():u.quests();
                var guide=(com.ashenrealms.rpg.gui.HuntDirectory)((Map<?,?>)field(a,"guides")).get(w.getName());
                var visit=new ValtheraJournal.Visit(3,null,Map.of("elite",quests.objectives().get(1).required(),"mini",0),0,0,1,50,false);
                int slot=guide.targets().entrySet().stream().filter(t->t.getValue().region() instanceof HuntingAtlas.Territory territory
                    &&territory.mob().equals(s.mob())).findFirst().orElseThrow().getKey();
                var inventory=guide.create(s.x(),s.z(),core.getItemRegistry());
                var detail=inventory.getItem(slot).getItemMeta().lore().stream()
                    .map(net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText()::serialize)
                    .filter(text->text.startsWith("Điểm chờ")).findFirst().orElseThrow();
                var matcher=java.util.regex.Pattern.compile("Điểm chờ · X (-?[0-9]+) Y (-?[0-9]+) Z (-?[0-9]+)").matcher(detail);
                check(matcher.matches(),"lore "+detail);
                int x0=Integer.parseInt(matcher.group(1)),y0=Integer.parseInt(matcher.group(2)),z0=Integer.parseInt(matcher.group(3));
                var viewer=new Viewer(new Point(x0+.5,z0+.5),y0,true);
                var lines=guide.questRoute(visit,x0+.5,z0+.5,Map.of(s.mob(),c));
                check(lines.getLast().contains("Điểm chờ")&&lines.getLast().contains("Ngay đây"),"waiting "+lines);
                if(warm)check(lines.get(1).contains("giây"),"cooldown");
                getLogger().info("roads-point "+s.mob()+" "+x0+" "+y0+" "+z0);
                var center=new Viewer(new Point(s.x()+.5,s.z()+.5),c.y(),false);
                var touched=new LinkedHashMap<Block,org.bukkit.block.data.BlockData>();
                try{
                    var shape=f==1?rules.clearance(s.mob()):u.book().require(w.getName(),s.mob()).clearance();
                    int r=shape.radius();
                    for(int x=s.x()-r;x<=s.x()+r;x++)for(int z=s.z()-r;z<=s.z()+r;z++){
                        w.addPluginChunkTicket(x>>4,z>>4,this);
                        var b=w.getBlockAt(x,s.y()-1,z);
                        for(int h=0;h<shape.height();h++){
                            var above=w.getBlockAt(x,s.y()+h,z);
                            if(!above.getType().isAir()){
                                check(!above.getType().name().contains("CHEST"),"unexpected container");
                                touched.put(above,above.getBlockData());above.setType(Material.AIR,false);
                            }
                        }
                        touched.put(b,b.getBlockData());b.setType(Material.STONE,false);
                    }
                    check(ValtheraHost.fits(new Location(w,s.x()+.5,s.y(),s.z()+.5),shape),"support");
                    getLogger().info("roads-pad "+s.mob()+" "+(2*r+1)+" "+shape.height());
                    spawn(a,w,viewer,center);
                    check(hosts.isEmpty(),"bystander");
                    spawn(a,w,new Viewer(viewer.point(),viewer.y()+13,true));
                    check(hosts.isEmpty(),"height");
                    spawn(a,w,new Viewer(viewer.point(),viewer.y(),false));
                    check(hosts.isEmpty(),"admission");
                    spawn(a,w,viewer);
                    if(!warm){
                        check(hosts.size()==1 && state(a,w,s.mob()).active(),"spawn "+s);
                        var live=guide.questRoute(visit,x0+.5,z0+.5,Map.of(s.mob(),state(a,w,s.mob())));
                        check(live.getLast().contains("Tâm sân")&&live.get(1).contains("hiện diện"),"live");
                        var host=hosts.values().iterator().next();
                        var spec=(Valthera.Mob)field(field(host,"agent"),"spec");
                        var entity=(Mob)field(host,"entity");
                        check(spec.id().equals(s.mob())&&entity.isValid()&&entity.getWorld()==w,"species");
                        spawn(a,w,viewer);
                        check(hosts.size()==1,"duplicate");
                        call(a,"retire",new Class[]{Mob.class},entity);
                        spawn(a,w,viewer);
                    }
                    var end=state(a,w,s.mob());
                    check(hosts.isEmpty()&&!end.active()&&end.ticks()>0&&end.ticks()<=12000,"lock");
                    getLogger().info("roads-site "+f+" "+(i+1)+" "+s.mob()+" ticks="+end.ticks());
                }finally{
                    for(Object id:List.copyOf(hosts.keySet()))call(a,"retire",new Class[]{Mob.class},w.getEntity((UUID)id));
                    touched.forEach((b,data)->b.setBlockData(data,false));
                    w.removePluginChunkTickets(this);
                }
                if(++cursor<28)return;
                getLogger().info("roads-verified warm="+warm);
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"roads-failed",t);}
            task.cancel();getLogger().info("roads-finished");
        },50,3);
    }
}
