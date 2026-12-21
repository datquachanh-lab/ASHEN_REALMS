package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.*;
import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class ForgeRouteProbe extends JavaPlugin {
    private AshenRPG core;
    private int routes, hints;
    private final Set<String> sampled=new HashSet<>();
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            check(Path.of("").toAbsolutePath().endsWith(Path.of(".runtime_sandbox","m4_townwalk17","economy","server"))
                    &&Boolean.getBoolean("qa.fit")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getPort()==25755
                    &&Bukkit.getOnlinePlayers().isEmpty(),"isolation");
            core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            survey(0);
        },140);
    }
    private void survey(int index){
        try{
            if(index==7){
                check(hints==700,"hint count");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{wallet();}catch(Throwable t){fail(t);}
                });
                return;
            }
            String name=TowerPortal.FLOORS.get(index);
            var world=Bukkit.getWorld(name);
            var adapter=field(field(core.getCombat(),"skills"),"valthera");
            var guide=(HuntDirectory)((Map<?,?>)field(adapter,"guides")).get(name);
            var atlas=(HuntingAtlas.Floor)field(guide,"atlas");
            double sx=atlas.city().x()+.5,sz=atlas.city().z()+.5;
            for(int i=1;i<=14;i++){
                String id=String.format(Locale.ROOT,"mat_floor_%02d",i);
                if(core.getItemRegistry().findMaterial(id).orElseThrow().floor()!=index+1){
                    check(guide.materialHint(id,atlas.low(0),sx,sz).isEmpty(),"foreign");continue;
                }
                var sites=new TreeSet<Integer>();
                for(int lv=1;lv<=50;lv++){
                    var hint=guide.materialHint(id,lv,sx,sz).orElseThrow();
                    int zone=atlas.zones().indexOf(guide.targets().get(hint.slot()).region());
                    check(zone>=0,"zone");sites.add(zone+1);hints++;
                    if(sampled.add(name+"/"+zone))walk(world,atlas,zone,guide.route(1,hint.slot(),lv,sx,sz));
                }
                getLogger().info("supply-id "+id+" "+name+" "+sites);
            }
            Bukkit.getScheduler().runTaskLater(this,()->survey(index+1),4);
        }catch(Throwable t){fail(t);}
    }
    private void walk(World w,HuntingAtlas.Floor atlas,int zone,Object trail)throws Exception{
        var walk=field(trail,"walk");
        var sample=walk.getClass().getDeclaredMethod("sample",int.class,double.class,double.class,double.class);
        sample.setAccessible(true);
        double x=atlas.city().x()+.5,z=atlas.city().z()+.5;
        var gate=atlas.gate(zone);
        int y=atlas.city().y(),count=0,gaps=0;
        String first="-";
        // GuardianRoad.Follow samples at ten-tick intervals. Check the floor every half block.
        for(int t=0;;t+=10){
            check(t<30000,"loop");
            int bx=(int)Math.floor(x),bz=(int)Math.floor(z);
            check(w.loadChunk(bx>>4,bz>>4,false),"missing chunk");
            boolean ok=false;
            for(int h:new int[]{y,y+1,y-1}){
                var base=w.getBlockAt(bx,h-1,bz);
                if(!base.isPassable()&&!base.isLiquid()&&base.getBoundingBox().getMaxY()==h
                        &&w.getBlockAt(bx,h,bz).isPassable()&&!w.getBlockAt(bx,h,bz).isLiquid()
                        &&w.getBlockAt(bx,h+1,bz).isPassable()&&!w.getBlockAt(bx,h+1,bz).isLiquid()){
                    y=h;ok=true;break;
                }
            }
            if(!ok&&gaps++==0)first=bx+","+y+","+bz+","+w.getBlockAt(bx,y-1,bz).getType()+","+w.getBlockAt(bx,y,bz).getType();
            count++;
            String state=sample.invoke(walk,t,x,(double)y,z).toString();
            if(state.equals("ARRIVED"))break;
            check(state.equals("WALK"),state);
            var dest=(HuntingAtlas.Site)field(field(walk,"target"),"site");
            double dx=dest.x()+.5-x,dz=dest.z()+.5-z;
            double step=Math.min(1,.5/Math.hypot(dx,dz));
            x+=step*dx;z+=step*dz;
        }
        check(Math.hypot(x-gate.x()-.5,z-gate.z()-.5)<=1.5,"wrong gate");
        getLogger().info("supply-road "+w.getName()+" "+(zone+1)+" "+count+" "+gaps+" "+first);
        routes++;
    }
    private void wallet()throws Exception{
        var people=core.getCharacterManager();
        var market=new AuctionManager(core.getDatabaseManager(),people);
        var ids=Files.readAllLines(Path.of("supply21/owners.txt"));
        for(int i=0;i<ids.size();i++){
            var id=UUID.fromString(ids.get(i));
            var m=new Member(people.sessions().beginSession(id),1);
            people.loadPlayer(id,"QA"+i,m.session().sessionEpoch()).join().orElseThrow();
            var result=market.wallet(m).join();
            int stones=i==1?1:i==2?8:0;
            check(result.gold()==(i==1?150:0),"funds");
            check(result.stock().equals(stones==0?List.of():List.of(new AuctionManager.Stock("stone_t3",stones))),"personal");
            people.unloadPlayer(id,m.session().sessionEpoch()).join();
        }
        check(ids.size()==5,"owners");
        getLogger().info("survey-ended supply hints="+hints+" routes="+routes+" wallets="+ids.size());
    }
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",t);}
}
