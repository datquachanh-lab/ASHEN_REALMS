package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Real field predicate and settlement service. Synthetic seats and kill, no player admission. */
public final class PayoutProbe extends JavaPlugin {
    private static Location at(World w, Site p){return new Location(w,p.x()+.5,76,p.z()+.5);}
    private static boolean allowed(Object a,Location from,Location to){
        return (boolean)call(a,"inField",new Class[]{Location.class,Location.class},from,to);
    }
    private record Sample(int size,List<HuntShare.Member> peers){}
    private void runProbe()throws Exception{
        check(Boolean.getBoolean("qa.payout") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var a=field(field(core.getCombat(),"skills"),"valthera");
        var loot=(ValtheraLoot)field(a,"loot");
        var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
        check(ids.size()==5 && new HashSet<>(ids).size()==5 && !(boolean)field(a,"activeShare"),"fixture");
        var atlas=((Valthera)field(a,"rules")).atlas();
        var zone=atlas.zones().getFirst();
        check(atlas.terrainV4() && zone.normal().contains("valthera_ashen_wolf"),"zone");
        World w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        Location in=at(w,atlas.waypoint(0).orElseThrow()),out=at(w,atlas.gate(0));
        for(int i=0;i<16;i++){
            var mid=in.clone().add(out).multiply(.5);
            if(atlas.zone(mid.getX(),mid.getZ())==zone)in=mid;else out=mid;
        }
        check(in.distance(out)<.01 && atlas.zone(out.getX(),out.getZ())==null && allowed(a,in,in),"edge");
        Location foreign=in.clone();
        foreign.setWorld(Objects.requireNonNull(Bukkit.getWorld("floor_02_sylvaris")));
        var samples=new ArrayList<Sample>();
        for(int size=1;size<=3;size++){
            var peers=new ArrayList<HuntShare.Member>();
            var points=List.of(size>=2?in:out,size==3?in.clone().add(0,32,0):out,in.clone().add(0,32.01,0),foreign);
            for(int i=0;i<4;i++){
                Location loc=points.get(i);
                boolean admitted=allowed(a,loc,in) && HuntShare.nearby(1,1,loc.distanceSquared(in));
                check(admitted==(i<size-1),"wrong peer "+i);
                if(admitted)peers.add(new HuntShare.Member(ids.get(i+1),1,1));
            }
            samples.add(new Sample(size,List.copyOf(peers)));
        }
        getLogger().info("payout-edge "+in.getX()+" "+in.getZ()+" "+out.getX()+" "+out.getZ());
        boolean warm=Boolean.getBoolean("qa.warm");
        Bukkit.getScheduler().runTaskAsynchronously(this,()->{
            try{
                var changed=ids.subList(1,5).reversed().stream().map(id->new HuntShare.Member(id,1,1)).toList();
                for(var s:samples){
                    UUID encounter=UUID.nameUUIDFromBytes(("qa/m4/payout/"+s.size()).getBytes(java.nio.charset.StandardCharsets.UTF_8));
                    var kill=new ValtheraLoot.Kill(encounter,ids.getFirst(),1,"valthera_ashen_wolf",1,1);
                    var result=loot.settleHunt(kill,null,warm?changed:s.peers()).join();
                    check(result.creditedNow()!=warm && result.xp()==25-(s.size()-1)*(25/s.size()),"payout");
                    for(var replay:List.of(changed,s.peers(),List.<HuntShare.Member>of())){
                        var again=loot.settleHunt(kill,null,replay).join();
                        check(!again.creditedNow() && again.receipt().equals(result.receipt()) && again.xp()==result.xp()
                                && again.gold()==result.gold() && again.materials().equals(result.materials()),"replay");
                    }
                    getLogger().info("payout-size="+s.size()+" encounter="+encounter+" tx="+result.receipt()+" granted="+result.creditedNow());
                }
                getLogger().info("payout-verified warm="+warm+" encounters=3 owners=5");
            }catch(Throwable t){fail(t);}
            finally{getLogger().info("payout-finished");}
        });
    }
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"payout-failed",t);}
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{runProbe();}catch(Throwable t){fail(t);getLogger().info("payout-finished");}
        },60);
    }
}
