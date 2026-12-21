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

public final class AxesProbe extends JavaPlugin {
    private int cursor;
    private static final net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer PLAIN=
            net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText();
    // Observe only what the plugin requests from the Player API. No client, packets or player registration.
    private void inspect(AshenRPG core, World w,com.ashenrealms.rpg.gui.HuntDirectory guide,int slot,
                         double x,double z,String id,Map<String,Camp> camps,String expected,boolean timed){
        var menu=guide.create(x,z,core.getItemRegistry(),1,0,camps);
        var lore=menu.getItem(slot).getItemMeta().lore().stream().map(PLAIN::serialize).toList();
        String line=lore.getLast();
        check(line.startsWith(expected),"target "+id+" "+line);
        check(lore.stream().anyMatch(l->l.contains("giây ở 20 TPS"))==timed,"time "+id);
        if(!camps.containsKey(id)||camps.get(id).active())
            check(lore.stream().noneMatch(l->l.contains("Điểm chờ")),"obsolete wait");
        List<String> messages=new ArrayList<>();
        List<Location> particles=new ArrayList<>();
        Player proxy=(Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
            (receiver,method,args)->switch(method.getName()){
                case "getWorld"->w;
                case "getEyeLocation"->new Location(w,x,91,z);
                case "sendMessage"->{messages.add(PLAIN.serialize((net.kyori.adventure.text.Component)args[0]));yield null;}
                case "spawnParticle"->{check(args[0]==Particle.END_ROD,"particle");particles.add(((Location)args[1]).clone());yield null;}
                default->throw new UnsupportedOperationException(method.getName());
            });
        guide.point(proxy,slot,1,camps);
        check(messages.size()==(timed?2:1)&&messages.getLast().endsWith(line),"click "+messages);
        if(timed)check(lore.contains(messages.getFirst()),"countdown");
        if(!camps.containsKey(id)){check(particles.isEmpty(),"unknown bearing");getLogger().info("axes-unknown "+id);return;}
        var m=java.util.regex.Pattern.compile("X (-?[0-9]+)  Z (-?[0-9]+)").matcher(line);
        check(m.find(),"bearing");
        double dx=Integer.parseInt(m.group(1))+.5-x,dz=Integer.parseInt(m.group(2))+.5-z,d=Math.hypot(dx,dz);
        check(particles.size()==(d<1?0:(int)Math.min(24,d*2)),"count");
        getLogger().info("axes-vector "+id+" "+m.group(1)+" "+m.group(2)+" count="+particles.size()+" timed="+timed);
        for(int n=1;n<=particles.size();n++){
            var at=particles.get(n-1);
            check(Math.abs(at.getX()-x-.5*n*dx/d)<1e-6&&Math.abs(at.getZ()-z-.5*n*dz/d)<1e-6,"direction");
        }
    }
    @SuppressWarnings("unchecked")
    static Map<String,Camp> all(Object a,World w){
        return (Map<String,Camp>)call(a,"camps",new Class[]{World.class},w);
    }
    static Camp state(Object a,World w,String id)throws Exception{
        return (Camp)((Map<?,?>)call(a,"camps",new Class[]{World.class},w)).get(id);
    }
    static void spawn(Object a,World w,Viewer... v)throws Exception{
        call(a,"spawnLairs",new Class[]{World.class,List.class},w,List.of(v));
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                check(Boolean.getBoolean("qa.axes")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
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
                getLogger().info("axes-point "+s.mob()+" "+x0+" "+y0+" "+z0);
                inspect(core,w,guide,slot,0,0,s.mob(),Map.of(),"Chưa xác minh",false);
                var current=all(a,w);
                inspect(core,w,guide,slot,0,0,s.mob(),current,s.mob().equals("noctharis_iron_ophanim")?"Nút phố đông":"Lối bãi",warm);
                inspect(core,w,guide,slot,x0+.5,z0+.5,s.mob(),current,"Điểm chờ",warm);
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
                    getLogger().info("axes-pad "+s.mob()+" "+(2*r+1)+" "+shape.height());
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
                        inspect(core,w,guide,slot,x0+.5,z0+.5,s.mob(),all(a,w),"Tâm sân",false);
                        var host=hosts.values().iterator().next();
                        var spec=(Valthera.Mob)field(field(host,"agent"),"spec");
                        var entity=(Mob)field(host,"entity");
                        check(spec.id().equals(s.mob())&&entity.isValid()&&entity.getWorld()==w,"species");
                        spawn(a,w,viewer);
                        check(hosts.size()==1,"duplicate");
                        call(a,"retire",new Class[]{Mob.class},entity);
                        spawn(a,w,viewer);
                    }
                    inspect(core,w,guide,slot,s.x()+.5,s.z()+.5,s.mob(),all(a,w),"Điểm chờ",true);
                    var end=state(a,w,s.mob());
                    check(hosts.isEmpty()&&!end.active()&&end.ticks()>0&&end.ticks()<=12000,"lock");
                    getLogger().info("axes-site "+f+" "+(i+1)+" "+s.mob()+" ticks="+end.ticks());
                }finally{
                    for(Object id:List.copyOf(hosts.keySet()))call(a,"retire",new Class[]{Mob.class},w.getEntity((UUID)id));
                    touched.forEach((b,data)->b.setBlockData(data,false));
                    w.removePluginChunkTickets(this);
                }
                if(++cursor<28)return;
                getLogger().info("axes-verified warm="+warm);
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"axes-failed",t);}
            task.cancel();getLogger().info("axes-finished");
        },50,3);
    }
}
