package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.Valthera;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.lang.reflect.Proxy;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class PresenceProbe extends JavaPlugin {
    private World w;
    private Object adapter,scene;
    private Map<UUID,?> live;
    private Husk mob;
    private int start,first;
    private boolean seen,returned,done;
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(done)return;
            try{
                if(mob==null)setup();
                else sample();
            }catch(Throwable e){
                getLogger().log(java.util.logging.Level.SEVERE,"presence-failed",e);
                finish();
            }
        },60,1);
    }
    void finish(){
        done=true;
        if(w!=null)w.removePluginChunkTickets(this);
        getLogger().info("presence-finished");
    }
    Player sentinel(double x){
        return (Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},(p,m,args)->switch(m.getName()){
            case "getWorld" -> w;
            case "getLocation" -> new Location(w,x,66,175);
            case "getScoreboardTags" -> Set.of();
            default -> throw new AssertionError("unexpected access "+m);
        });
    }
    @SuppressWarnings("unchecked") void setup() throws Exception{
        w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.presence"),"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object combat=core.getCombat(),skills=field(combat,"skills");
        adapter=field(skills,"valthera");
        scene=field(skills,"scene");
        live=(Map<UUID,?>)field(adapter,"hosts");
        check(live.isEmpty(),"initial");
        for(int x=-4;x<=-1;x++)for(int z=9;z<=12;z++)w.addPluginChunkTicket(x,z,this);
        var rules=Valthera.load();
        Location at=new Location(w,-37.5,66,175.5);
        var spec=rules.registry().get("valthera_ash_boar");
        call(adapter,"spawnHost",new Class[]{Location.class,Valthera.Mob.class,int.class},at,spec,1);
        check(live.size()==1,"host");
        mob=(Husk)w.getEntity(live.keySet().iterator().next());
        for(double x:new double[]{-25,-25.01,-30,-30.01}){
            Player p=sentinel(x);
            boolean city=(boolean)call(combat,"safe",new Class[]{Player.class},p);
            boolean denied=(boolean)call(adapter,"arenaDenied",new Class[]{Player.class,Entity.class},p,mob);
            check(city==(x>=-25) && denied==(x>=-30),"boundary "+x);
            getLogger().info("presence-x="+x+" city="+city+" deny="+denied);
        }
        check(mob.teleport(new Location(w,-28.5,66,175.5)),"move");
        start=Bukkit.getCurrentTick();
        getLogger().info("presence-spawn="+mob.getUniqueId()+" start="+start);
    }
    void sample()throws Exception{
        int now=Bukkit.getCurrentTick();
        check(Bukkit.getOnlinePlayers().isEmpty() && now-start<2000,"deadline");
        Object host=live.get(mob.getUniqueId());
        if(host==null){
            check(seen && returned && now-first==1800 && !mob.isValid() && live.isEmpty(),"expiry "+(now-first));
            check(call(scene,"trackedMob",new Class[]{UUID.class},mob.getUniqueId())==null,"retire");
            getLogger().info("presence-expired="+now+" elapsed="+(now-first));
            finish();
            return;
        }
        check(mob.isValid() && !mob.isDead(),"physical");
        if(!returned && Math.abs(mob.getX()+37.5)<1.8){
            returned=true;
            getLogger().info("presence-return="+mob.getX()+" ticks="+(now-start));
        }
        Object presence=field(host,"presence");
        if(!seen && (boolean)field(presence,"vacant")){
            seen=true;
            first=(int)field(presence,"since");
            getLogger().info("presence-vacant="+first);
        }
        if(seen && now-first==1799)getLogger().info("presence-alive=1799");
    }
}
